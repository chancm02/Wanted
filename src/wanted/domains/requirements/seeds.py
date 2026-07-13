from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class RequirementDefinitionSeed:
    category_slug: str
    field_key: str
    display_label: str
    data_type: str
    allowed_operators: tuple[str, ...]
    sort_order: int
    is_required: bool = False
    units: str | None = None
    allowed_values: tuple[Any, ...] = ()
    validation_rules: dict[str, Any] = field(default_factory=dict)
    evidence_requirements: dict[str, Any] = field(default_factory=dict)
    verification_method: str | None = None


LAUNCH_REQUIREMENT_DEFINITIONS: tuple[RequirementDefinitionSeed, ...] = (
    RequirementDefinitionSeed("vehicles", "make", "Make", "text", ("equals", "contains"), 10, True),
    RequirementDefinitionSeed("vehicles", "model", "Model", "text", ("equals", "contains"), 20),
    RequirementDefinitionSeed(
        "vehicles", "model_year_min", "Minimum Year", "integer", ("gte",), 30
    ),
    RequirementDefinitionSeed(
        "vehicles", "max_mileage", "Maximum Mileage", "integer", ("lte",), 40, units="miles"
    ),
    RequirementDefinitionSeed(
        "vehicles", "budget_max", "Maximum Budget", "money", ("lte",), 50, units="USD"
    ),
    RequirementDefinitionSeed(
        "hard-to-find-collectibles",
        "item_name",
        "Item Name",
        "text",
        ("equals", "contains"),
        10,
        True,
    ),
    RequirementDefinitionSeed(
        "hard-to-find-collectibles",
        "brand_or_maker",
        "Brand or Maker",
        "text",
        ("equals", "contains"),
        20,
    ),
    RequirementDefinitionSeed(
        "hard-to-find-collectibles",
        "condition",
        "Condition",
        "enum",
        ("equals", "in"),
        30,
        allowed_values=("new", "excellent", "good", "fair", "any"),
    ),
    RequirementDefinitionSeed(
        "hard-to-find-collectibles",
        "authenticity_required",
        "Authenticity Required",
        "boolean",
        ("equals",),
        40,
        evidence_requirements={"accepted": ["certificate", "serial_number", "seller_history"]},
    ),
    RequirementDefinitionSeed(
        "local-services",
        "service_type",
        "Service Type",
        "text",
        ("equals", "contains"),
        10,
        True,
    ),
    RequirementDefinitionSeed(
        "local-services",
        "project_scope",
        "Project Scope",
        "text",
        ("contains",),
        20,
    ),
    RequirementDefinitionSeed(
        "local-services",
        "service_location",
        "Service Location",
        "location",
        ("within_radius", "equals"),
        30,
        True,
    ),
    RequirementDefinitionSeed(
        "local-services",
        "license_required",
        "License Required",
        "boolean",
        ("equals",),
        40,
        verification_method="manual_document_review",
    ),
    RequirementDefinitionSeed(
        "equipment-business-sourcing",
        "asset_type",
        "Asset Type",
        "text",
        ("equals", "contains"),
        10,
        True,
    ),
    RequirementDefinitionSeed(
        "equipment-business-sourcing",
        "capacity_or_size",
        "Capacity or Size",
        "text",
        ("equals", "contains", "gte", "lte"),
        20,
    ),
    RequirementDefinitionSeed(
        "equipment-business-sourcing",
        "age_or_hours_max",
        "Maximum Age or Hours",
        "number",
        ("lte",),
        30,
    ),
    RequirementDefinitionSeed(
        "equipment-business-sourcing",
        "delivery_region",
        "Delivery or Service Region",
        "location",
        ("within_radius", "equals"),
        40,
    ),
)
