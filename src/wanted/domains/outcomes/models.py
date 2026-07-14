from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class OutcomeRecord(Base):
    __tablename__ = "outcome_records"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_outcome_records_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    winning_match_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("match_submissions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    winning_offer_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("offer_submissions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="fulfilled", index=True)
    final_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD", index=True)
    selected_result_type: Mapped[str] = mapped_column(String(40), nullable=False, default="manual")
    selected_result_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True), nullable=True, index=True
    )
    satisfaction_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    review_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    fulfillment_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    recorded_by_client_reference: Mapped[str] = mapped_column(String(120), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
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


class OutcomeAttribution(Base):
    __tablename__ = "outcome_attributions"
    __table_args__ = (
        UniqueConstraint(
            "outcome_id",
            "participant_role",
            "participant_reference",
            name="uq_outcome_attributions_outcome_participant",
        ),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    outcome_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("outcome_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    participant_role: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    participant_reference: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    attribution_type: Mapped[str] = mapped_column(String(60), nullable=False, default="selected")
    weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=Decimal("1.00"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
