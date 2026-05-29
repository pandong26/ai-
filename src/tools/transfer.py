"""转人工工具"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ..channels.base import BaseChannel
from ..core.models import SendResult


async def transfer_to_human(
    channel: BaseChannel,
    conversation_id: str,
    reason: str | None = None,
    **kwargs: Any,
) -> SendResult:
    """转人工客服

    Args:
        channel: 平台渠道
        conversation_id: 会话ID
        reason: 转人工原因

    Returns:
        发送结果
    """
    logger.info(f"Transferring to human: {conversation_id}, reason={reason}")
    return await channel.transfer_to_human(conversation_id, reason=reason, **kwargs)
