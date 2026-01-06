from __future__ import annotations

from typing import Dict, List, Tuple

from news_automator.utils.text import contains_any


def detect_currencies(text: str, currency_keywords: Dict[str, List[str]]) -> Tuple[List[str], List[str]]:
    matched_ccys: List[str] = []
    matched_kw: List[str] = []
    for ccy, kws in currency_keywords.items():
        hits = contains_any(text, kws)
        if hits:
            matched_ccys.append(ccy)
            matched_kw.extend(hits)
    return matched_ccys, matched_kw