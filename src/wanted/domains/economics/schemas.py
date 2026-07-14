from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class CreateEconomicsSnapshotRequest(BaseModel):
    period_start: datetime
    period_end: datetime
    currency: str = Field(default="USD", min_length=3, max_length=3)
    revenue_intent: Decimal | None = Field(default=None, ge=Decimal("0"))
    monthly_recurring_revenue: Decimal | None = Field(default=None, ge=Decimal("0"))
    variable_costs: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    fixed_costs: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    expected_next_month_operating_costs: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    active_wants: int | None = Field(default=None, ge=0)
    fulfilled_wants: int | None = Field(default=None, ge=0)
    active_seekers: int = Field(default=0, ge=0)
    active_finders: int = Field(default=0, ge=0)
    active_providers: int | None = Field(default=None, ge=0)
    notes: str | None = Field(default=None, max_length=2000)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EconomicsSnapshotRead(BaseModel):
    id: UUID
    period_start: datetime
    period_end: datetime
    currency: str
    revenue_intent: Decimal
    monthly_recurring_revenue: Decimal
    variable_costs: Decimal
    fixed_costs: Decimal
    gross_profit: Decimal
    gross_margin_percent: Decimal
    contribution_margin_percent: Decimal
    expected_next_month_operating_costs: Decimal
    operating_cost_coverage_ratio: Decimal
    operating_target_met: bool
    active_wants: int
    fulfilled_wants: int
    active_seekers: int
    active_finders: int
    active_providers: int
    notes: str | None
    idempotency_key: str
    metadata: dict[str, Any]
    created_at: datetime


class EconomicsSummaryRead(BaseModel):
    revenue_intent_total: Decimal
    monthly_recurring_revenue: Decimal
    bounty_fee_intent_total: Decimal
    variable_costs: Decimal
    fixed_costs: Decimal
    gross_profit: Decimal
    gross_margin_percent: Decimal
    expected_next_month_operating_costs: Decimal
    operating_cost_coverage_ratio: Decimal
    operating_target_met: bool
    operating_target_ratio: Decimal
    latest_snapshot: EconomicsSnapshotRead | None
