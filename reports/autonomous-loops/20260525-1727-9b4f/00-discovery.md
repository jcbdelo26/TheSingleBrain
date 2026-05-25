# 00-discovery — Run 20260525-1727-9b4f

**Mode**: operator-supplied candidate via skill arg `candidate=adr-follow-ups-pre-build-substrate`. Discovery (Step 1 scan + registry walk) **short-circuited** — single candidate evaluated against the 4-criterion gate. Per skill spec, G1 still fires as mandatory confirmation gate at the irreversibility frontier even with operator-supplied input.

**Source of candidate**: `reports/sb-parallel-streams-2026-05-25-u14-write-and-commit-queue.md` rank-1 stream (SoT-score 15). Up-chain skill is `/sb-parallel-streams` v1.1 from same operator session.

---

## Candidate 1 — adr-follow-ups-pre-build-substrate

**Target**: Author 3 ADRs documenting load-bearing rejection-and-deferral reasoning for past-due Tracker rows, codifying *why* a Pre-build Gate Q3 fail / past-due review is correct rather than just listing the deferral.

**Files (file-allowlist for criterion 1)**:

| Variant | Allowlist | Notes |
|---|---|---|
| **A — original `/sb-parallel-streams` scope** | `docs/adr/0003-non-meet-verbatim-substrate-adapter.md` (new), `docs/adr/0004-individual-outward-substrate-expansion.md` (new), `docs/adr/0005-pre-build-gate-deferral-rationale.md` (new), **PLUS** Tracker row `unblock_trigger` field edits on rows #22, #14 in `docs/SingleBrain_DecisionActionTracker.md` | **VIOLATES criterion 1** — Tracker file is in the hardcoded denylist (Single Brain spine) |
| **B — narrowed-scope (recommended)** | `docs/adr/0003-non-meet-verbatim-substrate-adapter.md` (new), `docs/adr/0004-individual-outward-substrate-expansion.md` (new), `docs/adr/0005-pre-build-gate-deferral-rationale.md` (new) — **ADRs ONLY**. Tracker `unblock_trigger` updates become a post-rollout operator action surfaced in G4 ADR draft rationale. | PASSES criterion 1 |

**Acceptance signal (for criterion 2)**: 
- Structural: `git diff --stat` shows exactly 3 new files under `docs/adr/`; no other paths modified; each file matches ADR-0001's section structure (`# ADR-NNNN`, `**Date:**`, `**Status:**`, `## Context`, `## Decision`, `## Reasoning (load-bearing)`); each new ADR cites a specific Tracker row by id verbatim.
- Content: `grep -c "^## " docs/adr/0003*.md` ≥ 3 (≥3 top-level sections per ADR-0001 baseline); `grep "non-meet-verbatim-substrate-adapter-class-deferred" docs/adr/0003*.md` ≥ 1; `grep "individual-outward-substrate-expansion" docs/adr/0004*.md` ≥ 1.

**Decision-free interior (for criterion 3)**: The *reasoning content* of each ADR requires operator-knowledge of why each Tracker row deferred (this is the load-bearing reasoning the ADR captures). However, the *format* and *structure* are mechanical given ADR-0001 as template. ⚠ **Borderline criterion 3**: this is more "structured authoring" than "mechanical edit." Pre-fan-out sub-agent prompts will surface this borderline-ness; if any sub-agent flags `refuse-fails-criterion-3`, G2.5 fires for operator decision.

**Operator-gated at boundaries (for criterion 4)**: G1 (pick), G2.5 (conditional on conflict), G4 (rollout). No mid-flight operator calls in scope.

### 4-criterion eval per variant

| Criterion | Variant A (original) | Variant B (narrowed-scope, recommended) |
|---|---|---|
| 1. Bounded blast radius | ❌ Tracker file in denylist | ✅ 3 new ADR files only |
| 2. Acceptance signal | ✅ Structural diff + grep checks | ✅ Same |
| 3. Decision-free interior | ⚠ Borderline (structured authoring) | ⚠ Borderline (same) |
| 4. Operator-gated at boundaries | ✅ Standard | ✅ Standard |

**Recommendation to G1**: surface Variant B as the chooseable option; surface Variant A with `❌` prefix per gate-format.md spec (criterion-1 fail). Also offer "narrow further to 1 ADR" if operator wants to test the loop mechanics with smallest possible scope.

---

## Discovery short-circuit notes

- Bounded scan was NOT run because operator supplied candidate. If operator picks "Re-scan with overrides" at G1, the skill will run Step 1.3 bounded scan walking `reports/INDEX.md` orphan rows, `docs/adr/` cluster-drift, and skill `learnings.md` files >50 lines.
- Registry file `reports/loop-candidates.md` was NOT consulted (does not yet exist per substrate map — lazy-created on first registry use).
- No bounded-scan fallback fired this run.

## Provenance trail

- `/sb-parallel-streams` 2026-05-25 17:11 run id `20260525-1711-7a3c2b` → rank-1 stream
- Operator turn: `/sb-autonomous-loop candidate=adr-follow-ups-pre-build-substrate`
- This skill: `/sb-autonomous-loop` run id `20260525-1727-9b4f`
