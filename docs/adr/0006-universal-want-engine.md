# ADR 0006: Add universal Want engine

## Status

Accepted

## Context

Iteration 3 needs the first real demand primitive without locking the product to one category or introducing later marketplace workflows too early.

## Decision

Add universal `wants` records with category and requirement schema references, lifecycle fields, visibility, budget/location/timing fields, and monetization placeholders that can remain inert until later iterations.

Add `want_requirements` as schema-definition-backed structured demand fields. Category-specific values stay in requirement rows, while the Want record remains universal.

Expose create, list, and read APIs, and add a frontend create Want screen backed by published category requirement schemas.

## Consequences

- A Want can be created before real authentication by leaving creator identity nullable.
- Required category fields are validated against published schemas.
- Draft and published states exist before discovery, following, matching, or offers.
- Later iterations can build Want pages, Hunts, Matches, and monetization without replacing the core demand schema.
