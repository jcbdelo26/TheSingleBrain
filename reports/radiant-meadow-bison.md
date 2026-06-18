# Apply-Plan #2 — BQ DDL: `conference_transcripts` + `pinecone_query_audit` + `dsar_outbox`

**Slug**: `radiant-meadow-bison` (apply-plan series #2 of 3 for verbatim-substrate-pivot Wave A apply)
**Status**: ✅ SHIPPED (2026-05-27T12:49Z) — all 3 tables created clean (`conference_transcripts`/`pinecone_query_audit`/`dsar_outbox`) in `high-bee-492616-f4.single_brain_audit` (location US); `tables.get` 200 + `numRows=0` + field counts 24/15/14 matching canonical spec; BQ job IDs `job_Kv55jalA6Dq6fK_v0c7637eM1DNB` / `job_j3nv8weTIyfufsQYn8KQH6Z8qwpx` / `job_3ACZpRgtgj27phQyEFHyX2KpYa54`; clone `zo2UO4KTTOnkIg5Q` deactivated; apply-result receipt at [`active/verification/radiant-meadow-bison-apply-result-2026-05-27.json`](../active/verification/radiant-meadow-bison-apply-result-2026-05-27.json). Pre-fire: A1 sibling `not_fired` (Step 0 Option C); Step 1a 404 re-probe ALL-3-404 GO (exec 70513). Prior history: draft v2 — Codex R1 complete + 8 of 10 fixes folded in (2026-05-27). 8 Claude-authorable fixes applied: R1-F1 (`IF NOT EXISTS` payload transform §3 Step 2.4), R1-F3 (sandbox DDL receipt §3 Step 4a + prereq row 18), R1-F5 (clustering fire-gate conditional §7 KI-6), R1-F6 (DSAR in-flight rollback precondition §5.8), R1-F7 (sibling_apply_context §3 Step 7), R1-F8 (synchronous `/queries` jobId capture + `JOBS_BY_PROJECT` recovery §3 Step 5; amended 2026-05-27 Option-1 post scaffold inspection), R1-F9 (location binding §3 Step 4a/5), R1-F10 (MCP-clone-only §3 Step 5). **Track-1 CLOSED 2026-05-27**: R1-F2 (spec ratified off draft) + R1-F4 (consent fields `NOT NULL`, commit `42b040f`) both landed; the acknowledgment gate (rows 16/17) is now ✅ SATISFIED_BY_CLIENT_SUBSTITUTION — closed by **client written ingestion authorization**, operator-accepted (SOP §11 § Client acknowledgment; caveat: CAIO-counsel re-review NOT performed, routed to client). All 10 R1 findings dispositioned + applied. Disposition in §9. **`/batch` Phase 2 S1 also satisfied 2026-05-27** (operator written OK, full Wave A). **Remaining A2 fire gates are fire-prep receipts only** (rows 8/11/12/13/14/15/18). Authored 2026-05-26; v2 fixes + Track-1 + S1 2026-05-27.
**Branch**: `feature/wf-11-meet-recording-sync`
**Authorization**: SOP Deviation #11 (verbatim-pivot, 2026-05-24) + ADR-0002 (substrate owns verbatim, Drive ephemeral) + ADR-0007 (counsel sign-off, 2026-05-26)
**Sibling apply-plans**:
- Apply-plan #1: [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) (`conference_transcripts_quarantine` + `conference_doc_reachability_audit` — v2 shipped 18/18 Codex findings)
- Apply-plan #3: `velvet-harbor-falcon` (verbatim backfill workflow build; authored in parallel)
- Parent: [reports/apply-plan-verbatim-pivot-wave-a.md](apply-plan-verbatim-pivot-wave-a.md)
**Codex review provenance**: Round 1 fired 2026-05-27 via direct `mcp__validate-plans-and-brainstorm-ideas__codex` (read-only sandbox) per MEMORY `feedback_claudex_review_scope_v1.md`. Thread ID `019e6833-24b8-7ed0-a2ac-de9506cd1b35`. Findings + disposition in §9.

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
| 7 | `/batch` Phase 2 operator OK | ✅ SATISFIED (2026-05-27) — operator written OK for full Wave A (A1–A6), recorded verbatim in `docs/SingleBrain_SOP_Deviations.md` §11 § `/batch` Phase 2 authorization + parent apply-plan S1 row flipped. Genuinely satisfied, NOT deviation-overridden. | [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11 § `/batch` Phase 2 authorization |
| 8 | `sb-preflight-receipts` skill fires against fixture and returns 9/9 PASS | ⏳ TO RUN at fire-prep | [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md) |
| 9 | Apply scaffold workflow `9HBb8qpLat1hdVnL` exists + INACTIVE + last-known-good shape unchanged | ✅ probed 2026-05-25 23:18 GMT+8 (per brisk-clover-fjord §2 row 9). Re-probe at fire-prep (KI-4 invariants below) | n8n MCP |
| 10 | Tracker row #18 (Drive ingest deferred, next-review 2026-05-26) reviewed | ⏳ inherited from brisk-clover-fjord — reviewed-or-not status carries forward | [docs/SingleBrain_DecisionActionTracker.md](../docs/SingleBrain_DecisionActionTracker.md) row #18 |
| 11 | BQ target dataset `high-bee-492616-f4.single_brain_audit` exists + location recorded | ⏳ TO VERIFY at fire-prep via `datasets.get` REST | BQ Setup Guide §1; live `tables.list` confirms hosting `conference_ledger` |
| 12 | SA-JWT mint succeeds for BigQuery scope | ⏳ TO RUN at fire-prep via 1-node smoke test against scaffold's exact JWT-builder pattern | Scaffold body lines 11–30 |
| 13 | SA IAM supports `bigquery.jobs.create`, `bigquery.tables.get`, `bigquery.tables.list`, `bigquery.tables.create`, `bigquery.tables.delete` at `high-bee-492616-f4.single_brain_audit` | ⏳ TO VERIFY at fire-prep via `iam.testIamPermissions` REST call | SA IAM doc per CLAUDE.md DWD granted-scope list (BQ uses SA-IAM not DWD per CLAUDE.md vocabulary) |
| 14 | BQ jobs quota / billing state green | ⏳ TO VERIFY at fire-prep via `projects.locations.regions.quotas.list` OR billing console | CLAUDE.md note re: BQ sandbox tier blocking |
| 15 | **Apply-plan #1 (`brisk-clover-fjord`) state acknowledged** (per parallelism contract §1 closure) | ⏳ ACK at fire-prep — operator confirms whether #1 has fired, is firing concurrently, or is deferred. State affects rollback decision tree §5 precondition (1)+(2). | [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) header `Status:` field |
| 16 | **Canonical schema spec ratified OR explicit draft-SHA override** (Codex R1-F2) | ✅ SATISFIED_BY_CLIENT_SUBSTITUTION (2026-05-27) — spec header moved to `RATIFIED`; acknowledgment gate closed by client written ingestion authorization, operator-accepted. **CAIO-counsel-specific re-review of the NOT NULL edit was NOT performed** — the originally-scoped counsel touch was substituted by the client ack (see `docs/SingleBrain_SOP_Deviations.md` §11 § Client acknowledgment + its Residual-risk note) | [reports/conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) header |
| 17 | **Consent-field nullability resolved** (Codex R1-F4) — `participant_consent_status` + `participant_consent_map` `NOT NULL` landed in the canonical spec | ✅ SATISFIED_BY_CLIENT_SUBSTITUTION (2026-05-27) — both fields `NOT NULL` (commit `42b040f`); acknowledgment gate closed by client written authorization, operator-accepted. **CAIO-counsel-specific re-review of the NOT NULL edit was NOT performed** — substituted by client ack (SOP §11 § Client acknowledgment + Residual-risk note). Backfill uses existing `deferred_review` sentinel (spec line 119); BQ enforces null-ness, producer+U9 enforce non-empty-object app-side | [reports/conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) consent-fields DDL |
| 18 | **Exact-final-payload sandbox DDL receipt GREEN** (Codex R1-F3) — the post-`IF NOT EXISTS` SQL parses + creates against a sandbox dataset / temp table names via the same SA-JWT code path, then sandbox tables dropped | ⏳ TO RUN at fire-prep (Step 4a below) | §3 Step 4a; canonical spec sandbox-dry-run requirement lines 402 + 414 |

**Apply does NOT fire until rows 8 + 10 + 11 + 12 + 13 + 14 + 15 + 18 are verified at fire-prep.** Authorization/governance gates are now ALL ✅: row 6 (counsel State A, 2026-05-26 per ADR-0007); row 7 (`/batch` Phase 2 OK, 2026-05-27 — genuinely satisfied for full Wave A, NOT deviation-overridden); rows 16 + 17 (consent-NOT-NULL acknowledgment, 2026-05-27 — client written authorization, operator-accepted, SOP §11 § Client acknowledgment). Row 9 was ✅ at brisk-clover-fjord draft v2 — re-probe expected to remain ✅ at fire-prep. **Remaining gates are operational fire-prep only**: `sb-preflight-receipts` 9/9 (row 8) + live BQ probes — dataset/location (row 11), SA-JWT mint (row 12), IAM permissions (row 13), quota/billing (row 14), sibling-state ack (row 15), sandbox DDL receipt (row 18).

### Track-1 Operator Decision (Codex R1-F2 + R1-F4) — CLOSED 2026-05-27 (client acknowledgment)

**STATUS UPDATE (2026-05-27, gate closed)**: Both Track-1 gates are now ✅. The canonical-spec `NOT NULL` edit landed at commit `42b040f`, and the acknowledgment that was held pending is now satisfied. The client provided a written ingestion authorization ("We acknowledge the needed receipts for single brain's database and we approve access in ingesting our data. Proceed with A2."), which the operator (Josh) accepted as the satisfying sign-off for rows 16/17. **Honest-record caveat**: this routes the acknowledgment to the *client* (data-controller) rather than to CAIO counsel; the original gate was scoped as a counsel eyes-on touch of the ADR-0007-signed surface. The substitution is recorded transparently in `docs/SingleBrain_SOP_Deviations.md` §11 § Client acknowledgment (2026-05-27) — including the caveat that CAIO counsel did not separately re-review the `NOT NULL` edit. The original decision text is preserved below for audit lineage.

---

> **SUPERSEDED PRE-CLOSURE HISTORY (retained for audit lineage)** — the text below was the open-decision framing BEFORE the 2026-05-27 closure described in the STATUS UPDATE above. Both gates are now ✅. Do not read the `⛔` / `draft — pending PR-2 review` / "require an operator decision" language below as current state.

Two HIGH findings touch the **canonical schema spec** (`conference-transcripts-bq-pinecone-schema.md`), not just this apply-plan, so they require an operator decision before A2 fires:

- **R1-F2 (draft-spec fire)**: the schema spec header is `draft — pending PR-2 review`. Firing A2 creates live tables from a schema that PR-2 could still change. **Decision needed**: ratify PR-2, OR issue an explicit override — "apply from draft schema SHA `<sha>` despite pending PR-2 review" — captured in the apply-result JSON + a one-line SOP Deviation note.
- **R1-F4 (consent fields nullable, compliance-load-bearing)**: `participant_consent_status` + `participant_consent_map` are nullable in the DDL (spec 68-69) but the spec body says they are required-non-empty on every row (spec 112-119). As written, a future writer could insert a transcript row with no consent evidence — an R7 P9 / DSAR audit gap.

  **Open question RESOLVED by the spec itself** (2026-05-27 Track-1 prep): the backfill-consent path is already specified. Spec line 119: *"Pre-Apr-2026 meetings backfilled by U9 have `participant_consent_status='deferred_review'` and route through U17 affirmative-US gate."* So the consent-unknown sentinel ALREADY EXISTS as a first-class enum value (`deferred_review`) — backfill rows are not consent-NULL, they are consent-`deferred_review` pending the U17 gate. No new sentinel convention needs inventing; the DDL just isn't *enforcing* what the spec body already mandates. (Note: A4/`velvet-harbor-falcon` does NOT currently mention consent at all — it must populate `participant_consent_status='deferred_review'` + a non-empty `participant_consent_map` sentinel for backfilled rows; flagged as an A4-side gap to fix when A4 reaches R1, separate from this A2 DDL.)

  **Proposed canonical-spec edit (operator to ratify — NOT applied by Claude, since this is a counsel-signed contract)**:
  ```sql
  -- spec lines 68-69, change FROM:
  participant_consent_status STRING,                   -- enum: 'all_consented' | 'mixed_consent' | 'deferred_review'
  participant_consent_map    JSON,                     -- per-attendee consent state; required non-empty per R7 P9
  -- TO:
  participant_consent_status STRING NOT NULL,          -- enum: 'all_consented' | 'mixed_consent' | 'deferred_review' (backfill rows use 'deferred_review' per line 119)
  participant_consent_map    JSON   NOT NULL,          -- per-attendee consent state; required non-empty per R7 P9 (backfill rows carry a non-empty sentinel map; BQ enforces NOT NULL, app-side enforces non-empty-object)
  ```
  BQ enforces `NOT NULL` at insert; it does NOT enforce JSON-object non-emptiness — so the producer (WF-11 X4) and the A4 backfill MUST keep their app-side non-empty-object validation. The `NOT NULL` closes the silent-empty-consent gap; the app-side check closes the empty-object gap. Together they make spec-line-119's mandate enforceable instead of advisory.

Both gates feed each other: the R1-F4 `NOT NULL` change IS a PR-2 schema edit, so ratifying the proposed edit above resolves R1-F4 AND moves the spec off `draft — pending PR-2 review` (R1-F2) in one action. **What Claude needs from operator**: a go to apply the proposed 2-line edit to `conference-transcripts-bq-pinecone-schema.md` + mark its header ratified (or a draft-SHA override decision if you want to fire before PR-2 formally closes).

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

   **`IF NOT EXISTS` apply-payload transform (Codex R1-F1)**: the canonical spec writes plain `CREATE TABLE`, but the APPLY PAYLOAD must transform each of the 3 statements to `CREATE TABLE IF NOT EXISTS` — this is what makes the §5 / §7 KI-2 partial-apply recovery story true (re-fire after a partial failure no-ops the already-created tables instead of erroring). The transform is apply-payload-only: do NOT edit the canonical spec to add `IF NOT EXISTS` (the spec stays plain `CREATE TABLE`; the idempotency is an apply-time concern, not a schema-definition concern). Verify the transform is present on all 3 statements at Step 4 dry-run.
5. Update the `runDDL` invocation list from prior 3-step to 3-step (same arity; different statements). Update return-value shape: `ddl_results: {step1, step2, step3}` where each entry holds `{table, jobId, durationMs, status}`.

**No `DEFAULT NULL` clauses in any of the 3 DDLs** — confirmed by inspection of source spec lines (no `DEFAULT` keyword appears in any column definition for the 3 in-scope tables). CLAUDE.md L101 gotcha bypassed.

### Step 3 — `validate_node` + `tools_documentation` R3 gate

Per MEMORY `feedback_validate_node_pre_apply.md`: live MCP schema verification against the patched Code node. Confirm credential references + return-array shape + `helpers.httpRequest` invocation pattern. Halt if any blocker.

**n8n HTTP Request v4.4 JSON gotcha cross-check**: this scaffold uses Code-node `helpers.httpRequest` raw, not n8n HTTP Request v4.4 node. CLAUDE.md gotcha re: `specifyBody: "json"` + `jsonBody: "={\"key\":\"value\"}"` DOES NOT apply. Apply-plan #3 (`velvet-harbor-falcon`) — which builds a new workflow with n8n HTTP Request nodes for streaming/DML operations — MUST apply the v4.4 gotcha. Surfaced here for cross-plan continuity.

### Step 4 — `validateOnly: true` dry-run (after patch payload built but BEFORE applied to clone)

`n8n_update_partial_workflow` with `validateOnly: true` against the cloned workflow, applying the patch payload from Step 2.4–2.5. Confirm `valid: true, operationsToApply: <n>` returns. Halt if `valid: false`.

**Only after dry-run is GREEN**: apply the patch to the clone (drop `validateOnly`, fire `update_partial_workflow` for real). Then `n8n_get_workflow` the clone and diff against the Step 2.2 last-known-good snapshot — expected mutation is SQL-payload + name only; flag any other diff.

### Step 4a — Exact-final-payload sandbox DDL receipt (Codex R1-F3; FIRE-BLOCKING — prerequisite row 18)

`n8n_update_partial_workflow validateOnly` confirms the n8n operation shape, NOT that BigQuery will parse + execute the SQL. The first true BQ parser/runtime validation must NOT be production (a syntax / type / location error mid-fire would partial-create tables). So before the real Step 5 fire, run the EXACT final SQL payload (post-`IF NOT EXISTS` transform) through the same SA-JWT code path against a sandbox:

1. Build a sandbox variant of the 3 DDLs targeting temp table names in the same dataset (e.g., `conference_transcripts__sbx_YYYYMMDD`, `pinecone_query_audit__sbx_YYYYMMDD`, `dsar_outbox__sbx_YYYYMMDD`) — identical schema + partition + cluster specs, `IF NOT EXISTS` included.
2. Fire via the cloned scaffold (or a throwaway sub-clone) — confirm all 3 sandbox `CREATE`s parse and return `status.state == DONE` with no `errorResult`.
3. `tables.get` each sandbox table → HTTP 200, schema matches, `numRows == "0"`.
4. **DROP all 3 sandbox tables** (same SA-JWT path) and confirm 404 on re-`tables.get`.
5. Capture into `active/verification/preflight-sandbox-ddl-radiant-meadow-bison-YYYY-MM-DD.json`. **Halt Step 5 if any sandbox CREATE fails to parse/execute** — that is the production failure caught pre-production.

**Location binding (Codex R1-F9)**: in BOTH the sandbox fire (Step 4a) and the real fire (Step 5), the BQ `jobs` request MUST set `configuration.query.location` (or the job-level `location`) equal to the `single_brain_audit` dataset location captured in §2 row 11 — OR explicitly prove the dataset is in the scaffold's default query location. A location mismatch fails the DDL. Record the resolved location in both receipt JSONs.

### Step 5 — Apply (activate + manual trigger + deactivate-as-finally; per H4 + H6 fixes inherited from brisk-clover-fjord)

**Wrap the entire step in a try/finally pattern**:

```
try:
  - Activate the clone
  - Manual trigger via n8n UI (preferred) or MCP `n8n_test_workflow`. **Clone discipline (Codex R1-F10)**: the clone itself MUST be created via n8n MCP (`clone_workflow`), NOT the n8n UI; the UI is permitted ONLY to trigger the already-cloned + patch-validated workflow ID here. This forecloses the parallel-apply rename-collision race in §1 (concurrent #1+#2 fires).
  - **Scaffold transport reality (resolved 2026-05-27 via read-only scaffold inspection — preflight receipt `preflight-receipts-radiant-meadow-bison-2026-05-27.json`)**: the cloned scaffold `9HBb8qpLat1hdVnL` calls the **synchronous `/queries` endpoint (`jobs.query`)**, NOT async `jobs.insert`. `jobs.query` runs the statement and returns `jobReference.jobId` **synchronously in the same response** — there is no submit-then-poll gap. This is the proven-good P2-DDL-Apply path (3 CREATE TABLE in 1.95s, exec 22714, 2026-04-29); do NOT switch it to `jobs.insert` (that would lose the untouched-since-P2 property + require fresh R3 validation for a recovery edge case the synchronous path largely removes — Option 1 per operator decision 2026-05-27).
  - For EACH of the 3 DDLs (executed as 3 separate synchronous `jobs.query` calls per H6 discipline):
    - **`jobId` is auto-generated by `jobs.query`** — a deterministic per-statement `jobId` CANNOT be set on this endpoint (R1-F8 amended: the original deterministic-jobId recommendation assumed `jobs.insert`; it does not apply to `/queries`).
    - Read exec output for that DDL invocation
    - Extract BigQuery `jobReference.jobId` + `jobComplete` + `statistics.query.statementType` from the synchronous response (the scaffold already returns these per its `runDDL` return shape)
    - Assert `jobComplete == true` and no error in the response (synchronous — no separate `jobs.get` poll needed; the scaffold's try/catch already captures `error` + `httpCode`)
    - Record per-statement success with jobId + duration + statementType (expect `CREATE_TABLE`)
    - **Transport-failure recovery (Codex R1-F8, amended for `/queries`)**: if the n8n/HTTP response is lost after the synchronous call returns but before capture (network drop on the response leg), recover via `INFORMATION_SCHEMA.JOBS_BY_PROJECT` filtered by **time window + SA email (`n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`) + `statement_type='CREATE_TABLE'` + the target table name in `query` text** BEFORE re-submitting — no deterministic-jobId prefix is available, so the filter is timestamp+SA+statementType+table-name-match instead. `CREATE TABLE IF NOT EXISTS` idempotency (KI-2) means even a duplicate re-submit no-ops the already-created table, so the recovery is belt-and-suspenders: the audit gap (criterion 8 requires the BQ job ID) is closed by the INFORMATION_SCHEMA lookup recovering the auto-generated jobId.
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
- 3 BigQuery job IDs (one per DDL) — auto-generated by `jobs.query` and captured from the synchronous response per Step 5 R1-F8 (deterministic-jobId N/A on `/queries`; INFORMATION_SCHEMA recovery by time+SA+statementType+table-name if response lost)
- SA email (`n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`)
- UTC start + end timestamps
- git HEAD at fire time
- resolved BQ dataset `location` (Codex R1-F9)
- `sibling_apply_context` (Codex R1-F7): for concurrent/coordinated fire with apply-plan #1 (`brisk-clover-fjord`), record `{sibling_slug, sibling_state, sibling_operator_or_session, sibling_workflow_id, sibling_exec_id, sibling_apply_result_path}` — OR `{sibling_state: "deferred"|"not_fired"}` if #1 is not firing in this window. Lets the two per-plan apply-result JSONs reconstruct the coordinated live-fire window forensically.
- sandbox DDL receipt path (Step 4a, Codex R1-F3): `active/verification/preflight-sandbox-ddl-radiant-meadow-bison-YYYY-MM-DD.json`
- schema-spec SHA + ratification state (Track-1 R1-F2): the canonical-spec SHA pinned at fire-prep + whether it was PR-2-ratified or draft-SHA-overridden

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
8. **DSAR in-flight negative check (Codex R1-F6)** — `dsar_outbox` is specifically designed to capture in-flight DSAR state, so `numRows == "0"` (precondition 3) catches *written* rows but NOT a DSAR/manual-fulfillment path that is about to write. Confirm: no open DSAR ticket/workflow/manual fulfillment has entered the cascade/delete phase, AND no U17/U8b DSAR processor is active or queued. If any DSAR path is in-flight against this dataset, rollback ESCALATES to tombstone-first per SOP Deviation #11 reversal-path regardless of current `numRows`.

**If ALL 8 preconditions pass** → execute rollback:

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

The schema spec file's `Status:` header is now `RATIFIED` (2026-05-27) — moved off `draft — pending PR-2 review` by the Track-1 closure (see §2 rows 16/17). Apply-plan SHA pin at fire-prep: capture spec file SHA into apply-result JSON for forensic reconstruction.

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

**Disposition**: Codex R1 confirmed this as MEDIUM (R1-F5) — `requester_email, namespace` may scan more than needed for forensic/event reads filtering by `result_class`, `event_type`, or `related_record_id`. **Fire-gate conditional**: before A2 fires, EITHER (a) attach the U18 operator-dashboard query inventory proving `requester_email, namespace` is the dominant filter — keep clustering as-is; OR (b) amend the canonical spec clustering to a broader audit shape (e.g., `CLUSTER BY requester_email, result_class, event_type, related_record_id`). This is NOT independently blocking if (a) is produced; if neither (a) nor (b) is resolved by fire-prep, default to (a)'s inventory check. The choice rides with the Track-1 schema-ratification action (it's a canonical-spec clustering edit).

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

## §9 — Codex findings disposition (Round 1 complete)

**Round 1**: fired 2026-05-27 via direct `mcp__validate-plans-and-brainstorm-ideas__codex` (read-only sandbox, approval-policy `never`). Thread ID `019e6833-24b8-7ed0-a2ac-de9506cd1b35`. Reviewer read `radiant-meadow-bison.md` + canonical schema spec in full; skimmed `brisk-clover-fjord.md` + CLAUDE.md gotchas. All 8 pre-seeded §8 probes engaged.

**Severity count**: 0 CRITICAL / 4 HIGH / 5 MEDIUM / 1 LOW.
**Verdict**: READY-WITH-FIXES. Biggest blocker: draft canonical schema + missing exact-payload sandbox DDL receipt before production fire (findings R1-F2 + R1-F3).

**Citation check (PASS)**: all three table line-range citations resolve and match the canonical spec (`conference_transcripts` 41–85, `pinecone_query_audit` 242–269, `dsar_outbox` 301–320), including partition + cluster specs. One drift surfaced — see R1-F1.

### Disposition table

| # | Sev | Finding (condensed) | Locus | Disposition | Required v2 action |
|---|---|---|---|---|---|
| R1-F1 | HIGH | Plan claims `CREATE TABLE IF NOT EXISTS` idempotency (§3 Step 5 line 156, §7 KI-2 line 278) but canonical DDL uses plain `CREATE TABLE` (spec 42/243/302). Re-fire after partial apply would fail on the existing table. | `radiant-meadow-bison.md:156,278` vs `conference-transcripts-bq-pinecone-schema.md:42,243,302` | **ACCEPT** | Wrap all 3 apply-payload DDLs as `CREATE TABLE IF NOT EXISTS` at Step 2.4 SQL-constant build (keep canonical spec as plain CREATE; the `IF NOT EXISTS` is an apply-payload-only transform), OR drop the idempotency claim and state re-fire rebuilds the invocation list from Step 1a. **Recommend the former** — preserves the partial-apply recovery story. |
| R1-F2 | HIGH | Production fire allowed while canonical schema spec header is `draft — pending PR-2 review` (spec line 8). §2 row 1 marks schema-existence ✅ but only asks for SHA capture (line 289), not ratification. | `radiant-meadow-bison.md:54,289` vs `conference-transcripts-bq-pinecone-schema.md:8` | **ACCEPT** | Add a fire-blocking prerequisite: schema spec PR-2 ratified, OR explicit operator override "apply from draft schema SHA `<sha>` despite pending PR-2." Capture the override (if used) in the apply-result JSON + a one-line SOP Deviation note. |
| R1-F3 | HIGH | No sandbox DDL syntax/application receipt for the *exact final payload* (incl. any `IF NOT EXISTS` amendment). First true BQ parser/runtime validation could be production → partial table creation on a syntax/location/type error. Canonical spec requires sandbox dry-run (spec 402) + syntax validation (spec 414); plan §2 only requires preflight receipts + IAM/quota. | `radiant-meadow-bison.md:60-70` vs `conference-transcripts-bq-pinecone-schema.md:402,414` | **ACCEPT** | Add fire-blocking receipt: run the exact final SQL (post-`IF NOT EXISTS` transform) via the same SA-JWT code path against a sandbox dataset or temp table names, confirm parse + create succeed, then DROP the sandbox tables. Gate Step 5 on this receipt GREEN. |
| R1-F4 | HIGH | Consent fields nullable despite "required non-empty" compliance semantics (spec 112–119) — `participant_consent_status` + `participant_consent_map` are nullable in the DDL (spec 68–69). Future writers could insert transcript rows with no consent evidence → R7 P9 / DSAR audit gap. | `conference-transcripts-bq-pinecone-schema.md:68-69` vs `:112-119` | **ACCEPT (schema-spec change — escalate)** | Change DDL to `participant_consent_status STRING NOT NULL` + `participant_consent_map JSON NOT NULL`; keep app-side non-empty-object validation (BQ won't enforce JSON cardinality). **NOTE**: this is a *canonical schema spec* change, not just an apply-plan change — must land in `conference-transcripts-bq-pinecone-schema.md` under PR-2 and folds into R1-F2's ratification gate. Flag to operator: this is the highest-leverage fix (compliance-load-bearing). |
| R1-F5 | MED | `pinecone_query_audit` clustering `requester_email, namespace` under-justified for forensic/event reads (by `result_class`, `event_type`, `related_record_id`). | `conference-transcripts-bq-pinecone-schema.md:267-268` | **ACCEPT (conditional)** | Before fire, EITHER attach the U18 query inventory proving `requester_email, namespace` is the dominant filter, OR amend clustering to e.g. `requester_email, result_class, event_type, related_record_id`. Defer to v2 schema decision; not independently blocking if U18 inventory is produced. |
| R1-F6 | MED | Rollback §5 lacks DSAR in-flight negative check — `numRows==0` blocks DROP after a row exists but not an active DSAR/manual fulfillment path about to write. | `radiant-meadow-bison.md:217-229,243` | **ACCEPT** | Add §5 precondition 8: "no open DSAR ticket/workflow/manual fulfillment has entered cascade/delete phase, and no U17/U8b DSAR processor is active or queued." |
| R1-F7 | MED | Parallel-apply audit-result JSONs are per-plan-isolated; concurrent #1+#2 fire can't be reconstructed as a coordinated window. | `radiant-meadow-bison.md:76-83,183-190,207` | **ACCEPT** | Add `sibling_apply_context` to apply-result JSON: sibling slug, state, operator/session, workflow ID, exec ID, apply-result path, or `deferred/not_fired`. |
| R1-F8 | MED | BQ job-identity recovery incomplete for transport failure after submit — if the n8n/HTTP response is lost before job-ID capture, Step 6 can prove table existence but miss the required BQ job ID. | `radiant-meadow-bison.md` §3 Step 5 | **ACCEPT (amended 2026-05-27)** | Original fix assumed `jobs.insert` + deterministic jobId. Read-only scaffold inspection (preflight receipt 2026-05-27) found the scaffold uses synchronous `jobs.query` (`/queries`), which auto-generates jobId — deterministic jobId N/A. Amended per operator Option-1 decision: keep synchronous `/queries` (proven P2 path), recover lost-response jobId via `INFORMATION_SCHEMA.JOBS_BY_PROJECT` filtered by time+SA+`statement_type='CREATE_TABLE'`+table-name. `CREATE TABLE IF NOT EXISTS` idempotency makes re-submit safe regardless. |
| R1-F9 | MED | Dataset location recorded (§2 row 11) but not bound to query execution — DDL fails on location mismatch if `single_brain_audit` isn't in the scaffold's default query location. | `radiant-meadow-bison.md:64,109` | **ACCEPT** | Step 2/5 must set the BQ request `location` to the dataset location, OR prove the dataset is in the scaffold's default location; record either way in the result JSON. |
| R1-F10 | LOW | Parallel clone contract should explicitly forbid UI cloning/editing of the scaffold (Step 5 line 142 says UI trigger "preferred" — an operator could misread UI as OK for clone/edit too). | `radiant-meadow-bison.md:103,142` | **ACCEPT** | Add one sentence: "MCP clone only; UI permitted only to trigger the already-cloned workflow ID after patch validation." |

**Accept rate**: 10/10 (100%) — meets the ≥90% brisk-clover-fjord precedent. No findings rejected.

### v2 fire-prep sequence implied by these fixes

The 4 HIGH findings cluster into two operator-gated tracks that must clear **before** A2 fires (independent of the existing `/batch` Phase 2 + IAM/quota gates):

1. **Schema ratification track (R1-F2 + R1-F4)** — ✅ CLOSED 2026-05-27: the canonical schema spec moved to `RATIFIED` AND the consent-field NOT NULL fix landed (commit `42b040f`); the acknowledgment gate was closed by client written authorization, operator-accepted (SOP §11 § Client acknowledgment; caveat: routed to client not CAIO counsel). R1-F4 was the load-bearing one — a compliance change, not stylistic. (Original pre-closure framing retained above for lineage.)
2. **Apply-payload safety track (R1-F1 + R1-F3)**: `IF NOT EXISTS` transform on the apply payload + a sandbox dry-run receipt of the exact final SQL. Both are apply-plan-internal (Claude-authorable in v2) and don't need operator authorization to *draft* — only to *fire*.

The 5 MEDIUM + 1 LOW are all apply-plan-internal edits (Claude-authorable in v2). R1-F5 has a conditional dependency on the U18 query inventory.

### v2 status (2026-05-27)

**8 of 10 fixes folded into v2** (all Claude-authorable, no live mutation):
- ✅ R1-F1 → §3 Step 2.4 `IF NOT EXISTS` apply-payload transform (canonical spec stays plain CREATE)
- ✅ R1-F3 → §3 Step 4a sandbox DDL receipt (fire-blocking, prereq row 18) + `preflight-sandbox-ddl-*.json`
- ✅ R1-F5 → §7 KI-6 fire-gate conditional (U18 inventory OR broader clustering)
- ✅ R1-F6 → §5 rollback precondition 8 (DSAR in-flight negative check)
- ✅ R1-F7 → §3 Step 7 `sibling_apply_context` in apply-result JSON
- ✅ R1-F8 → §3 Step 5 synchronous `/queries` jobId capture + `JOBS_BY_PROJECT` transport-failure recovery (amended 2026-05-27 Option-1: deterministic jobId N/A on `/queries`; recovery by time+SA+statementType+table-name)
- ✅ R1-F9 → §3 Step 4a/5 BQ `location` binding + recorded in receipts
- ✅ R1-F10 → §3 Step 5 MCP-clone-only discipline

**2 HIGH remain as Track-1 operator-decision gates** (§2 prereq rows 16 + 17 + the §Track-1 Operator Decision block) — NOT Claude-resolvable because they modify the canonical schema spec, not just this plan:
- ⛔ R1-F2 (draft-spec fire) — ratify PR-2 OR explicit draft-SHA override
- ⛔ R1-F4 (consent fields nullable, compliance-load-bearing) — `NOT NULL` in canonical spec, OR consent-unknown sentinel if A4 backfill needs unmapped historical rows. **Open question to operator**: does the backfill write consent-unmapped historical rows? (Determines clean-`NOT NULL` vs sentinel.)

R1-F4's `NOT NULL` edit IS the PR-2 schema change, so resolving F4 + ratifying F2 can be one action. Once Track-1 lands (in the canonical spec), this plan's prereq rows 16+17 flip ✅ and A2 is gated only on the existing `/batch` Phase 2 OK + fire-prep receipts (rows 8/11/12/13/14/18).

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
