# 06-rollout — G4 outcome

## Operator decision

**G4 reply: `approve`** — operator approved rollout 2026-05-25 ~22:00 GMT+8 (Manila).

## Rollout actions executed

1. ✅ Generated patch from worktree: `git -C .scratch/worktrees/sb-autonomous-loop-20260525-2050-4952 diff --cached > /tmp/c5-signal-amendment.patch` (41 lines)
2. ✅ Applied patch to main worktree: `git apply --check` → PASS, then `git apply` → clean. Main worktree shows `M reports/loop-candidates.md`.
3. ✅ Updated C5 `last-run` field in `reports/loop-candidates.md` (main worktree) to: `2026-05-25 run 20260525-2050-4952 — approved; C5-α (audit + register + signal amendment); fixture pre-existed at commit 9000c4b (2026-05-24); only signal text changed this run` per SKILL.md Step 6.
4. ✅ Wrote new Tracker entry #25 `loop-candidate-registry-signal-vs-target-audit-discipline` to `docs/SingleBrain_DecisionActionTracker.md` capturing the meta-pattern surfaced during dry-run (registry author wrote acceptance signal against wrong-shape mental model of an already-committed file). `unblock_trigger=2nd_asker`; 3 candidate disciplines listed for future enforcement; promotion path → ADR-0006 if a 3rd asker surfaces.
5. ✅ Dry-run worktree deletion: `git worktree remove .scratch/worktrees/sb-autonomous-loop-20260525-2050-4952/` (sequenced AFTER patch generation + Tracker write).
6. ⏳ One-file-per-commit sequence: per CLAUDE.md Git Commit Rules, the rollout produces TWO independent commits — `reports/loop-candidates.md` (signal amendment + last-run row) and `docs/SingleBrain_DecisionActionTracker.md` (Tracker entry #25). Also the full run-brief directory `reports/autonomous-loops/20260525-2050-4952/` gets a commit of its own (the same one-file-per-commit rule treats directory-as-unit per prior runs' precedent — see commits `7a69f29`, `15e21be`).

## Carry-forward closing actions (out-of-scope for this run; surface for next operator)

- **Pre-Run Checklist scope-bug** in `reports/loop-candidates.md`: the §"Pre-Run Checklist" step 1 uses `git ls-files reports/*.md`, but C-candidate targets can live outside `reports/` (e.g., C5 lives under `active/`, C10 has files under `.github/workflows/` + `docs/adr/`). A future drive-by Edit to broaden step 1 to `git log --all -- <C-target>` for every C-candidate is recommended. Tracker entry #25 covers the broader discipline; the checklist text fix can land separately when convenient.
- **`active/verification/fixtures/g-b-layer-2-v1-apply-seed.json` + `active/verification/fixtures/krez-phase-1-seed.json`**: while investigating C5, surfaced 2 OTHER fixture files in the same directory whose tracking status is unverified. They appeared as committed (not untracked) when listed via `ls`. They may be drift candidates for a future loop run or `/sb-closeout` orphan-reconciliation pass; surfaced here so they don't get forgotten.

## ADR draft

**Not authored.** As assessed in 05-dryrun.md, the C5 signal correction is mechanically derived from ADR-0002 + U8a schema and is not ADR-worthy as a substrate decision. The META-pattern (registry-author-vs-target drift) is captured as Tracker entry #25 with `unblock_trigger=2nd_asker`; if a 3rd asker emerges in a future loop run, the Tracker row's `adr_promotion_path` field specifies ADR-0006 as the target slot for promotion.

## Status

`approved` — patch applied to main worktree; Tracker entry written; carry-forwards surfaced; commit sequence pending operator-or-next-action execution.
