from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any

from wanted.domains.wants.models import WantRequirement

NORMALIZE_PATTERN = re.compile(r"[^a-z0-9]+")


@dataclass(frozen=True)
class RequirementEvaluation:
    field_key: str
    result: str
    explanation: str
    desired_value: dict[str, Any]
    matched_value: dict[str, Any]


@dataclass(frozen=True)
class RequirementEvaluationSet:
    fit_score: Decimal
    evaluations: list[RequirementEvaluation]
    evaluated_requirements: int


def evaluate_candidate_against_requirements(
    requirements: Sequence[WantRequirement],
    *,
    price: Decimal | None,
    location_label: str | None,
    structured_attributes: Mapping[str, Any],
) -> RequirementEvaluationSet:
    outcomes = [
        evaluate_requirement(
            requirement,
            price=price,
            location_label=location_label,
            structured_attributes=structured_attributes,
        )
        for requirement in requirements
    ]
    if not outcomes:
        return RequirementEvaluationSet(
            fit_score=Decimal("0.00"),
            evaluations=[],
            evaluated_requirements=0,
        )

    matched = sum(1 for outcome in outcomes if outcome.result == "matched")
    partial = sum(1 for outcome in outcomes if outcome.result == "partial")
    score = (
        (Decimal(matched) + (Decimal(partial) * Decimal("0.50"))) / Decimal(len(outcomes))
    ) * 100
    return RequirementEvaluationSet(
        fit_score=score.quantize(Decimal("0.01")),
        evaluations=outcomes,
        evaluated_requirements=len(outcomes),
    )


def evaluate_requirement(
    requirement: WantRequirement,
    *,
    price: Decimal | None,
    location_label: str | None,
    structured_attributes: Mapping[str, Any],
) -> RequirementEvaluation:
    desired_value = requirement.desired_value.get("value")
    matched_value = extract_candidate_value(
        requirement.field_key,
        price=price,
        location_label=location_label,
        structured_attributes=structured_attributes,
    )
    if matched_value is None or matched_value == "":
        return RequirementEvaluation(
            field_key=requirement.field_key,
            result="missing",
            explanation="Candidate did not include this requirement field.",
            desired_value=requirement.desired_value,
            matched_value={},
        )

    result = compare_values(requirement.operator, desired_value, matched_value)
    return RequirementEvaluation(
        field_key=requirement.field_key,
        result=result,
        explanation=build_evaluation_explanation(requirement.operator, result),
        desired_value=requirement.desired_value,
        matched_value={"value": to_json_value(matched_value)},
    )


def extract_candidate_value(
    field_key: str,
    *,
    price: Decimal | None,
    location_label: str | None,
    structured_attributes: Mapping[str, Any],
) -> Any:
    if field_key in structured_attributes:
        return structured_attributes[field_key]
    if field_key in {"budget_max", "price", "max_price"}:
        return price
    if field_key in {"service_location", "delivery_region"}:
        return location_label
    return None


def compare_values(operator: str, desired_value: Any, matched_value: Any) -> str:
    if operator == "equals":
        return (
            "matched"
            if normalize_text(desired_value) == normalize_text(matched_value)
            else "not_matched"
        )
    if operator == "contains":
        desired = normalize_text(desired_value)
        matched = normalize_text(matched_value)
        return "matched" if desired in matched or matched in desired else "not_matched"
    if operator == "gte":
        return compare_decimal(
            matched_value, desired_value, lambda matched, desired: matched >= desired
        )
    if operator == "lte":
        return compare_decimal(
            matched_value, desired_value, lambda matched, desired: matched <= desired
        )
    if operator in {"within_radius", "in"}:
        return "partial" if matched_value else "missing"
    return "partial"


def compare_decimal(
    left: Any,
    right: Any,
    predicate: Callable[[Decimal, Decimal], bool],
) -> str:
    try:
        return "matched" if predicate(Decimal(str(left)), Decimal(str(right))) else "not_matched"
    except (InvalidOperation, ValueError):
        return "not_matched"


def normalize_text(value: Any) -> str:
    return NORMALIZE_PATTERN.sub(" ", str(value).lower()).strip()


def build_evaluation_explanation(operator: str, result: str) -> str:
    if result == "matched":
        return f"Candidate satisfied the {operator} requirement."
    if result == "partial":
        return f"Candidate supplied data for the {operator} requirement."
    if result == "missing":
        return "Candidate did not include this requirement."
    return f"Candidate did not satisfy the {operator} requirement."


def to_json_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return str(value.quantize(Decimal("0.01")))
    if isinstance(value, Mapping):
        return {str(key): to_json_value(item) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [to_json_value(item) for item in value]
    return value
