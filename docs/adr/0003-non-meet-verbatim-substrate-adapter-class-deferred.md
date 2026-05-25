# ADR-0003: Non-Meet Verbatim Substrate Adapter Class — Deferred

**Date:** 2026-05-25
**Status:** Accepted (DEFER decision)
**Triggering decision:** Pre-build Gate Q3 fail on Tracker row `non-meet-verbatim-substrate-adapter-class-deferred` per `reports/we-want-to-plan-modular-lollipop.md` Unit U4 + Unit U8a "Krez Phase 1 disposition" section (Codex `/grill-with-docs` Q9 resolution 2026-05-24)
**Supersedes:** —
**Superseded by:** —

> *Authored per the [ADR-0005](0005-pre-build-gate-deferral-rationale-pattern.md) Pre-build Gate Deferral-Rationale Pattern.*

---

## Context

The verbatim-substrate-pivot plan (`reports/we-want-to-plan-modular-lollipop.md`) considered whether to introduce a **pluggable source-of-text adapter class** for non-Meet verbatim sources (PDFs, Slack threads, email chains, manual call transcripts, non-Meet recordings) as part of Unit U4 / Unit U8a substrate design.

At decision time (2026-05-24), only one concrete adapter caller existed: **Meet via Gemini Doc parser** (WF-11 → BQ → Pinecone pipeline). Krez Phase 1 (2026-05-07 markdown ingest into `caio-engagements` under conf `53dd312108056fb1`) ingested a single one-shot non-Meet content batch via a v5-cloned workflow, but did **not** establish a second source-of-text class with ≥1 future recurring caller of its own.

The Pre-build Gate (CLAUDE.md ## Vocabulary) was applied to the adapter-class abstraction. Q1 + Q2 both passed (as a class abstraction, reuse is structurally yes; business-change drives interface evolution). Q3 failed: ≥1 future caller other than operator-of-the-moment requires a second concrete non-Meet use case with named recurring caller(s), which has not surfaced.

Per the 3-question gate outcome rules (CLAUDE.md): "Any NO → defer. Write a row to docs/SingleBrain_DecisionActionTracker.md with unblock_trigger ∈ {2nd_asker, business_change, manual_revisit_date} and a notes field capturing the NO reason." Tracker row #22 was authored. This ADR preserves the load-bearing reasoning at a discoverability layer above the Tracker row, because the reasoning involves a substrate-architecture principle that future deferral candidates need to consult.

---

## Decision

**Defer authoring a pluggable source-of-text adapter class** until a second concrete non-Meet content class commits to ingesting verbatim on a recurring basis. The Krez Phase 1 summary-only pattern remains available for one-shot non-Meet content via cloned v5 workflows until the unblock condition fires.

---

## Pattern slots (per ADR-0005)

- **`<TRACKER-ROW-ID>`**: `non-meet-verbatim-substrate-adapter-class-deferred` (row #22 in `docs/SingleBrain_DecisionActionTracker.md`)
- **`<GATE-VERDICT>`**: `DEFER on Q3 (insufficient concrete callers for the adapter class to be a justified abstraction now)`
- **`<DEFERRAL-TRIGGER>`**: `second_concrete_non_meet_caller` — a second non-Meet content class commits to ingesting verbatim on a recurring basis (e.g., "PDF contracts ingest for Hermes citation anchoring with ≥1 expected per week" OR "manual call transcripts from non-Meet platform X with ≥1 expected per month"). The trigger requires a *recurring* caller, not a one-shot.
- **`<5-FORK-REASONING-SKELETON>`**: see "Reasoning (load-bearing)" below
- **`<WHY-FUTURE-OPERATORS-SHOULD-NOT-SIMPLIFY>`**: see top-level summary below

---

## Reasoning (load-bearing)

### Fork 1: One-adapter framing — single instance vs class (Chose: defer class, keep instance)

- **Author the class now using Meet as the first member** — Rejected per the principle *"One adapter = hypothetical seam; two adapters = real seam."* (verbatim from Tracker row #22 `deferral_reason`). A single adapter instance does not justify abstracting an adapter class because there is no seam yet — only an interior of one piece of code. The "class" is a hypothetical contract, not an empirically-validated one.
- **Keep Meet as a concrete (un-classed) instance (CHOSEN)** — Defers the abstraction until a second member surfaces. Avoids premature Locality cost: an adapter interface that must evolve as the second member's needs emerge would have to be re-shaped from a one-member precedent, which is exactly the situation where premature abstraction creates more friction than it removes.

**Why future operators should not "simplify by authoring the class now":** Authoring the class now creates a contract surface (`adapter.parse() → verbatim_chunks`) that must be honored by every future caller. Without a second caller's shape to inspect, the contract is shaped by Meet's idiosyncrasies (Gemini Doc parser-specific structure, Meet-specific timing metadata, Drive-backed source pointers). A future PDF or Slack adapter would then either bend to fit the Meet-shaped contract (silently degrading) or force a refactor (paying the cost twice).

### Fork 2: Krez Phase 1 as the second caller — eligible or not (Chose: not eligible)

- **Treat Krez Phase 1 as the second caller** — Rejected. Krez Phase 1 was a **one-shot** ingest (markdown summary content under conf `53dd312108056fb1`, 4 LLM-summarized records, no recurring source). A one-shot does not establish recurrence; "≥1 future caller on a recurring basis" (Pre-build Gate Q3 wording) requires a named caller with expected future invocation cadence.
- **Krez Phase 1 is not the second caller (CHOSEN)** — The Krez ingest validated a v5-cloned-workflow pattern for ad-hoc non-Meet content; it did not validate the adapter-class abstraction. The unblock trigger explicitly requires the second caller to be *recurring* to avoid this exact precedent confusion.

**Why future operators should not "simplify by counting Krez as the second caller":** Counting one-shot ingests as recurring callers re-introduces the chicken-and-egg: every future "we'll need this someday" use case could be cited as evidence, but none of them establish the recurring pattern that justifies the class. The recurring requirement is the architectural test that distinguishes "real seam" from "hypothetical seam."

### Fork 3: Workflow-clone pattern as the safety valve (Chose: keep available)

- **Disallow workflow clones for non-Meet content until adapter class exists** — Rejected because it would block legitimate one-shot ingests (the Krez precedent) that don't need an adapter class. Operators would route around the block with manual BQ inserts that bypass even the v5 workflow's audit logging.
- **Keep v5 workflow-clone pattern available (CHOSEN)** — One-shot non-Meet content gets a cloned workflow that re-uses Meet's SA-JWT auth + BQ insert + Pinecone upsert infrastructure without committing to an adapter-class abstraction. Audit logging continues to fire. The cloned workflow becomes the "second caller signal source" — if 3+ clones accumulate against the same non-Meet content shape, that *is* the recurring caller pattern unblocking this ADR.

**Why future operators should not "simplify by disallowing workflow clones":** Disallowing clones forces operators into ad-hoc manual inserts that lose audit trail. The clone pattern is the canonical safety valve and the empirical signal-source for "is there a real second caller class emerging?"

### Fork 4: Tracker-row escalation rule — auto-alert vs trigger-grep (Chose: trigger-grep only)

- **Auto-alert when next_review_date passes** — Rejected because the next_review_date for this row (2026-08-24) is a *reminder*, not a *forced re-evaluation*. Auto-alerts on adapter-class need are noise: the adapter-class need surfaces operationally (new caller emerges) not on a fixed cadence.
- **Trigger-grep via `/sb-closeout` Phase 3 only (CHOSEN)** — When a new candidate resembles "non-Meet verbatim adapter," `/sb-closeout` Phase 3 grep surfaces this row as a possible 2nd-asker collision per ADR-0001 Fork 3 D2 mechanism. This is the substrate-honest signal: re-evaluation fires when there is actual reason to re-evaluate.

**Why future operators should not "simplify by adding auto-alert":** Auto-alerts on operationally-emerging deferrals create alert fatigue without providing actionable signal. The 2nd-asker grep mechanism is intrinsically tied to whether the deferral matters *right now*; date-based alerts are not.

### Fork 5: Charter §10.2 scope-include rule consequence (Chose: no Charter amendment now)

- **Amend Charter §10.2 to pre-name non-Meet substrate as scope-included** — Rejected because Charter §10.2 already names only `Single Brain — Raw` + `Single Brain — Promoted` as ingestion-scope Drives, and §10.3 explicitly requires Charter amendment (not silent extension) for scope expansion. Pre-emptive amendment without a concrete caller would commit to a substrate scope that may not match the future caller's actual shape.
- **No Charter amendment until 2nd caller surfaces (CHOSEN)** — Aligns with the same recurring-caller test in Fork 2. Charter amendment is gated on the same trigger as the adapter class itself. This keeps the substrate scope and the abstraction scope in lockstep — they unblock together or stay deferred together.

**Why future operators should not "simplify by pre-amending Charter §10.2":** Pre-amendment commits substrate scope before the caller shape is known. If the second caller turns out to be (e.g.) a streamed source not Drive-backed at all, the Charter amendment would be wrong and would have to be reverted, creating a supersession chain for no operational benefit.

---

## Why future operators should not "simplify away" this deferral

A simplification candidate: "we'll need a non-Meet adapter eventually; let's just build the class now to avoid retrofit cost."

This is wrong because:

1. **Retrofit cost is bounded; premature abstraction is unbounded**: A second-caller-driven adapter class is shaped by 2 known callers; a now-built class is shaped by 1 known caller and N hypothetical ones. The known-shape design has bounded contract evolution; the hypothetical-shape design has unbounded re-design risk.
2. **The Krez pattern proves the alternative works**: v5 workflow-clone handles one-shot non-Meet content with full audit logging today. No operational gap exists.
3. **Charter §10.2 supersession risk**: Pre-emptive Charter amendment (Fork 5) becomes a write-then-revert if the second caller's shape doesn't match the assumed scope, creating ADR supersession chains for no operational benefit.

---

## Consequences

- Tracker row #22 remains `status: deferred` until the unblock_trigger fires
- New non-Meet one-shot ingests use the v5 workflow-clone pattern (per Krez precedent)
- `/sb-closeout` Phase 3 will surface this ADR + row when a candidate resembles non-Meet verbatim adapter work
- Charter §10.2 scope stays at `Single Brain — Raw` + `Single Brain — Promoted` until unblock fires (no pre-emptive amendment)

## Related

- [ADR-0002 Substrate Owns Verbatim, Drive Ephemeral](0002-substrate-owns-verbatim-drive-ephemeral.md) — Consequences §8 explicitly defers non-Meet verbatim substrate; this ADR preserves that deferral's reasoning at a re-queryable layer
- [ADR-0005 Pre-build Gate Deferral-Rationale Pattern](0005-pre-build-gate-deferral-rationale-pattern.md) — template this ADR instantiates
- [docs/SingleBrain_DecisionActionTracker.md row #22](../SingleBrain_DecisionActionTracker.md) — source Tracker entry
- [reports/we-want-to-plan-modular-lollipop.md](../../reports/we-want-to-plan-modular-lollipop.md) — Unit U4 + Unit U8a originating plan
