"""端到端 Mock 测试

模拟4个平台的消息流转：
parse_event -> CustomerMessage -> dispatcher -> AI mock reply -> sender mock -> storage
"""
import asyncio
import pytest
import pytest_asyncio

from src.core.enums import AIAction, PlatformType
from src.core.models import CustomerMessage, SendResult
from src.ai.base import AIResponse, BaseAIClient
from src.ai.safety import validate_response
from src.channels.base import BaseChannel
from src.message.dedupe import MessageDeduplicator
from src.message.handlers import (
    AIReplyHandler,
    DedupHandler,
    SystemMessageFilter,
    SensitiveWordHandler,
    TransferHandler,
)
from src.channels.pinduoduo.parser import parse_titan_message
from src.channels.qianniu.parser import parse_rpa_screenshot_text
from src.channels.jingmai.parser import parse_dom_message
from src.channels.feige.parser import parse_api_message
from typing import Any


class MockAIClient(BaseAIClient):
    """Mock AI 客户端"""

    async def chat(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> AIResponse:
        if "转人工" in message or "投诉" in message:
            return AIResponse(
                action=AIAction.TRANSFER,
                text="正在为您转接人工客服",
                confidence=0.9,
                reason="用户要求转人工",
            )
        return AIResponse(
            action=AIAction.REPLY,
            text=f"您好，我是AI客服助手。关于您的问题：{message[:20]}...，请问还有什么可以帮您？",
            confidence=0.85,
            reason="常见问题自动回复",
        )


class MockChannel(BaseChannel):
    """Mock 渠道"""

    platform = PlatformType.PINDUODUO
    sent_messages: list[tuple[str, str]] = []
    transferred: list[tuple[str, str]] = []

    def __init__(self, platform: PlatformType = PlatformType.PINDUODUO) -> None:
        self.platform = platform
        self.__class__.sent_messages = []
        self.__class__.transferred = []

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass

    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        self.__class__.sent_messages.append((conversation_id, text))
        return SendResult(success=True, message_id="mock_sent_001")

    async def transfer_to_human(
        self, conversation_id: str, reason: str | None = None, **kwargs: Any
    ) -> SendResult:
        self.__class__.transferred.append((conversation_id, reason or ""))
        return SendResult(success=True)

    async def parse_event(self, raw_event: dict[str, Any]) -> CustomerMessage | None:
        return None


# === 拼多多 Mock 测试 ===

class TestPinduoduoMock:
    def test_parse_titan_message(self):
        raw = {
            "data": {
                "msgId": "pdd_msg_001",
                "fromId": "buyer_001",
                "toId": "conv_001",
                "content": "你好，这个商品有货吗？",
                "contentType": 1,
            }
        }
        msg = parse_titan_message(raw)
        assert msg is not None
        assert msg.platform == PlatformType.PINDUODUO
        assert msg.content == "你好，这个商品有货吗？"
        assert msg.sender_id == "buyer_001"

    @pytest.mark.asyncio
    async def test_full_pipeline(self):
        raw = {
            "data": {
                "msgId": "pdd_msg_002",
                "fromId": "buyer_002",
                "toId": "conv_002",
                "content": "请问发货要多久？",
                "contentType": 1,
            }
        }
        msg = parse_titan_message(raw)
        assert msg is not None

        # 去重
        dedupe = DedupHandler()
        result = await dedupe.handle(msg, {})
        assert result is not None

        # 系统消息过滤
        sys_filter = SystemMessageFilter()
        result = await sys_filter.handle(msg, {})
        assert result is not None

        # AI 回复
        ai_handler = AIReplyHandler(MockAIClient())
        context: dict[str, Any] = {}
        result = await ai_handler.handle(msg, context)
        assert result is not None
        assert "ai_response" in context
        assert context["ai_response"].action == AIAction.REPLY

        # 转人工判断
        transfer = TransferHandler()
        result = await transfer.handle(msg, context)
        assert result is not None
        assert "should_transfer" not in context  # 不需要转人工

        # 发送
        channel = MockChannel(PlatformType.PINDUODUO)
        await channel.send_text(msg.conversation_id, context["ai_response"].text)
        assert len(MockChannel.sent_messages) == 1
        assert "发货" in MockChannel.sent_messages[0][1]


# === 千牛 Mock 测试 ===

class TestQianniuMock:
    def test_parse_rpa_screenshot(self):
        raw = {
            "customer_id": "qn_buyer_001",
            "extracted_text": "你好，我想退货",
            "screenshot_path": "./screenshots/test.png",
            "source": "rpa_screenshot",
        }
        msg = parse_rpa_screenshot_text(raw)
        assert msg is not None
        assert msg.platform == PlatformType.QIANNIU
        assert msg.content == "你好，我想退货"

    @pytest.mark.asyncio
    async def test_full_pipeline(self):
        raw = {
            "customer_id": "qn_buyer_002",
            "extracted_text": "我要投诉，商品质量有问题",
            "screenshot_path": "./screenshots/test2.png",
        }
        msg = parse_rpa_screenshot_text(raw)
        assert msg is not None

        ai_handler = AIReplyHandler(MockAIClient())
        context: dict[str, Any] = {}
        await ai_handler.handle(msg, context)

        transfer = TransferHandler()
        await transfer.handle(msg, context)
        assert context.get("should_transfer") is True  # 投诉需转人工

        channel = MockChannel(PlatformType.QIANNIU)
        await channel.transfer_to_human(msg.conversation_id, context.get("transfer_reason"))
        assert len(MockChannel.transferred) == 1


# === 京麦 Mock 测试 ===

class TestJingmaiMock:
    def test_parse_dom_message(self):
        raw = {
            "content": "这个支持七天无理由退换吗？",
            "conversation_id": "jm_conv_001",
            "buyer_nick": "jd_buyer_001",
            "source": "dom",
        }
        msg = parse_dom_message(raw)
        assert msg is not None
        assert msg.platform == PlatformType.JINGMAI
        assert msg.content == "这个支持七天无理由退换吗？"

    @pytest.mark.asyncio
    async def test_full_pipeline(self):
        raw = {
            "content": "什么时候能到？",
            "conversation_id": "jm_conv_002",
            "buyer_nick": "jd_buyer_002",
            "source": "dom",
        }
        msg = parse_dom_message(raw)
        assert msg is not None

        dedupe = DedupHandler()
        assert await dedupe.handle(msg, {}) is not None

        ai_handler = AIReplyHandler(MockAIClient())
        context: dict[str, Any] = {}
        await ai_handler.handle(msg, context)
        assert context["ai_response"].action == AIAction.REPLY

        channel = MockChannel(PlatformType.JINGMAI)
        await channel.send_text(msg.conversation_id, context["ai_response"].text)
        assert len(MockChannel.sent_messages) == 1


# === 飞鸽 Mock 测试 ===

class TestFeigeMock:
    def test_parse_api_message(self):
        raw = {
            "msg_id": "fg_msg_001",
            "content": "这个有优惠吗？",
            "msg_type": 1,
            "from_user_id": "dy_buyer_001",
            "from_user_name": "抖音买家",
            "conversation_id": "fg_conv_001",
            "create_time": 1700000000,
        }
        msg = parse_api_message(raw)
        assert msg is not None
        assert msg.platform == PlatformType.FEIGE
        assert msg.content == "这个有优惠吗？"
        assert msg.sender_name == "抖音买家"

    @pytest.mark.asyncio
    async def test_full_pipeline(self):
        raw = {
            "msg_id": "fg_msg_002",
            "content": "包邮吗？",
            "msg_type": 1,
            "from_user_id": "dy_buyer_002",
            "conversation_id": "fg_conv_002",
        }
        msg = parse_api_message(raw)
        assert msg is not None

        ai_handler = AIReplyHandler(MockAIClient())
        context: dict[str, Any] = {}
        await ai_handler.handle(msg, context)
        assert context["ai_response"].action == AIAction.REPLY

        channel = MockChannel(PlatformType.FEIGE)
        await channel.send_text(msg.conversation_id, context["ai_response"].text)
        assert len(MockChannel.sent_messages) == 1
        assert "包邮" in MockChannel.sent_messages[0][1]


# === 综合测试 ===

class TestCrossPlatform:
    @pytest.mark.asyncio
    async def test_all_platforms_pipeline(self):
        """测试所有平台的消息都能走完整个处理链"""
        test_messages = [
            (parse_titan_message, {
                "data": {"msgId": "t1", "fromId": "b1", "toId": "c1", "content": "你好", "contentType": 1}
            }),
            (parse_rpa_screenshot_text, {
                "customer_id": "b2", "extracted_text": "在吗"
            }),
            (parse_dom_message, {
                "content": "发货了吗", "conversation_id": "c3", "source": "dom"
            }),
            (parse_api_message, {
                "msg_id": "t4", "content": "有优惠吗", "msg_type": 1, "from_user_id": "b4", "conversation_id": "c4"
            }),
        ]

        for parser, raw in test_messages:
            msg = parser(raw)
            assert msg is not None, f"Parser {parser.__name__} failed"

            # 完整处理链
            dedupe = DedupHandler()
            assert await dedupe.handle(msg, {}) is not None

            sys_filter = SystemMessageFilter()
            assert await sys_filter.handle(msg, {}) is not None

            ai_handler = AIReplyHandler(MockAIClient())
            context: dict[str, Any] = {}
            await ai_handler.handle(msg, context)
            assert "ai_response" in context
