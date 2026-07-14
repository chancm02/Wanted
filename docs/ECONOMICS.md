# Economics

Wanted must monetize early without requiring AI operating costs or massive consumer scale.

## Launch revenue streams

- Provider subscriptions.
- Featured Wants.
- Priority Hunts.
- Promoted Offers.
- Finder Pro.
- Verified Provider features where legally appropriate.
- Bounty platform fees.
- Lead unlocks.
- Sponsored Hunts.
- Qualified leads.

Iteration 6 models Provider subscription and Lead Unlock intent records so pricing, entitlements, idempotency, and payment state are audit-ready before a payment provider is integrated. These records do not claim cash collection until a real payment processor is added.

Iteration 8 models Bounty funding intents, ledger accounts, double-entry ledger entries, payout intents, platform fee attribution, and Finder payable balances. These records make economics auditable without claiming that funds were charged, held, or paid by an external processor.

Iteration 9 models Featured Want, Priority Hunt, Promoted Offer, Finder Pro, Referral, and Sponsored Hunt intent records. Each paid surface stores disclosure and integrity-policy metadata so monetization can be tested without overriding organic comparison, fit scores, reputation, or seeker choice.

Iteration 10 adds Economics Snapshot records and an Operations dashboard that combines revenue intent, bounty fee intent, monthly recurring revenue, variable costs, fixed costs, gross profit, gross margin, and operating coverage against the 125% target. These are operating metrics and intent records, not claims of settled cash.

Iteration 12+ adds enterprise account pipeline MRR, demand intelligence revenue estimates, category expansion economics, data partner intake records, and AI profitability evaluations. AI evaluations are planning records only: a use case must clear gross margin and payback thresholds with human-review and runtime-disabled guardrails before it can be considered profit-justified.

## Later revenue streams

- Transaction fees.
- Referrals.
- Financing, insurance, inspection, and logistics partnerships.
- Demand intelligence.
- Enterprise and API products.
- Group buying.
- AI Agent marketplace.
- AI-powered premium tools.

## Cost attribution

The Economics Engine should eventually attribute:

- Revenue by product line and participant type.
- Variable costs such as payment processing, refunds, verification, messaging, email, storage, search/data APIs, and future AI costs.
- Fixed costs such as hosting, database, Redis, monitoring, SaaS tools, and legal allocations.

## Operating principle

Trailing 30-day gross profit should cover at least 125% of expected next-month operating costs before materially increasing spending.

This rule is intentionally preserved as a product and engineering constraint.
