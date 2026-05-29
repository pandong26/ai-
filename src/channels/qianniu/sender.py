"""千牛消息发送器"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ...core.models import SendResult


class QianniuSender:
    """千牛消息发送器

    支持两种模式：
    1. Playwright 模式：通过页面自动化发送
    2. RPA 模式：通过 Clicknium 模拟键盘输入发送
    """

    def __init__(self, page: Any = None, rpa_adapter: Any = None) -> None:
        self._page = page
        self._rpa = rpa_adapter

    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        """发送文本消息"""
        if self._rpa:
            return await self._send_via_rpa(text)
        elif self._page:
            return await self._send_via_playwright(text)
        return SendResult(success=False, error="发送器未初始化")

    async def _send_via_playwright(self, text: str) -> SendResult:
        """通过 Playwright 页面自动化发送"""
        try:
            input_selector = "textarea.reply-input, #replyTextarea, .chat-input"
            await self._page.wait_for_selector(input_selector, timeout=5000)
            await self._page.fill(input_selector, text)

            send_selector = ".send-btn, button.send"
            await self._page.click(send_selector)

            logger.info(f"[QN] Sent via playwright: {text[:50]}...")
            return SendResult(success=True)
        except Exception as e:
            logger.error(f"[QN] Playwright send failed: {e}")
            return SendResult(success=False, error=str(e))

    async def _send_via_rpa(self, text: str) -> SendResult:
        """通过 RPA（Clicknium）发送"""
        try:
            if self._rpa:
                success = await self._rpa.send_text(text)
                return SendResult(success=success)
            return SendResult(success=False, error="RPA adapter 未初始化")
        except Exception as e:
            logger.error(f"[QN] RPA send failed: {e}")
            return SendResult(success=False, error=str(e))

    async def transfer_to_human(
        self, conversation_id: str, reason: str | None = None, **kwargs: Any
    ) -> SendResult:
        """转人工"""
        try:
            if self._rpa:
                success = await self._rpa.click_transfer_button()
                return SendResult(success=success)
            return SendResult(success=False, error="转人工需要 RPA 模式")
        except Exception as e:
            return SendResult(success=False, error=str(e))
