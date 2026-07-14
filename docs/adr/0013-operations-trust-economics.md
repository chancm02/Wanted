# ADR 0013: Operations Trust And Economics Records

## Status

Accepted.

## Context

Iteration 10 needs marketplace operations without turning the product into an external-vendor integration project. The master brief requires messaging, notifications, moderation, disputes, verification, admin controls, and economics visibility, but real authentication, payment processing, SMS, email delivery, and compliance vendor integrations are still deferred.

## Decision

Add durable internal records for conversations, messages, in-app notifications, notification preferences, moderation reports, moderation actions, trust disputes, verification checks, admin actions, and economics snapshots.

Expose these through `/api/v1/operations/*` and a single Operations workspace. Use client references until session-backed identity exists. Compute operating coverage against the preserved target that trailing gross profit should cover at least 125% of expected next-month operating costs.

## Consequences

- Trust, safety, communication, and economics work can now be tested and audited.
- External delivery providers remain replaceable because the domain model does not depend on SMS, email, payment, or compliance vendors.
- The economics dashboard shows operating intent and cost snapshots; it does not claim settled cash until payment processing is integrated.
- Later auth and authorization work must tighten object-level access around these records.
