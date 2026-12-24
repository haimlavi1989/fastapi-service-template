"""Tests for the /health endpoint."""

from fastapi.testclient import TestClient

from app.api.deps import get_health_service
from app.main import app
from app.services.health import HealthService


class _FailingHealthRepository:
    def check_connection(self) -> bool:
        return False


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_returns_503_when_database_unavailable(client: TestClient) -> None:
    def override_failing_health() -> HealthService:
        return HealthService(_FailingHealthRepository())  # type: ignore[arg-type]

    app.dependency_overrides[get_health_service] = override_failing_health
    try:
        response = client.get("/health")
    finally:
        app.dependency_overrides.pop(get_health_service, None)

    assert response.status_code == 503
    body = response.json()
    assert body["error"]["code"] == "SERVICE_UNAVAILABLE"
    assert body["error"]["message"] == "Database is unavailable"
