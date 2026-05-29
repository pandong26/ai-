"""Channel 注册表测试"""
import pytest

from src.channels.base import BaseChannel
from src.channels.registry import ChannelRegistry
from src.core.enums import PlatformType
from src.core.models import CustomerMessage, SendResult
from typing import Any


class MockChannel(BaseChannel):
    platform = PlatformType.PINDUODUO

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass

    async def send_text(self, conversation_id: str, text: str, **kwargs: Any) -> SendResult:
        return SendResult(success=True)

    async def parse_event(self, raw_event: dict[str, Any]) -> CustomerMessage | None:
        return None


class TestChannelRegistry:
    def test_register_and_create(self):
        registry = ChannelRegistry()
        registry.register(PlatformType.PINDUODUO, MockChannel)
        channel = registry.create(PlatformType.PINDUODUO)
        assert isinstance(channel, MockChannel)

    def test_list_platforms(self):
        registry = ChannelRegistry()
        registry.register(PlatformType.PINDUODUO, MockChannel)
        platforms = registry.list_platforms()
        assert PlatformType.PINDUODUO in platforms

    def test_is_registered(self):
        registry = ChannelRegistry()
        assert not registry.is_registered(PlatformType.PINDUODUO)
        registry.register(PlatformType.PINDUODUO, MockChannel)
        assert registry.is_registered(PlatformType.PINDUODUO)

    def test_create_unregistered_raises(self):
        registry = ChannelRegistry()
        with pytest.raises(ValueError, match="未注册的平台"):
            registry.create(PlatformType.JINGMAI)
