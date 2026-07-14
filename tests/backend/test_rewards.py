from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.domains.bounties.schemas import (
    AwardBountyRequest,
    BountyAwardRead,
    BountyAwardResultRead,
    BountyRead,
    BountySummaryRead,
    CreateBountyRequest,
    LeaderboardEntryRead,
    LedgerOverviewRead,
    OutcomeAttributionRead,
    OutcomeRecordRead,
    OutcomeSummaryRead,
    PayoutIntentRead,
    RecordOutcomeRequest,
    RewardsDashboardRead,
)
from wanted.domains.bounties.service import calculate_bounty_split, calculate_outcome_score_delta
from wanted.domains.wants.schemas import WantSummaryRead


def test_bounty_split_and_outcome_score_are_deterministic() -> None:
    platform_fee, finder_reward = calculate_bounty_split(Decimal("150.00"))

    assert platform_fee == Decimal("15.00")
    assert finder_reward == Decimal("135.00")
    assert calculate_outcome_score_delta(5) == Decimal("8.00")
    assert calculate_outcome_score_delta(3) == Decimal("0.00")
    assert calculate_outcome_score_delta(1) == Decimal("-8.00")


def test_rewards_dashboard_endpoint(monkeypatch) -> None:
    async def fake_dashboard(_session) -> RewardsDashboardRead:
        return make_dashboard()

    monkeypatch.setattr("wanted.api.routes.rewards.get_rewards_dashboard", fake_dashboard)

    client = TestClient(create_app())
    response = client.get("/api/v1/rewards/dashboard")

    assert response.status_code == 200
    assert response.json()["ledger"]["entry_count"] == 4
    assert response.json()["finder_leaderboard"][0]["rank"] == 1


def test_create_bounty_endpoint(monkeypatch) -> None:
    async def fake_create(
        _session,
        identifier: str,
        request: CreateBountyRequest,
    ) -> BountyRead:
        assert identifier == "find-tacoma"
        assert request.amount == Decimal("150.00")
        assert request.client_reference == "seeker-client"
        return make_bounty()

    monkeypatch.setattr("wanted.api.routes.rewards.create_bounty", fake_create)

    client = TestClient(create_app())
    response = client.post(
        "/api/v1/rewards/wants/find-tacoma/bounties",
        json={
            "client_reference": "seeker-client",
            "amount": "150.00",
            "currency": "USD",
            "terms_summary": "Award for a verified match.",
            "idempotency_key": "bounty-test-key",
        },
    )

    assert response.status_code == 201
    assert response.json()["finder_reward_amount"] == "135.00"


def test_award_bounty_endpoint(monkeypatch) -> None:
    bounty_id = uuid4()

    async def fake_award(
        _session,
        route_bounty_id: UUID,
        request: AwardBountyRequest,
    ) -> BountyAwardResultRead:
        assert route_bounty_id == bounty_id
        assert request.finder_client_reference == "finder-client"
        return make_award_result(route_bounty_id)

    monkeypatch.setattr("wanted.api.routes.rewards.award_bounty", fake_award)

    client = TestClient(create_app())
    response = client.post(
        f"/api/v1/rewards/bounties/{bounty_id}/awards",
        json={
            "finder_client_reference": "finder-client",
            "decision_reason": "Best verified match.",
            "idempotency_key": "award-test-key",
        },
    )

    assert response.status_code == 200
    assert response.json()["payout_intent"]["status"] == "queued"


def test_record_outcome_endpoint(monkeypatch) -> None:
    async def fake_outcome(
        _session,
        identifier: str,
        request: RecordOutcomeRequest,
    ) -> OutcomeRecordRead:
        assert identifier == "find-tacoma"
        assert request.satisfaction_score == 5
        assert request.attributions[0].participant_reference == "finder-client"
        return make_outcome()

    monkeypatch.setattr("wanted.api.routes.rewards.record_outcome", fake_outcome)

    client = TestClient(create_app())
    response = client.post(
        "/api/v1/rewards/wants/find-tacoma/outcomes",
        json={
            "recorded_by_client_reference": "seeker-client",
            "selected_result_type": "manual",
            "status": "fulfilled",
            "satisfaction_score": 5,
            "review_summary": "Great result.",
            "idempotency_key": "outcome-test-key",
            "attributions": [
                {
                    "participant_role": "finder",
                    "participant_reference": "finder-client",
                    "attribution_type": "supporting",
                    "weight": "1.00",
                }
            ],
        },
    )

    assert response.status_code == 201
    assert response.json()["attributions"][0]["participant_reference"] == "finder-client"


def make_bounty() -> BountyRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return BountyRead(
        id=uuid4(),
        want_id=uuid4(),
        sponsor_account_id=None,
        client_reference="seeker-client",
        idempotency_key="bounty-test-key",
        status="funding_pending",
        bounty_type="best_match",
        amount=Decimal("150.00"),
        currency="USD",
        platform_fee_amount=Decimal("15.00"),
        finder_reward_amount=Decimal("135.00"),
        terms_summary="Award for a verified match.",
        acceptance_criteria={},
        funding_status="intent_created",
        ledger_transaction_id=uuid4(),
        expires_at=None,
        created_at=now,
        updated_at=now,
    )


def make_award_result(bounty_id: UUID | None = None) -> BountyAwardResultRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    bounty = make_bounty()
    if bounty_id is not None:
        bounty = bounty.model_copy(update={"id": bounty_id})
    award = BountyAwardRead(
        id=uuid4(),
        bounty_id=bounty.id,
        match_id=None,
        finder_client_reference="finder-client",
        idempotency_key="award-test-key",
        status="awarded",
        award_amount=Decimal("135.00"),
        currency="USD",
        decision_reason="Best verified match.",
        ledger_transaction_id=uuid4(),
        awarded_at=now,
        created_at=now,
        updated_at=now,
    )
    payout = PayoutIntentRead(
        id=uuid4(),
        bounty_award_id=award.id,
        recipient_role="finder",
        recipient_reference="finder-client",
        amount=Decimal("135.00"),
        currency="USD",
        status="queued",
        payout_provider="manual",
        external_reference=None,
        idempotency_key="award-test-key:finder-payout",
        metadata={},
        created_at=now,
        updated_at=now,
    )
    return BountyAwardResultRead(bounty=bounty, award=award, payout_intent=payout)


def make_outcome() -> OutcomeRecordRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    outcome_id = uuid4()
    return OutcomeRecordRead(
        id=outcome_id,
        want_id=uuid4(),
        winning_match_id=None,
        winning_offer_id=None,
        idempotency_key="outcome-test-key",
        status="fulfilled",
        final_price=Decimal("149.00"),
        currency="USD",
        selected_result_type="manual",
        selected_result_id=None,
        satisfaction_score=5,
        review_summary="Great result.",
        fulfillment_notes=None,
        recorded_by_client_reference="seeker-client",
        recorded_at=now,
        created_at=now,
        updated_at=now,
        attributions=[
            OutcomeAttributionRead(
                id=uuid4(),
                outcome_id=outcome_id,
                participant_role="finder",
                participant_reference="finder-client",
                attribution_type="supporting",
                weight=Decimal("1.00"),
                created_at=now,
            )
        ],
    )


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
        created_at=datetime(2026, 7, 14, tzinfo=UTC),
    )


def make_dashboard() -> RewardsDashboardRead:
    return RewardsDashboardRead(
        recent_bounties=[BountySummaryRead(bounty=make_bounty(), want=make_want_summary())],
        recent_outcomes=[OutcomeSummaryRead(outcome=make_outcome(), want=make_want_summary())],
        finder_leaderboard=[
            LeaderboardEntryRead(
                subject_role="finder",
                subject_reference="finder-client",
                category_id=uuid4(),
                reputation_score=Decimal("18.00"),
                event_count=2,
                positive_events=2,
                negative_events=0,
                last_event_at=datetime(2026, 7, 14, tzinfo=UTC),
                rank=1,
            )
        ],
        ledger=LedgerOverviewRead(
            account_count=3,
            entry_count=4,
            escrow_balance=Decimal("0.00"),
            payable_balance=Decimal("135.00"),
            revenue_balance=Decimal("15.00"),
            currency="USD",
        ),
    )
