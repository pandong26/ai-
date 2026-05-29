"""平台抓取调试脚本"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def inspect_pinduoduo() -> None:
    """调试拼多多消息捕获"""
    from src.channels.pinduoduo.capture_playwright import PddPlaywrightCapture

    capture = PddPlaywrightCapture(user_data_dir="./data/browser_profiles/pinduoduo")

    async def on_message(msg):
        print(f"[PDD Message] {msg}")

    capture.on_message(on_message)
    await capture.start()
    print("Press Ctrl+C to stop...")
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        await capture.stop()


if __name__ == "__main__":
    platform = sys.argv[1] if len(sys.argv) > 1 else "pinduoduo"
    if platform == "pinduoduo":
        asyncio.run(inspect_pinduoduo())
    else:
        print(f"Platform {platform} inspector not implemented yet")
