"""Add monetization growth products and referrals.

Revision ID: 0009_monetization_growth
Revises: 0008_bounties_ledger_outcomes
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0009_monetization_growth"
down_revision: str | None = "0008_bounties_ledger_outcomes"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

INDEXES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("featured_want_placements", ("want_id",)),
    ("featured_want_placements", ("client_reference",)),
    ("featured_want_placements", ("package",)),
    ("featured_want_placements", ("idempotency_key",)),
    ("featured_want_placements", ("created_at",)),
    ("priority_hunt_placements", ("hunt_id",)),
    ("priority_hunt_placements", ("want_id",)),
    ("priority_hunt_placements", ("client_reference",)),
    ("priority_hunt_placements", ("package",)),
    ("priority_hunt_placements", ("idempotency_key",)),
    ("priority_hunt_placements", ("created_at",)),
    ("promoted_offer_placements", ("offer_id",)),
    ("promoted_offer_placements", ("provider_id",)),
    ("promoted_offer_placements", ("want_id",)),
    ("promoted_offer_placements", ("client_reference",)),
    ("promoted_offer_placements", ("package",)),
    ("promoted_offer_placements", ("idempotency_key",)),
    ("promoted_offer_placements", ("created_at",)),
    ("finder_pro_subscriptions", ("client_reference",)),
    ("finder_pro_subscriptions", ("tier",)),
    ("finder_pro_subscriptions", ("idempotency_key",)),
    ("finder_pro_subscriptions", ("created_at",)),
    ("referral_codes", ("owner_client_reference",)),
    ("referral_codes", ("owner_role",)),
    ("referral_codes", ("code",)),
    ("referral_codes", ("status",)),
    ("referral_codes", ("idempotency_key",)),
    ("referral_codes", ("created_at",)),
    ("referral_attributions", ("referral_code_id",)),
    ("referral_attributions", ("referred_client_reference",)),
    ("referral_attributions", ("referred_role",)),
    ("referral_attributions", ("idempotency_key",)),
    ("referral_attributions", ("created_at",)),
    ("sponsored_hunt_placements", ("hunt_id",)),
    ("sponsored_hunt_placements", ("want_id",)),
    ("sponsored_hunt_placements", ("sponsor_reference",)),
    ("sponsored_hunt_placements", ("package",)),
    ("sponsored_hunt_placements", ("idempotency_key",)),
    ("sponsored_hunt_placements", ("created_at",)),
)


def upgrade() -> None:
    op.create_table(
        "featured_want_placements",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("package", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("checkout_status", sa.String(length=60), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("disclosure_label", sa.String(length=80), nullable=False),
        sa.Column("integrity_policy", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_featured_want_placements_idempotency_key"),
    )
    op.create_table(
        "priority_hunt_placements",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("hunt_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("package", sa.String(length=80), nullable=False),
        sa.Column("priority_level", sa.String(length=60), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("checkout_status", sa.String(length=60), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("disclosure_label", sa.String(length=80), nullable=False),
        sa.Column("integrity_policy", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["hunt_id"], ["hunts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_priority_hunt_placements_idempotency_key"),
    )
    op.create_table(
        "promoted_offer_placements",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("offer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("package", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("checkout_status", sa.String(length=60), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("disclosure_label", sa.String(length=80), nullable=False),
        sa.Column("integrity_policy", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["offer_id"], ["offer_submissions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["provider_id"], ["provider_profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_promoted_offer_placements_idempotency_key"),
    )
    op.create_table(
        "finder_pro_subscriptions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("tier", sa.String(length=60), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("monthly_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("billing_interval", sa.String(length=40), nullable=False),
        sa.Column("checkout_status", sa.String(length=60), nullable=False),
        sa.Column("entitlements", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("current_period_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("current_period_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "client_reference", name="uq_finder_pro_subscriptions_client_reference"
        ),
        sa.UniqueConstraint("idempotency_key", name="uq_finder_pro_subscriptions_idempotency_key"),
    )
    op.create_table(
        "referral_codes",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("owner_client_reference", sa.String(length=120), nullable=False),
        sa.Column("owner_role", sa.String(length=60), nullable=False),
        sa.Column("code", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("reward_type", sa.String(length=60), nullable=False),
        sa.Column("reward_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("usage_count", sa.Integer(), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_referral_codes_code"),
        sa.UniqueConstraint("idempotency_key", name="uq_referral_codes_idempotency_key"),
    )
    op.create_table(
        "referral_attributions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("referral_code_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("referred_client_reference", sa.String(length=120), nullable=False),
        sa.Column("referred_role", sa.String(length=60), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("reward_status", sa.String(length=60), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["referral_code_id"], ["referral_codes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "referral_code_id",
            "referred_client_reference",
            name="uq_referral_attributions_code_referred",
        ),
        sa.UniqueConstraint("idempotency_key", name="uq_referral_attributions_idempotency_key"),
    )
    op.create_table(
        "sponsored_hunt_placements",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("hunt_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("sponsor_reference", sa.String(length=120), nullable=False),
        sa.Column("sponsor_name", sa.String(length=180), nullable=False),
        sa.Column("package", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("checkout_status", sa.String(length=60), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("disclosure_label", sa.String(length=80), nullable=False),
        sa.Column("integrity_policy", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["hunt_id"], ["hunts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_sponsored_hunt_placements_idempotency_key"),
    )

    for table_name, columns in INDEXES:
        op.create_index(f"ix_{table_name}_{'_'.join(columns)}", table_name, list(columns))


def downgrade() -> None:
    for table_name, columns in reversed(INDEXES):
        op.drop_index(f"ix_{table_name}_{'_'.join(columns)}", table_name=table_name)

    op.drop_table("sponsored_hunt_placements")
    op.drop_table("referral_attributions")
    op.drop_table("referral_codes")
    op.drop_table("finder_pro_subscriptions")
    op.drop_table("promoted_offer_placements")
    op.drop_table("priority_hunt_placements")
    op.drop_table("featured_want_placements")
