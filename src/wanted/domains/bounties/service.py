from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.core.identifiers import new_uuid
from wanted.core.money import CENT
from wanted.core.time import utc_now
from wanted.db.transactions import transaction
from wanted.domains.bounties.models import Bounty, BountyAward, PayoutIntent
from wanted.domains.bounties.schemas import (
    AwardBountyRequest,
    BountyAwardRead,
    BountyAwardResultRead,
    BountyRead,
    BountySummaryRead,
    CreateBountyRequest,
    LeaderboardEntryRead,
    LedgerAccountRead,
    LedgerOverviewRead,
    OutcomeAttributionRead,
    OutcomeRecordRead,
    OutcomeSummaryRead,
    PayoutIntentRead,
    RecordOutcomeRequest,
    RewardsDashboardRead,
)
from wanted.domains.categories.models import Category
from wanted.domains.ledger.models import LedgerAccount, LedgerBalance, LedgerEntry
from wanted.domains.matches.models import MatchSubmission
from wanted.domains.offers.models import OfferSubmission
from wanted.domains.outcomes.models import OutcomeAttribution, OutcomeRecord
from wanted.domains.providers.models import ProviderProfile
from wanted.domains.reputation.models import ReputationEvent, ReputationProjection
from wanted.domains.wants.models import Want, WantActivityEvent
from wanted.domains.wants.schemas import WantSummaryRead
from wanted.domains.wants.service import get_discoverable_want_by_identifier

BOUNTY_PLATFORM_FEE_RATE = Decimal("0.10")
DEFAULT_CURRENCY = "USD"


async def create_bounty(
    session: AsyncSession,
    identifier: str,
    request: CreateBountyRequest,
) -> BountyRead:
    existing = await session.scalar(
        select(Bounty).where(Bounty.idempotency_key == request.idempotency_key)
    )
    if existing:
        return to_bounty_read(existing)

    want = await get_discoverable_want_by_identifier(session, identifier)
    amount = normalize_money(request.amount)
    platform_fee, finder_reward = calculate_bounty_split(amount)
    currency = request.currency.upper()

    async with transaction(session):
        bounty = Bounty(
            want_id=want.id,
            client_reference=request.client_reference,
            idempotency_key=request.idempotency_key,
            bounty_type=request.bounty_type,
            amount=amount,
            currency=currency,
            platform_fee_amount=platform_fee,
            finder_reward_amount=finder_reward,
            terms_summary=clean_optional(request.terms_summary),
            acceptance_criteria=request.acceptance_criteria,
            expires_at=request.expires_at,
        )
        session.add(bounty)
        await session.flush()

        sponsor_account = await ensure_ledger_account(
            session,
            owner_type="seeker",
            owner_reference=request.client_reference,
            account_type="cash",
            currency=currency,
        )
        escrow_account = await ensure_ledger_account(
            session,
            owner_type="bounty",
            owner_reference=str(bounty.id),
            account_type="escrow",
            currency=currency,
        )
        transaction_id = new_uuid()
        await post_ledger_entry(
            session,
            account=sponsor_account,
            transaction_id=transaction_id,
            direction="debit",
            amount=amount,
            entry_type="bounty_funding_intent",
            source_type="bounty",
            source_id=bounty.id,
            idempotency_key=f"{request.idempotency_key}:sponsor-debit",
            description="Bounty funding intent recorded.",
        )
        await post_ledger_entry(
            session,
            account=escrow_account,
            transaction_id=transaction_id,
            direction="credit",
            amount=amount,
            entry_type="bounty_funding_intent",
            source_type="bounty",
            source_id=bounty.id,
            idempotency_key=f"{request.idempotency_key}:escrow-credit",
            description="Bounty escrow funding intent recorded.",
        )
        bounty.ledger_transaction_id = transaction_id

        want_model = await session.scalar(select(Want).where(Want.id == want.id))
        if want_model is not None:
            want_model.bounty_amount = amount
            want_model.updated_at = utc_now()

        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="bounty_created",
                summary="Bounty funding intent created.",
                event_data={
                    "bounty_id": str(bounty.id),
                    "amount": str(amount),
                    "currency": currency,
                    "finder_reward_amount": str(finder_reward),
                    "platform_fee_amount": str(platform_fee),
                },
            )
        )

    return to_bounty_read(bounty)


async def list_bounties_for_want(
    session: AsyncSession,
    identifier: str,
) -> list[BountyRead]:
    want = await get_discoverable_want_by_identifier(session, identifier)
    bounties = await session.scalars(
        select(Bounty).where(Bounty.want_id == want.id).order_by(Bounty.created_at.desc())
    )
    return [to_bounty_read(bounty) for bounty in bounties.all()]


async def award_bounty(
    session: AsyncSession,
    bounty_id: UUID,
    request: AwardBountyRequest,
) -> BountyAwardResultRead:
    existing = await session.scalar(
        select(BountyAward).where(BountyAward.idempotency_key == request.idempotency_key)
    )
    if existing:
        payout = await get_payout_for_award(session, existing.id)
        bounty = await get_bounty_model(session, existing.bounty_id)
        return BountyAwardResultRead(
            bounty=to_bounty_read(bounty),
            award=to_award_read(existing),
            payout_intent=to_payout_read(payout),
        )

    bounty = await get_bounty_model(session, bounty_id)
    match: MatchSubmission | None = None
    finder_reference = clean_optional(request.finder_client_reference)
    if request.match_id:
        match = await session.scalar(
            select(MatchSubmission)
            .where(MatchSubmission.id == request.match_id)
            .where(MatchSubmission.want_id == bounty.want_id)
        )
        if match is None:
            raise AppError("Match not found for bounty.", code="match_not_found", status_code=404)
        finder_reference = finder_reference or match.client_reference
    if not finder_reference:
        raise AppError(
            "Finder reference or Match is required.",
            code="finder_reference_required",
            status_code=422,
        )

    award_amount = normalize_money(request.award_amount or bounty.finder_reward_amount)
    if award_amount + bounty.platform_fee_amount > bounty.amount:
        raise AppError(
            "Award plus platform fee cannot exceed bounty amount.",
            code="bounty_award_exceeds_amount",
            status_code=422,
        )

    want = await session.scalar(select(Want).where(Want.id == bounty.want_id))
    if want is None:
        raise AppError("Want not found for bounty.", code="want_not_found", status_code=404)

    async with transaction(session):
        award = BountyAward(
            bounty_id=bounty.id,
            match_id=match.id if match else None,
            finder_client_reference=finder_reference,
            idempotency_key=request.idempotency_key,
            status="awarded",
            award_amount=award_amount,
            currency=bounty.currency,
            decision_reason=clean_optional(request.decision_reason),
        )
        session.add(award)
        await session.flush()

        payout = PayoutIntent(
            bounty_award_id=award.id,
            recipient_role="finder",
            recipient_reference=finder_reference,
            amount=award_amount,
            currency=bounty.currency,
            status="queued",
            payout_provider=request.payout_provider,
            idempotency_key=f"{request.idempotency_key}:finder-payout",
            payout_metadata={
                "bounty_id": str(bounty.id),
                "match_id": str(match.id) if match else None,
            },
        )
        session.add(payout)

        escrow_account = await ensure_ledger_account(
            session,
            owner_type="bounty",
            owner_reference=str(bounty.id),
            account_type="escrow",
            currency=bounty.currency,
        )
        finder_account = await ensure_ledger_account(
            session,
            owner_type="finder",
            owner_reference=finder_reference,
            account_type="payable",
            currency=bounty.currency,
        )
        platform_account = await ensure_ledger_account(
            session,
            owner_type="platform",
            owner_reference="wanted",
            account_type="revenue",
            currency=bounty.currency,
        )
        transaction_id = new_uuid()
        await post_ledger_entry(
            session,
            account=escrow_account,
            transaction_id=transaction_id,
            direction="debit",
            amount=award_amount,
            entry_type="bounty_award",
            source_type="bounty_award",
            source_id=award.id,
            idempotency_key=f"{request.idempotency_key}:escrow-award-debit",
            description="Finder bounty award released from escrow.",
        )
        await post_ledger_entry(
            session,
            account=finder_account,
            transaction_id=transaction_id,
            direction="credit",
            amount=award_amount,
            entry_type="bounty_award",
            source_type="bounty_award",
            source_id=award.id,
            idempotency_key=f"{request.idempotency_key}:finder-credit",
            description="Finder bounty payable created.",
        )
        if bounty.platform_fee_amount > Decimal("0.00"):
            await post_ledger_entry(
                session,
                account=escrow_account,
                transaction_id=transaction_id,
                direction="debit",
                amount=bounty.platform_fee_amount,
                entry_type="bounty_platform_fee",
                source_type="bounty_award",
                source_id=award.id,
                idempotency_key=f"{request.idempotency_key}:escrow-fee-debit",
                description="Platform fee released from bounty escrow.",
            )
            await post_ledger_entry(
                session,
                account=platform_account,
                transaction_id=transaction_id,
                direction="credit",
                amount=bounty.platform_fee_amount,
                entry_type="bounty_platform_fee",
                source_type="bounty_award",
                source_id=award.id,
                idempotency_key=f"{request.idempotency_key}:platform-credit",
                description="Platform bounty fee earned.",
            )

        award.ledger_transaction_id = transaction_id
        bounty.status = "awarded"
        bounty.funding_status = "payout_queued"
        bounty.updated_at = utc_now()
        if match is not None:
            match.winner_status = "selected"
            match.seeker_status = "accepted"
            match.updated_at = utc_now()

        await record_reputation_event(
            session,
            subject_role="finder",
            subject_reference=finder_reference,
            category_id=want.category_id,
            want_id=want.id,
            event_type="bounty_awarded",
            score_delta=Decimal("10.00"),
            source_type="bounty_award",
            source_id=award.id,
            context={"bounty_id": str(bounty.id), "award_amount": str(award_amount)},
        )
        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="bounty_awarded",
                summary="Bounty awarded to a Finder.",
                event_data={
                    "bounty_id": str(bounty.id),
                    "award_id": str(award.id),
                    "finder_client_reference": finder_reference,
                    "award_amount": str(award_amount),
                },
            )
        )

    return BountyAwardResultRead(
        bounty=to_bounty_read(bounty),
        award=to_award_read(award),
        payout_intent=to_payout_read(payout),
    )


async def record_outcome(
    session: AsyncSession,
    identifier: str,
    request: RecordOutcomeRequest,
) -> OutcomeRecordRead:
    existing = await session.scalar(
        select(OutcomeRecord).where(OutcomeRecord.idempotency_key == request.idempotency_key)
    )
    if existing:
        return await to_outcome_read(session, existing)

    want = await get_discoverable_want_by_identifier(session, identifier)
    final_price = normalize_money(request.final_price) if request.final_price is not None else None
    currency = request.currency.upper()
    winning_match_id: UUID | None = None
    winning_offer_id: UUID | None = None
    automatic_attributions: list[tuple[str, str, str, Decimal]] = []
    match: MatchSubmission | None = None
    offer: OfferSubmission | None = None

    if request.selected_result_type == "match":
        if request.selected_result_id is None:
            raise AppError(
                "A selected Match id is required.",
                code="selected_match_required",
                status_code=422,
            )
        match = await session.scalar(
            select(MatchSubmission)
            .where(MatchSubmission.id == request.selected_result_id)
            .where(MatchSubmission.want_id == want.id)
        )
        if match is None:
            raise AppError("Match not found for outcome.", code="match_not_found", status_code=404)
        winning_match_id = match.id
        automatic_attributions.append(
            ("finder", match.client_reference, "selected", Decimal("1.00"))
        )
    elif request.selected_result_type == "offer":
        if request.selected_result_id is None:
            raise AppError(
                "A selected Offer id is required.",
                code="selected_offer_required",
                status_code=422,
            )
        offer = await session.scalar(
            select(OfferSubmission)
            .where(OfferSubmission.id == request.selected_result_id)
            .where(OfferSubmission.want_id == want.id)
        )
        if offer is None:
            raise AppError("Offer not found for outcome.", code="offer_not_found", status_code=404)
        provider = await session.scalar(
            select(ProviderProfile).where(ProviderProfile.id == offer.provider_id)
        )
        winning_offer_id = offer.id
        if provider is not None:
            automatic_attributions.append(("provider", provider.slug, "selected", Decimal("1.00")))

    for attribution in request.attributions:
        automatic_attributions.append(
            (
                attribution.participant_role,
                attribution.participant_reference,
                attribution.attribution_type,
                attribution.weight,
            )
        )
    attributions = dedupe_attributions(automatic_attributions)

    async with transaction(session):
        outcome = OutcomeRecord(
            want_id=want.id,
            winning_match_id=winning_match_id,
            winning_offer_id=winning_offer_id,
            idempotency_key=request.idempotency_key,
            status=request.status,
            final_price=final_price,
            currency=currency,
            selected_result_type=request.selected_result_type,
            selected_result_id=request.selected_result_id,
            satisfaction_score=request.satisfaction_score,
            review_summary=clean_optional(request.review_summary),
            fulfillment_notes=clean_optional(request.fulfillment_notes),
            recorded_by_client_reference=request.recorded_by_client_reference,
        )
        session.add(outcome)
        await session.flush()

        score_delta = calculate_outcome_score_delta(request.satisfaction_score)
        for role, reference, attribution_type, weight in attributions:
            session.add(
                OutcomeAttribution(
                    outcome_id=outcome.id,
                    participant_role=role,
                    participant_reference=reference,
                    attribution_type=attribution_type,
                    weight=weight,
                )
            )
            if score_delta != Decimal("0.00"):
                await record_reputation_event(
                    session,
                    subject_role=role,
                    subject_reference=reference,
                    category_id=want.category_id,
                    want_id=want.id,
                    event_type="outcome_recorded",
                    score_delta=score_delta,
                    weight=weight,
                    source_type="outcome",
                    source_id=outcome.id,
                    context={
                        "status": request.status,
                        "satisfaction_score": request.satisfaction_score,
                        "selected_result_type": request.selected_result_type,
                    },
                )

        if match is not None:
            match.winner_status = "selected"
            match.seeker_status = "accepted"
            match.updated_at = utc_now()
        if offer is not None:
            offer.winner_status = "selected"
            offer.seeker_status = "accepted"
            offer.updated_at = utc_now()

        session.add(
            WantActivityEvent(
                want_id=want.id,
                event_type="outcome_recorded",
                summary="Outcome recorded for Want.",
                event_data={
                    "outcome_id": str(outcome.id),
                    "status": outcome.status,
                    "selected_result_type": outcome.selected_result_type,
                    "satisfaction_score": outcome.satisfaction_score,
                },
            )
        )

    return await to_outcome_read(session, outcome)


async def get_rewards_dashboard(session: AsyncSession) -> RewardsDashboardRead:
    bounty_rows = await session.execute(
        select(Bounty, Want, Category.slug)
        .join(Want, Bounty.want_id == Want.id)
        .join(Category, Want.category_id == Category.id)
        .order_by(Bounty.created_at.desc())
        .limit(8)
    )
    outcome_rows = await session.execute(
        select(OutcomeRecord, Want, Category.slug)
        .join(Want, OutcomeRecord.want_id == Want.id)
        .join(Category, Want.category_id == Category.id)
        .order_by(OutcomeRecord.created_at.desc())
        .limit(8)
    )

    return RewardsDashboardRead(
        recent_bounties=[
            BountySummaryRead(
                bounty=to_bounty_read(bounty),
                want=to_want_summary(want, category_slug),
            )
            for bounty, want, category_slug in bounty_rows.all()
        ],
        recent_outcomes=[
            OutcomeSummaryRead(
                outcome=await to_outcome_read(session, outcome),
                want=to_want_summary(want, category_slug),
            )
            for outcome, want, category_slug in outcome_rows.all()
        ],
        finder_leaderboard=await list_finder_leaderboard(session, limit=8),
        ledger=await get_ledger_overview(session),
    )


async def list_finder_leaderboard(
    session: AsyncSession,
    *,
    limit: int = 25,
) -> list[LeaderboardEntryRead]:
    rows = await session.scalars(
        select(ReputationProjection)
        .where(ReputationProjection.subject_role == "finder")
        .order_by(
            ReputationProjection.reputation_score.desc(), ReputationProjection.event_count.desc()
        )
        .limit(limit)
    )
    return [
        LeaderboardEntryRead(
            subject_role=projection.subject_role,
            subject_reference=projection.subject_reference,
            category_id=projection.category_id,
            reputation_score=projection.reputation_score,
            event_count=projection.event_count,
            positive_events=projection.positive_events,
            negative_events=projection.negative_events,
            last_event_at=projection.last_event_at,
            rank=index,
        )
        for index, projection in enumerate(rows.all(), start=1)
    ]


async def list_ledger_accounts(
    session: AsyncSession,
    *,
    limit: int = 50,
) -> list[LedgerAccountRead]:
    accounts = await session.scalars(
        select(LedgerAccount).order_by(LedgerAccount.created_at.desc()).limit(limit)
    )
    return [to_ledger_account_read(account) for account in accounts.all()]


async def get_ledger_overview(session: AsyncSession) -> LedgerOverviewRead:
    account_count = await session.scalar(select(func.count()).select_from(LedgerAccount))
    entry_count = await session.scalar(select(func.count()).select_from(LedgerEntry))
    rows = await session.execute(
        select(
            LedgerAccount.account_type, func.coalesce(func.sum(LedgerBalance.available_balance), 0)
        )
        .join(LedgerBalance, LedgerBalance.ledger_account_id == LedgerAccount.id)
        .where(LedgerAccount.currency == DEFAULT_CURRENCY)
        .group_by(LedgerAccount.account_type)
    )
    balances = {account_type: normalize_money(balance) for account_type, balance in rows.all()}
    return LedgerOverviewRead(
        account_count=int(account_count or 0),
        entry_count=int(entry_count or 0),
        escrow_balance=balances.get("escrow", Decimal("0.00")),
        payable_balance=balances.get("payable", Decimal("0.00")),
        revenue_balance=balances.get("revenue", Decimal("0.00")),
        currency=DEFAULT_CURRENCY,
    )


async def get_bounty_model(session: AsyncSession, bounty_id: UUID) -> Bounty:
    bounty = await session.scalar(select(Bounty).where(Bounty.id == bounty_id))
    if bounty is None:
        raise AppError("Bounty not found.", code="bounty_not_found", status_code=404)
    return bounty


async def get_payout_for_award(session: AsyncSession, award_id: UUID) -> PayoutIntent:
    payout = await session.scalar(
        select(PayoutIntent).where(PayoutIntent.bounty_award_id == award_id)
    )
    if payout is None:
        raise AppError("Payout intent not found.", code="payout_not_found", status_code=404)
    return payout


async def ensure_ledger_account(
    session: AsyncSession,
    *,
    owner_type: str,
    owner_reference: str,
    account_type: str,
    currency: str,
) -> LedgerAccount:
    account = await session.scalar(
        select(LedgerAccount)
        .where(LedgerAccount.owner_type == owner_type)
        .where(LedgerAccount.owner_reference == owner_reference)
        .where(LedgerAccount.account_type == account_type)
        .where(LedgerAccount.currency == currency)
    )
    if account is not None:
        return account

    account = LedgerAccount(
        owner_type=owner_type,
        owner_reference=owner_reference,
        account_type=account_type,
        currency=currency,
    )
    session.add(account)
    await session.flush()
    session.add(
        LedgerBalance(
            ledger_account_id=account.id,
            posted_debits=Decimal("0.00"),
            posted_credits=Decimal("0.00"),
            available_balance=Decimal("0.00"),
            pending_balance=Decimal("0.00"),
            currency=currency,
        )
    )
    return account


async def post_ledger_entry(
    session: AsyncSession,
    *,
    account: LedgerAccount,
    transaction_id: UUID,
    direction: str,
    amount: Decimal,
    entry_type: str,
    source_type: str,
    source_id: UUID,
    idempotency_key: str,
    description: str,
) -> LedgerEntry:
    existing = await session.scalar(
        select(LedgerEntry).where(LedgerEntry.idempotency_key == idempotency_key)
    )
    if existing:
        return existing
    normalized_amount = normalize_money(amount)
    entry = LedgerEntry(
        ledger_account_id=account.id,
        transaction_id=transaction_id,
        direction=direction,
        amount=normalized_amount,
        currency=account.currency,
        entry_type=entry_type,
        source_type=source_type,
        source_id=source_id,
        idempotency_key=idempotency_key,
        description=description,
    )
    session.add(entry)

    balance = await session.scalar(
        select(LedgerBalance).where(LedgerBalance.ledger_account_id == account.id)
    )
    if balance is None:
        balance = LedgerBalance(
            ledger_account_id=account.id,
            posted_debits=Decimal("0.00"),
            posted_credits=Decimal("0.00"),
            available_balance=Decimal("0.00"),
            pending_balance=Decimal("0.00"),
            currency=account.currency,
        )
        session.add(balance)
    if direction == "debit":
        balance.posted_debits = normalize_money(balance.posted_debits + normalized_amount)
    elif direction == "credit":
        balance.posted_credits = normalize_money(balance.posted_credits + normalized_amount)
    else:
        raise AppError(
            "Ledger entry direction is invalid.", code="invalid_ledger_direction", status_code=422
        )
    balance.available_balance = normalize_money(balance.posted_credits - balance.posted_debits)
    balance.updated_at = utc_now()
    return entry


async def record_reputation_event(
    session: AsyncSession,
    *,
    subject_role: str,
    subject_reference: str,
    category_id: UUID | None,
    want_id: UUID | None,
    event_type: str,
    score_delta: Decimal,
    source_type: str,
    source_id: UUID,
    context: dict[str, Any],
    weight: Decimal = Decimal("1.00"),
) -> ReputationEvent:
    now = utc_now()
    normalized_delta = normalize_score(score_delta)
    normalized_weight = normalize_score(weight)
    event = ReputationEvent(
        subject_role=subject_role,
        subject_reference=subject_reference,
        category_id=category_id,
        want_id=want_id,
        event_type=event_type,
        score_delta=normalized_delta,
        weight=normalized_weight,
        context=context,
        source_type=source_type,
        source_id=source_id,
    )
    session.add(event)

    projection_query = (
        select(ReputationProjection)
        .where(ReputationProjection.subject_role == subject_role)
        .where(ReputationProjection.subject_reference == subject_reference)
    )
    if category_id is None:
        projection_query = projection_query.where(ReputationProjection.category_id.is_(None))
    else:
        projection_query = projection_query.where(ReputationProjection.category_id == category_id)
    projection = await session.scalar(projection_query)
    if projection is None:
        projection = ReputationProjection(
            subject_role=subject_role,
            subject_reference=subject_reference,
            category_id=category_id,
            reputation_score=Decimal("0.00"),
            event_count=0,
            positive_events=0,
            negative_events=0,
        )
        session.add(projection)

    weighted_delta = normalize_score(normalized_delta * normalized_weight)
    projection.reputation_score = normalize_score(projection.reputation_score + weighted_delta)
    projection.event_count += 1
    if weighted_delta > Decimal("0.00"):
        projection.positive_events += 1
    elif weighted_delta < Decimal("0.00"):
        projection.negative_events += 1
    projection.last_event_at = now
    projection.updated_at = now
    return event


async def to_outcome_read(session: AsyncSession, outcome: OutcomeRecord) -> OutcomeRecordRead:
    attribution_rows = await session.scalars(
        select(OutcomeAttribution)
        .where(OutcomeAttribution.outcome_id == outcome.id)
        .order_by(OutcomeAttribution.created_at.asc())
    )
    return OutcomeRecordRead(
        id=outcome.id,
        want_id=outcome.want_id,
        winning_match_id=outcome.winning_match_id,
        winning_offer_id=outcome.winning_offer_id,
        idempotency_key=outcome.idempotency_key,
        status=outcome.status,
        final_price=outcome.final_price,
        currency=outcome.currency,
        selected_result_type=outcome.selected_result_type,
        selected_result_id=outcome.selected_result_id,
        satisfaction_score=outcome.satisfaction_score,
        review_summary=outcome.review_summary,
        fulfillment_notes=outcome.fulfillment_notes,
        recorded_by_client_reference=outcome.recorded_by_client_reference,
        recorded_at=outcome.recorded_at,
        created_at=outcome.created_at,
        updated_at=outcome.updated_at,
        attributions=[
            OutcomeAttributionRead(
                id=attribution.id,
                outcome_id=attribution.outcome_id,
                participant_role=attribution.participant_role,
                participant_reference=attribution.participant_reference,
                attribution_type=attribution.attribution_type,
                weight=attribution.weight,
                created_at=attribution.created_at,
            )
            for attribution in attribution_rows.all()
        ],
    )


def calculate_bounty_split(amount: Decimal) -> tuple[Decimal, Decimal]:
    normalized_amount = normalize_money(amount)
    fee = normalize_money(normalized_amount * BOUNTY_PLATFORM_FEE_RATE)
    return fee, normalize_money(normalized_amount - fee)


def calculate_outcome_score_delta(satisfaction_score: int | None) -> Decimal:
    if satisfaction_score is None:
        return Decimal("0.00")
    return normalize_score(Decimal(satisfaction_score - 3) * Decimal("4.00"))


def dedupe_attributions(
    attributions: list[tuple[str, str, str, Decimal]],
) -> list[tuple[str, str, str, Decimal]]:
    seen: set[tuple[str, str]] = set()
    cleaned: list[tuple[str, str, str, Decimal]] = []
    for role, reference, attribution_type, weight in attributions:
        clean_role = role.strip()
        clean_reference = reference.strip()
        if not clean_role or not clean_reference:
            continue
        key = (clean_role, clean_reference)
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(
            (
                clean_role,
                clean_reference,
                attribution_type.strip() or "supporting",
                normalize_score(weight),
            )
        )
    return cleaned


def to_bounty_read(bounty: Bounty) -> BountyRead:
    return BountyRead(
        id=bounty.id,
        want_id=bounty.want_id,
        sponsor_account_id=bounty.sponsor_account_id,
        client_reference=bounty.client_reference,
        idempotency_key=bounty.idempotency_key,
        status=bounty.status,
        bounty_type=bounty.bounty_type,
        amount=bounty.amount,
        currency=bounty.currency,
        platform_fee_amount=bounty.platform_fee_amount,
        finder_reward_amount=bounty.finder_reward_amount,
        terms_summary=bounty.terms_summary,
        acceptance_criteria=bounty.acceptance_criteria,
        funding_status=bounty.funding_status,
        ledger_transaction_id=bounty.ledger_transaction_id,
        expires_at=bounty.expires_at,
        created_at=bounty.created_at,
        updated_at=bounty.updated_at,
    )


def to_award_read(award: BountyAward) -> BountyAwardRead:
    return BountyAwardRead(
        id=award.id,
        bounty_id=award.bounty_id,
        match_id=award.match_id,
        finder_client_reference=award.finder_client_reference,
        idempotency_key=award.idempotency_key,
        status=award.status,
        award_amount=award.award_amount,
        currency=award.currency,
        decision_reason=award.decision_reason,
        ledger_transaction_id=award.ledger_transaction_id,
        awarded_at=award.awarded_at,
        created_at=award.created_at,
        updated_at=award.updated_at,
    )


def to_payout_read(payout: PayoutIntent) -> PayoutIntentRead:
    return PayoutIntentRead(
        id=payout.id,
        bounty_award_id=payout.bounty_award_id,
        recipient_role=payout.recipient_role,
        recipient_reference=payout.recipient_reference,
        amount=payout.amount,
        currency=payout.currency,
        status=payout.status,
        payout_provider=payout.payout_provider,
        external_reference=payout.external_reference,
        idempotency_key=payout.idempotency_key,
        metadata=payout.payout_metadata,
        created_at=payout.created_at,
        updated_at=payout.updated_at,
    )


def to_ledger_account_read(account: LedgerAccount) -> LedgerAccountRead:
    return LedgerAccountRead(
        id=account.id,
        owner_type=account.owner_type,
        owner_reference=account.owner_reference,
        account_type=account.account_type,
        currency=account.currency,
        status=account.status,
        metadata=account.account_metadata,
        created_at=account.created_at,
        updated_at=account.updated_at,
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


def normalize_money(value: Decimal | int | str) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def normalize_score(value: Decimal | int | str) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None
