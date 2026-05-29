"""数据库初始化脚本"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.storage.db import init_db


async def main() -> None:
    print("Initializing database...")
    await init_db()
    print("Database initialized successfully!")
    print("Database file: data/app.db")


if __name__ == "__main__":
    asyncio.run(main())
