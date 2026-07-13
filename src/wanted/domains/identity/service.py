from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.domains.identity.models import ParticipantRole


async def list_roles(session: AsyncSession) -> list[ParticipantRole]:
    result = await session.scalars(select(ParticipantRole).order_by(ParticipantRole.role_key))
    return list(result.all())
