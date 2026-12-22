"""
Application and infrastructure health-check endpoints.
"""

import logging
from typing import Annotated

from app.db.dependencies import get_db_session
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

router = APIRouter()

# Reusable database session dependency.
DatabaseSession = Annotated[AsyncSession, Depends(get_db_session)]


@router.get(
    "",
    tags=["Health"],
    summary="Check application health",
)
async def application_health() -> dict[str, str]:
    """Return the application's basic health status."""
    return {
        "status": "healthy",
        "service": "slideforge-api",
    }


@router.get(
    "/database",
    tags=["Health"],
    summary="Check database connectivity",
)
async def database_health(
    session: DatabaseSession,
) -> dict[str, str]:
    """Verify that PostgreSQL is reachable and can execute queries."""

    try:
        await session.execute(text("SELECT 1"))

    except SQLAlchemyError as exc:
        logger.exception("Database health check failed")

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection is unavailable",
        ) from exc

    return {
        "status": "healthy",
        "database": "connected",
    }
