from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
import os

# SQLAlchemy Base
Base = declarative_base()


def get_database_url(async_mode: bool = True) -> str:
    """Get database URL from environment"""
    database_url = os.getenv(
        "DATABASE_URL",
        "sqlite+aiosqlite:///tmp/inkspire.db"  # Default to SQLite
    )

    # For SQLite, we don't need to change the driver
    if database_url.startswith("sqlite"):
        return database_url

    if async_mode:
        # Ensure we're using asyncpg driver for PostgreSQL
        if database_url.startswith("postgresql://"):
            database_url = database_url.replace("postgresql://", "postgresql+asyncpg://")
        elif database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql+asyncpg://")
    else:
        # Use psycopg2 for synchronous connections (migrations)
        if database_url.startswith("postgresql+asyncpg://"):
            database_url = database_url.replace("postgresql+asyncpg://", "postgresql+psycopg2://")
        elif database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql+psycopg2://")

    return database_url


# Sync engine for migrations
sync_engine = create_engine(
    get_database_url(async_mode=False),
    poolclass=NullPool,
)

SessionLocal = sessionmaker(bind=sync_engine, autocommit=False, autoflush=False)
