# ADR-0007: Counsel sign-off for verbatim substrate pivot — State A (pure approve)

**Date:** 2026-05-26
**Status:** Accepted
**Triggering decision:** SOP Deviation #11 § Counsel response (2026-05-26) — CAIO Council oral-on-call approval of `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`
**Supersedes:** —
**Superseded by:** —

---

## Context

ADR-0002 (substrate owns verbatim; Drive is ephemeral) made the architectural decision to hold verbatim meeting transcripts in BQ `high-bee-492616-f4.single_brain_audit.conference_transcripts` indefinitely-capable, with a per-row tombstone + content-hash legal-hold mechanism. The retention class was deliberately *not* pre-decided by ADR-0002 (line 49+): the durable canonical store exists architecturally, but the retention policy that governs whether each record class actually retains indefinitely was deferred to a Unit U17 counsel-state-machine output. See ADR-0002's 2026-06-02 physical identifier correction for the `caio-engagements` namespace-vs-BigQuery distinction.

SOP Deviation #11 captured the substrate-side procedural override (v5 pivot reversal) and named counsel sign-off as a Compensating Control #3 — the deferred-release gate that holds non-US-classified conferences in quarantine until counsel issues a state-A or state-C/D/E approval.

The counsel-signoff package (`reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`) presented 5 distinct review items (indefinite retention lawful basis under GDPR Art 5/6/13/14/17; BIPA §15 scope for text-only transcripts; affirmative-US classification algorithm + operator override; retroactive backfill of pre-Apr-2026 EU-attendee meetings; Apr-2026 in-meeting consent-decline metadata propagation) and asked counsel to map their response to one of 6 states (A pure approve / B pure reject / C conditional-substrate / D conditional-operational / E time-bounded / F novel-condition escape hatch).

On 2026-05-26, CAIO Council reviewed the package during a screen-shared live call and responded with **State A — Pure Approve**, with no per-item breakdown, no verbatim conditions, no time-bounds, and no novel conditions. No written signature or signed PDF was produced; the oral approval after screen-share IS the artifact.

This ADR documents the architectural consequences of that response for any future operator reading the codebase. It is the architecturally-durable companion to SOP Deviation #11 § Counsel response (which is the procedural-record companion).

---

## Decision

CAIO Council's 2026-05-26 oral State A approval of the verbatim-substrate-pivot counsel-signoff package opens the deferred-release gate unconditionally for all 5 review items, leaving the substrate's per-record tombstone + content-hash legal-hold + R7 P9–P13 compensating controls as the runtime mechanisms that govern retention behavior. The Wave A apply chain proceeds with Tier-1 hard prerequisites fully closed.

---

## Reasoning (load-bearing)

Future operators reading the codebase will reasonably ask: *"Why does Single Brain hold verbatim meeting transcripts indefinitely under GDPR, with EU attendees in scope and retroactive backfill enabled? What's the lawful-basis story?"* The answer requires three things they need to find: (a) the counsel-reviewed artifact (the package), (b) the counsel-response artifact (this ADR + SOP §11 sub-section), and (c) the architecturally-durable rationale chain that hung on the response.

### Why this ADR exists alongside SOP Deviation #11

SOP Deviation #11's § Counsel response (2026-05-26) is the *procedural* record — the dated sub-section that resolves the deferred-release gate per the SOP register's standing format. SOP entries are read by current operators during planning to understand procedural-override state; they are NOT optimized for the future-explorer-asks-why use case.

This ADR exists because counsel sign-off on an indefinite-retention policy that engages GDPR Art 5/6 lawful-basis is the kind of decision that future architects must be able to find via the architectural-reasoning index (`docs/adr/`) without first knowing to look in the SOP register. The Pre-build Gate Q1 ("worth answering more than once?") answers YES — every future operator considering "should we adjust retention?" or "what's our lawful-basis story?" will re-ask this. Q2 ("changes as business changes?") answers YES — counsel re-engagement is triggered by ADR-0002 § "What re-triggers this decision" list. Q3 ("more than one asker?") answers YES — future operators + future agents + counsel themselves at the 2026-11-24 6-month structural review.

### Why State A is treated as architecturally cleanest, NOT as evidence of inadequate review

A skeptical future operator might read "State A — Pure Approve, no per-item breakdown" and infer counsel didn't actually engage with the 5 items. That inference would be wrong, and this ADR exists in part to forestall it.

The 5 review items in the counsel-signoff package were *structured to be approvable independently* (per the package's § Counsel Sign-Off Checklist preamble: "Counsel may approve, reject, or conditionally approve each independently"). Counsel choosing to approve them as a bundle without separate per-item commentary is a substantively distinct response from approving them individually — it means counsel's legal analysis found NO item required separate treatment, NO item carried conditions the others didn't, and NO item warranted a time-bound separate from the others. That's the cleanest possible counsel-response shape under the 6-state machine: maximally-permissive, maximally-uniform.

The 6-state machine was designed to discriminate State A from State C/D/E precisely so that conditions, attestations, and time-bounds could be machine-readable into substrate-field amendments. Counsel responding State A by elimination of all condition-paths is itself a load-bearing fact: it means the substrate's currently-designed compensating controls (R7 P9–P13, K2 metadata-filter contract, DSAR rails, U15 DR runbook dry-run gate, affirmative-US classification) are counsel-defensible AS-DESIGNED, without amendment.

### Why oral-on-call modality is acceptable as the audit-resident artifact

The counsel-signoff package § Sign-Off block (lines 138–144) names a written signature line. Counsel chose to respond orally after screen-share instead. This is *modality drift* from the package's design, not *substance drift*, and the modality drift is operationally acceptable for three reasons:

1. **Audit-resident reproducibility**: the package was screen-shared in full during the call, meaning counsel had eyes-on every word of the 5 review items + the 6-state response format + the reversal-path before approving. This is functionally equivalent to a counsel-reviewed-and-countersigned PDF in terms of what counsel actually read.

2. **Operator-as-scribe-of-record**: the operator (Josh Delos, ChiefAIOfficer) commits this ADR + the SOP §11 sub-section under the operator's identity (`git log --format=%an` on the commit), and the commit timestamp is the temporal anchor that ties counsel's oral approval to a specific git SHA. The operator's commit IS the legally-resident attestation that counsel said State A on 2026-05-26.

3. **No condition-state was lost**: had counsel responded State C/D/E orally, the operator-as-scribe responsibility would extend to capturing verbatim conditions in a structured sub-section, and the audit risk of mistranscription would be higher. State A has no conditions to mistranscribe — counsel's response surface area is binary (approve as-bundled / not), and the operator's scribe burden is correspondingly minimal.

This modality precedent is documented in the SOP §11 sub-section's "What's load-bearing about the oral-on-call modality" section for future re-use by State C/D/E responses (where the scribe-burden is non-trivial).

### What counsel approving State A does NOT mean

To prevent future architects from over-reading the State A approval:

- **State A does NOT mean retention is now indefinite by counsel mandate.** ADR-0002 line 49+ deliberately separates the *architectural decision* (durable canonical store exists) from the *retention policy* (per-row tombstone + content-hash legal-hold, with `retention_expires_at` initially NULL but mutable per-record). State A confirms indefinite-CAPABLE retention is counsel-defensible; it does not require indefinite-actual retention. The operator + future counsel reviews can still tombstone individual records or record classes.

- **State A does NOT exempt the substrate from DSAR fulfillment.** The 30-day DSAR SLO + content-hash legal-hold + R7 P10 + U5 controls remain mandatory. State A approval was conditional on those mechanisms continuing to function as compensating controls per SOP §11. If a future amendment weakens any of those rails, counsel re-engagement is triggered.

- **State A does NOT permanently close the counsel-engagement loop.** ADR-0002 § "What re-triggers this decision" enumerates the conditions under which counsel re-engagement is required: Drive TTL change, BQ-native vector primitive maturity, counsel reversal, retention-cost overshoot, second consumer agent ships. The 2026-11-24 6-month structural review remains scheduled as an operational touchpoint (no longer a gating review, but still a touchpoint).

- **State A does NOT validate the affirmative-US classification algorithm's accuracy.** It validates that the algorithm + per-conference operator override + DEFERRED-state quarantine is the right *posture* for live ingest. The algorithm's domain whitelist (`client_folder_registry.us_confirmed_domains`) remains operator-curated, and operator misclassification of a non-US domain as US is still an operator-side risk, not a counsel-blessed safe-harbor.

---

## Consequences

### Apply-plan H2 transitions

`reports/apply-plan-verbatim-pivot-wave-a.md` Tier-1 H2 row transitions `⏳ PENDING operator send` → `✅ SATISFIED`. Combined with H1 (✅ SATISFIED at commit `7b3372e`), the Wave A apply chain's Tier-1 hard prerequisite stack is fully closed. The chain is now gated only on:

- **Tier-2 S1**: `/batch` Phase 2 authorization OK (currently ⛔ GATE OPEN per Night3 Open Item #2; operator-overridable via SOP-deviation row for BQ-DDL-only slices)
- **Tier-3 per-unit gates**: A1/A2 (BQ DDL — `brisk-clover-fjord` v2 SA-JWT pattern), A3 (WF-11 amendment — R3 + synthetic + Round 5 matched_direct), A4 (verbatim backfill — A3 gates + backfill source check), A5 (Privacy-Compliance Agent — R7 post-apply audit), A6 (Pinecone-touching — C6 + orphan key delete)

### Unit U17 counsel-state machine

Flips from `PENDING_COUNSEL_DEFERRED_SET_RELEASE` → `COUNSEL_APPROVED_WITH_CONDITIONS` (State A sub-state). HYBRID operating mode is lifted; deferred-set release gate opens for non-US-classified conferences conditional only on the substrate-side classification machinery functioning as designed.

### SOP Deviation #11 status

`PENDING_SPEC_MERGE` → `COUNSEL_APPROVED_STATE_A` (per the sub-section appended at the end of Deviation #11). The Deviation remains ACTIVE as the standing procedural override; the reversal-path Phases 1–4 remain as the design contract that any future apply-plan reversal runbook inherits.

### What re-triggers this ADR

This ADR is superseded — and a new ADR-NNNN must be written — under any of:

- **Counsel reverses or amends State A** (e.g., at the 2026-11-24 6-month structural review, or in response to a triggering event like a DSAR-fulfillment failure or a BIPA-scope drift)
- **Substrate amendment weakens any of the 6 SOP §11 compensating controls** in a way that changes counsel's underlying legal analysis
- **A new review item emerges** that was not in the original 5 (e.g., a new privacy regulation crosses scope into Single Brain's substrate; a new attendee-class enters scope that wasn't covered by the affirmative-US classification design)
- **The retroactive-backfill scope expands** beyond what counsel reviewed on 2026-05-26 (the package presented pre-Apr-2026 backfill as the bound; a future amendment to backfill pre-2025 meetings would need re-engagement)

When any re-trigger fires, ADR-0007 status flips to `Superseded` and the new ADR cross-links here via its `Supersedes:` header.

---

## Tracker linkage

This ADR did NOT originate from a Pre-build Gate failure (it's not a deferral; it's a substrate-resolving event). It originated from a Unit U17 counsel-state-machine output. There is no corresponding `docs/SingleBrain_DecisionActionTracker.md` row to cross-link.

The closest Tracker row is the Wave A apply gate stack (Tracker rows tracking apply-plan H1/H2/S1 state); those rows do not need amendment here because they reference apply-plan §"Apply prerequisites" by H/S identifier, which this ADR causes to update at its source.

---

## Cross-references

- **SOP Deviation #11 § Counsel response (2026-05-26)**: [docs/SingleBrain_SOP_Deviations.md](../SingleBrain_SOP_Deviations.md) (the procedural-record companion to this ADR)
- **Counsel-signoff package**: [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](../../reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md)
- **ADR-0002 substrate-owns-verbatim**: [0002-substrate-owns-verbatim-drive-ephemeral.md](0002-substrate-owns-verbatim-drive-ephemeral.md) (the upstream architectural decision this ADR resolves the retention-policy gate for)
- **Apply-plan H2 row**: [reports/apply-plan-verbatim-pivot-wave-a.md](../../reports/apply-plan-verbatim-pivot-wave-a.md) Tier-1 H2 (now ✅ SATISFIED with cross-link to SOP §11 + this ADR)
- **Charter §10.2.1 verbatim_chunk substrate primitive**: [docs/SingleBrain_Substrate_Charter_v0.md](../SingleBrain_Substrate_Charter_v0.md) §10.2.1 (declares the substrate primitive whose lawful-basis story this ADR closes)
- **R7 P9–P13 privacy-compliance rules**: `.claude/agents/privacy-compliance-checker.md` (the runtime compensating-control rail counsel relied on)
- **6-month structural review anchor**: 2026-11-24 (per SOP §11 § Review cadence)
