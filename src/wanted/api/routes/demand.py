from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.demand.schemas import (
    DemandActionRead,
    DemandClusterSummaryRead,
    DemandForWantRead,
    JoinDemandRequest,
)
from wanted.domains.demand.service import get_demand_for_want, join_demand, list_demand_clusters

router = APIRouter(prefix="/demand", tags=["demand"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("/clusters", response_model=list[DemandClusterSummaryRead])
async def clusters(
    session: SessionDependency,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[DemandClusterSummaryRead]:
    return await list_demand_clusters(session, limit=limit, offset=offset)


@router.get("/wants/{identifier}", response_model=DemandForWantRead)
async def want_demand(identifier: str, session: SessionDependency) -> DemandForWantRead:
    return await get_demand_for_want(session, identifier)


@router.post("/wants/{identifier}/join", response_model=DemandActionRead)
async def join(
    identifier: str, request: JoinDemandRequest, session: SessionDependency
) -> DemandActionRead:
    return await join_demand(session, identifier, request)
