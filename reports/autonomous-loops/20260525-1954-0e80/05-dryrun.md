# 05-dryrun — worktree execution + acceptance signals

## Worktree

```
Path:    .scratch/worktrees/sb-autonomous-loop-20260525-1954-0e80/
Branch:  sb-loop/u9-backfill-spec-1954
Forked from: feature/wf-11-meet-recording-sync @ 89b0998
git worktree add: SUCCESS (new branch sb-loop/u9-backfill-spec-1954 created)
```

**Sister worktree noted**: `.scratch/worktrees/sb-autonomous-loop-20260525-1944-c1ab/` on branch `sb-loop/u5-privacy-p9-p13-1944` is the parallel session executing C1 (U5 Privacy-Compliance Agent P9-P13). Disjoint path + disjoint branch + disjoint file allowlist — no collision risk.

## Edits applied

Single file authored inside the worktree per the consensus design from `04-selection.md`:

```
reports/wf-verbatim-backfill-workflow-spec.md   (NEW, 322 lines, 322 insertions)
```

Section structure (14 numbered sections + provenance footer):

- §0 Implementer Traps & Disambiguations (5 traps; from sub-agent 2)
- §1 Downstream Consumer Contract (3 named consumers; from sub-agent 3)
- §2 Workflow Modes (3 modes: single / batch / reclaim_historical)
- §3 Multi-Factor Priority Score (5 weights, verbatim from §U9)
- §4 Quarantine Substrate (table schema + 3 escalation gates)
- §5 OpenAI Rate-Limit Posture (LU1 annotated)
- §6 HYBRID Load-Balancing with WF-11 (DPP P0-PREEMPT semantics; ADR-0003)
- §7 Continuous Cron Schedule
- §8 Reclaim Sub-Mode (S1–S5 with full SQL for S1; downstream §S4 anchor for U10)
- §9 Reachability State Machine (DDL + S1-S5 state enum)
- §10 Efficiency Posture (Lens 4 corrections; LU2 + LU3 annotated)
- §11 Pre-Apply Probes (P-Probe-A / P-Probe-B with SQL)
- §12 Lens-1 Flagged Gaps (Pinecone ID format; client_slug on Krez records)
- §13 Out-of-Scope (deferred to apply-plan unit)
- §14 Empirical Uncertainty Index (LU1/LU2/LU3 table)

Sibling-spec heading style mirrored from `reports/wf11-verbatim-ingest-amendment-spec.md` (sub-agent 1 isomorphism discipline).

## Acceptance signal results

### Floor signal (registry-declared — must pass)

```
$ test -f reports/wf-verbatim-backfill-workflow-spec.md
file_exists: OK ✅

$ grep -c "backfill\|conference_ledger\|backfill_state\|content_hash" reports/wf-verbatim-backfill-workflow-spec.md
13   (registry threshold: ≥4) ✅
```

### Bonus structural assertions (composite design)

```
$ grep -c "\[empirical-uncertainty:LU[123]\]" reports/wf-verbatim-backfill-workflow-spec.md
7    (consensus design threshold: ≥3) ✅

$ grep -cE "^## |^### " reports/wf-verbatim-backfill-workflow-spec.md
27   (consensus design threshold: ≥10) ✅

$ grep -c "we-want-to-plan-modular-lollipop.md" reports/wf-verbatim-backfill-workflow-spec.md
2    (consensus design threshold: ≥1) ✅
```

### Generic structural assertions (always)

```
$ git -C <worktree> diff --cached --stat
 reports/wf-verbatim-backfill-workflow-spec.md | 322 ++++++++++++++++++++++++++
 1 file changed, 322 insertions(+)
✅ Diff matches allowlist exactly (1 file, allowlist file only)

$ git -C <worktree> ls-files --others --exclude-standard
(empty)
✅ No untracked files outside allowlist

Lint script: not present in repo — skipped (not a failure)
Test script: not present in repo — skipped (not a failure)
```

### Aggregate

**All 5 structural assertions PASS. Acceptance signal: GREEN.**

## Diff summary (`git diff --cached --stat`)

```
 reports/wf-verbatim-backfill-workflow-spec.md | 322 ++++++++++++++++++++++++++
 1 file changed, 322 insertions(+)
```

## Worktree status

- Spec file: STAGED in worktree (`git add reports/wf-verbatim-backfill-workflow-spec.md`)
- NOT committed in worktree (G4 will decide rollout posture; preserves "preserve worktree + write REJECTED.md" path under reject branch)
- Run-brief artifacts (`reports/autonomous-loops/20260525-1954-0e80/*`) are in the MAIN worktree, not this isolated one — they were authored before worktree creation per skill design

## Pre-G4 self-check

| Step 6 G4 input | Status |
|---|---|
| Worktree path | `.scratch/worktrees/sb-autonomous-loop-20260525-1954-0e80/` |
| Acceptance signal | GREEN (all 5 assertions PASS) |
| Diff summary | 1 file changed, 322 insertions, allowlist-match |
| Allowlist violation | None |
| Cross-session worktree collision | None (sister C1 worktree disjoint) |
| ADR-worthiness | LOW — spec consolidates already-decided substrate; no new architectural commitments. Possible ADR-worthy surface: the *pattern* of "spec-only unit absorbs sub-mode rather than spawning new primitive" (per §8 Pre-build Gate rationale cited from CLAUDE.md ## Vocabulary). That pattern is candidate ADR-0004 if operator elects. |
