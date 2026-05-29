"""拼多多 Playwright 消息捕获"""
from __future__ import annotations

import asyncio
from typing import Any, Callable, Coroutine

from loguru import logger

MessageCallback = Callable[[dict[str, Any]], Coroutine[Any, Any, None]]


class PddPlaywrightCapture:
    """通过 Playwright CDP 监听 WebSocket 捕获拼多多消息

    使用持久化用户目录，让用户自己登录拼多多商家后台。
    通过 CDP 监听 WebSocket frame received/sent，
    解析含有 titan 或客服消息结构的 payload。
    """

    def __init__(
        self,
        user_data_dir: str,
        login_url: str = "https://mms.pinduoduo.com/chat-merchant/index.html",
    ) -> None:
        self.user_data_dir = user_data_dir
        self.login_url = login_url
        self._page: Any = None
        self._browser: Any = None
        self._context: Any = None
        self._callback: MessageCallback | None = None
        self._running = False

    def on_message(self, callback: MessageCallback) -> None:
        """设置消息回调"""
        self._callback = callback

    async def start(self) -> None:
        """启动浏览器并开始监听"""
        from playwright.async_api import async_playwright

        self._running = True
        pw = await async_playwright().start()

        # 使用持久化用户目录（用户需先手动登录）
        self._context = await pw.chromium.launch_persistent_context(
            self.user_data_dir,
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
        )

        self._page = self._context.pages[0] if self._context.pages else await self._context.new_page()

        # 监听 WebSocket
        self._page.on("websocket", self._on_websocket)

        # 导航到商家后台聊天页
        await self._page.goto(self.login_url, wait_until="domcontentloaded")
        logger.info(f"[PDD] Browser started, navigating to {self.login_url}")

    async def stop(self) -> None:
        """停止捕获"""
        self._running = False
        if self._context:
            await self._context.close()
        logger.info("[PDD] Capture stopped")

    def _on_websocket(self, ws: Any) -> None:
        """WebSocket 连接建立时的回调"""
        logger.info(f"[PDD] WebSocket connected: {ws.url}")

        ws.on("framereceived", lambda payload: self._handle_frame(payload, "received"))
        ws.on("framesent", lambda payload: self._handle_frame(payload, "sent"))

    def _handle_frame(self, payload: str | bytes, direction: str) -> None:
        """处理 WebSocket frame"""
        try:
            import json
            if isinstance(payload, bytes):
                payload = payload.decode("utf-8", errors="ignore")

            # 尝试解析 JSON
            try:
                data = json.loads(payload)
            except json.JSONDecodeError:
                return

            # 检查是否包含 titan 或消息相关字段
            if self._is_customer_message(data):
                asyncio.create_task(self._dispatch(data, direction))
        except Exception:
            pass

    def _is_customer_message(self, data: dict[str, Any]) -> bool:
        """判断是否为客户消息"""
        # 检查 titan 标识
        data_str = str(data)
        if "titan" in data_str.lower():
            return True
        # 检查常见消息字段
        if isinstance(data, dict):
            if any(k in data for k in ("msgId", "msg_id", "contentType", "content_type")):
                return True
            if "data" in data and isinstance(data["data"], dict):
                d = data["data"]
                if any(k in d for k in ("msgId", "msg_id", "fromId", "from_id")):
                    return True
        return False

    async def _dispatch(self, data: dict[str, Any], direction: str) -> None:
        """分发消息到回调"""
        if self._callback:
            try:
                await self._callback({"data": data, "direction": direction})
            except Exception as e:
                logger.error(f"[PDD] Callback error: {e}")

    def get_page(self) -> Any:
        """获取当前页面（用于 sender）"""
        return self._page
