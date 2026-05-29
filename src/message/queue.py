"""异步消息队列"""
from __future__ import annotations

import asyncio
from typing import Any

from loguru import logger

from ..core.models import CustomerMessage


class MessageQueue:
    """异步消息队列

    用于解耦消息捕获和消息处理。
    支持多生产者、单消费者模式。
    """

    def __init__(self, maxsize: int = 1000) -> None:
        self._queue: asyncio.Queue[CustomerMessage] = asyncio.Queue(maxsize=maxsize)
        self._processing = False

    async def put(self, message: CustomerMessage) -> None:
        """放入消息"""
        try:
            await asyncio.wait_for(self._queue.put(message), timeout=5.0)
            logger.debug(f"Message queued: {message.id}")
        except asyncio.TimeoutError:
            logger.warning(f"Queue full, dropping message: {message.id}")

    async def get(self) -> CustomerMessage:
        """获取消息（阻塞）"""
        return await self._queue.get()

    def task_done(self) -> None:
        """标记消息处理完成"""
        self._queue.task_done()

    @property
    def qsize(self) -> int:
        return self._queue.qsize()

    @property
    def is_empty(self) -> bool:
        return self._queue.empty()
