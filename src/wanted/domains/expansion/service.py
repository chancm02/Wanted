from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Any, cast
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.core.money import CENT
from wanted.core.time import utc_now
from wanted.db.transactions import transaction
from wanted.domains.expansion.models import (
    AIProfitabilityEvaluation,
    CategoryExpansionProposal,
    DataImportBatch,
    DataPartner,
    DemandIntelligenceSnapshot,
    EnterpriseAccount,
)
from wanted.domains.expansion.schemas import (
    AIProfitabilityEvaluationRead,
    CategoryExpansionProposalRead,
    CreateCategoryExpansionProposalRequest,
    CreateDataPartnerRequest,
    CreateEnterpriseAccountRequest,
    DataImportBatchRead,
    DataPartnerRead,
    DemandIntelligenceSnapshotRead,
    EnterpriseAccountRead,
    ExpansionDashboardRead,
    RecordAIProfitabilityEvaluationRequest,
    RecordDataImportBatchRequest,
    RecordDemandIntelligenceSnapshotRequest,
)

AI_MINIMUM_MARGIN_DELTA = Decimal("100.00")
AI_MAXIMUM_PAYBACK_DAYS = 90


async def get_expansion_dashboard(session: AsyncSession) -> ExpansionDashboardRead:
    return ExpansionDashboardRead(
        category_proposals=await count_all(session, CategoryExpansionProposal),
        active_data_partners=await count_data_partners(session, "active"),
        data_import_batches=await count_all(session, DataImportBatch),
        enterprise_pipeline_mrr=await calculate_enterprise_pipeline_mrr(session),
        demand_snapshots=await count_all(session, DemandIntelligenceSnapshot),
        ai_evaluations=await count_all(session, AIProfitabilityEvaluation),
        ai_evaluations_approved=await count_ai_evaluations(session, "approved"),
        profit_justified_ai_evaluations=await count_profit_justified_ai_evaluations(session),
        recent_category_proposals=await recent_category_proposals(session),
        recent_data_partners=await recent_data_partners(session),
        recent_data_import_batches=await recent_data_import_batches(session),
        recent_enterprise_accounts=await recent_enterprise_accounts(session),
        recent_demand_snapshots=await recent_demand_snapshots(session),
        recent_ai_evaluations=await recent_ai_evaluations(session),
    )


async def create_category_expansion_proposal(
    session: AsyncSession,
    request: CreateCategoryExpansionProposalRequest,
) -> CategoryExpansionProposalRead:
    existing = await get_by_idempotency(session, CategoryExpansionProposal, request.idempotency_key)
    if existing:
        return to_category_proposal_read(existing)

    async with transaction(session):
        proposal = CategoryExpansionProposal(
            category_slug=request.category_slug,
            category_name=request.category_name,
            parent_category_slug=request.parent_category_slug,
            proposed_by_reference=request.proposed_by_reference,
            status=request.status,
            priority=request.priority,
            market_signal_score=normalize_decimal(request.market_signal_score),
            expected_monthly_revenue=normalize_money(request.expected_monthly_revenue),
            expected_monthly_cost=normalize_money(request.expected_monthly_cost),
            evidence=request.evidence,
            idempotency_key=request.idempotency_key,
        )
        session.add(proposal)
        await session.flush()
    return to_category_proposal_read(proposal)


async def create_data_partner(
    session: AsyncSession,
    request: CreateDataPartnerRequest,
) -> DataPartnerRead:
    existing = await get_by_idempotency(session, DataPartner, request.idempotency_key)
    if existing:
        return to_data_partner_read(existing)

    async with transaction(session):
        partner = DataPartner(
            partner_name=request.partner_name,
            partner_type=request.partner_type,
            status=request.status,
            contact_reference=request.contact_reference,
            allowed_use_cases=request.allowed_use_cases,
            data_scope=request.data_scope,
            privacy_review_status=request.privacy_review_status,
            commercial_terms_status=request.commercial_terms_status,
            idempotency_key=request.idempotency_key,
            partner_metadata=request.metadata,
        )
        session.add(partner)
        await session.flush()
    return to_data_partner_read(partner)


async def record_data_import_batch(
    session: AsyncSession,
    partner_id: UUID,
    request: RecordDataImportBatchRequest,
) -> DataImportBatchRead:
    existing = await get_by_idempotency(session, DataImportBatch, request.idempotency_key)
    if existing:
        return to_data_import_batch_read(existing)

    partner = await get_data_partner(session, partner_id)
    rejected_count = request.rejected_count
    if request.record_count and request.accepted_count + rejected_count != request.record_count:
        rejected_count = max(request.record_count - request.accepted_count, 0)

    async with transaction(session):
        batch = DataImportBatch(
            partner_id=partner.id,
            source_reference=request.source_reference,
            status=request.status,
            record_count=request.record_count,
            accepted_count=request.accepted_count,
            rejected_count=rejected_count,
            idempotency_key=request.idempotency_key,
            import_metadata=request.metadata,
        )
        session.add(batch)
        await session.flush()
    return to_data_import_batch_read(batch)


async def create_enterprise_account(
    session: AsyncSession,
    request: CreateEnterpriseAccountRequest,
) -> EnterpriseAccountRead:
    existing = await get_by_idempotency(session, EnterpriseAccount, request.idempotency_key)
    if existing:
        return to_enterprise_account_read(existing)

    async with transaction(session):
        account = EnterpriseAccount(
            organization_name=request.organization_name,
            contact_reference=request.contact_reference,
            tier=request.tier,
            status=request.status,
            seats=request.seats,
            monthly_price=normalize_money(request.monthly_price),
            currency=request.currency.upper(),
            entitlements=request.entitlements,
            idempotency_key=request.idempotency_key,
            account_metadata=request.metadata,
        )
        session.add(account)
        await session.flush()
    return to_enterprise_account_read(account)


async def record_demand_intelligence_snapshot(
    session: AsyncSession,
    request: RecordDemandIntelligenceSnapshotRequest,
) -> DemandIntelligenceSnapshotRead:
    existing = await get_by_idempotency(
        session, DemandIntelligenceSnapshot, request.idempotency_key
    )
    if existing:
        return to_demand_snapshot_read(existing)

    liquidity_score = calculate_liquidity_score(
        demand_count=request.demand_count,
        matched_supply_count=request.matched_supply_count,
    )
    unmet_demand_score = calculate_unmet_demand_score(
        demand_count=request.demand_count,
        matched_supply_count=request.matched_supply_count,
    )
    recommendation = request.recommendation or build_demand_recommendation(
        liquidity_score=liquidity_score,
        unmet_demand_score=unmet_demand_score,
    )

    async with transaction(session):
        snapshot = DemandIntelligenceSnapshot(
            segment=request.segment,
            category_slug=request.category_slug,
            demand_count=request.demand_count,
            matched_supply_count=request.matched_supply_count,
            liquidity_score=liquidity_score,
            unmet_demand_score=unmet_demand_score,
            estimated_monthly_revenue=normalize_money(request.estimated_monthly_revenue),
            recommendation=recommendation,
            idempotency_key=request.idempotency_key,
            snapshot_metadata=request.metadata,
        )
        session.add(snapshot)
        await session.flush()
    return to_demand_snapshot_read(snapshot)


async def record_ai_profitability_evaluation(
    session: AsyncSession,
    request: RecordAIProfitabilityEvaluationRequest,
) -> AIProfitabilityEvaluationRead:
    existing = await get_by_idempotency(session, AIProfitabilityEvaluation, request.idempotency_key)
    if existing:
        return to_ai_evaluation_read(existing)

    gross_margin_delta = calculate_gross_margin_delta(
        request.expected_monthly_revenue,
        request.expected_monthly_cost,
    )
    decision, reason = decide_ai_profitability(
        expected_monthly_revenue=request.expected_monthly_revenue,
        expected_monthly_cost=request.expected_monthly_cost,
        payback_days=request.payback_days,
        guardrail_policy=request.guardrail_policy,
    )

    async with transaction(session):
        evaluation = AIProfitabilityEvaluation(
            use_case=request.use_case,
            status=request.status,
            expected_monthly_revenue=normalize_money(request.expected_monthly_revenue),
            expected_monthly_cost=normalize_money(request.expected_monthly_cost),
            gross_margin_delta=gross_margin_delta,
            payback_days=request.payback_days,
            guardrail_policy=build_ai_guardrail_policy(request.guardrail_policy),
            decision=decision,
            reason=reason,
            idempotency_key=request.idempotency_key,
            evaluation_metadata=request.metadata,
            evaluated_at=utc_now(),
        )
        session.add(evaluation)
        await session.flush()
    return to_ai_evaluation_read(evaluation)


def calculate_liquidity_score(*, demand_count: int, matched_supply_count: int) -> Decimal:
    if demand_count <= 0:
        return Decimal("0.00")
    score = (Decimal(min(matched_supply_count, demand_count)) / Decimal(demand_count)) * Decimal(
        "100"
    )
    return normalize_decimal(score)


def calculate_unmet_demand_score(*, demand_count: int, matched_supply_count: int) -> Decimal:
    if demand_count <= 0:
        return Decimal("0.00")
    unmatched = max(demand_count - matched_supply_count, 0)
    score = (Decimal(unmatched) / Decimal(demand_count)) * Decimal("100")
    return normalize_decimal(score)


def build_demand_recommendation(
    *,
    liquidity_score: Decimal,
    unmet_demand_score: Decimal,
) -> str:
    if unmet_demand_score >= Decimal("60.00"):
        return "Prioritize supplier coverage, partner sourcing, and category expansion."
    if liquidity_score >= Decimal("80.00"):
        return "Market has strong liquidity; evaluate monetized placement or enterprise packaging."
    return "Continue monitoring demand and run targeted finder activation."


def calculate_gross_margin_delta(
    expected_monthly_revenue: Decimal,
    expected_monthly_cost: Decimal,
) -> Decimal:
    return normalize_money(expected_monthly_revenue - expected_monthly_cost)


def decide_ai_profitability(
    *,
    expected_monthly_revenue: Decimal,
    expected_monthly_cost: Decimal,
    payback_days: int,
    guardrail_policy: dict[str, Any],
) -> tuple[str, str]:
    gross_margin_delta = calculate_gross_margin_delta(
        expected_monthly_revenue, expected_monthly_cost
    )
    guardrails = build_ai_guardrail_policy(guardrail_policy)
    if not guardrails["no_runtime_enabled"]:
        return "blocked", "Runtime AI is not enabled in Iteration 12+."
    if not guardrails["human_review_required"]:
        return "blocked", "Human review must be required before any AI-supported action."
    if gross_margin_delta < AI_MINIMUM_MARGIN_DELTA:
        return "defer", "Projected gross margin delta does not clear the profitability threshold."
    if payback_days > AI_MAXIMUM_PAYBACK_DAYS:
        return "defer", "Projected payback period is too long for approval."
    return "approved", "Approved for controlled planning; runtime AI remains disabled."


def build_ai_guardrail_policy(policy: dict[str, Any]) -> dict[str, Any]:
    return {
        "no_runtime_enabled": bool(policy.get("no_runtime_enabled", True)),
        "human_review_required": bool(policy.get("human_review_required", True)),
        "cost_cap_required": bool(policy.get("cost_cap_required", True)),
        "provider_neutral": bool(policy.get("provider_neutral", True)),
        "no_autonomous_outreach": bool(policy.get("no_autonomous_outreach", True)),
    }


async def count_all(session: AsyncSession, model: type[Any]) -> int:
    value = await session.scalar(select(func.count()).select_from(model))
    return int(value or 0)


async def count_data_partners(session: AsyncSession, status: str) -> int:
    value = await session.scalar(
        select(func.count()).select_from(DataPartner).where(DataPartner.status == status)
    )
    return int(value or 0)


async def count_ai_evaluations(session: AsyncSession, decision: str) -> int:
    value = await session.scalar(
        select(func.count())
        .select_from(AIProfitabilityEvaluation)
        .where(AIProfitabilityEvaluation.decision == decision)
    )
    return int(value or 0)


async def count_profit_justified_ai_evaluations(session: AsyncSession) -> int:
    value = await session.scalar(
        select(func.count())
        .select_from(AIProfitabilityEvaluation)
        .where(AIProfitabilityEvaluation.decision == "approved")
        .where(AIProfitabilityEvaluation.gross_margin_delta >= AI_MINIMUM_MARGIN_DELTA)
        .where(AIProfitabilityEvaluation.payback_days <= AI_MAXIMUM_PAYBACK_DAYS)
    )
    return int(value or 0)


async def calculate_enterprise_pipeline_mrr(session: AsyncSession) -> Decimal:
    value = await session.scalar(
        select(func.coalesce(func.sum(EnterpriseAccount.monthly_price), 0))
        .select_from(EnterpriseAccount)
        .where(EnterpriseAccount.status.in_(("pipeline", "active", "pilot")))
    )
    return normalize_money(Decimal(str(value or 0)))


async def recent_category_proposals(
    session: AsyncSession,
) -> list[CategoryExpansionProposalRead]:
    rows = await session.scalars(
        select(CategoryExpansionProposal)
        .order_by(CategoryExpansionProposal.created_at.desc())
        .limit(6)
    )
    return [to_category_proposal_read(row) for row in rows.all()]


async def recent_data_partners(session: AsyncSession) -> list[DataPartnerRead]:
    rows = await session.scalars(
        select(DataPartner).order_by(DataPartner.created_at.desc()).limit(6)
    )
    return [to_data_partner_read(row) for row in rows.all()]


async def recent_data_import_batches(session: AsyncSession) -> list[DataImportBatchRead]:
    rows = await session.scalars(
        select(DataImportBatch).order_by(DataImportBatch.received_at.desc()).limit(6)
    )
    return [to_data_import_batch_read(row) for row in rows.all()]


async def recent_enterprise_accounts(session: AsyncSession) -> list[EnterpriseAccountRead]:
    rows = await session.scalars(
        select(EnterpriseAccount).order_by(EnterpriseAccount.created_at.desc()).limit(6)
    )
    return [to_enterprise_account_read(row) for row in rows.all()]


async def recent_demand_snapshots(session: AsyncSession) -> list[DemandIntelligenceSnapshotRead]:
    rows = await session.scalars(
        select(DemandIntelligenceSnapshot)
        .order_by(DemandIntelligenceSnapshot.captured_at.desc())
        .limit(6)
    )
    return [to_demand_snapshot_read(row) for row in rows.all()]


async def recent_ai_evaluations(session: AsyncSession) -> list[AIProfitabilityEvaluationRead]:
    rows = await session.scalars(
        select(AIProfitabilityEvaluation)
        .order_by(AIProfitabilityEvaluation.evaluated_at.desc())
        .limit(6)
    )
    return [to_ai_evaluation_read(row) for row in rows.all()]


async def get_data_partner(session: AsyncSession, partner_id: UUID) -> DataPartner:
    partner = await session.scalar(select(DataPartner).where(DataPartner.id == partner_id))
    if partner is None:
        raise AppError("Data partner not found.", code="data_partner_not_found", status_code=404)
    return partner


async def get_by_idempotency(
    session: AsyncSession,
    model: Any,
    idempotency_key: str,
) -> Any | None:
    return cast(
        Any | None,
        await session.scalar(select(model).where(model.idempotency_key == idempotency_key)),
    )


def normalize_money(value: Decimal | int | str) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def normalize_decimal(value: Decimal | int | str) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def to_category_proposal_read(
    proposal: CategoryExpansionProposal,
) -> CategoryExpansionProposalRead:
    return CategoryExpansionProposalRead(
        id=proposal.id,
        category_slug=proposal.category_slug,
        category_name=proposal.category_name,
        parent_category_slug=proposal.parent_category_slug,
        proposed_by_reference=proposal.proposed_by_reference,
        status=proposal.status,
        priority=proposal.priority,
        market_signal_score=proposal.market_signal_score,
        expected_monthly_revenue=proposal.expected_monthly_revenue,
        expected_monthly_cost=proposal.expected_monthly_cost,
        evidence=proposal.evidence,
        idempotency_key=proposal.idempotency_key,
        created_at=proposal.created_at,
        updated_at=proposal.updated_at,
    )


def to_data_partner_read(partner: DataPartner) -> DataPartnerRead:
    return DataPartnerRead(
        id=partner.id,
        partner_name=partner.partner_name,
        partner_type=partner.partner_type,
        status=partner.status,
        contact_reference=partner.contact_reference,
        allowed_use_cases=partner.allowed_use_cases,
        data_scope=partner.data_scope,
        privacy_review_status=partner.privacy_review_status,
        commercial_terms_status=partner.commercial_terms_status,
        idempotency_key=partner.idempotency_key,
        metadata=partner.partner_metadata,
        created_at=partner.created_at,
        updated_at=partner.updated_at,
    )


def to_data_import_batch_read(batch: DataImportBatch) -> DataImportBatchRead:
    return DataImportBatchRead(
        id=batch.id,
        partner_id=batch.partner_id,
        source_reference=batch.source_reference,
        status=batch.status,
        record_count=batch.record_count,
        accepted_count=batch.accepted_count,
        rejected_count=batch.rejected_count,
        idempotency_key=batch.idempotency_key,
        metadata=batch.import_metadata,
        received_at=batch.received_at,
    )


def to_enterprise_account_read(account: EnterpriseAccount) -> EnterpriseAccountRead:
    return EnterpriseAccountRead(
        id=account.id,
        organization_name=account.organization_name,
        contact_reference=account.contact_reference,
        tier=account.tier,
        status=account.status,
        seats=account.seats,
        monthly_price=account.monthly_price,
        currency=account.currency,
        entitlements=account.entitlements,
        idempotency_key=account.idempotency_key,
        metadata=account.account_metadata,
        created_at=account.created_at,
        updated_at=account.updated_at,
    )


def to_demand_snapshot_read(
    snapshot: DemandIntelligenceSnapshot,
) -> DemandIntelligenceSnapshotRead:
    return DemandIntelligenceSnapshotRead(
        id=snapshot.id,
        segment=snapshot.segment,
        category_slug=snapshot.category_slug,
        demand_count=snapshot.demand_count,
        matched_supply_count=snapshot.matched_supply_count,
        liquidity_score=snapshot.liquidity_score,
        unmet_demand_score=snapshot.unmet_demand_score,
        estimated_monthly_revenue=snapshot.estimated_monthly_revenue,
        recommendation=snapshot.recommendation,
        idempotency_key=snapshot.idempotency_key,
        metadata=snapshot.snapshot_metadata,
        captured_at=snapshot.captured_at,
    )


def to_ai_evaluation_read(
    evaluation: AIProfitabilityEvaluation,
) -> AIProfitabilityEvaluationRead:
    return AIProfitabilityEvaluationRead(
        id=evaluation.id,
        use_case=evaluation.use_case,
        status=evaluation.status,
        expected_monthly_revenue=evaluation.expected_monthly_revenue,
        expected_monthly_cost=evaluation.expected_monthly_cost,
        gross_margin_delta=evaluation.gross_margin_delta,
        payback_days=evaluation.payback_days,
        guardrail_policy=evaluation.guardrail_policy,
        decision=evaluation.decision,
        reason=evaluation.reason,
        idempotency_key=evaluation.idempotency_key,
        metadata=evaluation.evaluation_metadata,
        evaluated_at=evaluation.evaluated_at,
    )
