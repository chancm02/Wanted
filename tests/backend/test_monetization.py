from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.domains.monetization.schemas import (
    AttributeReferralRequest,
    CreateFeaturedWantRequest,
    CreateFinderProSubscriptionRequest,
    CreatePriorityHuntRequest,
    CreatePromotedOfferRequest,
    CreateReferralCodeRequest,
    CreateSponsoredHuntRequest,
    FeaturedWantPlacementRead,
    FeaturedWantSummaryRead,
    FinderProSubscriptionRead,
    MonetizationDashboardRead,
    PriorityHuntPlacementRead,
    PromotedOfferPlacementRead,
    ReferralAttributionRead,
    ReferralCodeRead,
    SponsoredHuntPlacementRead,
)
from wanted.domains.monetization.service import build_integrity_policy, list_pricing_packages
from wanted.domains.wants.schemas import WantSummaryRead


def test_monetization_pricing_preserves_integrity_policy() -> None:
    pricing = list_pricing_packages()
    policy = build_integrity_policy("promoted_offer")

    assert any(item.package == "launch_featured" for item in pricing)
    assert policy["paid_surface_is_disclosed"] is True
    assert policy["does_not_modify_fit_score"] is True
    assert policy["does_not_modify_reputation_score"] is True


def test_monetization_dashboard_endpoint(monkeypatch) -> None:
    async def fake_dashboard(_session) -> MonetizationDashboardRead:
        return make_dashboard()

    monkeypatch.setattr("wanted.api.routes.monetization.get_monetization_dashboard", fake_dashboard)

    client = TestClient(create_app())
    response = client.get("/api/v1/monetization/dashboard")

    assert response.status_code == 200
    assert response.json()["revenue_intent_total"] == "296.00"
    assert (
        response.json()["recent_featured_wants"][0]["placement"]["disclosure_label"] == "Featured"
    )


def test_featured_and_priority_hunt_endpoints(monkeypatch) -> None:
    async def fake_featured(
        _session,
        identifier: str,
        request: CreateFeaturedWantRequest,
    ) -> FeaturedWantPlacementRead:
        assert identifier == "find-tacoma"
        assert request.package == "launch_featured"
        return make_featured()

    async def fake_priority(
        _session,
        identifier: str,
        request: CreatePriorityHuntRequest,
    ) -> PriorityHuntPlacementRead:
        assert identifier == "find-tacoma"
        assert request.package == "priority_3_day"
        return make_priority()

    monkeypatch.setattr(
        "wanted.api.routes.monetization.create_featured_want_placement",
        fake_featured,
    )
    monkeypatch.setattr(
        "wanted.api.routes.monetization.create_priority_hunt_placement",
        fake_priority,
    )

    client = TestClient(create_app())
    featured_response = client.post(
        "/api/v1/monetization/wants/find-tacoma/featured",
        json={
            "client_reference": "seeker-client",
            "package": "launch_featured",
            "idempotency_key": "featured-test-key",
        },
    )
    priority_response = client.post(
        "/api/v1/monetization/wants/find-tacoma/priority-hunt",
        json={
            "client_reference": "seeker-client",
            "package": "priority_3_day",
            "idempotency_key": "priority-test-key",
        },
    )

    assert featured_response.status_code == 201
    assert featured_response.json()["checkout_status"] == "intent_created"
    assert priority_response.status_code == 201
    assert priority_response.json()["disclosure_label"] == "Priority"


def test_promoted_offer_finder_pro_referral_and_sponsor_endpoints(monkeypatch) -> None:
    offer_id = uuid4()

    async def fake_promoted(
        _session,
        provider_identifier: str,
        route_offer_id: UUID,
        request: CreatePromotedOfferRequest,
    ) -> PromotedOfferPlacementRead:
        assert provider_identifier == "wanted-motors"
        assert route_offer_id == offer_id
        assert request.package == "offer_category_boost"
        return make_promoted(offer_id)

    async def fake_finder_pro(
        _session,
        request: CreateFinderProSubscriptionRequest,
    ) -> FinderProSubscriptionRead:
        assert request.tier == "finder_pro"
        return make_finder_pro()

    async def fake_code(_session, request: CreateReferralCodeRequest) -> ReferralCodeRead:
        assert request.owner_client_reference == "finder-client"
        return make_referral_code()

    async def fake_attribution(
        _session,
        request: AttributeReferralRequest,
    ) -> ReferralAttributionRead:
        assert request.code == "FINDER100"
        return make_referral_attribution()

    async def fake_sponsor(
        _session,
        identifier: str,
        request: CreateSponsoredHuntRequest,
    ) -> SponsoredHuntPlacementRead:
        assert identifier == "find-tacoma"
        assert request.sponsor_name == "Wanted Motors"
        return make_sponsor()

    monkeypatch.setattr(
        "wanted.api.routes.monetization.create_promoted_offer_placement",
        fake_promoted,
    )
    monkeypatch.setattr(
        "wanted.api.routes.monetization.create_finder_pro_subscription",
        fake_finder_pro,
    )
    monkeypatch.setattr("wanted.api.routes.monetization.create_referral_code", fake_code)
    monkeypatch.setattr("wanted.api.routes.monetization.attribute_referral", fake_attribution)
    monkeypatch.setattr(
        "wanted.api.routes.monetization.create_sponsored_hunt_placement",
        fake_sponsor,
    )

    client = TestClient(create_app())
    promoted_response = client.post(
        f"/api/v1/monetization/providers/wanted-motors/offers/{offer_id}/promotion",
        json={
            "client_reference": "provider-client",
            "package": "offer_category_boost",
            "idempotency_key": "promoted-test-key",
        },
    )
    finder_response = client.post(
        "/api/v1/monetization/finders/pro",
        json={
            "client_reference": "finder-client",
            "tier": "finder_pro",
            "idempotency_key": "finder-pro-test-key",
        },
    )
    code_response = client.post(
        "/api/v1/monetization/referrals/codes",
        json={
            "owner_client_reference": "finder-client",
            "code": "FINDER100",
            "reward_amount": "10.00",
            "idempotency_key": "referral-code-test-key",
        },
    )
    attribution_response = client.post(
        "/api/v1/monetization/referrals/attributions",
        json={
            "code": "FINDER100",
            "referred_client_reference": "seeker-client",
            "idempotency_key": "referral-attribution-test-key",
        },
    )
    sponsor_response = client.post(
        "/api/v1/monetization/wants/find-tacoma/sponsored-hunt",
        json={
            "sponsor_reference": "provider-client",
            "sponsor_name": "Wanted Motors",
            "package": "sponsored_7_day",
            "idempotency_key": "sponsored-test-key",
        },
    )

    assert promoted_response.status_code == 201
    assert promoted_response.json()["integrity_policy"]["does_not_modify_fit_score"] is True
    assert finder_response.status_code == 201
    assert finder_response.json()["monthly_price"] == "19.00"
    assert code_response.status_code == 201
    assert code_response.json()["code"] == "FINDER100"
    assert attribution_response.status_code == 201
    assert attribution_response.json()["reward_status"] == "pending"
    assert sponsor_response.status_code == 201
    assert sponsor_response.json()["disclosure_label"] == "Sponsored Hunt"


def now() -> datetime:
    return datetime(2026, 7, 14, tzinfo=UTC)


def make_want_summary() -> WantSummaryRead:
    return WantSummaryRead(
        id=uuid4(),
        category_slug="vehicles",
        status="published",
        visibility="public",
        slug="find-tacoma",
        title="Find Tacoma",
        budget_max=Decimal("32000.00"),
        currency="USD",
        location_label="Chicago, IL",
        urgency="normal",
        created_at=now(),
    )


def make_featured() -> FeaturedWantPlacementRead:
    return FeaturedWantPlacementRead(
        id=uuid4(),
        want_id=uuid4(),
        client_reference="seeker-client",
        package="launch_featured",
        status="payment_pending",
        price=Decimal("29.00"),
        currency="USD",
        checkout_status="intent_created",
        idempotency_key="featured-test-key",
        disclosure_label="Featured",
        integrity_policy=build_integrity_policy("featured_want"),
        metadata={},
        starts_at=None,
        ends_at=None,
        created_at=now(),
        updated_at=now(),
    )


def make_priority() -> PriorityHuntPlacementRead:
    return PriorityHuntPlacementRead(
        id=uuid4(),
        hunt_id=uuid4(),
        want_id=uuid4(),
        client_reference="seeker-client",
        package="priority_3_day",
        priority_level="priority",
        status="payment_pending",
        price=Decimal("39.00"),
        currency="USD",
        checkout_status="intent_created",
        idempotency_key="priority-test-key",
        disclosure_label="Priority",
        integrity_policy=build_integrity_policy("priority_hunt"),
        metadata={},
        starts_at=None,
        ends_at=None,
        created_at=now(),
        updated_at=now(),
    )


def make_promoted(offer_id: UUID | None = None) -> PromotedOfferPlacementRead:
    return PromotedOfferPlacementRead(
        id=uuid4(),
        offer_id=offer_id or uuid4(),
        provider_id=uuid4(),
        want_id=uuid4(),
        client_reference="provider-client",
        package="offer_category_boost",
        status="payment_pending",
        price=Decimal("49.00"),
        currency="USD",
        checkout_status="intent_created",
        idempotency_key="promoted-test-key",
        disclosure_label="Promoted",
        integrity_policy=build_integrity_policy("promoted_offer"),
        metadata={"fit_score_snapshot": "100.00"},
        starts_at=None,
        ends_at=None,
        created_at=now(),
        updated_at=now(),
    )


def make_finder_pro() -> FinderProSubscriptionRead:
    return FinderProSubscriptionRead(
        id=uuid4(),
        client_reference="finder-client",
        tier="finder_pro",
        status="payment_pending",
        monthly_price=Decimal("19.00"),
        currency="USD",
        billing_interval="monthly",
        checkout_status="intent_created",
        entitlements={"profile_badge": "finder_pro"},
        idempotency_key="finder-pro-test-key",
        current_period_start=None,
        current_period_end=None,
        created_at=now(),
        updated_at=now(),
    )


def make_referral_code() -> ReferralCodeRead:
    return ReferralCodeRead(
        id=uuid4(),
        owner_client_reference="finder-client",
        owner_role="finder",
        code="FINDER100",
        status="active",
        reward_type="account_credit",
        reward_amount=Decimal("10.00"),
        currency="USD",
        usage_count=1,
        idempotency_key="referral-code-test-key",
        metadata={},
        created_at=now(),
        updated_at=now(),
    )


def make_referral_attribution() -> ReferralAttributionRead:
    return ReferralAttributionRead(
        id=uuid4(),
        referral_code_id=uuid4(),
        referred_client_reference="seeker-client",
        referred_role="seeker",
        status="attributed",
        reward_status="pending",
        idempotency_key="referral-attribution-test-key",
        metadata={},
        created_at=now(),
        updated_at=now(),
    )


def make_sponsor() -> SponsoredHuntPlacementRead:
    return SponsoredHuntPlacementRead(
        id=uuid4(),
        hunt_id=uuid4(),
        want_id=uuid4(),
        sponsor_reference="provider-client",
        sponsor_name="Wanted Motors",
        package="sponsored_7_day",
        status="payment_pending",
        price=Decimal("199.00"),
        currency="USD",
        checkout_status="intent_created",
        idempotency_key="sponsored-test-key",
        disclosure_label="Sponsored Hunt",
        integrity_policy=build_integrity_policy("sponsored_hunt"),
        metadata={},
        starts_at=None,
        ends_at=None,
        created_at=now(),
        updated_at=now(),
    )


def make_dashboard() -> MonetizationDashboardRead:
    return MonetizationDashboardRead(
        revenue_intent_total=Decimal("296.00"),
        currency="USD",
        active_featured_wants=1,
        active_priority_hunts=1,
        active_promoted_offers=1,
        active_sponsored_hunts=1,
        finder_pro_subscriptions=1,
        active_referral_codes=1,
        referral_attributions=1,
        recent_featured_wants=[
            FeaturedWantSummaryRead(placement=make_featured(), want=make_want_summary())
        ],
        recent_priority_hunts=[make_priority()],
        recent_promoted_offers=[make_promoted()],
        recent_sponsored_hunts=[make_sponsor()],
        recent_referral_codes=[make_referral_code()],
    )
