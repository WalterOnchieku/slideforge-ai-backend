"""
FastAPI application entry point for SlideForge AI.

Responsible for application lifecycle, middleware configuration,
API router registration and application logging.
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from app.api.health.router import router as health_router
from app.api.v1.router import router as api_v1_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import dispose_engine
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Initialize application configuration and logging.
settings = get_settings()
configure_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """
    Manage resources during the application lifecycle.

    The database engine is created when the application module
    loads and its connection pool is disposed of during shutdown.
    """
    logger.info("Starting %s application", settings.app_name)

    try:
        yield
    finally:
        await dispose_engine()
        logger.info("Database engine disposed")


# Create the FastAPI application.
app = FastAPI(
    title=settings.app_name,
    description="AI-powered presentation generation platform.",
    version="0.1.0",
    debug=settings.debug,
    lifespan=lifespan,
)


# Configure Cross-Origin Resource Sharing.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register versioned API routes.
app.include_router(
    api_v1_router,
    prefix=settings.api_v1_prefix,
)

# Register application health-check routes.
app.include_router(
    health_router,
    prefix="/health",
)


@app.get("/", tags=["Application"])
async def root() -> dict[str, str]:
    """Return basic application information."""
    return {
        "application": settings.app_name,
        "status": "running",
        "version": "0.1.0",
    }


logger.info(
    "%s application initialized in %s mode",
    settings.app_name,
    settings.app_env,
)
