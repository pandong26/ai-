"""事件系统"""
from __future__ import annotations

import asyncio
from typing import Any, Callable, Coroutine

from loguru import logger

from .models import CustomerMessage, BotReply

# 事件回调类型
EventHandler = Callable[..., Coroutine[Any, Any, None]]


class EventBus:
    """简单的异步事件总线"""

    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = {}

    def on(self, event: str, handler: EventHandler) -> None:
        self._handlers.setdefault(event, []).append(handler)

    def off(self, event: str, handler: EventHandler) -> None:
        if event in self._handlers:
            self._handlers[event] = [h for h in self._handlers[event] if h is not handler]

    async def emit(self, event: str, **kwargs: Any) -> None:
        for handler in self._handlers.get(event, []):
            try:
                await handler(**kwargs)
            except Exception:
                logger.exception(f"Event handler error: event={event}")


# 全局事件总线
event_bus = EventBus()

# 预定义事件名
EVENT_MESSAGE_RECEIVED = "message.received"
EVENT_MESSAGE_PROCESSED = "message.processed"
EVENT_REPLY_SENT = "reply.sent"
EVENT_TRANSFER_HUMAN = "transfer.human"
