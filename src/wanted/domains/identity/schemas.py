from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, ConfigDict


class RoleRead(BaseModel):
    id: UUID
    role_key: str
    display_name: str
    description: str
    is_active: bool
    is_system: bool

    model_config = ConfigDict(from_attributes=True)
