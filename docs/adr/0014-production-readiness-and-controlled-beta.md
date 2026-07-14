# ADR 0014: Production Readiness And Controlled Beta Records

## Status

Accepted.

## Context

Iteration 11 prepares Wanted for controlled public beta without adding external vendors too early. The platform needs evidence for security review, performance, backup/restore testing, observability, analytics, accessibility, SEO, and beta access operations.

## Decision

Add provider-neutral records for analytics events, beta invites, beta access decisions, backup/restore drills, observability signals, performance budgets, and operational readiness checks. Expose them through `/api/v1/production/*` and a Production Readiness workspace.

Add web metadata, robots, sitemap, and a keyboard skip link as the first SEO/accessibility hardening pass.

## Consequences

- Beta readiness can be inspected and smoke-tested before external analytics, monitoring, backup, or access-control vendors are selected.
- Operational evidence is durable and auditable.
- Public beta access remains controlled by invite records until production authentication and authorization land.
- Later vendor integrations can consume these records without owning core domain behavior.
