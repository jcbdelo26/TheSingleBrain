# R3 Pre-Apply Checklist — Path Z WF-11 Ship

**Ship window**: 2026-04-23 PM
**Spec**: [`reports/steady-metadata-carousel.md`](steady-metadata-carousel.md) (Path Z — metadata-only routing for non-teams@ meetings)
**Workflow**: WF-11 Meet Recording Sync (`IVkTrwmXcpuGDu6J`) — Phase B freeze active
**Prerequisite state**: Track 1 v2a stopgap LIVE (`Node 12b.main[0] → Node 13` edge SEVERED); matched items currently dead-end at Node 12b.

**Completion rule**: ALL items must be checked before running `n8n_update_partial_workflow` with `validateOnly: false`. Items marked ★ are BLOCKERS (R1/R2/R3a/R3b surfaced; skipping risks production incident).

---

## Pre-Resolved Status (2026-04-22 ~00:10Z — Claude autonomous inspection)

R3 checklist items 1-5, 6, 8, 9 RESOLVED via live n8n MCP inspection before PTO wakeup. Evidence inline below. Items 7, 10, 11, 12, 13-20 remain for tomorrow.

## Section 1: Pre-Apply Inspections (read-only; ~20 min)

### ✅ Item 1 — Node 8 DWD scope grep ★ — RESOLVED (PASS)
**Why**: Path Z still uses Node 10 (Drive copy) on the teams@-organized branch. Node 10's auth requires `driveAccessToken` minted by Node 8 with full `/auth/drive` scope. If Node 8's JWT assertion uses `drive.readonly` or `drive.file`, Node 10 will 403 — but that's an existing-bug unrelated to Path Z.
**How**:
- `n8n_get_workflow` mode=full on `IVkTrwmXcpuGDu6J`
- Extract Node 8 (`Build Items + Drive Token`) jsCode
- Grep for the `scope:` field in the JWT assertion body
- Must contain literally `https://www.googleapis.com/auth/drive` (full scope)
**Pass criteria**: full `/auth/drive` scope present.
**Fail action**: block ship; Node 10 will continue failing on teams@ organizer path.
**EVIDENCE (2026-04-22 23:58Z)**: Node 8 jsCode line 44:
```
const jwt = buildJWT('https://www.googleapis.com/auth/drive', organizerEmail);
```
Full `/auth/drive` scope confirmed. PASS.

### ✅ Item 2 — organizerEmail field provenance grep ★ — RESOLVED (PASS)
**Why**: Path Z's new IF node conditions on `$json.organizerEmail`. If the field isn't set by the time flow reaches the IF, the condition always evaluates FALSE (undefined !== 'teams@...'), routing EVERYTHING through Bypass-Copy and losing content indexing for teams@-organized meetings too.
**How**:
- Extract Node 8 jsCode (already read for Item 1)
- Confirm the return shape includes `organizerEmail`
- If not, grep Node 6 (`Get Recordings`), Node 4 (`Filter Meet Events`) for the field
- Note the setter node
**Pass criteria**: `organizerEmail` is set upstream of the new IF position (at/before Node 9).
**Fail action**: before applying §8 ops, add a small Code node or modify Node 8 to set `organizerEmail` — OR move the IF downstream past whichever node sets it.
**EVIDENCE (2026-04-22 23:58Z)**: Node 8 return shape:
```
return readyRecordings.map(r => ({ json: {
  fileId, driveAccessToken, teamsdriveToken, teamsFolderId, unmatchedFolderId,
  conferenceId, organizerEmail, attendeeEmails, title, meetingDate, sbCategory
}}));
```
`organizerEmail` present on every item. Also set on external-organizer skip items (line 28). PASS.

### ✅ Item 3 — Node 11a jsCode inspection ★ — RESOLVED (PASS)
**Why**: Bypass-Copy routes directly to Node 11a (skipping Node 10 and Node 10a). If Node 11a reads `item.json.copiedFileId` or any Drive-side field that Node 10a produces, Bypass-Copy's `copiedFileId: null` breaks it.
**How**:
- Read Node 11a (`Extract External Emails`) jsCode
- Grep for `copiedFileId`, `driveAccessToken`, `$('Node 10'`, `$('Node 10a'` references
- Confirm it reads only from fields present on Node 8/9 output
**Pass criteria**: Node 11a independent of Node 10/10a output fields.
**Fail action**: augment Bypass-Copy's return shape to include whatever Node 11a reads (even with null/empty defaults).
**EVIDENCE (2026-04-22 23:58Z)**: Node 11a full jsCode:
```javascript
const original = $input.item.json;
if (original.copyFailed) {
  return [{ json: { ...original, email: null, noExternalEmails: true } }];
}
const externalEmails = (original.attendeeEmails || []).filter(e => e && !e.endsWith('@chiefaiofficer.com'));
if (externalEmails.length === 0) {
  return [{ json: { ...original, email: null, noExternalEmails: true } }];
}
return externalEmails.map(email => ({ json: { ...original, email } }));
```
Reads only `$input.item.json.copyFailed` + `$input.item.json.attendeeEmails`. Zero dependency on `copiedFileId`, `driveAccessToken`, or any Node 10/10a-produced field. Bypass-Copy items (with `copyFailed` absent/falsy + `attendeeEmails` preserved via `...item` spread) flow through Node 11a cleanly. PASS.

### ☐ Item 4b — Node 18b jsCode inspection ★ (added 2026-04-22 ~01:30Z per parent plan §20.5 after R2 code-reviewer caught that Option A dismissal was based on the wrong Slack card)
**Why**: Screenshot in §20 shows Node 15's UNMATCHED-path card. Path Z's metadata-only items with successful GHL match route through the MATCHED path → Node 18b (Slack PM Review), a different code path not in the screenshot. If Node 18b dereferences `clientFolderId` for a Drive folder link, null `clientFolderId` on metadata-only items could produce broken cards.
**How**:
- `n8n_get_workflow` mode=full on `IVkTrwmXcpuGDu6J`
- Read Node 18b (`Slack PM Review`) parameters
- Grep for `clientFolderId`, `driveLink`, `folder_url`, or any URL-construction expression
**Pass criteria**: absent OR null-guarded in the expression.
**Fail action**: add a small updateNode op to Node 18b to handle null `clientFolderId` gracefully (e.g., omit the Drive-link field from the Slack card payload when `routingMode === 'metadata-only'`). Atomic apply grows from 8 ops to 9.

### ✅ Item 4 — Node 16 embedding input field inspection ★ — RESOLVED (MAJOR WIN)
**Why**: Node 16 is `n8n-nodes-base.httpRequest` — it POSTs to OpenAI embeddings with a body that references some item field. If that field is `transcript` (set by Node 13 or similar on the drive-copy path), metadata-only items reach Node 16 with no `transcript` and Node 16 either fails or embeds empty input.
**How**:
- Read Node 16 (`OpenAI Embedding`) parameters
- Find the `body` or `jsonBody` content — identify the field reference (e.g., `{{ $json.transcript }}`)
- Trace upstream: which node sets that field?
**Pass criteria**: field is either already present on Bypass-Copy output path OR a synthetic fallback exists.
**EVIDENCE (2026-04-22 23:58Z)**: Node 16 (OpenAI Embedding HTTP Request) body reads:
```
"jsonBody": "={\"model\": \"text-embedding-3-small\", \"input\": \"{{ $('Node 12b - Matched?').item.json.title || '' }} {{ $('Node 12b - Matched?').item.json.meetingDate || '' }} {{ $('Node 12b - Matched?').item.json.ghlContactName || '' }} {{ ($('Node 12b - Matched?').item.json.attendeeEmails || []).join(' ') }}\"}"
```
**Node 16 ALREADY embeds metadata-only** (title + meetingDate + ghlContactName + attendeeEmails). **No transcript content read. No synthesizer node needed.**
**Atomic apply stays at 8 ops (NOT 9).** Major simplification vs original spec expectation.

### ✅ Item 5 — Node 13 current jsCode snapshot for rollback ★ — RESOLVED (CAPTURED)
**Why**: Rollback Scenario B (§13) needs the EXACT pre-modification jsCode text for `updateNode` to restore.
**How**:
- Read Node 13 jsCode from live workflow
- Save verbatim to `reports/node13-rollback-snapshot-apr23.txt` (or inline in this checklist when completing)
- Confirm it matches the spec's "pre-modification" baseline (post-Step-3 folder-create `supportsAllDrives` fix, but PRE any Path Z skip-branch)
**Pass criteria**: exact text captured.
**Fail action**: blocker — cannot apply without rollback capability.
**EVIDENCE (2026-04-22 23:58Z)** — current Node 13 jsCode (pre-Path-Z baseline, for Scenario B updateNode reverse):
```javascript
const item = $input.item.json;
const teamsdriveToken = item.teamsdriveToken;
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

// P8: Move file to client folder using teamsdriveToken (teams@ owns the destination)
// Previously used driveAccessToken (organizer) which may not have access to teams@'s folder
await helpers.httpRequest({
  method: 'PATCH',
  url: `https://www.googleapis.com/drive/v3/files/${copiedFileId}`,
  headers: { Authorization: `Bearer ${teamsdriveToken}`, 'Content-Type': 'application/json' },
  qs: { addParents: clientFolderId, removeParents: teamsFolderId, supportsAllDrives: 'true' },
  body: JSON.stringify({})
});

return [{ json: { ...item, clientFolderId, folderName } }];
```
Use this verbatim text (escaped appropriately) in Scenario B's `updateNode Node 13` revert payload.

## Section 2: Payload Validation (~5 min)

### ✅ Item 6 — `validateOnly: true` dry-run — RESOLVED (PASS)
**Why**: n8n MCP validates the entire 8-op Path Z payload in aggregate (9 ops if Item 4b null-guard added; 9 ops if §20.4 Option B selected; 10 ops if both).
**How**:
- Construct the atomic payload per spec §8
- Call `n8n_update_partial_workflow` with `validateOnly: true`
- Expect `valid: true, operationsToApply: 7` (or 9)
**Pass criteria**: exact op count match; zero validation errors.
**Fail action**: fix the specific validation error (likely node-id reference typo or missing parameter) and re-run.
**EVIDENCE (2026-04-22 ~00:05Z)**: `n8n_update_partial_workflow` with `validateOnly: true` on the 8-op payload returned:
```json
{ "success": true, "valid": true, "operationsToApply": 8 }
```
All 8 ops validate clean. Payload is ready for `validateOnly: false` apply tomorrow.

### ☐ Item 7 — jsCode round-trip post-hypothetical-apply
**Why**: n8n sometimes mangles jsCode string escapes on save-and-reload (backslash/quote edge cases). Not testable pre-apply; this item runs post-apply before Track 1 v2a re-enable.
**How**:
- After `validateOnly: false` apply succeeds (Section 4)
- `n8n_get_workflow` immediately
- Extract Node 13 jsCode + Bypass-Copy jsCode
- String-diff against the spec source
**Pass criteria**: zero character drift.
**Fail action**: if drift detected, reapply via `updateNode` with corrected escape; if persistent, rollback per §13 Scenario B.

## Section 3: Data & State Verification (~5 min)

### ✅ Item 8 — staticData.processedFiles persistence check — RESOLVED (PASS)
**Why**: Node 13a (`Mark Processed (matched)`) appends `fileId` to `staticData.processedFiles` to prevent re-processing on next poll. Path Z's metadata-only items reach Node 13a via the short-circuit branch of Node 13. If Node 13a reads `clientFolderId` or other fields that are null on metadata-only items, it may skip the mark → metadata-only items re-process every poll → Pinecone record churn.
**How**:
- Read Node 13a jsCode
- Confirm it marks based on `item.copiedFileId` (or similar upstream-stable field) rather than `clientFolderId`
- If it uses `clientFolderId`, amend Node 13a jsCode or update Bypass-Copy to preserve a stable unique ID
**Pass criteria**: Node 13a marks both routingMode values reliably.
**Fail action**: add a small updateNode op to Node 13a jsCode.
**EVIDENCE (2026-04-22 23:58Z)**: Node 13a full jsCode:
```javascript
const staticData = $getWorkflowStaticData('global');
if (!staticData.processedFiles) staticData.processedFiles = [];
staticData.processedFiles.push($input.item.json.fileId);
if (staticData.processedFiles.length > 1000) {
  staticData.processedFiles = staticData.processedFiles.slice(-1000);
}
return [$input.item];
```
Marks based on `item.fileId` (set by Node 8, preserved via `...item` through Bypass-Copy). Works identically for drive-copy and metadata-only items. PASS.

### ✅ Item 9 — BQ audit row schema sanity — RESOLVED (PASS)
**Why**: Path Z introduces `routingMode: 'metadata-only'` on item output. The existing `BQ: Build ghl_matched Row` Code node may not know about this field; if it tries to write it to a non-existent BQ column, the insert fails.
**How**:
- Read `BQ: Build ghl_matched Row` jsCode
- Check which fields it writes to BQ
- Confirm either (a) it doesn't write `routingMode` (new field is harmless, stays in n8n item but not in BQ), or (b) it does write it AND the BQ table has a matching column (inspect schema via query if needed)
**Pass criteria**: no BQ insert failure risk.
**Fail action**: either add the BQ column (Phase C scope; for now, omit routingMode from the BQ row build) or add the field to the row.
**EVIDENCE (2026-04-22 23:58Z)**: `BQ: Build ghl_matched Row` jsCode writes 14 fields to `conference_ledger`: `conference_id, recording_file_id, processing_status='ghl_matched', source_workflow='WF-11', execution_id, organizer_email, participant_emails, meeting_title, meeting_date, pinecone_namespace='caio-pending-review', pinecone_record_ids=[], sb_category, sensitivity, sb_recording_exempt, sb_exempt_reason, discovered_at, last_updated_at`. **`routingMode` is NOT written to BQ** — it stays in n8n item json only. Both drive-copy and metadata-only items produce identical BQ row schemas. No insert-failure risk. PASS.

## Section 4: Apply Gates (~2 min each)

### ☐ Item 10 — Deviation #4 co-signed by PTO
**Why**: SOP requires freeze-period deviations to be co-signed before apply.
**How**: PTO reviews spec §11 Deviation #4 language; appends to `docs/SingleBrain_SOP_Deviations.md` with own-signature.
**Pass criteria**: Deviation #4 entry appears in the register with PTO + Claude co-signatures.
**Fail action**: blocker.

### ✅ Item 11 — Emergency undo sequence drafted — RESOLVED (DRAFTED)
**Why**: Scenario B rollback per spec §13 lists 8-9 ops; must be pre-constructed before apply so it can fire quickly if needed.
**Pass criteria**: payload drafted.
**PAYLOAD (2026-04-22 ~00:15Z)** — Scenario B full Path Z undo, 9 ops (add 10th if Track 1 v2a re-enable was already applied):
```json
{
  "id": "IVkTrwmXcpuGDu6J",
  "operations": [
    {"type": "removeConnection", "source": "Bypass-Copy - Non-Teams@ Organizer", "target": "Node 11a - Extract External Emails", "sourceOutput": "main", "sourceIndex": 0},
    {"type": "removeConnection", "source": "IF: Teams Organized?", "target": "Bypass-Copy - Non-Teams@ Organizer", "sourceOutput": "main", "sourceIndex": 1},
    {"type": "removeConnection", "source": "IF: Teams Organized?", "target": "Node 10 - Copy to Teams Drive", "sourceOutput": "main", "sourceIndex": 0},
    {"type": "removeConnection", "source": "Node 9 - Split Recordings", "target": "IF: Teams Organized?", "sourceOutput": "main", "sourceIndex": 1},
    {"type": "removeNode", "nodeName": "Bypass-Copy - Non-Teams@ Organizer"},
    {"type": "removeNode", "nodeName": "IF: Teams Organized?"},
    {"type": "addConnection", "source": "Node 9 - Split Recordings", "target": "Node 10 - Copy to Teams Drive", "sourceOutput": "main", "sourceIndex": 1, "targetInput": "main", "targetIndex": 0},
    {"type": "updateNode", "nodeName": "Node 13 - Route to Client Folder", "updates": {"parameters.jsCode": "<verbatim pre-Path-Z jsCode from Item 5 evidence above>"}},
    {"type": "removeConnection", "source": "Node 12b - Matched?", "target": "Node 13 - Route to Client Folder", "sourceOutput": "main", "sourceIndex": 0}
  ]
}
```
Note: op 9 `removeConnection Node 12b → Node 13` only applies if Track 1 v2a re-enable (Item 12) was already executed. Omit op 9 if rolling back BEFORE reconnect.

### ⚠️ Item 12a — §20.4 Option B variant pre-drafted — DRAFT ONLY (regen + re-validate full Node 8 jsCode before apply)
**Why**: If PTO picks §20.4 Option B tomorrow (fix calendar-ID organizer case alongside Path Z), the atomic apply expands from 8 ops to 9 ops by adding `updateNode` on Node 8 (`Build Items + Drive Token`). Pre-drafting the Node 8 jsCode delta saves ~15 min tomorrow.

**⚠️ CRITICAL CAVEAT (per R3 code-review C3)**: the snippet below is a PATTERN sketch, NOT a drop-in replacement. The `updateNode` op sends the **full Node 8 jsCode** (~2685 chars), not a diff. Before apply, a human must:
1. Re-read Node 8's CURRENT jsCode via `n8n_get_workflow` (in case it drifted post-snapshot)
2. Substitute `effectiveOrganizerEmail` at ALL THREE sites: (a) the `endsWith('@chiefaiofficer.com')` skip check; (b) the `buildJWT(..., organizerEmail)` call — JWT `sub` must impersonate the fallback user so DWD works; (c) the return shape's `organizerEmail` field so downstream nodes see the effective value
3. Re-run `validateOnly: true` on the FULL constructed `updateNode` payload. Expect `operationsToApply: 9` (or 10 with Item 4b).
4. Sanity-check the full jsCode round-trips cleanly (Item 7 criterion)

Skipping any of the three substitution sites leaves partial coverage — e.g., substituting only the skip check but not the JWT `sub` means DWD still impersonates the calendar-ID "user" (which doesn't exist) → silent 403 → no data recovered from the fix.
**Node 8 bug root cause (per 2026-04-22 ~23:58Z inspection)**: Node 8's line ~28 does `if (!organizerEmail.endsWith('@chiefaiofficer.com')) { return [{ json: { skip: true, ... }}]; }`. When Calendar API returns a calendar-group-ID-as-organizer (e.g., `c_688d55...@group.calendar.google.com`), the check fails and the meeting silently routes to exempt.
**Option B fix pattern** (to be wrapped in an `updateNode` op with the FULL Node 8 jsCode + this delta inserted before the existing check):
```javascript
// Calendar-ID fallback (§20.4 Option B): if organizerEmail is a calendar group ID,
// fall back to first CAIO attendee as effective organizer
let effectiveOrganizerEmail = organizerEmail;
if (/^c_[0-9a-f]+@group\.calendar\.google\.com$/.test(organizerEmail)) {
  const firstCAIOAttendee = (attendeeEmails || []).find(e => e && e.endsWith('@chiefaiofficer.com'));
  if (firstCAIOAttendee) {
    effectiveOrganizerEmail = firstCAIOAttendee;
    console.log(`Node 8 calendar-ID fallback: ${organizerEmail} → ${effectiveOrganizerEmail}`);
  }
}
// Use effectiveOrganizerEmail instead of organizerEmail in the existing skip check + JWT impersonation
if (!effectiveOrganizerEmail.endsWith('@chiefaiofficer.com')) {
  return [{ json: { skip: true, reason: 'external_organizer', organizerEmail: effectiveOrganizerEmail, title, meetingDate, conferenceId } }];
}
// ... then use effectiveOrganizerEmail in `const jwt = buildJWT(...)` and the return shape
```
**Apr 23 procedure if PTO picks B**:
1. Read Node 8 current jsCode (~2685 chars; captured in snapshot file)
2. Insert the above delta in the appropriate place
3. Append `{type: "updateNode", nodeName: "Node 8 - Build Items + Drive Token", updates: {"parameters.jsCode": "<new full jsCode>"}}` to `path-z-atomic-payload.json` operations array
4. Run `validateOnly: true` — expect `operationsToApply: 9`
5. Proceed with apply

### ✅ Item 12 — Track 1 v2a re-enable payload drafted + VALIDATED — RESOLVED
**Why**: Single-op addConnection applied IMMEDIATELY after post-apply inspection passes (spec §8.1).
**Pass criteria**: op drafted + `validateOnly: true` returns clean.
**PAYLOAD (2026-04-22 ~00:15Z, re-validated 2026-04-22 ~01:45Z)**:
```json
{
  "id": "IVkTrwmXcpuGDu6J",
  "operations": [
    {"type": "addConnection", "source": "Node 12b - Matched?", "target": "Node 13 - Route to Client Folder", "sourceOutput": "main", "sourceIndex": 0, "targetInput": "main", "targetIndex": 0}
  ]
}
```
**EVIDENCE (2026-04-22 ~01:45Z)**: `n8n_update_partial_workflow` with `validateOnly: true` returned:
```json
{ "success": true, "valid": true, "operationsToApply": 1 }
```
Payload ready for `validateOnly: false` apply tomorrow (Item 15). Single-op, single-edit-reversible via one `removeConnection` (Scenario A rollback).

## Section 5: Apply Sequence (~5 min + 30 min verification)

Once all Section 1-4 items are ✓:

### ☐ Item 13 — Apply N-op Path Z atomic payload (N=8 baseline; 9 if Item 4b/§20.4-B; 10 if both)

**Persisted payload (2026-04-22 ~01:50Z)**: `reports/path-z-atomic-payload.json` contains the exact validated-clean 8-op operations array. Load-and-fire pattern for Apr 23:
```
mcp__n8n-direct__n8n_update_partial_workflow
  id: "IVkTrwmXcpuGDu6J"
  validateOnly: false
  operations: <contents of reports/path-z-atomic-payload.json "operations" field>
```
If Item 4b triggered +1 op: append an `updateNode` for Node 18b to the operations array (null-guard on `clientFolderId`); re-run `validateOnly: true` before apply.

If §20.4 Option B selected: append an `updateNode` for Node 8 adding calendar-ID regex fallback (see §20.4 draft below); re-run `validateOnly: true` before apply.
- `n8n_update_partial_workflow` with `validateOnly: false`
- Payload per spec §8
- Expect success + operationsApplied matches operationsToApply

### ☐ Item 14 — Post-apply `n8n_get_workflow` inspection
- Confirm new IF node + Bypass-Copy exist
- Confirm Node 13 jsCode contains the `if (item.skipDriveOps)` short-circuit
- Confirm connection graph matches §8 op list
- Run Item 7 jsCode round-trip check now

### ☐ Item 14b — Scheduler cadence awareness + Pinecone idempotency sanity (per R3 code-review C1)
**Why**: WF-11's Schedule Trigger fires every 30 min. The window between Item 13 (apply) and Item 15 (reconnect) is normally < 5 min — but if a scheduled poll happens to fire in that window, Node 9's Split Recordings output goes to the NEW IF node whose TRUE branch points to Node 10 (unchanged) and FALSE branch to Bypass-Copy → Node 11a. Node 12b stays severed from Node 13 (Track 1 v2a is still active). So any matched items in that window still dead-end, producing no new duplicates. **HOWEVER**, the metadata-only branch now WILL process items that in any earlier pre-Path-Z state dead-ended at Node 12b. Those items may share `fileId` values with staticData.processedFiles from pre-severance ghost-commits.
**How**:
- Check `staticData.processedFiles` via `n8n_get_workflow` mode=full right before Item 13 apply. If Gould's `fileId` (`1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V`) is already present, expect Node 13a to short-circuit on that fileId — but Node 16 embedding + Node 17 Pinecone upsert still run, so Pinecone idempotency must hold.
- Pinecone upsert in Node 17 must use a deterministic record ID (e.g., `conferenceId` or `conferenceId + fileId`). If yes: a re-run of the same item produces an IDEMPOTENT upsert (no duplicates). If no (UUID per run): Apr 23 first poll may create duplicate Pinecone records for any historically-processed items in the backlog.
- If the scheduler fires during the Item 13→15 window, AND staticData has pre-existing fileIds that match current-poll items, AND Pinecone record IDs are non-deterministic → risk of duplicates.
**Pass criteria**: EITHER (a) Pinecone upsert uses deterministic record ID (confirmed via Node 17 body inspection — `id` field derivable from `conferenceId`/`fileId`), OR (b) manually pause the Schedule Trigger (`n8n_update_partial_workflow` updateNode on `Schedule Trigger` to set `parameters.rule.interval[0].minutesInterval` to a large value) before Item 13 and restore after Item 15 + first manual poll verified.
**Fail action**: adopt option (b) — pause scheduler via updateNode, perform Items 13→15, resume scheduler after Item 16 passes.
**Recommended default**: if PTO hasn't verified Pinecone record ID determinism, use option (b) — ~1 min pause/resume cost vs non-zero duplicate risk.

### ☐ Item 15 — IMMEDIATELY apply Track 1 v2a re-enable
- Single-op addConnection per §8.1
- Do NOT wait for a poll (matched path stays severed until this op; no "healthy poll" can happen without it)

### ☐ Item 16 — First post-reconnect poll verification (~30 min wait)

**⚠️ Expect BACKLOG BURST on first poll** (per R3 code-review non-obvious #2): since Track 1 v2a has been severed since 2026-04-20T17:30Z (~48h by ship time), non-teams@ items have been dead-ending at Node 12b without ever reaching Node 13 / BQ matched path / Pinecone. The first post-reconnect poll will process ALL accumulated non-teams@ matched items in one batch via the Path Z metadata-only branch. Per parent plan §7, run the `accumulated_count` BQ query before Item 13 apply — if count > 50, execute the staticData pre-seed procedure. Don't be alarmed by 10–30+ new `ghl_matched` rows on first poll — that's the backlog draining, not a new bug.

**Pre-flight check (per R3 code-review non-obvious #3)**: Before Item 13 apply, spot-check `staticData.processedFiles` via `n8n_get_workflow` mode=full. If Gould's specific `fileId = 1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V` is present, Node 13a will skip staticData mark (already tracked), but upstream nodes (Node 11–12, 13 short-circuit, 16 embed, 17 Pinecone upsert) still run. Verify Pinecone idempotency per Item 14b. If the fileId is absent, Gould will mark as newly-processed on first successful poll — which is the expected win condition.

**Verification steps**:
- Trigger manual poll OR wait for scheduled poll
- Expected: mixed batch of teams@ and non-teams@ organized meetings + 48h backlog drain
- For teams@: Node 10 → ... → Node 13 (Drive flow) → BQ `ghl_matched` → Pinecone
- For non-teams@: Bypass-Copy → ... → Node 13 (skip branch) → BQ `ghl_matched` (`routingMode: 'metadata-only'`) → Pinecone

**Concrete pass criteria**:
1. **Execution status**: all polled items return successfully; zero `executionStatus: error` in `n8n_executions` for this poll
2. **BQ `conference_ledger` row for Gould** (queryable via BQ):
   - `conference_id` present
   - `recording_file_id = 1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V` (Gould's fileId)
   - `processing_status = 'ghl_matched'` (NOT `pending_classification`)
   - `organizer_email = allison@chiefaiofficer.com` (non-teams@)
   - `pinecone_namespace = 'caio-pending-review'`
   - `pinecone_record_ids` non-empty array
3. **Pinecone record verification**: query Pinecone `caio-pending-review` namespace for Gould's conferenceId. Expect 1 record with metadata including `title`, `meetingDate`, `ghlContactName`, `attendeeEmails`. Record vector dimension = 1536 (text-embedding-3-small).
4. **staticData.processedFiles** (`n8n_get_workflow` mode=full): Gould's fileId now present (idempotency lock for future polls).
5. **No Drive-side changes for non-teams@ path**: verify teams@ Drive's `Meet Recordings` folder has NOT gained any Gould-recording files (Path Z contract — we no longer copy Allison-owned files).
6. **Backlog drain metric**: count of new `ghl_matched` rows with `discovered_at` between `Item 13 apply time` and `Item 16 check time` ≈ `accumulated_count` measured in Item 16 pre-flight.

**Fail action**:
- Any execution error → Scenario A rollback (spec §13) via single `removeConnection Node 12b → Node 13`
- BQ row has `processing_status = 'pending_classification'` for Gould → Node 13 short-circuit not triggering; inspect Bypass-Copy → Node 13 flow
- No Pinecone record → Node 16 (embed) or Node 17 (upsert) failing on metadata-only path; inspect their per-execution outputs
- Drive copy appearing for non-teams@ → Path Z bypass not routing; IF node condition may be misconfigured (verify Item 14 post-apply inspection)

### ☐ Item 17 — Drive UI smoke check (Apr 23 PM)
- Log into teams@ Drive: confirm no new `Untitled` or `v0d-*` test files appearing unexpectedly
- Check Meet Recordings folder: confirm teams@-organized meetings still land in client subfolders as before
- Check a known non-teams@ meeting: confirm NO new Drive copy was created (that's the Path Z contract — we no longer copy those)

## Section 6: Post-Ship Housekeeping (Apr 23 PM, non-blocking)

### ☐ Item 18 — Delete V0-Test-Kit workflow
- `n8n_delete_workflow` on `AxG0PVSaXGsroVl7`

### ☐ Item 19 — Sweep 3 stray V0-d test files
- Run 1: `10CD-slXVPK1EebBCUTiADiv9XwGSFrv9` (Untitled, Allison's Drive) — use Allison-impersonating token
- Run 2: `1q_MmYAmBx9gzL8MCrooeWUH45z-nBivl` (v0d-throwaway-..., Allison's Drive)
- Run 3: `1_HSIbYWKgFcBkdnwCAcigiaHAyu-xHPl` (v0d-throwaway-..., teams@'s Drive)
- All via PATCH `{trashed: true}` — Allison-impersonating token works for Runs 1+2 (she owns); teams@ token works for Run 3

### ☐ Item 20 — Archive superseded specs
- Add header note to `reports/clean-ownership-handoff-piano.md` (Y-alt, superseded by Path Z per 2026-04-22 PTO pivot)
- Add header note to `reports/track2-atomic-apply-spec.md` (Y-strict, superseded by V0-d + Path Z chain)
- Neither file is deleted; kept for audit traceability

---

## Summary (updated 2026-04-22 ~01:30Z post-R1+R2 review + §20 retraction)

**Autonomous resolutions completed tonight (items 1-6, 8, 9, 11, 12)**: 10 items ✅

**New items from R1/R2 verification loops on parent plan §20**:
- **Probe 0** (NEW, parent plan §20.2): Inspect Node 11b's last execution response via `mcp__n8n-direct__n8n_executions` — 2-min highest-value diagnostic; may skip Probes 1+2 entirely. RUN FIRST on Apr 23 AM.
- **Probe 1** (conditional): HighLevel API direct check on Gould emails with `Version: 2021-07-28` header — 10-15 min if needed.
- **Probe 2** (conditional): WF-01 architecture inspection — 10 min if needed; fallback to `n8n_workflow_versions` if `n8n_get_workflow` fails.
- **Item 4b** (NEW): Node 18b jsCode inspection for `clientFolderId` dereferences — 2 min; may expand atomic apply from 8 to 9 ops if null-guard needed.

**Remaining for PTO / Apr 23 AM — REVISED SEQUENCE per R3 Codex co-validate 2026-04-22 ~01:45Z**:

Codex reframe: Item 4b is higher-priority than Probe 0 because it can CHANGE the payload shape (8→9 ops), while Probe 0 only diagnoses a potentially-separate Node 11b incident. Sequence payload-shape determinants FIRST; diagnostics SECOND.

1. **Item 4b** (2 min) — FIRST: inspect Node 18b for `clientFolderId` dereferences — may change payload from 8→9 ops
2. **Calendar-ID decision** (per parent plan §20.4): PTO chooses Option A/B/C — Option B changes payload from 8→9 ops (or 9→10 if Item 4b already triggered +1)
3. **Probe 0** (2 min) — post-payload-finalization diagnostic: inspect Node 11b's last execution response via `n8n_executions`. Resolves whether there's a separate Node 11b incident.
4. **Probes 1/2** (conditional 0-25 min): only if Probe 0 inconclusive, per parent plan §20.3 decision tree
5. **Item 10**: PTO Deviation #4 co-sign in `docs/SingleBrain_SOP_Deviations.md` (~10 min PTO time)
6. **Item 13**: Apply N-op payload (N=8 baseline; 9 if Item 4b or §20.4-B; 10 if both) via `n8n_update_partial_workflow` with `validateOnly: false` (~30 seconds execution)
7. **Item 14**: Post-apply `n8n_get_workflow` inspection (~2 min)
8. **Item 14b** (NEW per R3 code-review C1): Scheduler cadence + Pinecone idempotency sanity. Pause Schedule Trigger if deterministic record ID not confirmed (~1 min)
9. **Item 15**: Track 1 v2a re-enable (1-op payload validated clean 2026-04-22 ~01:45Z per Item 12 evidence below)
10. **Item 16**: First post-reconnect poll verification (~30 min wait) — expect backlog burst per R3 code-review non-obvious #2; verify concrete pass criteria (BQ row + Pinecone record + staticData) per R3 code-review I3
11. **Item 17**: Drive UI smoke check (~2 min)
12. **Item 7**: jsCode round-trip (post-apply, after Item 14)
13. **Items 18-20**: Post-ship housekeeping (non-blocking, Apr 23 PM)

**Blockers all GREEN (from autonomous pre-resolution)**:
- Item 1 (DWD scope): ✅ full `/auth/drive` confirmed
- Item 2 (organizerEmail): ✅ set by Node 8, propagates via ...item
- Item 3 (Node 11a): ✅ independent of Drive-side fields
- Item 4 (Node 16): ✅ already metadata-only; no synthesizer needed
- Item 5 (Node 13 snapshot): ✅ captured verbatim for rollback
- Item 6 (validateOnly dry-run): ✅ PASS — `valid: true, operationsToApply: 8`

**New R3 gates (orange — must resolve Apr 23 AM before apply)**:
- Probe 0: 2 min
- Item 4b: 2 min
- §20.4 calendar-ID decision: PTO 5 min
- Probes 1/2: conditional (0-25 min depending on Probe 0 outcome)

**Expected total time tomorrow (revised per R3 Codex co-validate)**:
- **Best case** (Item 4b clean, §20.4=A deferred, Probe 0 returns 200+empty): ~20 min pre-apply + ~5 min apply + 30 min observation = **~55 min total**
- **Realistic case** (Item 4b or §20.4-B changes payload by +1 op, requiring fresh validateOnly): **~60-75 min total**
- **Worst case** (Probe 0 returns 4xx or hits-not-matched forcing Node 11b bug investigation, OR both Item 4b + §20.4-B change payload): slips to Apr 23 EOD or Apr 24 AM

Codex reframe: the original "~50 min" estimate was under-counted because it assumed zero time for Path Z review itself. R3 Codex co-validate IS the Path Z review; it happened tonight 2026-04-22 ~01:45Z. No additional Path Z review needed tomorrow AM.

**Slip conditions**:
- Probe 0 returns hits-not-matched or 4xx → investigate Node 11b (§20.3 third quadrant)
- Probe 2 shows WF-01 DOES feed Node 11b → Path Z waits; WF-01 becomes PRIORITY 1 (§20.3 fourth quadrant)
- Item 4b fails (Node 18b dereferences clientFolderId) → add null-guard, re-dry-run, still ship same day
- Item 10 (PTO co-sign) unresolved → slip to Apr 24 AM
- First post-reconnect poll fails (Item 16) → Scenario A rollback (single MCP call from Item 11 payload)
