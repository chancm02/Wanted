from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

from wanted.domains.hunts.schemas import HuntRead
from wanted.domains.wants.schemas import WantRequirementRead, WantSummaryRead

ProviderTier = Literal["free", "founding_provider", "starter", "growth", "enterprise"]


class CreateProviderRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)
    business_name: str = Field(min_length=2, max_length=180)
    description: str = Field(min_length=10, max_length=5000)
    website_url: str | None = Field(default=None, max_length=1000)
    contact_email: str | None = Field(default=None, max_length=255)
    phone_label: str | None = Field(default=None, max_length=80)
    categories_supported: list[str] = Field(default_factory=list, max_length=20)
    service_areas: list[str] = Field(default_factory=list, max_length=30)
    response_sla_hours: int | None = Field(default=None, ge=1, le=720)


class ProviderProfileRead(BaseModel):
    id: UUID
    account_id: UUID | None
    client_reference: str
    business_name: str
    slug: str
    description: str
    website_url: str | None
    contact_email: str | None
    phone_label: str | None
    status: str
    verification_status: str
    categories_supported: list[str]
    service_areas: list[str]
    response_sla_hours: int | None
    subscription_tier: str
    subscription_status: str
    created_at: datetime
    updated_at: datetime


class CreateProviderSubscriptionRequest(BaseModel):
    tier: ProviderTier
    accept_terms: bool = False


class ProviderSubscriptionRead(BaseModel):
    id: UUID
    provider_id: UUID
    tier: str
    status: str
    monthly_price: Decimal
    currency: str
    billing_interval: str
    checkout_status: str
    external_reference: str | None
    entitlements: dict[str, Any]
    current_period_start: datetime | None
    current_period_end: datetime | None
    created_at: datetime
    updated_at: datetime


class OfferRequirementEvaluationRead(BaseModel):
    id: UUID
    field_key: str
    result: str
    explanation: str
    desired_value: dict[str, Any]
    matched_value: dict[str, Any]
    created_at: datetime


class OfferSubmissionRead(BaseModel):
    id: UUID
    provider_id: UUID
    provider_slug: str
    provider_name: str
    hunt_id: UUID
    want_id: UUID
    title: str
    description: str
    price: Decimal | None
    currency: str
    terms: str | None
    timeline: str | None
    conditions: dict[str, Any]
    structured_attributes: dict[str, Any]
    evidence: dict[str, Any]
    location_label: str | None
    delivery_method: str | None
    shipping_available: bool
    delivery_regions: list[str]
    guarantee_summary: str | None
    expires_at: datetime | None
    verification_status: str
    moderation_status: str
    promotion_status: str
    seeker_status: str
    winner_status: str
    fit_score: Decimal
    evaluation_status: str
    created_at: datetime
    updated_at: datetime
    evaluations: list[OfferRequirementEvaluationRead]


class SubmitOfferRequest(BaseModel):
    title: str = Field(min_length=3, max_length=220)
    description: str = Field(min_length=10, max_length=5000)
    price: Decimal | None = Field(default=None, ge=Decimal("0"))
    currency: str = Field(default="USD", min_length=3, max_length=3)
    terms: str | None = Field(default=None, max_length=5000)
    timeline: str | None = Field(default=None, max_length=180)
    conditions: dict[str, Any] = Field(default_factory=dict)
    structured_attributes: dict[str, Any] = Field(default_factory=dict)
    evidence: dict[str, Any] = Field(default_factory=dict)
    location_label: str | None = Field(default=None, max_length=180)
    delivery_method: str | None = Field(default=None, max_length=80)
    shipping_available: bool = False
    delivery_regions: list[str] = Field(default_factory=list, max_length=30)
    guarantee_summary: str | None = Field(default=None, max_length=240)
    expires_at: datetime | None = None


class ProviderOpportunityRead(BaseModel):
    hunt: HuntRead
    want: WantSummaryRead
    requirements: list[WantRequirementRead]
    match_count: int
    offer_count: int
    best_offer_fit_score: Decimal | None
    lead_unlock_price: Decimal
    currency: str
    subscription_required: bool


class LeadUnlockRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)
    want_identifier: str = Field(min_length=1, max_length=180)
    offer_id: UUID | None = None
    idempotency_key: str = Field(min_length=8, max_length=180)
    unlock_reason: str | None = Field(default=None, max_length=1000)


class LeadUnlockRead(BaseModel):
    id: UUID
    provider_id: UUID
    want_id: UUID
    offer_id: UUID | None
    client_reference: str
    idempotency_key: str
    status: str
    access_level: str
    price: Decimal
    currency: str
    payment_status: str
    unlock_reason: str | None
    lead_snapshot: dict[str, Any]
    created_at: datetime
    updated_at: datetime
    fulfilled_at: datetime | None


class OfferEvaluationOutcome(BaseModel):
    field_key: str
    result: str
    explanation: str
    desired_value: dict[str, Any]
    matched_value: dict[str, Any]


class DeterministicOfferEvaluationRead(BaseModel):
    fit_score: Decimal
    evaluations: list[OfferEvaluationOutcome]
    evaluated_requirements: int
