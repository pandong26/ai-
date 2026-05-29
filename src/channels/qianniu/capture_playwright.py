"""千牛 Playwright 消息捕获"""
from __future__ import annotations

import asyncio
from typing import Any, Callable, Coroutine

from loguru import logger

MessageCallback = Callable[[dict[str, Any]], Coroutine[Any, Any, None]]


class QianniuPlaywrightCapture:
    """通过 Playwright 捕获千牛网页版消息

    适用于千牛网页版工作台或内嵌 WebView 场景。
    支持 WebSocket 监听和 DOM 轮询两种模式。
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

        # 启动 DOM 轮询作为备用
        self._poll_task = asyncio.create_task(self._poll_dom())
        logger.info("[QN] Playwright capture started")

    async def stop(self) -> None:
        self._running = False
        if self._poll_task:
            self._poll_task.cancel()
        if self._context:
            await self._context.close()
        logger.info("[QN] Playwright capture stopped")

    def _on_websocket(self, ws: Any) -> None:
        """监听 WebSocket 消息"""
        logger.info(f"[QN] WebSocket connected: {ws.url}")
        ws.on("framereceived", lambda payload: self._handle_ws_frame(payload))

    def _handle_ws_frame(self, payload: str | bytes) -> None:
        try:
            import json
            if isinstance(payload, bytes):
                payload = payload.decode("utf-8", errors="ignore")
            data = json.loads(payload)
            if self._is_message(data):
                asyncio.create_task(self._dispatch(data))
        except Exception:
            pass

    def _is_message(self, data: dict[str, Any]) -> bool:
        """判断是否为客服消息"""
        if isinstance(data, dict):
            keys = set(data.keys())
            if {"msgId", "content"} & keys or {"msg_id", "text"} & keys:
                return True
        return False

    async def _poll_dom(self) -> None:
        """DOM 轮询：检测未读会话和新消息"""
        while self._running:
            try:
                await asyncio.sleep(2)
                if not self._page:
                    continue

                # 检测未读消息标记
                unread = await self._page.query_selector_all(
                    ".unread-badge, .msg-unread, [data-unread]"
                )
                if unread:
                    for item in unread:
                        try:
                            text = await item.text_content()
                            if text:
                                await self._dispatch({
                                    "source": "dom_poll",
                                    "content": text.strip(),
                                })
                        except Exception:
                            pass
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.debug(f"[QN] DOM poll error: {e}")

    async def _dispatch(self, data: dict[str, Any]) -> None:
        if self._callback:
            try:
                await self._callback(data)
            except Exception as e:
                logger.error(f"[QN] Callback error: {e}")

    def get_page(self) -> Any:
        return self._page
