"""
修复数据库连接问题
"""
import sqlite3
import asyncio

# 测试同步SQLite连接
db_path = '/Users/bytedance/workspace/InkSpire/backend/data/inkspire.db'

print("测试1: 同步SQLite连接")
try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"✓ 同步连接成功，现有表: {[t[0] for t in tables]}")
    conn.close()
except Exception as e:
    print(f"✗ 同步连接失败: {e}")

# 测试异步连接
print("\n测试2: 异步SQLite连接")
try:
    import aiosqlite

    async def test_async():
        async with aiosqlite.connect(db_path) as db:
            async with db.execute("SELECT name FROM sqlite_master WHERE type='table'") as cursor:
                tables = await cursor.fetchall()
                print(f"✓ 异步连接成功，现有表: {[t[0] for t in tables]}")

    asyncio.run(test_async())
except Exception as e:
    print(f"✗ 异步连接失败: {e}")

# 测试SQLAlchemy异步连接
print("\n测试3: SQLAlchemy异步连接")
try:
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy import text

    engine = create_async_engine(
        "sqlite+aiosqlite:///Users/bytedance/workspace/InkSpire/backend/data/inkspire.db",
        echo=False,
    )

    async def test_sqlalchemy():
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            print(f"✓ SQLAlchemy异步连接成功: {result.scalar()}")

    asyncio.run(test_sqlalchemy())
except Exception as e:
    print(f"✗ SQLAlchemy异步连接失败: {e}")
