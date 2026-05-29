"""Browser 模块"""
from .injectors import inject_script, inject_websocket_interceptor
from .selectors import SELECTORS_MAP, PlatformSelectors
from .session import BrowserSession

__all__ = [
    "BrowserSession",
    "inject_websocket_interceptor",
    "inject_script",
    "PlatformSelectors",
    "SELECTORS_MAP",
]
