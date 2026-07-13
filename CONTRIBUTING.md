# Contributing

Wanted is built as a modular monolith. Keep domain logic out of route handlers, avoid speculative product tables, and preserve the human-powered launch strategy.

## Local workflow

1. Create or update `.env` from `.env.example`.
2. Install backend and frontend dependencies.
3. Make the smallest coherent change.
4. Run relevant lint, format, type, and tests.
5. Run Docker Compose smoke checks when service wiring changes.

## Engineering rules

- Use UUID identifiers for public domain records unless an ADR says otherwise.
- Store times in UTC.
- Use decimal money primitives, never floating point money.
- Wrap vendor integrations behind adapters.
- Prefer database constraints for important invariants.
- Keep financial, moderation, reputation, and outcome systems auditable.
- Do not commit secrets.

## Commit style

Use concise imperative messages, for example:

```text
Create iteration 1 foundation
```
