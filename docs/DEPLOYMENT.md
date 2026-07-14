# Deployment

Iteration 1 is local-development oriented, with production-oriented configuration examples.

## Local Compose

`docker-compose.yml` defines PostgreSQL, Redis, API, worker, and web services with health checks and named volumes.

## Production considerations

Before production deployment:

- Use managed PostgreSQL with backups and restore testing.
- Use managed Redis or an equivalent broker/cache.
- Store secrets in a secret manager.
- Run migrations as a controlled release step.
- Terminate TLS at a trusted edge or load balancer.
- Configure strict CORS and trusted hosts.
- Add centralized structured log collection.
- Add error monitoring through the adapter boundary.
- Add uptime checks for `/health`, `/ready`, and web routes.
- Add backup, restore, and incident response runbooks.
- Record backup/restore drills, performance budgets, observability signals, beta access events, and operational readiness checks before opening public beta traffic.

## Release command outline

```powershell
docker build -f apps/api/Dockerfile .
docker build -f apps/worker/Dockerfile .
docker build -f apps/web/Dockerfile apps/web
alembic upgrade head
```
