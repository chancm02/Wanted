from __future__ import annotations

import re
from collections.abc import Callable
from decimal import Decimal, InvalidOperation
from typing import Any, cast
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.core.time import utc_now
from wanted.db.transactions import transaction
from wanted.domains.categories.models import Category
from wanted.domains.hunts.models import Hunt, HuntParticipant
from wanted.domains.hunts.schemas import (
    DeterministicEvaluationRead,
    EvaluationOutcome,
    HuntPageRead,
    HuntParticipantRead,
    HuntRead,
    HuntSummaryRead,
    JoinHuntRequest,
    MatchRequirementEvaluationRead,
    MatchSubmissionRead,
    SubmitMatchRequest,
)
from wanted.domains.matches.models import MatchRequirementEvaluation, MatchSubmission
from wanted.domains.wants.models import Want, WantActivityEvent, WantRequirement
from wanted.domains.wants.schemas import WantRead, WantSummaryRead
from wanted.domains.wants.service import get_discoverable_want_by_identifier

NORMALIZE_PATTERN = re.compile(r"[^a-z0-9]+")


async def list_active_hunts(
    session: AsyncSession,
    *,
    limit: int = 25,
    offset: int = 0,
) -> list[HuntSummaryRead]:
    await bootstrap_active_hunts(session)

    participant_counts = (
        select(HuntParticipant.hunt_id, func.count(HuntParticipant.id).label("participant_count"))
        .group_by(HuntParticipant.hunt_id)
        .subquery()
    )
    match_counts = (
        select(MatchSubmission.hunt_id, func.count(MatchSubmission.id).label("match_count"))
        .group_by(MatchSubmission.hunt_id)
        .subquery()
    )
    best_scores = (
        select(MatchSubmission.hunt_id, func.max(MatchSubmission.fit_score).label("best_fit_score"))
        .group_by(MatchSubmission.hunt_id)
        .subquery()
    )

    rows = await session.execute(
        select(
            Hunt,
            Want,
            Category.slug,
            func.coalesce(participant_counts.c.participant_count, 0),
            func.coalesce(match_counts.c.match_count, 0),
            best_scores.c.best_fit_score,
        )
        .join(Want, Hunt.want_id == Want.id)
        .join(Category, Want.category_id == Category.id)
        .outerjoin(participant_counts, participant_counts.c.hunt_id == Hunt.id)
        .outerjoin(match_counts, match_counts.c.hunt_id == Hunt.id)
        .outerjoin(best_scores, best_scores.c.hunt_id == Hunt.id)
        .where(Hunt.status == "active")
        .where(Want.status == "published")
        .where(Want.visibility == "public")
        .order_by(Hunt.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    return [
        HuntSummaryRead(
            hunt=to_hunt_read(hunt),
            want=to_want_summary(want, category_slug),
            participant_count=int(participant_count),
            match_count=int(match_count),
            best_fit_score=best_fit_score,
        )
        for hunt, want, category_slug, participant_count, match_count, best_fit_score in rows.all()
    ]


async def get_hunt_page(
    session: AsyncSession,
    identifier: str,
    *,
    client_reference: str | None = None,
) -> HuntPageRead:
    want = await get_discoverable_want_by_identifier(session, identifier)
    hunt = await ensure_hunt_for_want(session, want)
    participant = (
        await get_participant(session, hunt.id, client_reference) if client_reference else None
    )
    participant_count, match_count, best_fit_score = await get_hunt_counts(session, hunt.id)
    matches = await list_hunt_matches(session, hunt.id, limit=20)

    return HuntPageRead(
        hunt=to_hunt_read(hunt),
        want=want,
        participant_count=participant_count,
        match_count=match_count,
        best_fit_score=best_fit_score,
        participant=to_participant_read(participant) if participant else None,
        matches=matches,
    )


async def join_hunt(
    session: AsyncSession,
    identifier: str,
    request: JoinHuntRequest,
) -> HuntPageRead:
    want = await get_discoverable_want_by_identifier(session, identifier)
    hunt = await ensure_hunt_for_want(session, want)
    existing = await get_participant(session, hunt.id, request.client_reference)

    if existing is None:
        now = utc_now()
        async with transaction(session):
            session.add(
                HuntParticipant(
                    hunt_id=hunt.id,
                    client_reference=request.client_reference,
                    joined_at=now,
                    last_activity_at=now,
                )
            )
            session.add(
                WantActivityEvent(
                    want_id=want.id,
                    event_type="hunt_joined",
                    summary="Finder joined the Hunt.",
                    event_data={"client_reference": request.client_reference},
                )
            )

    return await get_hunt_page(session, identifier, client_reference=request.client_reference)


async def submit_match(
    session: AsyncSession,
    identifier: str,
    request: SubmitMatchRequest,
) -> MatchSubmissionRead:
    want = await get_discoverable_want_by_identifier(session, identifier)
    hunt = await ensure_hunt_for_want(session, want)
    await ensure_participant(session, hunt.id, request.client_reference)

    want_requirements = await session.scalars(
        select(WantRequirement)
        .where(WantRequirement.want_id == want.id)
        .order_by(WantRequirement.field_key)
    )
    requirements = list(want_requirements.all())
    deterministic_result = evaluate_match_against_requirements(requirements, request)
    duplicate_key = build_duplicate_key(request)
    duplicate_of_match_id = await get_existing_duplicate_id(session, hunt.id, duplicate_key)

    match = MatchSubmission(
        hunt_id=hunt.id,
        want_id=want.id,
        client_reference=request.client_reference,
        source_url=request.source_url,
        source_name=request.source_name,
        candidate_title=request.candidate_title.strip(),
        description=request.description.strip(),
        price=request.price,
        currency=request.currency.upper(),
        location_label=request.location_label.strip() if request.location_label else None,
        structured_attributes=request.structured_attributes,
        evidence=request.evidence,
        duplicate_key=duplicate_key,
        duplicate_of_match_id=duplicate_of_match_id,
        duplicate_status="duplicate" if duplicate_of_match_id else "unique",
        fit_score=deterministic_result.fit_score,
        evaluation_status="evaluated",
    )

    async with transaction(session):
        session.add(match)
        await session.flush()
        for requirement, evaluation in zip(
            requirements, deterministic_result.evaluations, strict=True
        ):
            session.add(
                MatchRequirementEvaluation(
                    match_id=match.id,
                    want_requirement_id=requirement.id,
                    field_key=evaluation.field_key,
                    result=evaluation.result,
                    explanation=evaluation.explanation,
                    desired_value=evaluation.desired_value,
                    matched_value=evaluation.matched_value,
                )
            )
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="match_submitted",
                summary="Match submitted.",
                event_data={
                    "match_id": str(match.id),
                    "client_reference": request.client_reference,
                    "fit_score": str(match.fit_score),
                    "duplicate_status": match.duplicate_status,
                },
            )
        )

    return await get_match_read(session, match.id)


async def bootstrap_active_hunts(session: AsyncSession) -> None:
    rows = await session.execute(
        select(Want)
        .outerjoin(Hunt, Hunt.want_id == Want.id)
        .where(Hunt.id.is_(None))
        .where(Want.status == "published")
        .where(Want.visibility == "public")
    )
    wants = rows.scalars().all()
    if not wants:
        return

    async with transaction(session):
        for want in wants:
            session.add(
                Hunt(
                    want_id=want.id,
                    visibility=want.visibility,
                    deadline=want.deadline,
                    coverage_summary={"source": "iteration_5_bootstrap"},
                )
            )


async def ensure_hunt_for_want(session: AsyncSession, want: WantRead) -> Hunt:
    hunt = await session.scalar(select(Hunt).where(Hunt.want_id == want.id))
    if hunt:
        return hunt

    hunt = Hunt(
        want_id=want.id,
        visibility=want.visibility,
        deadline=want.deadline,
        coverage_summary={"source": "on_demand"},
    )
    async with transaction(session):
        session.add(hunt)
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="hunt_started",
                summary="Hunt started.",
                event_data={"visibility": want.visibility},
            )
        )
        await session.flush()
    return hunt


async def ensure_participant(
    session: AsyncSession,
    hunt_id: UUID,
    client_reference: str,
) -> HuntParticipant:
    participant = await get_participant(session, hunt_id, client_reference)
    if participant:
        participant.last_activity_at = utc_now()
        return participant

    now = utc_now()
    participant = HuntParticipant(
        hunt_id=hunt_id,
        client_reference=client_reference,
        joined_at=now,
        last_activity_at=now,
    )
    async with transaction(session):
        session.add(participant)
        await session.flush()
    return participant


async def get_participant(
    session: AsyncSession,
    hunt_id: UUID,
    client_reference: str | None,
) -> HuntParticipant | None:
    if not client_reference:
        return None
    participant = await session.scalar(
        select(HuntParticipant)
        .where(HuntParticipant.hunt_id == hunt_id)
        .where(HuntParticipant.client_reference == client_reference)
    )
    return cast(HuntParticipant | None, participant)


async def get_hunt_counts(session: AsyncSession, hunt_id: UUID) -> tuple[int, int, Decimal | None]:
    participant_count = await session.scalar(
        select(func.count(HuntParticipant.id)).where(HuntParticipant.hunt_id == hunt_id)
    )
    match_count = await session.scalar(
        select(func.count(MatchSubmission.id)).where(MatchSubmission.hunt_id == hunt_id)
    )
    best_fit_score = await session.scalar(
        select(func.max(MatchSubmission.fit_score)).where(MatchSubmission.hunt_id == hunt_id)
    )
    return int(participant_count or 0), int(match_count or 0), best_fit_score


async def list_hunt_matches(
    session: AsyncSession,
    hunt_id: UUID,
    *,
    limit: int = 20,
) -> list[MatchSubmissionRead]:
    matches = await session.scalars(
        select(MatchSubmission)
        .where(MatchSubmission.hunt_id == hunt_id)
        .order_by(MatchSubmission.fit_score.desc(), MatchSubmission.created_at.desc())
        .limit(limit)
    )
    return [await to_match_read(session, match) for match in matches.all()]


async def get_match_read(session: AsyncSession, match_id: UUID) -> MatchSubmissionRead:
    match = await session.scalar(select(MatchSubmission).where(MatchSubmission.id == match_id))
    if match is None:
        raise AppError("Match not found.", code="match_not_found", status_code=404)
    return await to_match_read(session, match)


async def to_match_read(session: AsyncSession, match: MatchSubmission) -> MatchSubmissionRead:
    evaluations = await session.scalars(
        select(MatchRequirementEvaluation)
        .where(MatchRequirementEvaluation.match_id == match.id)
        .order_by(MatchRequirementEvaluation.field_key)
    )
    return MatchSubmissionRead(
        id=match.id,
        hunt_id=match.hunt_id,
        want_id=match.want_id,
        client_reference=match.client_reference,
        source_url=match.source_url,
        source_name=match.source_name,
        candidate_title=match.candidate_title,
        description=match.description,
        price=match.price,
        currency=match.currency,
        location_label=match.location_label,
        structured_attributes=match.structured_attributes,
        evidence=match.evidence,
        freshness_status=match.freshness_status,
        verification_status=match.verification_status,
        moderation_status=match.moderation_status,
        duplicate_status=match.duplicate_status,
        duplicate_of_match_id=match.duplicate_of_match_id,
        seeker_status=match.seeker_status,
        winner_status=match.winner_status,
        fit_score=match.fit_score,
        evaluation_status=match.evaluation_status,
        created_at=match.created_at,
        updated_at=match.updated_at,
        evaluations=[
            MatchRequirementEvaluationRead(
                id=evaluation.id,
                field_key=evaluation.field_key,
                result=evaluation.result,
                explanation=evaluation.explanation,
                desired_value=evaluation.desired_value,
                matched_value=evaluation.matched_value,
                created_at=evaluation.created_at,
            )
            for evaluation in evaluations.all()
        ],
    )


def evaluate_match_against_requirements(
    requirements: list[WantRequirement],
    request: SubmitMatchRequest,
) -> DeterministicEvaluationRead:
    outcomes = [evaluate_requirement(requirement, request) for requirement in requirements]
    if not outcomes:
        return DeterministicEvaluationRead(
            fit_score=Decimal("0.00"),
            evaluations=[],
            evaluated_requirements=0,
        )

    matched = sum(1 for outcome in outcomes if outcome.result == "matched")
    partial = sum(1 for outcome in outcomes if outcome.result == "partial")
    score = (
        (Decimal(matched) + (Decimal(partial) * Decimal("0.50"))) / Decimal(len(outcomes))
    ) * 100
    return DeterministicEvaluationRead(
        fit_score=score.quantize(Decimal("0.01")),
        evaluations=outcomes,
        evaluated_requirements=len(outcomes),
    )


def evaluate_requirement(
    requirement: WantRequirement, request: SubmitMatchRequest
) -> EvaluationOutcome:
    desired_value = requirement.desired_value.get("value")
    matched_value = extract_match_value(requirement.field_key, request)
    if matched_value is None or matched_value == "":
        return EvaluationOutcome(
            field_key=requirement.field_key,
            result="missing",
            explanation="Candidate did not include this requirement field.",
            desired_value=requirement.desired_value,
            matched_value={},
        )

    result = compare_values(requirement.operator, desired_value, matched_value)
    return EvaluationOutcome(
        field_key=requirement.field_key,
        result=result,
        explanation=build_evaluation_explanation(requirement.operator, result),
        desired_value=requirement.desired_value,
        matched_value={"value": matched_value},
    )


def extract_match_value(field_key: str, request: SubmitMatchRequest) -> Any:
    if field_key in request.structured_attributes:
        return request.structured_attributes[field_key]
    if field_key in {"budget_max", "price", "max_price"}:
        return request.price
    if field_key in {"service_location", "delivery_region"}:
        return request.location_label
    return None


def compare_values(operator: str, desired_value: Any, matched_value: Any) -> str:
    if operator == "equals":
        return (
            "matched"
            if normalize_text(desired_value) == normalize_text(matched_value)
            else "not_matched"
        )
    if operator == "contains":
        desired = normalize_text(desired_value)
        matched = normalize_text(matched_value)
        return "matched" if desired in matched or matched in desired else "not_matched"
    if operator == "gte":
        return compare_decimal(
            matched_value, desired_value, lambda matched, desired: matched >= desired
        )
    if operator == "lte":
        return compare_decimal(
            matched_value, desired_value, lambda matched, desired: matched <= desired
        )
    if operator in {"within_radius", "in"}:
        return "partial" if matched_value else "missing"
    return "partial"


def compare_decimal(
    left: Any,
    right: Any,
    predicate: Callable[[Decimal, Decimal], bool],
) -> str:
    try:
        return "matched" if predicate(Decimal(str(left)), Decimal(str(right))) else "not_matched"
    except (InvalidOperation, ValueError):
        return "not_matched"


def normalize_text(value: Any) -> str:
    return NORMALIZE_PATTERN.sub(" ", str(value).lower()).strip()


def build_evaluation_explanation(operator: str, result: str) -> str:
    if result == "matched":
        return f"Candidate satisfied the {operator} requirement."
    if result == "partial":
        return f"Candidate supplied data for the {operator} requirement."
    if result == "missing":
        return "Candidate did not include this requirement."
    return f"Candidate did not satisfy the {operator} requirement."


async def get_existing_duplicate_id(
    session: AsyncSession,
    hunt_id: UUID,
    duplicate_key: str | None,
) -> UUID | None:
    if not duplicate_key:
        return None
    match_id = await session.scalar(
        select(MatchSubmission.id)
        .where(MatchSubmission.hunt_id == hunt_id)
        .where(MatchSubmission.duplicate_key == duplicate_key)
        .order_by(MatchSubmission.created_at)
        .limit(1)
    )
    return cast(UUID | None, match_id)


def build_duplicate_key(request: SubmitMatchRequest) -> str | None:
    if request.source_url:
        return normalize_duplicate_value(request.source_url)
    key_parts = [request.candidate_title, request.location_label or "", str(request.price or "")]
    key = " ".join(part for part in key_parts if part).strip()
    return normalize_duplicate_value(key) if key else None


def normalize_duplicate_value(value: str) -> str:
    return NORMALIZE_PATTERN.sub("-", value.lower()).strip("-")[:260]


def to_hunt_read(hunt: Hunt) -> HuntRead:
    return HuntRead(
        id=hunt.id,
        want_id=hunt.want_id,
        status=hunt.status,
        visibility=hunt.visibility,
        coverage_status=hunt.coverage_status,
        coverage_summary=hunt.coverage_summary,
        finder_slots=hunt.finder_slots,
        deadline=hunt.deadline,
        created_at=hunt.created_at,
        updated_at=hunt.updated_at,
    )


def to_participant_read(participant: HuntParticipant) -> HuntParticipantRead:
    return HuntParticipantRead(
        id=participant.id,
        hunt_id=participant.hunt_id,
        client_reference=participant.client_reference,
        participant_role=participant.participant_role,
        status=participant.status,
        joined_at=participant.joined_at,
        last_activity_at=participant.last_activity_at,
    )


def to_want_summary(want: Want, category_slug: str) -> WantSummaryRead:
    return WantSummaryRead(
        id=want.id,
        category_slug=category_slug,
        status=want.status,
        visibility=want.visibility,
        slug=want.slug,
        title=want.title,
        budget_max=want.budget_max,
        currency=want.currency,
        location_label=want.location_label,
        urgency=want.urgency,
        created_at=want.created_at,
    )
