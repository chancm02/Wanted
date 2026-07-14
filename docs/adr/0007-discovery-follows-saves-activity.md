# ADR 0007: Add alpha discovery and Want interaction surface

## Status

Accepted

## Context

Iteration 4 is the invite-only-alpha target. The platform needs published Want discovery, public and workspace Want pages, lightweight follows, saves, and activity before Finder and Hunt workflows are introduced.

Real authentication is still intentionally deferred, so the interaction model needs to work locally without pretending account sessions exist.

## Decision

Add dedicated tables for:

- Want follows.
- Saved Wants.
- Want activity events.

Expose discovery, page, follow, and save APIs under the existing Wants route boundary. Discovery returns only published public Wants. Public page reads can require published public visibility, while workspace page reads can use the broader internal page payload until object-level authorization exists.

Use `client_reference` as the temporary idempotency key for follows and saves. Keep nullable account references on interaction tables so real auth can replace the client reference flow later without replacing the schema.

## Consequences

- Invite-only alpha users can browse public demand and signal interest before Hunts are active.
- Activity events create an early timeline for Wants without introducing notifications or messaging yet.
- Private/draft page behavior is represented in the app route, but it is not a security boundary until authentication and authorization are implemented.
- Iteration 5 can build Finder/Hunt participation on top of active public Want demand.
