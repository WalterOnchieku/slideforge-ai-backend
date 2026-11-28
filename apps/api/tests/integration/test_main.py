"""
Integration tests for the SlideForge FastAPI application.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Verify that the application root responds successfully."""
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "application": "SlideForge AI",
        "status": "running",
        "version": "0.1.0",
    }


def test_api_v1_endpoint():
    """Verify that the versioned API router is registered."""
    response = client.get("/api/v1/")

    assert response.status_code == 200
    assert response.json() == {
        "api_version": "v1",
        "status": "available",
    }


def test_openapi_schema():
    """Verify that FastAPI exposes its OpenAPI schema."""
    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert schema["info"]["title"] == "SlideForge AI"
    assert schema["info"]["version"] == "0.1.0"
    assert "/api/v1/" in schema["paths"]
