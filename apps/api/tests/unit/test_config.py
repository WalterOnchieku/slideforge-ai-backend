"""
Unit tests for SlideForge application configuration.
"""

import pytest
from app.core.config import Settings
from pydantic import ValidationError

# Dummy credentials used only by configuration tests.
TEST_DATABASE_URL = "postgresql+asyncpg://test:test@localhost:5434/slideforge_test"


def test_default_settings():
    """Verify that application defaults are valid."""
    settings = Settings(
        _env_file=None,
        database_url=TEST_DATABASE_URL,
    )

    assert settings.app_name == "SlideForge AI"
    assert settings.app_env == "development"
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.log_level == "INFO"
    assert settings.database_url.get_secret_value() == TEST_DATABASE_URL


def test_environment_variable_override(monkeypatch):
    """Verify that environment variables override defaults."""
    monkeypatch.setenv("APP_NAME", "SlideForge Test")
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("DEBUG", "false")
    monkeypatch.setenv("DATABASE_URL", TEST_DATABASE_URL)

    settings = Settings(_env_file=None)

    assert settings.app_name == "SlideForge Test"
    assert settings.app_env == "testing"
    assert settings.debug is False
    assert settings.database_url.get_secret_value() == TEST_DATABASE_URL


def test_cors_origins_are_parsed():
    """Verify comma-separated CORS origins."""
    settings = Settings(
        _env_file=None,
        database_url=TEST_DATABASE_URL,
        cors_origins="http://localhost:3000, https://example.com",
    )

    assert settings.cors_origin_list == [
        "http://localhost:3000",
        "https://example.com",
    ]


def test_api_prefix_without_leading_slash_is_rejected():
    """Verify that invalid API prefixes fail validation."""
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            database_url=TEST_DATABASE_URL,
            api_v1_prefix="api/v1",
        )


def test_invalid_environment_is_rejected():
    """Verify that unsupported application environments fail."""
    with pytest.raises(ValidationError):
        Settings(_env_file=None, database_url=TEST_DATABASE_URL, app_env="staging")


def test_invalid_database_driver_is_rejected():
    """Verify that synchronous PostgreSQL URLs are rejected."""
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            database_url="postgresql://test:test@localhost/slideforge",
        )


def test_database_url_is_masked():
    """Verify that the database password is not exposed in settings output."""
    settings = Settings(
        _env_file=None,
        database_url=TEST_DATABASE_URL,
    )

    assert "test:test" not in str(settings.database_url)
    assert "test:test" not in repr(settings)
