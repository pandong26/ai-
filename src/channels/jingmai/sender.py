"""京麦消息发送器"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ...core.models import SendResult


class JingmaiSender:
    """京麦消息发送器

    通过 Playwright 页面自动化发送消息到京东客服网页版。
    """

    def __init__(self, page: Any = None) -> None:
        self._page = page

    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        if not self._page:
            return SendResult(success=False, error="浏览器页面未初始化")

        try:
            # 京麦客服网页版输入框选择器（需要根据实际页面调整）
            input_selectors = [
                "textarea.chat-input",
                ".reply-editor textarea",
                "#replyContent",
                ".msg-input",
            ]

            for selector in input_selectors:
                try:
                    await self._page.wait_for_selector(selector, timeout=3000)
                    await self._page.fill(selector, text)
                    break
                except Exception:
                    continue
            else:
                return SendResult(success=False, error="未找到输入框")

            # 发送按钮选择器
            send_selectors = [
                ".send-btn",
                "button.send",
                ".btn-send",
                "[data-action='send']",
            ]

            for selector in send_selectors:
                try:
                    await self._page.click(selector)
                    logger.info(f"[JM] Sent text: {text[:50]}...")
                    return SendResult(success=True)
                except Exception:
                    continue

            # 尝试回车发送
            await self._page.keyboard.press("Enter")
            logger.info(f"[JM] Sent via Enter: {text[:50]}...")
            return SendResult(success=True)

        except Exception as e:
            logger.error(f"[JM] Send failed: {e}")
            return SendResult(success=False, error=str(e))

    async def send_image(
        self, conversation_id: str, image_path_or_url: str, **kwargs: Any
    ) -> SendResult:
        return SendResult(success=False, error="京麦图片发送暂未实现")

    async def transfer_to_human(
        self, conversation_id: str, reason: str | None = None, **kwargs: Any
    ) -> SendResult:
        return SendResult(success=False, error="京麦转人工暂未实现")
