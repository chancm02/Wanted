from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.providers.schemas import (
    CreateProviderRequest,
    CreateProviderSubscriptionRequest,
    LeadUnlockRead,
    LeadUnlockRequest,
    OfferSubmissionRead,
    ProviderOpportunityRead,
    ProviderProfileRead,
    ProviderSubscriptionRead,
    SubmitOfferRequest,
)
from wanted.domains.providers.service import (
    create_provider_profile,
    create_provider_subscription,
    get_provider_profile,
    list_provider_offers,
    list_provider_opportunities,
    list_provider_profiles,
    request_lead_unlock,
    submit_offer,
)

router = APIRouter(prefix="/providers", tags=["providers"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.post("", response_model=ProviderProfileRead, status_code=status.HTTP_201_CREATED)
async def create(
    request: CreateProviderRequest,
    session: SessionDependency,
) -> ProviderProfileRead:
    return await create_provider_profile(session, request)


@router.get("", response_model=list[ProviderProfileRead])
async def list_recent(
    session: SessionDependency,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ProviderProfileRead]:
    return await list_provider_profiles(session, limit=limit, offset=offset)


@router.get("/opportunities", response_model=list[ProviderOpportunityRead])
async def opportunities(
    session: SessionDependency,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ProviderOpportunityRead]:
    return await list_provider_opportunities(session, limit=limit, offset=offset)


@router.get("/{identifier}", response_model=ProviderProfileRead)
async def read(identifier: str, session: SessionDependency) -> ProviderProfileRead:
    return await get_provider_profile(session, identifier)


@router.post("/{identifier}/subscriptions", response_model=ProviderSubscriptionRead)
async def subscribe(
    identifier: str,
    request: CreateProviderSubscriptionRequest,
    session: SessionDependency,
) -> ProviderSubscriptionRead:
    return await create_provider_subscription(session, identifier, request)


@router.get("/{identifier}/offers", response_model=list[OfferSubmissionRead])
async def offers(
    identifier: str,
    session: SessionDependency,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[OfferSubmissionRead]:
    return await list_provider_offers(session, identifier, limit=limit, offset=offset)


@router.post(
    "/{identifier}/offers/{want_identifier}",
    response_model=OfferSubmissionRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_offer(
    identifier: str,
    want_identifier: str,
    request: SubmitOfferRequest,
    session: SessionDependency,
) -> OfferSubmissionRead:
    return await submit_offer(session, identifier, want_identifier, request)


@router.post("/{identifier}/lead-unlocks", response_model=LeadUnlockRead)
async def unlock_lead(
    identifier: str,
    request: LeadUnlockRequest,
    session: SessionDependency,
) -> LeadUnlockRead:
    return await request_lead_unlock(session, identifier, request)
