"""飞鸽消息解析器"""
from __future__ import annotations

from typing import Any

from ...core.enums import Direction, MessageType, PlatformType
from ...core.models import CustomerMessage


def parse_api_message(raw: dict[str, Any]) -> CustomerMessage | None:
    """解析飞鸽开放平台 API 返回的消息"""
    try:
        msg_id = raw.get("msg_id") or raw.get("msgId")
        if not msg_id:
            return None

        content = raw.get("content") or raw.get("text") or ""
        sender_id = raw.get("from_user_id") or raw.get("fromUserId")
        sender_name = raw.get("from_user_name") or raw.get("fromUserName")
        conversation_id = raw.get("conversation_id") or raw.get("conversationId") or ""

        msg_type_raw = raw.get("msg_type") or raw.get("msgType", 1)
        msg_type = MessageType.TEXT
        if msg_type_raw == 2:
            msg_type = MessageType.IMAGE
        elif msg_type_raw == 3:
            msg_type = MessageType.VIDEO
        elif msg_type_raw == 4:
            msg_type = MessageType.GOODS_CARD

        create_time = raw.get("create_time") or raw.get("createTime")

        return CustomerMessage(
            id=str(msg_id),
            platform=PlatformType.FEIGE,
            conversation_id=str(conversation_id),
            sender_id=str(sender_id) if sender_id else None,
            sender_name=str(sender_name) if sender_name else None,
            message_type=msg_type,
            content=str(content) if content else None,
            raw=raw,
            direction=Direction.INBOUND,
        )
    except Exception:
        return None


def parse_webhook_event(raw: dict[str, Any]) -> CustomerMessage | None:
    """解析飞鸽 Webhook 推送事件

    抖店开放平台支持消息推送（Webhook），
    事件结构通常是 {type, data, timestamp} 格式。
    """
    try:
        event_type = raw.get("type") or raw.get("event_type")
        if event_type not in ("message", "new_message", "im_message"):
            return None

        data = raw.get("data", raw)
        return parse_api_message(data)
    except Exception:
        return None
