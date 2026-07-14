"""Add expansion intelligence tables.

Revision ID: 0012_expansion_intelligence
Revises: 0011_production_hardening_beta
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0012_expansion_intelligence"
down_revision: str | None = "0011_production_hardening_beta"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

INDEXES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("category_expansion_proposals", ("category_slug",)),
    ("category_expansion_proposals", ("parent_category_slug",)),
    ("category_expansion_proposals", ("proposed_by_reference",)),
    ("category_expansion_proposals", ("status",)),
    ("category_expansion_proposals", ("priority",)),
    ("category_expansion_proposals", ("idempotency_key",)),
    ("category_expansion_proposals", ("created_at",)),
    ("data_partners", ("partner_name",)),
    ("data_partners", ("partner_type",)),
    ("data_partners", ("status",)),
    ("data_partners", ("contact_reference",)),
    ("data_partners", ("privacy_review_status",)),
    ("data_partners", ("commercial_terms_status",)),
    ("data_partners", ("idempotency_key",)),
    ("data_partners", ("created_at",)),
    ("data_import_batches", ("partner_id",)),
    ("data_import_batches", ("source_reference",)),
    ("data_import_batches", ("status",)),
    ("data_import_batches", ("idempotency_key",)),
    ("data_import_batches", ("received_at",)),
    ("enterprise_accounts", ("organization_name",)),
    ("enterprise_accounts", ("contact_reference",)),
    ("enterprise_accounts", ("tier",)),
    ("enterprise_accounts", ("status",)),
    ("enterprise_accounts", ("currency",)),
    ("enterprise_accounts", ("idempotency_key",)),
    ("enterprise_accounts", ("created_at",)),
    ("demand_intelligence_snapshots", ("segment",)),
    ("demand_intelligence_snapshots", ("category_slug",)),
    ("demand_intelligence_snapshots", ("idempotency_key",)),
    ("demand_intelligence_snapshots", ("captured_at",)),
    ("ai_profitability_evaluations", ("use_case",)),
    ("ai_profitability_evaluations", ("status",)),
    ("ai_profitability_evaluations", ("decision",)),
    ("ai_profitability_evaluations", ("idempotency_key",)),
    ("ai_profitability_evaluations", ("evaluated_at",)),
)


def upgrade() -> None:
    op.create_table(
        "category_expansion_proposals",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("category_slug", sa.String(length=120), nullable=False),
        sa.Column("category_name", sa.String(length=180), nullable=False),
        sa.Column("parent_category_slug", sa.String(length=120), nullable=True),
        sa.Column("proposed_by_reference", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("priority", sa.String(length=40), nullable=False),
        sa.Column("market_signal_score", sa.Numeric(8, 2), nullable=False),
        sa.Column("expected_monthly_revenue", sa.Numeric(12, 2), nullable=False),
        sa.Column("expected_monthly_cost", sa.Numeric(12, 2), nullable=False),
        sa.Column("evidence", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "idempotency_key", name="uq_category_expansion_proposals_idempotency_key"
        ),
    )
    op.create_table(
        "data_partners",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("partner_name", sa.String(length=180), nullable=False),
        sa.Column("partner_type", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("contact_reference", sa.String(length=180), nullable=False),
        sa.Column("allowed_use_cases", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("data_scope", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("privacy_review_status", sa.String(length=60), nullable=False),
        sa.Column("commercial_terms_status", sa.String(length=60), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_data_partners_idempotency_key"),
    )
    op.create_table(
        "enterprise_accounts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("organization_name", sa.String(length=180), nullable=False),
        sa.Column("contact_reference", sa.String(length=180), nullable=False),
        sa.Column("tier", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("seats", sa.Integer(), nullable=False),
        sa.Column("monthly_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("entitlements", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_enterprise_accounts_idempotency_key"),
    )
    op.create_table(
        "demand_intelligence_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("segment", sa.String(length=120), nullable=False),
        sa.Column("category_slug", sa.String(length=120), nullable=False),
        sa.Column("demand_count", sa.Integer(), nullable=False),
        sa.Column("matched_supply_count", sa.Integer(), nullable=False),
        sa.Column("liquidity_score", sa.Numeric(8, 2), nullable=False),
        sa.Column("unmet_demand_score", sa.Numeric(8, 2), nullable=False),
        sa.Column("estimated_monthly_revenue", sa.Numeric(12, 2), nullable=False),
        sa.Column("recommendation", sa.Text(), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "idempotency_key", name="uq_demand_intelligence_snapshots_idempotency_key"
        ),
    )
    op.create_table(
        "ai_profitability_evaluations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("use_case", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("expected_monthly_revenue", sa.Numeric(12, 2), nullable=False),
        sa.Column("expected_monthly_cost", sa.Numeric(12, 2), nullable=False),
        sa.Column("gross_margin_delta", sa.Numeric(12, 2), nullable=False),
        sa.Column("payback_days", sa.Integer(), nullable=False),
        sa.Column("guardrail_policy", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("decision", sa.String(length=60), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("evaluated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "idempotency_key", name="uq_ai_profitability_evaluations_idempotency_key"
        ),
    )
    op.create_table(
        "data_import_batches",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("partner_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_reference", sa.String(length=240), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("record_count", sa.Integer(), nullable=False),
        sa.Column("accepted_count", sa.Integer(), nullable=False),
        sa.Column("rejected_count", sa.Integer(), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["partner_id"], ["data_partners.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_data_import_batches_idempotency_key"),
    )

    for table_name, columns in INDEXES:
        op.create_index(f"ix_{table_name}_{'_'.join(columns)}", table_name, list(columns))


def downgrade() -> None:
    for table_name, columns in reversed(INDEXES):
        op.drop_index(f"ix_{table_name}_{'_'.join(columns)}", table_name=table_name)

    op.drop_table("data_import_batches")
    op.drop_table("ai_profitability_evaluations")
    op.drop_table("demand_intelligence_snapshots")
    op.drop_table("enterprise_accounts")
    op.drop_table("data_partners")
    op.drop_table("category_expansion_proposals")
