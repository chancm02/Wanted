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

## Frontend

Frontend validation includes:

- ESLint.
- Prettier check.
- TypeScript type check.
- Vitest component tests.
- Next.js production build.

Current tests include smoke rendering, navigation, system status rendering, and an accessibility smoke check.

## Smoke

After Docker Compose is running:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/smoke.ps1
```

The smoke script verifies web responses, API responses, PostgreSQL health, Redis health, worker health, and readiness.
