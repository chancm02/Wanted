from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.domains.demand.schemas import (
    BuyingGroupRead,
    DemandActionRead,
    DemandClusterRead,
    DemandClusterSummaryRead,
    DemandForWantRead,
    DemandJoinRead,
    JoinDemandRequest,
)
from wanted.domains.demand.service import score_requirement_compatibility
from wanted.domains.wants.models import WantRequirement
from wanted.domains.wants.schemas import WantRead, WantRequirementRead, WantSummaryRead


def test_requirement_compatibility_scores_personalization_overrides() -> None:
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
            desired_value={"value": "32000.00"},
            importance="PREFERRED",
        ),
    ]

    exact_score = score_requirement_compatibility(
        requirements,
        {"make": "Toyota", "budget_max": "32000.00"},
    )
    partial_score = score_requirement_compatibility(
        requirements,
        {"make": "Toyota", "budget_max": "28000.00"},
    )

    assert exact_score == Decimal("100.00")
    assert partial_score == Decimal("75.00")


def test_demand_cluster_list_endpoint(monkeypatch) -> None:
    async def fake_list(_session, *, limit: int, offset: int) -> list[DemandClusterSummaryRead]:
        assert limit == 5
        assert offset == 0
        return [make_cluster_summary()]

    monkeypatch.setattr("wanted.api.routes.demand.list_demand_clusters", fake_list)

    client = TestClient(create_app())
    response = client.get("/api/v1/demand/clusters?limit=5")

    assert response.status_code == 200
    assert response.json()[0]["join_count"] == 3
    assert response.json()[0]["buying_group"]["status"] == "forming"


def test_demand_for_want_endpoint(monkeypatch) -> None:
    async def fake_get(_session, identifier: str) -> DemandForWantRead:
        assert identifier == "find-tacoma"
        return make_demand_for_want()

    monkeypatch.setattr("wanted.api.routes.demand.get_demand_for_want", fake_get)

    client = TestClient(create_app())
    response = client.get("/api/v1/demand/wants/find-tacoma")

    assert response.status_code == 200
    assert response.json()["join_count"] == 3
    assert response.json()["cluster"]["demand_count"] == 5


def test_join_demand_endpoint(monkeypatch) -> None:
    async def fake_join(
        _session,
        identifier: str,
        request: JoinDemandRequest,
    ) -> DemandActionRead:
        assert identifier == "find-tacoma"
        assert request.client_reference == "demand-client"
        assert request.intent_type == "buying_group"
        assert request.requirement_overrides["make"] == "Toyota"
        return make_demand_action()

    monkeypatch.setattr("wanted.api.routes.demand.join_demand", fake_join)

    client = TestClient(create_app())
    response = client.post(
        "/api/v1/demand/wants/find-tacoma/join",
        json={
            "client_reference": "demand-client",
            "intent_type": "buying_group",
            "requirement_overrides": {"make": "Toyota"},
            "target_budget_max": "30000.00",
            "quantity": 2,
        },
    )

    assert response.status_code == 200
    assert response.json()["join"]["compatibility_score"] == "100.00"
    assert response.json()["buying_group_member"]["quantity"] == 2


def make_cluster() -> DemandClusterRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return DemandClusterRead(
        id=uuid4(),
        category_id=uuid4(),
        parent_want_id=uuid4(),
        cluster_key="want-find-tacoma",
        title="Find Tacoma",
        status="active",
        visibility="public",
        compatibility_basis={"source": "root_want"},
        aggregate_requirements={},
        demand_count=5,
        buying_group_status="forming",
        created_at=now,
        updated_at=now,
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
        slug="find-tacoma",
        title="Find Tacoma",
        description="Looking for a clean Tacoma.",
        original_request="Find a clean Tacoma.",
        success_criteria=None,
        budget_min=None,
        budget_max=Decimal("32000.00"),
        currency="USD",
        purchase_readiness="ready",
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


def make_buying_group() -> BuyingGroupRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return BuyingGroupRead(
        id=uuid4(),
        cluster_id=uuid4(),
        title="Buying group: Find Tacoma",
        status="forming",
        threshold_count=5,
        current_count=2,
        deadline=None,
        terms_summary="Initial buying group interest.",
        created_at=now,
        updated_at=now,
    )


def make_join() -> DemandJoinRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return DemandJoinRead(
        id=uuid4(),
        cluster_id=uuid4(),
        want_id=uuid4(),
        client_reference="demand-client",
        intent_type="buying_group",
        status="active",
        compatibility_score=Decimal("100.00"),
        personalized_requirements={"make": "Toyota"},
        note=None,
        created_at=now,
        updated_at=now,
    )


def make_cluster_summary() -> DemandClusterSummaryRead:
    return DemandClusterSummaryRead(
        cluster=make_cluster(),
        root_want=make_want_summary(),
        join_count=3,
        derived_want_count=1,
        buying_group=make_buying_group(),
    )


def make_demand_for_want() -> DemandForWantRead:
    return DemandForWantRead(
        cluster=make_cluster(),
        root_want=make_want_read(),
        join_count=3,
        derived_want_count=1,
        buying_group=make_buying_group(),
        recent_joins=[make_join()],
        derived_wants=[],
    )


def make_demand_action() -> DemandActionRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    buying_group = make_buying_group()
    join = make_join()
    return DemandActionRead(
        cluster=make_cluster(),
        join=join,
        derived_want=None,
        buying_group=buying_group,
        buying_group_member={
            "id": uuid4(),
            "buying_group_id": buying_group.id,
            "demand_join_id": join.id,
            "client_reference": "demand-client",
            "status": "active",
            "quantity": 2,
            "budget_max": Decimal("30000.00"),
            "requirement_overrides": {"make": "Toyota"},
            "created_at": now,
            "updated_at": now,
        },
    )
