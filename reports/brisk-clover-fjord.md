# Apply-Plan #1 — BQ DDL: `conference_transcripts_quarantine` + `conference_doc_reachability_audit`

**Slug**: `brisk-clover-fjord` (apply-plan series #1 of 3 for verbatim-substrate-pivot Wave A apply)
**Status**: SHIPPED (2026-05-29) — real A1 DDL apply PASS; receipt `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`
**Branch**: `feature/wf-11-meet-recording-sync`
**Authorization**: SOP Deviation #11 (verbatim-pivot, 2026-05-24) + ADR-0002 (substrate owns verbatim, Drive ephemeral)
**Sibling apply-plans**: TBD slug — U7 X1-X7 splice into WF-11; TBD slug — U9 backfill workflow build
**Codex review provenance**: `mcp__validate-plans-and-brainstorm-ideas__codex` thread `019e5fb3-7dc9-7d43-8153-749dd5ded7b1` (2026-05-25 23:10 GMT+8)

---

## §0 — One-line summary

Apply two additive BQ DDLs (`conference_transcripts_quarantine` + `conference_doc_reachability_audit`) into **`high-bee-492616-f4.single_brain_audit`** (substrate-truth dataset per P2-DDL-Apply scaffold body, MEMORY `feedback_sa_jwt_oneshot_workflow_pattern.md`) via SA-JWT one-shot workflow pattern. Lowest-blast-radius slice of the Wave A apply sequence at the runtime-behavior layer (nonzero blast at BQ control-plane and n8n workflow-artifact layers — see §6). Both tables are **net-new + additive**; no schema mutations to existing tables; no row writes during apply.

---

## §1 — Scope

### In-scope

- **DDL-1**: `high-bee-492616-f4.single_brain_audit.conference_transcripts_quarantine` — schema per [reports/conference-transcripts-bq-pinecone-schema.md lines 335–356](conference-transcripts-bq-pinecone-schema.md) (canonical DDL with types/modes/partitioning/clustering). U9 spec §4 names only 4 columns + enum — informational supplement, not the apply source. **Schema-spec drift note**: the canonical DDL source itself uses unqualified `caio-engagements.<table>` identifier; this apply-plan reconciles by qualifying to `single_brain_audit` at apply time and a separate-commit substrate-correction lands against the schema spec (7th in-session asker of ADR-0006 drift class).
- **DDL-2**: `high-bee-492616-f4.single_brain_audit.conference_doc_reachability_audit` — schema per [reports/wf-verbatim-backfill-workflow-spec.md §9 lines 199–218](wf-verbatim-backfill-workflow-spec.md) (Reachability State Machine section, U9 spec). If schema-spec coverage for this table is similarly thin to U9 §4, Step 2 must reconcile at clone-and-patch time before apply (KI-3 below).
- Apply mechanism: SA-JWT one-shot workflow pattern, cloning scaffold `9HBb8qpLat1hdVnL` (P2-DDL-Apply, 3 nodes, INACTIVE — verified 2026-05-25 23:18 GMT+8 via `n8n_get_workflow`). Scaffold body confirms `PROJECT_ID='high-bee-492616-f4'`, `DATASET_ID='single_brain_audit'`, `SA_EMAIL='n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com'`, BQ scope `https://www.googleapis.com/auth/bigquery`.
- Pre-apply receipts: `sb-preflight-receipts` skill fires against `verbatim-pivot-seed.json` fixture (path `active/verification/fixtures/verbatim-pivot-seed.json`, committed `9000c4b` 2026-05-24)
- Post-apply receipts: `tables.get` REST call per table — schema field-by-field + `numRows: "0"` (canonical evidence per L3 fix)

### Out-of-scope (deferred to apply-plans #2 and #3)

- U7 X1-X7 splice into WF-11 (apply-plan #2 — additive nodes; depends on `conference_transcripts` table + `client_scope_assignments` table already-applied 2026-05-24 per Tracker #21)
- U9 backfill workflow build (apply-plan #3 — clones SA-JWT scaffold + X1-X7 substrate nodes; depends on apply-plan #1 [tables exist] + apply-plan #2 [X1-X7 nodes exist])
- Cron-frequency adjustment for HYBRID load-balancing (out-of-scope per U9 spec §13 — "DPP discipline" stub-flagged pending substrate decision per commit `28bf627`)

---

## §2 — Apply prerequisites

Each row below MUST be satisfied at fire-time. Apply does NOT fire if any row is `⛔ BLOCKED`. **Per H2 fix**: rows expanded to cover BQ/IAM/quota pre-checks that the prior v1 missed.

| # | Prerequisite | State at draft v2 (2026-05-25 23:30 GMT+8) | Source-of-truth |
|---|---|---|---|
| 1 | U7 spec landed (informational context dependency for apply-plan #2, NOT a fire-blocker for DDL #1) | ✅ commit `7fdcf52` | [reports/wf11-verbatim-ingest-amendment-spec.md](wf11-verbatim-ingest-amendment-spec.md) (per M3 fix: marked informational) |
| 2 | U9 spec landed (substrate-corrected) | ✅ commit `28bf627` | [reports/wf-verbatim-backfill-workflow-spec.md](wf-verbatim-backfill-workflow-spec.md) |
| 3 | C5 verification fixture exists | ✅ commit `9000c4b` (2026-05-24) | `active/verification/fixtures/verbatim-pivot-seed.json` |
| 4 | ADR-0002 ratified | ✅ commit `0c46ece` (2026-05-24) | [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) |
| 5 | SOP Deviation #11 logged | ✅ commit `02bf671` (2026-05-24) | [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11 |
| 6 | Counsel deferred-release sign-off | ✅ SATISFIED (2026-05-26) — CAIO Council oral State A pure approve; dual-surface archival at `docs/SingleBrain_SOP_Deviations.md` §11 § Counsel response (commit `d640407`) + `docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md` (commit `2a463d4`); parent apply-plan H2 flipped at commit `624168d`. **Per L1 fix retained**: row remains a per-slice policy fire gate (not redundant with parent H2) because `brisk-clover-fjord` is independently executable. **11th in-session ADR-0006 asker**: this row was stale post-parent-flip until synced at 2026-05-26 ~15:25 GMT+8 — drift class observed at the child-apply-plan-row layer (gate-state replication across parent + child documents). | [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md) reviewed via oral-on-call modality (no signed PDF); see ADR-0007 § "What's load-bearing about the oral-on-call modality" for modality rationale. |
| 7 | `/batch` Phase 2 operator OK | ⛔ GATE OPEN | Carry-forward from Night 3 handoff Current State Dashboard |
| 8 | `sb-preflight-receipts` skill fires against fixture and returns 9/9 PASS | ⏳ TO RUN at fire-prep | [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md) |
| 9 | Apply scaffold workflow `9HBb8qpLat1hdVnL` exists + INACTIVE + last-known-good shape unchanged | ✅ probed 2026-05-25 23:18 GMT+8 — full body matches MEMORY `feedback_sa_jwt_oneshot_workflow_pattern.md`. Re-probe at fire-prep (KI-4 invariants below) | n8n MCP |
| 10 | Tracker row #18 (Drive ingest deferred, next-review 2026-05-26) reviewed | ⏳ TUESDAY AM | [docs/SingleBrain_DecisionActionTracker.md](../docs/SingleBrain_DecisionActionTracker.md) row #18 |
| 11 | **BQ target dataset `high-bee-492616-f4.single_brain_audit` exists + location recorded** (per H2 fix #1) | ⏳ TO VERIFY at fire-prep via `datasets.get` REST | BQ Setup Guide §1 documents creation; live `tables.list` confirms hosting `conference_ledger` |
| 12 | **SA-JWT mint succeeds for BigQuery scope** (per H2 fix #2) | ⏳ TO RUN at fire-prep via 1-node smoke test against scaffold's exact JWT-builder pattern | Scaffold body lines 11-30 |
| 13 | **SA IAM supports `bigquery.jobs.create`, `bigquery.tables.get`, `bigquery.tables.list`, `bigquery.tables.create`, `bigquery.tables.delete` at `high-bee-492616-f4.single_brain_audit`** (per H2 fix #3) | ⏳ TO VERIFY at fire-prep via `iam.testIamPermissions` REST call | SA IAM doc per CLAUDE.md DWD granted-scope list (note: BQ uses SA-IAM not DWD per CLAUDE.md vocabulary) |
| 14 | **BQ jobs quota / billing state green** (per H2 fix #4) | ⏳ TO VERIFY at fire-prep via `projects.locations.regions.quotas.list` OR billing console | CLAUDE.md note: "BigQuery sandbox tier blocks streaming entirely; verify the GCP project has billing linked (standard tier)" — applies to apply-plan #2/#3 streaming writes but billing-state probe is cheap |

> **SUPERSEDED 2026-05-29 — see `## §2b`:** All prerequisite-gate rows above were satisfied before the real A1 fire (fresh preflight `active/verification/preflight-receipts-brisk-clover-fjord-2026-05-29-084741.json` PASS, exec `78035`; `/batch` Phase 2 S1 satisfied for Wave A per MEMORY `project_a2_governance_gates_closed_2026_05_27`). The ⛔/⏳ markers in this table are the *pre-fire* state, retained for audit lineage. A1 is **SHIPPED** — read `## §2b` for the apply result.

**[Pre-fire gate, now satisfied]** Apply did NOT fire until row 7 flipped to ✅ AND rows 8 + 10 + 11 + 12 + 13 + 14 were verified. (Row 6 flipped to ✅ on 2026-05-26 per dual-surface archival above. Row 9 was ✅ at draft v2.) All were satisfied at the 2026-05-29 fire-prep.

---

## §2a — 2026-05-29 A1 evidence recovery

Evidence recovery receipt: `active/verification/brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json`.

Recovered state:

- No real A1 apply-result receipt exists under `active/verification/`.
- n8n workflow inventory contains `brisk-clover-fjord-disambig-probe-2026-05-25` and `brisk-clover-fjord-DDL-sandbox-2026-05-27 (validateOnly dryRun, one-shot)`, both inactive.
- n8n workflow inventory does **not** contain a `brisk-clover-fjord-DDL-apply-*` workflow.
- The 2026-05-27 full-DDL fire-prep receipt blocked on `DEFAULT FALSE` in `conference_doc_reachability_audit`; the U9 source now carries the corrected `disambiguated BOOL NOT NULL` line with application-side defaulting documented.

Historical disposition at recovery time: A1 was not shipped and could not satisfy A4. The required next action was a fresh, explicitly authorized real apply or equivalent live BigQuery proof for `conference_transcripts_quarantine` and `conference_doc_reachability_audit`.

## §2b — 2026-05-29 A1 real apply result

Real apply receipt: `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`.

Fresh preflight receipt: `active/verification/preflight-receipts-brisk-clover-fjord-2026-05-29-084741.json`.

Applied state:

- n8n one-shot workflow `DwQR9QtzA8ILP4PH` (`brisk-clover-fjord-DDL-apply-2026-05-29`) executed preflight as exec `78035` and real apply as exec `78041`.
- `conference_transcripts_quarantine` was created by BigQuery job `job_2IcL_0U9aNYvSMroS0IY6EduZp2l`.
- `conference_doc_reachability_audit` was created by BigQuery job `job_0NSZHyXUaokoNh83OUNkDpOGyCFQ`.
- Post-apply `tables.get` returned HTTP 200 for both target tables.
- Both target tables have `numRows="0"`.
- Both target tables match canonical schema, partitioning, and clustering.
- The one-shot workflow clone was deactivated after fire.

Disposition: A1 is shipped. A4 is no longer blocked on A1, but A4 remains NO-GO for live fire until its own fire-prep receipts, R3/clone validation, historical `client_slug` populate-pass disposition, and KI-15 DPP-ADR disposition are green.

---

## §3 — Apply procedure (sequential; **fail closed**, per H4 fix)

### Step 1 — Pre-flight receipts (skill: `sb-preflight-receipts`)

Run the 9-receipt JSON audit against `verbatim-pivot-seed.json` fixture. Emits `active/verification/preflight-receipts-brisk-clover-fjord-YYYY-MM-DD.json`. Halt if any receipt RED.

Per MEMORY `feedback_live_surface_receipts.md`: review chains catch ZERO of the root causes that live-surface receipts catch. Skill is mandatory not optional.

### Step 1a — **ADR-0006 self-apply: target tables existence probe (per C3 fix)**

For each of the 2 target tables, run `tables.get` REST call. Expected result: **404/notFound** (table does not yet exist). Disposition:

- **404 both tables** → proceed to Step 2.
- **200 with exact schema match** (table already exists with correct shape) → mark `already-applied` for that table, skip its CREATE in Step 5, but continue with the other.
- **200 with non-matching schema** → **HALT**. Do NOT drop or mutate. Surface schema diff to operator; resolution requires explicit operator decision (likely: investigate why a non-spec'd table exists with that name).

Capture probe results into `active/verification/preflight-tables-get-brisk-clover-fjord-YYYY-MM-DD.json`.

### Step 2 — Clone SA-JWT scaffold (read-only diff against last-known-good first; **per C4 fix: build patch payload BEFORE validation, NOT after**)

1. Clone workflow `9HBb8qpLat1hdVnL` via n8n MCP. Rename clone: `brisk-clover-fjord-DDL-apply-YYYY-MM-DD`. Do NOT activate.
2. **`n8n_get_workflow` clone (full mode) BEFORE any patch.** Confirm 3 nodes (Webhook + Code + Respond), connections-graph identical to scaffold, jsCode body == scaffold body byte-for-byte. This is the last-known-good snapshot.
3. **KI-4 invariants check (per H1 fix)** — confirm in the Code node jsCode:
   - SA PEM vars: `$vars.SA_PEM_B64_1`, `$vars.SA_PEM_B64_2`, `$vars.SA_PEM_B64_3`
   - BigQuery scope: `https://www.googleapis.com/auth/bigquery`
   - Token endpoint: `https://oauth2.googleapis.com/token`
   - BigQuery jobs endpoint: `https://bigquery.googleapis.com/bigquery/v2/projects/${PROJECT_ID}/queries`
   - `PROJECT_ID = 'high-bee-492616-f4'`, `DATASET_ID = 'single_brain_audit'`
   - SA email: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
   - Code node uses `helpers.httpRequest` raw (not n8n HTTP Request node — so the n8n HTTP Request v4.4 JSON serialization gotcha per CLAUDE.md does NOT apply to this scaffold; M6 fix applies to apply-plans #2/#3, not here)
   - No unexpected connections, no new nodes
   - HALT if any invariant fails.
4. **Build patch payload locally** (in this session's working memory or a scratch file, NOT against the clone yet) — replace the 3 SQL constants (`SQL_PRECOPY_CLAIM` / `SQL_SLACK_DEDUP` / `SQL_CLIENT_FOLDER_REGISTRY`) with the 2 new SQL constants (`SQL_CONFERENCE_TRANSCRIPTS_QUARANTINE` + `SQL_CONFERENCE_DOC_REACHABILITY_AUDIT`) sourced from §1's canonical DDL references. Update the `runDDL` invocation list from 3-step to 2-step. Update return-value `ddl_results` from `{step1, step2, step3}` to `{step1, step2}`.

### Step 3 — `validate_node` + `tools_documentation` R3 gate (with M6 fix-cross-check)

Per MEMORY `feedback_validate_node_pre_apply.md`: live MCP schema verification against the patched Code node. Confirm credential references + return-array shape + `helpers.httpRequest` invocation pattern. Halt if any blocker.

**M6 cross-check (relevant to apply-plans #2/#3, surfaced here for cross-plan continuity)**: when apply-plans #2/#3 later use n8n HTTP Request v4.4 nodes for BQ `jobs.insert`, verify `specifyBody: "json"` + `jsonBody: "={\"key\":\"value\"}"` (expression-wrapped stringified JSON), NOT shorthand `body: {...}` (which silently form-encodes). Apply-plan #1 uses Code node `helpers.httpRequest` raw — gotcha bypassed.

### Step 4 — `validateOnly: true` dry-run (per C4 fix: AFTER patch payload built but BEFORE applied to clone)

`n8n_update_partial_workflow` with `validateOnly: true` against the cloned workflow, applying the patch payload from Step 2.4. Confirm `valid: true, operationsToApply: <n>` returns. Halt if `valid: false`.

**Only after dry-run is GREEN**: apply the patch to the clone (drop `validateOnly`, fire `update_partial_workflow` for real). Then `n8n_get_workflow` the clone and diff against the Step 2.2 last-known-good snapshot — expected mutation is SQL-payload + name only; flag any other diff.

### Step 5 — Apply (activate + manual trigger + deactivate-as-finally; per H4 + H6 fixes)

**Wrap the entire step in a try/finally pattern**:

```
try:
  - Activate the clone
  - Manual trigger via n8n UI (preferred) or MCP `n8n_test_workflow`
  - For EACH of the 2 DDLs (per H6 fix: execute as 2 separately named BQ jobs):
    - Read exec output for that DDL invocation
    - Extract BigQuery `jobReference.jobId` from response (per H3 fix: jobs.insert is async)
    - Poll `jobs.get` until `status.state == DONE`, with 30s timeout
    - Assert `status.errorResult` is absent
    - Record per-statement success with jobId + duration
  - If job 1 (quarantine) succeeds and job 2 (reachability_audit) fails:
    - Deactivate clone (finally)
    - Snapshot state to `active/verification/brisk-clover-fjord-partial-apply-YYYY-MM-DD.json`
    - HALT with both jobIds + status captured
    - DO NOT auto-rollback job 1 — run §5 bounded rollback decision tree only if criteria pass
finally:
  - Deactivate the clone (always; even on success — clone is one-shot, never leave active)
  - Capture exec ID + final clone state into apply-result JSON
```

### Step 6 — Post-apply receipts (per M5 fix: REST not `bq` CLI)

For each of the 2 new tables:
1. `GET https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/datasets/single_brain_audit/tables/<table_name>` (with SA token) — confirm:
   - HTTP 200
   - `schema.fields` field count + names + types match canonical DDL source exactly
   - `numRows == "0"` (string per BQ REST contract)
2. **Optional secondary receipt** (per L3 fix): if `numRows` appears stale, run `jobs.query` with `SELECT COUNT(*) FROM \`high-bee-492616-f4.single_brain_audit.<table>\``; expect `rows[0].f[0].v == "0"`. Canonical evidence remains `tables.get.numRows`.

Capture all receipts into `active/verification/brisk-clover-fjord-apply-result-YYYY-MM-DD.json`. Halt if either confirmation fails.

### Step 7 — Working-tree audit + commit sequence (per ADR-0006-amended sb-closeout Phase 4 + M1 + M2 fixes)

Working-tree audit (run `git status --short` and fill brackets; per M1 fix: list ALL files, including INDEX + this plan):
- `[?]` `active/verification/preflight-receipts-brisk-clover-fjord-YYYY-MM-DD.json` (Step 1)
- `[?]` `active/verification/preflight-tables-get-brisk-clover-fjord-YYYY-MM-DD.json` (Step 1a)
- `[?]` `active/verification/brisk-clover-fjord-apply-result-YYYY-MM-DD.json` (Step 6)
- `[?]` `reports/brisk-clover-fjord.md` (status update: `pre-stage` → `shipped`)
- `[?]` `reports/INDEX.md` (status column update for this row)

**Apply result JSON MUST include (per M2 fix)**:
- operator identity (e.g., `askai@chiefaiofficer.com`)
- n8n workflow ID (clone ID, e.g., `brisk-clover-fjord-DDL-apply-2026-MM-DD` workflow ID)
- n8n execution ID (from manual trigger fire)
- 2 BigQuery job IDs (one per DDL)
- SA email (`n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`)
- UTC start + end timestamps
- git HEAD at fire time

Per-file commit sequence (one commit per file per CLAUDE.md rule).

---

## §4 — Acceptance criteria (verifiable at exit; per M1, M2, L3 fixes)

This apply-plan is COMPLETE when ALL of the following are TRUE:

1. `GET .../datasets/single_brain_audit/tables` (REST `tables.list`) returns both new tables in the list
2. `tables.get` against each new table returns schema matching the canonical DDL source exactly (field-by-field, types + modes + partitioning + clustering)
3. Both new tables have `tables.get.numRows == "0"` (no streaming writes during apply) — canonical evidence
4. Apply scaffold workflow clone is DEACTIVATED (verify via `n8n_get_workflow` `active: false`)
5. `active/verification/preflight-receipts-brisk-clover-fjord-*.json` exists and shows 9/9 PASS
6. `active/verification/preflight-tables-get-brisk-clover-fjord-*.json` exists (Step 1a output)
7. `active/verification/brisk-clover-fjord-apply-result-*.json` exists and shows Step 6 + Step 5 audit-actor evidence
8. **Audit-actor evidence (per M2 fix)**: apply-result JSON includes operator identity + n8n workflow/exec IDs + BQ job IDs + SA email + UTC timestamps + git HEAD
9. `reports/INDEX.md` row for this slug updated from `pre-stage` to `shipped` (per M1 fix)
10. `reports/brisk-clover-fjord.md` header `Status:` updated from `pre-stage v2` to `shipped` (per M1 fix)

---

## §5 — Rollback procedure (per H5 fix: bounded decision tree, not raw DROP)

Rollback `DROP TABLE` is allowed ONLY IF the following preconditions ALL pass:

1. Apply-plan #2 (U7 X1-X7 splice) has NOT yet shipped to production (otherwise WF-11 references these tables)
2. Apply-plan #3 (U9 backfill workflow) has NOT yet shipped to production
3. Both target tables have `numRows == "0"` at rollback decision time
4. `INFORMATION_SCHEMA.VIEWS` scan against `high-bee-492616-f4.single_brain_audit` shows zero views referencing either table:
   ```sql
   SELECT table_name FROM `high-bee-492616-f4.single_brain_audit.INFORMATION_SCHEMA.VIEWS`
   WHERE view_definition LIKE '%conference_transcripts_quarantine%'
      OR view_definition LIKE '%conference_doc_reachability_audit%'
   ```
5. `INFORMATION_SCHEMA.ROUTINES` scan shows zero stored procedures / UDFs referencing either table (same LIKE pattern)
6. BigQuery scheduled-queries scan shows no scheduled queries reference either table (via `bigquerydatatransfer.googleapis.com` API)
7. n8n workflow search via `n8n_list_workflows` + body grep shows no other workflow references the table names (apply-plan #2/#3 clones won't exist yet if conditions 1+2 are met)

**If ALL 7 preconditions pass** → execute rollback:

```sql
DROP TABLE `high-bee-492616-f4.single_brain_audit.conference_transcripts_quarantine`;
DROP TABLE `high-bee-492616-f4.single_brain_audit.conference_doc_reachability_audit`;
```

Apply via same SA-JWT one-shot pattern (clone scaffold, swap SQL for the 2 DROPs, activate + trigger + deactivate).

**Expected operator time (per L2 fix)**: minutes if rollback preconditions are clean; otherwise rollback ESCALATES to a remediation plan (not raw DROP).

**Why DROP is safe under preconditions**: no streaming writes during apply (Step 6 receipt 3 confirms `numRows: "0"`); no downstream consumer queries exist; no other n8n workflows reference these tables yet. Rollback affects nothing downstream WHEN the preconditions hold; raw DROP without precondition check could break apply-plan #2/#3 if they've already shipped.

---

## §6 — Blast radius assessment (per M4 fix: precise control-plane characterization)

| Surface | Affected? | Detail |
|---|---|---|
| `high-bee-492616-f4.single_brain_audit` BQ dataset | ✅ Yes | 2 new tables created; no existing tables touched |
| BQ control plane | ⚠ Yes | 2 new tables reserve future substrate surface; affect `INFORMATION_SCHEMA.TABLES` consumers; create BQ jobs/audit entries; impact dataset's per-day-DDL quota |
| BQ runtime behavior | ❌ No | No queries reference these tables yet; no streaming writes |
| WF-11 production workflow | ❌ No | This apply does not modify WF-11 |
| WF-11b-Promote / WF-11b-Commands | ❌ No | No modifications |
| Pinecone namespaces | ❌ No | No Pinecone writes |
| Drive ACLs | ❌ No | No Drive operations |
| Slack channels | ❌ No | No Slack writes |
| n8n artifacts | ⚠ Yes | 1 new workflow clone (`brisk-clover-fjord-DDL-apply-YYYY-MM-DD`) created (left INACTIVE post-apply per Step 5 finally) — counts against workflow inventory + will appear in future `n8n_list_workflows` results |
| Cost surface | ⚠ Minimal | 2 new empty BQ tables; storage cost ≈ $0; DDL job cost = 0 (DDL queries free); query cost = 0 until queried |

**Conclusion**: **low blast radius for runtime behavior, but nonzero production-control-plane blast** (per M4 fix). Strict superset of Path D Stage 1a (which modified WF-01's errorWorkflow field at runtime). Lower-runtime-blast than apply-plans #2 (WF-11 mutation) and #3 (new workflow at fire).

---

## §7 — Known issues + risks

### KI-1: SOP-Deviation gating on `/batch` Phase 2

`/batch` Phase 2 authorization is GATE OPEN (carry-forward from Night 3 handoff). Operator must ack before fire. Phase 2 is about "apply units fire in coordinated batch" — even though this apply-plan stands alone, the gate applies because this is the first apply-unit in the verbatim-substrate-pivot Wave A sequence.

### KI-2: Counsel sign-off precedes apply (disposition per L1 fix)

Counsel deferred-release package is PENDING send (carry-forward Open Item 3). The 2 tables this apply creates will eventually hold verbatim transcript content (via apply-plan #2 + #3 writes); counsel must sign off before the *first* substrate that will hold verbatim ships.

**Disposition for this plan**: counsel sign-off remains a policy fire gate despite empty-table posture, unless operator explicitly overrides §2 row 6 in writing.

### KI-3: Schema-vs-spec drift surface

The canonical DDL source for `conference_transcripts_quarantine` is `reports/conference-transcripts-bq-pinecone-schema.md` lines 335-356 (per C2 fix). For `conference_doc_reachability_audit` the source is U9 spec §9 lines 199-218. If either spec mutates between this apply-plan's draft and fire, the apply MUST re-read the source at Step 2.4 (substrate-truth-aware authoring, not predicted-shape per ADR-0006). Apply-plan SHA pins:
- `reports/conference-transcripts-bq-pinecone-schema.md`: SHA TBD at fire-prep (currently `draft — pending PR-2 review` per its own header; awaiting first apply-binding commit)
- `reports/wf-verbatim-backfill-workflow-spec.md`: commit `28bf627` (substrate-corrected after tonight's phantom-ADR-0003 fix)

**Additional schema-spec drift finding (out-of-scope for this apply-plan; logged for separate-commit correction)**: `reports/conference-transcripts-bq-pinecone-schema.md:337` uses unqualified `caio-engagements.<table>` identifier. Substrate truth (per P2-DDL-Apply scaffold body 2026-04-29) is `high-bee-492616-f4.single_brain_audit.<table>`. This is the 7th in-session asker of ADR-0006's registry-vs-target drift class. Substrate-correction commit lands separately against the schema spec.

### KI-4: SA-JWT scaffold mutation risk (per H1 fix: invariants check, not just node-count)

The scaffold workflow has been INACTIVE since P2-DDL-Apply (2026-04-29, exec 22714). It is plausible the scaffold has been edited since for a different one-shot purpose. Step 2's KI-4 invariants check (item 3) MUST diff the source scaffold node content against last-known-good P2-DDL-Apply invariants:

- SA PEM vars: `$vars.SA_PEM_B64_1`, `$vars.SA_PEM_B64_2`, `$vars.SA_PEM_B64_3`
- BigQuery scope: `https://www.googleapis.com/auth/bigquery`
- JWT aud + token endpoint: `https://oauth2.googleapis.com/token`
- BigQuery jobs endpoint: `https://bigquery.googleapis.com/bigquery/v2/projects/${PROJECT_ID}/queries`
- HTTP JSON-body mode: `helpers.httpRequest` raw (not n8n HTTP Request node)
- No unexpected connections

After patch, clone diff against pre-patch snapshot must show only SQL-payload + workflow-name changes. Any other diff → HALT.

### KI-5: BQ ground-truth identifier discipline

The verbatim-pivot ecosystem has 2 documented BQ-identifier shapes:
- Audit substrate: `high-bee-492616-f4.single_brain_audit.*` (live, hosting `conference_ledger`, `client_folder_registry`, etc.)
- Verbatim substrate (per draft spec): `caio-engagements.*` (unqualified — likely drift, not a new dataset; resolved 2026-05-25 via scaffold body read)

This apply-plan ships under the audit-substrate identifier shape. If a future operator decision creates an actual `caio-engagements` BQ dataset for verbatim-pivot isolation, this apply-plan must be re-evaluated — the 2 tables here might need to MOVE (BQ supports table-copy via `tables.copy`, not in-place rename across datasets). Surfaced explicitly so the decision isn't silent.

---

## §8 — Adversarial-review queue (claudex loop)

**Round 1 — COMPLETE 2026-05-25 23:30 GMT+8**: Direct MCP `mcp__validate-plans-and-brainstorm-ideas__codex` invocation (per MEMORY `feedback_claudex_review_scope_v1.md`: scoped per-plan reviews go via direct MCP, NOT `/claudex:plan` which would overwrite project-root PLAN.md = Bundle Spec v0). Thread `019e5fb3-7dc9-7d43-8153-749dd5ded7b1`. 18 findings: 4 CRITICAL + 6 HIGH + 6 MEDIUM + 3 LOW. **All 18 accepted.** Disposition table at §9.

- **Convergence criterion**: Codex LGTM OR N round-limit hit OR explicit operator override
- **Round 2 status**: deferred to next-session (Codex re-fire post-v2-revisions to verify no new findings introduced by the 18 fixes); not blocking apply if all §2 prerequisites land before fire-prep

**Pre-claudex-loop checklist** (per ADR-0006 §Decision component 1):
- ✅ U7 spec exists (commit `7fdcf52`, verified)
- ✅ U9 spec exists in substrate-corrected form (commit `28bf627`, verified)
- ✅ C5 fixture exists (commit `9000c4b`, verified)
- ✅ ADR-0002 + Deviation #11 substrate-grounded
- ✅ ADR-0006 enforcement plumbing landed this session (commits `67439a6` / `32630ec` / `a907494`)
- ✅ Operator acked `brisk-clover-fjord` slug + scope before claudex loop fired (commits `8dbe208` + `30ebc07`)

---

## §9 — Codex findings disposition (populated post-Round-1)

Thread: `019e5fb3-7dc9-7d43-8153-749dd5ded7b1` — 2026-05-25 23:10 GMT+8

| # | Severity | Topic | Disposition | Where applied in v2 |
|---|---|---|---|---|
| C1 | CRITICAL | BQ identifier qualification (`caio-engagements` → `high-bee-492616-f4.single_brain_audit`) | **ACCEPT** | §0 §1 §2 §3 §4 §5 §6 — every BQ ref re-qualified. Substrate-truth source: scaffold body. |
| C2 | CRITICAL | U9 §4 has thin DDL; canonical source = `reports/conference-transcripts-bq-pinecone-schema.md` lines 335-356 | **ACCEPT** | §1 in-scope DDL-1 references corrected; Step 2.4 patch payload sources from canonical DDL not U9 §4 |
| C3 | CRITICAL | Pre-clone `tables.get` probe missing (ADR-0006 self-apply gap) | **ACCEPT** | §3 Step 1a inserted with 404/200-match/200-mismatch disposition tree |
| C4 | CRITICAL | validateOnly sequencing — patch payload must be BUILT before validateOnly, not after | **ACCEPT** | §3 Step 2.4 (build patch locally) → Step 4 (validateOnly on built patch) → then apply |
| H1 | HIGH | KI-4 node-count insufficient; need scope/PEM-var/endpoint invariants diff | **ACCEPT** | §3 Step 2.3 invariants list + §7 KI-4 rewrite |
| H2 | HIGH | Missing BQ/IAM/quota prerequisites | **ACCEPT** | §2 rows 11–14 added (dataset, SA-mint, IAM, quota) |
| H3 | HIGH | `jobs.insert` async — must poll `jobs.get` until DONE | **ACCEPT** | §3 Step 5 try-block poll loop |
| H4 | HIGH | "halt on any failure" unsafe after activation | **ACCEPT** | §3 header changed to "fail closed"; Step 5 wrapped in try/finally for deactivation |
| H5 | HIGH | DROP TABLE rollback unbounded | **ACCEPT** | §5 rewritten with 7-precondition decision tree |
| H6 | HIGH | 2 DDLs in 1 fire — partial-apply ambiguity | **ACCEPT** | §3 Step 5 executes as 2 separately named jobs with per-job post-check + bounded rollback escalation on partial-apply |
| M1 | MEDIUM | Step 7 working-tree audit missing INDEX + plan file | **ACCEPT** | §3 Step 7 list expanded; §4 criteria 9+10 added |
| M2 | MEDIUM | Audit-actor evidence missing | **ACCEPT** | §3 Step 7 apply-result JSON enumeration + §4 criterion 8 |
| M3 | MEDIUM | U7 spec landed is contextual, not load-bearing for DDL #1 | **ACCEPT** | §2 row 1 marked informational |
| M4 | MEDIUM | "Lowest possible blast radius" overclaim | **ACCEPT** | §6 conclusion softened; control-plane blast itemized |
| M5 | MEDIUM | `bq` CLI invocations inaccurate under SA-JWT pattern | **ACCEPT** | §3 Step 6 rewritten as REST calls |
| M6 | MEDIUM | n8n HTTP Request v4.4 JSON body gotcha relevance | **ACCEPT** | §3 Step 3 cross-check added; §1 notes Code-node-not-HTTP-Request-node bypasses gotcha for this plan but flags for apply-plans #2/#3 |
| L1 | LOW | KI-2 counsel gate philosophical-open | **ACCEPT** | §7 KI-2 disposition sentence added |
| L2 | LOW | "Cost: ≤3 min" overconfident | **ACCEPT** | §5 "Expected operator time" softened |
| L3 | LOW | Row count canonical evidence standardization | **ACCEPT** | §3 Step 6 + §4 criterion 3: `tables.get.numRows == "0"` canonical |

**Accept rate: 18/18 (100%).** Highest in-session review-chain accept-rate against any Single Brain artifact tonight. Validates MEMORY `feedback_claudex_review_scope_v1.md` pattern: direct MCP for scoped review > `/claudex:plan` for per-plan grilling.

---

## §10 — Cross-references

- **Source plan**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) (16-PR verbatim-substrate-pivot) §U9 lines 245–363
- **U7 spec**: [reports/wf11-verbatim-ingest-amendment-spec.md](wf11-verbatim-ingest-amendment-spec.md) (commit `7fdcf52`)
- **U9 spec**: [reports/wf-verbatim-backfill-workflow-spec.md](wf-verbatim-backfill-workflow-spec.md) (commit `28bf627`, substrate-corrected)
- **Canonical DDL source (DDL-1)**: [reports/conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) lines 335-356 (per C2 fix)
- **Canonical DDL source (DDL-2)**: [reports/wf-verbatim-backfill-workflow-spec.md §9](wf-verbatim-backfill-workflow-spec.md) lines 199-218
- **C5 fixture**: `active/verification/fixtures/verbatim-pivot-seed.json` (commit `9000c4b`)
- **SA-JWT scaffold**: workflow `9HBb8qpLat1hdVnL` (P2-DDL-Apply, INACTIVE, last-known-good body confirmed 2026-05-25 23:18 GMT+8)
- **ADR-0002 (verbatim-pivot authority)**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md)
- **ADR-0006 (registry-vs-target discipline)**: [docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md](../docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md) — the discipline this apply-plan's §2 + §3 + §7 KI-3 self-apply (every BQ identifier probed against scaffold body; every prerequisite mapped to a verifiable contract)
- **SOP Deviation #11**: [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11
- **Counsel package (pending)**: [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md)
- **SA-JWT one-shot pattern**: MEMORY `feedback_sa_jwt_oneshot_workflow_pattern.md`
- **Live-surface receipts discipline**: MEMORY `feedback_live_surface_receipts.md`
- **`validate_node` pre-apply discipline**: MEMORY `feedback_validate_node_pre_apply.md`
- **Direct MCP scoped review pattern**: MEMORY `feedback_claudex_review_scope_v1.md`
- **`sb-preflight-receipts` skill**: [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md)
- **Codex review thread**: `019e5fb3-7dc9-7d43-8153-749dd5ded7b1` (2026-05-25 23:10 GMT+8)
- **Sibling apply-plans (TBD slugs)**:
  - Apply-plan #2 — U7 X1-X7 splice into WF-11 (forward-ingest)
  - Apply-plan #3 — U9 backfill workflow build (reclaim_historical mode)

---

## Provenance

- Author: Claude Opus 4.7 session, interactive (NOT `/sb-autonomous-loop` — per operator's 2026-05-25 Night G4 zoom-out directive "stop spawning loops tonight" preserved in Tracker #24 + MEMORY `feedback_g4_zoom_out_pattern.md`)
- Operator: askai@chiefaiofficer.com
- v1 drafted: 2026-05-25 22:55 GMT+8 (commit `8dbe208`)
- v2 revised post-Codex review: 2026-05-25 23:30 GMT+8 (this commit) — 18/18 Codex findings applied
- Branch: `feature/wf-11-meet-recording-sync`
- Pre-build Gate evaluation: this apply-plan does NOT propose a new primitive (apply-plans are work-orders, governed by Tracker #19/#20/#21 which already passed the Pre-build Gate for the underlying tables); thus Pre-build Gate Q1/Q2/Q3 do not gate this artifact (per CLAUDE.md ## Vocabulary "Pre-build Gate vs other disciplines" orthogonality)
- ADR-0006 self-application: every "Apply prerequisites" row + every "Cross-references" link + every BQ identifier in this v2 has been existence-probed against the live tree (or against the scaffold body for runtime substrate truth) before insertion (target-existence probe + acceptance-signal sanity-check + schema-vs-instruction reconciliation)
