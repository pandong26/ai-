"""拼多多渠道主模块"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ...core.enums import CaptureMode, PlatformType
from ...core.models import CustomerMessage, SendResult
from ..base import BaseChannel
from .capture_playwright import PddPlaywrightCapture
from .parser import parse_titan_message
from .sender import PddSender


class PinduoduoChannel(BaseChannel):
    """拼多多渠道适配器

    捕获模式：
    - PLAYWRIGHT: 使用 Playwright 持久化浏览器，CDP 监听 WebSocket
    - WEBVIEW_JS: 预留，用于 QWebEngine 注入

    发送模式：
    - 页面自动化（默认）
    - HTTP API（预留）
    """

    platform = PlatformType.PINDUODUO

    def __init__(
        self,
        user_data_dir: str = "./data/browser_profiles/pinduoduo",
        login_url: str = "https://mms.pinduoduo.com/chat-merchant/index.html",
        capture_mode: CaptureMode = CaptureMode.PLAYWRIGHT,
        on_message_callback: Any = None,
    ) -> None:
        self.user_data_dir = user_data_dir
        self.login_url = login_url
        self.capture_mode = capture_mode
        self._on_message = on_message_callback
        self._capture: PddPlaywrightCapture | None = None
        self._sender: PddSender | None = None

    async def start(self) -> None:
        """启动拼多多渠道"""
        logger.info("[PDD] Starting channel...")

        if self.capture_mode == CaptureMode.PLAYWRIGHT:
            self._capture = PddPlaywrightCapture(
                user_data_dir=self.user_data_dir,
                login_url=self.login_url,
            )
            self._capture.on_message(self._handle_raw_message)
            await self._capture.start()
            self._sender = PddSender(page=self._capture.get_page())
        else:
            logger.warning(f"[PDD] Unsupported capture mode: {self.capture_mode}")

    async def stop(self) -> None:
        if self._capture:
            await self._capture.stop()
        logger.info("[PDD] Channel stopped")

    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        if self._sender:
            return await self._sender.send_text(conversation_id, text, **kwargs)
        return SendResult(success=False, error="Sender 未初始化")

    async def send_image(
        self, conversation_id: str, image_path_or_url: str, **kwargs: Any
    ) -> SendResult:
        if self._sender:
            return await self._sender.send_image(conversation_id, image_path_or_url, **kwargs)
        return SendResult(success=False, error="Sender 未初始化")

    async def parse_event(self, raw_event: dict[str, Any]) -> CustomerMessage | None:
        return parse_titan_message(raw_event)

    async def _handle_raw_message(self, raw: dict[str, Any]) -> None:
        """处理原始 WebSocket 消息"""
        msg = await self.parse_event(raw)
        if msg and self._on_message:
            await self._on_message(msg)
