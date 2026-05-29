"""OpenAI 兼容接口客户端"""
from __future__ import annotations

import json
from typing import Any

from loguru import logger
from openai import AsyncOpenAI

from ..core.enums import AIAction
from .base import AIResponse, BaseAIClient
from .safety import validate_response

DEFAULT_SYSTEM_PROMPT = """你是一个专业的电商客服助手。请根据买家的问题给出准确、友好的回复。

回复要求：
1. 回复必须是 JSON 格式：{"action": "reply|transfer|ignore", "text": "回复内容", "confidence": 0.0-1.0, "reason": "原因"}
2. action 说明：
   - reply: 正常回复买家
   - transfer: 需要转人工（如投诉、退款纠纷、复杂问题）
   - ignore: 忽略（如系统消息、无意义内容）
3. confidence: 回复置信度，低于 0.6 时建议转人工
4. 回复内容要简洁、专业、友好
5. 不要承诺无法兑现的事项
"""


class OpenAICompatibleClient(BaseAIClient):
    """OpenAI 兼容接口客户端

    支持所有兼容 OpenAI API 格式的服务：
    - OpenAI
    - Azure OpenAI
    - 本地模型（如 Ollama, vLLM, LocalAI）
    - 其他兼容服务
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4.1-mini",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        system_prompt: str | None = None,
    ) -> None:
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.system_prompt = system_prompt or DEFAULT_SYSTEM_PROMPT
        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url)

    async def chat(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> AIResponse:
        """发送消息并获取 AI 回复"""
        messages: list[dict[str, str]] = []

        # 系统提示
        messages.append({
            "role": "system",
            "content": system_prompt or self.system_prompt,
        })

        # 历史消息
        if history:
            messages.extend(history)

        # 当前消息
        messages.append({"role": "user", "content": message})

        try:
            response = await self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

            content = response.choices[0].message.content or ""
            return validate_response(content)

        except Exception as e:
            logger.error(f"[OpenAI] Chat error: {e}")
            return AIResponse(
                action=AIAction.TRANSFER,
                text="抱歉，AI 服务暂时不可用，请稍后再试。",
                confidence=0.0,
                reason=f"error: {e}",
            )

    async def chat_with_image(
        self,
        message: str,
        image_path: str,
        history: list[dict[str, str]] | None = None,
        **kwargs: Any,
    ) -> AIResponse:
        """发送图片+文字（使用 vision 模型）"""
        import base64
        from pathlib import Path

        try:
            img_data = Path(image_path).read_bytes()
            b64_img = base64.b64encode(img_data).decode()
            ext = Path(image_path).suffix.lower()
            mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg"}.get(
                ext.lstrip("."), "image/png"
            )

            messages: list[dict[str, Any]] = [
                {"role": "system", "content": self.system_prompt},
            ]
            if history:
                messages.extend(history)

            messages.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": message},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime};base64,{b64_img}"},
                    },
                ],
            })

            response = await self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

            content = response.choices[0].message.content or ""
            return validate_response(content)

        except Exception as e:
            logger.error(f"[OpenAI] Vision chat error: {e}")
            return AIResponse(
                action=AIAction.TRANSFER,
                text="图片识别失败，请稍后再试。",
                confidence=0.0,
                reason=f"vision_error: {e}",
            )

    async def close(self) -> None:
        await self._client.close()
