"""数据仓库层"""
from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.models import BotReply, CustomerMessage
from .db import get_session
from .models import BotReplyRow, ConversationRow, MessageRow


class MessageRepository:
    """消息仓库"""

    async def save_message(self, message: CustomerMessage) -> None:
        async for session in get_session():
            row = MessageRow(
                id=message.id,
                platform=message.platform.value,
                shop_id=message.shop_id,
                account_id=message.account_id,
                conversation_id=message.conversation_id,
                sender_id=message.sender_id,
                sender_name=message.sender_name,
                message_type=message.message_type.value,
                content=message.content,
                direction=message.direction.value,
                dedupe_key=message.dedupe_key,
                raw=message.raw,
                created_at=message.created_at,
            )
            session.add(row)

            # 确保会话存在
            conv = await session.get(ConversationRow, message.conversation_id)
            if not conv:
                session.add(ConversationRow(
                    id=message.conversation_id,
                    platform=message.platform.value,
                    shop_id=message.shop_id,
                    account_id=message.account_id,
                    customer_id=message.sender_id,
                    customer_name=message.sender_name,
                ))

            await session.commit()
            break

    async def get_messages(
        self, conversation_id: str, limit: int = 50
    ) -> list[dict[str, Any]]:
        async for session in get_session():
            stmt = (
                select(MessageRow)
                .where(MessageRow.conversation_id == conversation_id)
                .order_by(MessageRow.created_at.desc())
                .limit(limit)
            )
            result = await session.execute(stmt)
            rows = result.scalars().all()
            return [
                {
                    "id": r.id,
                    "platform": r.platform,
                    "content": r.content,
                    "direction": r.direction,
                    "sender_id": r.sender_id,
                    "created_at": r.created_at.isoformat() if r.created_at else "",
                }
                for r in reversed(rows)
            ]
        return []


class ReplyRepository:
    """回复仓库"""

    async def save_reply(self, reply: BotReply) -> None:
        async for session in get_session():
            row = BotReplyRow(
                id=reply.id,
                message_id=reply.message_id,
                conversation_id=reply.conversation_id,
                platform=reply.platform.value,
                action=reply.action.value,
                text=reply.text,
                confidence=reply.confidence,
                reason=reply.reason,
                created_at=reply.created_at,
            )
            session.add(row)
            await session.commit()
            break


class ConversationRepository:
    """会话仓库"""

    async def list_active(self, platform: str | None = None) -> list[dict[str, Any]]:
        async for session in get_session():
            stmt = select(ConversationRow).where(ConversationRow.is_active == True)
            if platform:
                stmt = stmt.where(ConversationRow.platform == platform)
            stmt = stmt.order_by(ConversationRow.updated_at.desc())
            result = await session.execute(stmt)
            rows = result.scalars().all()
            return [
                {
                    "id": r.id,
                    "platform": r.platform,
                    "customer_id": r.customer_id,
                    "customer_name": r.customer_name,
                    "updated_at": r.updated_at.isoformat() if r.updated_at else "",
                }
                for r in rows
            ]
        return []
