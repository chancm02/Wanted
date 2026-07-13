# ADR 0001: Use a modular monolith

## Status

Accepted

## Context

Wanted has many domains: Wants, Hunts, Finders, Providers, Matches, Offers, Demand, Bounties, Ledger, Reputation, Outcomes, Monetization, Moderation, Search, Analytics, and Admin.

Microservices would add operational cost before the product has stable domain boundaries or revenue.

## Decision

Build a modular monolith using FastAPI, SQLAlchemy, PostgreSQL, Redis, Celery, and Next.js.

## Consequences

- Deployment and local development stay simpler.
- Domain boundaries are explicit in code and docs.
- Future service extraction remains possible when a boundary has real independent scaling or ownership needs.
