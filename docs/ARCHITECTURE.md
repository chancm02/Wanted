# Architecture

Wanted is a modular monolith with a Next.js frontend, FastAPI backend, Celery worker, PostgreSQL database, and Redis broker/cache.

## System shape

- `apps/web`: Next.js app, TypeScript, Tailwind CSS, accessible UI primitives, status page, and application shell placeholder.
- `src/wanted/api`: FastAPI application factory, middleware, error handlers, and versioned routes.
- `src/wanted/workers`: Celery app and safe example task.
- `src/wanted/core`: configuration, logging, identifiers, UTC time, money, pagination, and errors.
- `src/wanted/db`: SQLAlchemy setup, transactions, base conventions, and foundation models.
- `src/wanted/domains`: empty or minimal future domain boundaries.
- `migrations`: Alembic migration history.

## Boundary rules

- Routes translate HTTP to application calls. They do not own domain behavior.
- Domain behavior belongs under domain modules as later iterations introduce it.
- External vendors are wrapped by adapters.
- Marketplace concepts are not modeled as generic type-flag tables when they have different domain meaning.
- Requirement schemas handle category-specific fields; the Want model remains universal in later iterations.

## Foundation tables

Iteration 1 creates infrastructure tables only:

- `audit_events` for immutable operational and security audit records.
- `outbox_events` for reliable future event publication and idempotent side effects.

No Want, Match, Offer, Provider, Finder, Bounty, or Reputation product tables are created in Iteration 1.

## Runtime concerns

- Request IDs are attached to every API response and log context.
- Readiness checks verify PostgreSQL and Redis connectivity.
- Security headers are applied by middleware.
- CORS and trusted host settings are environment-driven.
- Money utilities use `Decimal`.
- Times are generated in UTC.
- Pagination primitives are shared.

## Future extension

The codebase intentionally leaves room for AI Agents, search provider swaps, payment providers, analytics providers, file storage providers, and email providers through adapter boundaries. None of those integrations are active in Iteration 1.
