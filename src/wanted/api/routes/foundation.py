from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.iteration_status import IterationTwoStatus, get_iteration_two_status

router = APIRouter(prefix="/foundation", tags=["foundation"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("/iteration-2", response_model=IterationTwoStatus)
async def iteration_two(session: SessionDependency) -> IterationTwoStatus:
    return await get_iteration_two_status(session)
