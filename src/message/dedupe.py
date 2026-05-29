"""消息去重"""
from __future__ import annotations

import time
from collections import OrderedDict

from loguru import logger

from ..core.models import CustomerMessage


class MessageDeduplicator:
    """消息去重器

    基于 dedupe_key 的滑动窗口去重。
    """

    def __init__(self, window_seconds: int = 300, max_size: int = 10000) -> None:
        self.window_seconds = window_seconds
        self.max_size = max_size
        self._seen: OrderedDict[str, float] = OrderedDict()

    def is_duplicate(self, message: CustomerMessage) -> bool:
        """检查消息是否重复"""
        self._cleanup()

        key = message.dedupe_key
        if key in self._seen:
            logger.debug(f"Duplicate message detected: {message.id}")
            return True

        self._seen[key] = time.time()
        return False

    def _cleanup(self) -> None:
        """清理过期条目"""
        now = time.time()
        cutoff = now - self.window_seconds

        # 清理过期
        while self._seen:
            key, ts = next(iter(self._seen.items()))
            if ts < cutoff:
                self._seen.popitem(last=False)
            else:
                break

        # 限制大小
        while len(self._seen) > self.max_size:
            self._seen.popitem(last=False)
