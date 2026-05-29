"""商品卡片工具"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ..channels.base import BaseChannel
from ..core.models import SendResult


async def send_product_card(
    channel: BaseChannel,
    conversation_id: str,
    product_id: str,
    product_name: str = "",
    product_url: str = "",
    **kwargs: Any,
) -> SendResult:
    """发送商品卡片

    Args:
        channel: 平台渠道
        conversation_id: 会话ID
        product_id: 商品ID
        product_name: 商品名称
        product_url: 商品链接

    Returns:
        发送结果
    """
    logger.info(f"Sending product card: {product_id} to {conversation_id}")
    # 第一版使用文本消息模拟商品卡片
    text = f"[商品] {product_name or product_id}"
    if product_url:
        text += f"\n{product_url}"
    return await channel.send_text(conversation_id, text, **kwargs)
