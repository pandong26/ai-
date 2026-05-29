"""飞鸽消息发送器"""
from __future__ import annotations

from typing import Any

from loguru import logger

from ...core.models import SendResult
from .api_client import FeigeApiClient


class FeigeSender:
    """飞鸽消息发送器

    通过抖店开放平台 API 发送消息。
    """

    def __init__(self, api_client: FeigeApiClient) -> None:
        self._api = api_client

    async def send_text(
        self, conversation_id: str, text: str, **kwargs: Any
    ) -> SendResult:
        try:
            result = await self._api.send_message(
                conversation_id=conversation_id,
                content=text,
                msg_type=1,
            )
            err_no = result.get("err_no", -1)
            if err_no == 0:
                msg_id = result.get("data", {}).get("msg_id")
                logger.info(f"[Feige] Sent message to {conversation_id}")
                return SendResult(success=True, message_id=msg_id, raw_response=result)
            else:
                error = result.get("message", "Unknown error")
                logger.error(f"[Feige] Send failed: {error}")
                return SendResult(success=False, error=error, raw_response=result)
        except Exception as e:
            logger.error(f"[Feige] Send error: {e}")
            return SendResult(success=False, error=str(e))

    async def send_image(
        self, conversation_id: str, image_path_or_url: str, **kwargs: Any
    ) -> SendResult:
        """发送图片消息"""
        try:
            result = await self._api.send_message(
                conversation_id=conversation_id,
                content=image_path_or_url,
                msg_type=2,
            )
            err_no = result.get("err_no", -1)
            if err_no == 0:
                return SendResult(success=True, raw_response=result)
            return SendResult(success=False, error=result.get("message", ""), raw_response=result)
        except Exception as e:
            return SendResult(success=False, error=str(e))

    async def transfer_to_human(
        self, conversation_id: str, reason: str | None = None, **kwargs: Any
    ) -> SendResult:
        try:
            result = await self._api.transfer_to_human(conversation_id)
            err_no = result.get("err_no", -1)
            if err_no == 0:
                return SendResult(success=True, raw_response=result)
            return SendResult(success=False, error=result.get("message", ""), raw_response=result)
        except Exception as e:
            return SendResult(success=False, error=str(e))
