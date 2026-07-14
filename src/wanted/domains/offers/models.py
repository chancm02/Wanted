from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class OfferSubmission(Base):
    __tablename__ = "offer_submissions"

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    provider_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("provider_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    hunt_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("hunts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    terms: Mapped[str | None] = mapped_column(Text, nullable=True)
    timeline: Mapped[str | None] = mapped_column(String(180), nullable=True)
    conditions: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    structured_attributes: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict
    )
    evidence: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    location_label: Mapped[str | None] = mapped_column(String(180), nullable=True)
    delivery_method: Mapped[str | None] = mapped_column(String(80), nullable=True)
    shipping_available: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    delivery_regions: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    guarantee_summary: Mapped[str | None] = mapped_column(String(240), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    verification_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="unverified"
    )
    moderation_status: Mapped[str] = mapped_column(String(60), nullable=False, default="pending")
    promotion_status: Mapped[str] = mapped_column(String(60), nullable=False, default="organic")
    seeker_status: Mapped[str] = mapped_column(String(60), nullable=False, default="pending")
    winner_status: Mapped[str] = mapped_column(String(60), nullable=False, default="not_selected")
    fit_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=Decimal("0"))
    evaluation_status: Mapped[str] = mapped_column(String(60), nullable=False, default="evaluated")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class OfferRequirementEvaluation(Base):
    __tablename__ = "offer_requirement_evaluations"
    __table_args__ = (
        UniqueConstraint(
            "offer_id",
            "want_requirement_id",
            name="uq_offer_requirement_evaluations_offer_requirement",
        ),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    offer_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("offer_submissions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    want_requirement_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("want_requirements.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    field_key: Mapped[str] = mapped_column(String(120), nullable=False)
    result: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    explanation: Mapped[str] = mapped_column(String(240), nullable=False)
    desired_value: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    matched_value: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
