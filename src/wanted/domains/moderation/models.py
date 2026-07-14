from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class ModerationReport(Base):
    __tablename__ = "moderation_reports"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_moderation_reports_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    reporter_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    reporter_role: Mapped[str] = mapped_column(String(60), nullable=False, default="seeker")
    target_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    target_reference: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    reason: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="new", index=True)
    priority: Mapped[str] = mapped_column(String(40), nullable=False, default="normal", index=True)
    queue: Mapped[str] = mapped_column(String(80), nullable=False, default="marketplace")
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    report_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class ModerationAction(Base):
    __tablename__ = "moderation_actions"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_moderation_actions_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    report_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("moderation_reports.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    moderator_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    action_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    target_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    target_reference: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    decision: Mapped[str] = mapped_column(String(120), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    visibility: Mapped[str] = mapped_column(String(60), nullable=False, default="internal")
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    action_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )


class TrustDispute(Base):
    __tablename__ = "trust_disputes"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_trust_disputes_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    claimant_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    claimant_role: Mapped[str] = mapped_column(String(60), nullable=False, default="seeker")
    counterparty_reference: Mapped[str | None] = mapped_column(
        String(120), nullable=True, index=True
    )
    counterparty_role: Mapped[str | None] = mapped_column(String(60), nullable=True)
    resource_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    resource_reference: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    reason: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="open", index=True)
    priority: Mapped[str] = mapped_column(String(40), nullable=False, default="normal", index=True)
    resolution: Mapped[str | None] = mapped_column(Text, nullable=True)
    outcome: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    dispute_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    opened_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )
