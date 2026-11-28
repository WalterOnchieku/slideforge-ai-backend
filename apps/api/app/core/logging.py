"""
Centralized logging configuration for SlideForge AI.
"""

import logging
import sys

from app.core.config import get_settings


def configure_logging() -> None:
    """Configure application-wide logging."""

    settings = get_settings()

    logging.basicConfig(
        level=settings.log_level,
        format=("%(asctime)s | %(levelname)s | %(name)s | %(message)s"),
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
        force=True,
    )

    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
