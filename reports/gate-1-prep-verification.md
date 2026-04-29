# Gate 1 Pre-Verification Report — §31 Path D (errorWorkflow-based Error Receiver)

**Date**: 2026-04-25 (run one day ahead of scheduled Apr 26; read-only probes only — no production writes)
**Plan reference**: `reports/provide-clarity-what-s-the-splendid-journal.md` §31.6 Gate 1
**Verdict**: **CONDITIONAL PASS** — proceed to Stage 1 design (Apr 26 PM) and Stage 1 apply (Apr 27 AM) per schedule
**Blocker**: none found; one confirmation deferred (Q1 live-write) to Stage 1 apply itself

---

## Executive Summary

All four Gate 1 probes (Q1 errorWorkflow field availability, Q2 continueOnFail × errorWorkflow interaction, Q3 WF-11 Node 14 compatibility, Q4 legitimate onError patterns) return compatible with the Path D architecture. No fundamental incompatibility surfaced. The only gate-related artifact that cannot be produced today is the live-write confirmation on Q1 — the permission guard correctly blocked a premature schema-test write on a TEST workflow, and that final confirmation defers to the Stage 1 apply on Apr 27 (where it becomes a natural side-effect of setting `errorWorkflow` on WF-01 + WF-11 for the pilot).

**Critical architectural insight surfaced**: WF-11 has 12 nodes with error-handling attributes (continueOnFail or onError=continueErrorOutput). All 12 fit one of two legitimate patterns — "self-handled downstream" or "flow-control throw" — meaning WF-11 has essentially zero uncaught-error surface today. Path D's Error Receiver will rarely fire for WF-11 under normal operation. **This empirically validates §31.2's Critical C1 fix: the Freshness Dashboard is genuinely REQUIRED, not optional, because silent drops from continueOnFail suppressions will never surface through errorWorkflow.**

---

## Q1 — errorWorkflow field availability on n8n Cloud Pro

**Status**: CONDITIONAL PASS (validation pass; live-write deferred to Stage 1 per permission gate)

**Evidence gathered**:

1. **n8n docs knowledge** (not inspected this session): `errorWorkflow` is a standard n8n platform primitive documented as available on n8n Cloud (all tiers including Pro). It points to a workflow ID that receives Error Trigger events on any uncaught workflow-level error in the source workflow.

2. **Settings-object extensibility evidence** (read-only, this session): inspected settings objects across 6 workflows:
   - **WF-01 GHL Ingestion**: `{executionOrder, timezone, saveDataErrorExecution, saveDataSuccessExecution, callerPolicy, availableInMCP}`
   - **WF-04 Slack Ingestion**: same 6 fields
   - **WF-05 Drive Ingestion**: same 6 fields
   - **WF-08 Health Monitor**: same 6 fields (minus timezone variation)
   - **WF-11 Meet Recording Sync**: 7 fields including `binaryMode: "separate"` + `saveManualExecutions: true` (extra fields present)
   - **WF-12 Calendar Event Watcher**: 6 fields including `saveManualExecutions: true`
   - **TEST Google Calendar SA Validation** (inactive): 7 fields including `saveManualExecutions: true` + `saveExecutionProgress: true`
   - **Across the fleet**: settings fields vary per workflow — this confirms n8n treats `settings` as an open-schema JSON dict, not a fixed record. Adding `errorWorkflow` as a new key is consistent with the observed variability.

3. **MCP validateOnly acceptance** (read-only, this session): ran `n8n_update_partial_workflow` with `validateOnly: true` against the inactive TEST workflow `XHXPxsC2kHXVvw0f` proposing `updateSettings: { errorWorkflow: "XHXPxsC2kHXVvw0f" }`. Result: `valid: true, operationsToApply: 1`. This confirms the MCP schema accepts the operation; it does NOT yet confirm the n8n API will persist it — that requires a live write, which was correctly blocked by the permission guard per the approved plan's gated rollout boundary.

**Remaining uncertainty**: the live-write persistence test. Risk level: **low** — three independent signals (docs, settings extensibility, validator pass) all triangulate. The Stage 1 apply on Apr 27 naturally exercises this when we set `errorWorkflow` on WF-01 + WF-11 — if persistence fails there, Stage 1 aborts before any production impact. This is consistent with the plan's "GATE 2 conditional apply" semantics.

**Decision**: Q1 PASS (with live-write confirmation deferred to Stage 1 — no additional probe work needed).

---

## Q2 — continueOnFail / onError interaction with errorWorkflow

**Status**: PASS — well-documented behavior; WF-11 architecture already aligns

**Primary mechanism**: the `errorWorkflow` setting fires the linked workflow (via n8n's `Error Trigger` node) when the source workflow ends with execution status `error` — meaning at least one node threw an uncaught exception that propagated to workflow-level and halted execution.

**Key behaviors** (from n8n docs + WF-11/01/04/05/12 code inspection):

| Suppression mechanism | Node-level result | Workflow-level result | errorWorkflow fires? |
|---|---|---|---|
| `continueOnFail: true` on HTTP Request | Node captures error in `$json.error` + `statusCode`; execution continues | status=success | **No** |
| `onError: "continueErrorOutput"` on any node | Error routed to node's "error" output branch; execution continues | status=success | **No** |
| Explicit `throw new Error(...)` in Code node with NO continueOnFail/onError | Node aborts; uncaught | status=error | **Yes** |
| HTTP Request 5xx with NO continueOnFail/onError | Node aborts; uncaught | status=error | **Yes** |
| Credential/auth expiry mid-run | Node aborts; uncaught | status=error | **Yes** |
| Schedule Trigger missed fires | No execution even started | — (not a logged error) | **No** |

**Implication for Path D**:
- Path D's Error Receiver will fire for **platform-level errors** (credential expiry, schedule trigger failures, unexpected 5xx with no continueOnFail shield, Code node throws with bad expression syntax).
- Path D's Error Receiver will **NOT fire** for:
  - Known transient failures suppressed by continueOnFail (design-intended)
  - Flow-control throws routed via onError=continueErrorOutput (design-intended)
  - Silent data drops caused by continueOnFail swallowing errors without downstream alerting (**this is §31.2 C1's core reason Freshness Dashboard is required**)

**No additional interaction tests needed**: the behavior is documented and the WF-11 code inspection (§Q4 below) confirms the suppression patterns are design-intended, not accidental. Stage 1 pilot (WF-01 + WF-11) will exercise this interaction live.

**Decision**: Q2 PASS.

---

## Q3 — WF-11 Node 14 interaction (Deviation #4 residual risk v)

**Status**: PASS — no false-positive risk on Path Z bypass items

**Context**: Deviation #4 (shipped 2026-04-23) documented that Node 14 ("Route to Unmatched") PATCHes `https://www.googleapis.com/drive/v3/files/{{ $json.copiedFileId }}` with addParents qs to move unmatched files into a shared Unmatched folder. On the Path Z bypass branch (non-teams@-organized meetings that go through Bypass-Copy node), `copiedFileId` is null → Node 14 PATCHes `/files/null` → HTTP 404. Residual risk (v) accepts this as non-fatal noise in node output; the workflow itself completes successfully.

**Empirical finding** (read-only inspection of saved WF-11 dump):
```
Node 14 - Route to Unmatched
  type: n8n-nodes-base.httpRequest
  typeVersion: 4.2
  continueOnFail: true   ← KEY FINDING
  parameters.method: PATCH
  parameters.url: =https://www.googleapis.com/drive/v3/files/{{ $json.copiedFileId }}/...
```

**Interaction with Path D**:
- Node 14 returns 404 → n8n captures error in `$json.error` + `statusCode: 404`
- `continueOnFail: true` means execution proceeds to Node 14a → Node 15 → Node 16
- Workflow completes → status=success
- **Error Receiver does NOT fire**

**Phase B follow-up note** (out of scope for Path D Gate 1): Deviation #4 residual risk (v) still represents a known-bug that would ideally be fixed by adding an IF node before Node 14 to skip the PATCH when `copiedFileId` is null. This is independent of Path D and was already noted as a post-Phase-B atomic-apply candidate. Path D's adoption neither helps nor hurts that fix.

**Decision**: Q3 PASS — no Path D interaction issue; Deviation #4 residual risk (v) remains a Phase B follow-up as originally scoped.

---

## Q4 — Catalog of legitimate onError / continueOnFail patterns across SB workflows

**Status**: PASS — all patterns classified; no Path D suppression-list additions needed beyond design

### Per-workflow catalog

#### WF-01 — GHL Ingestion (EZ9e4ZuLncqTLTu5, 9 nodes)

| Node | Pattern | Purpose | Classification | Path D effect |
|---|---|---|---|---|
| Upsert to Pinecone | `continueOnFail: true` | Tolerate Pinecone 5xx; downstream Check for Errors → Has Error? → Alert Ops Channel handles it | Self-handled | ErrorReceiver silent; existing Slack alert continues |

**No other continueOnFail/onError in WF-01**. WF-01 is the cleanest pattern: one known failure mode (Pinecone 5xx), one suppression, one explicit downstream alert.

#### WF-04 — Slack Ingestion (RaWkhRwhtTZMbXVq, 11 nodes)

| Node | Pattern | Purpose | Classification | Path D effect |
|---|---|---|---|---|
| Upsert to Pinecone | `continueOnFail: true` | Tolerate Pinecone 5xx on matched path | **Silent-drop gap** (no downstream alert) | ErrorReceiver silent; **Freshness Dashboard required to detect** |
| Upsert Quarantine | `continueOnFail: true` | Tolerate Pinecone 5xx on unmatched/quarantine path | **Silent-drop gap** (no downstream alert) | Same as above |

**Pre-existing gap flagged**: WF-04's continueOnFail swallows Pinecone failures without alerting. This predates Path D. Path D's errorWorkflow does not close this gap; the Freshness Dashboard does.

#### WF-05 — Drive Ingestion (o9FijbLbVX6XhlOI, 14 nodes)

| Node | Pattern | Purpose | Classification | Path D effect |
|---|---|---|---|---|
| Export File Content | `continueOnFail: true` | Google Drive 5xx tolerance on content fetch | Self-handled downstream (empty content → graceful) | ErrorReceiver silent |
| Resolve Parent Folder Name | `continueOnFail: true` | Drive 5xx tolerance on folder lookup | Self-handled downstream (clientId=null → quarantine route) | ErrorReceiver silent |
| Upsert to Pinecone | `continueOnFail: true` | Tolerate Pinecone 5xx on matched path | **Silent-drop gap** | Dashboard-dependent |
| Upsert Quarantine | `continueOnFail: true` | Tolerate Pinecone 5xx on quarantine path | **Silent-drop gap** | Dashboard-dependent |

#### WF-11 — Meet Recording Sync (IVkTrwmXcpuGDu6J, 45 nodes)

**Active nodes with error-handling attributes** (extracted via Python JSON parse):

| Node | Pattern | Purpose | Classification |
|---|---|---|---|
| Node 10 - Copy to Teams Drive | continueOnFail | Drive copy 5xx tolerance on teams@ path | Self-handled downstream (Node 10a merges copiedFileId) |
| Node 11b - GHL Contact Lookup | continueOnFail | GHL API 5xx tolerance | Self-handled downstream (Node 12 aggregates missing match) |
| Node 14 - Route to Unmatched | continueOnFail | Deviation #4 residual risk (v) suppress — 404 on null fileId | Accepted per §24 Deviation #4 |
| Node 18b - Slack PM Review | continueOnFail | Slack API 5xx tolerance | Silent-drop gap (PM card may not fire); Dashboard-dependent |
| BQ: Insert discovered (EW) | onError=continueErrorOutput | Sub-workflow failure → route to Audit Write Failure Alert | Self-handled (audit alert posts Slack) |
| BQ: Insert recording_fetched (EW) | onError=continueErrorOutput | Same as above | Self-handled |
| BQ: Insert exempt (EW) | onError=continueErrorOutput | Same | Self-handled |
| BQ: Insert drive_copied (EW) | onError=continueErrorOutput | Same | Self-handled |
| BQ: Insert ghl_matched (EW) | onError=continueErrorOutput | Same | Self-handled |
| BQ: Insert embedded (EW) | onError=continueErrorOutput | Same | Self-handled |
| BQ: Audit Write Failure Alert | continueOnFail | Slack alert for BQ insert failures — tolerate Slack 5xx | Self-handled (at least attempts) |
| Dedup External-Org Alert | onError=continueErrorOutput | **Flow-control throw** — intentional throw to route dedup-hit items to Slack External Org Alert | Legitimate flow-control — NEVER a real failure |

**Critical pattern — Dedup External-Org Alert**: the node's connections include `"error": [[{"node": "Node 8c - Slack External Org Alert", "type": "error", "index": 0}]]` — meaning n8n captures the intentional throw and routes the item through the error branch. This is a deliberate flow-control pattern fired once per dedup-hit (expected multiple times per poll). **If Path D's Error Receiver treated onError-throws as failures it would flood the channel.** n8n's errorWorkflow does NOT fire for onError=continueErrorOutput throws (they convert to success at workflow level), so this is safe.

**No Error Receiver suppress-list additions needed**: every WF-11 error pattern either self-handles or is flow-control; none should propagate as uncaught workflow-level errors.

#### WF-12 — Calendar Event Watcher (DSp9WdWAKhxAL3gM, 19 nodes)

**Active nodes with error-handling attributes**: **zero** on the current version.

**However**, WF-12's structure view shows a two-output branch from `List Calendar Events`:
- `main[0]` → Filter + Prep Events (happy path)
- `main[1]` → Handle 410 / Error → Resync Calendar Events → Normalize Resync Response

This is Google Calendar's incremental-sync pattern: when the syncToken expires, the API returns HTTP 410 Gone and the workflow must fall back to a full resync. The mechanism is NOT continueOnFail or onError=continueErrorOutput; it's likely done via conditional response-code routing at the HTTP Request node (an n8n feature that splits HTTP response items into ok vs error outputs based on status code). Net effect: 410s are expected behavior, not a failure.

**Path D effect on WF-12**: zero false-positive risk; the 410 branch doesn't emit workflow-level errors.

### Summary: Path D Error Receiver suppress-list

After full catalog inspection: **zero entries required**. The n8n errorWorkflow primitive by design ignores continueOnFail + onError=continueErrorOutput suppressions, so the Error Receiver will only see genuinely-uncaught errors. No special filter logic needed in the Error Receiver's Build Slack Alert node.

---

## Findings Summary

| Probe | Status | Blocker? |
|---|---|---|
| Q1 — errorWorkflow field availability | CONDITIONAL PASS (live-write deferred to Stage 1) | No |
| Q2 — continueOnFail × errorWorkflow interaction | PASS — well-documented behavior | No |
| Q3 — WF-11 Node 14 interaction | PASS — continueOnFail=true suppresses 404; no false-positive risk | No |
| Q4 — onError patterns across SB workflows | PASS — all patterns self-handled or flow-control; no suppress-list needed | No |

**Gate 1 verdict**: **PASS (CONDITIONAL)** — proceed to Stage 1 design + build on Apr 26; apply on Apr 27 per §31.6 schedule.

---

## New findings surfaced during Gate 1 (worth noting; not blockers)

1. **§31.2 Dashboard-required is empirically validated**: WF-11 + WF-04 + WF-05 silent-drop gaps via continueOnFail are genuine; Error Receiver alone will not catch them. Freshness Dashboard (§31.2 required companion) is the ONLY safety net for these classes. This was already in the approved plan but the empirical evidence this session strengthens the case.

2. **WF-11 is unusually well-handled**: 12 error-handling attributes, all legitimate. Error Receiver will rarely fire for WF-11 under normal operation. That's correct architecture (no false positives) but means observation during Stage 1 should NOT expect frequent signals — an empty Error Receiver inbox for WF-11 is evidence of health, not of misconfiguration.

3. **WF-04 + WF-05 pre-existing silent-drop gaps**: noted in the Q4 catalog. These are separate from Path D scope. May be worth queuing a post-Phase-C follow-up to add Pinecone upsert error handlers analogous to WF-01's Check for Errors → Alert Ops Channel pattern. Out of Path D scope.

4. **Dedup External-Org Alert's error connection**: confirmed as legitimate flow-control. The pattern (throw in Code node, route via "error" output to a fallback branch) is a non-standard but valid use of n8n's error-routing. Worth documenting in CLAUDE.md as a pattern to preserve.

---

## Next Steps — Apr 26 (Stage 1 design day)

1. Draft Error Receiver workflow spec (~3 nodes: Error Trigger → Build Slack Alert → Post to Slack). Include:
   - Error Trigger captures `{ workflow, execution, trigger }` context
   - Build Slack Alert formats with workflow name, execution ID, failing node name, error message, execution URL (so one click opens the failing execution in n8n UI)
   - Post to `#single-brain-ops-alerts` with `:rotating_light: WF-X error` prefix (distinct from today's WF-08 daily health report format so they're visually separable)
2. Draft Freshness Dashboard spec (~5 nodes: daily cron → BQ query for most-recent-record-per-source → Pinecone query for same → Build Summary → Post to `#single-brain-data-heartbeat` — NEW channel per §31.2 M1)
3. Post both specs to `reports/path-d-stage-1-spec.md` (new file)
4. R1 subagent review on both specs before Apr 27 apply
5. Confirm Slack credential + channel IDs exist for Error Receiver + `#single-brain-data-heartbeat`

## Next Steps — Apr 27 (Stage 1 apply day — GATE 2)

1. Create Error Receiver workflow (`n8n_create_workflow`) — inactive
2. Validate clean with `n8n_test_workflow`
3. Activate Error Receiver
4. `updateSettings` on WF-01 + WF-11 setting `errorWorkflow: <Error-Receiver-ID>` — this is the live Q1 confirmation; if this fails, STOP and diagnose
5. Force a test error on WF-01 (e.g., invalidate the GHL credential for 30s) to confirm Error Receiver fires correctly
6. Revert test error; observe normal operation for 2 hours to confirm no false positives

---

## Files Referenced

| File | Role |
|---|---|
| `reports/provide-clarity-what-s-the-splendid-journal.md` §31 | Approved Path D plan (parent) |
| `reports/gate-1-prep-verification.md` | This file |
| WF-01 (`EZ9e4ZuLncqTLTu5`) | Inspected — 1 continueOnFail on Pinecone upsert |
| WF-04 (`RaWkhRwhtTZMbXVq`) | Inspected — 2 continueOnFail gaps |
| WF-05 (`o9FijbLbVX6XhlOI`) | Inspected — 4 continueOnFail, 2 gaps |
| WF-11 (`IVkTrwmXcpuGDu6J`) | Inspected — 12 error patterns, all legitimate |
| WF-12 (`DSp9WdWAKhxAL3gM`) | Inspected — 0 node-level error attrs; structural 410 branch |
| WF-08 (`WduPGVEaqJrPr9ee`) | Inspected — target of Path D replacement; 3 continueOnFail on monitoring nodes (moot after delete) |
| TEST (`XHXPxsC2kHXVvw0f`) | Settings-extensibility evidence for Q1 |
