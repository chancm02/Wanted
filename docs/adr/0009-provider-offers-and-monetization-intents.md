# ADR 0009: Provider Offers And Monetization Intents

Status: accepted

## Context

Iteration 6 introduces the Provider side of Wanted. Providers need business profiles, the ability to submit Offers against active demand, and the first monetization architecture for subscriptions and lead unlocks. The platform still does not have real authentication or payment processing.

## Decision

- Model `provider_profiles` separately from accounts so provider identity can start with client references and later attach to real accounts.
- Model `offer_submissions` separately from `match_submissions`; Offers are direct fulfillment commitments, not Finder-discovered candidates.
- Store `offer_requirement_evaluations` using the same deterministic requirement comparison helper used by Matches.
- Model `provider_subscriptions` as subscription intent records with tier, pricing, entitlements, checkout status, and payment status.
- Model `lead_unlocks` as idempotent qualified-lead intent records with price, payment status, and a lead snapshot.
- Do not integrate Stripe or any other payment processor in Iteration 6.

## Consequences

- Providers can create profiles, submit Offers, and request lead unlocks during alpha workflows.
- Early monetization pricing and entitlement rules can be tested without moving money.
- The codebase preserves the product distinction between Finder Matches and Provider Offers.
- Iteration 8 can add ledger architecture without calculating balances from mutable subscription or lead unlock rows.
