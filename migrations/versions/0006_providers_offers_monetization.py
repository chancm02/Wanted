"""Add providers, offers, subscriptions, and lead unlocks.

Revision ID: 0006_providers_offers
Revises: 0005_hunts_matches
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006_providers_offers"
down_revision: str | None = "0005_hunts_matches"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "provider_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("business_name", sa.String(length=180), nullable=False),
        sa.Column("slug", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("website_url", sa.String(length=1000), nullable=True),
        sa.Column("contact_email", sa.String(length=255), nullable=True),
        sa.Column("phone_label", sa.String(length=80), nullable=True),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("verification_status", sa.String(length=60), nullable=False),
        sa.Column("categories_supported", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("service_areas", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("response_sla_hours", sa.Integer(), nullable=True),
        sa.Column("subscription_tier", sa.String(length=60), nullable=False),
        sa.Column("subscription_status", sa.String(length=60), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("client_reference", name="uq_provider_profiles_client_reference"),
        sa.UniqueConstraint("slug", name="uq_provider_profiles_slug"),
    )
    op.create_index("ix_provider_profiles_account_id", "provider_profiles", ["account_id"])
    op.create_index(
        "ix_provider_profiles_client_reference", "provider_profiles", ["client_reference"]
    )
    op.create_index("ix_provider_profiles_created_at", "provider_profiles", ["created_at"])
    op.create_index("ix_provider_profiles_slug", "provider_profiles", ["slug"])
    op.create_index("ix_provider_profiles_status", "provider_profiles", ["status"])
    op.create_index(
        "ix_provider_profiles_verification_status",
        "provider_profiles",
        ["verification_status"],
    )

    op.create_table(
        "offer_submissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("hunt_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("terms", sa.Text(), nullable=True),
        sa.Column("timeline", sa.String(length=180), nullable=True),
        sa.Column("conditions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("structured_attributes", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("evidence", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("location_label", sa.String(length=180), nullable=True),
        sa.Column("delivery_method", sa.String(length=80), nullable=True),
        sa.Column("shipping_available", sa.Boolean(), nullable=False),
        sa.Column("delivery_regions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("guarantee_summary", sa.String(length=240), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("verification_status", sa.String(length=60), nullable=False),
        sa.Column("moderation_status", sa.String(length=60), nullable=False),
        sa.Column("promotion_status", sa.String(length=60), nullable=False),
        sa.Column("seeker_status", sa.String(length=60), nullable=False),
        sa.Column("winner_status", sa.String(length=60), nullable=False),
        sa.Column("fit_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("evaluation_status", sa.String(length=60), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["hunt_id"], ["hunts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["provider_id"], ["provider_profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_offer_submissions_created_at", "offer_submissions", ["created_at"])
    op.create_index("ix_offer_submissions_hunt_id", "offer_submissions", ["hunt_id"])
    op.create_index("ix_offer_submissions_provider_id", "offer_submissions", ["provider_id"])
    op.create_index("ix_offer_submissions_want_id", "offer_submissions", ["want_id"])

    op.create_table(
        "provider_subscriptions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("tier", sa.String(length=60), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("monthly_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("billing_interval", sa.String(length=40), nullable=False),
        sa.Column("checkout_status", sa.String(length=60), nullable=False),
        sa.Column("external_reference", sa.String(length=180), nullable=True),
        sa.Column("entitlements", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("current_period_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("current_period_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["provider_id"], ["provider_profiles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("provider_id", name="uq_provider_subscriptions_provider"),
    )
    op.create_index(
        "ix_provider_subscriptions_created_at", "provider_subscriptions", ["created_at"]
    )
    op.create_index(
        "ix_provider_subscriptions_provider_id", "provider_subscriptions", ["provider_id"]
    )
    op.create_index("ix_provider_subscriptions_tier", "provider_subscriptions", ["tier"])

    op.create_table(
        "offer_requirement_evaluations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("offer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_requirement_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("field_key", sa.String(length=120), nullable=False),
        sa.Column("result", sa.String(length=60), nullable=False),
        sa.Column("explanation", sa.String(length=240), nullable=False),
        sa.Column("desired_value", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("matched_value", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["offer_id"], ["offer_submissions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["want_requirement_id"], ["want_requirements.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "offer_id",
            "want_requirement_id",
            name="uq_offer_requirement_evaluations_offer_requirement",
        ),
    )
    op.create_index(
        "ix_offer_requirement_evaluations_offer_id", "offer_requirement_evaluations", ["offer_id"]
    )
    op.create_index(
        "ix_offer_requirement_evaluations_result", "offer_requirement_evaluations", ["result"]
    )
    op.create_index(
        "ix_offer_requirement_evaluations_want_requirement_id",
        "offer_requirement_evaluations",
        ["want_requirement_id"],
    )

    op.create_table(
        "lead_unlocks",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("offer_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("access_level", sa.String(length=60), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("payment_status", sa.String(length=60), nullable=False),
        sa.Column("unlock_reason", sa.Text(), nullable=True),
        sa.Column("lead_snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fulfilled_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["offer_id"], ["offer_submissions.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["provider_id"], ["provider_profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_lead_unlocks_idempotency_key"),
    )
    op.create_index("ix_lead_unlocks_client_reference", "lead_unlocks", ["client_reference"])
    op.create_index("ix_lead_unlocks_created_at", "lead_unlocks", ["created_at"])
    op.create_index("ix_lead_unlocks_idempotency_key", "lead_unlocks", ["idempotency_key"])
    op.create_index("ix_lead_unlocks_offer_id", "lead_unlocks", ["offer_id"])
    op.create_index("ix_lead_unlocks_provider_id", "lead_unlocks", ["provider_id"])
    op.create_index("ix_lead_unlocks_status", "lead_unlocks", ["status"])
    op.create_index("ix_lead_unlocks_want_id", "lead_unlocks", ["want_id"])


def downgrade() -> None:
    op.drop_index("ix_lead_unlocks_want_id", table_name="lead_unlocks")
    op.drop_index("ix_lead_unlocks_status", table_name="lead_unlocks")
    op.drop_index("ix_lead_unlocks_provider_id", table_name="lead_unlocks")
    op.drop_index("ix_lead_unlocks_offer_id", table_name="lead_unlocks")
    op.drop_index("ix_lead_unlocks_idempotency_key", table_name="lead_unlocks")
    op.drop_index("ix_lead_unlocks_created_at", table_name="lead_unlocks")
    op.drop_index("ix_lead_unlocks_client_reference", table_name="lead_unlocks")
    op.drop_table("lead_unlocks")

    op.drop_index(
        "ix_offer_requirement_evaluations_want_requirement_id",
        table_name="offer_requirement_evaluations",
    )
    op.drop_index(
        "ix_offer_requirement_evaluations_result", table_name="offer_requirement_evaluations"
    )
    op.drop_index(
        "ix_offer_requirement_evaluations_offer_id", table_name="offer_requirement_evaluations"
    )
    op.drop_table("offer_requirement_evaluations")

    op.drop_index("ix_provider_subscriptions_tier", table_name="provider_subscriptions")
    op.drop_index("ix_provider_subscriptions_provider_id", table_name="provider_subscriptions")
    op.drop_index("ix_provider_subscriptions_created_at", table_name="provider_subscriptions")
    op.drop_table("provider_subscriptions")

    op.drop_index("ix_offer_submissions_want_id", table_name="offer_submissions")
    op.drop_index("ix_offer_submissions_provider_id", table_name="offer_submissions")
    op.drop_index("ix_offer_submissions_hunt_id", table_name="offer_submissions")
    op.drop_index("ix_offer_submissions_created_at", table_name="offer_submissions")
    op.drop_table("offer_submissions")

    op.drop_index("ix_provider_profiles_verification_status", table_name="provider_profiles")
    op.drop_index("ix_provider_profiles_status", table_name="provider_profiles")
    op.drop_index("ix_provider_profiles_slug", table_name="provider_profiles")
    op.drop_index("ix_provider_profiles_created_at", table_name="provider_profiles")
    op.drop_index("ix_provider_profiles_client_reference", table_name="provider_profiles")
    op.drop_index("ix_provider_profiles_account_id", table_name="provider_profiles")
    op.drop_table("provider_profiles")
