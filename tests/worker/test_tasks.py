from __future__ import annotations

from wanted.workers.celery_app import celery_app
from wanted.workers.tasks import example_safe_task


def test_example_task_registered() -> None:
    assert "wanted.worker.echo" in celery_app.tasks


def test_example_task_run() -> None:
    result = example_safe_task.run({"hello": "world"}, idempotency_key="abc123")

    assert result == {
        "payload": {"hello": "world"},
        "idempotency_key": "abc123",
        "status": "processed",
    }
