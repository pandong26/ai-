"""消息分发器"""
from __future__ import annotations

import asyncio
from typing import Any

from loguru import logger

from ..channels.base import BaseChannel
from ..core.enums import AIAction
from ..core.models import BotReply, CustomerMessage
from ..core.events import event_bus, EVENT_MESSAGE_RECEIVED, EVENT_REPLY_SENT
from ..storage.repositories import MessageRepository, ReplyRepository
from .handlers import (
    AIReplyHandler,
    DedupHandler,
    MessageHandler,
    SensitiveWordHandler,
    SystemMessageFilter,
    TransferHandler,
)
from .queue import MessageQueue


class MessageDispatcher:
    """消息分发器

    处理链：
    1. 去重
    2. 系统消息过滤
    3. 敏感词检测
    4. AI 生成回复
    5. 转人工判断
    6. 发送回复
    7. 保存入库
    """

    def __init__(
        self,
        queue: MessageQueue,
        channels: dict[str, BaseChannel],
        message_repo: MessageRepository | None = None,
        reply_repo: ReplyRepository | None = None,
        ai_handler: AIReplyHandler | None = None,
        sensitive_words: list[str] | None = None,
    ) -> None:
        self._queue = queue
        self._channels = channels
        self._message_repo = message_repo
        self._reply_repo = reply_repo

        # 构建处理链
        self._handlers: list[MessageHandler] = [
            DedupHandler(),
            SystemMessageFilter(),
            SensitiveWordHandler(sensitive_words),
        ]
        if ai_handler:
            self._handlers.append(ai_handler)
            self._handlers.append(TransferHandler())

        self._running = False
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        """启动消息处理循环"""
        self._running = True
        self._task = asyncio.create_task(self._process_loop())
        logger.info("MessageDispatcher started")

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("MessageDispatcher stopped")

    async def _process_loop(self) -> None:
        """消息处理主循环"""
        while self._running:
            try:
                message = await self._queue.get()
                try:
                    await self._process_message(message)
                finally:
                    self._queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.exception(f"Message processing error: {e}")

    async def _process_message(self, message: CustomerMessage) -> None:
        """处理单条消息"""
        context: dict[str, Any] = {"message": message}
        logger.info(
            f"Processing message: {message.id} from {message.platform.value} "
            f"conversation={message.conversation_id}"
        )

        await event_bus.emit(EVENT_MESSAGE_RECEIVED, message=message)

        # 执行处理链
        current: CustomerMessage | None = message
        for handler in self._handlers:
            if current is None:
                break
            try:
                current = await handler.handle(current, context)
            except Exception as e:
                logger.error(f"Handler {handler.__class__.__name__} error: {e}")

        if current is None:
            return

        # 保存消息到数据库
        if self._message_repo:
            try:
                await self._message_repo.save_message(message)
            except Exception as e:
                logger.error(f"Save message failed: {e}")

        # 处理转人工
        if context.get("should_transfer"):
            channel = self._channels.get(message.platform.value)
            if channel:
                reason = context.get("transfer_reason", "")
                result = await channel.transfer_to_human(
                    message.conversation_id, reason=reason
                )
                logger.info(f"Transfer result: {result}")
            return

        # 发送 AI 回复
        ai_response = context.get("ai_response")
        if ai_response and ai_response.action == AIAction.REPLY and ai_response.text:
            channel = self._channels.get(message.platform.value)
            if channel:
                result = await channel.send_text(
                    message.conversation_id, ai_response.text
                )
                logger.info(f"Reply sent: success={result.success}")

                # 保存回复到数据库
                reply = BotReply(
                    message_id=message.id,
                    conversation_id=message.conversation_id,
                    platform=message.platform,
                    action=ai_response.action,
                    text=ai_response.text,
                    confidence=ai_response.confidence,
                    reason=ai_response.reason,
                )

                if self._reply_repo:
                    try:
                        await self._reply_repo.save_reply(reply)
                    except Exception as e:
                        logger.error(f"Save reply failed: {e}")

                await event_bus.emit(EVENT_REPLY_SENT, reply=reply)
