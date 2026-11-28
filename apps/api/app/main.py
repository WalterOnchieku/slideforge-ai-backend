"""
FastAPI application entry point for SlideForge AI.

Responsible for creating the application, configuring middleware,
registering API routers and initializing application logging.
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import router as api_v1_router
from app.core.config import get_settings
from app.core.logging import configure_logging

# Initialize application configuration and logging.
settings = get_settings()
configure_logging()

logger = logging.getLogger(__name__)


# Create the FastAPI application.
app = FastAPI(
    title=settings.app_name,
    description="AI-powered presentation generation platform.",
    version="0.1.0",
    debug=settings.debug,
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
