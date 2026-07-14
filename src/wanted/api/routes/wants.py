from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.wants.schemas import CreateWantRequest, WantRead, WantSummaryRead
from wanted.domains.wants.service import create_want, get_want_by_identifier, list_wants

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


@router.get("/{identifier}", response_model=WantRead)
async def read(identifier: str, session: SessionDependency) -> WantRead:
    return await get_want_by_identifier(session, identifier)
