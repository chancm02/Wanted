from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import Boolean, DateTime, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class EconomicsSnapshot(Base):
    __tablename__ = "economics_snapshots"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_economics_snapshots_idempotency_key"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD", index=True)
    revenue_intent: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    monthly_recurring_revenue: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    variable_costs: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    fixed_costs: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    gross_profit: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    gross_margin_percent: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    contribution_margin_percent: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    expected_next_month_operating_costs: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    operating_cost_coverage_ratio: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    operating_target_met: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    active_wants: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    fulfilled_wants: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    active_seekers: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    active_finders: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    active_providers: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    snapshot_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
