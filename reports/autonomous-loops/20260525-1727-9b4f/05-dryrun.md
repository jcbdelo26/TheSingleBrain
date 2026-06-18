# 05-dryrun — Run 20260525-1727-9b4f

## Worktree

- **Path**: `e:\The Single Brain\.scratch\worktrees\sb-autonomous-loop-20260525-1727-9b4f`
- **Branch**: `sb-loop/adr-follow-ups-pre-build-substrate-1727`
- **Base**: `feature/wf-11-meet-recording-sync` @ `e1ba1fe` (parent had advanced from `12eb12f` → `e1ba1fe` during this run via the parallel session's commit of the `/sb-parallel-streams` output)
- **Distinct path from parallel session**: `.scratch/worktrees/autonomous-loop-20260525-1728-3168` (other session) vs `.scratch/worktrees/sb-autonomous-loop-20260525-1727-9b4f` (this run) — different prefix prevents collision

## Files written (inside worktree only)

| File | Lines | Stub-flag count | Tracker row cited | ADR-0005 reference |
|---|---|---|---|---|
| `docs/adr/0003-non-meet-verbatim-substrate-adapter-class-deferred.md` | 104 | 0 | `non-meet-verbatim-substrate-adapter-class-deferred` (row #22) | ✅ |
| `docs/adr/0004-individual-outward-substrate-expansion-deferred.md` | 100 | 2 (Forks 3 + 4) | `individual-outward-substrate-expansion` (row #14) | ✅ |
| `docs/adr/0005-pre-build-gate-deferral-rationale-pattern.md` | 124 | 0 (the 2 grep matches are convention references, not unfilled slots) | — (this IS the template) | self-reference |
| **Total** | **328 lines** | | | |

## Acceptance signals

### Generic structural assertions

| Assertion | Result |
|---|---|
| `git diff --stat --cached` shows exactly 3 new files | ✅ PASS (3 files, +328 lines) |
| All 3 files under `docs/adr/` | ✅ PASS |
| No paths modified outside allowlist | ✅ PASS (nothing else touched) |
| No untracked files outside allowlist | ✅ PASS |
| Lint/test scripts | N/A (none in repo for markdown ADRs) |

### Candidate-declared signal (per 01-candidate.md)

| Assertion | Result |
|---|---|
| Each file has `# ADR-NNNN:` header | ✅ PASS |
| Each file has `**Date:**` + `**Status:**` lines | ✅ PASS |
| Each file has `## Context` + `## Decision` + `## Reasoning (load-bearing)` sections | ✅ PASS (0003 has 8 section headers; 0004 has 8; 0005 has 7) |
| 0003 cites `non-meet-verbatim-substrate-adapter-class-deferred` verbatim | ✅ PASS |
| 0004 cites `individual-outward-substrate-expansion` verbatim | ✅ PASS |
| ADR-0005 reference line present in instantiation ADRs | ✅ PASS (both 0003 and 0004 contain `Pre-build Gate Deferral-Rationale Pattern` reference) |

### Design-B-specific signal (per 04-selection.md)

| Assertion | Result |
|---|---|
| Stub-flags `[FLAG: ...]` permitted in 0003/0004 | ✅ 0003 needed 0 (Tracker #22 had substantive content); 0004 used 2 (Forks 3 + 4 lacked source data per design) |
| Stub-flags FORBIDDEN in 0005 (template must not contain unfilled stubs) | ✅ PASS — the 2 grep matches in 0005 are documentation-of-the-convention (line 46 = definition inside code-block-style example; line 73 = quoted placeholder pattern in Fork 1 reasoning). Zero unfilled slots in 0005. |

**Acceptance signal: ALL PASS.**

## git diff --stat (cached)

```
 docs/adr/0003-non-meet-verbatim-substrate-adapter-class-deferred.md | 104 +++++++++++++++++
 docs/adr/0004-individual-outward-substrate-expansion-deferred.md    | 100 +++++++++++++++++
 docs/adr/0005-pre-build-gate-deferral-rationale-pattern.md          | 124 +++++++++++++++++++++
 3 files changed, 328 insertions(+)
```

Minor warning: `LF will be replaced by CRLF the next time Git touches it` — Windows line-ending normalization, expected on Windows repos with `core.autocrlf=true`. Not a defect.

## Notable empirical finding

Sub-agents' top RISK ("Tracker rows #22 / #14 may have thin `notes` fields") was **empirically falsified**:

- Tracker #22 had ~180 words of substantive `deferral_reason` content + a fully-articulated `unblock_trigger` field with concrete second-caller examples + Q1/Q2/Q3 reasoning. ADR-0003 needed zero stub-flags.
- Tracker #14 had ~30 words of `deferral_reason` (more concise but substantive) + a named `unblock_gate`. ADR-0004 needed 2 stub-flags (Forks 3 + 4 explore territory the Tracker row did not address).

The refuse path (agents 1+3 recommendation) would have lost the honest-authoring opportunity. Design B was the right call. **Learnings entry candidate**: pre-fan-out probe of Tracker source data should be added to skill First-actions so sub-agents reason from evidence rather than worst-case priors.

## Worktree disposition

- **If G4 approve**: merge 3 files into main worktree; remove `.scratch/worktrees/sb-autonomous-loop-20260525-1727-9b4f/`; delete branch `sb-loop/adr-follow-ups-pre-build-substrate-1727`
- **If G4 reject**: preserve worktree + branch; write `REJECTED.md` into worktree with reject reason
- **If G4 inspect-worktree**: preserve worktree + branch; stop skill

## ADR-worthy assessment (for G4 surface)

**Two ADR-worthy artifacts surfaced during this run** (beyond the 3 ADRs that are themselves the deliverable):

1. **`ADR-NNNN: Pre-flight Tracker Probe for Pre-build Gate Deferral-Rationale ADRs`** — Document the empirical finding that fan-out sub-agents reasoned from worst-case priors (thin Tracker notes); recommend adding a Tracker-probe step to skill First-actions so sub-agents see actual source-data depth before recommending refuse-vs-ship. Title + 2-sentence rationale ready for G4 paste.
2. **(Optional) `ADR-NNNN: sb-autonomous-loop Worktree Path Convention`** — Document that parallel `/autonomous-loop` and `/sb-autonomous-loop` sessions must use distinct path prefixes to avoid `.scratch/worktrees/` collision. The two prefixes (`autonomous-loop-` vs `sb-autonomous-loop-`) were arrived at ad-hoc this run; codifying prevents future collision when both skills fire in parallel.

Operator decides at G4 whether either is worth promoting.
