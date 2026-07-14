from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class ReputationEvent(Base):
    __tablename__ = "reputation_events"

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    subject_role: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    subject_reference: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    category_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    want_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    event_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    score_delta: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=Decimal("1.00"))
    context: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    source_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    source_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )


class ReputationProjection(Base):
    __tablename__ = "reputation_projections"
    __table_args__ = (
        UniqueConstraint(
            "subject_role",
            "subject_reference",
            "category_id",
            name="uq_reputation_projections_subject_category",
        ),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    subject_role: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    subject_reference: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    category_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    reputation_score: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=Decimal("0.00")
    )
    event_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    positive_events: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    negative_events: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_event_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )
