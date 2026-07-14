from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class Bounty(Base):
    __tablename__ = "bounties"
    __table_args__ = (UniqueConstraint("idempotency_key", name="uq_bounties_idempotency_key"),)

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sponsor_account_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="funding_pending")
    bounty_type: Mapped[str] = mapped_column(String(60), nullable=False, default="best_match")
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD", index=True)
    platform_fee_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    finder_reward_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    terms_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    acceptance_criteria: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    funding_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="intent_created", index=True
    )
    ledger_transaction_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True), nullable=True, index=True
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class BountyAward(Base):
    __tablename__ = "bounty_awards"
    __table_args__ = (UniqueConstraint("idempotency_key", name="uq_bounty_awards_idempotency_key"),)

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    bounty_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("bounties.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    match_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("match_submissions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    finder_client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="awarded", index=True)
    award_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD", index=True)
    decision_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    ledger_transaction_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True), nullable=True, index=True
    )
    awarded_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class PayoutIntent(Base):
    __tablename__ = "payout_intents"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_payout_intents_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    bounty_award_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("bounty_awards.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    recipient_role: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    recipient_reference: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD", index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="queued", index=True)
    payout_provider: Mapped[str] = mapped_column(String(80), nullable=False, default="manual")
    external_reference: Mapped[str | None] = mapped_column(String(180), nullable=True)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False)
    payout_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata",
        JSONB,
        nullable=False,
        default=dict,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )
