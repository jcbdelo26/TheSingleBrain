# P1 — Node 14 IF-Short-Circuit Payload Spec

**Plan**: [help-me-brainstorm-how-partitioned-rocket.md](help-me-brainstorm-how-partitioned-rocket.md) — Round 4 prerequisite P1
**SOP Deviation**: addresses `#4 residual risk (v)` ([SingleBrain_SOP_Deviations.md:372](../docs/SingleBrain_SOP_Deviations.md#L372))
**Date drafted**: 2026-04-27
**Status**: ✅ R1 PASS + ✅ R3 PASS (validateOnly clean) — **awaiting user "apply P1" sign-off**
**Branch**: `feature/wf-11-meet-recording-sync`
**Workflow under modification**: WF-11 Meet Recording Sync (`IVkTrwmXcpuGDu6J`)

---

## 1. Purpose & Bug Context

### What's broken today

Node 14 (`Route to Unmatched`) is an HTTP Request (typeVersion 4.2, method PATCH) hitting:

```
https://www.googleapis.com/drive/v3/files/{{ $json.copiedFileId }}/...
```

Path Z's Bypass-Copy node (shipped 2026-04-23 per Deviation #4) emits items with `copiedFileId: null` for non-teams@-organized meetings. When such an item routes through Node 12b's FALSE branch into Node 14, the URL interpolates to `/files/null` → HTTP 404.

Node 14's `continueOnFail: true` masks the failure — the workflow continues and reports `status: success` — but the PATCH is silently mis-routing. This is documented as Deviation #4 **residual risk (v)** with disposition: deferred to a post-Phase-B atomic apply.

### Why this is a correctness fix, not a crash fix

The 404 is currently swallowed (`continueOnFail: true`), so it doesn't crash the workflow. The reason it still matters:

1. **Silent mis-routing**: Path Z items that *should* be metadata-only-with-no-Drive-action are silently calling the Drive API to no effect, leaving spurious 404s in execution logs.
2. **Path D interaction**: per [`gate-1-prep-verification.md:78`](gate-1-prep-verification.md#L78) (Q3), Node 14's silent failure is invisible to the Error Receiver because `continueOnFail` produces `status: success`. Future error monitoring will need this fix to surface real Node 14 failures.
3. **Phase 1 dependency**: the Round 4 plan's new Unmatched routing branch sits on top of Node 14. Layering new logic on a known-broken branch invites confusion.

### Why P1 is the right size for first ship

- 1 IF node insertion, 2 connection edits, 0 jsCode edits.
- Single `update_partial_workflow` MCP call.
- Single-MCP-call rollback (reverse the topology delta).
- Independent of all other Round 4 deliverables (registry, BQ tables, Path Z reversal, etc.).
- Addresses a real known-deferred bug today.

---

## 2. Architectural Intent

Insert a new IF node between **the source feeding Node 14** and **Node 14 itself**. The IF tests whether the item is in a state where Node 14 should run. If not, dead-end the branch.

### Topology change

**Before:**

```
<source> ──→ Node 14 (Route to Unmatched)
              └─ continueOnFail:true masks PATCH /files/null
```

**After:**

```
<source> ──→ Node 14a-IF "Has copiedFileId?" ──main[0] TRUE──→ Node 14 (Route to Unmatched)
                                                  └─main[1] FALSE──→ DEAD-END (no downstream)
```

`<source>` per the Round 4 architecture diagram is `Node 12b "Matched?".main[1] FALSE`. **R3 must empirically verify this by reading the live WF-11 connection graph** — node numbering across plan documents has drifted; the specific source-node identifier must be confirmed pre-apply, not assumed from documentation.

### IF condition (canonical)

The IF tests: "Should Node 14 run for this item?"

**Boolean expression**: `copiedFileId is not null AND skipDriveOps is not true`

- Item HAS a `copiedFileId` (not null, not undefined) AND `skipDriveOps` is falsy → main[0] TRUE → Node 14 proceeds.
- Item has `copiedFileId == null` OR `skipDriveOps == true` → main[1] FALSE → dead-end.

This matches the plan's Round 4 spec: "IF-short-circuit on `skipDriveOps OR copiedFileId == null`" (logically equivalent — TRUE when skip-criteria met, FALSE when not — but inverted to follow the n8n convention of TRUE-branch = positive case = "proceed").

---

## 3. New Node Specification

### Node identity

| Field | Value |
|---|---|
| `name` | `Node 14a-IF - Has copiedFileId?` |
| `type` | `n8n-nodes-base.if` |
| `typeVersion` | `2.2` (matches existing IF nodes in WF-11 like `Node 12b - Matched?`; verify at R3) |
| `position` | `[X, Y]` — placed visually between `<source>` and Node 14 (R3 to determine pixel coords from live graph; non-functional, layout-only) |

### Parameters (n8n IF v2.x conditions structure)

```json
{
  "conditions": {
    "options": {
      "caseSensitive": true,
      "leftValue": "",
      "typeValidation": "loose"
    },
    "conditions": [
      {
        "id": "p1-cond-fileid-not-null",
        "leftValue": "={{ $json.copiedFileId }}",
        "rightValue": "",
        "operator": {
          "type": "string",
          "operation": "notEmpty",
          "singleValue": true
        }
      },
      {
        "id": "p1-cond-skipdriveops-not-true",
        "leftValue": "={{ $json.skipDriveOps }}",
        "rightValue": true,
        "operator": {
          "type": "boolean",
          "operation": "notEquals"
        }
      }
    ],
    "combinator": "and"
  },
  "options": {}
}
```

**Notes on the conditions**:
- `notEmpty` on a string-typed field handles both `null` and `""` and `undefined` cleanly when `typeValidation: 'loose'`.
- `notEquals true` on `skipDriveOps` matches the Path Z pattern where `skipDriveOps: true` is the bypass marker; `false` and `undefined` both fall through to the TRUE branch.
- `combinator: and` means BOTH conditions must hold for main[0] TRUE (i.e., for Node 14 to run).

### Behavior on the FALSE (dead-end) branch

The FALSE branch has no downstream connection — items routed there terminate cleanly. n8n treats this as normal completion (no error, no retry). Path Z metadata-only items that would have failed `PATCH /files/null` now simply stop here.

This matches the existing pattern in WF-11 (Node 12b's TRUE branch was dead-ended by Track 1 v2a per Deviation #3 — n8n handled the dead-end fine, and that's empirically validated for ~3 days of execs).

---

## 4. Connection Delta

The MCP `update_partial_workflow` call must atomically:

1. **Add** the new IF node (`Node 14a-IF - Has copiedFileId?`).
2. **Remove** the existing connection: `<source>.main[<sourceOutputIndex>]` → `Node 14`.
3. **Add** new connection: `<source>.main[<sourceOutputIndex>]` → `Node 14a-IF`.
4. **Add** new connection: `Node 14a-IF.main[0]` → `Node 14`.
5. The `Node 14a-IF.main[1]` output is intentionally left disconnected (dead-end on FALSE branch).

Per CLAUDE.md n8n MCP gotcha: "addNode requires connections — n8n validation rejects disconnected nodes. Always combine `addNode` + `addConnection` in a single atomic `update_partial_workflow` call." — This payload satisfies that requirement (the IF node ships with both inbound and main[0] outbound connections; main[1] disconnected is allowed by n8n for dead-end branches per existing Track 1 v2a precedent).

### Source resolution (R3 mandatory — confirm, not blind-discover)

The `<source>` node identity is **strongly indicated** per Deviation #4 residual (v) at [`SingleBrain_SOP_Deviations.md:372`](../docs/SingleBrain_SOP_Deviations.md#L372): the deviation's own complete-stopgap remediation prescribes "additionally `removeConnection Node 12b → Node 14`" — confirming the edge exists at `Node 12b - Matched?.main[1]` (FALSE/unmatched branch). Cross-referenced by [`gate-1-prep-verification.md:74-98`](gate-1-prep-verification.md#L74) Q3.

| Candidate | Source | Expected at R3 |
|---|---|---|
| **`Node 12b - Matched?.main[1]`** (FALSE branch) | Deviation #4 residual (v) explicit prescription + Q3 documentation | CONFIRMED expected; R3 verifies live workflow matches |
| Other node fanning into Node 14 | Not documented anywhere; parallel paths unlikely | NOT EXPECTED; R3 still scans for additional sources defensively |

**R3 step (confirmation, not discovery)**: read the live WF-11 connection graph via `n8n_get_workflow(mode: full)`. Confirm that `Node 12b - Matched?.main[1]` → `Node 14 - Route to Unmatched.main[0]` is the only edge into Node 14. If multiple sources fan in (unexpected), the payload must be revised to include a `removeConnection`/`addConnection` pair for each. The payload below uses placeholders `<SOURCE_NODE>.main[<OUT_IDX>]` which R3 resolves to concrete values: expected `Node 12b - Matched?` and `1` respectively.

---

## 5. Full MCP Payload (R3-resolved, validateOnly-confirmed)

R3 confirmed: `validateOnly: true` returned `success: true, valid: true, operationsToApply: 4`. Field-name correction applied — the MCP `update_partial_workflow` operation schema uses `source`/`target` + `branch="true"|"false"` smart parameter (NOT `from`/`to`/`fromOutput`/`fromIndex` which are JSON-dump-render shapes, not operation-input shapes).

```json
{
  "id": "IVkTrwmXcpuGDu6J",
  "intent": "P1 Node 14a-IF short-circuit: prevent Path Z bypass items (copiedFileId=null, skipDriveOps=true) from reaching Node 14 PATCH /files/null — addresses Deviation #4 residual risk (v)",
  "operations": [
    {
      "type": "addNode",
      "node": {
        "id": "p1-if-has-copied-fileid",
        "name": "Node 14a-IF - Has copiedFileId?",
        "type": "n8n-nodes-base.if",
        "typeVersion": 2.2,
        "position": [3650, 340],
        "parameters": {
          "conditions": {
            "options": {
              "caseSensitive": true,
              "leftValue": "",
              "typeValidation": "loose"
            },
            "conditions": [
              {
                "id": "p1-cond-fileid-not-null",
                "leftValue": "={{ $json.copiedFileId }}",
                "rightValue": "",
                "operator": {
                  "type": "string",
                  "operation": "notEmpty",
                  "singleValue": true
                }
              },
              {
                "id": "p1-cond-skipdriveops-not-true",
                "leftValue": "={{ $json.skipDriveOps }}",
                "rightValue": true,
                "operator": {
                  "type": "boolean",
                  "operation": "notEquals"
                }
              }
            ],
            "combinator": "and"
          },
          "options": {}
        }
      }
    },
    {
      "type": "removeConnection",
      "source": "Node 12b - Matched?",
      "target": "Node 14 - Route to Unmatched",
      "branch": "false"
    },
    {
      "type": "addConnection",
      "source": "Node 12b - Matched?",
      "target": "Node 14a-IF - Has copiedFileId?",
      "branch": "false"
    },
    {
      "type": "addConnection",
      "source": "Node 14a-IF - Has copiedFileId?",
      "target": "Node 14 - Route to Unmatched",
      "branch": "true"
    }
  ]
}
```

R3 confirmed values (no further resolution needed):
- Source node: `Node 12b - Matched?` (FALSE branch — `branch: "false"`)
- Target node: `Node 14 - Route to Unmatched`
- Position: `[3650, 340]` (midpoint between Node 12b and Node 14; non-functional, layout-only)
- typeVersion: `2.2` — matches the most-recent IF node `IF: Teams Organized?` (the natural sibling). Note: 3 of 4 existing IF nodes use older `2`; we use `2.2` to align with the latest pattern, validated clean by R3.

---

## 6. R1 — Subagent Code-Mechanics Review (pre-apply gate)

Dispatch a `general-purpose` subagent with the following ask:

1. **Conditions correctness**: does the IF node's `conditions` structure parse correctly for n8n IF v2.2? Verify against another IF node in WF-11 for structural fidelity.
2. **Truthy/falsy edge cases**: does `notEmpty` on `={{ $json.copiedFileId }}` correctly catch all three of `null`, `undefined`, and `""`? Does `notEquals true` on `={{ $json.skipDriveOps }}` correctly let `false`, `undefined`, and missing-field through to the TRUE branch?
3. **Combinator logic**: is `and` the right combinator? An item with `copiedFileId: "abc"` and `skipDriveOps: true` should go FALSE (dead-end), correct? With `and`, both must be true to go TRUE — verify this is the intended semantics.
4. **Connection delta integrity**: does removing one connection and adding three connections in a single atomic op produce a valid graph? No orphaned outputs (Node 14a-IF.main[1] is intentionally unconnected — confirm n8n permits this per existing Track 1 v2a precedent).
5. **Type fidelity**: does typeVersion 2.2 match other IF nodes in WF-11 currently? If not, identify the actual majority typeVersion to use.
6. **CLAUDE.md MCP gotchas**: does this payload satisfy "addNode requires connections" (i.e., the new IF arrives with at least one inbound and at least one outbound connection)?

**Pass criteria**: all 6 questions return PASS or known-acceptable-deviation. Document each in the R1 report.

---

## 7. R3 — Pre-Apply MCP Payload Review (immediately before apply)

Dispatch a `general-purpose` subagent with the following ask:

1. **Live source-node resolution**: `n8n_get_workflow(mode: full)`. Find every `connections.<source>.main[<idx>]` entry whose target equals `Node 14 - Route to Unmatched` at `main[0]`. Return the list. Update the payload's `<SOURCE_NODE>` and `<R3-OUT-IDX>` placeholders accordingly. **If multiple sources fan into Node 14, the payload must include a removeConnection/addConnection pair for EACH** — re-issue the payload to R3 if the fan-in count is >1.
2. **Live IF typeVersion confirmation**: read all existing IF nodes in WF-11; confirm typeVersion 2.2 matches majority. If majority is different (e.g., 2.1), update payload accordingly.
3. **Pre-apply dry-run**: call `update_partial_workflow(validateOnly: true)` with the resolved payload. Expect `valid: true`, `operationsToApply: 4`. Any other result halts apply.
4. **Schedule check**: confirm WF-11 scheduler is paused before apply (`active: false` on the workflow). The IF insertion is brief but should not race with a live poll.
5. **Snapshot for rollback**: capture pre-apply `n8n_get_workflow(mode: full)` JSON; save to `reports/p1-rollback-snapshot.json`. Used for verification + emergency rebuild if needed.

**Pass criteria**: all 5 questions return PASS. R3 report co-signed before user authorizes apply.

---

## 8. Apply Procedure

R3 confirmed workflow is currently `active: true` (scheduler running). Pause/resume bracket required.

After R1 PASS + R3 PASS + user explicit "apply P1":

```
1. n8n_update_partial_workflow({operations: [{type: "deactivateWorkflow"}]})
   Pause scheduler. Expect: { saved: true, operationsApplied: 1, active: false }.

2. n8n_update_partial_workflow(<resolved payload from §5>)
   Expect: { saved: true, operationsApplied: 4, active: false, nodeCount: 46 }
   (was 45 → +1 IF node; stays paused).

3. n8n_get_workflow(mode: "structure")
   Expect: Node 14a-IF present; connections per spec §9 verification table.

4. (optional but recommended) n8n_test_workflow with synthetic input { copiedFileId: null, skipDriveOps: true }
   Expect: execution dead-ends at Node 14a-IF.main[1]; Node 14 NOT executed.

5. n8n_update_partial_workflow({operations: [{type: "activateWorkflow"}]})
   Resume scheduler. Expect: { saved: true, operationsApplied: 1, active: true }.

6. Wait for next 30-min poll. Inspect via n8n_executions(workflowId, limit: 1).
   Expect: status=success; if any current Path Z bypass items in the window, they should
   reach Node 14a-IF and dead-end (no Node 14 PATCH attempt).
```

Estimated wall time: ~3 minutes (steps 1-5) + ≤30 min for first post-apply poll observation (step 6).

**Pre-apply snapshot for rollback** (R3 captured): full pre-apply WF-11 JSON saved at `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\96bbefae-a9ee-47fc-8c8d-35e435fb4dde\tool-results\mcp-n8n-direct-n8n_get_workflow-1777303391653.txt`. Preserve until post-apply verification completes.

---

## 9. Post-Apply Verification Checklist

| # | Check | How | Pass criteria |
|---|---|---|---|
| 1 | Node count | `n8n_get_workflow(mode: structure)` | nodeCount = 46 (was 45) |
| 2 | New IF present | Inspect node list | `Node 14a-IF - Has copiedFileId?` exists |
| 3 | Connection: `<SOURCE>` → IF | Inspect connections | source.main[idx] → Node 14a-IF.main[0] present; source → Node 14 absent |
| 4 | Connection: IF.main[0] → Node 14 | Inspect connections | Node 14a-IF.main[0] → Node 14.main[0] present |
| 5 | IF.main[1] disconnected | Inspect connections | Node 14a-IF connections do NOT include main[1] outbound entry |
| 6 | First post-apply poll status | `n8n_executions(workflowId, limit: 1)` | status: success |
| 7 | Path Z bypass observation | Inspect first poll's executed-nodes list | If a non-teams@-organized meeting is in the poll window: Node 14a-IF executed; Node 14 NOT executed for that item |
| 8 | Node 14 still works for matched-unmatched items | Same execution | If a matched-but-unmatched-attendee item is in window: Node 14a-IF main[0] taken; Node 14 executed normally |
| 9 | No new error spike | Inspect Slack `single-brain-ops-alerts` channel for ~1 hour post-apply | No new alert pattern emerges |
| 10 | BQ ledger continuity | `SELECT processing_status, COUNT(*) FROM conference_ledger WHERE last_updated_at > '<apply_ts>' GROUP BY 1` | `embedded`, `drive_copied`, `recording_fetched`, `discovered` rows still appear at expected ratios |

If any check fails: invoke rollback (§10) immediately.

---

## 10. Rollback Delta (R3-corrected field names)

Single-MCP-call rollback. Restores pre-P1 state.

```json
{
  "id": "IVkTrwmXcpuGDu6J",
  "intent": "Rollback P1 Node 14a-IF — restore pre-apply topology",
  "operations": [
    {
      "type": "removeConnection",
      "source": "Node 14a-IF - Has copiedFileId?",
      "target": "Node 14 - Route to Unmatched",
      "branch": "true"
    },
    {
      "type": "removeConnection",
      "source": "Node 12b - Matched?",
      "target": "Node 14a-IF - Has copiedFileId?",
      "branch": "false"
    },
    {
      "type": "addConnection",
      "source": "Node 12b - Matched?",
      "target": "Node 14 - Route to Unmatched",
      "branch": "false"
    },
    {
      "type": "removeNode",
      "nodeName": "Node 14a-IF - Has copiedFileId?"
    }
  ]
}
```

Trigger conditions (any of):

- Post-apply check #1-#5 fails (structural integrity)
- Post-apply check #6 fails (workflow status regression)
- Post-apply check #9 fires unexpected alerts
- Operator judgment

Rollback estimated wall time: ~1 minute. Pre-P1 state confirmed by comparing `n8n_get_workflow(mode: full)` against `reports/p1-rollback-snapshot.json` taken in R3 step 5.

---

## 11. Verification of Spec against Plan

| Plan requirement | This spec delivers | How |
|---|---|---|
| P1 = "1-IF-node atomic apply" | ✅ | Single `update_partial_workflow` call with 4 operations |
| Boolean: `skipDriveOps OR copiedFileId == null` | ✅ | Equivalent inverse: `copiedFileId is not null AND skipDriveOps is not true` on TRUE branch |
| Independent of all other Round 4 items | ✅ | No dependencies on registry, BQ tables, Path Z reversal, Phase 1.5, Phase 1b |
| Single-MCP-call rollback | ✅ | §10 rollback delta is one `update_partial_workflow` call |
| Addresses Deviation #4 residual risk (v) | ✅ | `/files/null` PATCH no longer reachable from Path Z bypass items |
| R1 + R3 review gates | ✅ | §6 + §7 |
| Correctness fix (not crash fix) framing | ✅ | §1 is explicit |

---

## 12. Open Questions for User Sign-Off

1. **Apply window timing**: when is the right window to apply this? Phase C closure may want to settle first. P1 is small enough to apply mid-day with scheduler pause, but post-Phase-C-stable is safer.
2. **R3 dispatch**: should R3 be dispatched immediately after R1 PASS, or wait until Phase C closes?
3. **Pixel coordinates for the new IF node**: cosmetic only. Default plan: place between source and Node 14 at the midpoint. If user has a layout preference, specify.
4. **Test workflow run before live apply**: §8 step 3 is optional. Recommend doing it for first-time confidence. Adds ~5 min to apply procedure.

---

**Next action**: dispatch R1 subagent on this spec. R1 returns within ~10 min. After R1 PASS, dispatch R3 with live workflow read access. After R3 PASS, await user "apply P1" sign-off.
