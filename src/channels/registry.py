"""Channel 注册表"""
from __future__ import annotations

from typing import Any, Type

from loguru import logger

from ..core.enums import PlatformType
from .base import BaseChannel


class ChannelRegistry:
    """渠道注册表 - 管理平台适配器的注册和创建"""

    def __init__(self) -> None:
        self._registry: dict[PlatformType, Type[BaseChannel]] = {}

    def register(self, platform: PlatformType, channel_cls: Type[BaseChannel]) -> None:
        """注册平台适配器"""
        self._registry[platform] = channel_cls
        logger.info(f"Registered channel: {platform.value} -> {channel_cls.__name__}")

    def create(self, platform: PlatformType, **kwargs: Any) -> BaseChannel:
        """创建平台适配器实例"""
        if platform not in self._registry:
            raise ValueError(f"未注册的平台: {platform.value}")
        return self._registry[platform](**kwargs)

    def list_platforms(self) -> list[PlatformType]:
        """列出已注册的平台"""
        return list(self._registry.keys())

    def is_registered(self, platform: PlatformType) -> bool:
        """检查平台是否已注册"""
        return platform in self._registry


# 全局注册表
channel_registry = ChannelRegistry()
