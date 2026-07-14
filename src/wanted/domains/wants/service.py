from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Any
from uuid import UUID

from sqlalchemy import delete, func, literal, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.core.time import utc_now
from wanted.db.transactions import transaction
from wanted.domains.categories.models import Category
from wanted.domains.hunts.models import Hunt
from wanted.domains.requirements.models import RequirementDefinition, RequirementSchema
from wanted.domains.wants.models import (
    SavedWant,
    Want,
    WantActivityEvent,
    WantFollow,
    WantRequirement,
)
from wanted.domains.wants.schemas import (
    CreateWantRequest,
    DiscoveryWantRead,
    WantActivityEventRead,
    WantInteractionRead,
    WantInteractionRequest,
    WantPageRead,
    WantRead,
    WantRequirementRead,
    WantSummaryRead,
)

SLUG_PATTERN = re.compile(r"[^a-z0-9]+")


async def create_want(session: AsyncSession, request: CreateWantRequest) -> WantRead:
    category = await get_active_category(session, request.category_slug)
    schema = await get_latest_schema_for_category(session, category.id)
    definitions = await get_schema_definitions(session, schema.id)
    requirements = build_want_requirements(request, definitions)

    required_fields = {
        definition.field_key for definition in definitions.values() if definition.is_required
    }
    provided_fields = {requirement.field_key for requirement in requirements}
    missing_fields = sorted(required_fields - provided_fields)
    if missing_fields:
        raise AppError(
            f"Missing required requirement fields: {', '.join(missing_fields)}.",
            code="missing_required_requirements",
            status_code=422,
        )

    slug = await generate_unique_slug(session, request.title)
    now = utc_now()

    want = Want(
        category_id=category.id,
        requirement_schema_id=schema.id,
        want_type=request.want_type,
        status=request.status,
        visibility=request.visibility,
        slug=slug,
        title=request.title.strip(),
        description=request.description.strip(),
        original_request=request.original_request.strip(),
        success_criteria=request.success_criteria.strip() if request.success_criteria else None,
        budget_min=request.budget_min,
        budget_max=request.budget_max,
        currency=request.currency.upper(),
        purchase_readiness=request.purchase_readiness,
        location_label=request.location_label.strip() if request.location_label else None,
        search_radius_miles=request.search_radius_miles,
        remote_allowed=request.remote_allowed,
        shipping_allowed=request.shipping_allowed,
        deadline=request.deadline,
        urgency=request.urgency,
        published_at=now if request.status == "published" else None,
    )

    async with transaction(session):
        session.add(want)
        await session.flush()
        for requirement in requirements:
            requirement.want_id = want.id
            session.add(requirement)
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="want_created",
                summary="Want created.",
                event_data={"status": request.status, "visibility": request.visibility},
            )
        )
        if request.status == "published":
            session.add(
                Hunt(
                    want_id=want.id,
                    visibility=request.visibility,
                    deadline=request.deadline,
                    coverage_summary={"source": "want_created"},
                )
            )
            session.add(
                WantActivityEvent(
                    want_id=want.id,
                    event_type="hunt_started",
                    summary="Hunt started.",
                    event_data={"visibility": request.visibility},
                )
            )
            session.add(
                WantActivityEvent(
                    want_id=want.id,
                    event_type="want_published",
                    summary="Want published.",
                    event_data={"visibility": request.visibility},
                )
            )
        await session.flush()

    return await get_want_by_id(session, want.id)


async def list_wants(
    session: AsyncSession, *, limit: int = 25, offset: int = 0
) -> list[WantSummaryRead]:
    result = await session.execute(
        select(Want, Category.slug)
        .join(Category, Want.category_id == Category.id)
        .order_by(Want.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return [
        WantSummaryRead(
            id=want.id,
            category_slug=category_slug,
            status=want.status,
            visibility=want.visibility,
            slug=want.slug,
            title=want.title,
            budget_max=want.budget_max,
            currency=want.currency,
            location_label=want.location_label,
            urgency=want.urgency,
            created_at=want.created_at,
        )
        for want, category_slug in result.all()
    ]


async def list_discovery_wants(
    session: AsyncSession,
    *,
    category_slug: str | None = None,
    q: str | None = None,
    limit: int = 25,
    offset: int = 0,
) -> list[DiscoveryWantRead]:
    follower_counts = (
        select(WantFollow.want_id, func.count(WantFollow.id).label("follower_count"))
        .group_by(WantFollow.want_id)
        .subquery()
    )
    save_counts = (
        select(SavedWant.want_id, func.count(SavedWant.id).label("save_count"))
        .group_by(SavedWant.want_id)
        .subquery()
    )
    latest_activity = (
        select(
            WantActivityEvent.want_id,
            func.max(WantActivityEvent.created_at).label("latest_activity_at"),
        )
        .group_by(WantActivityEvent.want_id)
        .subquery()
    )

    stmt = (
        select(
            Want,
            Category.slug,
            func.coalesce(follower_counts.c.follower_count, literal(0)),
            func.coalesce(save_counts.c.save_count, literal(0)),
            latest_activity.c.latest_activity_at,
        )
        .join(Category, Want.category_id == Category.id)
        .outerjoin(follower_counts, follower_counts.c.want_id == Want.id)
        .outerjoin(save_counts, save_counts.c.want_id == Want.id)
        .outerjoin(latest_activity, latest_activity.c.want_id == Want.id)
        .where(Want.status == "published")
        .where(Want.visibility == "public")
        .order_by(Want.published_at.desc().nullslast(), Want.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    if category_slug:
        stmt = stmt.where(Category.slug == category_slug)

    if q and q.strip():
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(or_(Want.title.ilike(pattern), Want.description.ilike(pattern)))

    rows = await session.execute(stmt)
    return [
        DiscoveryWantRead(
            id=want.id,
            category_slug=category_slug_value,
            status=want.status,
            visibility=want.visibility,
            slug=want.slug,
            title=want.title,
            budget_max=want.budget_max,
            currency=want.currency,
            location_label=want.location_label,
            urgency=want.urgency,
            created_at=want.created_at,
            follower_count=int(follower_count),
            save_count=int(save_count),
            latest_activity_at=latest_activity_at,
        )
        for want, category_slug_value, follower_count, save_count, latest_activity_at in rows.all()
    ]


async def get_want_page(
    session: AsyncSession,
    identifier: str,
    *,
    public_only: bool = False,
) -> WantPageRead:
    want = await get_want_by_identifier(session, identifier)
    if public_only and (want.status != "published" or want.visibility != "public"):
        raise AppError("Want not found.", code="want_not_found", status_code=404)
    return await build_want_page(session, want, is_public_page=public_only)


async def build_want_page(
    session: AsyncSession,
    want: WantRead,
    *,
    is_public_page: bool,
) -> WantPageRead:
    follower_count, save_count = await get_interaction_counts(session, want.id)
    activity = await list_want_activity(session, want.id, limit=12)
    return WantPageRead(
        want=want,
        follower_count=follower_count,
        save_count=save_count,
        activity=activity,
        is_public_page=is_public_page,
    )


async def list_want_activity(
    session: AsyncSession,
    want_id: UUID,
    *,
    limit: int = 20,
) -> list[WantActivityEventRead]:
    events = await session.scalars(
        select(WantActivityEvent)
        .where(WantActivityEvent.want_id == want_id)
        .order_by(WantActivityEvent.created_at.desc())
        .limit(limit)
    )
    return [
        WantActivityEventRead(
            id=event.id,
            event_type=event.event_type,
            summary=event.summary,
            event_data=event.event_data,
            created_at=event.created_at,
        )
        for event in events.all()
    ]


async def follow_want(
    session: AsyncSession,
    identifier: str,
    request: WantInteractionRequest,
) -> WantInteractionRead:
    want = await get_discoverable_want_by_identifier(session, identifier)
    existing = await session.scalar(
        select(WantFollow)
        .where(WantFollow.want_id == want.id)
        .where(WantFollow.client_reference == request.client_reference)
    )

    if existing is None:
        async with transaction(session):
            session.add(WantFollow(want_id=want.id, client_reference=request.client_reference))
            session.add(
                WantActivityEvent(
                    want_id=want.id,
                    event_type="want_followed",
                    summary="Want followed.",
                    event_data={"client_reference": request.client_reference},
                )
            )

    return await get_interaction_state(session, want.id, request.client_reference)


async def unfollow_want(
    session: AsyncSession,
    identifier: str,
    *,
    client_reference: str,
) -> WantInteractionRead:
    want = await get_discoverable_want_by_identifier(session, identifier)
    async with transaction(session):
        await session.execute(
            delete(WantFollow)
            .where(WantFollow.want_id == want.id)
            .where(WantFollow.client_reference == client_reference)
        )
    return await get_interaction_state(session, want.id, client_reference)


async def save_want(
    session: AsyncSession,
    identifier: str,
    request: WantInteractionRequest,
) -> WantInteractionRead:
    want = await get_discoverable_want_by_identifier(session, identifier)
    existing = await session.scalar(
        select(SavedWant)
        .where(SavedWant.want_id == want.id)
        .where(SavedWant.client_reference == request.client_reference)
    )

    if existing is None:
        async with transaction(session):
            session.add(SavedWant(want_id=want.id, client_reference=request.client_reference))
            session.add(
                WantActivityEvent(
                    want_id=want.id,
                    event_type="want_saved",
                    summary="Want saved.",
                    event_data={"client_reference": request.client_reference},
                )
            )

    return await get_interaction_state(session, want.id, request.client_reference)


async def unsave_want(
    session: AsyncSession,
    identifier: str,
    *,
    client_reference: str,
) -> WantInteractionRead:
    want = await get_discoverable_want_by_identifier(session, identifier)
    async with transaction(session):
        await session.execute(
            delete(SavedWant)
            .where(SavedWant.want_id == want.id)
            .where(SavedWant.client_reference == client_reference)
        )
    return await get_interaction_state(session, want.id, client_reference)


async def get_want_by_identifier(session: AsyncSession, identifier: str) -> WantRead:
    try:
        want_id = UUID(identifier)
    except ValueError:
        return await get_want_by_slug(session, identifier)
    return await get_want_by_id(session, want_id)


async def get_discoverable_want_by_identifier(session: AsyncSession, identifier: str) -> WantRead:
    want = await get_want_by_identifier(session, identifier)
    if want.status != "published" or want.visibility != "public":
        raise AppError("Want not found.", code="want_not_found", status_code=404)
    return want


async def get_want_by_id(session: AsyncSession, want_id: UUID) -> WantRead:
    row = (
        await session.execute(
            select(Want, Category.slug)
            .join(Category, Want.category_id == Category.id)
            .where(Want.id == want_id)
        )
    ).first()
    if row is None:
        raise AppError("Want not found.", code="want_not_found", status_code=404)
    want, category_slug = row
    return await to_want_read(session, want, category_slug)


async def get_want_by_slug(session: AsyncSession, slug: str) -> WantRead:
    row = (
        await session.execute(
            select(Want, Category.slug)
            .join(Category, Want.category_id == Category.id)
            .where(Want.slug == slug)
        )
    ).first()
    if row is None:
        raise AppError("Want not found.", code="want_not_found", status_code=404)
    want, category_slug = row
    return await to_want_read(session, want, category_slug)


async def to_want_read(session: AsyncSession, want: Want, category_slug: str) -> WantRead:
    requirement_result = await session.scalars(
        select(WantRequirement)
        .where(WantRequirement.want_id == want.id)
        .order_by(WantRequirement.field_key)
    )
    return WantRead(
        id=want.id,
        creator_account_id=want.creator_account_id,
        category_id=want.category_id,
        category_slug=category_slug,
        requirement_schema_id=want.requirement_schema_id,
        want_type=want.want_type,
        status=want.status,
        visibility=want.visibility,
        slug=want.slug,
        title=want.title,
        description=want.description,
        original_request=want.original_request,
        success_criteria=want.success_criteria,
        budget_min=want.budget_min,
        budget_max=want.budget_max,
        currency=want.currency,
        purchase_readiness=want.purchase_readiness,
        seeker_verification_status=want.seeker_verification_status,
        location_label=want.location_label,
        search_radius_miles=want.search_radius_miles,
        remote_allowed=want.remote_allowed,
        shipping_allowed=want.shipping_allowed,
        deadline=want.deadline,
        urgency=want.urgency,
        created_at=want.created_at,
        updated_at=want.updated_at,
        published_at=want.published_at,
        requirements=[
            WantRequirementRead.model_validate(requirement)
            for requirement in requirement_result.all()
        ],
    )


async def get_interaction_counts(session: AsyncSession, want_id: UUID) -> tuple[int, int]:
    follower_count = await session.scalar(
        select(func.count(WantFollow.id)).where(WantFollow.want_id == want_id)
    )
    save_count = await session.scalar(
        select(func.count(SavedWant.id)).where(SavedWant.want_id == want_id)
    )
    return int(follower_count or 0), int(save_count or 0)


async def get_interaction_state(
    session: AsyncSession,
    want_id: UUID,
    client_reference: str,
) -> WantInteractionRead:
    follower_count, save_count = await get_interaction_counts(session, want_id)
    is_following = await session.scalar(
        select(WantFollow.id)
        .where(WantFollow.want_id == want_id)
        .where(WantFollow.client_reference == client_reference)
    )
    is_saved = await session.scalar(
        select(SavedWant.id)
        .where(SavedWant.want_id == want_id)
        .where(SavedWant.client_reference == client_reference)
    )
    return WantInteractionRead(
        want_id=want_id,
        client_reference=client_reference,
        is_following=is_following is not None,
        is_saved=is_saved is not None,
        follower_count=follower_count,
        save_count=save_count,
    )


async def get_active_category(session: AsyncSession, category_slug: str) -> Category:
    category = await session.scalar(
        select(Category).where(Category.slug == category_slug).where(Category.is_active.is_(True))
    )
    if category is None:
        raise AppError("Category not found.", code="category_not_found", status_code=404)
    return category


async def get_latest_schema_for_category(
    session: AsyncSession, category_id: UUID
) -> RequirementSchema:
    schema = await session.scalar(
        select(RequirementSchema)
        .where(RequirementSchema.category_id == category_id)
        .where(RequirementSchema.status == "published")
        .order_by(RequirementSchema.version.desc())
        .limit(1)
    )
    if schema is None:
        raise AppError(
            "No published requirement schema exists for this category.",
            code="requirement_schema_not_found",
            status_code=404,
        )
    return schema


async def get_schema_definitions(
    session: AsyncSession,
    schema_id: UUID,
) -> dict[str, RequirementDefinition]:
    definitions = await session.scalars(
        select(RequirementDefinition).where(RequirementDefinition.schema_id == schema_id)
    )
    return {definition.field_key: definition for definition in definitions.all()}


def build_want_requirements(
    request: CreateWantRequest,
    definitions: dict[str, RequirementDefinition],
) -> list[WantRequirement]:
    requirements: list[WantRequirement] = []
    seen_fields: set[str] = set()

    for requirement in request.requirements:
        if requirement.field_key in seen_fields:
            raise AppError(
                f"Duplicate requirement field: {requirement.field_key}.",
                code="duplicate_requirement_field",
                status_code=422,
            )
        seen_fields.add(requirement.field_key)

        definition = definitions.get(requirement.field_key)
        if definition is None:
            raise AppError(
                f"Unknown requirement field: {requirement.field_key}.",
                code="unknown_requirement_field",
                status_code=422,
            )
        if requirement.operator not in definition.allowed_operators:
            raise AppError(
                f"Operator {requirement.operator} is not allowed for {requirement.field_key}.",
                code="invalid_requirement_operator",
                status_code=422,
            )

        normalized_value = normalize_requirement_value(definition, requirement.desired_value)
        if normalized_value is None:
            continue

        requirements.append(
            WantRequirement(
                requirement_definition_id=definition.id,
                field_key=definition.field_key,
                operator=requirement.operator,
                desired_value={"value": normalized_value},
                importance=requirement.importance,
                weight=requirement.weight,
                flexibility=requirement.flexibility,
                evidence=requirement.evidence,
            )
        )

    return requirements


def normalize_requirement_value(definition: RequirementDefinition, value: Any) -> Any:
    if value is None or value == "":
        return None

    if definition.data_type in {"text", "location"}:
        return str(value).strip()

    if definition.data_type == "integer":
        try:
            return int(value)
        except (TypeError, ValueError) as exc:
            raise invalid_value(definition.field_key, "integer") from exc

    if definition.data_type in {"number", "money"}:
        try:
            return str(Decimal(str(value)).quantize(Decimal("0.01")))
        except (InvalidOperation, ValueError) as exc:
            raise invalid_value(definition.field_key, definition.data_type) from exc

    if definition.data_type == "boolean":
        if isinstance(value, bool):
            return value
        if str(value).lower() in {"true", "1", "yes"}:
            return True
        if str(value).lower() in {"false", "0", "no"}:
            return False
        raise invalid_value(definition.field_key, "boolean")

    if definition.data_type == "enum":
        if value not in definition.allowed_values:
            raise invalid_value(definition.field_key, "allowed value")
        return value

    return value


def invalid_value(field_key: str, expected: str) -> AppError:
    return AppError(
        f"Requirement {field_key} must be a valid {expected}.",
        code="invalid_requirement_value",
        status_code=422,
    )


async def generate_unique_slug(session: AsyncSession, title: str) -> str:
    base_slug = SLUG_PATTERN.sub("-", title.lower()).strip("-")[:140] or "want"
    candidate = base_slug
    suffix = 2

    while await session.scalar(select(Want.id).where(Want.slug == candidate)):
        candidate = f"{base_slug}-{suffix}"
        suffix += 1

    return candidate
