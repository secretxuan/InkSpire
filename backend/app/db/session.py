from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from typing import AsyncGenerator
import os

# 数据库配置 - 从环境变量读取
database_url = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///data/inkspire.db"
)

# 创建异步引擎 - 根据数据库类型调整配置
try:
    if database_url.startswith("sqlite"):
        engine = create_async_engine(
            database_url,
            echo=False,
            connect_args={"check_same_thread": False},
            poolclass=NullPool,
        )
    else:
        engine = create_async_engine(
            database_url,
            echo=False,
        )
except Exception as e:
    raise RuntimeError(f"Failed to create database engine: {e}")

# 创建异步session工厂
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting async database sessions

    Note: This does NOT auto-commit. Each endpoint is responsible
    for committing its own transactions. This prevents duplicate commits
    and gives better control over transaction boundaries.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
