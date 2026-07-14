from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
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
from wanted.domains.admin.production_service import (
    create_beta_invite,
    get_production_readiness_dashboard,
    record_analytics_event,
    record_backup_restore_drill,
    record_beta_access_event,
    record_observability_signal,
    record_performance_budget,
    record_readiness_check,
)
from wanted.domains.analytics.schemas import AnalyticsEventRead, RecordAnalyticsEventRequest

router = APIRouter(prefix="/production", tags=["production"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("/readiness", response_model=ProductionReadinessDashboardRead)
async def readiness(session: SessionDependency) -> ProductionReadinessDashboardRead:
    return await get_production_readiness_dashboard(session)


@router.post(
    "/analytics/events",
    response_model=AnalyticsEventRead,
    status_code=status.HTTP_201_CREATED,
)
async def analytics_event(
    request: RecordAnalyticsEventRequest,
    session: SessionDependency,
) -> AnalyticsEventRead:
    return await record_analytics_event(session, request)


@router.post(
    "/beta/invites",
    response_model=BetaInviteRead,
    status_code=status.HTTP_201_CREATED,
)
async def beta_invite(
    request: CreateBetaInviteRequest,
    session: SessionDependency,
) -> BetaInviteRead:
    return await create_beta_invite(session, request)


@router.post(
    "/beta/access-events",
    response_model=BetaAccessEventRead,
    status_code=status.HTTP_201_CREATED,
)
async def beta_access_event(
    request: RecordBetaAccessEventRequest,
    session: SessionDependency,
) -> BetaAccessEventRead:
    return await record_beta_access_event(session, request)


@router.post(
    "/backup-restore-drills",
    response_model=BackupRestoreDrillRead,
    status_code=status.HTTP_201_CREATED,
)
async def backup_restore_drill(
    request: RecordBackupRestoreDrillRequest,
    session: SessionDependency,
) -> BackupRestoreDrillRead:
    return await record_backup_restore_drill(session, request)


@router.post(
    "/observability/signals",
    response_model=ObservabilitySignalRead,
    status_code=status.HTTP_201_CREATED,
)
async def observability_signal(
    request: RecordObservabilitySignalRequest,
    session: SessionDependency,
) -> ObservabilitySignalRead:
    return await record_observability_signal(session, request)


@router.post(
    "/performance/budgets",
    response_model=PerformanceBudgetRead,
    status_code=status.HTTP_201_CREATED,
)
async def performance_budget(
    request: RecordPerformanceBudgetRequest,
    session: SessionDependency,
) -> PerformanceBudgetRead:
    return await record_performance_budget(session, request)


@router.post(
    "/readiness-checks",
    response_model=OperationalReadinessCheckRead,
    status_code=status.HTTP_201_CREATED,
)
async def readiness_check(
    request: RecordOperationalReadinessCheckRequest,
    session: SessionDependency,
) -> OperationalReadinessCheckRead:
    return await record_readiness_check(session, request)
