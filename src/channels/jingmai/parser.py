"""京麦消息解析器"""
from __future__ import annotations

from typing import Any

from ...core.enums import Direction, MessageType, PlatformType
from ...core.models import CustomerMessage


def parse_playwright_message(raw: dict[str, Any]) -> CustomerMessage | None:
    """解析从 Playwright 捕获的京麦消息

    京麦客服网页版消息结构：
    - 通过 WebSocket 或 DOM 变化检测新消息
    - 消息体通常包含 msgId, buyerNick, content, msgType 等字段
    """
    try:
        data = raw.get("data", raw)
        msg_id = data.get("msgId") or data.get("msg_id") or data.get("id")
        if not msg_id:
            return None

        content = data.get("content") or data.get("text") or data.get("body") or ""
        sender_id = data.get("buyerNick") or data.get("buyerId") or data.get("fromId")
        conversation_id = data.get("sessionId") or data.get("talkId") or data.get("toId") or ""

        # 京麦消息类型
        msg_type_raw = data.get("msgType") or data.get("contentType", 1)
        msg_type = MessageType.TEXT
        if msg_type_raw in (2, "image"):
            msg_type = MessageType.IMAGE
        elif msg_type_raw in (3, "video"):
            msg_type = MessageType.VIDEO

        return CustomerMessage(
            id=str(msg_id),
            platform=PlatformType.JINGMAI,
            conversation_id=str(conversation_id),
            sender_id=str(sender_id) if sender_id else None,
            message_type=msg_type,
            content=str(content) if content else None,
            raw=raw,
            direction=Direction.INBOUND,
        )
    except Exception:
        return None


def parse_dom_message(raw: dict[str, Any]) -> CustomerMessage | None:
    """解析从 DOM 轮询获取的京麦消息

    当 WebSocket 无法稳定解析时，退回 DOM 轮询：
    检测未读会话、读取最新消息文本。
    """
    try:
        content = raw.get("content") or raw.get("text")
        if not content:
            return None

        import time
        msg_id = f"dom_{int(time.time() * 1000)}"
        conversation_id = raw.get("conversation_id") or raw.get("session_id") or "unknown"
        sender_id = raw.get("buyer_nick") or raw.get("sender_id")

        return CustomerMessage(
            id=msg_id,
            platform=PlatformType.JINGMAI,
            conversation_id=str(conversation_id),
            sender_id=str(sender_id) if sender_id else None,
            message_type=MessageType.TEXT,
            content=content,
            raw=raw,
            direction=Direction.INBOUND,
        )
    except Exception:
        return None
