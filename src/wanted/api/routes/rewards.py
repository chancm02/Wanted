from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.db.session import get_session
from wanted.domains.bounties.schemas import (
    AwardBountyRequest,
    BountyAwardResultRead,
    BountyRead,
    CreateBountyRequest,
    LeaderboardEntryRead,
    LedgerAccountRead,
    LedgerOverviewRead,
    OutcomeRecordRead,
    RecordOutcomeRequest,
    RewardsDashboardRead,
)
from wanted.domains.bounties.service import (
    award_bounty,
    create_bounty,
    get_ledger_overview,
    get_rewards_dashboard,
    list_bounties_for_want,
    list_finder_leaderboard,
    list_ledger_accounts,
    record_outcome,
)

router = APIRouter(prefix="/rewards", tags=["rewards"])
SessionDependency = Annotated[AsyncSession, Depends(get_session)]


@router.get("/dashboard", response_model=RewardsDashboardRead)
async def dashboard(session: SessionDependency) -> RewardsDashboardRead:
    return await get_rewards_dashboard(session)


@router.get("/wants/{identifier}/bounties", response_model=list[BountyRead])
async def want_bounties(identifier: str, session: SessionDependency) -> list[BountyRead]:
    return await list_bounties_for_want(session, identifier)


@router.post(
    "/wants/{identifier}/bounties",
    response_model=BountyRead,
    status_code=status.HTTP_201_CREATED,
)
async def create(
    identifier: str,
    request: CreateBountyRequest,
    session: SessionDependency,
) -> BountyRead:
    return await create_bounty(session, identifier, request)


@router.post("/bounties/{bounty_id}/awards", response_model=BountyAwardResultRead)
async def award(
    bounty_id: UUID,
    request: AwardBountyRequest,
    session: SessionDependency,
) -> BountyAwardResultRead:
    return await award_bounty(session, bounty_id, request)


@router.post(
    "/wants/{identifier}/outcomes",
    response_model=OutcomeRecordRead,
    status_code=status.HTTP_201_CREATED,
)
async def outcome(
    identifier: str,
    request: RecordOutcomeRequest,
    session: SessionDependency,
) -> OutcomeRecordRead:
    return await record_outcome(session, identifier, request)


@router.get("/leaderboards/finders", response_model=list[LeaderboardEntryRead])
async def finder_leaderboard(
    session: SessionDependency,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> list[LeaderboardEntryRead]:
    return await list_finder_leaderboard(session, limit=limit)


@router.get("/ledger/accounts", response_model=list[LedgerAccountRead])
async def ledger_accounts(
    session: SessionDependency,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[LedgerAccountRead]:
    return await list_ledger_accounts(session, limit=limit)


@router.get("/ledger/overview", response_model=LedgerOverviewRead)
async def ledger_overview(session: SessionDependency) -> LedgerOverviewRead:
    return await get_ledger_overview(session)
