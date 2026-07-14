from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class RecordAnalyticsEventRequest(BaseModel):
    event_name: str = Field(min_length=1, max_length=120)
    actor_reference: str | None = Field(default=None, max_length=120)
    actor_role: str | None = Field(default=None, max_length=60)
    resource_type: str | None = Field(default=None, max_length=80)
    resource_reference: str | None = Field(default=None, max_length=180)
    source: str = Field(default="web", min_length=1, max_length=80)
    session_reference: str | None = Field(default=None, max_length=180)
    idempotency_key: str = Field(min_length=8, max_length=180)
    properties: dict[str, Any] = Field(default_factory=dict)
    occurred_at: datetime | None = None


class AnalyticsEventRead(BaseModel):
    id: UUID
    event_name: str
    actor_reference: str | None
    actor_role: str | None
    resource_type: str | None
    resource_reference: str | None
    source: str
    session_reference: str | None
    idempotency_key: str
    properties: dict[str, Any]
    occurred_at: datetime
    created_at: datetime
