"""千牛渠道主模块"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ...core.enums import CaptureMode, PlatformType
from ...core.models import CustomerMessage, SendResult
from ..base import BaseChannel
from .capture_playwright import QianniuPlaywrightCapture
from .capture_rpa import QianniuRpaCapture
from .parser import parse_playwright_message, parse_rpa_screenshot_text
from .sender import QianniuSender


class QianniuChannel(BaseChannel):
    """千牛渠道适配器

    捕获模式：
    - PLAYWRIGHT: 网页版千牛/工作台，WebSocket + DOM 轮询
    - RPA_SCREENSHOT: 千牛 Windows 客户端，Clicknium 截图 + AI 识别

    发送模式：
    - Playwright 页面自动化
    - RPA 模拟键盘输入
    """

    platform = PlatformType.QIANNIU

    def __init__(
        self,
        user_data_dir: str = "./data/browser_profiles/qianniu",
        login_url: str = "",
        capture_mode: CaptureMode = CaptureMode.RPA_SCREENSHOT,
        on_message_callback: Any = None,
        screenshots_dir: str = "./screenshots",
    ) -> None:
        self.user_data_dir = user_data_dir
        self.login_url = login_url
        self.capture_mode = capture_mode
        self._on_message = on_message_callback
        self._screenshots_dir = screenshots_dir
        self._playwright_capture: QianniuPlaywrightCapture | None = None
        self._rpa_capture: QianniuRpaCapture | None = None
        self._sender: QianniuSender | None = None

    async def start(self) -> None:
        logger.info(f"[QN] Starting channel with mode: {self.capture_mode}")

        if self.capture_mode == CaptureMode.PLAYWRIGHT:
            self._playwright_capture = QianniuPlaywrightCapture(
                user_data_dir=self.user_data_dir,
                login_url=self.login_url,
            )
            self._playwright_capture.on_message(self._handle_playwright_message)
            await self._playwright_capture.start()
            self._sender = QianniuSender(page=self._playwright_capture.get_page())

        elif self.capture_mode == CaptureMode.RPA_SCREENSHOT:
            self._rpa_capture = QianniuRpaCapture(
                screenshots_dir=self._screenshots_dir,
            )
            self._rpa_capture.on_message(self._handle_rpa_message)
            await self._rpa_capture.start()
            self._sender = QianniuSender()  # RPA 发送由 sender 内部处理
        else:
            logger.warning(f"[QN] Unsupported capture mode: {self.capture_mode}")

    async def stop(self) -> None:
        if self._playwright_capture:
            await self._playwright_capture.stop()
        if self._rpa_capture:
            await self._rpa_capture.stop()
        logger.info("[QN] Channel stopped")

    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        if self._sender:
            return await self._sender.send_text(conversation_id, text, **kwargs)
        return SendResult(success=False, error="Sender 未初始化")

    async def transfer_to_human(
        self, conversation_id: str, reason: str | None = None, **kwargs: Any
    ) -> SendResult:
        if self._sender:
            return await self._sender.transfer_to_human(conversation_id, reason, **kwargs)
        return SendResult(success=False, error="Sender 未初始化")

    async def parse_event(self, raw_event: dict[str, Any]) -> CustomerMessage | None:
        source = raw_event.get("source", "")
        if source == "rpa_screenshot":
            return parse_rpa_screenshot_text(raw_event)
        return parse_playwright_message(raw_event)

    async def _handle_playwright_message(self, raw: dict[str, Any]) -> None:
        msg = await self.parse_event(raw)
        if msg and self._on_message:
            await self._on_message(msg)

    async def _handle_rpa_message(self, raw: dict[str, Any]) -> None:
        """RPA 消息需要先经过 Vision AI 提取文本，这里先传递原始数据"""
        if self._on_message:
            # RPA 消息包含截图路径，需要 AI 层处理
            # 传递特殊标记，让 dispatcher 知道需要 vision 处理
            msg = await self.parse_event(raw)
            if msg:
                msg.raw["needs_vision"] = True
                msg.raw["screenshot_path"] = raw.get("screenshot_path")
                await self._on_message(msg)
