from __future__ import annotations

from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient

from wanted.api.main import create_app
from wanted.domains.categories.seeds import LAUNCH_CATEGORIES
from wanted.domains.identity.seeds import PARTICIPANT_ROLES
from wanted.domains.iteration_status import IterationTwoStatus
from wanted.domains.requirements.schemas import RequirementDefinitionRead, RequirementSchemaRead
from wanted.domains.requirements.seeds import LAUNCH_REQUIREMENT_DEFINITIONS


def test_iteration_two_seed_constants_preserve_launch_scope() -> None:
    assert [category.slug for category in LAUNCH_CATEGORIES] == [
        "vehicles",
        "hard-to-find-collectibles",
        "local-services",
        "equipment-business-sourcing",
    ]
    assert {role.role_key for role in PARTICIPANT_ROLES} == {
        "seeker",
        "finder",
        "provider",
        "admin",
        "moderator",
        "future_agent",
    }
    assert len(LAUNCH_REQUIREMENT_DEFINITIONS) >= 16


def test_roles_endpoint(monkeypatch) -> None:
    async def fake_list_roles(_session) -> list[SimpleNamespace]:
        return [
            SimpleNamespace(
                id=uuid4(),
                role_key="seeker",
                display_name="Seeker",
                description="Creates Wants.",
                is_active=True,
                is_system=True,
            ),
            SimpleNamespace(
                id=uuid4(),
                role_key="future_agent",
                display_name="Future AI Agent",
                description="Reserved for later.",
                is_active=False,
                is_system=True,
            ),
        ]

    monkeypatch.setattr("wanted.api.routes.identity.list_roles", fake_list_roles)

    client = TestClient(create_app())
    response = client.get("/api/v1/identity/roles")

    assert response.status_code == 200
    assert [role["role_key"] for role in response.json()] == ["seeker", "future_agent"]


def test_categories_endpoint(monkeypatch) -> None:
    async def fake_list_categories(_session) -> list[SimpleNamespace]:
        return [
            SimpleNamespace(
                id=uuid4(),
                slug="vehicles",
                name="Vehicles",
                description="Vehicle demand.",
                sort_order=10,
                is_active=True,
            )
        ]

    monkeypatch.setattr("wanted.api.routes.categories.list_active_categories", fake_list_categories)

    client = TestClient(create_app())
    response = client.get("/api/v1/categories")

    assert response.status_code == 200
    assert response.json()[0]["slug"] == "vehicles"


def test_category_schema_endpoint(monkeypatch) -> None:
    schema_id = uuid4()
    category_id = uuid4()

    async def fake_schema(_session, _category_slug: str) -> RequirementSchemaRead:
        return RequirementSchemaRead(
            id=schema_id,
            category_id=category_id,
            category_slug="vehicles",
            version=1,
            status="published",
            display_name="Vehicles Requirements v1",
            description="Initial structured requirement schema for Vehicles.",
            definitions=[
                RequirementDefinitionRead(
                    id=uuid4(),
                    field_key="make",
                    display_label="Make",
                    data_type="text",
                    allowed_operators=["equals", "contains"],
                    allowed_values=[],
                    validation_rules={},
                    units=None,
                    is_required=True,
                    is_searchable=True,
                    is_filterable=True,
                    is_comparable=True,
                    evidence_requirements={},
                    verification_method=None,
                    display_config={"group": "core"},
                    sort_order=10,
                )
            ],
        )

    monkeypatch.setattr("wanted.api.routes.categories.get_latest_published_schema", fake_schema)

    client = TestClient(create_app())
    response = client.get("/api/v1/categories/vehicles/requirement-schema")

    assert response.status_code == 200
    assert response.json()["category_slug"] == "vehicles"
    assert response.json()["definitions"][0]["field_key"] == "make"


def test_iteration_two_status_endpoint(monkeypatch) -> None:
    async def fake_status(_session) -> IterationTwoStatus:
        return IterationTwoStatus(
            status="ok",
            roles=6,
            active_categories=4,
            published_requirement_schemas=4,
            requirement_definitions=17,
        )

    monkeypatch.setattr("wanted.api.routes.foundation.get_iteration_two_status", fake_status)

    client = TestClient(create_app())
    response = client.get("/api/v1/foundation/iteration-2")

    assert response.status_code == 200
    assert response.json()["active_categories"] == 4
