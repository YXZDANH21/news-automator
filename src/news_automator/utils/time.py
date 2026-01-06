from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from dateutil import parser


def parse_datetime(dt_str: str | None) -> Optional[datetime]:
    if not dt_str:
        return None
    try:
        dt = parser.parse(dt_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


def fmt_context_time(dt: Optional[datetime]) -> str:
    if not dt:
        return "UNKNOWN_TIME"
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")