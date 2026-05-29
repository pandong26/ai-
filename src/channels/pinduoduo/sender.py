"""拼多多消息发送器"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ...core.models import SendResult


class PddSender:
    """拼多多消息发送器

    第一版使用页面自动化（定位聊天输入框 + 发送按钮）。
    后续可扩展 HTTP API sender。
    """

    def __init__(self, page: Any | None = None) -> None:
        self._page = page

    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        """通过页面自动化发送文本消息"""
        if not self._page:
            return SendResult(success=False, error="浏览器页面未初始化")

        try:
            # 定位聊天输入框
            input_selector = "textarea.chat-input, #replyTextarea, .msg-input textarea"
            await self._page.wait_for_selector(input_selector, timeout=5000)
            await self._page.fill(input_selector, text)

            # 点击发送按钮
            send_selector = ".send-btn, button.send, .chat-send-btn"
            await self._page.click(send_selector)

            logger.info(f"[PDD] Sent text to {conversation_id}: {text[:50]}...")
            return SendResult(success=True)
        except Exception as e:
            logger.error(f"[PDD] Send failed: {e}")
            return SendResult(success=False, error=str(e))

    async def send_image(
        self, conversation_id: str, image_path_or_url: str, **kwargs: Any
    ) -> SendResult:
        """发送图片（预留接口）"""
        return SendResult(success=False, error="拼多多图片发送暂未实现")

    async def transfer_to_human(
        self, conversation_id: str, reason: str | None = None, **kwargs: Any
    ) -> SendResult:
        """转人工（预留接口）"""
        return SendResult(success=False, error="拼多多转人工暂未实现")
