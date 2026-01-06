from __future__ import annotations

import signal
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from news_automator.config import Settings
from news_automator.pipeline.runner import evaluate_article, format_message
from news_automator.publish.console import ConsolePublisher
from news_automator.publish.file import FilePublisher
from news_automator.scraping.bloomberg import BloombergCentralBanksScraper
from news_automator.scraping.playwright_scraper import PlaywrightSession
from news_automator.store.db import Store
from news_automator.utils.logging import setup_logging


_STOP = False


def _handle_stop(signum, frame):
    global _STOP
    _STOP = True


def _make_publisher(settings: Settings):
    t = settings.publisher.type.lower()
    if t == "file":
        if not settings.publisher.file_path:
            raise ValueError("publisher.file_path is required when publisher.type=file")
        return FilePublisher(settings.publisher.file_path)
    return ConsolePublisher()


def run_forever(settings: Settings) -> None:
    global _STOP
    logger = setup_logging()

    # Signals for VM-safe stop (SIGTERM) + Ctrl+C (SIGINT)
    signal.signal(signal.SIGINT, _handle_stop)
    signal.signal(signal.SIGTERM, _handle_stop)

    publisher = _make_publisher(settings)

    store = Store(settings.storage.sqlite_path)
    schema_sql = Path(__file__).resolve().parents[1].joinpath("store/schema.sql").read_text(encoding="utf-8")
    store.migrate(schema_sql)

    # Single Playwright session for the whole run (avoids repeated browser spins)
    pw_session = PlaywrightSession(
        storage_state_path=settings.bloomberg.storage_state_path,
        headless=settings.bloomberg.headless,
        user_agent=settings.bloomberg.user_agent,
    )

    # Build scrapers from sources.yaml (MVP: bloomberg_central_banks only)
    scrapers = []
    for s in settings.sources:
        kind = (s.get("kind") or "").lower()
        if kind == "bloomberg_central_banks":
            scrapers.append(
                BloombergCentralBanksScraper(
                    source_name=s.get("name", "Bloomberg"),
                    section_url=s.get("section_url"),
                    session=pw_session,
                )
            )
        else:
            logger.warning(f"Unknown source kind: {kind} (skipping)")

    logger.info("news-automator started. Running continuously.")

    try:
        while not _STOP:
            cycle_started = time.time()
            try:
                new_posts = 0
                for scraper in scrapers:
                    try:
                        urls = scraper.list_article_urls()
                    except Exception as e:
                        logger.exception(f"Failed to list URLs for {scraper}: {e}")
                        continue

                    for url in urls:
                        try:
                            if store.already_posted(url):
                                continue

                            if store.seen(url):
                                # Seen but not posted. We'll still try to evaluate again (safe).
                                pass

                            article = scraper.fetch_article(url)
                            match = evaluate_article(
                                article,
                                global_keywords=settings.global_keywords,
                                currency_keywords=settings.currency_keywords,
                            )
                            store.upsert_article(article, match)

                            if not match.matched:
                                continue

                            msg = format_message(article, match)
                            publisher.publish(msg, article.url, match.metadata)

                            store.mark_posted(url, datetime.now(timezone.utc).isoformat())
                            new_posts += 1

                        except Exception as e:
                            logger.exception(f"Error processing article {url}: {e}")
                            continue

                logger.info(f"Cycle complete. Posted {new_posts} new alerts.")
            except Exception as e:
                logger.exception(f"Cycle-level error: {e}")

            # Sleep remaining time (if cycle took less than poll_seconds)
            elapsed = time.time() - cycle_started
            sleep_for = max(1, settings.poll_seconds - int(elapsed))
            for _ in range(sleep_for):
                if _STOP:
                    break
                time.sleep(1)

    finally:
        logger.info("Shutting down...")
        try:
            store.close()
        except Exception:
            pass
        try:
            pw_session.stop()
        except Exception:
            pass
        logger.info("Shutdown complete.")
