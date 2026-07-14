# ADR 0010: Demand Aggregation And Derived Wants

Status: accepted

## Context

Iteration 7 introduces the demand-network features that distinguish Wanted from an ordinary marketplace: users can click I Want This Too, personalize a compatible Want, or join early buying group demand. The platform still does not have real account sessions.

## Decision

- Model `demand_clusters` as the aggregate demand object for compatible Wants.
- Model `demand_joins` separately from follows and saves because joining demand changes market liquidity.
- Model `derived_wants` as links from a source Want to an actual personalized Want record.
- Model `buying_groups` and `buying_group_members` separately from generic demand joins so group thresholds and member-specific requirements can evolve.
- Use deterministic compatibility scoring from requirement overlap and overrides.
- Use client references until authentication is introduced.

## Consequences

- Seekers can express co-demand without creating duplicate public Wants.
- Personalized Wants remain auditable and connected to the original demand cluster.
- Providers and future monetization systems can see aggregate demand formation.
- Later iterations can improve compatibility scoring without changing the core demand tables.
