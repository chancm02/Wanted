# Wanted

Wanted is a category-agnostic, human-powered demand network and reverse marketplace. People post what they want; human Finders and Providers compete to make it happen.

This repository currently includes Iterations 1-12+: a production-oriented foundation, identity/category/schema foundations, the first universal Want creation flow, the invite-only-alpha discovery surface, the first human Finder/Hunt/Match workflow, Provider Offers with early monetization architecture, demand aggregation with I Want This Too, derived Wants, and buying groups, bounty/ledger/reputation/outcome foundations, featured Wants, priority/sponsored Hunts, promoted Offers, Finder Pro, referrals, operations for messaging/moderation/verification/admin/economics, production-readiness records for analytics, observability, performance budgets, backup/restore drills, SEO/accessibility hardening, controlled beta access, and expansion intelligence for category proposals, data partnerships, enterprise accounts, demand signals, and profit-justified AI evaluation records. It deliberately avoids real authentication, real payment processing, AI runtime behavior, SMS, and external messaging/email providers.

## Prerequisites

- Windows 11 or Windows 10 with PowerShell.
- Docker Desktop with the Linux engine enabled.
- Node.js 24 and npm 11.
- Python 3.13.
- Git.

## Setup on Windows

From PowerShell in the repository root:

```powershell
Copy-Item .env.example .env
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
npm install --prefix apps/web
```

## Start the application

Make sure Docker Desktop is running, then:

```powershell
docker compose --env-file .env up --build
```

The services are:

- Web app: http://localhost:3000
- System status: http://localhost:3000/status
- API health: http://localhost:8000/health
- API readiness: http://localhost:8000/ready
- API docs: http://localhost:8000/docs
- Iteration 2 foundation: http://localhost:3000/app/foundation
- Create Want: http://localhost:3000/app/create-want
- Discover Wants: http://localhost:3000/app/discover
- Finder Hunts: http://localhost:3000/app/hunts
- Provider workspace: http://localhost:3000/app/providers
- Demand clusters: http://localhost:3000/app/demand
- Rewards workspace: http://localhost:3000/app/rewards
- Growth monetization: http://localhost:3000/app/monetization
- Operations workspace: http://localhost:3000/app/operations
- Production readiness: http://localhost:3000/app/production
- Expansion intelligence: http://localhost:3000/app/expansion

## Stop the application

```powershell
docker compose down
```

To remove local PostgreSQL and Redis volumes:

```powershell
docker compose down --volumes
```

## Rebuild

```powershell
docker compose build --no-cache
docker compose --env-file .env up
```

## Run migrations

With the Python virtual environment activated and PostgreSQL running:

```powershell
alembic upgrade head
```

To inspect the current migration state:

```powershell
alembic current
```

## Run tests and checks

Backend:

```powershell
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy src
python -m pytest tests/backend tests/worker
```

Frontend:

```powershell
npm --prefix apps/web run lint
npm --prefix apps/web run format:check
npm --prefix apps/web run typecheck
npm --prefix apps/web run test
npm --prefix apps/web run build
```

Smoke test after Compose is running:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/smoke.ps1
```

## Inspect logs

```powershell
docker compose logs -f api
docker compose logs -f worker
docker compose logs -f web
docker compose logs -f postgres
docker compose logs -f redis
```

## Common troubleshooting

- If `docker version` cannot connect to the daemon, start Docker Desktop and confirm the Linux engine is running.
- If ports 3000, 8000, 5432, or 6379 are already used, stop the conflicting process or change the Compose port mapping.
- If API readiness fails, check PostgreSQL and Redis health with `docker compose ps`.
- If frontend status shows the API unavailable, verify `NEXT_PUBLIC_API_BASE_URL` in `.env`.
- If Python package installation fails, confirm `py -3.13 --version` works.

## Repository map

- `apps/web`: Next.js frontend.
- `apps/api`: API Docker entrypoint.
- `apps/worker`: worker Docker entrypoint.
- `src/wanted`: FastAPI, Celery, shared backend foundation, and domain boundaries.
- `migrations`: Alembic migrations.
- `docs`: product, architecture, security, testing, deployment, economics, and ADRs.
- `scripts`: local automation, including smoke checks.

## Iteration 2 API routes

- `GET /api/v1/identity/roles`
- `GET /api/v1/categories`
- `GET /api/v1/categories/{category_slug}/requirement-schema`
- `GET /api/v1/foundation/iteration-2`

## Iteration 3 API routes

- `POST /api/v1/wants`
- `GET /api/v1/wants`
- `GET /api/v1/wants/{identifier}`

## Iteration 4 API routes

- `GET /api/v1/wants/discovery`
- `GET /api/v1/wants/{identifier}/page`
- `POST /api/v1/wants/{identifier}/follow`
- `DELETE /api/v1/wants/{identifier}/follow`
- `POST /api/v1/wants/{identifier}/save`
- `DELETE /api/v1/wants/{identifier}/save`

## Iteration 5 API routes

- `GET /api/v1/hunts`
- `GET /api/v1/hunts/{identifier}`
- `POST /api/v1/hunts/{identifier}/join`
- `POST /api/v1/hunts/{identifier}/matches`

## Iteration 6 API routes

- `POST /api/v1/providers`
- `GET /api/v1/providers`
- `GET /api/v1/providers/opportunities`
- `GET /api/v1/providers/{identifier}`
- `POST /api/v1/providers/{identifier}/subscriptions`
- `GET /api/v1/providers/{identifier}/offers`
- `POST /api/v1/providers/{identifier}/offers/{want_identifier}`
- `POST /api/v1/providers/{identifier}/lead-unlocks`

## Iteration 7 API routes

- `GET /api/v1/demand/clusters`
- `GET /api/v1/demand/wants/{identifier}`
- `POST /api/v1/demand/wants/{identifier}/join`

## Iteration 8 API routes

- `GET /api/v1/rewards/dashboard`
- `GET /api/v1/rewards/wants/{identifier}/bounties`
- `POST /api/v1/rewards/wants/{identifier}/bounties`
- `POST /api/v1/rewards/bounties/{bounty_id}/awards`
- `POST /api/v1/rewards/wants/{identifier}/outcomes`
- `GET /api/v1/rewards/leaderboards/finders`
- `GET /api/v1/rewards/ledger/accounts`
- `GET /api/v1/rewards/ledger/overview`

## Iteration 9 API routes

- `GET /api/v1/monetization/dashboard`
- `GET /api/v1/monetization/pricing`
- `POST /api/v1/monetization/wants/{identifier}/featured`
- `POST /api/v1/monetization/wants/{identifier}/priority-hunt`
- `POST /api/v1/monetization/providers/{provider_identifier}/offers/{offer_id}/promotion`
- `POST /api/v1/monetization/finders/pro`
- `POST /api/v1/monetization/referrals/codes`
- `POST /api/v1/monetization/referrals/attributions`
- `POST /api/v1/monetization/wants/{identifier}/sponsored-hunt`

## Iteration 10 API routes

- `GET /api/v1/operations/dashboard`
- `POST /api/v1/operations/conversations`
- `POST /api/v1/operations/conversations/{conversation_id}/messages`
- `POST /api/v1/operations/notifications`
- `POST /api/v1/operations/notifications/{notification_id}/read`
- `PUT /api/v1/operations/notifications/preferences`
- `POST /api/v1/operations/moderation/reports`
- `POST /api/v1/operations/moderation/actions`
- `POST /api/v1/operations/disputes`
- `POST /api/v1/operations/disputes/{dispute_id}/resolve`
- `POST /api/v1/operations/verification/checks`
- `POST /api/v1/operations/verification/checks/{check_id}/review`
- `POST /api/v1/operations/admin/actions`
- `POST /api/v1/operations/economics/snapshots`

## Iteration 11 API routes

- `GET /api/v1/production/readiness`
- `POST /api/v1/production/analytics/events`
- `POST /api/v1/production/beta/invites`
- `POST /api/v1/production/beta/access-events`
- `POST /api/v1/production/backup-restore-drills`
- `POST /api/v1/production/observability/signals`
- `POST /api/v1/production/performance/budgets`
- `POST /api/v1/production/readiness-checks`

## Iteration 12+ API routes

- `GET /api/v1/expansion/dashboard`
- `POST /api/v1/expansion/categories/proposals`
- `POST /api/v1/expansion/data-partners`
- `POST /api/v1/expansion/data-partners/{partner_id}/imports`
- `POST /api/v1/expansion/enterprise/accounts`
- `POST /api/v1/expansion/demand-intelligence/snapshots`
- `POST /api/v1/expansion/ai/evaluations`
