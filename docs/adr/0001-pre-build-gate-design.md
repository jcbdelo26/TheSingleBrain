# ADR-0001: Pre-build Gate — Design Decisions

**Date:** 2026-05-19
**Status:** Accepted
**Triggering decision:** Candidate 4 of `reports/concept-map-dataeng-silver-platter.md` (hypotheses H10 + H11, verified by `/improve-codebase-architecture` Stage 5 Step 1)
**Supersedes:** —
**Superseded by:** —

---

## Context

The codebase had no explicit "should this artifact be built at all?" gate. Three adjacent disciplines existed but covered different concerns:

- **Karpathy principles** (CLAUDE.md "Coding Behavior" section) — gates code-implementation level: *"Do I write this function?"*
- **Substrate-vs-Lens** (Charter §1) — gates placement: *"Where does this primitive live, substrate or lens?"*
- **`/sb-closeout` Phase 3 Priorities 1–6** — surfaces next-best-action from existing state; does NOT validate whether recommended new artifacts should exist.

Empirical evidence the gap was real: the workspace had accumulated 30+ user-scope skills (per the `concept-map` Lens 1 inventory), plus 11 chain-internal artifacts created during this very session. Some came from real demand; some were speculative additions never re-invoked.

Source of the gate's content: `reports/concept-pack-dataeng-silver-platter.md` concept #3, citing `[00:38:46]-[00:39:52]` from `dataeng.txt` (a 43-minute talk on data engineering for agentic systems). The 3 questions are verbatim from the speaker; the integration into Single Brain's substrate is original.

---

## Decision

Implement the Pre-build Gate as a runtime-active discipline at two surfaces — CLAUDE.md as canonical definition + `/sb-closeout` Phase 3 Priority-0 as enforcement — with deferrals routing to the Decision-Action Tracker and load-bearing rejections promoting to ADRs in this directory.

---

## Reasoning (load-bearing)

Five forks were walked during the `/improve-codebase-architecture` grilling loop. Each fork rejected alternatives; the rejection reasoning matters because a future operator considering "why not simplify this?" needs to know the explicit trade-offs that were considered.

### Fork 1: Where does the gate's Interface live? (Chose: Seam C + drift-mitigation)

Three Seams considered:

- **Seam A — CLAUDE.md prose only, manual operator discipline.** Rejected because the deletion test fails immediately: deleting the CLAUDE.md block leaves no enforcement Module. Easy to forget; no Tracker integration; no audit trail.
- **Seam B — `/sb-closeout` Priority-0 only, hardcoded questions.** Rejected because it only catches decisions routed through `/sb-closeout`. A skill or workflow created outside `sb-closeout` evades the gate entirely. Also: hardcoded questions in SKILL.md create a drift surface against any future rewording.
- **Seam C — Both, with drift-mitigation (CHOSEN).** CLAUDE.md carries the canonical 3 questions; `sb-closeout` Priority-0 reads them at runtime. Three distinct Modules at three Seams: definition (CLAUDE.md), enforcement (sb-closeout), audit-trail (Tracker + ADR). The drift surface collapses to one place.

**Why future operators should not "simplify by hardcoding the questions in sb-closeout":** Hardcoding re-introduces the drift surface that Seam C explicitly mitigates. The single-source pattern echoes how `/improve-codebase-architecture`'s LANGUAGE.md works — one canonical source, many readers. Breaking this pattern would not be a simplification; it would be a regression.

### Fork 2: What exactly triggers Priority-0? (Chose: T4 verb-list + T2 named-primitive fallback)

Four triggers considered:

- **T1 — Strict file-creation paths.** Rejected: misses mode-additions to existing skills that materially change the Interface; misses workflow proposals that don't yet have files.
- **T2 — "New named primitive" alone.** Rejected as sole signal: "materially changes its Interface" is gameable by framing the change as small.
- **T3 — Effort-threshold heuristic.** Rejected: effort estimates are unreliable; some 5-minute additions (a SKILL.md description rewrite that changes auto-surfacing) are exactly what should be gated.
- **T4 verb-list paired with T2 fallback (CHOSEN).** Verbs {`create`, `add new`, `build`, `implement`, `introduce`, `scaffold`, `ship`, `register`} fire Priority-0; named-primitive introduction also fires regardless of verb. Verbs {`fix`, `patch`, `update`, `rename`, `extend without new Interface`, `promote`, `verify`} pass through.

**Why future operators should not "simplify by dropping T2 fallback":** T4 alone is gameable — an operator framing "Extend `/foo` with mode `--bar`" evades the verb-list. T2 catches the *result* (new named Interface) regardless of how the action is described. The pair creates a tight detection contract: ONE step, TWO complementary signals.

### Fork 3: What happens to gate-failure decisions? (Chose: D2 with slug-based grep re-evaluation)

Three deferral shapes considered:

- **D1 — Flat Tracker log, manual re-evaluation only.** Rejected: deferred items rot. No detection of the "2nd asker." Defeats the source's framing ("revisit when 2nd asker appears").
- **D2 — Tracker entry with `unblock_trigger` + slug-based grep on every Phase 3 run (CHOSEN).** Active re-evaluation Seam. Detection uses slug/conceptual-cluster grep, not semantic equivalence — one Bash call, no inference needed.
- **D3 — Soft/hard deferral split with upfront classification.** Rejected as premature: "One adapter = hypothetical seam; two adapters = real seam." Only one deferral category exists at gate-failure time; the soft/hard split was unjustified upfront. Evolved into A2 (load-bearing-reason ADR promotion) which gets to D3's value via *evolution* rather than upfront branching.

**Why future operators should not "drop the slug-grep step":** Without slug-grep, the Tracker becomes write-only. The re-evaluation loop ("is this the 2nd asker?") is the gate's whole forward-evolution mechanism. Removing it returns to D1's failure mode.

### Fork 4: Where does the term "Pre-build Gate" live? (Chose: C3 — CLAUDE.md `## Vocabulary` subsection)

Three homes considered:

- **C1 — Lazy-create `CONTEXT.md` with seed vocabulary.** Rejected: identical drift critique to H9 (rejected hypothesis). The codebase already has CLAUDE.md + Charter + Handoffs + Tracker as authority sources; a new mutable Markdown file is itself a Locality cost.
- **C2 — Charter §1 addition.** Rejected: Charter editing is heavy for single-term-adds; future term-adds compound the friction.
- **C3 — CLAUDE.md `## Vocabulary` subsection (CHOSEN).** Matches the existing inline-vocabulary pattern (n8n MCP gotchas, BQ schema notes, etc., all inline in CLAUDE.md). One new heading creates a destination for future term-adds.

**Why future operators should not "extract a separate `CONTEXT.md`":** H9 verdict applies — *"Single Brain's authoritative-source pattern is to keep mutable content in existing canonical files; a second mutable file risks drift."* Extract only when CLAUDE.md grows to a real problem (genuinely unreadable), and only then. As of 2026-05-19, CLAUDE.md is 165 lines — within manageable range.

### Fork 5: Tracker vs ADR for gate failures with load-bearing reasoning? (Chose: A2 — Tracker default + ADR promotion for load-bearing reasons)

Three paths considered:

- **A1 — Tracker only.** Rejected: conflates "considered + rejected forever" with "considered + revisit later." Loses signal; future operator reading the Tracker can't tell which rows are stale.
- **A2 — Tracker + ADR promotion for hard-no decisions (CHOSEN).** Two distinct Modules: Tracker (write-many, read-by-current-operator) + ADRs (write-once, read-by-future-architects). The "is this load-bearing?" judgment is operationalized via the operator's own language at deferral time — "future operators should know X" framing triggers ADR promotion; otherwise Tracker-only.
- **A3 — Tracker only now; introduce ADRs lazily when needed.** Rejected: empirical evidence shows "decide later" decisions don't actually fire (Decision-Action Tracker has 16 entries; no audit has triggered structural changes in months).

**Why future operators should not "drop ADRs and use Tracker only":** A3's failure mode is documented in the project itself. The 16-entry Tracker without audit-triggered changes is direct evidence that lazy-introduction of ADRs would never happen. The cost of introducing `docs/adr/` upfront is one mkdir + one README + occasional ADR-write per load-bearing rejection — much lower than the cost of running without the discipline.

---

## Consequences

What follows from this decision:

1. **Every new artifact proposed via `/sb-closeout` Phase 3 must pass the 3 questions.** Artifacts created outside `/sb-closeout` (direct skill creation, manual workflow additions, etc.) bypass the gate; the discipline is enforced only at the orchestrated-closeout Seam.
2. **The Tracker grows.** Expected accumulation: 1–5 deferred rows per month in normal operation. If far more, the gate is firing on cases it shouldn't (over-trigger) or the codebase has a real artifact-proposal-rate problem.
3. **`docs/adr/` will accumulate ADRs slowly.** Expected: 1–3 per quarter from gate failures + occasional ADR from `/improve-codebase-architecture` candidate rejections. If `docs/adr/` stays empty for 6+ months, either the gate isn't firing or all rejections are ephemeral — investigate.
4. **CLAUDE.md `## Vocabulary` subsection becomes the destination for future project terms.** Charter §1 still owns substrate-vs-lens definitions; Tracker owns deferral states; ADRs own load-bearing rejections. CLAUDE.md Vocabulary owns short-form term-adds that need a canonical home but don't warrant a full Charter amendment.

### What re-triggers this decision

This ADR should be revisited if any of the following occur:

- **CLAUDE.md grows past ~250 lines** AND becomes empirically unreadable. Trigger extracting `CONTEXT.md` from the Vocabulary subsection.
- **The Tracker accumulates 20+ deferred rows** without ADR promotions or unblocks. Trigger evaluating whether the gate is over-triggering OR whether the Tracker re-evaluation loop is failing in practice.
- **More than 2 ADRs are written per month for 3+ consecutive months.** Trigger reviewing whether the gate's question-set needs refinement; possibly 3 questions aren't catching the actual rejection-classes.
- **An artifact is created outside `/sb-closeout`** and would have failed the gate. Trigger evaluating whether enforcement needs additional Seams (e.g., pre-commit hook on `.claude/skills/*/SKILL.md` creation).

---

## Tracker linkage

This ADR did not originate from a Pre-build Gate failure; it originated from `/improve-codebase-architecture` Step 3 grilling on Candidate 4 (an accepted candidate with load-bearing design reasoning). No Tracker row applies. Future Pre-build Gate failures with load-bearing rejection reasoning will follow the canonical Tracker-linkage pattern documented in `docs/adr/README.md`.
