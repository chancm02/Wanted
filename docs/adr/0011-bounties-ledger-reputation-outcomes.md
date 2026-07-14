# ADR 0011: Bounties, Ledger, Reputation, and Outcomes

## Status

Accepted.

## Context

Iteration 8 needs to connect marketplace value creation to money, reputation, and fulfillment without pretending the platform has real payment processing, authenticated accounts, or dispute operations. Bounties should create auditable funding intent, awards should queue payout intent, and outcomes should update contextual reputation.

## Decision

Wanted will model value flow with explicit domain records:

- Bounties store funding intent, fee splits, and acceptance criteria.
- Ledger accounts, entries, and balances record architectural money movement using `Decimal`.
- Bounty Awards queue Payout Intents for Finders.
- Reputation Events remain immutable and update Reputation Projections for leaderboards.
- Outcome Records capture fulfillment state and Outcome Attributions identify participants who created value.

The Iteration 8 API exposes these through `/api/v1/rewards/*`, and the frontend adds a Rewards workspace at `/app/rewards`.

## Consequences

- The platform can verify bounty, payout, reputation, and outcome workflows before integrating payment providers.
- Ledger rows are append-oriented and idempotency-keyed, which keeps future payment-provider retries safer.
- Reputation is contextual by role, participant reference, and category.
- Real funds movement, charge/refund handling, disputes, tax reporting, and admin controls remain future work.
