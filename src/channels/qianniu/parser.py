"""千牛消息解析器"""
from __future__ import annotations

from typing import Any

from ...core.enums import Direction, MessageType, PlatformType
from ...core.models import CustomerMessage


def parse_playwright_message(raw: dict[str, Any]) -> CustomerMessage | None:
    """解析从 Playwright/WebView JS 注入捕获的千牛消息"""
    try:
        data = raw.get("data", raw)
        msg_id = data.get("msgId") or data.get("msg_id") or data.get("id")
        if not msg_id:
            return None

        content = data.get("content") or data.get("text") or ""
        sender_id = data.get("fromId") or data.get("buyerId") or data.get("uid")
        conversation_id = data.get("toId") or data.get("sessionId") or ""

        # 千牛 contentType: 1=文本, 2=图片, 3=视频
        content_type = data.get("contentType", 1)
        msg_type = MessageType.TEXT
        if content_type == 2:
            msg_type = MessageType.IMAGE
        elif content_type == 3:
            msg_type = MessageType.VIDEO

        return CustomerMessage(
            id=str(msg_id),
            platform=PlatformType.QIANNIU,
            conversation_id=str(conversation_id),
            sender_id=str(sender_id) if sender_id else None,
            message_type=msg_type,
            content=str(content) if content else None,
            raw=raw,
            direction=Direction.INBOUND,
        )
    except Exception:
        return None


def parse_rpa_screenshot_text(raw: dict[str, Any]) -> CustomerMessage | None:
    """解析从 RPA 截图 + OCR/LLM 提取的千牛消息

    dify-on-qianniu 方案：截取聊天区域 -> Dify Vision Workflow 提取文本。
    raw 中应包含 extracted_text, customer_id, screenshot_path 等字段。
    """
    try:
        extracted_text = raw.get("extracted_text") or raw.get("content")
        customer_id = raw.get("customer_id") or raw.get("sender_id")
        if not extracted_text:
            return None

        import time
        msg_id = f"rpa_{int(time.time() * 1000)}"

        return CustomerMessage(
            id=msg_id,
            platform=PlatformType.QIANNIU,
            conversation_id=str(customer_id) if customer_id else "unknown",
            sender_id=str(customer_id) if customer_id else None,
            message_type=MessageType.TEXT,
            content=extracted_text,
            raw=raw,
            direction=Direction.INBOUND,
        )
    except Exception:
        return None
