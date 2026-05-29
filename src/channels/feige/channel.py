"""飞鸽渠道主模块"""
from __future__ import annotations

import asyncio
from typing import Any

from loguru import logger

from ...core.enums import CaptureMode, PlatformType
from ...core.models import CustomerMessage, SendResult
from ..base import BaseChannel
from .api_client import FeigeApiClient
from .parser import parse_api_message, parse_webhook_event
from .sender import FeigeSender


class FeigeChannel(BaseChannel):
    """飞鸽/抖店渠道适配器

    优先使用抖店开放平台官方 API。
    如果没有真实 API Key，使用 mock 模式。

    捕获模式：
    - OFFICIAL_API: 通过开放平台 API 轮询或 Webhook 接收消息
    """

    platform = PlatformType.FEIGE

    def __init__(
        self,
        app_key: str = "",
        app_secret: str = "",
        mock: bool = True,
        poll_interval: float = 5.0,
        on_message_callback: Any = None,
    ) -> None:
        self._api = FeigeApiClient(
            app_key=app_key,
            app_secret=app_secret,
            mock=mock,
        )
        self._sender = FeigeSender(self._api)
        self._poll_interval = poll_interval
        self._on_message = on_message_callback
        self._running = False
        self._poll_task: asyncio.Task | None = None

    async def start(self) -> None:
        self._running = True
        logger.info("[Feige] Starting channel (official API mode)")

        # 启动消息轮询
        self._poll_task = asyncio.create_task(self._poll_messages())

    async def stop(self) -> None:
        self._running = False
        if self._poll_task:
            self._poll_task.cancel()
        await self._api.close()
        logger.info("[Feige] Channel stopped")

    async def health_check(self) -> bool:
        try:
            result = await self._api.get_conversations(limit=1)
            return result.get("err_no", -1) == 0
        except Exception:
            return False

    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        return await self._sender.send_text(conversation_id, text, **kwargs)

    async def send_image(
        self, conversation_id: str, image_path_or_url: str, **kwargs: Any
    ) -> SendResult:
        return await self._sender.send_image(conversation_id, image_path_or_url, **kwargs)

    async def transfer_to_human(
        self, conversation_id: str, reason: str | None = None, **kwargs: Any
    ) -> SendResult:
        return await self._sender.transfer_to_human(conversation_id, reason, **kwargs)

    async def parse_event(self, raw_event: dict[str, Any]) -> CustomerMessage | None:
        # 优先尝试 Webhook 事件格式
        msg = parse_webhook_event(raw_event)
        if msg:
            return msg
        # 回退到 API 消息格式
        return parse_api_message(raw_event)

    async def _poll_messages(self) -> None:
        """轮询获取新消息"""
        known_ids: set[str] = set()
        while self._running:
            try:
                result = await self._api.get_conversations()
                conversations = result.get("data", {}).get("conversations", [])

                for conv in conversations:
                    conv_id = conv.get("conversation_id") or conv.get("id", "")
                    if not conv_id:
                        continue

                    msg_result = await self._api.get_messages(conv_id)
                    messages = msg_result.get("data", {}).get("messages", [])

                    for msg_data in messages:
                        msg_id = str(msg_data.get("msg_id", ""))
                        if msg_id and msg_id not in known_ids:
                            known_ids.add(msg_id)
                            msg = await self.parse_event(msg_data)
                            if msg and self._on_message:
                                await self._on_message(msg)

                await asyncio.sleep(self._poll_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"[Feige] Poll error: {e}")
                await asyncio.sleep(self._poll_interval)
