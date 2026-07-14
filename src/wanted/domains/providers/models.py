from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class ProviderProfile(Base):
    __tablename__ = "provider_profiles"
    __table_args__ = (
        UniqueConstraint("client_reference", name="uq_provider_profiles_client_reference"),
        UniqueConstraint("slug", name="uq_provider_profiles_slug"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    account_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    client_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    business_name: Mapped[str] = mapped_column(String(180), nullable=False)
    slug: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    website_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone_label: Mapped[str | None] = mapped_column(String(80), nullable=True)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="active", index=True)
    verification_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="unverified", index=True
    )
    categories_supported: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    service_areas: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    response_sla_hours: Mapped[int | None] = mapped_column(Integer, nullable=True)
    subscription_tier: Mapped[str] = mapped_column(String(60), nullable=False, default="free")
    subscription_status: Mapped[str] = mapped_column(String(60), nullable=False, default="none")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )
