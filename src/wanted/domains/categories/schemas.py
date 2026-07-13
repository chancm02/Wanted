from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, ConfigDict


class CategoryRead(BaseModel):
    id: UUID
    slug: str
    name: str
    description: str
    sort_order: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
