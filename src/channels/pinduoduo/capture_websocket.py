"""拼多多 WebSocket 独立捕获（不依赖 Playwright）

适用于已有 WebSocket 连接信息的场景，
或者通过其他方式（如 mitmproxy）获取到 WebSocket 地址后直接连接。
"""
from __future__ import annotations

import asyncio
import json
from typing import Any, Callable, Coroutine

from loguru import logger

MessageCallback = Callable[[dict[str, Any]], Coroutine[Any, Any, None]]


class PddWebSocketCapture:
    """直接连接拼多多 WebSocket 捕获消息"""

    def __init__(self, ws_url: str, headers: dict[str, str] | None = None) -> None:
        self.ws_url = ws_url
        self.headers = headers or {}
        self._callback: MessageCallback | None = None
        self._running = False
        self._ws: Any = None

    def on_message(self, callback: MessageCallback) -> None:
        self._callback = callback

    async def start(self) -> None:
        """连接 WebSocket 并开始监听"""
        import websockets

        self._running = True
        logger.info(f"[PDD-WS] Connecting to {self.ws_url}")

        while self._running:
            try:
                async with websockets.connect(
                    self.ws_url,
                    extra_headers=self.headers,
                    ping_interval=30,
                    ping_timeout=10,
                ) as ws:
                    self._ws = ws
                    logger.info("[PDD-WS] Connected")
                    async for message in ws:
                        if not self._running:
                            break
                        await self._handle_message(message)
            except Exception as e:
                if self._running:
                    logger.warning(f"[PDD-WS] Connection lost: {e}, reconnecting in 5s...")
                    await asyncio.sleep(5)

    async def stop(self) -> None:
        self._running = False
        if self._ws:
            await self._ws.close()
        logger.info("[PDD-WS] Stopped")

    async def _handle_message(self, raw: str | bytes) -> None:
        try:
            if isinstance(raw, bytes):
                raw = raw.decode("utf-8", errors="ignore")
            data = json.loads(raw)
            if self._callback:
                await self._callback({"data": data, "source": "websocket"})
        except json.JSONDecodeError:
            pass
        except Exception as e:
            logger.error(f"[PDD-WS] Handle message error: {e}")
