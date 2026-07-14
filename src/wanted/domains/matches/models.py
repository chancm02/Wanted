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


class MatchSubmission(Base):
    __tablename__ = "match_submissions"

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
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
    submitter_account_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    source_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    candidate_title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    location_label: Mapped[str | None] = mapped_column(String(180), nullable=True)
    structured_attributes: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict
    )
    evidence: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    freshness_status: Mapped[str] = mapped_column(String(60), nullable=False, default="unknown")
    verification_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="unverified"
    )
    moderation_status: Mapped[str] = mapped_column(String(60), nullable=False, default="pending")
    duplicate_key: Mapped[str | None] = mapped_column(String(260), nullable=True, index=True)
    duplicate_of_match_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("match_submissions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    duplicate_status: Mapped[str] = mapped_column(String(60), nullable=False, default="unique")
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


class MatchRequirementEvaluation(Base):
    __tablename__ = "match_requirement_evaluations"
    __table_args__ = (
        UniqueConstraint(
            "match_id",
            "want_requirement_id",
            name="uq_match_requirement_evaluations_match_requirement",
        ),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    match_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("match_submissions.id", ondelete="CASCADE"),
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
