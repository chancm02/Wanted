"""Add operations trust communication and economics tables.

Revision ID: 0010_operations_trust_economics
Revises: 0009_monetization_growth
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0010_operations_trust_economics"
down_revision: str | None = "0009_monetization_growth"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

INDEXES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("conversations", ("resource_reference",)),
    ("conversations", ("created_by_reference",)),
    ("conversations", ("status",)),
    ("conversations", ("trust_state",)),
    ("conversations", ("idempotency_key",)),
    ("conversations", ("last_message_at",)),
    ("conversations", ("created_at",)),
    ("conversation_messages", ("conversation_id",)),
    ("conversation_messages", ("sender_reference",)),
    ("conversation_messages", ("moderation_status",)),
    ("conversation_messages", ("created_at",)),
    ("notifications", ("client_reference",)),
    ("notifications", ("channel",)),
    ("notifications", ("event_type",)),
    ("notifications", ("resource_type",)),
    ("notifications", ("resource_reference",)),
    ("notifications", ("status",)),
    ("notifications", ("idempotency_key",)),
    ("notifications", ("created_at",)),
    ("notification_preferences", ("client_reference",)),
    ("notification_preferences", ("created_at",)),
    ("moderation_reports", ("reporter_reference",)),
    ("moderation_reports", ("target_type",)),
    ("moderation_reports", ("target_reference",)),
    ("moderation_reports", ("reason",)),
    ("moderation_reports", ("status",)),
    ("moderation_reports", ("priority",)),
    ("moderation_reports", ("idempotency_key",)),
    ("moderation_reports", ("created_at",)),
    ("moderation_actions", ("report_id",)),
    ("moderation_actions", ("moderator_reference",)),
    ("moderation_actions", ("action_type",)),
    ("moderation_actions", ("target_type",)),
    ("moderation_actions", ("target_reference",)),
    ("moderation_actions", ("idempotency_key",)),
    ("moderation_actions", ("created_at",)),
    ("trust_disputes", ("claimant_reference",)),
    ("trust_disputes", ("counterparty_reference",)),
    ("trust_disputes", ("resource_type",)),
    ("trust_disputes", ("resource_reference",)),
    ("trust_disputes", ("reason",)),
    ("trust_disputes", ("status",)),
    ("trust_disputes", ("priority",)),
    ("trust_disputes", ("outcome",)),
    ("trust_disputes", ("idempotency_key",)),
    ("trust_disputes", ("opened_at",)),
    ("verification_checks", ("subject_type",)),
    ("verification_checks", ("subject_reference",)),
    ("verification_checks", ("verification_type",)),
    ("verification_checks", ("requested_by_reference",)),
    ("verification_checks", ("status",)),
    ("verification_checks", ("reviewer_reference",)),
    ("verification_checks", ("idempotency_key",)),
    ("verification_checks", ("created_at",)),
    ("admin_actions", ("actor_reference",)),
    ("admin_actions", ("action_type",)),
    ("admin_actions", ("target_type",)),
    ("admin_actions", ("target_reference",)),
    ("admin_actions", ("status",)),
    ("admin_actions", ("idempotency_key",)),
    ("admin_actions", ("created_at",)),
    ("economics_snapshots", ("period_end",)),
    ("economics_snapshots", ("currency",)),
    ("economics_snapshots", ("idempotency_key",)),
    ("economics_snapshots", ("created_at",)),
)


def upgrade() -> None:
    op.create_table(
        "conversations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("subject", sa.String(length=180), nullable=False),
        sa.Column("resource_type", sa.String(length=80), nullable=False),
        sa.Column("resource_reference", sa.String(length=180), nullable=True),
        sa.Column("created_by_reference", sa.String(length=120), nullable=False),
        sa.Column("created_by_role", sa.String(length=60), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column(
            "participant_references", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("trust_state", sa.String(length=60), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("last_message_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_conversations_idempotency_key"),
    )
    op.create_table(
        "conversation_messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("conversation_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("sender_reference", sa.String(length=120), nullable=False),
        sa.Column("sender_role", sa.String(length=60), nullable=False),
        sa.Column("message_type", sa.String(length=60), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("visibility", sa.String(length=60), nullable=False),
        sa.Column("moderation_status", sa.String(length=60), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["conversation_id"], ["conversations.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "notifications",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("participant_role", sa.String(length=60), nullable=False),
        sa.Column("channel", sa.String(length=40), nullable=False),
        sa.Column("event_type", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("resource_type", sa.String(length=80), nullable=True),
        sa.Column("resource_reference", sa.String(length=180), nullable=True),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_notifications_idempotency_key"),
    )
    op.create_table(
        "notification_preferences",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("channel", sa.String(length=40), nullable=False),
        sa.Column("event_type", sa.String(length=120), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("frequency", sa.String(length=40), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "client_reference",
            "channel",
            "event_type",
            name="uq_notification_preferences_client_channel_event",
        ),
    )
    op.create_table(
        "moderation_reports",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reporter_reference", sa.String(length=120), nullable=False),
        sa.Column("reporter_role", sa.String(length=60), nullable=False),
        sa.Column("target_type", sa.String(length=80), nullable=False),
        sa.Column("target_reference", sa.String(length=180), nullable=False),
        sa.Column("reason", sa.String(length=120), nullable=False),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("priority", sa.String(length=40), nullable=False),
        sa.Column("queue", sa.String(length=80), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_moderation_reports_idempotency_key"),
    )
    op.create_table(
        "moderation_actions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("report_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("moderator_reference", sa.String(length=120), nullable=False),
        sa.Column("action_type", sa.String(length=80), nullable=False),
        sa.Column("target_type", sa.String(length=80), nullable=False),
        sa.Column("target_reference", sa.String(length=180), nullable=False),
        sa.Column("decision", sa.String(length=120), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("visibility", sa.String(length=60), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["report_id"], ["moderation_reports.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_moderation_actions_idempotency_key"),
    )
    op.create_table(
        "trust_disputes",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("claimant_reference", sa.String(length=120), nullable=False),
        sa.Column("claimant_role", sa.String(length=60), nullable=False),
        sa.Column("counterparty_reference", sa.String(length=120), nullable=True),
        sa.Column("counterparty_role", sa.String(length=60), nullable=True),
        sa.Column("resource_type", sa.String(length=80), nullable=False),
        sa.Column("resource_reference", sa.String(length=180), nullable=False),
        sa.Column("reason", sa.String(length=120), nullable=False),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("priority", sa.String(length=40), nullable=False),
        sa.Column("resolution", sa.Text(), nullable=True),
        sa.Column("outcome", sa.String(length=80), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_trust_disputes_idempotency_key"),
    )
    op.create_table(
        "verification_checks",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("subject_type", sa.String(length=80), nullable=False),
        sa.Column("subject_reference", sa.String(length=180), nullable=False),
        sa.Column("verification_type", sa.String(length=80), nullable=False),
        sa.Column("requested_by_reference", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("reviewer_reference", sa.String(length=120), nullable=True),
        sa.Column("evidence", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("risk_flags", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_verification_checks_idempotency_key"),
    )
    op.create_table(
        "admin_actions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("actor_reference", sa.String(length=120), nullable=False),
        sa.Column("action_type", sa.String(length=80), nullable=False),
        sa.Column("target_type", sa.String(length=80), nullable=False),
        sa.Column("target_reference", sa.String(length=180), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_admin_actions_idempotency_key"),
    )
    op.create_table(
        "economics_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("revenue_intent", sa.Numeric(12, 2), nullable=False),
        sa.Column("monthly_recurring_revenue", sa.Numeric(12, 2), nullable=False),
        sa.Column("variable_costs", sa.Numeric(12, 2), nullable=False),
        sa.Column("fixed_costs", sa.Numeric(12, 2), nullable=False),
        sa.Column("gross_profit", sa.Numeric(12, 2), nullable=False),
        sa.Column("gross_margin_percent", sa.Numeric(8, 2), nullable=False),
        sa.Column("contribution_margin_percent", sa.Numeric(8, 2), nullable=False),
        sa.Column("expected_next_month_operating_costs", sa.Numeric(12, 2), nullable=False),
        sa.Column("operating_cost_coverage_ratio", sa.Numeric(8, 2), nullable=False),
        sa.Column("operating_target_met", sa.Boolean(), nullable=False),
        sa.Column("active_wants", sa.Integer(), nullable=False),
        sa.Column("fulfilled_wants", sa.Integer(), nullable=False),
        sa.Column("active_seekers", sa.Integer(), nullable=False),
        sa.Column("active_finders", sa.Integer(), nullable=False),
        sa.Column("active_providers", sa.Integer(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_economics_snapshots_idempotency_key"),
    )

    for table_name, columns in INDEXES:
        op.create_index(f"ix_{table_name}_{'_'.join(columns)}", table_name, list(columns))


def downgrade() -> None:
    for table_name, columns in reversed(INDEXES):
        op.drop_index(f"ix_{table_name}_{'_'.join(columns)}", table_name=table_name)

    op.drop_table("economics_snapshots")
    op.drop_table("admin_actions")
    op.drop_table("verification_checks")
    op.drop_table("trust_disputes")
    op.drop_table("moderation_actions")
    op.drop_table("moderation_reports")
    op.drop_table("notification_preferences")
    op.drop_table("notifications")
    op.drop_table("conversation_messages")
    op.drop_table("conversations")
