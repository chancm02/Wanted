# ADR 0012: Monetization Growth Integrity

## Status

Accepted.

## Context

Iteration 9 introduces paid growth products: Featured Wants, Priority Hunts, Promoted Offers, Finder Pro, referrals, and sponsored Hunts. These products need to test revenue demand without damaging trust in organic comparisons, Finder reputation, or seeker decisions.

## Decision

Wanted will model Iteration 9 products as payment-intent records under the Monetization boundary:

- Featured Want placements.
- Priority Hunt placements.
- Promoted Offer placements.
- Finder Pro subscriptions.
- Referral Codes and Referral Attributions.
- Sponsored Hunt placements.

Each paid placement stores a disclosure label and integrity policy. Paid placement may create a separate sponsored or featured surface, but it must not mutate deterministic fit scores, reputation projections, or manual seeker selection logic.

## Consequences

- Growth products can be tested before real payment processing exists.
- Users and internal tools can distinguish organic ranking from paid exposure.
- Future moderation, dispute, tax, billing, and admin systems can build on explicit product records instead of inferring revenue from mutable flags.
