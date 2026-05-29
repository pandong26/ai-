"""数据库初始化和会话管理"""
from __future__ import annotations

import os
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from loguru import logger

# 使用 aiosqlite 作为异步 SQLite 驱动
DEFAULT_DB_URL = "sqlite+aiosqlite:///data/app.db"

_engine = None
_session_factory = None


async def init_db(db_url: str | None = None) -> None:
    """初始化数据库"""
    global _engine, _session_factory

    url = db_url or DEFAULT_DB_URL

    # 确保数据目录存在
    db_path = url.split("///")[-1] if "///" in url else "data/app.db"
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    _engine = create_async_engine(url, echo=False)
    _session_factory = async_sessionmaker(_engine, expire_on_commit=False)

    # 创建表
    from .models import Base
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info(f"Database initialized: {url}")


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """获取数据库会话"""
    if not _session_factory:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    async with _session_factory() as session:
        yield session


async def close_db() -> None:
    """关闭数据库连接"""
    global _engine
    if _engine:
        await _engine.dispose()
        _engine = None
