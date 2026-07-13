from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.domains.categories.models import Category


async def list_active_categories(session: AsyncSession) -> list[Category]:
    result = await session.scalars(
        select(Category).where(Category.is_active.is_(True)).order_by(Category.sort_order)
    )
    return list(result.all())
