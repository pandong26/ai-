"""订单查询工具"""
from __future__ import annotations

from typing import Any


async def lookup_order(
    order_id: str,
    platform: str = "",
    **kwargs: Any,
) -> dict[str, Any]:
    """查询订单信息

    第一版提供接口骨架，后续对接各平台订单 API。
    """
    # TODO: 对接各平台订单 API
    return {
        "order_id": order_id,
        "platform": platform,
        "status": "unknown",
        "message": "订单查询功能暂未实现",
    }
