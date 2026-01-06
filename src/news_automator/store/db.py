from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path
from typing import Optional

from news_automator.models import Article, MatchResult


class Store:
    def __init__(self, sqlite_path: str) -> None:
        self.sqlite_path = sqlite_path
        Path(sqlite_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(sqlite_path, timeout=30)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("PRAGMA synchronous=NORMAL;")

    def close(self) -> None:
        try:
            self.conn.close()
        except Exception:
            pass

    @staticmethod
    def url_hash(url: str) -> str:
        return hashlib.sha256(url.encode("utf-8")).hexdigest()

    def migrate(self, schema_sql: str) -> None:
        self.conn.executescript(schema_sql)
        self.conn.commit()

    def seen(self, url: str) -> bool:
        cur = self.conn.execute("SELECT 1 FROM articles WHERE url = ? LIMIT 1", (url,))
        return cur.fetchone() is not None

    def upsert_article(self, article: Article, match: Optional[MatchResult] = None) -> None:
        published_at = article.published_at.isoformat() if article.published_at else None
        hc = Store.url_hash(article.url)
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT OR IGNORE INTO articles(url, url_hash, source, title, published_at, matched_currencies, matched_keywords, news_type, posted_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                article.url,
                hc,
                article.source,
                article.title,
                published_at,
                ",".join(match.currencies) if match else None,
                ",".join(match.keywords) if match else None,
                match.news_type if match else None,
                None,
            ),
        )
        self.conn.commit()

    def mark_posted(self, url: str, posted_at_iso: str) -> None:
        self.conn.execute("UPDATE articles SET posted_at = ? WHERE url = ?", (posted_at_iso, url))
        self.conn.commit()

    def already_posted(self, url: str) -> bool:
        cur = self.conn.execute("SELECT posted_at FROM articles WHERE url = ? LIMIT 1", (url,))
        row = cur.fetchone()
        return row is not None and row[0] is not None
