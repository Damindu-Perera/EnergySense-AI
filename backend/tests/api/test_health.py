"""
API tests for EnergySense AI health and root endpoints.
"""

from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_health_endpoint():
    """Test that the health endpoint returns a healthy status."""

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["application"] == "EnergySense AI"
    assert "version" in data
    assert "environment" in data


def test_root_endpoint():
    """Test the root endpoint."""

    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "EnergySense AI"
    assert data["message"] == "EnergySense AI API is running"
    assert data["docs"] == "/docs"


def test_api_documentation():
    """Test that OpenAPI documentation is available."""

    response = client.get("/openapi.json")

    assert response.status_code == 200

    data = response.json()

    assert data["info"]["title"] == "EnergySense AI"
    assert "/api/v1/health" in data["paths"]