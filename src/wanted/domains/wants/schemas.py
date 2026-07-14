from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

Importance = Literal["REQUIRED", "STRONGLY_PREFERRED", "PREFERRED", "OPTIONAL"]
WantStatus = Literal["draft", "published"]
WantVisibility = Literal["public", "private", "invite_only"]
WantType = Literal["sourcing_request", "buying_group_interest", "research_request"]
Urgency = Literal["low", "normal", "high", "urgent"]
PurchaseReadiness = Literal["researching", "ready", "funded", "just_browsing"]


class CreateWantRequirement(BaseModel):
    field_key: str = Field(min_length=1, max_length=120)
    operator: str = Field(min_length=1, max_length=40)
    desired_value: Any
    importance: Importance = "REQUIRED"
    weight: Decimal | None = Field(default=None, ge=Decimal("0"), le=Decimal("100"))
    flexibility: str | None = Field(default=None, max_length=80)
    evidence: dict[str, Any] = Field(default_factory=dict)


class CreateWantRequest(BaseModel):
    category_slug: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=6, max_length=180)
    description: str = Field(min_length=10, max_length=5000)
    original_request: str = Field(min_length=10, max_length=5000)
    want_type: WantType = "sourcing_request"
    status: WantStatus = "draft"
    visibility: WantVisibility = "public"
    success_criteria: str | None = Field(default=None, max_length=3000)
    budget_min: Decimal | None = Field(default=None, ge=Decimal("0"))
    budget_max: Decimal | None = Field(default=None, ge=Decimal("0"))
    currency: str = Field(default="USD", min_length=3, max_length=3)
    purchase_readiness: PurchaseReadiness = "researching"
    location_label: str | None = Field(default=None, max_length=180)
    search_radius_miles: int | None = Field(default=None, ge=0, le=10000)
    remote_allowed: bool = False
    shipping_allowed: bool = True
    deadline: datetime | None = None
    urgency: Urgency = "normal"
    requirements: list[CreateWantRequirement] = Field(default_factory=list)


class WantRequirementRead(BaseModel):
    id: UUID
    field_key: str
    operator: str
    desired_value: dict[str, Any]
    importance: str
    weight: Decimal | None
    flexibility: str | None
    verification_status: str
    evidence: dict[str, Any]

    model_config = ConfigDict(from_attributes=True)


class WantRead(BaseModel):
    id: UUID
    creator_account_id: UUID | None
    category_id: UUID
    category_slug: str
    requirement_schema_id: UUID
    want_type: str
    status: str
    visibility: str
    slug: str
    title: str
    description: str
    original_request: str
    success_criteria: str | None
    budget_min: Decimal | None
    budget_max: Decimal | None
    currency: str
    purchase_readiness: str
    seeker_verification_status: str
    location_label: str | None
    search_radius_miles: int | None
    remote_allowed: bool
    shipping_allowed: bool
    deadline: datetime | None
    urgency: str
    created_at: datetime
    updated_at: datetime
    published_at: datetime | None
    requirements: list[WantRequirementRead]


class WantSummaryRead(BaseModel):
    id: UUID
    category_slug: str
    status: str
    visibility: str
    slug: str
    title: str
    budget_max: Decimal | None
    currency: str
    location_label: str | None
    urgency: str
    created_at: datetime


class WantActivityEventRead(BaseModel):
    id: UUID
    event_type: str
    summary: str
    event_data: dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DiscoveryWantRead(WantSummaryRead):
    follower_count: int
    save_count: int
    latest_activity_at: datetime | None


class WantPageRead(BaseModel):
    want: WantRead
    follower_count: int
    save_count: int
    activity: list[WantActivityEventRead]
    is_public_page: bool


class WantInteractionRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)


class WantInteractionRead(BaseModel):
    want_id: UUID
    client_reference: str
    is_following: bool
    is_saved: bool
    follower_count: int
    save_count: int
