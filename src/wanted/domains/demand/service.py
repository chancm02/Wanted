from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.core.time import utc_now
from wanted.db.transactions import transaction
from wanted.domains.categories.models import Category
from wanted.domains.demand.models import (
    BuyingGroup,
    BuyingGroupMember,
    DemandCluster,
    DemandClusterMember,
    DemandJoin,
    DerivedWant,
)
from wanted.domains.demand.schemas import (
    BuyingGroupMemberRead,
    BuyingGroupRead,
    DemandActionRead,
    DemandClusterRead,
    DemandClusterSummaryRead,
    DemandForWantRead,
    DemandJoinRead,
    DerivedWantRead,
    JoinDemandRequest,
)
from wanted.domains.wants.models import Want, WantActivityEvent, WantRequirement
from wanted.domains.wants.schemas import WantRead, WantSummaryRead
from wanted.domains.wants.service import get_discoverable_want_by_identifier, get_want_by_id

SLUG_PATTERN = re.compile(r"[^a-z0-9]+")


async def list_demand_clusters(
    session: AsyncSession,
    *,
    limit: int = 25,
    offset: int = 0,
) -> list[DemandClusterSummaryRead]:
    await bootstrap_demand_clusters(session)

    join_counts = (
        select(DemandJoin.cluster_id, func.count(DemandJoin.id).label("join_count"))
        .where(DemandJoin.status == "active")
        .group_by(DemandJoin.cluster_id)
        .subquery()
    )
    derived_counts = (
        select(DerivedWant.cluster_id, func.count(DerivedWant.id).label("derived_count"))
        .group_by(DerivedWant.cluster_id)
        .subquery()
    )
    rows = await session.execute(
        select(
            DemandCluster,
            Want,
            Category.slug,
            func.coalesce(join_counts.c.join_count, 0),
            func.coalesce(derived_counts.c.derived_count, 0),
            BuyingGroup,
        )
        .join(Want, DemandCluster.parent_want_id == Want.id)
        .join(Category, DemandCluster.category_id == Category.id)
        .outerjoin(join_counts, join_counts.c.cluster_id == DemandCluster.id)
        .outerjoin(derived_counts, derived_counts.c.cluster_id == DemandCluster.id)
        .outerjoin(BuyingGroup, BuyingGroup.cluster_id == DemandCluster.id)
        .where(DemandCluster.status == "active")
        .order_by(DemandCluster.demand_count.desc(), DemandCluster.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    return [
        DemandClusterSummaryRead(
            cluster=to_cluster_read(cluster),
            root_want=to_want_summary(want, category_slug),
            join_count=int(join_count),
            derived_want_count=int(derived_count),
            buying_group=to_buying_group_read(buying_group) if buying_group else None,
        )
        for cluster, want, category_slug, join_count, derived_count, buying_group in rows.all()
    ]


async def get_demand_for_want(session: AsyncSession, identifier: str) -> DemandForWantRead:
    want = await get_discoverable_want_by_identifier(session, identifier)
    cluster = await ensure_cluster_for_want(session, want)
    await refresh_cluster_counts(session, cluster.id)

    joins = await session.scalars(
        select(DemandJoin)
        .where(DemandJoin.cluster_id == cluster.id)
        .where(DemandJoin.status == "active")
        .order_by(DemandJoin.created_at.desc())
        .limit(12)
    )
    derived_rows = await session.scalars(
        select(DerivedWant)
        .where(DerivedWant.cluster_id == cluster.id)
        .order_by(DerivedWant.created_at.desc())
        .limit(12)
    )
    buying_group = await session.scalar(
        select(BuyingGroup).where(BuyingGroup.cluster_id == cluster.id)
    )

    derived_reads: list[DerivedWantRead] = []
    for derived in derived_rows.all():
        derived_want = await get_want_summary_by_id(session, derived.derived_want_id)
        derived_reads.append(to_derived_want_read(derived, want=derived_want))

    return DemandForWantRead(
        cluster=to_cluster_read(cluster),
        root_want=want,
        join_count=await count_cluster_joins(session, cluster.id),
        derived_want_count=await count_cluster_derived_wants(session, cluster.id),
        buying_group=to_buying_group_read(buying_group) if buying_group else None,
        recent_joins=[to_demand_join_read(join) for join in joins.all()],
        derived_wants=derived_reads,
    )


async def join_demand(
    session: AsyncSession,
    identifier: str,
    request: JoinDemandRequest,
) -> DemandActionRead:
    want = await get_discoverable_want_by_identifier(session, identifier)
    cluster = await ensure_cluster_for_want(session, want)
    source_requirements = await get_requirement_models(session, want.id)
    requirement_overrides = build_requirement_overrides(request)
    compatibility_score = score_requirement_compatibility(
        source_requirements, requirement_overrides
    )

    existing_join = await session.scalar(
        select(DemandJoin)
        .where(DemandJoin.want_id == want.id)
        .where(DemandJoin.client_reference == request.client_reference)
    )
    derived_want_read: WantRead | None = None
    buying_group: BuyingGroup | None = None
    buying_group_member: BuyingGroupMember | None = None

    async with transaction(session):
        if existing_join is None:
            existing_join = DemandJoin(
                cluster_id=cluster.id,
                want_id=want.id,
                client_reference=request.client_reference,
            )
            session.add(existing_join)
            await session.flush()

        existing_join.intent_type = request.intent_type
        existing_join.status = "active"
        existing_join.compatibility_score = compatibility_score
        existing_join.personalized_requirements = requirement_overrides
        existing_join.note = clean_optional(request.note)
        existing_join.updated_at = utc_now()

        if request.intent_type == "personalize":
            derived_want = await ensure_derived_want(
                session,
                source_want=want,
                source_requirements=source_requirements,
                cluster=cluster,
                demand_join=existing_join,
                request=request,
                requirement_overrides=requirement_overrides,
            )
            derived_want_read = await to_want_read_from_model(session, derived_want)

        if request.intent_type == "buying_group":
            buying_group = await ensure_buying_group(session, cluster, want)
            buying_group_member = await ensure_buying_group_member(
                session,
                buying_group=buying_group,
                demand_join=existing_join,
                request=request,
                requirement_overrides=requirement_overrides,
            )

        cluster.demand_count = await calculate_cluster_demand_count(session, cluster.id)
        cluster.buying_group_status = (
            buying_group.status if buying_group else cluster.buying_group_status
        )
        cluster.updated_at = utc_now()
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="demand_joined",
                summary="Someone clicked I Want This Too.",
                event_data={
                    "client_reference": request.client_reference,
                    "intent_type": request.intent_type,
                    "compatibility_score": str(compatibility_score),
                },
            )
        )

    refreshed_cluster = await session.scalar(
        select(DemandCluster).where(DemandCluster.id == cluster.id)
    )
    if refreshed_cluster is None:
        raise AppError(
            "Demand cluster not found.", code="demand_cluster_not_found", status_code=404
        )

    return DemandActionRead(
        cluster=to_cluster_read(refreshed_cluster),
        join=to_demand_join_read(existing_join),
        derived_want=derived_want_read,
        buying_group=to_buying_group_read(buying_group) if buying_group else None,
        buying_group_member=to_buying_group_member_read(buying_group_member)
        if buying_group_member
        else None,
    )


async def bootstrap_demand_clusters(session: AsyncSession) -> None:
    rows = await session.execute(
        select(Want)
        .outerjoin(DemandCluster, DemandCluster.parent_want_id == Want.id)
        .where(DemandCluster.id.is_(None))
        .where(Want.status == "published")
        .where(Want.visibility == "public")
    )
    wants = rows.scalars().all()
    if not wants:
        return

    async with transaction(session):
        for want in wants:
            cluster = build_cluster_for_want(want, category_slug=None)
            session.add(cluster)
            await session.flush()
            session.add(
                DemandClusterMember(
                    cluster_id=cluster.id,
                    want_id=want.id,
                    member_type="origin",
                    compatibility_score=Decimal("100.00"),
                )
            )


async def ensure_cluster_for_want(session: AsyncSession, want: WantRead) -> DemandCluster:
    cluster = await session.scalar(
        select(DemandCluster).where(DemandCluster.parent_want_id == want.id)
    )
    if cluster:
        return cluster

    cluster = DemandCluster(
        category_id=want.category_id,
        parent_want_id=want.id,
        cluster_key=f"want-{want.slug}",
        title=want.title,
        visibility=want.visibility,
        compatibility_basis={
            "source": "root_want",
            "want_id": str(want.id),
            "category_slug": want.category_slug,
        },
        aggregate_requirements=aggregate_requirements_from_read(want),
        demand_count=1,
    )
    async with transaction(session):
        session.add(cluster)
        await session.flush()
        session.add(
            DemandClusterMember(
                cluster_id=cluster.id,
                want_id=want.id,
                member_type="origin",
                compatibility_score=Decimal("100.00"),
            )
        )
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="demand_cluster_started",
                summary="Demand cluster started.",
                event_data={"cluster_id": str(cluster.id)},
            )
        )
    return cluster


async def ensure_derived_want(
    session: AsyncSession,
    *,
    source_want: WantRead,
    source_requirements: list[WantRequirement],
    cluster: DemandCluster,
    demand_join: DemandJoin,
    request: JoinDemandRequest,
    requirement_overrides: dict[str, Any],
) -> Want:
    existing = await session.scalar(
        select(DerivedWant)
        .where(DerivedWant.source_want_id == source_want.id)
        .where(DerivedWant.client_reference == request.client_reference)
    )
    if existing:
        want = await session.scalar(select(Want).where(Want.id == existing.derived_want_id))
        if want is None:
            raise AppError(
                "Derived Want not found.", code="derived_want_not_found", status_code=404
            )
        return want

    title = f"Personalized: {source_want.title}"[:180]
    budget_max = request.target_budget_max or source_want.budget_max
    if "budget_max" in requirement_overrides:
        budget_max = parse_decimal(requirement_overrides["budget_max"], fallback=budget_max)

    derived_want = Want(
        creator_account_id=None,
        category_id=source_want.category_id,
        requirement_schema_id=source_want.requirement_schema_id,
        want_type=source_want.want_type,
        status="draft",
        visibility="private",
        slug=await generate_unique_derived_slug(session, source_want.slug),
        title=title,
        description=source_want.description,
        original_request=build_derived_original_request(source_want, request),
        success_criteria=source_want.success_criteria,
        budget_min=source_want.budget_min,
        budget_max=budget_max,
        currency=source_want.currency,
        purchase_readiness=source_want.purchase_readiness,
        location_label=source_want.location_label,
        search_radius_miles=source_want.search_radius_miles,
        remote_allowed=source_want.remote_allowed,
        shipping_allowed=source_want.shipping_allowed,
        deadline=source_want.deadline,
        urgency=source_want.urgency,
    )
    session.add(derived_want)
    await session.flush()

    for requirement in source_requirements:
        desired_value = requirement.desired_value
        if requirement.field_key in requirement_overrides:
            desired_value = {"value": requirement_overrides[requirement.field_key]}
        session.add(
            WantRequirement(
                want_id=derived_want.id,
                requirement_definition_id=requirement.requirement_definition_id,
                field_key=requirement.field_key,
                operator=requirement.operator,
                desired_value=desired_value,
                importance=requirement.importance,
                weight=requirement.weight,
                flexibility=requirement.flexibility,
                verification_status="unverified",
                evidence=requirement.evidence,
            )
        )

    session.add(
        DerivedWant(
            source_want_id=source_want.id,
            derived_want_id=derived_want.id,
            cluster_id=cluster.id,
            demand_join_id=demand_join.id,
            client_reference=request.client_reference,
            derivation_reason=clean_optional(request.note),
            requirement_delta=requirement_overrides,
        )
    )
    session.add(
        DemandClusterMember(
            cluster_id=cluster.id,
            want_id=derived_want.id,
            member_type="derived",
            compatibility_score=demand_join.compatibility_score,
            requirement_delta=requirement_overrides,
        )
    )
    session.add(
        WantActivityEvent(
            want_id=source_want.id,
            event_type="derived_want_created",
            summary="Derived Want created.",
            event_data={
                "derived_want_id": str(derived_want.id),
                "client_reference": request.client_reference,
            },
        )
    )
    return derived_want


async def ensure_buying_group(
    session: AsyncSession,
    cluster: DemandCluster,
    want: WantRead,
) -> BuyingGroup:
    buying_group = await session.scalar(
        select(BuyingGroup).where(BuyingGroup.cluster_id == cluster.id)
    )
    if buying_group:
        return buying_group

    buying_group = BuyingGroup(
        cluster_id=cluster.id,
        title=f"Buying group: {want.title}"[:180],
        status="forming",
        threshold_count=5,
        terms_summary="Initial buying group interest; provider terms are not finalized.",
    )
    session.add(buying_group)
    await session.flush()
    return buying_group


async def ensure_buying_group_member(
    session: AsyncSession,
    *,
    buying_group: BuyingGroup,
    demand_join: DemandJoin,
    request: JoinDemandRequest,
    requirement_overrides: dict[str, Any],
) -> BuyingGroupMember:
    member = await session.scalar(
        select(BuyingGroupMember)
        .where(BuyingGroupMember.buying_group_id == buying_group.id)
        .where(BuyingGroupMember.client_reference == request.client_reference)
    )
    if member is None:
        member = BuyingGroupMember(
            buying_group_id=buying_group.id,
            demand_join_id=demand_join.id,
            client_reference=request.client_reference,
        )
        session.add(member)
        await session.flush()

    member.status = "active"
    member.quantity = request.quantity
    member.budget_max = request.target_budget_max
    member.requirement_overrides = requirement_overrides
    member.updated_at = utc_now()
    buying_group.current_count = await count_buying_group_members(session, buying_group.id)
    buying_group.updated_at = utc_now()
    return member


async def refresh_cluster_counts(session: AsyncSession, cluster_id: UUID) -> None:
    cluster = await session.scalar(select(DemandCluster).where(DemandCluster.id == cluster_id))
    if not cluster:
        return
    cluster.demand_count = await calculate_cluster_demand_count(session, cluster_id)
    buying_group = await session.scalar(
        select(BuyingGroup).where(BuyingGroup.cluster_id == cluster_id)
    )
    if buying_group:
        buying_group.current_count = await count_buying_group_members(session, buying_group.id)
        cluster.buying_group_status = buying_group.status
    async with transaction(session):
        cluster.updated_at = utc_now()


async def calculate_cluster_demand_count(session: AsyncSession, cluster_id: UUID) -> int:
    join_count = await count_cluster_joins(session, cluster_id)
    derived_count = await count_cluster_derived_wants(session, cluster_id)
    return 1 + join_count + derived_count


async def count_cluster_joins(session: AsyncSession, cluster_id: UUID) -> int:
    count = await session.scalar(
        select(func.count(DemandJoin.id))
        .where(DemandJoin.cluster_id == cluster_id)
        .where(DemandJoin.status == "active")
    )
    return int(count or 0)


async def count_cluster_derived_wants(session: AsyncSession, cluster_id: UUID) -> int:
    count = await session.scalar(
        select(func.count(DerivedWant.id)).where(DerivedWant.cluster_id == cluster_id)
    )
    return int(count or 0)


async def count_buying_group_members(session: AsyncSession, buying_group_id: UUID) -> int:
    count = await session.scalar(
        select(func.count(BuyingGroupMember.id))
        .where(BuyingGroupMember.buying_group_id == buying_group_id)
        .where(BuyingGroupMember.status == "active")
    )
    return int(count or 0)


async def get_requirement_models(session: AsyncSession, want_id: UUID) -> list[WantRequirement]:
    requirements = await session.scalars(
        select(WantRequirement)
        .where(WantRequirement.want_id == want_id)
        .order_by(WantRequirement.field_key)
    )
    return list(requirements.all())


async def get_want_summary_by_id(session: AsyncSession, want_id: UUID) -> WantSummaryRead:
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
    return to_want_summary(want, category_slug)


async def to_want_read_from_model(session: AsyncSession, want: Want) -> WantRead:
    return await get_want_by_id(session, want.id)


def score_requirement_compatibility(
    requirements: list[WantRequirement],
    overrides: dict[str, Any],
) -> Decimal:
    if not requirements:
        return Decimal("100.00")
    if not overrides:
        return Decimal("100.00")

    matched = Decimal("0")
    for requirement in requirements:
        if requirement.field_key not in overrides:
            matched += Decimal("1")
            continue
        desired_value = requirement.desired_value.get("value")
        override_value = overrides[requirement.field_key]
        if normalize_value(desired_value) == normalize_value(override_value):
            matched += Decimal("1")
        elif requirement.importance in {"PREFERRED", "OPTIONAL"}:
            matched += Decimal("0.50")

    return ((matched / Decimal(len(requirements))) * Decimal("100")).quantize(Decimal("0.01"))


def build_requirement_overrides(request: JoinDemandRequest) -> dict[str, Any]:
    overrides = {
        key: value
        for key, value in request.requirement_overrides.items()
        if key.strip() and value is not None and value != ""
    }
    if request.target_budget_max is not None:
        overrides["budget_max"] = str(request.target_budget_max.quantize(Decimal("0.01")))
    return overrides


def build_cluster_for_want(want: Want, category_slug: str | None) -> DemandCluster:
    return DemandCluster(
        category_id=want.category_id,
        parent_want_id=want.id,
        cluster_key=f"want-{want.slug}",
        title=want.title,
        visibility=want.visibility,
        compatibility_basis={
            "source": "bootstrap",
            "want_id": str(want.id),
            "category_slug": category_slug,
        },
        aggregate_requirements={},
        demand_count=1,
    )


def aggregate_requirements_from_read(want: WantRead) -> dict[str, Any]:
    return {
        requirement.field_key: {
            "operator": requirement.operator,
            "desired_value": requirement.desired_value,
            "importance": requirement.importance,
        }
        for requirement in want.requirements
    }


async def generate_unique_derived_slug(session: AsyncSession, source_slug: str) -> str:
    base_slug = f"{source_slug}-personalized"[:140]
    candidate = base_slug
    suffix = 2

    while await session.scalar(select(Want.id).where(Want.slug == candidate)):
        candidate = f"{base_slug}-{suffix}"
        suffix += 1

    return candidate


def build_derived_original_request(source_want: WantRead, request: JoinDemandRequest) -> str:
    note = clean_optional(request.note)
    if note:
        return f"{source_want.original_request}\n\nPersonalization note: {note}"
    return f"{source_want.original_request}\n\nPersonalized from {source_want.slug}."


def parse_decimal(value: Any, *, fallback: Decimal | None) -> Decimal | None:
    try:
        return Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return fallback


def normalize_value(value: Any) -> str:
    return SLUG_PATTERN.sub(" ", str(value).lower()).strip()


def clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def to_cluster_read(cluster: DemandCluster) -> DemandClusterRead:
    return DemandClusterRead(
        id=cluster.id,
        category_id=cluster.category_id,
        parent_want_id=cluster.parent_want_id,
        cluster_key=cluster.cluster_key,
        title=cluster.title,
        status=cluster.status,
        visibility=cluster.visibility,
        compatibility_basis=cluster.compatibility_basis,
        aggregate_requirements=cluster.aggregate_requirements,
        demand_count=cluster.demand_count,
        buying_group_status=cluster.buying_group_status,
        created_at=cluster.created_at,
        updated_at=cluster.updated_at,
    )


def to_demand_join_read(join: DemandJoin) -> DemandJoinRead:
    return DemandJoinRead(
        id=join.id,
        cluster_id=join.cluster_id,
        want_id=join.want_id,
        client_reference=join.client_reference,
        intent_type=join.intent_type,
        status=join.status,
        compatibility_score=join.compatibility_score,
        personalized_requirements=join.personalized_requirements,
        note=join.note,
        created_at=join.created_at,
        updated_at=join.updated_at,
    )


def to_derived_want_read(
    derived_want: DerivedWant,
    *,
    want: WantSummaryRead | None = None,
) -> DerivedWantRead:
    return DerivedWantRead(
        id=derived_want.id,
        source_want_id=derived_want.source_want_id,
        derived_want_id=derived_want.derived_want_id,
        cluster_id=derived_want.cluster_id,
        demand_join_id=derived_want.demand_join_id,
        client_reference=derived_want.client_reference,
        derivation_reason=derived_want.derivation_reason,
        requirement_delta=derived_want.requirement_delta,
        created_at=derived_want.created_at,
        want=want,
    )


def to_buying_group_read(group: BuyingGroup) -> BuyingGroupRead:
    return BuyingGroupRead(
        id=group.id,
        cluster_id=group.cluster_id,
        title=group.title,
        status=group.status,
        threshold_count=group.threshold_count,
        current_count=group.current_count,
        deadline=group.deadline,
        terms_summary=group.terms_summary,
        created_at=group.created_at,
        updated_at=group.updated_at,
    )


def to_buying_group_member_read(member: BuyingGroupMember) -> BuyingGroupMemberRead:
    return BuyingGroupMemberRead(
        id=member.id,
        buying_group_id=member.buying_group_id,
        demand_join_id=member.demand_join_id,
        client_reference=member.client_reference,
        status=member.status,
        quantity=member.quantity,
        budget_max=member.budget_max,
        requirement_overrides=member.requirement_overrides,
        created_at=member.created_at,
        updated_at=member.updated_at,
    )


def to_want_summary(want: Want, category_slug: str) -> WantSummaryRead:
    return WantSummaryRead(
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
