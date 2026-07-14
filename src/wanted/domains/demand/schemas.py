from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

from wanted.domains.wants.schemas import WantRead, WantSummaryRead

DemandIntentType = Literal["join", "personalize", "buying_group"]


class JoinDemandRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)
    intent_type: DemandIntentType = "join"
    note: str | None = Field(default=None, max_length=1000)
    requirement_overrides: dict[str, Any] = Field(default_factory=dict)
    target_budget_max: Decimal | None = Field(default=None, ge=Decimal("0"))
    quantity: int = Field(default=1, ge=1, le=100)


class DemandClusterRead(BaseModel):
    id: UUID
    category_id: UUID
    parent_want_id: UUID
    cluster_key: str
    title: str
    status: str
    visibility: str
    compatibility_basis: dict[str, Any]
    aggregate_requirements: dict[str, Any]
    demand_count: int
    buying_group_status: str
    created_at: datetime
    updated_at: datetime


class DemandJoinRead(BaseModel):
    id: UUID
    cluster_id: UUID
    want_id: UUID
    client_reference: str
    intent_type: str
    status: str
    compatibility_score: Decimal
    personalized_requirements: dict[str, Any]
    note: str | None
    created_at: datetime
    updated_at: datetime


class DerivedWantRead(BaseModel):
    id: UUID
    source_want_id: UUID
    derived_want_id: UUID
    cluster_id: UUID
    demand_join_id: UUID
    client_reference: str
    derivation_reason: str | None
    requirement_delta: dict[str, Any]
    created_at: datetime
    want: WantSummaryRead | None = None


class BuyingGroupRead(BaseModel):
    id: UUID
    cluster_id: UUID
    title: str
    status: str
    threshold_count: int
    current_count: int
    deadline: datetime | None
    terms_summary: str | None
    created_at: datetime
    updated_at: datetime


class BuyingGroupMemberRead(BaseModel):
    id: UUID
    buying_group_id: UUID
    demand_join_id: UUID
    client_reference: str
    status: str
    quantity: int
    budget_max: Decimal | None
    requirement_overrides: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class DemandClusterSummaryRead(BaseModel):
    cluster: DemandClusterRead
    root_want: WantSummaryRead
    join_count: int
    derived_want_count: int
    buying_group: BuyingGroupRead | None


class DemandForWantRead(BaseModel):
    cluster: DemandClusterRead
    root_want: WantRead
    join_count: int
    derived_want_count: int
    buying_group: BuyingGroupRead | None
    recent_joins: list[DemandJoinRead]
    derived_wants: list[DerivedWantRead]


class DemandActionRead(BaseModel):
    cluster: DemandClusterRead
    join: DemandJoinRead
    derived_want: WantRead | None
    buying_group: BuyingGroupRead | None
    buying_group_member: BuyingGroupMemberRead | None
