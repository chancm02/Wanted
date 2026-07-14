"""Add universal Want engine tables.

Revision ID: 0003_universal_wants
Revises: 0002_identity_categories
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003_universal_wants"
down_revision: str | None = "0002_identity_categories"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "wants",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("creator_account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("requirement_schema_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_type", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("visibility", sa.String(length=40), nullable=False),
        sa.Column("slug", sa.String(length=180), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("original_request", sa.Text(), nullable=False),
        sa.Column("preferences", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("exclusions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("success_criteria", sa.Text(), nullable=True),
        sa.Column("budget_min", sa.Numeric(12, 2), nullable=True),
        sa.Column("budget_max", sa.Numeric(12, 2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("bounty_amount", sa.Numeric(12, 2), nullable=True),
        sa.Column("purchase_readiness", sa.String(length=60), nullable=False),
        sa.Column("seeker_verification_status", sa.String(length=60), nullable=False),
        sa.Column("location_label", sa.String(length=180), nullable=True),
        sa.Column("search_radius_miles", sa.Integer(), nullable=True),
        sa.Column("allowed_regions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("remote_allowed", sa.Boolean(), nullable=False),
        sa.Column("shipping_allowed", sa.Boolean(), nullable=False),
        sa.Column("deadline", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("urgency", sa.String(length=40), nullable=False),
        sa.Column("featured_status", sa.String(length=40), nullable=False),
        sa.Column("priority_hunt_status", sa.String(length=40), nullable=False),
        sa.Column("lead_unlock_config", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("promotion_status", sa.String(length=40), nullable=False),
        sa.Column(
            "platform_revenue_attribution",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["creator_account_id"], ["accounts.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(
            ["requirement_schema_id"],
            ["requirement_schemas.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug", name="uq_wants_slug"),
    )
    op.create_index("ix_wants_category_id", "wants", ["category_id"])
    op.create_index("ix_wants_created_at", "wants", ["created_at"])
    op.create_index("ix_wants_creator_account_id", "wants", ["creator_account_id"])
    op.create_index("ix_wants_requirement_schema_id", "wants", ["requirement_schema_id"])
    op.create_index("ix_wants_slug", "wants", ["slug"])
    op.create_index("ix_wants_status", "wants", ["status"])
    op.create_index("ix_wants_visibility", "wants", ["visibility"])

    op.create_table(
        "want_requirements",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("requirement_definition_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("field_key", sa.String(length=120), nullable=False),
        sa.Column("operator", sa.String(length=40), nullable=False),
        sa.Column("desired_value", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("importance", sa.String(length=40), nullable=False),
        sa.Column("weight", sa.Numeric(5, 2), nullable=True),
        sa.Column("flexibility", sa.String(length=80), nullable=True),
        sa.Column("verification_status", sa.String(length=60), nullable=False),
        sa.Column("evidence", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["requirement_definition_id"],
            ["requirement_definitions.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "want_id",
            "requirement_definition_id",
            name="uq_want_requirements_want_definition",
        ),
    )
    op.create_index(
        "ix_want_requirements_requirement_definition_id",
        "want_requirements",
        ["requirement_definition_id"],
    )
    op.create_index("ix_want_requirements_want_id", "want_requirements", ["want_id"])


def downgrade() -> None:
    op.drop_index("ix_want_requirements_want_id", table_name="want_requirements")
    op.drop_index(
        "ix_want_requirements_requirement_definition_id",
        table_name="want_requirements",
    )
    op.drop_table("want_requirements")

    op.drop_index("ix_wants_visibility", table_name="wants")
    op.drop_index("ix_wants_status", table_name="wants")
    op.drop_index("ix_wants_slug", table_name="wants")
    op.drop_index("ix_wants_requirement_schema_id", table_name="wants")
    op.drop_index("ix_wants_creator_account_id", table_name="wants")
    op.drop_index("ix_wants_created_at", table_name="wants")
    op.drop_index("ix_wants_category_id", table_name="wants")
    op.drop_table("wants")
