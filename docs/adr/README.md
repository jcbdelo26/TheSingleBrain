# Architectural Decision Records (ADRs)

This directory holds **write-once, read-by-future-architects** records of architectural decisions whose reasoning matters beyond the moment of decision. Distinct from `docs/SingleBrain_DecisionActionTracker.md` (which is write-many, read-by-current-operator-during-planning and tracks deferrals expecting re-evaluation).

## When to write an ADR

Per `CLAUDE.md` § Single Brain Operations § Vocabulary § Pre-build Gate (A2 path), an ADR is written when:

1. A Pre-build Gate decision answers **NO** to one of the 3 questions, AND
2. The NO reason is **load-bearing** — future operators reading the codebase need to know *why* the artifact was not built, not just *that* it was deferred.

ADRs are NOT written for ephemeral reasons ("not worth it right now"), self-evident rejections, or routine deferrals expecting re-evaluation. Those stay Tracker-only.

ADRs MAY also be written outside the Pre-build Gate path when `/improve-codebase-architecture` produces a candidate-rejection with load-bearing reasoning (per that skill's Step 3 discipline).

## File naming

```
NNNN-<topic-slug>.md
```

- `NNNN` — zero-padded 4-digit sequential number (`0001`, `0002`, …)
- `<topic-slug>` — short kebab-case description

For Pre-build Gate rejections specifically:
```
NNNN-pre-build-gate-rejection-<artifact-topic>.md
```

## Required structure

```markdown
# ADR-NNNN: <Title>

**Date:** YYYY-MM-DD
**Status:** Accepted | Superseded | Deprecated
**Triggering decision:** <plan slug / Pre-build Gate fire / direct architectural review>
**Supersedes:** ADR-NNNN (if any) | —
**Superseded by:** ADR-NNNN (if any) | —

## Context

What was being considered? What problem was the proposed artifact going to solve?

## Decision

What was decided? (One sentence.)

## Reasoning (load-bearing)

Why the decision was made, in terms a future explorer can act on. THIS is what makes the ADR worth keeping — if this section is "we didn't feel like it," it's not load-bearing and shouldn't be an ADR.

## Consequences

What follows from this decision? What's now out-of-bounds? What re-triggers the decision (e.g., "if a 2nd vertical commits", "if the Charter §10.2 amendment lands")?

## Tracker linkage

If this ADR came from a Pre-build Gate failure, link the corresponding `docs/SingleBrain_DecisionActionTracker.md` row by `deferred_id`. The Tracker row's `unblock_trigger` should read `"see ADR-NNNN"`.
```

## Relationship to other docs

| Document | Audience | Cadence | Mutation |
|---|---|---|---|
| `docs/SingleBrain_DecisionActionTracker.md` | Current operator during planning | Read every Phase 3 run | Row-level mutations (status, unblock_trigger, notes) |
| `docs/adr/NNNN-*.md` | Future architects + agents reading the codebase | Read when investigating an architectural question | Write-once; supersession-only (never delete) |
| `docs/SingleBrain_Substrate_Charter_v0.md` | All operators | Read at session start for substrate orientation | Versioned amendments |
| `CLAUDE.md` § Vocabulary | All Claude sessions | Read at session start | Term-adds + sharpening |

## Provenance

This directory was lazy-created on 2026-05-19 as part of the Pre-build Gate implementation (Candidate 4 from `reports/concept-map-dataeng-silver-platter.md` after grilling-loop closure with Fork-5 = A2). Before this date, the codebase had no `docs/adr/` and recorded architectural decisions inline in handoffs / Charter / CLAUDE.md.
