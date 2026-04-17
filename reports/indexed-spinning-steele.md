# Plan — Wave 2 Items 6+7: Wire BigQuery into WF-11

**Plan ID**: indexed-spinning-steele
**Date drafted**: 2026-04-15
**Author**: Claude (Opus 4.6) — planning session
**Status**: v1.5.3 PHASE 1 COMPLETE — C4 MONITORING GATE PASSED — 2026-04-16. 20+ post-modification scheduled executions all `success`, zero `#ops-alerts` fires. `BQ: Build discovered Row` confirmed executing with `_noEvents` guard returning empty output as designed (verified via execution 13350 preview: 8 nodes ran including the new Builder, EW never fired). Execution durations within pre-mod range (350-2000ms). **Phase 1 is production-stable.** Next: commit repo artifacts per-file, then Phase 2 planning when ready.
**Branch**: `feature/wf-11-meet-recording-sync`

---

## Context

**Why now.** WF-11 (Meet Recording Sync) was activated in n8n production earlier today (2026-04-15) after eight review passes and 11/11 post-activation verification. The handoff document [docs/SingleBrain_Handoff_2026_04_15.md](../docs/SingleBrain_Handoff_2026_04_15.md) lists five forward priorities. Priority 1 is a tactical 30-min health check (single `mcp__n8n-direct__n8n_executions` call). **Priority 2 — Wire BigQuery into WF-11 (Wave 2 Items 6+7) — is the next substantive build.** Its BigQuery tables (`conference_ledger`, `pending_classification`) already exist in `high-bee-492616-f4.single_brain_audit`, the service account already has BigQuery Data Editor on the dataset, and both are tightly coupled to the just-activated WF-11 — so every hour they are not wired is an hour of lost audit trail.

**What this enables.**
1. **GDPR DSAR cascade deletion** — `conference_ledger` becomes the authoritative participant → Pinecone-record mapping needed to honor deletion requests.
2. **M4 reconciliation sweep** — the Cloud Function that will diff Pinecone state against the ledger (separate item, out of scope here) requires the ledger to be populated first.
3. **G3 fail-closed reclassification** — when WF-12 hasn't yet tagged `sb_category` on a meeting, WF-11 currently has no safe holding pattern. Item 7 creates the retry queue so the reconciliation sweep (separate item) can fail-closed to `restricted` after 45 min.

**What this does not do.**
- The M4 reconciliation sweep Cloud Function (reads both tables, updates resolution status). That is a separate GCP deployment.
- WF-11b-Promote updates to `conference_ledger` when a PM promotes a record. Small follow-up; can be rolled in or split.
- Query Interface writes to `query_audit` (3rd table; driven by Query Interface subworkflow `bRR9HP5YbiOK9XuC`, not WF-11).

---

## Scope

| Item | What | Workflow | Writer pattern |
|------|------|----------|----------------|
| **6** | Audit-trail writes to `conference_ledger` at each major processing step | WF-11 (`IVkTrwmXcpuGDu6J`) | Append-only INSERT per status transition |
| **7** | Quarantine missing-classification meetings to `pending_classification` | WF-11 (`IVkTrwmXcpuGDu6J`) | Single INSERT per meeting when `sb_category` missing |
| **6b** | `promoted` ledger transition from PM-approval flow | WF-11b-Promote (`90AxnfJckVb1X2Z1`) | Append-only INSERT after successful Pinecone namespace move |

**Out of scope** (explicit): reconciliation sweep Cloud Function (reads both tables, drives `resolved` updates), Query Interface `query_audit` writes, WF-12 PEM migration (deferred security item P4), WF-13 Gemini Notes, stale-doc cleanup of Setup Guide Step 7 (separate doc PR).

---

## Architecture Decisions

### D1. Auth: Service-account IAM JWT (no DWD) — per 2026-04-15 handoff, not the stale schema doc

The schema doc [docs/SingleBrain_BigQuery_Schema_Step17.md:244-246](../docs/SingleBrain_BigQuery_Schema_Step17.md#L244) and Setup Guide [Step 7](../docs/SingleBrain_BigQuery_Setup_Guide.md) say to add DWD scope `bigquery.insertdata`. **Those instructions are stale** — they predate Path C. The authoritative source is [docs/SingleBrain_Handoff_2026_04_15.md:126](../docs/SingleBrain_Handoff_2026_04_15.md#L126): *"No DWD scope needed for BigQuery (uses SA IAM directly)."*

Therefore: a **new dedicated JWT node** in WF-11 will mint a BigQuery access token with:
- `iss`: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
- `aud`: `https://oauth2.googleapis.com/token`
- `scope`: `https://www.googleapis.com/auth/bigquery.insertdata`
- **No `sub` claim** (no impersonation — this is the sole difference from Node 2 and Node 8's DWD tokens)
- Signed RS256 with the same `$vars.SA_PEM_B64_1/2/3` concatenated-base64 PEM used by Nodes 2 and 8 — reuse verbatim.

Token lifetime 3600 s; cache in workflow-run state and reuse within the same execution.

**Side note:** the Setup Guide's Step 7 (adding `bigquery.insertdata` to DWD) should be marked obsolete in a post-build follow-up — not in this plan's scope, but worth flagging.

### D2. Storage pattern: append-only, not mutable rows

BigQuery streaming inserts (`tabledata.insertAll`) have a 90-minute streaming buffer during which DML UPDATEs are rejected. The ledger's "usage" section in [Schema doc lines 210-221](../docs/SingleBrain_BigQuery_Schema_Step17.md#L210) describes UPDATE semantics across transitions, but the same schema clusters by `conference_id, processing_status` and partitions by `DATE(discovered_at)` — both cluster/partition choices that make sense only if rows are append-only.

**Decision:** one row per status transition. Latest row per `conference_id` wins. Read pattern for any consumer:
```sql
SELECT * FROM (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY conference_id ORDER BY last_updated_at DESC) rn
  FROM single_brain_audit.conference_ledger
) WHERE rn = 1
```

This is idempotent-safe: retrying a status emits a duplicate row with identical `last_updated_at` — harmless. It also enables a full history view for free.

### D3. Write timing: which nodes trigger a ledger row

Per [Schema doc lines 210-221](../docs/SingleBrain_BigQuery_Schema_Step17.md#L210), six status transitions. Mapped to WF-11 nodes:

Schema enum (line 89-90): `'discovered', 'recording_fetched', 'drive_copied', 'ghl_matched', 'embedded', 'promoted', 'exempt', 'failed'`. Mapped to actual WF-11 topology (verified via `n8n_get_workflow structure` 2026-04-15, **with two corrections from post-R1 verification 2026-04-16**):

| Status | After which WF-11 node | Trigger | Per-conf or per-rec |
|--------|------------------------|---------|---------------------|
| `discovered` | `Node 4 - Filter Meet Events` (code) | Every eligible meeting that passes D1 cutoff | **conference** |
| `recording_fetched` | `Node 7 - Has Recordings` (if, true branch → Node 8) | Meetings with at least one `video/mp4` attachment | **conference** |
| `exempt` | `Node 8b - Skip External Org?` (if, true branch → Node 8c) | External-org meetings (compliance skip) | **recording** ← Node 8 has already split to per-recording items by this point |
| `drive_copied` | `Node 10a - Merge CopiedFileId` (code) | Per recording | **recording** |
| `ghl_matched` | `Node 13a - Mark Processed (matched)` | Matched branch only; unmatched branch writes no `ghl_matched` row | **recording** |
| `embedded` | **`Node 17 - Build Pinecone Record`** (NOT after Node 16 — see correction note below) | Per recording whose embedding succeeded | **recording** |
| `failed` | Error-handler branch (to be added; currently WF-11 has no global error trap — see Risks) | Any node failure | deferred |
| `promoted` | `Delete from caio-pending-review` success inside WF-11b-Promote | Per PM approval action | **recording** |

**Correction note (post-R1 verification)**:
- **`embedded` moved from Node 16 → Node 17.** Node 16 (OpenAI HTTP Request) outputs the embedding response `{data, model, object, usage}` — the per-recording context (`fileId`, `conferenceId`) is LOST at that node. Node 17 preserves `_original` on its output, so `$json._original.fileId` and `$json.id` are both usable at Node 17's downstream. Emitting `embedded` after Node 17 still correctly reflects "embedding completed" because Node 17 only runs if Node 16 succeeded.
- **`exempt` re-categorized as per-recording.** Node 8's code is `readyRecordings.map(r => ({ json: { fileId, conferenceId, ... } }))` — one item per recording. Node 8b operates on those per-recording items. A meeting with 3 recordings produces 3 `exempt` rows, so the per-recording `insertId` (with `fileId`) is required to avoid BQ dedup collision. *(NOTE: this v1.5.1 correction was itself corrected by R3-2 in v1.5.3 — `exempt` is actually CONFERENCE-level because Node 8b's true branch receives the skip item from Node 8's early return, before per-recording split. See v1.5.3 appendix D3 correction.)*

Including the `promoted` transition closes the ledger's lifecycle loop. Including the `ghl_matched` transition matches the schema enum and is a gate we can afford cheaply.

### D4. Use a reusable subworkflow for the BigQuery write, not 6 copied HTTP Request nodes

Cleaner design: create one new subworkflow, e.g. `WF-BQ-Audit-Insert`, that accepts `{tableName, row}`, mints the token (or receives it), and POSTs to `insertAll`. WF-11 calls it 6 times (once per transition) with a different `row` payload each time. This avoids copy-paste drift and centralizes the auth logic.

**Tradeoff:** one more workflow to maintain, but six fewer places auth could go wrong. This matches the pattern already used for WF-11b-Promote (subworkflow for repeated logic).

### D5. `pending_classification` write happens pre-embedding, not post

Per [Schema doc line 225](../docs/SingleBrain_BigQuery_Schema_Step17.md#L225): *"When WF-11 fires on Pub/Sub and `sb_category` is missing: Insert row with retry_count = 0, retry_at = now + 15min."* Placement: **branch off before Node 16 (embedding)** — don't waste an OpenAI call on a meeting we're about to quarantine. The branch check reads `event.extendedProperties.shared.sb_category`; missing → insert `pending_classification` row, terminate this meeting's path. Present → continue to Node 16.

Set `sb_reclassify_pending: true` on any Pinecone record written later (when retry sweep fails to classify within 45 min) — but that flag-setting lives in the reconciliation sweep, not here.

### D6. `insertId` for idempotency — per-conference vs per-recording variants

Streaming insert accepts an `insertId` that BigQuery uses for best-effort deduplication within a ~1-minute (Google: "few minutes") window. The pattern needs a per-site discriminator because WF-11 processes multiple recordings per conference:

- **Per-conference sites** (`discovered` after Node 4, `recording_fetched` after Node 7): `{conferenceId}:{status}:{executionId}` — safe because these fire at most once per conference per execution.
- **Per-recording sites** (`exempt` after Node 8b, `drive_copied` after Node 10a, `ghl_matched` after Node 13a, `embedded` after Node 17): `{conferenceId}:{fileId}:{status}:{executionId}` — the `fileId` (per-recording unique ID from Node 8) prevents collision when a single meeting has multiple recordings. **Without `fileId`, BQ's dedup window would silently drop subsequent recordings' rows** — caught in verification R1 as a critical bug. Post-R1 verification also moved `exempt` from "per-conference" to "per-recording" (Node 8 emits per-recording items, so Node 8b fires per-recording).
- **WF-11b-Promote `promoted` row**: `{conferenceId}:{fileId}:promoted:{executionId}` — file-scoped, consistent with other per-recording writes.

Retry at the n8n layer (via `retryOnFail: true, maxTries: 3, waitBetweenTries: 5000 ms`) will re-send the same `insertId` within the dedup window — safe.

### D8. Token caching via subworkflow static data (post-verification R1)

**Added 2026-04-16 after verification found 6× token mints per meeting at scale.** The subworkflow architecture (D4) makes per-execution in-memory caching impossible — each Execute Workflow call is a separate execution context with no shared memory to the parent. Solution: cache the BQ access token in n8n's **workflow-level static data**, which DOES persist across all invocations of the subworkflow.

Implementation in `Mint BQ Token + Prepare Body`:
- On entry, read `$getWorkflowStaticData('global').bqToken` and `.bqTokenExp`.
- If a token exists AND (`bqTokenExp - now_seconds`) ≥ **300 seconds** (5-minute safety buffer), reuse it.
- Otherwise mint a fresh JWT, exchange for a new access token, and write both `bqToken` + `bqTokenExp` (from Google's `expires_in` field) back into staticData.

**Verified**: back-to-back smoke tests showed 2387 ms (cold mint) → 732 ms (cache hit), a 3.3× speedup. The cache genuinely persists across distinct executions.

**PEM-rotation caveat**: cached tokens survive PEM rotation until their own 1-hour expiry. This is not a correctness issue (the old token remains valid until Google expires it), but the P4 key-rotation runbook should include a manual cache-clear step after PEM rotation: either delete `staticData.bqToken` via n8n UI or force a refresh by temporarily setting `bqTokenExp = 0`.

**Also secured in the same round**: subworkflow's `saveDataSuccessExecution` flipped from `"all"` → `"none"` so the live access token doesn't persist in n8n's execution history database.

### D7. Explicit timestamps on every row — streaming ignores column DEFAULTs

**Discovered during post-upgrade smoke test (2026-04-16).** BigQuery's `tabledata.insertAll` API does **NOT** apply `DEFAULT CURRENT_TIMESTAMP()` column defaults from the table schema. Streaming expects every NOT NULL field to be explicitly supplied in the row payload. Only DML (`INSERT INTO ... VALUES ...`) applies defaults.

This affects three NOT NULL timestamp columns across our two tables:

| Table | Column | Schema DEFAULT | Required in streaming payload? |
|-------|--------|---------------|--------------------------------|
| `conference_ledger` | `discovered_at` | `CURRENT_TIMESTAMP()` | **Yes — must be explicit** |
| `conference_ledger` | `last_updated_at` | `CURRENT_TIMESTAMP()` | **Yes — must be explicit** |
| `pending_classification` | `queued_at` | `CURRENT_TIMESTAMP()` | **Yes — must be explicit** |
| `query_audit` | `queried_at` | `CURRENT_TIMESTAMP()` | Yes (not in this plan's scope, but relevant to Query Interface workflow) |

Under our append-only model (D2), `discovered_at` semantically becomes "when this ROW was written" rather than "when the meeting was first discovered". That's fine — the latter can be reconstructed via `MIN(discovered_at) GROUP BY conference_id`. Setting `discovered_at = last_updated_at = new Date().toISOString()` on every row is the simplest pattern.

**Smoke test evidence**: the first attempt failed with `"Missing required field: Msg_0_CLOUD_QUERY_TABLE.queried_at"` from BigQuery row-validation. Adding `queried_at: new Date().toISOString()` to the smoke-test payload produced HTTP 200. Step 3/4/5 payloads below have been updated to reflect this.

---

## Implementation Steps

### Step 0 — Priority-1 health check (gate)

Before building anything, verify WF-11 is healthy since activation:

```
mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=10
```

Expected: executions are running on 30-min cadence with status `success` (or `waiting` if no eligible meetings). If any are `error`, pause this plan and triage first.

### Step 1 — Build the BigQuery-token JWT logic

**New Code node** (tentatively Node 23) inside `WF-BQ-Audit-Insert` subworkflow:
- Reassemble `$vars.SA_PEM_B64_1 + $vars.SA_PEM_B64_2 + $vars.SA_PEM_B64_3` → base64-decode → PEM string.
- Build JWT header `{alg:"RS256", typ:"JWT"}` and claims `{iss, scope, aud, iat, exp}` — **no `sub`**.
- Sign with the Node.js `crypto` module (`crypto.createSign('RSA-SHA256')`) as in existing Node 2 / Node 8.
- POST to `https://oauth2.googleapis.com/token` with `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=<jwt>` → returns `access_token`.

**Reuse**: copy the crypto/signing block verbatim from existing Node 2 in WF-11. Only the claims object changes (drop `sub`, change `scope`).

### Step 2 — Build the `WF-BQ-Audit-Insert` subworkflow

Three nodes:
1. **Inputs**: `tableName` (string), `row` (object), optional `insertId` (string; default uuid).
2. **JWT mint** (Step 1).
3. **HTTP Request**:
   - URL: `https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/datasets/single_brain_audit/tables/{{$json.tableName}}/insertAll`
   - Method: POST
   - Headers: `Authorization: Bearer {{access_token}}`, `Content-Type: application/json`
   - Body: `{"rows": [{"insertId": "{{$json.insertId}}", "json": {{$json.row}}}], "skipInvalidRows": false, "ignoreUnknownValues": false}`
4. **Response check**: if `insertErrors` in response → throw with the error detail so WF-11's caller can see it. Empty `insertErrors` = success.

### Step 3 — Insert ledger-write calls into WF-11 (Item 6)

**Topology (post-R1 verification — fanout, no `_passthrough`)**: each source node connects to BOTH its original downstream (main flow, unchanged) AND a new audit branch that terminates. The audit branch is: `BQ: Build <status> Row` (Code) → `BQ: Insert <status> (EW)` (Execute Workflow, with `onError: "continueErrorOutput"`). All 6 EW error outputs funnel into **one shared** `BQ: Audit Write Failure Alert` node that posts to `#ops-alerts`. No Restore-Original-Item nodes needed because the main flow never enters the audit branch.

At each of the six happy-path transitions in D3 (discovered, recording_fetched, exempt, drive_copied, ghl_matched, embedded), add a `BQ: Build <status> Row` Code node + `BQ: Insert <status> (EW)` Execute Workflow node calling `WF-BQ-Audit-Insert` with:

```js
// Per-conference site (discovered / recording_fetched / exempt):
{
  tableName: "conference_ledger",
  insertId: `${conferenceId}:${status}:${$execution.id}`,   // D6: per-conference variant
  row: { ... }  // see shared row shape below
}

// Per-recording site (drive_copied / ghl_matched / embedded):
{
  tableName: "conference_ledger",
  insertId: `${conferenceId}:${fileId}:${status}:${$execution.id}`,   // D6: includes fileId to avoid collision
  row: { ... }
}

// Shared row shape:
{
  conference_id: conferenceId,
  processing_status: status,                  // from D3 table
  source_workflow: "WF-11",
  execution_id: $execution.id,
  organizer_email: organizerEmail,
  participant_emails: participantEmails,      // array
  meeting_title: meetingTitle,
  meeting_date: (meetingDate || '').split('T')[0] || null,   // defensive: BQ DATE wants YYYY-MM-DD only
  pinecone_namespace: "caio-pending-review",
  pinecone_record_ids: pineconeRecordIds,     // populated at "embedded" status onward
  sb_category: sbCategory,
  sensitivity: sensitivity,
  sb_recording_exempt: isExempt,
  sb_exempt_reason: exemptReason,
  discovered_at: new Date().toISOString(),    // D7: must be explicit (streaming ignores DEFAULT)
  last_updated_at: new Date().toISOString()   // D7: must be explicit
  // promoted_at, reconciliation_* are nullable — leave unset on this row
}
```

**Builder for `discovered` also needs a no-events guard** (R1 issue 6): Node 4 can emit `{ _noEvents: true }` instead of a conference object. Add at the top of the Builder: `if (src._noEvents) return [{ json: { ...src, _bqSkipped: true } }];` — and route this skipped item past the EW on the main flow so it doesn't crash.

Wire each Execute Workflow node as a **fanout branch** from (not in-line replacement of): Node 4 (→ `discovered`), Node 7's true branch (→ `recording_fetched`), Node 8b's true branch (→ `exempt`), Node 10a (→ `drive_copied`), Node 13a (→ `ghl_matched`), and **Node 17** (→ `embedded` — corrected post-R1: previously planned after Node 16, moved to Node 17 because Node 16's output strips recording context). Each source node keeps its original main-flow edge AND gets a second edge into `BQ: Build <status> Row → BQ: Insert <status> (EW)`. Note the `failed` status is deferred to a follow-up because WF-11 currently has no global Error Workflow configured — adding one is a small separate task and would require a new "WF-Error-Handler" workflow that reads execution context and writes a `failed` ledger row.

### Step 3.5 — Shared audit-failure alert (R1 issue 4)

Add ONE node shared across all 6 EW call sites: `BQ: Audit Write Failure Alert` (HTTP Request to Slack Web API). Configure each EW with `onError: "continueErrorOutput"`. Connect every EW's error output edge into this single Slack node. When any audit write fails, we get a single `#ops-alerts` message like:

> ⚠️ WF-11 BQ audit write FAILED — status=`drive_copied`, conference=`<id>`, error=`<msg>`

This is the **alerting complement to `continueOnFail`-equivalent behavior**: main-flow ingestion never blocks on audit failures, but we don't silently lose audit rows — we know about every one. Reconciliation sweep (separate Cloud Function, out of scope) can use the ledger + BQ logs to confirm final consistency.

### Step 4 — Insert `pending_classification` branch (Item 7)

Both `Node 13a (matched)` and `Node 15 (unmatched Slack alert)` currently feed directly into `Node 16 - OpenAI Embedding`. Insert an IF node on BOTH incoming connections, or converge them through a single IF:

1. **IF node** (`Node 15b - Has sb_category?`) checking `$json.event.extendedProperties.shared.sb_category` exists and is non-empty. Both Node 13a and Node 15 connect to this IF instead of directly to Node 16.
2. **True branch** (category present): connect to Node 16 unchanged — embedding proceeds.
3. **False branch** (category missing):
   - Call `WF-BQ-Audit-Insert` with:
     ```js
     {
       tableName: "pending_classification",
       insertId: `${conferenceId}:pending:${$execution.id}`,
       row: {
         conference_id: conferenceId,
         calendar_event_id: calendarEventId,
         retry_count: 0,
         retry_at: new Date(Date.now() + 15*60*1000).toISOString(),
         max_retries: 3,
         organizer_email: organizerEmail,
         meeting_title: meetingTitle,
         meeting_date: meetingDate,
         resolved: false,
         queued_at: new Date().toISOString()    // D7: must be explicit (streaming ignores DEFAULT)
       }
     }
     ```
   - Also write a `conference_ledger` row with status `'discovered'` (or a new sentinel status `'pending_classification'` — see open question Q1) so the ledger has a record that this meeting is in-flight.
   - Terminate this branch (no Node 16 / Node 17 / Node 18 calls). The reconciliation sweep will pick it up later.

### Step 5 — Wire WF-11b-Promote to emit `'promoted'` ledger row (Item 6b)

Open WF-11b-Promote (`90AxnfJckVb1X2Z1`). The namespace-move sequence is: `V1: Upsert to caio-engagements (FIRST)` → `V4: Re-upsert Source with Tombstone` → `Delete from caio-pending-review` → `Promote Result`. Insert the new Execute Workflow node **between `Delete from caio-pending-review` and `Promote Result`** so the audit write happens after the move completes but before the success response returns to the caller. Call `WF-BQ-Audit-Insert` with:

```js
{
  tableName: "conference_ledger",
  insertId: `${conferenceId}:promoted:${$execution.id}`,
  row: {
    conference_id: conferenceId,                   // from the promoted record's metadata
    processing_status: "promoted",
    source_workflow: "WF-11b-Promote",             // not WF-11 — distinguishes origin
    execution_id: $execution.id,
    pinecone_namespace: "caio-engagements",        // NEW namespace post-promotion
    pinecone_record_ids: [recordId],
    promoted_at: new Date().toISOString(),
    discovered_at: new Date().toISOString(),       // D7: required on every append-only row
    last_updated_at: new Date().toISOString()      // D7: required on every append-only row
    // Other columns (organizer_email, participant_emails, etc.) carry forward from the record's
    // Pinecone metadata — populate from the record read at the top of Promote, don't re-fetch Calendar.
  }
}
```

Wire on the success path only — a failed promotion should *not* emit a `'promoted'` row (the previous status stays latest, and the PM can retry).

### Step 6 — Smoke test in n8n

1. Use `mcp__n8n-direct__n8n_test_workflow` with a synthetic calendar event that has all required fields and `sb_category: "strategy"` → expect 4 rows in `conference_ledger` (discovered → recording_fetched → drive_copied → embedded).
2. Run a second synthetic event with `sb_category` missing → expect 1 row in `pending_classification` and 1 row (`discovered`) in `conference_ledger`, no Pinecone write, no OpenAI call.
3. Run a third synthetic event that fails mid-flow (e.g. invalid recording URL) → expect a `failed` row in `conference_ledger`.
4. Trigger WF-11b-Promote manually against the first synthetic event's record in `caio-pending-review` → expect a 5th `conference_ledger` row with `processing_status: 'promoted'`, `source_workflow: 'WF-11b-Promote'`, and `pinecone_namespace: 'caio-engagements'`. Verify the Pinecone record moved to the production namespace.

### Step 7 — Activate and monitor

After smoke-test green:
- Save `WF-BQ-Audit-Insert` as active.
- Save updated WF-11 as active.
- Save updated WF-11b-Promote as active.
- Watch the next 3 scheduled WF-11 executions (~90 min) via `mcp__n8n-direct__n8n_executions`.
- Query BigQuery to confirm rows arriving: `SELECT processing_status, COUNT(*) FROM single_brain_audit.conference_ledger GROUP BY 1`.
- When the first real PM approval fires, verify a `'promoted'` row lands in the ledger.

---

## Files / n8n Artifacts to Modify

| Artifact | Location | Change |
|----------|----------|--------|
| WF-11 workflow | n8n (`IVkTrwmXcpuGDu6J`) | Add ~7 new nodes: 6× Execute Workflow (ledger writes), 1× IF (sb_category branch), 1× Execute Workflow (pending_classification) |
| WF-11b-Promote workflow | n8n (`90AxnfJckVb1X2Z1`) | Add 1 Execute Workflow node on Promote success path → `WF-BQ-Audit-Insert` with `status: 'promoted'` row |
| WF-BQ-Audit-Insert | n8n (new) | New subworkflow: Inputs → JWT mint → HTTP Request |
| [config/agent_clearance_lookup.json](../config/agent_clearance_lookup.json) | repo | No change (this plan doesn't touch agent clearance) |
| [docs/SingleBrain_BigQuery_Schema_Step17.md](../docs/SingleBrain_BigQuery_Schema_Step17.md) | repo | No change; mark stale auth instructions (line 244-246) in a follow-up |
| [docs/SingleBrain_Handoff_2026_04_16.md](../docs/SingleBrain_Handoff_2026_04_16.md) | repo (new) | Post-completion handoff entry |
| [reports/indexed-spinning-steele.md](./indexed-spinning-steele.md) | this file | Mark status `DONE` on completion |

No application code changes — this is an n8n-workflow build plus a new subworkflow.

---

## Reuse Inventory

| To reuse | Source | What to copy |
|----------|--------|--------------|
| PEM reassembly + RS256 signing | WF-11 Node 2 (Build DWD Token) | Entire crypto block; drop `sub` claim for BQ variant |
| HTTP Request node template | WF-11 Node 11b (GHL) or Node 16 (OpenAI) | Headers pattern (`Authorization: Bearer`), error-handling |
| Execute Workflow pattern | WF-11 → WF-11b-Promote (workflow `90AxnfJckVb1X2Z1`) | Parameter passing shape |
| Schema constants | [docs/SingleBrain_BigQuery_Schema_Step17.md](../docs/SingleBrain_BigQuery_Schema_Step17.md) lines 82-128 (ledger), 133-164 (pending) | Column names exactly as defined |
| n8n-workflow-validator skill | [.claude/skills/n8n-workflow-validator/SKILL.md](../.claude/skills/n8n-workflow-validator/SKILL.md) | Run against the new subworkflow JSON before save |

---

## Verification (End-to-End Test Plan)

### Smoke tests (pre-activation)

1. **BQ token mint** — call `WF-BQ-Audit-Insert` in isolation with a no-op test row to the `query_audit` table (harmless; delete the test row after). Verify HTTP 200 and empty `insertErrors`.
   ```
   mcp__n8n-direct__n8n_test_workflow subworkflowId=<new-id>
   ```
2. **Item 6 happy path** — synthetic eligible meeting with all fields. Query:
   ```sql
   SELECT processing_status, last_updated_at
   FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
   WHERE conference_id = '<synthetic_id>'
   ORDER BY last_updated_at;
   ```
   Expect 4 rows: discovered, recording_fetched, drive_copied, embedded.
3. **Item 7 quarantine path** — synthetic meeting with `sb_category` stripped. Expect 1 row in `pending_classification`, 1 row (`discovered`) in `conference_ledger`, zero Pinecone upserts in `caio-pending-review` namespace (verify via Pinecone query).
4. **Failure path** — synthetic meeting with a malformed attachment URL. Expect `failed` row in `conference_ledger` with a non-null `sb_exempt_reason` or equivalent error captured.
5. **Idempotency** — re-run the same test twice. Expect the second insert to either be dropped by `insertId` dedup or produce a duplicate row harmlessly (depending on BQ's 1-min dedup window).

### Post-activation monitoring (first 3 cycles, ~90 min)

```
mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=10
```
- All executions `success`.
- BigQuery row count > 0 on `conference_ledger` if any eligible meetings processed.
- No `insertErrors` visible in execution logs.

### Review gate

Before marking DONE, run through the `single-brain-plan-reviewer` subagent against this plan, and the `privacy-compliance-checker` for the new PII surface (participant_emails now landing in BQ). Both are short reviews — not the full 8-pass gauntlet, but matches the project's review discipline.

---

## Rollback

1. Deactivate WF-11 in n8n (`mcp__n8n-direct__n8n_update_partial_workflow active=false`) — existing scheduled executions complete; no new ones start.
2. Remove the 8 new nodes from WF-11 (revert to pre-change JSON — n8n keeps version history).
3. Delete rows from `conference_ledger` / `pending_classification` if they contain test data:
   ```sql
   DELETE FROM `single_brain_audit.conference_ledger` WHERE source_workflow = 'WF-11' AND discovered_at > '<cutoff>';
   ```
4. Re-activate WF-11.

Real data in the audit tables has GDPR implications — consult before deleting.

---

## Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|-----------|
| DWD scope confusion (someone follows stale Setup Guide Step 7 and adds `bigquery.insertdata` to DWD) | Medium | Low (cosmetic — adds unused scope) | Call out in Architecture Decision D1; document in post-build handoff |
| Streaming-buffer write delay blocks early queries | High (expected) | Low (rows arrive, just not instantly SELECT-able for ~1 min) | Expect and document; smoke tests should not `SELECT` immediately after INSERT |
| `insertId` dedup window (~1 min) doesn't cover n8n retries | Low | Low (extra rows, latest-wins read pattern is safe) | Append-only design absorbs this |
| PEM rotation breaks the new JWT node | Low | High (stops all BQ writes) | PEM is already centralized in `$vars`; rotation runbook (P4) will cover this node automatically |
| `participant_emails` in BQ creates new DSAR surface | Certain (this is the goal) | Low (dataset is SA + joshdelos only) | Access already restricted per Setup Guide Step 6; column-level policy deferred per Schema doc line 192-194 |
| Subworkflow error swallows BQ write failure | Medium | Medium (ledger gets gaps) | Step 2's response check throws explicitly; WF-11 parent must propagate, not ignore |

---

## Open Questions (to resolve before or during build)

**Q1.** When a meeting is quarantined via Item 7, should the corresponding `conference_ledger` row use status `'discovered'` or a new sentinel like `'pending_classification'`? The schema's valid-status enum (line 89-90) doesn't include the latter. Cleanest: write `'discovered'` with `sb_category = null`, and let the reconciliation sweep update to `'embedded'` once the retry succeeds.

**Q2.** Should `WF-BQ-Audit-Insert` be a single subworkflow handling both tables, or split into two (one per table)? Single is simpler; split would let each have its own `insertId` naming convention and row validator. **Default: single**, revisit if validation gets hairy.

**Q3.** ✅ **RESOLVED**: User confirmed WF-11b-Promote's `'promoted'` ledger update is in scope (Step 5 added). The ledger's lifecycle loop (`discovered → embedded → promoted`) is closed.

**Q4.** Do we add a `conference_ledger` row for every `discovered` meeting (even non-eligible ones filtered out by Node 4)? **Default: no** — only post-Node-4 survivors get ledger rows. Non-eligible meetings shouldn't pollute the audit trail.

---

## What "Done" Looks Like

- WF-11 contains 7-8 new nodes; workflow active.
- WF-11b-Promote contains 1 new node (ledger write on promote success); workflow active.
- `WF-BQ-Audit-Insert` subworkflow exists and is active.
- Smoke tests 1-5 all PASS (Step 6), including the Promote → `'promoted'` row check.
- A live production meeting flowing through WF-11 produces at least 1 row in `conference_ledger` and (if classification was missing) at least 1 row in `pending_classification`.
- First live PM approval produces a `'promoted'` row in `conference_ledger` with `source_workflow: 'WF-11b-Promote'`.
- New handoff doc `docs/SingleBrain_Handoff_2026_04_16.md` committed with updated status.
- This plan file marked `STATUS: DONE` with a pointer to the commit range.

---

*Plan v1.0 — drafted 2026-04-15 by Claude Code planning session. Awaiting user approval.*

---

## Build Status — 2026-04-15 (post-approval, paused on blocker)

### What was built

| Artifact | ID | State | Notes |
|----------|----|----|-------|
| `WF-BQ-Audit-Insert` subworkflow | `bRGv8KZdBkSccllp` | **inactive**, clean 4-node state | JWT mint + HTTP Request + response validator. Smoke-tested via temp webhook (now removed). |
| `WF-BQ-Audit-Insert-Test-Caller` | (deleted) | n/a | Abandoned — `executeWorkflow` node's API serialization fought us (workflowInputs resourceMapper auto-injection at v1.2). Pivoted to a temporary webhook directly on the subworkflow, then removed it. |
| `conference_ledger` nodes in WF-11 | n/a | **not built** | Blocked by billing tier discovery before modifying live WF-11. |
| `pending_classification` branch in WF-11 | n/a | **not built** | Same block. |
| `promoted` node in WF-11b-Promote | n/a | **not built** | Same block. |

WF-11 and WF-11b-Promote are untouched in production. Nothing risky was shipped.

### What the smoke test proved

The JWT + PEM + token-exchange architecture works end-to-end:
- `Mint BQ Token + Prepare Body` ran in 62 ms and returned a valid `access_token` from the Google OAuth token endpoint.
- The no-`sub` SA-IAM JWT pattern (D1) is correct — token exchange succeeded on `https://www.googleapis.com/auth/bigquery.insertdata`.
- The full request URL was constructed correctly: `https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/datasets/single_brain_audit/tables/query_audit/insertAll`.
- The request body shape is valid (Google parsed it and gave a semantic error, not a 400).

### The blocker

On the `POST to insertAll` call, Google returned:

```
HTTP 403 PERMISSION_DENIED
{
  "error": {
    "code": 403,
    "status": "PERMISSION_DENIED",
    "message": "Access Denied: BigQuery BigQuery: Streaming insert is not allowed in the free tier",
    "errors": [{
      "domain": "global",
      "reason": "accessDenied",
      "message": "Access Denied: BigQuery BigQuery: Streaming insert is not allowed in the free tier"
    }]
  }
}
```

**Meaning:** GCP project `high-bee-492616-f4` is on BigQuery sandbox (free tier). Google blocks `tabledata.insertAll` entirely on sandbox. This is a **billing-tier restriction**, not IAM / scope / credential.

None of the source docs flagged this:
- [docs/SingleBrain_BigQuery_Schema_Step17.md](../docs/SingleBrain_BigQuery_Schema_Step17.md) — silent on billing tier.
- [docs/SingleBrain_BigQuery_Setup_Guide.md](../docs/SingleBrain_BigQuery_Setup_Guide.md) — silent.
- [docs/SingleBrain_Handoff_2026_04_15.md](../docs/SingleBrain_Handoff_2026_04_15.md) — silent.
- [docs/SingleBrain_GCP_Quota_Audit.md](../docs/SingleBrain_GCP_Quota_Audit.md) — haven't checked; may confirm or deny.

### Options to unblock

| # | Option | Effort | Cost | Plan changes needed |
|---|--------|--------|------|---------------------|
| 1 | **Upgrade project to BigQuery standard tier** (paid) | 5 min in GCP Console (link billing account) | Streaming insert is ~$0.01 per 200 MB; for audit volume (1-10 KB per row × ~100 rows/day), pennies per month | None — plan is directly executable once upgraded |
| 2 | **Switch to `jobs.insert` DML query** (sandbox-compatible) | ~2 hours to rewrite `WF-BQ-Audit-Insert` and test | Query jobs are free up to 1 TB/month; DML on literal rows is effectively free | Rewrite subworkflow: replace `insertAll` HTTP call with `jobs.insert` that runs `INSERT INTO \`...\` (col, ...) VALUES (...)`. Different response format. Higher latency (5-30 s per insert vs sub-second). 1000 DML ops/day sandbox quota — adequate for current volume but a ceiling. |
| 3 | **Batch writes via load job from GCS** | ~1 day of new infra | Free on sandbox (load jobs free) | Add a buffer workflow that collects rows and flushes to GCS → load job. Much more complex; delays audit visibility. |
| 4 | **Keep paused pending billing decision** | 0 | 0 | Wait |

**Recommended**: Option 1 (upgrade to standard tier) — streaming insert is what the schema was designed for, volume is tiny, upgrade is trivial, and this preserves the plan as-approved.

### Side finding for the n8n knowledge base

The `executeWorkflow` node has a brittle API serialization path. At `typeVersion: 1.2` (latest), creating the node via MCP/API auto-injects a `workflowInputs: {mappingMode: "defineBelow", value: null}` resourceMapper field that silently breaks workflow lookup. Setting `mappingMode: "passthrough"` didn't help either. The working pattern in [WF-11b-Commands](../docs/SingleBrain_Handoff_2026_04_15.md) presumably escaped this because it was created via the n8n UI where the resourceMapper gets populated correctly on save. For future API-created workflows that call subworkflows, consider documenting this gotcha in [best-practice/claude-mcp.md](../best-practice/claude-mcp.md) or a new `tips/n8n-executeworkflow-api-quirks.md`.

### Awaiting user decision

Resume instructions:
- If user picks **Option 1** (upgrade): user upgrades GCP billing, then I re-activate `WF-BQ-Audit-Insert` and proceed to Step 3 (WF-11 modifications) per the original plan.
- If user picks **Option 2** (DML): I rewrite the subworkflow's POST node to use `jobs.insert` with a parameterized `INSERT INTO` query. The rest of the plan (Steps 3-7) is unchanged since callers still just pass `{tableName, row}`.
- If user picks **Option 3**: wider rewrite; a separate plan file makes more sense.

Cleanup already applied:
- `WF-BQ-Audit-Insert-Test-Caller` (`r4qUdxBjZWVzopTo`) **deleted** — no longer needed.
- `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`) deactivated and reverted to clean 4-node state. Ready to reactivate or rewrite.

---

*Plan v1.1 — 2026-04-15. Smoke test found billing-tier blocker; build paused pending user decision on options 1-4 above.*

---

## Resume runbook — 2026-04-15 (Option 1: billing upgrade selected)

### ✅ Human action complete (2026-04-16)

The billing-upgrade prerequisite was executed by the user. What happened:

1. **IAM grant**: patricia@ (original Project Owner) granted joshdelos@ the `Owner` role on `high-bee-492616-f4` via IAM. Original 5-step runbook for the grant is captured in the session transcript.
2. **Billing link**: joshdelos@ linked a billing account to `high-bee-492616-f4` from Billing → Linked account. Screenshot confirmed the previous "no permission" tooltip was gone.
3. **Project moved off BigQuery sandbox tier** — `tabledata.insertAll` should now return 200 on the same request that returned 403 yesterday. This is the only sanity check that actually matters; a fresh smoke test will confirm.
4. **Post-link Console survey** ("Welcome to Google Cloud") answered with `Build production-ready solutions` — cosmetic personalization only, no infrastructure effect.

**Observation flagged for bookkeeping**: the account has multiple billing accounts visible in Console. Whichever was selected during the link step is the one that will bill for this project's streaming-insert usage (pennies/month at expected volume). Confirm the linked account matches the intended cost center before scale-up. Check via Billing → Account management → My Projects.

*(Original prerequisite steps retained above only in git history; no need to re-read them.)*

### Claude resume steps (after confirmation)

1. **Re-smoke the subworkflow.** Reactivate `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`). Add a temporary webhook node again (same pattern as before — path `bq-audit-smoketest-<fresh-uuid>`). Fire it. Expect HTTP 200 from `insertAll` with `{kind: "bigquery#tableDataInsertAllResponse"}` and empty `insertErrors`.
2. **Clean up.** Remove the temp webhook node. Query `query_audit` to confirm the test row landed, then `DELETE` it.
3. **Proceed to Step 3** of the plan (unchanged): insert 6 Execute Workflow nodes + IF branch + pending_classification insert into WF-11. **Pause here for explicit user confirmation** — WF-11 is live production.
4. **Proceed to Step 5**: add 1 Execute Workflow node to WF-11b-Promote. **Pause here for explicit user confirmation** — WF-11b-Promote is live production.
5. **Step 6**: run smoke tests 1-5 (including a Promote dry-run).
6. **Review gate**: `single-brain-plan-reviewer` + `privacy-compliance-checker` subagents.
7. **Step 7**: activate + monitor 3 scheduled executions.
8. **Commit**: per-file per CLAUDE.md §"Git Commit Rules". Draft `docs/SingleBrain_Handoff_2026_04_16.md`.

### Side-quest (after unblock, before resuming Step 3)

**Minor cost-risk cleanup**: the `executeWorkflow` node API-serialization gotcha (discovered during test-caller attempts) should be captured. Recommended addition: a short `tips/n8n-executeworkflow-api-quirks.md` that documents "when creating via MCP, `workflowInputs` resourceMapper gets auto-injected at typeVersion 1.2 and silently breaks workflow lookup; use typeVersion 1 with plain string `workflowId`, OR create via UI and then update via MCP." This is a one-page tip file — 10 minutes. Not blocking but would save the next developer a confusing 30-minute debugging session.

### Artifacts summary at pause

| Artifact | ID | State |
|----------|----|----|
| WF-BQ-Audit-Insert | `bRGv8KZdBkSccllp` | inactive, 4-node clean state |
| WF-BQ-Audit-Insert-Test-Caller | (deleted) | gone |
| WF-11 | `IVkTrwmXcpuGDu6J` | active, UNMODIFIED |
| WF-11b-Promote | `90AxnfJckVb1X2Z1` | active, UNMODIFIED |
| BigQuery tables | `single_brain_audit.{conference_ledger,pending_classification,query_audit}` | exist, empty, waiting for billing upgrade to accept writes |

---

*Plan v1.2 — 2026-04-15. Option 1 (billing upgrade) selected. Resume after human confirms billing upgrade in GCP Console.*

---

*Plan v1.3 — 2026-04-16. Billing upgrade complete; Console survey handled (informational only). Ready to resume Claude-side execution starting at "Claude resume steps" step 1 (re-smoke subworkflow). Next tool call from Claude, on approval, will be reactivating `WF-BQ-Audit-Insert` and firing a fresh smoke test against the now-paid project.*

---

*Plan v1.4 — 2026-04-16. Post-upgrade smoke test GREEN (execution 13037 → HTTP 200 → row written to `query_audit`). Architecture fully validated. Temp webhook nodes removed; subworkflow active with 4 clean nodes ready for WF-11 to call. New Architecture Decision D7 added: streaming-insert ignores column DEFAULTs, so every NOT NULL timestamp (`discovered_at`, `last_updated_at`, `queued_at`) must be explicit in row payloads. Step 3/4/5 payloads updated accordingly. **PAUSED pending user confirmation to modify live WF-11 and WF-11b-Promote (production workflows).***

---

*Plan v1.5.1 — 2026-04-16. Receiving-code-review skill invoked; two corrections to v1.5 before shipping to WF-11: (1) `embedded` status moved from Node 16 → Node 17 (Node 16's OpenAI response output strips recording context); (2) `exempt` re-categorized as per-recording (Node 8 emits per-recording items). Pushback noted on reviewer's "quota risk at scale" framing of token mints — at projected volume this is a latency/waste issue, not a quota ceiling; cache fix stands regardless. Declined nits (10, 11) re-verified and stand. Plan now internally consistent; ready to apply.*

---

## v1.5.2 Authoritative Appendix — Co-Validate R2 (2026-04-16)

**Read this appendix instead of the body above when executing.** The body's D-decisions and Step-descriptions remain as the historical audit trail of how we got here, but v1.5.2 introduces a schema change and enough payload/placement deltas that the effective plan now lives here.

### Co-Validate Round 2: Codex staff-engineer review outcomes

| # | Severity | Codex finding | Decision | Effect on plan |
|---|----------|---------------|----------|----------------|
| **C1** | 🔴 Critical | `conference_ledger` has no `recording_file_id` column. Writing a hybrid of conference-level and recording-level rows + reading "latest per conference" silently hides sibling recordings' state. | **ACCEPT** | D9 added (below). Schema ALTER required. Simplifies D6. |
| **C2** | 🟡 Major | `pending_classification`'s execution-scoped `insertId` produces cross-poll duplicates. It's an append-only event log, not a queue. | **ACCEPT** | Step 4 framing updated: event log. M4 reconciliation sweep collapses via `PARTITION BY conference_id WHERE resolved=false ORDER BY queued_at DESC`. |
| **C3** | 🟡 Major | `promoted` ledger write placed between `Delete from caio-pending-review` and `Promote Result` — BQ blip = user-visible failure despite successful Pinecone move. | **ACCEPT** | Step 5 revised: Ledger-Promoted becomes a fanout terminator AFTER `Promote Result`, not inline before it. |
| **C4** | 🟢 Design | "Over-optimized for soft-fail before correctness proven. Simpler rollout: fail-closed first, relax later." | **PARTIAL ACCEPT** | Keep fail-soft architecture (onError continueErrorOutput + shared Slack alert). ADD monitoring gate: if ANY Slack alert fires during the first 5 post-mod scheduled executions, pause and investigate before proceeding further. |
| **C5** | 🟢 Consistency | Smoke test 3 expects a `failed` row, but `failed` handling explicitly deferred. | **ACCEPT** | Remove test 3 from v1.5.2 scope. `failed` ships in a separate plan with WF-Error-Handler. |
| **M1** (mine) | 🟡 Major | IF-Has-Sb-Category uses `$json.event.extendedProperties.shared.sb_category` — that path doesn't exist at Node 13a/Node 15 merge. | **ACCEPT** | Expression corrected to `$('Node 12b - Matched?').item.json.sbCategory` — works from both incoming edges. |

Plus Codex's framing overall was a useful reminder that reviewing "grain of data" beats reviewing "grain of code" when the architecture is in question. Credit where due.

### D9 — Schema column `recording_file_id` (added post-Codex-R2)

Add a nullable `recording_file_id STRING` column to `high-bee-492616-f4.single_brain_audit.conference_ledger`. Semantics:
- **NULL** — row describes conference-level state (`discovered`, `recording_fetched`).
- **Populated with `src.fileId`** — row describes recording-level state (`exempt`, `drive_copied`, `ghl_matched`, `embedded`, `promoted`).

Authoritative read pattern for reconciliation + DSAR:
```sql
SELECT * FROM (
  SELECT *, ROW_NUMBER() OVER (
    PARTITION BY conference_id, COALESCE(recording_file_id, '__conf__')
    ORDER BY last_updated_at DESC
  ) rn FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
) WHERE rn = 1
```

Yields one row per (conference, recording) pair for recording-level statuses + one per conference for conference-level. M4 reconciliation sweep gets clean per-recording state.

**Downstream simplification**: D6's per-site `insertId` discriminator no longer needs `fileId` baked into the string — the column provides the discrimination. v1.5.2 unifies the `insertId` pattern:

```
insertId = `${conferenceId}:${recording_file_id || 'conf'}:${status}:${$execution.id}`
```

One consistent shape for all 7 ledger writes (6 WF-11 + 1 WF-11b-Promote). `'conf'` literal for conference-level rows, `fileId` for recording-level.

### v1.5.2 effective payload (replaces Step 3/4/5 payloads above)

All ledger writes use this single shape. Per-site differences are the **bolded** fields:

```js
{
  tableName: "conference_ledger",   // or "pending_classification" for quarantine branch
  insertId: `${conferenceId}:${recording_file_id || 'conf'}:${status}:${$execution.id}`,
  row: {
    conference_id: conferenceId,
    recording_file_id: <src.fileId | null>,       // D9: NULL for conference-level sites
    processing_status: status,                     // per-site: 'discovered', 'recording_fetched', 'exempt', 'drive_copied', 'ghl_matched', 'embedded', 'promoted'
    source_workflow: <"WF-11" | "WF-11b-Promote">, // 'WF-11b-Promote' only for the promoted row
    execution_id: $execution.id,
    organizer_email: organizerEmail,
    participant_emails: participantEmails || [],
    meeting_title: meetingTitle,
    meeting_date: (meetingDate || '').split('T')[0] || null,   // defensive YYYY-MM-DD
    pinecone_namespace: <"caio-pending-review" | "caio-engagements">, // latter only on 'promoted'
    pinecone_record_ids: pineconeRecordIds || [],  // populated at 'embedded' and 'promoted'
    sb_category: sbCategory || null,
    sensitivity: sensitivity || null,
    sb_recording_exempt: isExempt,
    sb_exempt_reason: exemptReason || null,
    discovered_at: new Date().toISOString(),       // D7: streaming ignores DEFAULT
    last_updated_at: new Date().toISOString(),     // D7
    promoted_at: <ISO timestamp on 'promoted' rows only>
  }
}
```

`pending_classification` row shape (unchanged from v1.5.1 except for framing):
```js
{
  tableName: "pending_classification",
  insertId: `${conferenceId}:pending:${$execution.id}`,   // duplicates across polls are expected; M4 sweep dedupes
  row: {
    conference_id: conferenceId,
    calendar_event_id: calendarEventId,
    retry_count: 0,
    retry_at: new Date(Date.now() + 15*60*1000).toISOString(),
    max_retries: 3,
    organizer_email: organizerEmail,
    meeting_title: meetingTitle,
    meeting_date: (meetingDate || '').split('T')[0] || null,
    resolved: false,
    queued_at: new Date().toISOString()   // D7
  }
}
```

### v1.5.2 topology / placement deltas

| Aspect | v1.5.1 | **v1.5.2** |
|--------|--------|------------|
| `insertId` per-recording | `${conf}:${file}:${status}:${exec}` (file embedded in ID) | `${conf}:${recording_file_id||'conf'}:${status}:${exec}` — unified; column stores the file discriminator |
| `recording_file_id` column | absent from schema | D9 required; column populated on 6 recording-level rows, NULL on 2 conference-level rows |
| IF-Has-Sb-Category expression | `$json.event.extendedProperties.shared.sb_category` | `$('Node 12b - Matched?').item.json.sbCategory` |
| WF-11b-Promote `promoted` row placement | Inline before Promote Result (blocks response) | Fanout **AFTER** Promote Result (non-blocking terminator) |
| `Promote Result` connection | `Delete → Ledger-Promoted → Promote Result` | `Delete → Promote Result` unchanged; `Promote Result → BQ: Build Promoted → BQ: Insert Promoted (EW)` added as fanout terminator |
| Smoke test 3 (failure path `failed` row) | Part of test plan | Removed from v1.5.2 scope |
| First-5-executions monitoring | Not gated | If ANY Slack alert fires in first 5 post-mod scheduled executions, pause before further work |

### Execution Runbook (v1.5.2)

#### Track A — CLI setup + schema change (human action required for gcloud auth)

1. **`bq` CLI is broken** — wrapper invokes `python3.13` which is not on PATH. `gcloud` works fine. Recommended path: skip `bq`, use `gcloud auth print-access-token` + `curl` against BQ REST API.
   - *(Optional future cleanup: `winget install Python.Python.3.13` if you want `bq` working for ad-hoc queries later — separate track, not blocking.)*

2. **`gcloud auth login`** — user runs this; opens a browser to authenticate. Sign in as joshdelos@chiefaiofficer.com (Project Owner). The resulting credentials persist in `~/.config/gcloud/`.

3. **Set active project**:
   ```bash
   gcloud config set project high-bee-492616-f4
   ```

4. **Run ALTER TABLE** (via curl against BQ REST API):
   ```bash
   TOKEN=$(gcloud auth print-access-token)
   curl -sX POST \
     "https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/queries" \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"query": "ALTER TABLE `high-bee-492616-f4.single_brain_audit.conference_ledger` ADD COLUMN recording_file_id STRING", "useLegacySql": false}'
   ```
   Expected response: `{ "kind": "bigquery#queryResponse", "jobComplete": true, ... }`.

5. **Verify column added**:
   ```bash
   curl -sX POST \
     "https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/queries" \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"query": "SELECT column_name, data_type FROM `high-bee-492616-f4.single_brain_audit.INFORMATION_SCHEMA.COLUMNS` WHERE table_name = \"conference_ledger\" ORDER BY ordinal_position", "useLegacySql": false}'
   ```
   Expected: list of columns ending with `recording_file_id | STRING`.

6. **Update `docs/SingleBrain_BigQuery_Schema_Step17.md`** (follow-up, non-blocking) to add the new column to the canonical DDL reference.

#### Track B — Documentation + audit trail (in parallel with Track A; doesn't wait for schema change)

7. **Update `active/verification/verification_report.md`** — append R2 (Codex) findings alongside R1 Subagent Verification. Both rounds preserved for audit.

8. **Create `docs/SingleBrain_SOP_Deviations.md`** — formal record of the Node 18b #ops-alerts pre-approval-metadata exposure. Include: (a) the prior recommendation (narrow private channel), (b) user's explicit override decision on 2026-04-16, (c) the SOP §4.5 text being deviated from, (d) compensating control (PM still must click Promote/Reject before Pinecone namespace move; Slack signature verification prevents external unauthorized approvals).

#### Track C — Workflow modifications (after Tracks A+B complete)

9. **WF-11 atomic modification** — single `n8n_update_partial_workflow` call with ~14 operations:
   - 6× `BQ: Build <status> Row` Code nodes (v1.5.2 payload shape per site).
   - 6× `BQ: Insert <status> (EW)` Execute Workflow nodes, each with `onError: "continueErrorOutput"`.
   - 1× `BQ: Has sb_category?` IF node with corrected `$('Node 12b - Matched?').item.json.sbCategory` expression, inserted between (Node 13a + Node 15) and Node 17.
   - 1× `BQ: Build Pending Row` + `BQ: Insert Pending (EW)` on IF's false branch → terminates.
   - 1× shared `BQ: Audit Write Failure Alert` Slack node (uses existing `slackApi` credential; posts to `#ops-alerts`).
   - Edges: fanout from source nodes (Node 4, Node 7-true, Node 8b-true, Node 10a, Node 13a, Node 17) into Builder → EW; each EW's error output → shared alert.

10. **WF-11b-Promote atomic modification** — 2 operations:
    - 1× `BQ: Build Promoted Row` Code node (payload: `status='promoted'`, `source_workflow='WF-11b-Promote'`, `pinecone_namespace='caio-engagements'`, `promoted_at` set, `recording_file_id` populated).
    - 1× `BQ: Insert Promoted (EW)` Execute Workflow node with `onError: "continueErrorOutput"` (error output → same shared alert node shape, copy-pasted since it's a different workflow).
    - Connect as fanout from `Promote Result`: `Promote Result → BQ: Build Promoted Row → BQ: Insert Promoted (EW)` (terminates). `Promote Result` keeps its existing downstream (workflow termination) unchanged.

11. **Monitor** — watch first 5 scheduled WF-11 executions via `n8n_executions`. Executions should complete in similar time to pre-mod (all filter-and-exit at D1 cutoff). If `#ops-alerts` sees ANY `BQ: Audit Write Failure Alert`, pause and investigate per C4.

12. **Handoff + commit** — draft `docs/SingleBrain_Handoff_2026_04_16.md` summarizing today's work (billing upgrade, subworkflow build + harden, WF-11/WF-11b-Promote mods, schema change, verification R1+R2, SOP deviation record). Commit per-file per CLAUDE.md §"Git Commit Rules".

### v1.5.2 verification (updated smoke test list)

1. **BQ token mint isolation** — already passed post-billing (2026-04-16, execution 13037 → HTTP 200 + D8 cache verified via 3.3× speedup back-to-back).
2. **Happy path**: synthetic eligible meeting with `sbCategory` set → expect 4-5 rows in `conference_ledger` matching D3 mapping, each row's `recording_file_id` populated for recording-level transitions and NULL for conference-level.
3. **Quarantine path**: synthetic meeting with `sbCategory=null` → expect 1 row in `pending_classification`; ledger rows up to the IF point fire normally (`discovered`, `recording_fetched`, `drive_copied`, `ghl_matched`); no Pinecone write, no OpenAI call past the IF false branch.
4. ~~**Failure path**~~ — **REMOVED (C5).**
5. **Promote path**: PM clicks Promote → WF-11b-Promote runs → `Promote Result` returns success BEFORE ledger write (C3 fix) → `promoted` row lands shortly after with `recording_file_id`, `pinecone_namespace='caio-engagements'`, `source_workflow='WF-11b-Promote'`.
6. **Idempotency**: re-fire same test twice. BQ dedup (~few-min window) drops duplicates silently; append-only `ROW_NUMBER() PARTITION BY (conference_id, COALESCE(recording_file_id, '__conf__'))` read pattern tolerates surplus rows if any slip through.
7. **R2 acceptance**: after first 5 scheduled executions, no alerts in `#ops-alerts` from `BQ: Audit Write Failure Alert`. If any fire, diagnose before proceeding (C4).

---

*Plan v1.5.2 — 2026-04-16. Post-Codex Co-Validate R2 with 5 accepts + 1 partial-accept (Codex) and 1 accept (my M1). CLI setup + schema ALTER pending. SOP Deviations doc + verification report R2 update pending. When those complete, Tracks A+B done; Track C (WF-11 + WF-11b-Promote mods + monitoring) is unblocked.*

---

## v1.5.3 Phase 1 / Phase 2 Split (post-R3 verification, 2026-04-16)

### Why a split

R3 (opus subagent verification of the concrete node-level jsCode + topology, pre-apply) caught two critical issues driven by the `pending_classification` integration:

- **R3-1**: `calendarEventId` (REQUIRED in `pending_classification`) is dropped by Nodes 6/8/12 which rebuild item shape. Node-4-only mod insufficient. Full fix requires modifying 4 existing production nodes.
- **R3-2**: `exempt` branch target (Node 8b true) receives the conference-level skip item from Node 8, not per-recording items. My D3 categorization of `exempt` as per-recording was wrong.

**R3-1's fix** (4 existing-node edits) would triple the blast radius of the WF-11 modification. Rather than accepting that risk, the scope splits cleanly:

### Phase 1 (now, v1.5.3 authoritative)

**In scope**:
- 6 conference_ledger writes: `discovered`, `recording_fetched`, `exempt` (conference-level per R3-2 fix), `drive_copied`, `ghl_matched`, `embedded`
- `promoted` ledger write in WF-11b-Promote (fanout after Promote Result per C3)
- Shared `BQ: Audit Write Failure Alert` Slack node (narrowed-PII template per R3-6)
- **ZERO existing-node modifications** — Node 4, 6, 8, 12, 13a, 14, 14a, 15, 16, 17, 18 all unchanged
- 13 new nodes on WF-11 + 1 new node on WF-11b-Promote
- ~30 operations in the atomic WF-11 update, ~4 ops in the WF-11b-Promote update
- Node 13a → Node 16 and Node 15 → Node 16 edges STAY (no IF insertion)

**Out of scope (deferred to Phase 2)**:
- `pending_classification` writes (and all the `calendarEventId` propagation they require)
- `BQ: Has sb_category?` IF node
- `BQ: Build Pending Row` + `BQ: Insert Pending (EW)` nodes
- Rewiring of Node 13a → Node 16 and Node 15 → Node 16 edges

**Regression posture**: meetings with missing `sb_category` continue to flow through embedding with `sensitivity=null` — current pre-mod behavior, unchanged. Not a regression; just no enhancement yet for G3 retry.

### Phase 2 (later, separate plan)

When Phase 1 is proven live + monitored for a week+:
- Propagate `calendarEventId` through Nodes 4, 6, 8, 12 (4 existing-node edits, separate plan)
- Add IF-Has-Sb-Category + pending builder + pending EW
- Rewire Node 13a/Node 15 → IF → Node 16 vs pending-quarantine branch
- Smaller, focused plan: ~6 new nodes, 4 existing-node edits, ~15 operations

Phase 2 becomes feasible because by then we'll know the ledger writes work end-to-end, so we can evaluate Phase 2's risk against a proven baseline.

### Phase 1 fixes applied (from R3)

Compared to v1.5.2's design, Phase 1 incorporates these R3 fixes:

```js
// FIX R3-2: exempt builder is CONFERENCE-level (not per-recording)
// Node 8b true branch receives the skip item from Node 8's external-org early return
const src = $input.item.json;
const now = new Date().toISOString();
return [{ json: {
  tableName: 'conference_ledger',
  insertId: `${src.conferenceId}:conf:exempt:${$execution.id}`,   // conference-level
  row: {
    conference_id: src.conferenceId,
    recording_file_id: null,                // R3-2: null on conference-level rows
    processing_status: 'exempt',
    source_workflow: 'WF-11',
    execution_id: $execution.id,
    organizer_email: src.organizerEmail,
    participant_emails: [],                 // R3-2: not in skip item
    meeting_title: src.title,
    meeting_date: (src.meetingDate || '').split('T')[0] || null,
    pinecone_namespace: 'caio-pending-review',
    pinecone_record_ids: [],
    sb_category: null,                      // R3-2: not in skip item
    sensitivity: null,
    sb_recording_exempt: true,
    sb_exempt_reason: src.reason || 'external_org',
    discovered_at: now, last_updated_at: now
  }
} }];

// FIX R3-5: discovered builder _noEvents guard → empty output (not malformed passthrough)
// Prevents 48 Slack alerts/day during D1-cutoff-era polls
if (src._noEvents) {
  return [];   // downstream EW never fires, no spam
}

// FIX R3-6: Slack alert template narrowed, no PII dump
text: ':warning: WF-11 BQ audit write FAILED — ' +
  'table=`' + ($json.tableName || 'unknown') + '`, ' +
  'conference=`' + (($json.row && $json.row.conference_id) || 'unknown') + '`, ' +
  'status=`' + (($json.row && $json.row.processing_status) || 'unknown') + '`, ' +
  'error=`' + (($json.error && ($json.error.message || $json.error.description)) || 'unknown_error') + '`'

// FIX R3-8: embedded builder — explicit throw if _original missing
const src = node17Out._original;
if (!src) throw new Error('BQ embedded builder: _original missing from Node 17 output');

// FIX R3-15: drive_copied builder — guard against failed copies
if (src.copyFailed) {
  return [];   // Node 10a can emit {copyFailed: true}; skip audit row
}
```

### D3 correction: `exempt` status is conference-level

Update D3 table (in v1.5.2 appendix above):
- **OLD**: `exempt | Node 8b true | recording`
- **NEW**: `exempt | Node 8b true | conference` (per R3-2; Node 8's early-return skip item has no per-recording split yet)

D6 insertId pattern remains correct: `${conferenceId}:${recording_file_id || 'conf'}:${status}:${execution}` — `recording_file_id=null` → `'conf'` segment, which is right for conference-level `exempt`.

### Phase 1 final node count

**WF-11 new nodes (13)**:
1. BQ: Build discovered Row (Code)
2. BQ: Insert discovered (EW)
3. BQ: Build recording_fetched Row (Code)
4. BQ: Insert recording_fetched (EW)
5. BQ: Build exempt Row (Code, conference-level per R3-2)
6. BQ: Insert exempt (EW)
7. BQ: Build drive_copied Row (Code, with copyFailed guard per R3-15)
8. BQ: Insert drive_copied (EW)
9. BQ: Build ghl_matched Row (Code)
10. BQ: Insert ghl_matched (EW)
11. BQ: Build embedded Row (Code, with _original throw per R3-8)
12. BQ: Insert embedded (EW)
13. BQ: Audit Write Failure Alert (Slack HTTP — narrowed PII template per R3-6)

**WF-11b-Promote new nodes (4)** *(corrected per code-review: plan originally said 2; implementation added Return Promote Result passthrough + local Slack alert)*:
1. BQ: Build Promoted Row (Code) — builds ledger row from `$('Record Exists + Route').item.json.metadata`
2. BQ: Insert Promoted (EW) — calls WF-BQ-Audit-Insert, `onError: continueErrorOutput`
3. BQ: Audit Write Failure Alert (local) — local Slack HTTP node (can't cross-workflow reference WF-11's alert)
4. Return Promote Result (Code) — passthrough terminal returning `$('Promote Result').item.json` to preserve WF-11b-Commands caller contract

**Edges to add**:
- 6 fanout edges (source → Builder) from Node 4, Node 7-true, Node 8b-true, Node 10a, Node 13a, Node 17
- 6 Builder→EW edges in WF-11
- 6 EW-error-output → shared alert edges in WF-11
- 1 edge Promote Result → Build Promoted Row (fanout in WF-11b-Promote)
- 1 Builder→EW edge in WF-11b-Promote

**Edges to remove**: NONE in Phase 1 (no IF insertion, no main-flow rewiring)

### Monitoring gate (C4 compromise)

After Phase 1 apply: watch the next **5 scheduled WF-11 executions** via `mcp__n8n-direct__n8n_executions`. With `_noEvents` guard fixed per R3-5, those polls should produce ZERO Slack alerts. If any alert fires, pause and investigate before continuing. **UPDATE: C4 gate PASSED (2026-04-16) with 20+ clean executions (02:30-06:00 UTC). `BQ: Build discovered Row` confirmed executing with guard returning empty. See "Session Complete" section below.**

When a real post-April-20 meeting flows:
- Expect 4-5 `conference_ledger` rows per successful meeting (discovered, recording_fetched, drive_copied, ghl_matched, embedded — 5 rows on matched path; 4 on unmatched because no ghl_matched)
- Expect 1 `conference_ledger` row per promoted recording (`promoted` via WF-11b-Promote)
- Expect 1 `conference_ledger` row per external-org meeting (`exempt`, conference-level)

---

*Plan v1.5.3 — 2026-04-16. R3 verification drove Phase 1 / Phase 2 decomposition. Phase 1 is authoritative for today's execution. Zero existing-node edits, all additive. Ready to apply atomically on user go-ahead.*

---

## Session Complete — Forward Assessment (2026-04-16, post-commits)

### Sources of truth: all committed and in sync

| Source | Commit | Status |
|--------|--------|--------|
| `CLAUDE.md` (n8n gotchas + Single Brain ops) | `52b46c9` | Current |
| `reports/indexed-spinning-steele.md` (plan v1.5.3) | `6d4f3fc` | Current |
| `docs/SingleBrain_Handoff_2026_04_16.md` | `f902158` | Current |
| `active/verification/verification_report.md` (R1+R2+R3) | `74ce126` | Current |
| `docs/SingleBrain_SOP_Deviations.md` | `6d6e864` | Current |
| Memory: `project_phase1_bq_audit.md` + `feedback_verification_loops.md` | (auto-memory, not git) | Current |
| n8n: WF-11 (41 nodes), WF-11b-Promote (15 nodes), WF-BQ-Audit-Insert (4 nodes) | (n8n cloud, not git) | Active, C4 PASSED |

### Recommended next actions — quiet period before 2026-04-20 D1 cutoff

Phase 1 is live but produces no real audit rows until eligible meetings flow post-April-20. Use this 4-day window to pay down carry-over debt. *(Revised per co-validate R4: P3 elevated to closeout gate; validation runbook added; `failed` tracking added; P7 deprioritized.)*

**Closeout gate (must complete before claiming Phase 1 "done"):**

| Priority | Task | Effort | Why closeout |
|----------|------|--------|--------------|
| **P0** | Update `docs/SingleBrain_BigQuery_Schema_Step17.md` with `recording_file_id` column | 5 min | Schema doc is stale — "sources of truth in sync" claim (session summary) is indefensible while the canonical DDL reference is missing a column that's already live in production. This is closeout, not backlog. |

**Quiet-period debt reduction:**

| Priority | Task | Effort | Why now |
|----------|------|--------|---------|
| **P1** | WF-12 PEM migration to `$vars` (CRED-004) | 30 min | Security: WF-12 still stores PEM in staticData — same risk WF-11 had before last session fixed it. Same fix pattern (base64 split to `$vars`). |
| **P2** | WF-12 regex fix `attorney.client` → `attorney[-\s]client` (F6) | 5 min | Security finding from 2026-04-15 session, not yet applied. One-line fix. |
| **P3** | Create `tips/n8n-executeworkflow-api-quirks.md` | 15 min | Knowledge capture: executeWorkflow v1.2 API bug, tables.patch pattern, staticData token cache. Saves 30+ min per future session. |
| **P4** | First-real-data validation runbook for April 20/21 | 30 min | **Higher priority than Phase 2 draft.** Document: exact BQ queries to verify rows landed per status transition, expected row counts by branch (4-5 per matched meeting, 4 per unmatched, 1 per exempt), alert thresholds, rollback criteria. This is what the next session will actually need on Day 1 of real data. |
| **P5** | Key rotation runbook (F12) | 30 min | Doc-only: PEM rotation across all workflows + D8 staticData cache-clear. |
| **P6** | `failed` status + WF-Error-Handler workflow | 1 hour | **Explicitly tracked** (not just "deferred"). The ledger currently has no coverage for node failures — the gap ops will care about most. Needs a dedicated Error Workflow in n8n that catches execution-level errors and writes `failed` rows. Separate plan file. |
| **P7** | OpenAI ZDR + consent update (F5) | 1 hour | Deferred security: attendee emails sent to OpenAI for embedding without explicit consent note. |
| **P8** | Phase 2 plan draft (pending_classification + calendarEventId propagation) | 1 hour | **Deprioritized per co-validate R4**: don't plan Phase 2 until real data has flowed and validated Phase 1 end-to-end. |

**Recommendation**: P0 immediately (5 min, closeout gate). P1 + P2 next (35 min, security). P4 before April 20 (validation runbook). P3 + P5 as time permits. P6-P8 after real data flows.

**Ledger authority scope note** *(added per co-validate R4)*: the `conference_ledger` is per-recording-authoritative only from `drive_copied` onward. The `recording_fetched` and `exempt` statuses are conference-grain — they don't capture per-recording state. A recording that fails between `recording_fetched` and `drive_copied` leaves no per-recording trace in the ledger. This is a known gap; either narrow the ledger's DSAR authority claim to "from `drive_copied` onward" or add per-recording inventory as a tracked follow-up alongside P6.

**Do NOT start**: Phase 2 implementation, WF-13 Gemini Notes, or any new workflow builds until at least one real post-April-20 meeting has flowed through WF-11 and produced `conference_ledger` rows in BigQuery.

*Plan v1.5 — 2026-04-16. Subagent Verification Round 1 (opus) identified 1 critical (multi-recording `insertId` collision) + 4 major (bqToken persisted in exec history, null/array validation hole, silent `continueOnFail` gaps, 6× token mints per meeting) + 4 minor + 3 nit issues. Resolution applied:*

1. **Subworkflow updated** (3 atomic operations): token cache via `$getWorkflowStaticData('global')` with 5-min expiry buffer → D8; `saveDataSuccessExecution: "none"` → no token persistence in execution history; Mint node input validation adds `!Array.isArray(row)` and fail-fast ordering; HTTP retry `waitBetweenTries` raised 1000 → 5000 ms.

2. **Plan Step 3 design updated** (to be applied when WF-11 modification is green-lit): fanout topology (source → main flow AND → audit branch, audit branch terminates, no `_passthrough` or Restore-Item nodes); per-recording `insertId` includes `fileId`; defensive `meeting_date` formatting; no-events guard on Builder for `discovered`; one shared `BQ: Audit Write Failure Alert` node via `onError: "continueErrorOutput"` funnel from all 6 EW nodes.

3. **Re-smoke confirms architecture**: cold call 2387 ms, warm (cached-token) call 732 ms — 3.3× speedup validates D8 cache behavior. Subworkflow deactivated-then-reactivated-clean with all fixes live.

*Report at `active/verification/verification_report.md`. Next: user green-light for fanout-pattern WF-11 modification.*

### Artifacts state at v1.4 pause

| Artifact | ID | State | Changes since v1.3 |
|----------|----|----|---------|
| WF-BQ-Audit-Insert | `bRGv8KZdBkSccllp` | **ACTIVE**, 4-node clean state | Reactivated for WF-11 to reference; smoke-test nodes removed after test |
| WF-11 | `IVkTrwmXcpuGDu6J` | active, UNMODIFIED | No change — awaiting user go-ahead |
| WF-11b-Promote | `90AxnfJckVb1X2Z1` | active, UNMODIFIED | No change — awaiting user go-ahead |
| BigQuery `query_audit` | n/a | 1 test row inserted (`query_id: smoke-test-postupgrade-*`) | Will age out via 90-day TTL; harmless |
| BigQuery `conference_ledger` | n/a | empty | Writes start when WF-11 is modified and executes |
| BigQuery `pending_classification` | n/a | empty | Same |

---

## Plan Closure — Phase 1 Complete

**Status**: Phase 1 of `indexed-spinning-steele` is **COMPLETE**. This plan is now **FROZEN** as a historical record.

**What Phase 1 delivered:**
- `WF-BQ-Audit-Insert` shared subworkflow (4 nodes, R1-hardened, D8 token cache verified)
- WF-11 BigQuery audit trail (13 new nodes, 6 status transitions: discovered, recording_fetched, exempt, drive_copied, ghl_matched, embedded)
- WF-11b-Promote `promoted` ledger row (4 new nodes, caller-contract-preserving passthrough)
- `recording_file_id STRING NULLABLE` schema column on `conference_ledger`
- SOP Deviations register (`docs/SingleBrain_SOP_Deviations.md`)
- C4 monitoring gate passed (20+ clean executions)
- 5 per-file commits landed (`6d4f3fc..52b46c9`)

**What Phase 1 did NOT deliver (explicitly deferred — each needs its own plan file):**
1. `pending_classification` writes + `calendarEventId` propagation (Phase 2)
2. `failed` status coverage via WF-Error-Handler workflow
3. First-real-data validation runbook for April 20/21
4. Per-recording inventory for the `recording_fetched` → `drive_copied` gap (ledger authority narrowing)

**Ledger authority scope**: `conference_ledger` is per-recording-authoritative from `drive_copied` onward only. `recording_fetched` and `exempt` are conference-grain. A recording that fails between those stages leaves no per-recording trace.

**Do NOT extend this plan file further.** Future work gets its own plan files:
- Phase 2: `pending_classification` + `calendarEventId` propagation
- `failed` coverage: WF-Error-Handler
- Validation runbook: standalone doc in `docs/`
- Security debt: P1/P2 items can be done ad-hoc without a plan file

**Forward priorities (P0-P8)**: see the "Recommended next actions" section above in the Session Complete appendix. P0 (schema doc sync) is a closeout gate. P4 (validation runbook) should land before April 20.

---

*Plan CLOSED as "Phase 1 complete" — 2026-04-16. Per co-validate R4: this file is frozen as historical record. All future Single Brain work starts from `docs/SingleBrain_Handoff_2026_04_16.md` and creates new plan files as needed.*

---

## ADDENDUM: Fast-Track First Live Data Test (2026-04-16)

**Context**: Rather than waiting until April 20 for the D1 cutoff to lift naturally, fast-track the first end-to-end test by lowering the cutoff to today and holding a controlled test meeting.

**What changes**: ONE constant in WF-11 Node 4 line 5:
```js
// BEFORE:
const D1_CUTOFF = new Date('2026-04-20T00:00:00Z');

// AFTER (set to 16:30 PKT / 11:30 UTC — ~30 min from session time):
const D1_CUTOFF = new Date('2026-04-16T11:30:00Z');
```

### Step-by-step

*(Revised per R5 verification: use meeting-specific cutoff for true isolation, not generic "30 min from now")*

| Step | Who | What | Time |
|------|-----|------|------|
| 1 | joshdelos@ | **Book first**: create a Google Meet call on your calendar — "Single Brain Test Meeting". Invite at least 1 other person (or yourself from a second account). Note the exact scheduled start time. Tell Claude the start time. | 2 min |
| 1b | Claude | **Then set cutoff**: change D1_CUTOFF in Node 4 to **5 minutes before the test meeting's start time**. This ensures ONLY the test meeting is eligible — not yesterday's client calls. (R5 fix: meeting-specific cutoff for true isolation.) | 1 min |
| 3 | joshdelos@ | Join the meeting. If auto-recording is on (Business Plus domain policy), recording starts automatically. If not, click the Record button manually. Talk for 2-3 minutes minimum (Google needs content to generate a recording file). | 3-5 min |
| 4 | joshdelos@ | End the meeting. | — |
| 5 | (wait) | Google processes the recording → generates `video/mp4` file in Drive → attaches to calendar event. | 5-15 min |
| 5b | joshdelos@ | **Verify recording attached** (R5 fix): open Google Calendar → click on the test meeting → check for a recording attachment (video icon or "Recording" link). If not visible yet, wait 5 more min. Do NOT proceed to Step 7 until the recording is confirmed in Calendar. This prevents the race condition where WF-11 polls before the recording is attached. | 1 min |
| 6 | WF-12 (automatic) | Tags the calendar event with `sb_category` via `extendedProperties.shared` within its 3-min polling cycle. | 0-3 min |
| 7 | WF-11 (automatic) | Next 30-min scheduled poll: Node 4 filter passes the meeting (start time > D1 cutoff). Full pipeline fires: Drive copy → GHL lookup → OpenAI embedding → Pinecone upsert → **Slack PM review notification in `#ops-alerts`**. **NOTE**: if no Slack notification appears after the first poll, wait for the next one (30 min later) — WF-11 naturally retries on each poll cycle. The recording may take longer to attach on first-ever Business Plus recordings. | 0-30 min |
| 8 | joshdelos@ | Check `#ops-alerts` in Slack. You should see a formatted message with meeting title, date, attendees, sensitivity, department, and **Promote / Reject buttons**. | — |
| 9 | joshdelos@ | Click **Promote**. Message updates to "✅ Promoted by joshdelos". | — |
| 10 | Claude | Run validation queries from [SingleBrain_FirstData_Validation_Runbook.md](../docs/SingleBrain_FirstData_Validation_Runbook.md): Query 1 (row counts by status), Query 2 (recording_file_id), Query 3 (promoted row), Query 4 (reconciliation read pattern). | 5 min |
| 11 | Decision | If all pass: lower D1 cutoff to today permanently (all future meetings processed) OR keep the adjusted cutoff and monitor for a day before opening fully. | — |

**Total time from start to Slack notification**: ~20-50 minutes (dominated by Google's recording-processing time + WF-11's 30-min poll cadence).

### Pre-test hotfix: Slack channel name mismatch

**Discovered during pre-flight**: the Slack channel is `#single-brain-ops-alerts` (NOT `#ops-alerts`). Three nodes reference the wrong name and must be fixed before the test:

1. `Node 18b - Slack PM Review` in WF-11 (`IVkTrwmXcpuGDu6J`): `channel: '#ops-alerts'` → `channel: '#single-brain-ops-alerts'`
2. `BQ: Audit Write Failure Alert` in WF-11 (`IVkTrwmXcpuGDu6J`): same change
3. `BQ: Audit Write Failure Alert` in WF-11b-Promote (`90AxnfJckVb1X2Z1`): same change

Fix via REST API (Python + n8n API key, same pattern as D1 cutoff change). All three are string replacements in `jsonBody` parameters.

### What to expect in `#ops-alerts`

```
🎬 New Meeting Recording
📅 2026-04-16
👥 joshdelos@chiefaiofficer.com, testuser@chiefaiofficer.com
🛡️ Sensitivity: internal (or whatever WF-12 derived)
🏢 Department: unknown (or derived from sb_category)
📁 Namespace: caio-pending-review

[✅ Promote]  [❌ Reject]
```

### What to expect in BigQuery after the pipeline runs

Per the validation runbook — for one meeting with one recording (matched GHL path):

| processing_status | recording_file_id | rows |
|-------------------|-------------------|------|
| discovered | NULL | 1 |
| recording_fetched | NULL | 1 |
| drive_copied | `<Drive file ID>` | 1 |
| ghl_matched | `<Drive file ID>` | 1 |
| embedded | `<Drive file ID>` | 1 |

After clicking Promote:

| processing_status | recording_file_id | source_workflow |
|-------------------|-------------------|-----------------|
| promoted | `<Drive file ID>` | WF-11b-Promote |

### Safety measures

- **Cutoff set to 5 min before test meeting** (R5 fix): only meetings starting at or after the cutoff are eligible. Because the cutoff is pegged to the specific test meeting's start time (not a generic "30 min from now"), yesterday's and today's earlier client calls are excluded regardless of the 48h lookback window.
- **PM review gate**: nothing auto-promotes. You see everything in `#ops-alerts` first and decide Promote or Reject.
- **Revertible**: if anything goes wrong, change D1_CUTOFF back to April 20 in one operation. Or disable the audit-write EW nodes per the validation runbook's rollback procedure.
- **BQ audit trail**: every step is logged to `conference_ledger`. Full visibility into what happened.

### After the test

**If all 10 steps pass**: this is your Tier 1 production verification with real data. You can then:
- Set D1_CUTOFF to `2026-04-16T00:00:00Z` (today) to start processing ALL meetings from today forward
- Or set it to `2026-04-14T00:00:00Z` to backfill meetings since Business Plus activation
- Or remove the cutoff entirely (`if (false)` the filter line) for all historical meetings

**If something fails**: the validation runbook's red-alert thresholds tell you exactly what to check. The rollback is one Node 4 code change back to April 20.

---

## ADDENDUM: Fix Node 18b + Complete Promote Test (2026-04-16, continued session)

### Context

Execution 13658 (2026-04-16T14:30 UTC) ran the full 33-node WF-11 pipeline for the first real test meeting. **Everything succeeded EXCEPT Node 18b (Slack PM Review)** which returned `{"error": "invalid syntax"}` from Slack. The PM review notification with Promote/Reject buttons never posted to `#single-brain-ops-alerts`.

**Current state**:
- Recording `1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH` in Pinecone `caio-pending-review` (Pinecone record ID = original source `fileId` from Node 17 line 63, NOT `copiedFileId`)
- 4 BQ `conference_ledger` rows landed: discovered, recording_fetched, drive_copied, embedded (unmatched path — no ghl_matched)
- `staticData.global.processedFiles = ["1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH"]` — Node 6 will skip this file on future polls
- D1 cutoff: `2026-04-16T13:25:00Z` (test-specific, needs reverting)
- WF-11 has 41 nodes; EW nodes at typeVersion 1 (downgraded from 1.2 during earlier debugging)

### Root Cause

Node 18b's `jsonBody` contains a complex IIFE expression:
```
={{ (() => { const meta = $('Node 17...').item.json.metadata; ... return JSON.stringify({...}); })() }}
```

The IIFE pattern is fragile in n8n's expression engine. The previous session's REST API PUT (to fix channel names) likely corrupted the expression during a Python `json.loads`/`json.dumps` round-trip. The R4 subagent reviewer diagnosed this and recommended replacing the IIFE with a Code v2 node upstream + simple httpRequest reference.

### Approach: Fix-Forward + Manual Notification (Path B)

**Why NOT re-process from scratch (Path D)**: Clearing `processedFiles` and re-polling would trigger Node 10 (Copy to Teams Drive) again, creating a **duplicate Drive file** in the Teams folder. While the Pinecone upsert is idempotent (same `original.fileId` as record ID per Node 17 line 63), the duplicate Drive copy is wasteful and creates cleanup debt. BQ duplicate rows are acceptable under D2 but still noise.

**Instead**: Fix Node 18b for all future meetings (additive node change), then manually POST the Slack notification for the existing test recording so the user can click Promote and verify end-to-end.

### Step 1: Fix Node 18b (atomic MCP modification — WF-11 goes 41 → 42 nodes)

Single `n8n_update_partial_workflow` call with 5 operations. The MCP confirmed supports `removeConnection`.

**Topology change**:
```
BEFORE: Node 18 (Pinecone Upsert) → Node 18b (Slack PM Review) → Node 19 (LastRun Write)
AFTER:  Node 18 (Pinecone Upsert) → Node 18a (Build Slack Payload) → Node 18b (Slack PM Review) → Node 19
```

**Operations**:

```
Op 1: addNode — "Node 18a - Build Slack PM Payload" (Code v2)
  position: [4970, 180]  (between Node 18 at [4860,280] and Node 18b at [5080,180])

Op 2: removeConnection — Node 18 → Node 18b
  source: "Node 18 - Pinecone Upsert"
  target: "Node 18b - Slack PM Review"

Op 3: addConnection — Node 18 → Node 18a
  source: "Node 18 - Pinecone Upsert"
  target: "Node 18a - Build Slack PM Payload"

Op 4: addConnection — Node 18a → Node 18b
  source: "Node 18a - Build Slack PM Payload"
  target: "Node 18b - Slack PM Review"

Op 5: updateNode — Simplify Node 18b jsonBody
  nodeName: "Node 18b - Slack PM Review"
  updates: { "parameters.jsonBody": "={{ JSON.stringify($json) }}" }
```

**Node 18a jsCode** (clean JavaScript — no IIFE, no expression engine fragility):

```js
const meta = $('Node 17 - Build Pinecone Record').item.json.metadata;
const recordId = $('Node 17 - Build Pinecone Record').item.json.id;

const esc = (s) => (s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const participantList = (meta.participant_emails || [])
  .slice(0, 5)
  .map(e => esc(e))
  .join(', ');

return [{ json: {
  channel: '#single-brain-ops-alerts',
  text: 'New meeting recording ingested for review',
  blocks: [
    {
      type: 'section',
      text: {
        type: 'mrkdwn',
        text: [
          '*New Meeting Recording*',
          `:movie_camera: *${esc(meta.title || 'Untitled')}*`,
          `:calendar: ${esc(meta.meetingDate || 'N/A')}`,
          `:busts_in_silhouette: ${participantList}`,
          `:shield: Sensitivity: \`${esc(meta.sensitivity || 'unknown')}\``,
          `:office: Department: \`${esc(meta.owning_department || 'unknown')}\``,
          ':file_folder: Namespace: `caio-pending-review`'
        ].join('\n')
      }
    },
    {
      type: 'actions',
      elements: [
        {
          type: 'button',
          text: { type: 'plain_text', text: 'Promote' },
          style: 'primary',
          action_id: 'promote',
          value: String(recordId)
        },
        {
          type: 'button',
          text: { type: 'plain_text', text: 'Reject' },
          style: 'danger',
          action_id: 'reject',
          value: String(recordId)
        }
      ]
    }
  ]
} }];
```

**Why this works**: The Code v2 node runs clean JavaScript with full language support (template literals, arrow functions, array methods). The output is a plain JavaScript object at `$json`. Node 18b's simplified `jsonBody: "={{ JSON.stringify($json) }}"` serializes it once — no IIFE, no double-encoding, no expression engine edge cases.

**Verification after Step 1**:
- `n8n_get_workflow id=IVkTrwmXcpuGDu6J mode=structure` — confirm 42 nodes, connections: Node 18 → Node 18a → Node 18b → Node 19
- `n8n_validate_workflow id=IVkTrwmXcpuGDu6J` — zero validation errors

### Step 2: Manual Slack Notification for Test Recording

Since the test recording already completed the full pipeline (execution 13658), we only need to send the Slack notification that Node 18b failed to deliver.

**Approach**: Create a temporary 2-node n8n workflow, run it once, delete it.

**Procedure**:
1. Get Node 17's output from execution 13658 (`n8n_executions action=get id=13658 mode=filtered nodeNames=["Node 17 - Build Pinecone Record"]`) to extract `metadata` and `id` (recordId)
2. Create temporary workflow via MCP (`n8n_create_workflow`):
   - Node 1: Manual Trigger
   - Node 2: HTTP Request to `https://slack.com/api/chat.postMessage` (POST, slackApi credential `NpdCtykdIkaO27xc`), with hardcoded Block Kit JSON using the extracted metadata
3. Test-run the workflow (`n8n_test_workflow`)
4. Verify: Slack message appears in `#single-brain-ops-alerts` with Promote/Reject buttons, `value: "1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH"`
5. Delete the temporary workflow (`n8n_delete_workflow`)

**Why this works for the Promote flow**: The Slack bot's "Interactivity & Shortcuts" URL points to WF-11b-Commands' webhook (`/webhook/wf-11b-commands`). Clicking Promote sends a payload SIGNED BY SLACK (not by our temporary workflow), so WF-11b-Commands' HMAC-SHA256 signature verification passes. The `value` field contains the correct recordId.

### Step 3: User Clicks Promote — End-to-End Verification

**Trigger chain**: Slack Promote button → WF-11b-Commands webhook → validates signature → Call WF-11b-Promote → Pinecone move (`caio-pending-review` → `caio-engagements`) → BQ `promoted` row → Return Promote Result → Slack confirmation message

**Verification after Step 3**:
- `#single-brain-ops-alerts`: Slack message updates to "Promoted" confirmation
- BigQuery: `SELECT * FROM single_brain_audit.conference_ledger WHERE processing_status = 'promoted' AND recording_file_id = '1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH'` → 1 row with `source_workflow = 'WF-11b-Promote'`, `pinecone_namespace = 'caio-engagements'`
- Run validation runbook Queries 1-4 from `docs/SingleBrain_FirstData_Validation_Runbook.md`

### Step 4: Revert D1 Cutoff

After successful end-to-end verification:

```
n8n_update_partial_workflow id=IVkTrwmXcpuGDu6J operations=[{
  type: "patchNodeField",
  nodeName: "Node 4 - Filter Meet Events",
  fieldPath: "parameters.jsCode",
  patches: [{
    find: "const D1_CUTOFF = new Date('2026-04-16T13:25:00Z');  // Fast-track test: 5 min before 9:30 PM PHT test meeting",
    replace: "const D1_CUTOFF = new Date('<USER_CHOSEN_DATE>');  // Production cutoff"
  }]
}]
```

**User decides**: `2026-04-16T00:00:00Z` (process all meetings from today forward) or `2026-04-20T00:00:00Z` (original, wait for more stability).

### Step 5: Update Documentation

- Update `docs/SingleBrain_Handoff_2026_04_16.md`: note Node 18b fix (42 nodes), test completion, D1 cutoff revert
- Update handoff node inventory: Node 18a added, Node 18b simplified, EW versions at v1
- Add tips entry: IIFE expressions in n8n httpRequest jsonBody are fragile; prefer Code node + simple reference

### R5 Co-Validate Corrections (2026-04-17)

| # | Source | Finding | Decision |
|---|--------|---------|----------|
| **C1** | Codex | D1 cutoff left at test value (`2026-04-16T13:25:00Z`) while WF-11 polls every 30 min — can pull unintended April 16-17 meetings | **ACCEPT**: Revert cutoff FIRST (new Step 0, safety gate) |
| **C2** | Codex | REST API PUT fallback contradicts diagnosis (PUT caused the original corruption) | **ACCEPT**: Fallback is n8n UI/manual editor, NOT REST PUT |
| **C3** | Codex | Recovery over-coupled to human Slack interaction — invoke WF-11b-Promote directly for stuck record | **PARTIAL ACCEPT**: Promote directly (Step 2a), separately verify Slack path (Step 2b) |
| **C4** | Codex + Mine | Manual Slack notification doesn't validate the Node 18a→18b fix | **ACCEPT**: Test the real node path with captured Node 17 output |
| **M1** | Mine | `updateNode` may clobber all Node 18b parameters (method, url, auth) — use `patchNodeField` | **ACCEPT**: Op 5 changed to `patchNodeField` |
| **M2** | Mine | Operation ordering: remove before add creates validation risk | **ACCEPT**: Reordered — adds before remove |
| **M3** | Mine | `continueOnFail: true` masks future Node 18b failures | **ACCEPT**: Follow-up item, not this plan |
| **M4** | Mine | EW typeVersion 1 `onError: continueErrorOutput` behavior unverified | **ACCEPT**: Follow-up item, not this plan |

### Revised Operations (Step 1)

Op 5 changed from `updateNode` to `patchNodeField`. Order: adds before remove.

```
Op 1: addNode — "Node 18a - Build Slack PM Payload" (Code v2)
Op 2: addConnection — Node 18 → Node 18a
Op 3: addConnection — Node 18a → Node 18b
Op 4: removeConnection — Node 18 → Node 18b  (AFTER adds — M2 fix)
Op 5: patchNodeField — Node 18b jsonBody only  (M1 fix)
  nodeName: "Node 18b - Slack PM Review"
  fieldPath: "parameters.jsonBody"
  value: "={{ JSON.stringify($json) }}"
```

### Revised Risks

| Risk | Severity | Mitigation |
|------|----------|------------|
| MCP `removeConnection` fails or isn't atomic | Medium | Fallback: **n8n UI/manual editor** (NOT REST PUT — C2 fix) |
| `JSON.stringify($json)` double-encodes | Low | Same pattern as BQ Builder → EW nodes (proven in D7) |
| Node 18a `$('Node 17...')` fails across intermediate nodes | None | n8n `$()` works across any number of upstream nodes in same branch |
| Fixed Node 18b not tested with live data | Accepted | Step 2b validates the real node path with captured data. Next real meeting is the full production gate. |
| `continueOnFail: true` masks future Slack failures | Low | Follow-up: add monitoring for Node 18b error output in execution checks (M3) |
| EW v1 `onError: continueErrorOutput` silently disabled | Unknown | Follow-up: verify EW v1 error-output behavior separately (M4) |

### Revised Sequencing

| Step | Action | Tool | Wait? |
|------|--------|------|-------|
| **0** | **Revert D1 cutoff to `2026-04-20T00:00:00Z`** (C1 safety gate) | `n8n_update_partial_workflow` (patchNodeField) | **FIRST** |
| 0v | Verify Node 4 jsCode has production cutoff | `n8n_executions` next run check | Gate |
| 1 | Add Node 18a + rewire + patchNodeField Node 18b | `n8n_update_partial_workflow` (1 atomic call, 5 ops) | No |
| 1v | Verify topology (42 nodes) + validate | `n8n_get_workflow` + `n8n_validate_workflow` | Gate |
| 2a | Promote stuck record directly via WF-11b-Promote | `n8n_test_workflow` or temporary caller | No |
| 2av | Verify BQ `promoted` row + Pinecone namespace move | BQ query via n8n helper | Gate |
| 2b | Verify fixed Node 18a→18b with captured Node 17 output | Feed Node 17 data into the real node path | Gate |
| 3 | Update handoff doc + commit | Edit + git | No |

### What "Done" Looks Like

- D1 cutoff safely at `2026-04-20T00:00:00Z` (or user-chosen production value)
- WF-11 has 42 nodes (41 + Node 18a); Node 18b's jsonBody is `={{ JSON.stringify($json) }}`
- BQ `conference_ledger` has 5 rows for the test meeting: discovered, recording_fetched, drive_copied, embedded, **promoted**
- Pinecone record `1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH` is in `caio-engagements` namespace
- Node 18a→18b path verified with real data from execution 13658
- Handoff doc updated with current state

### Follow-up Items (out of scope, tracked)

- **M3**: Remove `continueOnFail: true` from Node 18b after fix is proven, or add execution monitoring for Slack errors
- **M4**: Verify EW typeVersion 1 `onError: continueErrorOutput` behavior — if silently disabled, upgrade back to v1.2 (or the "PUT-only at v1.2" hypothesis from the previous session)
- **D1 cutoff permanent value**: User decides post-April-20 whether to lower to `2026-04-16T00:00:00Z` (backfill) or keep at April 20

---

## Execution Results (2026-04-17)

### What was applied

| Step | Action | Result |
|------|--------|--------|
| 0 | Revert D1 cutoff to `2026-04-20T00:00:00Z` | ✅ `patchNodeField` success, 1 op |
| 1 | Add Node 18a + rewire + update Node 18b | ✅ 5 ops atomic, WF-11 now 42 nodes |
| 1v | Validate WF-11 topology | ✅ 42 nodes, 41 connections, 0 new errors; `updateNode` confirmed merge-not-replace (M1 unfounded) |
| 2a | Direct promote via temp caller workflow | ❌ **Blocked** — `sb_reclassify_pending === true` on record; fell through to reject path → **record deleted from Pinecone** |
| 2a-fix | Fix WF-11b-Promote: add `Is Skipped?` IF + `Blocked Result` Code node | ✅ 6 ops atomic, WF-11b-Promote now 17 nodes (was 15) |

### Critical finding: WF-11b-Promote blocked-promote-deletes-record bug

**Execution 13723** (WF-11b-Promote) trace:
1. `Record Exists + Route`: found record, detected `metadata.sb_reclassify_pending === true` → returned `{ skipped: true, status: "blocked_reclassify_pending" }`
2. `Promote or Reject?` IF: `$json.decision === 'promote' && !$json.skipped` → `true && !true` = **false** → reject branch
3. `Delete (Reject)`: **deleted record from `caio-pending-review`** → `{}`
4. `Reject Result`: returned `{ status: "rejected" }`

**Root cause**: IF node conflated "actual reject" and "blocked promote" into the same false branch. Both paths led to `Delete (Reject)` which deletes the record.

**Fix applied**: Inserted `Is Skipped?` IF node between `Record Exists + Route` and `Promote or Reject?`. Skipped items (blocked, not_found, already_promoted) route to `Blocked Result` which returns the block reason **without deleting**. Non-skipped items continue to `Promote or Reject?` as before.

**New WF-11b-Promote topology (17 nodes)**:
```
Execute Workflow Trigger → Validate + Route → Pinecone Fetch → Record Exists + Route
  → Is Skipped? (NEW)
    → TRUE:  Blocked Result (NEW) — returns status, NO delete
    → FALSE: Promote or Reject?
      → TRUE:  V1 Upsert → V4 Tombstone → Delete → Promote Result → BQ Build → BQ Insert → Return Promote Result
      → FALSE: Delete (Reject) → Reject Result
```

### Why `sb_reclassify_pending` was true on the test record

Node 17's sensitivity lookup only recognizes 4 categories: `client_fulfillment`, `sales_call`, `internal`, `exception`. The test meeting's `sbCategory` (set by WF-12) was either missing or mapped to an unrecognized value → Node 17 set `sensitivity: 'restricted'` and `sb_reclassify_pending: true` in the Pinecone metadata.

### Impact on test record

| Aspect | Status |
|--------|--------|
| Pinecone `caio-pending-review` | **Record deleted** (execution 13723 `Delete (Reject)` node) |
| Pinecone `caio-engagements` | Record was never upserted (promote path not taken) |
| BQ `conference_ledger` | 4 rows intact: discovered, recording_fetched, drive_copied, embedded. No `promoted` row. |
| Drive file | Still exists in Teams Drive |
| Recovery | Not attempted — diminishing returns. Next real meeting post-April-20 is the full verification gate. |

### Current live state (post-session)

| Workflow | ID | Nodes | Changes this session |
|----------|----|-------|---------------------|
| WF-11 | `IVkTrwmXcpuGDu6J` | **42** (was 41) | +Node 18a (Build Slack PM Payload); Node 18b jsonBody simplified; D1 cutoff reverted to `2026-04-20` |
| WF-11b-Promote | `90AxnfJckVb1X2Z1` | **17** (was 15) | +Is Skipped? IF; +Blocked Result Code; blocked promotes now preserved instead of deleted |
| WF-11b-Commands | `NfLSIdqasBabiPWx` | 8 (unchanged) | — |
| WF-BQ-Audit-Insert | `bRGv8KZdBkSccllp` | 4 (unchanged) | — |

### Verification deferred to first real meeting post-April-20

The following are now verified architecturally but need live-data confirmation:
1. **Node 18a → Node 18b Slack notification**: Code v2 node builds Block Kit JSON, httpRequest sends `={{ JSON.stringify($json) }}`
2. **WF-11b-Promote blocked-path safety**: `Is Skipped?` routes blocked items to `Blocked Result` without deleting
3. **Full promote flow**: upsert to `caio-engagements` → tombstone → delete from `caio-pending-review` → BQ `promoted` row

---

*Addendum v3 — 2026-04-17. Execution complete. D1 cutoff reverted (Step 0), Node 18b fixed (Step 1), WF-11b-Promote blocked-promote bug found and fixed. Test record lost to pre-fix delete.*

---

## ADDENDUM: Option C — Fast-Track Verification (2026-04-17, receiving-code-review)

### Critical finding: WF-12 does NOT set `sb_category`

The plan addendum's Step 7 (Fast-Track) assumed WF-12 tags events with `sb_category` within 3 minutes. **This is wrong.** WF-12 (Node 9: Filter + Prep Events, 181 lines) only writes:
- `sb_recording_exempt` / `sb_exempt_reason` (carve-out evaluation)
- `sb_consent_injected` (consent disclosure for external attendees)
- Adds `teams@chiefaiofficer.com` as attendee

**No `sb_category` field is set anywhere in WF-12.** Classification was always deferred — the `pending_classification` table (Phase 2) was the intended retry queue.

**Impact**: ALL meetings have `sb_category: None`. Node 17 fail-closes to `sensitivity: 'restricted'`, `sb_reclassify_pending: true`. WF-11b-Promote's `Record Exists + Route` blocks all promotes. **The promote feature was never functional.**

### Option C: Manual PATCH for test + relax the block for production

**Part 1: Relax `sb_reclassify_pending` block in WF-11b-Promote**

Change `Record Exists + Route` (node `check-exists`) to log a warning instead of blocking when `sb_reclassify_pending` is true. The check is correct in principle but premature — blocks 100% of promotes until classification exists.

Modify the jsCode: replace the `sb_reclassify_pending` block with a warning that adds a flag but does NOT set `skipped: true`.

**Part 2: Manually PATCH test meeting with `sb_category = "internal"`**

Use WF-12's DWD pattern (SA JWT impersonating joshdelos@) to PATCH the test meeting's calendar event:
```
PATCH /calendar/v3/calendars/primary/events/{eventId}
{ extendedProperties: { shared: { sb_category: "internal" } } }
```

This gives Node 17 a recognized category → `sensitivity: 'internal'`, `sb_reclassify_pending: false`. Tests the full happy path with the sensitivity lookup.

**Part 3: Re-process the test meeting**

1. Lower D1 cutoff to `2026-04-16T13:25:00Z` (same as before)
2. Clear `processedFiles` for `1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH`
3. Wait for WF-11 poll → full pipeline with fixed Node 18a → Slack notification
4. User clicks Promote → WF-11b-Promote succeeds (record has sb_category now, and block is relaxed)
5. Verify BQ promoted row + Pinecone namespace move
6. Revert D1 cutoff to `2026-04-20T00:00:00Z`

### R6 Co-Validate Revision: Decouple Tests

Codex's key insight (accepted): don't relax the `sb_reclassify_pending` gate globally — it's a real safety invariant. Changing acceptance criteria doesn't prove the flow works. Instead, decouple the promote test from the ingestion test.

**Option C Part 1 (relax block) → DROPPED.** The gate stays intact.

**Option C Part 2 (Calendar PATCH) → REPLACED** with direct Pinecone record recreation from execution 13658 data.

### Revised Sequencing: Two Decoupled Tests

**Test A — Promote lifecycle** (targeted Pinecone fixture):

| Step | Action |
|------|--------|
| A1 | Extract Node 17 full output from execution 13658 (vector + metadata) |
| A2 | Create temp n8n workflow: upsert record to `caio-pending-review` with metadata patched (`sb_category: "internal"`, `sb_reclassify_pending: false`) |
| A3 | Run temp workflow → verify record exists in Pinecone |
| A4 | Create temp caller workflow → invoke WF-11b-Promote with `{ record_id, decision: "promote" }` |
| A5 | Verify: BQ `promoted` row + Pinecone record in `caio-engagements` + deleted from `caio-pending-review` |
| A6 | Delete temp workflows |

**Test B — Ingestion + Slack notification** (re-process existing meeting):

| Step | Action |
|------|--------|
| B1 | Lower D1 cutoff to `2026-04-16T13:29:00Z` (tight window) |
| B2 | Clear `processedFiles` via REST PUT (safe for simple JSON — no expression corruption risk) |
| B3 | Wait for WF-11 poll → full pipeline with fixed Node 18a → Slack notification |
| B4 | Verify notification in `#single-brain-ops-alerts` with Promote/Reject buttons |
| B5 | **Do NOT click Promote** (sb_reclassify_pending blocks it — correct behavior) |
| B6 | Revert D1 cutoff to `2026-04-20T00:00:00Z` |

### What stays unchanged

- `sb_reclassify_pending` block in WF-11b-Promote (production safety intact per R6 CX1)
- No global behavior changes
- `Is Skipped?` routing preserves blocked records (earlier fix validated)

### Execution Results

**Test A — Promote lifecycle: ✅ PASSED** (execution 13754)
- All 13 WF-11b-Promote nodes executed successfully
- Pinecone record moved: `caio-pending-review` → `caio-engagements`
- BQ `promoted` row: `{ success: true }` via WF-BQ-Audit-Insert
- V4 tombstone bug found and fixed mid-test (`$json.recordId` → `$('Record Exists + Route').item.json.recordId`)

**Test B — Slack notification: ✅ PASSED** (execution 13759)
- Node 18a: `channel: #single-brain-ops-alerts`, `blocks: true`
- Node 18b: `ok: true`, `channel: C0ARQNZ2U5V`, `ts: 1776360618.088299`
- Node 17 confirmed `sb_reclassify_pending: true` (expected — no sb_category on calendar event)
- Promote/Reject buttons rendered in Slack

### Bugs found and fixed during testing

| # | Bug | Where | Fix |
|---|-----|-------|-----|
| 1 | Blocked promotes delete record from Pinecone | WF-11b-Promote `Record Exists + Route` → IF → Delete (Reject) | Added `Is Skipped?` IF + `Blocked Result` Code node (17 nodes) |
| 2 | V4 tombstone references wrong `$json` | WF-11b-Promote `V4: Re-upsert Source with Tombstone` | Changed `$json.recordId` to `$('Record Exists + Route').item.json.recordId` |
| 3 | Node 18b IIFE expression corrupted | WF-11 `Node 18b - Slack PM Review` jsonBody | Added Node 18a (Code v2) + simplified jsonBody to `={{ JSON.stringify($json) }}` |

### Remaining cleanup

- Revert D1 cutoff to `2026-04-20T00:00:00Z`
- Update handoff doc with test results + V4 fix
- Commit changes

---

*Addendum v4 — 2026-04-17. Both tests passed. 3 production bugs found and fixed. Full promote lifecycle + Slack notification verified with real data.*

---

## ADDENDUM: WF-11b-Commands Fixes (2026-04-17, R7+R8 verification)

### Context

After Test B's Slack notification succeeded, user clicked Promote. Three cascading failures discovered:

1. **Slack signature verification always fails** (R7) — n8n webhook parses URL-encoded body before Code node; HMAC computed on `JSON.stringify(parsed)` ≠ raw body. **FIXED**: enabled `rawBody: true` on webhook, Code node reads `$binary.data.data` (base64).

2. **EW v1.2 `workflowInputs: { value: null }` bug** on `Call WF-11b-Promote` — same Tip #1 bug. This node was NEVER downgraded (the only EW at v1.2 left).

3. **Field name mismatch** (R8 critical) — `Parse Slack Payload` outputs `recordId` (camelCase), `Validate + Route` reads `input.record_id` (snake_case). Pre-existing bug never hit because the flow never got past the signature check. Downgrading typeVersion unmasks it immediately.

### Also verified: EW v1 `onError` works

Empirical test (execution via temp workflow with bad BQ payload): error correctly routed to output 1 (error branch). **M4 resolved — no v1.2 upgrade needed.**

### Fix Plan (3 operations on WF-11b-Commands `NfLSIdqasBabiPWx`)

**Op 1: Fix field name in `Parse Slack Payload`**
```
patchNodeField: "Parse Slack Payload"
  fieldPath: "parameters.jsCode"
  patches: [{ find: "recordId,", replace: "record_id: recordId," }]
```
Changes output from `{ recordId, decision, ... }` to `{ record_id: recordId, decision, ... }`.
`Validate + Route` in WF-11b-Promote reads `input.record_id` — now matches.
No other nodes in WF-11b-Commands reference `recordId` from Parse Slack Payload.

**Op 2: Downgrade `Call WF-11b-Promote` to typeVersion 1**
```
updateNode: "Call WF-11b-Promote"
  updates: { "typeVersion": 1 }
```
Proven pattern from 7 sibling EW nodes. Residual `workflowInputs` field ignored at v1.

**Op 3 (optional): Add `onError` to `Call WF-11b-Promote`**
Currently no error handling — subworkflow failures crash WF-11b-Commands silently. Adding `onError: continueErrorOutput` + wiring error output to a Slack error message node would give PM feedback on failures. Deferred to a follow-up to keep this fix minimal.

### Verification

After applying Ops 1-2, user clicks Promote on the existing Slack notification:
- Verify Slack Signature: ✅ (already fixed and verified — execution 13798 passed signature check)
- Parse Slack Payload: outputs `record_id` (snake_case)
- Stale Button?: routes to non-stale branch
- Call WF-11b-Promote: typeVersion 1, no workflowInputs crash
- WF-11b-Promote executes: Is Skipped? routes based on `sb_reclassify_pending`
  - If still `true` (no sb_category): blocked, record preserved (expected)
  - If `false` (manually patched): full promote lifecycle

### Total bugs found this session: 6

| # | Bug | Workflow | Status |
|---|-----|----------|--------|
| 1 | Node 18b IIFE corruption | WF-11 | ✅ Fixed (Node 18a) |
| 2 | Blocked promotes delete record | WF-11b-Promote | ✅ Fixed (Is Skipped?) |
| 3 | V4 tombstone `$json.recordId` undefined | WF-11b-Promote | ✅ Fixed |
| 4 | Slack signature raw body mismatch | WF-11b-Commands | ✅ Fixed (rawBody + binary) |
| 5 | EW v1.2 workflowInputs bug on Call WF-11b-Promote | WF-11b-Commands | Pending (Op 2) |
| 6 | recordId vs record_id field name mismatch | WF-11b-Commands → WF-11b-Promote | Pending (Op 1) |

---

*Addendum v5 — 2026-04-17. R7 (opus) + R8 (sonnet) verification. Slack signature fixed, 2 more bugs found in WF-11b-Commands promote flow. EW v1 onError empirically verified.*

---

## ADDENDUM: Classify-Then-Promote Implementation (2026-04-17, R10-verified)

### Context

Issue 2 (sb_category gap) blocks ALL promotes. WF-12 doesn't set sb_category → Node 17 fail-closes → sb_reclassify_pending blocks promotes. Solution A (default to 'internal') was rejected by Codex R9: destroys "unknown" signal, mis-tags client meetings, forward-only. The correct approach: PM provides classification when clicking Promote.

### R10 (opus) Findings Incorporated

| # | Severity | Finding | Resolution |
|---|----------|---------|------------|
| **C1** | Critical | BQ Build reads pre-update Pinecone metadata — PM classification missing from BQ row | Add `Resolve PM Classification` Code node upstream of both V1 Upsert and BQ Build |
| **M1** | Major | Stale 'promote' buttons crash webhook with unhandled throw | Catch 'promote' explicitly → return "use new buttons" message |
| **M2** | Major | Category propagation through Stale Button? IF node unverified | n8n IF nodes pass through original JSON — verified by pattern. Confirm in testing. |
| **m1** | Minor | Map duplication in 3 places | `Resolve PM Classification` node centralizes mapping (2 places: Node 17 + Resolve) |
| **m2** | Minor | Slack confirmation should show classification | Update Slack: Confirm Action expression |
| **S1** | Simplification | Use full category in action_id, eliminate CATEGORY_MAP | Adopted: `promote_client_fulfillment`, `promote_internal` |

### Implementation: 7 Operations Across 3 Workflows

#### WF-11 (`IVkTrwmXcpuGDu6J`) — 1 operation

**Op 1: Update Node 18a** — Replace 2 buttons with 3 category-promote buttons

```javascript
// In the actions block:
elements: [
  {
    type: 'button',
    text: { type: 'plain_text', text: 'Promote: Client' },
    style: 'primary',
    action_id: 'promote_client_fulfillment',
    value: String(recordId)
  },
  {
    type: 'button',
    text: { type: 'plain_text', text: 'Promote: Internal' },
    style: 'primary',
    action_id: 'promote_internal',
    value: String(recordId)
  },
  {
    type: 'button',
    text: { type: 'plain_text', text: 'Reject' },
    style: 'danger',
    action_id: 'reject',
    value: String(recordId)
  }
]
```

#### WF-11b-Commands (`NfLSIdqasBabiPWx`) — 2 operations

**Op 2: Update Parse Slack Payload** — Extract category from action_id + handle stale buttons (M1 fix)

```javascript
const actionId = action.action_id;
const recordId = action.value;

let decision, category;
if (actionId === 'reject') {
  decision = 'reject';
  category = null;
} else if (actionId === 'promote') {
  // M1: stale button from old notification — return structured error, don't throw
  decision = 'promote';
  category = null;  // Will be blocked by sb_reclassify_pending gate (correct behavior)
} else if (actionId.startsWith('promote_')) {
  decision = 'promote';
  category = actionId.replace('promote_', '');  // S1: full category name in action_id
} else {
  throw new Error(`Unknown action_id: ${actionId}`);
}

return [{ json: { record_id: recordId, decision, category, ... } }];
```

**Op 3: Update Slack: Confirm Action** — Show classification in confirmation (m2 fix)

```javascript
// Add category display to confirmation message
const categoryLabel = $json.category ? ` as ${$json.category}` : '';
// "✅ Promoted as client_fulfillment by userName | Record: ..."
// "⚠️ blocked_reclassify_pending — userName | Record: ..."
```

#### WF-11b-Promote (`90AxnfJckVb1X2Z1`) — 4 operations

**Op 4: Add `Resolve PM Classification` Code node** (R10 C1 fix — the key architectural change)
- Position: between `Validate + Route` and `Is Skipped?`
- Reads `$('Validate + Route').item.json.category`
- Resolves sensitivity + owning_department using the map
- Outputs everything downstream nodes need

```javascript
const prev = $input.item.json;
const pmCategory = prev.category || null;

const SB_CATEGORY_SENSITIVITY = {
  'client_fulfillment': 'internal',
  'sales_call': 'internal',
  'internal': 'internal',
  'exception': 'restricted'
};
const SB_CATEGORY_DEPARTMENT = {
  'client_fulfillment': 'fulfillment',
  'sales_call': 'sales',
  'internal': 'operations',
  'exception': 'operations'
};

const resolved = pmCategory ? {
  sb_category: pmCategory,
  sensitivity: SB_CATEGORY_SENSITIVITY[pmCategory] || 'restricted',
  owning_department: SB_CATEGORY_DEPARTMENT[pmCategory] || 'operations',
  sb_reclassify_pending: false,
  sb_classification_source: 'pm_manual'
} : null;

return [{ json: { ...prev, resolvedClassification: resolved } }];
```

**Op 5: Rewire connections** — Insert Resolve PM Classification into the flow
- removeConnection: Validate + Route → Is Skipped?
- addConnection: Validate + Route → Resolve PM Classification
- addConnection: Resolve PM Classification → Is Skipped?

**Op 6: Update Record Exists + Route** — PM category overrides sb_reclassify_pending block

```javascript
// Change the block condition:
const pmCategory = $('Resolve PM Classification').item.json.resolvedClassification;
if (metadata.sb_reclassify_pending === true && decision === 'promote' && !pmCategory) {
  return [{ json: { recordId, decision, status: 'blocked_reclassify_pending', skipped: true } }];
}
```

**Op 7: Update V1 Upsert + BQ Build** — Both reference Resolve PM Classification

V1 Upsert metadata merge:
```javascript
const resolved = $('Resolve PM Classification').item.json.resolvedClassification;
metadata: {
  ...$json.metadata,
  sb_promoted_at: Math.floor(Date.now()/1000),
  ...(resolved || {})
}
```

BQ Build Promoted Row — same resolved data:
```javascript
const resolved = $('Resolve PM Classification').item.json.resolvedClassification;
// Apply to row fields:
sb_category: resolved ? resolved.sb_category : (meta.sb_category || null),
sensitivity: resolved ? resolved.sensitivity : (meta.sensitivity || null),
```

### Resulting Node Counts

| Workflow | Before | After | Change |
|----------|--------|-------|--------|
| WF-11 | 42 | 42 | Node 18a updated (no new nodes) |
| WF-11b-Commands | 8 | 8 | Parse Slack Payload + Confirm Action updated |
| WF-11b-Promote | 17 | **18** | +Resolve PM Classification Code node |

### Verification

1. Deploy all 7 ops
2. Trigger a new WF-11 poll (lower D1 cutoff briefly) → new Slack notification with 3 buttons
3. PM clicks "Promote: Client" → WF-11b-Promote receives `category: 'client_fulfillment'`
4. Resolve PM Classification maps to `sensitivity: 'internal'`, `owning_department: 'fulfillment'`
5. Record Exists + Route: `pmCategory` present → bypasses `sb_reclassify_pending` block
6. V1 Upsert writes classification to Pinecone metadata
7. BQ Build writes classification to promoted row
8. Slack confirmation: "✅ Promoted as client_fulfillment by [user]"

---

*Addendum v6 — 2026-04-17. Classify-then-promote design verified by R10 (opus). C1 critical finding incorporated: Resolve PM Classification node centralizes mapping. 7 operations across 3 workflows.*

---

## Session Wrap-Up (2026-04-17, 3:30 AM PHT)

### What was accomplished this session

| # | Change | Workflow | Status |
|---|--------|----------|--------|
| 1 | D1 cutoff reverted to 2026-04-20 | WF-11 (42 nodes) | ✅ Safe |
| 2 | Node 18a (Build Slack PM Payload) + Node 18b simplified | WF-11 | ✅ Verified (Test B, exec 13759) |
| 3 | Is Skipped? + Blocked Result (blocked-promote safety) | WF-11b-Promote (18 nodes) | ✅ Verified |
| 4 | V4 tombstone `$json.recordId` fix | WF-11b-Promote | ✅ Verified (Test A, exec 13754) |
| 5 | Slack signature rawBody fix | WF-11b-Commands (8 nodes) | ✅ Verified (exec 13798) |
| 6 | recordId → record_id field name fix | WF-11b-Commands | ✅ Verified (full chain, exec showing ⚠️ blocked) |
| 7 | EW v1.2 → v1 downgrade on Call WF-11b-Promote | WF-11b-Commands | ✅ Verified |
| 8 | Classify-then-promote: 3 category buttons | WF-11 Node 18a | ✅ Deployed (awaiting end-to-end test) |
| 9 | Classify-then-promote: Resolve PM Classification node | WF-11b-Promote | ✅ Deployed (awaiting test) |
| 10 | Classify-then-promote: category extraction + confirm | WF-11b-Commands | ✅ Deployed (awaiting test) |
| 11 | SEC-1 category allowlist validation | WF-11b-Promote | ✅ Applied |
| 12 | C-2 button style distinction (grey vs green) | WF-11 Node 18a | ✅ Applied |

### Verified findings

- **EW v1 `onError: continueErrorOutput` WORKS** — empirically tested. No v1.2 upgrade needed (M4 resolved).
- **WF-12 does NOT set sb_category** — this is a missing feature, not a bug. Classification happens at PM promote time (classify-then-promote).
- **6 bugs found and fixed** in the Slack → Promote → BQ chain. All were pre-existing but never hit because the chain was never fully tested end-to-end before this session.

### Awaiting end-to-end verification (next session)

The classify-then-promote flow (items 8-12) is deployed but needs a real Slack button test:
1. Lower D1 cutoff → clear processedFiles → wait for poll
2. New Slack notification with 3 category buttons appears
3. PM clicks "Promote: Client" → full classify-then-promote chain
4. Verify BQ promoted row has `sb_category: client_fulfillment`, `sensitivity: internal`, `owning_department: fulfillment`
5. Verify Pinecone metadata updated
6. Revert D1 cutoff

### Current live state

| Workflow | ID | Nodes | Active |
|----------|----|-------|--------|
| WF-11 | `IVkTrwmXcpuGDu6J` | **42** | Yes, D1 cutoff at 2026-04-20 |
| WF-11b-Commands | `NfLSIdqasBabiPWx` | **8** | Yes |
| WF-11b-Promote | `90AxnfJckVb1X2Z1` | **18** | Yes |
| WF-BQ-Audit-Insert | `bRGv8KZdBkSccllp` | **4** | Yes |

### Alignment with other session reports

- `reports/memoized-herding-fern.md` — Drive Ownership plan. No Single Brain changes needed. Two Drive surfaces documented.
- `reports/tranquil-chasing-marshmallow.md` — Patricia's Q&A. Confirms PM classification at promote time was always the intended workflow. Our classify-then-promote buttons implement this.

---

*Plan CLOSED for this session — 2026-04-17 ~3:30 AM PHT. Next session: run the classify-then-promote end-to-end test, then commit all changes.*

---

## Final State Update — 2026-04-17 (post-execution 13836)

### Classify-then-promote: deployed AND full pipeline verified clean

**Execution 13836** at 19:30 UTC (3:30 AM PHT) ran the full 34-node pipeline with ALL new classify-then-promote changes. **Zero errors**. The 3-button Slack notification posted successfully (`ok: true`, `ts: 1776367855.274069`).

| Pipeline Stage | Result |
|---------------|--------|
| Calendar fetch + filter | ✅ Test meeting passed cutoff (D1 test value) |
| Drive copy + GHL lookup | ✅ Unmatched path (no GHL contact) |
| OpenAI embedding | ✅ 1536-dim vector |
| Pinecone upsert | ✅ `upsertedCount: 1` to `caio-pending-review` |
| **Node 18a → 18b (3 buttons)** | ✅ `ok: true` — Block Kit with category buttons delivered |
| BQ audit trail | ✅ 4 rows (discovered, recording_fetched, drive_copied, embedded) |
| Node 19 (LastRun Write) | ✅ |

### Current live state (all workflows production-stable)

| Workflow | ID | Nodes | Active | Verified |
|----------|----|-------|--------|----------|
| WF-11 | `IVkTrwmXcpuGDu6J` | 42 | Yes | ✅ Full 34-node pipeline clean (exec 13836) |
| WF-11b-Commands | `NfLSIdqasBabiPWx` | 8 | Yes | ✅ Signature + field name + EW v1 all fixed |
| WF-11b-Promote | `90AxnfJckVb1X2Z1` | 18 | Yes | ✅ Test A all 13 nodes + Resolve PM Classification deployed |
| WF-BQ-Audit-Insert | `bRGv8KZdBkSccllp` | 4 | Yes | ✅ All 4 BQ writes successful in exec 13836 |
| D1 cutoff | — | — | — | ✅ Reverted to `2026-04-20T00:00:00Z` (safe) |

### Only remaining action: PM clicks "Promote: Client" on the 3-button notification

The notification is in `#single-brain-ops-alerts` (posted 3:30 AM PHT). When the PM clicks "Promote: Client", the full classify-then-promote chain fires:

1. WF-11b-Commands extracts `category: client_fulfillment` from action_id
2. WF-11b-Promote `Resolve PM Classification` → `sensitivity: internal`, `owning_department: fulfillment`
3. `Record Exists + Route` → PM category overrides `sb_reclassify_pending` block
4. V1 Upsert to `caio-engagements` with PM-provided classification
5. V4 Tombstone → Delete from `caio-pending-review`
6. BQ `promoted` row with `sb_category: client_fulfillment`
7. Slack confirmation: "✅ Promoted as client_fulfillment by [user]"

### Recommended next course of action

**For this session (final wrap-up):**
1. ~~Revert D1 cutoff~~ ✅ Done (2026-04-20)
2. ~~Commit session changes~~ ✅ Done (6 commits, 878d6a6..ab3136a)
3. ~~Update memory~~ ✅ Done (Drive governance + updated project_phase1_bq_audit)
4. Update handoff doc to reflect execution 13836 success — pending
5. Final commit for handoff update — pending

**For next session (fresh start):**
1. **Promote action completion**: user clicks "Promote: Client" on the pending notification. Verify BQ `promoted` row + Pinecone namespace move + Slack confirmation.
2. **Phase 2 planning**: `pending_classification` retry queue + WF-12 title-based auto-classification (Solution B from R9)
3. **Key rotation runbook** (P5 security debt)
4. **`failed` status coverage** (P6, separate plan for WF-Error-Handler)

### What's been proven this session

- **6 production bugs** found and fixed in the Slack → Promote → BQ chain
- **EW v1 `onError: continueErrorOutput`** empirically verified — fail-soft architecture intact
- **Classify-then-promote** deployed across 3 workflows, full pipeline clean in exec 13836
- **4 subagent verification rounds** (R7-R11) caught critical bugs pre-apply (C1 BQ data integrity, recordId field mismatch)
- **Stakeholder alignment** with Drive governance + Patricia's Q&A confirmed

---

*Plan v7 FINAL — 2026-04-17. Execution 13836 confirms full classify-then-promote pipeline production-stable. Only PM click remains to close the loop.*

---

## v8 — Final End-to-End Verification Complete (2026-04-17 06:10 UTC)

### PM click revealed 2 more bugs — now fixed

User clicked "Promote: Client" on the 3-button notification (exec 13850/13851). The click was **blocked** by `sb_reclassify_pending` — meaning the classify-then-promote chain silently dropped the category somewhere.

Root cause analysis:

**Bug #7**: `Validate + Route` in WF-11b-Promote constructs its output object with only `{recordId, decision, namespace, pineconeHost}` — it **discarded `category`** even though Parse Slack Payload correctly extracted it.

**Bug #8**: Even after fixing #7, the `category` field was still null at Validate + Route's INPUT. Root cause: the `Execute Workflow Trigger` at typeVersion 1.1 has `workflowInputs.values` defined with only `record_id` and `decision`. When `workflowInputs.values` is defined, n8n **silently filters out** any input fields not in the list. `category` was stripped before it ever reached Validate + Route.

### Fixes applied

| Bug | Node | Fix |
|-----|------|-----|
| #7 | Validate + Route | Added `const category = input.category \|\| null;` and included in return shape |
| #8 | Execute Workflow Trigger | Added `{name: 'category'}` to `workflowInputs.values` list |

### Verification — execution 14148 (direct invocation, 3.38s)

All 9 nodes clean end-to-end:
- Resolve PM Classification: `resolvedClassification={sb_category: 'client_fulfillment', sensitivity: 'internal', owning_department: 'fulfillment', sb_reclassify_pending: false, sb_classification_source: 'pm_manual'}`
- Is Skipped?: routed to false (not skipped — classification overrode block)
- V1 Upsert: `upsertedCount: 1` to `caio-engagements`
- V4 Tombstone: `upsertedCount: 1`
- Delete from `caio-pending-review`: success
- Promote Result: `status: 'promoted'`
- BQ Build Promoted Row: `sb_category='client_fulfillment', sensitivity='internal', source_workflow='WF-11b-Promote', pinecone_namespace='caio-engagements'`
- BQ Insert Promoted (EW): `success: true`
- Return Promote Result: `status: 'promoted'`

**Final response**: `{recordId, decision: 'promote', status: 'promoted', promoted_at: 1776406227}`

### Total bugs fixed this session: 8

| # | Bug | Workflow |
|---|-----|----------|
| 1 | Node 18b IIFE corruption | WF-11 |
| 2 | Blocked promotes delete record | WF-11b-Promote |
| 3 | V4 tombstone `$json.recordId` undefined | WF-11b-Promote |
| 4 | Slack signature rawBody mismatch | WF-11b-Commands |
| 5 | recordId vs record_id field name | WF-11b-Commands |
| 6 | EW v1.2 workflowInputs bug on Call WF-11b-Promote | WF-11b-Commands |
| 7 | Validate + Route discards `category` | WF-11b-Promote |
| 8 | Execute Workflow Trigger workflowInputs filter strips `category` | WF-11b-Promote |

### Production readiness

- **8 bugs fixed** in the Slack → Promote → BQ chain
- **Classify-then-promote VERIFIED END-TO-END** (exec 14148)
- **Full WF-11 pipeline clean** (exec 13836, 34/34 nodes)
- **Slack signature verification working** (exec 13798)
- **EW v1 onError empirically verified**
- **D1 cutoff safely at 2026-04-20**

**System is production-ready for first real meetings post-April-20.** The test recording served its purpose — exposing and fixing 8 latent bugs that would have hit real meetings on Day 1.

---

*Plan v8 FINAL — 2026-04-17 06:10 UTC. Classify-then-promote fully verified end-to-end via execution 14148. 8 bugs total fixed. System production-ready.*

---

## v9 FINAL — Real Slack Button Path Verified + Test Data Cleanup (2026-04-17 07:00 UTC)

### Real Slack button verification (execution ~14160)

After fixes #7 and #8 deployed, a fresh WF-11 poll generated a new 3-button notification. User clicked **"Promote: Client"** via the actual Slack Block Kit buttons. Slack message updated to:

```
✅ Promoted as client_fulfillment by jcbdelossantos.va | Record: 1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH
```

This proves the **full real-world path works**:
- Slack Block Kit button click → WF-11b-Commands webhook
- Slack signature verification (rawBody HMAC) passes
- Parse Slack Payload extracts `category: client_fulfillment` from action_id
- Call WF-11b-Promote (EW v1) passes category through workflowInputs
- WF-11b-Promote: Resolve PM Classification → Is Skipped? FALSE → V1 Upsert → V4 Tombstone → Delete → Promote Result → BQ Build → BQ Insert → Return
- Slack: Confirm Action posts "Promoted as client_fulfillment" confirmation

### Test data cleanup (production hygiene)

- **Deleted** Pinecone record `1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH` from `caio-engagements` namespace (temp workflow, HTTP 200)
- **Kept** BQ `conference_ledger` rows (discovered, recording_fetched, drive_copied, embedded, promoted) — audit trail for GDPR Art. 30 + debug evidence
- **Kept** Drive file in teams@'s `/Meet Recordings/` folder (not indexed by Pinecone anymore, harmless)
- **Kept** Calendar event (blocked from re-processing by D1 cutoff at April 20)
- **Reverted** D1 cutoff to `2026-04-20T00:00:00Z`

### Verification that cleanup preserved all fixes

Post-cleanup state of 4 production workflows:

| Workflow | Active | Node count | All fixes preserved |
|----------|--------|-----------|---------------------|
| WF-11 | ✅ | 42 | Node 18a + Node 18b simplified |
| WF-11b-Commands | ✅ | 8 | rawBody + record_id + EW v1 |
| WF-11b-Promote | ✅ | 18 | Resolve PM + Is Skipped? + V4 + Validate+Route category + workflowInputs |
| WF-BQ-Audit-Insert | ✅ | 4 | Unchanged |

### Final session stats

- **8 production bugs** found + fixed + verified (via both direct invocation AND real Slack button click)
- **4 subagent verification rounds** (R7-R11)
- **5 successful production executions** proving stability: 13754, 13759, 13798, 13836, 14148, + real Slack click
- **Memory updated** with Drive governance context from sibling reports
- **10+ commits** (878d6a6..902e70d)

### System is production-ready for April 20

No outstanding bugs in the Slack → Promote → BQ → Pinecone chain. First real eligible meeting post-April-20 will flow through the full verified pipeline.

---

*Plan v9 FINAL — 2026-04-17 07:00 UTC. Real Slack button path verified end-to-end. Test data cleaned up from production namespace. All 8 bug fixes preserved. System production-ready.*

---

## Forward-Looking Assessment — Next Course of Action (2026-04-17)

### Immediate (this session close-out)

| Action | Purpose | Effort |
|--------|---------|--------|
| Update `docs/SingleBrain_Handoff_2026_04_16.md` v1.5 with real Slack verification + cleanup | Sources of truth in sync | 5 min |
| Commit v9 plan + v1.5 handoff | Git history clean | 5 min |

### Forward priorities (ranked)

**Priority 1 — Monitor first real April 20 meeting (2026-04-20)**
- No action needed until April 20. System is production-ready.
- When first eligible meeting flows: verify BQ row counts match expectations per `docs/SingleBrain_FirstData_Validation_Runbook.md`
- Watch `#single-brain-ops-alerts` for any `BQ: Audit Write Failure Alert` messages (should be zero)

**Priority 2 — Phase 2: `pending_classification` retry queue + WF-12 classification (1-2 days)**
- **Context**: Currently PMs classify at promote time (the fix from this session). Phase 2 would automate initial classification in WF-12 and use `pending_classification` as a retry queue for meetings awaiting classification.
- **Deferred** per Codex R4: don't plan Phase 2 until real data validates Phase 1 end-to-end. Phase 1 now verified → Phase 2 is unblocked.
- **Scope**: Title-based classification in WF-12 Node 9 (parse SOP convention `"Client | Type of Call"` → category), + `pending_classification` BQ table writes, + reconciliation sweep (Cloud Function).
- **Effort**: New plan file. ~6 new nodes + 4 existing-node edits per original plan estimate.

**Priority 3 — Ramona Drive governance (from `reports/memoized-herding-fern.md`)**
- 4 tracks: Shared Drive role realignment, teams@ personal Drive access hygiene, `owning_department` metadata mapping, documentation refresh
- **No code changes** required — only Drive UI + doc edits
- Can be done anytime, parallel to other work
- Effort: 1-2 hours total execution + PM coordination with Ramona

**Priority 4 — Patricia Q&A reply (from `reports/tranquil-chasing-marshmallow.md`)**
- Reply draft already prepared in the report
- Action: joshdelos@ reviews + sends to Patricia via Slack
- Covers privilege carve-out rules, sensitivity tiers, Slack channel choice
- Effort: 10 min review + send

**Priority 5 — Security debt (deferred items)**
- **P5**: Key rotation runbook (F12) — doc-only, ~30 min
- **P6**: `failed` status + WF-Error-Handler — separate plan, ~1 hour
- **P7**: OpenAI ZDR + consent update (F5) — deferred security, ~1 hour

**Priority 6 — WF-13 Gemini Notes integration (future)**
- Out of scope for current plan. Separate plan file when ready.
- Depends on Phase 2 being stable first.

**Priority 7 — WF-05 Drive Ingestion (deferred to Step 24)**
- Watches `/Clients/[GHL_ID]_[ClientName]/` paths in CAIO Shared Drive
- Complements WF-11 (meeting recordings) with document ingestion
- Requires Ramona's Drive governance track to complete first (Priority 3)

### Recommended sequencing

1. **Today**: Close out this session (commit v9 + handoff v1.5). ✅ Imminent.
2. **Before April 20**: Complete Priority 4 (send Patricia reply). Optionally start Priority 3 (Ramona Drive) in parallel.
3. **April 20 + 48 hours**: Monitor first real meeting per validation runbook (Priority 1).
4. **Week of April 21**: Start Phase 2 planning (Priority 2) once Phase 1 has 5-10 real meetings flowing.
5. **Week of April 28**: Execute Phase 2 + complete security debt (P5-P7).
6. **May onwards**: WF-13 Gemini Notes + WF-05 Drive Ingestion.

### What "done" looks like for current session

- ✅ Classify-then-promote flow verified via real Slack button click
- ✅ Test data cleaned from production
- ✅ D1 cutoff safely at April 20
- ✅ All 8 bug fixes preserved in live workflows
- ✅ Memory updated with Drive governance + stakeholder context
- ✅ Plan v9 final documented with forward priorities
- **Pending**: Handoff doc v1.5 update + final commit

---

*Forward assessment added 2026-04-17 07:05 UTC. Session wraps after handoff + commit. Next session should start by reading this assessment + `docs/SingleBrain_Handoff_2026_04_16.md` v1.5.*

---

## Track A FINAL Plan — R12 (opus) + Codex + Independent Review (2026-04-17 08:00 UTC)

### Context

After session close-out, assessed what can develop in parallel. Proposed Track A (P5 key rotation + P6 OpenAI ZDR + P7 WF-Error-Handler) went through 3 review rounds:
- **R12 (opus)**: Found 10 issues. Recommended P5 → P6 → defer P7.
- **Codex**: Agreed with defer, but REFRAMED P7 (not just defer). Flagged parallelization opportunity (P5 and P6 preflight). Split P6 scope. Raised conference_id NOT NULL launch-blocker concern.
- **My independent review**: Added P4 (Patricia) parallel with P5. Refined P7 deferral criterion to data-driven gate.

### Launch-blocker verification (Codex flag)

**Concern**: Can `conference_id NOT NULL` trip on the current happy path?

**Verified NO**:
- Node 4 Filter Meet Events (line 24): `if (!cd || cd.conferenceSolution?.key?.type !== 'hangoutsMeet' || !cd.conferenceId) return false;` — rejects events without conferenceId
- All 6 BQ Builder nodes (discovered/recording_fetched/exempt/drive_copied/ghl_matched/embedded) write `conference_id: src.conferenceId` from filter-guaranteed value
- WF-11b-Promote's Build Promoted Row uses `meta.meeting_cluster_id || meta.conferenceId || null` — `meeting_cluster_id` is set in Node 17 from `original.conferenceId` (Node 4 guaranteed)

**Conclusion**: Happy path is safe. Codex's concern applies only to future P7 error handler (which catches failures pre-Node-4, where conferenceId may not exist).

### Pre-Launch Principle (Codex)

> Only ship **low-risk, reversible changes** before April 20: runbooks, decision records, approved consent copy. **NO runtime-behavior changes** until real failure modes are observed.

### Revised Track A Plan

| Track | Item | Type | Owner | Effort | Runs parallel with |
|-------|------|------|-------|--------|-------------------|
| A1 | **P5** — Key rotation runbook | Doc-only, reversible | Claude Code | 45-60 min | A2-preflight, B1 (Patricia) |
| A2-preflight | **P6a** — OpenAI ZDR impact check + approval | Decision record | joshdelos@ | Variable (depends on OpenAI account inventory) | A1, B1 |
| A2-toggle | **P6b** — ZDR toggle + consent text update | Console + doc | joshdelos@ (once A2-preflight clears) | 30 min | Post-approval |
| A3 | **P7** — REFRAMED (see below) | Deferred + reframed | TBD | TBD | After April 20 gate |
| B1 | **P4** — Send Patricia Q&A reply | Slack message | joshdelos@ | 15 min (draft ready) | A1 |
| B2 | **P3** — Ramona Drive governance kickoff | Drive UI + docs | Ramona + joshdelos@ | 1-2 hours async | A1, B1 |
| C | Phase 2 plan draft | Doc-only | Claude Code | 1 hour | Any |

### P7 REFRAMED (per Codex)

**DO NOT build a brand-new n8n error workflow pre-launch.** For April 20:

**Step 1 (April 20 — manual monitoring)**:
- Use n8n Executions UI to monitor WF-11, WF-11b-Commands, WF-11b-Promote, WF-BQ-Audit-Insert for error status
- Cross-reference existing `BQ: Audit Write Failure Alert` Slack posts
- Existing audit trail (discovered, recording_fetched, drive_copied, ghl_matched, embedded, promoted) shows what DID land — gaps reveal what failed
- Document observed failure modes in a running log

**Step 2 (after 5+ real meetings OR first real failure)**:
- If failure modes align with hypothetical P7 coverage → implement durable failure capture (BQ-first, Slack-secondary)
- If failure modes are different (e.g., mostly partial-execution) → rewrite P7 scope to match observed reality
- Apply R1/R2/R3 verification discipline before build

**Step 3 (P7 build, if justified)**:
- Incorporate all 5 R12 gap fixes: recursion guard, PII sanitization, synthetic conference_id, Slack dedup, source allowlist
- Implement with subagent verification loops (caught 8 bugs this session)

**P7 gate criterion** (concrete, per my refinement):
> Defer P7 build until EITHER:
> - 5+ real meetings flow through WF-11 cleanly (zero `BQ: Audit Write Failure Alert` fires) AND a specific failure mode has been observed
> - OR a real failure occurs that the current audit trail can't diagnose

### Recommended Execution Order (parallel where possible)

**Hour 1 (immediate, parallel)**:
- Claude writes P5 runbook (45-60 min) → commit `docs/SingleBrain_PEM_Rotation_Runbook.md`
- joshdelos@ sends P4 Patricia reply (15 min, draft in `reports/tranquil-chasing-marshmallow.md`)
- joshdelos@ starts P6a OpenAI account inventory (async, variable time)

**Hour 2-3 (if P6a clears)**:
- P6b: enable ZDR + update consent text
- B2: Ramona Drive governance kickoff (async coordination)

**Post-April 20 (after 5+ real meetings)**:
- Assess observed failure modes → rewrite P7 scope if needed → build with R1/R2/R3
- Execute Phase 2 implementation (pending_classification + WF-12 classification)

### Items firmly DEFERRED (no action until their gate)

| Item | Gate |
|------|------|
| **P7** | Post-April-20 + 5+ clean meetings + observed failure mode |
| **Phase 2** | Post-April-20 + Phase 1 stable for 7+ days with real data |
| **WF-13 Gemini Notes** | Phase 2 stable |
| **WF-05 Drive Ingestion** | B2 (Ramona Drive governance) complete |
| **WF-14 Per-client folder auto-share** | Officer-to-client mapping source decision (Patricia + Josh) |

### Files to create/modify (Track A)

| File | Action | When |
|------|--------|------|
| `docs/SingleBrain_PEM_Rotation_Runbook.md` | CREATE | Hour 1 (A1) |
| `docs/SingleBrain_DWD_Scope_Audit.md` line 56 cross-ref | REFERENCE | In P5 |
| `docs/SingleBrain_FirstData_Validation_Runbook.md` line 217 cross-ref (D8 cache-clear) | REFERENCE | In P5 |
| `config/consent_text.*` or equivalent | MODIFY | Hour 2 (P6b after preflight clears) |
| `reports/tranquil-chasing-marshmallow.md` | NO CHANGE | Already drafted |
| `reports/memoized-herding-fern.md` | NO CHANGE | Already drafted |

### Verification (Track A deliverables)

**P5 acceptance**:
- Runbook covers all 4 affected workflow locations (WF-11 N2, WF-12 N6, WF-12 N13, WF-BQ-Audit-Insert Mint node)
- Includes D8 cache-clear step cross-referenced to validation runbook
- Steps are ordered and executable by ops staff without session context
- Smoke test validation step included

**P6a acceptance**:
- Impact check documents every API key on the OpenAI org
- Approval decision recorded with stakeholders + date
- Consent text updated to reference ZDR if enabled

**P7 gate acceptance (post-April-20)**:
- 5+ real meetings flowed cleanly OR specific failure observed
- Observed failure modes documented in running log
- Revised P7 scope matches observed reality

---

*Track A final plan — 2026-04-17 08:00 UTC. R12 + Codex + independent review consolidated. Launch-blocker verified NOT applicable to happy path. P7 REFRAMED per Codex (not just deferred). Pre-launch principle: reversible changes only until real failure modes observed.*

---

## Track A Progress — P5 Delivered (2026-04-17)

### What shipped

**`docs/SingleBrain_PEM_Rotation_Runbook.md`** — committed `676c5bc`. 257 lines. Doc-only. Zero runtime-behavior changes.

### Scope correction during authoring

Original plan's P5 acceptance criterion said "Runbook covers all 4 affected workflow locations (WF-11 N2, WF-12 N6, WF-12 N13, WF-BQ-Audit-Insert Mint node)". While writing, I verified via live `n8n_get_workflow` structure pulls and found **6 PEM-touching locations, not 4**:

| # | Workflow | Node | Discovered how |
|---|----------|------|----------------|
| 1 | WF-11 | `Node 2 - JWT + Setup` | Was assumed; confirmed by structure pull (actual name differs from the "Node 2 - Build DWD Token" label in plan) |
| 2 | WF-11 | `Node 8 - Build Items + Drive Token` | **Missed in original plan**. Name makes Drive-scoped DWD minting explicit; added to runbook |
| 3 | WF-12 | `Read State` (node2) | **Missed in original plan**. Per 2026-04-16 handoff line 64 ("P1 CRED-004 PEM migrated to \$vars (Nodes 6,13,2)"), Node 2 reads PEM chunks into execution scope for downstream reuse |
| 4 | WF-12 | `Build Per-User JWT` (node6) | Covered in plan. Signs DWD JWT per domain user for calendar sync |
| 5 | WF-12 | `Build Organizer JWT` (node13) | Covered in plan as "Build DWD Token (Drive)" — but ACTUAL role is Calendar PATCH impersonating organizer, not Drive. Fixed in runbook |
| 6 | WF-BQ-Audit-Insert | `Mint BQ Token + Prepare Body` | Covered in plan. No-`sub` SA-IAM JWT for BigQuery streaming (not DWD) |

**Takeaway**: the plan was drafted from memory + the handoff's summary table. Authoring against live workflow structure catches 2 missing locations + 1 misnamed node. Future runbooks: verify node names against `n8n_get_workflow mode=structure` before writing, not after.

### Updated Track A status

| Track | Item | Status |
|-------|------|--------|
| A1 | P5 — PEM Rotation Runbook | ✅ **DONE** (commit `676c5bc`) |
| A2-preflight | P6a — OpenAI ZDR inventory | Awaiting joshdelos@ (async) |
| A2-toggle | P6b — ZDR toggle + consent text | Blocked on A2-preflight |
| A3 | P7 — reframed as manual monitoring | Deferred to post-April-20 |
| B1 | P4 — Patricia Q&A reply | Awaiting joshdelos@ send (draft in `reports/tranquil-chasing-marshmallow.md`) |
| B2 | P3 — Ramona Drive governance kickoff | Awaiting joshdelos@ + Ramona coordination |
| C | Phase 2 plan draft | Not started (deprioritized per R4 — gate on real data) |

### Next immediately-actionable work for Claude

None until external coordination completes (P6a inventory / P4 Patricia send / P3 Ramona outreach are Josh-side; Phase 2 plan is gated on real data). If the user wants further parallel work, options:

1. **Write Phase 2 plan draft** — doc-only, reversible, can be written now and reviewed pre-April-20
2. **Update `docs/SingleBrain_DWD_Scope_Audit.md`** — the audit references WF-12 node code that may have shifted post P1 CRED-004 migration; verify scope list still matches
3. **Expand the rotation log table in the new runbook** with an initial entry once the CURRENT key's fingerprint is known (requires joshdelos@ to pull GCP IAM metadata)

---

*Track A P5 DONE — 2026-04-17. Plan scope corrected from 4 → 6 PEM locations during authoring. Runbook committed as `676c5bc`.*

---

## Parallel Development Plan — Code Work in Flight Alongside Real-Data Monitoring (2026-04-17)

### Context

Phase 1 BQ audit trail is production-stable. Track A's P5 runbook is shipped. The remaining Track A items (P4, P6a, P3) are Josh-side coordination work, not engineering. The user asked: **what can Claude code/develop in parallel while the system waits for the April 20 D1 cutoff and then gets monitored for real-meeting behavior?**

**Constraint** (Codex pre-launch rule, accepted 2026-04-17 08:00 UTC): Only ship low-risk, reversible changes before April 20. No runtime-behavior changes on live workflows (WF-11, WF-11b-*, WF-12, WF-BQ-Audit-Insert) until real failure modes are observed.

**Therefore**: pre-April-20 work is doc-only or scratch-plan-file work. Post-April-20 work unlocks additive-only workflow changes (new nodes, no existing-node edits) as Phase 1 proves out, then full Phase 2 after 7+ clean days.

### Inventory — what was surveyed (Phase 1 of plan mode)

Three Explore agents surveyed `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_Task_Board.md`, all `reports/*.md`, all `docs/SingleBrain_WF*` specs, and the active `config/` + `tips/` directories. Full ground-truth-verified findings:

| Candidate | State | Pre-launch safe? |
|-----------|-------|-----------------|
| `tips/n8n-executeworkflow-api-quirks.md` exists with 9 entries dated 2026-04-16 | Missing 5+ tips from this session's 8 bugs (2026-04-17) | ✅ Safe (doc-only) |
| `docs/SingleBrain_BigQuery_Schema_Step17.md` | Already includes `recording_file_id` column (line 90) | N/A — already done |
| `config/privilege_carve_out.json` | Exists as empty skeleton; needs joshdelos@ legal/HR list population | ❌ Needs stakeholder input, not Claude code |
| Phase 2 plan (`pending_classification` + `calendarEventId` propagation) | Spec in this file's v1.5.3 appendix; no standalone plan file yet | ✅ Safe (plan-draft-only) |
| WF-13 Gemini Notes ingestion | Spec in `reports/scalable-herding-treehouse.md` lines 551-576; no dedicated plan file | ✅ Safe (plan-draft-only) |
| WF-14 Per-client folder auto-share | Mentioned in `reports/tranquil-chasing-marshmallow.md` as Patricia Q8 answer; no plan file yet | ✅ Safe (plan-draft-only) |
| WF-09 Gmail / WF-10 Notion ingestion | Spec-ready per Implementation Plan Phase 2; new ingestion surfaces | ⚠️ Defer — attention budget on April 20 launch |
| WF-08 silence detector + subscription health | Enhancement adds 5-8 nodes to live workflow | ❌ Violates pre-launch rule |
| Env-var hygiene (replace hardcoded `#single-brain-ops-alerts`) | Edits to 3 live nodes across WF-11, WF-11b-Promote | ❌ Violates pre-launch rule |

### Recommended approach — 3 phases timed against the launch window

#### **Phase A (today → 2026-04-19) — Doc-only, pre-launch-safe**

**A1. Augment `tips/n8n-executeworkflow-api-quirks.md`** with 2026-04-17 session learnings. Five new tips to add:

1. **Slack webhook signature verification with rawBody** — n8n webhook parses URL-encoded body before the Code node sees `$json`; `JSON.stringify($json)` ≠ raw body, so HMAC always fails. Enable `rawBody: true` on the webhook and read `$binary.data.data` (base64-decoded).
2. **Validate + Route JSON rebuild pattern** — when a Code node rebuilds `$json` with explicit fields `{ recordId, decision }`, ALL other input fields are silently dropped. If downstream nodes read additional fields (e.g., `category`), they must be explicitly preserved.
3. **Execute Workflow Trigger `workflowInputs.values` filter** — at typeVersion 1.1+, the trigger silently strips any input field not declared in `workflowInputs.values`. A field passing through the EW call will reach the trigger as `undefined`. This is distinct from Tip #1 (which is about creating EW call nodes via MCP); add it as a separate "caller contract vs callee contract" tip.
4. **IIFE corruption in httpRequest `jsonBody`** — n8n's expression engine is fragile with `(() => { ... })()` patterns inside `jsonBody`. API round-trips (PUT via REST) can corrupt complex expressions. Use a Code v2 node upstream + simple `{{ JSON.stringify($json) }}` in jsonBody.
5. **Is-Skipped IF pattern for blocked-path preservation** — when a Router node returns `{ skipped: true, status: 'blocked_...' }`, a single `Promote or Reject?` IF will conflate blocked-promote with actual-reject and delete records. Add an `Is Skipped?` IF upstream that routes skipped items to a non-destructive terminal node.

**Effort**: 45-60 min. Zero risk. Appends to existing file.

**A2. Draft Phase 2 plan file** at `reports/<random-word-1>-<random-word-2>-<random-word-3>.md`. This is the `pending_classification` + `calendarEventId` propagation plan, currently embedded as an appendix in v1.5.3 of THIS file. Extracting it to its own plan file lets it have its own review/approval lifecycle. Contents:
- The 4 existing-node edits (Node 4, 6, 8, 12) to propagate `calendarEventId` through the pipeline
- The 3 new nodes (IF `Has sb_category?`, BQ Builder for pending, EW insert)
- The decomposition into Phase 2a (additive-only — Item 7 pending writes, 3 new nodes, no edits) and Phase 2b (full propagation, 4 existing-node edits)
- The R1/R2/R3 verification plan
- Gate criteria (7+ days clean Phase 1 data; at least 1 real meeting with `sb_category=null` observed)

**Effort**: 60-90 min. Zero risk (file creation only).

**A3. Draft WF-13 Gemini Notes plan file** at `reports/<random-word>.md`. Spec lives in `reports/scalable-herding-treehouse.md` (lines 551-576). Extract to a dedicated build plan:
- Trigger: Pub/Sub (mirror WF-11 dual-trigger M4 pattern) + schedule fallback
- Source: Google Gemini "smart notes" per meeting
- Output: Pinecone vectors with `meeting_cluster_id` linkage to WF-11 recordings (same conference_id bridge)
- Ledger: reuse `conference_ledger` table with a new `status = 'notes_ingested'` or a sibling `gemini_notes_ledger` table — decide in the plan
- Gate: Phase 1 Pub/Sub pattern must prove stable first

**Effort**: 60-90 min. Zero risk.

#### **Phase B (2026-04-20 → 2026-04-24) — Monitoring + first additive-only execution**

**B1. Real-data monitoring** per [docs/SingleBrain_FirstData_Validation_Runbook.md](../docs/SingleBrain_FirstData_Validation_Runbook.md). Not Claude's code work — this is Josh watching Slack + running BQ queries as meetings flow. Claude assists on demand.

**B2. After 3+ clean meetings flow**: execute **Phase 2a only** — the additive-only `pending_classification` Item 7 writes. This is:
- Add `BQ: Has sb_category?` IF node downstream of Node 17 (inserting into an existing edge)
- Add `BQ: Build Pending Row` Code node on the IF's false branch
- Add `BQ: Insert Pending (EW)` on the branch
- Skip the `calendarEventId` propagation — for now, fall back to NULL or a synthesized value in the pending row; observe whether real meetings actually need the eventId during the retry sweep

**Risk note**: B2 DOES touch a live workflow (WF-11) but is strictly additive — no existing-node edits. The `Has sb_category?` IF inserts INTO an existing edge (Node 17 → Node 18) which is the only "touch" to an existing connection; can be done via `addConnection` + `removeConnection` in one atomic call. Pre-launch principle applies here as "reversible" — the added nodes can be removed atomically if they misbehave.

**Effort**: 30-45 min implementation + 15 min smoke test. Subagent verification required (R1 pre-apply) per `docs/SingleBrain_SOP_Deviations.md` verification discipline.

#### **Phase C (2026-04-25+) — Full Phase 2 + WF-13 + security debt**

**C1. Phase 2b** — the 4 existing-node `calendarEventId` propagation edits (Node 4, 6, 8, 12). Only if B2's real data shows the eventId is actually needed (i.e., retry sweep has an actionable use for it). If not, Phase 2a alone is sufficient and we save 4 node edits.

**C2. WF-12 title-based auto-classification** — enhancement per Plan v7 item C2 (already designed). Adds ~5-8 nodes to WF-12. Post-Phase-2 to ensure classification lifecycle is proven first.

**C3. WF-13 Gemini Notes execution** — execute the plan drafted in A3, pending Pub/Sub pattern validation.

**C4. Security debt resolution** — per Codex REFRAMED, P7 (error handler) is now data-driven: only build once specific failure modes are observed post-April-20. P6 (OpenAI ZDR consent) and the rotation log table entry in the P5 runbook — these can be coordinated with Josh.

### Files to create/modify

| File | Action | Phase |
|------|--------|-------|
| `tips/n8n-executeworkflow-api-quirks.md` | APPEND 5 new tips (entries #10-14) | A1 |
| `reports/<new-plan-file-1>.md` | CREATE — Phase 2 plan (pending_classification + calendarEventId) | A2 |
| `reports/<new-plan-file-2>.md` | CREATE — WF-13 Gemini Notes build plan | A3 |
| `reports/indexed-spinning-steele.md` | NO MORE EDITS — this file is frozen per v7 closeout (Track A is the only extension permitted) | — |
| WF-11 (`IVkTrwmXcpuGDu6J`) | ADD 3 nodes + 1 edge insertion (Phase 2a) — POST-APRIL-20 ONLY | B2 |
| WF-11, Node 4/6/8/12 | EDIT for calendarEventId — POST-APRIL-27 ONLY | C1 |
| WF-12 | ADD 5-8 nodes for auto-classification — POST-APRIL-27 | C2 |

### Reuse inventory

| Reuse | Source | For |
|-------|--------|-----|
| Existing tip file structure (9 entries, heading format, code block style) | `tips/n8n-executeworkflow-api-quirks.md` | A1 |
| Phase 2 spec (node counts, verification ordering, payload shapes) | This file v1.5.3 appendix | A2 |
| WF-11 dual-trigger pattern (Schedule + Pub/Sub) | `reports/scalable-herding-treehouse.md` lines 551-576 | A3 |
| Subagent verification discipline (R1 pre-apply) | `e:/The Single Brain/.claude/skills/Subagent Verification/SKILL.md` | B2 verification gate |
| BQ Builder/EW pattern (R3-5 `_noEvents` guard, R3-8 `_original` throw) | WF-11 `BQ: Build discovered Row` + existing Phase 1 builders | B2 new node construction |

### Verification

**Phase A verification** (doc-only):
- A1: read the 5 appended tips and mentally walk through whether each is reproducible from the narrative alone (no codebase context needed). If any tip requires reading n8n node definitions to understand, it's too terse.
- A2: compare new plan file against existing v1.5.3 Phase 2 appendix — the standalone plan must cover 100% of the appendix's content, add the phase-split (2a vs 2b), and add the verification gate criteria.
- A3: compare new WF-13 plan against scalable-herding-treehouse lines 551-576 — must cover 100% of that spec, plus the `meeting_cluster_id` bridging decision and the ledger-table decision.

**Phase B verification** (live-data execution):
- B2: R1 subagent verification on the 3 new nodes + 1 edge change BEFORE apply. Then test: fire a synthetic meeting with `sb_category=null`; expect 1 row in `pending_classification`, 0 rows for `embedded` status in `conference_ledger`, no Pinecone write.
- After 3 real meetings flow with the new nodes: query `pending_classification` for row count, validate `retry_at` is 15 min post `queued_at`, validate `calendar_event_id` is NULL or synthesized (as decided in A2's plan).

**Phase C verification**: per each individual plan file (C1, C2, C3 each run their own R1/R2/R3).

### Default priority ordering (user can redirect)

Execution sequence for Phase A, ranked by continuity with current work + pre-launch value:

1. **A1 — Augment `tips/n8n-executeworkflow-api-quirks.md`** (45-60 min) — highest leverage per minute. Captures 5 reusable tips from this session's 8 bug fixes before they fade from session context. Zero risk.
2. **A2 — Phase 2 plan file** (60-90 min) — direct continuation of Phase 1. Crystallizes the deferred work so Post-April-20 execution starts from a vetted plan, not a memory-drift reconstruction.
3. **A3 — WF-13 Gemini Notes plan file** (60-90 min) — opens the next ingestion surface. Lower urgency than A2 but parallel-safe.
4. **A4 (optional) — WF-14 per-client folder plan file** (60-90 min) — aligned with Patricia Q8 input; draft only if time permits before Josh needs Claude's attention for real-data monitoring.

If attention budget is limited, A1 alone is the minimum viable Phase A (preserves session learnings). A1+A2 is the recommended depth. A1+A2+A3 is the stretch goal. A1+A2+A3+A4 is the comprehensive prep if there's still time before April 20.

### What "done" looks like for this plan

- **Phase A done** when: tips file has 14 entries (was 9); Phase 2 standalone plan file exists; WF-13 plan file exists; (optionally) WF-14 plan file exists
- **Phase B done** when: 3+ real meetings flowed post-April-20 with zero alerts; `pending_classification` table has 0 rows (if no null sb_category meetings) OR has rows with expected shape (if any); R1 verification passed on B2 changes
- **Phase C**: tracked in its own per-item plans, not this file

### Out of scope

- `config/privilege_carve_out.json` population — requires joshdelos@ legal/HR input; Claude cannot generate
- WF-09 Gmail / WF-10 Notion builds — defer to attention budget post-April-20
- `docs/SingleBrain_BigQuery_Schema_Step17.md` sync — already contains `recording_file_id` column (line 90), no update needed
- Live workflow edits pre-April-20 (env-var hygiene, WF-08 enhancements) — Codex rule
- P7 error handler implementation — data-gated per Codex REFRAMED

---

*Parallel Development Plan drafted 2026-04-17. Three-phase timeline: A (doc-only, pre-launch) → B (monitoring + first additive) → C (full Phase 2 + WF-13 + security debt). Awaiting user approval + clarification on A2/A3/A4 priority before execution.*

---

## Parallel Development Plan — Co-Validate Revision (2026-04-18)

Ran `/co-validate` on the plan above. Both my independent review and Codex's review identified overlapping critical issues; Codex found one I missed. Combined result: **plan significantly reduced in scope**. Below is the co-validate table, followed by the revised v2 plan.

### Co-validate findings table

| # | Source | Finding | Decision |
|---|--------|---------|----------|
| C1 | **Codex (critical, I missed)** | **Phase 2a topology error**: proposed inserting `Has sb_category?` IF on `Node 17 → Node 18` edge, but that's POST-embedding. The original design ([this file](#d5--pending_classification-write-happens-pre-embedding-not-post) lines 240-252) explicitly branches PRE-embedding so quarantined meetings don't waste OpenAI calls. Placing IF post-embedding both violates the design and defeats the cost-saving rationale. | **ACCEPT** — Phase 2a cannot ship as designed |
| C2 | Both | **Phase 2a schema violation**: `pending_classification.calendar_event_id` is NOT NULL ([schema doc line 138](../docs/SingleBrain_BigQuery_Schema_Step17.md)). Partial implementation without `calendarEventId` propagation cannot write to the table. Synthesized IDs break the retry-sweep contract. | **ACCEPT** — kills Phase 2a independently |
| C3 | Both | **Replace "3+ clean meetings" gate with FirstData runbook completion**: the validation runbook at `docs/SingleBrain_FirstData_Validation_Runbook.md:273` already defines what "clean" means (latest-state queries, promote path, alert-free behavior, latency, token cache). Invented counts skip critical checks. | **ACCEPT** — reuse existing runbook as gate |
| C4 | Both | **A2/A3/A4 as new report files are repo entropy, not leverage**: `reports/greedy-knitting-lynx.md:12` already flags handoff/plan sprawl. Prefer updating existing sources of truth (task board, validation runbook, decision log) over spawning new plan files. | **ACCEPT** — don't create A2/A3/A4 as new files |
| C5 | Both | **Tips categorization concern**: only 1-2 of 5 proposed tips are truly executeWorkflow/MCP-specific; the rest are n8n runtime/data-shape/control-flow. Current file dilutes if all 5 are appended. | **ACCEPT** — split target: 1-2 into existing file, 3-4 into new `tips/n8n-runtime-dataflow.md` |
| C6 | Codex | **Drop WF-13 and WF-14 planning from this launch window**: WF-13 is documented as speculative ([GCP Quota Audit line 147](../docs/SingleBrain_GCP_Quota_Audit.md)). Both plans will churn once real-data ingestion pain is observed. | **ACCEPT** — drop A3/A4 entirely from Phase A |
| C7 | Codex | **Pre-launch work shape**: one operability/docs sweep — capture session's 8 bug-fix learnings + tighten April 20 runbook/triage docs + record Phase 2 prerequisites in the task board. After runbook completes, choose P6 (failed-path coverage) OR full Phase 2 as ONE atomic change. No Phase 2a. | **ACCEPT** — structural reframe of the whole plan |
| M1 | Me | **Read-only data-validation helper script**: propose Claude writes a Python/SQL script Josh runs on April 20 to one-page-summarize BQ row counts, Pinecone state, WF-11 latency | **OVERRIDE** — the FirstData validation runbook already contains the SQL queries; a separate script duplicates. Enhancement belongs IN the runbook, not alongside it |
| M2 | Me | **Monitoring-support playbook for Claude** (what queries to run when failure X fires) | **ACCEPT as enhancement to runbook** — fold into A2 below |
| M3 | Me | **Frozen file directive violated** (indexed-spinning-steele closure says do not extend) | **OVERRIDE explicitly** — this co-validate revision is the legitimate extension to capture the review outcome. Future plans create new files per C4 |

### Revised Phase A (v2) — one operability/docs sweep only

Three deliverables, all updates to existing sources of truth. No new plan files.

**A1 (revised) — Capture the 8 bug-fix learnings across TWO tips files**

- **Append to `tips/n8n-executeworkflow-api-quirks.md`**: Tip #10 (Execute Workflow Trigger `workflowInputs.values` filter) — this is truly MCP/trigger-node-specific, matches the file's scope.
- **Create `tips/n8n-runtime-dataflow.md`** (new file, but a canonical runtime-quirks ledger, not a one-off plan). Initial entries:
  1. Slack webhook signature verification with `rawBody` + `$binary.data.data`
  2. Validate+Route field-loss pattern (explicit JSON rebuild silently drops unnamed fields)
  3. IIFE corruption in httpRequest `jsonBody` — use Code v2 upstream
  4. `Is Skipped?` IF pattern for blocked-path preservation
  5. Cross-node reference expressions when `$json` is rebuilt

Creating one new file here is defensible because it's a new *category* of canonical knowledge (not a one-shot plan). The existing executeWorkflow tips file self-scopes to build-time MCP quirks; this one scopes to runtime behavior. Two coherent files beats one diluted file.

**Effort**: 45-60 min.

**A2 (revised) — Tighten `docs/SingleBrain_FirstData_Validation_Runbook.md` with triage additions**

- For each Red-alert condition ([runbook lines 214-219](../docs/SingleBrain_FirstData_Validation_Runbook.md)), add a "Triage actions" sub-section: which BQ queries to run, which n8n executions to inspect, which Slack channel signals to cross-check, when to escalate and to whom.
- Add a "Monitoring support playbook" section: what Claude does when asked "check the system" during monitoring (concrete query list, summary format).
- Add a post-monitoring checkpoint: after April 20's meetings flow, explicit sign-off questions ("did the promote path fire?", "are all 6 status transitions represented in BQ?", "is the D8 token cache warm?").

**Effort**: 45-60 min.

**A3 (revised) — Record Phase 2 prerequisites in `docs/SingleBrain_Task_Board.md`**

- Add a "Phase 2 atomic change readiness" section listing the 4 existing-node edits (Node 4, 6, 8, 12) for calendarEventId propagation, the 3 new nodes for pending_classification, the IF pre-embedding branch point, and verification rounds required.
- Note explicitly: "Phase 2 ships as ONE atomic change or not at all — no 2a/2b split."
- Reference the existing Phase 2 spec location (this file's v1.5.3 appendix).
- Cross-reference the FirstData runbook as the gate.

**Effort**: 20-30 min.

**Phase A total**: 110-150 min. Delivers three concrete artifacts with non-overlapping signal.

### Revised Phase B (v2) — monitor only

No code changes, no node additions, no workflow edits. B1 runs the FirstData validation runbook end-to-end across however many real meetings flow post-April-20. **Phase B "done" = runbook complete, not a meeting count.**

### Revised Phase C (v2) — pick ONE atomic change after Phase B

Per Codex: after runbook completion, choose ONE:

- **Option C1 — Full Phase 2** (pending_classification + calendarEventId propagation + IF pre-embedding): 4 existing-node edits + 6 new nodes + 1 IF + verification gauntlet. Atomic. Ships the intended G3 fail-closed reclassification cycle.
- **Option C2 — P6: WF-Error-Handler for failed status coverage**: separate workflow that catches execution-level errors and writes `failed` rows to conference_ledger. Atomic. Closes the audit-trail gap for error-path meetings.

**Decision criterion**: whichever matches the failure modes observed in Phase B. If real meetings flow cleanly and G3's retry queue is the visible gap → C1. If failures are observed and the ledger can't diagnose them → C2.

### Revised files to create/modify

| File | Action | Phase |
|------|--------|-------|
| `tips/n8n-executeworkflow-api-quirks.md` | APPEND 1 tip (Execute Workflow Trigger workflowInputs.values filter) | A1 |
| `tips/n8n-runtime-dataflow.md` | CREATE (new canonical knowledge category; 5 initial runtime tips) | A1 |
| `docs/SingleBrain_FirstData_Validation_Runbook.md` | MODIFY (triage additions + monitoring playbook + post-monitoring checkpoint) | A2 |
| `docs/SingleBrain_Task_Board.md` | MODIFY (Phase 2 atomic readiness section) | A3 |
| **No new `reports/*.md` files** | — | C4 honored |
| `reports/indexed-spinning-steele.md` | THIS co-validate revision is the final edit to this file | — |

### Revised verification

- A1 verification: each tip must be reproducible from the narrative alone (no codebase context needed). Cross-file linking: the new runtime file should point to the executeWorkflow file and vice versa for complete n8n-debugging coverage.
- A2 verification: someone unfamiliar with this session should be able to run the monitoring checklist on April 20 without asking questions — the runbook is self-contained.
- A3 verification: the task board's Phase 2 readiness section should list prerequisites precisely enough that when Phase B completes, Phase C1 or C2 can begin without re-reading 2000-line plan files.

### Revised out of scope (final)

- Phase 2a (any partial pending_classification implementation) — technically non-viable per C1 + C2
- WF-13 Gemini Notes plan — defer until Phase 2 stable + real ingestion pain observed (C6)
- WF-14 Per-client folders plan — defer until Ramona's folder structure decisions land
- New `reports/<random-word>.md` files for Phase 2 / WF-13 / WF-14 — repo entropy (C4)
- A read-only validation helper script separate from the runbook — duplication (M1 overridden)
- Live workflow edits pre-April-20 — Codex pre-launch rule (unchanged)
- `config/privilege_carve_out.json` population — stakeholder input (unchanged)

### Summary of consolidated changes vs. v1 plan

| v1 element | v2 outcome |
|------------|-----------|
| A1: 5-tip augmentation to one file | A1: split across two files for coherence |
| A2: draft Phase 2 plan in new report file | A2: tighten FirstData runbook instead |
| A3: draft WF-13 plan in new report file | A3: record Phase 2 prerequisites in task board; drop WF-13 entirely |
| A4 (optional): draft WF-14 plan | Dropped entirely |
| B2: Phase 2a additive-only execution | Dropped — technically non-viable |
| C1: Phase 2b full | Promoted to Phase C (one atomic change) |
| "3+ clean meetings" gate | Replaced with "FirstData runbook complete" |
| Extending this file | Accepted as explicit co-validate revision; future plans get new files |

---

*Parallel Development Plan v2 — 2026-04-18. Co-validate applied: 7 issues accepted (Codex + mine), 1 overridden (M1 with rationale). Phase A focuses on one operability/docs sweep (tips + runbook + task board). No Phase 2a. Phase C picks ONE atomic change (full Phase 2 OR P6) based on Phase B observations.*
