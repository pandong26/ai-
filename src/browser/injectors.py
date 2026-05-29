"""JS 注入器

用于向页面注入自定义 JavaScript 脚本，
实现消息拦截、DOM 操作等功能。
"""
from __future__ import annotations

from typing import Any

from loguru import logger


# 通用 WebSocket 拦截脚本
WEBSOCKET_INTERCEPT_JS = """
(function() {
    const originalWS = window.WebSocket;
    window.WebSocket = function(url, protocols) {
        const ws = new originalWS(url, protocols);

        ws.addEventListener('message', function(event) {
            try {
                let data = event.data;
                if (typeof data === 'string') {
                    window.postMessage({
                        type: 'WS_MESSAGE_RECEIVED',
                        data: data,
                        url: url
                    }, '*');
                }
            } catch(e) {}
        });

        const originalSend = ws.send;
        ws.send = function(data) {
            try {
                window.postMessage({
                    type: 'WS_MESSAGE_SENT',
                    data: typeof data === 'string' ? data : '[binary]',
                    url: url
                }, '*');
            } catch(e) {}
            originalSend.call(this, data);
        };

        return ws;
    };
})();
"""


async def inject_websocket_interceptor(page: Any) -> None:
    """注入 WebSocket 拦截脚本"""
    try:
        await page.evaluate(WEBSOCKET_INTERCEPT_JS)
        logger.info("WebSocket interceptor injected")
    except Exception as e:
        logger.error(f"Failed to inject WebSocket interceptor: {e}")


async def inject_script(page: Any, script: str) -> None:
    """注入自定义脚本"""
    try:
        await page.evaluate(script)
        logger.info("Custom script injected")
    except Exception as e:
        logger.error(f"Failed to inject script: {e}")
