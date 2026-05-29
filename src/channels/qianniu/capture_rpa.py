"""千牛 RPA 截图捕获（基于 Clicknium）

借鉴 dify-on-qianniu 方案：
1. 检测千牛客户端新消息通知
2. 截取聊天区域
3. 调用 AI（Dify Vision）提取文本
4. 生成回复并发送
"""
from __future__ import annotations

import asyncio
import os
import time
from datetime import datetime
from typing import Any, Callable, Coroutine

from loguru import logger

MessageCallback = Callable[[dict[str, Any]], Coroutine[Any, Any, None]]


class QianniuRpaCapture:
    """千牛 RPA 截图捕获

    需要 Clicknium 许可证和预先录制的界面元素定位器。
    """

    def __init__(
        self,
        check_interval: float = 2.0,
        screenshots_dir: str = "./screenshots",
    ) -> None:
        self.check_interval = check_interval
        self.screenshots_dir = screenshots_dir
        self._callback: MessageCallback | None = None
        self._running = False
        self._cc: Any = None
        self._locator: Any = None

    def on_message(self, callback: MessageCallback) -> None:
        self._callback = callback

    async def start(self) -> None:
        """启动 RPA 监控"""
        try:
            from clicknium import clicknium as cc, locator
            self._cc = cc
            self._locator = locator
        except ImportError:
            logger.error("[QN-RPA] clicknium 未安装，请运行: pip install clicknium")
            return

        os.makedirs(self.screenshots_dir, exist_ok=True)
        self._running = True
        logger.info("[QN-RPA] Started, monitoring for new messages...")

        # 启动监控循环
        asyncio.create_task(self._monitor_loop())

    async def stop(self) -> None:
        self._running = False
        logger.info("[QN-RPA] Stopped")

    async def _monitor_loop(self) -> None:
        """主监控循环"""
        while self._running:
            try:
                has_new, customer_id = self._check_new_message()
                if has_new and customer_id:
                    screenshot_path = self._capture_chat(customer_id)
                    if screenshot_path and self._callback:
                        await self._callback({
                            "customer_id": customer_id,
                            "screenshot_path": screenshot_path,
                            "source": "rpa_screenshot",
                            "needs_vision": True,
                        })
                await asyncio.sleep(self.check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"[QN-RPA] Monitor error: {e}")
                await asyncio.sleep(self.check_interval)

    def _check_new_message(self) -> tuple[bool, str | None]:
        """检测新消息通知"""
        try:
            if self._cc.is_existing(self._locator.aliworkbench.new_message):
                elem = self._locator.aliworkbench.current_user
                customer_id = elem.get_text() if elem else None
                return True, customer_id or f"customer_{int(time.time())}"
            return False, None
        except Exception as e:
            logger.debug(f"[QN-RPA] Check new message error: {e}")
            return False, None

    def _capture_chat(self, customer_id: str) -> str | None:
        """截取聊天区域"""
        try:
            if self._cc.is_existing(self._locator.aliworkbench.chat_window):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = os.path.join(
                    self.screenshots_dir, f"{customer_id}_{timestamp}.png"
                )
                chat_elem = self._locator.aliworkbench.chat_window
                chat_elem.save_to_image(filename)
                logger.info(f"[QN-RPA] Screenshot saved: {filename}")
                return filename
            return None
        except Exception as e:
            logger.error(f"[QN-RPA] Capture failed: {e}")
            return None
