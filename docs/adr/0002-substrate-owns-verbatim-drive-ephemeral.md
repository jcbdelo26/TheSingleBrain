# ADR-0002: Substrate owns verbatim; Drive is ephemeral

**Date:** 2026-05-24
**Status:** Accepted
**Triggering decision:** `reports/we-want-to-plan-modular-lollipop.md` Unit U1 (verbatim-substrate-pivot, converged at SHA `5a09548` after 12 Codex passes)
**Supersedes:** the architectural assumption embedded in the 2026-05-07 v5 pivot (Krez Phase 1, `reports/krez-transcript-summary-ingest-workflow-v5.md`) that Drive was a durable archive of verbatim transcripts
**Superseded by:** —

---

## Context

The 2026-05-07 v5 architectural pivot kept verbatim meeting transcripts in Google Drive under ACL and only embedded ~500-token Gemini summaries into Pinecone `caio-engagements`. The pivot was correctly chosen for the Drive-as-durable-archive assumption that held at the time.

That assumption is empirically false. Per `docs/SingleBrain_Admin_Data_Handling_Guide.md:202`, Drive folders containing meeting recordings + transcripts are deleted **180 days after each meeting** by Drive-level retention enforcement (per-meeting rolling TTL). Drive is a cache, not an archive.

Consequence: any agent (Hermes citation anchoring, future retrieval agents, post-call analytics) that depends on Drive-resident verbatim for full-text recall or citation hash-check **silently breaks per-meeting on the 180-day anniversary**. Without substrate-side ownership of the verbatim, the corpus erodes continuously and irrecoverably.

Two-tier framing considered:
- **Pinecone-only canonical** — rejected because Pinecone schema evolution (Charter §9.2 Wave 3 lens-lift) is a destructive operation; the corpus must survive re-index.
- **BQ canonical + Pinecone cache (CHOSEN)** — BQ is the indefinite-retention source-of-truth; Pinecone is a re-indexable semantic-search projection. Pinecone loss is recoverable via re-embed from BQ (per Unit U15 DR runbook).

---

## Decision

Single Brain substrate **owns the verbatim record** of every meeting it ingests, with `high-bee-492616-f4.single_brain_audit.conference_transcripts` as the indefinite-retention canonical store and Pinecone `caio-engagements-transcripts` as a re-indexable semantic cache. Drive is treated as ephemeral upstream and Drive-backed citation IDs are migrated to substrate-anchored chunk_ids via the Hermes citation-identity resolver (Unit U10).

**2026-06-02 physical identifier correction**: earlier drafts used `caio-engagements.<table>` for BigQuery examples. `caio-engagements` is a Pinecone namespace, not a BigQuery project/dataset. Current physical BigQuery tables use project `high-bee-492616-f4`, dataset `single_brain_audit`.

---

## Reasoning (load-bearing)

Future operators considering "why is verbatim duplicated into BQ when Drive holds the source?" need the explicit reasoning chain, because the cost (BQ storage + Pinecone re-embed + R7 P9–P13 privacy-compliance rules + counsel sign-off gate per Unit U17) is real and the temptation to revert toward a Drive-canonical posture will recur whenever storage cost surfaces.

### Why Drive cannot remain canonical

1. **180-day TTL is hard, not storage-contingent**. Per the canonical Admin Data Handling Guide §202, the TTL is policy-enforced at Drive folder level; it does NOT relax under increased Workspace storage allowance. Storage-fullness is a *separate* signal (it can quarantine writes earlier) but it cannot extend the retention floor. Any architecture that assumes "Drive holds everything indefinitely" mis-models the substrate's actual durability profile.
2. **Per-meeting rolling deletion erodes the corpus continuously**. Unlike a single cliff-edge migration deadline, every meeting independently times out 180 days after its own occurrence. The substrate fails *gradually* — citation lookups silently return tombstones for older meetings while newer ones continue working. This failure mode is harder to detect than a clean break and was the precipitating empirical concern.
3. **DSAR honoring requires substrate-side tombstones**. GDPR / CCPA deletion requests cannot be honored by relying on Drive's own delete semantics — counsel and operator audit need a queryable canonical row with `deleted_at` set + content-hash legal hold. A Drive-canonical posture pushes this responsibility outside the substrate's control surface.

### Why BQ canonical + Pinecone cache, not Pinecone-only

1. **Pinecone schema evolution is destructive**. Charter §9.2 names Wave 3 lens-lift as a planned migration where `client_slug` and `call_type` move OUT of substrate metadata into `lens_decisions`. Pinecone records cannot be schema-migrated in place; the namespace must be re-built. If Pinecone holds the canonical text, Wave 3 destroys the corpus.
2. **Pinecone Builder tier has no backup feature**. Per Unit U14 4-lens synthesis and Codex F3, Pinecone backup is Standard-tier-only AND does not currently support full-text-search document-schema indexes at our index shape. Pinecone state is recoverable only by re-embed-from-source — which means the source must live elsewhere. BQ is the only candidate.
3. **BQ is already substrate-tier for adjacent primitives**. `conference_ledger`, `client_folder_registry`, `domain_alias`, `hermes_authorization` all live in BQ. Adding `conference_transcripts` keeps substrate-tier primitives co-located, simplifies K2 enforcement (per Unit U16 `client_scope_assignments` lookup), and lets DSAR queries operate on one queryable surface.

### Why durable canonical storage (separated from retention policy)

The architectural decision is that **a durable canonical store exists** (BQ `conference_transcripts`). The **retention policy** for that store is a *separate, counsel-bounded* decision and is NOT pre-decided by this ADR.

**Codex review correction (post-/claudex:review 2026-05-24)**: an earlier draft of this section claimed "the substrate owns the record forever" with a cost/value argument as justification. That overstated the retention decision — indefinite human transcript retention is a *legal* question (lawful-basis under GDPR Art. 5/6, BIPA §15 written destruction schedule, CalECPA disclosure parity) that the cost argument does not engage with. The cost argument is true ($0.03/month at 7-year sizing) but answers the wrong question.

**Default retention class until counsel resolves**: counsel-approved retention class with legal-hold overrides. The substrate is *capable* of indefinite retention; the *policy* that governs whether each record class actually retains indefinitely awaits the Unit U17 counsel-signoff package outcome.

Considered alternatives:
- **Pre-decide indefinite, override on DSAR fire** — rejected for pre-counsel exposure (the policy claim, not the cost claim, would be load-bearing if challenged)
- **Pre-decide 7-year fixed** — rejected because asymmetric-tail value loss is real (legal review, customer-relationship history, board governance) AND because the actual retention class depends on counsel's classification
- **Defer retention-policy decision to counsel; default to legal-hold-with-tombstone-on-DSAR until resolved (CHOSEN)** — durable store exists architecturally; retention policy is a Unit U17 counsel-state-machine output (states A through F), not a pre-decided default

What this means operationally: every chunk's `retention_expires_at` field is initially NULL (legal-hold default per the counsel-state-machine pending outcome). When counsel returns:
- State A (pure approve) → retention class may be operator-set to indefinite for the approved scope; deferred-set conferences inherit per-class retention policies counsel has ratified
- State B (pure reject) → reversal path fires per SOP Deviation #11; substrate reverts to v5 pivot semantics
- States C/D/E (conditional / monthly-touchpoint / time-bounded) → retention policy embodies the counsel-stated condition (e.g., 90-day re-review re-runs the policy as a Unit U18 cron)
- State F (escape hatch) → operator authors amendment plan; retention is operator-decision territory until amendment lands

**Storage-cost framing retained as supporting evidence (not as decision rationale)**: BQ storage at 290K chunks × 7-year horizon ≈ $0.03/month is small relative to the engineering cost of a scheduled-deletion + per-record legal-hold reconciliation pipeline. Cost is the *secondary* argument; counsel-classification posture is the *primary* argument for the design.

### Why Pinecone metadata.text is a defense-in-depth gap (not a confidentiality control)

**Codex review surfacing (post-/claudex:review 2026-05-24, CRITICAL finding #1)**: an earlier draft called Pinecone "cache" and rested K2 enforcement entirely on the Unit U8b `pinecone_k2_client` helper module + Unit U18 CI contract-test gate. That framing is sufficient for *durability* (Pinecone is rebuildable from BQ) but **insufficient for *confidentiality***. The gap:

- Pinecone `metadata.text` stores retrievable verbatim chunk text per Codex F1 retrievability lock (Unit U8a §"Per Codex F1 RETRIEVABILITY LOCK")
- K2 enforcement is *application-tier discipline* — every Pinecone read goes through `pinecone_k2_client` which gates on `client_slug` resolution via `client_scope_assignments` lookup
- If the helper module is bypassed (raw Pinecone API key compromise, alternative consumer surface that does not use the helper, mistake in n8n Code node that calls Pinecone directly), `metadata.text` returns verbatim *without* BQ-side authorization gating

This is the scenario K2 is designed to defend against, and the architecture's K2 controls are necessary-but-not-sufficient at the Pinecone tier specifically.

**Acknowledged risk**: documented here so future operators understand that "Pinecone is cache, not canonical" is a *durability* statement, not a *confidentiality* statement. The substrate-trust posture for confidentiality is:
- BQ row-level access is authoritative (IAM + R7 P9–P13 audit + DSAR tombstone)
- Pinecone is a *queryable projection* whose contents must be assumed to leak if helper-bypass occurs
- Hermes citation contract (Unit U10) does NOT rely solely on Pinecone — citation hash-check resolves against `conference_transcripts.content_hash`, NOT Pinecone metadata

**Deferred decision (not pre-decided in this ADR)**: the operator-or-architect choice between two confidentiality-hardening paths:
- **Path α (BQ-hydration)**: Pinecone stores IDs + vectors + minimal non-text metadata (`client_slug`, `conference_id`, `chunk_seq`, `content_hash`). Verbatim text NOT in Pinecone metadata. After K2 authz succeeds, caller hydrates `text` from BQ row by `chunk_id`. Removes the bypass-leak vector. Cost: every retrieval adds one BQ JOIN/lookup; Pinecone reduces to pure semantic-search.
- **Path β (per-client encryption)**: Pinecone `metadata.text` holds encrypted bytes (per-`client_slug` envelope key). Caller obtains the envelope key via authorized substrate path (BQ row lookup, KMS, equivalent), decrypts in-process. Removes bypass-leak vector. Cost: key management overhead; per-tenant rotation discipline.
- **Path γ (status-quo, accept the risk)**: keep Codex F1 retrievable verbatim in `metadata.text`; rely on K2 helper-module discipline + CI contract-test + Pinecone API key rotation + bypass-attempt anomaly detection (Unit U18). Document the residual risk explicitly. Cost: residual defense-in-depth gap; first counsel review surfaces it.

This ADR's recommendation: **path α is the default amendment when apply-units fire** (lowest engineering risk, no key-management complexity, leverages existing BQ JOIN infrastructure). Path β remains available if a future regulatory regime (e.g., HIPAA-aligned classification) makes envelope-key isolation necessary. Path γ is *not* the default because the bypass-leak vector is the worst-case-scenario K2 was designed to defend against.

**Apply-unit handoff**: the apply plan inherits this decision as a *required design choice* for Unit U8a-apply + Unit U8b-apply + Unit U14-apply. The apply plan author selects α or β (or, with explicit operator authorization, γ with documented compensating controls) and writes the amendment into the apply plan's substrate-contract. The amendment is NOT a v2 to this spec plan — it is the apply-plan's design freedom within the boundary this ADR documents.

### Why indefinite-capable storage (vs pre-decided retention)

The substrate is *capable* of indefinite retention by design. The *policy decision* sits behind the Unit U17 counsel state-machine. DSAR path remains operator-attestable regardless of retention class: soft-delete tombstone + content-hash legal hold + 30-day completion SLO (per Unit U5 R7 P10–P11). This is operator-decision territory, not a technical default — the retention class is set by counsel-state-machine output (per State A approval scope, State C `legal_basis_documented` field requirement, State D monthly-touchpoint cadence, State E time-bounded re-review window, or State F operator-authored amendment plan).

Considered alternatives:
- The verbatim record's *value* is asymmetric over time. Most meetings are referenced in the first 90 days; a small minority are referenced years later in legal review, customer-relationship history, or board governance. A fixed retention schedule destroys the asymmetric tail.
- Storage cost is small relative to engineering cost of scheduled-deletion + per-record legal-hold reconciliation. At 290K chunks per 7-year horizon (per Unit U14 sizing), BQ storage runs ~$0.03/month. There is no cost argument for scheduled deletion — but cost is the *secondary* argument.
- DSAR tombstones provide per-record deletion semantics. The retention class operates at the policy level (counsel-determined) with per-record overrides (tombstone on DSAR fire).

### Why the K2 authorization fact must live in `client_scope_assignments`, not on `conference_transcripts`

Per memory entry `feedback_client_slug_explicit_authz_K2.md`, `client_slug` is the only valid authz fact and `domain_key` is identity-not-authz. Codex's Architecture lens flagged that placing `client_slug` directly on `conference_transcripts` (substrate) AND on planned `lens_decisions` (lens) conflates authorization identity with interpretive classification.

Resolution: a third substrate primitive `client_scope_assignments` (per Unit U16) holds the canonical authz lookup. `conference_transcripts.client_slug` remains as a bridge column with documented removal criteria (consumer-side migration to JOIN + 30 clean days of reconciliation). This ADR documents the bridge contract so future contributors do not silently re-couple the columns.

---

## Consequences

What follows from this decision:

1. **All consumers must treat Pinecone as cache, not canonical.** Hermes citation hash-check resolves against `conference_transcripts.content_hash`, not Pinecone metadata. Pinecone may be rebuilt at any time per Unit U15 DR runbook; consumers tolerate the 4–6 hour RTO via the Unit U18 degraded-mode contract (BQ-read-only mode).
2. **R7 privacy rules extend to P9–P13** (Unit U5). Every consumer reading `conference_transcripts.text` must enforce `participant_consent_map` presence, DSAR tombstone honoring, retention parity, and analyzer-read audit logging via the `pinecone_query_audit` BQ table.
3. **`conference_transcripts.client_slug` bridge column has a named decommission gate.** The bridge column is removable only when ALL of the following hold:
   - **(a) Closed consumer set has migrated to JOIN through `client_scope_assignments`.** Closed consumer set = {Hermes citation contract; Hermes auth chain; PM-Review dashboard queries that filter by client_slug; `vw_conference_ledger_hermes` view definition; any `pinecone_query_audit`-fed alerting that joins back to client_slug; Unit U9 backfill workflow's priority_score `client_legal_importance` factor; Unit U17 affirmative-US classification queries; Unit U18 operator dashboard residency-override surfaces; counsel-audit-export workflows; DSAR processor SQL; quarantine table queries; late-arrival reconciliation queries; deleted_at-aware queries that aggregate by client_slug}. Each consumer migration ships as a tracked `client-scope-assignments-consumer-migration-<consumer-slug>` Tracker entry with the JOIN query shape recorded.
   - **(b) Bridge-cache reconciliation runs CLEAN for ≥30 consecutive days.** "Clean" defined as: `SELECT COUNT(*) FROM conference_transcripts ct LEFT JOIN client_scope_assignments csa ON ct.conference_id = csa.conference_id WHERE ct.client_slug != csa.client_slug OR (csa.deleted_at IS NULL AND ct.client_slug IS NOT NULL) RETURNS 0` for 30 consecutive daily runs. Tolerance: ZERO mismatches (not a threshold). A single mismatch resets the 30-day counter.
   - **(c) Decommission owner attested**: operator (josh) authors a one-line attestation in `docs/SingleBrain_DecisionActionTracker.md` against the corresponding consumer-migration entry, recording the 30-day reconciliation evidence path (BQ query receipts) + a rollback procedure (re-add the bridge column from `client_scope_assignments`-derived backfill SQL).
   - **(d) Rollback procedure tested in sandbox**: before the production decommission DDL fires, the same `ALTER TABLE ... DROP COLUMN client_slug` is applied to a sandbox dataset and a rollback `ALTER TABLE ... ADD COLUMN client_slug` + backfill SQL is executed end-to-end. The sandbox dry-run receipt lives at `active/verification/bridge-column-decommission-dryrun-<date>.json`.

   These four gates are AND-ed (all must hold). Until all four hold, `conference_transcripts.client_slug` remains as a denormalized cache subordinate to the `client_scope_assignments` authoritative source. The bridge column is NOT a temporary scaffold — it is a load-bearing performance optimization with a decommission contract.
4. **Drive citation IDs migrate via resolver, not silent break** (Unit U10). The Hermes citation-identity resolver maintains `hermes_citation_resolver_map` for the α → β → γ migration phases. Drive URLs are deprecated through resolver tombstones, never silently dropped from existing audit records. (Previously numbered Consequence §3 prior to bridge-column decommission gate addition; renumbered post-/claudex:review 2026-05-24.)
5. **Counsel sign-off becomes a deferred-set release gate** (Unit U17). Indefinite-capable retention + EU-domain attendee exposure requires counsel-approved lawful-basis assessment per the Unit U17 counsel-state machine. Non-US/unknown-domain conferences quarantine pending counsel response per the HYBRID operating mode; US-classified conferences proceed under affirmative-US classification.
6. **The v5 pivot is reversed but not deleted from history.** SOP Deviation #11 documents the reversal explicitly. v5 summary chunks (4 Krez Phase 1 records, conference_id `53dd312108056fb1`) remain in `caio-engagements` as summary-only; citation requests for these chunks render as `[citation unavailable: source_pre_dates_verbatim_substrate]` per Unit U10 resolver tombstone (the Krez source was markdown ingest, not Meet-recording, so there is no Drive-Doc verbatim source to backfill).
7. **The Builder Pinecone tier is locked with 6 documented upgrade triggers** (Unit U14). Standard upgrade is a future decision keyed to functional capability ships or load thresholds, not an architectural escalation from this ADR.
8. **Non-Meet verbatim substrate is explicitly deferred.** The verbatim primitive declared in Charter §10.2.1 is Meet-only. Pluggable source-of-text adapters (PDFs, Slack threads, email chains, manual call transcripts, non-Meet recordings) are NOT in scope for this ADR. Tracker entry #22 `non_meet_verbatim_substrate_adapter_class` carries the deferral with `unblock_trigger=first_non_meet_verbatim_use_case`. The Krez Phase 1 summary-only one-shot pattern remains available for non-Meet content via cloned v5 workflows; until a second concrete non-Meet caller surfaces, the abstraction-cost of an adapter class is not justified ("one adapter = hypothetical seam; two adapters = real seam"). The Pre-build Gate verdict on the adapter class is documented at Tracker #22.

### What re-triggers this decision

This ADR should be revisited if any of the following occur:

- **Drive 180-day TTL is removed or extended past 7 years.** The Drive-as-archive assumption that originally justified v5 returns to viability; re-evaluate the two-tier vs Drive-canonical trade-off.
- **A second BigQuery-native vector primitive ships and outperforms Pinecone at our index shape.** The Pinecone cache may become redundant if BQ vector search reaches Hermes-acceptable latency. Re-evaluate the cache tier.
- **Counsel issues a hard reject** (per Unit U17 counsel-state machine State B). SOP Deviation #11 reversal-path fires: backfill stops, BQ rows soft-deleted via tombstone, Pinecone records purged, substrate reverts to v5 pivot for new ingest.
- **Retention-cost imbalance shifts** such that indefinite BQ storage cost reaches operator-attention threshold ($100+/month for transcripts alone). Re-evaluate the indefinite-retention default vs scheduled-deletion + per-record legal-hold pattern.
- **A second consumer agent ships** (Manager-surface or IC-surface) and the K2 multi-consumer RBAC posture becomes load-bearing. Re-evaluate the bridge-column lifecycle on `conference_transcripts.client_slug`.

---

## Tracker linkage

This ADR did not originate from a Pre-build Gate failure; it originated from the verbatim-substrate-pivot plan's 5-Lens Codex execution-tree review (per `reports/we-want-to-plan-modular-lollipop.md` § "5-Lens Codex Execution-Tree Review (2026-05-24)"). The plan adds 4 Tracker entries via Unit U4: 3 PASSING (BQ `conference_transcripts`, Pinecone `caio-engagements-transcripts`, BQ `client_scope_assignments`) and 1 DEFERRED (`non_meet_verbatim_substrate_adapter_class`).

Cross-references:
- `reports/we-want-to-plan-modular-lollipop.md` (canonical plan, SHA `5a09548`)
- `docs/SingleBrain_Substrate_Charter_v0.md` §10.2.1 (verbatim_chunk substrate primitive declaration; references this ADR)
- `docs/SingleBrain_SOP_Deviations.md` Deviation #11 (v5 pivot reversal; references this ADR)
- `docs/SingleBrain_DecisionActionTracker.md` entries #19–#22 (Pre-build Gate outcomes; reference this ADR)
- Counsel signoff package: `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`
- G-B Layer-2 v1 unblock receipts: `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` (8/8 PASS) + `active/verification/preflight-receipts-G-B-Layer-2-v1-Apply-2026-05-24.json`
