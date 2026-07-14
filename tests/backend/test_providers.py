from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.domains.hunts.schemas import HuntRead
from wanted.domains.providers.schemas import (
    CreateProviderRequest,
    CreateProviderSubscriptionRequest,
    LeadUnlockRead,
    LeadUnlockRequest,
    OfferRequirementEvaluationRead,
    OfferSubmissionRead,
    ProviderOpportunityRead,
    ProviderProfileRead,
    ProviderSubscriptionRead,
    SubmitOfferRequest,
)
from wanted.domains.providers.service import evaluate_offer_against_requirements
from wanted.domains.wants.models import WantRequirement
from wanted.domains.wants.schemas import WantRequirementRead, WantSummaryRead


def test_deterministic_offer_evaluation_scores_requirement_fit() -> None:
    requirements = [
        WantRequirement(
            id=uuid4(),
            want_id=uuid4(),
            requirement_definition_id=uuid4(),
            field_key="make",
            operator="equals",
            desired_value={"value": "Toyota"},
            importance="REQUIRED",
        ),
        WantRequirement(
            id=uuid4(),
            want_id=uuid4(),
            requirement_definition_id=uuid4(),
            field_key="budget_max",
            operator="lte",
            desired_value={"value": "25000.00"},
            importance="PREFERRED",
        ),
    ]
    request = SubmitOfferRequest(
        title="Dealer Land Cruiser offer",
        description="Dealer can source a clean truck with service records.",
        price=Decimal("24500.00"),
        structured_attributes={"make": "Toyota"},
    )

    result = evaluate_offer_against_requirements(requirements, request)

    assert result.fit_score == Decimal("100.00")
    assert [evaluation.result for evaluation in result.evaluations] == ["matched", "matched"]
    assert result.evaluations[1].matched_value == {"value": "24500.00"}


def test_provider_create_endpoint(monkeypatch) -> None:
    async def fake_create(_session, request: CreateProviderRequest) -> ProviderProfileRead:
        assert request.business_name == "Wanted Motors"
        return make_provider()

    monkeypatch.setattr("wanted.api.routes.providers.create_provider_profile", fake_create)

    client = TestClient(create_app())
    response = client.post(
        "/api/v1/providers",
        json={
            "client_reference": "provider-client",
            "business_name": "Wanted Motors",
            "description": "Provider able to source vehicles and specialty equipment.",
            "categories_supported": ["vehicles"],
            "service_areas": ["Chicago"],
        },
    )

    assert response.status_code == 201
    assert response.json()["slug"] == "wanted-motors"


def test_provider_opportunities_endpoint(monkeypatch) -> None:
    async def fake_opportunities(
        _session,
        *,
        limit: int,
        offset: int,
    ) -> list[ProviderOpportunityRead]:
        assert limit == 5
        assert offset == 0
        return [make_opportunity()]

    monkeypatch.setattr(
        "wanted.api.routes.providers.list_provider_opportunities",
        fake_opportunities,
    )

    client = TestClient(create_app())
    response = client.get("/api/v1/providers/opportunities?limit=5")

    assert response.status_code == 200
    assert response.json()[0]["offer_count"] == 1
    assert response.json()[0]["lead_unlock_price"] == "49.00"


def test_provider_subscription_offer_and_lead_unlock_endpoints(monkeypatch) -> None:
    async def fake_subscription(
        _session,
        identifier: str,
        request: CreateProviderSubscriptionRequest,
    ) -> ProviderSubscriptionRead:
        assert identifier == "wanted-motors"
        assert request.tier == "founding_provider"
        return make_subscription()

    async def fake_offer(
        _session,
        provider_identifier: str,
        want_identifier: str,
        request: SubmitOfferRequest,
    ) -> OfferSubmissionRead:
        assert provider_identifier == "wanted-motors"
        assert want_identifier == "find-land-cruiser"
        assert request.structured_attributes["make"] == "Toyota"
        return make_offer()

    async def fake_unlock(
        _session,
        provider_identifier: str,
        request: LeadUnlockRequest,
    ) -> LeadUnlockRead:
        assert provider_identifier == "wanted-motors"
        assert request.want_identifier == "find-land-cruiser"
        return make_lead_unlock()

    monkeypatch.setattr(
        "wanted.api.routes.providers.create_provider_subscription",
        fake_subscription,
    )
    monkeypatch.setattr("wanted.api.routes.providers.submit_offer", fake_offer)
    monkeypatch.setattr("wanted.api.routes.providers.request_lead_unlock", fake_unlock)

    client = TestClient(create_app())
    subscription_response = client.post(
        "/api/v1/providers/wanted-motors/subscriptions",
        json={"tier": "founding_provider", "accept_terms": True},
    )
    offer_response = client.post(
        "/api/v1/providers/wanted-motors/offers/find-land-cruiser",
        json={
            "title": "Dealer Land Cruiser offer",
            "description": "Dealer can source a clean truck with service records.",
            "price": "24500.00",
            "structured_attributes": {"make": "Toyota"},
        },
    )
    unlock_response = client.post(
        "/api/v1/providers/wanted-motors/lead-unlocks",
        json={
            "client_reference": "provider-client",
            "want_identifier": "find-land-cruiser",
            "idempotency_key": "provider-client-find-land-cruiser",
        },
    )

    assert subscription_response.status_code == 200
    assert subscription_response.json()["checkout_status"] == "intent_created"
    assert offer_response.status_code == 201
    assert offer_response.json()["fit_score"] == "100.00"
    assert unlock_response.status_code == 200
    assert unlock_response.json()["payment_status"] == "intent_created"


def make_provider() -> ProviderProfileRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return ProviderProfileRead(
        id=uuid4(),
        account_id=None,
        client_reference="provider-client",
        business_name="Wanted Motors",
        slug="wanted-motors",
        description="Provider able to source vehicles and specialty equipment.",
        website_url=None,
        contact_email=None,
        phone_label=None,
        status="active",
        verification_status="unverified",
        categories_supported=["vehicles"],
        service_areas=["Chicago"],
        response_sla_hours=None,
        subscription_tier="free",
        subscription_status="none",
        created_at=now,
        updated_at=now,
    )


def make_hunt() -> HuntRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return HuntRead(
        id=uuid4(),
        want_id=uuid4(),
        status="active",
        visibility="public",
        coverage_status="open",
        coverage_summary={},
        finder_slots=None,
        deadline=None,
        created_at=now,
        updated_at=now,
    )


def make_want_summary() -> WantSummaryRead:
    return WantSummaryRead(
        id=uuid4(),
        category_slug="vehicles",
        status="published",
        visibility="public",
        slug="find-land-cruiser",
        title="Find Land Cruiser",
        budget_max=Decimal("25000.00"),
        currency="USD",
        location_label="Chicago, IL",
        urgency="normal",
        created_at=datetime(2026, 7, 14, tzinfo=UTC),
    )


def make_requirement() -> WantRequirementRead:
    return WantRequirementRead(
        id=uuid4(),
        field_key="make",
        operator="equals",
        desired_value={"value": "Toyota"},
        importance="REQUIRED",
        weight=None,
        flexibility=None,
        verification_status="unverified",
        evidence={},
    )


def make_opportunity() -> ProviderOpportunityRead:
    return ProviderOpportunityRead(
        hunt=make_hunt(),
        want=make_want_summary(),
        requirements=[make_requirement()],
        match_count=2,
        offer_count=1,
        best_offer_fit_score=Decimal("92.50"),
        lead_unlock_price=Decimal("49.00"),
        currency="USD",
        subscription_required=False,
    )


def make_subscription() -> ProviderSubscriptionRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return ProviderSubscriptionRead(
        id=uuid4(),
        provider_id=uuid4(),
        tier="founding_provider",
        status="payment_pending",
        monthly_price=Decimal("49.00"),
        currency="USD",
        billing_interval="monthly",
        checkout_status="intent_created",
        external_reference=None,
        entitlements={"offer_submissions_per_month": 25},
        current_period_start=None,
        current_period_end=None,
        created_at=now,
        updated_at=now,
    )


def make_offer() -> OfferSubmissionRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return OfferSubmissionRead(
        id=uuid4(),
        provider_id=uuid4(),
        provider_slug="wanted-motors",
        provider_name="Wanted Motors",
        hunt_id=uuid4(),
        want_id=uuid4(),
        title="Dealer Land Cruiser offer",
        description="Dealer can source a clean truck with service records.",
        price=Decimal("24500.00"),
        currency="USD",
        terms=None,
        timeline=None,
        conditions={},
        structured_attributes={"make": "Toyota"},
        evidence={},
        location_label="Chicago, IL",
        delivery_method=None,
        shipping_available=True,
        delivery_regions=[],
        guarantee_summary=None,
        expires_at=None,
        verification_status="unverified",
        moderation_status="pending",
        promotion_status="organic",
        seeker_status="pending",
        winner_status="not_selected",
        fit_score=Decimal("100.00"),
        evaluation_status="evaluated",
        created_at=now,
        updated_at=now,
        evaluations=[
            OfferRequirementEvaluationRead(
                id=uuid4(),
                field_key="make",
                result="matched",
                explanation="Candidate satisfied the equals requirement.",
                desired_value={"value": "Toyota"},
                matched_value={"value": "Toyota"},
                created_at=now,
            )
        ],
    )


def make_lead_unlock() -> LeadUnlockRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return LeadUnlockRead(
        id=uuid4(),
        provider_id=uuid4(),
        want_id=uuid4(),
        offer_id=None,
        client_reference="provider-client",
        idempotency_key="provider-client-find-land-cruiser",
        status="payment_pending",
        access_level="qualified_lead",
        price=Decimal("49.00"),
        currency="USD",
        payment_status="intent_created",
        unlock_reason=None,
        lead_snapshot={"want_slug": "find-land-cruiser"},
        created_at=now,
        updated_at=now,
        fulfilled_at=None,
    )
