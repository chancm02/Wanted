# ADR 0008: Add Hunts, human Match submissions, and deterministic evaluation

## Status

Accepted

## Context

Iteration 5 activates the human Finder side of Wanted. The platform needs Hunts, Finder participation, Match submission, evidence capture, duplicate handling, and deterministic comparison before Provider Offers, payments, reputation, or outcomes are introduced.

## Decision

Add dedicated Hunt and Match tables:

- `hunts` for active work around a published public Want.
- `hunt_participants` for Finder participation.
- `match_submissions` for human-submitted candidate results.
- `match_requirement_evaluations` for deterministic comparison against Want requirements.

Published public Wants create Hunts when submitted, and older public Wants are bootstrapped into Hunts when the Hunt list is read. Match submission stores candidate details, source/evidence, structured attributes, duplicate keys, moderation placeholders, and deterministic fit score.

Evaluation remains rule-based: category-specific Want requirements are compared against submitted structured attributes and price/location fields using the requirement operator. No AI score or AI matching service is introduced.

## Consequences

- Finders can join Hunts and submit evidence-backed Matches before account sessions exist.
- Duplicate detection has a durable key and duplicate relationship without solving full duplicate adjudication yet.
- Requirement evaluations are auditable rows that later Seeker decisions, reputation, and outcomes can reference.
- Iteration 6 can add Provider Offers without merging Offers and Matches into one type-flag table.
