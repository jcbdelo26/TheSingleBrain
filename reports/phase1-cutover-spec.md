# Phase 1 Cutover Payload Spec — WF-11 Folder-Structure Routing (Path Y' — Routing Only)

**Plan**: [help-me-brainstorm-how-partitioned-rocket.md](help-me-brainstorm-how-partitioned-rocket.md) — Round 4 Phase 1 atomic apply, scope-revised 2026-04-28 per /co-validate Round 4
**Date drafted**: 2026-04-27 (original) | **Path Y' rewrite**: 2026-04-28
**Status**: ✅ Path Y' adopted (per Codex /co-validate finding); ✅ R1 PASS (7 fixes applied); ⚠️ R3 ISSUES_FOUND→Option-B-applied (CRITICAL upstream-data-shape gap addressed by reading GHL response via `$('Node 11c - Merge GHL Response').all()` item-pairing — Node 12c jsCode in §3.1 + resolved-payload JSON updated 2026-04-28 evening); ⏳ re-R3 needed to validateOnly the Option-B-amended payload + verify GHL customField shape against live response; user sign-off pending; **scheduled to apply AFTER Phase C closure**
**Branch**: `feature/wf-11-meet-recording-sync`
**Workflow**: WF-11 Meet Recording Sync (`IVkTrwmXcpuGDu6J`)
**Prerequisites**: P1 ✅ ship-ready; P2 ✅ ship-ready (note: precopy_claim + slack_notification_dedup ship empty for Phase 1; consumed by Phase 1.7); registry-bootstrap script ✅ outline drafted, **must run before this cutover**.

> ⛔ **2026-04-29 EVENING UPDATE — APPLY BLOCKED**
>
> Today's bootstrap dry-run (workflow `uGrfgBsBz7HYuDMG`) surveyed 2,500 GHL contacts via `/contacts/?locationId=FgaFLGYrbGZSBVprTkhR` and empirically falsified this spec's central data assumption: **zero contacts have populated `customFields[]`**. The R3 PASS-with-caveat ("no matched-meeting fixture in window so live GHL `customFields[]` payload not captured") is no longer a tolerable caveat — the data shape Node 12c depends on does not appear in production.
>
> **/co-validate** (Codex + Claude, 2026-04-29 evening) converged on rejecting the companyName fallback and recommending instead: **email-domain-as-canonical-key, derived from `organizer_email`/`participant_emails` in `conference_ledger`, with companyName as display metadata only and a curated override/alias table for multi-domain orgs**. Generic domains (gmail.com, etc.) fail-closed to Unmatched.
>
> **Required before apply** (any of these paths):
> 1. **Probe** `/contacts/search/duplicate?email=<known-CAIO-client>` via the deactivated workflow to apples-to-apples verify whether customFields populate via the SEARCH endpoint (Node 11b's actual code path) — 1 min, read-only
> 2. **If probe confirms customFields absent**: Round 5 amendment to this spec rewriting Node 12c jsCode for domain extraction; new R1 + R3 cycle; SOP Deviation #N+2 logged
> 3. **Schedule-pressure fallback**: defer Phase 1 cutover entirely; restore pre-Round-4 per-person lazy-create behavior in Node 12c
>
> Canonical truth: see [`write-a-skill-that-reflective-puddle.md`](write-a-skill-that-reflective-puddle.md) §"2026-04-29 Addendum" + §"Decision Pending — REVISED after /co-validate".

---

## 0. Why this spec was rewritten (Path Y' rationale)

The prior version of this spec attempted to bundle two architecturally distinct concerns under one Phase 1 atomic apply:

1. **Routing change** — registry-keyed folder filing (what the brief actually asks for)
2. **Dedup substrate migration** — replacing `staticData.processedFiles` with BQ-backed `precopy_claim` (CX-5 finding from the parent plan)

Codex Round 4 /co-validate (2026-04-28) found the bundled scope was broken: Node 12d's BQ insertId collision doesn't gate Node 10 execution, and the spec didn't modify Node 6 (the upstream `staticData.processedFiles` reader). Net effect of the prior spec would have been **MORE duplicate Drive copies for matched items**, not fewer.

Path Y' splits the concerns:
- **Phase 1 (this spec)**: routing change only. Smaller, safer, ships the brief.
- **Phase 1.7 (new follow-up plan)**: dedup substrate migration. Two-stage rollout (parallel writes → switch read → drop staticData). Author separately.

Codex also recommended dropping runtime lazy-create from Phase 1 — the bootstrap script seeds all known clients at apply-time; runtime Node 13 is lookup-only; registry miss → Unmatched (matches Patricia-Promote operational pattern). This eliminates TOCTOU/race/sanitization-on-create complexity from Phase 1's runtime.

---

## 1. Purpose (revised)

Modify WF-11's matched-meeting routing to file recordings into client-named subfolders inside `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` based on a pre-bootstrapped `client_folder_registry` lookup. Registry miss → Unmatched (Patricia handles via existing Slack Promote flow).

**What changes in Phase 1 cutover (Path Y')**:

| Change | Why |
|---|---|
| Insert Node 12c (Code: client_id resolution + registry lookup) after Node 12b TRUE | Replace `ghlContactName` per-person folder lookup with canonical `client_id` per-org registry lookup (CX-2 + V-6) |
| Insert Node 12c-IF (IF: route on `clientFolderId`) after Node 12c | Branch matched-with-folder vs registry-miss-or-multi-org (O3 strict-Unmatched) |
| Modify Node 13 jsCode: simplify to PATCH-only (skip if `skipDriveOps OR copiedFileId == null`); reads `clientFolderId` from upstream | Remove the existing list-or-create-or-PATCH dance; folder existence is guaranteed by bootstrap |

**Phase 1 Y' explicitly does NOT solve CX-5 (duplicate-Drive-copy on workflow failure)** — that residual persists until Phase 1.7 ships the staticData→BQ migration. Today's failure mode (workflow error → staticData write lost → next-poll re-emit → Node 10 re-fires `files.copy` → duplicate file IDs) is unchanged by Phase 1. Acceptable because WF-11 has been stable (100/100 success per latest EOW); the latent bug isn't currently triggering. Phase 1.7 should be prioritized within ~2-4 weeks of Phase 1 ship to keep the latent-bug window short.

Additionally, the Node 13 PATCH error path under Phase 1 Y' inherits the existing pre-Path-Z behavior: a PATCH-failed item is still marked processed by Node 13a (downstream, unchanged) and never retries. This is functionally equivalent to baseline (not a regression), but flagged here as accepted residual covered by Phase 1.7's improved retry semantics.

**What does NOT change in Phase 1 (Path Y')** — explicit deferrals:

- ❌ Node 12d (BQ pre-copy claim) — DEFERRED to Phase 1.7
- ❌ Node 13a removal — STAYS (existing matched-path staticData.processedFiles writer)
- ❌ Node 14a — UNCHANGED (existing unmatched-path staticData.processedFiles writer)
- ❌ Node 6 modification — DEFERRED to Phase 1.7 (continues reading staticData.processedFiles)
- ❌ Dedup External-Org Alert migration — DEFERRED to Phase 1.7 (continues using `staticData.externalOrgAlertsSeen`)
- ❌ Path Z IF condition (`=== 'teams@chiefaiofficer.com'`) — UNCHANGED (Phase 1.5 owns the `endsWith(...)` extension)
- ❌ Lazy-create on registry miss — REMOVED per Codex; bootstrap covers all known clients; new clients route to Unmatched
- ❌ slack_notification_dedup, precopy_claim BQ tables — created by P2 but unused in Phase 1; consumed by Phase 1.7

---

## 2. Architectural Intent

```
Node 12b "Matched?" ── main[0] TRUE → Node 12c "client_id resolution + registry lookup" (NEW Code)
                                          ↓
                                       Node 12c-IF "Has clientFolderId?" (NEW IF)
                                          ├ main[0] TRUE  → Node 13 (MODIFIED: PATCH-only) → Node 13a (UNCHANGED) → Node 16
                                          └ main[1] FALSE → Node 14 (UNCHANGED — Unmatched) → Node 14a → Node 15 → Node 16
                              main[1] FALSE → Node 14 (UNCHANGED — joins from above)
```

**Key topology insight (R3-confirmed by main-agent live read 2026-04-28)**:

- Live WF-11 has 45 nodes
- Path Z IF "Teams Organized?" at `[2330, 280]`
- Node 12b at `[3540, 280]`
- Node 13 at `[3760, 160]`
- Node 13a at `[3980, 160]` (writes `staticData.processedFiles`; matched-path; STAYS in Phase 1)
- Node 14 at `[3760, 400]`
- Node 14a at `[3980, 400]` (writes `staticData.processedFiles`; unmatched-path; UNCHANGED)
- Bypass-Copy at `[2550, 440]` (Path Z FALSE branch; UNCHANGED)

---

## 3. New Node Specifications

### 3.1 Node 12c — Client_id Resolution + Registry Lookup (Code)

| Field | Value |
|---|---|
| `id` | `phase1y-client-id-and-lookup` |
| `name` | `Node 12c - ClientID Resolve + Registry Lookup` |
| `type` | `n8n-nodes-base.code` |
| `typeVersion` | `2` (verify at R3 against existing Code nodes in WF-11; majority is 2) |
| `position` | `[3620, 280]` (between Node 12b and Node 13; verify at R3) |
| `continueOnFail` | `false` (BQ outage handled inline as fail-open to Unmatched) |

**jsCode**:

```javascript
// Phase 1 Y': resolve canonical client_id from matched GHL contacts, then BQ-lookup
// the client_folder_registry to get the Drive folder ID.
//
// Multi-org rule (per O3 strict-Unmatched + V-7): exactly 1 distinct client_id → look up.
// 0 or ≥2 distinct → routedClientId=null → downstream IF routes to Unmatched.
//
// Registry miss (no row for the resolved client_id) → clientFolderId=null → Unmatched.
// BQ outage (network error) → fail-open to Unmatched + log error context.
//
// Patricia-Promote handles all Unmatched cases via existing Slack flow (no code change here).

const out = [];
for (const item of $input.all()) {
  const data = item.json;

  // Path Z bypass items: pass through unchanged. Existing Node 13 short-circuit downstream
  // handles `skipDriveOps` correctly. Don't query BQ for items that won't copy anyway.
  if (data.skipDriveOps) {
    out.push({ json: { ...data, clientFolderId: null, routingMode: 'metadata-only' } });
    continue;
  }

  // Step 1: distinct client_id resolution via Option B (R3 CRITICAL fix 2026-04-28).
  // Production Node 11c/Node 12 don't extract custom fields, so reading `data.matchedContacts`
  // would yield empty []. Reach back into Node 11c's raw GHL response via item-pairing,
  // filter to THIS meeting's contacts (conferenceId match), extract `client_id` from
  // customFields[]. GHL custom field shape: { id, key/fieldKey, value, ... }.
  const conferenceId = data.conferenceId;
  const upstreamItems = $('Node 11c - Merge GHL Response').all();
  const meetingContacts = upstreamItems
    .filter(it => it.json && it.json.conferenceId === conferenceId && it.json.contact)
    .map(it => it.json.contact);

  const distinctClientIds = [...new Set(
    meetingContacts
      .map(contact => {
        const cf = contact.customFields || [];
        const f = cf.find(x => {
          const k = (x.key || x.fieldKey || x.name || '').toLowerCase();
          return k === 'client_id' || k.endsWith('.client_id');
        });
        return f && f.value ? f.value : null;
      })
      .filter(id => id != null && id !== '')
  )];

  // R3-VERIFY at apply time: confirm GHL custom field's identifying property is `key`/`fieldKey`/`name`
  // (the loose match above tries all three). If GHL response uses a different shape (e.g., `customFieldId`),
  // R3 transcribes the verbatim live structure and tightens the match here.

  let routedClientId = null;
  let routingReason = 'unmatched_no_ghl_match';
  if (distinctClientIds.length === 1) {
    routedClientId = distinctClientIds[0];
    routingReason = 'matched_single_client';
  } else if (distinctClientIds.length >= 2) {
    routingReason = 'unmatched_multi_org_match';
  }

  if (!routedClientId) {
    out.push({ json: { ...data, routedClientId: null, routingReason, clientFolderId: null } });
    continue;
  }

  // Step 2: BQ registry lookup (synchronous via helpers.httpRequest inside Code node)
  // Auth: SA-IAM bearer minted INLINE here (BQ is NOT a DWD scope per CLAUDE.md; can't
  // reuse Node 8's Drive-scope token). Inline-mint follows WF-BQ-Audit-Insert's proven
  // `Mint BQ Token + Prepare Body` pattern: SA JWT (no `sub:` claim) + bigquery scope.
  // R3 transcribes the exact JWT-mint code from `bRGv8KZdBkSccllp` and adapts scope.
  let clientFolderId = null;
  try {
    // ----- BQ token mint (SA-IAM, NOT DWD-impersonation; BQ scope is SA-only) -----
    // R3-RESOLVE: replace the next ~15 lines with the verbatim mint logic from
    // WF-BQ-Audit-Insert.bRGv8KZdBkSccllp's `Mint BQ Token + Prepare Body` Code node,
    // but with scope = 'https://www.googleapis.com/auth/bigquery' (read+write) or
    // 'https://www.googleapis.com/auth/bigquery.readonly' (read-only is sufficient
    // for this lookup; tighter scope is preferred). The mint produces a string
    // `bqBearerToken` for the Authorization header below.
    const bqBearerToken = await __MINT_BQ_TOKEN__(); // R3 inlines the SA-JWT mint pattern

    const queryBody = {
      query: 'SELECT drive_folder_id FROM `high-bee-492616-f4.single_brain_audit.client_folder_registry` WHERE client_id = @id LIMIT 1',
      useLegacySql: false,
      queryParameters: [{
        name: 'id',
        parameterType: { type: 'STRING' },
        parameterValue: { value: routedClientId }
      }],
    };
    // Production WF-11 binding: bare `helpers.httpRequest` (NOT `this.helpers...`).
    // Verified against live Node 13 jsCode captures at r3-pre-apply-checklist.md:121,137,149.
    const response = await helpers.httpRequest({
      method: 'POST',
      url: 'https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/queries',
      body: queryBody,
      json: true,
      headers: { Authorization: 'Bearer ' + bqBearerToken }
    });
    const rows = response.rows || [];
    if (rows.length > 0) {
      clientFolderId = rows[0].f[0].v;
      routingReason = 'matched_registry_hit';
    } else {
      routingReason = 'unmatched_registry_miss';
    }
  } catch (err) {
    // BQ outage: fail-open to Unmatched; preserve error for audit
    routingReason = 'unmatched_bq_error';
    out.push({ json: { ...data, routedClientId, clientFolderId: null, routingReason, _bqError: String(err.message || err) } });
    continue;
  }

  out.push({ json: { ...data, routedClientId, clientFolderId, routingReason } });
}
return out;
```

**Open R3 questions**:
- Does Node 12c need a sibling node upstream to mint the SA bearer token? Or does WF-11 have one (`Node 2 - JWT + Setup`)? Current `data.bqBearerToken` reference assumes upstream mint; R3 confirms.
- Does `this.helpers.httpRequest` work in n8n Code v2 nodes? If not, split into upstream HTTP query node + downstream Code that reads response.rows. R3 confirms.
- Field-name canonical for matched contacts (`matchedContacts` vs `ghlMatchedContacts`).

### 3.2 Node 12c-IF — Has clientFolderId? (IF)

| Field | Value |
|---|---|
| `id` | `phase1y-route-on-folder-id` |
| `name` | `Node 12c-IF - Has clientFolderId?` |
| `type` | `n8n-nodes-base.if` |
| `typeVersion` | `2.2` (matches Path Z IF + P1 pattern; R3-confirmed clean against live n8n) |
| `position` | `[3690, 280]` |

**Parameters** (same conditions schema as P1):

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
        "id": "phase1y-cond-folder-id-not-null",
        "leftValue": "={{ $json.clientFolderId }}",
        "rightValue": "",
        "operator": {
          "type": "string",
          "operation": "notEmpty",
          "singleValue": true
        }
      }
    ],
    "combinator": "and"
  },
  "options": {}
}
```

`main[0]` TRUE → Node 13 (modified PATCH-only); `main[1]` FALSE → Node 14 (existing Unmatched — joins existing topology).

---

## 4. Modified Node Specification

### 4.1 Node 13 — PATCH-only (no list/create)

**Current behavior** (per [`steady-metadata-carousel.md:101-110`](steady-metadata-carousel.md#L101)): short-circuit on `skipDriveOps`; else search-by-name + create-if-missing + PATCH addParents.

**New behavior** (Path Y'): short-circuit on `skipDriveOps OR copiedFileId == null`; else PATCH addParents using upstream-resolved `clientFolderId`. Folder existence guaranteed by bootstrap; lazy-create eliminated.

**New jsCode** (sketch — R3 finalizes against current Node 13 jsCode for surgical replacement):

```javascript
// Phase 1 Y': simplified Node 13 — PATCH-only.
// Bootstrap script seeded client_folder_registry + Drive folders for all known clients.
// Node 12c upstream resolved clientFolderId from registry. We just PATCH.
//
// Path Z bypass items short-circuit (skipDriveOps OR copiedFileId == null).

const out = [];
for (const item of $input.all()) {
  const data = item.json;

  // Short-circuit: bypass items + null fileId (P1's Node 14a-IF guards but defensive here)
  if (data.skipDriveOps || data.copiedFileId == null) {
    out.push({ json: { ...data, routingMode: data.routingMode || 'metadata-only' } });
    continue;
  }

  // PATCH the file's addParents to clientFolderId, removing the parent the file
  // currently lives under. Drive's `files.copy` (Node 10) places copies under the
  // teamsFolderId parent, so we removeParents=teamsFolderId (NOT 'root' — the file
  // was never in user's drive root; it's in `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`).
  // `data.teamsFolderId` is set by Node 8 - Build Items + Drive Token (verified at
  // R3 against live jsCode); pre-Path-Z baseline at r3-pre-apply-checklist.md:149
  // confirms this pattern.
  // clientFolderId guaranteed non-null here because Node 12c-IF gated to TRUE branch.
  // Production WF-11 binding: bare `helpers.httpRequest` (NOT `this.helpers...`).
  try {
    const teamsParent = data.teamsFolderId || '1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD';
    await helpers.httpRequest({
      method: 'PATCH',
      url: `https://www.googleapis.com/drive/v3/files/${data.copiedFileId}?addParents=${data.clientFolderId}&removeParents=${teamsParent}&supportsAllDrives=false`,
      headers: { Authorization: 'Bearer ' + data.driveAccessToken },
      json: true
    });
    out.push({ json: { ...data, routingMode: 'matched-registry' } });
  } catch (err) {
    // PATCH failure: log + pass through. Node 13a still marks processed; downstream Pinecone
    // proceeds. Re-route attempt happens on next-poll re-emit (existing failure mode).
    out.push({ json: { ...data, routingMode: 'matched-patch-error', _patchError: String(err.message || err) } });
  }
}
return out;
```

**Note**: `supportsAllDrives=false` because we're staying on personal Drive (per O1 final). Phase 1.5 / Shared-Drive plan flips this when substrate changes.

---

## 5. Connection Delta (~6 ops)

```
1. addNode Node 12c (Code: ClientID Resolve + Registry Lookup)
2. addNode Node 12c-IF (IF: Has clientFolderId?)
3. removeConnection Node 12b - Matched? → Node 13 (TRUE branch)
4. addConnection Node 12b - Matched? main[0] TRUE → Node 12c
5. addConnection Node 12c → Node 12c-IF
6. addConnection Node 12c-IF main[0] TRUE → Node 13
7. addConnection Node 12c-IF main[1] FALSE → Node 14 (joins existing FALSE branch from Node 12b)
8. updateNodeParameters Node 13 (jsCode replacement: PATCH-only)
```

**Op count**: ~7-8 ops (depending on whether `addNode` and adjacent `addConnection` count separately).

Per CLAUDE.md MCP gotcha: `addNode` requires connections in same atomic apply — both new nodes ship with all required connections in this single payload.

---

## 6. MCP Payload (skeleton — R3 resolves remaining placeholders)

```json
{
  "id": "IVkTrwmXcpuGDu6J",
  "intent": "Phase 1 Y' — registry-keyed routing with lookup-only Node 13. Pre-bootstrapped registry; runtime miss routes to Unmatched.",
  "operations": [
    {
      "type": "addNode",
      "node": {
        "id": "phase1y-client-id-and-lookup",
        "name": "Node 12c - ClientID Resolve + Registry Lookup",
        "type": "n8n-nodes-base.code",
        "typeVersion": 2,
        "position": [3620, 280],
        "parameters": { "jsCode": "<full jsCode from §3.1>" }
      }
    },
    {
      "type": "addNode",
      "node": {
        "id": "phase1y-route-on-folder-id",
        "name": "Node 12c-IF - Has clientFolderId?",
        "type": "n8n-nodes-base.if",
        "typeVersion": 2.2,
        "position": [3690, 280],
        "parameters": "<full conditions block from §3.2>"
      }
    },
    {
      "type": "removeConnection",
      "source": "Node 12b - Matched?",
      "sourceOutput": "main",
      "sourceIndex": 0,
      "target": "Node 13 - Route to Client Folder",
      "targetInput": "main",
      "targetIndex": 0
    },
    {
      "type": "addConnection",
      "source": "Node 12b - Matched?",
      "sourceOutput": "main",
      "sourceIndex": 0,
      "target": "Node 12c - ClientID Resolve + Registry Lookup",
      "targetInput": "main",
      "targetIndex": 0
    },
    {
      "type": "addConnection",
      "source": "Node 12c - ClientID Resolve + Registry Lookup",
      "sourceOutput": "main",
      "sourceIndex": 0,
      "target": "Node 12c-IF - Has clientFolderId?",
      "targetInput": "main",
      "targetIndex": 0
    },
    {
      "type": "addConnection",
      "source": "Node 12c-IF - Has clientFolderId?",
      "sourceOutput": "main",
      "sourceIndex": 0,
      "target": "Node 13 - Route to Client Folder",
      "targetInput": "main",
      "targetIndex": 0
    },
    {
      "type": "addConnection",
      "source": "Node 12c-IF - Has clientFolderId?",
      "sourceOutput": "main",
      "sourceIndex": 1,
      "target": "Node 14 - Route to Unmatched",
      "targetInput": "main",
      "targetIndex": 0
    },
    {
      "type": "updateNodeParameters",
      "nodeName": "Node 13 - Route to Client Folder",
      "updates": { "jsCode": "<new PATCH-only jsCode from §4.1>" }
    }
  ]
}
```

**R3-resolved values needed**:
- Concrete jsCode for Node 12c with `__MINT_BQ_TOKEN__()` placeholder replaced by verbatim SA-JWT mint logic from `bRGv8KZdBkSccllp.Mint BQ Token + Prepare Body` (BQ scope: `bigquery.readonly` for reads — tighter than the audit workflow's `bigquery.insertdata`)
- Concrete jsCode for Node 13 PATCH-only (against current Node 13 jsCode for surgical diff; preserve the `data.teamsFolderId` reference set by Node 8)
- Canonical matched-contacts field name (`matchedContacts` vs `ghlMatchedContacts`)
- Canonical client_id field name (`client_id` vs `clientId` vs `organizationId`)
- Final positions (live workflow may have drifted; rebase against current `n8n_get_workflow` read)
- typeVersion 2 vs 2.x for Code nodes (R3 confirms majority — observed `2` in prior reads)
- Confirm `data.teamsFolderId` is set by Node 8 (or upstream); if not, hardcode the constant `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` in the Node 13 PATCH URL builder (already provided as fallback in §4.1)
- Confirm `helpers.httpRequest` (no `this.`) is the n8n version-correct binding (R1 confirmed against r3-pre-apply-checklist.md:121,137,149 — 99% confident; R3 final check)
- Pre-draft the rollback reverse-delta payload as JSON to `reports/phase1-y-rollback-payload.json` (so rollback is "fire JSON" not "construct under pressure")

---

## 7. R1 Review (post-spec-completion gate)

Verify:
1. Node 12c logic correctness — Set-based distinct-client_id calc; field-name fallbacks; BQ query body shape; fail-open semantics
2. Node 12c-IF conditions schema matches P1 + Path Z precedent (typeVersion 2.2, conditions.options.typeValidation 'loose', combinator 'and')
3. Node 13 modified jsCode preserves the `skipDriveOps` short-circuit; PATCH semantics correct
4. Connection delta integrity — 2 addNodes + 5 connection edits + 1 updateNodeParameters; all atomic
5. CLAUDE.md gotchas: `addNode requires connections` (satisfied — both new nodes ship with paired connections); HTTP Request shape n/a (no new HTTP nodes); BQ streaming insert n/a (no streaming inserts in Phase 1)
6. Node 13's `supportsAllDrives=false` correct for personal Drive substrate (Phase 1.5 flips when substrate changes)
7. Auth pattern for the BQ query inside Node 12c — does `this.helpers.httpRequest` work in n8n Code v2? If not, split into separate HTTP node

## 8. R3 Review (immediate pre-apply)

1. `n8n_get_workflow(IVkTrwmXcpuGDu6J, mode: full)` — capture jsCode for Node 13 (current state); confirm Node 12b → Node 13 connection; confirm Node 14 input edges; confirm node positions
2. Capture jsCode for `Node 2 - JWT + Setup` to confirm BQ bearer mint pattern; resolve credential ID
3. Run `validateOnly: true` against the resolved payload — expect `valid: true, operationsToApply: 8` (or 7 if updateNodeParameters counts separately)
4. Confirm scheduler `active: true`; plan pause/resume bracket like P1 + P2
5. Capture pre-apply snapshot for rollback

## 9. Apply Procedure

After R1 + R3 PASS + Phase C closure + P1 applied + P2 applied + registry-bootstrap script ran successfully + user explicit "apply Phase 1":

```
1. n8n_update_partial_workflow({operations: [{type: "deactivateWorkflow"}]})
   Pause scheduler.

2. n8n_update_partial_workflow(<resolved payload from §6>)
   Expect: { saved: true, operationsApplied: 8, nodeCount: 47 } (was 46 post-P1; +2 new Code+IF)

3. n8n_get_workflow(mode: "structure") — verify topology matches §2

4. (recommended) n8n_test_workflow with synthetic inputs:
   - matched-with-known-client → expect Node 12c → 12c-IF TRUE → Node 13 PATCH → Node 13a
   - matched-with-unknown-client → expect 12c-IF FALSE → Node 14 (Unmatched)
   - multi-org meeting → expect 12c-IF FALSE → Node 14
   - bypass item (skipDriveOps:true) → expect Node 13 short-circuit

5. n8n_update_partial_workflow({operations: [{type: "activateWorkflow"}]})
   Resume scheduler.

6. Monitor first 2-3 polls for status=success, expected node execution counts.
```

Estimated wall time: ~5 min apply + ~90 min observation (3 × 30-min polls).

---

## 10. Post-Apply Verification

| # | Check | Pass criteria |
|---|---|---|
| 1 | Node count = (current-live + P1-net-add + 2). Current live is 45 per main-agent R3 read 2026-04-28; P1 adds 1 (Node 14a-IF); Phase 1 Y' adds 2 (Node 12c + Node 12c-IF). Expected = 48 if both P1 and this cutover have applied. | `n8n_get_workflow(mode: structure)` confirms |
| 2 | Node 12c + Node 12c-IF present | Inspection |
| 3 | Connections: 12b TRUE → 12c → 12c-IF; 12c-IF TRUE → 13; 12c-IF FALSE → 14 | Inspection |
| 4 | Node 13's jsCode matches new PATCH-only | Inspection |
| 5 | Synthetic matched-meeting routing test | Drive folder for that client gets the file as child |
| 6 | Synthetic registry-miss test | File routes to Unmatched/ via Node 14 |
| 7 | Live first-poll execution | Expected nodes execute; status=success |
| 8 | Existing 13a still writes processedFiles | `staticData.processedFiles` length increases per-success |

---

## 11. Rollback

Single-MCP-call stopgap available. Two options:

- **Stopgap**: `removeConnection Node 12b → Node 12c` to dead-end the matched path. Same pattern as Track 1 v2a (Deviation #3). Buys time without active production breakage.
- **Full reverse delta**: pre-apply snapshot → reverse all 8 ops (drop 2 nodes; restore Node 13 jsCode; restore Node 12b → Node 13 edge).

Path Y' simplification means full rollback is also small (~6-8 ops in reverse).

---

## 12. Phase 1.7 Pre-Spec (placeholder for separate plan)

**Phase 1.7 = dedup substrate migration** (staticData → BQ). Not in this Phase 1 cutover. To be authored as a separate plan with its own /co-validate cycle.

Sketch of what Phase 1.7 will cover:
- Modify Node 13a to ALSO write to BQ `precopy_claim` via Execute Workflow → WF-BQ-Audit-Insert (Stage A: parallel writes)
- Modify Node 14a similarly
- Migrate Dedup External-Org Alert to BQ `slack_notification_dedup` (Codex flagged: must use actual row-existence reads, NOT just insertId)
- After ≥1 week of parallel-writes stable: modify Node 6 to read from BQ instead of staticData (Stage B: switch read)
- After ≥1 week of BQ-read stable: drop staticData writes (Stage C: cleanup)
- Own R7-equivalent review (Node 6 is recording-fetch hot path with performance + reliability surface)
- BQ `insertId` is NOT durable dedup (~1-min best-effort window per Codex finding); dedup gating must use actual `SELECT` reads against precopy_claim

---

## 13. SOP Deviations (revised under Path Y')

- **#5** (Pull P2 into folder-structure plan) — **STILL NEEDED** since P2 ships ahead of Phase 1.7 consumption
- **#6** (Path Z reversal) — UNCHANGED (still in Phase 1.5 separate apply)
- **#7** (Phase 1b legacy reorg) — UNCHANGED (separate apply, R7b gated)
- **#8** (R7a waiver) — **STILL VALID** because Phase 1 Y' doesn't change data flow for non-teams@ organizers (Path Z still bypasses; their content surface unchanged)
- **#9 (NEW for Phase 1.7)** — dedup substrate migration with Node 6 hot-path modification. Two-stage rollout. Own R7-equivalent.

---

## 14. Status & Next

| Stage | Owner | Status |
|---|---|---|
| Path Y' rewrite | Claude | ✅ Done (this document) |
| R1 code-mechanics review on Path Y' spec | Subagent | Pending — dispatch when ready |
| R3 spec completion + topology resolution | Subagent (or main agent if subagent permission denied) | Pending — depends on R1 + Phase C closure |
| User sign-off | PTO | Pending |
| Apply | Claude | Pending — gated on Phase C closure + P1 applied + P2 applied + registry-bootstrap run + sign-off |

**Ships chronologically AFTER**: Phase C closure → P1 apply → P2 apply → registry-bootstrap script run → THIS cutover.
