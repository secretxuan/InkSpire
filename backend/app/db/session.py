from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from sqlalchemy import text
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


async def ensure_sqlite_schema_compatibility() -> None:
    """Apply lightweight compatibility fixes for legacy local SQLite databases.

    Some local DB files may predate newer columns introduced in models.
    We add only missing columns that are safe to backfill with defaults.
    """
    if not database_url.startswith("sqlite"):
        return

    async with engine.begin() as conn:
        result = await conn.execute(text("PRAGMA table_info(novels)"))
        existing_columns = {row[1] for row in result.fetchall()}

        if "language" not in existing_columns:
            await conn.execute(
                text("ALTER TABLE novels ADD COLUMN language VARCHAR(10) NOT NULL DEFAULT 'en'")
            )

        if "cover_image_path" not in existing_columns:
            await conn.execute(
                text("ALTER TABLE novels ADD COLUMN cover_image_path VARCHAR(500)")
            )

        chapter_result = await conn.execute(text("PRAGMA table_info(chapters)"))
        chapter_columns = {row[1] for row in chapter_result.fetchall()}

        if "version" not in chapter_columns:
            await conn.execute(
                text("ALTER TABLE chapters ADD COLUMN version INTEGER NOT NULL DEFAULT 1")
            )

        if "chapter_metadata" not in chapter_columns:
            # SQLite stores JSON as TEXT affinity.
            await conn.execute(
                text("ALTER TABLE chapters ADD COLUMN chapter_metadata TEXT")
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
