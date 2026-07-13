from __future__ import annotations

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.core.errors import AppError


def test_status_endpoint() -> None:
    client = TestClient(create_app())

    response = client.get("/api/v1/status")

    assert response.status_code == 200
    assert response.json()["api_version"] == "v1"


def test_app_error_handler() -> None:
    app = create_app()

    @app.get("/example-error")
    async def example_error() -> None:
        raise AppError("Example failure.", code="example_failure", status_code=418)

    client = TestClient(app)
    response = client.get("/example-error", headers={"x-request-id": "test-request"})

    assert response.status_code == 418
    assert response.json()["error"]["code"] == "example_failure"
    assert response.json()["request_id"] == "test-request"
