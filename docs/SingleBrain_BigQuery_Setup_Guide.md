# BigQuery Tables — Non-Technical Setup Guide (Step 17)

**For**: joshdelos@ (no SQL experience needed — just copy-paste)
**Time**: ~15 minutes
**What you're creating**: 3 database tables the AI system needs before it can start processing meeting recordings
**Technical reference**: [SingleBrain_BigQuery_Schema_Step17.md](./SingleBrain_BigQuery_Schema_Step17.md) (full DDL + column definitions)

---

## Why This Is Needed

Before the AI system (WF-11) can ingest any meeting recording, it needs a place to log:
- **What it processed** (so we can audit and do reconciliation)
- **Who queried what** (so we can answer privacy requests — "what data do you have on me?")
- **What's waiting** (meetings that haven't been classified yet)

These three logs live in Google BigQuery (a database service already included in your GCP project `high-bee-492616-f4`). You're creating the empty tables; the automation fills them.

---

## Step-by-Step

### Step 1: Open BigQuery

1. Open [console.cloud.google.com](https://console.cloud.google.com)
2. Sign in as joshdelos@ if needed
3. At the top of the page, confirm you're in project **`high-bee-492616-f4`** (the project name appears next to the Google Cloud logo)
   - If wrong project: click the project name → select `high-bee-492616-f4` from the list
4. In the left sidebar, scroll down and click **BigQuery** (it's under "Big Data" or "Analytics")
   - Or use the search bar at top: type "BigQuery" and click the result
5. You'll see the BigQuery SQL workspace with a left panel showing your project

### Step 2: Create the Dataset

Think of a "dataset" as a folder that holds your tables.

1. In the left panel, find your project name (`high-bee-492616-f4`)
2. Click the **three vertical dots ⋮** next to the project name
3. Click **Create dataset**
4. Fill in:
   - **Dataset ID**: `single_brain_audit`
   - **Data location**: `US`
   - **Default table expiration**: `90` days
   - **Encryption**: leave as "Google-managed encryption key" (default)
5. Click **Create dataset**
6. You should see `single_brain_audit` appear under your project in the left panel

### Step 3: Create Table 1 — Query Audit Log

This table tracks every time an AI agent asks the system a question.

1. Click on `single_brain_audit` in the left panel to select it
2. Click the **+** icon (or **Compose a new query** button) to open the SQL editor
3. **Copy this entire block** and paste it into the SQL editor:

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.query_audit` (
  query_id STRING NOT NULL,
  agent_name STRING NOT NULL,
  agent_clearance STRING NOT NULL,
  workflow_id STRING,
  execution_id STRING,
  query_text STRING NOT NULL,
  pinecone_namespace STRING NOT NULL,
  pinecone_filter JSON,
  top_k INT64 DEFAULT 5,
  result_count INT64,
  result_record_ids ARRAY<STRING>,
  result_sensitivity_levels ARRAY<STRING>,
  queried_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(queried_at)
CLUSTER BY agent_name, pinecone_namespace
OPTIONS (
  description = 'GDPR Art. 30 query audit log. Tracks every agent query against Single Brain.',
  labels = [('system', 'single_brain'), ('compliance', 'gdpr_art_30')]
);
```

4. Click the blue **Run** button (or press Ctrl+Enter)
5. You should see a green checkmark and "This statement created a new table"
6. `query_audit` now appears under `single_brain_audit` in the left panel

### Step 4: Create Table 2 — Conference Ledger

This table tracks the processing status of every meeting recording.

1. **Clear the SQL editor** (select all → delete)
2. **Copy this entire block** and paste:

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.conference_ledger` (
  conference_id STRING NOT NULL,
  processing_status STRING NOT NULL DEFAULT 'discovered',
  source_workflow STRING NOT NULL,
  execution_id STRING,
  organizer_email STRING,
  participant_emails ARRAY<STRING>,
  meeting_title STRING,
  meeting_date DATE,
  pinecone_namespace STRING,
  pinecone_record_ids ARRAY<STRING>,
  sb_category STRING,
  sensitivity STRING,
  sb_recording_exempt BOOL DEFAULT FALSE,
  sb_exempt_reason STRING,
  discovered_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP(),
  last_updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP(),
  promoted_at TIMESTAMP,
  reconciliation_last_checked_at TIMESTAMP,
  reconciliation_status STRING DEFAULT 'pending'
)
PARTITION BY DATE(discovered_at)
CLUSTER BY conference_id, processing_status
OPTIONS (
  description = 'Conference processing ledger for reconciliation and DSAR compliance.',
  labels = [('system', 'single_brain'), ('compliance', 'gdpr_dsar')]
);
```

3. Click **Run**
4. Green checkmark → `conference_ledger` appears in left panel

### Step 5: Create Table 3 — Pending Classification Queue

This table holds meetings that are waiting for their category tag before being ingested.

1. **Clear the SQL editor**
2. **Copy this entire block** and paste:

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.pending_classification` (
  conference_id STRING NOT NULL,
  calendar_event_id STRING NOT NULL,
  retry_count INT64 NOT NULL DEFAULT 0,
  retry_at TIMESTAMP NOT NULL,
  max_retries INT64 NOT NULL DEFAULT 3,
  organizer_email STRING NOT NULL,
  meeting_title STRING,
  meeting_date DATE,
  resolved BOOL DEFAULT FALSE,
  resolved_at TIMESTAMP,
  resolution STRING,
  queued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP(),
  last_checked_at TIMESTAMP
)
PARTITION BY DATE(queued_at)
CLUSTER BY resolved, conference_id
OPTIONS (
  description = 'Retry queue for meetings awaiting sb_category tag from WF-12.',
  labels = [('system', 'single_brain'), ('feature', 'g3_reclassification')]
);
```

3. Click **Run**
4. Green checkmark → `pending_classification` appears in left panel

### Step 6: Set Permissions

Control who can read/write these tables.

1. In the left panel, click on the dataset name `single_brain_audit`
2. Click **Sharing** (top-right area of the dataset details panel)
3. Click **Permissions**
4. Click **Add Principal**
5. Add the automation service account:
   - **New principals**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
   - **Role**: BigQuery Data Editor
   - Click **Save**
6. Add yourself (read-only):
   - **New principals**: `joshdelos@chiefaiofficer.com`
   - **Role**: BigQuery Data Viewer
   - Click **Save**
7. Remove any other principals you see that shouldn't be there (leave the default Google-managed ones)

### Step 7: Add BigQuery Scope to DWD Authorization

The automation needs permission to write to BigQuery via its service account.

1. Open [admin.google.com](https://admin.google.com)
2. Navigate: **Security** → **Access and data control** → **API controls** → **Manage Domain Wide Delegation**
3. Find the client ID row for `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
4. Click **Edit**
5. In the scopes field, **ADD** this scope to the existing list (don't remove the 4 existing scopes — append this one):
   ```
   https://www.googleapis.com/auth/bigquery.insertdata
   ```
6. The full scope list should now be 5 scopes:
   ```
   https://www.googleapis.com/auth/calendar.events,
   https://www.googleapis.com/auth/meetings.space.readonly,
   https://www.googleapis.com/auth/drive,
   https://www.googleapis.com/auth/admin.directory.user.readonly,
   https://www.googleapis.com/auth/bigquery.insertdata
   ```
7. Click **Save**

### Step 8: Verify Everything Worked

1. Go back to BigQuery SQL workspace
2. Paste and run this check:

```sql
SELECT table_name, creation_time
FROM `high-bee-492616-f4.single_brain_audit.INFORMATION_SCHEMA.TABLES`
ORDER BY table_name;
```

3. You should see 3 rows:
   - `conference_ledger`
   - `pending_classification`
   - `query_audit`

4. Test that the service account can write (optional but recommended):

```sql
INSERT INTO `high-bee-492616-f4.single_brain_audit.query_audit`
  (query_id, agent_name, agent_clearance, query_text, pinecone_namespace)
VALUES
  ('test-001', 'test_agent', 'internal', 'test query', 'caio-engagements');
```

5. Verify the row:
```sql
SELECT * FROM `high-bee-492616-f4.single_brain_audit.query_audit`
WHERE query_id = 'test-001';
```

6. Clean up the test:
```sql
DELETE FROM `high-bee-492616-f4.single_brain_audit.query_audit`
WHERE query_id = 'test-001';
```

---

## When You're Done

Reply in your Claude session:

> **BigQuery tables created, DWD scope updated. Ready for Step 19.**

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Dataset not found" when running CREATE TABLE | Make sure you created the dataset first (Step 2) and spelled it exactly `single_brain_audit` |
| "Permission denied" on CREATE TABLE | Make sure you're in the right project (`high-bee-492616-f4`). Click the project selector at top. |
| Table appears but INSERT fails | Check Step 6 permissions — the service account needs BigQuery Data Editor role |
| "Invalid scope" in Admin Console | Make sure you're adding the scope to the EXISTING list, not replacing it. All 5 scopes must be present. |
| Can't find BigQuery in GCP Console | Search for "BigQuery" in the top search bar. If it's not enabled: APIs & Services → Enable APIs → search "BigQuery API" → Enable |

---

*BigQuery setup guide v1.0 — 2026-04-14. Companion to the technical DDL reference at SingleBrain_BigQuery_Schema_Step17.md.*
