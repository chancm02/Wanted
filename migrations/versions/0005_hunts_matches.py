"""Add hunts, finder participation, and match submissions.

Revision ID: 0005_hunts_matches
Revises: 0004_discovery_activity
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0005_hunts_matches"
down_revision: str | None = "0004_discovery_activity"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "hunts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("visibility", sa.String(length=40), nullable=False),
        sa.Column("coverage_status", sa.String(length=60), nullable=False),
        sa.Column("coverage_summary", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("finder_slots", sa.Integer(), nullable=True),
        sa.Column("deadline", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("want_id", name="uq_hunts_want_id"),
    )
    op.create_index("ix_hunts_created_at", "hunts", ["created_at"])
    op.create_index("ix_hunts_status", "hunts", ["status"])
    op.create_index("ix_hunts_visibility", "hunts", ["visibility"])
    op.create_index("ix_hunts_want_id", "hunts", ["want_id"])

    op.create_table(
        "hunt_participants",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("hunt_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("participant_role", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("joined_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_activity_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["hunt_id"], ["hunts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("hunt_id", "client_reference", name="uq_hunt_participants_hunt_client"),
    )
    op.create_index("ix_hunt_participants_account_id", "hunt_participants", ["account_id"])
    op.create_index(
        "ix_hunt_participants_client_reference", "hunt_participants", ["client_reference"]
    )
    op.create_index("ix_hunt_participants_hunt_id", "hunt_participants", ["hunt_id"])
    op.create_index("ix_hunt_participants_status", "hunt_participants", ["status"])

    op.create_table(
        "match_submissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("hunt_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("submitter_account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("source_url", sa.String(length=1000), nullable=True),
        sa.Column("source_name", sa.String(length=180), nullable=True),
        sa.Column("candidate_title", sa.String(length=220), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("location_label", sa.String(length=180), nullable=True),
        sa.Column("structured_attributes", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("evidence", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("freshness_status", sa.String(length=60), nullable=False),
        sa.Column("verification_status", sa.String(length=60), nullable=False),
        sa.Column("moderation_status", sa.String(length=60), nullable=False),
        sa.Column("duplicate_key", sa.String(length=260), nullable=True),
        sa.Column("duplicate_of_match_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("duplicate_status", sa.String(length=60), nullable=False),
        sa.Column("seeker_status", sa.String(length=60), nullable=False),
        sa.Column("winner_status", sa.String(length=60), nullable=False),
        sa.Column("fit_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("evaluation_status", sa.String(length=60), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["duplicate_of_match_id"], ["match_submissions.id"], ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(["hunt_id"], ["hunts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["submitter_account_id"], ["accounts.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_match_submissions_client_reference", "match_submissions", ["client_reference"]
    )
    op.create_index("ix_match_submissions_created_at", "match_submissions", ["created_at"])
    op.create_index("ix_match_submissions_duplicate_key", "match_submissions", ["duplicate_key"])
    op.create_index(
        "ix_match_submissions_duplicate_of_match_id",
        "match_submissions",
        ["duplicate_of_match_id"],
    )
    op.create_index("ix_match_submissions_hunt_id", "match_submissions", ["hunt_id"])
    op.create_index(
        "ix_match_submissions_submitter_account_id", "match_submissions", ["submitter_account_id"]
    )
    op.create_index("ix_match_submissions_want_id", "match_submissions", ["want_id"])

    op.create_table(
        "match_requirement_evaluations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("match_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_requirement_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("field_key", sa.String(length=120), nullable=False),
        sa.Column("result", sa.String(length=60), nullable=False),
        sa.Column("explanation", sa.String(length=240), nullable=False),
        sa.Column("desired_value", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("matched_value", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["match_id"], ["match_submissions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["want_requirement_id"], ["want_requirements.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "match_id",
            "want_requirement_id",
            name="uq_match_requirement_evaluations_match_requirement",
        ),
    )
    op.create_index(
        "ix_match_requirement_evaluations_match_id", "match_requirement_evaluations", ["match_id"]
    )
    op.create_index(
        "ix_match_requirement_evaluations_result", "match_requirement_evaluations", ["result"]
    )
    op.create_index(
        "ix_match_requirement_evaluations_want_requirement_id",
        "match_requirement_evaluations",
        ["want_requirement_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_match_requirement_evaluations_want_requirement_id",
        table_name="match_requirement_evaluations",
    )
    op.drop_index(
        "ix_match_requirement_evaluations_result", table_name="match_requirement_evaluations"
    )
    op.drop_index(
        "ix_match_requirement_evaluations_match_id", table_name="match_requirement_evaluations"
    )
    op.drop_table("match_requirement_evaluations")

    op.drop_index("ix_match_submissions_want_id", table_name="match_submissions")
    op.drop_index("ix_match_submissions_submitter_account_id", table_name="match_submissions")
    op.drop_index("ix_match_submissions_hunt_id", table_name="match_submissions")
    op.drop_index("ix_match_submissions_duplicate_of_match_id", table_name="match_submissions")
    op.drop_index("ix_match_submissions_duplicate_key", table_name="match_submissions")
    op.drop_index("ix_match_submissions_created_at", table_name="match_submissions")
    op.drop_index("ix_match_submissions_client_reference", table_name="match_submissions")
    op.drop_table("match_submissions")

    op.drop_index("ix_hunt_participants_status", table_name="hunt_participants")
    op.drop_index("ix_hunt_participants_hunt_id", table_name="hunt_participants")
    op.drop_index("ix_hunt_participants_client_reference", table_name="hunt_participants")
    op.drop_index("ix_hunt_participants_account_id", table_name="hunt_participants")
    op.drop_table("hunt_participants")

    op.drop_index("ix_hunts_want_id", table_name="hunts")
    op.drop_index("ix_hunts_visibility", table_name="hunts")
    op.drop_index("ix_hunts_status", table_name="hunts")
    op.drop_index("ix_hunts_created_at", table_name="hunts")
    op.drop_table("hunts")
