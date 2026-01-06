from __future__ import annotations

import sys

from news_automator.config import load_settings
from news_automator.pipeline.scheduler import run_forever


def main() -> None:
    try:
        settings = load_settings()
        run_forever(settings)
    except KeyboardInterrupt:
        print("\nStopped (Ctrl+C).")
        raise SystemExit(0)
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        raise SystemExit(1)
