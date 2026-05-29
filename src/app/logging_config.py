"""日志配置"""
from __future__ import annotations

import os
import sys

from loguru import logger


def setup_logging(log_dir: str = "./logs", level: str = "INFO") -> None:
    """配置日志"""
    os.makedirs(log_dir, exist_ok=True)

    # 移除默认 handler
    logger.remove()

    # 控制台输出
    logger.add(
        sys.stdout,
        level=level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> - {message}",
        colorize=True,
    )

    # 文件输出
    logger.add(
        os.path.join(log_dir, "app_{time:YYYY-MM-DD}.log"),
        level=level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="00:00",
        retention="30 days",
        encoding="utf-8",
    )

    logger.info(f"Logging initialized, level={level}, dir={log_dir}")
