from __future__ import annotations

import re
from typing import List, Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from news_automator.models import Article
from news_automator.scraping.base import Scraper
from news_automator.scraping.playwright_scraper import PlaywrightSession
from news_automator.utils.text import normalize
from news_automator.utils.time import parse_datetime


_ARTICLE_URL_RE = re.compile(r"^https?://www\.bloomberg\.com/news/articles/|^/news/articles/")
# Bloomberg can vary; keep selectors flexible and fall back to text extraction.
_BODY_SELECTORS = [
    "article",
    "main",
]
_TIME_SELECTORS = [
    "time",
]


class BloombergCentralBanksScraper(Scraper):
    def __init__(self, source_name: str, section_url: str, session: PlaywrightSession) -> None:
        self.source_name = source_name
        self.section_url = section_url
        self.session = session
        self.ctx = self.session.start()

    def list_article_urls(self) -> List[str]:
        page = self.ctx.page
        page.goto(self.section_url, wait_until="networkidle", timeout=60_000)
        page.wait_for_timeout(500)

        html = page.content()
        soup = BeautifulSoup(html, "html.parser")

        urls = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if not href:
                continue
            if _ARTICLE_URL_RE.search(href):
                full = href if href.startswith("http") else urljoin("https://www.bloomberg.com", href)
                urls.append(full)

        # Deduplicate while preserving order
        seen = set()
        out = []
        for u in urls:
            if u not in seen:
                seen.add(u)
                out.append(u)
        return out

    def fetch_article(self, url: str) -> Article:
        page = self.ctx.page
        page.goto(url, wait_until="networkidle", timeout=60_000)
        page.wait_for_timeout(500)

        html = page.content()
        soup = BeautifulSoup(html, "html.parser")

        title = normalize(soup.get_text(" ", strip=True))
        h1 = soup.find("h1")
        if h1:
            title = normalize(h1.get_text(" ", strip=True))

        published_at = self._extract_published_at(soup)

        body = self._extract_body(soup)
        return Article(source=self.source_name, url=url, title=title, body=body, published_at=published_at)

    def _extract_published_at(self, soup: BeautifulSoup) -> Optional[object]:
        # Try time tags with datetime attr
        for sel in _TIME_SELECTORS:
            for t in soup.select(sel):
                dt = t.get("datetime") or t.get("content")
                parsed = parse_datetime(dt)
                if parsed:
                    return parsed
        # Fallback: none
        return None

    def _extract_body(self, soup: BeautifulSoup) -> str:
        # Try common containers
        texts = []
        for sel in _BODY_SELECTORS:
            node = soup.select_one(sel)
            if node:
                # remove scripts/styles
                for s in node.select("script, style, noscript"):
                    s.decompose()
                texts.append(node.get_text(" ", strip=True))
        if texts:
            return normalize(" ".join(texts))

        # fallback to whole page text
        return normalize(soup.get_text(" ", strip=True))

    def close(self) -> None:
        # session managed by owner; don't stop here by default
        return
