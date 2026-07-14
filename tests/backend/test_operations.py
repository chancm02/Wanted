from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.domains.admin.schemas import (
    AdminActionRead,
    CreateVerificationCheckRequest,
    OperationsDashboardRead,
    RecordAdminActionRequest,
    ReviewVerificationCheckRequest,
    VerificationCheckRead,
)
from wanted.domains.admin.service import calculate_margin, calculate_operating_coverage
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


def test_economics_target_math_is_deterministic() -> None:
    assert calculate_operating_coverage(Decimal("1250.00"), Decimal("1000.00")) == Decimal("1.25")
    assert calculate_operating_coverage(Decimal("1250.00"), Decimal("0.00")) == Decimal("0.00")
    assert calculate_margin(Decimal("40.00"), Decimal("100.00")) == Decimal("40.00")
    assert calculate_margin(Decimal("40.00"), Decimal("0.00")) == Decimal("0.00")


def test_operations_dashboard_endpoint(monkeypatch) -> None:
    async def fake_dashboard(_session) -> OperationsDashboardRead:
        return make_dashboard()

    monkeypatch.setattr("wanted.api.routes.operations.get_operations_dashboard", fake_dashboard)

    client = TestClient(create_app())
    response = client.get("/api/v1/operations/dashboard")

    assert response.status_code == 200
    assert response.json()["open_moderation_reports"] == 1
    assert response.json()["economics"]["operating_target_met"] is True


def test_messaging_and_notification_endpoints(monkeypatch) -> None:
    conversation_id = uuid4()
    notification_id = uuid4()

    async def fake_conversation(
        _session,
        request: CreateConversationRequest,
    ) -> ConversationRead:
        assert request.created_by_reference == "seeker-client"
        assert request.participant_references == ["provider-client"]
        return make_conversation(conversation_id)

    async def fake_message(
        _session,
        route_conversation_id: UUID,
        request: SendMessageRequest,
    ) -> ConversationMessageRead:
        assert route_conversation_id == conversation_id
        assert request.sender_reference == "provider-client"
        return make_message(conversation_id)

    async def fake_notification(
        _session,
        request: CreateNotificationRequest,
    ) -> NotificationRead:
        assert request.client_reference == "finder-client"
        return make_notification(notification_id)

    async def fake_read(_session, route_notification_id: UUID) -> NotificationRead:
        assert route_notification_id == notification_id
        return make_notification(notification_id, status="read")

    async def fake_preference(
        _session,
        request: SetNotificationPreferenceRequest,
    ) -> NotificationPreferenceRead:
        assert request.event_type == "message_received"
        return make_preference()

    monkeypatch.setattr("wanted.api.routes.operations.create_conversation", fake_conversation)
    monkeypatch.setattr("wanted.api.routes.operations.send_message", fake_message)
    monkeypatch.setattr("wanted.api.routes.operations.create_notification", fake_notification)
    monkeypatch.setattr("wanted.api.routes.operations.mark_notification_read", fake_read)
    monkeypatch.setattr("wanted.api.routes.operations.set_notification_preference", fake_preference)

    client = TestClient(create_app())
    conversation_response = client.post(
        "/api/v1/operations/conversations",
        json={
            "subject": "Question about a Want",
            "created_by_reference": "seeker-client",
            "participant_references": ["provider-client"],
            "initial_message": "Can you fulfill this?",
            "idempotency_key": "conversation-test-key",
        },
    )
    message_response = client.post(
        f"/api/v1/operations/conversations/{conversation_id}/messages",
        json={"sender_reference": "provider-client", "body": "Yes, we can."},
    )
    notification_response = client.post(
        "/api/v1/operations/notifications",
        json={
            "client_reference": "finder-client",
            "event_type": "hunt_update",
            "title": "Hunt updated",
            "body": "A Want changed.",
            "idempotency_key": "notification-test-key",
        },
    )
    read_response = client.post(f"/api/v1/operations/notifications/{notification_id}/read")
    preference_response = client.put(
        "/api/v1/operations/notifications/preferences",
        json={"client_reference": "finder-client", "event_type": "message_received"},
    )

    assert conversation_response.status_code == 201
    assert conversation_response.json()["participant_references"] == [
        "seeker-client",
        "provider-client",
    ]
    assert message_response.status_code == 201
    assert message_response.json()["body"] == "Yes, we can."
    assert notification_response.status_code == 201
    assert read_response.json()["status"] == "read"
    assert preference_response.json()["enabled"] is True


def test_trust_admin_and_economics_endpoints(monkeypatch) -> None:
    report_id = uuid4()
    dispute_id = uuid4()
    verification_id = uuid4()

    async def fake_report(
        _session,
        request: SubmitModerationReportRequest,
    ) -> ModerationReportRead:
        assert request.reason == "spam"
        return make_report(report_id)

    async def fake_action(
        _session,
        request: RecordModerationActionRequest,
    ) -> ModerationActionRead:
        assert request.report_id == report_id
        return make_action(report_id)

    async def fake_dispute(_session, request: OpenDisputeRequest) -> TrustDisputeRead:
        assert request.reason == "outcome_disagreement"
        return make_dispute(dispute_id)

    async def fake_resolution(
        _session,
        route_dispute_id: UUID,
        request: ResolveDisputeRequest,
    ) -> TrustDisputeRead:
        assert route_dispute_id == dispute_id
        assert request.outcome == "seeker_refunded"
        return make_dispute(dispute_id, status="resolved", outcome="seeker_refunded")

    async def fake_verification(
        _session,
        request: CreateVerificationCheckRequest,
    ) -> VerificationCheckRead:
        assert request.verification_type == "business_identity"
        return make_verification(verification_id)

    async def fake_review(
        _session,
        route_check_id: UUID,
        request: ReviewVerificationCheckRequest,
    ) -> VerificationCheckRead:
        assert route_check_id == verification_id
        assert request.status == "verified"
        return make_verification(verification_id, status="verified")

    async def fake_admin(
        _session,
        request: RecordAdminActionRequest,
    ) -> AdminActionRead:
        assert request.action_type == "category_rule_update"
        return make_admin_action()

    async def fake_snapshot(
        _session,
        request: CreateEconomicsSnapshotRequest,
    ) -> EconomicsSnapshotRead:
        assert request.variable_costs == Decimal("25.00")
        return make_snapshot()

    monkeypatch.setattr("wanted.api.routes.operations.submit_moderation_report", fake_report)
    monkeypatch.setattr("wanted.api.routes.operations.record_moderation_action", fake_action)
    monkeypatch.setattr("wanted.api.routes.operations.open_dispute", fake_dispute)
    monkeypatch.setattr("wanted.api.routes.operations.resolve_dispute", fake_resolution)
    monkeypatch.setattr("wanted.api.routes.operations.create_verification_check", fake_verification)
    monkeypatch.setattr("wanted.api.routes.operations.review_verification_check", fake_review)
    monkeypatch.setattr("wanted.api.routes.operations.record_admin_action", fake_admin)
    monkeypatch.setattr("wanted.api.routes.operations.create_economics_snapshot", fake_snapshot)

    client = TestClient(create_app())
    report_response = client.post(
        "/api/v1/operations/moderation/reports",
        json={
            "reporter_reference": "seeker-client",
            "target_type": "message",
            "target_reference": "message-id",
            "reason": "spam",
            "idempotency_key": "report-test-key",
        },
    )
    action_response = client.post(
        "/api/v1/operations/moderation/actions",
        json={
            "report_id": str(report_id),
            "moderator_reference": "mod-client",
            "action_type": "hide_message",
            "target_type": "message",
            "target_reference": "message-id",
            "decision": "hidden",
            "idempotency_key": "action-test-key",
        },
    )
    dispute_response = client.post(
        "/api/v1/operations/disputes",
        json={
            "claimant_reference": "seeker-client",
            "resource_type": "outcome",
            "resource_reference": "outcome-id",
            "reason": "outcome_disagreement",
            "idempotency_key": "dispute-test-key",
        },
    )
    resolution_response = client.post(
        f"/api/v1/operations/disputes/{dispute_id}/resolve",
        json={
            "moderator_reference": "mod-client",
            "outcome": "seeker_refunded",
            "resolution": "Refund queued.",
        },
    )
    verification_response = client.post(
        "/api/v1/operations/verification/checks",
        json={
            "subject_type": "provider",
            "subject_reference": "provider-client",
            "verification_type": "business_identity",
            "requested_by_reference": "provider-client",
            "idempotency_key": "verification-test-key",
        },
    )
    review_response = client.post(
        f"/api/v1/operations/verification/checks/{verification_id}/review",
        json={"reviewer_reference": "admin-client", "status": "verified"},
    )
    admin_response = client.post(
        "/api/v1/operations/admin/actions",
        json={
            "actor_reference": "admin-client",
            "action_type": "category_rule_update",
            "target_type": "category",
            "target_reference": "vehicles",
            "reason": "Update launch operating rules.",
            "idempotency_key": "admin-test-key",
        },
    )
    snapshot_response = client.post(
        "/api/v1/operations/economics/snapshots",
        json={
            "period_start": "2026-07-01T00:00:00Z",
            "period_end": "2026-07-14T00:00:00Z",
            "variable_costs": "25.00",
            "fixed_costs": "100.00",
            "expected_next_month_operating_costs": "100.00",
            "idempotency_key": "economics-test-key",
        },
    )

    assert report_response.status_code == 201
    assert report_response.json()["status"] == "new"
    assert action_response.status_code == 201
    assert action_response.json()["decision"] == "hidden"
    assert dispute_response.status_code == 201
    assert resolution_response.json()["outcome"] == "seeker_refunded"
    assert verification_response.status_code == 201
    assert review_response.json()["status"] == "verified"
    assert admin_response.json()["status"] == "recorded"
    assert snapshot_response.json()["operating_cost_coverage_ratio"] == "1.25"


def now() -> datetime:
    return datetime(2026, 7, 14, tzinfo=UTC)


def make_message(conversation_id: UUID) -> ConversationMessageRead:
    return ConversationMessageRead(
        id=uuid4(),
        conversation_id=conversation_id,
        sender_reference="provider-client",
        sender_role="provider",
        message_type="text",
        body="Yes, we can.",
        visibility="participants",
        moderation_status="not_reviewed",
        metadata={},
        created_at=now(),
        updated_at=now(),
    )


def make_conversation(conversation_id: UUID | None = None) -> ConversationRead:
    active_id = conversation_id or uuid4()
    return ConversationRead(
        id=active_id,
        subject="Question about a Want",
        resource_type="want",
        resource_reference="find-tacoma",
        created_by_reference="seeker-client",
        created_by_role="seeker",
        status="open",
        participant_references=["seeker-client", "provider-client"],
        trust_state="normal",
        idempotency_key="conversation-test-key",
        metadata={},
        last_message_at=now(),
        created_at=now(),
        updated_at=now(),
        recent_messages=[make_message(active_id)],
    )


def make_notification(
    notification_id: UUID | None = None, *, status: str = "unread"
) -> NotificationRead:
    return NotificationRead(
        id=notification_id or uuid4(),
        client_reference="finder-client",
        participant_role="finder",
        channel="in_app",
        event_type="hunt_update",
        title="Hunt updated",
        body="A Want changed.",
        resource_type="hunt",
        resource_reference="hunt-id",
        status=status,
        idempotency_key="notification-test-key",
        payload={},
        created_at=now(),
        updated_at=now(),
        read_at=now() if status == "read" else None,
    )


def make_preference() -> NotificationPreferenceRead:
    return NotificationPreferenceRead(
        id=uuid4(),
        client_reference="finder-client",
        channel="in_app",
        event_type="message_received",
        enabled=True,
        frequency="instant",
        metadata={},
        created_at=now(),
        updated_at=now(),
    )


def make_report(report_id: UUID | None = None) -> ModerationReportRead:
    return ModerationReportRead(
        id=report_id or uuid4(),
        reporter_reference="seeker-client",
        reporter_role="seeker",
        target_type="message",
        target_reference="message-id",
        reason="spam",
        details=None,
        status="new",
        priority="normal",
        queue="marketplace",
        idempotency_key="report-test-key",
        metadata={},
        created_at=now(),
        updated_at=now(),
    )


def make_action(report_id: UUID | None = None) -> ModerationActionRead:
    return ModerationActionRead(
        id=uuid4(),
        report_id=report_id,
        moderator_reference="mod-client",
        action_type="hide_message",
        target_type="message",
        target_reference="message-id",
        decision="hidden",
        notes=None,
        visibility="internal",
        idempotency_key="action-test-key",
        metadata={},
        created_at=now(),
    )


def make_dispute(
    dispute_id: UUID | None = None,
    *,
    status: str = "open",
    outcome: str | None = None,
) -> TrustDisputeRead:
    return TrustDisputeRead(
        id=dispute_id or uuid4(),
        claimant_reference="seeker-client",
        claimant_role="seeker",
        counterparty_reference="provider-client",
        counterparty_role="provider",
        resource_type="outcome",
        resource_reference="outcome-id",
        reason="outcome_disagreement",
        details=None,
        status=status,
        priority="normal",
        resolution="Refund queued." if status == "resolved" else None,
        outcome=outcome,
        idempotency_key="dispute-test-key",
        metadata={},
        opened_at=now(),
        resolved_at=now() if status == "resolved" else None,
        updated_at=now(),
    )


def make_verification(
    verification_id: UUID | None = None,
    *,
    status: str = "pending",
) -> VerificationCheckRead:
    return VerificationCheckRead(
        id=verification_id or uuid4(),
        subject_type="provider",
        subject_reference="provider-client",
        verification_type="business_identity",
        requested_by_reference="provider-client",
        status=status,
        reviewer_reference="admin-client" if status == "verified" else None,
        evidence={},
        risk_flags={},
        notes=None,
        idempotency_key="verification-test-key",
        created_at=now(),
        updated_at=now(),
        reviewed_at=now() if status == "verified" else None,
        expires_at=None,
    )


def make_admin_action() -> AdminActionRead:
    return AdminActionRead(
        id=uuid4(),
        actor_reference="admin-client",
        action_type="category_rule_update",
        target_type="category",
        target_reference="vehicles",
        reason="Update launch operating rules.",
        status="recorded",
        idempotency_key="admin-test-key",
        metadata={},
        created_at=now(),
    )


def make_snapshot() -> EconomicsSnapshotRead:
    return EconomicsSnapshotRead(
        id=uuid4(),
        period_start=datetime(2026, 7, 1, tzinfo=UTC),
        period_end=now(),
        currency="USD",
        revenue_intent=Decimal("150.00"),
        monthly_recurring_revenue=Decimal("25.00"),
        variable_costs=Decimal("25.00"),
        fixed_costs=Decimal("100.00"),
        gross_profit=Decimal("125.00"),
        gross_margin_percent=Decimal("83.33"),
        contribution_margin_percent=Decimal("16.67"),
        expected_next_month_operating_costs=Decimal("100.00"),
        operating_cost_coverage_ratio=Decimal("1.25"),
        operating_target_met=True,
        active_wants=2,
        fulfilled_wants=1,
        active_seekers=1,
        active_finders=1,
        active_providers=1,
        notes=None,
        idempotency_key="economics-test-key",
        metadata={},
        created_at=now(),
    )


def make_dashboard() -> OperationsDashboardRead:
    return OperationsDashboardRead(
        open_conversations=1,
        unread_notifications=1,
        open_moderation_reports=1,
        open_disputes=1,
        pending_verifications=1,
        admin_actions=1,
        recent_conversations=[make_conversation()],
        recent_notifications=[make_notification()],
        recent_moderation_reports=[make_report()],
        recent_moderation_actions=[make_action()],
        recent_disputes=[make_dispute()],
        recent_verifications=[make_verification()],
        recent_admin_actions=[make_admin_action()],
        recent_economics_snapshots=[make_snapshot()],
        economics={
            "revenue_intent_total": Decimal("150.00"),
            "monthly_recurring_revenue": Decimal("25.00"),
            "bounty_fee_intent_total": Decimal("15.00"),
            "variable_costs": Decimal("25.00"),
            "fixed_costs": Decimal("100.00"),
            "gross_profit": Decimal("125.00"),
            "gross_margin_percent": Decimal("83.33"),
            "expected_next_month_operating_costs": Decimal("100.00"),
            "operating_cost_coverage_ratio": Decimal("1.25"),
            "operating_target_met": True,
            "operating_target_ratio": Decimal("1.25"),
            "latest_snapshot": make_snapshot(),
        },
    )
