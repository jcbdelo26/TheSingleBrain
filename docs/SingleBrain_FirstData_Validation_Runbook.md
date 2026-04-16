# Single Brain — First Real Data Validation Runbook

**For**: 2026-04-20 (D1 cutoff lifts) and the first 48 hours of real meeting data flowing through WF-11
**Audience**: joshdelos@, any Claude Code session, or ops team monitoring `#ops-alerts`
**Depends on**: Phase 1 live (plan `indexed-spinning-steele` v1.5.3, CLOSED)
**Last updated**: 2026-04-16

---

## What Happens on April 20

WF-11's Node 4 (`Filter Meet Events`) has a D1 cutoff filter: `meetingDate >= '2026-04-20'`. Until that date, all meetings are filtered out and the workflow exits early (8 nodes run, including the `BQ: Build discovered Row` guard which returns `[]`).

**On April 20**, meetings with `start.dateTime >= 2026-04-20` pass the filter for the first time. The full WF-11 pipeline activates:
- Calendar events fetched (Node 3)
- Filtered to eligible Meet conferences (Node 4) -- **these now pass through**
- Per-conference: recordings discovered, Drive copy, GHL matching, OpenAI embedding, Pinecone upsert, PM Slack review
- **NEW (Phase 1)**: BigQuery `conference_ledger` rows emitted at 6 status transitions via fanout audit branches

This runbook tells you exactly what to check, what to expect, and when to escalate.

---

## Pre-Flight Checks (run on April 19 or early April 20, before the first eligible meeting)

### 1. Verify WF-11 is still healthy

```
mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=5
```

All 5 should be `status: "success"`, duration 350-2000ms, mode `trigger`. If ANY are `error`, stop and investigate before April 20 data flows.

### 2. Verify WF-BQ-Audit-Insert is active

```
mcp__n8n-direct__n8n_get_workflow id=bRGv8KZdBkSccllp mode=minimal
```

Should show `active: true`. If inactive, reactivate:
```
mcp__n8n-direct__n8n_update_partial_workflow id=bRGv8KZdBkSccllp operations=[{"type":"activateWorkflow"}]
```

### 3. Verify BigQuery tables are accessible

Use the n8n helper pattern (SA JWT + `tables.get`) or BigQuery Console to confirm:
- `conference_ledger`: 20 columns (including `recording_file_id` at position 20)
- `pending_classification`: 13 columns
- `query_audit`: 13 columns

All should have 0 real-data rows (smoke test rows may exist with `query_id: smoke-test-*`).

### 4. Verify `#ops-alerts` is quiet

Check Slack `#ops-alerts` for any `BQ: Audit Write Failure Alert` messages from the pre-April-20 period. There should be **zero** — the `_noEvents` guard in `BQ: Build discovered Row` returns `[]` and prevents the EW from firing. If any alerts exist, the guard is broken.

---

## First Real Meeting — What to Watch (April 20-21)

### Timeline

WF-11 polls every 30 minutes. After the first eligible meeting ends (post-2026-04-20 with a recording), the next poll cycle picks it up. Expect:

| Time | What happens |
|------|-------------|
| T+0 | Meeting ends on Google Meet |
| T+0 to T+30 | Next WF-11 scheduled poll fires |
| T+30 (poll) | Node 4 filter PASSES the meeting. Full pipeline runs. |
| T+30 to T+32 | Drive copy, GHL lookup, embedding, Pinecone upsert, Slack PM review |
| T+30 to T+32 | **Phase 1 audit**: 4-5 `conference_ledger` rows stream-inserted to BigQuery |
| T+32 | Execution completes. `#ops-alerts` gets the PM review notification. |
| T+32+ | PM clicks Promote or Reject in Slack |
| T+32+ (on Promote) | WF-11b-Promote fires. Pinecone namespace move. `promoted` ledger row written. |

### Expected execution duration

Pre-Phase-1 eligible-meeting executions (from 2026-04-15 activation day) ran in 5-15 seconds. Phase 1 adds 6 audit writes via the shared subworkflow. Each audit write takes ~700ms (warm cache) to ~2400ms (cold cache, first call per hour). Expect:

- **First eligible-meeting execution**: 15-30 seconds (cold BQ token cache + 5-6 subworkflow calls)
- **Subsequent executions in the same hour**: 10-20 seconds (warm cache, ~700ms per audit write)

If an execution exceeds 60 seconds, investigate — likely a BigQuery or Google API latency issue.

---

## Verification Queries

### Query 1: Did ledger rows land?

Run this in BigQuery Console or via SA-based helper:

```sql
SELECT
  processing_status,
  recording_file_id IS NOT NULL AS is_per_recording,
  COUNT(*) AS rows,
  COUNT(DISTINCT conference_id) AS conferences,
  MIN(discovered_at) AS earliest,
  MAX(last_updated_at) AS latest
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE DATE(discovered_at) >= '2026-04-20'
GROUP BY 1, 2
ORDER BY 1;
```

**Expected results for ONE meeting with ONE recording (matched path)**:

| processing_status | is_per_recording | rows | conferences |
|-------------------|-----------------|------|-------------|
| discovered | false | 1 | 1 |
| recording_fetched | false | 1 | 1 |
| drive_copied | true | 1 | 1 |
| ghl_matched | true | 1 | 1 |
| embedded | true | 1 | 1 |

Total: 5 rows. `ghl_matched` only appears on the matched branch (GHL contact found). Unmatched meetings have 4 rows (no `ghl_matched`).

**Expected results for ONE meeting with TWO recordings**:

| processing_status | is_per_recording | rows | conferences |
|-------------------|-----------------|------|-------------|
| discovered | false | 1 | 1 |
| recording_fetched | false | 1 | 1 |
| drive_copied | true | 2 | 1 |
| ghl_matched | true | 2 | 1 |
| embedded | true | 2 | 1 |

Total: 8 rows. Per-recording statuses (`drive_copied`, `ghl_matched`, `embedded`) each produce one row per recording. Conference-level statuses (`discovered`, `recording_fetched`) produce one row per conference regardless of recording count.

**Expected results for an external-org meeting**:

| processing_status | is_per_recording | rows | conferences |
|-------------------|-----------------|------|-------------|
| discovered | false | 1 | 1 |
| recording_fetched | false | 1 | 1 |
| exempt | false | 1 | 1 |

Total: 3 rows. `exempt` fires at Node 8b's true branch (external org skip). No `drive_copied`/`ghl_matched`/`embedded` because the pipeline short-circuits.

### Query 2: Verify `recording_file_id` correctness

```sql
SELECT
  conference_id,
  recording_file_id,
  processing_status,
  last_updated_at
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE DATE(discovered_at) >= '2026-04-20'
ORDER BY conference_id, last_updated_at;
```

Check:
- `discovered` and `recording_fetched` rows have `recording_file_id = NULL`
- `drive_copied`, `ghl_matched`, `embedded` rows have `recording_file_id` populated (a Google Drive file ID string)
- For multi-recording meetings, different `recording_file_id` values distinguish sibling recordings
- `exempt` rows have `recording_file_id = NULL` (conference-level)

### Query 3: Verify `promoted` row after PM approval

After a PM clicks Promote in `#ops-alerts`:

```sql
SELECT *
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE processing_status = 'promoted'
  AND DATE(discovered_at) >= '2026-04-20'
ORDER BY last_updated_at DESC
LIMIT 5;
```

Check:
- `source_workflow = 'WF-11b-Promote'` (not `'WF-11'`)
- `pinecone_namespace = 'caio-engagements'` (post-promotion namespace)
- `recording_file_id` is populated
- `promoted_at` is set (ISO timestamp)

### Query 4: Latest state per conference per recording (the reconciliation read pattern)

```sql
SELECT * FROM (
  SELECT *,
    ROW_NUMBER() OVER (
      PARTITION BY conference_id, COALESCE(recording_file_id, '__conf__')
      ORDER BY last_updated_at DESC
    ) rn
  FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
  WHERE DATE(discovered_at) >= '2026-04-20'
) WHERE rn = 1
ORDER BY conference_id, recording_file_id NULLS FIRST;
```

This is what the M4 reconciliation sweep will use. Each row represents the latest known state for a (conference, recording) pair.

---

## Alert Thresholds — When to Escalate

### Green (expected)

- WF-11 executions: `status: "success"`, duration < 60s
- BigQuery rows: counts match expectations per query 1
- `#ops-alerts`: only PM review notifications (meeting titles + Promote/Reject buttons), zero `BQ: Audit Write Failure Alert` messages
- PM clicks Promote → `promoted` row appears in Query 3 within seconds

### Yellow (investigate but don't panic)

- WF-11 execution duration > 60s but status `success` — likely BigQuery or Google API latency. Check execution details for which node was slow.
- BigQuery row counts off by 1-2 — could be `insertId` dedup (same meeting processed in two overlapping executions within BQ's ~1-min dedup window). Harmless under append-only design; latest-wins read pattern still correct.
- `BQ: Audit Write Failure Alert` fires ONCE then subsequent executions are clean — transient BQ hiccup, auto-recovered. Check the alert's `error` field. D8 token cache might have expired mid-execution.

### Red (escalate immediately)

- WF-11 execution `status: "error"` — the main ingestion pipeline failed (not just an audit write). Check `n8n_executions get mode=error` for root cause. This is a pre-existing-code failure, not a Phase 1 issue (Phase 1 nodes all use `onError: continueErrorOutput` so they can't crash the main flow).
- `BQ: Audit Write Failure Alert` fires on EVERY execution — systematic BQ auth failure. Check: is `WF-BQ-Audit-Insert` still active? Did the SA token exchange fail? D8 staticData cache might be corrupted (PEM rotation?). Try clearing cache: deactivate then reactivate `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`).
- Zero `conference_ledger` rows after 3+ eligible meetings have clearly flowed — the fanout edges might not be firing. Check execution preview for whether `BQ: Build discovered Row` ran and how many output items it produced.
- `promoted` row never appears after PM approval — WF-11b-Promote's `BQ: Build Promoted Row` might be failing silently. Check WF-11b-Promote's local `BQ: Audit Write Failure Alert` in `#ops-alerts`.

---

## Rollback Procedure

If Phase 1 audit writes are causing production issues (extremely unlikely given `onError: continueErrorOutput` isolates them from the main flow):

### Quick fix: disable audit writes without removing nodes

Disable each `BQ: Insert <status> (EW)` node individually:
```
mcp__n8n-direct__n8n_update_partial_workflow id=IVkTrwmXcpuGDu6J operations=[
  {"type": "disableNode", "nodeName": "BQ: Insert discovered (EW)"},
  {"type": "disableNode", "nodeName": "BQ: Insert recording_fetched (EW)"},
  {"type": "disableNode", "nodeName": "BQ: Insert exempt (EW)"},
  {"type": "disableNode", "nodeName": "BQ: Insert drive_copied (EW)"},
  {"type": "disableNode", "nodeName": "BQ: Insert ghl_matched (EW)"},
  {"type": "disableNode", "nodeName": "BQ: Insert embedded (EW)"}
]
```

This keeps nodes in place (topology unchanged) but disables them. Main flow continues. Audit writes stop. Re-enable by replacing `disableNode` with `enableNode`.

### Full revert: restore pre-Phase-1 WF-11

n8n keeps version history. Identify the pre-Phase-1 `versionId` from the workflow's `workflowPublishHistory` and reactivate that version. See `reports/indexed-spinning-steele.md` Rollback section for the full procedure.

### BigQuery data cleanup

If test data or malformed rows were written during a failed deployment:
```sql
DELETE FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE source_workflow = 'WF-11'
  AND discovered_at > TIMESTAMP('2026-04-20T00:00:00Z');
```

**GDPR warning**: once real `participant_emails` are in the table, deletion has compliance implications. Consult before running.

---

## Post-Validation Checklist (after first 24-48 hours)

After the first few real meetings have flowed and you've run Queries 1-4:

- [ ] At least 1 matched meeting produced 5 `conference_ledger` rows (discovered → embedded)
- [ ] At least 1 unmatched meeting produced 4 rows (no `ghl_matched`)
- [ ] `recording_file_id` is correctly NULL on conference-level rows, populated on per-recording rows
- [ ] At least 1 PM Promote action produced a `promoted` row with `source_workflow = 'WF-11b-Promote'`
- [ ] Query 4 (reconciliation read pattern) returns sensible "latest state" per conference per recording
- [ ] Zero `BQ: Audit Write Failure Alert` messages in `#ops-alerts` from the audit-write EW nodes
- [ ] WF-11 execution durations are within the 10-30s expected range for eligible meetings
- [ ] D8 token cache is working: first audit write in an hour takes ~2400ms, subsequent ones ~700ms (observable in execution details)

Once all boxes are checked, Phase 1 is **fully validated with real data**. The next recommended action is P6 (`failed` error-workflow coverage) or P8 (Phase 2 `pending_classification` planning).

---

## Quick Reference: Node → Status → Grain

| WF-11 source node | Status written | Grain | `recording_file_id` |
|--------------------|---------------|-------|---------------------|
| Node 4 (Filter Meet Events) | `discovered` | conference | NULL |
| Node 7 (Has Recordings, true) | `recording_fetched` | conference | NULL |
| Node 8b (Skip External Org?, true) | `exempt` | conference | NULL |
| Node 10a (Merge CopiedFileId) | `drive_copied` | recording | fileId |
| Node 13a (Mark Processed matched) | `ghl_matched` | recording | fileId |
| Node 17 (Build Pinecone Record) | `embedded` | recording | fileId |

| WF-11b-Promote node | Status written | Grain | `recording_file_id` |
|----------------------|---------------|-------|---------------------|
| Promote Result (fanout) | `promoted` | recording | recordId (= fileId) |

---

*Validation runbook v1.0 — 2026-04-16. Covers first real data flow post-D1-cutoff (2026-04-20). Maintained by Single Brain project leads. Superseded when Phase 2 (`pending_classification`) changes the expected row patterns.*
