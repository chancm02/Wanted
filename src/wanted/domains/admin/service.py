from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Any, cast
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.core.money import CENT
from wanted.core.time import utc_now
from wanted.db.transactions import transaction
from wanted.domains.admin.models import AdminAction, VerificationCheck
from wanted.domains.admin.schemas import (
    AdminActionRead,
    CreateVerificationCheckRequest,
    OperationsDashboardRead,
    RecordAdminActionRequest,
    ReviewVerificationCheckRequest,
    VerificationCheckRead,
)
from wanted.domains.bounties.models import Bounty
from wanted.domains.economics.models import EconomicsSnapshot
from wanted.domains.economics.schemas import (
    CreateEconomicsSnapshotRequest,
    EconomicsSnapshotRead,
    EconomicsSummaryRead,
)
from wanted.domains.messaging.models import Conversation, ConversationMessage
from wanted.domains.messaging.schemas import (
    ConversationMessageRead,
    ConversationRead,
    CreateConversationRequest,
    SendMessageRequest,
)
from wanted.domains.moderation.models import ModerationAction, ModerationReport, TrustDispute
from wanted.domains.moderation.schemas import (
    ModerationActionRead,
    ModerationReportRead,
    OpenDisputeRequest,
    RecordModerationActionRequest,
    ResolveDisputeRequest,
    SubmitModerationReportRequest,
    TrustDisputeRead,
)
from wanted.domains.monetization.models import FinderProSubscription, ProviderSubscription
from wanted.domains.monetization.service import calculate_revenue_intent_total
from wanted.domains.notifications.models import Notification, NotificationPreference
from wanted.domains.notifications.schemas import (
    CreateNotificationRequest,
    NotificationPreferenceRead,
    NotificationRead,
    SetNotificationPreferenceRequest,
)
from wanted.domains.outcomes.models import OutcomeRecord
from wanted.domains.providers.models import ProviderProfile
from wanted.domains.wants.models import Want

DEFAULT_CURRENCY = "USD"
OPERATING_TARGET_RATIO = Decimal("1.25")


async def get_operations_dashboard(session: AsyncSession) -> OperationsDashboardRead:
    conversations = await recent_conversations(session)
    notifications = await recent_notifications(session)
    reports = await recent_reports(session)
    actions = await recent_actions(session)
    disputes = await recent_disputes(session)
    verifications = await recent_verifications(session)
    admin_actions = await recent_admin_actions(session)
    economics_snapshots = await recent_economics_snapshots(session)

    return OperationsDashboardRead(
        open_conversations=await count_conversations(session, "open"),
        unread_notifications=await count_notifications(session, "unread"),
        open_moderation_reports=await count_reports(session, ("new", "in_review")),
        open_disputes=await count_disputes(session, ("open", "in_review")),
        pending_verifications=await count_verifications(session, "pending"),
        admin_actions=await count_all(session, AdminAction),
        recent_conversations=conversations,
        recent_notifications=notifications,
        recent_moderation_reports=reports,
        recent_moderation_actions=actions,
        recent_disputes=disputes,
        recent_verifications=verifications,
        recent_admin_actions=admin_actions,
        recent_economics_snapshots=economics_snapshots,
        economics=await build_economics_summary(session),
    )


async def create_conversation(
    session: AsyncSession,
    request: CreateConversationRequest,
) -> ConversationRead:
    existing = await get_by_idempotency(session, Conversation, request.idempotency_key)
    if existing:
        return await to_conversation_read(session, existing)

    participants = normalize_participants(
        [request.created_by_reference, *request.participant_references]
    )
    now = utc_now()
    async with transaction(session):
        conversation = Conversation(
            subject=request.subject,
            resource_type=request.resource_type,
            resource_reference=request.resource_reference,
            created_by_reference=request.created_by_reference,
            created_by_role=request.created_by_role,
            participant_references=participants,
            idempotency_key=request.idempotency_key,
            conversation_metadata=request.metadata,
            last_message_at=now,
        )
        session.add(conversation)
        await session.flush()

        message = ConversationMessage(
            conversation_id=conversation.id,
            sender_reference=request.created_by_reference,
            sender_role=request.created_by_role,
            body=request.initial_message,
            message_metadata={"initial": True},
        )
        session.add(message)
        add_message_notifications(
            session,
            conversation=conversation,
            sender_reference=request.created_by_reference,
            sender_role=request.created_by_role,
            title=f"New conversation: {request.subject}",
            body=request.initial_message,
            idempotency_seed=f"{request.idempotency_key}:initial",
        )
        await session.flush()

    return await to_conversation_read(session, conversation)


async def send_message(
    session: AsyncSession,
    conversation_id: UUID,
    request: SendMessageRequest,
) -> ConversationMessageRead:
    conversation = await get_conversation(session, conversation_id)
    now = utc_now()
    participants = normalize_participants(
        [*conversation.participant_references, request.sender_reference]
    )
    async with transaction(session):
        message = ConversationMessage(
            conversation_id=conversation.id,
            sender_reference=request.sender_reference,
            sender_role=request.sender_role,
            message_type=request.message_type,
            body=request.body,
            visibility=request.visibility,
            message_metadata=request.metadata,
        )
        session.add(message)
        conversation.participant_references = participants
        conversation.last_message_at = now
        conversation.updated_at = now
        add_message_notifications(
            session,
            conversation=conversation,
            sender_reference=request.sender_reference,
            sender_role=request.sender_role,
            title=f"New message: {conversation.subject}",
            body=request.body,
            idempotency_seed=f"{conversation.id}:{now.isoformat()}",
        )
        await session.flush()
    return to_message_read(message)


async def create_notification(
    session: AsyncSession,
    request: CreateNotificationRequest,
) -> NotificationRead:
    existing = await get_by_idempotency(session, Notification, request.idempotency_key)
    if existing:
        return to_notification_read(existing)

    async with transaction(session):
        notification = Notification(
            client_reference=request.client_reference,
            participant_role=request.participant_role,
            channel=request.channel,
            event_type=request.event_type,
            title=request.title,
            body=request.body,
            resource_type=request.resource_type,
            resource_reference=request.resource_reference,
            idempotency_key=request.idempotency_key,
            payload=request.payload,
        )
        session.add(notification)
        await session.flush()
    return to_notification_read(notification)


async def mark_notification_read(session: AsyncSession, notification_id: UUID) -> NotificationRead:
    notification = await get_notification(session, notification_id)
    async with transaction(session):
        notification.status = "read"
        notification.read_at = utc_now()
        notification.updated_at = utc_now()
        await session.flush()
    return to_notification_read(notification)


async def set_notification_preference(
    session: AsyncSession,
    request: SetNotificationPreferenceRequest,
) -> NotificationPreferenceRead:
    preference = await session.scalar(
        select(NotificationPreference)
        .where(NotificationPreference.client_reference == request.client_reference)
        .where(NotificationPreference.channel == request.channel)
        .where(NotificationPreference.event_type == request.event_type)
    )
    async with transaction(session):
        if preference is None:
            preference = NotificationPreference(
                client_reference=request.client_reference,
                channel=request.channel,
                event_type=request.event_type,
                enabled=request.enabled,
                frequency=request.frequency,
                preference_metadata=request.metadata,
            )
            session.add(preference)
        else:
            preference.enabled = request.enabled
            preference.frequency = request.frequency
            preference.preference_metadata = request.metadata
            preference.updated_at = utc_now()
        await session.flush()
    return to_preference_read(preference)


async def submit_moderation_report(
    session: AsyncSession,
    request: SubmitModerationReportRequest,
) -> ModerationReportRead:
    existing = await get_by_idempotency(session, ModerationReport, request.idempotency_key)
    if existing:
        return to_report_read(existing)

    async with transaction(session):
        report = ModerationReport(
            reporter_reference=request.reporter_reference,
            reporter_role=request.reporter_role,
            target_type=request.target_type,
            target_reference=request.target_reference,
            reason=request.reason,
            details=request.details,
            priority=request.priority,
            queue=request.queue,
            idempotency_key=request.idempotency_key,
            report_metadata=request.metadata,
        )
        session.add(report)
        await session.flush()
    return to_report_read(report)


async def record_moderation_action(
    session: AsyncSession,
    request: RecordModerationActionRequest,
) -> ModerationActionRead:
    existing = await get_by_idempotency(session, ModerationAction, request.idempotency_key)
    if existing:
        return to_action_read(existing)

    report = None
    if request.report_id is not None:
        report = await session.scalar(
            select(ModerationReport).where(ModerationReport.id == request.report_id)
        )
        if report is None:
            raise AppError("Moderation report not found.", code="report_not_found", status_code=404)

    async with transaction(session):
        action = ModerationAction(
            report_id=request.report_id,
            moderator_reference=request.moderator_reference,
            action_type=request.action_type,
            target_type=request.target_type,
            target_reference=request.target_reference,
            decision=request.decision,
            notes=request.notes,
            visibility=request.visibility,
            idempotency_key=request.idempotency_key,
            action_metadata=request.metadata,
        )
        session.add(action)
        if report is not None:
            report.status = "actioned"
            report.updated_at = utc_now()
        await session.flush()
    return to_action_read(action)


async def open_dispute(
    session: AsyncSession,
    request: OpenDisputeRequest,
) -> TrustDisputeRead:
    existing = await get_by_idempotency(session, TrustDispute, request.idempotency_key)
    if existing:
        return to_dispute_read(existing)

    async with transaction(session):
        dispute = TrustDispute(
            claimant_reference=request.claimant_reference,
            claimant_role=request.claimant_role,
            counterparty_reference=request.counterparty_reference,
            counterparty_role=request.counterparty_role,
            resource_type=request.resource_type,
            resource_reference=request.resource_reference,
            reason=request.reason,
            details=request.details,
            priority=request.priority,
            idempotency_key=request.idempotency_key,
            dispute_metadata=request.metadata,
        )
        session.add(dispute)
        await session.flush()
    return to_dispute_read(dispute)


async def resolve_dispute(
    session: AsyncSession,
    dispute_id: UUID,
    request: ResolveDisputeRequest,
) -> TrustDisputeRead:
    dispute = await get_dispute(session, dispute_id)
    async with transaction(session):
        dispute.status = "resolved"
        dispute.outcome = request.outcome
        dispute.resolution = request.resolution
        dispute.resolved_at = utc_now()
        dispute.updated_at = utc_now()
        session.add(
            ModerationAction(
                report_id=None,
                moderator_reference=request.moderator_reference,
                action_type="resolve_dispute",
                target_type="dispute",
                target_reference=str(dispute.id),
                decision=request.outcome,
                notes=request.resolution,
                idempotency_key=f"dispute-resolution-{dispute.id}",
                action_metadata={"claimant_reference": dispute.claimant_reference},
            )
        )
        await session.flush()
    return to_dispute_read(dispute)


async def create_verification_check(
    session: AsyncSession,
    request: CreateVerificationCheckRequest,
) -> VerificationCheckRead:
    existing = await get_by_idempotency(session, VerificationCheck, request.idempotency_key)
    if existing:
        return to_verification_read(existing)

    async with transaction(session):
        check = VerificationCheck(
            subject_type=request.subject_type,
            subject_reference=request.subject_reference,
            verification_type=request.verification_type,
            requested_by_reference=request.requested_by_reference,
            evidence=request.evidence,
            risk_flags=request.risk_flags,
            notes=request.notes,
            expires_at=request.expires_at,
            idempotency_key=request.idempotency_key,
        )
        session.add(check)
        await session.flush()
    return to_verification_read(check)


async def review_verification_check(
    session: AsyncSession,
    check_id: UUID,
    request: ReviewVerificationCheckRequest,
) -> VerificationCheckRead:
    check = await get_verification(session, check_id)
    async with transaction(session):
        check.status = request.status
        check.reviewer_reference = request.reviewer_reference
        check.risk_flags = request.risk_flags
        check.notes = request.notes
        check.reviewed_at = utc_now()
        check.updated_at = utc_now()
        await session.flush()
    return to_verification_read(check)


async def record_admin_action(
    session: AsyncSession,
    request: RecordAdminActionRequest,
) -> AdminActionRead:
    existing = await get_by_idempotency(session, AdminAction, request.idempotency_key)
    if existing:
        return to_admin_action_read(existing)

    async with transaction(session):
        action = AdminAction(
            actor_reference=request.actor_reference,
            action_type=request.action_type,
            target_type=request.target_type,
            target_reference=request.target_reference,
            reason=request.reason,
            status=request.status,
            idempotency_key=request.idempotency_key,
            action_metadata=request.metadata,
        )
        session.add(action)
        await session.flush()
    return to_admin_action_read(action)


async def create_economics_snapshot(
    session: AsyncSession,
    request: CreateEconomicsSnapshotRequest,
) -> EconomicsSnapshotRead:
    existing = await get_by_idempotency(session, EconomicsSnapshot, request.idempotency_key)
    if existing:
        return to_economics_snapshot_read(existing)

    revenue_intent = normalize_money(
        request.revenue_intent
        if request.revenue_intent is not None
        else await calculate_total_revenue_intent(session)
    )
    mrr = normalize_money(
        request.monthly_recurring_revenue
        if request.monthly_recurring_revenue is not None
        else await calculate_monthly_recurring_revenue(session)
    )
    variable_costs = normalize_money(request.variable_costs)
    fixed_costs = normalize_money(request.fixed_costs)
    expected_costs = normalize_money(
        request.expected_next_month_operating_costs
        if request.expected_next_month_operating_costs > 0
        else fixed_costs
    )
    gross_profit = normalize_money(revenue_intent - variable_costs)
    gross_margin = calculate_margin(gross_profit, revenue_intent)
    contribution_margin = calculate_margin(gross_profit - fixed_costs, revenue_intent)
    coverage = calculate_operating_coverage(gross_profit, expected_costs)
    active_wants = request.active_wants
    if active_wants is None:
        active_wants = await count_active_wants(session)
    fulfilled_wants = request.fulfilled_wants
    if fulfilled_wants is None:
        fulfilled_wants = await count_fulfilled_wants(session)
    active_providers = request.active_providers
    if active_providers is None:
        active_providers = await count_all(session, ProviderProfile)

    async with transaction(session):
        snapshot = EconomicsSnapshot(
            period_start=request.period_start,
            period_end=request.period_end,
            currency=request.currency.upper(),
            revenue_intent=revenue_intent,
            monthly_recurring_revenue=mrr,
            variable_costs=variable_costs,
            fixed_costs=fixed_costs,
            gross_profit=gross_profit,
            gross_margin_percent=gross_margin,
            contribution_margin_percent=contribution_margin,
            expected_next_month_operating_costs=expected_costs,
            operating_cost_coverage_ratio=coverage,
            operating_target_met=coverage >= OPERATING_TARGET_RATIO,
            active_wants=active_wants,
            fulfilled_wants=fulfilled_wants,
            active_seekers=request.active_seekers,
            active_finders=request.active_finders,
            active_providers=active_providers,
            notes=request.notes,
            idempotency_key=request.idempotency_key,
            snapshot_metadata=request.metadata,
        )
        session.add(snapshot)
        await session.flush()
    return to_economics_snapshot_read(snapshot)


async def build_economics_summary(session: AsyncSession) -> EconomicsSummaryRead:
    latest = await latest_economics_snapshot(session)
    revenue_intent = await calculate_total_revenue_intent(session)
    mrr = await calculate_monthly_recurring_revenue(session)
    bounty_fee_intent = await calculate_bounty_fee_intent(session)
    variable_costs = normalize_money(latest.variable_costs if latest else Decimal("0.00"))
    fixed_costs = normalize_money(latest.fixed_costs if latest else Decimal("0.00"))
    expected_costs = normalize_money(
        latest.expected_next_month_operating_costs if latest else Decimal("0.00")
    )
    gross_profit = normalize_money(revenue_intent - variable_costs)
    gross_margin = calculate_margin(gross_profit, revenue_intent)
    coverage = calculate_operating_coverage(gross_profit, expected_costs)

    return EconomicsSummaryRead(
        revenue_intent_total=revenue_intent,
        monthly_recurring_revenue=mrr,
        bounty_fee_intent_total=bounty_fee_intent,
        variable_costs=variable_costs,
        fixed_costs=fixed_costs,
        gross_profit=gross_profit,
        gross_margin_percent=gross_margin,
        expected_next_month_operating_costs=expected_costs,
        operating_cost_coverage_ratio=coverage,
        operating_target_met=coverage >= OPERATING_TARGET_RATIO,
        operating_target_ratio=OPERATING_TARGET_RATIO,
        latest_snapshot=to_economics_snapshot_read(latest) if latest else None,
    )


async def calculate_total_revenue_intent(session: AsyncSession) -> Decimal:
    return normalize_money(
        await calculate_revenue_intent_total(session) + await calculate_bounty_fee_intent(session)
    )


async def calculate_bounty_fee_intent(session: AsyncSession) -> Decimal:
    value = await session.scalar(select(func.coalesce(func.sum(Bounty.platform_fee_amount), 0)))
    return normalize_money(Decimal(str(value or 0)))


async def calculate_monthly_recurring_revenue(session: AsyncSession) -> Decimal:
    provider_value = await session.scalar(
        select(func.coalesce(func.sum(ProviderSubscription.monthly_price), 0))
    )
    finder_value = await session.scalar(
        select(func.coalesce(func.sum(FinderProSubscription.monthly_price), 0))
    )
    return normalize_money(Decimal(str(provider_value or 0)) + Decimal(str(finder_value or 0)))


def calculate_operating_coverage(
    gross_profit: Decimal,
    expected_next_month_operating_costs: Decimal,
) -> Decimal:
    expected = Decimal(expected_next_month_operating_costs)
    if expected <= 0:
        return Decimal("0.00")
    return (Decimal(gross_profit) / expected).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_margin(numerator: Decimal, denominator: Decimal) -> Decimal:
    denominator = Decimal(denominator)
    if denominator <= 0:
        return Decimal("0.00")
    return ((Decimal(numerator) / denominator) * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


async def latest_economics_snapshot(session: AsyncSession) -> EconomicsSnapshot | None:
    return cast(
        EconomicsSnapshot | None,
        await session.scalar(
            select(EconomicsSnapshot).order_by(EconomicsSnapshot.period_end.desc()).limit(1)
        ),
    )


async def recent_conversations(session: AsyncSession) -> list[ConversationRead]:
    rows = await session.scalars(
        select(Conversation)
        .order_by(Conversation.last_message_at.desc().nullslast(), Conversation.created_at.desc())
        .limit(6)
    )
    return [await to_conversation_read(session, row) for row in rows.all()]


async def recent_notifications(session: AsyncSession) -> list[NotificationRead]:
    rows = await session.scalars(
        select(Notification).order_by(Notification.created_at.desc()).limit(6)
    )
    return [to_notification_read(row) for row in rows.all()]


async def recent_reports(session: AsyncSession) -> list[ModerationReportRead]:
    rows = await session.scalars(
        select(ModerationReport).order_by(ModerationReport.created_at.desc()).limit(6)
    )
    return [to_report_read(row) for row in rows.all()]


async def recent_actions(session: AsyncSession) -> list[ModerationActionRead]:
    rows = await session.scalars(
        select(ModerationAction).order_by(ModerationAction.created_at.desc()).limit(6)
    )
    return [to_action_read(row) for row in rows.all()]


async def recent_disputes(session: AsyncSession) -> list[TrustDisputeRead]:
    rows = await session.scalars(
        select(TrustDispute).order_by(TrustDispute.opened_at.desc()).limit(6)
    )
    return [to_dispute_read(row) for row in rows.all()]


async def recent_verifications(session: AsyncSession) -> list[VerificationCheckRead]:
    rows = await session.scalars(
        select(VerificationCheck).order_by(VerificationCheck.created_at.desc()).limit(6)
    )
    return [to_verification_read(row) for row in rows.all()]


async def recent_admin_actions(session: AsyncSession) -> list[AdminActionRead]:
    rows = await session.scalars(
        select(AdminAction).order_by(AdminAction.created_at.desc()).limit(6)
    )
    return [to_admin_action_read(row) for row in rows.all()]


async def recent_economics_snapshots(session: AsyncSession) -> list[EconomicsSnapshotRead]:
    rows = await session.scalars(
        select(EconomicsSnapshot).order_by(EconomicsSnapshot.period_end.desc()).limit(6)
    )
    return [to_economics_snapshot_read(row) for row in rows.all()]


async def get_conversation(session: AsyncSession, conversation_id: UUID) -> Conversation:
    conversation = await session.scalar(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    if conversation is None:
        raise AppError("Conversation not found.", code="conversation_not_found", status_code=404)
    return conversation


async def get_notification(session: AsyncSession, notification_id: UUID) -> Notification:
    notification = await session.scalar(
        select(Notification).where(Notification.id == notification_id)
    )
    if notification is None:
        raise AppError("Notification not found.", code="notification_not_found", status_code=404)
    return notification


async def get_dispute(session: AsyncSession, dispute_id: UUID) -> TrustDispute:
    dispute = await session.scalar(select(TrustDispute).where(TrustDispute.id == dispute_id))
    if dispute is None:
        raise AppError("Dispute not found.", code="dispute_not_found", status_code=404)
    return dispute


async def get_verification(session: AsyncSession, check_id: UUID) -> VerificationCheck:
    check = await session.scalar(select(VerificationCheck).where(VerificationCheck.id == check_id))
    if check is None:
        raise AppError(
            "Verification check not found.", code="verification_not_found", status_code=404
        )
    return check


async def get_by_idempotency(session: AsyncSession, model: Any, idempotency_key: str) -> Any | None:
    return cast(
        Any | None,
        await session.scalar(select(model).where(model.idempotency_key == idempotency_key)),
    )


async def count_all(session: AsyncSession, model: type[Any]) -> int:
    value = await session.scalar(select(func.count()).select_from(model))
    return int(value or 0)


async def count_conversations(session: AsyncSession, status: str) -> int:
    value = await session.scalar(
        select(func.count()).select_from(Conversation).where(Conversation.status == status)
    )
    return int(value or 0)


async def count_notifications(session: AsyncSession, status: str) -> int:
    value = await session.scalar(
        select(func.count()).select_from(Notification).where(Notification.status == status)
    )
    return int(value or 0)


async def count_reports(session: AsyncSession, statuses: tuple[str, ...]) -> int:
    value = await session.scalar(
        select(func.count())
        .select_from(ModerationReport)
        .where(ModerationReport.status.in_(statuses))
    )
    return int(value or 0)


async def count_disputes(session: AsyncSession, statuses: tuple[str, ...]) -> int:
    value = await session.scalar(
        select(func.count()).select_from(TrustDispute).where(TrustDispute.status.in_(statuses))
    )
    return int(value or 0)


async def count_verifications(session: AsyncSession, status: str) -> int:
    value = await session.scalar(
        select(func.count())
        .select_from(VerificationCheck)
        .where(VerificationCheck.status == status)
    )
    return int(value or 0)


async def count_active_wants(session: AsyncSession) -> int:
    value = await session.scalar(
        select(func.count()).select_from(Want).where(Want.status == "published")
    )
    return int(value or 0)


async def count_fulfilled_wants(session: AsyncSession) -> int:
    value = await session.scalar(
        select(func.count()).select_from(OutcomeRecord).where(OutcomeRecord.status == "fulfilled")
    )
    return int(value or 0)


def add_message_notifications(
    session: AsyncSession,
    *,
    conversation: Conversation,
    sender_reference: str,
    sender_role: str,
    title: str,
    body: str,
    idempotency_seed: str,
) -> None:
    for participant in conversation.participant_references:
        if participant == sender_reference:
            continue
        session.add(
            Notification(
                client_reference=participant,
                participant_role="participant",
                channel="in_app",
                event_type="message_received",
                title=title,
                body=body[:1000],
                resource_type="conversation",
                resource_reference=str(conversation.id),
                idempotency_key=f"{idempotency_seed}:{participant}",
                payload={
                    "conversation_id": str(conversation.id),
                    "sender_reference": sender_reference,
                    "sender_role": sender_role,
                },
            )
        )


def normalize_participants(values: list[str]) -> list[str]:
    normalized: list[str] = []
    for value in values:
        cleaned = value.strip()
        if cleaned and cleaned not in normalized:
            normalized.append(cleaned)
    return normalized


def normalize_money(value: Decimal | int | str) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


async def to_conversation_read(
    session: AsyncSession, conversation: Conversation
) -> ConversationRead:
    messages = await session.scalars(
        select(ConversationMessage)
        .where(ConversationMessage.conversation_id == conversation.id)
        .order_by(ConversationMessage.created_at.desc())
        .limit(3)
    )
    return ConversationRead(
        id=conversation.id,
        subject=conversation.subject,
        resource_type=conversation.resource_type,
        resource_reference=conversation.resource_reference,
        created_by_reference=conversation.created_by_reference,
        created_by_role=conversation.created_by_role,
        status=conversation.status,
        participant_references=conversation.participant_references,
        trust_state=conversation.trust_state,
        idempotency_key=conversation.idempotency_key,
        metadata=conversation.conversation_metadata,
        last_message_at=conversation.last_message_at,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        recent_messages=[to_message_read(row) for row in reversed(messages.all())],
    )


def to_message_read(message: ConversationMessage) -> ConversationMessageRead:
    return ConversationMessageRead(
        id=message.id,
        conversation_id=message.conversation_id,
        sender_reference=message.sender_reference,
        sender_role=message.sender_role,
        message_type=message.message_type,
        body=message.body,
        visibility=message.visibility,
        moderation_status=message.moderation_status,
        metadata=message.message_metadata,
        created_at=message.created_at,
        updated_at=message.updated_at,
    )


def to_notification_read(notification: Notification) -> NotificationRead:
    return NotificationRead(
        id=notification.id,
        client_reference=notification.client_reference,
        participant_role=notification.participant_role,
        channel=notification.channel,
        event_type=notification.event_type,
        title=notification.title,
        body=notification.body,
        resource_type=notification.resource_type,
        resource_reference=notification.resource_reference,
        status=notification.status,
        idempotency_key=notification.idempotency_key,
        payload=notification.payload,
        created_at=notification.created_at,
        updated_at=notification.updated_at,
        read_at=notification.read_at,
    )


def to_preference_read(preference: NotificationPreference) -> NotificationPreferenceRead:
    return NotificationPreferenceRead(
        id=preference.id,
        client_reference=preference.client_reference,
        channel=preference.channel,
        event_type=preference.event_type,
        enabled=preference.enabled,
        frequency=preference.frequency,
        metadata=preference.preference_metadata,
        created_at=preference.created_at,
        updated_at=preference.updated_at,
    )


def to_report_read(report: ModerationReport) -> ModerationReportRead:
    return ModerationReportRead(
        id=report.id,
        reporter_reference=report.reporter_reference,
        reporter_role=report.reporter_role,
        target_type=report.target_type,
        target_reference=report.target_reference,
        reason=report.reason,
        details=report.details,
        status=report.status,
        priority=report.priority,
        queue=report.queue,
        idempotency_key=report.idempotency_key,
        metadata=report.report_metadata,
        created_at=report.created_at,
        updated_at=report.updated_at,
    )


def to_action_read(action: ModerationAction) -> ModerationActionRead:
    return ModerationActionRead(
        id=action.id,
        report_id=action.report_id,
        moderator_reference=action.moderator_reference,
        action_type=action.action_type,
        target_type=action.target_type,
        target_reference=action.target_reference,
        decision=action.decision,
        notes=action.notes,
        visibility=action.visibility,
        idempotency_key=action.idempotency_key,
        metadata=action.action_metadata,
        created_at=action.created_at,
    )


def to_dispute_read(dispute: TrustDispute) -> TrustDisputeRead:
    return TrustDisputeRead(
        id=dispute.id,
        claimant_reference=dispute.claimant_reference,
        claimant_role=dispute.claimant_role,
        counterparty_reference=dispute.counterparty_reference,
        counterparty_role=dispute.counterparty_role,
        resource_type=dispute.resource_type,
        resource_reference=dispute.resource_reference,
        reason=dispute.reason,
        details=dispute.details,
        status=dispute.status,
        priority=dispute.priority,
        resolution=dispute.resolution,
        outcome=dispute.outcome,
        idempotency_key=dispute.idempotency_key,
        metadata=dispute.dispute_metadata,
        opened_at=dispute.opened_at,
        resolved_at=dispute.resolved_at,
        updated_at=dispute.updated_at,
    )


def to_verification_read(check: VerificationCheck) -> VerificationCheckRead:
    return VerificationCheckRead(
        id=check.id,
        subject_type=check.subject_type,
        subject_reference=check.subject_reference,
        verification_type=check.verification_type,
        requested_by_reference=check.requested_by_reference,
        status=check.status,
        reviewer_reference=check.reviewer_reference,
        evidence=check.evidence,
        risk_flags=check.risk_flags,
        notes=check.notes,
        idempotency_key=check.idempotency_key,
        created_at=check.created_at,
        updated_at=check.updated_at,
        reviewed_at=check.reviewed_at,
        expires_at=check.expires_at,
    )


def to_admin_action_read(action: AdminAction) -> AdminActionRead:
    return AdminActionRead(
        id=action.id,
        actor_reference=action.actor_reference,
        action_type=action.action_type,
        target_type=action.target_type,
        target_reference=action.target_reference,
        reason=action.reason,
        status=action.status,
        idempotency_key=action.idempotency_key,
        metadata=action.action_metadata,
        created_at=action.created_at,
    )


def to_economics_snapshot_read(snapshot: EconomicsSnapshot) -> EconomicsSnapshotRead:
    return EconomicsSnapshotRead(
        id=snapshot.id,
        period_start=snapshot.period_start,
        period_end=snapshot.period_end,
        currency=snapshot.currency,
        revenue_intent=snapshot.revenue_intent,
        monthly_recurring_revenue=snapshot.monthly_recurring_revenue,
        variable_costs=snapshot.variable_costs,
        fixed_costs=snapshot.fixed_costs,
        gross_profit=snapshot.gross_profit,
        gross_margin_percent=snapshot.gross_margin_percent,
        contribution_margin_percent=snapshot.contribution_margin_percent,
        expected_next_month_operating_costs=snapshot.expected_next_month_operating_costs,
        operating_cost_coverage_ratio=snapshot.operating_cost_coverage_ratio,
        operating_target_met=snapshot.operating_target_met,
        active_wants=snapshot.active_wants,
        fulfilled_wants=snapshot.fulfilled_wants,
        active_seekers=snapshot.active_seekers,
        active_finders=snapshot.active_finders,
        active_providers=snapshot.active_providers,
        notes=snapshot.notes,
        idempotency_key=snapshot.idempotency_key,
        metadata=snapshot.snapshot_metadata,
        created_at=snapshot.created_at,
    )
