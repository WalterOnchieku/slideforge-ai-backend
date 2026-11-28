"""
Unit tests for SlideForge application configuration.
"""

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_default_settings():
    """Verify that application defaults are valid."""
    settings = Settings(_env_file=None)

    assert settings.app_name == "SlideForge AI"
    assert settings.app_env == "development"
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.log_level == "INFO"


def test_environment_variable_override(monkeypatch):
    """Verify that environment variables override defaults."""
    monkeypatch.setenv("APP_NAME", "SlideForge Test")
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("DEBUG", "false")

    settings = Settings(_env_file=None)

    assert settings.app_name == "SlideForge Test"
    assert settings.app_env == "testing"
    assert settings.debug is False


def test_cors_origins_are_parsed():
    """Verify comma-separated CORS origins."""
    settings = Settings(
        _env_file=None,
        cors_origins="http://localhost:3000, https://example.com",
    )

    assert settings.cors_origin_list == [
        "http://localhost:3000",
        "https://example.com",
    ]


def test_api_prefix_without_leading_slash_is_rejected():
    """Verify that invalid API prefixes fail validation."""
    with pytest.raises(ValidationError):
        Settings(_env_file=None, api_v1_prefix="api/v1")


def test_invalid_environment_is_rejected():
    """Verify that unsupported application environments fail."""
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_env="staging")
