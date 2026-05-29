"""Prompt 构建器"""
from __future__ import annotations

from typing import Any


def build_system_prompt(
    shop_name: str = "",
    platform: str = "",
    business_hours: str = "8:00-23:00",
    extra_instructions: str = "",
) -> str:
    """构建系统提示词"""
    prompt = f"""你是一个专业的电商客服助手，正在为「{shop_name or '店铺'}」提供客服服务。
平台：{platform or '电商平台'}
工作时间：{business_hours}

回复要求：
1. 回复必须是 JSON 格式：{{"action": "reply|transfer|ignore", "text": "回复内容", "confidence": 0.0-1.0, "reason": "原因"}}
2. action 说明：
   - reply: 正常回复买家
   - transfer: 需要转人工（如投诉、退款纠纷、复杂问题、买家明确要求人工）
   - ignore: 忽略（如系统消息、无意义内容）
3. confidence: 回复置信度，低于 0.6 时建议转人工
4. 回复内容要简洁、专业、友好
5. 不要承诺无法兑现的事项
6. 如果不确定，宁可转人工也不要给出错误信息"""

    if extra_instructions:
        prompt += f"\n\n{extra_instructions}"

    return prompt


def build_user_message_with_context(
    message: str,
    product_info: str | None = None,
    knowledge_context: str | None = None,
    conversation_summary: str | None = None,
) -> str:
    """构建带上下文的用户消息"""
    parts = []

    if conversation_summary:
        parts.append(f"[对话摘要] {conversation_summary}")

    if product_info:
        parts.append(f"[相关商品信息]\n{product_info}")

    if knowledge_context:
        parts.append(f"[知识库参考]\n{knowledge_context}")

    parts.append(f"[买家消息] {message}")

    return "\n\n".join(parts)
