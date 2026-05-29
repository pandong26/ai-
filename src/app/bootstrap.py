"""应用启动引导"""
from __future__ import annotations

import asyncio
import os
from typing import Any

from loguru import logger

from ..ai.base import BaseAIClient
from ..ai.dify import DifyClient
from ..ai.openai_compatible import OpenAICompatibleClient
from ..channels.feige.channel import FeigeChannel
from ..channels.jingmai.channel import JingmaiChannel
from ..channels.pinduoduo.channel import PinduoduoChannel
from ..channels.qianniu.channel import QianniuChannel
from ..channels.registry import channel_registry
from ..core.enums import CaptureMode, PlatformType
from ..message.dispatcher import MessageDispatcher
from ..message.handlers import AIReplyHandler
from ..message.queue import MessageQueue
from ..storage.db import init_db
from ..storage.repositories import MessageRepository, ReplyRepository
from .settings import Settings


async def bootstrap(config_path: str = "config.yaml") -> dict[str, Any]:
    """引导启动应用

    Returns:
        包含所有组件的字典
    """
    settings = Settings(config_path)

    # 初始化日志
    from .logging_config import setup_logging
    setup_logging(settings.app.log_dir)

    # 创建数据目录
    os.makedirs(settings.app.data_dir, exist_ok=True)
    os.makedirs(settings.capture.browser_user_data_dir, exist_ok=True)

    # 初始化数据库
    db_path = os.path.join(settings.app.data_dir, "app.db")
    await init_db(f"sqlite+aiosqlite:///{db_path}")

    # 初始化 AI 客户端
    ai_client = _create_ai_client(settings)
    logger.info(f"AI client: {settings.ai.provider}")

    # 创建消息队列
    queue = MessageQueue()

    # 创建仓库
    message_repo = MessageRepository()
    reply_repo = ReplyRepository()

    # 创建渠道
    channels: dict[str, PinduoduoChannel | QianniuChannel | JingmaiChannel | FeigeChannel] = {}

    async def on_message(msg: Any) -> None:
        await queue.put(msg)

    # 拼多多
    pdd_cfg = settings.platform("pinduoduo")
    if pdd_cfg.enabled:
        pdd_channel = PinduoduoChannel(
            user_data_dir=os.path.join(settings.capture.browser_user_data_dir, "pinduoduo"),
            login_url=pdd_cfg.login_url,
            capture_mode=CaptureMode(pdd_cfg.mode),
            on_message_callback=on_message,
        )
        channels["pinduoduo"] = pdd_channel

    # 千牛
    qn_cfg = settings.platform("qianniu")
    if qn_cfg.enabled:
        qn_channel = QianniuChannel(
            user_data_dir=os.path.join(settings.capture.browser_user_data_dir, "qianniu"),
            login_url=qn_cfg.login_url,
            capture_mode=CaptureMode(qn_cfg.mode),
            on_message_callback=on_message,
        )
        channels["qianniu"] = qn_channel

    # 京麦
    jm_cfg = settings.platform("jingmai")
    if jm_cfg.enabled:
        jm_channel = JingmaiChannel(
            user_data_dir=os.path.join(settings.capture.browser_user_data_dir, "jingmai"),
            login_url=jm_cfg.login_url,
            capture_mode=CaptureMode(jm_cfg.mode),
            on_message_callback=on_message,
        )
        channels["jingmai"] = jm_channel

    # 飞鸽
    fg_cfg = settings.platform("feige")
    if fg_cfg.enabled:
        import os
        fg_channel = FeigeChannel(
            app_key=fg_cfg.app_key,
            app_secret=os.environ.get(fg_cfg.app_secret_env, ""),
            mock=not bool(fg_cfg.app_key),
            on_message_callback=on_message,
        )
        channels["feige"] = fg_channel

    # 创建消息分发器
    dispatcher = MessageDispatcher(
        queue=queue,
        channels=channels,
        message_repo=message_repo,
        reply_repo=reply_repo,
        ai_handler=AIReplyHandler(ai_client) if ai_client else None,
    )

    return {
        "settings": settings,
        "ai_client": ai_client,
        "queue": queue,
        "channels": channels,
        "dispatcher": dispatcher,
        "message_repo": message_repo,
        "reply_repo": reply_repo,
    }


def _create_ai_client(settings: Settings) -> BaseAIClient | None:
    """创建 AI 客户端"""
    provider = settings.ai.provider

    if provider == "openai_compatible":
        api_key = settings.get_ai_api_key()
        if not api_key:
            logger.warning("OpenAI API key not set, AI features disabled")
            return None
        return OpenAICompatibleClient(
            api_key=api_key,
            base_url=settings.ai.base_url,
            model=settings.ai.model,
        )

    elif provider == "dify":
        api_key = settings.get_dify_api_key()
        vision_key = settings.get_dify_vision_api_key()
        if not api_key:
            logger.warning("Dify API key not set, AI features disabled")
            return None
        return DifyClient(
            chat_api_url=settings.ai.chat_api_url,
            workflow_api_url=settings.ai.workflow_api_url,
            file_upload_url=settings.ai.file_upload_url,
            api_key=api_key,
            vision_api_key=vision_key,
        )

    else:
        logger.warning(f"Unknown AI provider: {provider}")
        return None
