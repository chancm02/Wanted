from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.hunts.schemas import (
    HuntPageRead,
    HuntSummaryRead,
    JoinHuntRequest,
    MatchSubmissionRead,
    SubmitMatchRequest,
)
from wanted.domains.hunts.service import get_hunt_page, join_hunt, list_active_hunts, submit_match

router = APIRouter(prefix="/hunts", tags=["hunts"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("", response_model=list[HuntSummaryRead])
async def list_recent(
    session: SessionDependency,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[HuntSummaryRead]:
    return await list_active_hunts(session, limit=limit, offset=offset)


@router.get("/{identifier}", response_model=HuntPageRead)
async def read(
    identifier: str,
    session: SessionDependency,
    client_reference: Annotated[str | None, Query(min_length=1, max_length=120)] = None,
) -> HuntPageRead:
    return await get_hunt_page(session, identifier, client_reference=client_reference)


@router.post("/{identifier}/join", response_model=HuntPageRead)
async def join(
    identifier: str,
    request: JoinHuntRequest,
    session: SessionDependency,
) -> HuntPageRead:
    return await join_hunt(session, identifier, request)


@router.post(
    "/{identifier}/matches",
    response_model=MatchSubmissionRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_match(
    identifier: str,
    request: SubmitMatchRequest,
    session: SessionDependency,
) -> MatchSubmissionRead:
    return await submit_match(session, identifier, request)
