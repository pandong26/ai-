"""核心数据模型"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field

from .enums import (
    AIAction,
    CaptureMode,
    Direction,
    MessageType,
    PlatformType,
)


class CustomerMessage(BaseModel):
    """买家消息"""
    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    platform: PlatformType
    shop_id: str | None = None
    account_id: str | None = None
    conversation_id: str
    sender_id: str | None = None
    sender_name: str | None = None
    message_type: MessageType = MessageType.TEXT
    content: str | None = None
    raw: dict[str, Any] = Field(default_factory=dict)
    direction: Direction = Direction.INBOUND
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    dedupe_key: str = ""

    def model_post_init(self, __context: Any) -> None:
        if not self.dedupe_key:
            self.dedupe_key = self._build_dedupe_key()

    def _build_dedupe_key(self) -> str:
        parts = [
            self.platform.value,
            self.conversation_id,
            self.sender_id or "",
            self.content or "",
            str(int(self.created_at.timestamp())),
        ]
        return "|".join(parts)


class BotReply(BaseModel):
    """AI 机器人回复"""
    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    message_id: str
    conversation_id: str
    platform: PlatformType
    action: AIAction = AIAction.REPLY
    text: str = ""
    confidence: float = 0.0
    reason: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Conversation(BaseModel):
    """会话"""
    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    platform: PlatformType
    shop_id: str | None = None
    account_id: str | None = None
    customer_id: str | None = None
    customer_name: str | None = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ShopAccount(BaseModel):
    """店铺账号"""
    id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    platform: PlatformType
    shop_id: str
    shop_name: str = ""
    account_id: str = ""
    account_name: str = ""
    is_active: bool = True
    capture_mode: CaptureMode = CaptureMode.PLAYWRIGHT
    extra: dict[str, Any] = Field(default_factory=dict)


class CaptureEvent(BaseModel):
    """原始捕获事件"""
    platform: PlatformType
    event_type: str = ""
    raw_data: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SendResult(BaseModel):
    """发送结果"""
    success: bool
    message_id: str | None = None
    error: str | None = None
    raw_response: dict[str, Any] = Field(default_factory=dict)
