# ADR-0004: Individual-Outward Substrate Expansion — Deferred

**Date:** 2026-05-25
**Status:** Accepted (DEFER decision)
**Triggering decision:** Tracker row `individual-outward-substrate-expansion` deferral per `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 8 §N2 (W4 line 7 anchor)
**Supersedes:** —
**Superseded by:** —

> *Authored per the [ADR-0005](0005-pre-build-gate-deferral-rationale-pattern.md) Pre-build Gate Deferral-Rationale Pattern.*

---

## Context

The Sentra Harmonization framing (W4 line 7) names a substrate-evolution arc — "a personal note may become a team doc may become a roadmap decision" — that implies Single Brain *could* extend to cover individual personal notes, drafts, and private working memory as a deliberate substrate layer below the team-and-above layer SB covers today.

At decision time (Wave 1, 2026-05-12), no concrete operator-validated use case had surfaced where a personal-to-team transition would prevent a known loss of context. The W4 framing is architectural prophecy, not operational demand. The Pre-build Gate (CLAUDE.md ## Vocabulary) was applied implicitly: the deferral_reason field captures the substrate-boundary reasoning ("deliberate scope boundary — SB is team-and-above today; personal memory raises privacy + permission complexity disproportionate to current need").

Tracker row #14 was authored with `unblock_gate: operator-validated demand for personal-note substrate (specific use case where personal → team transition would prevent a known loss of context)`. This ADR preserves the load-bearing reasoning at a discoverability layer above the Tracker row, because the substrate-scope-boundary decision is a recurring architectural reference point likely to be challenged whenever new memory primitives are proposed.

---

## Decision

**Defer extending Single Brain substrate to cover personal notes / drafts / private working memory.** SB stays team-and-above. Personal memory waits for a specific operator-validated use case where the personal → team transition is empirically blocked by the absence of personal-tier substrate.

---

## Pattern slots (per ADR-0005)

- **`<TRACKER-ROW-ID>`**: `individual-outward-substrate-expansion` (row #14 in `docs/SingleBrain_DecisionActionTracker.md`)
- **`<GATE-VERDICT>`**: DEFER on demand-gap (Pre-build Gate Q3 implicit — no concrete future caller for personal-tier substrate has surfaced)
- **`<DEFERRAL-TRIGGER>`**: operator-validated demand for personal-note substrate (specific use case where personal → team transition would prevent a known loss of context)
- **`<5-FORK-REASONING-SKELETON>`**: see "Reasoning (load-bearing)" below
- **`<WHY-FUTURE-OPERATORS-SHOULD-NOT-SIMPLIFY>`**: see top-level summary below

---

## Reasoning (load-bearing)

### Fork 1: Substrate scope — team-and-above vs all-tiers (Chose: team-and-above only)

- **All-tiers (personal + team + roadmap)** — Rejected because personal memory raises privacy + permission complexity disproportionate to current need. Personal notes need per-user access scoping that team substrate does not (a personal draft is owned by one person; a team doc has team-wide visibility by default). The auth substrate today (`hermes_authorization`, `client_scope_assignments`) is built around team-and-engagement scope keys, not per-user owner keys.
- **Team-and-above only (CHOSEN)** — Aligns with the empirically-validated scope SB serves. Personal-tier substrate would require auth-substrate extension (per-user ownership column, per-user retrieval guards, DSAR scoping rules per-user) for a use case nobody has named yet.

**Why future operators should not "simplify by 'just adding a user-id column' to existing tables":** The user-id column is not the hard part. The hard part is the cross-cutting auth-substrate change: every retrieval helper, every K2 client, every DSAR processor would need to learn the per-user scope guard. The team scope key is currently load-bearing across the auth substrate; adding a parallel per-user scope is not a column addition — it's a substrate-axis addition.

### Fork 2: W4 framing interpretation — prophecy vs roadmap (Chose: prophecy)

- **Treat W4 line 7 as a roadmap commitment** — Rejected. W4 framing is architectural insight ("memory emerges through transitions") that may or may not require explicit substrate support. A team-tier substrate that handles team-published artifacts well does not need to also handle the pre-publication personal-tier; users can keep personal drafts in their own surfaces (Apple Notes, Notion personal pages, local files) and publish to team substrate when ready.
- **Treat W4 as architectural prophecy (CHOSEN)** — Aligns with the deferral_reason: SB is intentionally team-and-above NOW; W4's transition arc is not yet operationally blocking anything. If a specific case surfaces where the absence of personal-tier substrate causes a real loss-of-context (e.g., team doc gets published without context that was in a personal draft, and the team can't reconstruct it), THAT is when this defers unblocks.

**Why future operators should not "simplify by treating W4 as a build directive":** Build directives demand engineering capacity now. Architectural prophecy demands re-evaluation when the prophesied state emerges. Confusing the two would commit substrate scope without operational signal — exactly the Pre-build Gate Q3 failure mode.

### Fork 3: Personal-substrate-shape inference (Chose: defer shape design too)

[FLAG: operator to provide rationale for Fork 3 — Tracker row #14's deferral_reason and unblock_gate fields do not address what shape personal-tier substrate would take if/when authored. Future authoring should consider: (a) extend existing tables vs new tables, (b) per-user namespace in Pinecone vs shared namespace with user-filter, (c) DSAR scope: per-user delete vs team-bounded retention. Defer shape design until the unblock condition fires and a real use case constrains the shape.]

**Why future operators should not "simplify by pre-specifying shape now":** Pre-specifying shape locks in a guess about what the use case will demand. Better to keep the shape question open until the specific use case constrains it.

### Fork 4: Privacy + permission complexity bound (Chose: not yet bounded)

[FLAG: operator to provide rationale for Fork 4 — Tracker row #14 names "privacy + permission complexity disproportionate to current need" as the cost, but does not quantify the complexity or name specific compliance surfaces (GDPR Art. 6 lawful basis for personal data, CalECPA for any recorded personal communications, BIPA for biometric data in personal notes). Future authoring should map the specific compliance surfaces and the substrate-changes each would require, OR explicitly defer this mapping to the unblock-time evaluation.]

**Why future operators should not "simplify by assuming personal-tier substrate has no compliance surface":** Personal data is exactly where compliance surfaces live (per CalECPA/BIPA/GDPR experience across WF-11). Assuming away the surface guarantees a regret-trace at unblock-time.

### Fork 5: Sentra W4 cross-reference — does deferral break Sentra contract (Chose: no)

- **W4 line 7 implies a Sentra contract that requires personal-tier coverage** — Rejected. Sentra W4 line 7 is a Sentra wave-4 framing, not a wave-1 deliverable. SB is currently in Wave 2 (per `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 8 §N2 cross-ref). Deferring personal-tier substrate does not break any current-wave Sentra commitment.
- **Deferral does not break Sentra (CHOSEN)** — Aligns with Sentra wave-gating. Personal-tier substrate, if it ever ships, would naturally land in Wave 4 or later, not Wave 2. The deferral preserves Wave 2/3 capacity for the more-pressing substrate work (Charter §10.2 amendments, K2 helper, U16 substrate primitives).

**Why future operators should not "simplify by pulling personal-tier into Wave 2":** Wave 2 has named deliverables under active gating (G-A/G-B/G-C). Pulling W4 work forward would compete with Wave 2 capacity and likely de-scope something operationally load-bearing.

---

## Why future operators should not "simplify away" this deferral

A simplification candidate: "personal-tier substrate is obviously coming; let's just extend the team tables with a per-user column now."

This is wrong because:

1. **Auth-substrate axis-addition cost is hidden in the 'just add a column' framing** (Fork 1). The team-scope-key is currently load-bearing across N retrieval helpers; adding a parallel per-user axis is a substrate-axis addition not a column addition.
2. **Shape is unconstrained without a real use case** (Fork 3). Pre-specifying shape locks in assumptions about per-user-namespace-vs-shared, DSAR scoping, retention boundaries — assumptions that the real first caller may invalidate.
3. **Compliance surface is unmapped** (Fork 4). The first-caller use case will constrain *which* compliance surfaces apply (e.g., personal Slack DMs is different from personal voice memos is different from personal email drafts).
4. **Sentra wave-gating compatibility** (Fork 5). Personal-tier work belongs in Wave 4+; pulling forward competes with Wave 2/3 named deliverables.

---

## Consequences

- Tracker row #14 remains `status: pending` until the unblock_gate fires
- SB substrate stays team-and-above; auth-substrate remains team-scope-key-only
- `/sb-closeout` Phase 3 will surface this ADR + row when a candidate resembles personal-tier substrate work
- Two forks (3 + 4) carry stub-flags for future operator-knowledge injection at unblock-time per ADR-0005 stub-flag convention

## Related

- [ADR-0005 Pre-build Gate Deferral-Rationale Pattern](0005-pre-build-gate-deferral-rationale-pattern.md) — template this ADR instantiates
- [docs/SingleBrain_DecisionActionTracker.md row #14](../SingleBrain_DecisionActionTracker.md) — source Tracker entry
- [reports/i-ll-be-attaching-you-sequential-meerkat.md](../../reports/i-ll-be-attaching-you-sequential-meerkat.md) — Phase 8 §N2 originating plan (Sentra W4 line 7 anchor)
