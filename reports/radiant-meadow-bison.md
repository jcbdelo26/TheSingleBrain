# Apply-Plan #2 — BQ DDL: `conference_transcripts` + `pinecone_query_audit` + `dsar_outbox`

**Slug**: `radiant-meadow-bison` (apply-plan series #2 of 3 for verbatim-substrate-pivot Wave A apply)
**Status**: draft v1 (pre-Codex-review; authored 2026-05-26 ~15:40 GMT+8 in parallel with sibling slug `velvet-harbor-falcon` via main-context dispatch)
**Branch**: `feature/wf-11-meet-recording-sync`
**Authorization**: SOP Deviation #11 (verbatim-pivot, 2026-05-24) + ADR-0002 (substrate owns verbatim, Drive ephemeral) + ADR-0007 (counsel sign-off, 2026-05-26)
**Sibling apply-plans**:
- Apply-plan #1: [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) (`conference_transcripts_quarantine` + `conference_doc_reachability_audit` — v2 shipped 18/18 Codex findings)
- Apply-plan #3: `velvet-harbor-falcon` (verbatim backfill workflow build; authored in parallel)
- Parent: [reports/apply-plan-verbatim-pivot-wave-a.md](apply-plan-verbatim-pivot-wave-a.md)
**Codex review provenance**: TBD — Round 1 to be fired via direct `mcp__validate-plans-and-brainstorm-ideas__codex` invocation per MEMORY `feedback_claudex_review_scope_v1.md`

---

## §0 — One-line summary

Apply three additive BQ DDLs (`conference_transcripts` + `pinecone_query_audit` + `dsar_outbox`) into **`high-bee-492616-f4.single_brain_audit`** (substrate-truth dataset per P2-DDL-Apply scaffold body, MEMORY `feedback_sa_jwt_oneshot_workflow_pattern.md`) via SA-JWT one-shot workflow pattern. Creates the CENTRAL verbatim-pivot substrate primitive (`conference_transcripts`) plus the two supporting tables for R7 P13 analyzer-read audit + Unit U8b DSAR cascade durability. All three tables are **net-new + additive**; no schema mutations to existing tables; no row writes during apply.

Per parent apply-plan §Sequencing line 115 ("Operator may parallelize BQ DDL slices since they touch separate tables"), this apply-plan is **INDEPENDENT of apply-plan #1** at the BQ-table level — different table names, no BQ FK construct, no row writes during apply. Apply order may interleave or fire concurrently. There is NO dependency edge from `radiant-meadow-bison` → `brisk-clover-fjord` or vice versa.

---

## §1 — Scope

### In-scope

- **DDL-1**: `high-bee-492616-f4.single_brain_audit.conference_transcripts` — schema per [reports/conference-transcripts-bq-pinecone-schema.md lines 39–86](conference-transcripts-bq-pinecone-schema.md) (canonical DDL with full field semantics + `MERGE` idempotency template at lines 130–148 + partitioning by `meeting_date` + clustering by `client_slug, conference_id`). THE central substrate primitive of the verbatim-pivot. K2 `client_slug` bridge column. `content_hash` + `parent_utterance_id` + `deleted_at` tombstone fields. Path α (BQ-hydration) canonical text store.
- **DDL-2**: `high-bee-492616-f4.single_brain_audit.pinecone_query_audit` — schema per [reports/conference-transcripts-bq-pinecone-schema.md lines 240–270](conference-transcripts-bq-pinecone-schema.md) (R7 P13 analyzer-read audit log; partitioned by `DATE(query_at)`, clustered by `requester_email, namespace`). DPP event_type catalog at lines 280–296 informs downstream consumers but does NOT mutate this DDL.
- **DDL-3**: `high-bee-492616-f4.single_brain_audit.dsar_outbox` — schema per [reports/conference-transcripts-bq-pinecone-schema.md lines 299–321](conference-transcripts-bq-pinecone-schema.md) (Unit U8b DSAR cascade durability; partitioned by `DATE(created_at)`, clustered by `outbox_status, dsar_ticket_id`). Codex /claudex:review PR-2 HIGH #4 fix substrate.
- Apply mechanism: SA-JWT one-shot workflow pattern, cloning scaffold `9HBb8qpLat1hdVnL` (P2-DDL-Apply, 3 nodes Webhook + Code + Respond, INACTIVE — per brisk-clover-fjord §1 verified 2026-05-25 23:18 GMT+8). Scaffold body confirms `PROJECT_ID='high-bee-492616-f4'`, `DATASET_ID='single_brain_audit'`, `SA_EMAIL='n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com'`, BQ scope `https://www.googleapis.com/auth/bigquery`.
- Pre-apply receipts: `sb-preflight-receipts` skill fires against `verbatim-pivot-seed.json` fixture (path `active/verification/fixtures/verbatim-pivot-seed.json`, committed `9000c4b` 2026-05-24).
- Post-apply receipts: `tables.get` REST call per table — schema field-by-field + `numRows: "0"` (canonical evidence per brisk-clover-fjord L3 fix).

### Out-of-scope (deferred to other apply-plans)

- `conference_transcripts_quarantine` + `conference_doc_reachability_audit` table creates → apply-plan #1 ([reports/brisk-clover-fjord.md](brisk-clover-fjord.md)).
- U7 X1-X7 splice into WF-11 forward-ingest (additive nodes; depends on `conference_transcripts` table existing post-this-apply).
- U9 backfill workflow build → apply-plan #3 (`velvet-harbor-falcon`; depends on `conference_transcripts` + `conference_transcripts_quarantine` + `conference_doc_reachability_audit` all-existing).
- Pinecone namespace `caio-engagements-transcripts` creation (Pinecone control-plane operation, not BQ DDL; deferred to a separate apply-unit).
- Any row writes into the 3 new tables (zero-write apply; first writes land via apply-plan #3 + post-cutover WF-11 X4 fires).

### Parallelism contract with `brisk-clover-fjord`

Per parent apply-plan-verbatim-pivot-wave-a §Sequencing line 115: operator MAY parallelize. This plan reuses the same SA-JWT scaffold `9HBb8qpLat1hdVnL` but **the scaffold is cloned per apply-plan, not shared at fire-time** — each apply-plan creates its own clone (`brisk-clover-fjord-DDL-apply-YYYY-MM-DD` vs `radiant-meadow-bison-DDL-apply-YYYY-MM-DD`). No race on the source scaffold. BQ-side, the 5 table creates target 5 distinct table names within the same dataset — no DDL serialization conflict (BQ does not lock at dataset level for `CREATE TABLE IF NOT EXISTS` against distinct table names).

---

## §2 — Apply prerequisites

Each row below MUST be satisfied at fire-time. Apply does NOT fire if any row is `⛔ BLOCKED`. **Mirrors brisk-clover-fjord §2 H2 expansion**: rows cover BQ/IAM/quota pre-checks beyond just spec-existence.

| # | Prerequisite | State at draft v1 (2026-05-26 15:40 GMT+8) | Source-of-truth |
|---|---|---|---|
| 1 | U8a canonical schema spec landed | ✅ `reports/conference-transcripts-bq-pinecone-schema.md` exists (current draft; substrate-corrected post-2026-05-25 BQ-identifier qualification commit) | [reports/conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) |
| 2 | U8b helper spec landed (informational; supplies DSAR-outbox shape rationale, NOT a fire-blocker) | ⏳ forward-ref per U8a §Cross-references; verify at fire-prep | [reports/conference-transcripts-bq-pinecone-schema.md §dsar_outbox](conference-transcripts-bq-pinecone-schema.md) (operational use lines 322–331) |
| 3 | C5 verification fixture exists | ✅ commit `9000c4b` (2026-05-24) | `active/verification/fixtures/verbatim-pivot-seed.json` |
| 4 | ADR-0002 ratified | ✅ commit `0c46ece` (2026-05-24) | [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) |
| 5 | SOP Deviation #11 logged | ✅ commit `02bf671` (2026-05-24) | [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11 |
| 6 | Counsel deferred-release sign-off | ✅ SATISFIED (2026-05-26) — CAIO Council oral State A pure approve; dual-surface archival at `docs/SingleBrain_SOP_Deviations.md` §11 § Counsel response (commit `d640407`) + [docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md](../docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md) (commit `2a463d4`); parent apply-plan H2 flipped at commit `624168d`. Per brisk-clover-fjord L1 retained: row remains a per-slice policy fire gate (not redundant with parent H2) because `radiant-meadow-bison` is independently executable. Parent-child gate-state replication drift class (11th in-session ADR-0006 asker, resolved in brisk-clover-fjord at commit `9360615`) **already resolved upstream**; this child plan inherits the corrected pattern at authoring time — no re-author needed. | [docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md](../docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md) |
| 7 | `/batch` Phase 2 operator OK | ⛔ GATE OPEN | Carry-forward from Night 3 handoff Current State Dashboard; per CLAUDE.md SOP Deviation discipline, deviation-overridable for BQ-DDL-only slices |
| 8 | `sb-preflight-receipts` skill fires against fixture and returns 9/9 PASS | ⏳ TO RUN at fire-prep | [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md) |
| 9 | Apply scaffold workflow `9HBb8qpLat1hdVnL` exists + INACTIVE + last-known-good shape unchanged | ✅ probed 2026-05-25 23:18 GMT+8 (per brisk-clover-fjord §2 row 9). Re-probe at fire-prep (KI-4 invariants below) | n8n MCP |
| 10 | Tracker row #18 (Drive ingest deferred, next-review 2026-05-26) reviewed | ⏳ inherited from brisk-clover-fjord — reviewed-or-not status carries forward | [docs/SingleBrain_DecisionActionTracker.md](../docs/SingleBrain_DecisionActionTracker.md) row #18 |
| 11 | BQ target dataset `high-bee-492616-f4.single_brain_audit` exists + location recorded | ⏳ TO VERIFY at fire-prep via `datasets.get` REST | BQ Setup Guide §1; live `tables.list` confirms hosting `conference_ledger` |
| 12 | SA-JWT mint succeeds for BigQuery scope | ⏳ TO RUN at fire-prep via 1-node smoke test against scaffold's exact JWT-builder pattern | Scaffold body lines 11–30 |
| 13 | SA IAM supports `bigquery.jobs.create`, `bigquery.tables.get`, `bigquery.tables.list`, `bigquery.tables.create`, `bigquery.tables.delete` at `high-bee-492616-f4.single_brain_audit` | ⏳ TO VERIFY at fire-prep via `iam.testIamPermissions` REST call | SA IAM doc per CLAUDE.md DWD granted-scope list (BQ uses SA-IAM not DWD per CLAUDE.md vocabulary) |
| 14 | BQ jobs quota / billing state green | ⏳ TO VERIFY at fire-prep via `projects.locations.regions.quotas.list` OR billing console | CLAUDE.md note re: BQ sandbox tier blocking |
| 15 | **Apply-plan #1 (`brisk-clover-fjord`) state acknowledged** (per parallelism contract §1 closure) | ⏳ ACK at fire-prep — operator confirms whether #1 has fired, is firing concurrently, or is deferred. State affects rollback decision tree §5 precondition (1)+(2). | [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) header `Status:` field |

**Apply does NOT fire until row 7 flips to ✅ (or is explicitly deviation-overridden for this BQ-DDL slice per SOP Deviation #11 § "BQ-DDL-only slice carve-out") AND rows 8 + 10 + 11 + 12 + 13 + 14 + 15 are verified.** Row 6 flipped to ✅ on 2026-05-26 per ADR-0007. Row 9 was ✅ at brisk-clover-fjord draft v2 — re-probe expected to remain ✅ at fire-prep.

---

## §3 — Apply procedure (sequential; **fail closed**)

### Step 0 — Parallelism state ack (per §1 parallelism contract)

Operator confirms apply-plan #1 (`brisk-clover-fjord`) state:
- **Option A**: #1 already shipped → proceed (no shared state risk)
- **Option B**: #1 firing concurrently in another session → proceed; both clones reference the same scaffold but mutate independent clones; BQ DDLs target distinct table names
- **Option C**: #1 deferred → proceed; this apply still creates a 3-table superset of the verbatim-pivot DDL set independently

In all three cases, this plan's scope (`conference_transcripts` + `pinecone_query_audit` + `dsar_outbox`) is disjoint from #1's (`conference_transcripts_quarantine` + `conference_doc_reachability_audit`).

### Step 1 — Pre-flight receipts (skill: `sb-preflight-receipts`)

Run the 9-receipt JSON audit against `verbatim-pivot-seed.json` fixture. Emits `active/verification/preflight-receipts-radiant-meadow-bison-YYYY-MM-DD.json`. Halt if any receipt RED.

Per MEMORY `feedback_live_surface_receipts.md`: review chains catch ZERO of the root causes that live-surface receipts catch. Skill is mandatory not optional.

### Step 1a — ADR-0006 self-apply: target tables existence probe

For each of the 3 target tables (`conference_transcripts`, `pinecone_query_audit`, `dsar_outbox`), run `tables.get` REST call. Expected result: **404/notFound** (table does not yet exist). Disposition tree per table:

- **404** → proceed (slot the DDL into Step 5 execution list)
- **200 with exact schema match** → mark `already-applied` for that table; skip its CREATE in Step 5; continue with the others
- **200 with non-matching schema** → **HALT**. Do NOT drop or mutate. Surface schema diff to operator; resolution requires explicit operator decision

Capture probe results into `active/verification/preflight-tables-get-radiant-meadow-bison-YYYY-MM-DD.json`.

### Step 2 — Clone SA-JWT scaffold (read-only diff against last-known-good first; build patch payload BEFORE validation)

1. Clone workflow `9HBb8qpLat1hdVnL` via n8n MCP. Rename clone: `radiant-meadow-bison-DDL-apply-YYYY-MM-DD`. Do NOT activate.
2. **`n8n_get_workflow` clone (full mode) BEFORE any patch.** Confirm 3 nodes (Webhook + Code + Respond), connections-graph identical to scaffold, jsCode body == scaffold body byte-for-byte. This is the last-known-good snapshot.
3. **KI-4 invariants check** — confirm in the Code node jsCode:
   - SA PEM vars: `$vars.SA_PEM_B64_1`, `$vars.SA_PEM_B64_2`, `$vars.SA_PEM_B64_3`
   - BigQuery scope: `https://www.googleapis.com/auth/bigquery`
   - Token endpoint: `https://oauth2.googleapis.com/token`
   - BigQuery jobs endpoint: `https://bigquery.googleapis.com/bigquery/v2/projects/${PROJECT_ID}/queries`
   - `PROJECT_ID = 'high-bee-492616-f4'`, `DATASET_ID = 'single_brain_audit'`
   - SA email: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
   - Code node uses `helpers.httpRequest` raw (NOT n8n HTTP Request node — so the n8n HTTP Request v4.4 JSON serialization gotcha per CLAUDE.md does NOT apply to this scaffold; gotcha cross-check below)
   - No unexpected connections, no new nodes
   - HALT if any invariant fails.
4. **Build patch payload locally** (in working memory or a scratch file, NOT against the clone yet) — replace the 3 SQL constants from the scaffold's prior P2-DDL-Apply use (`SQL_PRECOPY_CLAIM` / `SQL_SLACK_DEDUP` / `SQL_CLIENT_FOLDER_REGISTRY`) with the 3 new SQL constants:
   - `SQL_CONFERENCE_TRANSCRIPTS` — sourced from [reports/conference-transcripts-bq-pinecone-schema.md lines 41–85](conference-transcripts-bq-pinecone-schema.md) (CREATE TABLE statement, including `PARTITION BY meeting_date` and `CLUSTER BY client_slug, conference_id`)
   - `SQL_PINECONE_QUERY_AUDIT` — sourced from lines 242–269 (CREATE TABLE, `PARTITION BY DATE(query_at)`, `CLUSTER BY requester_email, namespace`)
   - `SQL_DSAR_OUTBOX` — sourced from lines 301–320 (CREATE TABLE, `PARTITION BY DATE(created_at)`, `CLUSTER BY outbox_status, dsar_ticket_id`)
5. Update the `runDDL` invocation list from prior 3-step to 3-step (same arity; different statements). Update return-value shape: `ddl_results: {step1, step2, step3}` where each entry holds `{table, jobId, durationMs, status}`.

**No `DEFAULT NULL` clauses in any of the 3 DDLs** — confirmed by inspection of source spec lines (no `DEFAULT` keyword appears in any column definition for the 3 in-scope tables). CLAUDE.md L101 gotcha bypassed.

### Step 3 — `validate_node` + `tools_documentation` R3 gate

Per MEMORY `feedback_validate_node_pre_apply.md`: live MCP schema verification against the patched Code node. Confirm credential references + return-array shape + `helpers.httpRequest` invocation pattern. Halt if any blocker.

**n8n HTTP Request v4.4 JSON gotcha cross-check**: this scaffold uses Code-node `helpers.httpRequest` raw, not n8n HTTP Request v4.4 node. CLAUDE.md gotcha re: `specifyBody: "json"` + `jsonBody: "={\"key\":\"value\"}"` DOES NOT apply. Apply-plan #3 (`velvet-harbor-falcon`) — which builds a new workflow with n8n HTTP Request nodes for streaming/DML operations — MUST apply the v4.4 gotcha. Surfaced here for cross-plan continuity.

### Step 4 — `validateOnly: true` dry-run (after patch payload built but BEFORE applied to clone)

`n8n_update_partial_workflow` with `validateOnly: true` against the cloned workflow, applying the patch payload from Step 2.4–2.5. Confirm `valid: true, operationsToApply: <n>` returns. Halt if `valid: false`.

**Only after dry-run is GREEN**: apply the patch to the clone (drop `validateOnly`, fire `update_partial_workflow` for real). Then `n8n_get_workflow` the clone and diff against the Step 2.2 last-known-good snapshot — expected mutation is SQL-payload + name only; flag any other diff.

### Step 5 — Apply (activate + manual trigger + deactivate-as-finally; per H4 + H6 fixes inherited from brisk-clover-fjord)

**Wrap the entire step in a try/finally pattern**:

```
try:
  - Activate the clone
  - Manual trigger via n8n UI (preferred) or MCP `n8n_test_workflow`
  - For EACH of the 3 DDLs (executed as 3 separately named BQ jobs per H6 discipline):
    - Read exec output for that DDL invocation
    - Extract BigQuery `jobReference.jobId` from response (H3: jobs.insert is async)
    - Poll `jobs.get` until `status.state == DONE`, with 30s timeout per job
    - Assert `status.errorResult` is absent
    - Record per-statement success with jobId + duration
  - Partial-apply handling (KI-2):
    - If job 1 (`conference_transcripts`) succeeds + job 2 (`pinecone_query_audit`) fails:
      - Deactivate clone (finally)
      - Snapshot state to `active/verification/radiant-meadow-bison-partial-apply-YYYY-MM-DD.json`
      - HALT with all jobIds + statuses captured
      - DO NOT auto-rollback job 1 — run §5 bounded rollback decision tree only if criteria pass
    - Same logic for {1,2}-succeed + 3-fail
    - Idempotent `CREATE TABLE IF NOT EXISTS` semantics mean re-fire after partial failure re-creates only missing tables (Step 1a probe on re-fire will mark already-created tables as `already-applied`)
finally:
  - Deactivate the clone (always; even on success — clone is one-shot, never leave active)
  - Capture exec ID + final clone state into apply-result JSON
```

### Step 6 — Post-apply receipts (REST, not `bq` CLI)

For each of the 3 new tables:
1. `GET https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/datasets/single_brain_audit/tables/<table_name>` (with SA token) — confirm:
   - HTTP 200
   - `schema.fields` field count + names + types + modes match canonical DDL source exactly
   - Partitioning + clustering specs match (e.g., `timePartitioning.field == "meeting_date"` for `conference_transcripts`)
   - `numRows == "0"` (string per BQ REST contract)
2. **Optional secondary receipt** (L3 inheritance): if `numRows` appears stale, run `jobs.query` with `SELECT COUNT(*) FROM \`high-bee-492616-f4.single_brain_audit.<table>\``; expect `rows[0].f[0].v == "0"`. Canonical evidence remains `tables.get.numRows`.

Capture all receipts into `active/verification/radiant-meadow-bison-apply-result-YYYY-MM-DD.json`. Halt if any of the 3 table-confirmations fails.

### Step 7 — Working-tree audit + commit sequence

Working-tree audit (run `git status --short` and fill brackets; M1 inheritance: list ALL files including INDEX + this plan):
- `[?]` `active/verification/preflight-receipts-radiant-meadow-bison-YYYY-MM-DD.json` (Step 1)
- `[?]` `active/verification/preflight-tables-get-radiant-meadow-bison-YYYY-MM-DD.json` (Step 1a)
- `[?]` `active/verification/radiant-meadow-bison-apply-result-YYYY-MM-DD.json` (Step 6)
- `[?]` `reports/radiant-meadow-bison.md` (status update: `draft v1` → `shipped`, post-Codex-review version bump if applicable)
- `[?]` `reports/INDEX.md` (status column update for this row)

**Apply result JSON MUST include (M2 inheritance)**:
- operator identity (e.g., `askai@chiefaiofficer.com`)
- n8n workflow ID (clone ID for `radiant-meadow-bison-DDL-apply-YYYY-MM-DD`)
- n8n execution ID (from manual trigger fire)
- 3 BigQuery job IDs (one per DDL)
- SA email (`n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`)
- UTC start + end timestamps
- git HEAD at fire time

Per-file commit sequence (one commit per file per CLAUDE.md rule).

---

## §4 — Acceptance criteria (verifiable at exit)

This apply-plan is COMPLETE when ALL of the following are TRUE:

1. `GET .../datasets/single_brain_audit/tables` (REST `tables.list`) returns all 3 new tables in the list
2. `tables.get` against each new table returns schema matching canonical DDL source exactly (field-by-field, types + modes + partitioning + clustering)
3. All 3 new tables have `tables.get.numRows == "0"` (no streaming writes during apply) — canonical evidence
4. Apply scaffold workflow clone is DEACTIVATED (verify via `n8n_get_workflow` `active: false`)
5. `active/verification/preflight-receipts-radiant-meadow-bison-*.json` exists and shows 9/9 PASS
6. `active/verification/preflight-tables-get-radiant-meadow-bison-*.json` exists (Step 1a output)
7. `active/verification/radiant-meadow-bison-apply-result-*.json` exists and shows Step 6 + Step 5 audit-actor evidence
8. **Audit-actor evidence**: apply-result JSON includes operator identity + n8n workflow/exec IDs + 3 BQ job IDs + SA email + UTC timestamps + git HEAD
9. `reports/INDEX.md` row for this slug updated to `shipped`
10. `reports/radiant-meadow-bison.md` header `Status:` updated to `shipped`

---

## §5 — Rollback procedure (bounded decision tree, not raw DROP)

Rollback `DROP TABLE` is allowed ONLY IF the following preconditions ALL pass:

1. Apply-plan #3 (`velvet-harbor-falcon`, U9 backfill workflow) has NOT yet shipped to production (otherwise it references `conference_transcripts` + DSAR outbox)
2. WF-11 has NOT yet had U7 X1-X7 splice land (otherwise it references `conference_transcripts`)
3. All 3 target tables have `numRows == "0"` at rollback decision time
4. `INFORMATION_SCHEMA.VIEWS` scan against `high-bee-492616-f4.single_brain_audit` shows zero views referencing any of the 3 tables:
   ```sql
   SELECT table_name FROM `high-bee-492616-f4.single_brain_audit.INFORMATION_SCHEMA.VIEWS`
   WHERE view_definition LIKE '%conference_transcripts%'
      OR view_definition LIKE '%pinecone_query_audit%'
      OR view_definition LIKE '%dsar_outbox%'
   ```
5. `INFORMATION_SCHEMA.ROUTINES` scan shows zero stored procedures / UDFs referencing any of the 3 tables
6. BigQuery scheduled-queries scan shows no scheduled queries reference any of the 3 tables (via `bigquerydatatransfer.googleapis.com` API)
7. n8n workflow search via `n8n_list_workflows` + body grep shows no other workflow references the 3 table names

**If ALL 7 preconditions pass** → execute rollback:

```sql
DROP TABLE `high-bee-492616-f4.single_brain_audit.conference_transcripts`;
DROP TABLE `high-bee-492616-f4.single_brain_audit.pinecone_query_audit`;
DROP TABLE `high-bee-492616-f4.single_brain_audit.dsar_outbox`;
```

Apply via same SA-JWT one-shot pattern (clone scaffold, swap SQL for the 3 DROPs, activate + trigger + deactivate).

**Expected operator time**: minutes if rollback preconditions are clean; otherwise rollback ESCALATES to a remediation plan per [docs/SingleBrain_SOP_Deviations.md §11 § Reversal-path Phases 1–4](../docs/SingleBrain_SOP_Deviations.md).

**Why DROP is safe under preconditions**: no streaming writes during apply (Step 6 receipt 3 confirms `numRows: "0"`); no downstream consumer queries; no other n8n workflows reference these tables yet. If rows ARE written between apply and rollback (e.g., a downstream consumer activates inadvertently or apply-plan #3 lands writes), rollback escalates to **tombstone-first** per SOP Deviation #11 reversal-path (Phases 1–4) — raw DROP after row writes risks DSAR audit-trail destruction; tombstone-first preserves the audit substrate even during architectural reversal.

---

## §6 — Blast radius assessment (precise control-plane characterization)

| Surface | Affected? | Detail |
|---|---|---|
| `high-bee-492616-f4.single_brain_audit` BQ dataset | ✅ Yes | 3 new tables created; no existing tables touched |
| BQ control plane | ⚠ Yes | 3 new tables reserve future substrate surface; affect `INFORMATION_SCHEMA.TABLES` consumers; create BQ jobs/audit entries; impact dataset's per-day-DDL quota (3 DDL jobs vs apply-plan #1's 2 DDL jobs) |
| BQ runtime behavior | ❌ No | No queries reference these tables yet; no streaming writes; no DML |
| WF-11 production workflow | ❌ No | This apply does not modify WF-11 (U7 splice is out-of-scope) |
| WF-11b-Promote / WF-11b-Commands | ❌ No | No modifications |
| Pinecone namespaces | ❌ No | No Pinecone writes; namespace creation is a separate apply-unit |
| Drive ACLs | ❌ No | No Drive operations |
| Slack channels | ❌ No | No Slack writes |
| n8n artifacts | ⚠ Yes | 1 new workflow clone (`radiant-meadow-bison-DDL-apply-YYYY-MM-DD`) created (left INACTIVE post-apply per Step 5 finally) |
| Cost surface | ⚠ Minimal | 3 new empty BQ tables; storage cost ≈ $0; DDL job cost = 0 (DDL queries free); query cost = 0 until queried |
| Counsel surface | ❌ No | ADR-0007 already ratified counsel sign-off pre-apply; no new policy claim made by this DDL apply |

**Conclusion**: **low blast radius for runtime behavior, but nonzero production-control-plane blast** at slightly higher surface than apply-plan #1 (3 tables vs 2; `conference_transcripts` is THE central verbatim primitive that downstream U7 + U9 + U10 + U17 + U18 ALL reference). Once `conference_transcripts` is live, the verbatim-pivot's BQ substrate foundation exists — apply-plan #3 + future WF-11 X1-X7 splice now have their target. Reversal cost rises after this slice. Operator MUST be aware: this apply-plan is the BQ-substrate-existence threshold.

---

## §7 — Known issues + risks

### KI-1: SOP-Deviation gating on `/batch` Phase 2

`/batch` Phase 2 authorization is GATE OPEN (carry-forward from Night 3 handoff). Operator must ack before fire — OR explicitly invoke the SOP Deviation #11 § "BQ-DDL-only slice carve-out" override (same as brisk-clover-fjord KI-1). Per CLAUDE.md SOP Deviations register discipline: any deliberate override must be logged with who/when/why/compensating-controls. Compensating control for this slice: zero row writes during apply + bounded rollback decision tree §5.

### KI-2: 3 tables vs 2 — multi-statement transactionality

BQ DDL is **not transactional across statements**. If statement 2 (`pinecone_query_audit`) fails after statement 1 (`conference_transcripts`) succeeds, statement 1's table is created and persists (orphan if rollback follows).

**Mitigation**:
- Idempotent `CREATE TABLE IF NOT EXISTS` semantics — re-fire after partial failure re-creates only missing tables
- Step 1a 404-probe — re-fire after partial failure marks already-created tables as `already-applied`, skipping their CREATE
- Step 5 try/finally pattern — clone always deactivates regardless of partial state
- Step 6 post-apply audit reconciles partial state at exit (failing to confirm all 3 tables → HALT exits with diagnostic, not auto-rollback)

Note: this is a STRICTLY HIGHER multi-statement risk than apply-plan #1's 2-table scope. Acceptance is operator-eyes-on at fire-time.

### KI-3: Schema-vs-spec drift surface

The canonical DDL source for all 3 tables is [reports/conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) at the specified line ranges (§1 in-scope). If the spec mutates between this apply-plan's draft and fire, the apply MUST re-read the source at Step 2.4 (substrate-truth-aware authoring, not predicted-shape per ADR-0006).

The schema spec file's `Status:` header is currently `draft — pending PR-2 review` (line 8 of source spec). Apply-plan SHA pin at fire-prep: capture spec file SHA into apply-result JSON for forensic reconstruction.

**Note**: The schema spec had a prior BQ-identifier drift (unqualified `caio-engagements.*` → qualified `high-bee-492616-f4.single_brain_audit.*`) reconciled 2026-05-25 (per spec file's lines 16–17 BQ identifier discipline note — substrate-correction commit, 8th in-session ADR-0006 asker). All 3 DDLs this plan applies use the post-reconciliation qualified identifier.

### KI-4: SA-JWT scaffold mutation risk

Same as brisk-clover-fjord KI-4. The scaffold workflow has been INACTIVE since P2-DDL-Apply (2026-04-29, exec 22714). Step 2's KI-4 invariants check (item 3) MUST diff the source scaffold node content against last-known-good P2-DDL-Apply invariants:

- SA PEM vars: `$vars.SA_PEM_B64_1`, `$vars.SA_PEM_B64_2`, `$vars.SA_PEM_B64_3`
- BigQuery scope: `https://www.googleapis.com/auth/bigquery`
- JWT aud + token endpoint: `https://oauth2.googleapis.com/token`
- BigQuery jobs endpoint: `https://bigquery.googleapis.com/bigquery/v2/projects/${PROJECT_ID}/queries`
- HTTP JSON-body mode: `helpers.httpRequest` raw
- No unexpected connections

After patch, clone diff against pre-patch snapshot must show only SQL-payload + workflow-name changes. Any other diff → HALT.

### KI-5: BQ ground-truth identifier discipline

All 3 DDLs in this plan target `high-bee-492616-f4.single_brain_audit.*` (audit substrate). The `caio-engagements` GCP project DOES NOT EXIST (HTTP 404 per MEMORY `7317 GCP Project caio-engagements empirically does not exist`). `caio-engagements` remains canonical ONLY as a **Pinecone namespace name** — never as a BQ project.

If a future operator decision provisions an actual `caio-engagements` BQ project (e.g., for verbatim-substrate isolation per the phantom DSAR SA referenced in schema spec lines 392–395), this apply-plan must be re-evaluated — the 3 tables here might need to MOVE (BQ supports table-copy via `tables.copy`, not in-place rename across projects). Surfaced explicitly so the decision isn't silent.

### KI-6: `pinecone_query_audit` partitioning + clustering choice (potential Codex review item)

Per spec lines 267–268: `PARTITION BY DATE(query_at) CLUSTER BY requester_email, namespace`. This choice optimizes for time-bounded operator-dashboard queries (Unit U18) + per-requester anomaly detection (denied_authz_mismatch rate alerts). If actual analyzer-read query patterns diverge (e.g., heavy `WHERE result_class='bypass_attempt'` scans across all-time), the clustering choice may be suboptimal.

**Disposition**: surfaced for Codex R1 review. This apply-plan ships with the spec-author-chosen clustering; if Codex objects, defer to v2 revision before fire.

### KI-7: `dsar_outbox` schema dependency on U10 citation-resolver shape

The `dsar_outbox.target_chunk_ids` field is `ARRAY<STRING>` (per spec line 305) — the assumption is U10 citation-resolver returns chunk-ID-shaped tombstone targets. If U10's not-yet-applied design instead produces a richer tombstone shape (e.g., per-chunk metadata at delete time), the schema may need a forward-compat amendment.

**Disposition**: forward-dependency the operator should be aware of, NOT a fire-blocker for this DDL apply. Schema is additive — a later `ALTER TABLE ADD COLUMN` is possible if U10 reveals a need (subject to CLAUDE.md L101 `DEFAULT` clause gotcha — omit `DEFAULT` on additive columns).

---

## §8 — Adversarial-review queue (claudex loop)

**Round 1 — TBD**: Direct `mcp__validate-plans-and-brainstorm-ideas__codex` invocation post-authoring (per MEMORY `feedback_claudex_review_scope_v1.md`: scoped per-plan reviews go via direct MCP, NOT `/claudex:plan` which would overwrite project-root PLAN.md = Bundle Spec v0).

**Convergence criterion**: Codex LGTM OR N round-limit hit OR explicit operator override.

**Pre-claudex-loop checklist**:
- ✅ U8a canonical schema spec exists (substrate-corrected) — verified
- ✅ ADR-0002 + Deviation #11 + ADR-0007 substrate-grounded — verified at commits `0c46ece` / `02bf671` / `2a463d4`
- ✅ ADR-0006 enforcement plumbing landed (commits `67439a6` / `32630ec` / `a907494`)
- ✅ Parent apply-plan H2 flipped (commit `624168d`)
- ✅ Sibling apply-plan #1 (`brisk-clover-fjord`) v2 shipped 18/18 Codex findings — template inheritance is post-review
- ✅ Operator authored A2 scope dispatch instruction 2026-05-26 ~15:25 GMT+8

**Adversarial-review queue questions** (pre-load Codex Round 1 with these probes):

1. **3-table multi-statement BQ job partial-failure handling**: Is the Step 5 try/finally + `CREATE TABLE IF NOT EXISTS` idempotency adequate, or does the partial-apply window need a forward state-machine (e.g., write a marker row to a yet-uncreated tracking table)? Risk: if statement 3 fails after 1+2 succeed, the operator's mental model of "all-or-nothing" diverges from reality.

2. **`pinecone_query_audit` clustering choice vs actual analyzer-read query shapes**: Does `CLUSTER BY requester_email, namespace` match the U18 dashboard's actual filter patterns? Are there other plausible read paths (e.g., DSAR audit trail forensic reads filtering by `event_type='dsar_cascade_fire'`) that would prefer a different clustering?

3. **`conference_transcripts.client_slug` bridge column applied at table-CREATE vs deferred to first-write**: The schema spec creates the column at table-creation time. Wave 3 decommission criteria (4 AND-ed conditions per ADR-0002) defer the column drop. Is creating the column NOW the right move, or should we apply a 2-stage plan (Stage 1 = bare-bones substrate without bridge; Stage 2 = ADD COLUMN bridge after U16 lands)?

4. **`dsar_outbox` rollback semantics if it's been written to before rollback**: §5 precondition 3 requires `numRows == "0"`. But the outbox is specifically designed to capture in-flight DSAR state — a row could land in this table BEFORE WF-11 splice (e.g., if a DSAR fulfillment manually triggers via U17 in a window where outbox exists but downstream consumers don't). Does precondition 3 catch all DSAR durability concerns, or does the rollback decision tree need a 4th-class precondition specifically for outbox tables?

5. **Apply-plan #1 + #2 parallel-apply race on the scaffold workflow**: §0 + §1 + §3 Step 0 claim no race because each plan clones independently. But if operator launches both plans concurrently AND uses the n8n UI to clone (manual operator path) AND the second clone-rename collision happens before the first one completes, is the failure mode bounded? Or does the contract need to say "use MCP `clone_workflow` only, not UI"?

6. **`participant_consent_map` JSON shape at table-create time**: The DDL declares this as `JSON` type. BQ JSON type vs `STRING` storage — does the spec author choose JSON deliberately? Pinecone metadata excludes this field (per spec line 203 — too large), so the BQ side is the only consumer; JSON type enables `JSON_EXTRACT` queries post-write. Confirm this is intentional.

7. **Audit-actor evidence (Step 7 / criterion 8) at parallel-apply time**: If apply-plans #1 + #2 both fire in the same window, do their respective apply-result JSONs need to cross-reference each other for forensic completeness? Currently the JSON is per-plan-isolated.

8. **§5 §6 §7 KI-2 mitigation completeness**: Is the partial-apply mitigation list sufficient, or is there a class of failure (e.g., scaffold-side credential rotation mid-fire) that breaks the idempotent re-fire assumption?

---

## §9 — Codex findings disposition (populated post-Round-1)

**TBD** — Round 1 to be invoked via `mcp__validate-plans-and-brainstorm-ideas__codex` post-authoring. Thread ID + finding count + disposition table will populate this section in v2 after Codex review fires.

Severity rubric will mirror brisk-clover-fjord §9 (CRITICAL / HIGH / MEDIUM / LOW). Acceptance criterion: ≥90% accept rate per brisk-clover-fjord precedent (18/18 = 100%).

---

## §10 — Cross-references

- **Sibling apply-plan #1**: [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) (template; 18/18 Codex findings accepted v2)
- **Sibling apply-plan #3**: `reports/velvet-harbor-falcon.md` (authored in parallel with this plan; verbatim backfill workflow build)
- **Parent apply-plan**: [reports/apply-plan-verbatim-pivot-wave-a.md](apply-plan-verbatim-pivot-wave-a.md) (H2 flipped commit `624168d`)
- **U8a canonical DDL source**: [reports/conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) — lines 39–86 (`conference_transcripts`), lines 240–270 (`pinecone_query_audit`), lines 299–321 (`dsar_outbox`)
- **U9 spec (forward-dependency for apply-plan #3)**: [reports/wf-verbatim-backfill-workflow-spec.md](wf-verbatim-backfill-workflow-spec.md) (commit `28bf627`)
- **C5 fixture**: `active/verification/fixtures/verbatim-pivot-seed.json` (commit `9000c4b`)
- **SA-JWT scaffold**: workflow `9HBb8qpLat1hdVnL` (P2-DDL-Apply, INACTIVE, last-known-good body confirmed 2026-05-25 23:18 GMT+8 per brisk-clover-fjord §2 row 9)
- **ADR-0002 (verbatim-pivot authority)**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md)
- **ADR-0006 (registry-vs-target discipline)**: [docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md](../docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md) — discipline this apply-plan's §2 + §3 Step 1a + §7 KI-3/KI-5 self-apply
- **ADR-0007 (counsel sign-off)**: [docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md](../docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md) (commit `2a463d4`)
- **SOP Deviation #11**: [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11
- **CLAUDE.md (project ground-truth)**: [CLAUDE.md](../CLAUDE.md) — BQ ALTER ADD COLUMN gotcha (L101); n8n HTTP Request v4.4 JSON gotcha; SA-JWT one-shot pattern; "separate commits per file" rule; ADR-0006 target-existence probe
- **`sb-preflight-receipts` skill**: [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md)
- **SA-JWT one-shot pattern**: MEMORY `feedback_sa_jwt_oneshot_workflow_pattern.md`
- **Live-surface receipts discipline**: MEMORY `feedback_live_surface_receipts.md`
- **`validate_node` pre-apply discipline**: MEMORY `feedback_validate_node_pre_apply.md`
- **Direct MCP scoped review pattern**: MEMORY `feedback_claudex_review_scope_v1.md`
- **Source plan**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) §U8a (canonical 16-PR verbatim-substrate-pivot)

---

## Provenance

- **Author**: Claude Opus 4.7 session, interactive sub-agent dispatch from main Claude session (NOT `/sb-autonomous-loop` — per operator's 2026-05-25 Night G4 zoom-out directive "stop spawning loops tonight" preserved in Tracker #24 + MEMORY `feedback_g4_zoom_out_pattern.md`).
- **Operator**: askai@chiefaiofficer.com (josh@chiefaiofficer.com).
- **Operator decision that led to this plan**: 2026-05-26 ~15:25 GMT+8 — operator chose "Author A2 + A3 + A4 apply-plan slices first" after parent apply-plan H2 (counsel ack) flipped to ✅ at commit `624168d`.
- **Parent commit chain that unblocked this authoring**: `d640407` (counsel response archival in SOP Deviation §11) → `2a463d4` (ADR-0007) → `624168d` (parent H2 flip) → `9360615` (brisk-clover-fjord §2 row 6 sync — 11th in-session ADR-0006 asker, resolved).
- **Dispatch instruction shape**: parallel sub-agent dispatch from main Claude session (sibling `velvet-harbor-falcon` authored concurrently; parent apply-plan coordinates; this plan does NOT directly coordinate with siblings — independence per §1 parallelism contract).
- **v1 drafted**: 2026-05-26 ~15:40 GMT+8 (this file).
- **Branch**: `feature/wf-11-meet-recording-sync`.
- **Pre-build Gate evaluation**: this apply-plan does NOT propose a new primitive — it is a work-order for already-Pre-build-Gate-passed substrate primitives (parent apply-plan-verbatim-pivot-wave-a passed Q1+Q2+Q3 ✅ per its Purpose section). Apply-plans are governed by Tracker #19/#20/#21 which already passed the Pre-build Gate for the underlying tables (U8a substrate primitives). Per CLAUDE.md ## Vocabulary "Pre-build Gate vs other disciplines" orthogonality: Pre-build Gate gates existence ("should this artifact be built at all?"), apply-plans gate execution ("how do we fire the already-approved-to-exist build?"). No fresh Pre-build Gate fire needed for this artifact.
- **ADR-0006 self-application at authoring time**: every "Apply prerequisites" row, every "Cross-references" link, every BQ identifier, every spec line-range citation in this v1 has been existence-probed against the live tree (via Read of brisk-clover-fjord + Read of the canonical schema spec) before insertion. No predicted-shape authoring. The 12th in-session ADR-0006 self-apply (counting brisk-clover-fjord's resolution at commit `9360615` as the 11th).
