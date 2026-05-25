# ADR-0005: Pre-build Gate Deferral-Rationale Pattern

**Date:** 2026-05-25
**Status:** Accepted
**Triggering decision:** `/sb-autonomous-loop` run `20260525-1727-9b4f` Step 5 — authored as the template that ADR-0003 + ADR-0004 instantiate
**Supersedes:** —
**Superseded by:** —

---

## Context

ADR-0001 (Pre-build Gate Design) and ADR-0002 (Substrate-Owns-Verbatim) established that some Pre-build Gate deferrals warrant ADR-level documentation when their rejection reasoning is **load-bearing** — i.e., future explorers need to know *why* the deferral is correct rather than just *that* something was deferred. The Tracker (`docs/SingleBrain_DecisionActionTracker.md`) registers all deferrals; ADRs preserve the reasoning when reasoning preservation is itself load-bearing.

By 2026-05-25, several Tracker rows accumulated past their `next_review_date` with substantive `deferral_reason` content but no ADR. Authoring each from scratch with full original prose risked:

1. **Drift across ADRs** — each author would invent their own structure
2. **Genre confusion** — "load-bearing rejection" ADRs (ADR-0001/0002 shape) becoming indistinguishable from "decision-and-its-consequences" ADRs (more typical)
3. **Stub-handling ambiguity** — when a Tracker row has thin reasoning, what should the ADR do? Refuse-to-author? Fabricate? Some middle path?

The 2026-05-25 `/sb-autonomous-loop` parallel fan-out empirically surfaced (3) as the highest-priority interpretation question. Two of three sub-agents recommended `refuse-fails-criterion-3`; one recommended `ship-with-caveat` conditional on stub-flagging being accepted as decision-free. Operator (via skill G2.5) delegated the design call to skill with instruction "decide what fits best optimally long-term." Skill chose ship-with-stub-flagging on long-term-compounding-value grounds.

This ADR codifies the chosen pattern so future deferral-rationale ADRs (0003, 0004, and any successors) instantiate a single, stable template instead of re-deriving structure per author.

---

## Decision

Adopt a **Pre-build Gate Deferral-Rationale Pattern** for ADRs that document load-bearing Pre-build Gate deferral reasoning. The pattern is a named slot schema; instantiations fill slots from Tracker source data and stub-flag empty slots rather than inventing rationale.

### Slot schema

Each Pre-build Gate Deferral-Rationale ADR contains these slots, in this order:

1. **`<TRACKER-ROW-ID>`** — verbatim citation of the source Tracker row id (used by `/sb-closeout` Phase 3 grep to detect future 2nd-asker collisions per ADR-0001 Fork 3 D2 mechanism)
2. **`<GATE-VERDICT>`** — verbatim citation of the Tracker `gate_verdict` field (e.g., "DEFER on Q3", "PASS", "REFRAME")
3. **`<DEFERRAL-TRIGGER>`** — what state-change unblocks the deferral (verbatim from Tracker `unblock_trigger` or `unblock_gate` field)
4. **`<5-FORK-REASONING-SKELETON>`** — load-bearing reasoning per ADR-0001's "Reasoning (load-bearing)" pattern: enumerate alternatives that were considered, name why each was rejected, preserve the trade-off. Each fork has a `Why future operators should not "simplify" by X` line.
5. **`<WHY-FUTURE-OPERATORS-SHOULD-NOT-SIMPLIFY>`** — a top-level summary clause stating what `simplifying away` this deferral would actually cost. Distinct from per-fork lines because some simplifications cut across forks.

### Stub-flag convention

When a slot has **no source data in the originating Tracker row, plan file, or linked ADR**, the ADR contains a visible stub-flag marker:

```
[FLAG: operator to provide rationale for Fork N — Tracker row's deferral_reason field does not address this fork; consider extending Tracker notes before next 2nd-asker re-evaluation]
```

Stub-flags are **valid** in Pre-build Gate Deferral-Rationale ADRs. They are **invalid** in this template ADR itself (ADR-0005) — the template must not contain unfilled stubs because the slots are pattern-definitional, not content-conditional.

Stub-flags are a substrate signal, not a defect:
- `/sb-closeout` Phase 3 can grep for `[FLAG: ` and surface flagged ADRs alongside the future 2nd-asker re-evaluation
- Future operators reading a stub-flagged ADR see exactly which forks need filling, by which mechanism (Tracker-notes extension), at which point (next 2nd-asker collision)

### Reference-by-id rule

Instantiation ADRs **must** include this reference line near the top:

> *Authored per the [ADR-0005](0005-pre-build-gate-deferral-rationale-pattern.md) Pre-build Gate Deferral-Rationale Pattern.*

This makes the template-instance relationship discoverable for any future ADR-substrate-audit.

---

## Reasoning (load-bearing)

Four forks were walked during the 2026-05-25 `/sb-autonomous-loop` G2.5 design-select operator delegation. Each rejection matters because a future operator considering "why not just refuse stub-flagged ADRs?" or "why not let each ADR author choose their own format?" needs the explicit trade-off.

### Fork 1: Stub-handling policy when source data is thin (Chose: stub-flag-then-ship)

- **Refuse (agents 1 + 3 path)** — Rejected because the refuse path forces a chicken-and-egg: ADR-required-when-load-bearing means thin-Tracker-notes can never become ADRs because the ADR authoring itself can't happen without the reasoning that should be in the ADR. The skill becomes brittle on honest authoring tasks; operators default to direct authoring without gate discipline; ADR follow-up debt accumulates silently.
- **Fabricate (no agent proposed this)** — Rejected because it violates Single Brain narrative discipline. Per CLAUDE.md "No invented file paths" and the Tracker pattern itself ("register deferred decisions and actions so deferral is *queryable* rather than *forgotten*"). Fabricated reasoning is worse than missing reasoning because it's indistinguishable from sourced reasoning at read-time.
- **Stub-flag-then-ship (agent 2 path, CHOSEN)** — `[FLAG: operator to provide rationale for Fork N]` placeholder is more truthful than refusing. The refuse path silently loses information that DOES exist in the Tracker. Stub-flags expose gaps without inventing content. Operator-knowledge gets surfaced AT G4 (boundary) rather than mid-flight (interior), respecting the criterion-3 spirit.

**Why future operators should not "simplify by always-refusing thin-Tracker-row ADRs":** The refuse rule creates a chicken-and-egg deadlock for any Tracker row authored before the ADR-required convention existed. Stub-flagging breaks the cycle by separating *structural* authoring (mechanical, in-loop) from *content* completion (operator, at G4 boundary).

### Fork 2: Template-first vs case-first authoring (Chose: template-first 0005)

- **Case-first (author 0003+0004 first, abstract 0005 if pattern emerges)** — Rejected because the abstraction-on-demand timing matches Pre-build Gate Q3 ("≥1 future caller other than operator-of-the-moment") but the cost is duplicated structural decisions across early instances. Future inconsistency is harder to retroactively fix than to design once.
- **Template-first 0005 (CHOSEN)** — Authoring 0005 first establishes the pattern; 0003/0004 instantiate it; future deferral-rationale ADRs auto-inherit. Pre-build Gate value Q1+Q2+Q3 all YES: worth answering more than once (every future deferral-rationale ADR), business-change-relevant (substrate shape evolves), ≥1 future caller (any operator authoring a Pre-build Gate ADR).

**Why future operators should not "simplify by inlining 0005 into 0003+0004":** Inlining duplicates the template content into N instantiations. When the pattern needs updating (e.g., adding a 6th fork or changing the stub-flag syntax), N files have to change in lockstep. The single-source pattern collapses the drift surface to one place — same architectural reasoning as ADR-0001 Fork 1 Seam C.

### Fork 3: ADR genre — case-specific only vs meta-pattern allowed (Chose: meta-pattern allowed)

- **Case-specific only** (ADR-0001 + ADR-0002 are both case-specific) — Rejected because it blocks template-first authoring. Meta-pattern ADRs are exactly the cross-cutting reasoning preservation that ADR substrate exists to capture; banning them would force pattern documentation into less-discoverable surfaces (e.g., a `docs/adr/CONVENTIONS.md` file that lacks the ADR genre's status-and-supersession lifecycle).
- **Meta-pattern allowed (CHOSEN)** — Pattern ADRs are valid as long as they satisfy the load-bearing reasoning bar. ADR-0005's existence is itself a Pre-build Gate Q1+Q2+Q3 pass (worth re-using, business-change-relevant, ≥1 future caller).

**Why future operators should not "simplify by demoting pattern ADRs to a CONVENTIONS.md file":** ADRs have a status lifecycle (Accepted/Superseded/Deprecated) and supersession chain that prose docs lack. Demoting 0005 would lose the audit trail when a future ADR amends or replaces the pattern.

### Fork 4: Reference-by-id (Chose: explicit reference line)

- **Implicit (instantiations imply pattern membership via shape)** — Rejected because shape alone is gameable: an unrelated ADR might accidentally match the slot order without being a Pre-build Gate deferral-rationale.
- **Explicit reference line (CHOSEN)** — `*Authored per the [ADR-0005] Pre-build Gate Deferral-Rationale Pattern.*` makes template-instance relationship grep-able. Substrate-audit can query `grep -l "Pre-build Gate Deferral-Rationale Pattern" docs/adr/` to enumerate all pattern instances.

**Why future operators should not "simplify by dropping the reference line":** Dropping it removes the substrate-audit query path. The reference line is a 1-line cost paying for an infinite-future query capability — a clear locality-vs-discoverability trade-off in favor of discoverability.

---

## Why future operators should not "simplify away" this ADR

A simplification candidate: "we could just write each deferral-rationale ADR ad-hoc; the structure is simple enough."

This is wrong for three reasons:

1. **Drift compounds**: Each ad-hoc author makes different micro-decisions (section names, slot order, citation depth). After 5–10 ADRs, the genre becomes incoherent. Retrofitting a template across 10 ad-hoc ADRs is harder than authoring 0005 once.
2. **Stub-flag convention disappears**: Without 0005 to point to, each author re-decides whether to refuse, fabricate, or stub-flag. The whole purpose of this ADR — establishing the substrate-honest answer — is lost.
3. **Pre-build Gate self-application**: This ADR's own existence passes Q1+Q2+Q3 explicitly. Removing it implies the Pre-build Gate doesn't apply to ADR-substrate decisions, which contradicts CLAUDE.md ## Vocabulary "Pre-build Gate vs other disciplines" orthogonality rule.

---

## Consequences

- ADR-0003 (Tracker row #22 instantiation) and ADR-0004 (Tracker row #14 instantiation) reference this ADR at the top
- Any future Pre-build Gate deferral-rationale ADR (0006+) instantiates this template
- `/sb-closeout` Phase 3 grep for `[FLAG: ` surfaces ADRs with unfilled slots for next-2nd-asker re-evaluation
- Substrate-audit query: `grep -l "Pre-build Gate Deferral-Rationale Pattern" docs/adr/` enumerates all instances

## Related

- [ADR-0001 Pre-build Gate Design](0001-pre-build-gate-design.md) — defines the Pre-build Gate itself
- [ADR-0002 Substrate Owns Verbatim, Drive Ephemeral](0002-substrate-owns-verbatim-drive-ephemeral.md) — case-specific deferral ADR (Consequences §8 defers non-Meet verbatim substrate, which ADR-0003 documents)
- [docs/SingleBrain_DecisionActionTracker.md](../SingleBrain_DecisionActionTracker.md) — the deferral registry this pattern reads from
- [CLAUDE.md ## Vocabulary "Pre-build Gate"](../../CLAUDE.md) — canonical Pre-build Gate definition
