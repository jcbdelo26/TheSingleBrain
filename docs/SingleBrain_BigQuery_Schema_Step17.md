# Single Brain — BigQuery Infrastructure Schema (Step 17)

**Date**: 2026-04-14
**Purpose**: Define the 3 BigQuery tables needed before WF-11 activation (Step 19). GDPR Art. 30 requires the audit store to exist before any new PII processing begins.
**GCP Project**: `high-bee-492616-f4`
**Execution**: joshdelos@ creates dataset + tables in GCP Console → BigQuery UI

---

## TL;DR

| Table | Purpose | Plan reference |
|-------|---------|----------------|
| `query_audit` | Who queried what via Single Brain agents (GDPR Art. 30) | N9, Step 17 |
| `conference_ledger` | conferenceId + processing status — M4 reconciliation sweep diffs against this | M4, Step 17 |
| `pending_classification` | Retry queue for meetings awaiting WF-12's `sb_category` tag | G3, Step 17 |

All three tables share:
- **Dataset**: `single_brain_audit`
- **Location**: `US` (matches Pinecone region `us-east-1`)
- **Default TTL**: 90 days (via partition expiration)
- **Access**: restricted to service account + joshdelos@ only

---

## Step-by-Step for joshdelos@ (GCP Console)

### 1. Create the dataset

1. Open [console.cloud.google.com](https://console.cloud.google.com)
2. Select project `high-bee-492616-f4`
3. Navigate: BigQuery → SQL workspace (left sidebar)
4. Click the **three dots** next to project name → **Create dataset**
5. Settings:
   - Dataset ID: `single_brain_audit`
   - Data location: `US`
   - Default table expiration: `90 days` (7,776,000 seconds)
   - Encryption: Google-managed
6. Click **Create dataset**

### 2. Create table: `query_audit`

In the SQL editor, paste and run:

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.query_audit` (
  -- Primary key
  query_id STRING NOT NULL,

  -- Who queried
  agent_name STRING NOT NULL,
  agent_clearance STRING NOT NULL,
  workflow_id STRING,
  execution_id STRING,

  -- What was queried
  query_text STRING NOT NULL,
  pinecone_namespace STRING NOT NULL,
  pinecone_filter JSON,
  top_k INT64 DEFAULT 5,

  -- What was returned
  result_count INT64,
  result_record_ids ARRAY<STRING>,
  result_sensitivity_levels ARRAY<STRING>,

  -- When
  queried_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP(),

  -- Partition + clustering for efficient queries
)
PARTITION BY DATE(queried_at)
CLUSTER BY agent_name, pinecone_namespace
OPTIONS (
  description = 'GDPR Art. 30 query audit log. Tracks every agent query against Single Brain Pinecone. 90-day TTL via dataset default expiration.',
  labels = [('system', 'single_brain'), ('compliance', 'gdpr_art_30')]
);
```

### 3. Create table: `conference_ledger`

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.conference_ledger` (
  -- Primary key
  conference_id STRING NOT NULL,

  -- Recording discriminator (D9, added 2026-04-16 via tables.patch)
  -- NULL = conference-level row (discovered, recording_fetched)
  -- Populated with fileId = per-recording row (drive_copied, ghl_matched, embedded, promoted, exempt)
  recording_file_id STRING,

  -- Processing state
  processing_status STRING NOT NULL DEFAULT 'discovered',
  -- Valid values: 'discovered', 'recording_fetched', 'drive_copied',
  -- 'ghl_matched', 'embedded', 'promoted', 'exempt', 'failed'

  -- Source workflow
  source_workflow STRING NOT NULL,
  execution_id STRING,

  -- Meeting metadata (for DSAR + reconciliation)
  organizer_email STRING,
  participant_emails ARRAY<STRING>,
  meeting_title STRING,
  meeting_date DATE,

  -- Pinecone state
  pinecone_namespace STRING,
  pinecone_record_ids ARRAY<STRING>,

  -- Classification
  sb_category STRING,
  sensitivity STRING,
  sb_recording_exempt BOOL DEFAULT FALSE,
  sb_exempt_reason STRING,

  -- Timestamps
  discovered_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP(),
  last_updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP(),
  promoted_at TIMESTAMP,

  -- Reconciliation
  reconciliation_last_checked_at TIMESTAMP,
  reconciliation_status STRING DEFAULT 'pending'
  -- Valid: 'pending', 'verified', 'missing_recording', 'missing_transcript', 'missing_notes'
)
PARTITION BY DATE(discovered_at)
CLUSTER BY conference_id, processing_status
OPTIONS (
  description = 'Conference processing ledger. M4 reconciliation sweep diffs Pinecone state against this table. Also used for DSAR cascade deletion (find all records by participant_email).',
  labels = [('system', 'single_brain'), ('compliance', 'gdpr_dsar')]
);
```

### 4. Create table: `pending_classification`

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.pending_classification` (
  -- Primary key
  conference_id STRING NOT NULL,
  calendar_event_id STRING NOT NULL,

  -- Retry state
  retry_count INT64 NOT NULL DEFAULT 0,
  retry_at TIMESTAMP NOT NULL,
  max_retries INT64 NOT NULL DEFAULT 3,

  -- Context for retry
  organizer_email STRING NOT NULL,
  meeting_title STRING,
  meeting_date DATE,

  -- Resolution
  resolved BOOL DEFAULT FALSE,
  resolved_at TIMESTAMP,
  resolution STRING,
  -- Valid: 'classified' (sb_category found), 'timeout_failclosed' (ingested as restricted),
  -- 'manual_override', 'skipped'

  -- Timestamps
  queued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP(),
  last_checked_at TIMESTAMP
)
PARTITION BY DATE(queued_at)
CLUSTER BY resolved, conference_id
OPTIONS (
  description = 'M5/G3 retry queue for meetings awaiting WF-12 sb_category tag. Reconciliation sweep checks every 15 min. After 3 retries (45 min), fail-closed to restricted with sb_reclassify_pending flag.',
  labels = [('system', 'single_brain'), ('feature', 'g3_reclassification')]
);
```

### 5. Set access control

After creating all 3 tables, restrict access:

1. Navigate: BigQuery → `single_brain_audit` dataset → **Sharing** → **Permissions**
2. Remove any overly-broad access (e.g., `allAuthenticatedUsers`)
3. Add:
   - `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com` → role: **BigQuery Data Editor** (read+write for n8n workflows)
   - `joshdelos@chiefaiofficer.com` → role: **BigQuery Data Viewer** (read-only for manual DSAR queries)
   - No other principals
4. Verify: run `SELECT 1 FROM single_brain_audit.query_audit LIMIT 1` — should return empty (no rows yet), not permission denied

### 6. Verify table creation

Run in BigQuery SQL editor:

```sql
SELECT table_name, creation_time, row_count
FROM `high-bee-492616-f4.single_brain_audit.INFORMATION_SCHEMA.TABLES`;
```

Expected: 3 rows (query_audit, conference_ledger, pending_classification), all with `row_count = 0`.

---

## Column-Level Security (Post-Creation)

For DSAR compliance, `participant_emails` columns should have restricted column-level access in production. For now, the dataset-level permissions are sufficient. Add column-level policies when the first real data flows through (Step 19).

---

## How Each Table Gets Used

### `query_audit` — written by Query Interface workflow

When an agent queries Single Brain:
1. Query Interface subworkflow (`bRR9HP5YbiOK9XuC`) receives the query
2. After Pinecone returns results, write a row to `query_audit` with: agent name, clearance, query text, namespace, filter, result count, result IDs
3. This happens BEFORE returning results to the calling agent

**Writer**: Query Interface → HTTP Request node → BigQuery REST API `insertAll`
**Reader**: joshdelos@ during DSAR processing (manual SQL query)

### `conference_ledger` — written by WF-11 + WF-11b-Promote

**Storage pattern (D2)**: append-only. One row per status transition. Latest row per `(conference_id, COALESCE(recording_file_id, '__conf__'))` wins. Streaming insert (`tabledata.insertAll`) does NOT apply column `DEFAULT` values — every NOT NULL field must be explicit in the row payload (D7).

When WF-11 processes a meeting (Phase 1, live since 2026-04-16):
1. On discovery: insert row with `status = 'discovered'`, `recording_file_id = NULL` (conference-level)
2. On recording fetch: insert row with `status = 'recording_fetched'`, `recording_file_id = NULL` (conference-level)
3. On external-org exemption: insert row with `status = 'exempt'`, `recording_file_id = NULL` (conference-level; skip item from Node 8 early return)
4. On Drive copy: insert row with `status = 'drive_copied'`, `recording_file_id = fileId` (per-recording)
5. On GHL match: insert row with `status = 'ghl_matched'`, `recording_file_id = fileId` (per-recording, matched branch only)
6. On embedding: insert row with `status = 'embedded'`, `recording_file_id = fileId` (per-recording)
7. On PM promotion (WF-11b-Promote): insert row with `status = 'promoted'`, `recording_file_id = fileId`, `pinecone_namespace = 'caio-engagements'`

**Ledger authority scope**: per-recording-authoritative from `drive_copied` onward only. `recording_fetched` and `exempt` are conference-grain.

**Read pattern** for reconciliation / DSAR:
```sql
SELECT * FROM (
  SELECT *, ROW_NUMBER() OVER (
    PARTITION BY conference_id, COALESCE(recording_file_id, '__conf__')
    ORDER BY last_updated_at DESC
  ) rn FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
) WHERE rn = 1
```

**Writer**: WF-11 (6 status transitions) + WF-11b-Promote (`promoted`), via shared subworkflow `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`)
**Reader**: M4 reconciliation sweep (Cloud Function, compares Pinecone state vs ledger) + joshdelos@ for DSAR

### `pending_classification` — written by WF-11, read by reconciliation sweep

When WF-11 fires on Pub/Sub and `sb_category` is missing:
1. Insert row with `retry_count = 0`, `retry_at = now + 15min`
2. Reconciliation sweep (Cloud Function, every 15 min) checks this table
3. Re-fetches Calendar event; if `sb_category` now present → classify, set `resolved = true`
4. If `retry_count >= 3` → ingest as restricted, set `resolution = 'timeout_failclosed'`

**Writer**: WF-11 (insert) + reconciliation sweep (update)
**Reader**: Reconciliation sweep

---

## BigQuery REST API Endpoint (for n8n HTTP Request nodes)

WF-11 and the Query Interface will write to BigQuery via the REST API:

```
POST https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/datasets/single_brain_audit/tables/{tableName}/insertAll
```

Auth: **SA-IAM JWT with no `sub` claim** (D1, decided 2026-04-15). The service account uses its own IAM credentials directly — no DWD impersonation needed for BigQuery. JWT scope: `https://www.googleapis.com/auth/bigquery.insertdata`. Token cached in subworkflow staticData with 5-min expiry buffer (D8).

~~**STALE (pre-Path-C)**: The instructions below about adding `bigquery.insertdata` to DWD scope in Admin Console are obsolete. DWD is NOT used for BigQuery writes. The SA's `BigQuery Data Editor` role on the dataset is sufficient.~~

---

## Verification After Creation

joshdelos@ should run these checks after creating all 3 tables:

1. `SELECT COUNT(*) FROM single_brain_audit.query_audit` → returns 0 (empty)
2. `SELECT COUNT(*) FROM single_brain_audit.conference_ledger` → returns 0
3. `SELECT COUNT(*) FROM single_brain_audit.pending_classification` → returns 0
4. Test insert:
   ```sql
   INSERT INTO `single_brain_audit.query_audit` (query_id, agent_name, agent_clearance, query_text, pinecone_namespace, queried_at)
   VALUES ('test-001', 'test_agent', 'internal', 'test query', 'caio-engagements', CURRENT_TIMESTAMP());
   ```
5. Verify the row: `SELECT * FROM single_brain_audit.query_audit WHERE query_id = 'test-001'`
6. Delete the test row: `DELETE FROM single_brain_audit.query_audit WHERE query_id = 'test-001'`
7. Confirm empty again: `SELECT COUNT(*) FROM single_brain_audit.query_audit` → 0

---

*Schema design v1.0 — 2026-04-14. joshdelos@ creates these tables in GCP Console. After creation, Step 19 (WF-11 hardening) can integrate the BigQuery write nodes.*
