"""截图 OCR 工具

支持使用 AI（Dify Vision 或 OpenAI Vision）从截图中提取文本。
"""
from __future__ import annotations

import os
from typing import Any

from loguru import logger


async def extract_text_from_screenshot(
    image_path: str,
    ai_client: Any = None,
    prompt: str = "请提取这张聊天截图中的所有文字内容，按照聊天记录格式输出。",
) -> str | None:
    """从截图中提取文本

    Args:
        image_path: 截图文件路径
        ai_client: AI 客户端（需要支持 chat_with_image）
        prompt: 提取提示词

    Returns:
        提取的文本内容
    """
    if not os.path.exists(image_path):
        logger.error(f"Screenshot not found: {image_path}")
        return None

    if not ai_client:
        logger.error("No AI client provided for screenshot OCR")
        return None

    try:
        response = await ai_client.chat_with_image(
            message=prompt,
            image_path=image_path,
        )
        return response.text if response else None
    except Exception as e:
        logger.error(f"Screenshot OCR error: {e}")
        return None
