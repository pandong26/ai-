"""设置面板"""
from __future__ import annotations

from typing import Any


class SettingsPanel:
    """设置面板

    管理 AI 配置、平台配置、敏感词等。
    """

    def __init__(self, settings: Any = None) -> None:
        self._settings = settings

    def get_ai_config(self) -> dict[str, Any]:
        if self._settings:
            ai = self._settings.ai
            return {
                "provider": ai.provider,
                "model": ai.model,
                "base_url": ai.base_url,
            }
        return {}

    def get_platform_config(self, platform: str) -> dict[str, Any]:
        if self._settings:
            cfg = self._settings.platform(platform)
            return {"enabled": cfg.enabled, "mode": cfg.mode}
        return {}
