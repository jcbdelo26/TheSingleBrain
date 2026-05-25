# 03-merge — solutions × dimensions

Three sub-agents dispatched in parallel (single Agent() block). All three returned within ≤200-word cap and 5-bullet schema. No `⚠ over-cap` flags.

## Solutions table

| Dimension | Sub-agent 1 (isomorphism w/ U7) | Sub-agent 2 (implementer-trap audit) | Sub-agent 3 (contract-first / consumer anchors) | Conflict? |
|---|---|---|---|---|
| SOLUTION angle | Mirror U7's section skeleton; walk §U9 once, drop substrate into matching slots | Lead with "Implementer Traps & Disambiguations" §0 of 5 likely misreads; then consolidate §U9 verbatim | Lead with "Downstream Consumer Contract" enumerating apply-plan / U10 / U18 + their grep anchors; fill §U9 substrate under those anchors | No conflict (3 distinct layout strategies; all internally consistent with §U9) |
| BLAST RADIUS | `reports/wf-verbatim-backfill-workflow-spec.md` (new); read-only consult U7 + §U9 | `reports/wf-verbatim-backfill-workflow-spec.md` only | `reports/wf-verbatim-backfill-workflow-spec.md` (single file create) | **No conflict** — all three match allowlist exactly |
| ACCEPTANCE SIGNAL | Registry grep ≥4 + visual diff vs U7 (isomorphism) | Registry grep ≥4 + `grep -c "\[empirical-uncertainty\]"` ≥3 | Registry grep ≥4 + `grep -c "\[empirical-uncertainty:"` ≥3 + `grep -c "^## \|^### "` ≥10 | **No conflict** — all three supersets/refinements of the registry-declared signal; none replaces it |
| RECOMMENDATION | ship-it | ship-it | ship-it | **No conflict** — consensus ship-it |
| Risks named (informational) | (R1) U7 skeleton may not natively slot reclaim S1-S5 / reachability state machine / quarantine table; (R2) U7 phrasing inherited may misread in backfill context | (R1) §0 trap list inflates scope into policy invention if editorialized; (R2) §U9 source lines may drift between read/write — must pin commit SHA | (R1) Anchor names drift from U7 conventions; (R2) empirical-uncertainty annotations get prose-buried instead of grep-addressable | n/a — risks are angle-specific, not contradictory |

## Convergence assessment

- **BLAST RADIUS** — all three identical (allowlist match). ✅ Consensus.
- **RECOMMENDATION** — all three `ship-it`. ✅ Consensus.
- **ACCEPTANCE SIGNAL** — registry-declared signal preserved in all three; each adds a different bonus structural assertion (isomorphism check / `[empirical-uncertainty]` count plain / `[empirical-uncertainty:LUn]` indexed count + anchor count). These are *additive*, not contradictory. ✅ Consensus on the floor signal; refinements stack cleanly.
- **SOLUTION angle** — three distinct layout strategies. Genuinely different approaches to the same decision-free interior. **Complementary, not conflicting** (per `feedback_g25_complement_conflict.md` HR — past learning). Per that feedback, G2.5 should NOT fire on complement conflicts; it fires only on incompatible designs.

## ⚠ conflict / ⚠ over-cap markers

**None.**

The three angles are complementary refinements: isomorphism gives **structural stability** (mirrors a known-good shape), trap-audit gives **misread resilience** (defends against common implementer errors), contract-first gives **downstream grep stability** (locks anchor names for cited consumers). All three could in principle be applied simultaneously to a single spec — the angles are layout disciplines, not exclusive architectural commitments. No `⚠ conflict` row.

## G2.5 firing decision

Per `references/gate-format.md` §G2.5: "Fires IFF either (a) `03-merge.md` has ≥1 `⚠ conflict` row, OR (b) operator passed `--gate-on-converge`."

Neither condition holds:
- (a) → No `⚠ conflict` rows in the table above.
- (b) → Operator did not pass `--gate-on-converge` (only argument was the C4 candidate name).

**G2.5 SKIPS.** Step 4 will write `04-selection.md` with a `consensus-auto-selected` note + the consolidated consensus design. Advance to Step 5 (dry-run in worktree).
