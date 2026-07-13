from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.categories.schemas import CategoryRead
from wanted.domains.categories.service import list_active_categories
from wanted.domains.requirements.schemas import RequirementSchemaRead
from wanted.domains.requirements.service import get_latest_published_schema

router = APIRouter(prefix="/categories", tags=["categories"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("", response_model=list[CategoryRead])
async def categories(session: SessionDependency) -> list[CategoryRead]:
    return [
        CategoryRead.model_validate(category) for category in await list_active_categories(session)
    ]


@router.get("/{category_slug}/requirement-schema", response_model=RequirementSchemaRead)
async def category_requirement_schema(
    category_slug: str,
    session: SessionDependency,
) -> RequirementSchemaRead:
    return await get_latest_published_schema(session, category_slug)
