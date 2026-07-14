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


class ProviderSubscription(Base):
    __tablename__ = "provider_subscriptions"
    __table_args__ = (UniqueConstraint("provider_id", name="uq_provider_subscriptions_provider"),)

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    provider_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("provider_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tier: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="payment_pending")
    monthly_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    billing_interval: Mapped[str] = mapped_column(String(40), nullable=False, default="monthly")
    checkout_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="intent_created"
    )
    external_reference: Mapped[str | None] = mapped_column(String(180), nullable=True)
    entitlements: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    current_period_start: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    current_period_end: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class LeadUnlock(Base):
    __tablename__ = "lead_unlocks"
    __table_args__ = (UniqueConstraint("idempotency_key", name="uq_lead_unlocks_idempotency_key"),)

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    provider_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("provider_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    offer_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("offer_submissions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="requested", index=True)
    access_level: Mapped[str] = mapped_column(String(60), nullable=False, default="qualified_lead")
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    payment_status: Mapped[str] = mapped_column(String(60), nullable=False, default="not_started")
    unlock_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    lead_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )
    fulfilled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class FeaturedWantPlacement(Base):
    __tablename__ = "featured_want_placements"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_featured_want_placements_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    package: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="payment_pending")
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    checkout_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="intent_created"
    )
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    disclosure_label: Mapped[str] = mapped_column(String(80), nullable=False, default="Featured")
    integrity_policy: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    placement_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class PriorityHuntPlacement(Base):
    __tablename__ = "priority_hunt_placements"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_priority_hunt_placements_idempotency_key"),
    )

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
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    package: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    priority_level: Mapped[str] = mapped_column(String(60), nullable=False, default="priority")
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="payment_pending")
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    checkout_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="intent_created"
    )
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    disclosure_label: Mapped[str] = mapped_column(String(80), nullable=False, default="Priority")
    integrity_policy: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    placement_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class PromotedOfferPlacement(Base):
    __tablename__ = "promoted_offer_placements"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_promoted_offer_placements_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    offer_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("offer_submissions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    provider_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("provider_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    want_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("wants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    package: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="payment_pending")
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    checkout_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="intent_created"
    )
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    disclosure_label: Mapped[str] = mapped_column(String(80), nullable=False, default="Promoted")
    integrity_policy: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    placement_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class FinderProSubscription(Base):
    __tablename__ = "finder_pro_subscriptions"
    __table_args__ = (
        UniqueConstraint("client_reference", name="uq_finder_pro_subscriptions_client_reference"),
        UniqueConstraint("idempotency_key", name="uq_finder_pro_subscriptions_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    tier: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="payment_pending")
    monthly_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    billing_interval: Mapped[str] = mapped_column(String(40), nullable=False, default="monthly")
    checkout_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="intent_created"
    )
    entitlements: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    current_period_start: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    current_period_end: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class ReferralCode(Base):
    __tablename__ = "referral_codes"
    __table_args__ = (
        UniqueConstraint("code", name="uq_referral_codes_code"),
        UniqueConstraint("idempotency_key", name="uq_referral_codes_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    owner_client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    owner_role: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="active", index=True)
    reward_type: Mapped[str] = mapped_column(String(60), nullable=False, default="account_credit")
    reward_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    usage_count: Mapped[int] = mapped_column(nullable=False, default=0)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    referral_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class ReferralAttribution(Base):
    __tablename__ = "referral_attributions"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_referral_attributions_idempotency_key"),
        UniqueConstraint(
            "referral_code_id",
            "referred_client_reference",
            name="uq_referral_attributions_code_referred",
        ),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    referral_code_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("referral_codes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    referred_client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    referred_role: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="attributed")
    reward_status: Mapped[str] = mapped_column(String(60), nullable=False, default="pending")
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    attribution_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )


class SponsoredHuntPlacement(Base):
    __tablename__ = "sponsored_hunt_placements"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_sponsored_hunt_placements_idempotency_key"),
    )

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
    sponsor_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    sponsor_name: Mapped[str] = mapped_column(String(180), nullable=False)
    package: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="payment_pending")
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    checkout_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="intent_created"
    )
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    disclosure_label: Mapped[str] = mapped_column(
        String(80), nullable=False, default="Sponsored Hunt"
    )
    integrity_policy: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    placement_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )
