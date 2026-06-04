# ADR-0010: Default-to-Progress P0-Preempt Discipline

**Date:** 2026-06-01
**Status:** Accepted
**Triggering decision:** KI-15 disposition for A4 `velvet-harbor-falcon` fire-prep
**Supersedes:** —
**Superseded by:** —

---

## Context

The U9 `WF-Verbatim-Backfill` specification introduced a scheduling discipline referred to in the A4 plan as "DPP discipline": Default-to-Progress plus P0-preempt scheduling. The rule appears in U9 as if ADR-backed, but KI-15 in `reports/velvet-harbor-falcon.md` correctly flagged that no ADR actually existed for it.

The first concrete consumer was the U9 specification itself. A4 is now the second concrete consumer because it implements the `reclaim_historical` mode, HYBRID priority, and P0-PREEMPT detector behavior before any live A4 fire can be considered. That satisfies the Pre-build Gate Q3 2nd-asker threshold for promoting the discipline from spec-local guidance to ADR-backed project convention.

## Decision

Adopt Default-to-Progress with P0-preempt scheduling as the governing discipline for recoverable historical backfill work.

Default-to-Progress means eligible recoverable work should continue on the normal bounded cadence instead of waiting for perfect downstream readiness. P0-preempt is the narrow exception: work may jump ahead only when the record is recoverable, time-sensitive, and close to irreversible loss.

For A4/U9, P0-PREEMPT is limited to rows where:

```text
days_until_ttl < 7
AND error_class NOT IN ('counsel_review_pending', 'operator_flagged_non_us', 'drive_404')
```

It is not general TTL pressure, not any quarantine row, and not an excuse to spawn extra workers.

## Reasoning (load-bearing)

The discipline balances two risks:

1. Waiting for every adjacent system to become perfect can let recoverable historical material age out of Drive before A4 has a chance to reclaim it.
2. Treating every blocked or stale row as urgent creates noisy scheduling, wasted executor slots, and compliance mistakes.

The chosen rule keeps the normal path simple: proceed on a bounded cadence for work that is already eligible. It reserves preemption only for records that are both near TTL loss and actually recoverable.

The exclusion list is load-bearing:

- `counsel_review_pending` is not recoverable by running faster; it needs counsel state.
- `operator_flagged_non_us` is not recoverable by running faster; it needs operator/counsel disposition.
- `drive_404` is not recoverable by running faster; it is forensic-record-only unless a separate recovery path appears.

The n8n execution constraint is also load-bearing. P0-PREEMPT changes cadence or queue priority; it does not create more worker lanes. A4 must preserve the `concurrency=1` operating assumption and must not oversubscribe shared n8n executor capacity.

## Consequences

- A4 KI-15 is resolved. Future A4 fire-prep no longer needs to ask whether DPP/P0-preempt deserves Tracker-only deferral or ADR promotion.
- A4 Bundle 4 must implement P0-PREEMPT exactly as a narrow detector, not as generic "urgent backlog" logic.
- A4 fire-prep review should validate the three excluded `error_class` values and the `days_until_ttl < 7` threshold.
- Cron-frequency increase or queue-priority changes are allowed only inside the bounded P0-PREEMPT rule. Worker-pool expansion is out of bounds.
- Future backfill or recovery workflows that want to use DPP/P0-preempt must cite this ADR and state their own recoverable-vs-forensic exclusion list.

## Re-trigger Conditions

Revisit or supersede this ADR if any of these occur:

- A second production workflow outside A4/U9 adopts DPP/P0-preempt and needs a different recoverability threshold.
- A real TTL-loss incident shows the seven-day window is too short or too long.
- n8n executor capacity changes materially enough that `concurrency=1` is no longer the operating assumption.
- Counsel or operator policy changes make one of the excluded classes recoverable without additional human disposition.

## Tracker Linkage

This ADR resolves KI-15 from `reports/velvet-harbor-falcon.md`; it did not originate from a Pre-build Gate NO row. No Tracker deferral row is required.
