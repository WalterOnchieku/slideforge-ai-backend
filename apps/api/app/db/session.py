"""
Asynchronous SQLAlchemy engine and session factory.

Creates the database connection pool and provides a reusable
factory for asynchronous database sessions.
"""

from app.core.config import get_settings
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

# Load validated application settings.
settings = get_settings()


# Create the asynchronous SQLAlchemy engine.
# Connections are established lazily when database operations occur.
engine = create_async_engine(
    settings.database_url.get_secret_value(),
    echo=False,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=1800,
)


# Reusable factory for creating asynchronous database sessions.
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autoflush=False,
    expire_on_commit=False,
)


async def dispose_engine() -> None:
    """
    Dispose of the database connection pool.

    Call during application shutdown to release pooled connections.
    """
    await engine.dispose()
