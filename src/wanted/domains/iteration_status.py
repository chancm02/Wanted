from __future__ import annotations

from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.domains.categories.models import Category
from wanted.domains.identity.models import ParticipantRole
from wanted.domains.requirements.models import RequirementDefinition, RequirementSchema


class IterationTwoStatus(BaseModel):
    status: str
    roles: int
    active_categories: int
    published_requirement_schemas: int
    requirement_definitions: int


async def get_iteration_two_status(session: AsyncSession) -> IterationTwoStatus:
    roles = await session.scalar(select(func.count()).select_from(ParticipantRole))
    active_categories = await session.scalar(
        select(func.count()).select_from(Category).where(Category.is_active.is_(True))
    )
    published_schemas = await session.scalar(
        select(func.count())
        .select_from(RequirementSchema)
        .where(RequirementSchema.status == "published")
    )
    definitions = await session.scalar(select(func.count()).select_from(RequirementDefinition))

    return IterationTwoStatus(
        status="ok",
        roles=roles or 0,
        active_categories=active_categories or 0,
        published_requirement_schemas=published_schemas or 0,
        requirement_definitions=definitions or 0,
    )
