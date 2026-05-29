"""Clicknium 适配器

需要预先安装 clicknium 并录制界面元素定位器。
"""
from __future__ import annotations

import os
from datetime import datetime
from typing import Any

from loguru import logger

from .base import BaseRpaAdapter


class ClickniumAdapter(BaseRpaAdapter):
    """Clicknium RPA 适配器"""

    def __init__(
        self,
        screenshots_dir: str = "./screenshots",
        locator_prefix: str = "aliworkbench",
    ) -> None:
        self.screenshots_dir = screenshots_dir
        self.locator_prefix = locator_prefix
        self._cc: Any = None
        self._locator: Any = None

    async def initialize(self) -> bool:
        """初始化 Clicknium"""
        try:
            from clicknium import clicknium as cc, locator
            self._cc = cc
            self._locator = locator
            os.makedirs(self.screenshots_dir, exist_ok=True)
            return True
        except ImportError:
            logger.error("clicknium not installed")
            return False

    async def detect_new_message(self) -> tuple[bool, str | None]:
        try:
            loc = getattr(self._locator, self.locator_prefix)
            if self._cc.is_existing(loc.new_message):
                customer_elem = loc.current_user
                customer_id = customer_elem.get_text() if customer_elem else None
                return True, customer_id
            return False, None
        except Exception as e:
            logger.debug(f"Detect new message error: {e}")
            return False, None

    async def capture_chat(self, customer_id: str) -> str | None:
        try:
            loc = getattr(self._locator, self.locator_prefix)
            if self._cc.is_existing(loc.chat_window):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = os.path.join(
                    self.screenshots_dir, f"{customer_id}_{timestamp}.png"
                )
                loc.chat_window.save_to_image(filename)
                return filename
            return None
        except Exception as e:
            logger.error(f"Capture chat error: {e}")
            return None

    async def send_text(self, text: str) -> bool:
        try:
            import pyperclip
            loc = getattr(self._locator, self.locator_prefix)

            if self._cc.is_existing(loc.reply_text):
                pyperclip.copy(text)
                loc.reply_text.click()
                loc.reply_text.send_hotkey("^v")

                if self._cc.is_existing(loc.button_send):
                    loc.button_send.click()
                    return True
            return False
        except Exception as e:
            logger.error(f"Send text error: {e}")
            return False

    async def click_transfer_button(self) -> bool:
        try:
            loc = getattr(self._locator, self.locator_prefix)
            if self._cc.is_existing(loc.button_transfer):
                loc.button_transfer.click()
                return True
            return False
        except Exception as e:
            logger.error(f"Click transfer error: {e}")
            return False

    async def click_customer(self, customer_id: str) -> bool:
        try:
            loc = getattr(self._locator, self.locator_prefix)
            loc.new_message.click()
            return True
        except Exception as e:
            logger.error(f"Click customer error: {e}")
            return False
