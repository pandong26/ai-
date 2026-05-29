"""Dify 客户端

借鉴 dify-on-qianniu 的接入方式：
- 文本消息走 Chat API
- 截图类消息先上传图片到 Dify，再调用 Vision Workflow
"""
from __future__ import annotations

import os
from typing import Any

import aiohttp
from loguru import logger

from ..core.enums import AIAction
from .base import AIResponse, BaseAIClient
from .safety import validate_response


class DifyClient(BaseAIClient):
    """Dify AI 后端客户端

    支持：
    - Chat API: 文本对话
    - Vision Workflow: 图片识别（截图 -> 文本提取）
    - File Upload: 文件上传
    """

    def __init__(
        self,
        chat_api_url: str = "https://api.dify.ai/v1/chat-messages",
        workflow_api_url: str = "https://api.dify.ai/v1/workflows/run",
        file_upload_url: str = "https://api.dify.ai/v1/files/upload",
        api_key: str = "",
        vision_api_key: str = "",
    ) -> None:
        self.chat_api_url = chat_api_url
        self.workflow_api_url = workflow_api_url
        self.file_upload_url = file_upload_url
        self.api_key = api_key
        self.vision_api_key = vision_api_key
        self._session: aiohttp.ClientSession | None = None

    async def _get_session(self) -> aiohttp.ClientSession:
        if not self._session:
            self._session = aiohttp.ClientSession()
        return self._session

    async def chat(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> AIResponse:
        """调用 Dify Chat API"""
        session = await self._get_session()
        user_id = kwargs.get("user_id", "default_user")

        payload = {
            "inputs": {},
            "query": message,
            "user": user_id,
            "response_mode": "blocking",
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with session.post(
                self.chat_api_url, json=payload, headers=headers
            ) as resp:
                data = await resp.json()
                answer = data.get("answer", "")
                return validate_response(answer)

        except Exception as e:
            logger.error(f"[Dify] Chat error: {e}")
            return AIResponse(
                action=AIAction.TRANSFER,
                text="抱歉，AI 服务暂时不可用。",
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
        """上传图片到 Dify 并调用 Vision Workflow 识别内容"""
        user_id = kwargs.get("user_id", "default_user")

        # 第一步：上传文件
        file_id = await self._upload_file(image_path, user_id)
        if not file_id:
            return AIResponse(
                action=AIAction.REPLY,
                text="图片上传失败",
                confidence=0.0,
                reason="file_upload_failed",
            )

        # 第二步：调用 Vision Workflow
        session = await self._get_session()
        payload = {
            "inputs": {
                "input": {
                    "transfer_method": "local_file",
                    "upload_file_id": file_id,
                    "type": "image",
                }
            },
            "response_mode": "blocking",
            "user": user_id,
        }

        headers = {
            "Authorization": f"Bearer {self.vision_api_key or self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with session.post(
                self.workflow_api_url, json=payload, headers=headers
            ) as resp:
                data = await resp.json()
                extracted_text = data.get("data", {}).get("outputs", "")

                if extracted_text:
                    # 用提取的文本调用 Chat API 生成回复
                    return await self.chat(extracted_text, history=history, user_id=user_id)
                else:
                    return AIResponse(
                        action=AIAction.REPLY,
                        text="无法从图片中提取内容",
                        confidence=0.0,
                        reason="vision_extraction_empty",
                    )
        except Exception as e:
            logger.error(f"[Dify] Vision workflow error: {e}")
            return AIResponse(
                action=AIAction.TRANSFER,
                text="图片识别失败",
                confidence=0.0,
                reason=f"vision_error: {e}",
            )

    async def _upload_file(self, file_path: str, user_id: str) -> str | None:
        """上传文件到 Dify"""
        if not os.path.exists(file_path):
            return None

        session = await self._get_session()
        headers = {"Authorization": f"Bearer {self.vision_api_key or self.api_key}"}

        try:
            data = aiohttp.FormData()
            data.add_field("user", user_id)
            with open(file_path, "rb") as f:
                data.add_field(
                    "file", f,
                    filename=os.path.basename(file_path),
                    content_type="image/png",
                )
                async with session.post(
                    self.file_upload_url, headers=headers, data=data
                ) as resp:
                    result = await resp.json()
                    return result.get("id")
        except Exception as e:
            logger.error(f"[Dify] File upload error: {e}")
            return None

    async def close(self) -> None:
        if self._session:
            await self._session.close()
            self._session = None
