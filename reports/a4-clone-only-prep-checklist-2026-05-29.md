# A4 Clone-Only Prep Checklist - 2026-05-29

**Status:** Prep artifact plus clone-baseline validation plus clone-only R3 `validateOnly=true` pass plus bounded temporary clone activation/fires receipts plus inactive clone harness hardening plus no-write synthetic green plus cleanup of prior saved token-bearing executions plus A4-specific temporary preflight probe plus targeted Pinecone query-reconciliation reproof plus Path A historical `client_slug` no-op runtime proof plus bounded A4 fire-prep validation PASS. A4 fire-prep has current live-surface evidence, the prior Pinecone query miss is re-proven green, KI-15 DPP/P0-preempt disposition is resolved by ADR-0010, and the next allowed safe move is docs-only/read-only live-fire decision packet work in `reports/a4-live-fire-apply-decision-packet-2026-06-04.md`. This does not authorize live A4 apply, final workflow creation or activation, BigQuery/Pinecone production writes, Slack mutation, populate-pass, or Hermes production execution.

**Scope:** A4 `velvet-harbor-falcon` / `WF-Verbatim-Backfill` clone-only preparation. The checklist stops before live fire: no final workflow activation, no cron enablement, no production mutation, and no claim that A4 is fire-ready.

**Current verdict:** A4 may continue as docs-only/read-only live-fire decision planning only. A1 `brisk-clover-fjord` is SHIPPED by `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`; R3/clone/no-write/preflight evidence exists; Pinecone query reconciliation is re-proven by `active/verification/a4-pinecone-query-reconciliation-reproof-2026-05-31-20260531070828.json`; KI-15 DPP/P0-preempt disposition is green via `docs/adr/0010-default-to-progress-p0-preempt-discipline.md`; historical `client_slug` Path A runtime proof is PASS by `active/verification/client-slug-populate-pass-runtime-2026-06-04.json`; A4 fire-prep validation is PASS by `active/verification/a4-fire-prep-validation-2026-06-04.json`; A4 live fire remains blocked until separately authorized.

**2026-05-29 clone-baseline validation:** Created inactive n8n validation clone `QL6Ey3GVzywrpwCO` named `velvet-harbor-falcon-A4-clone-validation-20260529-091226`. The clone was never activated and has zero executions. Static workflow validation is green after applying the clone-only Webhook `onError=continueRegularOutput` fix; the final production name pattern `wf-verbatim-backfill*` still has zero matches.

**2026-05-29 R3 validateOnly pass:** A full clone-only operation manifest was dry-run against inactive clone `QL6Ey3GVzywrpwCO` with `validateOnly=true`. Result: `valid=true`, `operationsToApply=42`, no operation applied, clone still inactive, zero executions, and final production name pattern still has zero matches. Receipt: `active/verification/velvet-harbor-falcon-r3-validateonly-2026-05-29-175022.json`.

**2026-05-29 inactive clone patch:** The 42-operation A4 skeleton manifest was applied to inactive validation clone `QL6Ey3GVzywrpwCO`, then 7 warning-fix operations were applied. The patched clone has 20 nodes, `valid=true`, `errorCount=0`, and remains inactive with zero executions. Synthetic fires did not run because `n8n_test_workflow` requires an active workflow, and clone activation remains a separate authorization boundary. Receipt: `active/verification/velvet-harbor-falcon-inactive-clone-patch-2026-05-29-180714.json`.

**2026-05-29 bounded clone synthetic fires:** The operator authorized temporary activation of clone `QL6Ey3GVzywrpwCO`. The clone was activated, fired via webhook for `single`, `batch`, and `reclaim_historical`, then immediately deactivated. Final executions `78405`, `78408`, and `78412` returned HTTP 200 and n8n status `success`, proving webhook reachability, body-mode parsing, SA-JWT mint with `helpers.httpRequest`, three-mode dispatch, explicit `client_scope_assignments` / `hermes_authorization.client_slug` propagation, X0-X7 continuation, S4/S5 terminal continuation, and scrubbed webhook responses. This is runtime-limited evidence only: synthetic transcript hydration produced zero chunks, no real BQ/Pinecone reconciliation was proven, and A4 remains NO-GO. Receipt: `active/verification/velvet-harbor-falcon-synthetic-fires-2026-05-29-190553.json`.

**2026-05-30 inactive clone harness hardening:** Clone `QL6Ey3GVzywrpwCO` was patched while inactive. The hardening adds a no-write fixture-text path for future non-empty chunk production, prevents raw OAuth tokens from flowing in normal item JSON, stores optional minted tokens behind a short `token_ref`, skips BQ/OpenAI/Pinecone calls in `synthetic_fixture=true` + `no_write=true` mode, scrubs response payloads, and keeps success/error execution-data saving disabled. The clone remained inactive and no execution ran. Receipt: `active/verification/velvet-harbor-falcon-clone-harness-hardening-2026-05-30-003315.json`.

**2026-05-30 no-write synthetic green:** The operator separately authorized temporary clone activation for no-write synthetic fires. Before activation, A4-S1 was patched from a BigQuery HTTP node to a Code-node no-write inventory shim for synthetic fixtures, preventing `batch` and `reclaim_historical` from making a BigQuery read during the no-write harness. Clone `QL6Ey3GVzywrpwCO` was activated, fired for `single`, `batch`, and `reclaim_historical`, then deactivated. All three fires returned HTTP 200, `ok=true`, non-empty `chunk_ids`, `green_no_write_fixture`, `token_fields_in_response=false`, and equal fixture counts. No saved execution records were retained for these fires because execution-data saving is disabled. Receipt: `active/verification/velvet-harbor-falcon-no-write-synthetic-fires-2026-05-30-004726.json`.

**2026-05-30 cleanup and fire-prep gate:** The operator authorized sequential cleanup deletion for prior saved execution records `78405`, `78408`, and `78412`. Each record belonged to clone `QL6Ey3GVzywrpwCO`, was deleted via the n8n direct API, and returned HTTP 404 after deletion. Partial A4 fire-prep probes also confirmed the clone is inactive/hardened, WF-11 still has X1-X7, no `wf-verbatim-backfill*` workflow exists, and Pinecone namespace `caio-engagements-transcripts` is reachable. Receipt: `active/verification/velvet-harbor-falcon-cleanup-and-fire-prep-gate-2026-05-30-062517.json`.

**2026-05-30 A4 temporary preflight probe:** The operator authorized one A4-specific temporary n8n probe. The probe workflow was created, activated, fired once, deactivated, and deleted. It proved fresh BQ `tables.get`, BQ scratch create/insert/count/drop, Drive DWD `files.get` under both target subjects, OpenAI embedding, and Pinecone upsert/fetch/delete/post-delete cleanup through the n8n-managed credential. The probe failed because the immediate Pinecone query leg did not return the synthetic vector. Receipt: `active/verification/preflight-receipts-A4-velvet-harbor-falcon-2026-05-30-064651.json`.

**2026-05-31 A4 Pinecone query-reconciliation reproof:** The operator-authorized bounded reproof used a temporary n8n workflow, stopped before live A4 apply, and returned validator `PASS`. It proved synthetic upsert, fetch, immediate unfiltered exact-vector query, 5s delayed query, delete request, and post-delete fetch/query cleanup in namespace `caio-engagements-transcripts` through the n8n-managed credential. Receipt: `active/verification/a4-pinecone-query-reconciliation-reproof-2026-05-31-20260531070828.json`.

## Source Anchors

| Source | Use |
|---|---|
| `docs/SingleBrain_Handoff_2026_05_29_a1_applied.md` | Current A1/A4 gate state and next wake-up boundary |
| `reports/velvet-harbor-falcon.md` | A4 apply-plan body and clone/build procedure |
| `docs/SingleBrain_A4_Backfill_Readiness_2026_05_27.md` | A4 readiness buckets and Bucket-B probe results |
| `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json` | A1 real apply proof |
| `active/verification/velvet-harbor-falcon-clone-validation-2026-05-29-171543.json` | A4 clone-baseline validation receipt |
| `active/verification/velvet-harbor-falcon-r3-validateonly-2026-05-29-175022.json` | A4 clone-only R3 operation-manifest validateOnly receipt |
| `active/verification/velvet-harbor-falcon-inactive-clone-patch-2026-05-29-180714.json` | A4 inactive clone patch receipt and synthetic-fire activation blocker |
| `active/verification/velvet-harbor-falcon-synthetic-fires-2026-05-29-190553.json` | A4 bounded temporary clone activation/fires receipt |
| `active/verification/velvet-harbor-falcon-clone-harness-hardening-2026-05-30-003315.json` | A4 inactive clone harness hardening receipt |
| `active/verification/velvet-harbor-falcon-no-write-synthetic-fires-2026-05-30-004726.json` | A4 no-write synthetic green receipt |
| `active/verification/velvet-harbor-falcon-cleanup-and-fire-prep-gate-2026-05-30-062517.json` | Cleanup deletion proof plus partial A4 fire-prep/design-gate receipt |
| `active/verification/preflight-receipts-A4-velvet-harbor-falcon-2026-05-30-064651.json` | A4 temporary n8n preflight probe receipt; failed only on Pinecone immediate query reconciliation |
| `active/verification/a4-pinecone-query-reconciliation-reproof-2026-05-31-20260531070828.json` | A4 targeted Pinecone query-reconciliation reproof; validator PASS |
| `docs/SingleBrain_DecisionActionTracker.md` row #28 | Historical `client_slug` populate-pass gate and A4 fire-prep boundary |
| `active/verification/client-slug-populate-pass-runtime-2026-06-04.json` | Path A no-op populate-pass runtime proof PASS |
| `reports/a4-fire-prep-validation-boundary-2026-06-04.md` | Completed bounded A4 fire-prep validation packet |
| `reports/safe-remaining-boundaries-standing-approval-2026-06-04.md` | Standing approval for docs-only/read-only safe boundary work |
| `reports/a4-live-fire-apply-decision-packet-2026-06-04.md` | Draft live fire/apply decision packet; execution not authorized |
| `reports/client-slug-populate-pass-historical-k2-spec.md` | Standalone populate-pass design boundary |
| `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json` | Populate-pass fixture contract |

## Hard Stop Lines

- Do not reactivate or test-fire an A4 clone again without a separate explicit authorization.
- Do not enable a Schedule Trigger or cron path.
- Do not cross the no live A4 fire boundary from this checklist.
- Do not run `sb-preflight-receipts` as proof of A4 fire-readiness until A4's own fire-prep authorization exists.
- Do not write BQ rows, Pinecone records, Drive ACL/content changes, Slack messages, or Hermes launch evidence.
- Do not claim Hermes historical K2 reads are ready from the Path A no-op populate-pass receipt alone; Hermes Phase 1 still needs downstream K2 allowed/denied launch evidence.
- Do not infer `client_slug` from organizer domain, participant email, folder name, or `owning_department`.

## Clone-Only Prep Checklist

### 1. Reconfirm Gate State

- [x] Read the latest `docs/SingleBrain_Handoff_*.md`; current latest is `docs/SingleBrain_Handoff_2026_05_29_a1_applied.md`.
- [x] Confirm A1 has real apply-result proof: `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`.
- [x] Confirm A2 shipped evidence still exists: `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json`.
- [x] Confirm A3 live/smoke evidence still exists: `active/verification/lustrous-cascade-otter-live-apply-2026-05-28-210136.json` and `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`.
- [x] Confirm Tracker row #28 still treats the populate-pass as an active A4 design gate.

### 2. Define Clone Baseline, But Do Not Fire

- [x] Identify the source scaffold as n8n workflow `9HBb8qpLat1hdVnL` (`P2-DDL-Apply`, inactive).
- [x] Identify the intended final clone name pattern: `wf-verbatim-backfill-YYYY-MM-DD`. The 2026-05-29 validation clone deliberately does not use this final pattern, so future target-existence probes remain clean.
- [ ] Require source scaffold invariants before any future clone:
  - [x] 3-node scaffold shape remains unchanged.
  - [x] BigQuery scope remains present.
  - [x] Drive scope addition is explicitly accounted for in the clone-only R3 token/setup node.
  - [x] SA email remains `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`.
  - [x] Project/dataset remain `high-bee-492616-f4.single_brain_audit`.
- [x] Validation clone `QL6Ey3GVzywrpwCO` exists and is inactive after the bounded synthetic fires.
- [x] Clone-only static validation passes after applying Webhook `onError=continueRegularOutput`; remaining warnings are recorded in the receipt and are not fire-readiness proof.
- [x] Inactive validation clone has been patched with the 20-node A4 skeleton and warning fixes; it remains inactive with zero executions.
- [x] Inactive validation clone has been hardened for no-write fixture-text synthetic fires without raw token propagation in normal item JSON.
- [x] Clone-only no-write synthetic fires have run green for `single`, `batch`, and `reclaim_historical`; clone ended inactive.
- [x] Prior token-bearing saved execution records `78405`, `78408`, and `78412` were deleted after separate authorization; each now returns 404.
- [x] Future live-capable session may create an inactive clone only after A1 proof exists or the operator explicitly authorizes clone-only prep.
- [x] If a clone is ever created, capture a clone-baseline receipt before patching and keep the clone inactive.

### 3. Build Payload Locally Only

- [x] Source X0-X7 patterns from live WF-11 post-A3 state, not stale U7 prose.
- [x] Keep the planned A4 workflow modes explicit: `single`, `batch`, and `reclaim_historical`.
- [x] Document terminal return contracts for each mode before any patch payload is considered apply-ready.
- [x] Keep S4 Hermes resolver-map behavior graceful-degradable if U10 has not shipped.
- [x] Keep S5 reconciliation receipts scoped to `active/verification/reclaim-receipts/`.
- [x] Keep P0-PREEMPT semantics exact: quarantine rows with `days_until_ttl < 7` and `error_class NOT IN ('counsel_review_pending','operator_flagged_non_us','drive_404')`.
- [ ] Keep LU3 Drive quota and shared quota-coordinator constraints explicit before any future Drive-heavy clone validation.
- [x] Do not write the payload to a live workflow in this docs-only phase.

R3 validateOnly receipt: `active/verification/velvet-harbor-falcon-r3-validateonly-2026-05-29-175022.json`. Inactive clone patch receipt: `active/verification/velvet-harbor-falcon-inactive-clone-patch-2026-05-29-180714.json`. Bounded synthetic-fire receipt: `active/verification/velvet-harbor-falcon-synthetic-fires-2026-05-29-190553.json`. Harness-hardening receipt: `active/verification/velvet-harbor-falcon-clone-harness-hardening-2026-05-30-003315.json`. No-write synthetic green receipt: `active/verification/velvet-harbor-falcon-no-write-synthetic-fires-2026-05-30-004726.json`. Cleanup/fire-prep gate receipt: `active/verification/velvet-harbor-falcon-cleanup-and-fire-prep-gate-2026-05-30-062517.json`. A4 temporary preflight receipt: `active/verification/preflight-receipts-A4-velvet-harbor-falcon-2026-05-30-064651.json`. Pinecone query reproof receipt: `active/verification/a4-pinecone-query-reconciliation-reproof-2026-05-31-20260531070828.json`. The 2026-05-29 synthetic fires prove runtime mode routing and credential/token-mint viability, but they do not prove real Drive transcript hydration, BQ writes, Pinecone writes, or X7 count reconciliation. The 2026-05-30 no-write fires prove non-empty chunk production and scrubbed green fixture reconciliation across all three modes without BQ/Pinecone/OpenAI writes; they still do not prove real Drive hydration or real substrate reconciliation. The 2026-05-30 A4 preflight proves BQ scratch writes, Drive DWD file reachability, OpenAI embedding, and Pinecone upsert/fetch/delete cleanup. The 2026-05-31 reproof proves Pinecone immediate and delayed exact-vector query reconciliation for the synthetic vector, but does not prove full A4 fire-readiness.

### 4. Validate Design Inputs

- [x] A1 target tables must be proven before A4 fire-prep:
  - [x] `conference_transcripts_quarantine`
  - [x] `conference_doc_reachability_audit`
- [x] A2 target table must remain present:
  - [x] `conference_transcripts`
- [ ] A3 target workflow must show live X0-X7 source-context and ingest nodes in WF-11.
- [x] A3 target workflow shows live X1-X7 ingest nodes in WF-11 via n8n direct API (`xNodeCount=7`).
- [x] Pinecone namespace `caio-engagements-transcripts` is reachable by namespace GET.
- [x] Pinecone query reconciliation re-proven through the n8n-managed credential; the 2026-05-31 A4 reproof passed upsert/fetch/immediate-query/delayed-query/delete/post-delete.
- [ ] `verbatim-pivot-seed.json` remains the A4 seed fixture unless a newer fixture is explicitly promoted.
- [ ] Historical reclaim scope remains ledger-promoted Meet records only: `processing_status='promoted' AND recording_file_id IS NOT NULL`.

### 5. Populate-Pass Boundary

- [ ] Treat historical `client_slug` repair as standalone, not hidden inside A4.
- [ ] First-pass corpus remains ledger-promoted Meet records only: 35 ledger rows / fewer distinct conferences, unless newer receipts supersede this count.
- [ ] Full 1235-vector `caio-engagements` namespace remains out of first-pass scope until a separate source-of-truth decision lands.
- [ ] `client_scope_assignments` remains the only write source of truth.
- [ ] Hermes-origin grants must flow through `hermes_authorization.client_slug` into `client_scope_assignments.assignment_source='hermes_authorization'`.
- [ ] Records without exactly one active assignment must skip into a receipt bucket.
- [ ] Required future evidence: `active/verification/*client-slug-populate-pass*.json` plus K2 allowed/denied fixture verification.

### 6. Fire-Prep Receipts Deferred

These Bucket-C fire-prep receipts are listed for future sequencing only. They are not to be run as A4 apply authorization from this clone-only pass.

- [x] A4 `sb-preflight-receipts`-style temporary probe ran and failed; it is evidence, not authorization.
- [x] Target-existence probe receipt for A4 BQ, Pinecone, WF-11, and clone-name surfaces. Fresh BQ tables.get, BQ scratch insert/drop, Drive DWD, OpenAI embedding, and Pinecone upsert/fetch/delete/post-delete were proven; a follow-up targeted reproof proved Pinecone query reconciliation.
- [x] Clone-only R3 `validate_node` / `tools_documentation` / `validateOnly=true` pass for the operation-manifest skeleton.
- [x] Inactive clone patch applied and post-patch workflow validation returned `valid=true`, `errorCount=0`.
- [x] Inactive clone harness hardening applied and post-patch workflow validation returned `valid=true`, `errorCount=0`.
- [x] Clone-baseline validation receipt proving scaffold clone baseline and validation-clone guardrail shape.
- [x] Three synthetic mode fires: `single`, `batch`, `reclaim_historical` ran under separately authorized temporary clone activation, then the clone was deactivated. Result is runtime-limited, not reconciliation-green.
- [x] Full-green clone fire harness: no-write fixture-text bypass with non-empty chunk production ran under separately authorized temporary clone activation; clone ended inactive, and no BQ/Pinecone/OpenAI writes occurred.
- [ ] One real single-conference fire only after explicit live authorization.
- [ ] Post-apply receipts and reconciliation files.

## Exit Criteria For This Checklist

This prep artifact is complete when:

- [x] The A4 stop line is explicit: clone/design prep only, no live fire.
- [x] A1 is no longer named as the current hard upstream gate.
- [x] Historical `client_slug` populate-pass is separated from A4 reclaim.
- [x] Future clone-only steps are listed without authorizing additional activation or test fire.
- [x] Future fire-prep receipts are enumerated but deferred.
- [x] Clone-only R3 validateOnly evidence is recorded without claiming runtime fire-readiness.
- [x] Bounded synthetic-fire evidence is recorded without claiming A4 fire-readiness.
- [x] Inactive clone harness hardening is recorded without claiming runtime fire-readiness.
- [x] No-write synthetic green evidence is recorded without claiming live A4 fire-readiness.
- [x] Cleanup deletion of prior token-bearing saved executions is recorded without claiming A4 fire-readiness.

## Validation

Minimum validation for this file:

- [x] File exists at `reports/a4-clone-only-prep-checklist-2026-05-29.md`.
- [x] File contains `Status: Prep artifact plus clone-baseline validation plus clone-only R3`.
- [x] File contains the no-reactivation-without-separate-authorization stop line.
- [x] File contains the A1 shipped statement.
- [x] File contains the historical `client_slug` populate-pass boundary.
- [x] File does not contain commands that activate, trigger, mutate, deploy, or run live A4 workflows.

## Next Allowed Move

Next allowed move: proceed with docs-only/read-only A4 live fire/apply packet work under `reports/safe-remaining-boundaries-standing-approval-2026-06-04.md`, then loop back for exact operator authorization before A4-L1 final workflow build/inactive validation or any later live boundary. KI-15 DPP/P0-preempt disposition is closed by ADR-0010, Path A historical `client_slug` runtime proof is PASS as a zero-write no-op, and A4 fire-prep validation is PASS. Stop before live A4 apply, final `wf-verbatim-backfill*` creation, cron enablement, real conference ingest, or historical `client_slug` populate-pass writes unless the operator separately authorizes that boundary.
