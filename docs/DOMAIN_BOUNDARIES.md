# Domain Boundaries

The backend uses explicit module boundaries so future iterations can add behavior incrementally without turning the codebase into one large routes folder.

## Domain map

- `identity`: accounts, roles, sessions, verification, and profile identity.
- `categories`: category families, category metadata, and category governance.
- `requirements`: requirement definitions, Want requirements, schema versions, and deterministic evaluation.
- `wants`: universal Want lifecycle and visibility.
- `hunts`: Hunt participation, coverage, activity, and deadlines.
- `finders`: Finder onboarding, interests, submissions, earnings, and reputation surfaces.
- `providers`: business profiles, service areas, entitlements, and reputation.
- `matches`: human-submitted candidate results, evidence, duplicate handling, and seeker decisions.
- `offers`: provider commitments, terms, negotiation, promotions, and decisions.
- `demand`: I Want This Too, derived Wants, demand clusters, and buying groups.
- `bounties`: bounty rules, holds, releases, refunds, and disputes.
- `ledger`: append-only accounting records and account balances.
- `reputation`: contextual immutable reputation events and projections.
- `outcomes`: fulfillment records and long-term outcome checkpoints.
- `monetization`: subscriptions, features, promotions, lead unlocks, and sponsored Hunts.
- `economics`: revenue, costs, margins, runway, and operating thresholds.
- `notifications`: in-app, email, preferences, and digests.
- `messaging`: conversations around Wants, Matches, Offers, and moderation.
- `moderation`: reports, queues, actions, appeals, and audit trails.
- `search`: PostgreSQL search first, provider abstraction later.
- `analytics`: product event abstraction and provider routing.
- `expansion`: category expansion, data partnerships, enterprise products, demand intelligence, and AI profitability evaluation records.
- `admin`: operational controls and internal tools.
- `future_agents`: architectural placeholder for later AI Agent participation.

Iteration 2 activates the identity, categories, and requirements boundaries with database-backed foundations only.

Iteration 3 activates the Wants boundary with universal Want records, schema-driven Want requirements, draft/publish states, and create/list/read APIs. It still does not implement real authentication, matching, offers, payments, moderation workflows, or AI runtime behavior.

Iteration 4 expands the Wants boundary into the alpha demand surface: public discovery, public and workspace Want pages, follow/save interactions, and Want activity events. Follow/save records use a client reference until real account sessions are introduced.

Iteration 5 activates the Hunts and Matches boundaries with public Hunt pages, Finder participation, evidence-backed Match submissions, duplicate keys, and deterministic requirement evaluation rows. Finder identity still uses client references until real sessions exist.

Iteration 6 activates the Providers, Offers, and Monetization boundaries with Provider profiles, distinct Offer submissions, deterministic Offer requirement evaluations, Provider subscription intent records, and Lead Unlock intent records. Provider identity still uses client references until real sessions exist, and monetization records do not process real payments.

Iteration 7 activates the Demand boundary with Demand Clusters, I Want This Too joins, derived Want records, and buying group membership. Demand joins still use client references until real sessions exist, and cluster compatibility is deterministic and conservative until richer similarity scoring is introduced.

Iteration 8 activates the Bounties, Ledger, Reputation, and Outcomes boundaries with Bounty funding intents, Bounty Awards, Payout Intents, append-only ledger entries, contextual Reputation Events, projected Finder leaderboards, Outcome records, and Outcome attribution. Participant identity still uses client references until real sessions exist, and money movement records remain architectural until a real payment processor is integrated.

Iteration 9 expands the Monetization boundary with Featured Want, Priority Hunt, Promoted Offer, Finder Pro, Referral, and Sponsored Hunt intent records. Paid products carry explicit disclosure labels and integrity policies so growth experiments do not rewrite organic fit scores, seeker decisions, or Reputation projections.

Iteration 10 activates the Messaging, Notifications, Moderation, Admin, and Economics boundaries with durable conversation/message records, in-app Notification records and preferences, moderation reports/actions, trust disputes, verification checks, admin action records, and economics snapshots. These systems remain provider-neutral: no SMS, email vendor, payment processor, or external compliance service is integrated yet.

Iteration 11 activates the Analytics boundary with provider-neutral product event records and expands Admin operations with controlled beta invites/access events, observability signals, performance budgets, backup/restore drills, and operational readiness checks. These records intentionally precede external analytics, monitoring, backup, and beta-access vendors.

Iteration 12+ activates the Expansion boundary with category proposal records, data partner and import batch records, enterprise account pipeline records, demand intelligence snapshots, and AI profitability evaluations. These records intentionally precede external data feeds, enterprise billing, and runtime AI integrations.
