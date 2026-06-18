# Single Brain — Session Handoff (2026-04-16)

**From**: Claude Code session (Opus 4.6, ~7 hours of continuous work on plan `indexed-spinning-steele`)
**To**: Any new Claude Code session OR Single Brain project lead
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (unchanged from 2026-04-15)

---

## How to Use This Document

Supersedes `docs/SingleBrain_Handoff_2026_04_15.md` for everything touched today. Read-order for resuming:
1. This document (current state + Phase 1 live, Phase 2 deferred)
2. `reports/indexed-spinning-steele.md` — authoritative plan, v1.5.3 appendix at bottom
3. `active/verification/verification_report.md` — R1, R2, R3 verification rounds preserved
4. `docs/SingleBrain_SOP_Deviations.md` — Node 18b #ops-alerts deviation formally logged

---

## One-Line Summary

**BigQuery audit trail is now LIVE in WF-11 production** (Phase 1: 6 conference_ledger status transitions + `promoted` row via WF-11b-Promote). Real audit rows will start landing when the first eligible meeting flows post-2026-04-20 D1 cutoff. `pending_classification` (G3 retry queue) deferred to Phase 2 after R3 verification caught the `calendarEventId` propagation gap that would have required 4 existing-node edits.

---

## What Happened This Session (2026-04-16)

### Major Accomplishments

| # | What | Status |
|---|------|--------|
| 1 | Diagnosed and confirmed yesterday's BigQuery 403 PERMISSION_DENIED as sandbox-tier restriction, not IAM | Diagnosed |
| 2 | IAM grant: patricia@ granted joshdelos@ Project Owner on `high-bee-492616-f4` | Done |
| 3 | Billing linked → project upgraded from BQ sandbox to BQ standard tier | Live |
| 4 | `WF-BQ-Audit-Insert` hardened via R1 (4 subworkflow fixes: D8 token cache, saveData=none, tightened validation, retry=5s) and re-smoked green (2387 ms cold → 732 ms warm, 3.3× speedup confirms D8 staticData cache persistence) | Active |
| 5 | Plan `indexed-spinning-steele` evolved through v1.5 → v1.5.1 → v1.5.2 → v1.5.3 over 3 verification rounds | Final |
| 6 | Schema ALTER executed via n8n SA-based helper: `recording_file_id STRING NULLABLE` added to `conference_ledger` (20 fields now) | Live |
| 7 | SOP Deviations register created: `docs/SingleBrain_SOP_Deviations.md` — Deviation #1 formally logs Node 18b's `#ops-alerts` authorized override | Committed (pending) |
| 8 | R3 opus subagent verification caught 2 critical bugs pre-apply; resolved via Phase 1/Phase 2 scope split | Fixed |
| 9 | **WF-11 Phase 1 modification APPLIED**: 13 new nodes, 18 new edges, zero existing-node edits | Live |
| 10 | **WF-11b-Promote modification APPLIED**: 4 new nodes including `Return Promote Result` passthrough preserving caller contract | Live |
| 11 | **Phase 1 C4 monitoring gate PASSED**: 20+ post-mod executions all `success` (02:30-06:00 UTC), zero Slack alerts, `BQ: Build discovered Row` confirmed executing with `_noEvents` guard correctly returning empty (execution 13350 preview: 8 nodes incl. Builder, EW never fired) | **PASS** |

### Review Passes This Session (3 total)

| Pass | Method | Key Findings |
|------|--------|-------------|
| R1 | Opus Subagent Verification (on subworkflow) | 12 issues: 1 critical insertId collision + 4 major (bqToken persistence, validation gap, silent continueOnFail, 6× token mints) → all fixed in subworkflow hardening |
| R2 | Codex Co-Validate + self-review (on plan) | 5 Codex + 1 self (M1): schema grain mismatch (→ D9 schema column add), pending-as-event-log, promoted placement, fail-closed rollout, test consistency, IF expression path |
| R3 | Opus Subagent Verification (on planned WF-11 mod, pre-apply) | 2 critical + 4 major: calendarEventId propagation gap (→ Phase 2 defer), exempt data-shape mismatch (→ conference-level recategorization), noEvents-guard Slack spam, PII leak risk in alert, embedded defensive, drive_copied copyFailed guard |

Each round caught categorically different issue classes. R3 specifically drove the Phase 1/Phase 2 split that reduced blast radius from ~43 operations with 4 existing-node edits to ~31 operations with zero existing-node edits.

---

## What's LIVE in n8n Right Now

| Workflow | ID | Nodes (pre→post) | Cycle | Status |
|----------|----|-----------------|-------|--------|
| **WF-11** Meet Recording Sync | `IVkTrwmXcpuGDu6J` | 28 → 41 → **42** (+Node 18a Slack fix, 2026-04-17) | 30 min | ACTIVE |
| **WF-11b-Commands** PM Approve/Reject | `NfLSIdqasBabiPWx` | 8 | Webhook | ACTIVE (unchanged) |
| **WF-11b-Promote** Promotion Routine | `90AxnfJckVb1X2Z1` | 11 → 15 → **17** (+Is Skipped? + Blocked Result, 2026-04-17) | Subworkflow | ACTIVE |
| **WF-BQ-Audit-Insert** | `bRGv8KZdBkSccllp` | **4** (new shared subworkflow, R1-hardened) | Subworkflow | ACTIVE |
| **WF-12** Calendar Event Watcher | `DSp9WdWAKhxAL3gM` | 19 | 3 min | ACTIVE — **P1 CRED-004 PEM migrated to $vars (Nodes 6,13,2) + P2 F6 regex fix (Node 9)** applied 2026-04-16 |
| **WF-07, WF-01, WF-04** | (unchanged from 2026-04-15) | (unchanged) | 30 min | ACTIVE |

### WF-11 Phase 1 new nodes (13)

| Node | Type | Trigger (source fanout) | Purpose |
|------|------|-------------------------|---------|
| BQ: Build discovered Row | Code v2 | Node 4 fanout | Per-conference `discovered` row; `_noEvents` guard returns `[]` on empty polls |
| BQ: Insert discovered (EW) | executeWorkflow v1.2 | Builder output | calls `WF-BQ-Audit-Insert`; `onError: continueErrorOutput` → shared alert |
| BQ: Build recording_fetched Row | Code v2 | Node 7 (true) fanout | Per-conference `recording_fetched` row |
| BQ: Insert recording_fetched (EW) | executeWorkflow v1.2 | Builder | — |
| BQ: Build exempt Row | Code v2 | Node 8b (true) fanout | Per-CONFERENCE `exempt` row (R3-2 fix: skip item has no per-recording context) |
| BQ: Insert exempt (EW) | executeWorkflow v1.2 | Builder | — |
| BQ: Build drive_copied Row | Code v2 | Node 10a fanout | Per-recording `drive_copied` row; `copyFailed` guard returns `[]` (R3-15) |
| BQ: Insert drive_copied (EW) | executeWorkflow v1.2 | Builder | — |
| BQ: Build ghl_matched Row | Code v2 | Node 13a fanout | Per-recording `ghl_matched` row |
| BQ: Insert ghl_matched (EW) | executeWorkflow v1.2 | Builder | — |
| BQ: Build embedded Row | Code v2 | Node 17 fanout | Per-recording `embedded` row; explicit throw if `_original` missing (R3-8) |
| BQ: Insert embedded (EW) | executeWorkflow v1.2 | Builder | — |
| BQ: Audit Write Failure Alert | httpRequest v4.2 | All 6 EW error outputs | Posts narrowed-PII alert to `#ops-alerts` on any audit write failure |

### WF-11b-Promote Phase 1 new nodes (4)

| Node | Type | Purpose |
|------|------|---------|
| BQ: Build Promoted Row | Code v2 | Builds ledger row with `status='promoted'`, `source_workflow='WF-11b-Promote'`, `pinecone_namespace='caio-engagements'`. Reaches back to `$('Record Exists + Route').item.json.metadata` for meeting metadata. |
| BQ: Insert Promoted (EW) | executeWorkflow v1.2 | `onError: continueErrorOutput`; main → Return Promote Result, error → local alert |
| BQ: Audit Write Failure Alert (local) | httpRequest v4.2 | Local Slack alert (can't cross-workflow) |
| Return Promote Result | Code v2 | Passthrough terminal returning `$('Promote Result').item.json` to preserve WF-11b-Commands caller contract |

### BigQuery State

| Table | Dataset | Schema changes | Data state |
|-------|---------|----------------|------------|
| `conference_ledger` | `single_brain_audit` | **+1 column added 2026-04-16**: `recording_file_id STRING NULLABLE` at ordinal 20 (20 fields total now) | Empty; will populate on first post-April-20 meeting |
| `pending_classification` | `single_brain_audit` | (unchanged) | Empty; will populate once Phase 2 lands |
| `query_audit` | `single_brain_audit` | (unchanged) | 1 smoke-test row (`query_id: smoke-test-postfix-*`) expiring via 90-day TTL |

Service account `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com` has `BigQuery Data Editor` on the dataset.

---

## Architecture Decisions Locked In (v1.5.3)

| ID | Decision | Source |
|----|----------|--------|
| D1 | Auth: SA-IAM JWT with no `sub` claim for BigQuery (not DWD) | 2026-04-16 session start |
| D2 | Append-only rows for `conference_ledger`; latest-per-conference-per-recording wins on read | Plan v1.0 |
| D3 | Status transitions mapped to nodes. **`embedded` is after Node 17, NOT Node 16** (receiving-code-review skill). **`exempt` is CONFERENCE-level, NOT per-recording** (R3-2). | Plan v1.5.1 + v1.5.3 |
| D4 | Shared subworkflow `WF-BQ-Audit-Insert` for all BQ writes (avoids copy-paste drift) | Plan v1.0 |
| D5 | `pending_classification` writes pre-embedding, not post | Plan v1.0 (deferred to Phase 2) |
| D6 | `insertId`: unified pattern `${conf}:${recording_file_id\|\|'conf'}:${status}:${exec}` | Plan v1.5.2 |
| D7 | Streaming insert ignores DEFAULTs; every NOT NULL timestamp must be explicit in payload | 2026-04-16 post-upgrade smoke |
| D8 | Subworkflow staticData token cache (5-min expiry buffer); cross-execution, cross-invocation reuse | 2026-04-16 R1 |
| D9 | **New column `recording_file_id STRING NULLABLE`** on `conference_ledger`; NULL for conference-level rows, `src.fileId` for recording-level | 2026-04-16 R2/R3 |

---

## Phase 2 (Deferred Scope) — for a separate future plan

Build when Phase 1 has been running cleanly for at least a week and produced real ledger rows from eligible post-April-20 meetings:

1. Propagate `calendarEventId` (= calendar event's iCal ID, needed as `calendar_event_id NOT NULL` in `pending_classification`) through 4 existing WF-11 nodes:
   - Node 4 `Filter Meet Events`: add `calendarEventId: event.id` to emit
   - Node 6 `Get Recordings`: extract and preserve `calendarEventId` in return
   - Node 8 `Build Items + Drive Token`: add `calendarEventId` to per-recording map
   - Node 12 `Aggregate GHL Match`: add `calendarEventId` to both matched/unmatched branches
2. Add `BQ: Has sb_category?` IF node between (Node 13a, Node 15) and Node 17.
   - True output → Node 17 (continue embedding)
   - False output → `BQ: Build Pending Row` → `BQ: Insert Pending (EW)` → terminate
3. Rewire Node 13a → Node 16 and Node 15 → Node 16 to go through the IF.
4. Estimated: 6 new nodes, 4 existing-node edits, ~15 operations. Separate atomic update.

**Regression posture for Phase 1 without Phase 2**: meetings missing `sb_category` flow through embedding with `sensitivity=null` — matches pre-mod behavior, not a regression.

Phase 2 is effectively the "G3 fail-closed retry queue" half of the original plan. It's not compliance-critical; current `sensitivity=null` is safer than nothing for a meeting that's still in `caio-pending-review` awaiting PM review.

---

## Credential State

(unchanged from 2026-04-15 except where noted)

| Credential | Location | Notes |
|-----------|----------|-------|
| PEM (SA private key) | `$vars.SA_PEM_B64_1/2/3` (n8n Variables, base64) | Unchanged. Reused by WF-BQ-Audit-Insert with **scope = `bigquery.insertdata`** (streaming only, no DWD). |
| gcloud auth (joshdelos@) | `C:\Users\ADMIN\AppData\Roaming\gcloud` | Tokens present but Workspace reauth required for CLI use from this shell. See SOP Deviation #1 for how the schema change was completed via n8n-based SA instead. |
| BigQuery SA role | `roles/bigquery.dataEditor` on `single_brain_audit` dataset | Unchanged. Sufficient for both streaming insert AND `tables.patch` (schema changes). |
| Billing | Standard tier (no longer sandbox) | Changed 2026-04-16. |

---

## Git Branch State

`feature/wf-11-meet-recording-sync`

Files changed this session (pending per-file commits per CLAUDE.md):

| File | Change type | Summary |
|------|-------------|---------|
| `reports/indexed-spinning-steele.md` | modified | Plan evolved v1.4 → v1.5.3 with R1/R2/R3 appendices |
| `active/verification/verification_report.md` | modified | R1 → R2 → R3 rounds documented |
| `docs/SingleBrain_SOP_Deviations.md` | created | Deviation #1: Node 18b #ops-alerts |
| `docs/SingleBrain_Handoff_2026_04_16.md` | created | This document |

No n8n workflow JSONs committed to the repo (they live in n8n cloud). n8n version history is the rollback point.

---

## What's Next — Recommended Priority Order (2026-04-16 forward)

### Priority 1: ~~Monitor Phase 1 first 5 scheduled executions~~ C4 GATE ALREADY PASSED

**UPDATE (2026-04-16):** The C4 monitoring gate has already passed — 20+ post-modification executions observed (02:30-06:00 UTC), all `success`, zero `#ops-alerts` fires. `BQ: Build discovered Row` confirmed executing in execution 13350 with `_noEvents` guard returning empty output. Execution durations within pre-mod range (350-2000ms). **No further monitoring action needed for the D1-cutoff-era polls.**

**What to monitor post-April-20** (when real meetings flow):
- `#ops-alerts` Slack channel for any `BQ: Audit Write Failure Alert` fires
- `mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=10` — check for `error` status
- BigQuery: `SELECT processing_status, COUNT(*) FROM single_brain_audit.conference_ledger GROUP BY 1` — expect rows

If any alert fires: pause everything, inspect execution details via `n8n_executions get mode=error`, diagnose. Rollback procedure: see `reports/indexed-spinning-steele.md` lines 376-388.

### Priority 2: First real meeting verification (post-2026-04-20)

When the D1 cutoff lifts and a real eligible meeting flows:
- Expect 4-5 `conference_ledger` rows per meeting (discovered + recording_fetched + drive_copied + ghl_matched if matched + embedded)
- 1 `conference_ledger` row per external-org meeting (`exempt`, conference-level)
- 1 `conference_ledger` row per PM-promoted recording (`promoted` via WF-11b-Promote)

Query to verify:
```sql
SELECT processing_status, COUNT(*) AS rows, COUNT(DISTINCT conference_id) AS conferences
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE DATE(discovered_at) >= '2026-04-20'
GROUP BY 1
ORDER BY 1;
```

### Priority 3: Build Phase 2 (pending_classification + calendarEventId propagation)

After Phase 1 has 7+ days of clean operation and at least a few real meetings have flowed through. Scope described above.

### Priority 4: Deferred Security Items (carry-over from 2026-04-15 handoff)

Unchanged:
- WF-12 PEM migration to `$vars` (CRED-004, 30 min)
- WF-12 regex fix `attorney.client` → `attorney[-\s]client` (F6, 5 min)
- Key rotation runbook (F12, 30 min doc)
- OpenAI ZDR + consent update (F5, 1 hour)

### Priority 5: BigQuery Schema Doc Update (small cleanup)

`docs/SingleBrain_BigQuery_Schema_Step17.md` should be updated to reflect the new `recording_file_id STRING NULLABLE` column added to `conference_ledger`. One-line addition to the DDL reference. Not blocking anything.

### Priority 6: n8n MCP Tips Document (knowledge capture)

Create `tips/n8n-executeworkflow-api-quirks.md` documenting:
- The `workflowInputs` resourceMapper auto-injection bug at typeVersion 1.2 (hit during smoke-test-caller iteration)
- Proven-working pattern: typeVersion 1.2 with plain-string `workflowId`, mode `each`, no `workflowInputs` field, match WF-11b-Commands
- The `tables.patch` schema-change pattern (used today for ALTER TABLE workaround when gcloud auth was stuck in Workspace reauth)
- The staticData token caching pattern (D8) — reusable across any subworkflow that mints OAuth tokens

---

## Resume Instructions

**To continue development or respond to Phase 1 monitoring concerns:**

```
Read docs/SingleBrain_Handoff_2026_04_16.md for full context.
Then check:
  mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=10

If any execution has status='error' or any Slack alert fired in #ops-alerts:
  mcp__n8n-direct__n8n_executions action=get id=<err_id> mode=error
  Investigate before further work.

If all executions are 'success' and no alerts: Phase 1 is healthy.
  Continue with Priority 3 (Phase 2 plan) when ready.
```

---

## Session Update — 2026-04-17

### Changes applied

1. **D1 cutoff reverted**: Node 4 `D1_CUTOFF` back to `2026-04-20T00:00:00Z` (was test-specific `2026-04-16T13:25:00Z`). Safety gate — prevents unintended meeting processing while debugging.

2. **Node 18b Slack PM Review fixed** (WF-11: 41 → 42 nodes):
   - Added `Node 18a - Build Slack PM Payload` (Code v2) between Node 18 (Pinecone Upsert) and Node 18b
   - Node 18a builds Block Kit JSON as clean JavaScript (no IIFE expression fragility)
   - Node 18b's `jsonBody` simplified from complex IIFE to `={{ JSON.stringify($json) }}`
   - All other Node 18b parameters preserved (`method`, `url`, `authentication`, `credentials`, `continueOnFail`)

3. **WF-11b-Promote blocked-promote bug fixed** (WF-11b-Promote: 15 → 17 nodes):
   - **Bug discovered**: Records with `sb_reclassify_pending === true` that a PM tried to promote were routed to the reject branch and **deleted from Pinecone** without being promoted. The existing `Promote or Reject?` IF node conflated "blocked promote" with "actual reject."
   - **Fix**: Inserted `Is Skipped?` IF node + `Blocked Result` Code node. Skipped items (blocked, not_found, already_promoted) return an error status WITHOUT deleting. Only non-skipped items reach `Promote or Reject?`.

4. **WF-11b-Promote V4 tombstone bug fixed**:
   - **Bug**: `V4: Re-upsert Source with Tombstone` used `$json.recordId` but `$json` at V4 is V1's output (`{upsertedCount: 1}`), not the original record. `id: undefined` sent to Pinecone → "Bad request".
   - **Fix**: Changed to `$('Record Exists + Route').item.json.recordId`.

5. **Critical finding: WF-12 does NOT set `sb_category`**:
   - WF-12 (Node 9) only writes `sb_recording_exempt`, `sb_exempt_reason`, `sb_consent_injected`, and adds `teams@` as attendee. No `sb_category` anywhere.
   - ALL meetings have `sb_category: None` → Node 17 fail-closes to `sensitivity: 'restricted'`, `sb_reclassify_pending: true`.
   - Classification was always a deferred feature (Phase 2 `pending_classification` table).
   - **Impact on promote**: `sb_reclassify_pending` block correctly prevents unclassified content from being promoted. PMs cannot promote until classification is built.

### Fast-track test results (2026-04-17)

**Test A — Promote lifecycle: ✅ PASSED** (execution 13754, 3285ms)
- Pinecone record manually recreated with `sb_category: "internal"` (patched from execution 13658 data)
- All 13 WF-11b-Promote nodes executed: Fetch → Is Skipped?(false) → Promote or Reject?(true) → V1 Upsert → V4 Tombstone → Delete → Promote Result → BQ Build → BQ Insert → Return
- BQ `promoted` row: `{ success: true }`, `source_workflow: 'WF-11b-Promote'`
- Pinecone record moved: `caio-pending-review` → `caio-engagements`

**Test B — Slack notification: ✅ PASSED** (execution 13759, 11.1s)
- Full 42-node WF-11 pipeline ran for re-processed test meeting
- Node 18a: `channel: #single-brain-ops-alerts`, `blocks: true`
- Node 18b: `ok: true`, `channel: C0ARQNZ2U5V` — **Promote/Reject buttons rendered in Slack**
- Previous IIFE corruption (`{"error": "invalid syntax"}`) is fully resolved

### EW nodes currently at typeVersion 1

All 6 WF-11 EW nodes + 1 WF-11b-Promote EW node are at typeVersion 1 (downgraded from 1.2 during earlier debugging). Follow-up needed to verify `onError: continueErrorOutput` works correctly at v1.

### Classify-Then-Promote Deployed (2026-04-17, post-session 2)

Session 2 extended the fixes with a full classify-then-promote implementation. Instead of WF-12 building title-based classification (deferred feature), the PM provides the category at promote time via 3 Slack buttons.

**7 additional operations across 3 workflows**:
- WF-11 Node 18a: Replaced 2 buttons with 3 category-promote buttons
- WF-11b-Commands Parse Slack Payload: Extract category from action_id (promote_client_fulfillment, promote_internal, reject)
- WF-11b-Commands Slack: Confirm Action: Show classification in confirmation message
- WF-11b-Promote: Added `Resolve PM Classification` Code node (15→17→**18 nodes**)
- WF-11b-Promote Record Exists + Route: PM category overrides `sb_reclassify_pending` block
- WF-11b-Promote V1 Upsert: Merge resolved classification into Pinecone metadata
- WF-11b-Promote BQ: Build Promoted Row: Include PM-provided category + sensitivity

**R11 review additions**:
- SEC-1: Category allowlist validation in Resolve PM Classification
- C-2: Button style distinction ("Promote: Client" green, "Promote: Internal" grey)

**Execution 13836 (2026-04-16 19:30 UTC)**: Full 34-node pipeline SUCCESS. Node 18a built the 3-button Block Kit, Node 18b returned `ok: true`, all 4 BQ audit rows landed. The 3-button notification is live in `#single-brain-ops-alerts`.

### EW v1 `onError` verified (2026-04-17)

Empirical test: triggered a bad BQ payload through an EW v1 node with `onError: continueErrorOutput`. Response correctly routed to error output branch. M4 resolved — no v1.2 upgrade needed.

### Updated priority order

| Priority | Task | Status |
|----------|------|--------|
| ~~P0~~ | Schema doc `recording_file_id` | ✅ Done (2026-04-16) |
| ~~P1~~ | WF-12 PEM migration (CRED-004) | ✅ Done (2026-04-16) |
| ~~P2~~ | WF-12 regex fix (F6) | ✅ Done (2026-04-16) |
| ~~P3~~ | n8n tips document | ✅ Done (2026-04-16) |
| ~~P4~~ | Validation runbook | ✅ Done (2026-04-16) |
| ~~NEW~~ | Node 18b Slack fix | ✅ Verified (Test B, exec 13759) |
| ~~NEW~~ | Promote lifecycle | ✅ Verified (Test A, exec 13754) |
| ~~NEW~~ | WF-11b-Commands signature + field name + EW v1.2 | ✅ Verified (exec 13798, blocked message confirms full chain) |
| ~~NEW~~ | Classify-then-promote (3 buttons, Resolve PM Classification) | ✅ Deployed (exec 13836 clean pipeline) |
| ~~NEW~~ | EW v1 onError behavior | ✅ Verified (empirical test) |
| **PENDING** | PM clicks Promote: Client on 3-button notification | **Final end-to-end step** |
| **NEW** | Phase 2 `pending_classification` + WF-12 title-based auto-classification | Next session planning |
| P5 | Key rotation runbook (F12) | Pending |
| P6 | `failed` status + WF-Error-Handler | Pending (separate plan) |

### Bugs found and fixed this session (total: 8)

| # | Bug | Workflow | Fix |
|---|-----|----------|-----|
| 1 | Node 18b IIFE corruption | WF-11 | Node 18a Code v2 + `JSON.stringify($json)` |
| 2 | Blocked promotes delete record | WF-11b-Promote | Is Skipped? + Blocked Result routing |
| 3 | V4 tombstone `$json.recordId` undefined | WF-11b-Promote | Changed to `$('Record Exists + Route')...` |
| 4 | Slack signature rawBody mismatch | WF-11b-Commands | rawBody webhook option + binary.data.data read |
| 5 | recordId vs record_id field name | WF-11b-Commands | Renamed in Parse Slack Payload output |
| 6 | EW v1.2 workflowInputs bug | WF-11b-Commands | Downgraded Call WF-11b-Promote to v1 |
| 7 | Validate + Route discards `category` field | WF-11b-Promote | Added `const category = input.category \|\| null;` to return shape |
| 8 | Execute Workflow Trigger `workflowInputs.values` filters out unknown fields | WF-11b-Promote | Added `category` to trigger's allowed inputs list |

### Final End-to-End Verification ✅ (2026-04-17 06:10 UTC, exec 14148)

**Classify-then-promote: PASSED all 9 nodes**

| Node | Output |
|------|--------|
| Resolve PM Classification | `sb_category=client_fulfillment, sensitivity=internal, dept=fulfillment, pending=false` |
| Is Skipped? | Routed to FALSE (not skipped) |
| V1 Upsert to caio-engagements | `upsertedCount: 1` |
| V4 Tombstone | `upsertedCount: 1` |
| Delete from caio-pending-review | success |
| Promote Result | `status: 'promoted'` |
| BQ: Build Promoted Row | `sb_category='client_fulfillment', sensitivity='internal', source_workflow='WF-11b-Promote', pinecone_namespace='caio-engagements'` |
| BQ: Insert Promoted (EW) | `success: true, kind: bigquery#tableDataInsertAllResponse` |
| Return Promote Result | `status: 'promoted'` |

**Response**: `{recordId, decision: 'promote', status: 'promoted', promoted_at: 1776406227}`

---

*Handoff document v1.4 — updated 2026-04-17. 8 production bugs fixed (2 more than v1.3: Validate + Route category drop + Execute Workflow Trigger workflowInputs filter). **Classify-then-promote FULLY VERIFIED END-TO-END** (exec 14148). Pinecone record moved to caio-engagements with PM classification. BQ promoted row with sb_category='client_fulfillment'. D1 cutoff safely at 2026-04-20. System is production-ready for April 20 meetings.*

---

## Session Update 2 — 2026-04-17 07:00 UTC (Real Slack Path Verified + Cleanup)

### Real Slack button click verified

After bugs #7 and #8 fixed via direct invocation (exec 14148), a fresh WF-11 poll generated a new 3-button notification. User clicked **"Promote: Client"** via actual Slack Block Kit buttons. Slack message updated to:

> ✅ Promoted as client_fulfillment by jcbdelossantos.va | Record: 1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH

This confirms **both paths work**: direct invocation AND real Slack button click.

### Test data cleanup

| Artifact | Action | Rationale |
|----------|--------|-----------|
| Pinecone record in `caio-engagements` | **Deleted** via temp workflow | Prevent test data from polluting AI agent queries |
| BQ `conference_ledger` rows (5 rows for test meeting) | **Kept** | GDPR Art. 30 audit evidence + debug trail |
| Drive file in teams@'s `/Meet Recordings/` | **Kept** | Not indexed by Pinecone anymore, harmless |
| D1 cutoff in WF-11 Node 4 | **Reverted to `2026-04-20T00:00:00Z`** | Prevent re-processing of test meeting |
| Temp cleanup workflow | **Deleted** | Cleanup artifact |

### Final verification: all 8 bug fixes preserved

Verified post-cleanup: WF-11 (42 nodes), WF-11b-Commands (8 nodes), WF-11b-Promote (18 nodes), WF-BQ-Audit-Insert (4 nodes) — all active, all fixes intact.

### Forward assessment

See [`reports/indexed-spinning-steele.md`](../reports/indexed-spinning-steele.md) "Forward-Looking Assessment" section for next-session priorities.

**TL;DR**:
- **Priority 1**: Monitor first real April 20 meeting (no action until then)
- **Priority 2**: Phase 2 `pending_classification` + WF-12 classification (after Phase 1 validated)
- **Priority 3**: Ramona Drive governance (`reports/memoized-herding-fern.md`)
- **Priority 4**: Send Patricia Q&A reply (`reports/tranquil-chasing-marshmallow.md`)
- **Priority 5**: Security debt (P5 key rotation, P6 `failed` coverage, P7 OpenAI consent)

---

*Handoff document v1.5 — updated 2026-04-17 07:00 UTC. Real Slack button path verified. Test data cleaned up from production. All 8 bug fixes preserved. System production-ready for April 20. Next: monitor first real meeting, then Phase 2 planning.*
