"""账号面板"""
from __future__ import annotations

from typing import Any


class AccountPanel:
    """账号管理面板

    管理多平台多账号的登录状态。
    第一版提供骨架，后续在 UI 中集成。
    """

    def __init__(self) -> None:
        self._accounts: list[dict[str, Any]] = []

    def add_account(self, platform: str, account_id: str, name: str = "") -> None:
        self._accounts.append({
            "platform": platform,
            "account_id": account_id,
            "name": name,
            "status": "offline",
        })

    def list_accounts(self) -> list[dict[str, Any]]:
        return self._accounts

    def update_status(self, account_id: str, status: str) -> None:
        for acc in self._accounts:
            if acc["account_id"] == account_id:
                acc["status"] = status
                break
