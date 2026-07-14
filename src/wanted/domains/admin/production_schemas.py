from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from wanted.domains.analytics.schemas import AnalyticsEventRead


class CreateBetaInviteRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    participant_role: str = Field(default="seeker", min_length=1, max_length=60)
    invite_code: str | None = Field(default=None, min_length=4, max_length=80)
    invited_by_reference: str = Field(min_length=1, max_length=120)
    max_uses: int = Field(default=1, ge=1, le=100)
    expires_at: datetime | None = None
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class BetaInviteRead(BaseModel):
    id: UUID
    email: str
    participant_role: str
    invite_code: str
    status: str
    invited_by_reference: str
    max_uses: int
    use_count: int
    idempotency_key: str
    metadata: dict[str, Any]
    expires_at: datetime | None
    created_at: datetime
    updated_at: datetime


class RecordBetaAccessEventRequest(BaseModel):
    client_reference: str = Field(min_length=1, max_length=120)
    email: str | None = Field(default=None, max_length=320)
    invite_code: str | None = Field(default=None, max_length=80)
    event_type: str = Field(default="beta_access_attempt", min_length=1, max_length=80)
    decision: str | None = Field(default=None, max_length=60)
    reason: str | None = Field(default=None, max_length=2000)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)
    occurred_at: datetime | None = None


class BetaAccessEventRead(BaseModel):
    id: UUID
    invite_id: UUID | None
    client_reference: str
    email: str | None
    event_type: str
    decision: str
    reason: str | None
    idempotency_key: str
    metadata: dict[str, Any]
    occurred_at: datetime


class RecordBackupRestoreDrillRequest(BaseModel):
    environment: str = Field(default="staging", min_length=1, max_length=80)
    backup_reference: str = Field(min_length=1, max_length=180)
    status: str = Field(default="verified", min_length=1, max_length=60)
    restore_status: str = Field(default="verified", min_length=1, max_length=60)
    rpo_minutes: int = Field(default=60, ge=0)
    rto_minutes: int = Field(default=240, ge=0)
    verified_by_reference: str = Field(min_length=1, max_length=120)
    notes: str | None = Field(default=None, max_length=3000)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class BackupRestoreDrillRead(BaseModel):
    id: UUID
    environment: str
    backup_reference: str
    status: str
    restore_status: str
    rpo_minutes: int
    rto_minutes: int
    verified_by_reference: str
    notes: str | None
    idempotency_key: str
    metadata: dict[str, Any]
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime


class RecordObservabilitySignalRequest(BaseModel):
    service: str = Field(min_length=1, max_length=80)
    signal_type: str = Field(min_length=1, max_length=80)
    severity: str = Field(default="info", min_length=1, max_length=40)
    status: str = Field(default="open", min_length=1, max_length=60)
    summary: str = Field(min_length=1, max_length=240)
    details: str | None = Field(default=None, max_length=4000)
    fingerprint: str = Field(min_length=1, max_length=180)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)
    occurred_at: datetime | None = None
    resolved_at: datetime | None = None


class ObservabilitySignalRead(BaseModel):
    id: UUID
    service: str
    signal_type: str
    severity: str
    status: str
    summary: str
    details: str | None
    fingerprint: str
    idempotency_key: str
    metadata: dict[str, Any]
    occurred_at: datetime
    resolved_at: datetime | None


class RecordPerformanceBudgetRequest(BaseModel):
    surface: str = Field(min_length=1, max_length=120)
    route: str = Field(min_length=1, max_length=180)
    metric: str = Field(min_length=1, max_length=80)
    budget_value: Decimal = Field(ge=Decimal("0"))
    measured_value: Decimal = Field(ge=Decimal("0"))
    unit: str = Field(min_length=1, max_length=40)
    checked_by_reference: str = Field(min_length=1, max_length=120)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)
    checked_at: datetime | None = None


class PerformanceBudgetRead(BaseModel):
    id: UUID
    surface: str
    route: str
    metric: str
    budget_value: Decimal
    measured_value: Decimal
    unit: str
    status: str
    checked_by_reference: str
    idempotency_key: str
    metadata: dict[str, Any]
    checked_at: datetime


class RecordOperationalReadinessCheckRequest(BaseModel):
    check_area: str = Field(min_length=1, max_length=80)
    check_name: str = Field(min_length=1, max_length=180)
    status: str = Field(default="passing", min_length=1, max_length=60)
    severity: str = Field(default="medium", min_length=1, max_length=40)
    owner_reference: str = Field(min_length=1, max_length=120)
    evidence: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = Field(default=None, max_length=3000)
    completed_at: datetime | None = None
    due_at: datetime | None = None
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class OperationalReadinessCheckRead(BaseModel):
    id: UUID
    check_area: str
    check_name: str
    status: str
    severity: str
    owner_reference: str
    evidence: dict[str, Any]
    notes: str | None
    idempotency_key: str
    metadata: dict[str, Any]
    completed_at: datetime | None
    due_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ProductionReadinessDashboardRead(BaseModel):
    readiness_score: Decimal
    readiness_checks_total: int
    readiness_checks_passing: int
    beta_invites_active: int
    beta_access_allowed: int
    analytics_events: int
    open_observability_signals: int
    critical_observability_signals: int
    performance_budgets_passing: int
    backup_restore_drills_verified: int
    recent_analytics_events: list[AnalyticsEventRead]
    recent_beta_invites: list[BetaInviteRead]
    recent_beta_access_events: list[BetaAccessEventRead]
    recent_backup_restore_drills: list[BackupRestoreDrillRead]
    recent_observability_signals: list[ObservabilitySignalRead]
    recent_performance_budgets: list[PerformanceBudgetRead]
    recent_readiness_checks: list[OperationalReadinessCheckRead]
