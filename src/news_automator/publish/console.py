from __future__ import annotations

from typing import Dict

from news_automator.publish.base import Publisher


class ConsolePublisher(Publisher):
    def publish(self, message: str, url: str, metadata: Dict[str, str]) -> None:
        print("\n" + "=" * 90)
        print(message)
        print(url)
        if metadata:
            print(f"metadata: {metadata}")
        print("=" * 90)