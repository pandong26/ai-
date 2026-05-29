"""应用配置"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv


class AppConfig(BaseSettings):
    """应用配置"""
    name: str = "multi-platform-ai-cs"
    data_dir: str = "./data"
    log_dir: str = "./logs"


class AIConfig(BaseSettings):
    """AI 配置"""
    provider: str = "openai_compatible"
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4.1-mini"
    api_key_env: str = "OPENAI_API_KEY"
    # Dify
    chat_api_url: str = "https://api.dify.ai/v1/chat-messages"
    workflow_api_url: str = "https://api.dify.ai/v1/workflows/run"
    file_upload_url: str = "https://api.dify.ai/v1/files/upload"
    dify_api_key_env: str = "DIFY_API_KEY"
    dify_vision_api_key_env: str = "DIFY_VISION_API_KEY"


class PlatformConfig(BaseSettings):
    """平台配置"""
    enabled: bool = True
    mode: str = "playwright"
    login_url: str = ""
    app_key: str = ""
    app_secret_env: str = ""


class CaptureConfig(BaseSettings):
    """捕获配置"""
    default_mode: str = "playwright"
    browser_user_data_dir: str = "./data/browser_profiles"


class UIConfig(BaseSettings):
    """UI 配置"""
    enabled: bool = True


class Settings:
    """全局设置"""

    def __init__(self, config_path: str = "config.yaml") -> None:
        load_dotenv()
        self._raw: dict[str, Any] = {}
        self._load(config_path)

    def _load(self, config_path: str) -> None:
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                self._raw = yaml.safe_load(f) or {}

    @property
    def app(self) -> AppConfig:
        return AppConfig(**self._raw.get("app", {}))

    @property
    def ai(self) -> AIConfig:
        return AIConfig(**self._raw.get("ai", {}))

    @property
    def capture(self) -> CaptureConfig:
        return CaptureConfig(**self._raw.get("capture", {}))

    @property
    def ui(self) -> UIConfig:
        return UIConfig(**self._raw.get("ui", {}))

    def platform(self, name: str) -> PlatformConfig:
        return PlatformConfig(**self._raw.get("platforms", {}).get(name, {}))

    def get_ai_api_key(self) -> str:
        env_name = self.ai.api_key_env
        return os.environ.get(env_name, "")

    def get_dify_api_key(self) -> str:
        env_name = self.ai.dify_api_key_env
        return os.environ.get(env_name, "")

    def get_dify_vision_api_key(self) -> str:
        env_name = self.ai.dify_vision_api_key_env
        return os.environ.get(env_name, "")
