# Cold-Zone Inventory — run 20260525-2307-9b3a7c

6 candidates, all read-only or doc-only; no new loop spawning per Night3 line 27.

## 1. index-orphan-confirmation-sweep
- **files**: `reports/INDEX.md`
- **leverage**: Night3 Dashboard line 82 + Open Item #6: "2 proposed rows surfaced…one-line operator yes/no needed"
- **scope**: Append 2 confirmed orphan rows (verbatim-pivot-seed fixture + 20260525-2050-4952 run-brief dir) per CLAUDE.md one-file-per-commit rule.
- **collision-risk**: low — direct-edit, single file, no Hot-set overlap.

## 2. eow-backfill-decision-2026-05-22
- **files**: `docs/SingleBrain_EOW_2026_05_22.md` (new) OR patch `SingleBrain_EOW_2026_05_15.md`
- **leverage**: Night3 Open Item #4: "back-fill 2026-05-22 EOW or skip to 2026-05-29?"
- **scope**: Operator-decision-then-author; back-fills 10-day-stale EOW.
- **collision-risk**: low — historical docs cold since 2026-05-22.

## 3. tracker-overdue-review-sweep
- **files**: `docs/SingleBrain_DecisionActionTracker.md` (rows #1–#17)
- **leverage**: Tracker rows #1–#15 all `next_review_date=2026-05-18` (overdue 7d); MEMORY 5647 "16 of 17 rows overdue".
- **scope**: Refresh `next_review_date` + `last_review_at` per row; 0 new policy.
- **collision-risk**: medium — denylist file edited directly; operator-gated; not loop-fireable.

## 4. apply-plan-unit-author
- **files**: new `reports/apply-plan-verbatim-pivot-wave-a.md`
- **leverage**: Night3 Next-Session #2: "apply-plan unit author…ideally authored interactively"
- **scope**: New plan slug listing U7+U9+C5+counsel+/batch prereqs.
- **collision-risk**: medium — Pre-build Gate fires (new artifact); Q1/Q2/Q3 likely YES.

## 5. impl-plan-16pr-section-add
- **files**: `docs/SingleBrain_Implementation_Plan.md`
- **leverage**: Dashboard line 80 advisory: "16-PR verbatim-substrate-pivot has no Plan §"
- **scope**: Add § referencing modular-lollipop.md; doc-only.
- **collision-risk**: low-medium — denylist-adjacent (Plan), but additive section.

## 6. tracker25-status-mutation-per-adr0006
- **files**: `docs/SingleBrain_DecisionActionTracker.md` row #25
- **leverage**: ADR-0006 Consequences #4: "set `status: completed`, append `unblock_trigger: see ADR-0006`"
- **scope**: One-row status mutation closing the ADR-promotion bookkeeping.
- **collision-risk**: medium — same file as #3; sequence them.
