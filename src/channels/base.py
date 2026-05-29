"""Channel 抽象基类"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..core.enums import PlatformType
from ..core.models import CustomerMessage, SendResult


class BaseChannel(ABC):
    """渠道抽象基类

    所有平台适配器必须继承此类并实现抽象方法。
    """

    platform: PlatformType

    @abstractmethod
    async def start(self) -> None:
        """启动渠道（建立连接、启动监听等）"""
        ...

    @abstractmethod
    async def stop(self) -> None:
        """停止渠道（断开连接、释放资源等）"""
        ...

    async def health_check(self) -> bool:
        """健康检查，默认返回 True"""
        return True

    @abstractmethod
    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        """发送文本消息"""
        ...

    async def send_image(
        self, conversation_id: str, image_path_or_url: str, **kwargs: Any
    ) -> SendResult:
        """发送图片消息，默认不支持"""
        return SendResult(success=False, error="此平台不支持发送图片")

    async def transfer_to_human(
        self, conversation_id: str, reason: str | None = None, **kwargs: Any
    ) -> SendResult:
        """转人工，默认不支持"""
        return SendResult(success=False, error="此平台不支持转人工")

    @abstractmethod
    async def parse_event(self, raw_event: dict[str, Any]) -> CustomerMessage | None:
        """将原始事件解析为 CustomerMessage"""
        ...
