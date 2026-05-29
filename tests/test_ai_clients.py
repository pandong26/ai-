"""AI 客户端测试"""
import pytest

from src.ai.safety import validate_response, _try_parse_json
from src.ai.base import AIResponse
from src.core.enums import AIAction


class TestSafetyValidation:
    def test_parse_valid_json(self):
        raw = '{"action": "reply", "text": "你好", "confidence": 0.9, "reason": "常见问题"}'
        result = validate_response(raw)
        assert result.action == AIAction.REPLY
        assert result.text == "你好"
        assert result.confidence == 0.9

    def test_parse_json_with_markdown(self):
        raw = '```json\n{"action": "transfer", "text": "转人工", "confidence": 0.3, "reason": "复杂问题"}\n```'
        result = validate_response(raw)
        assert result.action == AIAction.TRANSFER

    def test_parse_json_with_extra_text(self):
        raw = '根据分析，回复如下：{"action": "reply", "text": "好的", "confidence": 0.8, "reason": "确认"}'
        result = validate_response(raw)
        assert result.action == AIAction.REPLY
        assert result.text == "好的"

    def test_fallback_plain_text(self):
        raw = "你好，请问有什么可以帮您？"
        result = validate_response(raw)
        assert result.action == AIAction.REPLY
        assert result.text == "你好，请问有什么可以帮您？"
        assert result.confidence == 0.3  # low confidence for unstructured

    def test_detect_transfer_in_text(self):
        raw = "这个问题需要转人工处理"
        result = validate_response(raw)
        assert result.action == AIAction.TRANSFER

    def test_ignore_action(self):
        raw = '{"action": "ignore", "text": "", "confidence": 0.9, "reason": "系统消息"}'
        result = validate_response(raw)
        assert result.action == AIAction.IGNORE

    def test_try_parse_json_valid(self):
        result = _try_parse_json('{"key": "value"}')
        assert result == {"key": "value"}

    def test_try_parse_json_invalid(self):
        result = _try_parse_json("not json")
        assert result is None

    def test_ai_response_model(self):
        resp = AIResponse(
            action=AIAction.REPLY,
            text="测试",
            confidence=0.8,
            reason="test",
        )
        d = resp.to_dict()
        assert d["action"] == "reply"
        assert d["text"] == "测试"
