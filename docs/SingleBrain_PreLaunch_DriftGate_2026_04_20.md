# Single Brain — Pre-Launch Drift Gate (2026-04-20)

**Purpose**: read-only drift gate + scheduler-health + single non-destructive Slack canary, executed before transitioning to live-data monitoring on first-real-data launch day.
**Plan reference**: [reports/provide-clarity-what-s-the-splendid-journal.md](../reports/provide-clarity-what-s-the-splendid-journal.md) § 10–12 (v3, post-Codex consolidation; per-check gate granularity from receiving-code-review verification).
**Philosophy**: *visibility beats purity on day 1* — findings narrow scope, but SOME failures (S1/S4/S6/H0/H1/T1a) HALT because they're load-bearing for launch.
**Outcome**: **ALL 11 CHECKS GREEN. Transitioning to Block C (live monitoring).**

## Gate granularity (refined)

| Check | Fail severity | Rationale |
|-------|---------------|-----------|
| S1 RED (Slack signature guard) | **HALT** | PM approvals bypassable |
| S4 RED (audit `onError` missing) | **HALT** | Main flow can crash on audit failure |
| S6 RED (Node 18b IIFE regression) | **HALT** | PM can't see meetings to approve |
| H0 RED (WF-11 scheduler paused > 90 min) | **HALT** | No triggers = no data = monitoring moot |
| H1 RED (WF-12 scheduler paused > 10 min) | **HALT** | Calendar watch dead → no pending-classification |
| T1a RED (forged sig returns 200 + downstream ran) | **HALT** | Signature guard broken |
| S0/S2/S3/S5/S7 RED | Log + narrow sign-off scope | Drift in structural checks; real behavior may still be fine |

## Evidence Ledger

```
HEADER    | 2026-04-20T13:20Z | -                              | INFO | Drift gate executed; n8n v2.47.1 (2.47.12 available); HELPER_INVENTORY: NO standalone Pinecone-delete helper workflow → T3 dropped (freeze-compliant)
S0        | 2026-04-20T13:20Z | list_workflows                 | PASS | Node counts match: WF-11=42, WF-11b-Commands=8, WF-11b-Promote=18, WF-BQ-Audit=4, WF-12=19; all active:true
S1        | 2026-04-20T13:20Z | get_workflow(NfLSIdqasBabiPWx) | PASS | Webhook options.rawBody:true; Verify Slack Signature code references Buffer.from($binary.data.data, 'base64').toString('utf-8'); R7 length-guard present (line 48 throws on length mismatch); 5-min timestamp replay guard present
S2        | 2026-04-20T13:20Z | get_workflow(×2)               | PASS | WF-11b-Promote Execute Workflow Trigger workflowInputs.values=[record_id, decision, category]; Validate+Route preserves category via `const category = input.category || null;` and returns {recordId, decision, category, namespace, pineconeHost}; WF-11b-Commands' Call WF-11b-Promote: typeVersion=1, source=database, workflowId='90AxnfJckVb1X2Z1' (plain string), NO workflowInputs field (Bug #6 fix intact)
S3        | 2026-04-20T13:20Z | get_workflow(90AxnfJckVb1X2Z1) | PASS | Is Skipped? IF exists → TRUE branch connects to Blocked Result (terminal, no downstream delete edge); FALSE branch connects to Promote or Reject?; Blocked Result Code returns {skipped:true, status:src.status, message} (Bug #2 guard topology intact)
S4        | 2026-04-20T13:20Z | get_workflow(IVkTrwmXcpuGDu6J + 90Axnf...) | PASS | 7 EW-audit callers found (WF-11: 6 = discovered/recording_fetched/exempt/drive_copied/ghl_matched/embedded; WF-11b-Promote: 1 = Insert Promoted); ALL typeVersion=1, ALL onError=continueErrorOutput; documentation correction: prior "6" count was WF-11 only, 7 is cross-workflow total
S5        | 2026-04-20T13:20Z | get_workflow(IVkTrwmXcpuGDu6J) | PASS | Node 4 - Filter Meet Events jsCode: `const D1_CUTOFF = new Date('2026-04-20T00:00:00Z');` (Date object, not string); comparison `new Date(startTime) < D1_CUTOFF return false` → keeps meetings where startTime >= cutoff (inclusive boundary); Date-vs-Date consistent types
S6        | 2026-04-20T13:20Z | get_workflow(IVkTrwmXcpuGDu6J) | PASS | Node 18a "Build Slack PM Payload" exists (Code v2); Node 18b "Slack PM Review" jsonBody EXACTLY == `={{ JSON.stringify($json) }}` (no IIFE, no .slice()); edge Node 18a → Node 18b exists (Bug #1 fix intact)
S7        | 2026-04-20T13:20Z | get_workflow(90AxnfJckVb1X2Z1) | PASS | V4 "Re-upsert Source with Tombstone" jsonBody references `$('Record Exists + Route').item.json.recordId` and `.values` and `.metadata` (NOT bare $json.recordId); Bug #3 fix intact
H0        | 2026-04-20T13:20Z | executions.list(WF-11 ×5)      | PASS | Last 5 execs all status=success; most recent 2026-04-20T13:00:54Z (within 30-min cycle); cadence: 13:00/12:30/12:00/11:30/11:00 — clean 30-min intervals; durations ~450ms
H1        | 2026-04-20T13:20Z | executions.list(WF-12 ×5)      | PASS | Last 5 execs all status=success; most recent 2026-04-20T13:15:32Z (within 3-min cycle); cadence: 13:15/13:12/13:09/13:06/13:03 — clean 3-min intervals; durations ~2100ms
T1a       | 2026-04-20T13:20Z | exec 16435                     | PASS | Forged X-Slack-Signature `v0=deadbeef...bf00` (intentionally bad) → status=error at Verify Slack Signature; error="Invalid Slack signature. Request rejected (length mismatch). [line 48]"; execution path: Slack Button Webhook (success, 1 item) → Verify Slack Signature (error, 0 items); 2/2 nodes; Call WF-11b-Promote NEVER invoked; zero side effects; length-guard fired before timingSafeEqual (R7 hardening confirmed)
DECISION  | 2026-04-20T13:20Z | -                              | GREEN | All 11 gates PASS. Transition to Block C (live-data monitoring per § 5). Bug #2 behavioral coverage gap remains deferred to first real `sb_reclassify_pending: true` record (static S3 covers topology; guard code confirmed via Record Exists + Route jsCode inspection).
```

## Findings (supplementary)

### Confirmed from source code inspection (not just static topology)

**Slack Signature Code** (line 48 is the length-guard): verified current code at WF-11b-Commands `Verify Slack Signature` node contains:
- `$vars.SLACK_SIGNING_SECRET` read (throws if missing)
- 5-min timestamp replay guard: `Math.abs(now - parseInt(timestamp)) > 300`
- rawBody from binary: `Buffer.from(binaryItem.data.data, 'base64').toString('utf-8')`
- HMAC-SHA256: `'v0=' + crypto.createHmac('sha256', signingSecret).update(sigBasestring).digest('hex')`
- Length pre-guard BEFORE `timingSafeEqual` (R7 hardening)
- `crypto.timingSafeEqual()` for constant-time comparison

**Blocked-promote guard CODE** (covers S3's behavioral corner): verified WF-11b-Promote `Record Exists + Route` jsCode:
```js
// PM-provided category overrides sb_reclassify_pending block
const pmClassification = $('Resolve PM Classification').item.json.resolvedClassification;
if (metadata.sb_reclassify_pending === true && decision === 'promote' && !pmClassification) {
  return [{ json: { recordId, decision, status: 'blocked_reclassify_pending', skipped: true } }];
}
```
**Important semantic clarification**: the guard is **BYPASSED** when PM provides a `category` via the Slack button (i.e., `promote_internal`, `promote_client_fulfillment`, `promote_sales_call`, `promote_exception`). This is intentional — classify-then-promote lets PM unblock a record by explicit classification. Only a bare `promote` (no category) is blocked on `sb_reclassify_pending: true`.

**D1 cutoff CODE** (S5 detail): filter logic is `return false` for pre-cutoff OR missing startTime, i.e., meetings are KEPT where `new Date(startTime) >= D1_CUTOFF`. Inclusive lower bound.

### Workflow inventory relevant findings

- 67 total workflows in tenant; 29 active
- Single Brain active set: WF-11, WF-11b-Commands, WF-11b-Promote, WF-BQ-Audit-Insert, WF-12, plus WF-01 (GHL), WF-04 (Slack), WF-05 (Drive), WF-05a (Drive Watch Renewal), WF-07 (Calendar), WF-08 (Health Monitor), Query Interface Subworkflow, TEST Query Interface E2E
- **No standalone Pinecone-delete helper workflow exists.** Pinecone operations (fetch/upsert/delete) are inlined in WF-11b-Promote as HTTP nodes. Consequence: T3 dynamic test for Bug #2 guard cannot run without authoring a new workflow = freeze violation. T3 dropped per v3 plan § 11.3.

## Outcome

**ALL 11 GATES GREEN — Block C transition cleared.**

- All 2026-04-17 bug fixes structurally intact (Bugs #1–#8).
- Scheduler-health confirmed for both WF-11 (30-min) and WF-12 (3-min).
- Signature guard live-tested and confirmed rejecting forged input with zero downstream side effects.
- Bug #2 (blocked-promote) has structural + code-level coverage from S3 + Record Exists + Route jsCode inspection; behavioral confirmation deferred to first real `sb_reclassify_pending: true` record.
- No drift since commit 2b8ca04 (2026-04-17).

### Next steps

1. **Block C live monitoring** — on-demand checks per plan § 5 throughout April 20-24.
2. **First real meeting expected**: eligible meetings with `start.dateTime >= 2026-04-20T00:00Z` will flow on next WF-11 cycle (every 30 min; next ~13:30 UTC).
3. **Launch canaries** — first real meeting validates Bugs #1/#6/#7/#8 behaviorally; first real PM click validates Bugs #4/#5 behaviorally; first real `sb_reclassify_pending: true` record validates Bug #2 behaviorally.
4. **April 24 EOD** — compile 8-question sign-off per plan § 6; propose Phase C per § 7 decision matrix.

---

## Supplementary — 16:33 UTC refresh

| ID | Timestamp | Source | Finding |
|----|-----------|--------|---------|
| FALSE-ALARM | 2026-04-20T16:33Z | diagnostic reversal | Suspected scheduler outage was a date-interpretation error; actual state = healthy. See plan § 13.0. |
| WEBHOOK-PROBE | 2026-04-20T16:33Z | exec 16537 | Forged-sig test confirmed: signature guard rejected as expected; execution terminated at Verify Slack Signature with "length mismatch" at line 48; zero downstream invocation. |
| SCHEDULER-CONFIRM | 2026-04-20T16:30:54Z | exec 16535 | WF-11 fired on cadence (30-min mark). 17 new executions (16520-16537) landed since previous view window. |
| T1a-RE-CONFIRMED | 2026-04-20T16:33Z | - | Signature guard behavior unchanged since 13:20Z: forged sig → length-mismatch rejection → zero writes. |

---

## Post-Drift-Gate Events (appended 2026-04-21)

### First Real Data — 2026-04-20T16:30:54Z (exec 16535)

9 nodes executed (vs 3-4 in dry polls). Node 4 returned 2 eligible meetings past D1 cutoff. Node 6 returned `recordings: []` (Drive had not yet indexed recording files). **First real `discovered` audit row landed successfully via BQ: Insert discovered (EW)** (`success: true`). Phase B Q1 (Coverage) external-org exempt path validated via Frazer Bilt meeting.

### Phase C.5a Alert Dedup Hotfix — SHIPPED 2026-04-21

**Not originally anticipated at drift-gate writing time.** After observing 4x duplicate external-org skip alerts (01:00 / 01:30 / 02:00 / 02:30 local, same meeting, same 30-min WF-11 cadence), Phase B freeze was waived for an additive-only hotfix.

- 1 new node: `Dedup External-Org Alert` (Code v2, position [2000, 80], `onError: continueErrorOutput`)
- WF-11 node count: 42 → 43
- Uses `$getWorkflowStaticData('global').externalOrgAlertsSeen` keyed by `${conferenceId}:${meetingDate}`
- 60-day TTL trim; fail-open on code errors (error branch routed to Node 8c)
- BQ exempt-row audit path preserved (fan-out from Node 8b to both Dedup and BQ: Build exempt Row)

**Authorization**: Josh (PTO) explicitly waived Phase B freeze after 4 review layers (own review → subagent-verification → Codex → single-brain-plan-reviewer CONDITIONAL-APPROVE with 3 conditions all satisfied). Logged in [SOP Deviations #2](SingleBrain_SOP_Deviations.md).

**Verification deferred**: next WF-11 poll that encounters a recurring external-org meeting should suppress the re-alert. Confirm in handoff 2026-04-21 follow-up.

### Post-Apply Workflow State

Drift gate's S0 node-count finding (42) is now **superseded**. Current WF-11 state: **43 nodes**. Next drift gate (if run) must update S0 expected values.
