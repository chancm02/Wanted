# ADR 0005: Add identity, category, and requirement schema foundations

## Status

Accepted

## Context

Iteration 2 needs enough structure for accounts, participant roles, profiles, launch categories, and requirement schemas without implementing real authentication or Want creation yet.

## Decision

Add database-backed foundations for:

- Accounts.
- Participant roles.
- Account role assignments.
- Role-specific participant profiles.
- Launch categories.
- Published versioned requirement schemas.
- Requirement definitions.

Seed the initial human roles, the reserved future AI Agent role, four launch category families, and v1 requirement definitions for those categories.

## Consequences

- A single account can hold multiple roles.
- Finder, Provider, and Seeker profiles can diverge without separate account identities.
- Category-specific Want fields remain schema-driven.
- Iteration 3 can build the universal Want Engine against real category/schema records.
- No password storage, login flow, payments, Want creation, Match submission, or AI runtime behavior is introduced.
