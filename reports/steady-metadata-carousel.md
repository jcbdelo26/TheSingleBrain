# Plan: WF-11 Track 2 — Path Z Atomic Apply (metadata-only routing for non-teams@ meetings)

**Parent plan**: [`reports/provide-clarity-what-s-the-splendid-journal.md`](provide-clarity-what-s-the-splendid-journal.md) §16 + §18
**Date**: 2026-04-22 ~23:45Z
**Supersedes**: `reports/clean-ownership-handoff-piano.md` (Path Y-alt / transferOwnership — DEAD per 2026-04-22 PTO pivot: no Allison comms available + directive to use only team-member's content, not Allison's)
**Also supersedes**: `reports/track2-atomic-apply-spec.md` (Path Y-strict / Option C grant-revoke — dead since V0-d 2026-04-22)
**Ship target**: 2026-04-23 PM
**Reviews to run**: R1 code-reviewer on Path Z spec + R2 Codex co-validate + R3b privacy-compliance re-review (ownership-transfer surface removed entirely; different compliance posture)

---

## 1. Why Path Z (vs Y-alt)

Two constraints arrived 2026-04-22 PM that rule out Y-alt as specified:

1. **No Allison comms available** — Y-alt's M7 pre-notification is a GDPR Art. 13/14 blocker; without sending it, Y-alt can't ship without legal-review-backed legitimate-interests override.
2. **Use only team-member's content, not Allison's** — Y-alt's core action (copy + transfer ownership of Allison's Drive file to teams@) is explicitly out of scope.

Path Z changes strategy: **WF-11 only performs Drive operations on files it can touch without ownership games.** Non-teams@-organized meetings skip Node 10 (copy) and Node 13 (route-to-client-folder) entirely; they get metadata-only records in BQ + Pinecone. Content-level ingestion for non-teams@ meetings is deferred to Phase C, which will bolt on CAIO-team-member's-own-content discovery via the existing WF-02 Fathom pathway.

## 2. Context Values

| Value | ID | Role in Path Z |
|-------|-----|----------------|
| Failing Gould file parent | `1hh9QFN86KVL4Sg432hXViAzy2PpTJ2PJ` | **IRRELEVANT** — Path Z never touches this file |
| Allison's Drive root | `0AL0juL5-nmYlUk9PVA` | IRRELEVANT |
| Teams@ Meet Recordings folder | `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` | Unchanged (teams@-organized meetings still copy here via Node 10) |
| DWD `/auth/drive` scope confirmation | V0-b finding | Still load-bearing for teams@-organized flow |
| V0-d transferOwnership feasibility | CONFIRMED VIABLE (not used under Path Z) | Reserved as Phase D fallback if Path Z content-gap proves unacceptable |

## 3. Topology Change — One IF Node + One Bypass Code Node

**Current (post-Track-1-v2a severance)**: `Node 9 (Split Recordings).main[1]` → `Node 10 (Copy to Teams Drive)` → `Node 10a (Merge CopiedFileId)` → `Node 11a (Extract External Emails)` → ...

**Path Z**: Insert `IF: Teams Organized?` between Node 9 and Node 10. Add a `Bypass-Copy` Code node on the FALSE branch that synthesizes the item structure Node 11a expects (null `copiedFileId`, `skipDriveOps: true` flag) and routes directly to Node 11a.

```
Node 9.main[1]
   │
   └─> IF: Teams Organized?
          │
          ├─ main[0] TRUE  → Node 10 (existing Drive copy flow) → Node 10a → Node 11a
          │
          └─ main[1] FALSE → Bypass-Copy (Code node) → Node 11a
                              (sets copiedFileId: null, skipDriveOps: true, preserves upstream fields)
```

Node 13 and Node 16 get jsCode updates to branch on `skipDriveOps`:
- Node 13: if `skipDriveOps`, short-circuit with `clientFolderId: null, routingMode: 'metadata-only'`; skip folder-create + PATCH entirely
- Node 16 (OpenAI Embedding HTTP Request): input text comes from upstream item field — needs inspection (R3 item 3) to determine whether its input works for metadata-only items or needs a Node 15.5 that synthesizes a fallback embedding string

## 4. IF Node — `IF: Teams Organized?`

Type: `n8n-nodes-base.if` (typeVersion 2.2)
Position: between Node 9 ([2000, 280]) and Node 10 ([2440, 280]) — place at `[2220, 280]`

**Condition (R3 final-review I4 fix — typeValidation: loose, not strict)**:
```
conditions:
  combinator: and
  options: { caseSensitive: true, leftValue: '', typeValidation: 'loose' }
  conditions:
    - id: teams-organizer-check
      leftValue: ={{ $json.organizerEmail }}
      rightValue: teams@chiefaiofficer.com
      operator: { type: string, operation: equals }
```
Why `loose`: if any item reaches the IF with `organizerEmail: undefined` (edge case — Node 8's happy path always sets it, but defensive), strict mode throws rather than routing. With `loose`, undefined !== string → falsy → routes to FALSE (Bypass-Copy) → metadata-only handled correctly.

**Output semantics**:
- `main[0]` (TRUE, organizer = teams@) → Node 10 (existing copy flow works; teams@ owns the copy; no 403)
- `main[1]` (FALSE, organizer ≠ teams@) → Bypass-Copy

**Why `equals` and TRUE-to-existing-flow**: Keeps the happy path (teams@) on the `main[0]` / TRUE branch per n8n convention; non-teams@ routes to the new Bypass-Copy. This is consistent with §3.5's IF-node framing (Y-alt had it inverted because the "interesting" work was Node 10b; under Path Z, the "interesting" work is the skip).

**Pre-flight check (R3 item 4)**: confirm `$json.organizerEmail` is populated at this point in the flow. Node 8 (`Build Items + Drive Token`) is the most likely setter; if it's not there, we need to add `organizerEmail` to Node 8's return shape OR move the IF to after a node that has it.

## 5. Bypass-Copy Code Node — `Bypass-Copy - Non-Teams@ Organizer`

Type: `n8n-nodes-base.code` (typeVersion 2)
Position: `[2550, 440]` — below-right of IF FALSE branch (aligned with validated payload `reports/path-z-atomic-payload.json`)
Credential: none (Code node)

**jsCode**:
```javascript
const item = $input.item.json;
return [{ json: {
  ...item,
  copiedFileId: null,
  copyFailed: false,
  skipDriveOps: true,
  routingMode: 'metadata-only',
  bypassReason: `organizer ${item.organizerEmail} is not teams@; Path Z skips Drive copy + client-folder routing; metadata-only indexing via Node 13 short-circuit`,
  bypassed_at_utc: new Date().toISOString()
}}];
```

Dead-simple: preserves all upstream item fields + adds four flag fields (`copiedFileId: null`, `copyFailed: false`, `skipDriveOps: true`, `routingMode: 'metadata-only'`) + a reason string + a timestamp. Node 11a downstream reads from `$input.item.json` unchanged — and per R3 checklist Item 3 evidence, the `copyFailed: false` field specifically keeps Node 11a out of its failed-copy short-circuit branch, preserving the external-email extraction path for metadata-only items.

## 6. Node 13 — MODIFIED (short-circuit on skipDriveOps)

Prepend skip-detection block at the top of the existing jsCode. If `skipDriveOps` is true, return the item unchanged (with a metadata-routing marker) and skip all Drive operations.

**Full modified Node 13 jsCode**:

```javascript
const item = $input.item.json;

// Path Z: short-circuit metadata-only items (no Drive operations)
if (item.skipDriveOps) {
  return [{ json: {
    ...item,
    clientFolderId: null,
    folderName: null,
    routingMode: 'metadata-only'
  }}];
}

// Existing flow (teams@ organizer only; Node 10 copy succeeded; Drive operations safe)
const teamsdriveToken = item.teamsdriveToken;
const copiedFileId = item.copiedFileId;
const teamsFolderId = item.teamsFolderId;
const rawFolderName = item.ghlContactName || 'Unknown Client';

// P5: Sanitize folderName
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

// PATCH file into client folder — teams@ owns the file (Node 10 auth'd as teams@ when organizer=teams@), so this always succeeds
await helpers.httpRequest({
  method: 'PATCH',
  url: `https://www.googleapis.com/drive/v3/files/${copiedFileId}`,
  headers: { Authorization: `Bearer ${teamsdriveToken}`, 'Content-Type': 'application/json' },
  qs: { addParents: clientFolderId, removeParents: teamsFolderId, supportsAllDrives: 'true' },
  body: JSON.stringify({})
});

return [{ json: { ...item, clientFolderId, folderName, routingMode: 'drive-copy' } }];
```

**Why this is much simpler than Y-alt's Node 13**: teams@ ALWAYS owns the file when Node 13 runs (because the IF at §4 routes non-teams@ items to Bypass-Copy). No pre-PATCH GET needed, no empty-array guard, no fail-closed logic. `removeParents=teamsFolderId` is deterministic because Node 10's `parents: [teamsFolderId]` succeeds when organizer=teams@.

## 7. Node 16 (OpenAI Embedding) — jsCode Inspection Required (R3 Item 3)

Node 16 is an HTTP Request node (not Code); its input text comes from an upstream item field — most likely `item.json.transcript` or `item.json.embedding_input`. Path Z must ensure that for metadata-only items (skipDriveOps=true), Node 16 has a viable embedding input string.

**R3 gate**: inspect Node 16's current body/parameters to find which field it reads. Then:
- If it reads `transcript`: Path Z needs to inject a synthetic transcript string for skipDriveOps items (e.g., "Meeting: {title}. Participants: {emails}. GHL client: {ghlContactName}. Date: {date}."). Likely requires a Node 15.5 Code node before Node 16 OR modification to Node 17 if embedding happens there.
- If it reads `embedding_input` or `title`-based field that already handles metadata: no change needed.
- If it's handled elsewhere: document the dependency chain.

**Ship-or-block**: if R3 finds Node 16 requires transcript content, Path Z atomic apply EXPANDS by 1 ops (addNode `Metadata-Embedding-Input` Code node before Node 16). If Node 16 is tolerant, Path Z stays at current op count.

## 8. Atomic Apply — 8 Ops (R3 Item 4 confirmed Node 16 expansion NOT needed)

**R3 finding 2026-04-22 ~23:55Z**: Node 16's embedding body ALREADY uses metadata-only input (`title + meetingDate + ghlContactName + attendeeEmails` — no transcript dependency). The conditional "+1-2 ops" pathway for a Metadata-Embedding-Input synthesizer is NOT needed. Atomic apply is definitively 8 ops.

1. **addNode**: `IF: Teams Organized?` (§4 spec; position `[2330, 280]` — Node 10 is at `[2440, 280]`)
2. **addNode**: `Bypass-Copy - Non-Teams@ Organizer` (§5 spec; position `[2550, 440]` — below-right of IF)
3. **addConnection**: `IF: Teams Organized?.main[0]` (TRUE) → `Node 10 - Copy to Teams Drive`
4. **addConnection**: `IF: Teams Organized?.main[1]` (FALSE) → `Bypass-Copy - Non-Teams@ Organizer`
5. **addConnection**: `Bypass-Copy - Non-Teams@ Organizer.main[0]` → `Node 11a - Extract External Emails`
6. **removeConnection**: `Node 9 - Split Recordings.main[1]` → `Node 10 - Copy to Teams Drive` (old direct edge)
7. **addConnection**: `Node 9 - Split Recordings.main[1]` → `IF: Teams Organized?` (new source edge)
8. **updateNode**: `Node 13 - Route to Client Folder` — jsCode per §6

Pre-apply `validateOnly: true` dry-run must return `valid: true, operationsToApply: 8`.

### 8.1 Track 1 v2a Re-enable (SEPARATE atomic call, IMMEDIATELY after post-apply inspection)

1. **addConnection**: `Node 12b - Matched?.main[0]` → `Node 13 - Route to Client Folder`

Single-op, single-edit-reversible. Verify on first post-reconnect poll (§12).

## 9. What Dropped vs Y-alt

| Y-alt artifact | Path Z disposition |
|----------------|-------------------|
| Node 10b (Transfer Ownership) | DELETED — no ownership transfer at all |
| Node 10b-Fail (Log Transfer Failure) | DELETED |
| IF: Is Teams@ Organizer? (Y-alt §3.5 — gated Node 10b) | REPLACED by Path Z's `IF: Teams Organized?` which gates Node 10 (not 10b) — simpler semantics |
| Y-alt Node 13 pre-PATCH GET + empty-array guard + fail-closed | DELETED — Node 13 only runs for teams@-organized items (deterministic parent = teamsFolderId) |
| DSAR Drive-side new erasure path (Y-alt §10 residual iv) | DELETED — no new Drive artifacts owned by teams@ beyond what already exists |
| §11 Allison pre-notification M7 | DELETED — Path Z introduces no change visible to Allison |
| §15.1 pre-M7 test-file sweep blocker | DOWNGRADED — V0-d test files still need sweep but it's non-blocking (they're inert) |
| Deviation #4 lengthy residuals | SIMPLIFIED (see §11) |

## 10. What Kept

| Item | Rationale |
|------|-----------|
| Node 10 existing copy logic | Works for teams@-organized meetings (they're on TRUE branch of the IF) |
| Node 13 jsCode (PATCH path) | Preserved verbatim, wrapped in `if (!skipDriveOps)` — no risk of regression on teams@ path |
| Node 13 folder-create `supportsAllDrives=true` fix (shipped 2026-04-22 Step 3) | Unchanged |
| Track 1 v2a stopgap (severed Node 12b → Node 13) | Re-enabled after Path Z apply + post-apply inspection |
| V0-Test-Kit workflow | Delete post-apply; stray test files sweep (Track 4a distinction retained) |

## 11. SOP Deviation #4 — Path Z Language

> **#4 (2026-04-23) — Path Z (metadata-only routing for non-teams@ meetings)**: Adding `IF: Teams Organized?` node + `Bypass-Copy - Non-Teams@ Organizer` Code node to WF-11; modifying `Node 13` jsCode to short-circuit on `skipDriveOps` flag; optional modification to `Node 16` embedding input for metadata-only items (contingent on R3 finding). **Phase B freeze override**: this deviation authorizes a production-workflow change during the declared Phase B code-freeze window (2026-04-18 → 2026-04-27 Phase C ship), justified by (i) the change being atomic-additive (no teardown of existing flow), (ii) single-edit-reversible via Scenario A rollback (single `removeConnection Node 12b → Node 13`), (iii) compensating controls (a)-(j) below, (iv) stopping ongoing per-poll Drive orphan + `pending_classification` BQ row accumulation that the freeze would otherwise prolong through Apr 27.
>
> **Compensating controls**:
> (a) V0 API verification COMPLETE 2026-04-22 — V0-a-teams@ 404, V0-a-Allison audit log + direct API (parents confirmed), V0-b DWD scopes confirm `/auth/drive`, V0-d Run 3 CONCLUSIVE (transferOwnership viable, preserved as Phase D fallback though not used under Path Z).
> (b) R1 subagent code-review complete on Y-alt (findings archived); Path Z gets its own R1 round before apply.
> (c) R2 Codex co-validate complete on Y-alt (findings archived); Path Z gets a lightweight Codex sanity-check before apply.
> (d) R7 privacy-compliance-checker re-review on Path Z (vs Y-alt) — Path Z introduces NO new data operations on Allison's Drive, so the new surface is narrower than Y-alt's. R3b re-run confirms this.
> (e) **Allison's Drive UNTOUCHED by Path Z**: no ownership transfer, no grant, no revoke, no read, no write on her Drive files. Allison's recordings remain fully owned by her and in her Drive.
> (f) **No M7 Allison notification required**: Path Z creates no change visible to Allison (her Drive UI is unaffected; no "Shared with me" delta).
> (g) **Legitimate-interests basis (GDPR Art. 6(1)(f))** for consuming existing database content per explicit PTO permission grant 2026-04-22 PM: CAIO operates as controller for data already ingested into BigQuery / Pinecone via WF-02/WF-04/WF-07/prior WF-11 paths. No fresh data processing of Allison's Drive.
> (h) **Metadata-only Pinecone records** for non-teams@ meetings: title + date + participants + GHL match only; no transcript or recording content. Reduces data-minimization surface vs Y-alt (which would have embedded transcript content post-routing).
> (i) Phase C follow-up: content-level ingestion for non-teams@ meetings via CAIO team member's own-authored Fathom/Gemini Notes (WF-02 pathway discovery).
> (j) Rollback: single MCP call (`removeConnection Node 12b → Node 13`) reverts matched path to Track 1 v2a severed state (Scenario A). Full Path Z undo (Scenario B) = 8 ops (removeConnection × 4 + removeNode × 2 + addConnection × 1 + updateNode × 1 to revert Node 13 jsCode), +1 if Track 1 v2a re-enable already applied when rolling back.
>
> **Residual risks accepted**:
> (i) Content-level search coverage for non-teams@ meetings reduced to metadata-only until Phase C content discovery lands. PTO accepts this gap.
> (ii) DSAR for non-teams@ meetings: only metadata records exist in Pinecone/BQ; deletion via `participant_emails[]` lookup unaffected by Path Z. Drive artifacts on organizer side are not touched by Path Z, so DSAR for the Drive file remains a standard organizer-authenticated action (no change from pre-WF-11 baseline).
> (iii) Phase D legal review scope: (a) explicit Art. 6(1)(f) legitimate-interests documentation for consuming existing DB content; (b) WF-12 consent review for Path Z compatibility; (c) DWD-on-personal-Drive controller-scope (narrower surface than Y-alt would have triggered).

## 12. R3 Pre-Apply Checklist

R3 subagent verifies BEFORE `validateOnly: false`. See separate file `reports/r3-pre-apply-checklist.md` for tickable version.

1. **★ Node 8 scope grep**: confirm Node 8 jsCode mints `driveAccessToken` with full `/auth/drive` scope (not `drive.readonly` or `drive.file`). Still relevant because Node 10 depends on it for the teams@-organized path.
2. **★ organizerEmail field provenance grep**: confirm `item.json.organizerEmail` is set by the time flow reaches the new IF node. Likely set by Node 8; verify by grepping Node 8's return shape.
3. **★ Node 11a jsCode inspection**: confirm Node 11a reads from `$input.item.json.attendees` (or similar upstream field) and does NOT require `copiedFileId` from Node 10a. If it depends on Drive-side fields, augment Bypass-Copy's output accordingly.
4. **★ Node 16 input field inspection**: determine which field Node 16's HTTP Request body reads for embedding text. If it reads a transcript-specific field, Path Z needs a pre-Node-16 Code node that synthesizes `embedding_input` from metadata for skipDriveOps items (adds 1-2 ops to atomic apply).
5. **★ Node 13 current jsCode snapshot**: capture the EXACT current jsCode text for rollback purposes. Spec §6 shows the modified version; R3 must preserve the pre-modification text.
6. Full atomic apply payload runs `validateOnly: true` → returns `valid: true, operationsToApply: 7` (or 9 if Node 16 expansion from item 4).
7. jsCode string round-trip: post-apply `n8n_get_workflow` → extract Node 13 jsCode → string-diff against spec §6 — zero drift.
8. staticData.processedFiles persistence: verify Node 13a (Mark Processed) runs on BOTH `routingMode: drive-copy` and `routingMode: metadata-only` items — otherwise metadata-only items re-process on every poll.
9. **★ Test-data poll simulation**: trigger WF-11 manually with a recent non-teams@-organized meeting that has a CAIO team member invited. Expected: IF FALSE → Bypass-Copy → Node 11a → GHL lookup → Node 12b → (matched or unmatched) → Node 16 with synthetic embedding input → Pinecone upsert with metadata-only record.
10. **★ Test-data poll simulation (teams@ path)**: trigger WF-11 with a teams@-organized meeting. Expected: IF TRUE → Node 10 copy (works) → Node 13 full Drive flow → Pinecone upsert with content record.
11. V0-Test-Kit workflow `AxG0PVSaXGsroVl7` slated for deletion post-apply (§15.2 in Y-alt spec; carried forward).
12. V0-d stray test files (3 files) — non-blocking sweep Apr 23 PM; low-priority (inert empty files).
13. Deviation #4 entry co-signed by PTO before `validateOnly: false`.
14. Emergency undo sequence drafted (§13).

## 13. Rollback Plans

### Scenario A: First post-apply poll fails (either path)
- Single MCP call: `removeConnection Node 12b → Node 13` (back to Track 1 v2a severed state — matched items dead-end at Node 12b.main[0])
- IF node + Bypass-Copy remain in graph but don't affect behavior (no matched items flow through Node 13 while severed)
- Investigate at leisure

### Scenario B: Structural fault, full Path Z undo
1. `removeConnection Bypass-Copy → Node 11a`
2. `removeConnection IF.main[1] → Bypass-Copy`
3. `removeConnection IF.main[0] → Node 10`
4. `removeConnection Node 9 → IF`
5. `removeNode Bypass-Copy - Non-Teams@ Organizer`
6. `removeNode IF: Teams Organized?`
7. `addConnection Node 9 → Node 10` (restore pre-Path-Z edge)
8. `updateNode Node 13` (revert jsCode to pre-Path-Z text captured in R3 item 5)
9. If Track 1 v2a re-enable already applied: `removeConnection Node 12b → Node 13` (back to severed Track 1 v2a state)

8-9 ops for full undo. Idempotent and reversible.

## 14. Verification Plan (Post-Apply)

1. **Post-apply inspection** (immediate): `n8n_get_workflow` confirms IF + Bypass-Copy nodes present, Node 13 jsCode has skip-branch, connection graph matches §8 op list.
2. **Track 1 v2a re-enable** (immediate after inspection passes): single-op `addConnection Node 12b → Node 13`.
3. **First post-reconnect poll** (~30 min): mixed batch of teams@-organized + non-teams@-organized meetings.
   - teams@ path: Node 10 → Node 10a → ... → Node 13 (PATCH succeeds) → BQ `processing_status: ghl_matched` (or `embedded`)
   - non-teams@ path: Bypass-Copy → Node 11a → ... → Node 13 (short-circuits) → BQ `processing_status: ghl_matched` with `routingMode: metadata-only` field
4. **Pinecone check**: both record types (drive-copy + metadata-only) appear in the WF-11 namespace with appropriate metadata.
5. **Failure-mode check**: if any matched item fails, Node 10b-equivalent error handling (none under Path Z — errors propagate naturally); review n8n execution log.

## 15. Housekeeping Sequencing

### 15.1 Pre-apply
- V0-d stray test files (3 files in Drives): non-blocking. Sweep after apply if convenient.
- V0-Test-Kit workflow (`AxG0PVSaXGsroVl7`): keep until post-Path-Z-apply verification passes; can reuse it for future ownership-transfer probes if needed (Phase D).

### 15.2 Post-apply
- Delete V0-Test-Kit workflow.
- Archive `reports/clean-ownership-handoff-piano.md` (Y-alt, superseded) — add header note pointing to this file.
- Archive `reports/track2-atomic-apply-spec.md` (Y-strict, superseded) — add header note.

## 16. Critical Files Modified

| File | Change |
|------|--------|
| WF-11 (`IVkTrwmXcpuGDu6J`) — NEW `IF: Teams Organized?` | §4 |
| WF-11 — NEW `Bypass-Copy - Non-Teams@ Organizer` | §5 |
| WF-11 — MODIFIED Node 13 jsCode | §6 (skip-branch prepended) |
| WF-11 — Node 9 connections rerouted | §8 ops 6-7 |
| (Conditional) WF-11 — Node 16 pre-input Code node | §7 R3 finding |
| Parent plan `provide-clarity-...-journal.md` | §19 Path Z commit (next edit) |
| `docs/SingleBrain_SOP_Deviations.md` | Append Deviation #4 (Path Z language per §11) after PTO co-sign Apr 23 |
| `reports/clean-ownership-handoff-piano.md` | Add supersession header note Apr 23 post-apply |
| `reports/track2-atomic-apply-spec.md` | Add supersession header note Apr 23 post-apply |

## 17. Allison Notification — SKIPPED (R2/R3b original concern no longer applies)

Path Z introduces no change visible to Allison. Her Drive is untouched. Her recordings remain owned by her. The "Shared with me" UI delta that Y-alt required notifying her about does not happen under Path Z.

If Allison asks "what happened to meeting X's indexing in Pinecone?" — the answer is: metadata-only indexed; content-level search requires her original Drive recording + is a Phase C follow-up. This is a retrospective conversation, not a pre-ship notification requirement.
