"""会话面板"""
from __future__ import annotations

from typing import Any


class ConversationPanel:
    """会话面板

    显示活跃会话列表和消息流。
    """

    def __init__(self) -> None:
        self._conversations: list[dict[str, Any]] = []
        self._current_conversation: str | None = None

    def set_conversations(self, conversations: list[dict[str, Any]]) -> None:
        self._conversations = conversations

    def select_conversation(self, conversation_id: str) -> None:
        self._current_conversation = conversation_id

    def get_current(self) -> str | None:
        return self._current_conversation
