"""
Version 1 API router for SlideForge AI.
"""

from fastapi import APIRouter

router = APIRouter()


@router.get(
    "/",
    tags=["API"],
    summary="Get API version information",
)
async def get_api_version() -> dict[str, str]:
    """Return basic information about the current API version."""
    return {
        "api_version": "v1",
        "status": "available",
    }
