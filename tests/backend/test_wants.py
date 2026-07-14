from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.core.errors import AppError
from wanted.domains.requirements.models import RequirementDefinition
from wanted.domains.wants.schemas import (
    CreateWantRequest,
    DiscoveryWantRead,
    WantActivityEventRead,
    WantInteractionRead,
    WantInteractionRequest,
    WantPageRead,
    WantRead,
    WantRequirementRead,
    WantSummaryRead,
)
from wanted.domains.wants.service import build_want_requirements


def test_build_want_requirements_normalizes_values() -> None:
    definition = make_definition(
        field_key="max_price", data_type="money", allowed_operators=["lte"]
    )
    request = make_create_request(
        requirements=[
            {
                "field_key": "max_price",
                "operator": "lte",
                "desired_value": "25000",
                "importance": "REQUIRED",
            }
        ]
    )

    requirements = build_want_requirements(request, {"max_price": definition})

    assert requirements[0].desired_value == {"value": "25000.00"}
    assert requirements[0].operator == "lte"


def test_build_want_requirements_rejects_invalid_schema_input() -> None:
    definition = make_definition(field_key="make", data_type="text", allowed_operators=["equals"])
    request = make_create_request(
        requirements=[
            {"field_key": "make", "operator": "contains", "desired_value": "Toyota"},
        ]
    )

    with pytest.raises(AppError) as exc:
        build_want_requirements(request, {"make": definition})

    assert exc.value.code == "invalid_requirement_operator"


def test_create_want_endpoint(monkeypatch) -> None:
    async def fake_create_want(_session, request: CreateWantRequest) -> WantRead:
        assert request.category_slug == "vehicles"
        return make_want_read(slug="find-land-cruiser", title=request.title)

    monkeypatch.setattr("wanted.api.routes.wants.create_want", fake_create_want)

    client = TestClient(create_app())
    response = client.post(
        "/api/v1/wants",
        json={
            "category_slug": "vehicles",
            "title": "Find Land Cruiser",
            "description": "Looking for a clean late 90s Land Cruiser.",
            "original_request": "Find me a clean late 90s Land Cruiser.",
            "requirements": [
                {"field_key": "make", "operator": "equals", "desired_value": "Toyota"}
            ],
        },
    )

    assert response.status_code == 201
    assert response.json()["slug"] == "find-land-cruiser"


def test_list_and_read_want_endpoints(monkeypatch) -> None:
    async def fake_list_wants(_session, *, limit: int, offset: int) -> list[WantSummaryRead]:
        assert limit == 5
        assert offset == 0
        return [
            WantSummaryRead(
                id=uuid4(),
                category_slug="vehicles",
                status="draft",
                visibility="public",
                slug="find-land-cruiser",
                title="Find Land Cruiser",
                budget_max=Decimal("25000.00"),
                currency="USD",
                location_label="Chicago, IL",
                urgency="normal",
                created_at=datetime(2026, 7, 14, tzinfo=UTC),
            )
        ]

    async def fake_read_want(_session, identifier: str) -> WantRead:
        assert identifier == "find-land-cruiser"
        return make_want_read(slug=identifier, title="Find Land Cruiser")

    monkeypatch.setattr("wanted.api.routes.wants.list_wants", fake_list_wants)
    monkeypatch.setattr("wanted.api.routes.wants.get_want_by_identifier", fake_read_want)

    client = TestClient(create_app())
    list_response = client.get("/api/v1/wants?limit=5")
    read_response = client.get("/api/v1/wants/find-land-cruiser")

    assert list_response.status_code == 200
    assert list_response.json()[0]["budget_max"] == "25000.00"
    assert read_response.status_code == 200
    assert read_response.json()["title"] == "Find Land Cruiser"


def test_discovery_wants_endpoint(monkeypatch) -> None:
    async def fake_discovery(
        _session,
        *,
        category_slug: str | None,
        q: str | None,
        limit: int,
        offset: int,
    ) -> list[DiscoveryWantRead]:
        assert category_slug == "vehicles"
        assert q == "land"
        assert limit == 3
        assert offset == 0
        return [
            DiscoveryWantRead(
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
                follower_count=2,
                save_count=1,
                latest_activity_at=datetime(2026, 7, 14, tzinfo=UTC),
            )
        ]

    monkeypatch.setattr("wanted.api.routes.wants.list_discovery_wants", fake_discovery)

    client = TestClient(create_app())
    response = client.get("/api/v1/wants/discovery?category_slug=vehicles&q=land&limit=3")

    assert response.status_code == 200
    assert response.json()[0]["follower_count"] == 2


def test_want_page_endpoint(monkeypatch) -> None:
    async def fake_page(_session, identifier: str, *, public_only: bool) -> WantPageRead:
        assert identifier == "find-land-cruiser"
        assert public_only is True
        return make_want_page()

    monkeypatch.setattr("wanted.api.routes.wants.get_want_page", fake_page)

    client = TestClient(create_app())
    response = client.get("/api/v1/wants/find-land-cruiser/page?public_only=true")

    assert response.status_code == 200
    assert response.json()["want"]["slug"] == "find-land-cruiser"
    assert response.json()["activity"][0]["event_type"] == "want_published"


def test_follow_and_save_want_endpoints(monkeypatch) -> None:
    async def fake_follow(
        _session,
        identifier: str,
        request: WantInteractionRequest,
    ) -> WantInteractionRead:
        assert identifier == "find-land-cruiser"
        assert request.client_reference == "test-client"
        return make_interaction(is_following=True, is_saved=False)

    async def fake_save(
        _session,
        identifier: str,
        request: WantInteractionRequest,
    ) -> WantInteractionRead:
        assert identifier == "find-land-cruiser"
        assert request.client_reference == "test-client"
        return make_interaction(is_following=True, is_saved=True)

    monkeypatch.setattr("wanted.api.routes.wants.follow_want", fake_follow)
    monkeypatch.setattr("wanted.api.routes.wants.save_want", fake_save)

    client = TestClient(create_app())
    follow_response = client.post(
        "/api/v1/wants/find-land-cruiser/follow",
        json={"client_reference": "test-client"},
    )
    save_response = client.post(
        "/api/v1/wants/find-land-cruiser/save",
        json={"client_reference": "test-client"},
    )

    assert follow_response.status_code == 200
    assert follow_response.json()["is_following"] is True
    assert save_response.status_code == 200
    assert save_response.json()["is_saved"] is True


def make_create_request(requirements: list[dict[str, object]]) -> CreateWantRequest:
    return CreateWantRequest(
        category_slug="vehicles",
        title="Find Land Cruiser",
        description="Looking for a clean late 90s Land Cruiser.",
        original_request="Find me a clean late 90s Land Cruiser.",
        requirements=requirements,
    )


def make_definition(
    *,
    field_key: str,
    data_type: str,
    allowed_operators: list[str],
) -> RequirementDefinition:
    return RequirementDefinition(
        id=uuid4(),
        schema_id=uuid4(),
        field_key=field_key,
        display_label=field_key.replace("_", " ").title(),
        data_type=data_type,
        allowed_operators=allowed_operators,
        allowed_values=[],
        validation_rules={},
        units=None,
        is_required=True,
        is_searchable=True,
        is_filterable=True,
        is_comparable=True,
        evidence_requirements={},
        verification_method=None,
        display_config={},
        sort_order=10,
    )


def make_want_read(*, slug: str, title: str) -> WantRead:
    now = datetime(2026, 7, 14, tzinfo=UTC)
    return WantRead(
        id=uuid4(),
        creator_account_id=None,
        category_id=uuid4(),
        category_slug="vehicles",
        requirement_schema_id=uuid4(),
        want_type="sourcing_request",
        status="draft",
        visibility="public",
        slug=slug,
        title=title,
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
        published_at=None,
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


def make_want_page() -> WantPageRead:
    return WantPageRead(
        want=make_want_read(slug="find-land-cruiser", title="Find Land Cruiser"),
        follower_count=2,
        save_count=1,
        activity=[
            WantActivityEventRead(
                id=uuid4(),
                event_type="want_published",
                summary="Want published.",
                event_data={},
                created_at=datetime(2026, 7, 14, tzinfo=UTC),
            )
        ],
        is_public_page=True,
    )


def make_interaction(*, is_following: bool, is_saved: bool) -> WantInteractionRead:
    return WantInteractionRead(
        want_id=uuid4(),
        client_reference="test-client",
        is_following=is_following,
        is_saved=is_saved,
        follower_count=2,
        save_count=1,
    )
