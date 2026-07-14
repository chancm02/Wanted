from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.monetization.schemas import (
    AttributeReferralRequest,
    CreateFeaturedWantRequest,
    CreateFinderProSubscriptionRequest,
    CreatePriorityHuntRequest,
    CreatePromotedOfferRequest,
    CreateReferralCodeRequest,
    CreateSponsoredHuntRequest,
    FeaturedWantPlacementRead,
    FinderProSubscriptionRead,
    MonetizationDashboardRead,
    PricingPackageRead,
    PriorityHuntPlacementRead,
    PromotedOfferPlacementRead,
    ReferralAttributionRead,
    ReferralCodeRead,
    SponsoredHuntPlacementRead,
)
from wanted.domains.monetization.service import (
    attribute_referral,
    create_featured_want_placement,
    create_finder_pro_subscription,
    create_priority_hunt_placement,
    create_promoted_offer_placement,
    create_referral_code,
    create_sponsored_hunt_placement,
    get_monetization_dashboard,
    list_pricing_packages,
)

router = APIRouter(prefix="/monetization", tags=["monetization"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("/dashboard", response_model=MonetizationDashboardRead)
async def dashboard(session: SessionDependency) -> MonetizationDashboardRead:
    return await get_monetization_dashboard(session)


@router.get("/pricing", response_model=list[PricingPackageRead])
async def pricing() -> list[PricingPackageRead]:
    return list_pricing_packages()


@router.post(
    "/wants/{identifier}/featured",
    response_model=FeaturedWantPlacementRead,
    status_code=status.HTTP_201_CREATED,
)
async def featured_want(
    identifier: str,
    request: CreateFeaturedWantRequest,
    session: SessionDependency,
) -> FeaturedWantPlacementRead:
    return await create_featured_want_placement(session, identifier, request)


@router.post(
    "/wants/{identifier}/priority-hunt",
    response_model=PriorityHuntPlacementRead,
    status_code=status.HTTP_201_CREATED,
)
async def priority_hunt(
    identifier: str,
    request: CreatePriorityHuntRequest,
    session: SessionDependency,
) -> PriorityHuntPlacementRead:
    return await create_priority_hunt_placement(session, identifier, request)


@router.post(
    "/providers/{provider_identifier}/offers/{offer_id}/promotion",
    response_model=PromotedOfferPlacementRead,
    status_code=status.HTTP_201_CREATED,
)
async def promoted_offer(
    provider_identifier: str,
    offer_id: UUID,
    request: CreatePromotedOfferRequest,
    session: SessionDependency,
) -> PromotedOfferPlacementRead:
    return await create_promoted_offer_placement(session, provider_identifier, offer_id, request)


@router.post(
    "/finders/pro",
    response_model=FinderProSubscriptionRead,
    status_code=status.HTTP_201_CREATED,
)
async def finder_pro(
    request: CreateFinderProSubscriptionRequest,
    session: SessionDependency,
) -> FinderProSubscriptionRead:
    return await create_finder_pro_subscription(session, request)


@router.post(
    "/referrals/codes",
    response_model=ReferralCodeRead,
    status_code=status.HTTP_201_CREATED,
)
async def referral_code(
    request: CreateReferralCodeRequest,
    session: SessionDependency,
) -> ReferralCodeRead:
    return await create_referral_code(session, request)


@router.post(
    "/referrals/attributions",
    response_model=ReferralAttributionRead,
    status_code=status.HTTP_201_CREATED,
)
async def referral_attribution(
    request: AttributeReferralRequest,
    session: SessionDependency,
) -> ReferralAttributionRead:
    return await attribute_referral(session, request)


@router.post(
    "/wants/{identifier}/sponsored-hunt",
    response_model=SponsoredHuntPlacementRead,
    status_code=status.HTTP_201_CREATED,
)
async def sponsored_hunt(
    identifier: str,
    request: CreateSponsoredHuntRequest,
    session: SessionDependency,
) -> SponsoredHuntPlacementRead:
    return await create_sponsored_hunt_placement(session, identifier, request)
