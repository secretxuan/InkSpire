#!/usr/bin/env python3
"""
完整的端到端测试 - 修复数据库连接
"""
import sys
import os
import asyncio

# 确保路径正确
sys.path.insert(0, '/Users/bytedance/workspace/InkSpire/backend')
os.chdir('/Users/bytedance/workspace/InkSpire/backend')

# 设置环境变量
os.environ['DATABASE_URL'] = 'sqlite+aiosqlite:///data/inkspire.db'
if not os.getenv('NVIDIA_API_KEY'):
    raise RuntimeError("NVIDIA_API_KEY is not set. Please export NVIDIA_API_KEY before running this test.")
os.environ['NVIDIA_API_KEY'] = os.getenv('NVIDIA_API_KEY', '')
os.environ['DEFAULT_LLM_PROVIDER'] = 'nvidia'
os.environ['DEFAULT_LLM_MODEL'] = 'qwen/qwen3.5-122b-a10b'
os.environ['SECRET_KEY'] = 'inkspire-dev-key-2024'
os.environ['CORS_ORIGINS'] = 'http://localhost:3000'

print(f"Working directory: {os.getcwd()}")
print(f"Database URL: {os.environ.get('DATABASE_URL')}")

# 测试数据库连接
print("\n=== 测试数据库连接 ===")
try:
    from app.db.session import engine
    from sqlalchemy import text

    async def test_db():
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            print(f"✓ 数据库连接成功: {result.scalar()}")

    asyncio.run(test_db())
except Exception as e:
    print(f"✗ 数据库连接失败: {e}")

# 测试创建表
print("\n=== 测试创建表结构 ===")
try:
    from app.db.base import Base
    from sqlalchemy.ext.asyncio import create_async_engine
    import aiosqlite

    # 使用aiosqlite直接创建表
    async def create_tables():
        async with aiosqlite.connect("data/inkspire.db") as db:
            await db.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    hashed_password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            print("✓ 用户表创建成功")

    asyncio.run(create_tables())

except Exception as e:
    print(f"✗ 创建表失败: {e}")

# 测试用户注册API
print("\n=== 测试用户注册API ===")
try:
    import httpx

    async def test_registration():
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:8000/api/v1/auth/register",
                json={
                    "username": "testuser",
                    "email": "test@example.com",
                    "password": "password123"
                },
                timeout=10.0
            )
            print(f"HTTP Status: {response.status_code}")
            print(f"Response: {response.text}")

    asyncio.run(test_registration())

except Exception as e:
    print(f"✗ API测试失败: {e}")

print("\n=== 测试完成 ===")
