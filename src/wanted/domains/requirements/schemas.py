from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class RequirementDefinitionRead(BaseModel):
    id: UUID
    field_key: str
    display_label: str
    data_type: str
    allowed_operators: list[str]
    allowed_values: list[Any]
    validation_rules: dict[str, Any]
    units: str | None
    is_required: bool
    is_searchable: bool
    is_filterable: bool
    is_comparable: bool
    evidence_requirements: dict[str, Any]
    verification_method: str | None
    display_config: dict[str, Any]
    sort_order: int

    model_config = ConfigDict(from_attributes=True)


class RequirementSchemaRead(BaseModel):
    id: UUID
    category_id: UUID
    category_slug: str
    version: int
    status: str
    display_name: str
    description: str
    definitions: list[RequirementDefinitionRead]

    model_config = ConfigDict(from_attributes=True)
