# ADR 0004: Add audit and outbox infrastructure in Iteration 1

## Status

Accepted

## Context

Wanted will need auditability for moderation, financial, reputation, outcome, and security events. It will also need reliable side effects for notifications, analytics, and future integrations.

## Decision

Create only foundation tables in Iteration 1:

- `audit_events`
- `outbox_events`

Do not create future product tables until their iteration.

## Consequences

- Later features can record immutable operational history from the beginning.
- Event publication can use the outbox pattern instead of coupling route handlers to external vendors.
- Iteration 1 avoids speculative marketplace schema.
