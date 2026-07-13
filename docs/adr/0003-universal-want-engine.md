# ADR 0003: Preserve a universal Want model

## Status

Accepted

## Context

Vehicles are an important launch category, but Wanted is not a vehicle marketplace. Category-specific tables for each Want type would make future expansion expensive.

## Decision

Future Wants will use a universal model. Category-specific fields will be handled through versioned requirement schemas.

## Consequences

- Requirement evaluation can become consistent across categories.
- New categories can be introduced without redesigning core Want storage.
- Schema governance becomes a first-class product and engineering concern.
