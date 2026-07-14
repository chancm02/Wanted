"""Add bounties, ledger, reputation, and outcomes.

Revision ID: 0008_bounties_ledger_outcomes
Revises: 0007_demand_aggregation
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0008_bounties_ledger_outcomes"
down_revision: str | None = "0007_demand_aggregation"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

INDEXES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("ledger_accounts", ("owner_type",)),
    ("ledger_accounts", ("owner_reference",)),
    ("ledger_accounts", ("account_type",)),
    ("ledger_accounts", ("currency",)),
    ("ledger_accounts", ("status",)),
    ("ledger_accounts", ("created_at",)),
    ("ledger_balances", ("currency",)),
    ("ledger_entries", ("ledger_account_id",)),
    ("ledger_entries", ("transaction_id",)),
    ("ledger_entries", ("direction",)),
    ("ledger_entries", ("currency",)),
    ("ledger_entries", ("entry_type",)),
    ("ledger_entries", ("source_type",)),
    ("ledger_entries", ("source_id",)),
    ("ledger_entries", ("created_at",)),
    ("bounties", ("want_id",)),
    ("bounties", ("sponsor_account_id",)),
    ("bounties", ("client_reference",)),
    ("bounties", ("currency",)),
    ("bounties", ("funding_status",)),
    ("bounties", ("ledger_transaction_id",)),
    ("bounties", ("created_at",)),
    ("bounty_awards", ("bounty_id",)),
    ("bounty_awards", ("match_id",)),
    ("bounty_awards", ("finder_client_reference",)),
    ("bounty_awards", ("status",)),
    ("bounty_awards", ("currency",)),
    ("bounty_awards", ("ledger_transaction_id",)),
    ("bounty_awards", ("awarded_at",)),
    ("bounty_awards", ("created_at",)),
    ("payout_intents", ("bounty_award_id",)),
    ("payout_intents", ("recipient_role",)),
    ("payout_intents", ("recipient_reference",)),
    ("payout_intents", ("currency",)),
    ("payout_intents", ("status",)),
    ("payout_intents", ("created_at",)),
    ("reputation_events", ("subject_role",)),
    ("reputation_events", ("subject_reference",)),
    ("reputation_events", ("category_id",)),
    ("reputation_events", ("want_id",)),
    ("reputation_events", ("event_type",)),
    ("reputation_events", ("source_type",)),
    ("reputation_events", ("source_id",)),
    ("reputation_events", ("created_at",)),
    ("reputation_projections", ("subject_role",)),
    ("reputation_projections", ("subject_reference",)),
    ("reputation_projections", ("category_id",)),
    ("outcome_records", ("want_id",)),
    ("outcome_records", ("winning_match_id",)),
    ("outcome_records", ("winning_offer_id",)),
    ("outcome_records", ("status",)),
    ("outcome_records", ("currency",)),
    ("outcome_records", ("selected_result_id",)),
    ("outcome_records", ("recorded_at",)),
    ("outcome_records", ("created_at",)),
    ("outcome_attributions", ("outcome_id",)),
    ("outcome_attributions", ("participant_role",)),
    ("outcome_attributions", ("participant_reference",)),
)


def upgrade() -> None:
    op.create_table(
        "ledger_accounts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("owner_type", sa.String(length=60), nullable=False),
        sa.Column("owner_reference", sa.String(length=180), nullable=False),
        sa.Column("account_type", sa.String(length=60), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "owner_type",
            "owner_reference",
            "account_type",
            "currency",
            name="uq_ledger_accounts_owner_account_currency",
        ),
    )

    op.create_table(
        "bounties",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("sponsor_account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("bounty_type", sa.String(length=60), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("platform_fee_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("finder_reward_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("terms_summary", sa.Text(), nullable=True),
        sa.Column("acceptance_criteria", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("funding_status", sa.String(length=60), nullable=False),
        sa.Column("ledger_transaction_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["sponsor_account_id"], ["accounts.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_bounties_idempotency_key"),
    )

    op.create_table(
        "reputation_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("subject_role", sa.String(length=60), nullable=False),
        sa.Column("subject_reference", sa.String(length=180), nullable=False),
        sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("score_delta", sa.Numeric(8, 2), nullable=False),
        sa.Column("weight", sa.Numeric(5, 2), nullable=False),
        sa.Column("context", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("source_type", sa.String(length=80), nullable=False),
        sa.Column("source_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "reputation_projections",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("subject_role", sa.String(length=60), nullable=False),
        sa.Column("subject_reference", sa.String(length=180), nullable=False),
        sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("reputation_score", sa.Numeric(10, 2), nullable=False),
        sa.Column("event_count", sa.Integer(), nullable=False),
        sa.Column("positive_events", sa.Integer(), nullable=False),
        sa.Column("negative_events", sa.Integer(), nullable=False),
        sa.Column("last_event_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "subject_role",
            "subject_reference",
            "category_id",
            name="uq_reputation_projections_subject_category",
        ),
    )

    op.create_table(
        "outcome_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("winning_match_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("winning_offer_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("final_price", sa.Numeric(12, 2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("selected_result_type", sa.String(length=40), nullable=False),
        sa.Column("selected_result_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("satisfaction_score", sa.Integer(), nullable=True),
        sa.Column("review_summary", sa.Text(), nullable=True),
        sa.Column("fulfillment_notes", sa.Text(), nullable=True),
        sa.Column("recorded_by_client_reference", sa.String(length=120), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["winning_match_id"], ["match_submissions.id"], ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(
            ["winning_offer_id"], ["offer_submissions.id"], ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_outcome_records_idempotency_key"),
    )

    op.create_table(
        "ledger_balances",
        sa.Column("ledger_account_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("posted_debits", sa.Numeric(12, 2), nullable=False),
        sa.Column("posted_credits", sa.Numeric(12, 2), nullable=False),
        sa.Column("available_balance", sa.Numeric(12, 2), nullable=False),
        sa.Column("pending_balance", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["ledger_account_id"], ["ledger_accounts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("ledger_account_id"),
    )

    op.create_table(
        "ledger_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("ledger_account_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("transaction_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("direction", sa.String(length=20), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("entry_type", sa.String(length=80), nullable=False),
        sa.Column("source_type", sa.String(length=80), nullable=False),
        sa.Column("source_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=True),
        sa.Column("description", sa.String(length=240), nullable=True),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("effective_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["ledger_account_id"], ["ledger_accounts.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_ledger_entries_idempotency_key"),
    )

    op.create_table(
        "bounty_awards",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("bounty_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("match_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("finder_client_reference", sa.String(length=120), nullable=False),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("award_amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("decision_reason", sa.Text(), nullable=True),
        sa.Column("ledger_transaction_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("awarded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["bounty_id"], ["bounties.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["match_id"], ["match_submissions.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_bounty_awards_idempotency_key"),
    )

    op.create_table(
        "payout_intents",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("bounty_award_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("recipient_role", sa.String(length=60), nullable=False),
        sa.Column("recipient_reference", sa.String(length=180), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", sa.String(length=60), nullable=False),
        sa.Column("payout_provider", sa.String(length=80), nullable=False),
        sa.Column("external_reference", sa.String(length=180), nullable=True),
        sa.Column("idempotency_key", sa.String(length=180), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["bounty_award_id"], ["bounty_awards.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key", name="uq_payout_intents_idempotency_key"),
    )

    op.create_table(
        "outcome_attributions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("outcome_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("participant_role", sa.String(length=60), nullable=False),
        sa.Column("participant_reference", sa.String(length=180), nullable=False),
        sa.Column("attribution_type", sa.String(length=60), nullable=False),
        sa.Column("weight", sa.Numeric(5, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["outcome_id"], ["outcome_records.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "outcome_id",
            "participant_role",
            "participant_reference",
            name="uq_outcome_attributions_outcome_participant",
        ),
    )

    for table_name, columns in INDEXES:
        op.create_index(f"ix_{table_name}_{'_'.join(columns)}", table_name, list(columns))


def downgrade() -> None:
    for table_name, columns in reversed(INDEXES):
        op.drop_index(f"ix_{table_name}_{'_'.join(columns)}", table_name=table_name)

    op.drop_table("outcome_attributions")
    op.drop_table("payout_intents")
    op.drop_table("bounty_awards")
    op.drop_table("ledger_entries")
    op.drop_table("ledger_balances")
    op.drop_table("outcome_records")
    op.drop_table("reputation_projections")
    op.drop_table("reputation_events")
    op.drop_table("bounties")
    op.drop_table("ledger_accounts")
