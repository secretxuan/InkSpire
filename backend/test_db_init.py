#!/usr/bin/env python3
"""
测试脚本：创建数据库表并测试注册功能
"""
import asyncio
import sys
import os

# 设置路径
sys.path.insert(0, '/Users/bytedance/workspace/InkSpire/backend')

# 设置环境变量
os.environ['DATABASE_URL'] = 'sqlite+aiosqlite:///Users/bytedance/workspace/InkSpire/backend/data/inkspire.db'
if not os.getenv('NVIDIA_API_KEY'):
    raise RuntimeError("NVIDIA_API_KEY is not set. Please export NVIDIA_API_KEY before running this script.")
os.environ['NVIDIA_API_KEY'] = os.getenv('NVIDIA_API_KEY', '')
os.environ['DEFAULT_LLM_PROVIDER'] = 'nvidia'
os.environ['DEFAULT_LLM_MODEL'] = 'qwen/qwen3.5-122b-a10b'
os.environ['SECRET_KEY'] = 'inkspire-dev-key-2024'

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.models import Base
from app.models.user import User
from app.core.security import get_password_hash

async def init_db():
    """初始化数据库"""
    from app.db.base import get_database_url

    database_url = get_database_url(async_mode=True)
    print(f"Using database: {database_url}")

    engine = create_async_engine(
        database_url,
        echo=False,
    )

    # 创建所有表
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    print("✓ 数据库表创建成功")

    # 创建session
    async_session_maker = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    return async_session_maker

async def test_registration():
    """测试用户注册"""
    async_session_maker = await init_db()

    async with async_session_maker() as session:
        # 创建测试用户
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password=get_password_hash("password123")
        )

        session.add(user)
        await session.commit()
        await session.refresh(user)

        print(f"✓ 用户创建成功: {user.username} (ID: {user.id})")

        # 查询用户
        from sqlalchemy import select
        result = await session.execute(
            select(User).where(User.username == "testuser")
        )
        found_user = result.scalar_one_or_none()

        if found_user:
            print(f"✓ 用户查询成功: {found_user.email}")

        return user

if __name__ == "__main__":
    print("=== InkSpire 数据库测试 ===")
    asyncio.run(test_registration())
    print("=== 测试完成 ===")
