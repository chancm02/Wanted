from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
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
from wanted.domains.expansion.service import (
    create_category_expansion_proposal,
    create_data_partner,
    create_enterprise_account,
    get_expansion_dashboard,
    record_ai_profitability_evaluation,
    record_data_import_batch,
    record_demand_intelligence_snapshot,
)

router = APIRouter(prefix="/expansion", tags=["expansion"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("/dashboard", response_model=ExpansionDashboardRead)
async def dashboard(session: SessionDependency) -> ExpansionDashboardRead:
    return await get_expansion_dashboard(session)


@router.post(
    "/categories/proposals",
    response_model=CategoryExpansionProposalRead,
    status_code=status.HTTP_201_CREATED,
)
async def category_proposal(
    request: CreateCategoryExpansionProposalRequest,
    session: SessionDependency,
) -> CategoryExpansionProposalRead:
    return await create_category_expansion_proposal(session, request)


@router.post(
    "/data-partners",
    response_model=DataPartnerRead,
    status_code=status.HTTP_201_CREATED,
)
async def data_partner(
    request: CreateDataPartnerRequest,
    session: SessionDependency,
) -> DataPartnerRead:
    return await create_data_partner(session, request)


@router.post(
    "/data-partners/{partner_id}/imports",
    response_model=DataImportBatchRead,
    status_code=status.HTTP_201_CREATED,
)
async def data_import_batch(
    partner_id: UUID,
    request: RecordDataImportBatchRequest,
    session: SessionDependency,
) -> DataImportBatchRead:
    return await record_data_import_batch(session, partner_id, request)


@router.post(
    "/enterprise/accounts",
    response_model=EnterpriseAccountRead,
    status_code=status.HTTP_201_CREATED,
)
async def enterprise_account(
    request: CreateEnterpriseAccountRequest,
    session: SessionDependency,
) -> EnterpriseAccountRead:
    return await create_enterprise_account(session, request)


@router.post(
    "/demand-intelligence/snapshots",
    response_model=DemandIntelligenceSnapshotRead,
    status_code=status.HTTP_201_CREATED,
)
async def demand_intelligence_snapshot(
    request: RecordDemandIntelligenceSnapshotRequest,
    session: SessionDependency,
) -> DemandIntelligenceSnapshotRead:
    return await record_demand_intelligence_snapshot(session, request)


@router.post(
    "/ai/evaluations",
    response_model=AIProfitabilityEvaluationRead,
    status_code=status.HTTP_201_CREATED,
)
async def ai_profitability_evaluation(
    request: RecordAIProfitabilityEvaluationRequest,
    session: SessionDependency,
) -> AIProfitabilityEvaluationRead:
    return await record_ai_profitability_evaluation(session, request)
