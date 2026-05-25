# ADR-0006: Loop-Candidate Registry Signal-vs-Target Audit Discipline

**Date:** 2026-05-25
**Status:** Accepted (ADOPT-discipline; promoted from Tracker row #25)
**Triggering decision:** 4th in-session observation of the registry-vs-target drift class (Tracker #25's `unblock_trigger=2nd_asker` over-satisfied during the same session that authored it) — surfaced via `/sb-assess` on 2026-05-25 night
**Supersedes:** —
**Superseded by:** —

---

## Context

`sb-autonomous-loop` runs read from `reports/loop-candidates.md` — a hand-curated registry where each candidate row encodes:

1. A **target path** (the file/agent/spec the loop will modify or audit).
2. An **acceptance signal** (a verifiable `grep` or shape assertion the run must produce against the target).

Tracker row #25 (`loop-candidate-registry-signal-vs-target-audit-discipline`) was authored on 2026-05-25 after `sb-autonomous-loop` run `20260525-2050-4952` G1 surfaced a mismatch: C5's acceptance signal asserted `records[]` with `metadata.text`, but the actual target fixture (committed 2026-05-24 at `9000c4b`) had `conference_transcripts_chunks[]` with `text` inline per ADR-0002 Path α. The signal would have FAILED against the real file. The loop's worktree dry-run caught the drift; the pre-run checklist did NOT (its glob was too narrow — `git ls-files reports/*.md` only, missing non-`reports/` targets like `active/verification/fixtures/`).

The Tracker row classified this as a deferred-with-trigger pattern, naming three candidate disciplines and an `unblock_trigger=2nd_asker` requirement before any discipline becomes substrate. The promotion path was documented as: "If a 3rd asker emerges, escalate to an ADR."

Within the same session that authored Tracker #25, **three additional askers** materialised at different layers:

| # | Layer | Concrete instance |
|---|---|---|
| 1 (originating) | Loop-candidate registry | C5 acceptance signal shape mismatch vs fixture `9000c4b` — corrected via commit `a7eaf51` |
| 2 | Handoff text | Predecessor Night 2 handoff (`5e58b64`) directed "registry C5 row will need its signal text rewritten" — a write instruction authored against a mental model that did not check whether the writes had already landed (they had: at `a7eaf51` + `5065de8`, before `5e58b64` itself committed) |
| 3 | Closeout-artifact prediction | Night 3 handoff Phase 4 enumerated 5 working-tree files; only 3 existed (MEMORY-directory paths under `C:\Users\ADMIN\.claude\projects\…\memory\` were conflated with project-tree paths under `e:\The Single Brain\`) |
| 4 | INDEX schema | Night 3 Phase 4 proposed `reports/INDEX.md` rows for paths outside the INDEX's documented contract (`reports/*.md` slugs only): a fixture at `active/verification/fixtures/verbatim-pivot-seed.json` and a multi-file directory `reports/autonomous-loops/20260525-2050-4952/` |

All four are the same shape: **a write or assertion instruction was authored against a mental model that did not audit the target's actual contract** (file existence, schema, or prior write state). The pattern recurses across substrate layers (registry signal → handoff prose → closeout proposal → INDEX schema), which is what makes it load-bearing.

Per Tracker #25's own promotion criterion, the threshold is met. This ADR codifies the discipline so future loop-candidate authors, handoff authors, closeout sequencers, and INDEX maintainers all read from one source.

---

## Decision

**Adopt a `signal-vs-target audit step` as substrate convention** at every layer where a write or assertion instruction is authored against a named target. The convention has three components that compose:

1. **Target-existence probe** (pre-write): every instruction referencing a target path MUST be preceded by a `git ls-files <path>` (or equivalent) check that returns the actual file state. Absent: state explicitly "target does not exist yet" so the future reader can see the assertion-vs-reality status at write time. Present: read the target's *current* contract (schema, last-write commit, content shape) before authoring the assertion.
2. **Schema-vs-instruction reconciliation** (write-time): when authoring an assertion against a target with a documented contract (e.g., `reports/INDEX.md` has "Drift detection" + "Maintenance" sections naming `reports/*.md` slugs only), the author MUST cite the contract reference in the same authoring step. If the proposed instruction violates the contract, escalate before writing — do not write the violating row hoping the contract is wrong.
3. **Recursion guard at handoff layer**: handoff authors writing "Next Wake-Up Action" or "Phase 4 Report" prose MUST treat their own predictions about future-session working-tree state as themselves subject to (1) and (2). The handoff that authored Tracker #25 demonstrated this need by exhibiting the very drift class it was authoring against.

The convention is enforced at three substrate surfaces:

- `reports/loop-candidates.md` §Pre-Run Checklist (extend step 1 from `git ls-files reports/*.md` to `git ls-files <C-target>` for non-`reports/` targets)
- `.claude/skills/sb-autonomous-loop/SKILL.md` Step 1 (self-test the acceptance signal against the target file at registry-load time, before G1)
- `.claude/skills/sb-closeout/SKILL.md` Phase 4 (Report) — each proposed working-tree mutation MUST cite the file's current existence/contract status before the operator-confirmation block

---

## Reasoning (load-bearing)

Four forks were walked during the 2026-05-25 night `/sb-assess` → commit-sequence execution. Each rejection matters because a future operator considering "why not just refuse-to-write on any signal-vs-target mismatch?" or "why not handle this at one layer only?" needs the explicit trade-off.

### Fork 1: One discipline or per-layer disciplines (Chose: one composable convention across layers)

- **Per-layer disciplines (Tracker #25 named three candidates: pre-run checklist amendment / registry-author audit step / loop self-test)** — Rejected because the 4 observed askers prove the drift class spans *more than three* layers (registry + handoff prose + closeout-artifact prediction + INDEX schema). Authoring three layer-specific patches would close the three originally-named layers but leave the handoff-prose and INDEX-schema instances open. Substrate disciplines should match the actual drift surface, not the initial-asker's enumeration.
- **One composable convention across layers (CHOSEN)** — A single three-component convention (existence-probe + schema-reconciliation + recursion-guard) applies wherever a write or assertion references a target. Loop-candidate registry, handoff prose, closeout Phase 4, INDEX maintenance all inherit from one rule. Future drift surfaces (e.g., ADR cross-references, Charter amendments referencing other files) auto-inherit without an additional ADR.

**Why future operators should not "simplify by patching only the loop pre-run checklist":** Patching only the originally-named layer leaves three other instances of the same drift class open. The 4-asker evidence inside this very session is the empirical case against single-layer patches.

### Fork 2: Refuse-to-write vs flag-and-proceed (Chose: flag-and-proceed at boundary, refuse only on schema violation)

- **Refuse-to-write on any signal-vs-target mismatch** — Rejected because the refuse path is too brittle. A target that doesn't exist *yet* (legitimate forward-references during multi-stage authoring) would be blocked. The loop's G1 + dry-run already enforce refuse-on-violation at the right gate; the discipline's job is to make the violation visible *before* G1 so the violation surface is smaller.
- **Flag-and-proceed at boundary, refuse only on schema violation (CHOSEN)** — Existence-probe absent → flag explicitly ("target does not exist yet"), do not refuse. Schema-vs-instruction conflict → refuse (do not write a row that violates a documented contract). This mirrors ADR-0005's stub-flag-then-ship convention: substrate-honest answer beats refuse-or-fabricate dichotomy.

**Why future operators should not "simplify by always-refusing on any mismatch":** The refuse rule blocks forward-references (legitimate during multi-stage authoring) and forces awkward workarounds (drafting in scratch files). Flagging existence-absent while refusing schema-violation captures both intents.

### Fork 3: Tracker-row evolution vs ADR promotion (Chose: ADR promotion)

- **Widen Tracker #25's `observable_2nd_asker_signals` field to list the 4 layers, keep deferred status** — Rejected because the Tracker row's `unblock_trigger=2nd_asker` is already over-satisfied (4 askers). Keeping it deferred contradicts the row's own promotion path ("If a 3rd asker emerges, escalate to an ADR"). Honesty to the substrate's own rules is itself a substrate discipline.
- **ADR promotion (CHOSEN)** — Author ADR-0006, set Tracker #25's `status` to `unblock-triggered → completed` with `unblock_trigger="see ADR-0006"` in the row's footer, preserve the row for audit-trail discoverability (per ADR-substrate convention: never delete, supersede).

**Why future operators should not "simplify by keeping it Tracker-only":** Keeping a 4-asker-satisfied row in `deferred` status corrupts the Tracker's signal-to-noise. Future `/sb-closeout` Phase 3 grep would surface it as a deferred row needing 2nd-asker tracking, when in fact the question is decided. The Tracker is for live deferrals; the ADR is for adopted disciplines.

### Fork 4: ADR-0005 template instantiation vs case-specific shape (Chose: case-specific shape)

- **Instantiate ADR-0005's Pre-build Gate Deferral-Rationale Pattern** — Rejected because ADR-0005's slot schema (Tracker-row-id / gate-verdict / deferral-trigger / 5-fork-skeleton / why-not-simplify) is designed for *defer* decisions. ADR-0006 is an *adopt* decision; forcing it into the deferral schema would require empty slots (no `gate_verdict`, no `unblock_trigger`) that the schema explicitly forbids ("stub-flags are invalid in the template ADR itself").
- **Case-specific shape (CHOSEN)** — Use ADR-0001's adopt-the-discipline shape (Context → Decision → Reasoning → Consequences). This parallels how ADR-0001 (Pre-build Gate Design) and ADR-0002 (Substrate Owns Verbatim) are case-specific, not template-bound. ADR-0005 governs DEFER ADRs only.

**Why future operators should not "simplify by always-using ADR-0005's template":** Forcing adopt-decisions into the deferral template loses the distinction between the two genres. A future architect investigating "what disciplines has the project adopted?" needs to grep for case-specific shapes, not deferral-template instances.

---

## Consequences

### Substrate mutations required by this ADR (not executed inside this ADR's commit)

1. **`reports/loop-candidates.md` §Pre-Run Checklist amendment** — extend step 1's glob from `git ls-files reports/*.md` to `git ls-files <C-target>` for every candidate's target field. Land in a separate commit (CLAUDE.md per-file rule).
2. **`.claude/skills/sb-autonomous-loop/SKILL.md` Step 1 amendment** — add self-test that runs each candidate's acceptance-signal grep against its target file at registry-load time. Land in a separate commit.
3. **`.claude/skills/sb-closeout/SKILL.md` Phase 4 amendment** — each proposed working-tree mutation cites file's current existence/contract status before operator-confirmation block. Land in a separate commit.
4. **`docs/SingleBrain_DecisionActionTracker.md` row #25 mutation** — set `status: completed`, append `last_review_at: 2026-05-25` + `unblock_trigger: "see ADR-0006"`. Land in a separate commit.

### What is now out-of-bounds

- Authoring a `reports/loop-candidates.md` candidate row without target-existence probe.
- Authoring handoff "Next Wake-Up Action" or "Phase 4 Report" instructions without auditing whether the referenced writes have already landed.
- Proposing `reports/INDEX.md` rows for paths outside the INDEX's `reports/*.md` contract (separate decision required: extend INDEX schema OR find another home for non-`reports/*.md` artifacts).

### What re-triggers this decision

- **Cross-layer drift surface beyond the 4 documented in Context** — a 5th distinct substrate layer exhibiting the same drift class warrants ADR-0006 amendment (not supersession; the discipline still holds, just the layer enumeration extends).
- **INDEX schema extension to non-`reports/*.md` paths** — if the operator decides to widen `reports/INDEX.md` to cover fixtures, run-brief directories, or other non-`.md` artifacts, the discipline's enforcement-at-INDEX-maintenance clause amends accordingly.

---

## Tracker linkage

- **Source row**: `docs/SingleBrain_DecisionActionTracker.md` row #25 (`loop-candidate-registry-signal-vs-target-audit-discipline`). Row remains in place per ADR-substrate convention (never delete); its `status` becomes `completed`, its `unblock_trigger` updates to `"see ADR-0006"`, and its `last_review_at` records the promotion timestamp.

---

## Related

- [ADR-0001 Pre-build Gate Design](0001-pre-build-gate-design.md) — case-specific adopt-the-discipline shape this ADR parallels
- [ADR-0002 Substrate Owns Verbatim, Drive Ephemeral](0002-substrate-owns-verbatim-drive-ephemeral.md) — the C5 acceptance signal's substrate-truth source whose mismatch originated Tracker #25
- [ADR-0005 Pre-build Gate Deferral-Rationale Pattern](0005-pre-build-gate-deferral-rationale-pattern.md) — template ADR explicitly NOT used here (Fork 4 rejection reasoning)
- [docs/SingleBrain_DecisionActionTracker.md](../SingleBrain_DecisionActionTracker.md) — row #25 (source) and row mutations enumerated under Consequences
- [reports/autonomous-loops/20260525-2050-4952/05-dryrun.md](../../reports/autonomous-loops/20260525-2050-4952/05-dryrun.md) — load-bearing anchor for the originating drift observation
- [docs/SingleBrain_Handoff_2026_05_25_Night3_closeout_C5_complete.md](../SingleBrain_Handoff_2026_05_25_Night3_closeout_C5_complete.md) — handoff that itself exhibited the drift class (recursion meta-pattern documented in its own §Session Work)
