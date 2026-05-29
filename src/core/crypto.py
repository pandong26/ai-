"""加密工具 - 用于敏感信息加密存储"""
from __future__ import annotations

import base64
import os

from cryptography.fernet import Fernet


def _get_key(secret: str) -> bytes:
    """从密钥字符串生成 Fernet key"""
    padded = secret.ljust(32, "0")[:32]
    return base64.urlsafe_b64encode(padded.encode())


def encrypt_text(plaintext: str, secret: str) -> str:
    """加密文本"""
    key = _get_key(secret)
    f = Fernet(key)
    return f.encrypt(plaintext.encode()).decode()


def decrypt_text(ciphertext: str, secret: str) -> str:
    """解密文本"""
    key = _get_key(secret)
    f = Fernet(key)
    return f.decrypt(ciphertext.encode()).decode()


def generate_secret_key() -> str:
    """生成随机密钥"""
    return Fernet.generate_key().decode()
