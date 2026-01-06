from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Article:
    source: str
    url: str
    title: str
    body: str
    published_at: Optional[datetime]


@dataclass(frozen=True)
class MatchResult:
    matched: bool
    currencies: List[str]
    keywords: List[str]
    news_type: str  # e.g., IR/CPI/JOBS/OTHER
    reason: str
    metadata: Dict[str, str]