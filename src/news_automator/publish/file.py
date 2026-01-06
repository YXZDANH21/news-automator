from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from news_automator.publish.base import Publisher


class FilePublisher(Publisher):
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def publish(self, message: str, url: str, metadata: Dict[str, str]) -> None:
        rec = {"message": message, "url": url, "metadata": metadata}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")