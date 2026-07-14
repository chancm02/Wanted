# Testing

## Backend

Backend validation includes:

- Ruff lint.
- Ruff format check.
- Mypy type check.
- Pytest unit and integration-style tests.
- Alembic migration verification.

Current test coverage includes health, readiness, status, configuration, database connectivity, Redis connectivity, error handling, Celery task registration, and the example worker task.

Iteration 2 adds tests for launch role/category seed scope, identity role APIs, category APIs, requirement schema APIs, and foundation status APIs.

Iteration 3 adds tests for Want requirement validation and the Want create/list/read API routes.

Iteration 4 adds tests for discovery, Want page payloads, follow/save APIs, discovery rendering, and Want page interaction.

Iteration 5 adds tests for deterministic Match evaluation, Hunt APIs, Match submission APIs, Hunt list rendering, and Match submission rendering.

Iteration 6 adds tests for deterministic Offer evaluation, Provider profile APIs, Provider opportunity APIs, subscription intent APIs, Offer submission APIs, Lead Unlock APIs, and Provider workspace interaction.

Iteration 7 adds tests for deterministic demand compatibility, Demand Cluster APIs, I Want This Too APIs, Demand workspace rendering, and Want-page demand actions.

Iteration 8 adds tests for deterministic bounty splits, outcome reputation scoring, Rewards dashboard APIs, Bounty creation APIs, Bounty Award and Payout Intent APIs, Outcome recording APIs, and Rewards workspace interaction.

Iteration 9 adds tests for paid-placement pricing, integrity policy invariants, Monetization dashboard APIs, Featured Want APIs, Priority Hunt APIs, Promoted Offer APIs, Finder Pro APIs, Referral APIs, Sponsored Hunt APIs, and Growth workspace interaction.

Iteration 10 adds tests for deterministic operating coverage math, Operations dashboard APIs, conversation/message APIs, Notification and preference APIs, moderation report/action APIs, dispute APIs, verification APIs, Admin Action APIs, Economics Snapshot APIs, and Operations workspace interaction.

Iteration 11 adds tests for readiness scoring, beta access decisions, Production Readiness dashboard APIs, analytics event APIs, beta invite/access APIs, observability signal APIs, backup/restore drill APIs, performance budget APIs, readiness check APIs, SEO/accessibility hardening, and Production Readiness workspace interaction.

Iteration 12+ adds tests for deterministic liquidity and unmet-demand scoring, AI profitability decisions with runtime-disabled guardrails, Expansion dashboard APIs, category proposal APIs, data partner/import APIs, enterprise account APIs, demand intelligence APIs, AI evaluation APIs, and Expansion workspace interaction.

## Frontend

Frontend validation includes:

- ESLint.
- Prettier check.
- TypeScript type check.
- Vitest component tests.
- Next.js production build.

Current tests include smoke rendering, navigation, system status rendering, create Want form submission, discovery rendering, Want page interaction, Hunt rendering, Match submission interaction, Provider workspace interaction, Demand workspace interaction, Rewards workspace interaction, Growth monetization workspace interaction, Operations workspace interaction, Production Readiness workspace interaction, Expansion workspace interaction, and an accessibility smoke check.

## Smoke

After Docker Compose is running:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/smoke.ps1
```

The smoke script verifies web responses, API responses, PostgreSQL health, Redis health, worker health, and readiness.
