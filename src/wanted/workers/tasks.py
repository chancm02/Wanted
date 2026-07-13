from __future__ import annotations

from typing import Any

from wanted.workers.celery_app import celery_app


@celery_app.task(
    name="wanted.worker.echo",
    bind=True,
    autoretry_for=(RuntimeError,),
    retry_backoff=True,
    retry_jitter=True,
    max_retries=3,
)
def example_safe_task(
    _self: object,
    payload: dict[str, Any],
    idempotency_key: str | None = None,
) -> dict[str, Any]:
    return {
        "payload": payload,
        "idempotency_key": idempotency_key,
        "status": "processed",
    }
