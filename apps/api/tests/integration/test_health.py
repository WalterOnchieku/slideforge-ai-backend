"""
Integration tests for application health-check endpoints.
"""

from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock

import pytest
from app.db.dependencies import get_db_session
from app.main import app
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError


@pytest.fixture
def client() -> TestClient:
    """Provide a test client with application lifespan management."""
    with TestClient(app) as test_client:
        yield test_client


def test_application_health(client: TestClient) -> None:
    """Verify that the application health endpoint responds successfully."""

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "slideforge-api",
    }


def test_database_health_success(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that a successful database query returns a healthy status."""

    mock_session = AsyncMock()
    mock_session.execute.return_value = None

    async def override_get_db_session() -> AsyncGenerator:
        yield mock_session

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db_session,
        override_get_db_session,
    )

    response = client.get("/health/database")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected",
    }

    mock_session.execute.assert_awaited_once()


def test_database_health_failure(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify that database errors produce a safe HTTP 503 response."""

    mock_session = AsyncMock()
    mock_session.execute.side_effect = SQLAlchemyError("Simulated database failure")

    async def override_get_db_session() -> AsyncGenerator:
        yield mock_session

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db_session,
        override_get_db_session,
    )

    response = client.get("/health/database")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Database connection is unavailable",
    }

    mock_session.execute.assert_awaited_once()
