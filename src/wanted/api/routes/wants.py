from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.wants.schemas import (
    CreateWantRequest,
    DiscoveryWantRead,
    WantInteractionRead,
    WantInteractionRequest,
    WantPageRead,
    WantRead,
    WantSummaryRead,
)
from wanted.domains.wants.service import (
    create_want,
    follow_want,
    get_want_by_identifier,
    get_want_page,
    list_discovery_wants,
    list_wants,
    save_want,
    unfollow_want,
    unsave_want,
)

router = APIRouter(prefix="/wants", tags=["wants"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.post("", response_model=WantRead, status_code=status.HTTP_201_CREATED)
async def create(request: CreateWantRequest, session: SessionDependency) -> WantRead:
    return await create_want(session, request)


@router.get("", response_model=list[WantSummaryRead])
async def list_recent(
    session: SessionDependency,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[WantSummaryRead]:
    return await list_wants(session, limit=limit, offset=offset)


@router.get("/discovery", response_model=list[DiscoveryWantRead])
async def discover(
    session: SessionDependency,
    category_slug: str | None = None,
    q: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[DiscoveryWantRead]:
    return await list_discovery_wants(
        session,
        category_slug=category_slug,
        q=q,
        limit=limit,
        offset=offset,
    )


@router.get("/{identifier}/page", response_model=WantPageRead)
async def read_page(
    identifier: str,
    session: SessionDependency,
    public_only: bool = False,
) -> WantPageRead:
    return await get_want_page(session, identifier, public_only=public_only)


@router.post("/{identifier}/follow", response_model=WantInteractionRead)
async def follow(
    identifier: str,
    request: WantInteractionRequest,
    session: SessionDependency,
) -> WantInteractionRead:
    return await follow_want(session, identifier, request)


@router.delete("/{identifier}/follow", response_model=WantInteractionRead)
async def unfollow(
    identifier: str,
    session: SessionDependency,
    client_reference: Annotated[str, Query(min_length=1, max_length=120)] = "anonymous-local",
) -> WantInteractionRead:
    return await unfollow_want(session, identifier, client_reference=client_reference)


@router.post("/{identifier}/save", response_model=WantInteractionRead)
async def save(
    identifier: str,
    request: WantInteractionRequest,
    session: SessionDependency,
) -> WantInteractionRead:
    return await save_want(session, identifier, request)


@router.delete("/{identifier}/save", response_model=WantInteractionRead)
async def unsave(
    identifier: str,
    session: SessionDependency,
    client_reference: Annotated[str, Query(min_length=1, max_length=120)] = "anonymous-local",
) -> WantInteractionRead:
    return await unsave_want(session, identifier, client_reference=client_reference)


@router.get("/{identifier}", response_model=WantRead)
async def read(identifier: str, session: SessionDependency) -> WantRead:
    return await get_want_by_identifier(session, identifier)
