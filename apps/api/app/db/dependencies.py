"""
FastAPI database dependencies.

Provides request-scoped asynchronous SQLAlchemy sessions.
"""

from collections.abc import AsyncGenerator

from app.db.session import AsyncSessionLocal
from sqlalchemy.ext.asyncio import AsyncSession


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Provide an asynchronous database session for an API request.

    The session is closed automatically after the request,
    including when an exception occurs.
    """
    async with AsyncSessionLocal() as session:
        yield session
