"""SQLAlchemy 数据库模型"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    String,
    Text,
    JSON,
)
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ShopAccountRow(Base):
    """店铺账号表"""
    __tablename__ = "shop_accounts"

    id = Column(String(64), primary_key=True)
    platform = Column(String(32), nullable=False, index=True)
    shop_id = Column(String(64), nullable=False)
    shop_name = Column(String(128), default="")
    account_id = Column(String(64), default="")
    account_name = Column(String(128), default="")
    is_active = Column(Boolean, default=True)
    capture_mode = Column(String(32), default="playwright")
    extra = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


class ConversationRow(Base):
    """会话表"""
    __tablename__ = "conversations"

    id = Column(String(64), primary_key=True)
    platform = Column(String(32), nullable=False, index=True)
    shop_id = Column(String(64), nullable=True)
    account_id = Column(String(64), nullable=True)
    customer_id = Column(String(128), nullable=True, index=True)
    customer_name = Column(String(128), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


class MessageRow(Base):
    """消息表"""
    __tablename__ = "messages"

    id = Column(String(64), primary_key=True)
    platform = Column(String(32), nullable=False, index=True)
    shop_id = Column(String(64), nullable=True)
    account_id = Column(String(64), nullable=True)
    conversation_id = Column(String(64), nullable=False, index=True)
    sender_id = Column(String(128), nullable=True)
    sender_name = Column(String(128), nullable=True)
    message_type = Column(String(32), default="text")
    content = Column(Text, nullable=True)
    direction = Column(String(16), default="inbound")
    dedupe_key = Column(String(256), nullable=True, index=True)
    raw = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)


class BotReplyRow(Base):
    """机器人回复表"""
    __tablename__ = "bot_replies"

    id = Column(String(64), primary_key=True)
    message_id = Column(String(64), nullable=False, index=True)
    conversation_id = Column(String(64), nullable=False)
    platform = Column(String(32), nullable=False)
    action = Column(String(16), default="reply")
    text = Column(Text, default="")
    confidence = Column(Float, default=0.0)
    reason = Column(String(256), default="")
    created_at = Column(DateTime, default=_utcnow)


class PlatformEventRow(Base):
    """平台事件日志表"""
    __tablename__ = "platform_events"

    id = Column(String(64), primary_key=True)
    platform = Column(String(32), nullable=False)
    event_type = Column(String(64), default="")
    raw_data = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)


class KnowledgeDocRow(Base):
    """知识库文档表"""
    __tablename__ = "knowledge_docs"

    id = Column(String(64), primary_key=True)
    doc_type = Column(String(32), default="service")  # product | service
    title = Column(String(256), default="")
    content = Column(Text, default="")
    doc_metadata = Column("metadata", JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


class ProductRow(Base):
    """商品表"""
    __tablename__ = "products"

    id = Column(String(64), primary_key=True)
    platform = Column(String(32), nullable=False)
    shop_id = Column(String(64), nullable=True)
    product_id = Column(String(128), nullable=False)
    name = Column(String(256), default="")
    description = Column(Text, default="")
    price = Column(String(32), default="")
    image_url = Column(String(512), default="")
    extra = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


class SettingRow(Base):
    """设置表"""
    __tablename__ = "settings"

    key = Column(String(128), primary_key=True)
    value = Column(Text, default="")
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)
