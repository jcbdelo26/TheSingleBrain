# SingleBrain Handoff 2026-06-02 - BQ Auth And Authz Table Alignment

**Supersedes:** [docs/SingleBrain_Handoff_2026_06_02_supermemory_openai_agents_setup.md](SingleBrain_Handoff_2026_06_02_supermemory_openai_agents_setup.md)
**Session window:** 2026-06-02 18:40 -> 19:45 Asia/Shanghai
**Branch:** `feature/wf-11-meet-recording-sync`; workspace remains dirty with pre-existing unrelated WF-11/A4/doc/receipt changes
**Operator:** josh
**Outcome:** BigQuery auth/count probing is no longer the A4/Hermes blocker; the live blocker is missing canonical authz tables (`client_scope_assignments` and Hermes auth surface), and current SoT docs now distinguish BigQuery project `high-bee-492616-f4.single_brain_audit` from Pinecone namespace `caio-engagements`.

## Read First

1. `active/verification/client-slug-populate-pass-no-write-preview-2026-06-02-20260602190500.json` - latest read-only populate-pass preview; proves counts and records the remaining table-missing blocker.
2. `active/verification/bq-readonly-sa-jwt-helper-smoke-2026-06-02-184428.json` - bounded pre-existing SA-JWT read-only helper smoke, workflow `HCzIDsDc6gW9Q2AK`, execution `95061`.
3. `docs/SingleBrain_DecisionActionTracker.md` row #28 - current enforcement row for historical `client_slug` populate-pass; now updated with the 2026-06-02 preview result.
4. `reports/velvet-harbor-falcon.md` - A4 plan state; still prep-only / NO-GO, with the minimum critical path updated.
5. `reports/client-scope-assignments-substrate-primitive.md`, `reports/pinecone-k2-client-contract.md`, and `reports/hermes-citation-surface-migration-spec.md` - current authz-table identifier and ownership contract.
6. `reports/INDEX.md` - rosetta entries for A4 and the historical populate-pass gate.

## One-Line Summary

The operator refreshed BigQuery auth and authorized a bounded read-only SA-JWT helper smoke; no production write, DDL, Pinecone mutation, Drive mutation, Slack mutation, n8n workflow mutation, or Hermes production retrieval occurred. The no-write preview now proves the first-pass corpus size and target-vector `client_slug` absence, but remains `BLOCKED` because `high-bee-492616-f4.single_brain_audit.client_scope_assignments` and `high-bee-492616-f4.single_brain_audit.hermes_authorization` are missing. Current SoT docs were aligned so future sessions do not treat `caio-engagements` as a BigQuery project. Next session should resolve/apply the canonical authz-table path before any populate-pass write proof or A4 fire-prep claim.

## Session Work

### BigQuery Auth And Read-Only Preview

- **Status:** COMPLETE for read-only probing; BLOCKED for populate-pass readiness.
- **Artifact path:** `active/verification/client-slug-populate-pass-no-write-preview-2026-06-02-20260602190500.json`.
- **Evidence:** receipt verdict `overall_verdict="BLOCKED"`; candidate count 35 ledger rows / 18 distinct conferences; 32 fetched target vectors all missing `client_slug`; 3 ledger refs excluded against one missing duplicated target ID.
- **Notes:**
  - Interactive BigQuery auth passed, including `bq SELECT 1`.
  - Pinecone reads were bounded to describe stats plus fetch of 35 ledger-derived IDs.
  - Missing tables are a hard blocker, not a reason to infer or synthesize slugs.
  - Write-authorized proof remains explicitly unauthorized.

### Bounded SA-JWT Helper Smoke

- **Status:** COMPLETE.
- **Artifact path:** `active/verification/bq-readonly-sa-jwt-helper-smoke-2026-06-02-184428.json`.
- **Evidence:** pre-existing workflow `HCzIDsDc6gW9Q2AK`, execution `95061`, BigQuery readonly scope, fixed Gould lookup only, overall pass.
- **Notes:**
  - Workflow was not edited, created, or deleted.
  - Query surface was hardcoded/parameterized, not arbitrary SQL.
  - This proved the helper path health only; it did not authorize client-slug writes.

### Source-Of-Truth Identifier Alignment

- **Status:** COMPLETE.
- **Artifact paths:** `CONTEXT.md`; `docs/SingleBrain_DecisionActionTracker.md`; `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md`; `docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md`; `docs/SingleBrain_Substrate_Charter_v0.md`; `docs/SingleBrain_SOP_Deviations.md`; `reports/we-want-to-plan-modular-lollipop.md`; `reports/wf-verbatim-backfill-workflow-spec.md`; `reports/client-scope-assignments-substrate-primitive.md`; `reports/pinecone-k2-client-contract.md`; `reports/hermes-citation-surface-migration-spec.md`; `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`; `reports/INDEX.md`; `reports/velvet-harbor-falcon.md`.
- **Evidence:** `rg "caio-engagements\\.(conference_transcripts|client_scope_assignments|conference_doc_reachability_audit|pinecone_query_audit|hermes|dsar|conference_ledger|client_folder_registry)" docs reports PLAN.md CONTEXT.md CLAUDE.md README.md` now leaves only historical/intentional references in old handoffs, historical agent output, and correction notes.
- **Notes:**
  - Single Brain-owned BigQuery tables now point to `high-bee-492616-f4.single_brain_audit`.
  - `caio-engagements` remains valid only where named as a Pinecone namespace.
  - Hermes authorization/resolver tables are documented as apply-owner/TBD for final dataset placement; `single_brain_audit` is a candidate, not a silent decision.
  - Phantom `@caio-engagements.iam.gserviceaccount.com` service-account strings were replaced in the K2 contract with explicit placeholders and a warning not to use the nonexistent project.

## Current State Dashboard

| Surface | Status | Evidence / detail |
|---|---|---|
| BigQuery interactive auth | GREEN for reads | `client-slug-populate-pass-no-write-preview-2026-06-02-20260602190500.json` records `bq_select_1` pass |
| SA-JWT read-only helper | GREEN for bounded smoke | `bq-readonly-sa-jwt-helper-smoke-2026-06-02-184428.json`, execution `95061` |
| A1 `brisk-clover-fjord` | SHIPPED | real apply receipt `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`; remains satisfied |
| Historical populate-pass no-write preview | BLOCKED | Counts proven, but canonical assignment/auth tables are missing |
| `client_scope_assignments` | MISSING IN LIVE BQ | `bq show high-bee-492616-f4:single_brain_audit.client_scope_assignments` returned NOT_FOUND in receipt |
| `hermes_authorization` | MISSING / PLACEMENT TBD | `single_brain_audit.hermes_authorization` returned NOT_FOUND; HITL OPS apply-owner must confirm placement |
| A4 `velvet-harbor-falcon` | PREP-ONLY / NO-GO | Needs authz table path + populate-pass runtime disposition + explicit fire authorization |
| Hermes Phase 1 | NO-GO | Historical K2 retrieval cannot be green without populate-pass and authz table contract |
| Physical BQ identifiers in current SoT | ALIGNED | Current active docs use `high-bee-492616-f4.single_brain_audit`; historical files left as historical |

## Live / Production State

| Workflow / Service | ID | Status | Last verified |
|---|---|---|---|
| n8n read-only helper | `HCzIDsDc6gW9Q2AK` | Fired once, pre-existing, no workflow mutation | 2026-06-02 18:44 Asia/Shanghai |
| BigQuery project/dataset | `high-bee-492616-f4.single_brain_audit` | Read-only candidate counts passed; no DDL/DML | 2026-06-02 19:05 Asia/Shanghai |
| Pinecone index | `single-brain-lh4jbbu` / namespace `caio-engagements` | Read-only stats/fetch only; no writes | 2026-06-02 19:05 Asia/Shanghai |
| A4 workflow | `wf-verbatim-backfill*` | No live apply authorized in this session | 2026-06-02 handoff |
| Hermes production retrieval | N/A | Not touched / still blocked | 2026-06-02 handoff |

No BigQuery DDL/DML, Pinecone upsert/update/delete, Drive mutation, Slack mutation, n8n workflow mutation, or Hermes production retrieval occurred.

## Next Session Should Focus On

1. Resolve the U16 live-table path for `client_scope_assignments`. Acceptance: either a reviewed/gated DDL apply plan exists, or a live receipt proves `high-bee-492616-f4.single_brain_audit.client_scope_assignments` exists with the U16 schema.
2. Resolve Hermes auth-table ownership and dataset placement with HITL OPS. Acceptance: `hermes_authorization` placement, IAM boundary, retention, and `client_slug` migration path are recorded before any DDL fires.
3. Re-run the historical `client_slug` no-write preview only after the canonical tables exist. Acceptance: new receipt computes assignment-derived skip buckets without inferred slug sources and still records zero writes.
4. Run `python scripts/sb_a4_gate_evaluator.py --root .` after the above receipts. Acceptance: A4/Hermes gates report the next precise blocker rather than `CLIENT_SLUG_POPULATE_PASS:NO-GO` from missing evidence.
5. Do not authorize a Pinecone metadata write proof until the no-write preview has a PASS or a narrowly explained non-table blocker disposition.

## Human Attention

- Josh: decide whether Single Brain owns immediate U16 DDL application for `client_scope_assignments`; estimated 10-20 minutes for authorization after plan review.
- Josh + HITL OPS apply-owner: decide `hermes_authorization` dataset/IAM ownership; estimated 15-30 minutes because this crosses repo/runtime responsibility.
- Josh: separate explicit authorization is still required for any write-authorized historical `client_slug` proof; do not infer it from this read-only session.

## Session-End State

Engineering: read-only probes and identifier docs are aligned; no production writes occurred.
Governance: Pre-build Gate stays PASS for U16/populate-pass, but apply is still gate-bound.
Compliance: no inferred authz fact was used; missing authz tables fail closed.
Security: bounded SA-JWT helper path was explicitly scoped read-only and pre-existing.
Readiness: A4/Hermes remain NO-GO until canonical authz tables exist and populate-pass skip buckets are proven.

## Next Wake-Up Action

Read `active/verification/client-slug-populate-pass-no-write-preview-2026-06-02-20260602190500.json`, then inspect `docs/SingleBrain_DecisionActionTracker.md` row #28 and decide the gated apply/ownership path for `client_scope_assignments` plus `hermes_authorization`.
