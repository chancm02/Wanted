from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from wanted.domains.economics.schemas import EconomicsSnapshotRead, EconomicsSummaryRead
from wanted.domains.messaging.schemas import ConversationRead
from wanted.domains.moderation.schemas import (
    ModerationActionRead,
    ModerationReportRead,
    TrustDisputeRead,
)
from wanted.domains.notifications.schemas import NotificationRead


class CreateVerificationCheckRequest(BaseModel):
    subject_type: str = Field(min_length=1, max_length=80)
    subject_reference: str = Field(min_length=1, max_length=180)
    verification_type: str = Field(min_length=1, max_length=80)
    requested_by_reference: str = Field(min_length=1, max_length=120)
    evidence: dict[str, Any] = Field(default_factory=dict)
    risk_flags: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = Field(default=None, max_length=2000)
    expires_at: datetime | None = None
    idempotency_key: str = Field(min_length=8, max_length=180)


class ReviewVerificationCheckRequest(BaseModel):
    reviewer_reference: str = Field(min_length=1, max_length=120)
    status: str = Field(min_length=1, max_length=60)
    risk_flags: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = Field(default=None, max_length=2000)


class VerificationCheckRead(BaseModel):
    id: UUID
    subject_type: str
    subject_reference: str
    verification_type: str
    requested_by_reference: str
    status: str
    reviewer_reference: str | None
    evidence: dict[str, Any]
    risk_flags: dict[str, Any]
    notes: str | None
    idempotency_key: str
    created_at: datetime
    updated_at: datetime
    reviewed_at: datetime | None
    expires_at: datetime | None


class RecordAdminActionRequest(BaseModel):
    actor_reference: str = Field(min_length=1, max_length=120)
    action_type: str = Field(min_length=1, max_length=80)
    target_type: str = Field(min_length=1, max_length=80)
    target_reference: str = Field(min_length=1, max_length=180)
    reason: str = Field(min_length=1, max_length=2000)
    status: str = Field(default="recorded", min_length=1, max_length=60)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class AdminActionRead(BaseModel):
    id: UUID
    actor_reference: str
    action_type: str
    target_type: str
    target_reference: str
    reason: str
    status: str
    idempotency_key: str
    metadata: dict[str, Any]
    created_at: datetime


class OperationsDashboardRead(BaseModel):
    open_conversations: int
    unread_notifications: int
    open_moderation_reports: int
    open_disputes: int
    pending_verifications: int
    admin_actions: int
    recent_conversations: list[ConversationRead]
    recent_notifications: list[NotificationRead]
    recent_moderation_reports: list[ModerationReportRead]
    recent_moderation_actions: list[ModerationActionRead]
    recent_disputes: list[TrustDisputeRead]
    recent_verifications: list[VerificationCheckRead]
    recent_admin_actions: list[AdminActionRead]
    recent_economics_snapshots: list[EconomicsSnapshotRead]
    economics: EconomicsSummaryRead
