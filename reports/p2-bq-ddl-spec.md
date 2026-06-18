# P2 — BigQuery DDL & VALID_TABLES Spec

**Plan**: [help-me-brainstorm-how-partitioned-rocket.md](help-me-brainstorm-how-partitioned-rocket.md) — Round 4 prerequisite P2
**Date drafted**: 2026-04-27
**Status**: ✅ R1 PASS + ✅ R3 PASS + ✅ **APPLIED 2026-04-29 via Option C** (n8n SA-JWT one-shot workflow `9HBb8qpLat1hdVnL`; 3 tables created in 1.95s BQ-side; n8n exec `22714`); ✅ VALID_TABLES extended on `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp` to 6 entries — see [`SingleBrain_Handoff_2026_04_29.md`](../docs/SingleBrain_Handoff_2026_04_29.md) Session Work entry for evidence. ⚠️ **2026-04-29 evening note**: `client_folder_registry` schema column `client_id STRING NOT NULL` is at risk of semantic drift — see update block below

> ⚠️ **2026-04-29 EVENING NOTE — POSSIBLE SCHEMA RENAME**
>
> The `client_folder_registry` table was created today via Option C with column `client_id STRING NOT NULL` as the primary identifier. However, today's bootstrap dry-run + /co-validate review (see [`write-a-skill-that-reflective-puddle.md`](write-a-skill-that-reflective-puddle.md)) revealed that the GHL `customFields[].client_id` extraction Phase 1 cutover Node 12c relies on is empirically falsified. The recommended pivot is to use email-domain-derived keys instead.
>
> **If domain-key approach is adopted**: schema migration plan needed to rename `client_id` → `domain_key` (or similar). The table is currently EMPTY (no bootstrap rows written yet), so a clean DROP + CREATE replace is safe. P2's idempotent `CREATE TABLE IF NOT EXISTS` pattern will work for re-creation.
>
> **If probe of `/contacts/search/duplicate` reveals customFields ARE populated via that endpoint**: original schema is correct; no migration needed.
>
> Decision pending Step 1 probe outcome.
**Branch**: `feature/wf-11-meet-recording-sync`
**Project / dataset**: `high-bee-492616-f4.single_brain_audit` (R3-confirmed against live `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp`. Earlier draft used wrong names from stale `art_17_erasure_test_runbook.md:37` reference — corrected throughout this spec.)

> ⚠️ **R3 Round 1 verdict**: BLOCKED with one critical finding — wrong project/dataset names. Live `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp` entry node `Mint BQ Token + Prepare Body` is authoritative; the runbook is stale. Fix: 14+ replacements applied. Re-R3 needs ~5 min confirmation.

> **R3-confirmed production constants**:
> - `PROJECT_ID = 'high-bee-492616-f4'`
> - `DATASET_ID = 'single_brain_audit'`
> - `SA_EMAIL = 'n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com'`
> - `BQ_SCOPE = 'https://www.googleapis.com/auth/bigquery.insertdata'` (SA-IAM, no DWD)
> - Current VALID_TABLES (live): `['conference_ledger', 'pending_classification', 'query_audit']` — Phase 2's `pending_classification` already present (coordination is a no-op)
> - Workflow ID: `bRGv8KZdBkSccllp` (4 nodes; entry node is `Mint BQ Token + Prepare Body`)
> - Standard tier billing confirmed (production streaming since 2026-04-16)
> - SA has `BigQuery Data Editor` on `single_brain_audit` (includes `tables.create`)

---

## 1. Purpose

Three new BigQuery tables required by the Round 4 architecture, all created as *additive* DDL (no existing data mutated). After DDL, an additive update to the `WF-BQ-Audit-Insert` workflow's `VALID_TABLES` allowlist permits writes to the new tables.

| Table | Role | Replaces |
|---|---|---|
| `precopy_claim` | Idempotent pre-Drive-copy claim, keyed on `fileId` | `staticData.processedFiles` (per Deviation #3 v2a residual; CX-5 / V-5) |
| `slack_notification_dedup` | Per-recording dedup of Slack notifications | `staticData.externalOrgAlertsSeen` (Apr 21 Deviation #2 / Phase C.5a); also serves new Unmatched-alert dedup (C2-3) |
| `client_folder_registry` | `client_id → drive_folder_id` registry, bulk-bootstrapped + lazy-extended | NEW (no prior — was previously `ghlContactName` lookup in Node 13 jsCode) |

DDL only. No row inserts in this apply. Bootstrap inserts (registry seeding) happen in a separate atomic apply per the plan's MCP op sequence step 4.

---

## 2. SQL DDL

### 2.1 `precopy_claim`

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.precopy_claim` (
  claim_key       STRING NOT NULL OPTIONS(description="Drive fileId of the recording or notes artifact being claimed for copy. Per-recording grain (C2-M7)."),
  conference_id   STRING           OPTIONS(description="Meet conference code (e.g., 'oks-krvo-fdx'). Joinable to conference_ledger. NULL allowed because some claim contexts (e.g., notes artifacts) may resolve conference_id late."),
  claimed_at      TIMESTAMP NOT NULL OPTIONS(description="When the claim was written. NOT NULL — must be sent on every insert per CLAUDE.md BQ streaming-insert rule (DEFAULT not applied by tabledata.insertAll)."),
  worker_exec_id  STRING           OPTIONS(description="n8n execution ID that wrote this claim. Aids debugging duplicate-claim retries.")
)
PARTITION BY DATE(claimed_at)
OPTIONS (
  description="Idempotent pre-copy claim. WF-11 Node 12d writes one row per (fileId) before Node 10 attempts files.copy. insertId pattern (insertId = claim_key) provides BigQuery-side idempotency under retry storms. Replaces staticData.processedFiles which only persisted on workflow SUCCESS (Deviation #3 root cause).",
  partition_expiration_days=180,
  labels=[("plan", "folder-structure-round4"), ("p2", "true")]
);
```

**Notes:**
- Partitioned by day on `claimed_at` to enable efficient TTL-based pruning. 180-day expiry chosen to span the longest expected retry/forensics window (claims older than ~6 months are unlikely to need replay; if Workspace recording retention is shorter or longer, the table TTL is independent).
- No clustering — claim_key is high-cardinality and lookups are point-reads (insertId-keyed), not range scans.
- `conference_id` nullable because the file→conference mapping is established at claim time but in some upstream paths (e.g., notes artifact, secondary fetch) the conferenceId may not yet be in scope; the row can still be claimed by `fileId` alone.

### 2.2 `slack_notification_dedup`

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.slack_notification_dedup` (
  dedup_key         STRING NOT NULL OPTIONS(description="Drive fileId of the recording the notification refers to. Per-recording grain (C2-3) replaces prior per-meeting (conferenceId:meetingDate) grain."),
  notification_type STRING NOT NULL OPTIONS(description="Enum: 'external_org_alert' (subsumes Apr 21 externalOrgAlertsSeen) | 'unmatched_alert' (new Round 4) | 'pm_review_promote' (existing Promote-card surface). Distinguishes notification classes that share the same dedup_key."),
  dedup_at          TIMESTAMP NOT NULL OPTIONS(description="When the dedup row was written. NOT NULL — must be sent on every insert."),
  meeting_title     STRING           OPTIONS(description="Optional context for human debugging. Not used for dedup logic."),
  conference_id     STRING           OPTIONS(description="Optional join key for cross-table queries.")
)
PARTITION BY DATE(dedup_at)
OPTIONS (
  description="Per-recording Slack-notification dedup, BQ-backed. Subsumes Apr 21 staticData.externalOrgAlertsSeen (Deviation #2 / Phase C.5a) AND the new Round 4 unmatched-alert dedup. Lookup pattern: WHERE dedup_key = @fileId AND notification_type = @type. If row exists, suppress the notification.",
  partition_expiration_days=60,
  labels=[("plan", "folder-structure-round4"), ("p2", "true")]
);
```

**Notes:**
- 60-day expiry matches the Apr 21 Dedup External-Org Alert TTL trim policy ([`SingleBrain_Handoff_2026_04_21.md:85`](../docs/SingleBrain_Handoff_2026_04_21.md#L85)).
- `notification_type` is part of the lookup key (composite, not just `dedup_key`). A single fileId could have multiple notification types fired for it (e.g., external-org alert at recording-fetch + pm-review-promote at sb_category-set time) — those should NOT cross-suppress each other.
- Insert pattern: `insertAll` with `insertId = dedup_key + ':' + notification_type` for deterministic idempotency.

### 2.3 `client_folder_registry`

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.client_folder_registry` (
  client_id                       STRING NOT NULL OPTIONS(description="Canonical GHL organization-level identifier (V-6). The registry's primary key. Source: GHL contact's client_id custom field, or organization-level GHL object if available."),
  display_name                    STRING NOT NULL OPTIONS(description="Human-readable company name as it appears in the Drive folder name (e.g., 'Gould Construction', 'Outback'). Sanitized for Drive (no /, :, control chars). NOT NULL."),
  drive_folder_id                 STRING NOT NULL OPTIONS(description="Drive folder ID inside teams@'s `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` parent. Resolved at bootstrap (bulk) or lazy-create time."),
  created_at                      TIMESTAMP NOT NULL OPTIONS(description="When this registry row was inserted. NOT NULL."),
  merged_from_legacy_folder_ids   ARRAY<STRING>     OPTIONS(description="Legacy contact-keyed folder IDs (e.g., 'Paul Jacobson/' folder ID, 'Nikki Macleod/' folder ID) that were renamed in-place to display_name during cutover. Empty array for clients with no legacy footprint. Round 4 cutover plan: rename in-place to preserve folder IDs."),
  bootstrap_source                STRING            OPTIONS(description="Enum: 'bulk_historical' | 'lazy_create' | 'legacy_rename'. Tracks how each row entered the registry, useful for forensics."),
  last_routed_at                  TIMESTAMP         OPTIONS(description="Last time a recording was routed into this folder via Node 13 lookup. Useful for pruning stale registry rows for clients with no recent activity. Updated by Node 13 on hit (optional — can be deferred).")
)
CLUSTER BY client_id
OPTIONS (
  description="Registry mapping canonical GHL client_id → Drive folder_id under teams@'s personal Drive Meeting Recordings folder. Bulk-seeded for clients with ≥1 historical meeting (per C2-M6); lazy-extended on new-client first match (Node 13 lookup-or-create pattern). Replaces ghlContactName-based folder lookup in Node 13.",
  labels=[("plan", "folder-structure-round4"), ("p2", "true")]
);
```

**Notes:**
- No partition (registry is small — one row per known GHL client; ~hundreds at most).
- Clustered by `client_id` for fast point-lookup.
- `merged_from_legacy_folder_ids` is REPEATED STRING per V-6 spec.
- `bootstrap_source` enum: `'bulk_historical'` (seeded at bootstrap from historical conference_ledger), `'lazy_create'` (created at runtime by Node 13 on first miss for a client), `'legacy_rename'` (existing per-person folder renamed in-place).
- `last_routed_at` is OPTIONAL — Node 13 doesn't strictly need to update it on every hit (would add a write per recording). Punt to a periodic `UPDATE` job or skip entirely. Documented as optional so the schema admits it without forcing it.

---

## 3. `WF-BQ-Audit-Insert.VALID_TABLES` Update

After DDL applies cleanly, the `WF-BQ-Audit-Insert` workflow's allowlist must include the three new tables. This is a separate atomic n8n MCP apply, not a SQL change.

### Current allowlist (per recent SOP context)

The `WF-BQ-Audit-Insert` workflow has a `VALID_TABLES` constant (typically a set/array in the entry-point Code node) that permits inserts only to listed tables. Per Phase 2 pre-spec coordination (M3 finding), this list is shared with Phase 2's pending update. Whichever plan ships second must include both deltas.

### Round 4 P2 delta

Add three entries:

```js
// In WF-BQ-Audit-Insert entry Code node (verify exact location at R3):
const VALID_TABLES = new Set([
  // ...existing entries (verify count + names at R3)...
  'precopy_claim',           // Round 4 P2 — pre-copy claim
  'slack_notification_dedup',// Round 4 P2 — Slack notification dedup
  'client_folder_registry',  // Round 4 P2 — client_id → folder_id registry
]);
```

### Coordination with Phase 2 pre-spec

Per [`reports/phase-2-atomic-prespec.md`](phase-2-atomic-prespec.md) Phase 2 also extends VALID_TABLES (with `pending_classification` and possibly more — verify at R3). Coordination protocol:

- **If Phase 2 ships first**: this P2 delta includes Phase 2's `pending_classification` + Round 4's three. Verify count matches.
- **If P2 (this plan) ships first**: Phase 2's apply must include this plan's three + their own. Verify count matches at their R3.
- **If both ship same day**: bundle the union into a single VALID_TABLES update apply, applied first before either Phase 2 apply or P2 (any order after that).

---

## 4. Execution Mechanism

### 4.1 DDL execution

Three options:

| Option | Mechanism | Pros | Cons |
|---|---|---|---|
| **A** (Recommended) | `bq query --use_legacy_sql=false < p2-bq-ddl-tables.sql` from a Workspace-admin shell | Authenticated as a Workspace user; clean audit trail; idempotent (`CREATE TABLE IF NOT EXISTS`) | Needs Workspace-admin shell access |
| **B** | BigQuery Console UI | Browser-based; visible | Manual; no audit; harder to reproduce |
| **C** | n8n one-shot workflow with HTTP POST to BigQuery `jobs.insert` (DDL job) using SA-IAM | Fully automated; reproducible from n8n | Adds an ad-hoc workflow surface; SA needs `bigquery.jobs.create` (currently `BigQuery Data Editor` is granted, which permits this for the SA's own jobs) |

**Recommended path**: Option A. Single SQL file checked into the repo. Workspace-admin runs the file; outputs a confirmation per table.

### 4.2 SQL file artifact

After R1 + R3 PASS, the SQL above is materialized as `reports/p2-bq-ddl-tables.sql` (or written directly into this spec — implementer's choice). I recommend a separate `.sql` file so it can be run via `bq` CLI without parsing markdown.

### 4.3 VALID_TABLES update

Single n8n MCP `update_partial_workflow` call against the `WF-BQ-Audit-Insert` workflow. Modifies the entry Code node's `VALID_TABLES` Set literal. Atomic.

---

## 5. R1 — Subagent Code-Mechanics Review (pre-apply gate)

Dispatch a subagent with the following ask:

1. **Schema correctness for streaming inserts**: per CLAUDE.md "BigQuery streaming insert ignores column DEFAULT values" — does the schema correctly avoid relying on DEFAULT for any NOT NULL field? Confirm `claimed_at`, `dedup_at`, `created_at` are all explicitly required from the inserter (no DEFAULT clauses at the SQL level either, to avoid implementer confusion).
2. **Partitioning correctness**: are the `PARTITION BY DATE(...)` choices appropriate for the access patterns? `precopy_claim` is point-lookup-by-`claim_key` — partitioning on `claimed_at` only helps pruning, not lookups. Confirm acceptable.
3. **Cluster choice on registry**: `CLUSTER BY client_id` for `client_folder_registry`. Confirm this is right vs no-clustering (small table; cluster benefit may be marginal but harmless).
4. **REPEATED field syntax**: `merged_from_legacy_folder_ids ARRAY<STRING>` — this is the standard SQL way to declare a REPEATED STRING column in BQ Standard SQL. Confirm.
5. **Composite dedup-key concern**: `slack_notification_dedup` lookup uses `(dedup_key, notification_type)` — but the table doesn't enforce uniqueness on this composite (BQ doesn't have unique constraints anyway). Insertion pattern relies on `insertId` for idempotency. Confirm the spec's `insertId = dedup_key + ':' + notification_type` is the right pattern, and that lookups should always specify both fields.
6. **VALID_TABLES coordination**: the spec acknowledges Phase 2 coordination but doesn't enforce it. Is the conflict-resolution protocol (§3) sufficient, or does it need a more formal merge mechanism (e.g., a shared registry)?
7. **CLAUDE.md gotchas**: check against any other relevant gotchas. Particularly: the project must have billing linked for streaming inserts (per CLAUDE.md "BigQuery sandbox tier blocks streaming entirely") — verify `high-bee-492616-f4` is on standard tier.

Pass criteria: 7/7 PASS or known-acceptable-deviation.

---

## 6. R3 — Pre-Apply Verification (immediately before apply)

1. **Project tier verification**: confirm `high-bee-492616-f4` is on standard tier (billing linked). Without this, streaming inserts will return 403 PERMISSION_DENIED.
2. **Existing table check**: run `bq ls --max_results=100 high-bee-492616-f4:single_brain_audit` and confirm none of the three table names already exist. If any exists, halt and investigate.
3. **SA permissions check**: confirm the WF-BQ-Audit-Insert SA has `bigquery.tables.create` permission on `single_brain_audit`. The DDL itself runs as a Workspace user (Option A above), but Insert at runtime needs the SA to write rows.
4. **Phase 2 coordination check**: read `reports/phase-2-atomic-prespec.md` for the latest VALID_TABLES delta. If Phase 2 has shipped between R1 and R3, this P2 VALID_TABLES update must include Phase 2's entries.
5. **Live `WF-BQ-Audit-Insert` snapshot**: capture the current Code node body so the post-apply VALID_TABLES set can be diffed. Save to `reports/p2-rollback-snapshot.json`.

Pass criteria: 5/5 PASS.

---

## 7. Apply Procedure

After R1 + R3 PASS + user explicit "apply P2 DDL":

```
1. Workspace admin runs:
     bq query --use_legacy_sql=false --project_id=high-bee-492616-f4 < reports/p2-bq-ddl-tables.sql
   Expected: 3 lines of "Table created" or "Already exists" (idempotent CREATE IF NOT EXISTS).

2. Verify schema with:
     bq show --schema --format=prettyjson high-bee-492616-f4:single_brain_audit.precopy_claim
     bq show --schema --format=prettyjson high-bee-492616-f4:single_brain_audit.slack_notification_dedup
     bq show --schema --format=prettyjson high-bee-492616-f4:single_brain_audit.client_folder_registry
   Expected: schema matches §2 exactly.

3. Apply VALID_TABLES update via n8n MCP:
     n8n_update_partial_workflow(<WF-BQ-Audit-Insert id>, <Code-node-update operation>)
   Expected: { saved: true, operationsApplied: 1 }.

4. Smoke-test insert via SQL DML:
     INSERT INTO high-bee-492616-f4.single_brain_audit.precopy_claim (claim_key, conference_id, claimed_at, worker_exec_id)
     VALUES ('test-fileid-001', 'test-conf', CURRENT_TIMESTAMP(), 'manual-test');
   Expected: 1 row inserted.

4b. Smoke-test the STREAMING path (per P2 R1 finding — SQL DML doesn't exercise tabledata.insertAll;
    the production path is streaming via WF-BQ-Audit-Insert, which has different IAM + sandbox-tier
    + DEFAULT-handling characteristics). Trigger one streaming insert via the actual workflow path:
     n8n_test_workflow(WF-BQ-Audit-Insert, synthetic input targeting precopy_claim with a synthetic claim_key)
   Expected: 1 row arrives in BQ within ~2 min (streaming buffer flush). Verify with:
     SELECT * FROM high-bee-492616-f4.single_brain_audit.precopy_claim WHERE claim_key = 'streaming-smoke-001';

5. Smoke-test cleanup:
     DELETE FROM high-bee-492616-f4.single_brain_audit.precopy_claim WHERE claim_key IN ('test-fileid-001', 'streaming-smoke-001');
   Expected: 2 rows deleted.
```

Estimated wall time: ~7 minutes total (DDL + verify + VALID_TABLES update + DML smoke + streaming smoke + cleanup).

---

## 8. Post-Apply Verification

| # | Check | How | Pass criteria |
|---|---|---|---|
| 1 | Three tables exist | `bq ls high-bee-492616-f4:single_brain_audit` | precopy_claim, slack_notification_dedup, client_folder_registry all listed |
| 2 | Schema fidelity | `bq show --schema --format=prettyjson` per table | matches §2 exactly |
| 3 | Streaming insert works | Smoke test (§7 step 4) | 1 row inserted, no streaming error |
| 4 | VALID_TABLES updated (with Phase 2 preserved) | `n8n_get_workflow(<WF-BQ-Audit-Insert>)` inspect Code node | 3 new P2 entries present (`precopy_claim`, `slack_notification_dedup`, `client_folder_registry`) **AND** Phase 2's `pending_classification` entry preserved if Phase 2 has shipped before P2. Cross-check against current state of `reports/phase-2-atomic-prespec.md`. |
| 5 | Existing audit trail unaffected | `SELECT COUNT(*) FROM conference_ledger WHERE last_updated_at > NOW() - INTERVAL 1 HOUR` | nonzero (WF-11 still writing as before) |

---

## 9. Rollback Delta

DDL rollback:

```sql
DROP TABLE IF EXISTS `high-bee-492616-f4.single_brain_audit.precopy_claim`;
DROP TABLE IF EXISTS `high-bee-492616-f4.single_brain_audit.slack_notification_dedup`;
DROP TABLE IF EXISTS `high-bee-492616-f4.single_brain_audit.client_folder_registry`;
```

VALID_TABLES rollback: revert the Code node body to the pre-apply snapshot saved in `reports/p2-rollback-snapshot.json` via single MCP call.

**Note**: rollback is destructive (drops tables). If any rows have been written before rollback (e.g., partial apply between table creation and VALID_TABLES update), rollback DROPs those rows. Acceptable because P2 is pre-cutover — no live workflow consumes these tables yet. Phase 1 cutover is the first consumer.

---

## 10. Open Questions for User Sign-Off

1. **DDL execution mechanism**: Option A (`bq query` from Workspace-admin shell) recommended. Confirm shell access available, or pick B/C.
2. **`last_routed_at` field**: keep or drop? If kept, who updates it (Node 13 on every hit = +1 write per recording, OR a periodic UPDATE job)?
3. **Phase 2 coordination**: who is responsible for catching the merge conflict if Phase 2 ships in the same window? Recommended: P2 owner cross-checks with Phase 2 owner pre-apply.
4. **Backfill of `slack_notification_dedup` from existing `staticData.externalOrgAlertsSeen`**: if the staticData map currently has live entries, do we backfill them into BQ before Phase 1 cutover (so the dedup history is preserved), or accept a one-time gap? Recommended: skip backfill — staticData entries persist only across successful executions and may be small; one-time minor regression of dedup-history is acceptable.
5. **Display-name collision in `client_folder_registry`** (per P2 R1 finding): two different `client_id`s could legitimately resolve to identical `display_name` (e.g., two distinct GHL clients both literally named "Outback"). Schema doesn't enforce uniqueness on `display_name` (BQ has no unique constraints). Runtime lookup `client_id → drive_folder_id` is unaffected (correct), BUT Node 13's lazy-create path (Round 4 follow-up plan) needs a de-collision strategy: when creating a new folder under teams@'s parent, what if `<display_name>/` already exists for a *different* client_id? Options: (a) append `_<client_id_suffix>` to the new folder name, (b) treat the existing folder as the canonical one and re-use it (registry row points to the existing folder_id), (c) error out and flag for human resolution. **DEFERRED** to Node 13 implementer in the cutover spec. Not a DDL issue.

---

**Next action**: dispatch R1 subagent on this spec (parallel with P1's R1, different review focus). After R1 PASS, prepare Workspace-admin SQL execution + n8n MCP VALID_TABLES update; await R3 + user sign-off.
