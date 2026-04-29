# ⛔ SUPERSEDED — Y-strict Path Never Shipped (V0-d Killed It)

> **This spec was superseded on 2026-04-22 ~21:37Z by the V0-d empirical result**: the V0-Test-Kit Run 3 probe confirmed cross-user `transferOwnership=true` is PERMITTED within `@chiefaiofficer.com` Workspace, making the grant-revoke pattern (Option C) unnecessary. The spec was then briefly replaced by Y-alt (`reports/clean-ownership-handoff-piano.md`), which itself was superseded by **Path Z** (`reports/steady-metadata-carousel.md`) after the 2026-04-22 ~23:45Z PTO directive pivot.
>
> **What actually shipped on 2026-04-23**: Path Z (metadata-only routing for non-teams@ meetings) + §20.4 Option B (calendar-ID fallback) + Node 12 hot-patch. See parent plan `reports/provide-clarity-what-s-the-splendid-journal.md` §22 + §23, and Deviation #4 in `docs/SingleBrain_SOP_Deviations.md`.
>
> **Retained in git history for audit traceability** — the 8 review rounds + M1-M8 findings on Y-strict formed the foundation that Y-alt then Path Z built on. V0-d's ownership-transfer feasibility is preserved as a Phase D fallback option if Path Z needs escalation.

---

# Track 2 Atomic Apply Spec — Apr 23 Ship Candidate

**Date drafted**: 2026-04-22 (post-V0, post-Step-3)
**Target workflow**: WF-11 (`IVkTrwmXcpuGDu6J`), versionId `bbb4055c-fa79-4881-a332-81eca17efde5` (post-folder-create-fix)
**Review status**: Pre-R1 draft
**Parent plan**: `reports/provide-clarity-what-s-the-splendid-journal.md` (approved after 4 review rounds)

---

## 1. Context + Pre-Apply State

**What's already done** (as of 2026-04-22 ~17:45Z):
- Step 3 — folder-create `supportsAllDrives` fix SHIPPED separately (per R4 Important #7 split). Node 13's jsCode now has `qs: { supportsAllDrives: 'true' }` on the POST folder-create call.
- Track 1 v2a — still in effect (Node 12b.main[0] = []).
- V0-a-teams@ — 404 confirms zero access.
- V0-a-Allison — audit log confirms owner=Allison, Private, no moves.
- V0-b — DWD via "n8n Google Meet and Gemini Notes" OAuth client, full `/auth/drive` scope.
- V0-c — SKIPPED; defensive posture chosen (see §5 below).
- Branch selection — **Branch C-1 locked** (Option C with dynamic `removeParents` via pre-PATCH read).

**Ready for Apr 23 apply after**: R1 + R2 + privacy-compliance-checker + R3 pre-apply review.

---

## 2. Fix Summary

Insert `Node 10b - Grant Teams Editor` between Node 10 and Node 10a. Modify Node 13's jsCode to add pre-PATCH parents-read + dynamic `removeParents`. Add `Node 13b - Revoke Teams Editor` as fan-out after Node 13. Rollback Track 1 v2a as a SEPARATE atomic call after the additive changes verify on one poll.

---

## 3. Node 10b — Grant Teams Editor (NEW HTTP Request node)

```json
{
  "name": "Node 10b - Grant Teams Editor",
  "type": "n8n-nodes-base.httpRequest",
  "typeVersion": 4.2,
  "position": [2550, 280],
  "onError": "continueErrorOutput",
  "parameters": {
    "method": "POST",
    "url": "=https://www.googleapis.com/drive/v3/files/{{ $json.id }}/permissions",
    "sendHeaders": true,
    "headerParameters": {
      "parameters": [
        {
          "name": "Authorization",
          "value": "=Bearer {{ $('Node 9 - Split Recordings').item.json.driveAccessToken }}"
        },
        {
          "name": "Content-Type",
          "value": "application/json"
        }
      ]
    },
    "sendQuery": true,
    "queryParameters": {
      "parameters": [
        { "name": "supportsAllDrives", "value": "true" },
        { "name": "sendNotificationEmail", "value": "false" }
      ]
    },
    "sendBody": true,
    "contentType": "json",
    "body": {
      "role": "writer",
      "type": "user",
      "emailAddress": "teams@chiefaiofficer.com"
    },
    "options": {}
  }
}
```

**Rationale for expression choices**:
- `$json.id` — Node 10b's direct input is Node 10's output `{kind, id, name, mimeType}`; `$json.id` = the copied file's ID
- `$('Node 9 - Split Recordings').item.json.driveAccessToken` — cross-node reference because Node 10's HTTP response replaces `$json` with the response body which doesn't carry `driveAccessToken` forward (R4 Critical #2 pattern). Node 9's output has driveAccessToken.
- Supports all drives + no notification email in **qs** (query string) per Drive v3 spec — NOT in body (R4 Critical #1 fix)
- Body has ONLY role/type/emailAddress — the body-only fields per Drive API
- `onError: continueErrorOutput` routes errors to an error-branch (see §8 connections) so workflow exec can complete without crashing (R4 Important #4 fix)

---

## 4. Node 13 — MODIFIED jsCode (dynamic removeParents + pre-PATCH parents-read)

**Diff** (3 additions vs Step-3 post-apply state):

1. Pull `driveAccessToken` from item (line 4 add)
2. Insert pre-PATCH GET to read current parents using organizer token (new block after line 14)
3. Modify PATCH qs to use dynamic `currentParent` (replace hardcoded `removeParents: teamsFolderId`)

**Full new jsCode**:

```js
const item = $input.item.json;
const teamsdriveToken = item.teamsdriveToken;
const driveAccessToken = item.driveAccessToken;  // NEW: for organizer-side GET
const copiedFileId = item.copiedFileId;
const teamsFolderId = item.teamsFolderId;
const rawFolderName = item.ghlContactName || 'Unknown Client';

// P5: Sanitize folderName — GHL contact names are external input
// Strip characters outside safe set, collapse whitespace, cap length
const folderName = rawFolderName
  .replace(/[^A-Za-z0-9 \-_.&()]/g, '')
  .replace(/\s+/g, ' ')
  .trim()
  .substring(0, 100) || 'Unknown Client';

// NEW P9: Read current parents as organizer (teams@ has editor via Node 10b but needs to know what to remove)
// Use driveAccessToken (organizer) because the file lives in their Drive;
// organizer has authoritative view of parents even after teams@ gets editor role
const parentsResult = await helpers.httpRequest({
  method: 'GET',
  url: `https://www.googleapis.com/drive/v3/files/${copiedFileId}`,
  headers: { Authorization: `Bearer ${driveAccessToken}` },
  qs: { fields: 'parents', supportsAllDrives: 'true' }
});
const currentParent = (parentsResult.parents && parentsResult.parents.length > 0) ? parentsResult.parents[0] : null;

// Search for existing client subfolder (use teamsdriveToken — teams@ owns folder structure)
const searchResult = await helpers.httpRequest({
  method: 'GET',
  url: 'https://www.googleapis.com/drive/v3/files',
  headers: { Authorization: `Bearer ${teamsdriveToken}` },
  qs: {
    q: `name='${folderName.replace(/\\/g, '\\\\').replace(/'/g, "\\'")}'  and '${teamsFolderId}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false`,
    supportsAllDrives: 'true',
    includeItemsFromAllDrives: 'true',
    fields: 'files(id,name)'
  }
});

let clientFolderId;
if (searchResult.files && searchResult.files.length > 0) {
  clientFolderId = searchResult.files[0].id;
} else {
  const createResult = await helpers.httpRequest({
    method: 'POST',
    url: 'https://www.googleapis.com/drive/v3/files',
    headers: { Authorization: `Bearer ${teamsdriveToken}`, 'Content-Type': 'application/json' },
    qs: { supportsAllDrives: 'true' },
    body: JSON.stringify({ name: folderName, mimeType: 'application/vnd.google-apps.folder', parents: [teamsFolderId] })
  });
  clientFolderId = createResult.id;
}

// P8 MODIFIED: Move file to client folder using teamsdriveToken (teams@ has editor role from Node 10b)
// removeParents is DYNAMIC based on actual current parent (may be organizer's root, not teamsFolderId)
const patchQs = {
  addParents: clientFolderId,
  supportsAllDrives: 'true'
};
if (currentParent && currentParent !== clientFolderId) {
  patchQs.removeParents = currentParent;
}
await helpers.httpRequest({
  method: 'PATCH',
  url: `https://www.googleapis.com/drive/v3/files/${copiedFileId}`,
  headers: { Authorization: `Bearer ${teamsdriveToken}`, 'Content-Type': 'application/json' },
  qs: patchQs,
  body: JSON.stringify({})
});

return [{ json: { ...item, clientFolderId, folderName } }];
```

---

## 5. Propagation-wait decision

**PTO's decision (2026-04-22)**: bake in defensive 5s Wait node unconditionally.

**Spec alternative proposed by Claude (for R1 review)**: the natural workflow chain from Node 10b through Nodes 11a/b/c/12/12b to Node 13 provides ~4-5s of delay. Given (a) 7-attendee GHL lookups (~2-3s), (b) aggregation, (c) IF routing, the total Node 10b → Node 13 gap exceeds 4s even without an explicit Wait.

**R1 decision point**: keep Wait node as planned (defensive) OR drop it (trust natural chain delay)?

If Wait kept: added to matched-only path to minimize scope. Position: between Node 12b.main[0] (TRUE) and Node 13 (when reconnected during Apr 23 rollback).

If Wait dropped: rely on natural chain; if first post-ship poll shows 403, revert to Wait.

---

## 6. Node 13b — Revoke Teams Editor (NEW HTTP Request node)

```json
{
  "name": "Node 13b - Revoke Teams Editor",
  "type": "n8n-nodes-base.httpRequest",
  "typeVersion": 4.2,
  "position": [3960, 160],
  "onError": "continueRegularOutput",
  "parameters": {
    "method": "DELETE",
    "url": "=https://www.googleapis.com/drive/v3/files/{{ $('Node 10 - Copy to Teams Drive').item.json.id }}/permissions/{{ $('Node 10b - Grant Teams Editor').item.json.id }}",
    "sendHeaders": true,
    "headerParameters": {
      "parameters": [
        {
          "name": "Authorization",
          "value": "=Bearer {{ $('Node 9 - Split Recordings').item.json.driveAccessToken }}"
        }
      ]
    },
    "sendQuery": true,
    "queryParameters": {
      "parameters": [
        { "name": "supportsAllDrives", "value": "true" }
      ]
    },
    "sendBody": false,
    "options": {}
  }
}
```

**Rationale for expression choices**:
- Cross-node references for both fileId AND grantId because Node 13's PATCH response replaces `$json` with `{id, parents}` — no way to reach Node 10's or Node 10b's output via `$json` at Node 13b (R4 Critical #2 pattern)
- `onError: continueRegularOutput` — Node 13b's job is cleanup; if it fails (transient 5xx), log but don't fail the workflow. File has already been routed. Accumulated failed-revokes get swept by Track 4b.

---

## 7. Connections (atomic apply ops for Apr 23)

```
BEFORE Apr 23 apply (current state):
  Node 10.main[0] → Node 10a
  Node 13.main[0] → Node 13a
  Node 12b.main[0] = []   ← severed by Track 1 v2a

AFTER Apr 23 apply (additive changes only):
  Node 10.main[0] → Node 10b
  Node 10b.main[0] → Node 10a     ← preserves downstream fan-out at 10a
  Node 10b.error[0] → <dead-end>  ← onError: continueErrorOutput target
  Node 13.main[0] → Node 13a (preserved) AND Node 13b (new fan-out at 13.main[0])

AFTER separate rollback call:
  Node 12b.main[0] → Node 13       ← Track 1 v2a rollback
```

---

## 8. Atomic apply ops (single `n8n_update_partial_workflow` call, Apr 23)

```jsonc
[
  // 1. Add Node 10b
  {
    "type": "addNode",
    "node": { /* see §3 above */ }
  },
  // 2. Add Node 13b
  {
    "type": "addNode",
    "node": { /* see §6 above */ }
  },
  // 3. Remove Node 10 → Node 10a edge (we'll re-route through 10b)
  {
    "type": "removeConnection",
    "source": "Node 10 - Copy to Teams Drive",
    "sourceOutput": "main",
    "sourceIndex": 0,
    "target": "Node 10a - Merge CopiedFileId",
    "targetIndex": 0
  },
  // 4. Add Node 10 → Node 10b edge
  {
    "type": "addConnection",
    "source": "Node 10 - Copy to Teams Drive",
    "sourceOutput": "main",
    "sourceIndex": 0,
    "target": "Node 10b - Grant Teams Editor",
    "targetIndex": 0
  },
  // 5. Add Node 10b → Node 10a edge (preserves downstream fan-out at 10a)
  {
    "type": "addConnection",
    "source": "Node 10b - Grant Teams Editor",
    "sourceOutput": "main",
    "sourceIndex": 0,
    "target": "Node 10a - Merge CopiedFileId",
    "targetIndex": 0
  },
  // 6. Add Node 10b.error[0] → <dead-end> (TBD — see open question below)
  {
    "type": "addConnection",
    "source": "Node 10b - Grant Teams Editor",
    "sourceOutput": "error",
    "sourceIndex": 0,
    "target": "<TBD — see §9>",
    "targetIndex": 0
  },
  // 7. Update Node 13's jsCode (§4 content)
  {
    "type": "updateNode",
    "nodeName": "Node 13 - Route to Client Folder",
    "updates": {
      "parameters.jsCode": "<full new jsCode from §4>"
    }
  },
  // 8. Add Node 13 → Node 13b edge (fan-out alongside existing Node 13 → Node 13a)
  {
    "type": "addConnection",
    "source": "Node 13 - Route to Client Folder",
    "sourceOutput": "main",
    "sourceIndex": 0,
    "target": "Node 13b - Revoke Teams Editor",
    "targetIndex": 0
  }
]
```

**Pre-apply**: `validateOnly: true` dry-run on full payload. Zero errors before live apply.

**Separate rollback call (after first post-apply poll verifies healthy)**:
```jsonc
[
  {
    "type": "addConnection",
    "source": "Node 12b - Matched?",
    "sourceOutput": "main",
    "sourceIndex": 0,
    "target": "Node 13 - Route to Client Folder",
    "targetIndex": 0
  }
]
```

---

## 9. Open design questions for R1

1. **Node 10b error-edge target**: where does the error branch terminate? Options:
   - (a) Dead-end (no target) — item is effectively dropped from matched path; processedFiles dedup doesn't mark it; next poll retries
   - (b) Back to Node 10a — treat as if permission grant silently failed; workflow continues but PATCH on Apr 23 will fail; suboptimal
   - (c) A new `BQ: Build failed_cleanup Row` node + insert — logs for Track 4 sweep; best for observability
   - **Recommendation**: (c) if easy, (a) as fallback

2. **Propagation-wait**: keep defensive 5s Wait node (PTO decision) OR drop it (trust ~4-5s natural chain delay)? See §5.

3. **Node 13 `currentParent === clientFolderId` edge case**: if a poll re-processes a file that's already been routed, `currentParent` would match `clientFolderId` → PATCH qs omits `removeParents` → addParents is a no-op → Drive returns 200. Good. No action needed, but R1 please confirm.

4. **Fan-out at Node 13.main[0]**: is it safe for Node 13a and Node 13b to run in PARALLEL after Node 13? Or does Node 13b depend on something only Node 13a produces? Node 13a marks `processedFiles` staticData; Node 13b revokes permission. These are independent. Parallel fan-out should be fine.

5. **Rollback trigger**: if Apr 23's first post-apply poll shows Node 13 returning 403 on PATCH or 5xx on the new GET parents-read, we re-sever Node 12b.main[0] → Node 13. Single `removeConnection` MCP call. No data loss.

---

## 10. Verification plan (post-apply)

1. First poll after rollback (~30 min post-rollback): inspect execution
   - Node 10b: status=success, output = { id: <permission-id>, role: "writer", ... }
   - Node 13's pre-PATCH GET: status=success, output = { parents: [<some folder ID>] }
   - Node 13's PATCH: status=success (200), file now has clientFolderId as a parent
   - Node 13a: marks processedFiles staticData successfully
   - Node 13b: DELETE returns 204; teams@ no longer has editor role
   - BQ: `ghl_matched` row written for the conference
2. +30 min poll: no regression; second matched item routes cleanly
3. +24h (2026-04-24): Q1 sign-off condition met (first end-to-end matched poll + design-verified)

---

## 11. Deviation #4 co-sign checklist for PTO

- [ ] V0 results summarized in Deviation #4 (done — V0-a, V0-b complete; V0-c skipped per PTO decision)
- [ ] R1 subagent review clean (pending)
- [ ] R2 Codex co-validate clean (pending)
- [ ] privacy-compliance-checker clean (pending)
- [ ] R3 pre-apply subagent review clean (pending)
- [ ] Node 10b error-edge target decided (open — see §9 Q1)
- [ ] Wait node decision (open — see §9 Q2)
- [ ] Allison notified re: historical orphan cleanup (Track 4a)
