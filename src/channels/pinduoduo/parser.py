"""拼多多消息解析器"""
from __future__ import annotations

from typing import Any

from ...core.enums import Direction, MessageType, PlatformType
from ...core.models import CustomerMessage


def parse_titan_message(raw: dict[str, Any]) -> CustomerMessage | None:
    """解析拼多多 titan WebSocket 消息

    拼多多商家后台的 WebSocket 消息中包含 titan 标识，
    消息结构通常包含 msgId, fromId, toId, content, contentType 等字段。
    """
    try:
        data = raw.get("data", raw)
        msg_id = data.get("msgId") or data.get("msg_id") or data.get("id")
        if not msg_id:
            return None

        content_type = data.get("contentType") or data.get("content_type", 1)
        content = data.get("content") or data.get("text") or ""
        sender_id = data.get("fromId") or data.get("from_id") or data.get("uid")
        conversation_id = data.get("toId") or data.get("to_id") or data.get("talkId") or ""

        # 判断消息类型
        msg_type = MessageType.TEXT
        if content_type == 2:
            msg_type = MessageType.IMAGE
        elif content_type == 3:
            msg_type = MessageType.VIDEO
        elif content_type == 4:
            msg_type = MessageType.GOODS_CARD

        # 判断方向：买家发来的消息
        direction = Direction.INBOUND

        return CustomerMessage(
            id=str(msg_id),
            platform=PlatformType.PINDUODUO,
            conversation_id=str(conversation_id),
            sender_id=str(sender_id) if sender_id else None,
            message_type=msg_type,
            content=str(content) if content else None,
            raw=raw,
            direction=direction,
        )
    except Exception:
        return None


def parse_web_console_message(raw: dict[str, Any]) -> CustomerMessage | None:
    """解析从 WebEngine console 拦截的消息

    kunkeji 方案：通过 QWebEnginePage 的 javaScriptConsoleMessage
    捕获包含 titan 标识的 console 输出。
    """
    try:
        msg_data = raw.get("data", raw)
        return parse_titan_message(msg_data)
    except Exception:
        return None
