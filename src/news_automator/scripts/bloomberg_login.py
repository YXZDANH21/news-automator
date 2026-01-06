from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright


DEFAULT_URL = "https://www.bloomberg.com/economics/central-banks"
DEFAULT_OUT = ".playwright/storage_state.json"


def main() -> None:
    out_path = Path(DEFAULT_OUT)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.goto(DEFAULT_URL, wait_until="domcontentloaded", timeout=60_000)

        print("\nA browser window has opened.")
        print("1) Log in to Bloomberg normally (you can navigate if needed).")
        print("2) Confirm you can open a full article (not paywalled).")
        input("\nWhen you're fully logged in, press ENTER here to save the session...\n")

        context.storage_state(path=str(out_path))
        print(f"Saved storage state to: {out_path}")

        browser.close()


if __name__ == "__main__":
    main()
