from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from news_automator.models import Article


class Scraper(ABC):
    @abstractmethod
    def list_article_urls(self) -> List[str]:
        raise NotImplementedError

    @abstractmethod
    def fetch_article(self, url: str) -> Article:
        raise NotImplementedError

    def close(self) -> None:
        return
