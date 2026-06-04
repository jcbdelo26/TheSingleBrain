# Apply-Plan — Verbatim-Substrate-Pivot Wave A

**Date authored:** 2026-05-25 (Night 3)
**Type:** plan (executable apply sequence)
**Workstream:** Verbatim-Substrate-Pivot Wave A → production
**Status:** pre-stage (operator review required before any apply fires)
**Pairs with:** [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) (16-PR substrate-pivot canonical plan)
**Pre-build Gate:** ✅ PASSED Q1+Q2+Q3 (see `reports/sb-parallel-streams-2026-05-25-night3-postcloseout-defensive.md` Stream 2 Risk section)

---

## Purpose (one paragraph)

Wave A of the 16-PR verbatim-substrate-pivot has authored 4 specs to date (U7+U5+U9+C5/U11a-fixture-audit). Before any Wave A spec applies to production substrate (BigQuery DDL, n8n workflows, Pinecone records, agent prompts), this apply-plan defines the **prerequisite gate stack**, **per-unit apply slices**, and **sequencing**. It is the single artifact a future `/sb-autonomous-loop` apply-fire OR a manual operator apply MUST consult before mutating production. Authored interactively per C4/U9 G4 zoom-out guidance (Night3 handoff line 105; "stop spawning loops tonight"). Sibling artifact `reports/brisk-clover-fjord.md` is apply-plan #1-of-3 for the BQ-DDL-only slice; this plan provides the cross-slice governance both `brisk-clover-fjord` and subsequent apply units inherit.

---

## Wave A unit map (canonical source)

Wave A's 9 new candidate units enumerated in [reports/loop-candidates.md](loop-candidates.md) §"## Candidates" (rows C1–C10, minus C5 which is audit-and-register not new-spec). Plus 4 pre-Wave-A already-authored units. Plus 1 denylist bundle.

| candidate row | unit | type | spec status | spec landed | apply status |
|---|---|---|---|---|---|
| C1 | U5 — Privacy-Compliance Agent P9–P13 Rules | agent prompt extension | ✅ shipped | `ffd6d11` (2026-05-25) | ⏳ pending |
| C2 | U6 — Admin Data Handling Guide §2/§9 Amendments | doc-only | ⏳ un-fired (signal-weak per Night3 Open Item context) | — | — |
| C3 | U7 — WF-11 Verbatim Ingest Amendment Spec | n8n workflow spec | ✅ shipped | `7fdcf52` (2026-05-24) | ⏳ pending |
| C4 | U9 — Verbatim Backfill Workflow Spec | n8n workflow spec | ✅ shipped | `adf8363` (2026-05-25; phantom ADR-0003 refs cleaned at `28bf627`) | ⏳ pending |
| C5 | U11a — Verbatim Pivot Verification Fixture | fixture audit + register | ✅ audited 2026-05-25 (loop run `20260525-2050-4952`) | fixture pre-existed at `9000c4b` (2026-05-24); registry signal corrected `a7eaf51`; INDEX registered `53af585` | N/A (verification rail, not apply target) |
| C6 | U11b — Pinecone K2 Client Contract Fixtures | fixture authoring | ✅ already-authored (PR-2 substrate-contracts workstream) | `f294162` (2026-05-24) | A6 (Pinecone-touching applies; verification rail) |
| C7 | U14 — Pinecone Tier Upgrade Rationale Memo | doc-only | ⏳ un-fired | — | — |
| C8 | U15 — Pinecone Re-Embed from BQ Runbook | runbook | ⏳ un-fired | — | — |
| C9 | U17 — US Classification Counsel Gate Spec | spec + gate | ⏳ un-fired | — | — |
| C10 | U18 — Operator On-Call Degraded-Mode Recovery Runbook | runbook (3 files) | ⏳ un-fired | — | — |

**Pre-Wave-A already-authored** (per `reports/loop-candidates.md` lines 250-254):

| unit | path | apply status |
|---|---|---|
| U8a | `reports/conference-transcripts-bq-pinecone-schema.md` | applied 2026-05-24 (G-B Layer-2 v1) |
| U8b | `reports/pinecone-k2-client-contract.md` | INDEX registration pending |
| U10 | `reports/hermes-citation-surface-migration-spec.md` | INDEX registration pending |
| U16 | `reports/client-scope-assignments-substrate-primitive.md` | INDEX registration pending |

**Denylist (manual-only, not loop-eligible)**: UG (U1+U2+U3+U4), U12.

**"4/9" Night3 dashboard math**: 4 = {U5, U7, U9, U11a-audit}; 9 = {C1–C10 minus C2 (un-fired signal-weak deferral)} = {U5, U6, U7, U9, U11a, U11b, U14, U15, U17, U18}. The denominator excludes C2 per its signal-weak un-fired status (per [reports/loop-candidates.md](loop-candidates.md) C2 row).

---

## Apply prerequisites (three-tier gate stack)

Per operator decisions on 2026-05-25 night (interactive Q&A captured in this session).

### Tier 1 — HARD prerequisites (block ALL applies; no override)

| # | Prerequisite | Current state | Verification command |
|---|---|---|---|
| H1 | **C6/U11b spec landed** (Pinecone K2 client contract fixtures) | ✅ SATISFIED — `active/verification/contract-tests/pinecone-k2-client-fixtures.json` already-authored at commit `f294162` (2026-05-24, PR-2 substrate-contracts workstream). Codex /claudex:review PR-2 reviewed; 13 test cases covering all 7 `result_class` outcomes + 6 edge cases per `_meta.audit_cardinality_contract`. **Reclassified 2026-05-26 ~01:45 GMT+8 per ADR-0006 §Decision 1 (target-existence probe; 10th in-session asker). Acceptance signal in loop-candidates.md C6 row was drifted (asserted wrong key); corrected at commit `15397b7`.** | `git ls-files active/verification/contract-tests/pinecone-k2-client-fixtures.json` returns ✓ + `python -c "import json; d=json.load(open('...')); assert {'lookup_success','empty_no_records','denied_authz_mismatch','denied_residency_deferral','denied_counsel_pending','invalid_slug','bypass_attempt'}.issubset({tc.get('result_class') for tc in d.get('test_cases',[])})"` exits 0 |
| H2 | **Counsel sign-off package SENT + acknowledgment received** | ✅ SATISFIED — CAIO Council oral approval State A (pure approve) on 2026-05-26 after screen-shared review of `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`. No per-item breakdown, no conditions, no time-bounds. Dual-surface archival: SOP Deviation #11 § Counsel response (2026-05-26) sub-section + ADR-0007 (counsel sign-off for verbatim substrate pivot). | `grep -l "COUNSEL_APPROVED_STATE_A" docs/SingleBrain_SOP_Deviations.md` returns ✓ + `git ls-files docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md` returns ✓ |

**Why both block ALL applies**: counsel ack is the legal-substrate gate (governance-wide, not unit-specific); C6 is the verification-rail gate (Pinecone K2 contract fixtures verify ALL Pinecone-touching apply slices). Either being unsatisfied means ANY apply may fire under an unproven governance OR verification posture. No SOP Deviation override allowed.

### Tier 2 — SOFT prerequisites (block by default; SOP-deviation overridable)

| # | Prerequisite | Current state | Override path | Verification command |
|---|---|---|---|---|
| S1 | **`/batch` Phase 2 authorization OK** (operator written OK per Night3 Open Item #2) | ✅ SATISFIED (2026-05-27) — operator written OK ("Phase 2 OK — authorized for Wave A (A1–A6)") recorded verbatim in `docs/SingleBrain_SOP_Deviations.md` §11 § `/batch` Phase 2 authorization. Genuinely satisfied for the full chain (NOT deviation-overridden). Per-unit Tier-3 gates remain in force. | n/a — satisfied, not overridden | Search SOP Deviations for `/batch Phase 2 authorization` entry |

**Why soft**: BQ-DDL applies (e.g., `brisk-clover-fjord` apply #1) are internal-only schema mutations with no `/batch` runtime dependency. n8n / Pinecone apply slices DO have batch-runtime coupling. Operator may override S1 for BQ-DDL-only slices with a documented deviation; cannot override for n8n/Pinecone slices.

### Tier 3 — PER-UNIT slice gates (block specific apply units)

Each apply slice consults its own gate row before firing.

| slice | unit(s) applied | substrate touched | additional gate (beyond H1+H2+S1) |
|---|---|---|---|
| **A1** — BQ DDL apply #1 | Canonical DDL from U8a (`reports/conference-transcripts-bq-pinecone-schema.md` lines 335-356) for `conference_transcripts_quarantine` + `conference_doc_reachability_audit`; U9 §4 enum-only outline cross-referenced | BigQuery only (`high-bee-492616-f4.single_brain_audit.*`) | None — covered by `reports/brisk-clover-fjord.md` v2 apply-plan (commit `a98b567`); SA-JWT one-shot pattern; Step 1a `tables.get` probe + validateOnly sequencing per brisk-clover-fjord v2 Codex findings C3+C4 |
| **A2** — BQ DDL apply #2 | TBD (per future apply-plan slices `brisk-clover-fjord` series #2 + #3) | BigQuery only | Same as A1 |
| **A3** — WF-11 verbatim ingest amendment | U7 spec | n8n workflow `WF-11` (active) | R3 pre-apply checklist (`validate_node` + `tools_documentation`); synthetic-test workflow fire per CLAUDE.md `## Single Brain Operations`; Round 5 status of `matched_direct` induced-test (per Tracker rows; see `reports/round5-matched-direct-induced-test.md`) |
| **A4** — Verbatim backfill workflow | U9 spec | new n8n workflow (Verbatim Backfill) | Same as A3 plus: backfill source-of-truth verified (G-B Layer-2 v1 applied at 2026-05-24 per `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json`) |
| **A5** — Privacy-Compliance Agent P9–P13 | U5 spec | `.claude/agents/privacy-compliance-checker.md` | R7 round audit on a sample WF-11 fire post-apply (verify P9-P13 rules surface correctly in CalECPA/BIPA/GDPR-relevant cases) |
| **A6** — Pinecone-touching applies | TBD (likely future U14/U15/U16-derived) | Pinecone `single-brain` index | C6/U11b verification fixtures pass; orphan key `pinecone-n8n-rw` ID `f86df6a8` web-console-deleted (Night3 Open Item #1) |

---

## Sequencing (proposed apply order)

Dependency-aware; gated by Tier 1+2 satisfaction.

```
[T1 gate: H1 (C6 spec) + H2 (counsel ack)]
   │
   ├── A1 — BQ DDL apply #1 (brisk-clover-fjord) ───────┐
   │      [T2 gate: S1 OK or SOP-deviation row]         │
   │      [T3: none beyond brisk-clover-fjord's own]    │
   │                                                     │
   ├── A2 — BQ DDL apply #2 (TBD slice) ────────────────┤
   │      [Same gates as A1]                             │
   │                                                     │
   ├── A3 — WF-11 verbatim ingest amendment (U7) ───────┤
   │      [T2: S1 hard required (n8n batch coupling)]   │
   │      [T3: R3 + synthetic + Round-5 status]         │
   │                                                     │
   ├── A4 — Verbatim backfill workflow (U9) ────────────┤
   │      [T2+T3 same as A3 + backfill source check]   │
   │                                                     │
   ├── A5 — Privacy-Compliance Agent (U5) ──────────────┤
   │      [T2: low coupling; deviation likely OK]       │
   │      [T3: R7 post-apply audit]                     │
   │                                                     │
   └── A6 — Pinecone-touching applies ──────────────────┘
          [T2 + T3 + Pinecone-specific (C6 + key delete)]
```

**Within each tier, apply order is flexible** — slices are designed to be independently committable per CLAUDE.md one-file-per-commit. Operator may parallelize BQ DDL slices (A1, A2) since they touch separate tables; n8n slices (A3, A4) should serialize because both modify WF-11-adjacent state.

---

## Acceptance criterion (per Night3 line 105)

Verbatim: *"a new `reports/*.md` slug exists whose §'Apply prerequisites' lists U7+U9+C5(+C6 when shipped)+counsel sign-off+`/batch` Phase 2 OK."*

✅ **Slug exists**: `reports/apply-plan-verbatim-pivot-wave-a.md` (this file).
✅ **§ Apply prerequisites lists U7**: A3 row.
✅ **§ Apply prerequisites lists U9**: A4 row.
✅ **§ Apply prerequisites lists C5**: U11a row in Wave A unit map; C5 is verification rail (not apply target) — covered as "verification posture" supporting all n8n apply slices.
✅ **§ Apply prerequisites lists C6 (when shipped)**: H1 hard prerequisite — C6/U11b spec landed.
✅ **§ Apply prerequisites lists counsel sign-off**: H2 hard prerequisite.
✅ **§ Apply prerequisites lists `/batch` Phase 2 OK**: S1 soft prerequisite (deviation-overridable per operator decision).

Acceptance criterion satisfied.

---

## Cross-references

- 16-PR canonical plan: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md)
- Loop-candidate registry: [reports/loop-candidates.md](loop-candidates.md)
- Wave A apply #1 (BQ DDL slice): [reports/brisk-clover-fjord.md](brisk-clover-fjord.md)
- Counsel sign-off package: [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md)
- C5/U11a run brief: [reports/autonomous-loops/20260525-2050-4952/06-rollout.md](autonomous-loops/20260525-2050-4952/06-rollout.md)
- C5 fixture (registered): [active/verification/fixtures/verbatim-pivot-seed.json](../active/verification/fixtures/verbatim-pivot-seed.json)
- ADR-0002 (substrate owns verbatim, Drive ephemeral): [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md)
- ADR-0006 (registry signal-vs-target audit discipline): [docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md](../docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md)
- Round 5 status: [reports/round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md)
- Latest handoff: [docs/SingleBrain_Handoff_2026_05_25_Night3_closeout_C5_complete.md](../docs/SingleBrain_Handoff_2026_05_25_Night3_closeout_C5_complete.md)

---

## Operator follow-up (open after this plan lands)

1. Verify the prerequisite-state table — confirm H1/H2/S1 gate-state interpretations match operator intent.
2. Sequence decision — confirm parallel/serial preference for BQ DDL slices (A1/A2).
3. INDEX row append — this slug needs an `INDEX.md` row in the primary `reports/*.md` table; expected: `type=plan`, `workstream=Verbatim-Substrate-Pivot Wave A Apply`, `status=pre-stage`, purpose line per this doc's §"Purpose".
4. Decide whether to fold A6 into a separate apply-plan sibling (parallel to `brisk-clover-fjord` for BQ-DDL) once Pinecone-touching applies are scoped.

---

## Authoring discipline (per ADR-0006)

This plan was authored interactively (NOT via `/sb-autonomous-loop`) per operator's "stop spawning loops tonight" guidance (Tracker #24 originating event). Three operator decisions resolved before authoring:
- **C6 inclusion**: list as 'pending — blocks apply' (Tier 1 hard prerequisite H1)
- **`/batch` Phase 2 gating**: soft gate with SOP-deviation override (Tier 2 S1)
- **Counsel sign-off timing**: send before any apply (Tier 1 hard prerequisite H2)

Each prerequisite-state value was probed against the actual on-disk state via `git ls-files` / `git log` per ADR-0006 §Decision 1 (target-existence probe). No assertion authored against an unaudited mental model.

### Amendment 1 (2026-05-26 ~00:00) — cross-document-reference drift fix

After the initial commit (`fad3d53`), 3 prior-session commits surfaced (`e0260a5`, `a98b567`, `0093d5d`) revising the canonical schema spec and brisk-clover-fjord v2 between when this apply-plan's references were audited and when it committed. Specifically: brisk-clover-fjord v2 Codex finding C2 established that **U8a (`reports/conference-transcripts-bq-pinecone-schema.md`) holds the canonical DDL**, not U9 §4 which has only the 4-col enum-only outline; finding C1 established the qualified BQ identifier `high-bee-492616-f4.single_brain_audit.<table>` (Pinecone-namespace `caio-engagements` was drift). Row A1 amended to cite U8a as canonical with U9 §4 as cross-reference; identifier qualification added. **This is the 9th in-session asker of ADR-0006's drift class — surfaced at the cross-document-reference layer (apply-plan referencing a base spec that mutated between read-and-write). Recursion guard at §Decision 3 fired correctly.**

### Amendment 2 (2026-05-26 ~15:00 GMT+8) — Tier-1 H2 transition on counsel State A

CAIO Council oral-approved the verbatim-substrate-pivot counsel-signoff package on 2026-05-26 (State A — pure approve) after a screen-shared call review of `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`. No per-item breakdown, no conditions, no time-bounds. Dual-surface archival landed:

- **Procedural record**: `docs/SingleBrain_SOP_Deviations.md` § Deviation #11 § Counsel response (2026-05-26) sub-section — flips Deviation status from `PENDING_SPEC_MERGE` to `COUNSEL_APPROVED_STATE_A` and documents the oral-on-call modality as the audit-resident artifact (no signed PDF was produced; the call-share + commit timestamp IS the artifact)
- **Architecturally-durable rationale**: `docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md` — captures what State A does and does NOT mean for future architects, enumerates the re-trigger conditions that would supersede the ADR, and establishes the oral-on-call modality precedent for any future State C/D/E response

Tier-1 H2 row flipped `⏳ PENDING` → `✅ SATISFIED`. Combined with H1 (✅ since `7b3372e`), Tier-1 hard prerequisites are fully closed. The Wave A apply chain (A1–A6) is now gated only on Tier-2 S1 (`/batch` Phase 2 OK; ⛔ GATE OPEN — overridable via SOP-deviation row for BQ-DDL-only slices A1/A2) plus per-unit Tier-3 gates documented in each slice row. No INDEX.md row append is needed (apply-plan slug already registered at `7090047`).

This amendment is NOT a new in-session asker of ADR-0006's drift class — it documents a forward-time substrate-truth event (counsel responded between the prior commit and this one) rather than a registry-vs-target drift discovery. The pattern is: operator-driven substrate event → archive in the registered surfaces → flip the gate row. No recursion guard fire.

### Amendment 3 (2026-05-26 ~17:55 GMT+8) — A3 splice-point drift remediation overlay (12th ADR-0006 asker)

Per Codex review Finding 7 (thread `019e63b7-8c2c-7fa2-b128-7840862c54ef`): Tracker row #26 (`lustrous-cascade-otter-splice-point-drift-amendment`) registered an A3 remediation gate stack `(a) Codex disambiguation + (b) apply-plan amendments + (c) U7 amendments + (d) re-fired receipts` that was NOT registered in this parent apply-plan's Tier-3 per-unit gate. Without this amendment, the parent's A3 Tier-3 gate only names "R3 + synthetic-test + Round 5 status" — leaving the splice-point amendment overlay as governance-orphan.

**Trigger**: `sb-preflight-receipts` A3 fire 2026-05-26T09:24Z (receipt JSON at `active/verification/preflight-receipts-A3-lustrous-cascade-otter-2026-05-26.json`) surfaced FAIL_SPLICE_POINT_DRIFT on Receipt #1. The A3 apply-plan (`reports/lustrous-cascade-otter.md`) and U7 base spec (`reports/wf11-verbatim-ingest-amendment-spec.md`) both assert `Node 10 - Calendar Lookup` as X1's input source — node does not exist in live WF-11 (actual Node 10 is `Node 10 - Copy to Teams Drive`). 12th in-session ADR-0006 asker; new substrate layer (apply-plan-body-vs-live-workflow-node-name); see ADR-0006 Appendix asker #12 for canonical enumeration.

**A3 Tier-3 per-unit gate overlay (additive to the existing "R3 + synthetic-test + Round 5 status" gate; ALL of the following must clear before A3 v2 can fire):**

1. **Operator + Codex /co-validate decision** on which of the **4 candidate X1 input source interpretations** (A/B/C1/C2/D enumerated in `reports/a3-splice-point-drift-codex-disambiguation-package.md` §3) matches U7 §X1 semantic intent. Original 3 interpretations (A/B/C) expanded to 4 (A/B/C1+C2/D) per Codex review Findings 3 + 4 amendments.
2. **Apply-plan `reports/lustrous-cascade-otter.md` v2** with ~6 explicit + 4 indirect line-edits reflecting the chosen splice point. Mutation surface enumerated in Codex package §1.
3. **U7 base spec `reports/wf11-verbatim-ingest-amendment-spec.md` v2** with 5 indirect line-edits for the same drift class. Mutation surface enumerated in Codex package §1.
4. **Re-fired `sb-preflight-receipts` A3** against v2 — expected Receipt #1 verdict flip FAIL_SPLICE_POINT_DRIFT → PASS. New receipt JSON at `active/verification/preflight-receipts-A3-lustrous-cascade-otter-<v2-date>.json`.

**Reachability impact on Wave A apply chain**: A3 was ⛔ BLOCKED on (1)-(4) above PLUS the pre-existing R3/synthetic-test/Round 5 gate. As of the 2026-05-29 post-smoke SoT sync, the A3 chain is closed through fresh `sb-preflight-receipts`, namespace init, R3/X0 source-context revision, clone/full real-Drive validation, live WF-11 apply, and targeted post-apply smoke. A4 (`velvet-harbor-falcon`) no longer inherits an A3 runtime-proof blocker, but it still has its own workshop-history gates, including A1 apply evidence, A4 fire-prep, historical `client_slug` populate-pass, and KI-15 DPP-ADR disposition. A1 + A2 are NOT affected (BQ-DDL slices; independent of WF-11 mutation).

### Amendment 4 (2026-05-28) — Round 5 G-A criterion 2 closure

Round 5 `matched_direct` status flipped from pending to satisfied. Organic Krez fast-path did not pass (`active/verification/round5-organic-krez-check-2026-05-27.json`); repeat induced humanintheloop test passed in WF-11 exec `71889` at `2026-05-27T20:30:05Z` with Node 13 `routingReason="matched_direct"` and BQ row builder `processing_status="ghl_matched"`. Temp `client_folder_registry` row cleanup completed via guarded rollback workflow `JPUUDPUjw2uYILb1` (`active/verification/round5-humanintheloop-cleanup-2026-05-28.json`). This removes Round 5 from the A3/A4 inherited blocker list; it does **not** skip A3 receipt/R3/synthetic-test gates.

**Tracker linkage**: `docs/SingleBrain_DecisionActionTracker.md` row #26; `next_review_date=2026-06-02`.

**ADR-0006 linkage**: Appendix asker #12 (canonical enumeration); §Decision 1 target-existence probe fired correctly at the preflight gate.

### Amendment 5 (2026-05-29) — A3 live apply + targeted post-apply smoke closure

A3 (`lustrous-cascade-otter`) is no longer a pre-apply blocker. The completed evidence chain is:

1. Namespace init/verify PASS: `active/verification/a3-pinecone-namespace-init-2026-05-28-160543.json`.
2. A3 preflight PASS: `active/verification/preflight-receipts-A3-lustrous-cascade-otter-2026-05-28-160750.json`.
3. Clone/full real-Drive validation PASS: `active/verification/lustrous-cascade-otter-full-real-drive-validation-2026-05-28-201800.json`.
4. Live WF-11 structural apply PASS: `active/verification/lustrous-cascade-otter-live-apply-2026-05-28-210136.json` (`operationsApplied=18`, X0-X7 present).
5. Targeted post-apply smoke GREEN: `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`.

The smoke proves an explicitly authorized real-Drive X0-X7 path through BQ, Pinecone, and X7 reconciliation. It does not prove that an organic production meeting has traversed X0-X7; record that later as monitoring evidence, not as the remaining A3 apply blocker. A4 and Hermes production remain governed by their separate gates.

### Amendment 6 (2026-05-29) — A1 evidence recovery + A4 prep boundary

A1 (`brisk-clover-fjord`) remains the current hard blocker for A4 fire. Evidence recovery found no real A1 apply-result receipt and no `brisk-clover-fjord-DDL-apply-*` n8n workflow. The recovery receipt is `active/verification/brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json`.

Recovered A1 facts:

1. A1 has disambiguation evidence: `active/verification/brisk-clover-fjord-disambig-probe-2026-05-25.json`.
2. A1 has full-DDL dryRun/fire-prep evidence: `active/verification/preflight-receipts-brisk-clover-fjord-2026-05-27-fulldll.json`.
3. That dryRun was not a real apply and created no tables.
4. The dryRun blocker (`DEFAULT FALSE` on `conference_doc_reachability_audit.disambiguated`) is corrected in the U9 spec, but no real apply evidence exists yet.

A4 (`velvet-harbor-falcon`) may proceed only as **design prep** until A1 proof exists. The active A4 prep boundary is:

- A4 fire remains blocked until A1 creates or otherwise proves `conference_transcripts_quarantine` + `conference_doc_reachability_audit`.
- Historical `client_slug` population is now an active design gate. Use a standalone populate-pass for existing `caio-engagements` summary vectors; A4 itself must write `client_slug` on new verbatim chunks.
- First-pass populate corpus is ledger-promoted Meet records only (35 ledger rows / fewer distinct conferences), not the full 1235-vector namespace.
- Source `client_slug` from `client_scope_assignments`; Hermes-originated grants must be represented as `hermes_authorization.client_slug` feeding that canonical table.
- No inferred slug from organizer domain, participant email, folder name, or `owning_department`.

**Codex review provenance**: thread `019e63b7-8c2c-7fa2-b128-7840862c54ef` (read-only sandbox; staff-engineer adversarial framing; APPROVE_WITH_CAVEATS verdict with 8 findings — this amendment addresses Finding 7).

This amendment IS a new in-session asker of ADR-0006's drift class (12th, per Appendix enumeration). The parent apply-plan failing to register a child plan's remediation overlay is itself a parent-child-replication drift class instance (mirror of Amendment 1's 9th asker pattern; this is the 12th-asker corrective).

### Amendment 7 (2026-05-29) — A1 real apply shipped

A1 (`brisk-clover-fjord`) is now shipped. Real apply receipt: `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`.

Current A1 facts:

1. Fresh A1 preflight PASS: `active/verification/preflight-receipts-brisk-clover-fjord-2026-05-29-084741.json`.
2. Real apply workflow: `DwQR9QtzA8ILP4PH` (`brisk-clover-fjord-DDL-apply-2026-05-29`), deactivated after fire.
3. Apply execution: `78041`.
4. BigQuery jobs: `job_2IcL_0U9aNYvSMroS0IY6EduZp2l` (`conference_transcripts_quarantine`) and `job_0NSZHyXUaokoNh83OUNkDpOGyCFQ` (`conference_doc_reachability_audit`).
5. Post-apply `tables.get`: HTTP 200 for both, schema/partition/clustering match, `numRows="0"` for both.

A4 (`velvet-harbor-falcon`) is no longer blocked on A1. It remains **prep-only / NO-GO for fire** until A4's own fire-prep receipts, R3/clone validation, historical `client_slug` populate-pass disposition, and KI-15 DPP-ADR disposition are green. Hermes Phase 1 remains NO-GO.

### Amendment 8 (2026-05-30) — A4 preflight ran, query reconciliation failed

A4 clone-only prep has since advanced through R3 validateOnly, inactive clone patching, bounded synthetic fires, no-write synthetic green, cleanup of saved token-bearing executions, and an A4-specific temporary n8n preflight probe.

Receipt: `active/verification/preflight-receipts-A4-velvet-harbor-falcon-2026-05-30-064651.json`.

Current state:

1. BQ `tables.get` and scratch create/insert/count/drop are green.
2. Drive DWD `files.get` under both target subjects is green.
3. OpenAI `text-embedding-3-small` embedding is green.
4. Pinecone namespace `caio-engagements-transcripts` exists, and n8n-managed upsert/fetch/delete/post-delete cleanup is green.
5. Pinecone immediate query reconciliation failed; the synthetic vector was not returned by query after successful upsert/fetch.

A4 remains **prep-only / NO-GO for fire**. The next allowed move is a targeted Pinecone query-reconciliation debug/re-proof. Do not proceed to live A4 apply, final `wf-verbatim-backfill*` creation, cron enablement, populate-pass write, or Hermes Phase 1 production from this amendment.
