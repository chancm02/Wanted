# Security

Iteration 1 establishes security defaults and documentation. It does not claim any compliance certification.

## Current controls

- `.env` and `.env.*` are ignored, except `.env.example`.
- `.env.example` contains placeholders only.
- GitHub Actions includes a gitleaks secret scan.
- API middleware emits request IDs.
- API middleware applies baseline security headers.
- CORS and trusted hosts are environment-configured.
- Centralized exception handling prevents accidental stack traces in API responses.
- Audit and outbox foundation tables preserve future auditability.
- Iteration 10 adds durable moderation reports, moderation actions, trust disputes, verification checks, and admin action records for operational auditability.
- Iteration 11 adds operational readiness checks, backup/restore drill records, observability signals, and controlled beta invite/access records.
- Iteration 12+ adds data partner privacy review statuses and AI profitability guardrails that keep runtime AI disabled until reviewed.

## Future controls

- Production authentication and session management.
- Password hashing or external identity provider integration.
- Role-based and object-level authorization.
- Rate limiting implementation.
- File upload scanning and S3-compatible storage controls.
- Data export and account deletion flows.
- Backup and restore testing.
- Dependency scanning policy and vulnerability triage.
- Session-backed permissions, object-level authorization, appeals, external trust/compliance integrations, and production vendor integrations.

## Secrets

Never commit real tokens, API keys, certificates, private keys, passwords, or production URLs containing credentials. Rotate any secret that is accidentally committed.
