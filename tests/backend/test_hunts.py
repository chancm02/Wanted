from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.domains.hunts.schemas import (
    HuntPageRead,
    HuntParticipantRead,
    HuntRead,
    HuntSummaryRead,
    JoinHuntRequest,
    MatchRequirementEvaluationRead,
    MatchSubmissionRead,
    SubmitMatchRequest,
)
from wanted.domains.hunts.service import evaluate_match_against_requirements
from wanted.domains.wants.models import WantRequirement
from wanted.domains.wants.schemas import WantRead, WantRequirementRead, WantSummaryRead


def test_deterministic_match_evaluation_scores_requirement_fit() -> None:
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
    request = SubmitMatchRequest(
        client_reference="test-client",
        candidate_title="1997 Toyota Land Cruiser",
        description="Clean truck with service records.",
        price=Decimal("24000.00"),
        structured_attributes={"make": "Toyota"},
    )

    result = evaluate_match_against_requirements(requirements, request)

    assert result.fit_score == Decimal("100.00")
    assert [evaluation.result for evaluation in result.evaluations] == ["matched", "matched"]


def test_hunts_list_endpoint(monkeypatch) -> None:
    async def fake_list(_session, *, limit: int, offset: int) -> list[HuntSummaryRead]:
        assert limit == 5
        assert offset == 0
        return [
            HuntSummaryRead(
                hunt=make_hunt_read(),
                want=make_want_summary(),
                participant_count=1,
                match_count=2,
                best_fit_score=Decimal("87.50"),
            )
        ]

    monkeypatch.setattr("wanted.api.routes.hunts.list_active_hunts", fake_list)

    client = TestClient(create_app())
    response = client.get("/api/v1/hunts?limit=5")

    assert response.status_code == 200
    assert response.json()[0]["match_count"] == 2
    assert response.json()[0]["best_fit_score"] == "87.50"


def test_hunt_page_and_join_endpoints(monkeypatch) -> None:
    async def fake_page(_session, identifier: str, *, client_reference: str | None) -> HuntPageRead:
        assert identifier == "find-land-cruiser"
        assert client_reference == "test-client"
        return make_hunt_page()

    async def fake_join(
        _session,
        identifier: str,
        request: JoinHuntRequest,
    ) -> HuntPageRead:
        assert identifier == "find-land-cruiser"
        assert request.client_reference == "test-client"
        return make_hunt_page()

    monkeypatch.setattr("wanted.api.routes.hunts.get_hunt_page", fake_page)
    monkeypatch.setattr("wanted.api.routes.hunts.join_hunt", fake_join)

    client = TestClient(create_app())
    page_response = client.get("/api/v1/hunts/find-land-cruiser?client_reference=test-client")
    join_response = client.post(
        "/api/v1/hunts/find-land-cruiser/join",
        json={"client_reference": "test-client"},
    )

    assert page_response.status_code == 200
    assert page_response.json()["participant_count"] == 1
    assert join_response.status_code == 200
    assert join_response.json()["participant"]["client_reference"] == "test-client"


def test_submit_match_endpoint(monkeypatch) -> None:
    async def fake_submit(
        _session,
        identifier: str,
        request: SubmitMatchRequest,
    ) -> MatchSubmissionRead:
        assert identifier == "find-land-cruiser"
        assert request.client_reference == "test-client"
        assert request.structured_attributes["make"] == "Toyota"
        return make_match_read()

    monkeypatch.setattr("wanted.api.routes.hunts.submit_match", fake_submit)

    client = TestClient(create_app())
    response = client.post(
        "/api/v1/hunts/find-land-cruiser/matches",
        json={
            "client_reference": "test-client",
            "candidate_title": "1997 Toyota Land Cruiser",
            "description": "Clean truck with service records.",
            "price": "24000.00",
            "structured_attributes": {"make": "Toyota"},
        },
    )

    assert response.status_code == 201
    assert response.json()["fit_score"] == "100.00"
    assert response.json()["evaluations"][0]["result"] == "matched"


def make_hunt_read() -> HuntRead:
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


def make_want_read() -> WantRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return WantRead(
        id=uuid4(),
        creator_account_id=None,
        category_id=uuid4(),
        category_slug="vehicles",
        requirement_schema_id=uuid4(),
        want_type="sourcing_request",
        status="published",
        visibility="public",
        slug="find-land-cruiser",
        title="Find Land Cruiser",
        description="Looking for a clean late 90s Land Cruiser.",
        original_request="Find me a clean late 90s Land Cruiser.",
        success_criteria=None,
        budget_min=None,
        budget_max=Decimal("25000.00"),
        currency="USD",
        purchase_readiness="researching",
        seeker_verification_status="unverified",
        location_label="Chicago, IL",
        search_radius_miles=None,
        remote_allowed=False,
        shipping_allowed=True,
        deadline=None,
        urgency="normal",
        created_at=now,
        updated_at=now,
        published_at=now,
        requirements=[
            WantRequirementRead(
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
        ],
    )


def make_hunt_page() -> HuntPageRead:
    hunt = make_hunt_read()
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return HuntPageRead(
        hunt=hunt,
        want=make_want_read(),
        participant_count=1,
        match_count=1,
        best_fit_score=Decimal("100.00"),
        participant=HuntParticipantRead(
            id=uuid4(),
            hunt_id=hunt.id,
            client_reference="test-client",
            participant_role="finder",
            status="active",
            joined_at=now,
            last_activity_at=now,
        ),
        matches=[make_match_read()],
    )


def make_match_read() -> MatchSubmissionRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return MatchSubmissionRead(
        id=uuid4(),
        hunt_id=uuid4(),
        want_id=uuid4(),
        client_reference="test-client",
        source_url=None,
        source_name=None,
        candidate_title="1997 Toyota Land Cruiser",
        description="Clean truck with service records.",
        price=Decimal("24000.00"),
        currency="USD",
        location_label="Chicago, IL",
        structured_attributes={"make": "Toyota"},
        evidence={},
        freshness_status="unknown",
        verification_status="unverified",
        moderation_status="pending",
        duplicate_status="unique",
        duplicate_of_match_id=None,
        seeker_status="pending",
        winner_status="not_selected",
        fit_score=Decimal("100.00"),
        evaluation_status="evaluated",
        created_at=now,
        updated_at=now,
        evaluations=[
            MatchRequirementEvaluationRead(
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
