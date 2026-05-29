"""开发模式启动脚本"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import main

if __name__ == "__main__":
    asyncio.run(main())
