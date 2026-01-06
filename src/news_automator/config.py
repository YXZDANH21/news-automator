from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import yaml


@dataclass(frozen=True)
class PublisherSettings:
    type: str  # console | file | discord | telegram (future)
    file_path: str | None = None


@dataclass(frozen=True)
class StorageSettings:
    sqlite_path: str


@dataclass(frozen=True)
class BloombergSettings:
    storage_state_path: str
    headless: bool = True
    user_agent: str | None = None


@dataclass(frozen=True)
class Settings:
    poll_seconds: int
    currencies: List[str]
    global_keywords: List[str]
    currency_keywords: Dict[str, List[str]]
    publisher: PublisherSettings
    storage: StorageSettings
    bloomberg: BloombergSettings
    sources: List[Dict[str, Any]]


def _read_yaml(path: Path) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Missing config file: {path}")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def load_settings(
    config_path: str = "config/config.yaml",
    sources_path: str = "config/sources.yaml",
) -> Settings:
    cfg = _read_yaml(Path(config_path))
    src = _read_yaml(Path(sources_path))

    publisher = cfg.get("publisher", {}) or {}
    storage = cfg.get("storage", {}) or {}
    bloomberg = cfg.get("bloomberg", {}) or {}

    return Settings(
        poll_seconds=int(cfg.get("poll_seconds", 120)),
        currencies=list(cfg.get("currencies", [])),
        global_keywords=[k.lower() for k in (cfg.get("global_keywords", []) or [])],
        currency_keywords={
            str(ccy): [k.lower() for k in kws]
            for ccy, kws in (cfg.get("currency_keywords", {}) or {}).items()
        },
        publisher=PublisherSettings(
            type=str(publisher.get("type", "console")),
            file_path=publisher.get("file_path"),
        ),
        storage=StorageSettings(sqlite_path=str(storage.get("sqlite_path", "out/news_automator.sqlite3"))),
        bloomberg=BloombergSettings(
            storage_state_path=str(bloomberg.get("storage_state_path", ".playwright/storage_state.json")),
            headless=bool(bloomberg.get("headless", True)),
            user_agent=bloomberg.get("user_agent"),
        ),
        sources=list((src.get("trusted_sources", []) or [])),
    )
