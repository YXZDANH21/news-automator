from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict


class Publisher(ABC):
    @abstractmethod
    def publish(self, message: str, url: str, metadata: Dict[str, str]) -> None:
        raise NotImplementedError
