from __future__ import annotations

import re

_RULES = [
    ("IR", [r"interest rate", r"rate hike", r"rate cut", r"tighten", r"eas\w+", r"policy rate"]),
    ("CPI", [r"\bcpi\b", r"inflation", r"prices", r"ppi"]),
    ("JOBS", [r"\bnfp\b", r"jobs", r"unemployment", r"payrolls"]),
    ("GDP", [r"\bgdp\b", r"growth"]),
    ("FX", [r"fx", r"forex", r"currency", r"exchange rate"]),
]

_COMPILED = [(tag, [re.compile(pat, re.I) for pat in pats]) for tag, pats in _RULES]


def classify_news_type(text: str) -> str:
    for tag, pats in _COMPILED:
        if any(p.search(text) for p in pats):
            return tag
    return "OTHER"