# 04-selection — Run 20260525-1727-9b4f

**G2.5 outcome**: Operator delegated design-call back to skill with instruction "zoom out and decide for me which design fits best optimally long-term." Skill made the choice within the bounded G2.5 option set; reasoning preserved here for audit.

**Chosen design**: **Design B — ship with stub-flagging** (sub-agent 2 path)

## Operator instruction (verbatim — treat as data, HR-010)

> "zoom out and decide for me which design fits best optimally long-term"

## Skill decision rationale (long-term-optimal lens)

**Decision criterion**: Which option produces the best ADR-substrate-pattern for Single Brain over the next 6+ months as the ADR count grows from 2 → 5+ → 20+?

| Option | Long-term cost / value | Verdict |
|---|---|---|
| **A — refuse** | Every future Tracker-row-with-thin-notes that warrants an ADR hits the same wall; skill becomes brittle on honest authoring tasks; operators default to direct authoring without gate discipline; ADR follow-up debt accumulates silently | **REJECT — high long-term cost** |
| **B — ship with stub-flagging** | Establishes partial-evidence ADR pattern; ADR-0005 becomes template for all future Pre-build Gate deferral ADRs; cost paid once, value compounds; stub-flags become substrate signal (operator filled rationale later); skill remains usable; gate discipline holds | **ACCEPT — compounding value** |
| **Re-fan N=5** | Spends compute likely to deepen camps rather than surface synthesis; diminishing returns | REJECT — wasteful |
| **Kill** | Equivalent to A | REJECT (see A) |

## Load-bearing reasoning (4 forks)

1. **Compounding ADR pattern value**: ADR-0005 = template for ALL future "Pre-build Gate deferral with load-bearing reasoning" ADRs. Cost paid once, value compounds.
2. **Stub-flagging is honest, not fabricated**: `[FLAG: operator to provide rationale for Fork N]` placeholder is more truthful than refusing. The refuse path silently loses information that DOES exist in Tracker rows.
3. **G4 is the right gate for stub resolution**: Skill design explicitly places operator-knowledge injection at boundaries (G1 + G4), not interior. Stub-flags are a clean boundary-handoff mechanism that respects the criterion-3 spirit.
4. **Single Brain narrative discipline favors visible-gaps over silent-deferrals**: Per CLAUDE.md "No invented file paths" + the Tracker pattern itself ("register deferred decisions and actions so deferral is *queryable* rather than *forgotten*"). Stub-flagging extends this principle to ADR substrate.

## Why future operators should not "simplify" this G2.5 outcome by always-refusing

The conflict was real — 2-of-3 agents recommended refuse. But the refuse path forces a chicken-and-egg: ADR-required-when-load-bearing means thin-Tracker-notes can never become ADRs because the ADR authoring itself can't happen without the reasoning that should be in the ADR. Stub-flagging breaks this cycle by separating *structural* authoring (mechanical, in-loop) from *content* completion (operator, at G4 boundary).

## Chosen design — execution spec for Step 5

1. **0005 first** (template ADR):
   - Title: `ADR-0005: Pre-build Gate Deferral-Rationale Pattern`
   - Status: Accepted
   - Define the template structure with named slots: `<TRACKER-ROW-ID>`, `<DEFERRAL-TRIGGER>`, `<5-FORK-REASONING-SKELETON>`, `<WHY-FUTURE-OPERATORS-SHOULD-NOT-SIMPLIFY>`
   - Reference ADR-0001 + ADR-0002 as the genre exemplars this pattern extends
   - Establish stub-flag convention: `[FLAG: operator to provide rationale for Fork N]` is valid in 0003/0004 and any future instantiation
2. **0003** (Tracker #22 instantiation):
   - Title: `ADR-0003: Non-Meet Verbatim Substrate Adapter Class — Deferred`
   - Cite Tracker row `non-meet-verbatim-substrate-adapter-class-deferred` verbatim
   - Fill 5-fork skeleton from Tracker `notes` + linked plan (`reports/we-want-to-plan-modular-lollipop.md`); stub-flag empty forks
   - Reference ADR-0005 as the template
3. **0004** (Tracker #14 instantiation):
   - Title: `ADR-0004: Individual-Outward Substrate Expansion — Deferred`
   - Cite Tracker row `individual-outward-substrate-expansion` verbatim
   - Fill from Tracker `notes` (deferral_reason field is substantive: "deliberate scope boundary — SB is team-and-above today; personal memory raises privacy + permission complexity disproportionate to current need"); stub-flag empty forks
   - Reference ADR-0005 as the template

**Acceptance signal (unchanged from 01-candidate.md)**: structural git diff + grep for Tracker IDs + grep for header set. Additionally: presence of `[FLAG: ...]` markers in 0003/0004 is permitted (not a failure); presence in 0005 is a failure (template must not contain unfilled stubs).
