from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Tuple

from news_automator.models import Article, MatchResult
from news_automator.relevance.currency import detect_currencies
from news_automator.relevance.keywords import detect_global_keywords
from news_automator.relevance.news_type import classify_news_type
from news_automator.utils.text import normalize


def evaluate_article(article: Article, global_keywords: List[str], currency_keywords: dict) -> MatchResult:
    blob = normalize(f"{article.title}\n{article.body}")
    matched_ccys, ccy_kw = detect_currencies(blob, currency_keywords)
    global_kw = detect_global_keywords(blob, global_keywords)
    keywords = sorted(set(ccy_kw + global_kw))

    matched = bool(matched_ccys) and bool(keywords)
    news_type = classify_news_type(blob)

    reason = "matched" if matched else "no_currency_or_keywords"
    meta = {"source": article.source, "news_type": news_type}
    return MatchResult(
        matched=matched,
        currencies=sorted(set(matched_ccys)),
        keywords=keywords,
        news_type=news_type,
        reason=reason,
        metadata=meta,
    )


def format_message(article: Article, match: MatchResult) -> str:
    dt = article.published_at or None
    ts = dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC") if dt else "UNKNOWN_TIME"
    ccy = ",".join(match.currencies) if match.currencies else "UNKNOWN_CCY"
    header = f"{ts} | {ccy} | {match.news_type}"
    return f"{header}\n{article.title}"