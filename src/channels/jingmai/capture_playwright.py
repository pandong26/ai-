"""京麦 Playwright 消息捕获"""
from __future__ import annotations

import asyncio
from typing import Any, Callable, Coroutine

from loguru import logger

MessageCallback = Callable[[dict[str, Any]], Coroutine[Any, Any, None]]


class JingmaiPlaywrightCapture:
    """通过 Playwright 捕获京麦客服网页版消息

    策略：
    1. 优先监听 WebSocket 消息
    2. 如果 WebSocket 无法稳定解析，退回 DOM 轮询
    """

    def __init__(
        self,
        user_data_dir: str,
        login_url: str = "",
    ) -> None:
        self.user_data_dir = user_data_dir
        self.login_url = login_url
        self._page: Any = None
        self._context: Any = None
        self._callback: MessageCallback | None = None
        self._running = False
        self._poll_task: asyncio.Task | None = None

    def on_message(self, callback: MessageCallback) -> None:
        self._callback = callback

    async def start(self) -> None:
        from playwright.async_api import async_playwright

        self._running = True
        pw = await async_playwright().start()

        self._context = await pw.chromium.launch_persistent_context(
            self.user_data_dir,
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
        )

        self._page = self._context.pages[0] if self._context.pages else await self._context.new_page()

        # 监听 WebSocket
        self._page.on("websocket", self._on_websocket)

        if self.login_url:
            await self._page.goto(self.login_url, wait_until="domcontentloaded")

        # DOM 轮询作为备用
        self._poll_task = asyncio.create_task(self._poll_dom())
        logger.info("[JM] Playwright capture started")

    async def stop(self) -> None:
        self._running = False
        if self._poll_task:
            self._poll_task.cancel()
        if self._context:
            await self._context.close()
        logger.info("[JM] Playwright capture stopped")

    def _on_websocket(self, ws: Any) -> None:
        logger.info(f"[JM] WebSocket connected: {ws.url}")
        ws.on("framereceived", lambda payload: self._handle_frame(payload, "ws"))

    def _handle_frame(self, payload: str | bytes, source: str) -> None:
        try:
            import json
            if isinstance(payload, bytes):
                payload = payload.decode("utf-8", errors="ignore")
            data = json.loads(payload)
            if self._is_message(data):
                asyncio.create_task(self._dispatch({"data": data, "source": source}))
        except Exception:
            pass

    def _is_message(self, data: dict[str, Any]) -> bool:
        """判断是否为客服消息"""
        if isinstance(data, dict):
            keys = set(data.keys())
            message_keys = {"msgId", "msg_id", "content", "text", "body", "buyerNick"}
            if keys & message_keys:
                return True
            if "data" in data and isinstance(data["data"], dict):
                return bool(set(data["data"].keys()) & message_keys)
        return False

    async def _poll_dom(self) -> None:
        """DOM 轮询备用方案"""
        last_content = ""
        while self._running:
            try:
                await asyncio.sleep(2)
                if not self._page:
                    continue

                # 尝试读取最新消息
                msg_elements = await self._page.query_selector_all(
                    ".message-content, .msg-text, .chat-message .text"
                )
                if msg_elements:
                    latest = msg_elements[-1]
                    content = await latest.text_content()
                    if content and content.strip() != last_content:
                        last_content = content.strip()
                        await self._dispatch({
                            "content": last_content,
                            "source": "dom",
                        })
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.debug(f"[JM] DOM poll error: {e}")

    async def _dispatch(self, data: dict[str, Any]) -> None:
        if self._callback:
            try:
                await self._callback(data)
            except Exception as e:
                logger.error(f"[JM] Callback error: {e}")

    def get_page(self) -> Any:
        return self._page
