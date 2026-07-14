# Architecture

Wanted is a modular monolith with a Next.js frontend, FastAPI backend, Celery worker, PostgreSQL database, and Redis broker/cache.

## System shape

- `apps/web`: Next.js app, TypeScript, Tailwind CSS, accessible UI primitives, status page, app shell, create Want flow, discovery, Want pages, Finder Hunt workspace, Provider workspace, Demand workspace, Rewards workspace, Growth monetization workspace, Operations workspace, Production Readiness workspace, and Expansion Intelligence workspace.
- `src/wanted/api`: FastAPI application factory, middleware, error handlers, and versioned routes.
- `src/wanted/workers`: Celery app and safe example task.
- `src/wanted/core`: configuration, logging, identifiers, UTC time, money, pagination, and errors.
- `src/wanted/db`: SQLAlchemy setup, transactions, base conventions, and foundation models.
- `src/wanted/domains`: domain boundaries for identity, categories, requirements, Wants, and future marketplace modules.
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

Iteration 2 adds early domain foundation tables:

- `accounts`.
- `participant_roles`.
- `account_roles`.
- `participant_profiles`.
- `categories`.
- `requirement_schemas`.
- `requirement_definitions`.

Iteration 3 adds the first universal demand tables:

- `wants`.
- `want_requirements`.

Iteration 4 adds alpha interaction and activity tables:

- `want_follows`.
- `saved_wants`.
- `want_activity_events`.

Iteration 5 adds Finder workflow and deterministic comparison tables:

- `hunts`.
- `hunt_participants`.
- `match_submissions`.
- `match_requirement_evaluations`.

Iteration 6 adds Provider, Offer, and early monetization architecture tables:

- `provider_profiles`.
- `offer_submissions`.
- `offer_requirement_evaluations`.
- `provider_subscriptions`.
- `lead_unlocks`.

Iteration 7 adds demand aggregation tables:

- `demand_clusters`.
- `demand_cluster_members`.
- `demand_joins`.
- `derived_wants`.
- `buying_groups`.
- `buying_group_members`.

Iteration 8 adds value-flow and outcome tables:

- `ledger_accounts`.
- `ledger_entries`.
- `ledger_balances`.
- `bounties`.
- `bounty_awards`.
- `payout_intents`.
- `reputation_events`.
- `reputation_projections`.
- `outcome_records`.
- `outcome_attributions`.

Provider subscriptions, lead unlocks, bounties, and payout intents are architecture records only; real payment processing is not active.

Iteration 9 adds monetization growth tables:

- `featured_want_placements`.
- `priority_hunt_placements`.
- `promoted_offer_placements`.
- `finder_pro_subscriptions`.
- `referral_codes`.
- `referral_attributions`.
- `sponsored_hunt_placements`.

Paid placement records store disclosure labels and integrity policies; they do not mutate Match/Offer fit scores or Reputation projections.

Iteration 10 adds operations and trust tables:

- `conversations`.
- `conversation_messages`.
- `notifications`.
- `notification_preferences`.
- `moderation_reports`.
- `moderation_actions`.
- `trust_disputes`.
- `verification_checks`.
- `admin_actions`.
- `economics_snapshots`.

Operations records use client references until real authentication lands. Messaging and notification records are internal/in-app only; SMS and external email delivery are not active. Economics snapshots preserve the 125% operating coverage target without claiming collected cash.

Iteration 11 adds production hardening and beta tables:

- `analytics_events`.
- `beta_invites`.
- `beta_access_events`.
- `backup_restore_drills`.
- `observability_signals`.
- `performance_budgets`.
- `operational_readiness_checks`.

These records are provider-neutral. They preserve readiness evidence before adding external analytics, error monitoring, uptime, backup, or beta-access vendors.

Iteration 12+ adds expansion intelligence tables:

- `category_expansion_proposals`.
- `data_partners`.
- `data_import_batches`.
- `enterprise_accounts`.
- `demand_intelligence_snapshots`.
- `ai_profitability_evaluations`.

Expansion records keep category expansion, partner data intake, enterprise packaging, demand intelligence, and AI planning auditable before real partner feeds, enterprise billing, or AI runtime are integrated.

## Iteration 2 endpoints

- `GET /api/v1/identity/roles`.
- `GET /api/v1/categories`.
- `GET /api/v1/categories/{category_slug}/requirement-schema`.
- `GET /api/v1/foundation/iteration-2`.

## Iteration 3 endpoints

- `POST /api/v1/wants`.
- `GET /api/v1/wants`.
- `GET /api/v1/wants/{identifier}`.

## Iteration 4 endpoints

- `GET /api/v1/wants/discovery`.
- `GET /api/v1/wants/{identifier}/page`.
- `POST /api/v1/wants/{identifier}/follow`.
- `DELETE /api/v1/wants/{identifier}/follow`.
- `POST /api/v1/wants/{identifier}/save`.
- `DELETE /api/v1/wants/{identifier}/save`.

## Iteration 5 endpoints

- `GET /api/v1/hunts`.
- `GET /api/v1/hunts/{identifier}`.
- `POST /api/v1/hunts/{identifier}/join`.
- `POST /api/v1/hunts/{identifier}/matches`.

## Iteration 6 endpoints

- `POST /api/v1/providers`.
- `GET /api/v1/providers`.
- `GET /api/v1/providers/opportunities`.
- `GET /api/v1/providers/{identifier}`.
- `POST /api/v1/providers/{identifier}/subscriptions`.
- `GET /api/v1/providers/{identifier}/offers`.
- `POST /api/v1/providers/{identifier}/offers/{want_identifier}`.
- `POST /api/v1/providers/{identifier}/lead-unlocks`.

## Iteration 7 endpoints

- `GET /api/v1/demand/clusters`.
- `GET /api/v1/demand/wants/{identifier}`.
- `POST /api/v1/demand/wants/{identifier}/join`.

## Iteration 8 endpoints

- `GET /api/v1/rewards/dashboard`.
- `GET /api/v1/rewards/wants/{identifier}/bounties`.
- `POST /api/v1/rewards/wants/{identifier}/bounties`.
- `POST /api/v1/rewards/bounties/{bounty_id}/awards`.
- `POST /api/v1/rewards/wants/{identifier}/outcomes`.
- `GET /api/v1/rewards/leaderboards/finders`.
- `GET /api/v1/rewards/ledger/accounts`.
- `GET /api/v1/rewards/ledger/overview`.

## Iteration 9 endpoints

- `GET /api/v1/monetization/dashboard`.
- `GET /api/v1/monetization/pricing`.
- `POST /api/v1/monetization/wants/{identifier}/featured`.
- `POST /api/v1/monetization/wants/{identifier}/priority-hunt`.
- `POST /api/v1/monetization/providers/{provider_identifier}/offers/{offer_id}/promotion`.
- `POST /api/v1/monetization/finders/pro`.
- `POST /api/v1/monetization/referrals/codes`.
- `POST /api/v1/monetization/referrals/attributions`.
- `POST /api/v1/monetization/wants/{identifier}/sponsored-hunt`.

## Iteration 10 endpoints

- `GET /api/v1/operations/dashboard`.
- `POST /api/v1/operations/conversations`.
- `POST /api/v1/operations/conversations/{conversation_id}/messages`.
- `POST /api/v1/operations/notifications`.
- `POST /api/v1/operations/notifications/{notification_id}/read`.
- `PUT /api/v1/operations/notifications/preferences`.
- `POST /api/v1/operations/moderation/reports`.
- `POST /api/v1/operations/moderation/actions`.
- `POST /api/v1/operations/disputes`.
- `POST /api/v1/operations/disputes/{dispute_id}/resolve`.
- `POST /api/v1/operations/verification/checks`.
- `POST /api/v1/operations/verification/checks/{check_id}/review`.
- `POST /api/v1/operations/admin/actions`.
- `POST /api/v1/operations/economics/snapshots`.

## Iteration 11 endpoints

- `GET /api/v1/production/readiness`.
- `POST /api/v1/production/analytics/events`.
- `POST /api/v1/production/beta/invites`.
- `POST /api/v1/production/beta/access-events`.
- `POST /api/v1/production/backup-restore-drills`.
- `POST /api/v1/production/observability/signals`.
- `POST /api/v1/production/performance/budgets`.
- `POST /api/v1/production/readiness-checks`.

## Iteration 12+ endpoints

- `GET /api/v1/expansion/dashboard`.
- `POST /api/v1/expansion/categories/proposals`.
- `POST /api/v1/expansion/data-partners`.
- `POST /api/v1/expansion/data-partners/{partner_id}/imports`.
- `POST /api/v1/expansion/enterprise/accounts`.
- `POST /api/v1/expansion/demand-intelligence/snapshots`.
- `POST /api/v1/expansion/ai/evaluations`.

## Runtime concerns

- Request IDs are attached to every API response and log context.
- Readiness checks verify PostgreSQL and Redis connectivity.
- Security headers are applied by middleware.
- CORS and trusted host settings are environment-driven.
- Money utilities use `Decimal`.
- Times are generated in UTC.
- Pagination primitives are shared.

## Future extension

The codebase intentionally leaves room for AI Agents, search provider swaps, payment providers, analytics providers, file storage providers, and email providers through adapter boundaries. Iteration 12+ adds AI profitability evaluation records only; no runtime AI, external model provider, autonomous outreach, or agent execution is active.
