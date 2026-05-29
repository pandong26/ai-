"""AI 客户端基类"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel

from ..core.enums import AIAction


class AIResponse(BaseModel):
    """AI 回复结构"""
    action: AIAction = AIAction.REPLY
    text: str = ""
    confidence: float = 0.0
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "action": self.action.value,
            "text": self.text,
            "confidence": self.confidence,
            "reason": self.reason,
        }


class BaseAIClient(ABC):
    """AI 客户端抽象基类"""

    @abstractmethod
    async def chat(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> AIResponse:
        """发送消息并获取 AI 回复"""
        ...

    async def chat_with_image(
        self,
        message: str,
        image_path: str,
        history: list[dict[str, str]] | None = None,
        **kwargs: Any,
    ) -> AIResponse:
        """发送图片+文字并获取 AI 回复（默认不支持）"""
        return AIResponse(
            action=AIAction.REPLY,
            text="当前 AI 后端不支持图片识别",
            confidence=0.0,
            reason="vision_not_supported",
        )

    async def close(self) -> None:
        """释放资源"""
        pass
