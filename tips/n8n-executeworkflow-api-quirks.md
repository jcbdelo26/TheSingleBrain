[< Back to README](../README.md)

# n8n MCP / API Quirks — Lessons from WF-11 Build (2026-04-16)

Hard-won operational knowledge from building Wave 2 Items 6+7 (BigQuery audit trail) via the n8n-direct MCP. These gotchas cost real debugging time; each entry includes the proven workaround.

---

## 1. `executeWorkflow` v1.2 auto-injects broken `workflowInputs`

**Problem**: When creating an `n8n-nodes-base.executeWorkflow` node via MCP/API at `typeVersion: 1.2`, n8n auto-injects a `workflowInputs` field:
```json
"workflowInputs": { "mappingMode": "defineBelow", "value": null }
```
The `value: null` causes the executor to fail with `"No information about the workflow to execute found"` even when `workflowId` is correctly set as a plain string.

**Root cause**: The n8n UI populates `workflowInputs` with a valid resource-mapper structure during interactive save. The API/MCP creation path sets `value: null` as a default, which the executor treats as "no workflow reference."

**Proven workaround**: Match the exact pattern from WF-11b-Commands' `Call WF-11b-Promote` node (created via UI, works in production):
```json
{
  "type": "n8n-nodes-base.executeWorkflow",
  "typeVersion": 1.2,
  "parameters": {
    "source": "database",
    "workflowId": "<plain-string-id>",
    "mode": "each",
    "options": {}
  }
}
```
Do NOT include `workflowInputs` in the parameters. If n8n auto-injects it with `value: null` and the call fails, the workaround is to ensure the subworkflow is activated ("published") first, and the calling workflow references it by plain string ID only.

**What we tried that didn't work**: `typeVersion: 1` with resource-locator `{"__rl": true, "value": "...", "mode": "id"}`, `typeVersion: 1.1` with plain string, `typeVersion: 1.2` with `workflowInputs.mappingMode: "passthrough"`. All failed. Only the pattern above (matching a UI-created node) works reliably.

---

## 2. `addNode` requires connections in the same atomic call

**Problem**: `n8n_update_partial_workflow` with `addNode` operations alone fails validation:
```
"Disconnected nodes detected. Each node must have at least one connection."
```
n8n applies the node additions in-memory but refuses to save the result because the new nodes have no edges.

**Workaround**: Always combine `addNode` + `addConnection` operations in a single atomic `update_partial_workflow` call. Nodes and their connections must land together.

**Example** (from WF-11 Phase 1 — 13 nodes + 18 edges in one call):
```json
[
  {"type": "addNode", "node": {...}},
  {"type": "addNode", "node": {...}},
  {"type": "addConnection", "source": "Node A", "target": "New Node"},
  {"type": "addConnection", "source": "New Node", "target": "Node B"}
]
```

---

## 3. Subworkflow return value = last terminal node's output

**Problem**: In a subworkflow triggered by `executeWorkflowTrigger`, the return value sent back to the caller is the output of the **last terminal node** (a node with no downstream connections). If you add new nodes after an existing terminal, the new node becomes the terminal and its output becomes the return value — breaking the caller's expected response shape.

**Example**: WF-11b-Promote's `Promote Result` returned `{recordId, status: 'promoted'}` to WF-11b-Commands. Adding `BQ: Insert Promoted (EW)` after it would change the return to `{success: true, kind: 'bigquery#...'}` — breaking the Slack confirmation message.

**Workaround**: Add a `Return <Original Terminal>` passthrough Code node at the end:
```js
// Terminal node: return original shape regardless of audit success/failure
return [{ json: $('Promote Result').item.json }];
```
Route both the success path and the error path (from `onError: continueErrorOutput`) into this single passthrough terminal. The caller always receives the expected shape.

---

## 4. BigQuery streaming insert ignores column `DEFAULT` values

**Problem**: `tabledata.insertAll` (streaming insert) does NOT apply `DEFAULT CURRENT_TIMESTAMP()` or any other column defaults from the table schema. Only DML queries (`INSERT INTO ... VALUES ...`) apply defaults. Streaming expects every NOT NULL field to be explicitly supplied.

**Symptom**: First smoke test of WF-BQ-Audit-Insert returned:
```json
{"insertErrors": [{"errors": [{"message": "Missing required field: queried_at"}]}]}
```
Despite `queried_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP()` in the schema DDL.

**Workaround**: Every Builder Code node must explicitly set all NOT NULL timestamp fields:
```js
discovered_at: new Date().toISOString(),
last_updated_at: new Date().toISOString(),
queued_at: new Date().toISOString()   // for pending_classification
```

---

## 5. BigQuery sandbox tier blocks streaming entirely

**Problem**: GCP projects on BigQuery sandbox (free tier, no billing account linked) return:
```
HTTP 403 PERMISSION_DENIED
"Access Denied: BigQuery: Streaming insert is not allowed in the free tier"
```
This is a billing-tier restriction, not an IAM or scope issue. The SA can have `BigQuery Data Editor` and the JWT can have the correct scope — sandbox still blocks.

**Pre-flight check**: Before building any streaming-insert integration, verify the project has billing linked:
- BigQuery Console should NOT show "Sandbox" banner
- Or test with a smoke row to `insertAll` and confirm HTTP 200

**Fix**: Link a billing account to the GCP project (upgrade to standard tier). Cost is pennies/month for audit-trail workloads.

---

## 6. Schema changes via `tables.patch` (bypass `bq` CLI + gcloud auth)

**Problem**: `bq` CLI requires Python 3.13 (not always available). `gcloud` CLI requires interactive Workspace reauth that non-interactive shells (VS Code terminal, Claude Code bash) can't handle.

**Workaround**: Use the SA's existing JWT to call BigQuery's `tables.patch` REST endpoint directly — either via a one-shot n8n helper workflow or via `curl` with a manually-obtained token.

**Pattern** (n8n helper workflow — used for adding `recording_file_id` column):
```js
// In a Code node triggered by a temporary webhook:
// 1. Mint token with scope 'https://www.googleapis.com/auth/bigquery'
// 2. GET current table schema
const before = await helpers.httpRequest({ method: 'GET', url: tableUrl, headers: { Authorization: `Bearer ${token}` } });
// 3. Append new field
const newFields = [...before.schema.fields, { name: 'recording_file_id', type: 'STRING', mode: 'NULLABLE' }];
// 4. PATCH table with updated schema
await helpers.httpRequest({ method: 'PATCH', url: tableUrl, headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' }, body: JSON.stringify({ schema: { fields: newFields } }) });
// 5. GET again to verify
```

**Key**: `tables.patch` only needs `bigquery.tables.update` permission (included in `BigQuery Data Editor` at dataset level). No `bigquery.jobs.create` needed (unlike DDL queries via `jobs.insert`).

---

## 7. Token caching in subworkflow `staticData`

**Problem**: A shared subworkflow called 6+ times per parent execution (once per status transition) mints a fresh JWT and exchanges it for an access token on every call. At scale (50 meetings/day), that's 300+ token exchanges against Google's OAuth endpoint.

**Workaround**: Cache the access token in the subworkflow's `$getWorkflowStaticData('global')`:
```js
const staticData = $getWorkflowStaticData('global');
const nowSec = Math.floor(Date.now() / 1000);
let bqToken = staticData.bqToken;
const bqTokenExp = staticData.bqTokenExp || 0;

if (!bqToken || (bqTokenExp - nowSec) < 300) {  // 5-min safety buffer
  // ... mint fresh JWT + exchange ...
  staticData.bqToken = bqToken;
  staticData.bqTokenExp = nowSec + (tokenResp.expires_in || 3600);
}
```

**Verified**: Back-to-back smoke tests showed 2387ms (cold, minted fresh) → 732ms (warm, cache hit). 3.3x speedup. Cache persists across ALL invocations of the subworkflow, not just within one parent execution.

**PEM rotation caveat**: Cached tokens survive PEM rotation until their own 1-hour expiry. After rotating the PEM, clear the cache by deactivating + reactivating the subworkflow (resets staticData), or set `staticData.bqTokenExp = 0` manually.

---

## 8. Large node code updates via REST API (bypass MCP parameter limits)

**Problem**: The MCP `n8n_update_partial_workflow` tool works great for most node updates, but very large `jsCode` values (6000+ chars, like WF-12's `Filter + Prep Events` at 181 lines) can be impractical to pass through tool parameters.

**Workaround**: Use the n8n REST API directly with the API key from `.mcp.json`:
```python
import json, urllib.request

API_URL = 'https://chiefaiofficer.app.n8n.cloud'
API_KEY = '<from .mcp.json n8n-direct env>'

# GET current workflow
req = urllib.request.Request(f'{API_URL}/api/v1/workflows/{WF_ID}', headers={'X-N8N-API-KEY': API_KEY})
wf = json.loads(urllib.request.urlopen(req).read())

# Modify the node's jsCode in-memory
for node in wf['nodes']:
    if node['name'] == 'Target Node':
        node['parameters']['jsCode'] = node['parameters']['jsCode'].replace('old', 'new')

# PUT back (must include name, nodes, connections, settings, staticData)
put_body = json.dumps({
    'name': wf['name'], 'nodes': wf['nodes'], 'connections': wf['connections'],
    'settings': wf.get('settings', {}), 'staticData': wf.get('staticData')
}).encode()
urllib.request.urlopen(urllib.request.Request(
    f'{API_URL}/api/v1/workflows/{WF_ID}', data=put_body,
    headers={'X-N8N-API-KEY': API_KEY, 'Content-Type': 'application/json'}, method='PUT'
))
```

**Note**: PUT requires `name`, `nodes`, `connections`, `settings`, and `staticData` fields. Omitting any causes 400 Bad Request.

---

## 9. IF node output indices for `addConnection`

When adding connections from IF nodes (like `Node 7 - Has Recordings` or `Node 8b - Skip External Org?`), specify `sourceIndex` to target the correct branch:

```json
{"type": "addConnection", "source": "Node 7 - Has Recordings", "target": "New Node", "sourceIndex": 0}
```

- `sourceIndex: 0` = TRUE branch (first output)
- `sourceIndex: 1` = FALSE branch (second output)

Same applies to `onError: "continueErrorOutput"` nodes:
- `sourceIndex: 0` = success (main) output
- `sourceIndex: 1` = error output

n8n warns if you use numeric indices instead of `branch="true"/"false"` — both work, but `branch` is preferred for clarity.

---

## 10. Execute Workflow Trigger `workflowInputs.values` silently filters unknown fields

**Problem**: The `executeWorkflowTrigger` node at `typeVersion >= 1.1` accepts a `workflowInputs.values` array that DECLARES expected input fields. **Anything the caller passes in that isn't in this list is silently stripped before downstream nodes see it.**

**Concrete failure mode discovered during classify-then-promote debugging (session 2026-04-17, bug #8)**: a caller workflow passed `{ record_id, decision, category }` into the subworkflow. The trigger declared only:
```json
"workflowInputs": {
  "values": [
    { "name": "record_id" },
    { "name": "decision" }
  ]
}
```
The `category` field was filtered. Downstream `Validate + Route` received `category: undefined` and wrote `null` into the routed object. The bug manifested as "PM classification silently dropped" — no error, no log, just wrong behavior.

**Why it's hard to debug**: the caller side looks correct (category is in the outbound payload). The subworkflow side looks correct (Validate + Route reads `input.category` as any other field). The trigger's filtering is invisible unless you open the trigger node's parameters and read the `workflowInputs.values` list.

**Fix**: add every field the subworkflow needs to `workflowInputs.values`:
```json
"workflowInputs": {
  "values": [
    { "name": "record_id" },
    { "name": "decision" },
    { "name": "category" }
  ]
}
```

**Distinct from Tip #1**: Tip #1 is about `executeWorkflow` call-site nodes (the CALLER) auto-injecting broken `workflowInputs` at v1.2. This tip is about `executeWorkflowTrigger` subworkflow-entry nodes (the CALLEE) filtering caller inputs at v1.1+. Caller contract vs. callee contract — both can break independently.

**Rule of thumb**: when adding a new field to any subworkflow call, check BOTH sides — the call-site's payload shape AND the trigger's declared input list. If either drops the field, it never reaches the destination.

---

*Tips v1.1 — 2026-04-18. Tip #10 added from classify-then-promote debugging session (2026-04-17, bug #8 in the 8-bug series). See also: `tips/n8n-runtime-dataflow.md` for runtime-behavior tips from the same session (Slack rawBody signature, Validate+Route field loss, IIFE corruption, Is Skipped IF pattern, cross-node reference expressions).*
