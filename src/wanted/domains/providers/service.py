from __future__ import annotations

import re
from decimal import Decimal
from typing import cast
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.core.time import utc_now
from wanted.db.transactions import transaction
from wanted.domains.categories.models import Category
from wanted.domains.hunts.models import Hunt
from wanted.domains.hunts.service import bootstrap_active_hunts, ensure_hunt_for_want, to_hunt_read
from wanted.domains.matches.models import MatchSubmission
from wanted.domains.monetization.models import LeadUnlock, ProviderSubscription
from wanted.domains.offers.models import OfferRequirementEvaluation, OfferSubmission
from wanted.domains.providers.models import ProviderProfile
from wanted.domains.providers.schemas import (
    CreateProviderRequest,
    CreateProviderSubscriptionRequest,
    DeterministicOfferEvaluationRead,
    LeadUnlockRead,
    LeadUnlockRequest,
    OfferEvaluationOutcome,
    OfferRequirementEvaluationRead,
    OfferSubmissionRead,
    ProviderOpportunityRead,
    ProviderProfileRead,
    ProviderSubscriptionRead,
    SubmitOfferRequest,
)
from wanted.domains.requirements.evaluation import evaluate_candidate_against_requirements
from wanted.domains.wants.models import Want, WantActivityEvent, WantRequirement
from wanted.domains.wants.schemas import WantRead, WantRequirementRead, WantSummaryRead
from wanted.domains.wants.service import get_discoverable_want_by_identifier

SLUG_PATTERN = re.compile(r"[^a-z0-9]+")

PROVIDER_TIERS: dict[str, dict[str, object]] = {
    "free": {
        "monthly_price": Decimal("0.00"),
        "entitlements": {
            "offer_submissions_per_month": 3,
            "lead_unlock_discount_percent": 0,
            "promoted_offer_slots": 0,
        },
    },
    "founding_provider": {
        "monthly_price": Decimal("49.00"),
        "entitlements": {
            "offer_submissions_per_month": 25,
            "lead_unlock_discount_percent": 25,
            "promoted_offer_slots": 1,
        },
    },
    "starter": {
        "monthly_price": Decimal("99.00"),
        "entitlements": {
            "offer_submissions_per_month": 50,
            "lead_unlock_discount_percent": 15,
            "promoted_offer_slots": 1,
        },
    },
    "growth": {
        "monthly_price": Decimal("249.00"),
        "entitlements": {
            "offer_submissions_per_month": 200,
            "lead_unlock_discount_percent": 30,
            "promoted_offer_slots": 3,
        },
    },
    "enterprise": {
        "monthly_price": Decimal("999.00"),
        "entitlements": {
            "offer_submissions_per_month": 1000,
            "lead_unlock_discount_percent": 40,
            "promoted_offer_slots": 10,
        },
    },
}


async def create_provider_profile(
    session: AsyncSession,
    request: CreateProviderRequest,
) -> ProviderProfileRead:
    existing = await session.scalar(
        select(ProviderProfile).where(ProviderProfile.client_reference == request.client_reference)
    )

    if existing:
        async with transaction(session):
            existing.business_name = request.business_name.strip()
            existing.description = request.description.strip()
            existing.website_url = clean_optional(request.website_url)
            existing.contact_email = clean_optional(request.contact_email)
            existing.phone_label = clean_optional(request.phone_label)
            existing.categories_supported = clean_list(request.categories_supported)
            existing.service_areas = clean_list(request.service_areas)
            existing.response_sla_hours = request.response_sla_hours
            existing.updated_at = utc_now()
        return to_provider_read(existing)

    provider = ProviderProfile(
        client_reference=request.client_reference,
        business_name=request.business_name.strip(),
        slug=await generate_unique_slug(session, request.business_name),
        description=request.description.strip(),
        website_url=clean_optional(request.website_url),
        contact_email=clean_optional(request.contact_email),
        phone_label=clean_optional(request.phone_label),
        categories_supported=clean_list(request.categories_supported),
        service_areas=clean_list(request.service_areas),
        response_sla_hours=request.response_sla_hours,
    )

    async with transaction(session):
        session.add(provider)
        await session.flush()

    return to_provider_read(provider)


async def list_provider_profiles(
    session: AsyncSession,
    *,
    limit: int = 25,
    offset: int = 0,
) -> list[ProviderProfileRead]:
    providers = await session.scalars(
        select(ProviderProfile)
        .where(ProviderProfile.status == "active")
        .order_by(ProviderProfile.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return [to_provider_read(provider) for provider in providers.all()]


async def get_provider_profile(session: AsyncSession, identifier: str) -> ProviderProfileRead:
    provider = await get_provider_model(session, identifier)
    return to_provider_read(provider)


async def list_provider_opportunities(
    session: AsyncSession,
    *,
    limit: int = 25,
    offset: int = 0,
) -> list[ProviderOpportunityRead]:
    await bootstrap_active_hunts(session)

    match_counts = (
        select(MatchSubmission.hunt_id, func.count(MatchSubmission.id).label("match_count"))
        .group_by(MatchSubmission.hunt_id)
        .subquery()
    )
    offer_counts = (
        select(OfferSubmission.hunt_id, func.count(OfferSubmission.id).label("offer_count"))
        .group_by(OfferSubmission.hunt_id)
        .subquery()
    )
    best_offer_scores = (
        select(OfferSubmission.hunt_id, func.max(OfferSubmission.fit_score).label("best_score"))
        .group_by(OfferSubmission.hunt_id)
        .subquery()
    )

    rows = await session.execute(
        select(
            Hunt,
            Want,
            Category.slug,
            func.coalesce(match_counts.c.match_count, 0),
            func.coalesce(offer_counts.c.offer_count, 0),
            best_offer_scores.c.best_score,
        )
        .join(Want, Hunt.want_id == Want.id)
        .join(Category, Want.category_id == Category.id)
        .outerjoin(match_counts, match_counts.c.hunt_id == Hunt.id)
        .outerjoin(offer_counts, offer_counts.c.hunt_id == Hunt.id)
        .outerjoin(best_offer_scores, best_offer_scores.c.hunt_id == Hunt.id)
        .where(Hunt.status == "active")
        .where(Want.status == "published")
        .where(Want.visibility == "public")
        .order_by(Hunt.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    opportunities: list[ProviderOpportunityRead] = []
    for hunt, want, category_slug, match_count, offer_count, best_score in rows.all():
        requirements = await list_requirement_reads(session, want.id)
        opportunities.append(
            ProviderOpportunityRead(
                hunt=to_hunt_read(hunt),
                want=to_want_summary(want, category_slug),
                requirements=requirements,
                match_count=int(match_count),
                offer_count=int(offer_count),
                best_offer_fit_score=best_score,
                lead_unlock_price=calculate_lead_unlock_price(want),
                currency=want.currency,
                subscription_required=False,
            )
        )
    return opportunities


async def create_provider_subscription(
    session: AsyncSession,
    provider_identifier: str,
    request: CreateProviderSubscriptionRequest,
) -> ProviderSubscriptionRead:
    if not request.accept_terms:
        raise AppError(
            "Provider subscription terms must be accepted.",
            code="provider_subscription_terms_required",
            status_code=422,
        )

    provider = await get_provider_model(session, provider_identifier)
    tier_config = PROVIDER_TIERS[request.tier]
    monthly_price = cast(Decimal, tier_config["monthly_price"])
    entitlements = cast(dict[str, object], tier_config["entitlements"])
    status = "active" if monthly_price == Decimal("0.00") else "payment_pending"
    checkout_status = "not_required" if monthly_price == Decimal("0.00") else "intent_created"

    subscription = await session.scalar(
        select(ProviderSubscription).where(ProviderSubscription.provider_id == provider.id)
    )

    async with transaction(session):
        if subscription is None:
            subscription = ProviderSubscription(
                provider_id=provider.id,
                tier=request.tier,
                status=status,
                monthly_price=monthly_price,
                currency="USD",
                billing_interval="monthly",
                checkout_status=checkout_status,
                entitlements=entitlements,
            )
            session.add(subscription)
        else:
            subscription.tier = request.tier
            subscription.status = status
            subscription.monthly_price = monthly_price
            subscription.currency = "USD"
            subscription.billing_interval = "monthly"
            subscription.checkout_status = checkout_status
            subscription.entitlements = entitlements
            subscription.updated_at = utc_now()
        provider.subscription_tier = request.tier
        provider.subscription_status = status
        provider.updated_at = utc_now()

    return to_subscription_read(subscription)


async def submit_offer(
    session: AsyncSession,
    provider_identifier: str,
    want_identifier: str,
    request: SubmitOfferRequest,
) -> OfferSubmissionRead:
    provider = await get_provider_model(session, provider_identifier)
    if provider.status != "active":
        raise AppError("Provider profile is not active.", code="provider_inactive", status_code=422)

    want = await get_discoverable_want_by_identifier(session, want_identifier)
    hunt = await ensure_hunt_for_want(session, want)
    requirement_rows = await session.scalars(
        select(WantRequirement)
        .where(WantRequirement.want_id == want.id)
        .order_by(WantRequirement.field_key)
    )
    requirements = list(requirement_rows.all())
    deterministic_result = evaluate_offer_against_requirements(requirements, request)

    offer = OfferSubmission(
        provider_id=provider.id,
        hunt_id=hunt.id,
        want_id=want.id,
        title=request.title.strip(),
        description=request.description.strip(),
        price=request.price,
        currency=request.currency.upper(),
        terms=clean_optional(request.terms),
        timeline=clean_optional(request.timeline),
        conditions=request.conditions,
        structured_attributes=request.structured_attributes,
        evidence=request.evidence,
        location_label=clean_optional(request.location_label),
        delivery_method=clean_optional(request.delivery_method),
        shipping_available=request.shipping_available,
        delivery_regions=clean_list(request.delivery_regions),
        guarantee_summary=clean_optional(request.guarantee_summary),
        expires_at=request.expires_at,
        fit_score=deterministic_result.fit_score,
        evaluation_status="evaluated",
    )

    async with transaction(session):
        session.add(offer)
        await session.flush()
        for requirement, evaluation in zip(
            requirements, deterministic_result.evaluations, strict=True
        ):
            session.add(
                OfferRequirementEvaluation(
                    offer_id=offer.id,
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
                event_type="offer_submitted",
                summary="Provider Offer submitted.",
                event_data={
                    "offer_id": str(offer.id),
                    "provider_id": str(provider.id),
                    "provider_slug": provider.slug,
                    "fit_score": str(offer.fit_score),
                },
            )
        )

    return await get_offer_read(session, offer.id)


async def list_provider_offers(
    session: AsyncSession,
    provider_identifier: str,
    *,
    limit: int = 25,
    offset: int = 0,
) -> list[OfferSubmissionRead]:
    provider = await get_provider_model(session, provider_identifier)
    offers = await session.scalars(
        select(OfferSubmission)
        .where(OfferSubmission.provider_id == provider.id)
        .order_by(OfferSubmission.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return [await to_offer_read(session, offer) for offer in offers.all()]


async def request_lead_unlock(
    session: AsyncSession,
    provider_identifier: str,
    request: LeadUnlockRequest,
) -> LeadUnlockRead:
    provider = await get_provider_model(session, provider_identifier)
    existing = await session.scalar(
        select(LeadUnlock).where(LeadUnlock.idempotency_key == request.idempotency_key)
    )
    if existing:
        return to_lead_unlock_read(existing)

    want = await get_discoverable_want_by_identifier(session, request.want_identifier)
    offer_id = request.offer_id
    if offer_id:
        offer = await session.scalar(
            select(OfferSubmission)
            .where(OfferSubmission.id == offer_id)
            .where(OfferSubmission.provider_id == provider.id)
            .where(OfferSubmission.want_id == want.id)
        )
        if offer is None:
            raise AppError(
                "Offer not found for lead unlock.",
                code="offer_not_found",
                status_code=404,
            )

    price = calculate_lead_unlock_price_from_read(want)
    unlock = LeadUnlock(
        provider_id=provider.id,
        want_id=want.id,
        offer_id=offer_id,
        client_reference=request.client_reference,
        idempotency_key=request.idempotency_key,
        status="payment_pending",
        access_level="qualified_lead",
        price=price,
        currency=want.currency,
        payment_status="intent_created",
        unlock_reason=clean_optional(request.unlock_reason),
        lead_snapshot={
            "want_id": str(want.id),
            "want_slug": want.slug,
            "want_title": want.title,
            "category_slug": want.category_slug,
            "purchase_readiness": want.purchase_readiness,
            "seeker_verification_status": want.seeker_verification_status,
            "budget_max": str(want.budget_max) if want.budget_max else None,
            "location_label": want.location_label,
        },
    )

    async with transaction(session):
        session.add(unlock)
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="lead_unlock_requested",
                summary="Provider requested a lead unlock.",
                event_data={
                    "provider_id": str(provider.id),
                    "provider_slug": provider.slug,
                    "lead_unlock_price": str(price),
                    "payment_status": unlock.payment_status,
                },
            )
        )
        await session.flush()

    return to_lead_unlock_read(unlock)


def evaluate_offer_against_requirements(
    requirements: list[WantRequirement],
    request: SubmitOfferRequest,
) -> DeterministicOfferEvaluationRead:
    result = evaluate_candidate_against_requirements(
        requirements,
        price=request.price,
        location_label=request.location_label,
        structured_attributes=request.structured_attributes,
    )
    return DeterministicOfferEvaluationRead(
        fit_score=result.fit_score,
        evaluations=[
            OfferEvaluationOutcome(
                field_key=evaluation.field_key,
                result=evaluation.result,
                explanation=evaluation.explanation,
                desired_value=evaluation.desired_value,
                matched_value=evaluation.matched_value,
            )
            for evaluation in result.evaluations
        ],
        evaluated_requirements=result.evaluated_requirements,
    )


async def get_provider_model(session: AsyncSession, identifier: str) -> ProviderProfile:
    try:
        provider_id = UUID(identifier)
    except ValueError:
        provider = await session.scalar(
            select(ProviderProfile).where(ProviderProfile.slug == identifier)
        )
    else:
        provider = await session.scalar(
            select(ProviderProfile).where(ProviderProfile.id == provider_id)
        )

    if provider is None:
        raise AppError("Provider profile not found.", code="provider_not_found", status_code=404)
    return provider


async def get_offer_read(session: AsyncSession, offer_id: UUID) -> OfferSubmissionRead:
    offer = await session.scalar(select(OfferSubmission).where(OfferSubmission.id == offer_id))
    if offer is None:
        raise AppError("Offer not found.", code="offer_not_found", status_code=404)
    return await to_offer_read(session, offer)


async def to_offer_read(session: AsyncSession, offer: OfferSubmission) -> OfferSubmissionRead:
    provider = await session.scalar(
        select(ProviderProfile).where(ProviderProfile.id == offer.provider_id)
    )
    if provider is None:
        raise AppError("Provider profile not found.", code="provider_not_found", status_code=404)
    evaluations = await session.scalars(
        select(OfferRequirementEvaluation)
        .where(OfferRequirementEvaluation.offer_id == offer.id)
        .order_by(OfferRequirementEvaluation.field_key)
    )
    return OfferSubmissionRead(
        id=offer.id,
        provider_id=offer.provider_id,
        provider_slug=provider.slug,
        provider_name=provider.business_name,
        hunt_id=offer.hunt_id,
        want_id=offer.want_id,
        title=offer.title,
        description=offer.description,
        price=offer.price,
        currency=offer.currency,
        terms=offer.terms,
        timeline=offer.timeline,
        conditions=offer.conditions,
        structured_attributes=offer.structured_attributes,
        evidence=offer.evidence,
        location_label=offer.location_label,
        delivery_method=offer.delivery_method,
        shipping_available=offer.shipping_available,
        delivery_regions=offer.delivery_regions,
        guarantee_summary=offer.guarantee_summary,
        expires_at=offer.expires_at,
        verification_status=offer.verification_status,
        moderation_status=offer.moderation_status,
        promotion_status=offer.promotion_status,
        seeker_status=offer.seeker_status,
        winner_status=offer.winner_status,
        fit_score=offer.fit_score,
        evaluation_status=offer.evaluation_status,
        created_at=offer.created_at,
        updated_at=offer.updated_at,
        evaluations=[
            OfferRequirementEvaluationRead(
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


async def list_requirement_reads(
    session: AsyncSession,
    want_id: UUID,
) -> list[WantRequirementRead]:
    requirements = await session.scalars(
        select(WantRequirement)
        .where(WantRequirement.want_id == want_id)
        .order_by(WantRequirement.field_key)
    )
    return [
        WantRequirementRead(
            id=requirement.id,
            field_key=requirement.field_key,
            operator=requirement.operator,
            desired_value=requirement.desired_value,
            importance=requirement.importance,
            weight=requirement.weight,
            flexibility=requirement.flexibility,
            verification_status=requirement.verification_status,
            evidence=requirement.evidence,
        )
        for requirement in requirements.all()
    ]


def to_provider_read(provider: ProviderProfile) -> ProviderProfileRead:
    return ProviderProfileRead(
        id=provider.id,
        account_id=provider.account_id,
        client_reference=provider.client_reference,
        business_name=provider.business_name,
        slug=provider.slug,
        description=provider.description,
        website_url=provider.website_url,
        contact_email=provider.contact_email,
        phone_label=provider.phone_label,
        status=provider.status,
        verification_status=provider.verification_status,
        categories_supported=provider.categories_supported,
        service_areas=provider.service_areas,
        response_sla_hours=provider.response_sla_hours,
        subscription_tier=provider.subscription_tier,
        subscription_status=provider.subscription_status,
        created_at=provider.created_at,
        updated_at=provider.updated_at,
    )


def to_subscription_read(subscription: ProviderSubscription) -> ProviderSubscriptionRead:
    return ProviderSubscriptionRead(
        id=subscription.id,
        provider_id=subscription.provider_id,
        tier=subscription.tier,
        status=subscription.status,
        monthly_price=subscription.monthly_price,
        currency=subscription.currency,
        billing_interval=subscription.billing_interval,
        checkout_status=subscription.checkout_status,
        external_reference=subscription.external_reference,
        entitlements=subscription.entitlements,
        current_period_start=subscription.current_period_start,
        current_period_end=subscription.current_period_end,
        created_at=subscription.created_at,
        updated_at=subscription.updated_at,
    )


def to_lead_unlock_read(unlock: LeadUnlock) -> LeadUnlockRead:
    return LeadUnlockRead(
        id=unlock.id,
        provider_id=unlock.provider_id,
        want_id=unlock.want_id,
        offer_id=unlock.offer_id,
        client_reference=unlock.client_reference,
        idempotency_key=unlock.idempotency_key,
        status=unlock.status,
        access_level=unlock.access_level,
        price=unlock.price,
        currency=unlock.currency,
        payment_status=unlock.payment_status,
        unlock_reason=unlock.unlock_reason,
        lead_snapshot=unlock.lead_snapshot,
        created_at=unlock.created_at,
        updated_at=unlock.updated_at,
        fulfilled_at=unlock.fulfilled_at,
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


async def generate_unique_slug(session: AsyncSession, business_name: str) -> str:
    base_slug = SLUG_PATTERN.sub("-", business_name.lower()).strip("-")[:140] or "provider"
    candidate = base_slug
    suffix = 2

    while await session.scalar(select(ProviderProfile.id).where(ProviderProfile.slug == candidate)):
        candidate = f"{base_slug}-{suffix}"
        suffix += 1

    return candidate


def calculate_lead_unlock_price(want: Want) -> Decimal:
    if want.budget_max and want.budget_max >= Decimal("50000"):
        return Decimal("99.00")
    if want.budget_max and want.budget_max >= Decimal("10000"):
        return Decimal("49.00")
    return Decimal("19.00")


def calculate_lead_unlock_price_from_read(want: WantRead) -> Decimal:
    if want.budget_max and want.budget_max >= Decimal("50000"):
        return Decimal("99.00")
    if want.budget_max and want.budget_max >= Decimal("10000"):
        return Decimal("49.00")
    return Decimal("19.00")


def clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def clean_list(values: list[str]) -> list[str]:
    cleaned: list[str] = []
    for value in values:
        item = value.strip()
        if item and item not in cleaned:
            cleaned.append(item)
    return cleaned
