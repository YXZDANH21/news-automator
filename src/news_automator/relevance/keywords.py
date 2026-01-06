from __future__ import annotations

from typing import List

from news_automator.utils.text import contains_any


def detect_global_keywords(text: str, global_keywords: List[str]) -> List[str]:
    return contains_any(text, global_keywords)