"""飞鸽/抖店开放平台 API 客户端"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any

import aiohttp
from loguru import logger


class FeigeApiClient:
    """飞鸽/抖店开放平台 HTTP API 封装

    抖店开放平台文档: https://op.jinritemai.com/

    如果暂时没有真实 API Key，设置 mock=True 使用 mock 模式。
    """

    def __init__(
        self,
        app_key: str = "",
        app_secret: str = "",
        base_url: str = "https://openapi-fxg.jinritemai.com",
        mock: bool = True,
    ) -> None:
        self.app_key = app_key
        self.app_secret = app_secret
        self.base_url = base_url.rstrip("/")
        self.mock = mock
        self._session: aiohttp.ClientSession | None = None
        self._access_token: str = ""

    async def init_session(self) -> None:
        if not self._session:
            self._session = aiohttp.ClientSession()

    async def close(self) -> None:
        if self._session:
            await self._session.close()
            self._session = None

    def _sign(self, method: str, path: str, params: dict[str, Any]) -> str:
        """生成请求签名"""
        sorted_params = sorted(params.items())
        sign_str = f"{self.app_secret}{method}{path}"
        for k, v in sorted_params:
            sign_str += f"{k}{v}"
        sign_str += self.app_secret
        return hmac.new(
            self.app_secret.encode(), sign_str.encode(), hashlib.sha256
        ).hexdigest()

    async def _request(
        self, method: str, path: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """发送 API 请求"""
        if self.mock:
            return self._mock_response(path, params)

        await self.init_session()
        params = params or {}
        params["app_key"] = self.app_key
        params["timestamp"] = str(int(time.time()))
        params["v"] = "2"
        if self._access_token:
            params["access_token"] = self._access_token

        url = f"{self.base_url}{path}"

        try:
            async with self._session.request(
                method, url, json=params if method == "POST" else None,
                params=params if method == "GET" else None,
            ) as resp:
                data = await resp.json()
                return data
        except Exception as e:
            logger.error(f"[Feige] API request failed: {e}")
            return {"error": str(e)}

    def _mock_response(self, path: str, params: dict[str, Any] | None) -> dict[str, Any]:
        """Mock 响应"""
        if "message" in path and "list" in path:
            return {
                "data": {
                    "messages": [
                        {
                            "msg_id": "mock_msg_001",
                            "content": "你好，请问这个有货吗？",
                            "msg_type": 1,
                            "from_user_id": "buyer_001",
                            "from_user_name": "测试买家",
                            "conversation_id": "conv_001",
                            "create_time": int(time.time()),
                        }
                    ],
                    "has_more": False,
                },
                "err_no": 0,
            }
        if "message" in path and "send" in path:
            return {
                "data": {"msg_id": f"mock_sent_{int(time.time())}"},
                "err_no": 0,
            }
        return {"data": {}, "err_no": 0}

    async def get_messages(
        self, conversation_id: str, cursor: str = "", limit: int = 20
    ) -> dict[str, Any]:
        """获取会话消息列表"""
        return await self._request("POST", "/message/list", {
            "conversation_id": conversation_id,
            "cursor": cursor,
            "limit": limit,
        })

    async def send_message(
        self, conversation_id: str, content: str, msg_type: int = 1
    ) -> dict[str, Any]:
        """发送消息"""
        return await self._request("POST", "/message/send", {
            "conversation_id": conversation_id,
            "content": content,
            "msg_type": msg_type,
        })

    async def get_conversations(self, cursor: str = "", limit: int = 20) -> dict[str, Any]:
        """获取会话列表"""
        return await self._request("POST", "/conversation/list", {
            "cursor": cursor,
            "limit": limit,
        })

    async def transfer_to_human(self, conversation_id: str) -> dict[str, Any]:
        """转人工"""
        return await self._request("POST", "/conversation/transfer", {
            "conversation_id": conversation_id,
        })
