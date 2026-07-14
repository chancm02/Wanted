"""Add discovery interaction and activity tables.

Revision ID: 0004_discovery_activity
Revises: 0003_universal_wants
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004_discovery_activity"
down_revision: str | None = "0003_universal_wants"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "want_follows",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("notification_level", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("want_id", "client_reference", name="uq_want_follows_want_client"),
    )
    op.create_index("ix_want_follows_account_id", "want_follows", ["account_id"])
    op.create_index("ix_want_follows_client_reference", "want_follows", ["client_reference"])
    op.create_index("ix_want_follows_want_id", "want_follows", ["want_id"])

    op.create_table(
        "saved_wants",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("collection_label", sa.String(length=80), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("want_id", "client_reference", name="uq_saved_wants_want_client"),
    )
    op.create_index("ix_saved_wants_account_id", "saved_wants", ["account_id"])
    op.create_index("ix_saved_wants_client_reference", "saved_wants", ["client_reference"])
    op.create_index("ix_saved_wants_want_id", "saved_wants", ["want_id"])

    op.create_table(
        "want_activity_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("actor_account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("summary", sa.String(length=240), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["actor_account_id"], ["accounts.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_want_activity_events_actor_account_id", "want_activity_events", ["actor_account_id"]
    )
    op.create_index("ix_want_activity_events_created_at", "want_activity_events", ["created_at"])
    op.create_index("ix_want_activity_events_event_type", "want_activity_events", ["event_type"])
    op.create_index("ix_want_activity_events_want_id", "want_activity_events", ["want_id"])


def downgrade() -> None:
    op.drop_index("ix_want_activity_events_want_id", table_name="want_activity_events")
    op.drop_index("ix_want_activity_events_event_type", table_name="want_activity_events")
    op.drop_index("ix_want_activity_events_created_at", table_name="want_activity_events")
    op.drop_index("ix_want_activity_events_actor_account_id", table_name="want_activity_events")
    op.drop_table("want_activity_events")

    op.drop_index("ix_saved_wants_want_id", table_name="saved_wants")
    op.drop_index("ix_saved_wants_client_reference", table_name="saved_wants")
    op.drop_index("ix_saved_wants_account_id", table_name="saved_wants")
    op.drop_table("saved_wants")

    op.drop_index("ix_want_follows_want_id", table_name="want_follows")
    op.drop_index("ix_want_follows_client_reference", table_name="want_follows")
    op.drop_index("ix_want_follows_account_id", table_name="want_follows")
    op.drop_table("want_follows")
