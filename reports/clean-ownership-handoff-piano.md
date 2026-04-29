# ⛔ SUPERSEDED — Y-alt Path Never Shipped

> **This spec was superseded on 2026-04-22 ~23:45Z by Path Z** (`reports/steady-metadata-carousel.md`) following PTO directive pivot: (i) no Allison pre-ship communication available → Y-alt's M7 GDPR Art. 13/14 notification requirement could not be met; (ii) scope constraint to CAIO-team-member content only → Y-alt's core operation (copy + transfer ownership of Allison's recording) was explicitly ruled out.
>
> **What actually shipped on 2026-04-23**: Path Z (metadata-only routing for non-teams@ meetings) + §20.4 Option B (calendar-ID fallback) + Node 12 hot-patch. See parent plan `reports/provide-clarity-what-s-the-splendid-journal.md` §22 + §23, and Deviation #4 in `docs/SingleBrain_SOP_Deviations.md`.
>
> **Retained in git history for audit traceability** — the R1 + R2 + R3a Codex + R3b privacy-compliance-checker findings on Y-alt informed Path Z's design even though Y-alt itself was abandoned.

---

# Plan: WF-11 Track 2 — Y-alt Atomic Apply (transferOwnership)

**Parent plan**: [`reports/provide-clarity-what-s-the-splendid-journal.md`](provide-clarity-what-s-the-splendid-journal.md) §16.4 + §17 + §18
**Date**: 2026-04-22 ~21:45Z (post V0-d conclusive)
**Supersedes**: `reports/track2-atomic-apply-spec.md` (Path Y-strict / Option C grant-revoke — now dead path per V0-d result)
**Ship target**: 2026-04-23 PM
**Review gate**: R1 (code-reviewer) + R2 (Codex co-validate) + R7 (privacy-compliance-checker re-review) running now, reports consolidated tomorrow AM before R3

---

## 1. Context — Why Y-alt

V0-d probe (2026-04-22 21:37:30Z, V0-Test-Kit Run 3, fileId `1_HSIbYWKgFcBkdnwCAcigiaHAyu-xHPl`) confirmed:
- Workspace policy PERMITS cross-user ownership transfer within `@chiefaiofficer.com` domain via `permissions.create` with `transferOwnership=true + moveToNewOwnersRoot=true`
- Post-transfer owner = teams@; former owner demoted to Editor (canEdit: true, canDelete: false, canAddChildren: false); file relocated to new owner's My Drive root
- Ownership change is synchronous — no propagation lag

Path Y-alt is therefore structurally superior to Path Y-strict (Option C grant-revoke): no transient exposure window, no propagation race, no revoke partial-failure mode, no failed_cleanup sweep workflow needed.

## 2. Concrete Values Captured from V0

| Value | ID | Role in Y-alt |
|-------|-----|--------------|
| Failing file (Gould recording) parent | `1hh9QFN86KVL4Sg432hXViAzy2PpTJ2PJ` | Audit context only — `moveToNewOwnersRoot=true` relocates file, making this field moot post-transfer |
| Allison's Drive root | `0AL0juL5-nmYlUk9PVA` | Context only |
| Teams@ Meet Recordings folder | `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` | Unchanged (Node 10 still targets this; silently ignored for non-teams@ organizers; Node 10b + Node 13 fix post-hoc) |
| DWD OAuth client | `111110583348493424565` (n8n Google Meet and Gemini Notes) | Unchanged — same credential Node 10 uses; scope `/auth/drive` confirmed sufficient for permissions.create |

## 3. Node 10 — UNCHANGED

HTTP Request, POST `/files/{fileId}/copy`, auth = organizer's `driveAccessToken` from Node 8. Attempts `parents: [teamsFolderId]`:
- When organizer = teams@: succeeds; file lands in `teamsFolderId` with teams@ owner
- When organizer ≠ teams@: Drive silently drops `parents` (organizer has no write access to teams@'s folder); file lands in organizer's root with organizer as owner

The IF node at §3.5 routes based on this: teams@ organizer bypasses Node 10b entirely; non-teams@ organizer is sent through Node 10b for ownership transfer.

## 3.5. IF: Is Teams@ Organizer? — NEW (R2 C2 — deterministic self-transfer bypass)

IF node (typeVersion 2.2). Rationale: `permissions.create` with `role:owner + transferOwnership=true` on a file ALREADY owned by teams@ returns 400 `invalidSharingRequest` per Drive v3 docs (not idempotent). V0-d Run 3 only verified the cross-user case (Allison → teams@); the self-transfer case is documented-to-fail and would break currently-working teams@-organized matched path if Node 10b were invoked for those items. Short-circuit is deterministic; no API probe needed.

**Parameters**:
```
conditions:
  combinator: and
  options: { caseSensitive: true, leftValue: '', typeValidation: 'strict' }
  conditions:
    - id: teams-organizer-check
      leftValue: ={{ $json.organizerEmail }}
      rightValue: teams@chiefaiofficer.com
      operator: { type: string, operation: notEquals }
```

**Semantics**: `main[0]` (TRUE) = non-teams@ organizer → route to Node 10b for transfer. `main[1]` (FALSE) = teams@ organizer → route directly to Node 10a (skip Node 10b entirely).

**Why `notEquals`**: keeps the "interesting" path (non-teams@ → Node 10b) on the TRUE/default branch, matching n8n convention where TRUE is `main[0]`.

## 4. Node 10b — NEW: Transfer Ownership to teams@

HTTP Request node (typeVersion 4.4), auth = `driveAccessToken` from upstream (organizer's token, same as Node 10).

**Parameters**:
```
method: POST
url: =https://www.googleapis.com/drive/v3/files/{{ $json.copiedFileId }}/permissions
sendHeaders: true
  Authorization: =Bearer {{ $json.driveAccessToken }}
  Content-Type: application/json
sendQuery: true
  transferOwnership: true
  moveToNewOwnersRoot: true
  supportsAllDrives: true
sendBody: true
specifyBody: json
jsonBody: |
  {
    "role": "owner",
    "type": "user",
    "emailAddress": "teams@chiefaiofficer.com"
  }
onError: continueErrorOutput
alwaysOutputData: true
```

**Note**: `sendNotificationEmail` is OMITTED — Drive API forbids `sendNotificationEmail=false` on ownership transfers (confirmed V0-Test-Kit Run 2). Default is `true`; teams@ will receive 1 email per non-teams@-organized meeting. This is accepted residual (teams@ is our own account).

**Post-10b state**:
- Owner = teams@
- Parent = teams@'s My Drive root (since `moveToNewOwnersRoot=true`)
- Former owner (organizer, e.g., Allison) retains Editor role
- If organizer was already teams@: no-op, returns existing owner permission, file stays in `teamsFolderId`

## 5. Node 10b-Fail — NEW: Log Transfer Failure

Code node (typeVersion 2). Dead-ends on error edge from Node 10b.

**jsCode** (R1 M#4 / R2 I2 fix — uses `$input.item.json` instead of cross-node `$('...')` refs, which may lack pairedItem lineage on error-edge items; relies on Node 10b's `alwaysOutputData: true` to preserve upstream input fields on the error edge):
```javascript
const item = $input.item.json;
const err = item.error || {};
return [{ json: {
  failed_at: 'transferOwnership',
  fileId: item.copiedFileId || item.id || null,
  conferenceId: item.conferenceId || null,
  organizerEmail: item.organizerEmail || null,
  http_status: err.status || err.httpCode || null,
  error_message: err.message || JSON.stringify(err),
  timestamp_utc: new Date().toISOString()
}}];
```

Dead-ends (no downstream connection). Future: Phase C bolts this onto a `failed_cleanup` BQ table for observability.

**R3 BLOCKER** (per R2 I1): verify in n8n v4.4 that Node 10b's error-edge output with `alwaysOutputData: true + onError: continueErrorOutput` includes the original input fields. If error-edge items are error-shaped only (no upstream fields), this jsCode produces null fileId/conferenceId/organizerEmail and the failed_cleanup row is useless. R3 must dry-run a simulated 403 (e.g., via briefly-malformed qs) before live apply.

## 6. Node 13 — MODIFIED

Auth unchanged (`teamsdriveToken` = teams@'s token). Post-Node-10b, teams@ OWNS the file, so all operations succeed regardless of original organizer.

### 6.1 jsCode changes

Prepend pre-PATCH GET + dynamic removeParents logic. Keep the folder-create block unchanged (already patched with `supportsAllDrives=true` on 2026-04-22 Step 3).

Full Node 13 jsCode after modification:

```javascript
const item = $input.item.json;
const teamsdriveToken = item.teamsdriveToken;
const copiedFileId = item.copiedFileId;
const teamsFolderId = item.teamsFolderId;
const rawFolderName = item.ghlContactName || 'Unknown Client';

// P5: Sanitize folderName — GHL contact names are external input
const folderName = rawFolderName
  .replace(/[^A-Za-z0-9 \-_.&()]/g, '')
  .replace(/\s+/g, ' ')
  .trim()
  .substring(0, 100) || 'Unknown Client';

// Search for existing client subfolder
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

// Y-alt: Pre-PATCH GET to read actual current parent (R2 C3 — kept for empirical truth, not assumption of "root" alias)
// Post-Node-10b file may be in teams@'s root (non-teams@ organizer path) or in teamsFolderId (teams@ organizer path).
// teams@ owns the file in both cases, so this GET always succeeds modulo transient Drive 5xx.
// R3a Codex #4 fix: FAIL-CLOSED on GET failure. The whole point of keeping the GET is empirical truth;
// silently skipping removeParents on GET failure defeats that. If GET fails, throw to abort Node 13 entirely.
// The item then fails this execution; n8n polling cycle will retry on the next scheduled run.
let currentParent = null;
const parentsResult = await helpers.httpRequest({
  method: 'GET',
  url: `https://www.googleapis.com/drive/v3/files/${copiedFileId}`,
  headers: { Authorization: `Bearer ${teamsdriveToken}` },
  qs: { fields: 'parents', supportsAllDrives: 'true' }
});
// R1 M#3 fix: explicit empty-array handling — prevents silent dual-parent drift if Drive returns parents: []
const parentsList = Array.isArray(parentsResult && parentsResult.parents) ? parentsResult.parents : [];
if (parentsList.length === 0) {
  // Empty parents[] is unusual (orphan file?) — log and proceed without removeParents.
  // This is different from GET failure: here we confirmed the file HAS no parent, whereas GET failure means we don't know.
  console.warn('Y-alt pre-PATCH GET returned empty parents[]; proceeding with addParents only');
  currentParent = null;
} else {
  currentParent = parentsList[0];
}

// PATCH with dynamic removeParents. Idempotent: if file already in clientFolderId (retry path), removeParents is skipped and addParents is a no-op.
const patchQs = { addParents: clientFolderId, supportsAllDrives: 'true' };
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

### 6.2 Why no retry-on-403, no Wait node, no pairedItem hoist

- **No retry-on-403**: teams@ owns the file post-10b. Drive PATCH is synchronous; ownership transfer is synchronous. No propagation lag to protect against.
- **No Wait node**: Same reason. Transfer is complete when Node 10b returns 200.
- **No pairedItem hoist (M5)**: No permissionId to thread downstream. There's no revoke step.

## 7. Atomic Apply — 10 Ops in Single MCP Call

Op order per R2 I4 (destination edges added first, source reconnection second, old-edge removal last; `addNode` must precede any edge referencing the node):

1. **addNode**: `Node 10b - Transfer Ownership` (§4 spec; position [2550, 280] — between the IF node and Node 10a)
2. **addNode**: `Node 10b-Fail - Log Transfer Failure` (§5 spec; position [2550, 120])
3. **addNode**: `IF: Is Teams@ Organizer?` (§3.5 spec; position [2330, 280] — between Node 10 and Node 10b/10a)
4. **addConnection**: `Node 10b - Transfer Ownership.main[0]` → `Node 10a - Merge CopiedFileId` (success path; destination exists before source is reconnected)
5. **addConnection**: `Node 10b - Transfer Ownership.error[0]` → `Node 10b-Fail - Log Transfer Failure`
6. **addConnection**: `IF: Is Teams@ Organizer?.main[0]` (TRUE = non-teams@) → `Node 10b - Transfer Ownership`
7. **addConnection**: `IF: Is Teams@ Organizer?.main[1]` (FALSE = teams@) → `Node 10a - Merge CopiedFileId` (short-circuit bypass)
8. **addConnection**: `Node 10 - Copy to Teams Drive.main[0]` → `IF: Is Teams@ Organizer?` (source reconnection; Node 10 now feeds the IF)
9. **removeConnection**: `Node 10 - Copy to Teams Drive.main[0]` → `Node 10a - Merge CopiedFileId` (old edge removed last; harmless if n8n allows parallel outputs pre-removal)
10. **updateNode**: `Node 13 - Route to Client Folder` — jsCode change per §6.1

Pre-apply `validateOnly: true` dry-run must return `valid: true, operationsToApply: 10`.

### 7.1 Track 1 v2a Re-enable (SEPARATE atomic call, immediately after 10-op apply verification)

**Sequencing fix (R3a Codex #1)**: The prior draft said "after one successful matched-path poll completes" — impossible, because the matched path stays severed until this reconnect. Corrected semantics:

After the 10-op apply (§7) passes post-apply inspection (`n8n_get_workflow` confirms new topology matches spec — specifically IF node exists, Node 10b/10b-Fail exist, Node 13 jsCode has the pre-PATCH GET, connection graph matches §7 op list), **IMMEDIATELY** apply the single-op reconnect:

1. **addConnection**: `Node 12b - Matched?.main[0]` → `Node 13 - Route to Client Folder`

Verification happens on the FIRST post-reconnect poll (§13 item 1). Single-op, single-edit-reversible.

**If first post-reconnect poll fails** (Node 10b 403 or Node 13 PATCH 4xx): invoke Scenario A rollback (§14) — `removeConnection Node 12b → Node 13` takes the matched path back to Track 1 v2a severed state. Node 10b / Node 10b-Fail / IF node stay in the graph but are only exercised if an item reaches Node 12b.main[0], which now has no successor. Root-cause investigation proceeds at leisure.

## 8. What Dropped vs Y-strict (Obsoleted)

| Y-strict artifact | Y-alt disposition |
|-------------------|-------------------|
| Node 13b (revoke editor) | DELETED — no transient grant |
| 5s Wait node | DELETED — no propagation lag |
| M5 pairedItem hoist of grantPermissionId | DELETED — no permissionId to thread |
| M6 retry-on-403 on Node 13 PATCH | DELETED — no race condition |
| M8 Wait-node addNode op | DELETED — Wait node is gone |
| Phase C A2 failed_cleanup sweep workflow | DELETED — no failed-revoke state accumulation |
| GDPR 5-10s teams@-Editor exposure residual risk | ELIMINATED |

## 9. What Kept (Applies to Y-alt)

| Item | Rationale |
|------|-----------|
| M2 R3 pre-apply grep for item-field propagation through Nodes 11/11a/11b/11c/12/12b | Scope RETARGETED per R2 N1 — Y-alt's Node 13 consumes `teamsdriveToken + teamsFolderId + conferenceId + organizerEmail + ghlContactName + copiedFileId`; grep must verify `...item.json` spread preserves ALL of these, not just `driveAccessToken` |
| M3 try/catch around pre-PATCH GET | Kept (reject R1 Simplification #10 per R2 C3) — `'root'` alias behavior is V0-untested folklore; empirical truth via GET is one HTTP round-trip, worth it |
| M4 fan-out at Node 13.main[0] | N/A — Node 13b dropped; Node 13 → Node 13a is single-successor |
| M7 Allison pre-notification | Language UPDATED (ownership transfer, not transient Editor grant); still required; must be sent AFTER §15 test-file sweep per R2 I5 |
| R3 pre-apply checklist | REVISED (§12 of this spec — adds 4 new items from R1+R2) |
| Deviation #4 | REVISED (§10 of this spec — adds canTrash caveat and original-vs-copy distinction) |

## 10. SOP Deviation #4 — Y-alt Language

> **#4 (2026-04-23) — Path Y-alt**: Adding `Node 10b (transfer-ownership)` and `Node 10b-Fail (log-transfer-failure)` to WF-11; modifying `Node 13` jsCode (add pre-PATCH GET + dynamic removeParents); during Phase B freeze.
>
> **Compensating controls**:
> (a) V0 API verification COMPLETE 2026-04-22: V0-a-teams@ 404 (expected, confirms H2), V0-a-Allison via audit log + direct API (parents=`[1hh9QFN86KVL4Sg432hXViAzy2PpTJ2PJ]`), V0-b DWD scopes include `/auth/drive`, V0-d CONCLUSIVE 2026-04-22 21:37Z (V0-Test-Kit Run 3) — Workspace policy PERMITS cross-user transferOwnership within @chiefaiofficer.com domain.
> (b) R1 subagent code-review on Y-alt spec complete 2026-04-22.
> (c) R2 Codex staff-engineer co-validate on Y-alt spec complete 2026-04-22.
> (d) R7 privacy-compliance-checker re-review on Y-alt (ownership transfer semantics vs prior grant-revoke analysis) complete 2026-04-22.
> (e) R3 subagent review on concrete MCP payload complete pre-apply 2026-04-23 (includes jsCode propagation grep).
> (f) Ownership transfer is atomic and synchronous; no transient-grant exposure window (GDPR residual risk ELIMINATED vs prior Option C).
> (g) Allison retains Editor role post-transfer per Workspace default (V0-d Run 3: `canEdit: true, canDelete: false`; `canTrash` not empirically verified — R3 probes this on the V0d Run 3 file before apply; Drive Editor role is expected to retain trash rights, but not hard-delete).
> (h) Allison pre-notification sent per M7 AFTER §15 test-file sweep (R2 I5 — ensures Allison's Drive is clean before she receives notice and inspects); language: ownership transfer to teams@ + UI delta "My Drive" → "Shared with me" + opt-out path; template at §11.
> (i) Track 1 v2a re-enable step (`addConnection Node 12b → Node 13`) staged as single-edit MCP call, applied AFTER first successful matched-path poll.
> (j) Rollback: `removeConnection Node 12b → Node 13` reverts matched-path to severed state (Track 1 v2a). Full undo: §14 Scenario B (8 ops including IF-node removal + Node 13 updateNode reverse).
>
> (k) CalECPA consent for recording is handled by WF-12 disclosure (P1 control surface); Y-alt does not alter the consent surface. Participant notification of post-recording Drive ownership routing is not required under CalECPA (participants cannot access either Drive file). WF-12 consent language review for Y-alt compatibility is a Phase D item (see residual iii).
> (l) Node 10b-Fail dead-end does NOT write a BigQuery audit row on transfer failure (deferred to Phase C `failed_cleanup` BQ table per original Y-strict A2 plan, preserved for Y-alt at reduced scope). Until Phase C lands, transfer failures are invisible to `conference_ledger` audit; manual spot-check of `Node 10b-Fail` execution logs is the interim observability mechanism. Phase B sign-off materials must note this gap.
>
> **Residual risks accepted**:
> (i) Email notification sent to teams@chiefaiofficer.com per transferOwnership (Drive forbids disabling for ownership transfers); ~≤1 per non-teams@-organized meeting. Teams@ can filter/rule these emails.
> (ii) Allison's recorded meeting files: the ORIGINAL Meet recording (owned by Allison, per Meet's auto-save) remains in her Drive as Owner, unchanged. The routing COPY (created by Node 10) transfers ownership to teams@ and appears in her "Shared with me" (Editor role) instead of "My Drive". Same recording content lives in two places post-routing; ownership diverges only on the copy. This distinction is GDPR-relevant: Allison retains owner-rights over her original recording indefinitely.
> (iii) Phase D legal-basis review queue (expanded per R3b amendment C + W5):
>   (a) ROPA entry for teams@-as-owner of routing copies (teams@/CAIO as Art. 4(7) data controller for the copy)
>   (b) DWD-on-personal-Drive controller-scope boundary determination
>   (c) WF-12 consent disclosure language review for Y-alt compatibility (is "organizer is responsible for post-recording storage" language in WF-12 still accurate post-Y-alt?)
>   (d) DSAR operational runbook amendment for Drive-side routing copy deletion (see residual iv)
>   (e) CalECPA participant consent scope confirmation (California/Illinois attendees) — Y-alt doesn't alter consent surface but Phase D should explicitly clear
>   (f) Electronic-communications-capture treatment of the Drive notification email to teams@ on ownership transfer (intra-org, almost certainly out-of-scope for CalECPA but Phase D should confirm)
> (iv) **DSAR Drive-side erasure path (R3b Amendment A — CRITICAL pre-apply + R3a Codex #3 clarification)**: Post-Y-alt, routing copies are owned by teams@. A data-subject deletion request (GDPR Art. 17) for the Drive artifact now requires teams@-authenticated Drive action, not organizer action.
>   - **Default path — trash**: teams@-authenticated `files.update {trashed: true}` for any routing copy identified via `participant_emails[]` lookup in the `conference_ledger`. Drive auto-empties trash after 30 days, which satisfies GDPR Art. 17's "without undue delay" standard (GDPR recital 66 + ICO guidance accepts a reasonable deletion cycle).
>   - **Escalation path — permanent delete**: if a data-subject request specifies immediate permanent deletion (bypassing the 30-day trash cycle), PTO runs teams@-authenticated `files.delete` on the fileId. Distinct Drive API operation from trash per [Drive delete guide](https://developers.google.com/workspace/drive/api/guides/delete).
>   - **Pinecone DSAR path** (via `participant_emails[]` metadata per `config/chunking_config.json`) is unaffected by Y-alt.
>   - **Action**: update `docs/SingleBrain_FirstData_Validation_Runbook.md` with BOTH the trash procedure and the permanent-delete escalation before PTO Deviation #4 co-sign on Apr 23. This is a R3 gate item (§12 item 12 added below).

## 11. Allison Pre-Notification Template (M7)

**Sequencing (R2 I5 — BLOCKING prerequisite)**: PTO sends this ONLY AFTER §15 test-file sweep has been confirmed clean. If Allison opens Drive immediately after receiving this email, she should NOT see any `Untitled` or `v0d-throwaway-*` artifacts in her Drive (those are our V0-d test files and must be trashed pre-notification, since the notification says "your data isn't changing" — which is only true if our test artifacts are gone). Sweep confirmed via Allison-impersonating Drive API; see §15.

Subject: **Heads up — change to how your Meet recordings are routed**

> Hi Allison,
>
> Small change to our recording-routing workflow going live Apr 23, wanted to loop you in.
>
> **What's changing**: When you record a Google Meet, our n8n workflow copies the recording into a shared CAIO Drive folder for client routing and embedding. Currently that copy stays owned by you and lives in your Drive. After Apr 23, we'll transfer ownership of the copy from you to `teams@chiefaiofficer.com` so the workflow can route it reliably into the right client subfolder.
>
> **What you'll see**:
> - Your recorded meeting files will show up under **"Shared with me"** (as Editor) instead of **"My Drive"** (as Owner) after the workflow processes them. You retain full view + edit access.
> - **One thing you lose**: as the non-owner of the routing copy, you won't be able to delete it or further transfer it yourself. teams@ (as new owner) is the only account that can delete the copy. You can still open and edit the content — just not remove it from Drive. Your ORIGINAL Meet recording (auto-saved by Meet to your Drive) remains fully yours, unchanged.
> - You'll get a Google Drive email per recording: "Allison has transferred ownership of [filename] to teams@chiefaiofficer.com." You can filter/delete these — they're expected.
>
> **Why**: Currently the routing fails for ~40% of recordings (those organized by someone other than teams@) because the copy ends up owned by you and our shared account can't move it into the client folder. This change makes the move work uniformly.
>
> **Your data**: The content of your recordings isn't changing — we're only changing ownership of the Drive file so the routing workflow has the right permissions. Nothing about retention, sharing-outside-CAIO, or third-party processing is changing.
>
> **Opt out**: If you'd prefer your meetings not be processed by the routing workflow at all, say the word and I'll exclude you. Operationally, your email address gets added to the `opted_out_emails` list in `config/privilege_carve_out.json`; the WF-11 skip-external-org check will then route your meetings to the "exempt" path instead of the routing chain. Reversible at any time.
>
> **Right to erasure**: If at any point you or a meeting participant wants a specific recording removed, email PTO. We'll move the routing copy to Drive trash (teams@ action; Drive auto-empties trash on the standard 30-day schedule, satisfying GDPR Art. 17 erasure timeline) AND purge the associated Pinecone records (keyed by participant email). If immediate permanent deletion is required (not just trash), PTO runs an additional teams@-authenticated `files.delete` to hard-delete before the 30-day trash cycle. Your original Meet recording remains yours to delete from your Drive directly.
>
> Going live Apr 23 PM. Questions welcome.

## 12. R3 Pre-Apply Checklist (Apr 23, Ship Day)

R3 subagent verifies BEFORE `validateOnly: false`. Items prefixed ★ are R1/R2-added blockers.

1. **★ Node 8 scope grep** (R2 C1 — 30-sec verify): grep Node 8 jsCode for the `scope:` field in its JWT assertion payload. Must literally contain `https://www.googleapis.com/auth/drive` (full scope). If absent (e.g., `drive.file`, `drive.readonly`, calendar-only), BLOCK ship — Node 10b will 403 at the same rate as the original bug.
2. Grep Nodes 11/11a/11b/11c/12/12b jsCode — confirm `...item.json` spread preserves the Y-alt consumed field set (`teamsdriveToken + teamsFolderId + conferenceId + organizerEmail + ghlContactName + copiedFileId`) through to Node 13. Node 11 already confirmed 2026-04-22; 5 remaining.
3. **★ Node 10a jsCode inspection** (R2 I3 — BLOCKING): fetch current Node 10a jsCode and verify its input references. If it uses `$input.item.json` keyed on `copiedFileId` or `id`, Node 10b's response shape `{id: <permissionId>, role, type, emailAddress, ...}` may overwrite the fileId under the same key. Confirm Node 10a either (a) references `$('Node 10 - Copy to Teams Drive').item.json.id` explicitly, or (b) carries the fileId under a different key. If (a) or (b), green; else block and redesign Node 10a merge.
4. **★ Node 10b error-edge dry-run** (R2 I1 — BLOCKING): in n8n UI, briefly malform Node 10b's URL (e.g., add a trailing space) to force a 4xx; execute the workflow once manually with a test item; verify Node 10b-Fail receives an item with `copiedFileId`, `conferenceId`, `organizerEmail` populated (not null). If null, `alwaysOutputData: true + onError: continueErrorOutput` does not preserve upstream fields in this n8n version — need to hoist the fields upstream before Node 10b.
5. **★ Actual PATCH dry-run on a transferred file** (R3a Codex #2 — replaces prior canAddChildren probe): `canAddChildren` is folder-only per Drive v3 spec (always `false` on non-folders including the routing copy), so that probe would false-block launch. Instead: perform a REAL `files.update` PATCH with teams@'s token on the V0d Run 3 file (`1_HSIbYWKgFcBkdnwCAcigiaHAyu-xHPl`, now teams@-owned). PATCH qs: `addParents=<any-valid-folder-ID-teams@-owns>&removeParents=<current-parent>&supportsAllDrives=true`, empty body. Confirm HTTP 200 and resulting `parents[]` includes the new folder. This empirically validates that teams@ can PATCH parents on a freshly-transferred file — which is the actual operation Node 13 will perform.
6. Full 10-op payload runs `validateOnly: true` → returns `valid: true, operationsToApply: 10`.
7. jsCode string round-trip: post-apply `n8n_get_workflow` → extract Node 13 jsCode → string-diff against source — zero drift.
8. **★ §15 test-file sweep confirmed complete** (R2 I5): Allison-impersonating PATCH of `trashed: true` succeeded on all three stray V0-d test files BEFORE M7 notification is sent.
9. Allison pre-notification confirmed sent (per M7 / §11) AFTER item 8.
10. Deviation #4 entry co-signed by PTO before `validateOnly: false`.
11. Emergency undo sequence drafted (see §14 Scenario B — 10-11 ops).
12. **★ DSAR runbook updated** (R3a Codex #3 / R3b Amendment A): `docs/SingleBrain_FirstData_Validation_Runbook.md` documents both the teams@-authenticated trash procedure (default) and the permanent-delete escalation path (on explicit data-subject request). Diff reviewed pre-apply.

## 13. Verification Plan (Post-Apply)

1. **First post-reconnect poll** (~30 min after Track 1 v2a re-enable): Node 10b returns 200 with permission object (`role: owner`); Node 13 PATCH returns 200; file reaches `{clientFolderId}` as SOLE parent (per R2 A5-equivalent post-PATCH assertion — verify via `files.get?fields=parents`, expect `parents = [clientFolderId]` only, no residual organizer-root or teams@-root as secondary parent).
2. **BigQuery audit row**: new `conference_ledger` row with `processing_status: ghl_matched` → `embedded` within same poll cycle for the Gould conference.
3. **Poll +2 hours**: no regressions; second matched-path item routes cleanly. Include at least one teams@-organized meeting in the sample (exercises the IF-node FALSE branch — short-circuit path).
4. **Drive UI check** (Apr 23 PM): Allison opens Drive → confirms her recent recording is in "Shared with me" with Editor role (expected). Files organized BY teams@ remain unchanged in her view (no-op path of Node 10b; IF short-circuit engaged).
5. **Failure mode check**: Node 10b-Fail was dry-run pre-apply per §12 item 4 — post-apply spot-check BQ for any `failed_transferOwnership` audit entries; expected count for healthy week: 0.

## 14. Rollback Plans

### Scenario A: First post-apply poll fails at Node 10b (403/5xx)
- Single MCP call: `removeConnection Node 12b → Node 13` (un-reconnect matched path, back to Track 1 v2a)
- Investigate failure at leisure; Node 10b + Node 10b-Fail remain but are not on any active path (matched items still dead-end at severed Node 12b)

### Scenario B: Structural fault, full Y-alt undo (8 ops per R2 M4 recount)

1. `removeConnection Node 10b.error → Node 10b-Fail`
2. `removeConnection Node 10b → Node 10a`
3. `removeConnection IF → Node 10a` (FALSE branch / short-circuit)
4. `removeConnection IF → Node 10b` (TRUE branch)
5. `removeConnection Node 10 → IF`
6. `removeNode IF: Is Teams@ Organizer?`
7. `removeNode Node 10b-Fail`
8. `removeNode Node 10b`
9. `addConnection Node 10 → Node 10a` (restore pre-Y-alt edge)
10. `updateNode Node 13` (revert jsCode to pre-Y-alt version — current production jsCode captured in R3 grep for exact rollback text)
11. If Track 1 v2a re-enable was already applied pre-Scenario-B: `removeConnection Node 12b → Node 13` (back to severed Track 1 v2a state)

Scenario B is 10 ops if Track 1 v2a re-enable has NOT been applied (the "immediately after apply, before re-enable" window), or 11 ops if re-enable was already applied. The 8 in the header refers to the core Y-alt undo (steps 1-9, minus step 10 if jsCode revert is done in a separate atomic call for safety).

Both rollback sequences are idempotent and reversible. Exact jsCode-revert text for step 10 must be captured during R3 pre-apply (snapshot of live Node 13 jsCode before the `validateOnly: false` apply).

## 15. Housekeeping (sequenced per R2 I5)

### 15.1 PRE-M7 Test-File Sweep (BLOCKING before Allison notification is sent)

Per R2 I5 — Allison's Drive must be clean of our V0-d test artifacts BEFORE she receives the M7 notification; otherwise the notification's "your data isn't changing" line is undermined by visible stray artifacts on her inspection.

Sweep via Allison-impersonating token (she has Editor on all three — can PATCH `trashed: true`):
- Run 1: `10CD-slXVPK1EebBCUTiADiv9XwGSFrv9` (Untitled, Allison's Drive)
- Run 2: `1q_MmYAmBx9gzL8MCrooeWUH45z-nBivl` (v0d-throwaway-2026-04-22.txt, Allison's Drive)
- Run 3: `1_HSIbYWKgFcBkdnwCAcigiaHAyu-xHPl` (v0d-throwaway-2026-04-22.txt, teams@'s Drive; Allison has Editor)

Implementation: extend V0-Test-Kit with a one-shot "Cleanup" Code node that loops over the 3 fileIds and PATCHes `{trashed: true}` each. Allison's Editor role retains `canTrash: true` (expected — R3 probe per §12 item 5 also covers `canTrash` as side-effect). If any PATCH returns 403 (role below Editor), fall back to teams@'s token for Run 3 file (teams@ is owner).

### 15.2 Post-Apply Housekeeping (non-blocking, Apr 23 PM)

- V0-Test-Kit workflow: delete via `n8n_delete_workflow` (id `AxG0PVSaXGsroVl7`)
- Archive `reports/track2-atomic-apply-spec.md` (Path Y-strict, superseded) — leave in place as historical reference; add header note "SUPERSEDED BY reports/clean-ownership-handoff-piano.md per V0-d Y-alt result 2026-04-22"

### 15.3 Track 4 Cleanup — Pre/Post-Y-alt Ownership Distinction (R3b W3)

The Track 4 runbook (historical orphan cleanup) must distinguish two classes of routing copies going forward:

- **Pre-Y-alt orphans** (copies created between 2026-04-20T17:30Z and the Apr 23 apply): these files are OWNED by the meeting organizer (e.g., Allison) and sit in their personal Drive. Cleanup = organizer trashes via their own Drive (or super-admin override). Allison's Track 4a list is currently 1 file (the Gould recording `1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V`); PTO has channel to request Allison-side cleanup post-Apr-23.
- **Post-Y-alt routing copies** (copies created after the Apr 23 apply): these files are OWNED by teams@ and reside in `{clientFolderId}` subfolders of teams@'s Meet Recordings. Cleanup = teams@-authenticated `files.update {trashed: true}`. This is also the DSAR Drive-side deletion path (§10 residual iv). Track 4b/4c automation can sweep these using teams@'s token without requiring organizer action.

Runbook update: `docs/SingleBrain_FirstData_Validation_Runbook.md` should include both paths as part of the R3b Amendment A DSAR procedure.

## 16. Critical Files Modified

| File | Change |
|------|--------|
| WF-11 (`IVkTrwmXcpuGDu6J`) IF node | NEW — §3.5 (organizer self-transfer short-circuit) |
| WF-11 Node 10b | NEW — §4 |
| WF-11 Node 10b-Fail | NEW — §5 |
| WF-11 Node 13 jsCode | MODIFIED — §6.1 |
| V0-Test-Kit (`AxG0PVSaXGsroVl7`) | Extended with Cleanup Code node per §15.1, then deleted post-apply per §15.2 |
| Parent plan §16/§17/§18 | Update to commit Y-alt (this spec supersedes Y-strict content in §16.2/§16.4) |
| `docs/SingleBrain_SOP_Deviations.md` | Append Deviation #4 (Y-alt language per §10) after PTO co-sign Apr 23 |
