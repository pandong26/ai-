"""枚举定义"""
from enum import Enum


class PlatformType(str, Enum):
    """电商平台类型"""
    PINDUODUO = "pinduoduo"
    QIANNIU = "qianniu"
    JINGMAI = "jingmai"
    FEIGE = "feige"


class MessageType(str, Enum):
    """消息类型"""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    GOODS_CARD = "goods_card"
    ORDER_CARD = "order_card"
    SYSTEM = "system"
    UNKNOWN = "unknown"


class Direction(str, Enum):
    """消息方向"""
    INBOUND = "inbound"   # 买家 -> 客服
    OUTBOUND = "outbound"  # 客服 -> 买家


class CaptureMode(str, Enum):
    """消息捕获模式"""
    OFFICIAL_API = "official_api"
    PLAYWRIGHT = "playwright"
    WEBVIEW_JS = "webview_js"
    RPA_SCREENSHOT = "rpa_screenshot"
    MANUAL = "manual"


class AIAction(str, Enum):
    """AI 回复动作"""
    REPLY = "reply"
    TRANSFER = "transfer"
    IGNORE = "ignore"
