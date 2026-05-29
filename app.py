"""多平台 AI 客服系统 - 入口"""
import asyncio
import sys

from loguru import logger


async def main() -> None:
    """主入口"""
    from src.app.bootstrap import bootstrap
    from src.app.settings import Settings

    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.yaml"

    # 引导启动
    components = await bootstrap(config_path)
    settings: Settings = components["settings"]
    channels = components["channels"]
    dispatcher = components["dispatcher"]

    logger.info(f"Starting {settings.app.name}...")

    # 启动消息分发器
    await dispatcher.start()

    # 启动渠道
    for name, channel in channels.items():
        try:
            await channel.start()
            logger.info(f"Channel {name} started")
        except Exception as e:
            logger.error(f"Failed to start channel {name}: {e}")

    # 启动 UI（如果启用）
    if settings.ui.enabled:
        try:
            from src.ui.main_window import run_ui
            run_ui(components)
        except ImportError:
            logger.warning("PySide6 not available, running in headless mode")
            # 无 UI 模式，等待退出
            try:
                while True:
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                pass
    else:
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            pass

    # 清理
    logger.info("Shutting down...")
    await dispatcher.stop()
    for name, channel in channels.items():
        try:
            await channel.stop()
        except Exception as e:
            logger.error(f"Error stopping channel {name}: {e}")

    ai_client = components.get("ai_client")
    if ai_client:
        await ai_client.close()

    from src.storage.db import close_db
    await close_db()

    logger.info("Shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())
