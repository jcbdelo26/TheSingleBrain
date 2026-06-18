[< Back to README](../README.md)

# n8n Runtime Data-Flow Patterns

Hard-won operational knowledge about how data actually moves through n8n nodes at runtime. These are **behavioral** quirks — distinct from the **build-time / MCP** quirks covered in [`tips/n8n-executeworkflow-api-quirks.md`](n8n-executeworkflow-api-quirks.md). Each entry comes from a production bug, not theory.

**When to consult this file**: you're debugging a workflow that LOOKS correct in the UI but behaves wrong at runtime. Fields appear to drop, expressions compile but evaluate wrong, Slack signatures don't match, IF branches delete records. Start here before rewriting code.

**When to consult the other file**: you're debugging a workflow creation problem — MCP operations failing, API calls to n8n returning errors, version-specific field injection. Start with the executeWorkflow-quirks file.

---

## 1. Slack webhook signature verification requires `rawBody: true` + `$binary.data.data`

**Problem**: Slack's HMAC-SHA256 signature verification signs the exact bytes of the HTTP request body. If n8n's webhook node parses the body (default behavior — URL-decodes form fields into `$json`), the signature computation in downstream nodes sees a JSON-reconstructed string, which never matches Slack's signature of the original URL-encoded body.

**Concrete failure mode (session 2026-04-17, bug #4)**: WF-11b-Commands' `Verify Slack Signature` Code node computed HMAC over `JSON.stringify($json)`. Every click on a Slack button returned `invalid_signature`, even with correct signing secret. The bug masked the entire promote flow — no button click ever reached the decision logic.

**Fix**:

1. On the webhook node, enable `rawBody: true`:
   ```json
   "parameters": {
     "httpMethod": "POST",
     "path": "wf-11b-commands",
     "options": {
       "rawBody": true
     }
   }
   ```

2. In the Verify Signature Code node, read the raw body from `$binary.data.data` (base64-encoded) and decode:
   ```js
   const raw = Buffer.from($binary.data.data, 'base64').toString('utf8');
   const timestamp = $json.headers['x-slack-request-timestamp'];
   const sigBase = `v0:${timestamp}:${raw}`;
   const expected = 'v0=' + crypto.createHmac('sha256', signingSecret).update(sigBase).digest('hex');
   // timingSafeEqual compare expected vs $json.headers['x-slack-signature']
   ```

3. Parse the URL-encoded form payload MANUALLY in a downstream node (after signature verification passes) — don't rely on n8n's auto-parse because that only runs when `rawBody: false`.

**Guard against TypeError**: `crypto.timingSafeEqual` throws if the two buffers have different lengths. Check `.length` equality first and return `false` immediately if they differ.

**Cross-reference**: any webhook handling a cryptographically-signed payload (Slack, Stripe, GitHub) needs the same treatment. If your webhook looks correct but signature always fails, check `rawBody` first.

---

## 2. Validate + Route field-loss: explicit JSON rebuild silently drops unnamed fields

**Problem**: When a Code node rebuilds `$json` by returning an explicit object literal — the common "Validate + Route" pattern — **every field not named in the return literal is lost**. Downstream nodes that read `$json.somethingElse` get `undefined`, and the bug manifests as "data quietly disappeared between nodes" with no error.

**Concrete failure mode (session 2026-04-17, bug #7)**: WF-11b-Promote's `Validate + Route` node returned:
```js
return [{ json: { recordId, decision, namespace, pineconeHost } }];
```
The caller passed in `{ record_id, decision, category }`. The `category` field (critical for classify-then-promote) was dropped because the rebuild didn't name it. Downstream `Resolve PM Classification` read `$('Validate + Route').item.json.category` as `undefined` and resolved to `null`.

**Fix**: when rebuilding `$json`, explicitly preserve fields needed downstream:
```js
const category = input.category || null;   // Preserve PM classification
return [{ json: { recordId, decision, category, namespace, pineconeHost } }];
```

**Alternative (safer)**: spread the input first, then override:
```js
return [{ json: { ...input, recordId, decision, namespace, pineconeHost } }];
```
This preserves everything the caller passed unless explicitly overridden. Trade-off: downstream nodes can accidentally receive unexpected fields. The explicit-rebuild pattern is correct when you want a strict contract, but then the contract MUST enumerate every downstream-needed field.

**Rule of thumb**: every time you write a Code node that returns `{ json: { A, B, C } }`, grep the workflow for `$('<NodeName>').item.json.` references. If any reference a field NOT in `{A, B, C}`, you have a latent bug.

---

## 3. IIFE corruption in httpRequest `jsonBody` — use a Code v2 node upstream

**Problem**: n8n's expression engine struggles with immediately-invoked function expressions `(() => { ... })()` inside `httpRequest`'s `jsonBody` parameter. **REST API round-trips (PUT on workflow JSON via the n8n REST API)** can further corrupt complex expressions via `json.loads`/`json.dumps` escape-sequence handling. The result: an httpRequest node that looked correct yesterday silently returns malformed JSON today.

**Concrete failure mode (session 2026-04-17, bug #1)**: WF-11's `Node 18b - Slack PM Review` had a `jsonBody` like:
```
={{ (() => { const meta = $('Node 17...').item.json.metadata; const list = (meta.participant_emails || []).slice(0,5); return JSON.stringify({ channel: '#...', blocks: [...] }); })() }}
```
Slack returned `{"error":"invalid syntax"}` — not a schema error, a parse error. The IIFE had been corrupted during a prior PUT update; the expression engine evaluated it as a partial string concatenation.

**Fix**: replace the IIFE with a Code v2 node UPSTREAM of the httpRequest. The Code node builds the payload object in plain JavaScript; the httpRequest node just passes it through.

```
BEFORE: Node 18 (Pinecone Upsert) → Node 18b (httpRequest with IIFE jsonBody)
AFTER:  Node 18 → Node 18a (Code v2: builds payload) → Node 18b (httpRequest with jsonBody: "={{ JSON.stringify($json) }}")
```

Code v2 benefits:
- Full ES6 JavaScript (template literals, arrow functions, destructuring)
- No expression-engine escape semantics
- Output is a plain JS object at `$json`
- Survives REST PUT round-trips cleanly

**Rule of thumb**: if your `jsonBody` expression exceeds one template literal or uses any control flow (map, filter, reduce, if), move it to an upstream Code v2 node. The httpRequest node should only ever contain `={{ JSON.stringify($json) }}` or a simple field reference.

---

## 4. `Is Skipped?` IF pattern for blocked-path record preservation

**Problem**: When a Router/Validator node returns `{ skipped: true, status: 'blocked_<reason>' }` to indicate "no action needed, record is in a valid blocked state", a naive downstream `Decision?` IF that checks `$json.decision === 'promote'` will route the blocked item to the reject branch — which may contain destructive operations (delete record, unpublish, etc.).

**Concrete failure mode (session 2026-04-17, bug #2)**: WF-11b-Promote's `Record Exists + Route` detected `metadata.sb_reclassify_pending === true` and returned `{ skipped: true, status: 'blocked_reclassify_pending' }`. The downstream `Promote or Reject?` IF evaluated `decision === 'promote' && !skipped` → `true && !true` = `false` → routed to the REJECT branch → `Delete (Reject)` node → **record deleted from Pinecone**. A record that should have been preserved in its blocked state was silently destroyed.

**Fix**: insert an `Is Skipped?` IF node BEFORE the decision IF:

```
BEFORE:  Record Exists + Route → Promote or Reject? → {Promote path | Delete (Reject)}
AFTER:   Record Exists + Route → Is Skipped?
                                    ↳ TRUE:  Blocked Result (passthrough Code node; returns status, NO delete)
                                    ↳ FALSE: Promote or Reject? → {Promote path | Delete (Reject)}
```

The `Blocked Result` Code node is a terminal that returns the block reason without side effects:
```js
return [{ json: { recordId: $json.recordId, status: $json.status, skipped: true } }];
```

**Rule of thumb**: any IF node with a branch that performs destructive operations (delete, overwrite, archive) needs an upstream "is this a neutral/blocked case?" guard. Never conflate "not promote" with "actively reject".

---

## 5. Cross-node reference expressions when `$json` has been rebuilt

**Problem**: Inside a node's parameters, `$json` refers to the CURRENT node's input (i.e., the output of the immediately-upstream node). If an upstream node in the chain rebuilt its output (dropping fields per Tip #2) or is far upstream with different data, `$json.fieldName` will be wrong. The fix is `$('Named Upstream Node').item.json.fieldName`, which reaches back through the execution graph to the named node's output.

**Concrete failure mode (session 2026-04-17, bug #3)**: WF-11b-Promote's `V4: Re-upsert Source with Tombstone` used `$json.recordId` to identify which record to tombstone. By that point in the flow, multiple nodes had rebuilt `$json`, and `recordId` was no longer at the top level. The node silently upserted to `recordId: undefined`, corrupting the source record's tombstone.

**Fix**: reference the authoritative source of `recordId` by node name:
```
$('Record Exists + Route').item.json.recordId
```

`Record Exists + Route` is the node that originally resolved the recordId from Pinecone. Its output is stable across any downstream rebuild.

**When to use `$json` vs. `$('NamedNode').item.json`**:
- `$json` — when the field you need is at the top of the IMMEDIATE upstream node's output. Fast, readable.
- `$('NamedNode').item.json.X` — when the field originates further upstream and intermediate nodes may have restructured the data. Explicit, survives refactoring.

**Rule of thumb**: for any field that uniquely identifies an entity (recordId, conferenceId, userId, eventId), always reference by named node. Never rely on `$json` carrying it through multiple rebuilds — that's a fragile contract.

---

*Runtime Dataflow Tips v1.0 — 2026-04-18. Five initial entries from the classify-then-promote debugging session (2026-04-17). Covers bugs #1, #2, #3, #4, #7 from the 8-bug series. Bug #5 is covered as Tip #1 in [`n8n-executeworkflow-api-quirks.md`](n8n-executeworkflow-api-quirks.md). Bug #6 (field name mismatch `recordId` vs `record_id`) is a simple string-match issue, not a pattern worth a canonical tip. Bug #8 (workflowInputs.values filter) is Tip #10 in the executeWorkflow file. See also: CLAUDE.md "n8n MCP Gotchas" for one-liner summaries.*
