from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from playwright.sync_api import Browser, Page, Playwright, sync_playwright


@dataclass
class PlaywrightContext:
    playwright: Playwright
    browser: Browser
    page: Page


class PlaywrightSession:
    def __init__(self, storage_state_path: str, headless: bool = True, user_agent: Optional[str] = None) -> None:
        self.storage_state_path = storage_state_path
        self.headless = headless
        self.user_agent = user_agent
        self._ctx: PlaywrightContext | None = None

    def start(self) -> PlaywrightContext:
        if self._ctx:
            return self._ctx
        pw = sync_playwright().start()
        browser = pw.chromium.launch(headless=self.headless)
        context = browser.new_context(storage_state=self.storage_state_path, user_agent=self.user_agent)
        page = context.new_page()
        self._ctx = PlaywrightContext(playwright=pw, browser=browser, page=page)
        return self._ctx

    def stop(self) -> None:
        if not self._ctx:
            return
        try:
            # close browser before stopping playwright
            self._ctx.browser.close()
        except Exception:
            pass
        try:
            self._ctx.playwright.stop()
        except Exception:
            pass
        self._ctx = None
