"""消息处理器链"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ..ai.base import AIResponse, BaseAIClient
from ..ai.prompt_builder import build_user_message_with_context
from ..channels.base import BaseChannel
from ..core.enums import AIAction, MessageType
from ..core.models import BotReply, CustomerMessage
from ..storage.repositories import MessageRepository
from .dedupe import MessageDeduplicator


class MessageHandler:
    """消息处理器基类"""

    async def handle(
        self, message: CustomerMessage, context: dict[str, Any]
    ) -> CustomerMessage | None:
        """处理消息，返回 None 表示消息被过滤"""
        return message


class DedupHandler(MessageHandler):
    """去重处理器"""

    def __init__(self) -> None:
        self._dedupe = MessageDeduplicator()

    async def handle(
        self, message: CustomerMessage, context: dict[str, Any]
    ) -> CustomerMessage | None:
        if self._dedupe.is_duplicate(message):
            return None
        return message


class SystemMessageFilter(MessageHandler):
    """系统消息过滤器"""

    async def handle(
        self, message: CustomerMessage, context: dict[str, Any]
    ) -> CustomerMessage | None:
        if message.message_type == MessageType.SYSTEM:
            logger.debug(f"Filtered system message: {message.id}")
            return None
        return message


class SensitiveWordHandler(MessageHandler):
    """敏感词检测处理器"""

    def __init__(self, sensitive_words: list[str] | None = None) -> None:
        self.sensitive_words = sensitive_words or []

    async def handle(
        self, message: CustomerMessage, context: dict[str, Any]
    ) -> CustomerMessage | None:
        if not self.sensitive_words or not message.content:
            return message

        for word in self.sensitive_words:
            if word in message.content:
                logger.warning(f"Sensitive word detected in message {message.id}: {word}")
                context["has_sensitive_word"] = True
                context["sensitive_word"] = word
                break

        return message


class AIReplyHandler(MessageHandler):
    """AI 回复处理器"""

    def __init__(self, ai_client: BaseAIClient) -> None:
        self._ai = ai_client

    async def handle(
        self, message: CustomerMessage, context: dict[str, Any]
    ) -> CustomerMessage | None:
        if not message.content:
            return message

        # 构建带上下文的消息
        enriched_message = build_user_message_with_context(
            message=message.content,
            product_info=context.get("product_info"),
            knowledge_context=context.get("knowledge_context"),
            conversation_summary=context.get("conversation_summary"),
        )

        # 调用 AI
        ai_response = await self._ai.chat(
            message=enriched_message,
            history=context.get("history"),
            user_id=message.sender_id,
        )

        context["ai_response"] = ai_response
        return message


class TransferHandler(MessageHandler):
    """转人工判断处理器"""

    def __init__(self, confidence_threshold: float = 0.6) -> None:
        self.confidence_threshold = confidence_threshold

    async def handle(
        self, message: CustomerMessage, context: dict[str, Any]
    ) -> CustomerMessage | None:
        ai_response: AIResponse | None = context.get("ai_response")
        if not ai_response:
            return message

        # 检查是否需要转人工
        should_transfer = False
        reason = ""

        if ai_response.action == AIAction.TRANSFER:
            should_transfer = True
            reason = ai_response.reason or "AI 判断需要转人工"
        elif ai_response.confidence < self.confidence_threshold:
            should_transfer = True
            reason = f"置信度过低: {ai_response.confidence}"

        if should_transfer:
            logger.info(f"Transfer to human: {message.id}, reason: {reason}")
            context["should_transfer"] = True
            context["transfer_reason"] = reason

        return message
