"""Add production hardening and beta readiness tables.

Revision ID: 0011_production_hardening_beta
Revises: 0010_operations_trust_economics
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0011_production_hardening_beta"
down_revision: str | None = "0010_operations_trust_economics"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

INDEXES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("analytics_events", ("event_name",)),
    ("analytics_events", ("actor_reference",)),
    ("analytics_events", ("actor_role",)),
    ("analytics_events", ("resource_type",)),
    ("analytics_events", ("resource_reference",)),
    ("analytics_events", ("source",)),
    ("analytics_events", ("session_reference",)),
    ("analytics_events", ("idempotency_key",)),
    ("analytics_events", ("occurred_at",)),
    ("analytics_events", ("created_at",)),
    ("beta_invites", ("email",)),
    ("beta_invites", ("participant_role",)),
    ("beta_invites", ("invite_code",)),
    ("beta_invites", ("status",)),
    ("beta_invites", ("invited_by_reference",)),
    ("beta_invites", ("idempotency_key",)),
    ("beta_invites", ("created_at",)),
    ("beta_access_events", ("invite_id",)),
    ("beta_access_events", ("client_reference",)),
    ("beta_access_events", ("email",)),
    ("beta_access_events", ("event_type",)),
    ("beta_access_events", ("decision",)),
    ("beta_access_events", ("idempotency_key",)),
    ("beta_access_events", ("occurred_at",)),
    ("backup_restore_drills", ("environment",)),
    ("backup_restore_drills", ("backup_reference",)),
    ("backup_restore_drills", ("status",)),
    ("backup_restore_drills", ("restore_status",)),
    ("backup_restore_drills", ("verified_by_reference",)),
    ("backup_restore_drills", ("idempotency_key",)),
    ("backup_restore_drills", ("created_at",)),
    ("observability_signals", ("service",)),
    ("observability_signals", ("signal_type",)),
    ("observability_signals", ("severity",)),
    ("observability_signals", ("status",)),
    ("observability_signals", ("fingerprint",)),
    ("observability_signals", ("idempotency_key",)),
    ("observability_signals", ("occurred_at",)),
    ("performance_budgets", ("surface",)),
    ("performance_budgets", ("route",)),
    ("performance_budgets", ("metric",)),
    ("performance_budgets", ("status",)),
    ("performance_budgets", ("checked_by_reference",)),
    ("performance_budgets", ("idempotency_key",)),
    ("performance_budgets", ("checked_at",)),
    ("operational_readiness_checks", ("check_area",)),
    ("operational_readiness_checks", ("check_name",)),
    ("operational_readiness_checks", ("status",)),
    ("operational_readiness_checks", ("severity",)),
    ("operational_readiness_checks", ("owner_reference",)),
    ("operational_readiness_checks", ("idempotency_key",)),
    ("operational_readiness_checks", ("created_at",)),
)


def upgrade() -> None:
    op.create_table(
        "analytics_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("event_name", sa.String(length=120), nullable=False),
        sa.Column("actor_reference", sa.String(length=120), nullable=True),
        sa.Column("actor_role", sa.String(length=60), nullable=True),
        sa.Column("resource_type", sa.String(length=80), nullable=True),
        sa.Column("resource_reference", sa.String(length=180), nullable=True),
        sa.Column("source", sa.String(length=80), nullable=False),
        sa.Column("session_reference", sa.String(length=180), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("properties", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_analytics_events_idempotency_key"),
    )
    op.create_table(
        "beta_invites",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("participant_role", sa.String(length=60), nullable=False),
        sa.Column("invite_code", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("invited_by_reference", sa.String(length=120), nullable=False),
        sa.Column("max_uses", sa.Integer(), nullable=False),
        sa.Column("use_count", sa.Integer(), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("invite_code", name="uq_beta_invites_invite_code"),
        sa.UniqueConstraint("idempotency_key", name="uq_beta_invites_idempotency_key"),
    )
    op.create_table(
        "beta_access_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("invite_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=True),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("decision", sa.String(length=60), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["invite_id"], ["beta_invites.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_beta_access_events_idempotency_key"),
    )
    op.create_table(
        "backup_restore_drills",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("environment", sa.String(length=80), nullable=False),
        sa.Column("backup_reference", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("restore_status", sa.String(length=60), nullable=False),
        sa.Column("rpo_minutes", sa.Integer(), nullable=False),
        sa.Column("rto_minutes", sa.Integer(), nullable=False),
        sa.Column("verified_by_reference", sa.String(length=120), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_backup_restore_drills_idempotency_key"),
    )
    op.create_table(
        "observability_signals",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("service", sa.String(length=80), nullable=False),
        sa.Column("signal_type", sa.String(length=80), nullable=False),
        sa.Column("severity", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("summary", sa.String(length=240), nullable=False),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("fingerprint", sa.String(length=180), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_observability_signals_idempotency_key"),
    )
    op.create_table(
        "performance_budgets",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("surface", sa.String(length=120), nullable=False),
        sa.Column("route", sa.String(length=180), nullable=False),
        sa.Column("metric", sa.String(length=80), nullable=False),
        sa.Column("budget_value", sa.Numeric(12, 2), nullable=False),
        sa.Column("measured_value", sa.Numeric(12, 2), nullable=False),
        sa.Column("unit", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("checked_by_reference", sa.String(length=120), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_performance_budgets_idempotency_key"),
    )
    op.create_table(
        "operational_readiness_checks",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("check_area", sa.String(length=80), nullable=False),
        sa.Column("check_name", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("severity", sa.String(length=40), nullable=False),
        sa.Column("owner_reference", sa.String(length=120), nullable=False),
        sa.Column("evidence", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "idempotency_key", name="uq_operational_readiness_checks_idempotency_key"
        ),
    )

    for table_name, columns in INDEXES:
        op.create_index(f"ix_{table_name}_{'_'.join(columns)}", table_name, list(columns))


def downgrade() -> None:
    for table_name, columns in reversed(INDEXES):
        op.drop_index(f"ix_{table_name}_{'_'.join(columns)}", table_name=table_name)

    op.drop_table("operational_readiness_checks")
    op.drop_table("performance_budgets")
    op.drop_table("observability_signals")
    op.drop_table("backup_restore_drills")
    op.drop_table("beta_access_events")
    op.drop_table("beta_invites")
    op.drop_table("analytics_events")
