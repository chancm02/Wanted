from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class CreateNotificationRequest(BaseModel):
    client_reference: str = Field(min_length=1, max_length=120)
    participant_role: str = Field(default="seeker", min_length=1, max_length=60)
    channel: str = Field(default="in_app", min_length=1, max_length=40)
    event_type: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=180)
    body: str = Field(min_length=1, max_length=5000)
    resource_type: str | None = Field(default=None, max_length=80)
    resource_reference: str | None = Field(default=None, max_length=180)
    idempotency_key: str = Field(min_length=8, max_length=180)
    payload: dict[str, Any] = Field(default_factory=dict)


class SetNotificationPreferenceRequest(BaseModel):
    client_reference: str = Field(min_length=1, max_length=120)
    channel: str = Field(default="in_app", min_length=1, max_length=40)
    event_type: str = Field(min_length=1, max_length=120)
    enabled: bool = True
    frequency: str = Field(default="instant", min_length=1, max_length=40)
    metadata: dict[str, Any] = Field(default_factory=dict)


class NotificationRead(BaseModel):
    id: UUID
    client_reference: str
    participant_role: str
    channel: str
    event_type: str
    title: str
    body: str
    resource_type: str | None
    resource_reference: str | None
    status: str
    idempotency_key: str
    payload: dict[str, Any]
    created_at: datetime
    updated_at: datetime
    read_at: datetime | None


class NotificationPreferenceRead(BaseModel):
    id: UUID
    client_reference: str
    channel: str
    event_type: str
    enabled: bool
    frequency: str
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime
