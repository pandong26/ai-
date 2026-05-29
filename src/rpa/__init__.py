"""RPA 模块"""
from .base import BaseRpaAdapter
from .clicknium_adapter import ClickniumAdapter
from .screenshot_ocr import extract_text_from_screenshot

__all__ = ["BaseRpaAdapter", "ClickniumAdapter", "extract_text_from_screenshot"]
