# Decision-Action Tracker — Overdue Gate Resolution Patch

**Status**: DRAFT for operator review — NOT applied
**Date drafted**: 2026-05-22
**Trigger**: Per `docs/SingleBrain_Handoff_2026_05_22.md` §Current State Dashboard line "Tracker overdue gate", 16 of 17 rows have `next_review_date: 2026-05-18` (passed 4 days ago as of 2026-05-22). Per Tracker §Enforcement, `/sb-eow` blocks publication until rows are reviewed or refreshed.

---

## Empirical state — what's actually overdue

`grep -n "next_review_date: 2026-05-18"` returns 16 hits at lines: 57, 71, 85, 99, 113, 127, 141, 155, 169, 183, 197, 211, 225, 239, 253, 267, 284.

| # | Row id | originating_plan §reference | deferral_reason (short) | unblock_gate (short) |
|---|---|---|---|---|
| 1 | `fix-b-wf11b-camelcase-fallback` | sequential-meerkat Phase 10/11 | shared infra; explicit user OK + R3 | explicit user OK + R3 review |
| 2 | `fix-c-bq-audit-error-normalization` | sequential-meerkat Phase 11 | shared infra; explicit user OK | explicit user OK |
| 3 | `m4-raw-events-pinecone-namespace` | sequential-meerkat Phase 7 / Wave 3 | dual-write costs; D2 plausible-not-committed | 2nd-vertical commitment OR D2 re-grilled |
| 4 | `m6-changelog-mv-slack-callback` | sequential-meerkat Phase 10 | Slack audit scope; Stage 2 attention | Slack `audit` scope + WF-14 prep |
| 5 | `m7-contradiction-detection-job` | sequential-meerkat Phase 10 | needs ≥4w `exception_registry` data | ≥4w `exception_registry` rows |
| 6 | `m13-emergent-pattern-sop` | sequential-meerkat Phase 10 | needs ~30d `exception_registry` data | ~30d `exception_registry` data |
| 7 | `m14-runtime-drift-gate` | sequential-meerkat Phase 10 | Phase-2 launch criterion | Phase-2 launch decision |
| 8 | `y-wave-3-lens-migration` | sequential-meerkat Phase 7 (D5) | aggressive lens migration is Y-Wave-3 | 2nd-vertical commitment OR D5 re-grilled |
| 9 | `y-wave-4-surfaces-implementation` | sequential-meerkat Phase 7 (D4) | needs Y-Wave-2/3 substrate + agent trustworthiness | surface brief approved + first prototype scoped |
| 10 | `drift-detection-runtime` | sequential-meerkat Phase 11 §11.3 T4 | needs steady-state data | Wave 2 + 30d data + state_transitions ≥50 |
| 11 | `event-driven-wake-up` | sequential-meerkat Phase 11 §11.3 T6 | data-driven gate | M10 P95 ≥25min × 2w OR operator-reported lag |
| 12 | `strategic-decision-lineage` | sequential-meerkat Phase 11 §11.3 GR3-1 | very few strategic decisions queryable yet | ≥3 strategic decisions traced + operator-felt need |
| 13 | `learning-agent-row8` | sequential-meerkat Phase 11 §11.3 GR3-2 + Phase 12 §12.1 | SB is audit-and-observability NOW; learning needs substrate maturity | ≥6mo `state_transitions` + ≥6mo `exception_registry` + Surface_Agent_v0 operational + Phase-3 build window |
| 14 | `individual-outward-substrate-expansion` | sequential-meerkat Phase 8 §N2 | personal-memory privacy/permission complexity | operator-validated demand for personal-note substrate |
| 15 | `triggers-registry-unification` | sequential-meerkat Phase 7 §G7 / Charter §6 | only ~10 active triggers today; docs exercise at current scale | Phase 2 / WF-14 starts |
| 17 | `wf11-pathz-dsar-slack-audit-log-purge` | glistening-snacking-finch §Phase 6 + Deviation §C5 + R7 review | DSAR Art. 17 follow-on for 38-41 ricochet DMs | DSAR Art. 17 erasure request from 5 attendees OR proactive purge decision |
| 16 | `gitlink-claude-code-security-review-resolve` | sequential-meerkat Phase 12 §12.5 | pre-existing gitlink without `.gitmodules` registration | operator decision next dev session |

> Row 18 (`client-fulfillment-drive-ingest-deferred`) is NOT overdue — its `next_review_date: 2026-05-26` is still future-dated.

---

## Option A — Bulk-extend (~2 min, fastest)

For each of the 16 overdue rows, add two lines AFTER the existing `next_review_date: 2026-05-18` line:

```markdown
| **last_review_at** | 2026-05-22 |
| **next_review_date** | 2026-06-05 |
```

And update the original `next_review_date: 2026-05-18` line to a comment-style audit:

```markdown
| **next_review_date** | ~~2026-05-18~~ bulk-extended 2026-05-22 → see next_review_date below |
```

**Mechanical apply**: not safe via simple sed (markdown table rows are not unique enough for a global replace; need per-row handling). Operator should apply via a single editor pass:
1. Open `docs/SingleBrain_DecisionActionTracker.md`
2. Search `next_review_date | 2026-05-18`
3. For each match, prepend strike-through + add new line below
4. Save + commit with: `docs(tracker): bulk-extend 16 overdue rows next_review_date 2026-05-18 → 2026-06-05`

**Cost**: ~2 min. No row-by-row honest review. `/sb-eow` unblocked.

**Risk**: defers the honest "is this still pending?" question for 2 weeks. If any row's `unblock_gate` has actually fired (e.g., `Wave 2 + 30d data` for `drift-detection-runtime`), bulk-extension misses the opportunity to flip status to `unblock-triggered`. Per `[Review rounds accumulate scar tissue]` memory: "discard speculation conditional on data-not-yet-collected, don't preserve-in-sibling-file." Bulk-extension preserves all speculation; honest review prunes it.

---

## Option B — Row-by-row honest review (~20-30 min)

For each of the 16 rows, ask:

1. Is the row's `unblock_gate` still unmet?
   - YES → bump `next_review_date` per Option A; add `last_review_at: 2026-05-22`
   - NO (gate has fired) → change `status` to `unblock-triggered`; add `last_review_at: 2026-05-22` + a note explaining what changed
   - UNCLEAR (gate text is ambiguous; data needed) → escalate; flag for follow-on
2. Is the row's `originating_plan` still relevant?
   - YES → keep
   - NO (originating plan superseded or abandoned) → change `status` to `abandoned`; add `last_review_at: 2026-05-22` + cross-ref to superseding plan
3. Optional: re-evaluate `deferral_reason` against current empirical state.

**Cost**: ~20-30 min for 16 rows (~1-2 min each, with ~5 min for the larger structural rows like `learning-agent-row8`).

**Benefit**: honest pruning. Status flips for any row whose gate has empirically fired. Better signal-to-noise in next bi-weekly review.

---

## Option C — Hybrid (recommended default)

Hybrid path:
1. **Quick honest pass** (~5 min): scan all 16 rows, identify any row whose gate has obviously fired (e.g., `learning-agent-row8` requires ≥6 months of `state_transitions` data — has that landed? almost certainly NO, so leave pending; `triggers-registry-unification` requires Phase 2 / WF-14 to start — has that landed? NO, leave pending).
2. **Bulk-extend the rest** (~2 min): for all rows whose gate is empirically still unmet, apply Option A's bulk-extension pattern.
3. **Status-flip the few obvious unblock-triggered rows** (~3 min): for rows whose gate has fired (likely none based on quick read, but worth checking), do the Option B status flip.
4. **Commit**: `docs(tracker): bulk-extend 14 overdue rows next_review_date + status-flip 2 unblock-triggered (2026-05-22 bi-weekly review)`.

**Total cost**: ~10 min.

**Why default**: balances Option A's speed against Option B's honesty. Most of the 16 rows have gates that obviously haven't fired (substrate maturity gates, Wave 2/3 gates, ≥X months of data gates). Quick honest pass identifies the exceptions cheaply.

---

## Quick gate-status assessment (pre-review)

Per the empirical scan I did during this draft:

| Row | Quick gate-status read | Likely action |
|---|---|---|
| `fix-b-wf11b-camelcase-fallback` | explicit user OK still not given | bulk-extend |
| `fix-c-bq-audit-error-normalization` | explicit user OK still not given | bulk-extend |
| `m4-raw-events-pinecone-namespace` | no 2nd-vertical commitment | bulk-extend |
| `m6-changelog-mv-slack-callback` | Slack audit scope not yet granted | bulk-extend |
| `m7-contradiction-detection-job` | <4w of `exception_registry` data | bulk-extend |
| `m13-emergent-pattern-sop` | <30d of `exception_registry` data | bulk-extend |
| `m14-runtime-drift-gate` | Phase 2 hasn't launched | bulk-extend |
| `y-wave-3-lens-migration` | no 2nd-vertical commitment | bulk-extend |
| `y-wave-4-surfaces-implementation` | no first prototype scoped | bulk-extend |
| `drift-detection-runtime` | Wave 2 not landed | bulk-extend |
| `event-driven-wake-up` | M10 P95 not measured 2w | bulk-extend |
| `strategic-decision-lineage` | <3 strategic decisions traced | bulk-extend |
| `learning-agent-row8` | substrate maturity gates years away | bulk-extend |
| `individual-outward-substrate-expansion` | no operator-validated demand | bulk-extend |
| `triggers-registry-unification` | Phase 2 / WF-14 not started | bulk-extend |
| **`wf11-pathz-dsar-slack-audit-log-purge`** | **No DSAR Art. 17 request received; no proactive purge decision** | **bulk-extend** |
| `gitlink-claude-code-security-review-resolve` | Operator decision pending | **operator decides this one specifically** (still pending = bulk-extend; or resolve now per Tracker Entry 16) |

**Net**: 16 of 17 overdue rows should bulk-extend (no gate has fired). Row #16 (gitlink-resolve) is the only one with a different decision: operator should resolve it now per Tracker Entry 16 referenced in multiple recent handoffs.

---

## Recommended applied patch

If operator says "apply Option C with this assessment":

1. Bulk-extend rows 1-15 + 17 to `next_review_date: 2026-06-05`, `last_review_at: 2026-05-22`, note: "bulk extension per bi-weekly cycle resume; quick-pass review confirmed gates still unmet."
2. For row 16 (`gitlink-claude-code-security-review-resolve`): operator-prompt — drop via `git rm --cached` OR formally register as submodule. Defer if operator has no preference; otherwise resolve.
3. Commit per CLAUDE.md per-file rule.

---

## Notes for operator

- This patch file is **NOT a canonical SoT**. It's a draft that surfaces what bulk-extension would do; operator applies via direct edit of `docs/SingleBrain_DecisionActionTracker.md`.
- Once applied, delete this draft (or move to `reports/` with `superseded` status row in INDEX.md).
- The `/sb-eow` Friday gate becomes unblocked once any one of: (a) all 16 rows have `next_review_date > TODAY()`, (b) any row's `status` changes from `pending`, (c) explicit deferral note is appended per Tracker §Enforcement point 3.
