"""Tests for the system health endpoint."""

from fastapi.testclient import TestClient

from app.main import app


def test_health_check_returns_expected_contract() -> None:
    """The health endpoint returns the documented, validated response."""

    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "CloudOps-Agent",
        "environment": "development",
    }
