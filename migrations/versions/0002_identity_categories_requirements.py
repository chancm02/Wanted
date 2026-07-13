"""Add identity roles categories and requirement schemas.

Revision ID: 0002_identity_categories
Revises: 0001_foundation
Create Date: 2026-07-13 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid5

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002_identity_categories"
down_revision: str | None = "0001_foundation"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

NAMESPACE = UUID("8c8eea8a-69f6-4db4-8d6d-178d3f8519e7")
CREATED_AT = datetime(2026, 7, 13, tzinfo=UTC)

ROLE_SEEDS: tuple[dict[str, Any], ...] = (
    {
        "role_key": "seeker",
        "display_name": "Seeker",
        "description": "Creates Wants and evaluates Matches and Offers.",
        "is_active": True,
    },
    {
        "role_key": "finder",
        "display_name": "Finder",
        "description": "Hunts for solutions and submits evidence-backed Matches.",
        "is_active": True,
    },
    {
        "role_key": "provider",
        "display_name": "Provider",
        "description": "Represents a business or professional that can fulfill demand.",
        "is_active": True,
    },
    {
        "role_key": "admin",
        "display_name": "Admin",
        "description": "Operates platform configuration, economics, and governance.",
        "is_active": True,
    },
    {
        "role_key": "moderator",
        "display_name": "Moderator",
        "description": "Works trust, safety, reports, disputes, and enforcement.",
        "is_active": True,
    },
    {
        "role_key": "future_agent",
        "display_name": "Future AI Agent",
        "description": (
            "Reserved participant role for later AI Agent participation; inactive at launch."
        ),
        "is_active": False,
    },
)

CATEGORY_SEEDS: tuple[dict[str, Any], ...] = (
    {
        "slug": "vehicles",
        "name": "Vehicles",
        "description": (
            "Cars, trucks, commercial vehicles, rare vehicles, dealers, brokers, and related "
            "services."
        ),
        "sort_order": 10,
    },
    {
        "slug": "hard-to-find-collectibles",
        "name": "Hard-to-Find and Collectibles",
        "description": (
            "Discontinued products, rare items, memorabilia, parts, tools, and specialty goods."
        ),
        "sort_order": 20,
    },
    {
        "slug": "local-services",
        "name": "Local Services",
        "description": (
            "Contractors, repairs, installations, commercial services, and local professionals."
        ),
        "sort_order": 30,
    },
    {
        "slug": "equipment-business-sourcing",
        "name": "Equipment and Business Sourcing",
        "description": (
            "Equipment, machinery, commercial assets, small businesses, routes, and local "
            "operations."
        ),
        "sort_order": 40,
    },
)

REQUIREMENT_DEFINITION_SEEDS: tuple[dict[str, Any], ...] = (
    {
        "category_slug": "vehicles",
        "field_key": "make",
        "display_label": "Make",
        "data_type": "text",
        "allowed_operators": ["equals", "contains"],
        "is_required": True,
        "sort_order": 10,
    },
    {
        "category_slug": "vehicles",
        "field_key": "model",
        "display_label": "Model",
        "data_type": "text",
        "allowed_operators": ["equals", "contains"],
        "sort_order": 20,
    },
    {
        "category_slug": "vehicles",
        "field_key": "model_year_min",
        "display_label": "Minimum Year",
        "data_type": "integer",
        "allowed_operators": ["gte"],
        "sort_order": 30,
    },
    {
        "category_slug": "vehicles",
        "field_key": "max_mileage",
        "display_label": "Maximum Mileage",
        "data_type": "integer",
        "allowed_operators": ["lte"],
        "units": "miles",
        "sort_order": 40,
    },
    {
        "category_slug": "vehicles",
        "field_key": "budget_max",
        "display_label": "Maximum Budget",
        "data_type": "money",
        "allowed_operators": ["lte"],
        "units": "USD",
        "sort_order": 50,
    },
    {
        "category_slug": "hard-to-find-collectibles",
        "field_key": "item_name",
        "display_label": "Item Name",
        "data_type": "text",
        "allowed_operators": ["equals", "contains"],
        "is_required": True,
        "sort_order": 10,
    },
    {
        "category_slug": "hard-to-find-collectibles",
        "field_key": "brand_or_maker",
        "display_label": "Brand or Maker",
        "data_type": "text",
        "allowed_operators": ["equals", "contains"],
        "sort_order": 20,
    },
    {
        "category_slug": "hard-to-find-collectibles",
        "field_key": "condition",
        "display_label": "Condition",
        "data_type": "enum",
        "allowed_operators": ["equals", "in"],
        "allowed_values": ["new", "excellent", "good", "fair", "any"],
        "sort_order": 30,
    },
    {
        "category_slug": "hard-to-find-collectibles",
        "field_key": "authenticity_required",
        "display_label": "Authenticity Required",
        "data_type": "boolean",
        "allowed_operators": ["equals"],
        "evidence_requirements": {"accepted": ["certificate", "serial_number", "seller_history"]},
        "sort_order": 40,
    },
    {
        "category_slug": "local-services",
        "field_key": "service_type",
        "display_label": "Service Type",
        "data_type": "text",
        "allowed_operators": ["equals", "contains"],
        "is_required": True,
        "sort_order": 10,
    },
    {
        "category_slug": "local-services",
        "field_key": "project_scope",
        "display_label": "Project Scope",
        "data_type": "text",
        "allowed_operators": ["contains"],
        "sort_order": 20,
    },
    {
        "category_slug": "local-services",
        "field_key": "service_location",
        "display_label": "Service Location",
        "data_type": "location",
        "allowed_operators": ["within_radius", "equals"],
        "is_required": True,
        "sort_order": 30,
    },
    {
        "category_slug": "local-services",
        "field_key": "license_required",
        "display_label": "License Required",
        "data_type": "boolean",
        "allowed_operators": ["equals"],
        "verification_method": "manual_document_review",
        "sort_order": 40,
    },
    {
        "category_slug": "equipment-business-sourcing",
        "field_key": "asset_type",
        "display_label": "Asset Type",
        "data_type": "text",
        "allowed_operators": ["equals", "contains"],
        "is_required": True,
        "sort_order": 10,
    },
    {
        "category_slug": "equipment-business-sourcing",
        "field_key": "capacity_or_size",
        "display_label": "Capacity or Size",
        "data_type": "text",
        "allowed_operators": ["equals", "contains", "gte", "lte"],
        "sort_order": 20,
    },
    {
        "category_slug": "equipment-business-sourcing",
        "field_key": "age_or_hours_max",
        "display_label": "Maximum Age or Hours",
        "data_type": "number",
        "allowed_operators": ["lte"],
        "sort_order": 30,
    },
    {
        "category_slug": "equipment-business-sourcing",
        "field_key": "delivery_region",
        "display_label": "Delivery or Service Region",
        "data_type": "location",
        "allowed_operators": ["within_radius", "equals"],
        "sort_order": 40,
    },
)


def stable_id(name: str) -> UUID:
    return uuid5(NAMESPACE, name)


def upgrade() -> None:
    op.create_table(
        "accounts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("auth_provider", sa.String(length=80), nullable=True),
        sa.Column("external_subject", sa.String(length=160), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "auth_provider", "external_subject", name="uq_accounts_external_identity"
        ),
        sa.UniqueConstraint("email", name="uq_accounts_email"),
    )
    op.create_index("ix_accounts_email", "accounts", ["email"])

    op.create_table(
        "participant_roles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role_key", sa.String(length=60), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("is_system", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("role_key", name="uq_participant_roles_role_key"),
    )
    op.create_index("ix_participant_roles_role_key", "participant_roles", ["role_key"])

    op.create_table(
        "account_roles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("account_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("granted_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["role_id"], ["participant_roles.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("account_id", "role_id", name="uq_account_roles_account_role"),
    )
    op.create_index("ix_account_roles_account_id", "account_roles", ["account_id"])
    op.create_index("ix_account_roles_role_id", "account_roles", ["role_id"])

    op.create_table(
        "participant_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("account_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column("headline", sa.String(length=160), nullable=True),
        sa.Column("bio", sa.String(length=2000), nullable=True),
        sa.Column("location_label", sa.String(length=160), nullable=True),
        sa.Column("visibility", sa.String(length=40), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["role_id"], ["participant_roles.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "account_id",
            "role_id",
            name="uq_participant_profiles_account_role",
        ),
    )
    op.create_index("ix_participant_profiles_account_id", "participant_profiles", ["account_id"])
    op.create_index("ix_participant_profiles_role_id", "participant_profiles", ["role_id"])

    op.create_table(
        "categories",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("slug", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug", name="uq_categories_slug"),
    )
    op.create_index("ix_categories_slug", "categories", ["slug"])

    op.create_table(
        "requirement_schemas",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("display_name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "category_id",
            "version",
            name="uq_requirement_schemas_category_version",
        ),
    )
    op.create_index("ix_requirement_schemas_category_id", "requirement_schemas", ["category_id"])

    op.create_table(
        "requirement_definitions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("schema_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("field_key", sa.String(length=120), nullable=False),
        sa.Column("display_label", sa.String(length=160), nullable=False),
        sa.Column("data_type", sa.String(length=60), nullable=False),
        sa.Column("allowed_operators", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("allowed_values", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("validation_rules", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("units", sa.String(length=80), nullable=True),
        sa.Column("is_required", sa.Boolean(), nullable=False),
        sa.Column("is_searchable", sa.Boolean(), nullable=False),
        sa.Column("is_filterable", sa.Boolean(), nullable=False),
        sa.Column("is_comparable", sa.Boolean(), nullable=False),
        sa.Column("evidence_requirements", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("verification_method", sa.String(length=120), nullable=True),
        sa.Column("display_config", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["schema_id"], ["requirement_schemas.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "schema_id",
            "field_key",
            name="uq_requirement_definitions_schema_field",
        ),
    )
    op.create_index(
        "ix_requirement_definitions_schema_id", "requirement_definitions", ["schema_id"]
    )

    seed_foundation_data()


def seed_foundation_data() -> None:
    role_table = sa.table(
        "participant_roles",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("role_key", sa.String()),
        sa.column("display_name", sa.String()),
        sa.column("description", sa.String()),
        sa.column("is_active", sa.Boolean()),
        sa.column("is_system", sa.Boolean()),
        sa.column("created_at", sa.DateTime(timezone=True)),
    )
    category_table = sa.table(
        "categories",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("slug", sa.String()),
        sa.column("name", sa.String()),
        sa.column("description", sa.String()),
        sa.column("sort_order", sa.Integer()),
        sa.column("is_active", sa.Boolean()),
        sa.column("metadata", postgresql.JSONB()),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    schema_table = sa.table(
        "requirement_schemas",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("category_id", postgresql.UUID(as_uuid=True)),
        sa.column("version", sa.Integer()),
        sa.column("status", sa.String()),
        sa.column("display_name", sa.String()),
        sa.column("description", sa.String()),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("published_at", sa.DateTime(timezone=True)),
    )
    definition_table = sa.table(
        "requirement_definitions",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("schema_id", postgresql.UUID(as_uuid=True)),
        sa.column("field_key", sa.String()),
        sa.column("display_label", sa.String()),
        sa.column("data_type", sa.String()),
        sa.column("allowed_operators", postgresql.JSONB()),
        sa.column("allowed_values", postgresql.JSONB()),
        sa.column("validation_rules", postgresql.JSONB()),
        sa.column("units", sa.String()),
        sa.column("is_required", sa.Boolean()),
        sa.column("is_searchable", sa.Boolean()),
        sa.column("is_filterable", sa.Boolean()),
        sa.column("is_comparable", sa.Boolean()),
        sa.column("evidence_requirements", postgresql.JSONB()),
        sa.column("verification_method", sa.String()),
        sa.column("display_config", postgresql.JSONB()),
        sa.column("sort_order", sa.Integer()),
    )

    op.bulk_insert(
        role_table,
        [
            {
                "id": stable_id(f"role:{role['role_key']}"),
                "role_key": role["role_key"],
                "display_name": role["display_name"],
                "description": role["description"],
                "is_active": role["is_active"],
                "is_system": True,
                "created_at": CREATED_AT,
            }
            for role in ROLE_SEEDS
        ],
    )

    category_rows = [
        {
            "id": stable_id(f"category:{category['slug']}"),
            "slug": category["slug"],
            "name": category["name"],
            "description": category["description"],
            "sort_order": category["sort_order"],
            "is_active": True,
            "metadata": {"launch_family": True},
            "created_at": CREATED_AT,
            "updated_at": CREATED_AT,
        }
        for category in CATEGORY_SEEDS
    ]
    op.bulk_insert(category_table, category_rows)

    schema_rows = [
        {
            "id": stable_id(f"requirement-schema:{category['slug']}:v1"),
            "category_id": stable_id(f"category:{category['slug']}"),
            "version": 1,
            "status": "published",
            "display_name": f"{category['name']} Requirements v1",
            "description": f"Initial structured requirement schema for {category['name']}.",
            "created_at": CREATED_AT,
            "published_at": CREATED_AT,
        }
        for category in CATEGORY_SEEDS
    ]
    op.bulk_insert(schema_table, schema_rows)

    op.bulk_insert(
        definition_table,
        [
            {
                "id": stable_id(
                    f"requirement-definition:{definition['category_slug']}:{definition['field_key']}"
                ),
                "schema_id": stable_id(f"requirement-schema:{definition['category_slug']}:v1"),
                "field_key": definition["field_key"],
                "display_label": definition["display_label"],
                "data_type": definition["data_type"],
                "allowed_operators": definition["allowed_operators"],
                "allowed_values": definition.get("allowed_values", []),
                "validation_rules": definition.get("validation_rules", {}),
                "units": definition.get("units"),
                "is_required": definition.get("is_required", False),
                "is_searchable": True,
                "is_filterable": True,
                "is_comparable": True,
                "evidence_requirements": definition.get("evidence_requirements", {}),
                "verification_method": definition.get("verification_method"),
                "display_config": {"group": "core"},
                "sort_order": definition["sort_order"],
            }
            for definition in REQUIREMENT_DEFINITION_SEEDS
        ],
    )


def downgrade() -> None:
    op.drop_index("ix_requirement_definitions_schema_id", table_name="requirement_definitions")
    op.drop_table("requirement_definitions")

    op.drop_index("ix_requirement_schemas_category_id", table_name="requirement_schemas")
    op.drop_table("requirement_schemas")

    op.drop_index("ix_categories_slug", table_name="categories")
    op.drop_table("categories")

    op.drop_index("ix_participant_profiles_role_id", table_name="participant_profiles")
    op.drop_index("ix_participant_profiles_account_id", table_name="participant_profiles")
    op.drop_table("participant_profiles")

    op.drop_index("ix_account_roles_role_id", table_name="account_roles")
    op.drop_index("ix_account_roles_account_id", table_name="account_roles")
    op.drop_table("account_roles")

    op.drop_index("ix_participant_roles_role_key", table_name="participant_roles")
    op.drop_table("participant_roles")

    op.drop_index("ix_accounts_email", table_name="accounts")
    op.drop_table("accounts")
