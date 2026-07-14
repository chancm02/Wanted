# Roadmap

## Iteration 1: Foundation

Create the runnable repository foundation: docs, Next.js app, FastAPI API, Celery worker, PostgreSQL, Redis, migrations, tests, CI, Docker Compose, smoke checks, and safe operational defaults.

## Iteration 2: Identity, roles, profiles, categories, and requirement schemas

Introduce accounts, role assignment, profile placeholders, initial category records, and versioned requirement definitions.

Status: implemented as foundation tables, seed records, read APIs, and frontend foundation visibility.

## Iteration 3: Universal Want Engine and create Want flow

Implement universal Wants, structured requirements, draft/publish states, and a create flow.

Status: implemented as universal Want tables, schema-driven requirement validation, create/list/read APIs, and a frontend create Want screen.

## Iteration 4: Discovery, Want pages, follows, saves, and activity

Build public/private Want pages, discovery, following, saving, and activity feeds. This is the target point for invite-only alpha.

Status: implemented as public discovery, public/workspace Want pages, follow/save APIs, and Want activity events.

## Iteration 5: Finders, Hunts, Match submissions, and deterministic comparison

Activate human Finder workflows, Hunt participation, Match submission, evidence, duplicate handling, and requirement evaluation.

Status: implemented as Hunt tables, Finder participation, Match submission APIs, duplicate detection keys, deterministic requirement evaluations, and a Finder Hunt workspace.

## Iteration 6: Providers, Offers, subscriptions, lead unlock architecture, and early monetization

Introduce Provider profiles, Offers, paid access concepts, and first revenue experiments.

Status: implemented as Provider profiles, Provider opportunity APIs, distinct Offer submissions, deterministic Offer evaluations, Provider subscription intent records, Lead Unlock intent records, and a Provider workspace.

## Iteration 7: I Want This Too, derived Wants, demand clusters, and buying groups

Support demand aggregation and compatible Want clusters.

Status: implemented as Demand Cluster tables, I Want This Too APIs, derived Want creation, buying group membership, Want-page demand actions, and a Demand workspace.

## Iteration 8: Bounties, ledger, payouts architecture, reputation, outcomes, and leaderboards

Add ledger architecture, bounty flows, contextual reputation events, outcome records, and ranking foundations.

Status: implemented as Bounty records, ledger accounts/entries/balances, Bounty Award and Payout Intent records, contextual Reputation Events and projections, Outcome records with attribution, Finder leaderboard APIs, and a Rewards workspace.

## Iteration 9: Featured Wants, Priority Hunts, Promoted Offers, Finder Pro, referrals, and sponsored Hunts

Expand monetization while preserving organic evaluation and reputation integrity.

Status: implemented as paid-placement intent records for Featured Wants, Priority Hunts, Promoted Offers, Finder Pro subscriptions, Referral Codes and attributions, Sponsored Hunts, integrity-policy metadata, pricing APIs, and a Growth monetization workspace.

## Iteration 10: Messaging, notifications, moderation, disputes, verification, admin, and economics dashboard

Build operational systems required for a real marketplace.

Status: implemented as conversation and message records, in-app Notification records and preferences, moderation reports/actions, trust disputes, verification checks, admin action audit records, economics snapshots, operating coverage calculations, operations APIs, and an Operations workspace.

## Iteration 11: Production hardening and controlled public beta

Security review, performance, backups, restore testing, observability, analytics, accessibility, SEO, and beta operations.

Status: implemented as provider-neutral analytics events, observability signals, performance budget records, backup/restore drill records, operational readiness checks, controlled beta invite/access records, production readiness APIs, a Production Readiness workspace, metadata/robots/sitemap hardening, and a keyboard skip link.

## Iteration 12 and later

Category expansion, data partnerships, enterprise products, demand intelligence, and profit-justified AI features.

Status: implemented as category expansion proposal records, data partner and import batch records, enterprise account pipeline records, demand intelligence snapshots, profit-justified AI evaluation records with runtime disabled guardrails, expansion APIs, and an Expansion Intelligence workspace.
