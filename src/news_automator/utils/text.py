from __future__ import annotations

import re


_WS = re.compile(r"\s+")


def normalize(text: str) -> str:
    text = text or ""
    text = text.replace("\u00a0", " ")
    return _WS.sub(" ", text).strip()


def contains_any(haystack: str, needles: list[str]) -> list[str]:
    h = haystack.lower()
    hits = []
    for n in needles:
        n2 = n.lower()
        if n2 and n2 in h:
            hits.append(n)
    return hits


def safe_truncate(s: str, max_len: int = 1800) -> str:
    s = normalize(s)
    return s if len(s) <= max_len else (s[: max_len - 3] + "...")
