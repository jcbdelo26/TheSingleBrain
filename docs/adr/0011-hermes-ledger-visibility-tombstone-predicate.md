[← Back to ADR index](README.md)

# ADR-0011: Hermes Ledger Visibility Tombstone Predicate

**Date:** 2026-06-03
**Status:** Accepted
**Triggering decision:** R1 schema review for `reports/hermes-conference-ledger-view-migration-packet-2026-06-03.md`
**Supersedes:** —
**Superseded by:** —

## Context

The Hermes read surface `vw_conference_ledger_hermes` must enforce the two-gate
visibility invariant:

1. the conference is currently content-disclosed by the PM review surface; and
2. Hermes has an active, non-deleted conference visibility grant.

The older glossary text expressed the first gate as
`conference_ledger.processing_status='promoted'` plus a generic
`deleted_at IS NULL` predicate. R1 live schema review on 2026-06-03 proved that
`conference_ledger` has no `deleted_at` column:
`active/verification/hermes-conference-ledger-view-r1-schema-review-2026-06-03.json`.

The same review also confirmed that the split authorization tables now exist:

- `hermes_conference_visibility` owns conference-level Hermes visibility and
  has nullable `deleted_at`.
- `hermes_authorization` is caller-to-client only and must not be joined to the
  conference ledger by `conference_id`.
- `client_scope_assignments` owns active conference-to-client assignment state
  and has nullable `deleted_at` plus `supersedes_assignment_id`.

Prior SOP deviation text records a ledger rollback fallback in which a
`processing_status='rolled_back'` row can act as an immediate tombstone row for
a `conference_id`, with consumer-side query awareness required. Therefore the
safe replacement for a nonexistent `conference_ledger.deleted_at` predicate is
not "any promoted row exists." It is "the active/latest ledger row is promoted."

## Decision

For `vw_conference_ledger_hermes`, resolve the ledger-side tombstone predicate
as: select the latest `conference_ledger` row per `conference_id`, fail closed to
non-promoted rows on timestamp ties, then require that selected row to have
`processing_status = 'promoted'`.

The canonical latest-row ordering for this view is:

```sql
ORDER BY
  last_updated_at DESC,
  CASE WHEN processing_status = 'promoted' THEN 0 ELSE 1 END DESC,
  promoted_at DESC,
  discovered_at DESC,
  execution_id DESC
```

Hermes conference grants remain tombstoned by:

```sql
hermes_conference_visibility.deleted_at IS NULL
```

Active conference-to-client assignment display state remains filtered by:

```sql
client_scope_assignments.deleted_at IS NULL
AND client_scope_assignments.supersedes_assignment_id IS NULL
```

Transcript/citation tombstones remain enforced by transcript hydration and
citation paths using `conference_transcripts.deleted_at IS NULL`; they are not
part of this ledger-only visibility view.

## Reasoning (load-bearing)

Adding `conference_ledger.deleted_at` just to make the old wording compile would
create a new substrate column and a new lifecycle contract without solving the
existing append-style ledger semantics. The live table already represents state
changes through rows with `processing_status`, `last_updated_at`,
`promoted_at`, `discovered_at`, and `execution_id`.

Filtering for any historical `promoted` row would leak after rollback or
demotion if a later non-promoted row exists for the same `conference_id`. The
view must compute the active ledger row first. The tie-breaker is deliberately
fail-closed: if a promoted and non-promoted row share the same latest timestamp,
the non-promoted row wins and Hermes sees no conference.

This keeps the two authorities independent:

- PM/content disclosure authority is represented by the latest ledger row being
  `promoted`.
- Agent visibility authority is represented by a non-deleted
  `hermes_conference_visibility` row with `allowed_at IS NOT NULL`.

It also preserves the Hermes split decision. `hermes_authorization` is
caller-to-client only; it is not a conference visibility table.

## Consequences

- The view packet may advance to R2/R3 using a latest-ledger-row CTE and must not
  reference `conference_ledger.deleted_at`.
- Any future proposal to add `conference_ledger.deleted_at` is a separate
  substrate-schema decision and is not authorized by this ADR.
- R2 must review the latest-row ordering as a security boundary, not a cosmetic
  query choice.
- R3 must validate the exact `CREATE OR REPLACE VIEW` SQL and include a
  dry-run or equivalent compile proof before any operator authorization for view
  DDL.
- Hermes Phase 1 remains NO-GO after this decision; this ADR only resolves the
  view predicate needed before R2/R3.

## Evidence

- R1 blocked old DDL:
  `active/verification/hermes-conference-ledger-view-r1-schema-review-2026-06-03.json`
- Predicate resolution passed dry-run SELECT validation:
  `active/verification/hermes-view-tombstone-predicate-resolution-2026-06-03.json`
- Resolution helper:
  `TUpayvJualJzThAN`, execution `99922`, final active state `false`

## Tracker Linkage

This ADR did not originate from a Pre-build Gate failure row. It records a
load-bearing security-boundary resolution surfaced by R1 on the Hermes view
migration packet. No Tracker deferral row is required.
