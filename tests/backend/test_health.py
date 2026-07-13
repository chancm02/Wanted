from __future__ import annotations

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.core.health import HealthCheckResult


def test_health_endpoint() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert "x-request-id" in response.headers


def test_ready_endpoint(monkeypatch) -> None:
    async def check_database_ok(_database_url: str | None = None) -> HealthCheckResult:
        return HealthCheckResult.ok("database", "Database responded.")

    async def check_redis_ok(_redis_url: str | None = None) -> HealthCheckResult:
        return HealthCheckResult.ok("redis", "Redis responded.")

    monkeypatch.setattr("wanted.api.routes.health.check_database", check_database_ok)
    monkeypatch.setattr("wanted.api.routes.health.check_redis", check_redis_ok)

    client = TestClient(create_app())
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["checks"]["database"]["status"] == "ok"
    assert response.json()["checks"]["redis"]["status"] == "ok"


def test_ready_endpoint_reports_unavailable_dependency(monkeypatch) -> None:
    async def check_database_failed(_database_url: str | None = None) -> HealthCheckResult:
        return HealthCheckResult.failed("database", "Database unavailable.")

    async def check_redis_ok(_redis_url: str | None = None) -> HealthCheckResult:
        return HealthCheckResult.ok("redis", "Redis responded.")

    monkeypatch.setattr("wanted.api.routes.health.check_database", check_database_failed)
    monkeypatch.setattr("wanted.api.routes.health.check_redis", check_redis_ok)

    client = TestClient(create_app())
    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
