from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.identity.schemas import RoleRead
from wanted.domains.identity.service import list_roles

router = APIRouter(prefix="/identity", tags=["identity"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("/roles", response_model=list[RoleRead])
async def roles(session: SessionDependency) -> list[RoleRead]:
    return [RoleRead.model_validate(role) for role in await list_roles(session)]
