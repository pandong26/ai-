"""平台页面选择器配置

各平台页面元素的 CSS/XPath 选择器。
这些选择器需要根据平台页面实际结构调整。
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PlatformSelectors:
    """平台页面选择器"""
    chat_input: str = ""
    send_button: str = ""
    message_list: str = ""
    unread_badge: str = ""
    customer_name: str = ""
    transfer_button: str = ""


PDD_SELECTORS = PlatformSelectors(
    chat_input="textarea.chat-input, #replyTextarea, .msg-input textarea",
    send_button=".send-btn, button.send, .chat-send-btn",
    message_list=".message-list, .chat-messages",
    unread_badge=".unread-badge, .msg-unread",
    customer_name=".customer-name, .buyer-name",
    transfer_button=".transfer-btn",
)

QIANNIU_SELECTORS = PlatformSelectors(
    chat_input="textarea.reply-input, #replyTextarea, .chat-input",
    send_button=".send-btn, button.send",
    message_list=".message-list, .chat-content",
    unread_badge=".unread-badge, .msg-unread, [data-unread]",
    customer_name=".customer-name, .buyer-nick",
    transfer_button=".transfer-btn, button.transfer",
)

JINGMAI_SELECTORS = PlatformSelectors(
    chat_input="textarea.chat-input, .reply-editor textarea, #replyContent",
    send_button=".send-btn, button.send, .btn-send",
    message_list=".message-content, .msg-text, .chat-message",
    unread_badge=".unread-badge, .msg-unread",
    customer_name=".buyer-nick, .customer-name",
    transfer_button=".transfer-btn",
)

FEIGE_SELECTORS = PlatformSelectors(
    chat_input=".chat-input textarea, #replyInput",
    send_button=".send-btn, .btn-send",
    message_list=".message-list, .im-messages",
    unread_badge=".unread, .msg-badge",
    customer_name=".user-name, .buyer-name",
    transfer_button=".transfer-btn",
)

SELECTORS_MAP = {
    "pinduoduo": PDD_SELECTORS,
    "qianniu": QIANNIU_SELECTORS,
    "jingmai": JINGMAI_SELECTORS,
    "feige": FEIGE_SELECTORS,
}
