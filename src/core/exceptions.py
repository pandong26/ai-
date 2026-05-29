"""自定义异常"""


class AppError(Exception):
    """应用基础异常"""
    pass


class ChannelError(AppError):
    """渠道相关异常"""
    pass


class AIError(AppError):
    """AI 调用异常"""
    pass


class ConfigError(AppError):
    """配置异常"""
    pass


class StorageError(AppError):
    """存储异常"""
    pass


class CaptureError(ChannelError):
    """消息捕获异常"""
    pass


class SendError(ChannelError):
    """消息发送异常"""
    pass
