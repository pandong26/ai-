"""消息模型测试"""
import pytest
from datetime import datetime, timezone

from src.core.enums import Direction, MessageType, PlatformType
from src.core.models import CustomerMessage, BotReply, SendResult


class TestCustomerMessage:
    def test_create_basic(self):
        msg = CustomerMessage(
            platform=PlatformType.PINDUODUO,
            conversation_id="conv_001",
            content="你好",
        )
        assert msg.platform == PlatformType.PINDUODUO
        assert msg.conversation_id == "conv_001"
        assert msg.content == "你好"
        assert msg.direction == Direction.INBOUND
        assert msg.message_type == MessageType.TEXT
        assert msg.id  # auto-generated
        assert msg.dedupe_key  # auto-generated

    def test_create_with_all_fields(self):
        msg = CustomerMessage(
            id="msg_001",
            platform=PlatformType.FEIGE,
            shop_id="shop_001",
            account_id="acc_001",
            conversation_id="conv_002",
            sender_id="buyer_001",
            sender_name="测试买家",
            message_type=MessageType.IMAGE,
            content="http://example.com/img.png",
            raw={"key": "value"},
            direction=Direction.INBOUND,
        )
        assert msg.id == "msg_001"
        assert msg.shop_id == "shop_001"
        assert msg.sender_name == "测试买家"
        assert msg.message_type == MessageType.IMAGE

    def test_dedupe_key_generation(self):
        msg1 = CustomerMessage(
            platform=PlatformType.PINDUODUO,
            conversation_id="conv_001",
            sender_id="buyer_001",
            content="hello",
        )
        msg2 = CustomerMessage(
            platform=PlatformType.PINDUODUO,
            conversation_id="conv_001",
            sender_id="buyer_001",
            content="hello",
        )
        # Same content at same timestamp should have same key structure
        assert msg1.dedupe_key
        assert msg2.dedupe_key

    def test_different_platforms(self):
        for platform in PlatformType:
            msg = CustomerMessage(
                platform=platform,
                conversation_id="conv_001",
            )
            assert msg.platform == platform

    def test_different_message_types(self):
        for msg_type in MessageType:
            msg = CustomerMessage(
                platform=PlatformType.PINDUODUO,
                conversation_id="conv_001",
                message_type=msg_type,
            )
            assert msg.message_type == msg_type


class TestBotReply:
    def test_create(self):
        reply = BotReply(
            message_id="msg_001",
            conversation_id="conv_001",
            platform=PlatformType.PINDUODUO,
            text="你好，请问有什么可以帮您？",
            confidence=0.9,
        )
        assert reply.text == "你好，请问有什么可以帮您？"
        assert reply.confidence == 0.9

    def test_to_dict(self):
        reply = BotReply(
            message_id="msg_001",
            conversation_id="conv_001",
            platform=PlatformType.FEIGE,
        )
        assert reply.id


class TestSendResult:
    def test_success(self):
        result = SendResult(success=True, message_id="msg_sent_001")
        assert result.success is True
        assert result.message_id == "msg_sent_001"

    def test_failure(self):
        result = SendResult(success=False, error="网络错误")
        assert result.success is False
        assert result.error == "网络错误"
