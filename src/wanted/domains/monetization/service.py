from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, cast
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.core.money import CENT
from wanted.core.time import utc_now
from wanted.db.transactions import transaction
from wanted.domains.categories.models import Category
from wanted.domains.hunts.service import ensure_hunt_for_want
from wanted.domains.monetization.models import (
    FeaturedWantPlacement,
    FinderProSubscription,
    PriorityHuntPlacement,
    PromotedOfferPlacement,
    ReferralAttribution,
    ReferralCode,
    SponsoredHuntPlacement,
)
from wanted.domains.monetization.schemas import (
    AttributeReferralRequest,
    CreateFeaturedWantRequest,
    CreateFinderProSubscriptionRequest,
    CreatePriorityHuntRequest,
    CreatePromotedOfferRequest,
    CreateReferralCodeRequest,
    CreateSponsoredHuntRequest,
    FeaturedWantPlacementRead,
    FeaturedWantSummaryRead,
    FinderProSubscriptionRead,
    MonetizationDashboardRead,
    PricingPackageRead,
    PriorityHuntPlacementRead,
    PromotedOfferPlacementRead,
    ReferralAttributionRead,
    ReferralCodeRead,
    SponsoredHuntPlacementRead,
)
from wanted.domains.offers.models import OfferSubmission
from wanted.domains.providers.service import get_provider_model
from wanted.domains.wants.models import Want, WantActivityEvent
from wanted.domains.wants.schemas import WantSummaryRead
from wanted.domains.wants.service import get_discoverable_want_by_identifier

DEFAULT_CURRENCY = "USD"
CODE_PATTERN = re.compile(r"[^A-Z0-9]+")

PACKAGE_PRICING: dict[str, dict[str, Any]] = {
    "launch_featured": {
        "product_type": "featured_want",
        "label": "Launch Featured Want",
        "price": Decimal("29.00"),
        "duration_days": 7,
        "disclosure_label": "Featured",
    },
    "category_featured": {
        "product_type": "featured_want",
        "label": "Category Featured Want",
        "price": Decimal("79.00"),
        "duration_days": 14,
        "disclosure_label": "Featured",
    },
    "priority_3_day": {
        "product_type": "priority_hunt",
        "label": "Priority Hunt 3 Day",
        "price": Decimal("39.00"),
        "duration_days": 3,
        "disclosure_label": "Priority",
    },
    "priority_7_day": {
        "product_type": "priority_hunt",
        "label": "Priority Hunt 7 Day",
        "price": Decimal("89.00"),
        "duration_days": 7,
        "disclosure_label": "Priority",
    },
    "offer_category_boost": {
        "product_type": "promoted_offer",
        "label": "Offer Category Boost",
        "price": Decimal("49.00"),
        "duration_days": 7,
        "disclosure_label": "Promoted",
    },
    "offer_top_slot": {
        "product_type": "promoted_offer",
        "label": "Offer Top Slot",
        "price": Decimal("129.00"),
        "duration_days": 14,
        "disclosure_label": "Promoted",
    },
    "sponsored_7_day": {
        "product_type": "sponsored_hunt",
        "label": "Sponsored Hunt 7 Day",
        "price": Decimal("199.00"),
        "duration_days": 7,
        "disclosure_label": "Sponsored Hunt",
    },
    "sponsored_30_day": {
        "product_type": "sponsored_hunt",
        "label": "Sponsored Hunt 30 Day",
        "price": Decimal("499.00"),
        "duration_days": 30,
        "disclosure_label": "Sponsored Hunt",
    },
}

FINDER_PRO_TIERS: dict[str, dict[str, Any]] = {
    "finder_pro": {
        "monthly_price": Decimal("19.00"),
        "entitlements": {
            "saved_searches": 25,
            "priority_hunt_alerts": True,
            "advanced_match_notes": True,
            "profile_badge": "finder_pro",
        },
    },
    "finder_team": {
        "monthly_price": Decimal("49.00"),
        "entitlements": {
            "saved_searches": 100,
            "priority_hunt_alerts": True,
            "advanced_match_notes": True,
            "team_seats": 5,
            "profile_badge": "finder_team",
        },
    },
}


def build_integrity_policy(product_type: str) -> dict[str, Any]:
    return {
        "product_type": product_type,
        "paid_surface_is_disclosed": True,
        "does_not_modify_fit_score": True,
        "does_not_modify_reputation_score": True,
        "organic_rank_snapshot_preserved": True,
        "seeker_decision_remains_manual": True,
    }


def list_pricing_packages() -> list[PricingPackageRead]:
    return [
        PricingPackageRead(
            product_type=str(config["product_type"]),
            package=package,
            label=str(config["label"]),
            price=cast(Decimal, config["price"]),
            currency=DEFAULT_CURRENCY,
            duration_days=int(config["duration_days"]),
            disclosure_label=str(config["disclosure_label"]),
            integrity_policy=build_integrity_policy(str(config["product_type"])),
        )
        for package, config in PACKAGE_PRICING.items()
    ]


async def create_featured_want_placement(
    session: AsyncSession,
    identifier: str,
    request: CreateFeaturedWantRequest,
) -> FeaturedWantPlacementRead:
    existing = await get_by_idempotency(session, FeaturedWantPlacement, request.idempotency_key)
    if existing:
        return to_featured_want_read(existing)

    want_read = await get_discoverable_want_by_identifier(session, identifier)
    want = await get_want_model(session, want_read.id)
    config = get_package_config(request.package, "featured_want")
    async with transaction(session):
        placement = FeaturedWantPlacement(
            want_id=want.id,
            client_reference=request.client_reference,
            package=request.package,
            price=cast(Decimal, config["price"]),
            currency=DEFAULT_CURRENCY,
            idempotency_key=request.idempotency_key,
            disclosure_label=str(config["disclosure_label"]),
            integrity_policy=build_integrity_policy("featured_want"),
            placement_metadata={"duration_days": config["duration_days"]},
            starts_at=request.starts_at,
            ends_at=request.ends_at,
        )
        session.add(placement)
        want.featured_status = "featured_pending"
        want.promotion_status = "featured_pending"
        want.updated_at = utc_now()
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="featured_want_intent_created",
                summary="Featured Want checkout intent created.",
                event_data={
                    "package": request.package,
                    "price": str(placement.price),
                    "disclosure_label": placement.disclosure_label,
                },
            )
        )
        await session.flush()

    return to_featured_want_read(placement)


async def create_priority_hunt_placement(
    session: AsyncSession,
    identifier: str,
    request: CreatePriorityHuntRequest,
) -> PriorityHuntPlacementRead:
    existing = await get_by_idempotency(session, PriorityHuntPlacement, request.idempotency_key)
    if existing:
        return to_priority_hunt_read(existing)

    want_read = await get_discoverable_want_by_identifier(session, identifier)
    hunt = await ensure_hunt_for_want(session, want_read)
    want = await get_want_model(session, want_read.id)
    config = get_package_config(request.package, "priority_hunt")
    async with transaction(session):
        placement = PriorityHuntPlacement(
            hunt_id=hunt.id,
            want_id=want.id,
            client_reference=request.client_reference,
            package=request.package,
            priority_level="priority",
            price=cast(Decimal, config["price"]),
            currency=DEFAULT_CURRENCY,
            idempotency_key=request.idempotency_key,
            disclosure_label=str(config["disclosure_label"]),
            integrity_policy=build_integrity_policy("priority_hunt"),
            placement_metadata={"duration_days": config["duration_days"]},
            starts_at=request.starts_at,
            ends_at=request.ends_at,
        )
        session.add(placement)
        want.priority_hunt_status = "priority_pending"
        want.updated_at = utc_now()
        hunt.coverage_status = "priority_pending"
        hunt.coverage_summary = {
            **hunt.coverage_summary,
            "priority_hunt": {
                "package": request.package,
                "checkout_status": placement.checkout_status,
                "disclosure_label": placement.disclosure_label,
            },
        }
        hunt.updated_at = utc_now()
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="priority_hunt_intent_created",
                summary="Priority Hunt checkout intent created.",
                event_data={"package": request.package, "price": str(placement.price)},
            )
        )
        await session.flush()

    return to_priority_hunt_read(placement)


async def create_promoted_offer_placement(
    session: AsyncSession,
    provider_identifier: str,
    offer_id: UUID,
    request: CreatePromotedOfferRequest,
) -> PromotedOfferPlacementRead:
    existing = await get_by_idempotency(session, PromotedOfferPlacement, request.idempotency_key)
    if existing:
        return to_promoted_offer_read(existing)

    provider = await get_provider_model(session, provider_identifier)
    offer = await session.scalar(
        select(OfferSubmission)
        .where(OfferSubmission.id == offer_id)
        .where(OfferSubmission.provider_id == provider.id)
    )
    if offer is None:
        raise AppError("Offer not found.", code="offer_not_found", status_code=404)
    config = get_package_config(request.package, "promoted_offer")
    async with transaction(session):
        placement = PromotedOfferPlacement(
            offer_id=offer.id,
            provider_id=provider.id,
            want_id=offer.want_id,
            client_reference=request.client_reference,
            package=request.package,
            price=cast(Decimal, config["price"]),
            currency=DEFAULT_CURRENCY,
            idempotency_key=request.idempotency_key,
            disclosure_label=str(config["disclosure_label"]),
            integrity_policy=build_integrity_policy("promoted_offer"),
            placement_metadata={
                "duration_days": config["duration_days"],
                "fit_score_snapshot": str(offer.fit_score),
            },
            starts_at=request.starts_at,
            ends_at=request.ends_at,
        )
        session.add(placement)
        offer.promotion_status = "promoted_pending"
        offer.updated_at = utc_now()
        session.add(
            WantActivityEvent(
                want_id=offer.want_id,
                event_type="promoted_offer_intent_created",
                summary="Promoted Offer checkout intent created.",
                event_data={
                    "offer_id": str(offer.id),
                    "provider_id": str(provider.id),
                    "package": request.package,
                    "price": str(placement.price),
                    "fit_score_snapshot": str(offer.fit_score),
                },
            )
        )
        await session.flush()

    return to_promoted_offer_read(placement)


async def create_finder_pro_subscription(
    session: AsyncSession,
    request: CreateFinderProSubscriptionRequest,
) -> FinderProSubscriptionRead:
    existing = await get_by_idempotency(session, FinderProSubscription, request.idempotency_key)
    if existing:
        return to_finder_pro_read(existing)

    tier_config = FINDER_PRO_TIERS[request.tier]
    subscription = await session.scalar(
        select(FinderProSubscription).where(
            FinderProSubscription.client_reference == request.client_reference
        )
    )
    async with transaction(session):
        if subscription is None:
            subscription = FinderProSubscription(
                client_reference=request.client_reference,
                tier=request.tier,
                monthly_price=cast(Decimal, tier_config["monthly_price"]),
                currency=DEFAULT_CURRENCY,
                entitlements=cast(dict[str, Any], tier_config["entitlements"]),
                idempotency_key=request.idempotency_key,
            )
            session.add(subscription)
        else:
            subscription.tier = request.tier
            subscription.status = "payment_pending"
            subscription.monthly_price = cast(Decimal, tier_config["monthly_price"])
            subscription.entitlements = cast(dict[str, Any], tier_config["entitlements"])
            subscription.checkout_status = "intent_created"
            subscription.idempotency_key = request.idempotency_key
            subscription.updated_at = utc_now()
        await session.flush()

    return to_finder_pro_read(subscription)


async def create_referral_code(
    session: AsyncSession,
    request: CreateReferralCodeRequest,
) -> ReferralCodeRead:
    existing = await get_by_idempotency(session, ReferralCode, request.idempotency_key)
    if existing:
        return to_referral_code_read(existing)

    code_value = normalize_referral_code(
        request.code or f"{request.owner_role}-{request.owner_client_reference}"
    )
    await ensure_referral_code_available(session, code_value)
    referral = ReferralCode(
        owner_client_reference=request.owner_client_reference,
        owner_role=request.owner_role,
        code=code_value,
        reward_type=request.reward_type,
        reward_amount=normalize_money(request.reward_amount),
        currency=request.currency.upper(),
        idempotency_key=request.idempotency_key,
    )
    async with transaction(session):
        session.add(referral)
        await session.flush()
    return to_referral_code_read(referral)


async def attribute_referral(
    session: AsyncSession,
    request: AttributeReferralRequest,
) -> ReferralAttributionRead:
    existing = await get_by_idempotency(session, ReferralAttribution, request.idempotency_key)
    if existing:
        return to_referral_attribution_read(existing)

    code_value = normalize_referral_code(request.code)
    referral = await session.scalar(select(ReferralCode).where(ReferralCode.code == code_value))
    if referral is None or referral.status != "active":
        raise AppError("Referral code not found.", code="referral_code_not_found", status_code=404)
    duplicate = await session.scalar(
        select(ReferralAttribution)
        .where(ReferralAttribution.referral_code_id == referral.id)
        .where(ReferralAttribution.referred_client_reference == request.referred_client_reference)
    )
    if duplicate:
        return to_referral_attribution_read(duplicate)

    async with transaction(session):
        attribution = ReferralAttribution(
            referral_code_id=referral.id,
            referred_client_reference=request.referred_client_reference,
            referred_role=request.referred_role,
            idempotency_key=request.idempotency_key,
            attribution_metadata=request.metadata,
        )
        session.add(attribution)
        referral.usage_count += 1
        referral.updated_at = utc_now()
        await session.flush()

    return to_referral_attribution_read(attribution)


async def create_sponsored_hunt_placement(
    session: AsyncSession,
    identifier: str,
    request: CreateSponsoredHuntRequest,
) -> SponsoredHuntPlacementRead:
    existing = await get_by_idempotency(session, SponsoredHuntPlacement, request.idempotency_key)
    if existing:
        return to_sponsored_hunt_read(existing)

    want_read = await get_discoverable_want_by_identifier(session, identifier)
    hunt = await ensure_hunt_for_want(session, want_read)
    want = await get_want_model(session, want_read.id)
    config = get_package_config(request.package, "sponsored_hunt")
    async with transaction(session):
        placement = SponsoredHuntPlacement(
            hunt_id=hunt.id,
            want_id=want.id,
            sponsor_reference=request.sponsor_reference,
            sponsor_name=request.sponsor_name,
            package=request.package,
            price=cast(Decimal, config["price"]),
            currency=DEFAULT_CURRENCY,
            idempotency_key=request.idempotency_key,
            disclosure_label=str(config["disclosure_label"]),
            integrity_policy=build_integrity_policy("sponsored_hunt"),
            placement_metadata={"duration_days": config["duration_days"]},
            starts_at=request.starts_at,
            ends_at=request.ends_at,
        )
        session.add(placement)
        hunt.coverage_summary = {
            **hunt.coverage_summary,
            "sponsored_hunt": {
                "package": request.package,
                "sponsor_name": request.sponsor_name,
                "checkout_status": placement.checkout_status,
                "disclosure_label": placement.disclosure_label,
            },
        }
        hunt.updated_at = utc_now()
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="sponsored_hunt_intent_created",
                summary="Sponsored Hunt checkout intent created.",
                event_data={
                    "package": request.package,
                    "sponsor_name": request.sponsor_name,
                    "price": str(placement.price),
                },
            )
        )
        await session.flush()

    return to_sponsored_hunt_read(placement)


async def get_monetization_dashboard(session: AsyncSession) -> MonetizationDashboardRead:
    featured_rows = await session.execute(
        select(FeaturedWantPlacement, Want, Category.slug)
        .join(Want, FeaturedWantPlacement.want_id == Want.id)
        .join(Category, Want.category_id == Category.id)
        .order_by(FeaturedWantPlacement.created_at.desc())
        .limit(6)
    )
    priority_rows = await session.scalars(
        select(PriorityHuntPlacement).order_by(PriorityHuntPlacement.created_at.desc()).limit(6)
    )
    promoted_rows = await session.scalars(
        select(PromotedOfferPlacement).order_by(PromotedOfferPlacement.created_at.desc()).limit(6)
    )
    sponsored_rows = await session.scalars(
        select(SponsoredHuntPlacement).order_by(SponsoredHuntPlacement.created_at.desc()).limit(6)
    )
    referral_rows = await session.scalars(
        select(ReferralCode).order_by(ReferralCode.created_at.desc()).limit(6)
    )

    return MonetizationDashboardRead(
        revenue_intent_total=await calculate_revenue_intent_total(session),
        currency=DEFAULT_CURRENCY,
        active_featured_wants=await count_rows(session, FeaturedWantPlacement),
        active_priority_hunts=await count_rows(session, PriorityHuntPlacement),
        active_promoted_offers=await count_rows(session, PromotedOfferPlacement),
        active_sponsored_hunts=await count_rows(session, SponsoredHuntPlacement),
        finder_pro_subscriptions=await count_rows(session, FinderProSubscription),
        active_referral_codes=await count_rows(session, ReferralCode),
        referral_attributions=await count_rows(session, ReferralAttribution),
        recent_featured_wants=[
            FeaturedWantSummaryRead(
                placement=to_featured_want_read(placement),
                want=to_want_summary(want, category_slug),
            )
            for placement, want, category_slug in featured_rows.all()
        ],
        recent_priority_hunts=[to_priority_hunt_read(row) for row in priority_rows.all()],
        recent_promoted_offers=[to_promoted_offer_read(row) for row in promoted_rows.all()],
        recent_sponsored_hunts=[to_sponsored_hunt_read(row) for row in sponsored_rows.all()],
        recent_referral_codes=[to_referral_code_read(row) for row in referral_rows.all()],
    )


async def calculate_revenue_intent_total(session: AsyncSession) -> Decimal:
    total = Decimal("0.00")
    for model, column in (
        (FeaturedWantPlacement, FeaturedWantPlacement.price),
        (PriorityHuntPlacement, PriorityHuntPlacement.price),
        (PromotedOfferPlacement, PromotedOfferPlacement.price),
        (SponsoredHuntPlacement, SponsoredHuntPlacement.price),
        (FinderProSubscription, FinderProSubscription.monthly_price),
    ):
        value = await session.scalar(select(func.coalesce(func.sum(column), 0)).select_from(model))
        total += Decimal(str(value or 0))
    return normalize_money(total)


async def count_rows(session: AsyncSession, model: type[Any]) -> int:
    value = await session.scalar(select(func.count()).select_from(model))
    return int(value or 0)


async def get_want_model(session: AsyncSession, want_id: UUID) -> Want:
    want = await session.scalar(select(Want).where(Want.id == want_id))
    if want is None:
        raise AppError("Want not found.", code="want_not_found", status_code=404)
    return want


async def get_by_idempotency(
    session: AsyncSession,
    model: Any,
    idempotency_key: str,
) -> Any | None:
    return cast(
        Any | None,
        await session.scalar(select(model).where(model.idempotency_key == idempotency_key)),
    )


def get_package_config(package: str, product_type: str) -> dict[str, Any]:
    config = PACKAGE_PRICING[package]
    if config["product_type"] != product_type:
        raise AppError(
            "Package does not match monetization product.",
            code="invalid_monetization_package",
            status_code=422,
        )
    return config


async def ensure_referral_code_available(session: AsyncSession, code: str) -> None:
    existing = await session.scalar(select(ReferralCode.id).where(ReferralCode.code == code))
    if existing:
        raise AppError(
            "Referral code already exists.", code="referral_code_exists", status_code=409
        )


def normalize_referral_code(value: str) -> str:
    cleaned = CODE_PATTERN.sub("", value.upper())[:40]
    return cleaned or "WANTED"


def normalize_money(value: Decimal | int | str) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def to_featured_want_read(placement: FeaturedWantPlacement) -> FeaturedWantPlacementRead:
    return FeaturedWantPlacementRead(
        id=placement.id,
        want_id=placement.want_id,
        client_reference=placement.client_reference,
        package=placement.package,
        status=placement.status,
        price=placement.price,
        currency=placement.currency,
        checkout_status=placement.checkout_status,
        idempotency_key=placement.idempotency_key,
        disclosure_label=placement.disclosure_label,
        integrity_policy=placement.integrity_policy,
        metadata=placement.placement_metadata,
        starts_at=placement.starts_at,
        ends_at=placement.ends_at,
        created_at=placement.created_at,
        updated_at=placement.updated_at,
    )


def to_priority_hunt_read(placement: PriorityHuntPlacement) -> PriorityHuntPlacementRead:
    return PriorityHuntPlacementRead(
        id=placement.id,
        hunt_id=placement.hunt_id,
        want_id=placement.want_id,
        client_reference=placement.client_reference,
        package=placement.package,
        priority_level=placement.priority_level,
        status=placement.status,
        price=placement.price,
        currency=placement.currency,
        checkout_status=placement.checkout_status,
        idempotency_key=placement.idempotency_key,
        disclosure_label=placement.disclosure_label,
        integrity_policy=placement.integrity_policy,
        metadata=placement.placement_metadata,
        starts_at=placement.starts_at,
        ends_at=placement.ends_at,
        created_at=placement.created_at,
        updated_at=placement.updated_at,
    )


def to_promoted_offer_read(placement: PromotedOfferPlacement) -> PromotedOfferPlacementRead:
    return PromotedOfferPlacementRead(
        id=placement.id,
        offer_id=placement.offer_id,
        provider_id=placement.provider_id,
        want_id=placement.want_id,
        client_reference=placement.client_reference,
        package=placement.package,
        status=placement.status,
        price=placement.price,
        currency=placement.currency,
        checkout_status=placement.checkout_status,
        idempotency_key=placement.idempotency_key,
        disclosure_label=placement.disclosure_label,
        integrity_policy=placement.integrity_policy,
        metadata=placement.placement_metadata,
        starts_at=placement.starts_at,
        ends_at=placement.ends_at,
        created_at=placement.created_at,
        updated_at=placement.updated_at,
    )


def to_finder_pro_read(subscription: FinderProSubscription) -> FinderProSubscriptionRead:
    return FinderProSubscriptionRead(
        id=subscription.id,
        client_reference=subscription.client_reference,
        tier=subscription.tier,
        status=subscription.status,
        monthly_price=subscription.monthly_price,
        currency=subscription.currency,
        billing_interval=subscription.billing_interval,
        checkout_status=subscription.checkout_status,
        entitlements=subscription.entitlements,
        idempotency_key=subscription.idempotency_key,
        current_period_start=subscription.current_period_start,
        current_period_end=subscription.current_period_end,
        created_at=subscription.created_at,
        updated_at=subscription.updated_at,
    )


def to_referral_code_read(referral: ReferralCode) -> ReferralCodeRead:
    return ReferralCodeRead(
        id=referral.id,
        owner_client_reference=referral.owner_client_reference,
        owner_role=referral.owner_role,
        code=referral.code,
        status=referral.status,
        reward_type=referral.reward_type,
        reward_amount=referral.reward_amount,
        currency=referral.currency,
        usage_count=referral.usage_count,
        idempotency_key=referral.idempotency_key,
        metadata=referral.referral_metadata,
        created_at=referral.created_at,
        updated_at=referral.updated_at,
    )


def to_referral_attribution_read(
    attribution: ReferralAttribution,
) -> ReferralAttributionRead:
    return ReferralAttributionRead(
        id=attribution.id,
        referral_code_id=attribution.referral_code_id,
        referred_client_reference=attribution.referred_client_reference,
        referred_role=attribution.referred_role,
        status=attribution.status,
        reward_status=attribution.reward_status,
        idempotency_key=attribution.idempotency_key,
        metadata=attribution.attribution_metadata,
        created_at=attribution.created_at,
        updated_at=attribution.updated_at,
    )


def to_sponsored_hunt_read(placement: SponsoredHuntPlacement) -> SponsoredHuntPlacementRead:
    return SponsoredHuntPlacementRead(
        id=placement.id,
        hunt_id=placement.hunt_id,
        want_id=placement.want_id,
        sponsor_reference=placement.sponsor_reference,
        sponsor_name=placement.sponsor_name,
        package=placement.package,
        status=placement.status,
        price=placement.price,
        currency=placement.currency,
        checkout_status=placement.checkout_status,
        idempotency_key=placement.idempotency_key,
        disclosure_label=placement.disclosure_label,
        integrity_policy=placement.integrity_policy,
        metadata=placement.placement_metadata,
        starts_at=placement.starts_at,
        ends_at=placement.ends_at,
        created_at=placement.created_at,
        updated_at=placement.updated_at,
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
