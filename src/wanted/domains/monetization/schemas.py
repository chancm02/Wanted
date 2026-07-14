from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

from wanted.domains.wants.schemas import WantSummaryRead

PaidPlacementPackage = Literal[
    "launch_featured",
    "category_featured",
    "priority_3_day",
    "priority_7_day",
    "offer_category_boost",
    "offer_top_slot",
    "sponsored_7_day",
    "sponsored_30_day",
]
FinderProTier = Literal["finder_pro", "finder_team"]


class CreateFeaturedWantRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)
    package: Literal["launch_featured", "category_featured"] = "launch_featured"
    idempotency_key: str = Field(min_length=8, max_length=180)
    starts_at: datetime | None = None
    ends_at: datetime | None = None


class CreatePriorityHuntRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)
    package: Literal["priority_3_day", "priority_7_day"] = "priority_3_day"
    idempotency_key: str = Field(min_length=8, max_length=180)
    starts_at: datetime | None = None
    ends_at: datetime | None = None


class CreatePromotedOfferRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)
    package: Literal["offer_category_boost", "offer_top_slot"] = "offer_category_boost"
    idempotency_key: str = Field(min_length=8, max_length=180)
    starts_at: datetime | None = None
    ends_at: datetime | None = None


class CreateFinderProSubscriptionRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)
    tier: FinderProTier = "finder_pro"
    idempotency_key: str = Field(min_length=8, max_length=180)


class CreateReferralCodeRequest(BaseModel):
    owner_client_reference: str = Field(min_length=1, max_length=120)
    owner_role: str = Field(default="finder", min_length=1, max_length=60)
    code: str | None = Field(default=None, min_length=4, max_length=40)
    reward_type: str = Field(default="account_credit", min_length=1, max_length=60)
    reward_amount: Decimal = Field(default=Decimal("10.00"), ge=Decimal("0"))
    currency: str = Field(default="USD", min_length=3, max_length=3)
    idempotency_key: str = Field(min_length=8, max_length=180)


class AttributeReferralRequest(BaseModel):
    code: str = Field(min_length=4, max_length=40)
    referred_client_reference: str = Field(min_length=1, max_length=120)
    referred_role: str = Field(default="seeker", min_length=1, max_length=60)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class CreateSponsoredHuntRequest(BaseModel):
    sponsor_reference: str = Field(min_length=1, max_length=120)
    sponsor_name: str = Field(min_length=2, max_length=180)
    package: Literal["sponsored_7_day", "sponsored_30_day"] = "sponsored_7_day"
    idempotency_key: str = Field(min_length=8, max_length=180)
    starts_at: datetime | None = None
    ends_at: datetime | None = None


class PricingPackageRead(BaseModel):
    product_type: str
    package: str
    label: str
    price: Decimal
    currency: str
    duration_days: int
    disclosure_label: str
    integrity_policy: dict[str, Any]


class FeaturedWantPlacementRead(BaseModel):
    id: UUID
    want_id: UUID
    client_reference: str
    package: str
    status: str
    price: Decimal
    currency: str
    checkout_status: str
    idempotency_key: str
    disclosure_label: str
    integrity_policy: dict[str, Any]
    metadata: dict[str, Any]
    starts_at: datetime | None
    ends_at: datetime | None
    created_at: datetime
    updated_at: datetime


class PriorityHuntPlacementRead(BaseModel):
    id: UUID
    hunt_id: UUID
    want_id: UUID
    client_reference: str
    package: str
    priority_level: str
    status: str
    price: Decimal
    currency: str
    checkout_status: str
    idempotency_key: str
    disclosure_label: str
    integrity_policy: dict[str, Any]
    metadata: dict[str, Any]
    starts_at: datetime | None
    ends_at: datetime | None
    created_at: datetime
    updated_at: datetime


class PromotedOfferPlacementRead(BaseModel):
    id: UUID
    offer_id: UUID
    provider_id: UUID
    want_id: UUID
    client_reference: str
    package: str
    status: str
    price: Decimal
    currency: str
    checkout_status: str
    idempotency_key: str
    disclosure_label: str
    integrity_policy: dict[str, Any]
    metadata: dict[str, Any]
    starts_at: datetime | None
    ends_at: datetime | None
    created_at: datetime
    updated_at: datetime


class FinderProSubscriptionRead(BaseModel):
    id: UUID
    client_reference: str
    tier: str
    status: str
    monthly_price: Decimal
    currency: str
    billing_interval: str
    checkout_status: str
    entitlements: dict[str, Any]
    idempotency_key: str
    current_period_start: datetime | None
    current_period_end: datetime | None
    created_at: datetime
    updated_at: datetime


class ReferralCodeRead(BaseModel):
    id: UUID
    owner_client_reference: str
    owner_role: str
    code: str
    status: str
    reward_type: str
    reward_amount: Decimal
    currency: str
    usage_count: int
    idempotency_key: str
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ReferralAttributionRead(BaseModel):
    id: UUID
    referral_code_id: UUID
    referred_client_reference: str
    referred_role: str
    status: str
    reward_status: str
    idempotency_key: str
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class SponsoredHuntPlacementRead(BaseModel):
    id: UUID
    hunt_id: UUID
    want_id: UUID
    sponsor_reference: str
    sponsor_name: str
    package: str
    status: str
    price: Decimal
    currency: str
    checkout_status: str
    idempotency_key: str
    disclosure_label: str
    integrity_policy: dict[str, Any]
    metadata: dict[str, Any]
    starts_at: datetime | None
    ends_at: datetime | None
    created_at: datetime
    updated_at: datetime


class FeaturedWantSummaryRead(BaseModel):
    placement: FeaturedWantPlacementRead
    want: WantSummaryRead


class MonetizationDashboardRead(BaseModel):
    revenue_intent_total: Decimal
    currency: str
    active_featured_wants: int
    active_priority_hunts: int
    active_promoted_offers: int
    active_sponsored_hunts: int
    finder_pro_subscriptions: int
    active_referral_codes: int
    referral_attributions: int
    recent_featured_wants: list[FeaturedWantSummaryRead]
    recent_priority_hunts: list[PriorityHuntPlacementRead]
    recent_promoted_offers: list[PromotedOfferPlacementRead]
    recent_sponsored_hunts: list[SponsoredHuntPlacementRead]
    recent_referral_codes: list[ReferralCodeRead]
