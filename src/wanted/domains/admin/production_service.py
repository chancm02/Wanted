from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, cast

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.transactions import transaction
from wanted.domains.admin.models import (
    BackupRestoreDrill,
    BetaAccessEvent,
    BetaInvite,
    ObservabilitySignal,
    OperationalReadinessCheck,
    PerformanceBudget,
)
from wanted.domains.admin.production_schemas import (
    BackupRestoreDrillRead,
    BetaAccessEventRead,
    BetaInviteRead,
    CreateBetaInviteRequest,
    ObservabilitySignalRead,
    OperationalReadinessCheckRead,
    PerformanceBudgetRead,
    ProductionReadinessDashboardRead,
    RecordBackupRestoreDrillRequest,
    RecordBetaAccessEventRequest,
    RecordObservabilitySignalRequest,
    RecordOperationalReadinessCheckRequest,
    RecordPerformanceBudgetRequest,
)
from wanted.domains.analytics.models import AnalyticsEvent
from wanted.domains.analytics.schemas import AnalyticsEventRead, RecordAnalyticsEventRequest

CODE_PATTERN = re.compile(r"[^A-Z0-9-]+")
PASSING_STATUS = "passing"


async def get_production_readiness_dashboard(
    session: AsyncSession,
) -> ProductionReadinessDashboardRead:
    checks_total = await count_all(session, OperationalReadinessCheck)
    checks_passing = await count_readiness_checks(session, PASSING_STATUS)

    return ProductionReadinessDashboardRead(
        readiness_score=calculate_readiness_score(checks_passing, checks_total),
        readiness_checks_total=checks_total,
        readiness_checks_passing=checks_passing,
        beta_invites_active=await count_beta_invites(session, "active"),
        beta_access_allowed=await count_beta_access_events(session, "allowed"),
        analytics_events=await count_all(session, AnalyticsEvent),
        open_observability_signals=await count_observability_signals(session, status="open"),
        critical_observability_signals=await count_observability_signals(
            session, status="open", severity="critical"
        ),
        performance_budgets_passing=await count_performance_budgets(session, PASSING_STATUS),
        backup_restore_drills_verified=await count_verified_backup_drills(session),
        recent_analytics_events=await recent_analytics_events(session),
        recent_beta_invites=await recent_beta_invites(session),
        recent_beta_access_events=await recent_beta_access_events(session),
        recent_backup_restore_drills=await recent_backup_restore_drills(session),
        recent_observability_signals=await recent_observability_signals(session),
        recent_performance_budgets=await recent_performance_budgets(session),
        recent_readiness_checks=await recent_readiness_checks(session),
    )


async def record_analytics_event(
    session: AsyncSession,
    request: RecordAnalyticsEventRequest,
) -> AnalyticsEventRead:
    existing = await get_by_idempotency(session, AnalyticsEvent, request.idempotency_key)
    if existing:
        return to_analytics_event_read(existing)

    async with transaction(session):
        event = AnalyticsEvent(
            event_name=request.event_name,
            actor_reference=request.actor_reference,
            actor_role=request.actor_role,
            resource_type=request.resource_type,
            resource_reference=request.resource_reference,
            source=request.source,
            session_reference=request.session_reference,
            idempotency_key=request.idempotency_key,
            properties=request.properties,
            occurred_at=request.occurred_at or utc_now(),
        )
        session.add(event)
        await session.flush()
    return to_analytics_event_read(event)


async def create_beta_invite(
    session: AsyncSession,
    request: CreateBetaInviteRequest,
) -> BetaInviteRead:
    existing = await get_by_idempotency(session, BetaInvite, request.idempotency_key)
    if existing:
        return to_beta_invite_read(existing)

    invite_code = normalize_invite_code(request.invite_code or f"BETA-{new_uuid().hex[:10]}")
    await ensure_invite_code_available(session, invite_code)
    async with transaction(session):
        invite = BetaInvite(
            email=request.email.lower(),
            participant_role=request.participant_role,
            invite_code=invite_code,
            invited_by_reference=request.invited_by_reference,
            max_uses=request.max_uses,
            expires_at=request.expires_at,
            idempotency_key=request.idempotency_key,
            invite_metadata=request.metadata,
        )
        session.add(invite)
        await session.flush()
    return to_beta_invite_read(invite)


async def record_beta_access_event(
    session: AsyncSession,
    request: RecordBetaAccessEventRequest,
) -> BetaAccessEventRead:
    existing = await get_by_idempotency(session, BetaAccessEvent, request.idempotency_key)
    if existing:
        return to_beta_access_event_read(existing)

    invite = None
    if request.invite_code:
        invite = await session.scalar(
            select(BetaInvite).where(
                BetaInvite.invite_code == normalize_invite_code(request.invite_code)
            )
        )
    decision = request.decision or decide_beta_access(invite)
    reason = request.reason or build_beta_decision_reason(invite, decision)
    async with transaction(session):
        event = BetaAccessEvent(
            invite_id=invite.id if invite else None,
            client_reference=request.client_reference,
            email=request.email.lower() if request.email else None,
            event_type=request.event_type,
            decision=decision,
            reason=reason,
            idempotency_key=request.idempotency_key,
            access_metadata=request.metadata,
            occurred_at=request.occurred_at or utc_now(),
        )
        session.add(event)
        if invite is not None and decision == "allowed":
            invite.use_count += 1
            if invite.use_count >= invite.max_uses:
                invite.status = "used"
            invite.updated_at = utc_now()
        await session.flush()
    return to_beta_access_event_read(event)


async def record_backup_restore_drill(
    session: AsyncSession,
    request: RecordBackupRestoreDrillRequest,
) -> BackupRestoreDrillRead:
    existing = await get_by_idempotency(session, BackupRestoreDrill, request.idempotency_key)
    if existing:
        return to_backup_restore_drill_read(existing)

    async with transaction(session):
        drill = BackupRestoreDrill(
            environment=request.environment,
            backup_reference=request.backup_reference,
            status=request.status,
            restore_status=request.restore_status,
            rpo_minutes=request.rpo_minutes,
            rto_minutes=request.rto_minutes,
            verified_by_reference=request.verified_by_reference,
            notes=request.notes,
            idempotency_key=request.idempotency_key,
            drill_metadata=request.metadata,
            started_at=request.started_at,
            completed_at=request.completed_at or utc_now(),
        )
        session.add(drill)
        await session.flush()
    return to_backup_restore_drill_read(drill)


async def record_observability_signal(
    session: AsyncSession,
    request: RecordObservabilitySignalRequest,
) -> ObservabilitySignalRead:
    existing = await get_by_idempotency(session, ObservabilitySignal, request.idempotency_key)
    if existing:
        return to_observability_signal_read(existing)

    async with transaction(session):
        signal = ObservabilitySignal(
            service=request.service,
            signal_type=request.signal_type,
            severity=request.severity,
            status=request.status,
            summary=request.summary,
            details=request.details,
            fingerprint=request.fingerprint,
            idempotency_key=request.idempotency_key,
            signal_metadata=request.metadata,
            occurred_at=request.occurred_at or utc_now(),
            resolved_at=request.resolved_at,
        )
        session.add(signal)
        await session.flush()
    return to_observability_signal_read(signal)


async def record_performance_budget(
    session: AsyncSession,
    request: RecordPerformanceBudgetRequest,
) -> PerformanceBudgetRead:
    existing = await get_by_idempotency(session, PerformanceBudget, request.idempotency_key)
    if existing:
        return to_performance_budget_read(existing)

    status = PASSING_STATUS if request.measured_value <= request.budget_value else "failing"
    async with transaction(session):
        budget = PerformanceBudget(
            surface=request.surface,
            route=request.route,
            metric=request.metric,
            budget_value=request.budget_value,
            measured_value=request.measured_value,
            unit=request.unit,
            status=status,
            checked_by_reference=request.checked_by_reference,
            idempotency_key=request.idempotency_key,
            budget_metadata=request.metadata,
            checked_at=request.checked_at or utc_now(),
        )
        session.add(budget)
        await session.flush()
    return to_performance_budget_read(budget)


async def record_readiness_check(
    session: AsyncSession,
    request: RecordOperationalReadinessCheckRequest,
) -> OperationalReadinessCheckRead:
    existing = await get_by_idempotency(session, OperationalReadinessCheck, request.idempotency_key)
    if existing:
        return to_readiness_check_read(existing)

    async with transaction(session):
        check = OperationalReadinessCheck(
            check_area=request.check_area,
            check_name=request.check_name,
            status=request.status,
            severity=request.severity,
            owner_reference=request.owner_reference,
            evidence=request.evidence,
            notes=request.notes,
            completed_at=request.completed_at
            or (utc_now() if request.status == PASSING_STATUS else None),
            due_at=request.due_at,
            idempotency_key=request.idempotency_key,
            check_metadata=request.metadata,
        )
        session.add(check)
        await session.flush()
    return to_readiness_check_read(check)


def calculate_readiness_score(passing_checks: int, total_checks: int) -> Decimal:
    if total_checks <= 0:
        return Decimal("0.00")
    return ((Decimal(passing_checks) / Decimal(total_checks)) * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def decide_beta_access(invite: BetaInvite | None) -> str:
    if invite is None:
        return "denied"
    if invite.status != "active":
        return "denied"
    if invite.expires_at is not None and invite.expires_at < utc_now():
        return "denied"
    if invite.use_count >= invite.max_uses:
        return "denied"
    return "allowed"


def build_beta_decision_reason(invite: BetaInvite | None, decision: str) -> str:
    if decision == "allowed":
        return "Valid beta invite."
    if invite is None:
        return "Invite code not found."
    if invite.status != "active":
        return f"Invite status is {invite.status}."
    if invite.expires_at is not None and invite.expires_at < utc_now():
        return "Invite expired."
    if invite.use_count >= invite.max_uses:
        return "Invite use limit reached."
    return "Beta access denied."


def normalize_invite_code(value: str) -> str:
    cleaned = CODE_PATTERN.sub("", value.upper())[:80]
    return cleaned or f"BETA-{new_uuid().hex[:10]}"


async def ensure_invite_code_available(session: AsyncSession, invite_code: str) -> None:
    existing = await session.scalar(
        select(BetaInvite.id).where(BetaInvite.invite_code == invite_code)
    )
    if existing:
        raise AppError(
            "Beta invite code already exists.", code="invite_code_exists", status_code=409
        )


async def count_all(session: AsyncSession, model: type[Any]) -> int:
    value = await session.scalar(select(func.count()).select_from(model))
    return int(value or 0)


async def count_readiness_checks(session: AsyncSession, status: str) -> int:
    value = await session.scalar(
        select(func.count())
        .select_from(OperationalReadinessCheck)
        .where(OperationalReadinessCheck.status == status)
    )
    return int(value or 0)


async def count_beta_invites(session: AsyncSession, status: str) -> int:
    value = await session.scalar(
        select(func.count()).select_from(BetaInvite).where(BetaInvite.status == status)
    )
    return int(value or 0)


async def count_beta_access_events(session: AsyncSession, decision: str) -> int:
    value = await session.scalar(
        select(func.count())
        .select_from(BetaAccessEvent)
        .where(BetaAccessEvent.decision == decision)
    )
    return int(value or 0)


async def count_observability_signals(
    session: AsyncSession,
    *,
    status: str,
    severity: str | None = None,
) -> int:
    query = (
        select(func.count())
        .select_from(ObservabilitySignal)
        .where(ObservabilitySignal.status == status)
    )
    if severity is not None:
        query = query.where(ObservabilitySignal.severity == severity)
    value = await session.scalar(query)
    return int(value or 0)


async def count_performance_budgets(session: AsyncSession, status: str) -> int:
    value = await session.scalar(
        select(func.count())
        .select_from(PerformanceBudget)
        .where(PerformanceBudget.status == status)
    )
    return int(value or 0)


async def count_verified_backup_drills(session: AsyncSession) -> int:
    value = await session.scalar(
        select(func.count())
        .select_from(BackupRestoreDrill)
        .where(BackupRestoreDrill.status == "verified")
        .where(BackupRestoreDrill.restore_status == "verified")
    )
    return int(value or 0)


async def recent_analytics_events(session: AsyncSession) -> list[AnalyticsEventRead]:
    rows = await session.scalars(
        select(AnalyticsEvent).order_by(AnalyticsEvent.occurred_at.desc()).limit(6)
    )
    return [to_analytics_event_read(row) for row in rows.all()]


async def recent_beta_invites(session: AsyncSession) -> list[BetaInviteRead]:
    rows = await session.scalars(select(BetaInvite).order_by(BetaInvite.created_at.desc()).limit(6))
    return [to_beta_invite_read(row) for row in rows.all()]


async def recent_beta_access_events(session: AsyncSession) -> list[BetaAccessEventRead]:
    rows = await session.scalars(
        select(BetaAccessEvent).order_by(BetaAccessEvent.occurred_at.desc()).limit(6)
    )
    return [to_beta_access_event_read(row) for row in rows.all()]


async def recent_backup_restore_drills(session: AsyncSession) -> list[BackupRestoreDrillRead]:
    rows = await session.scalars(
        select(BackupRestoreDrill).order_by(BackupRestoreDrill.created_at.desc()).limit(6)
    )
    return [to_backup_restore_drill_read(row) for row in rows.all()]


async def recent_observability_signals(session: AsyncSession) -> list[ObservabilitySignalRead]:
    rows = await session.scalars(
        select(ObservabilitySignal).order_by(ObservabilitySignal.occurred_at.desc()).limit(6)
    )
    return [to_observability_signal_read(row) for row in rows.all()]


async def recent_performance_budgets(session: AsyncSession) -> list[PerformanceBudgetRead]:
    rows = await session.scalars(
        select(PerformanceBudget).order_by(PerformanceBudget.checked_at.desc()).limit(6)
    )
    return [to_performance_budget_read(row) for row in rows.all()]


async def recent_readiness_checks(session: AsyncSession) -> list[OperationalReadinessCheckRead]:
    rows = await session.scalars(
        select(OperationalReadinessCheck)
        .order_by(OperationalReadinessCheck.created_at.desc())
        .limit(6)
    )
    return [to_readiness_check_read(row) for row in rows.all()]


async def get_by_idempotency(session: AsyncSession, model: Any, idempotency_key: str) -> Any | None:
    return cast(
        Any | None,
        await session.scalar(select(model).where(model.idempotency_key == idempotency_key)),
    )


def to_analytics_event_read(event: AnalyticsEvent) -> AnalyticsEventRead:
    return AnalyticsEventRead(
        id=event.id,
        event_name=event.event_name,
        actor_reference=event.actor_reference,
        actor_role=event.actor_role,
        resource_type=event.resource_type,
        resource_reference=event.resource_reference,
        source=event.source,
        session_reference=event.session_reference,
        idempotency_key=event.idempotency_key,
        properties=event.properties,
        occurred_at=event.occurred_at,
        created_at=event.created_at,
    )


def to_beta_invite_read(invite: BetaInvite) -> BetaInviteRead:
    return BetaInviteRead(
        id=invite.id,
        email=invite.email,
        participant_role=invite.participant_role,
        invite_code=invite.invite_code,
        status=invite.status,
        invited_by_reference=invite.invited_by_reference,
        max_uses=invite.max_uses,
        use_count=invite.use_count,
        idempotency_key=invite.idempotency_key,
        metadata=invite.invite_metadata,
        expires_at=invite.expires_at,
        created_at=invite.created_at,
        updated_at=invite.updated_at,
    )


def to_beta_access_event_read(event: BetaAccessEvent) -> BetaAccessEventRead:
    return BetaAccessEventRead(
        id=event.id,
        invite_id=event.invite_id,
        client_reference=event.client_reference,
        email=event.email,
        event_type=event.event_type,
        decision=event.decision,
        reason=event.reason,
        idempotency_key=event.idempotency_key,
        metadata=event.access_metadata,
        occurred_at=event.occurred_at,
    )


def to_backup_restore_drill_read(drill: BackupRestoreDrill) -> BackupRestoreDrillRead:
    return BackupRestoreDrillRead(
        id=drill.id,
        environment=drill.environment,
        backup_reference=drill.backup_reference,
        status=drill.status,
        restore_status=drill.restore_status,
        rpo_minutes=drill.rpo_minutes,
        rto_minutes=drill.rto_minutes,
        verified_by_reference=drill.verified_by_reference,
        notes=drill.notes,
        idempotency_key=drill.idempotency_key,
        metadata=drill.drill_metadata,
        started_at=drill.started_at,
        completed_at=drill.completed_at,
        created_at=drill.created_at,
    )


def to_observability_signal_read(signal: ObservabilitySignal) -> ObservabilitySignalRead:
    return ObservabilitySignalRead(
        id=signal.id,
        service=signal.service,
        signal_type=signal.signal_type,
        severity=signal.severity,
        status=signal.status,
        summary=signal.summary,
        details=signal.details,
        fingerprint=signal.fingerprint,
        idempotency_key=signal.idempotency_key,
        metadata=signal.signal_metadata,
        occurred_at=signal.occurred_at,
        resolved_at=signal.resolved_at,
    )


def to_performance_budget_read(budget: PerformanceBudget) -> PerformanceBudgetRead:
    return PerformanceBudgetRead(
        id=budget.id,
        surface=budget.surface,
        route=budget.route,
        metric=budget.metric,
        budget_value=budget.budget_value,
        measured_value=budget.measured_value,
        unit=budget.unit,
        status=budget.status,
        checked_by_reference=budget.checked_by_reference,
        idempotency_key=budget.idempotency_key,
        metadata=budget.budget_metadata,
        checked_at=budget.checked_at,
    )


def to_readiness_check_read(check: OperationalReadinessCheck) -> OperationalReadinessCheckRead:
    return OperationalReadinessCheckRead(
        id=check.id,
        check_area=check.check_area,
        check_name=check.check_name,
        status=check.status,
        severity=check.severity,
        owner_reference=check.owner_reference,
        evidence=check.evidence,
        notes=check.notes,
        idempotency_key=check.idempotency_key,
        metadata=check.check_metadata,
        completed_at=check.completed_at,
        due_at=check.due_at,
        created_at=check.created_at,
        updated_at=check.updated_at,
    )
