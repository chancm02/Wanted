from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.admin.schemas import (
    AdminActionRead,
    CreateVerificationCheckRequest,
    OperationsDashboardRead,
    RecordAdminActionRequest,
    ReviewVerificationCheckRequest,
    VerificationCheckRead,
)
from wanted.domains.admin.service import (
    create_conversation,
    create_economics_snapshot,
    create_notification,
    create_verification_check,
    get_operations_dashboard,
    mark_notification_read,
    open_dispute,
    record_admin_action,
    record_moderation_action,
    resolve_dispute,
    review_verification_check,
    send_message,
    set_notification_preference,
    submit_moderation_report,
)
from wanted.domains.economics.schemas import CreateEconomicsSnapshotRequest, EconomicsSnapshotRead
from wanted.domains.messaging.schemas import (
    ConversationMessageRead,
    ConversationRead,
    CreateConversationRequest,
    SendMessageRequest,
)
from wanted.domains.moderation.schemas import (
    ModerationActionRead,
    ModerationReportRead,
    OpenDisputeRequest,
    RecordModerationActionRequest,
    ResolveDisputeRequest,
    SubmitModerationReportRequest,
    TrustDisputeRead,
)
from wanted.domains.notifications.schemas import (
    CreateNotificationRequest,
    NotificationPreferenceRead,
    NotificationRead,
    SetNotificationPreferenceRequest,
)

router = APIRouter(prefix="/operations", tags=["operations"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("/dashboard", response_model=OperationsDashboardRead)
async def dashboard(session: SessionDependency) -> OperationsDashboardRead:
    return await get_operations_dashboard(session)


@router.post(
    "/conversations",
    response_model=ConversationRead,
    status_code=status.HTTP_201_CREATED,
)
async def conversation(
    request: CreateConversationRequest,
    session: SessionDependency,
) -> ConversationRead:
    return await create_conversation(session, request)


@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=ConversationMessageRead,
    status_code=status.HTTP_201_CREATED,
)
async def message(
    conversation_id: UUID,
    request: SendMessageRequest,
    session: SessionDependency,
) -> ConversationMessageRead:
    return await send_message(session, conversation_id, request)


@router.post(
    "/notifications",
    response_model=NotificationRead,
    status_code=status.HTTP_201_CREATED,
)
async def notification(
    request: CreateNotificationRequest,
    session: SessionDependency,
) -> NotificationRead:
    return await create_notification(session, request)


@router.post("/notifications/{notification_id}/read", response_model=NotificationRead)
async def read_notification(
    notification_id: UUID,
    session: SessionDependency,
) -> NotificationRead:
    return await mark_notification_read(session, notification_id)


@router.put(
    "/notifications/preferences",
    response_model=NotificationPreferenceRead,
)
async def notification_preference(
    request: SetNotificationPreferenceRequest,
    session: SessionDependency,
) -> NotificationPreferenceRead:
    return await set_notification_preference(session, request)


@router.post(
    "/moderation/reports",
    response_model=ModerationReportRead,
    status_code=status.HTTP_201_CREATED,
)
async def moderation_report(
    request: SubmitModerationReportRequest,
    session: SessionDependency,
) -> ModerationReportRead:
    return await submit_moderation_report(session, request)


@router.post(
    "/moderation/actions",
    response_model=ModerationActionRead,
    status_code=status.HTTP_201_CREATED,
)
async def moderation_action(
    request: RecordModerationActionRequest,
    session: SessionDependency,
) -> ModerationActionRead:
    return await record_moderation_action(session, request)


@router.post(
    "/disputes",
    response_model=TrustDisputeRead,
    status_code=status.HTTP_201_CREATED,
)
async def dispute(
    request: OpenDisputeRequest,
    session: SessionDependency,
) -> TrustDisputeRead:
    return await open_dispute(session, request)


@router.post("/disputes/{dispute_id}/resolve", response_model=TrustDisputeRead)
async def dispute_resolution(
    dispute_id: UUID,
    request: ResolveDisputeRequest,
    session: SessionDependency,
) -> TrustDisputeRead:
    return await resolve_dispute(session, dispute_id, request)


@router.post(
    "/verification/checks",
    response_model=VerificationCheckRead,
    status_code=status.HTTP_201_CREATED,
)
async def verification_check(
    request: CreateVerificationCheckRequest,
    session: SessionDependency,
) -> VerificationCheckRead:
    return await create_verification_check(session, request)


@router.post("/verification/checks/{check_id}/review", response_model=VerificationCheckRead)
async def verification_review(
    check_id: UUID,
    request: ReviewVerificationCheckRequest,
    session: SessionDependency,
) -> VerificationCheckRead:
    return await review_verification_check(session, check_id, request)


@router.post(
    "/admin/actions",
    response_model=AdminActionRead,
    status_code=status.HTTP_201_CREATED,
)
async def admin_action(
    request: RecordAdminActionRequest,
    session: SessionDependency,
) -> AdminActionRead:
    return await record_admin_action(session, request)


@router.post(
    "/economics/snapshots",
    response_model=EconomicsSnapshotRead,
    status_code=status.HTTP_201_CREATED,
)
async def economics_snapshot(
    request: CreateEconomicsSnapshotRequest,
    session: SessionDependency,
) -> EconomicsSnapshotRead:
    return await create_economics_snapshot(session, request)
