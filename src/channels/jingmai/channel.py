"""京麦渠道主模块"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ...core.enums import CaptureMode, PlatformType
from ...core.models import CustomerMessage, SendResult
from ..base import BaseChannel
from .capture_playwright import JingmaiPlaywrightCapture
from .parser import parse_dom_message, parse_playwright_message
from .sender import JingmaiSender


class JingmaiChannel(BaseChannel):
    """京麦渠道适配器

    捕获模式：
    - PLAYWRIGHT: 京麦客服网页版，WebSocket + DOM 轮询

    发送模式：
    - 页面自动化
    """

    platform = PlatformType.JINGMAI

    def __init__(
        self,
        user_data_dir: str = "./data/browser_profiles/jingmai",
        login_url: str = "",
        capture_mode: CaptureMode = CaptureMode.PLAYWRIGHT,
        on_message_callback: Any = None,
    ) -> None:
        self.user_data_dir = user_data_dir
        self.login_url = login_url
        self.capture_mode = capture_mode
        self._on_message = on_message_callback
        self._capture: JingmaiPlaywrightCapture | None = None
        self._sender: JingmaiSender | None = None

    async def start(self) -> None:
        logger.info(f"[JM] Starting channel with mode: {self.capture_mode}")

        if self.capture_mode == CaptureMode.PLAYWRIGHT:
            self._capture = JingmaiPlaywrightCapture(
                user_data_dir=self.user_data_dir,
                login_url=self.login_url,
            )
            self._capture.on_message(self._handle_raw_message)
            await self._capture.start()
            self._sender = JingmaiSender(page=self._capture.get_page())
        else:
            logger.warning(f"[JM] Unsupported capture mode: {self.capture_mode}")

    async def stop(self) -> None:
        if self._capture:
            await self._capture.stop()
        logger.info("[JM] Channel stopped")

    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        if self._sender:
            return await self._sender.send_text(conversation_id, text, **kwargs)
        return SendResult(success=False, error="Sender 未初始化")

    async def parse_event(self, raw_event: dict[str, Any]) -> CustomerMessage | None:
        source = raw_event.get("source", "ws")
        if source == "dom":
            return parse_dom_message(raw_event)
        return parse_playwright_message(raw_event)

    async def _handle_raw_message(self, raw: dict[str, Any]) -> None:
        msg = await self.parse_event(raw)
        if msg and self._on_message:
            await self._on_message(msg)
