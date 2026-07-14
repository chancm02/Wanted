from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class CreateCategoryExpansionProposalRequest(BaseModel):
    category_slug: str = Field(min_length=2, max_length=120)
    category_name: str = Field(min_length=2, max_length=180)
    parent_category_slug: str | None = Field(default=None, max_length=120)
    proposed_by_reference: str = Field(min_length=1, max_length=120)
    status: str = Field(default="proposed", min_length=1, max_length=60)
    priority: str = Field(default="medium", min_length=1, max_length=40)
    market_signal_score: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    expected_monthly_revenue: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    expected_monthly_cost: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    evidence: dict[str, Any] = Field(default_factory=dict)
    idempotency_key: str = Field(min_length=8, max_length=180)


class CategoryExpansionProposalRead(BaseModel):
    id: UUID
    category_slug: str
    category_name: str
    parent_category_slug: str | None
    proposed_by_reference: str
    status: str
    priority: str
    market_signal_score: Decimal
    expected_monthly_revenue: Decimal
    expected_monthly_cost: Decimal
    evidence: dict[str, Any]
    idempotency_key: str
    created_at: datetime
    updated_at: datetime


class CreateDataPartnerRequest(BaseModel):
    partner_name: str = Field(min_length=2, max_length=180)
    partner_type: str = Field(default="supply", min_length=1, max_length=80)
    status: str = Field(default="evaluation", min_length=1, max_length=60)
    contact_reference: str = Field(min_length=1, max_length=180)
    allowed_use_cases: dict[str, Any] = Field(default_factory=dict)
    data_scope: dict[str, Any] = Field(default_factory=dict)
    privacy_review_status: str = Field(default="pending", min_length=1, max_length=60)
    commercial_terms_status: str = Field(default="pending", min_length=1, max_length=60)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class DataPartnerRead(BaseModel):
    id: UUID
    partner_name: str
    partner_type: str
    status: str
    contact_reference: str
    allowed_use_cases: dict[str, Any]
    data_scope: dict[str, Any]
    privacy_review_status: str
    commercial_terms_status: str
    idempotency_key: str
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class RecordDataImportBatchRequest(BaseModel):
    source_reference: str = Field(min_length=1, max_length=240)
    status: str = Field(default="received", min_length=1, max_length=60)
    record_count: int = Field(default=0, ge=0)
    accepted_count: int = Field(default=0, ge=0)
    rejected_count: int = Field(default=0, ge=0)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class DataImportBatchRead(BaseModel):
    id: UUID
    partner_id: UUID
    source_reference: str
    status: str
    record_count: int
    accepted_count: int
    rejected_count: int
    idempotency_key: str
    metadata: dict[str, Any]
    received_at: datetime


class CreateEnterpriseAccountRequest(BaseModel):
    organization_name: str = Field(min_length=2, max_length=180)
    contact_reference: str = Field(min_length=1, max_length=180)
    tier: str = Field(default="team", min_length=1, max_length=80)
    status: str = Field(default="pipeline", min_length=1, max_length=60)
    seats: int = Field(default=5, ge=1)
    monthly_price: Decimal = Field(default=Decimal("499.00"), ge=Decimal("0"))
    currency: str = Field(default="USD", min_length=3, max_length=3)
    entitlements: dict[str, Any] = Field(default_factory=dict)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EnterpriseAccountRead(BaseModel):
    id: UUID
    organization_name: str
    contact_reference: str
    tier: str
    status: str
    seats: int
    monthly_price: Decimal
    currency: str
    entitlements: dict[str, Any]
    idempotency_key: str
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class RecordDemandIntelligenceSnapshotRequest(BaseModel):
    segment: str = Field(min_length=1, max_length=120)
    category_slug: str = Field(min_length=2, max_length=120)
    demand_count: int = Field(default=0, ge=0)
    matched_supply_count: int = Field(default=0, ge=0)
    estimated_monthly_revenue: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    recommendation: str | None = Field(default=None, max_length=3000)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class DemandIntelligenceSnapshotRead(BaseModel):
    id: UUID
    segment: str
    category_slug: str
    demand_count: int
    matched_supply_count: int
    liquidity_score: Decimal
    unmet_demand_score: Decimal
    estimated_monthly_revenue: Decimal
    recommendation: str
    idempotency_key: str
    metadata: dict[str, Any]
    captured_at: datetime


class RecordAIProfitabilityEvaluationRequest(BaseModel):
    use_case: str = Field(min_length=2, max_length=180)
    status: str = Field(default="evaluated", min_length=1, max_length=60)
    expected_monthly_revenue: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    expected_monthly_cost: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0"))
    payback_days: int = Field(default=90, ge=0)
    guardrail_policy: dict[str, Any] = Field(default_factory=dict)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class AIProfitabilityEvaluationRead(BaseModel):
    id: UUID
    use_case: str
    status: str
    expected_monthly_revenue: Decimal
    expected_monthly_cost: Decimal
    gross_margin_delta: Decimal
    payback_days: int
    guardrail_policy: dict[str, Any]
    decision: str
    reason: str
    idempotency_key: str
    metadata: dict[str, Any]
    evaluated_at: datetime


class ExpansionDashboardRead(BaseModel):
    category_proposals: int
    active_data_partners: int
    data_import_batches: int
    enterprise_pipeline_mrr: Decimal
    demand_snapshots: int
    ai_evaluations: int
    ai_evaluations_approved: int
    profit_justified_ai_evaluations: int
    recent_category_proposals: list[CategoryExpansionProposalRead]
    recent_data_partners: list[DataPartnerRead]
    recent_data_import_batches: list[DataImportBatchRead]
    recent_enterprise_accounts: list[EnterpriseAccountRead]
    recent_demand_snapshots: list[DemandIntelligenceSnapshotRead]
    recent_ai_evaluations: list[AIProfitabilityEvaluationRead]
