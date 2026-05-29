"""浏览器会话管理"""
from __future__ import annotations

import os
from typing import Any

from loguru import logger


class BrowserSession:
    """浏览器会话管理

    管理 Playwright 持久化浏览器上下文。
    """

    def __init__(self, user_data_dir: str, headless: bool = False) -> None:
        self.user_data_dir = user_data_dir
        self.headless = headless
        self._playwright: Any = None
        self._context: Any = None
        self._page: Any = None

    async def launch(self, url: str = "") -> Any:
        """启动浏览器"""
        from playwright.async_api import async_playwright

        os.makedirs(self.user_data_dir, exist_ok=True)

        self._playwright = await async_playwright().start()
        self._context = await self._playwright.chromium.launch_persistent_context(
            self.user_data_dir,
            headless=self.headless,
            args=["--disable-blink-features=AutomationControlled"],
        )
        self._page = (
            self._context.pages[0]
            if self._context.pages
            else await self._context.new_page()
        )

        if url:
            await self._page.goto(url, wait_until="domcontentloaded")

        logger.info(f"Browser launched, data_dir={self.user_data_dir}")
        return self._page

    async def close(self) -> None:
        if self._context:
            await self._context.close()
        if self._playwright:
            await self._playwright.stop()
        logger.info("Browser closed")

    @property
    def page(self) -> Any:
        return self._page
