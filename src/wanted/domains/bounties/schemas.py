from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

from wanted.domains.wants.schemas import WantSummaryRead

BountyType = Literal["best_match", "first_accepted", "tiered"]
OutcomeStatus = Literal["fulfilled", "partial", "unfulfilled"]
SelectedResultType = Literal["match", "offer", "manual"]


class CreateBountyRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)
    amount: Decimal = Field(ge=Decimal("1.00"))
    currency: str = Field(default="USD", min_length=3, max_length=3)
    bounty_type: BountyType = "best_match"
    terms_summary: str | None = Field(default=None, max_length=2000)
    acceptance_criteria: dict[str, Any] = Field(default_factory=dict)
    idempotency_key: str = Field(min_length=8, max_length=180)
    expires_at: datetime | None = None


class AwardBountyRequest(BaseModel):
    finder_client_reference: str | None = Field(default=None, min_length=1, max_length=120)
    match_id: UUID | None = None
    award_amount: Decimal | None = Field(default=None, ge=Decimal("0.01"))
    decision_reason: str | None = Field(default=None, max_length=2000)
    payout_provider: str = Field(default="manual", min_length=2, max_length=80)
    idempotency_key: str = Field(min_length=8, max_length=180)


class OutcomeAttributionRequest(BaseModel):
    participant_role: str = Field(min_length=1, max_length=60)
    participant_reference: str = Field(min_length=1, max_length=180)
    attribution_type: str = Field(default="supporting", min_length=1, max_length=60)
    weight: Decimal = Field(default=Decimal("1.00"), ge=Decimal("0.01"), le=Decimal("10.00"))


class RecordOutcomeRequest(BaseModel):
    recorded_by_client_reference: str = Field(
        default="anonymous-local",
        min_length=1,
        max_length=120,
    )
    selected_result_type: SelectedResultType = "manual"
    selected_result_id: UUID | None = None
    status: OutcomeStatus = "fulfilled"
    final_price: Decimal | None = Field(default=None, ge=Decimal("0"))
    currency: str = Field(default="USD", min_length=3, max_length=3)
    satisfaction_score: int | None = Field(default=None, ge=1, le=5)
    review_summary: str | None = Field(default=None, max_length=2000)
    fulfillment_notes: str | None = Field(default=None, max_length=5000)
    idempotency_key: str = Field(min_length=8, max_length=180)
    attributions: list[OutcomeAttributionRequest] = Field(default_factory=list, max_length=20)


class LedgerAccountRead(BaseModel):
    id: UUID
    owner_type: str
    owner_reference: str
    account_type: str
    currency: str
    status: str
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class LedgerOverviewRead(BaseModel):
    account_count: int
    entry_count: int
    escrow_balance: Decimal
    payable_balance: Decimal
    revenue_balance: Decimal
    currency: str


class BountyRead(BaseModel):
    id: UUID
    want_id: UUID
    sponsor_account_id: UUID | None
    client_reference: str
    idempotency_key: str
    status: str
    bounty_type: str
    amount: Decimal
    currency: str
    platform_fee_amount: Decimal
    finder_reward_amount: Decimal
    terms_summary: str | None
    acceptance_criteria: dict[str, Any]
    funding_status: str
    ledger_transaction_id: UUID | None
    expires_at: datetime | None
    created_at: datetime
    updated_at: datetime


class BountySummaryRead(BaseModel):
    bounty: BountyRead
    want: WantSummaryRead


class BountyAwardRead(BaseModel):
    id: UUID
    bounty_id: UUID
    match_id: UUID | None
    finder_client_reference: str
    idempotency_key: str
    status: str
    award_amount: Decimal
    currency: str
    decision_reason: str | None
    ledger_transaction_id: UUID | None
    awarded_at: datetime | None
    created_at: datetime
    updated_at: datetime


class PayoutIntentRead(BaseModel):
    id: UUID
    bounty_award_id: UUID | None
    recipient_role: str
    recipient_reference: str
    amount: Decimal
    currency: str
    status: str
    payout_provider: str
    external_reference: str | None
    idempotency_key: str
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class BountyAwardResultRead(BaseModel):
    bounty: BountyRead
    award: BountyAwardRead
    payout_intent: PayoutIntentRead


class OutcomeAttributionRead(BaseModel):
    id: UUID
    outcome_id: UUID
    participant_role: str
    participant_reference: str
    attribution_type: str
    weight: Decimal
    created_at: datetime


class OutcomeRecordRead(BaseModel):
    id: UUID
    want_id: UUID
    winning_match_id: UUID | None
    winning_offer_id: UUID | None
    idempotency_key: str
    status: str
    final_price: Decimal | None
    currency: str
    selected_result_type: str
    selected_result_id: UUID | None
    satisfaction_score: int | None
    review_summary: str | None
    fulfillment_notes: str | None
    recorded_by_client_reference: str
    recorded_at: datetime
    created_at: datetime
    updated_at: datetime
    attributions: list[OutcomeAttributionRead]


class OutcomeSummaryRead(BaseModel):
    outcome: OutcomeRecordRead
    want: WantSummaryRead


class LeaderboardEntryRead(BaseModel):
    subject_role: str
    subject_reference: str
    category_id: UUID | None
    reputation_score: Decimal
    event_count: int
    positive_events: int
    negative_events: int
    last_event_at: datetime | None
    rank: int


class RewardsDashboardRead(BaseModel):
    recent_bounties: list[BountySummaryRead]
    recent_outcomes: list[OutcomeSummaryRead]
    finder_leaderboard: list[LeaderboardEntryRead]
    ledger: LedgerOverviewRead
