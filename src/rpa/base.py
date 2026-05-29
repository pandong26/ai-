"""RPA 基类"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseRpaAdapter(ABC):
    """RPA 适配器基类"""

    @abstractmethod
    async def detect_new_message(self) -> tuple[bool, str | None]:
        """检测新消息，返回 (是否有新消息, 客户ID)"""
        ...

    @abstractmethod
    async def capture_chat(self, customer_id: str) -> str | None:
        """截取聊天区域，返回截图路径"""
        ...

    @abstractmethod
    async def send_text(self, text: str) -> bool:
        """发送文本消息"""
        ...

    @abstractmethod
    async def click_transfer_button(self) -> bool:
        """点击转人工按钮"""
        ...

    @abstractmethod
    async def click_customer(self, customer_id: str) -> bool:
        """点击客户会话"""
        ...
