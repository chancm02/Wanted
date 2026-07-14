from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class CategoryExpansionProposal(Base):
    __tablename__ = "category_expansion_proposals"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_category_expansion_proposals_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    category_slug: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    category_name: Mapped[str] = mapped_column(String(180), nullable=False)
    parent_category_slug: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    proposed_by_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="proposed", index=True)
    priority: Mapped[str] = mapped_column(String(40), nullable=False, default="medium", index=True)
    market_signal_score: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    expected_monthly_revenue: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    expected_monthly_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    evidence: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class DataPartner(Base):
    __tablename__ = "data_partners"
    __table_args__ = (UniqueConstraint("idempotency_key", name="uq_data_partners_idempotency_key"),)

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    partner_name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    partner_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="evaluation", index=True
    )
    contact_reference: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    allowed_use_cases: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    data_scope: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    privacy_review_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="pending", index=True
    )
    commercial_terms_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="pending", index=True
    )
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    partner_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class DataImportBatch(Base):
    __tablename__ = "data_import_batches"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_data_import_batches_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    partner_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("data_partners.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_reference: Mapped[str] = mapped_column(String(240), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="received", index=True)
    record_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    accepted_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    rejected_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    import_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )


class EnterpriseAccount(Base):
    __tablename__ = "enterprise_accounts"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_enterprise_accounts_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    organization_name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    contact_reference: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    tier: Mapped[str] = mapped_column(String(80), nullable=False, default="team", index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="pipeline", index=True)
    seats: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    monthly_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD", index=True)
    entitlements: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    account_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class DemandIntelligenceSnapshot(Base):
    __tablename__ = "demand_intelligence_snapshots"
    __table_args__ = (
        UniqueConstraint(
            "idempotency_key", name="uq_demand_intelligence_snapshots_idempotency_key"
        ),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    segment: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    category_slug: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    demand_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    matched_supply_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    liquidity_score: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    unmet_demand_score: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    estimated_monthly_revenue: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    recommendation: Mapped[str] = mapped_column(Text, nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    snapshot_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    captured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )


class AIProfitabilityEvaluation(Base):
    __tablename__ = "ai_profitability_evaluations"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_ai_profitability_evaluations_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    use_case: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="evaluated", index=True)
    expected_monthly_revenue: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    expected_monthly_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    gross_margin_delta: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    payback_days: Mapped[int] = mapped_column(Integer, nullable=False)
    guardrail_policy: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    decision: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    evaluation_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    evaluated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
