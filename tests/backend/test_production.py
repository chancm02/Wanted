from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.domains.admin.models import BetaInvite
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
    calculate_readiness_score,
    decide_beta_access,
)
from wanted.domains.analytics.schemas import AnalyticsEventRead, RecordAnalyticsEventRequest


def test_readiness_score_and_beta_access_decision_are_deterministic() -> None:
    active_invite = BetaInvite(
        email="beta@example.com",
        participant_role="seeker",
        invite_code="BETA100",
        status="active",
        invited_by_reference="admin-client",
        max_uses=2,
        use_count=0,
        idempotency_key="invite-test-key",
        expires_at=datetime.now(UTC) + timedelta(days=1),
    )
    used_invite = BetaInvite(
        email="used@example.com",
        participant_role="seeker",
        invite_code="USED100",
        status="active",
        invited_by_reference="admin-client",
        max_uses=1,
        use_count=1,
        idempotency_key="used-invite-test-key",
    )

    assert calculate_readiness_score(3, 4) == Decimal("75.00")
    assert calculate_readiness_score(0, 0) == Decimal("0.00")
    assert decide_beta_access(active_invite) == "allowed"
    assert decide_beta_access(used_invite) == "denied"
    assert decide_beta_access(None) == "denied"


def test_production_readiness_dashboard_endpoint(monkeypatch) -> None:
    async def fake_dashboard(_session) -> ProductionReadinessDashboardRead:
        return make_dashboard()

    monkeypatch.setattr(
        "wanted.api.routes.production.get_production_readiness_dashboard",
        fake_dashboard,
    )

    client = TestClient(create_app())
    response = client.get("/api/v1/production/readiness")

    assert response.status_code == 200
    assert response.json()["readiness_score"] == "100.00"
    assert response.json()["recent_beta_invites"][0]["invite_code"] == "BETA100"


def test_beta_analytics_and_observability_endpoints(monkeypatch) -> None:
    async def fake_invite(_session, request: CreateBetaInviteRequest) -> BetaInviteRead:
        assert request.email == "beta@example.com"
        return make_beta_invite()

    async def fake_access(
        _session,
        request: RecordBetaAccessEventRequest,
    ) -> BetaAccessEventRead:
        assert request.invite_code == "BETA100"
        return make_beta_access_event()

    async def fake_analytics(
        _session,
        request: RecordAnalyticsEventRequest,
    ) -> AnalyticsEventRead:
        assert request.event_name == "beta_page_view"
        return make_analytics_event()

    async def fake_signal(
        _session,
        request: RecordObservabilitySignalRequest,
    ) -> ObservabilitySignalRead:
        assert request.service == "api"
        return make_observability_signal()

    monkeypatch.setattr("wanted.api.routes.production.create_beta_invite", fake_invite)
    monkeypatch.setattr("wanted.api.routes.production.record_beta_access_event", fake_access)
    monkeypatch.setattr("wanted.api.routes.production.record_analytics_event", fake_analytics)
    monkeypatch.setattr("wanted.api.routes.production.record_observability_signal", fake_signal)

    client = TestClient(create_app())
    invite_response = client.post(
        "/api/v1/production/beta/invites",
        json={
            "email": "beta@example.com",
            "participant_role": "seeker",
            "invite_code": "BETA100",
            "invited_by_reference": "admin-client",
            "idempotency_key": "invite-test-key",
        },
    )
    access_response = client.post(
        "/api/v1/production/beta/access-events",
        json={
            "client_reference": "seeker-client",
            "email": "beta@example.com",
            "invite_code": "BETA100",
            "idempotency_key": "access-test-key",
        },
    )
    analytics_response = client.post(
        "/api/v1/production/analytics/events",
        json={
            "event_name": "beta_page_view",
            "actor_reference": "seeker-client",
            "idempotency_key": "analytics-test-key",
        },
    )
    signal_response = client.post(
        "/api/v1/production/observability/signals",
        json={
            "service": "api",
            "signal_type": "uptime_check",
            "summary": "API healthy",
            "fingerprint": "api-uptime",
            "idempotency_key": "signal-test-key",
        },
    )

    assert invite_response.status_code == 201
    assert invite_response.json()["status"] == "active"
    assert access_response.status_code == 201
    assert access_response.json()["decision"] == "allowed"
    assert analytics_response.status_code == 201
    assert analytics_response.json()["event_name"] == "beta_page_view"
    assert signal_response.status_code == 201
    assert signal_response.json()["severity"] == "info"


def test_backup_performance_and_readiness_endpoints(monkeypatch) -> None:
    async def fake_backup(
        _session,
        request: RecordBackupRestoreDrillRequest,
    ) -> BackupRestoreDrillRead:
        assert request.restore_status == "verified"
        return make_backup_drill()

    async def fake_performance(
        _session,
        request: RecordPerformanceBudgetRequest,
    ) -> PerformanceBudgetRead:
        assert request.measured_value == Decimal("1200")
        return make_performance_budget()

    async def fake_readiness(
        _session,
        request: RecordOperationalReadinessCheckRequest,
    ) -> OperationalReadinessCheckRead:
        assert request.check_area == "security"
        return make_readiness_check()

    monkeypatch.setattr("wanted.api.routes.production.record_backup_restore_drill", fake_backup)
    monkeypatch.setattr("wanted.api.routes.production.record_performance_budget", fake_performance)
    monkeypatch.setattr("wanted.api.routes.production.record_readiness_check", fake_readiness)

    client = TestClient(create_app())
    backup_response = client.post(
        "/api/v1/production/backup-restore-drills",
        json={
            "environment": "staging",
            "backup_reference": "backup-2026-07-14",
            "restore_status": "verified",
            "verified_by_reference": "admin-client",
            "idempotency_key": "backup-test-key",
        },
    )
    performance_response = client.post(
        "/api/v1/production/performance/budgets",
        json={
            "surface": "production",
            "route": "/app/production",
            "metric": "build_page_ms",
            "budget_value": "2500",
            "measured_value": "1200",
            "unit": "ms",
            "checked_by_reference": "admin-client",
            "idempotency_key": "performance-test-key",
        },
    )
    readiness_response = client.post(
        "/api/v1/production/readiness-checks",
        json={
            "check_area": "security",
            "check_name": "Secret scan clean",
            "status": "passing",
            "severity": "high",
            "owner_reference": "admin-client",
            "idempotency_key": "readiness-test-key",
        },
    )

    assert backup_response.status_code == 201
    assert backup_response.json()["restore_status"] == "verified"
    assert performance_response.status_code == 201
    assert performance_response.json()["status"] == "passing"
    assert readiness_response.status_code == 201
    assert readiness_response.json()["check_name"] == "Secret scan clean"


def now() -> datetime:
    return datetime(2026, 7, 14, tzinfo=UTC)


def make_analytics_event() -> AnalyticsEventRead:
    return AnalyticsEventRead(
        id=uuid4(),
        event_name="beta_page_view",
        actor_reference="seeker-client",
        actor_role="seeker",
        resource_type="page",
        resource_reference="/app/production",
        source="web",
        session_reference="session-client",
        idempotency_key="analytics-test-key",
        properties={},
        occurred_at=now(),
        created_at=now(),
    )


def make_beta_invite() -> BetaInviteRead:
    return BetaInviteRead(
        id=uuid4(),
        email="beta@example.com",
        participant_role="seeker",
        invite_code="BETA100",
        status="active",
        invited_by_reference="admin-client",
        max_uses=1,
        use_count=0,
        idempotency_key="invite-test-key",
        metadata={},
        expires_at=None,
        created_at=now(),
        updated_at=now(),
    )


def make_beta_access_event() -> BetaAccessEventRead:
    return BetaAccessEventRead(
        id=uuid4(),
        invite_id=uuid4(),
        client_reference="seeker-client",
        email="beta@example.com",
        event_type="beta_access_attempt",
        decision="allowed",
        reason="Valid beta invite.",
        idempotency_key="access-test-key",
        metadata={},
        occurred_at=now(),
    )


def make_backup_drill() -> BackupRestoreDrillRead:
    return BackupRestoreDrillRead(
        id=uuid4(),
        environment="staging",
        backup_reference="backup-2026-07-14",
        status="verified",
        restore_status="verified",
        rpo_minutes=60,
        rto_minutes=240,
        verified_by_reference="admin-client",
        notes=None,
        idempotency_key="backup-test-key",
        metadata={},
        started_at=None,
        completed_at=now(),
        created_at=now(),
    )


def make_observability_signal() -> ObservabilitySignalRead:
    return ObservabilitySignalRead(
        id=uuid4(),
        service="api",
        signal_type="uptime_check",
        severity="info",
        status="open",
        summary="API healthy",
        details=None,
        fingerprint="api-uptime",
        idempotency_key="signal-test-key",
        metadata={},
        occurred_at=now(),
        resolved_at=None,
    )


def make_performance_budget() -> PerformanceBudgetRead:
    return PerformanceBudgetRead(
        id=uuid4(),
        surface="production",
        route="/app/production",
        metric="build_page_ms",
        budget_value=Decimal("2500"),
        measured_value=Decimal("1200"),
        unit="ms",
        status="passing",
        checked_by_reference="admin-client",
        idempotency_key="performance-test-key",
        metadata={},
        checked_at=now(),
    )


def make_readiness_check() -> OperationalReadinessCheckRead:
    return OperationalReadinessCheckRead(
        id=uuid4(),
        check_area="security",
        check_name="Secret scan clean",
        status="passing",
        severity="high",
        owner_reference="admin-client",
        evidence={},
        notes=None,
        idempotency_key="readiness-test-key",
        metadata={},
        completed_at=now(),
        due_at=None,
        created_at=now(),
        updated_at=now(),
    )


def make_dashboard() -> ProductionReadinessDashboardRead:
    return ProductionReadinessDashboardRead(
        readiness_score=Decimal("100.00"),
        readiness_checks_total=1,
        readiness_checks_passing=1,
        beta_invites_active=1,
        beta_access_allowed=1,
        analytics_events=1,
        open_observability_signals=1,
        critical_observability_signals=0,
        performance_budgets_passing=1,
        backup_restore_drills_verified=1,
        recent_analytics_events=[make_analytics_event()],
        recent_beta_invites=[make_beta_invite()],
        recent_beta_access_events=[make_beta_access_event()],
        recent_backup_restore_drills=[make_backup_drill()],
        recent_observability_signals=[make_observability_signal()],
        recent_performance_budgets=[make_performance_budget()],
        recent_readiness_checks=[make_readiness_check()],
    )
