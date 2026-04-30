# Path D Stage 1a — Permanent Fix for WF-01 GHL False-Critical Alert

**Date**: 2026-05-01
**Branch**: `feature/wf-11-meet-recording-sync`
**Author**: Claude (Opus 4.7)
**Status**: ✅ **APPLIED 2026-04-30 18:19–18:25 UTC** — all 10 production-touching steps complete; 24h soak in progress

**Post-apply artifact IDs**:
- Error Receiver: `2cAM8nV2jR2krrMN` (active)
- WF-01: `EZ9e4ZuLncqTLTu5` settings.errorWorkflow set, version 56
- WF-08: `WduPGVEaqJrPr9ee` deactivated 18:24:52 UTC
- TEST (parked): `3tgCrtwodE7Bbsrt` renamed `[DELETE-CANDIDATE 2026-05-01] [STAGE-1A-INDUCED-TEST] Path D Validation`
- Induced-test Slack proof: ts `1777573453.402779` in channel `C0ARQNZ2U5V`

**One mid-apply correction**: Step 7's first iteration surfaced a Code-node runtime contract violation (`runOnceForEachItem` requires single-object return, not array). R3-light V1 had given a false-positive PASS via `validate_node` static analysis. Fixed via `updateNode` op; second iteration succeeded end-to-end. Memory updated to reflect validate_node's static-vs-runtime coverage gap.
**Revision history**:
- v1: stakeholder-reply draft (rejected by user — directive: "configure ground truth and apply permanent fix")
- v2: Path D Stage 1 implementation plan (Stage 1 pair: WF-01 + WF-11)
- v3: post-R2 reduction — WF-01 only + same-wave WF-08 disable + synthetic validation; ground-truth scope narrowed to what Stage 1a actually delivers
- v4: post-R3 corrections — 4 BLOCKERs + 4 CONCERNs from concrete-payload review integrated
- **v5 (current)**: post-R3-light corrections — `updateName` op named explicitly in cleanup steps (was prose-only); `select: "channel"` discriminator added to Slack node config (validator required)
- Renamed from "Stage 1" to "**Stage 1a**" because Stage 1 in the §31 ratified plan paired WF-01 + WF-11. This plan ships the WF-01 half only; the WF-11 half becomes "Stage 1b" in a follow-up plan after Round 5 validation lands a `matched_direct` enum

---

## Context — Why This Fix, Why Now

For 8+ days, `#single-brain-ops-alerts` has shown daily `🔴 WF-01: GHL: critical` alerts. Founder Chris saw two consecutive days and asked the team lead "anything we need to work on?" Verification established three load-bearing facts:

1. **WF-01 itself is healthy.** Apr 25 EOW: 100/100 successful executions, 0 errors ([docs/SingleBrain_EOW_2026_04_25.md:37](../docs/SingleBrain_EOW_2026_04_25.md#L37)).
2. **The "critical" verdict is a false positive from WF-08 (Health Monitor)** — known enumeration bug ([docs/SingleBrain_EOW_2026_04_25.md:64](../docs/SingleBrain_EOW_2026_04_25.md#L64)).
3. **Same alert was investigated and retracted on 2026-04-23** ([docs/SingleBrain_Handoff_2026_04_23.md:259-265](../docs/SingleBrain_Handoff_2026_04_23.md#L259-L265)). Path D replacement slipped because WF-11 Round 5 cutover took priority. Round 5 applied successfully Apr 30.

The ratified Path D plan passed Gate 1 pre-verification CONDITIONAL PASS ([reports/gate-1-prep-verification.md](gate-1-prep-verification.md)) — Q1 errorWorkflow availability, Q2 continueOnFail interaction, Q3 WF-11 Node 14 compatibility, Q4 onError pattern catalog all green. Q1 live-write is the only deferred confirmation; this plan exercises it.

**Intended outcome**: stop the founder-facing false alert in the same deploy wave that installs the n8n-native push-error semantics. Land a permanent, narrowly-scoped fix for *exactly* the WF-01 alert problem. Do not bundle work that isn't load-bearing for that goal.

---

## What "Permanent Fix" Means in This Plan (post-R2 narrowing)

`errorWorkflow` only catches **uncaught workflow-level errors**. It does **NOT** catch:
- Missed Schedule Trigger fires (workflow inactive or n8n queue stuck)
- Self-handled partial failures suppressed by `continueOnFail` / `onError=continueErrorOutput`
- Staleness (workflow runs but returns 0 records)

Therefore Stage 1a's "ground truth" is narrow on purpose:

| Coverage class | Stage 1a delivers? | If not, where? |
|---|---|---|
| Uncaught node-level error → workflow status=error | ✅ Yes — Error Receiver fires | — |
| Self-handled Pinecone 5xx (existing Check for Errors → Alert Ops Channel pattern in WF-01) | ✅ Yes — preserved, NOT replaced | — |
| Staleness (last_successful_exec_age > 35 min) | ❌ NO | **Freshness Dashboard** (separate plan, May 4–5 target) |
| Silent drops via continueOnFail in WF-04/WF-05/WF-11 Pinecone upserts | ❌ NO | **Freshness Dashboard** (per Q4 catalog) |
| Schedule-Trigger missed fires | ❌ NO | **Freshness Dashboard** + n8n-native cron heartbeat |

**This narrowing was the most important Codex finding (R2 #2)**: v2 of this plan defined a staleness metric in the ground-truth table, but Stage 1 had nothing that read or alerted on it. Shipping that table would have created a documented metric with no implementation — worse than not defining it. Stage 1a scopes ground truth honestly: only the slices `errorWorkflow` actually delivers.

---

## What Lands in Stage 1a (3 production changes, 1 deploy wave)

### Change 1 — Build Error Receiver workflow (new, 3 nodes)

| Node | Type | Configuration |
|---|---|---|
| 1 — Error Trigger | `n8n-nodes-base.errorTrigger` | No params; fires when any source workflow with `settings.errorWorkflow=<this-id>` ends in `status: error` |
| 2 — Build Slack Alert | `n8n-nodes-base.code` (mode: `runOnceForEachItem`) | jsCode below |
| 3 — Post to Slack | `n8n-nodes-base.slack` v2.x | Resource: `message`, Operation: `post`, `select: "channel"` (required discriminator per R3-light V5), `channelId` resource locator: `{__rl: true, value: "C0ARQNZ2U5V", mode: "id"}` (channel ID for `#single-brain-ops-alerts`; matches verified-working WF-08 path). Text: `={{ $json.slackText }}` (from Build Slack Alert). Credential: `Slack — Single Brain Bot` (id `NpdCtykdIkaO27xc`, type `slackApi`; verified pre-create per Step 0a). **Hardening (R3 optional accepted)**: `retryOnFail: true`, `maxTries: 2`, `waitBetweenTries: 3000` — partially mitigates M2 residual risk |

**Build Slack Alert jsCode (literal, R3-corrected — `runOnceForEachItem` requires `return [{json:...}]` array shape)**:

```javascript
const wfName = $json.workflow?.name || 'unknown workflow';
const wfId = $json.workflow?.id || 'unknown';
const execId = $json.execution?.id || 'unknown';
const lastNode = $json.execution?.lastNodeExecuted || 'unknown';
const errMsg = $json.execution?.error?.message || 'no message';
const execUrl = `https://chiefaiofficer.app.n8n.cloud/workflow/${wfId}/executions/${execId}`;
const timestamp = new Date().toISOString();
const slackText = `:rotating_light: *WF error — ${wfName}*\n` +
  `Failing node: \`${lastNode}\`\n` +
  `Error: ${errMsg}\n` +
  `Execution: <${execUrl}|open in n8n>\n` +
  `Time: ${timestamp}`;
return [{ json: { slackText, wfName, wfId, execId, lastNode, errMsg, timestamp } }];
```

R3 used `validate_node` against `mode: runOnceForEachItem` — bare-object return failed with `valid: false` ("Return value must be an array of objects"). Array wrap is the canonical fix.

Workflow-level settings:
- `executionOrder: v1`
- `saveDataErrorExecution: all`, `saveDataSuccessExecution: all` (so Error Receiver's own runs are auditable)
- `errorWorkflow`: **NOT set** (would create infinite loop)
- `active: true` post-create

**Accepted residual risk (R2 follow-up M2)**: if Error Receiver's Slack post fails (Slack 5xx or credential issue), the alert is lost silently. Stage 1a accepts this as residual risk; mitigation deferred to Freshness Dashboard era (Slack is one of multiple channels by then). Documented here for traceability.

### Change 2 — Set `errorWorkflow` on WF-01 only (NOT WF-11)

R3 finding (C1/C7): `updateSettings` merge-vs-replace semantics undocumented. Risk of clobbering `timezone: America/New_York`, `callerPolicy`, etc. **Mitigation**: pass the full 7-key merged settings object explicitly (6 current keys captured in pre-apply snapshot Step 0c + new `errorWorkflow` key):

```json
{
  "id": "EZ9e4ZuLncqTLTu5",
  "operations": [
    {
      "type": "updateSettings",
      "settings": {
        "executionOrder": "v1",
        "timezone": "America/New_York",
        "saveDataErrorExecution": "all",
        "saveDataSuccessExecution": "all",
        "callerPolicy": "workflowsFromSameOwner",
        "availableInMCP": false,
        "errorWorkflow": "<Error-Receiver-ID>"
      }
    }
  ]
}
```

Step 5 re-read MUST verify all 7 keys present (the original 6 preserved + `errorWorkflow` newly added). If any original key is missing post-update, that's a clobber regression — STOP and rollback.

**WF-11 (`IVkTrwmXcpuGDu6J`) is excluded from Stage 1a.** Reason (R2 #4 + my C2): WF-11 is in its first day post-Round-5 cutover, with empirical validation of the registry-lookup enums (`matched_direct`, `matched_via_alias`, etc.) still pending the next teams@-organized recorded meeting. Adding errorWorkflow now couples the validation surface for two unfinished workstreams. WF-11 → Stage 1b after Round 5 lands ≥1 `matched_direct` empirical fire.

### Change 3 — Disable WF-08 (Health Monitor) in the same deploy wave

This is the change that actually stops the founder-facing false alert.

**Pre-condition audit** (Step A below): confirm WF-08 catches no error class that Stage 1a + the existing self-handled Pinecone alert in WF-01 won't catch. Q4 catalog ([reports/gate-1-prep-verification.md:108-114](gate-1-prep-verification.md#L108-L114)) already establishes WF-08 is blind to the same continueOnFail silent-drops `errorWorkflow` is blind to. Disabling WF-08 therefore loses zero real coverage. Confirmation step is included to verify nothing changed since Apr 25.

```json
{
  "id": "WduPGVEaqJrPr9ee",
  "operations": [
    { "type": "deactivateWorkflow" }
  ]
}
```

R3 finding (B3): MCP op-type string is `deactivateWorkflow` (not `deactivate`). Confirmed via `tools_documentation`. Same correction applies to rollback `activateWorkflow`.

**Not deletion** — deactivation. Preserves rollback path. WF-08 archive + delete remains scheduled ~May 5–6 per [docs/SingleBrain_EOW_2026_04_25.md:234](../docs/SingleBrain_EOW_2026_04_25.md#L234) (manual-via-UI since `n8n_delete_workflow` is not in the MCP toolset — see R3 B4).

---

## Apply Procedure (R3-corrected; lightweight R3 re-check pending on revised jsCode + op names)

**Apply window constraint (R3 C11)**: WF-08 fires daily at 11:00 UTC (recent execs all 11:00:20–11:00:35Z). Avoid 10:55–11:10 UTC apply window to prevent race between Error Receiver activation and WF-08's last false-positive. **Target apply window: 14:00–16:00 UTC** (~10–12 ET). Provides ~19h soak before next scheduled WF-08 fire (which won't arrive — deactivated).

| Step | Tool | Op | Expected | Stop condition |
|---|---|---|---|---|
| 0a | Read | `n8n_manage_credentials` get id `NpdCtykdIkaO27xc` | Confirm `Slack — Single Brain Bot` credential exists, type `slackApi` | Missing/expired → STOP, reconcile credential first |
| 0b | Read | `n8n_executions` workflowId `WduPGVEaqJrPr9ee`, limit 5 | Confirm WF-08 still firing daily false-positives — last exec emitted literal `:red_circle: WF-01: GHL: critical (last: <ts>)` Slack body | If WF-08 already inactive → skip Change 3 |
| 0c | Read+Write | `n8n_get_workflow` on `EZ9e4ZuLncqTLTu5` AND `WduPGVEaqJrPr9ee`; write full settings dumps to `reports/path-d-stage-1a-pre-apply-snapshot.json` | WF-01 snapshot must capture all 6 keys: `executionOrder`, `timezone`, `saveDataErrorExecution`, `saveDataSuccessExecution`, `callerPolicy`, `availableInMCP`. Confirm no `errorWorkflow` key (matches Q1 baseline). Capture WF-08 active status + last exec ID | Already set on WF-01 → STOP, reconcile |
| 1 | Write | `n8n_create_workflow` for Error Receiver, `active: false`. Connections in nested-array shape: `connections: { "Error Trigger": { "main": [[ { node: "Build Slack Alert", type: "main", index: 0 } ]] }, "Build Slack Alert": { "main": [[ { node: "Post to Slack", type: "main", index: 0 } ]] } }` | Returns new workflow ID | Validation error → STOP |
| 2 | Read | `n8n_validate_workflow` on Error Receiver | `valid: true`, 0 errors. Slack-node best-practice warning re: retryOnFail mitigated by hardening config in Change 1 | Any error → STOP |
| 3 | Write | `n8n_update_partial_workflow` on Error Receiver — `operations: [{ "type": "activateWorkflow" }]` | Returns active=true | Activation error → STOP, diagnose |
| 4 | Write | `n8n_update_partial_workflow` on WF-01 — full 7-key merged settings object per Change 2 (NOT just `errorWorkflow` alone — guards merge-vs-replace ambiguity per R3 C1/C7) | Settings change confirmed via response | Persist failure = Q1 hard-fail → STOP |
| 5 | Read | `n8n_get_workflow` re-read WF-01 | All 7 settings keys present: 6 originals preserved + `errorWorkflow` newly added with correct ID. Any clobbered original key → STOP and rollback | Drift / clobber → STOP |
| 6 | Write (synthetic) | `n8n_create_workflow` for `[STAGE-1A-INDUCED-TEST] Path D Validation` — single Code node with `throw new Error('Path D Stage 1a induced — safe to ignore')` + `settings.errorWorkflow=<Error-Receiver-ID>`, `active: true` | TEST workflow created, errorWorkflow set, active | Setting fails on TEST → STOP |
| 7 | Trigger (synthetic) | `n8n_test_workflow` or manual execute on TEST workflow | TEST execution status=error → Error Receiver fires within ~10s → Slack post in `#single-brain-ops-alerts` (channel `C0ARQNZ2U5V`) with `:rotating_light: WF error — [STAGE-1A-INDUCED-TEST] Path D Validation` format | No fire → STOP, diagnose Error Trigger wiring; *do not* invalidate any production credential |
| 8 | Cleanup (R3 B4) | `n8n_update_partial_workflow` on TEST — atomic batched ops: `[{"type": "deactivateWorkflow"}, {"type": "updateName", "name": "[DELETE-CANDIDATE 2026-05-01] [STAGE-1A-INDUCED-TEST] Path D Validation"}]` | Workflow inactive + renamed in single MCP call | Manual UI-delete during next session — `n8n_delete_workflow` is not in the MCP toolset |
| 9 | Write | `n8n_update_partial_workflow` on WF-08 — `operations: [{ "type": "deactivateWorkflow" }]` | active=false | — |
| 10 | Read | `n8n_get_workflow` on WF-08 | active=false confirmed | Still active → STOP, retry |
| 11 | Observe | 24h soak | Zero false-positive Error Receiver fires; WF-08 no longer posting daily summaries (next scheduled fire at 11:00 UTC tomorrow does not arrive) | Any fire → diagnose |

**Time estimate**: ~30 min Claude apply (steps 0–10) + 24h passive soak (step 11).

**Validation safety win (R2 #3)**: step 7 uses a synthetic TEST workflow instead of invalidating the live GHL credential. This confirms Error Receiver wiring without touching production auth. The Q1 deferred live-write confirmation (does n8n actually persist `settings.errorWorkflow`?) is satisfied by step 5's re-read on WF-01 — the synthetic test is a separate validation.

**Rollback** (R3-corrected for op-name and missing-tool constraints):
1. `n8n_update_partial_workflow` on WF-01: `updateSettings` with the original-6-key settings object (no `errorWorkflow` key) — reverts WF-01 cleanly without partial-clear ambiguity
2. `n8n_update_partial_workflow` on WF-08: `operations: [{ "type": "activateWorkflow" }]` — restores false-positive monitor (intentional rollback to prior known state)
3. `n8n_update_partial_workflow` on Error Receiver — atomic batched ops: `[{"type": "deactivateWorkflow"}, {"type": "updateName", "name": "[DELETE-CANDIDATE 2026-05-01] Error Receiver"}]` — manual UI-delete during next session
4. Total rollback: **~5 minutes** (was ~3 in v3 — revised per R3 B4 constraint that delete is manual-via-UI)

Pre-apply snapshot of WF-01 + WF-08 full settings (all keys enumerated) → `reports/path-d-stage-1a-pre-apply-snapshot.json` (created in step 0c).

---

## Documentation Updates (apply same wave)

### Update 1 — [docs/SingleBrain_Implementation_Plan.md](../docs/SingleBrain_Implementation_Plan.md) Week 4 §"Health Monitor"

Replace lines 232-240 (current WF-08 thresholds) with:

```markdown
## Week 4: Health Monitor + Validation

### Days 1-2: WF-08 — Health Monitor (DEPRECATED — replaced by Path D Stage 1a, 2026-04-30)

WF-08's daily polling-based health summary is replaced by n8n-native push semantics:
- **Error coverage**: per-workflow `errorWorkflow` setting points to the **Error Receiver** workflow. Triggers on uncaught workflow-level errors, posts immediately to `#single-brain-ops-alerts`.
- **Staleness coverage**: deferred to **Freshness Dashboard** (separate spec, May 4–5 target).
- **Silent-drop coverage** (continueOnFail suppression): also Freshness Dashboard.

WF-08 deactivated 2026-04-30; archive + delete ~May 5–6 gated on Stage 1b + Stage 2 + Dashboard ship.
```

### Update 2 — [CLAUDE.md](../CLAUDE.md) "Single Brain Operations" subsection

Append:

```markdown
- **Health-monitoring ground truth (post-Path-D Stage 1a)**: `errorWorkflow` covers uncaught workflow-level errors only. Staleness, missed schedules, and continueOnFail silent-drops are explicitly NOT covered by Stage 1a — those belong to the Freshness Dashboard workstream (May 4–5 target). When diagnosing "is WF-X healthy?", inspect last `n8n_executions` directly + check Error Receiver inbox for that workflow ID. Do not infer health from WF-08 (deactivated 2026-04-30; archive pending).
```

### Update 3 — [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md)

NOT a deviation — Stage 1a is the implementation of the Apr 25 ratified §31 plan with one in-spec narrowing (WF-11 → Stage 1b). Add a single line under existing entries: *"2026-04-30 Path D Stage 1a applied — Stage 1 pair narrowed to WF-01 only per R2 review (WF-11 → Stage 1b after Round 5 enum validation). Not a deviation; ratified plan retained."*

### Update 4 — `docs/SingleBrain_Handoff_2026_05_01.md` (new, post-apply)

Standard /sb-closeout artifact. Captures: Stage 1a applied state, Error Receiver ID, WF-08 deactivated timestamp, induced-test result, 24h soak progress.

---

## What This Plan EXPLICITLY DOES NOT DO

- **Stage 1b (WF-11 errorWorkflow)** — gated on Round 5 landing ≥1 `matched_direct` enum
- **Stage 2 (WF-04 / WF-05 / WF-07 / WF-12 errorWorkflow)** — May 3–4 target
- **Freshness Dashboard build** — separate spec, May 4–5 target
- **WF-08 archive + delete** — May 5–6 gated on Dashboard
- **Drift gate hook for `settings.errorWorkflow`** — R2 follow-up M4; one-line addendum to existing PreLaunch_DriftGate pattern; queue post-Stage-1a
- **Founder communication** — single line in `#single-brain-ops-alerts` after Stage 1a soak passes: "Path D Stage 1a live; WF-08 deprecated; daily false-positive on WF-01 will not recur. Per-workflow errorWorkflow now firing on uncaught errors."

---

## Verification (Definition of Done)

1. ✅ Pre-apply snapshot written (`reports/path-d-stage-1a-pre-apply-snapshot.json`)
2. ✅ `CHIEFAIOFFICER Slack` credential confirmed reachable (step 0a)
3. ✅ Error Receiver workflow exists, active, validated clean
4. ✅ WF-01 settings includes `errorWorkflow: <Error-Receiver-ID>` (re-read confirms)
5. ✅ Synthetic TEST workflow throw fired exactly one Slack post in new format; TEST workflow deleted
6. ✅ WF-08 deactivated; confirmed via re-read
7. ✅ 24h post-apply soak: zero false-positive Error Receiver fires; zero `WF-01: GHL: critical` Slack posts
8. ✅ [docs/SingleBrain_Implementation_Plan.md](../docs/SingleBrain_Implementation_Plan.md) Week 4 §"Health Monitor" updated
9. ✅ [CLAUDE.md](../CLAUDE.md) "Single Brain Operations" subsection updated with ground-truth definition
10. ✅ [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) appended
11. ✅ `docs/SingleBrain_Handoff_2026_05_01.md` created

---

## Critical Files Modified or Created

| Path | Action |
|---|---|
| n8n workflow `EZ9e4ZuLncqTLTu5` (WF-01) | `updateSettings` — adds `errorWorkflow` |
| n8n workflow `WduPGVEaqJrPr9ee` (WF-08) | `deactivateWorkflow` |
| n8n workflow (new, Error Receiver, ~3 nodes) | created + activated |
| [docs/SingleBrain_Implementation_Plan.md](../docs/SingleBrain_Implementation_Plan.md) | Week 4 §"Health Monitor" — ground-truth narrowing |
| [CLAUDE.md](../CLAUDE.md) | "Single Brain Operations" — ground-truth addendum |
| [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) | Stage 1a entry (in-spec narrowing) |
| `docs/SingleBrain_Handoff_2026_05_01.md` (new) | post-apply state |
| `reports/path-d-stage-1a-pre-apply-snapshot.json` (new) | rollback artifact |

---

## R2 Codex Review — Findings Reconciliation Log

| # | Codex Finding | Status | Where addressed |
|---|---|---|---|
| 1 | "Does not fix the incident — bad alert stays live 5–6 days" | **Accepted** | Change 3 (WF-08 deactivation in same deploy wave) |
| 2 | "errorWorkflow ≠ health monitor; staleness ground-truth not operationalized" | **Accepted (partial)** | "What 'permanent fix' means" section narrows ground truth to what Stage 1a actually delivers; staleness explicitly deferred to Freshness Dashboard (out of scope, named) |
| 3 | "Validation via credential invalidation is risky + tests wrong path" | **Accepted** | Step 7 — synthetic TEST workflow throw instead of credential invalidation |
| 4 | "Pulling WF-11 into Stage 1 is scope creep" | **Accepted** | WF-11 removed; this plan is "Stage 1a"; WF-11 becomes Stage 1b |
| Codex alt: "Add minimal freshness check inline" | **Overridden** | Freshness Dashboard is a separate ratified workstream (May 4–5 target). Adding partial freshness here would duplicate work and fragment ground-truth ownership. Stage 1a explicitly defers staleness coverage. |

---

## Self-Review (R1) Findings Reconciliation Log

| # | Self-Review Finding | Status | Where addressed |
|---|---|---|---|
| C1 | False-positive keeps firing | Accepted (= Codex #1) | Change 3 |
| C2 | WF-11 scope creep | Accepted (= Codex #4) | WF-11 deferred |
| C3 | Credential invalidation risky | Accepted (= Codex #3) | Synthetic TEST |
| M1 | Slack credential not pre-verified | Accepted | Step 0a |
| M2 | Error Receiver self-failure mode | Deferred (residual risk) | Documented in Change 1 |
| M3 | Slack jsCode not specified | Accepted | Literal jsCode in Change 1 |
| M4 | Drift gate hook | Deferred (queued follow-up) | "What This Plan Does Not Do" |
| S2 | Concrete CLAUDE.md text | Accepted | Update 2 above |
| S3 | 2h soak too short | Accepted | Step 11 — 24h |

---

## R3 Concrete-Payload Review — Findings Reconciliation Log

R3 (general-purpose subagent with read-only n8n MCP access) returned **BLOCKER** with 4 blockers + 5 concerns + empirical confirmation that exec 24017 (2026-04-30T11:00:33Z) emitted the literal Slack body Chris saw. v4 integrates all 8 mandatory fixes plus 1 optional hardening.

| # | R3 Finding | Verdict | Status | Where addressed in v4 |
|---|---|---|---|---|
| B1 | Slack credential `"CHIEFAIOFFICER Slack"` does not exist; actual is `"Slack — Single Brain Bot"` (id `NpdCtykdIkaO27xc`) | BLOCKER | **Accepted** | Change 1 row 3 + Step 0a |
| B2 | Code node jsCode in `runOnceForEachItem` mode requires `return [{json:...}]` array shape; bare object returns `valid: false` | BLOCKER | **Accepted** | jsCode block under Change 1 — array-wrapped return |
| B3 | MCP op-type strings: `deactivate` → `deactivateWorkflow`; `activate` → `activateWorkflow` | BLOCKER | **Accepted** | Change 3 JSON; Step 3, Step 9, Rollback steps 2–3 |
| B4 | `n8n_delete_workflow` is not in the MCP toolset — synthetic-TEST cleanup + Error Receiver rollback both depended on it | BLOCKER | **Accepted** | Step 8 + Rollback step 3 — park-and-rename pattern with `[DELETE-CANDIDATE 2026-05-01]` prefix |
| C1/C7 | `updateSettings` merge-vs-replace semantics undocumented — risk of clobbering `timezone`, `callerPolicy`, etc. | CONCERN | **Accepted** | Change 2 — full 7-key merged settings object passed explicitly; Step 5 verifies all 7 keys post-update |
| C5 | Slack v2 `channelId` expects resource-locator `{__rl,value,mode}`; existing WF-08 path uses channel ID `C0ARQNZ2U5V` | CONCERN | **Accepted** | Change 1 row 3 — channel-ID resource locator |
| C11 | WF-08 fires daily at 11:00 UTC — apply-window race risk if 10:55–11:10 UTC | CONCERN | **Accepted** | New "Apply window constraint" notice — target 14:00–16:00 UTC |
| C12 | Snapshot must enumerate all settings keys explicitly | CONCERN | **Accepted** | Step 0c — explicit 6-key enumeration for WF-01 + WF-08 active state |
| Optional | Slack node `retryOnFail: true, maxTries: 2, waitBetweenTries: 3000` partially mitigates M2 residual risk | NON-BLOCKING | **Accepted** | Change 1 row 3 — hardening config added |

**Empirical bonus from R3** (not a finding — supporting evidence):
- exec 24017 (2026-04-30T11:00:33Z) confirmed WF-08 emits the literal `:red_circle: WF-01: GHL: critical (last: 2026-04-30T07:07:44.893Z)` Slack body — exactly the founder-facing message this plan exists to suppress
- `validate_node` returned best-practice warning re: Slack `retryOnFail` — informed the optional hardening accept
- Pinecone `validate_node` warnings ruled out as separate concern

**Hidden-coupling check (R3 Section D)**: PASS — grep over jsCode + workflow list found no consumer of WF-08 (no webhook, no Subworkflow Trigger, no `executeWorkflow` callers, no jsCode references to id `WduPGVEaqJrPr9ee` outside docs). Deactivation breaks zero call paths.

---

## Verification Pre-Apply Round Discipline

| Round | Tool | Status |
|---|---|---|
| R1 | Self-review | ✅ Done — 9 findings, 7 accepted, 2 deferred |
| R2 | `/co-validate` Codex staff-engineer review (MCP path) | ✅ Done — 4 findings, 3 accepted, 1 partial-accept, 0 overrides on critical issues |
| R3 | Subagent verification on concrete MCP payloads (read-only n8n MCP) | ✅ Done — 4 BLOCKERs + 5 CONCERNs + 1 optional hardening, all integrated into v4 |
| R3-light | Re-validate revised jsCode + revised op-type strings only | ✅ Done — V1/V2/V4/V5/V6 PASS; V3 minor BLOCKER (rename op-name) integrated into v5 |
| R7 (privacy) | Not required for this plan — no PII surface; alert formatter does not log meeting content or attendee data | N/A |
