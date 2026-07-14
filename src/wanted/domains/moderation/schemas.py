from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class SubmitModerationReportRequest(BaseModel):
    reporter_reference: str = Field(min_length=1, max_length=120)
    reporter_role: str = Field(default="seeker", min_length=1, max_length=60)
    target_type: str = Field(min_length=1, max_length=80)
    target_reference: str = Field(min_length=1, max_length=180)
    reason: str = Field(min_length=1, max_length=120)
    details: str | None = Field(default=None, max_length=5000)
    priority: str = Field(default="normal", min_length=1, max_length=40)
    queue: str = Field(default="marketplace", min_length=1, max_length=80)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ModerationReportRead(BaseModel):
    id: UUID
    reporter_reference: str
    reporter_role: str
    target_type: str
    target_reference: str
    reason: str
    details: str | None
    status: str
    priority: str
    queue: str
    idempotency_key: str
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class RecordModerationActionRequest(BaseModel):
    report_id: UUID | None = None
    moderator_reference: str = Field(min_length=1, max_length=120)
    action_type: str = Field(min_length=1, max_length=80)
    target_type: str = Field(min_length=1, max_length=80)
    target_reference: str = Field(min_length=1, max_length=180)
    decision: str = Field(min_length=1, max_length=120)
    notes: str | None = Field(default=None, max_length=5000)
    visibility: str = Field(default="internal", min_length=1, max_length=60)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ModerationActionRead(BaseModel):
    id: UUID
    report_id: UUID | None
    moderator_reference: str
    action_type: str
    target_type: str
    target_reference: str
    decision: str
    notes: str | None
    visibility: str
    idempotency_key: str
    metadata: dict[str, Any]
    created_at: datetime


class OpenDisputeRequest(BaseModel):
    claimant_reference: str = Field(min_length=1, max_length=120)
    claimant_role: str = Field(default="seeker", min_length=1, max_length=60)
    counterparty_reference: str | None = Field(default=None, max_length=120)
    counterparty_role: str | None = Field(default=None, max_length=60)
    resource_type: str = Field(min_length=1, max_length=80)
    resource_reference: str = Field(min_length=1, max_length=180)
    reason: str = Field(min_length=1, max_length=120)
    details: str | None = Field(default=None, max_length=5000)
    priority: str = Field(default="normal", min_length=1, max_length=40)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ResolveDisputeRequest(BaseModel):
    moderator_reference: str = Field(min_length=1, max_length=120)
    outcome: str = Field(min_length=1, max_length=80)
    resolution: str = Field(min_length=1, max_length=5000)


class TrustDisputeRead(BaseModel):
    id: UUID
    claimant_reference: str
    claimant_role: str
    counterparty_reference: str | None
    counterparty_role: str | None
    resource_type: str
    resource_reference: str
    reason: str
    details: str | None
    status: str
    priority: str
    resolution: str | None
    outcome: str | None
    idempotency_key: str
    metadata: dict[str, Any]
    opened_at: datetime
    resolved_at: datetime | None
    updated_at: datetime
