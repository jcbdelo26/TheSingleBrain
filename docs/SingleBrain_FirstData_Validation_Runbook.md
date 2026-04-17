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

## Triage Actions — One Recipe per Red Alert

When any Red-alert condition fires, run the corresponding triage recipe below. Each recipe is a fixed sequence: **inspect → diagnose → decide**. Do not improvise — the recipes are designed so the same sequence produces the same answer regardless of who runs them.

### Triage R1 — WF-11 execution `status: "error"`

**Inspect**:
```
mcp__n8n-direct__n8n_executions action=get id=<execId> mode=error
```

**Diagnose** — match the error signature to one of:

| Error pattern | Likely cause | Next check |
|---------------|-------------|------------|
| `invalid_grant: Invalid JWT Signature` | PEM rotation mid-execution OR `$vars` chunk mismatch | `tips/n8n-executeworkflow-api-quirks.md` #1 + `docs/SingleBrain_PEM_Rotation_Runbook.md` Step 4 (cache clear) |
| `HTTP 403 PERMISSION_DENIED` on Google API | DWD scope missing OR SA key revoked | `docs/SingleBrain_DWD_Scope_Audit.md` § Per-Workflow API Inventory |
| `HTTP 429 Too Many Requests` | Quota hit | `docs/SingleBrain_GCP_Quota_Audit.md` — check current burn rate |
| `ECONNREFUSED` / `ETIMEDOUT` | n8n → external network issue | retry manually in 5 min; if persistent, escalate to infra |
| `invalid syntax` from Slack | Node 18b IIFE corruption recurrence | `tips/n8n-runtime-dataflow.md` #3 |

**Decide**:
- Known cause in table → apply fix, re-trigger the scheduled poll (no manual re-run needed; WF-11 picks up on next 30-min cadence)
- Unknown pattern → pause WF-11 (`active: false`), screenshot error, @josh@ in `#single-brain-ops-alerts` with execId

### Triage R2 — `BQ: Audit Write Failure Alert` fires on EVERY execution

**Inspect**:
```
mcp__n8n-direct__n8n_executions action=list workflowId=bRGv8KZdBkSccllp limit=5
```
(WF-BQ-Audit-Insert ID is `bRGv8KZdBkSccllp`.)

**Diagnose** — likely one of:

| Signal | Likely cause | Fix |
|--------|-------------|-----|
| All executions `status: "error"` with `invalid_grant` | PEM rotation happened but D8 cache still serving old token | Deactivate + reactivate WF-BQ-Audit-Insert (clears staticData). Reference: [PEM Rotation Runbook Step 4](SingleBrain_PEM_Rotation_Runbook.md) |
| Executions `status: "success"` but Slack alert fires | BQ `insertErrors` non-empty — schema violation or NOT NULL field missing | Read the alert's `error` field; check recent schema changes against row payload |
| `workflowId` not found errors | WF-BQ-Audit-Insert became inactive | Reactivate (`n8n_update_partial_workflow active: true`) |
| Quota exceeded on BigQuery | Streaming insert rate limit (rare at our volume) | Check BQ project quota; wait 1 hour |

**Decide**:
- PEM/cache issue → apply Step 4 cache-clear, watch next 3 executions
- Schema issue → stop the specific audit branch by disabling the failing Insert EW node; leave main flow running (its `onError: continueErrorOutput` isolates the audit failure)
- Quota/infra → pause audit writes via Rollback § Quick fix below; escalate

### Triage R3 — Zero `conference_ledger` rows after 3+ eligible meetings

**Inspect**:
```
mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=10
# pick the most recent "success" execution
mcp__n8n-direct__n8n_executions action=get id=<execId> mode=preview nodeNames=["BQ: Build discovered Row","BQ: Insert discovered (EW)"]
```

**Diagnose**:

| Observation | Interpretation | Fix |
|-------------|---------------|-----|
| `BQ: Build discovered Row` ran but output has `_noEvents: true` or empty array | No eligible meetings actually passed Node 4's D1 cutoff filter | Check D1 cutoff date; confirm meetings are eligible (post-cutoff, have `conferenceData`) |
| `BQ: Build discovered Row` not in execution trace at all | Fanout edge from Node 4 → `BQ: Build discovered Row` disconnected | Run `n8n_validate_workflow`; check connections; re-add edge via `n8n_update_partial_workflow addConnection` |
| Builder ran, EW ran, but BQ query returns 0 rows | BigQuery streaming buffer delay (~1 min) OR `insertId` dedup window | Wait 2 min; re-run query |
| Builder ran, EW ran with `success: false` in its output | Row validation failure | Read EW's error output; fix row payload |

**Decide**:
- No eligible meetings → not actually an alert, just silence. Green.
- Disconnected fanout → apply connection fix, wait for next poll to verify
- Streaming delay → patience
- Row validation → code-level fix required; route to dev session

### Triage R4 — `promoted` row never appears after PM approval

**Inspect**:
```
mcp__n8n-direct__n8n_executions action=list workflowId=90AxnfJckVb1X2Z1 limit=5
```
(WF-11b-Promote ID is `90AxnfJckVb1X2Z1`.)

**Diagnose**:

| Signal | Cause | Fix |
|--------|-------|-----|
| WF-11b-Promote execution has `status: "error"` at `Call WF-11b-Promote` | Execute Workflow v1.2 `workflowInputs` filter issue | `tips/n8n-executeworkflow-api-quirks.md` #1 and #10 |
| Execution succeeded but BQ Build Promoted Row node skipped | Node wiring issue — fanout edge from `Promote Result` not connected | Validate workflow structure |
| BQ Build ran but Insert EW failed | Same causes as Triage R2 | Apply R2 recipe |
| Execution succeeded, BQ rows landed, but PM sees no Slack confirmation | `Slack: Confirm Action` node failed — check its execution | Check Slack API credentials; check rate limits |
| `Is Skipped?` routed to Blocked Result (record had `sb_reclassify_pending: true`) | Expected behavior when PM classification missing | Confirm `category` field was passed through Execute Workflow Trigger's `workflowInputs.values` — must include `category` |

**Decide**:
- Classify-then-promote chain broke → compare against `tips/n8n-runtime-dataflow.md` #2 (field loss) and #5 (cross-node references)
- Slack confirmation only → non-critical; BQ + Pinecone both reflect the promote; can be diagnosed without pausing system

---

## Monitoring Support Playbook — What Claude Does During Phase B

When the PTO asks Claude during the April 20-24 monitoring window, these are the canonical responses. Prefer running these over improvising — they produce consistent, comparable diagnostics.

### "Check the system" — one-page health summary

Claude runs, in order:
1. WF-11 last 10 executions: `mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=10`
2. BQ Query 1 (row counts by status) from § "Query 1" above
3. Count of `BQ: Audit Write Failure Alert` messages in `#single-brain-ops-alerts` over last 24h (if Slack access available; otherwise ask PTO)
4. WF-11b-Promote executions over last 24h

**Report format** (1 page):
```
Last 24h:
- WF-11: N executions, M success, K error. Avg duration: Xs.
- BQ conference_ledger: {discovered: N, recording_fetched: N, ..., promoted: N}
- Audit failures: 0 (or N with summary)
- WF-11b-Promote: N executions, M promoted, K blocked
- Anomalies: [concrete list, empty if clean]
Verdict: GREEN / YELLOW / RED per § Alert Thresholds
```

### "Did meeting X get processed?"

Given a meeting title or conferenceId:
```sql
SELECT processing_status, source_workflow, recording_file_id, last_updated_at
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE conference_id = '<conferenceId>'
   OR meeting_title LIKE '%<title>%'
ORDER BY last_updated_at
```
Report: the status timeline. If `embedded` is missing, explain why (exempt / unmatched GHL / blocked pre-classification). If `promoted` is missing, check WF-11b-Promote executions.

### "First promote — did it work end-to-end?"

Run Query 3 (promoted rows) + verify the corresponding Pinecone record moved from `caio-pending-review` to `caio-engagements` via a Pinecone fetch request. Report:
- BQ row present: YES/NO
- Pinecone namespace: `<actual>`
- Promote latency (Slack click → BQ row landing): Xs
- Expected: YES, `caio-engagements`, <10s

### "Is the system ready for more load?"

Aggregate over last 7 days (or however long data exists):
- Execution success rate: X%
- Avg duration: Xs
- P95 duration: Xs
- BQ write success rate: X% (1 - audit_alerts / total_writes)
- D8 cache hit rate: estimate from duration distribution (cold mints ~2400ms, warm ~700ms)

Report GREEN if all >95%, else list specific weaknesses.

---

## Post-Monitoring Sign-Off — Explicit Questions

Replace the checkbox list in "Post-Validation Checklist" (above) with these explicit yes/no questions the PTO answers before declaring Phase 1 validated:

1. **Coverage**: Did at least 1 meeting of EACH path flow?
   - Matched GHL path (5 rows: discovered, recording_fetched, drive_copied, ghl_matched, embedded): [YES/NO]
   - Unmatched path (4 rows, no ghl_matched): [YES/NO]
   - External-org exempt path (1-2 rows: discovered, exempt): [YES/NO]

2. **Lifecycle closure**: Did at least 1 meeting reach the `promoted` status after PM approval? [YES/NO]

3. **Grain correctness**: On a 2+ recording meeting, were there distinct rows per fileId for drive_copied/ghl_matched/embedded (not dedup-collapsed)? [YES/NO/N-A — no multi-recording meetings flowed]

4. **Classification**: Did classify-then-promote work end-to-end for at least 1 real meeting? (Slack button → Resolve PM Classification → V1 upsert → BQ promoted with correct `sb_category`, `sensitivity`, `owning_department`) [YES/NO]

5. **Failure isolation**: If any audit write failed, did the main flow continue? (Check: for that execution, did `Node 19 - Final LastRun Write` still execute?) [YES/NO/N-A]

6. **Latency**: Are execution durations in the 10-30s band for eligible meetings? [YES/NO]

7. **Token cache**: Did D8 cache behavior match expected (first mint ~2400ms, subsequent ~700ms within the hour)? [YES/NO]

8. **Alerting**: Zero unexpected alerts in `#single-brain-ops-alerts` during the monitoring window? [YES/NO]

**Verdict rules**:
- 8 YES → Phase 1 validated. Proceed to Phase C decision (full Phase 2 OR P6).
- Any Q1-Q4 NO (coverage/lifecycle/grain/classification) → Phase 1 NOT validated. Extend monitoring, add missing scenarios.
- Q5-Q8 NO → document exception in `docs/SingleBrain_SOP_Deviations.md`, decide whether to extend monitoring or proceed with awareness.

### Phase C decision criterion (after sign-off)

Based on observed failure modes during Phase B:

| Observed pattern | Recommended Phase C | Rationale |
|-----------------|---------------------|-----------|
| Zero failures, `pending_classification` retry queue is the visible gap | **Full Phase 2** (pending_classification + calendarEventId propagation, one atomic change) | Close the G3 reclassification loop |
| Specific execution-level failures observed that ledger can't diagnose | **P6: WF-Error-Handler** for `failed` status coverage | Close the audit-trail gap for error-path meetings |
| Both issues tied for urgency | Ship P6 first (smaller blast radius, 1 new workflow), then Phase 2 | Sequence atomic changes by size |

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

*Validation runbook v1.1 — 2026-04-18. v1.0 covered the queries only; v1.1 adds Triage Actions (one recipe per Red alert), Monitoring Support Playbook (canonical Claude responses during the April 20-24 window), and Post-Monitoring Sign-Off (8 explicit questions + Phase C decision criterion). See also: `tips/n8n-runtime-dataflow.md` and `tips/n8n-executeworkflow-api-quirks.md` cross-referenced in triage recipes.*
