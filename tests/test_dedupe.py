"""消息去重测试"""
import pytest

from src.core.enums import PlatformType
from src.core.models import CustomerMessage
from src.message.dedupe import MessageDeduplicator


class TestMessageDeduplicator:
    def test_first_message_not_duplicate(self):
        dedupe = MessageDeduplicator()
        msg = CustomerMessage(
            platform=PlatformType.PINDUODUO,
            conversation_id="conv_001",
            content="你好",
        )
        assert not dedupe.is_duplicate(msg)

    def test_same_message_is_duplicate(self):
        dedupe = MessageDeduplicator()
        msg = CustomerMessage(
            id="msg_001",
            platform=PlatformType.PINDUODUO,
            conversation_id="conv_001",
            content="你好",
        )
        assert not dedupe.is_duplicate(msg)
        assert dedupe.is_duplicate(msg)

    def test_different_messages_not_duplicate(self):
        dedupe = MessageDeduplicator()
        msg1 = CustomerMessage(
            platform=PlatformType.PINDUODUO,
            conversation_id="conv_001",
            content="你好",
        )
        msg2 = CustomerMessage(
            platform=PlatformType.PINDUODUO,
            conversation_id="conv_001",
            content="在吗？",
        )
        assert not dedupe.is_duplicate(msg1)
        assert not dedupe.is_duplicate(msg2)
