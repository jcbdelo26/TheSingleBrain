# WF-11 Path Z Duplicate-Notification Fix

**Plan file**: `reports/glistening-snacking-finch.md`
**Workflow**: WF-11 Meet Recording Sync — n8n ID `IVkTrwmXcpuGDu6J` — ACTIVE
**Repo branch**: `feature/wf-11-meet-recording-sync`
**Date drafted**: 2026-05-12 (PKT 9:00 PM GMT+8)
**Revised**: 2026-05-12 (PKT 9:35 PM GMT+8) — after heterogeneous claudex-equivalent review (Claude `code-reviewer` + Codex `codex-rescue` in parallel) surfaced 3 CRITICAL + 4 HIGH findings.
**Operator**: askai@chiefaiofficer.com
**Severity**: HIGH (operator-visible Slack spam; Patricia + Ramona attention exhaustion)
**Status**: PLAN MODE — awaiting operator approval before any apply.

## Revision summary (v2)

This v2 supersedes v1 in place. The original v1 had the following blocking issues, all addressed in v2:

| Finding | Severity | Reviewer | Fix in v2 |
|---|---|---|---|
| Return-shape ambiguity (`[$input.item]` in `runOnceForEachItem`) | CRITICAL | Both | Phase 0.5 added: live-mode-field probe on Node 13a + Node 14a BEFORE writing Node 14b's jsCode. Node 14b inherits whatever production mode + return-shape Node 13a uses. |
| Synthetic-fire sequenced BEFORE node exists | CRITICAL | Both | Phase 3.3 split: 3.3a static validate_node pre-apply (necessary), 3.3b synthetic-fire moved to Phase 4.5 (post-apply, with auto-rollback trigger on failure). |
| Null-fileId silent pass-through recreates the bug | CRITICAL | Codex | Node 14b jsCode hardened: missing `fileId` quarantines item to a no-op error branch (throws explicit error, caught by errorWorkflow) instead of silent pass-through. |
| Active workflow not deactivated during apply | HIGH | Both | Phase 4.0 added: deactivate WF-11 → confirm no in-flight execs → apply 4-op call → verify → reactivate. ~90s downtime window. |
| Atomicity unverified | HIGH | Both | Phase 4.1 added: post-apply structural check is now blocking; failure triggers Phase 7 rollback before any synthetic fire. |
| Probe 1 only catches Promote, misses Reject + multi-promote | HIGH | Claude | Phase 6.1 expanded: query ALL WF-11b-Commands execs in window, extract tuple list of (ts, action_id, operator), handle multi-action cases. |
| BQ probe uses title LIKE, not fileId-exact | HIGH | Codex | Phase 6.3 query rewritten to filter by `recording_file_id =` (exact) with title as secondary verification only. |
| Gate-failure fallback undefined | HIGH | Claude | Phase 6.4.1 added: explicit fallback = post operator-alert DM + log to audit JSON + halt with BLOCKED verdict. |
| PII / R7 compliance round missing | HIGH | Codex | Phase 2.5 added: R7 `privacy-compliance-checker` agent review of chat.update sweep before Phase 6.6. |
| Acceptance criteria insufficient | MEDIUM | Both | Acceptance criterion (a) expanded: also require zero new Pinecone records + zero new BQ rows for the fileId post-apply. |
| Synthetic fixture realism (Node 8 §20.4 rewrite path) | MEDIUM | Both | Phase 4.5 fixture spec hardened: explicit assertions that the item reaching Node 14a-IF has `copiedFileId=null` AND `skipDriveOps=true`. |
| Rollback leaves synthetic fileId in processedFiles | MEDIUM | Codex | Phase 7 expanded: synthetic-fixture fileId is explicitly removed from `staticData.processedFiles` post-rollback via a one-shot scratch workflow. |
| `includes` permanently suppresses legitimate reprocessing | MEDIUM | Codex | Phase 1 jsCode clarification: Path Z items only embed once per fileId by design; if Meet updates a recording, the new file gets a new fileId (Drive copy semantics). Documented + cross-checked. |
| Wrong citation (`feedback_validate_node_pre_apply.md` for action_id) | LOW | Claude | Phase 6.1 citation corrected to `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` §9. |
| Commit ordering: plan should land first | MEDIUM | Codex | Phase 8 sequence reordered: plan file first, then PRE-SNAPSHOT (committed at apply-time, not plan-authoring-time), then audit. |
| `validateOnly` baseline warning count assumed | MEDIUM | Claude | Phase 3.2.1 added: run `validateOnly` with addNode-only first to capture Node 14b's expected baseline warning count, then full 4-op. |
| Pre-filled `operator_authorization` is premature | NIT | Claude | Phase 5 audit JSON schema updated: field stays `<pending>` until apply is authorized. |

---

## Context

WF-11 has been posting **duplicate PM Review DMs every 30 minutes** to `#single-brain-ops-alerts` for the same Meet recording ("CAIO Client Fulfillment | Team Mastermind 2026-05-11"). Operator screenshots show **14+ identical DMs across a ~7-hour window** (2:30 / 3:00 / 3:30 / 4:30 / 5:00 / 5:30 AM + 7:30 / 8:00 / 8:30 / 9:00 AM and continuing), exactly matching the WF-11 cron cadence. One of the early duplicates was already **Promoted by `jcbdelossantos.va`** (visible at top of screenshot 1), yet the cron kept re-firing the same notification AFTER the promote.

**Self-heal time (Codex LOW + Claude NIT correction)**: bug would NOT necessarily self-heal in 24-36h. Calendar API `updatedMin` semantics mean an event stays in the 48h lookback window as long as its `updated` timestamp is recent. Google Meet's async transcript/recording finalization can update the event timestamp, potentially keeping the event in the window indefinitely. Worst case is **up to 48h from the LAST `updated` timestamp**, and that timestamp may keep refreshing while Meet finalizes. The fix is therefore not deferrable on "self-heal" grounds.

**Why this is happening now**: The 2026-05-11 Phase B fix (commit `83a40cc`) added a single connection `Node 14a-IF FALSE → Node 16 (OpenAI Embedding)` to close the Node 14a-IF FALSE dead-end silent-drop bug. That fix is structurally correct — Path Z items (metadata-only: `copiedFileId=null`, `skipDriveOps=true`) now reach the embedding + Slack pipeline. **But it exposed a pre-existing architectural gap**: the only two `Mark Processed` write nodes in WF-11 are **Node 13a** (matched path, reads via Node 13 short-circuit) and **Node 14a** (unmatched-with-copy path, reaches via Node 14). Path Z's `Node 14a-IF FALSE → 16 → 17 → 18 → 18a → 18b → 19` flow **never traverses any Mark Processed write**. Node 19 only updates `lastRun` + `_loopCount`; the audit at [active/verification/wf11-node14a-fix-applied-2026-05-11.json:52](../active/verification/wf11-node14a-fix-applied-2026-05-11.json) line 52 incorrectly claims Node 19 also updates `processedFiles` — the actual jsCode inspection at [reports/r3-pre-apply-checklist.md:197-207](r3-pre-apply-checklist.md) shows only Node 13a and Node 14a push to the dedupe set.

Result: every 30-min cron tick, Node 6 reads `staticData.processedFiles`, doesn't find this fileId, lets it pass, the full pipeline fires, and Patricia + Ramona get another identical DM. The 1:1 ratio of cron ticks (14 over 7 hours) to duplicate DMs (14) is the smoking gun — Node 19 IS firing (otherwise the lastRun cursor wouldn't advance and we'd see exponentially more), but `processedFiles` isn't being written on Path Z.

**Intended outcome**:
1. Insert a `Mark Processed (metadata-only)` write between `Node 14a-IF FALSE` and `Node 16` so Path Z items write their `fileId` to `staticData.processedFiles` exactly like Node 13a/14a do on the other branches.
2. Clean up the existing 12+ unpromoted duplicate DMs via `chat.update` (NOT delete — audit-trail integrity) while preserving the one Promoted DM and the most recent unpromoted "active card."
3. Future Path Z items get exactly one DM each, full stop.

**Bug class precedent**: Same RED-on-mutation discipline pattern as Krez Phase 1 (2026-05-07) + WF-11 chat.update remediation (2026-05-11) — both are operator-visible state mutations requiring a 3-probe gate before corrective writes. See [docs/SingleBrain_PreFlight_LiveSurface_Gate.md](../docs/SingleBrain_PreFlight_LiveSurface_Gate.md) Receipt #8.

---

## Root Cause (Confirmed via Audit Chain)

**The fix is a one-node insertion**: Node 14b (Mark Processed metadata-only) sitting between `Node 14a-IF FALSE` and `Node 16`. It mirrors Node 13a's jsCode (per [reports/r3-pre-apply-checklist.md:197-207](r3-pre-apply-checklist.md)) with an added `includes` idempotency guard because Path Z can replay during the bug window.

**Evidence ledger**:
- [active/verification/wf11-node14a-deadend-investigation-2026-05-11.json:47-54](../active/verification/wf11-node14a-deadend-investigation-2026-05-11.json) — `D_processedFiles_state`: confirms only Node 13a + Node 14a write to the dedupe set.
- [active/verification/wf11-node14a-fix-applied-2026-05-11.json:34](../active/verification/wf11-node14a-fix-applied-2026-05-11.json) — pre-this-apply `validConnections` baseline = 58 (post-yesterday's fix; +1 from the historical 57).
- [active/verification/wf11-node14a-fix-applied-2026-05-11.json:52](../active/verification/wf11-node14a-fix-applied-2026-05-11.json) — the claim "Node 19 ... processedFiles updates" is **FALSE** per jsCode inspection; this plan does not propagate that error.
- [reports/r3-pre-apply-checklist.md:197-207](r3-pre-apply-checklist.md) — canonical Node 13a jsCode + the `$input.item.json.fileId` upstream-stability guarantee (set by Node 8, preserved through Bypass-Copy via `...item` spread; same guarantee applies to Path Z entering Node 14b).
- [CLAUDE.md:96](../CLAUDE.md) — `addNode` + `addConnection` must be combined in one atomic `update_partial_workflow` call.
- [CLAUDE.md:135](../CLAUDE.md) — `validate_node` has known static-vs-runtime gap on mode-dependent Code-node return shape; synthetic-fire is the only reliable runtime gate.

---

## Phase 0 — Pre-Apply Snapshot + State Probe (~5 min)

### 0.1 Pre-apply workflow snapshot (rollback artifact)

- MCP: `mcp__n8n-direct__n8n_get_workflow id=IVkTrwmXcpuGDu6J mode=full`
- Save to: `active/verification/wf11-pathz-dedupe-fix-2026-05-12-PRE-SNAPSHOT.json`
- Capture: `nodes[]`, `connections`, `staticData.global.processedFiles` (length + first/last 10 entries), `staticData.global.lastRun`, `staticData.global._loopCount`, `staticData.global.recoveredFiles` (if present).

### 0.2 Empirical confirmation that the ricocheting fileId is absent from `processedFiles`

From the snapshot, extract the fileId for "CAIO Client Fulfillment | Team Mastermind 2026-05-11" and confirm it is **NOT** in `staticData.processedFiles`. This is the smoking-gun evidence and goes into the post-fix audit JSON.

### 0.3 BQ + Pinecone ricochet count (audit baseline)

Run BEFORE any mutation so the audit JSON records the exact pre-fix ricochet:

- BQ: `SELECT COUNT(*), MAX(last_updated_at), MIN(discovered_at) FROM conference_ledger WHERE meeting_title LIKE 'CAIO Client Fulfillment | Team Mastermind 2026-05-11%'` — expected: N>1 rows with `processing_status='embedded'` + 1 with `'promoted'`.
- Pinecone `caio-pending-review`: `search-records` with metadata filter on the recording_file_id — expected: N records (one per cron-tick re-fire).
- Pinecone `caio-engagements`: expected: exactly 1 record (the promoted one).

### 0.4 Node 14a-IF and Node 16 spatial positions

From snapshot, capture position vectors for Node 14a-IF and Node 16. Compute Node 14b position as `x = round((x_14a-IF + x_16) / 2)`, `y = y_14a-IF + 40` (40px below the existing edge to avoid label overlap on the canvas).

### 0.5 Live mode + return-shape probe on Node 13a + Node 14a (NEW — addresses CRITICAL #1)

**Why**: CLAUDE.md:135 says "n8n Code-node return shape is mode-dependent (`runOnceForAllItems` → `[{json:{...}}, ...]`; `runOnceForEachItem` → `{json:{...}}`), and `validate_node` won't catch a mismatch." Node 13a's canonical jsCode at [reports/r3-pre-apply-checklist.md:197-207](r3-pre-apply-checklist.md) shows `return [$input.item]` (array return). If Node 13a is running in `runOnceForEachItem` mode, the array-return is a legacy local convention that works in production despite the memory-entry warning. If Node 13a is running in `runOnceForAllItems` mode, the array-return is the correct shape. Either way, Node 14b MUST match Node 13a's actual production mode + return shape.

**Procedure**:
1. From the Phase 0.1 snapshot (or via `n8n_get_workflow id=IVkTrwmXcpuGDu6J mode=full`), extract `nodes[].parameters.mode` for `Node 13a - Mark Processed (matched)` AND `Node 14a - Mark Processed (unmatched)`. Confirm both nodes' mode + jsCode return-shape.
2. Cross-check: Node 13a and Node 14a MUST use the same mode (they are both Mark-Processed sibling writes). If they differ, STOP and surface to operator — that's a pre-existing inconsistency outside this fix's scope.
3. Record the observed mode + return shape in the audit JSON at `verification.live_mode_probe`. This is the canonical reference for Node 14b's jsCode.

**Pass criterion**: Node 13a + Node 14a have identical `parameters.mode`. Node 14b's jsCode in Phase 1 will be UPDATED to match this observed mode exactly (not the v1 draft's assumption).

**Fail action**: STOP. The mode-mismatch between Node 13a and Node 14a is a separate bug that must be triaged before this fix can proceed safely.

---

## Phase 1 — R1 Subagent Code-Mechanics Review (~5 min)

Dispatch a `general-purpose` subagent to verify byte-semantic parity between Node 14b's jsCode and Node 13a's canonical pattern.

**Node 14b jsCode (verbatim — single source of truth) — v2 HARDENED**:

```javascript
// Node 14b - Mark Processed (metadata-only)
// Mode: <MATCHES Node 13a's parameters.mode per Phase 0.5 probe — see audit JSON live_mode_probe>
// Return shape: <MATCHES Node 13a's observed return shape per Phase 0.5 probe>
// Sibling writers: Node 13a (matched path), Node 14a (unmatched-with-copy path). This node covers Path Z (metadata-only).

const staticData = $getWorkflowStaticData('global');
if (!staticData.processedFiles) staticData.processedFiles = [];

const fileId = $input.item.json.fileId;

// HARDENING (Codex CRITICAL #3): missing/empty fileId on Path Z item is a structural anomaly,
// not a benign edge. Silent pass-through here recreates the very ricochet bug being fixed.
// Throw — errorWorkflow catches uncaught throws and emits a Slack alert to #single-brain-ops-alerts.
if (typeof fileId !== 'string' || fileId.length === 0) {
  throw new Error(
    'Node 14b: Path Z item reached Mark Processed (metadata-only) with missing/empty fileId. ' +
    'Item json keys: ' + Object.keys($input.item.json || {}).join(',') + '. ' +
    'Upstream contract violation — investigate Node 8 / Bypass-Copy item shape.'
  );
}

// Idempotency guard: dedupe set may already contain this fileId from a partial earlier run
// during the bug window. Guard prevents duplicate entries inflating the 1000-cap window.
if (!staticData.processedFiles.includes(fileId)) {
  staticData.processedFiles.push(fileId);
}

// Rolling-window cap — match Node 13a's slice(-1000) pattern.
if (staticData.processedFiles.length > 1000) {
  staticData.processedFiles = staticData.processedFiles.slice(-1000);
}

return <SHAPE-MATCHED-TO-NODE-13a>; // Phase 0.5 probe decides: `[$input.item]` or `$input.item`
```

**Differences from Node 13a** ([reports/r3-pre-apply-checklist.md:197-207](r3-pre-apply-checklist.md)):
- Node 13a writes unconditionally via `processedFiles.push($input.item.json.fileId)`.
- Node 14b adds (a) **explicit `typeof === 'string' && length > 0` validation + throw** on missing/empty fileId (CRITICAL #3 fix — replaces silent pass-through), (b) **`if (!includes(fileId))` idempotency guard** preventing duplicate dedupe entries.
- Why the throw, not silent pass: silent pass-through preserves the bug — item still reaches Node 18b Slack and posts another duplicate DM. Throw causes the item to fail loudly via errorWorkflow `2cAM8nV2jR2krrMN` (per CLAUDE.md "Health-monitoring ground truth"), which posts an alert to `#single-brain-ops-alerts` so the operator sees the upstream contract violation immediately.
- **Cross-check on "permanently suppresses legitimate reprocessing"** (Codex MEDIUM): Path Z items only embed once per fileId by design. If Google Meet finalizes a recording update, the new file gets a new fileId (Drive copy semantics — each new recording is a separate Drive file with a new Drive ID). So `includes()` does NOT block legitimate reprocessing of the SAME logical recording, because there's no such case in this pipeline.
- Same rolling-window cap `slice(-1000)`.
- Mode + return shape: **inherited from Phase 0.5 live probe**, not assumed.

**R1 pass criterion**: subagent confirms (a) the typeof+length check correctly identifies missing/empty fileId, (b) the throw propagates to errorWorkflow correctly, (c) the includes guard is idempotent, (d) the rolling cap matches Node 13a's slice(-1000), (e) mode + return shape match Phase 0.5 probe output exactly.

---

## Phase 2 — R2 Codex Adversarial Co-validation (~10 min)

Invoke Codex via `/codex:rescue` with adversarial review prompt covering:

1. **Race condition**: two cron ticks writing concurrently. n8n's `$getWorkflowStaticData('global')` serializes per workflow execution; not truly concurrent. The `includes` guard is defense-in-depth.
2. **Null `fileId` on Path Z items**: `fileId` is set by Node 8 and preserved through Bypass-Copy via `...item` spread (per [r3-pre-apply-checklist.md:207](r3-pre-apply-checklist.md)). Guard `if (fileId && ...)` short-circuits null safely.
3. **Double-write via TRUE+FALSE fork**: Node 14a-IF TRUE requires `copiedFileId notEmpty AND skipDriveOps notEquals true`. Path Z (`copiedFileId=null, skipDriveOps=true`) cannot satisfy TRUE; routing is mutually exclusive. Even if it could, the `includes` guard makes double-write idempotent.
4. **Rolling cap during burst**: same `slice(-1000)` as Node 13a; identical behavior.

**R2 pass criterion**: Codex returns zero HIGH-severity findings. Document any MEDIUM/LOW in the audit JSON with accept/reject decision.

---

## Phase 3 — R3 Static + Synthetic-Fire Runtime Gate (~10 min)

### 3.1 Static `validate_node`

- MCP: `mcp__n8n-direct__validate_node` with `nodeType=n8n-nodes-base.code`, `config.jsCode=<verbatim Node 14b jsCode>`, `config.mode="runOnceForEachItem"`.
- Pass criterion: `valid: true`. Necessary but **not sufficient** per [CLAUDE.md:135](../CLAUDE.md).

### 3.2 `validateOnly` preflight on the full atomic payload

- MCP: `mcp__n8n-direct__n8n_update_partial_workflow id=IVkTrwmXcpuGDu6J validateOnly=true operations=<Phase 4 payload>`.
- Pass criterion: `valid: true`, `operationsToApply: 4`. Expected warnings: only the 70 pre-existing false-positives documented at [wf11-node14a-fix-applied-2026-05-11.json:27-34](../active/verification/wf11-node14a-fix-applied-2026-05-11.json) (Node 4 primitive-return, Bypass-Copy bracket FPs, Dedup External-Org onError config). **No new warning class.**

### 3.3 (REMOVED IN V2) Synthetic-fire sequencing was inverted in v1

**v1 had this as a pre-apply gate. CRITICAL #2 reviewer finding: Node 14b doesn't exist until Phase 4 apply, so synthetic-fire CANNOT execute against it pre-apply.** Phase 3.3 is now split into two parts: 3.3a (pre-apply static check, below) and 4.5 (post-apply synthetic-fire, after the apply). See Phase 4.5.

### 3.3a Pre-apply static-only check on the constructed jsCode (~1 min)

- Run `mcp__n8n-direct__validate_node` with the FINAL Phase 0.5-derived Node 14b jsCode + mode. Pass criterion: `valid: true`.
- This is necessary but not sufficient (CLAUDE.md:135 gap acknowledged). The sufficient runtime gate is Phase 4.5 post-apply synthetic-fire with auto-rollback on failure.

---

## Phase 2.5 — R7 Privacy-Compliance Review (NEW — ~5 min)

Per CLAUDE.md "for PII/compliance workflows specifically, add R7 (`privacy-compliance-checker` agent) as a 4th round." The Phase 6 `chat.update` sweep mutates operator-visible state containing participant emails (anna@ / daya@ / ramona@ / patricia@ / tina@ — PII). R7 reviews:

1. Does Slack `chat.update` edit-history retention create a CalECPA/BIPA/GDPR Art. 17 erasure surface that would require subsequent `chat.delete` at DSAR time? Or does the updated `[DUPLICATE — superseded]` text satisfy data-minimization on its own?
2. The 14 duplicate DMs each contain the same 5-email attendee list. If a DSAR is filed by any of those attendees, does the chat.update'd message count as a "data store" requiring erasure?
3. Does removing action buttons via blocks-replacement break any retroactive operator-action audit trail that legal would require?

**R7 pass criterion**: privacy-compliance-checker returns a verdict + a recommendation note. Either (a) "chat.update is sufficient for DSAR compliance" or (b) "chat.update is interim; DSAR triggers chat.delete on edit-history." Record the verdict in `verification.R7_privacy_compliance` in the audit JSON. If (b), add a tracker entry to [docs/SingleBrain_DecisionActionTracker.md](../docs/SingleBrain_DecisionActionTracker.md) so future DSAR processes know to `chat.delete` these specific ts values.

---

## Phase 4.0 — Deactivate WF-11 BEFORE Apply (NEW — addresses HIGH #4 + #5)

**Why**: WF-11 is ACTIVE and fires every 30 min. Phase 4's `removeConnection` mid-flight could orphan a live execution. Yesterday's fix landed without deactivation but only because Path Z items were dead-ending anyway. Now Path Z items DO flow downstream, so a mid-flight collision is real.

**Procedure**:
1. Confirm no in-flight execution: `mcp__n8n-direct__n8n_executions workflowId=IVkTrwmXcpuGDu6J status=running,waiting`. Pass criterion: zero results.
2. If any in-flight exec found: wait for completion (poll every 10s, max 5 min). If still running after 5 min, surface to operator.
3. Deactivate: `mcp__n8n-direct__n8n_update_partial_workflow id=IVkTrwmXcpuGDu6J operations=[{type:'setActive', active:false}]` — or whichever MCP op pattern n8n exposes. If no direct deactivate op exists, manually deactivate via n8n UI as operator step and confirm via `n8n_get_workflow`.
4. Re-confirm zero in-flight execs (deactivation is async; could be queued execs).
5. Proceed to Phase 4 atomic apply.

**Window estimate**: ~60-90 seconds total downtime. The Calendar API 48h lookback ensures any meeting deferred past this window will be picked up on the next active cron tick.

**Reactivation**: Phase 4.1 below.

---

## Phase 4 — Atomic Apply (~2 min)

**Single atomic MCP call** per [CLAUDE.md:96](../CLAUDE.md) (`addNode` + `addConnection` combined):

```
mcp__n8n-direct__n8n_update_partial_workflow
  id: IVkTrwmXcpuGDu6J
  validateOnly: false
  operations: [
    {
      type: "addNode",
      node: {
        name: "Node 14b - Mark Processed (metadata-only)",
        type: "n8n-nodes-base.code",
        typeVersion: 2,
        position: [<x_14b>, <y_14b>],
        parameters: {
          mode: "runOnceForEachItem",
          jsCode: "<verbatim Phase 1 Node 14b jsCode, JSON-escaped>"
        }
      }
    },
    {
      type: "removeConnection",
      source: "Node 14a-IF - Has copiedFileId?",
      target: "Node 16 - OpenAI Embedding",
      sourceOutput: 1,
      targetInput: 0
    },
    {
      type: "addConnection",
      source: "Node 14a-IF - Has copiedFileId?",
      target: "Node 14b - Mark Processed (metadata-only)",
      sourceOutput: 1,
      targetInput: 0
    },
    {
      type: "addConnection",
      source: "Node 14b - Mark Processed (metadata-only)",
      target: "Node 16 - OpenAI Embedding",
      sourceOutput: 0,
      targetInput: 0
    }
  ]
```

**Exact node display names** (do not mistype — silent no-op risk):
- IF node: `Node 14a-IF - Has copiedFileId?` (per [wf11-node14a-fix-applied-2026-05-11.json:14](../active/verification/wf11-node14a-fix-applied-2026-05-11.json))
- Embed node: `Node 16 - OpenAI Embedding`
- New node: `Node 14b - Mark Processed (metadata-only)`

**Post-apply structural verification** (immediate, BLOCKING — HIGH #2 fix):
- `mcp__n8n-direct__n8n_get_workflow id=IVkTrwmXcpuGDu6J mode=structure`
- Confirm: `Node 14a-IF` main[1] → `Node 14b` (single edge); `Node 14b` main[0] → `Node 16` (single edge); `Node 14a-IF` main[1] → `Node 16` is **absent**.
- Confirm `validConnections` = **59** (baseline 58 from yesterday's fix; this apply removes 1 + adds 2 = net +1).
- **If ANY of the three connection assertions fail, execute Phase 7 rollback IMMEDIATELY before Phase 4.1 reactivation.** This is the atomicity-failure fallback the reviewers flagged.

---

## Phase 4.1 — Reactivate WF-11 (~30s)

Only after Phase 4 post-apply structural verification PASSES:
1. `mcp__n8n-direct__n8n_update_partial_workflow id=IVkTrwmXcpuGDu6J operations=[{type:'setActive', active:true}]` (or operator-side UI reactivation).
2. Confirm active via `n8n_get_workflow`.
3. Note in audit JSON: total apply-window downtime in seconds.

---

## Phase 4.5 — Post-Apply Synthetic-Fire Runtime Gate (~10 min — addresses CRITICAL #2)

**This is the MANDATORY runtime gate**, moved here from v1's Phase 3.3 because Node 14b only exists post-Phase-4. Per CLAUDE.md:135, this is the only reliable check for mode-dependent runtime surfaces.

**Fixture spec** — must reach Node 14a-IF with `copiedFileId=null` AND `skipDriveOps=true`:
- Organizer: `c_<synthetic-hash>@group.calendar.google.com` (forces Node 8 §20.4 organizer-rewrite path → tina@ → Bypass-Copy branch).
- Attendees: single attendee from unregistered domain (`synthetic-pathz-2026-05-12@example.invalid`) — forces Node 12b FALSE.
- Recording: synthetic fileId `synthetic-pathz-<UTC-timestamp>` NOT in `staticData.processedFiles`.
- Invocation: `mcp__n8n-direct__n8n_test_workflow id=IVkTrwmXcpuGDu6J` with fixture injected at Node 4.

**Runtime pass criteria (ALL must hold)** — checked via exec trace:
1. **Item shape at Node 14a-IF**: log/inspect item entering Node 14a-IF has `copiedFileId === null` AND `skipDriveOps === true`. If not, the fixture doesn't reach Path Z and the test is invalid — refine fixture and retry.
2. Node 14b fires exactly once.
3. Post-fire `staticData.processedFiles` contains the synthetic `fileId`.
4. `_loopCount` increments by exactly +1 (Node 19 fired once).
5. Node 18b posted exactly one Slack DM (synthetic-prefixed title for easy cleanup).
6. Re-fire the same fixture: Node 14b's `includes` guard short-circuits (length unchanged) AND Node 6's filter excludes the synthetic fileId on the next natural tick (no second DM).
7. Stress test (Codex MEDIUM): fire a fixture with empty-string fileId. Expected: Node 14b throws "Path Z item reached Mark Processed (metadata-only) with missing/empty fileId" — errorWorkflow receives the alert. Confirms CRITICAL #3 fix.

**Fail action**: STOP, execute Phase 7 rollback (which includes scrubbing the synthetic fileId from `staticData.processedFiles`), then surface to operator.

---

## Phase 5 — Audit Trail JSON (~5 min)

Write `active/verification/wf11-pathz-dedupe-fix-2026-05-12.json` with full provenance. Required schema:

```
{
  "audit_type": "WF-11 Path Z duplicate-DM fix — Node 14b Mark Processed (metadata-only)",
  "fired_at": "<ISO8601 UTC>",
  "operator_authorization": "<pending — fill at apply time, NOT at plan-authoring time>",
  "bug_root_cause_reference": "active/verification/wf11-node14a-deadend-investigation-2026-05-11.json line 47-54",
  "predecessor_fix_reference": "active/verification/wf11-node14a-fix-applied-2026-05-11.json (commit 83a40cc)",
  "audit_correction": "wf11-node14a-fix-applied-2026-05-11.json line 52 incorrectly stated Node 19 updates processedFiles; this plan corrects that claim",
  "duplicate_dm_evidence": {
    "cron_cadence_minutes": 30,
    "observed_window_hours": 7,
    "observed_duplicate_count": <N from Phase 0.3>,
    "ratio_1_to_1_proves_node19_firing_processedFiles_not_updating": true,
    "affected_recording": "CAIO Client Fulfillment | Team Mastermind 2026-05-11",
    "fileId_pre_fix_in_processedFiles": false,
    "one_duplicate_already_promoted_by": "jcbdelossantos.va",
    "promoted_dm_screenshot_ref": "screenshot 1 top"
  },
  "fix_summary": {
    "description": "Inserted Node 14b between Node 14a-IF FALSE and Node 16 to write fileId to staticData.processedFiles on Path Z items",
    "operations": "<verbatim 4-op payload from Phase 4>",
    "pre_apply_snapshot_path": "active/verification/wf11-pathz-dedupe-fix-2026-05-12-PRE-SNAPSHOT.json",
    "applied_at_utc": "<ISO8601>",
    "validateOnly_preflight": { "valid": true, "operationsToApply": 4 },
    "post_apply_structure": { "validConnections_delta": "58 → 59" }
  },
  "verification": {
    "R1_subagent_code_mechanics": { "verdict": "<PASS|FAIL>", "notes": "..." },
    "R2_codex_adversarial": { "verdict": "<PASS|FAIL>", "findings_by_severity": {...} },
    "R3_static_validate_node": { "verdict": "<PASS|FAIL>", "warnings": "pre-existing FPs only" },
    "R3_synthetic_fire": {
      "fixture": "Path Z group-organized + unmatched-domain + synthetic fileId",
      "test_exec_id": "<id>",
      "node_14b_fired": true,
      "processedFiles_length_delta": "+1",
      "loopCount_delta": "+1",
      "slack_dm_count": 1,
      "re_fire_dedupe_held": true
    }
  },
  "red_on_mutation_3probe_gate": {
    "probe_1_wf11b_commands_executions": { "verdict": "...", "promote_exec_id": "...", "operator": "jcbdelossantos.va" },
    "probe_2_pinecone_caio_pending_review": { "verdict": "...", "record_count_pre_cleanup": <N>, "record_count_expected_post_cleanup": 0 },
    "probe_2_pinecone_caio_engagements": { "verdict": "...", "promoted_record_present": true },
    "probe_3_bq_conference_ledger": { "verdict": "...", "row_count_embedded": <N-1>, "row_count_promoted": 1 },
    "promoted_record_preserved": true,
    "unpromoted_duplicate_count_chat_updated": <N>,
    "active_card_kept_message_ts": "<ts>",
    "promoted_card_message_ts_untouched": "<ts>"
  },
  "rollback_path": {
    "command": "<see Phase 7>",
    "estimated_time_seconds": 60
  },
  "follow_ons_out_of_scope": [
    "Sensitivity=restricted / Department=unknown defaults — WF-12 inactive since 2026-04-16; tracked separately",
    "Replace staticData.processedFiles with BQ-backed durable dedupe — Codex earlier proposal; separate workstream"
  ]
}
```

---

## Phase 6 — Slack Duplicate Cleanup with RED-on-Mutation 3-Probe Gate (~15 min)

Per [memory/feedback_red_on_mutation_preflight.md](C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_red_on_mutation_preflight.md): before any corrective `chat.update`, all three probes must reconcile to the same promoted-DM `message_ts`. **Mismatch = STOP and surface to operator.**

### 6.1 Probe 1 — WF-11b-Commands executions (v2 EXPANDED — addresses HIGH #6)

- MCP: `mcp__n8n-direct__n8n_executions workflowId=NfLSIdqasBabiPWx` filtered to 2026-05-11/12 (the full duplicate-DM window).
- Extract **ALL** operator actions in window — NOT just one action_id. Possible action_ids: `promote_client_fulfillment`, `promote_client_internal`, `reject` (or whichever full set per [docs/SingleBrain_PreFlight_LiveSurface_Gate.md](../docs/SingleBrain_PreFlight_LiveSurface_Gate.md) §9 — citation corrected from v1).
- Build a tuple list: `[(message_ts, action_id, operator, exec_id, timestamp), ...]` for every operator action against any of the 14 duplicate cards.
- **Multi-action handling**:
  - 0 actions: every duplicate is unactioned → standard cleanup, all 14 are eligible for `chat.update` except the most recent one (active card).
  - 1 action: standard case from v1 (one Promoted, 13 unactioned).
  - 2+ actions: surface ALL actioned `message_ts` values to operator BEFORE Phase 6.6 chat.update. Treat every actioned card as PRESERVE (do not chat.update). The active card to keep = most recent unactioned DM.
  - Reject + Promote on different cards: same as 2+ actions; preserve both.

### 6.2 Probe 2 — Pinecone

- `caio-pending-review`: expect zero records for this `recording_file_id` post-promote. If >0, the previous fires re-created pending records too — flag for separate cleanup.
- `caio-engagements`: expect exactly 1 record with `sb_classification_source=pm_manual` + `sb_promoted_at` timestamp matching Probe 1.

### 6.3 Probe 3 — BQ `conference_ledger` (v2 EXACT-MATCH — addresses HIGH #7)

v1 used title LIKE matching which could misclassify similarly titled meetings. v2 filters by exact `recording_file_id` (extracted from Phase 0.2 snapshot), with title as secondary verification only.

```sql
SELECT
  conference_id, recording_file_id, processing_status,
  source_workflow, last_updated_at, pinecone_namespace, meeting_title
FROM `<project>.<dataset>.conference_ledger`
WHERE recording_file_id = '<EXACT_FILEID_FROM_PHASE_0.2>'
ORDER BY last_updated_at DESC
```

Expected: exactly 1 row with `processing_status='promoted'` + `pinecone_namespace='caio-engagements'` (the real one); N-1 rows with `processing_status='embedded'` + `pinecone_namespace='caio-pending-review'` (the ricochets). Cross-verify `meeting_title` matches "CAIO Client Fulfillment | Team Mastermind 2026-05-11" — if not, the fileId mapping is wrong, STOP.

### 6.4 Gate decision

All three probes must point to a consistent set of actioned `message_ts` values. If any disagrees, execute Phase 6.4.1 fallback.

### 6.4.1 Gate-failure fallback (v2 NEW — addresses HIGH #8)

If probes disagree about actioned state:

1. **DO NOT call `chat.update` on any card.** Preserve all 14 DMs as-is.
2. **Post a single operator-alert DM to `#single-brain-ops-alerts`** with exact text:
   > `[GATE FAILURE] WF-11 Path Z dedupe cleanup aborted — 3-probe gate disagreed on which duplicate cards were actioned. Investigate: Probe 1 returned <N> actions, Probe 2 (caio-engagements) returned <M> records, Probe 3 (BQ) returned <P> promoted rows. Reference plan: reports/glistening-snacking-finch.md §6.4.1. Audit JSON: active/verification/wf11-pathz-dedupe-fix-2026-05-12.json#gate_failure_detail. Operator action required before any further cleanup.`
3. **Append full disagreement detail** to audit JSON at `red_on_mutation_3probe_gate.gate_failure_detail`: probe-by-probe results, tuple lists, divergence diagnosis.
4. **Halt plan with BLOCKED verdict.** No retry without explicit operator re-authorization.
5. Critically: the Node 14b fix (Phase 4) has ALREADY landed — the spam source is fixed even though the backlog cleanup is stalled. No new duplicates will fire; existing 14 just stay visible until the operator triages.

### 6.5 Active card to KEEP (among unpromoted)

The **most recent** unpromoted DM by `ts` (top of screenshots: ~9:00 AM or whichever is highest at execution time). Rationale: freshest operator-visible state.

### 6.6 `chat.update` sweep (audit-trail-safe — NO deletes)

For each unpromoted duplicate EXCEPT the kept active card AND the promoted card:

- Slack: `chat.update channel=#single-brain-ops-alerts ts=<message_ts>` with:
  - Text: `[DUPLICATE — superseded; no action needed. See active card at <slack permalink>. Root cause: WF-11 Path Z dedupe bug fixed 2026-05-12 (plan: glistening-snacking-finch.md).]`
  - Blocks: action buttons removed (replace `blocks` with a single `section` block holding the text).
- **No `chat.delete`** — Slack audit-trail integrity per constraint.
- Sequential calls, ~1s spacing to stay well under Slack `chat.update` rate limits (~50/min/workspace).

### 6.7 Tally for audit JSON

Record in `red_on_mutation_3probe_gate` section:
- `promoted_card_message_ts_untouched`: the Probe-1 ts
- `active_card_kept_message_ts`: the kept newest unpromoted ts
- `chat_updated_ts_list`: full array of touched ts values
- `chat_updated_count`: expected `N - 2`

---

## Phase 7 — Rollback Procedure (~90 sec — addresses Codex MEDIUM rollback completeness)

Fires when Phase 4 post-apply structural check fails OR Phase 4.5 synthetic-fire fails.

### 7.1 Structural restore (atomic)

```
mcp__n8n-direct__n8n_update_partial_workflow
  id: IVkTrwmXcpuGDu6J
  operations: [
    { type: "removeConnection", source: "Node 14b - Mark Processed (metadata-only)", target: "Node 16 - OpenAI Embedding", sourceOutput: 0, targetInput: 0 },
    { type: "removeConnection", source: "Node 14a-IF - Has copiedFileId?", target: "Node 14b - Mark Processed (metadata-only)", sourceOutput: 1, targetInput: 0 },
    { type: "removeNode", nodeName: "Node 14b - Mark Processed (metadata-only)" },
    { type: "addConnection", source: "Node 14a-IF - Has copiedFileId?", target: "Node 16 - OpenAI Embedding", sourceOutput: 1, targetInput: 0 }
  ]
```

### 7.2 staticData scrub (NEW v2 — if Phase 4.5 synthetic-fire ran before failure)

If `staticData.processedFiles` contains the synthetic-fixture `fileId`, it contaminates future tests. Scrub via a one-shot Code-node workflow:

```javascript
// Scratch one-shot — Workflow ID assigned at runtime, then deactivated after fire
const staticData = $getWorkflowStaticData('global');
const SYNTHETIC_PREFIX = 'synthetic-pathz-';
if (staticData.processedFiles) {
  const before = staticData.processedFiles.length;
  staticData.processedFiles = staticData.processedFiles.filter(
    fid => typeof fid === 'string' && !fid.startsWith(SYNTHETIC_PREFIX)
  );
  return [{ json: { before, after: staticData.processedFiles.length, scrubbed: before - staticData.processedFiles.length } }];
}
return [{ json: { processedFiles: 'missing' } }];
```

Pattern: clone the F-7 Registry-MergeRefresh scaffold (workflow ID `5BC0wNfRc8E8aypm` per [docs/SingleBrain_Handoff_2026_05_12.md:114](../docs/SingleBrain_Handoff_2026_05_12.md)), swap in this Code node, activate, fire once, deactivate, record `scrubbed` count in audit JSON.

### 7.3 Reactivate WF-11

Per Phase 4.1. Total rollback wall-clock: ~90s structural + ~60s scrub = ~2.5 min.

### 7.4 Post-rollback verification

Compare workflow state against `wf11-pathz-dedupe-fix-2026-05-12-PRE-SNAPSHOT.json`: `validConnections` back to 58; node count unchanged; `staticData.processedFiles` has no `synthetic-pathz-*` entries.

---

## Phase 8 — Commit Sequence (one file per commit per [CLAUDE.md:110](../CLAUDE.md))

**v2 ORDER REVISED** (addresses Codex MEDIUM "plan should land first"):

1. `git add reports/glistening-snacking-finch.md` → `plan: WF-11 Path Z duplicate-DM fix v2 (heterogeneous-review revised) 2026-05-12` — **plan lands FIRST so subsequent audit commits reference an already-versioned procedure**
2. `git add active/verification/wf11-pathz-dedupe-fix-2026-05-12-PRE-SNAPSHOT.json` → `audit: WF-11 pre-apply snapshot before Path Z dedupe fix 2026-05-12` — committed in same session as Phase 4 apply (not at plan-authoring time, so timestamp reflects actual snapshot time)
3. `git add active/verification/wf11-pathz-dedupe-fix-2026-05-12.json` → `audit: WF-11 Path Z dedupe fix applied + verified 2026-05-12`
4. **REQUIRED** (upgraded from optional v1): `git add docs/SingleBrain_SOP_Deviations.md` → `sop: append WF-11 Path Z dedupe addendum to Deviation #8 + correction note on Node 19 audit-error 2026-05-12`
5. **REQUIRED** (upgraded from optional v1): `git add docs/SingleBrain_Handoff_2026_05_12.md` → `handoff: WF-11 Path Z dedupe fix landed 2026-05-12`

---

## Acceptance Criteria

| # | Criterion | How proven |
|---|-----------|------------|
| a | No more duplicate DMs fire on next cron tick + no downstream side effects | **(v2 EXPANDED — addresses Acceptance Criterion HIGH)** Three independent checks must all pass on the next post-apply cron tick: (i) `n8n_executions` shows Node 18b did NOT execute for the ricocheting `fileId` AND Node 6 filter excluded it; (ii) `caio-pending-review` Pinecone namespace did NOT gain a new record for this `fileId` post-apply; (iii) `conference_ledger` BQ table did NOT gain a new row with this `recording_file_id` post-apply. Verify (ii) + (iii) via direct queries before declaring acceptance. |
| b | Existing Promoted record is unaffected | Re-run Probe 2 + Probe 3 after cleanup. Pinecone `caio-engagements` still contains the promoted record. BQ `conference_ledger` row still `processing_status='promoted'`. Promoted Slack DM `ts` was NOT in the `chat.update` target list. |
| c | Future Path Z items get exactly one DM each | Synthetic fire from Phase 3.3 proves it for the fixture. Organic confirmation: monitor next 3 organic Path Z fires (calendar-group-organized + unmatched-domain) over 48h post-apply. Each produces exactly one DM, one Pinecone record, one new `processedFiles` entry. |
| d | `processedFiles` cap behaves correctly | At post-apply length 1001, slice trims to last 1000. Stress-test optional — pattern already proven in Node 13a production. |

---

## Risks + Mitigations

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| `$input.item.json.fileId` is null on Path Z items entering Node 14b | LOW — fileId is set by Node 8 and preserved via `...item` spread through Bypass-Copy per [r3-pre-apply-checklist.md:207](r3-pre-apply-checklist.md) | `if (fileId && ...)` guard short-circuits null safely; item passes through to Node 16 without writing. No failure. |
| `validate_node` accepts a runtime-broken mode shape | MEDIUM — known per [CLAUDE.md:135](../CLAUDE.md) | Phase 3.3 synthetic-fire is the runtime gate; do not skip. |
| Slack `chat.update` rate limit during sweep (~12 updates) | LOW — Slack allows ~50/min/workspace | Sequential calls with ~1s spacing. |
| `Node 14a-IF` connection was mutated by another operator between snapshot and apply | LOW | Phase 3.2 `validateOnly` preflight returns `valid: false` if source edge doesn't exist; Phase 4 post-apply structural check catches divergence. |
| Operator-visible disruption to Patricia / Ramona during cleanup | LOW | Cleanup replaces card text with clear "superseded" label pointing to active card. Action buttons removed prevent accidental clicks. Promoted card untouched. |
| The ricocheting fileId continues firing after fix during the ~30-min window before next cron | NEGLIGIBLE | First post-apply cron tick will hit the new Node 14b write before Node 18b on this specific recording (it's mid-flight). If a DM still fires in that one transitional tick, it's the LAST one — `processedFiles` will contain the fileId from this tick forward. |

---

## Out of Scope (Do NOT Bundle)

- **`Sensitivity=restricted` / `Department=unknown` defaults**: pre-existing condition because WF-12 (Calendar Event Watcher) has been inactive since 2026-04-16. Fail-closed default per [docs/SingleBrain_CEO_Context.md:144](../docs/SingleBrain_CEO_Context.md). Tracked separately under WF-12 reactivation workstream.
- **BQ-backed durable dedupe**: Codex's earlier proposal to replace `staticData.processedFiles` with a persistent BQ table. Adequate at current volume (~22 loops/week per [wf11-node14a-deadend-investigation-2026-05-11.json:33-34](../active/verification/wf11-node14a-deadend-investigation-2026-05-11.json)). Separate workstream.
- **Audit-trail JSON correction note about `wf11-node14a-fix-applied-2026-05-11.json:52`**: documented in the new audit JSON's `audit_correction` field. Not rewriting yesterday's audit.

---

## Verification Section (end-to-end)

1. **Pre-apply** — Phase 0 snapshot + Phase 0.3 BQ/Pinecone counts captured and recorded in audit JSON skeleton.
2. **Pre-apply** — `validateOnly: true` returns `valid: true, operationsToApply: 4`.
3. **Static** — `validate_node` returns `valid: true` for Node 14b jsCode.
4. **Runtime** — synthetic-fire fixture: Node 14b fires once, `processedFiles` gains the synthetic fileId, `_loopCount` +1, exactly one Slack DM, re-fire short-circuits at Node 6.
5. **Apply** — atomic 4-op call succeeds; `validConnections` 58 → 59; structural check confirms new edges.
6. **First post-apply cron tick** — watch `n8n_executions` for `IVkTrwmXcpuGDu6J` (~≤30 min). Node 6 filter excludes the ricocheting fileId. No Node 18b fire for this recording.
7. **3-probe gate** — all three probes reconcile to the Promote ts from `jcbdelossantos.va`.
8. **Slack cleanup** — `chat.update` sweep touches only unpromoted duplicates ≠ kept active card; Promoted card untouched.
9. **Audit JSON committed** with full evidence chain.
10. **Per-file commit sequence** (5 commits) lands on `feature/wf-11-meet-recording-sync`.

---

## Time Estimates

**v2 UPDATED** with new phases:

| Phase | Time |
|-------|------|
| 0 — Pre-apply snapshot + state probe + 0.5 mode probe | 7 min |
| 1 — R1 subagent code-mechanics review | 5 min |
| 2 — R2 Codex adversarial co-validate | 10 min |
| 2.5 — R7 privacy-compliance review (NEW) | 5 min |
| 3.3a — Static validate_node pre-apply | 1 min |
| 4.0 — Deactivate WF-11 + confirm no in-flight (NEW) | 2 min |
| 4 — Atomic apply | 2 min |
| 4.1 — Reactivate WF-11 | 1 min |
| 4.5 — Post-apply synthetic-fire runtime gate (was Phase 3.3) | 10 min |
| 5 — Audit JSON authoring | 5 min |
| 6 — Slack 3-probe gate + chat.update sweep | 15 min |
| 7 — Rollback (only if needed) | 2.5 min |
| 8 — Commit sequence (5 commits) | 5 min |
| **Total (no rollback)** | **~68 min** |

---

## Critical Files

- **Read-only references**:
  - [active/verification/wf11-node14a-deadend-investigation-2026-05-11.json](../active/verification/wf11-node14a-deadend-investigation-2026-05-11.json) — root-cause source of truth
  - [active/verification/wf11-node14a-fix-applied-2026-05-11.json](../active/verification/wf11-node14a-fix-applied-2026-05-11.json) — yesterday's fix audit + the line-52 error this plan corrects
  - [reports/r3-pre-apply-checklist.md](r3-pre-apply-checklist.md) — Node 13a canonical jsCode (Node 14b template)
  - [CLAUDE.md](../CLAUDE.md) — n8n MCP gotchas + verification discipline
  - [docs/SingleBrain_PreFlight_LiveSurface_Gate.md](../docs/SingleBrain_PreFlight_LiveSurface_Gate.md) — Receipt #8 (RED-on-mutation)
- **Files to create during apply**:
  - `active/verification/wf11-pathz-dedupe-fix-2026-05-12-PRE-SNAPSHOT.json` (Phase 0)
  - `active/verification/wf11-pathz-dedupe-fix-2026-05-12.json` (Phase 5)
- **Files to touch (if updated)**:
  - `docs/SingleBrain_SOP_Deviations.md` (Deviation #8 §C5 addendum — corrected from v1 stale "Deviation #4" reference)
  - `docs/SingleBrain_Handoff_2026_05_12.md` (Thread C Path Z dedupe addendum)
