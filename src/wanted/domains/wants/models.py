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


class Want(Base):
    __tablename__ = "wants"
    __table_args__ = (UniqueConstraint("slug", name="uq_wants_slug"),)

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    creator_account_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    category_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    requirement_schema_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("requirement_schemas.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    want_type: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="draft", index=True)
    visibility: Mapped[str] = mapped_column(
        String(40), nullable=False, default="public", index=True
    )
    slug: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    original_request: Mapped[str] = mapped_column(Text, nullable=False)
    preferences: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    exclusions: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    success_criteria: Mapped[str | None] = mapped_column(Text, nullable=True)

    budget_min: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    budget_max: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    bounty_amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    purchase_readiness: Mapped[str] = mapped_column(
        String(60), nullable=False, default="researching"
    )
    seeker_verification_status: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
        default="unverified",
    )

    location_label: Mapped[str | None] = mapped_column(String(180), nullable=True)
    search_radius_miles: Mapped[int | None] = mapped_column(nullable=True)
    allowed_regions: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    remote_allowed: Mapped[bool] = mapped_column(nullable=False, default=False)
    shipping_allowed: Mapped[bool] = mapped_column(nullable=False, default=True)

    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    urgency: Mapped[str] = mapped_column(String(40), nullable=False, default="normal")

    featured_status: Mapped[str] = mapped_column(String(40), nullable=False, default="none")
    priority_hunt_status: Mapped[str] = mapped_column(String(40), nullable=False, default="none")
    lead_unlock_config: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    promotion_status: Mapped[str] = mapped_column(String(40), nullable=False, default="none")
    platform_revenue_attribution: Mapped[dict[str, Any]] = mapped_column(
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
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class WantRequirement(Base):
    __tablename__ = "want_requirements"
    __table_args__ = (
        UniqueConstraint(
            "want_id",
            "requirement_definition_id",
            name="uq_want_requirements_want_definition",
        ),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    requirement_definition_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("requirement_definitions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    field_key: Mapped[str] = mapped_column(String(120), nullable=False)
    operator: Mapped[str] = mapped_column(String(40), nullable=False)
    desired_value: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    importance: Mapped[str] = mapped_column(String(40), nullable=False)
    weight: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    flexibility: Mapped[str | None] = mapped_column(String(80), nullable=True)
    verification_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="unverified"
    )
    evidence: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class WantFollow(Base):
    __tablename__ = "want_follows"
    __table_args__ = (
        UniqueConstraint("want_id", "client_reference", name="uq_want_follows_want_client"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    account_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    notification_level: Mapped[str] = mapped_column(String(40), nullable=False, default="activity")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class SavedWant(Base):
    __tablename__ = "saved_wants"
    __table_args__ = (
        UniqueConstraint("want_id", "client_reference", name="uq_saved_wants_want_client"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    account_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    collection_label: Mapped[str] = mapped_column(String(80), nullable=False, default="default")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class WantActivityEvent(Base):
    __tablename__ = "want_activity_events"

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    actor_account_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    event_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    summary: Mapped[str] = mapped_column(String(240), nullable=False)
    event_data: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        index=True,
    )
