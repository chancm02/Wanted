from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.domains.expansion.schemas import (
    AIProfitabilityEvaluationRead,
    CategoryExpansionProposalRead,
    CreateCategoryExpansionProposalRequest,
    CreateDataPartnerRequest,
    CreateEnterpriseAccountRequest,
    DataImportBatchRead,
    DataPartnerRead,
    DemandIntelligenceSnapshotRead,
    EnterpriseAccountRead,
    ExpansionDashboardRead,
    RecordAIProfitabilityEvaluationRequest,
    RecordDataImportBatchRequest,
    RecordDemandIntelligenceSnapshotRequest,
)
from wanted.domains.expansion.service import (
    calculate_liquidity_score,
    calculate_unmet_demand_score,
    decide_ai_profitability,
)


def test_expansion_scores_and_ai_profitability_are_deterministic() -> None:
    assert calculate_liquidity_score(demand_count=100, matched_supply_count=40) == Decimal("40.00")
    assert calculate_unmet_demand_score(demand_count=100, matched_supply_count=40) == Decimal(
        "60.00"
    )

    decision, reason = decide_ai_profitability(
        expected_monthly_revenue=Decimal("1500.00"),
        expected_monthly_cost=Decimal("300.00"),
        payback_days=30,
        guardrail_policy={"no_runtime_enabled": True, "human_review_required": True},
    )
    assert decision == "approved"
    assert "runtime AI remains disabled" in reason

    blocked_decision, blocked_reason = decide_ai_profitability(
        expected_monthly_revenue=Decimal("1500.00"),
        expected_monthly_cost=Decimal("300.00"),
        payback_days=30,
        guardrail_policy={"no_runtime_enabled": False, "human_review_required": True},
    )
    assert blocked_decision == "blocked"
    assert blocked_reason == "Runtime AI is not enabled in Iteration 12+."


def test_expansion_dashboard_endpoint(monkeypatch) -> None:
    async def fake_dashboard(_session) -> ExpansionDashboardRead:
        return make_dashboard()

    monkeypatch.setattr("wanted.api.routes.expansion.get_expansion_dashboard", fake_dashboard)

    client = TestClient(create_app())
    response = client.get("/api/v1/expansion/dashboard")

    assert response.status_code == 200
    assert response.json()["enterprise_pipeline_mrr"] == "2499.00"
    assert response.json()["recent_ai_evaluations"][0]["decision"] == "approved"


def test_expansion_creation_endpoints(monkeypatch) -> None:
    partner_id = uuid4()

    async def fake_category(
        _session,
        request: CreateCategoryExpansionProposalRequest,
    ) -> CategoryExpansionProposalRead:
        assert request.category_slug == "home-services"
        return make_category_proposal()

    async def fake_partner(_session, request: CreateDataPartnerRequest) -> DataPartnerRead:
        assert request.partner_name == "Regional supplier network"
        return make_data_partner(partner_id)

    async def fake_import(
        _session,
        route_partner_id: UUID,
        request: RecordDataImportBatchRequest,
    ) -> DataImportBatchRead:
        assert route_partner_id == partner_id
        assert request.accepted_count == 110
        return make_data_import_batch(partner_id)

    async def fake_enterprise(
        _session,
        request: CreateEnterpriseAccountRequest,
    ) -> EnterpriseAccountRead:
        assert request.organization_name == "Acme Procurement"
        return make_enterprise_account()

    async def fake_demand(
        _session,
        request: RecordDemandIntelligenceSnapshotRequest,
    ) -> DemandIntelligenceSnapshotRead:
        assert request.demand_count == 85
        return make_demand_snapshot()

    async def fake_ai(
        _session,
        request: RecordAIProfitabilityEvaluationRequest,
    ) -> AIProfitabilityEvaluationRead:
        assert request.guardrail_policy["no_runtime_enabled"] is True
        return make_ai_evaluation()

    monkeypatch.setattr(
        "wanted.api.routes.expansion.create_category_expansion_proposal", fake_category
    )
    monkeypatch.setattr("wanted.api.routes.expansion.create_data_partner", fake_partner)
    monkeypatch.setattr("wanted.api.routes.expansion.record_data_import_batch", fake_import)
    monkeypatch.setattr("wanted.api.routes.expansion.create_enterprise_account", fake_enterprise)
    monkeypatch.setattr(
        "wanted.api.routes.expansion.record_demand_intelligence_snapshot", fake_demand
    )
    monkeypatch.setattr("wanted.api.routes.expansion.record_ai_profitability_evaluation", fake_ai)

    client = TestClient(create_app())
    category_response = client.post(
        "/api/v1/expansion/categories/proposals",
        json={
            "category_slug": "home-services",
            "category_name": "Home Services",
            "proposed_by_reference": "operator-client",
            "market_signal_score": "82.00",
            "expected_monthly_revenue": "1200.00",
            "expected_monthly_cost": "300.00",
            "idempotency_key": "category-test-key",
        },
    )
    partner_response = client.post(
        "/api/v1/expansion/data-partners",
        json={
            "partner_name": "Regional supplier network",
            "partner_type": "supply",
            "status": "active",
            "contact_reference": "operator-client",
            "idempotency_key": "partner-test-key",
        },
    )
    import_response = client.post(
        f"/api/v1/expansion/data-partners/{partner_id}/imports",
        json={
            "source_reference": "partner-catalog-july",
            "record_count": 120,
            "accepted_count": 110,
            "idempotency_key": "import-test-key",
        },
    )
    enterprise_response = client.post(
        "/api/v1/expansion/enterprise/accounts",
        json={
            "organization_name": "Acme Procurement",
            "contact_reference": "operator-client",
            "seats": 25,
            "monthly_price": "2499.00",
            "idempotency_key": "enterprise-test-key",
        },
    )
    demand_response = client.post(
        "/api/v1/expansion/demand-intelligence/snapshots",
        json={
            "segment": "Chicago seekers",
            "category_slug": "home-services",
            "demand_count": 85,
            "matched_supply_count": 31,
            "estimated_monthly_revenue": "4200.00",
            "idempotency_key": "demand-test-key",
        },
    )
    ai_response = client.post(
        "/api/v1/expansion/ai/evaluations",
        json={
            "use_case": "Demand triage assistant",
            "expected_monthly_revenue": "1800.00",
            "expected_monthly_cost": "450.00",
            "payback_days": 45,
            "guardrail_policy": {
                "no_runtime_enabled": True,
                "human_review_required": True,
            },
            "idempotency_key": "ai-test-key",
        },
    )

    assert category_response.status_code == 201
    assert category_response.json()["category_slug"] == "home-services"
    assert partner_response.status_code == 201
    assert partner_response.json()["status"] == "active"
    assert import_response.status_code == 201
    assert import_response.json()["accepted_count"] == 110
    assert enterprise_response.status_code == 201
    assert enterprise_response.json()["monthly_price"] == "2499.00"
    assert demand_response.status_code == 201
    assert demand_response.json()["unmet_demand_score"] == "63.53"
    assert ai_response.status_code == 201
    assert ai_response.json()["decision"] == "approved"


def now() -> datetime:
    return datetime(2026, 7, 14, tzinfo=UTC)


def make_category_proposal() -> CategoryExpansionProposalRead:
    return CategoryExpansionProposalRead(
        id=uuid4(),
        category_slug="home-services",
        category_name="Home Services",
        parent_category_slug=None,
        proposed_by_reference="operator-client",
        status="proposed",
        priority="high",
        market_signal_score=Decimal("82.00"),
        expected_monthly_revenue=Decimal("1200.00"),
        expected_monthly_cost=Decimal("300.00"),
        evidence={},
        idempotency_key="category-test-key",
        created_at=now(),
        updated_at=now(),
    )


def make_data_partner(partner_id: UUID | None = None) -> DataPartnerRead:
    return DataPartnerRead(
        id=partner_id or uuid4(),
        partner_name="Regional supplier network",
        partner_type="supply",
        status="active",
        contact_reference="operator-client",
        allowed_use_cases={"supply_coverage": True},
        data_scope={"records": "catalog"},
        privacy_review_status="approved",
        commercial_terms_status="term_sheet",
        idempotency_key="partner-test-key",
        metadata={},
        created_at=now(),
        updated_at=now(),
    )


def make_data_import_batch(partner_id: UUID | None = None) -> DataImportBatchRead:
    return DataImportBatchRead(
        id=uuid4(),
        partner_id=partner_id or uuid4(),
        source_reference="partner-catalog-july",
        status="processed",
        record_count=120,
        accepted_count=110,
        rejected_count=10,
        idempotency_key="import-test-key",
        metadata={},
        received_at=now(),
    )


def make_enterprise_account() -> EnterpriseAccountRead:
    return EnterpriseAccountRead(
        id=uuid4(),
        organization_name="Acme Procurement",
        contact_reference="operator-client",
        tier="enterprise",
        status="pipeline",
        seats=25,
        monthly_price=Decimal("2499.00"),
        currency="USD",
        entitlements={"private_hunts": True},
        idempotency_key="enterprise-test-key",
        metadata={},
        created_at=now(),
        updated_at=now(),
    )


def make_demand_snapshot() -> DemandIntelligenceSnapshotRead:
    return DemandIntelligenceSnapshotRead(
        id=uuid4(),
        segment="Chicago seekers",
        category_slug="home-services",
        demand_count=85,
        matched_supply_count=31,
        liquidity_score=Decimal("36.47"),
        unmet_demand_score=Decimal("63.53"),
        estimated_monthly_revenue=Decimal("4200.00"),
        recommendation="Prioritize supplier coverage, partner sourcing, and category expansion.",
        idempotency_key="demand-test-key",
        metadata={},
        captured_at=now(),
    )


def make_ai_evaluation() -> AIProfitabilityEvaluationRead:
    return AIProfitabilityEvaluationRead(
        id=uuid4(),
        use_case="Demand triage assistant",
        status="evaluated",
        expected_monthly_revenue=Decimal("1800.00"),
        expected_monthly_cost=Decimal("450.00"),
        gross_margin_delta=Decimal("1350.00"),
        payback_days=45,
        guardrail_policy={
            "no_runtime_enabled": True,
            "human_review_required": True,
            "cost_cap_required": True,
        },
        decision="approved",
        reason="Approved for controlled planning; runtime AI remains disabled.",
        idempotency_key="ai-test-key",
        metadata={"runtime_enabled": False},
        evaluated_at=now(),
    )


def make_dashboard() -> ExpansionDashboardRead:
    return ExpansionDashboardRead(
        category_proposals=1,
        active_data_partners=1,
        data_import_batches=1,
        enterprise_pipeline_mrr=Decimal("2499.00"),
        demand_snapshots=1,
        ai_evaluations=1,
        ai_evaluations_approved=1,
        profit_justified_ai_evaluations=1,
        recent_category_proposals=[make_category_proposal()],
        recent_data_partners=[make_data_partner()],
        recent_data_import_batches=[make_data_import_batch()],
        recent_enterprise_accounts=[make_enterprise_account()],
        recent_demand_snapshots=[make_demand_snapshot()],
        recent_ai_evaluations=[make_ai_evaluation()],
    )
