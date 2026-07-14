from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from wanted.domains.wants.schemas import WantRead, WantSummaryRead


class JoinHuntRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)


class HuntRead(BaseModel):
    id: UUID
    want_id: UUID
    status: str
    visibility: str
    coverage_status: str
    coverage_summary: dict[str, object]
    finder_slots: int | None
    deadline: datetime | None
    created_at: datetime
    updated_at: datetime


class HuntParticipantRead(BaseModel):
    id: UUID
    hunt_id: UUID
    client_reference: str
    participant_role: str
    status: str
    joined_at: datetime
    last_activity_at: datetime


class MatchRequirementEvaluationRead(BaseModel):
    id: UUID
    field_key: str
    result: str
    explanation: str
    desired_value: dict[str, Any]
    matched_value: dict[str, Any]
    created_at: datetime


class MatchSubmissionRead(BaseModel):
    id: UUID
    hunt_id: UUID
    want_id: UUID
    client_reference: str
    source_url: str | None
    source_name: str | None
    candidate_title: str
    description: str
    price: Decimal | None
    currency: str
    location_label: str | None
    structured_attributes: dict[str, Any]
    evidence: dict[str, Any]
    freshness_status: str
    verification_status: str
    moderation_status: str
    duplicate_status: str
    duplicate_of_match_id: UUID | None
    seeker_status: str
    winner_status: str
    fit_score: Decimal
    evaluation_status: str
    created_at: datetime
    updated_at: datetime
    evaluations: list[MatchRequirementEvaluationRead]


class HuntSummaryRead(BaseModel):
    hunt: HuntRead
    want: WantSummaryRead
    participant_count: int
    match_count: int
    best_fit_score: Decimal | None


class HuntPageRead(BaseModel):
    hunt: HuntRead
    want: WantRead
    participant_count: int
    match_count: int
    best_fit_score: Decimal | None
    participant: HuntParticipantRead | None
    matches: list[MatchSubmissionRead]


class SubmitMatchRequest(BaseModel):
    client_reference: str = Field(default="anonymous-local", min_length=1, max_length=120)
    source_url: str | None = Field(default=None, max_length=1000)
    source_name: str | None = Field(default=None, max_length=180)
    candidate_title: str = Field(min_length=3, max_length=220)
    description: str = Field(min_length=10, max_length=5000)
    price: Decimal | None = Field(default=None, ge=Decimal("0"))
    currency: str = Field(default="USD", min_length=3, max_length=3)
    location_label: str | None = Field(default=None, max_length=180)
    structured_attributes: dict[str, Any] = Field(default_factory=dict)
    evidence: dict[str, Any] = Field(default_factory=dict)


class EvaluationOutcome(BaseModel):
    field_key: str
    result: str
    explanation: str
    desired_value: dict[str, Any]
    matched_value: dict[str, Any]


class DeterministicEvaluationRead(BaseModel):
    fit_score: Decimal
    evaluations: list[EvaluationOutcome]
    evaluated_requirements: int
