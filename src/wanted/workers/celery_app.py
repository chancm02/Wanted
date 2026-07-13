from __future__ import annotations

from celery import Celery

from wanted.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "wanted",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["wanted.workers.tasks"],
)

celery_app.conf.update(
    task_acks_late=True,
    task_default_queue="wanted",
    task_reject_on_worker_lost=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
