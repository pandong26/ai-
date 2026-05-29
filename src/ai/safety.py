"""AI 回复安全校验"""
from __future__ import annotations

import json
import re

from loguru import logger

from ..core.enums import AIAction
from .base import AIResponse


def validate_response(raw_text: str) -> AIResponse:
    """解析并校验 AI 回复

    AI 应返回 JSON 格式：
    {"action": "reply|transfer|ignore", "text": "...", "confidence": 0.8, "reason": "..."}
    """
    # 尝试解析 JSON
    parsed = _try_parse_json(raw_text)
    if parsed:
        action_str = parsed.get("action", "reply")
        action = _parse_action(action_str)
        return AIResponse(
            action=action,
            text=parsed.get("text", raw_text),
            confidence=float(parsed.get("confidence", 0.5)),
            reason=parsed.get("reason", ""),
        )

    # JSON 解析失败，尝试从文本中提取
    action = _detect_action_from_text(raw_text)
    return AIResponse(
        action=action,
        text=raw_text,
        confidence=0.3,
        reason="json_parse_failed",
    )


def _try_parse_json(text: str) -> dict | None:
    """尝试解析 JSON，支持从 markdown code block 中提取"""
    # 直接解析
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass

    # 从 ```json ... ``` 中提取
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # 从 { ... } 中提取
    match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    return None


def _parse_action(action_str: str) -> AIAction:
    """解析动作字符串"""
    mapping = {
        "reply": AIAction.REPLY,
        "transfer": AIAction.TRANSFER,
        "ignore": AIAction.IGNORE,
    }
    return mapping.get(action_str.lower(), AIAction.REPLY)


def _detect_action_from_text(text: str) -> AIAction:
    """从文本内容推断动作"""
    transfer_keywords = ["转人工", "需要转人工", "转接人工", "人工客服"]
    for kw in transfer_keywords:
        if kw in text:
            return AIAction.TRANSFER
    return AIAction.REPLY


def check_sensitive_words(text: str, sensitive_words: list[str] | None = None) -> bool:
    """检查是否包含敏感词"""
    if not sensitive_words:
        return False
    for word in sensitive_words:
        if word in text:
            return True
    return False
