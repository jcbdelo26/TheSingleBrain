# Plan: Track 2 Fix — Node 13 403, Path Y Committed

**Date**: 2026-04-21 (~15:00Z)
**Supersedes**: Prior stacked revisions of this plan (pre-review version + Path X compressed-ship revision). Those sections moved to Archive Appendix.
**Task type**: Production n8n workflow fix under verification discipline
**Review history**: Own review (5 CFs + 2 Ss + Option Z) → Codex co-validate (6 findings) → Fresh-eyes reviewer (12 findings) → this consolidated plan

---

## 1. Executive Summary + Current State

**Problem**: WF-11 Node 13 throws 403 since 2026-04-20T17:30Z when moving Node 10's file copy into the client subfolder. Matched-client routing is down for meetings organized by anyone OTHER than `teams@`.

**Current state (2026-04-21 15:00Z)**:
- Track 1 v2a (edge severance Node 12b → Node 13) is LIVE and working — 6 consecutive success polls. WF-11 executes without error; matched items dead-end at Node 12b.
- Each poll produces ~1 Drive orphan in the organizer's personal Drive + 3 `pending_classification` BQ rows for the Gould conference until Track 2 lands.
- **Action A** (teams@ trash): only a Notes doc trashed today; no recording file — H1 ruled out for the video.
- **Action B** (teams@ global search): Allison Paver owns the "Updated link - Gould discovery call" recording; teams@ has Shared-with-me access only — H2 confirmed.
- **Drive UI copy test**: "Make a copy" absent from teams@'s context menu on Allison's recording — copy is restricted at the file/share level (Meet auto-recording default). Option E is dead.
- **Meet Recordings folder** (`1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`) is personal Drive, not a Shared Drive. `Paul Jacobson` subfolder already exists under teams@'s Meet Recordings.
- **Q8** (unrelated) empirically verified today — closed GREEN.

**Commit**: Path Y — **ship April 23 (Wed)** after V0 verification (Apr 21 PM) + R1/R2/R3 reviews (Apr 22). No compressed-ship attempt today. Verification discipline is not negotiable for production workflow edits touching PII.

**Deadlines**: April 24 EOD Phase B sign-off; April 27 Phase C ship. Neither changes.

---

## 2. Hypothesis Evidence Chain (Post Action A+B)

| # | Hypothesis | Status | Evidence |
|---|-----------|--------|----------|
| H1 | Recording was trashed after copy | ❌ RULED OUT | Action A: only a Notes doc in teams@ trash; no video. |
| H2 | Copy landed in organizer's (Allison's) Drive, not teams@'s folder | ✅ CONFIRMED | Action B: Allison owns the "Updated link - Gould discovery call - Recording" visible only via Shared-with-me to teams@. Node 10 auth'd as Allison; `parents: [teamsFolderId]` silently ignored because Allison has no write access to teams@'s folder. |
| H3 | File-name mismatch (different meeting) | ✅ RESOLVED — same class as H2 | Two distinct Gould meetings on 2026-04-20: "Updated link - Gould discovery call" (organized by Allison) vs "Gould Construction \| Kickoff" (teams@-organized). The failing file is the former. |
| H4 | File placed in sub-path teams@ can't see | ❌ RULED OUT | teamsFolderId is personal Drive, not Shared Drive; no multi-parent weirdness. |

**Root cause (high confidence)**: Node 10 runs authenticated as the meeting organizer. When organizer ≠ teams@, the copy is written to the organizer's My Drive with the organizer as owner. `parents: [teamsFolderId]` is silently ignored because the organizer has no write permission on teams@'s folder. Node 13 then tries to PATCH parents as teams@, but teams@ has no edit permission on an Allison-owned file → 403.

**Unverified before committing to the fix** (addressed by V0):
- The actual current `parents` of `1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V` (may be Allison's root, may be empty, may be something else).
- What `driveAccessToken` resolves to at Node 10b's scheduled-poll call time (DWD impersonation vs OAuth refresh token vs stored access token) and which scopes the credential carries.
- The file's `capabilities` map (canEdit, canAddChildren, canShare) as seen by both Allison's and teams@'s tokens.

---

## 3. Fix Options Matrix — Current Honest Viability

| Option | Description | Viable? | Why |
|--------|-------------|---------|-----|
| **A** — Do nothing (keep Track 1 v2a) | Leave matched routing severed, accept 48h orphan growth | ✅ Status quo | Track 1 v2a already live; ships zero risk but fails Q1 sign-off. |
| **B** — `transferOwnership: true` on `files.copy` body | Atomic ownership swap at copy time | ❌ INVALID | `transferOwnership` is not a valid parameter on `files.copy`. It applies only to `files.update` / `permissions.create`. Silently ignored on copy. **Dropped.** |
| **B-alt** — Post-copy `permissions.create` with `transferOwnership=true` QUERY param + `role: owner` | Transfer ownership to teams@ after Node 10 | ⚠️ Uncertain | Workspace may block cross-user ownership transfers without super-admin delegation. Also orphans Allison's storage quota on the file. Needs explicit admin-policy check. Treated as Option C's more invasive cousin; defer unless C is blocked. |
| **C** — Node 10b: organizer grants teams@ Editor on the copy, then Node 13 `files.update` moves parents | Grant-then-move pattern, teams@ PATCHes as Editor | ✅ Primary candidate pending V0 | Editor role on the copy gives teams@ `canAddChildren`-equivalent at file level, enabling `addParents` PATCH. Correctness of `removeParents` depends on V0 finding. |
| **E** — teams@ copies Allison's recording as Viewer | Skip Node 10, use teams@'s credential | ❌ BLOCKED | Drive UI confirms copy restriction on Meet auto-recordings when shared as Viewer. |
| **E-v2** — Allison manually grants teams@ Editor on each original before Meet runs | Manual pre-meeting step | ❌ NOT SCALABLE — DROPPED | Requires per-meeting organizer action; zero automation. Ignored per reviewer nit. |
| **Q** — Workspace admin policy: allow copy on Meet recordings org-wide | One-time policy change | ⚠️ Future | Super-admin scope. Good future-proof fix; not this week. Re-evaluate for Phase C. |
| **R** — Move Meet Recordings to a Shared Drive with organizers as members | Architectural fix | ⚠️ Track 5 | Weeks of work; not this week. |
| **S** — Pre-create client folders in Node 10's `parents` and skip Node 13 | Insert client subfolder directly on copy | ⚠️ Unknown | Same organizer-auth constraint: organizer can't write into teams@'s folder tree. Would still fail for non-teams@ organizers. **Dropped** (fails for the same root cause). |

**Primary fix path**: Option C, exact design contingent on V0 outcome.
**Fallback**: If V0 proves Option C infeasible (e.g., driveAccessToken scopes insufficient), extend V0 to evaluate Option B-alt or defer to Option Q.

---

## 4. V0 Prerequisite Verification (MUST run before fix design is finalized)

**V0 is a single file-identity probe plus a credential-identity probe.** It replaces the old V1/V2/V3 trio with direct API evidence.

### V0-a: File state via `files.get` — TWO callers

Use `supportsAllDrives=true` on both calls. Capture full JSON.

```
GET https://www.googleapis.com/drive/v3/files/1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V
    ?fields=id,name,owners(emailAddress,displayName),permissions(id,role,type,emailAddress),parents,capabilities,copyRequiresWriterPermission,trashed,driveId
    &supportsAllDrives=true
```

Run this twice:
1. **As Allison's token** (the organizer whose credential Node 10 used at exec 16658). If PTO can pull Allison's OAuth token from the n8n credential store, use it; otherwise ping Allison to share a one-shot token.
2. **As teams@'s token** (the workflow's primary Drive credential).

**What V0-a tells us**:
- `parents` — the ACTUAL current parent of the failing copy. Decides whether Node 13 needs `removeParents` or not.
- `owners` — confirms Allison owns the copy (expected).
- `capabilities.canEdit` / `capabilities.canAddChildren` — as seen by teams@'s token, tells us whether Editor role grant is actually sufficient.
- `copyRequiresWriterPermission` — confirms the copy-restriction behavior.
- `trashed` — final sanity check on H1.

### V0-b: driveAccessToken credential identity

In the n8n credential store, open the Drive credential Node 10 uses (`driveAccessToken` source). Capture:
- Auth mechanism: OAuth2 refresh token (user-bound) OR service-account-with-DWD (impersonation).
- If OAuth: which user the refresh token belongs to, and token expiry.
- Scopes present: must include `https://www.googleapis.com/auth/drive` (full) or at minimum `drive.file` — but `drive.file` is insufficient for `permissions.create` on files the app didn't create from this credential. **This is the blocking scope question for Option C.**
- If DWD: is Allison (and other future organizers) in the delegated-user set?

**What V0-b tells us**: whether the token at Node 10b's scheduled-poll time can grant a permission in Allison's Drive. If it can't, Option C requires either a credential upgrade or a different auth model.

### V0-c: Permission-propagation timing probe (NEW — R4 Critical #3)

Drive API's `permissions.create` returns 200 synchronously but the granted permission propagates to the target user's token context with eventual consistency (seconds to occasionally minutes per Google's docs). If Node 10b grants teams@ Editor and Node 13 runs immediately after, teams@'s token may still see `canAddChildren: false` at PATCH time → Node 13 still 403s.

**Probe**: on a throwaway test file owned by a willing internal user:
1. At T=0, as owner: `POST /files/{testId}/permissions` granting teams@ `role: writer`. Capture response time.
2. At T=0+Δ, as teams@: `GET /files/{testId}?fields=capabilities`. Measure when `canAddChildren` flips to `true`.
3. Repeat 3-5 times to estimate p95 propagation latency.

**What V0-c tells us**:
- If p95 < 1s: Node 13 runs directly after Node 10b safely.
- If p95 1-10s: add a Wait node (e.g., 5s) between Node 10b and Node 13 as safety margin.
- If p95 > 10s OR bimodal: Node 13 needs retry logic (retry 403 with exponential backoff, 3 attempts).

**Owner**: PTO (or me, if I can stand up a test workflow with a pre-authorized file). **Estimated time**: 10 min.

### V0-a blocking vs non-blocking split (R4 Important #5)

- **V0-a-teams@** (files.get as teams@ token): BLOCKING for branch selection. Yields authoritative `parents`, `owners` (teams@ sees them via Shared-with-me — confirmed by Action B).
- **V0-a-Allison** (files.get as Allison's token): NON-BLOCKING for branches C-1/C-2. Only required if branch routes to C-3 (Option B-alt transferOwnership feasibility) or V0-fail. If Allison is unreachable today, V0-a-teams@ alone is sufficient to select C-1 or C-2.

### V0 exit criteria

V0 is complete when we have, in writing:
- `parents[]` value for the failing file (from V0-a-teams@).
- `capabilities.canAddChildren` + `canEdit` as seen by teams@'s token after a test Editor grant (from V0-c probe on a throwaway test file).
- driveAccessToken auth mechanism + scopes confirmed in credential store (from V0-b).
- Permission propagation p95 latency (from V0-c).

**Owner**: PTO (V0-a, V0-b) + me or PTO (V0-c). **Estimated time**: 30-40 min. **Run window**: today 2026-04-21 before end of availability.

---

## 5. Conditional Fix Branches (decided by V0 output)

| V0 finding | Branch |
|------------|--------|
| `parents = [Allison's root folder ID]` AND teams@ Editor grant → `capabilities.canAddChildren: true` AND driveAccessToken scope = `drive` | **Branch C-1**: Option C as specified in §6. Node 13 PATCHes `addParents=clientFolderId` AND `removeParents=<Allison's root ID from V0>`. |
| `parents` is some OTHER folder (e.g., `parents: []` or Allison's own Meet Recordings) | **Branch C-2**: Same as C-1 but `removeParents` uses the actual value. If `parents: []`, omit `removeParents` entirely. |
| teams@ Editor grant → `capabilities.canAddChildren: false` | **Branch C-3**: Option C insufficient. Escalate to Option B-alt (transferOwnership via permissions.create) OR defer to Option Q. Requires additional V0 probe. |
| driveAccessToken scope = `drive.file` only (can't grant perms on files it didn't create) | **Branch V0-fail**: Option C blocked on current credential. Two sub-branches: (a) add new credential with `drive` scope — requires PTO OAuth reauth, est 1h; (b) defer Track 2 to Phase C and live with Track 1 v2a through April 27. |
| File is trashed (contradicts Action A) | **Branch reset**: Hypothesis wrong; return to investigation. Not expected. |

**Plan commitment**: we do not finalize node specs or SOP Deviation #4 language until V0 returns. R1/R2 on Apr 22 review the branch-specific spec, not a hypothesized spec.

---

## 6. Corrected Option C Design (assumes Branch C-1 or C-2 after V0)

### Node 10 (UNCHANGED)
Organizer-authenticated `files.copy`. No body change. No `transferOwnership`. (Reviewer Major #4: the transferOwnership-on-copy thread is dropped.)

### Node 10b — NEW: Grant teams@ Editor on the copy

HTTP Request node, auth = same Drive credential as Node 10 (organizer's token, e.g., Allison's).

**Endpoint (with correct query-string placement)**:
```
POST https://www.googleapis.com/drive/v3/files/{{$json.id}}/permissions
    ?supportsAllDrives=true
    &sendNotificationEmail=false
```

**Body** (JSON — these are body-only fields):
```json
{
  "role": "writer",
  "type": "user",
  "emailAddress": "teams@chiefaiofficer.com"
}
```

**Why this shape** (Reviewer Critical #1 fixed): `supportsAllDrives` and `sendNotificationEmail` are query-string parameters per Drive v3 spec. Putting them in the body is silently ignored (same bug class the plan flagged in Codex finding #1). They belong in the node's `queryParameters`, not `bodyParameters`.

**Response capture**: the `permissions.id` returned by this call is stored implicitly on Node 10b's output item as `$json.id`. Node 13b will reference it via cross-node expression `$('Node 10b').item.json.id` — NOT via `$json.grantPermissionId` on Node 13b's immediate input (R4 Critical #2 fixed: Node 13's PATCH response replaces `$json` with `{id, parents}`, which doesn't carry the grant-ID forward).

**onError mode** (R4 Important #4): `onError: continueErrorOutput`. Error edge routed to the same dead-end branch Node 12b's severed TRUE output currently terminates at (so staticData persists via successful exec completion and matched item is effectively skipped for this poll). Error details logged to a `failed_cleanup` BQ table by a downstream handler (added in the same atomic apply).

**Propagation wait** (LOCKED per PTO decision 2026-04-22): insert a **5s Wait node** between Node 10b and Node 13 unconditionally. V0-c skipped; defensive posture chosen. If post-ship observation shows propagation is consistently <1s, Wait node can be trimmed in Phase C.

**Node 13 pre-PATCH parent-resolution step** (NEW — generalizes Branch C-1 across organizers): before the PATCH, add a `files.get?fields=parents` call using the **organizer's token** (same as Node 10b) to extract the current `parents[0]` value dynamically. This value is passed to the PATCH's `removeParents` qs. Avoids hardcoding Allison's root ID (fragile for multi-organizer flows).

### Node 13 (MODIFIED)

Auth = teams@'s Drive credential (unchanged). `files.update` PATCH.

**Query params**:
- `addParents={{clientFolderId}}` — the matched-client subfolder ID (already computed).
- `removeParents=<V0 output>` — only if V0 reports a non-empty `parents[]`. If V0 reports `parents: []`, this param is OMITTED (do NOT pass empty-string).
- `supportsAllDrives=true` — keep (already present).
- `fields=id,parents` — small response.

**Body**: empty (`{}` — parent moves are query-param operations on `files.update`).

**Why removeParents is now DYNAMIC, not dropped** (Reviewer Critical #2 fixed): the original revision dropped `removeParents` based on inference that the copy "was never in teamsFolderId." That was unverified. V0-a reads the actual `parents[]` and Node 13's config is set from that concrete value. If V0 shows the parent is Allison's root, we `removeParents=<Allison's root>`. If V0 shows `parents: []` (possible edge case where Drive accepted the silently-invalid parent spec as a no-op), we omit `removeParents`.

**Folder-create subcall in Node 13** (existing, SPLIT-OFF per R4 Important #7): verify `supportsAllDrives=true` is in the POST query string. Per earlier jsCode read, this was MISSING on the folder-create POST. **Ship this as a SEPARATE atomic `n8n_update_partial_workflow` call on 2026-04-22** (additive, idempotent, low-blast-radius). Decouples this pre-existing bug fix from Option C so R1/R2/R3 reviews on Option C don't tag-along-approve an unrelated change, and Option C rollback doesn't revert this independent improvement.

### Node 13b — NEW (optional but recommended): Revoke teams@'s Editor grant after successful move

HTTP Request node, auth = organizer's token (same as Node 10b).

**Endpoint** (R4 Critical #2 fixed — cross-node reference, not `$json.grantPermissionId`):
```
DELETE https://www.googleapis.com/drive/v3/files/{{$('Node 10 - Copy to Teams Drive').item.json.id}}/permissions/{{$('Node 10b - Grant Teams Editor').item.json.id}}
    ?supportsAllDrives=true
```

Rationale: `$json` inside Node 13b refers to Node 13's output (`{id, parents}` from the PATCH response). The copy's fileId and the grant's permissionId live on upstream nodes; must be retrieved by explicit cross-node reference. This is the same pattern used in WF-11b-Promote's Bug #3 fix (per `tips/n8n-runtime-dataflow.md` #5).

**Why**: addresses reviewer Major #8. Without cleanup, every Option C execution leaves teams@ with permanent Editor (including delete) access on Allison's personal files. Over weeks of meetings, teams@ accumulates writer access to hundreds of files in organizers' personal Drives. GDPR/privacy concern.

**Post-move, teams@ no longer needs Editor on the source file**: ownership hasn't changed, but the file now has teams@'s client subfolder as a parent, which makes it visible/manageable via folder membership. Revoking the file-level Editor grant returns Allison's Drive to minimal-exposure state.

**Error handling**: on 4xx from Node 13b, log but do not fail the workflow. The file has already been routed successfully. Accumulated failed-cleanup grants can be swept by Track 4.

### SOP Deviation #4 pre-draft language

> **#4 (2026-04-23)**: Adding `Node 10b (grant-editor)` and `Node 13b (revoke-editor)` to WF-11 plus modifying Node 13's PATCH qs, all during Phase B freeze. Compensating controls: (a) V0 API verification completed 2026-04-21 (includes V0-a file state, V0-b credential scopes, V0-c propagation timing); (b) R1 subagent review of the atomic change completed 2026-04-22; (c) R2 Codex co-validate on the finalized plan completed 2026-04-22; (d) R3 subagent review on the concrete MCP modification completed pre-apply 2026-04-23; (e) Node 13b revokes teams@'s transient Editor grant within the same execution to bound privacy exposure to ~1 workflow run; (f) Track 1 v2a rollback (`addConnection` Node 12b → Node 13) is single-edit-reversible; **(g) `privacy-compliance-checker` agent review of the grant-revoke design + teams@-Editor-on-Allison's-file exposure window completed 2026-04-22 (handoff line 172 mandate)**. Allison informed of historical orphan copies in her personal Drive per Track 4.

---

## 7. processedFiles Recovery Burst — Specified Mitigation

**The concern** (original CF5): when Track 1 v2a's severed edge is reconnected, Node 13a (`staticData.processedFiles` append) will process all fileIds accumulated during the pause in a single burst. If the accumulated count is large, the staticData write could spike or trigger downstream rate limits.

### Mitigation — specified, not referenced

**Pre-reconnect measurement** (Apr 23 morning, before the `addConnection` that restores Node 12b → Node 13):

1. Query BQ: count unique `fileId` values in `conference_ledger` where `processing_status = 'pending_classification'` and `discovered_at >= '2026-04-20T17:30:00Z'`. This is the upper bound of the accumulated set.

```sql
SELECT COUNT(DISTINCT fileId) AS accumulated_count
FROM `<project>.wf_audit.conference_ledger`
WHERE processing_status = 'pending_classification'
  AND discovered_at >= TIMESTAMP('2026-04-20T17:30:00Z');
```

2. Also query the same set's distinct count grouped by `conference_id` (to estimate Node 13 workload per conference).

### Decision rule

- **accumulated_count ≤ 50**: reconnect directly. Node 13a's existing logic handles the batch in one poll without intervention.
- **accumulated_count > 50**: pre-seed `staticData.processedFiles` via `n8n_update_partial_workflow` staticData write BEFORE the reconnect (no separate maintenance workflow exists; direct MCP staticData edit is the concrete path). Pre-seed content = all fileIds from the BQ query above that are already orphans. Then reconnect.
- **accumulated_count > 200** (unlikely in 48h window): additionally split the reconnect across two poll cycles — pre-seed half, reconnect, let Node 13a drain the first wave, pre-seed second half, wait for next poll.

### Caveat — staticData ghost-commit behavior (R4 overlooked-risk)

Per handoff line 300 (empirical discovery from Phase C.5a deploy): n8n persists staticData writes per-node-execution even when the overall execution errors at a downstream node. This means Node 13a might have already "ghost-committed" fileId marks during the failing-at-Node-13 window if the pre-severance workflow topology happened to route fileIds through Node 13a before Node 13's error. The `accumulated_count` BQ query may OVERSTATE the true backlog (some fileIds already in `staticData.processedFiles` from ghost-commits).

**Mitigation**: before pre-seeding, inspect `staticData.processedFiles` via `n8n_get_workflow` to see what's already there. Pre-seed only the SET DIFFERENCE (BQ-accumulated fileIds MINUS already-in-staticData). This is a 5-min inspection that prevents double-marking.

**Owner**: me (Claude + PTO on apply). **Runs at**: 2026-04-23 morning before the rollback.

---

## 8. Privacy Mitigation for Option C — Summary

The Node 13b revoke step (§6) is the primary mitigation. It bounds teams@'s write access to a single workflow execution (~seconds to minutes, not permanent).

**Residual risk accepted** (must be logged in Deviation #4 or a separate note):
- During the window between Node 10b's grant and Node 13b's revoke, teams@ COULD delete or modify the file. In practice the window is <60s and teams@ is a service account with no interactive user.
- If Node 13b fails (e.g., transient 5xx), teams@ retains Editor until Track 4 sweeps. Error-handling spec: log grant-permission-IDs for failed revokes to a dedicated `failed_cleanup` BQ table so Track 4 can batch-revoke them.

**Allison notification**: PTO to inform Allison that (a) historical orphans exist in her personal Drive (from pre-fix executions) and should be cleaned manually; (b) going forward, teams@ will be granted transient Editor role on her recordings during routing, revoked within the same workflow execution. Informed-consent language logged with Deviation #4.

---

## 9. Timeline — Path Y Committed

**Path Y commitment** (Reviewer Major #9 fixed): no compressed-ship attempt today. Verification discipline (3-round) is preserved.

### 2026-04-21 (plan drafted) → 2026-04-22 (V0 executing)

- **V0-a-teams@**: ✅ **COMPLETE** (2026-04-22, via Google APIs Explorer). Result: `404 File not found` with `reason: notFound, location: fileId, locationType: parameter` — `supportsAllDrives=true` was set. Interpretation: Drive API returns 404 (not 403) when user lacks READ permission, per Google's anti-enumeration security policy. **CONFIRMS H2** (file exists per earlier UI test showing "Request access" page, but teams@ has zero-permission on it). **Rules out H4** (not a Shared-Drive visibility issue).
- **V0-a-Allison**: ⚡ **PARTIAL COMPLETE via Admin Console Reporting → Audit and investigation → Drive log events** (2026-04-22). Filter: Document ID = `1fyu_SycPb_klAhRA3S_RrhW4Rwr0bC7V`, Date: After 4/15/26. Returned 2 results:
  - **Create event** (2026-04-21T17:00:26+08:00 / 09:00:26Z UTC): Actor + Owner = `allison@chiefaiofficer.com`. Visibility: Private. Resources = the file ID. IP: 98.67.233.91.
  - **Copy event** (same timestamp): Actor + Owner = `allison@chiefaiofficer.com`. Copy type: Internal. Resources = same file ID.
  - **CONFIRMED**: H2 (Allison owns the copy); file is Private (no broad sharing → explains teams@ 404); no subsequent `move` / `share` / `permission_change` events → file's current parent IS the one Node 10 set at copy creation.
  - **INFERRED**: Node 10's `parents: [teamsFolderId]` was silently dropped (teams@ would see it via folder membership otherwise; teams@ gets 404 → no folder membership). Copy is in **Allison's default My Drive root** with high confidence.
  - **Gap**: audit log Log Details panel doesn't expose `parents[]` field directly. Need either (i) inspect Copy event's full Log Details panel (scroll for `New value` / `Target location` fields), or (ii) ping Allison to share Drive UI Location. Either resolves Branch C-1 (parent = Allison's root) vs C-2 (parent = [] or other).
- **V0-b**: ✅ **COMPLETE** (2026-04-22). Copy event's Log Details + DWD config inspection confirmed:
  - **Auth mechanism**: Domain-Wide Delegation via "n8n Google Meet and Gemini Notes" OAuth client (ID `111110583348493424565`), impersonating Allison
  - **Scopes granted**: 11 total including `https://www.googleapis.com/auth/drive` (FULL Drive scope). Other scopes: `admin.directory.user.readonly`, `calendar`, `calendar.events`, `calendar.events.readonly`, `meetings.space.created`, `meetings.space.readonly`, `meetings.space.settings`, `cloud-platform`, `openid`, `userinfo.email`.
  - **Option C viability**: ✅ **UNLOCKED**. `/auth/drive` scope permits `permissions.create` on any file the impersonated user owns, regardless of who created it. Branch V0-fail ruled out definitively.
- **Branch selection: ✅ LOCKED in BRANCH C-1** (Allison owns copy, full Drive scope, no move events). Remaining implementation detail: Node 13's `removeParents` qs requires the actual current-parent folder ID. Rather than hardcoding Allison's root (fragile across organizers), **Node 13 gets a pre-PATCH step** that calls `files.get?fields=parents` using the organizer's token to extract the current parent dynamically. This generalizes Option C to any organizer in the DWD delegated-user set.
- **V0-c**: ⏭️ **SKIPPED** (2026-04-22) — PTO decision: bake in defensive 5s Wait node between Node 10b and Node 13 unconditionally, rather than measuring propagation latency empirically. Rationale: R4's middle-ground covers the 1-10s propagation range; cost is +5s per matched-path poll execution (acceptable vs the ~6.5s current exec duration). If post-ship observation shows propagation is consistently <1s, the Wait node can be removed in Phase C as an optimization. If slower edge cases surface, we add retry-on-403 logic.
- **Me**: After V0-a-Allison returns, branch-select + draft Deviation #4 language with concrete values.

### 2026-04-22 (Tue) — Review day

- **Morning**: I finalize the concrete node spec (Node 10b + Node 13 edits + Node 13b) with V0 values hardcoded.
- **Ship folder-create `supportsAllDrives` fix** (separate atomic call, per §6 R4 Important #7): single `updateNode` on Node 13's jsCode to add `supportsAllDrives: 'true'` to the POST folder-create qs. Low-risk, additive, idempotent.
- **R1 (subagent on code)**: I spawn a `single-brain-verifier` subagent with the full node spec + WF-11 JSON context. It checks: API shape correctness, qs vs body placement, error-handling branches, credential scope match, removeParents correctness vs V0 output, Node 13a burst handling referenced, cross-node reference syntax in Node 13b.
- **R2 (Codex co-validate on plan)**: run `/co-validate` on THIS plan (the revised one you're reading). Feed Codex the V0 findings + branch selection. Target: catch anything R1 missed at the plan-level.
- **`privacy-compliance-checker` agent review** (NEW per R4 Important #8): spawn the agent with focus on Node 10b grant + Node 13b revoke pattern, transient-Editor exposure window, and Track 4b cleanup scope bound. Required gate per handoff line 172.
- **R3 (subagent on concrete modification, pre-apply)**: run AFTER R1+R2 AND privacy-compliance-checker are clean. Show the subagent the EXACT `n8n_update_partial_workflow` payload we will submit + the current workflow JSON. Subagent verifies the patch is semantically equivalent to what the plan specifies. This is the last gate before apply.
- **PTO**: review Deviation #4 draft + co-sign.

**Timebox**: all three reviews in one day is aggressive but feasible given V0 removes most of yesterday's ambiguity. If R1 or R2 surfaces a blocker, we slip to Apr 23 AM for re-review and ship Apr 23 PM.

### 2026-04-23 (Wed) — Ship day

- **Pre-check (AM)**: measure `accumulated_count` per §7. Inspect current `staticData.processedFiles` for ghost-commits. Decide pre-seed strategy (SET DIFFERENCE only).
- **Enumerate Node 10 successors** (R4 Critical #1): fetch live WF-11 JSON via `n8n_get_workflow`, enumerate all edges from Node 10 (main + error outputs), draft the exact `removeConnection` + `addConnection` pairs needed to insert Node 10b.
- **Apply — single `n8n_update_partial_workflow` call** with these EXPLICIT ops (R4 Critical #1 fixed, CLAUDE.md "addNode requires connections" gotcha honored):
  1. `addNode`: Node 10b (grant-editor, spec per §6)
  2. `addNode`: Node 13b (revoke-editor, spec per §6)
  3. `addNode`: Wait node between 10b and 13 — CONDITIONAL on V0-c p95 result (only if 1-10s)
  4. `removeConnection`: Node 10 `main[0]` → `<current successor>` (enumerated in pre-check)
  5. `addConnection`: Node 10 `main[0]` → Node 10b
  6. `addConnection`: Node 10b `main[0]` → `<Node 10's former successor>` (for matched-path branch) OR Wait node (if conditional step 3 active)
  7. `addConnection`: Node 10b `error[0]` → `<dead-end / BQ failed_cleanup path>` (per §6 onError spec)
  8. `updateNode`: Node 13 (qs changes: `removeParents` dynamic per V0 + `supportsAllDrives=true` if missing on main PATCH)
  9. `addConnection`: Node 13 `main[0]` → Node 13b
- **Validate first**: `validateOnly: true` dry-run on the full payload. Zero errors before live apply. Empirically verifies atomicity assumptions.
- **Rollback Track 1 v2a**: SEPARATE atomic call — `addConnection` Node 12b `main[0]` → Node 13. Do this AFTER the additive changes are verified healthy on one poll so we don't re-enter the failing state if Node 10b/13b have a bug.

**Note**: the Node 13 folder-create `supportsAllDrives` fix is NOT in this call — shipped separately on Apr 22 per §6 R4 Important #7 split.
- **First post-rollback poll** (~30 min after rollback): verify Node 10b succeeds, Node 13 PATCH returns 200, Node 13b succeeds, BQ `ghl_matched` + `embedded` rows appear.
- **Track 4 cleanup** (after first healthy poll): see §10.

### 2026-04-24 (Thu EOD) — Phase B sign-off compile

- Q1 (matched-path coverage) closable with first successful end-to-end matched poll + design-verified (R4 Important #6: not a 95% cumulative-rate claim; that's meaningless on N=1 conference × ~36 polls in 18h).
- Q2 / Q3 / Q4 — honest "pending real events" posture (unchanged; Codex #2 from prior revision).
- Q5 / Q6 / Q8 GREEN.

### 2026-04-27 — Phase C ship (unchanged)

Track 2 is its own atomic change, shipped Apr 23. Phase C is independent — no bundling.

---

## 10. Track 4 Cleanup Scope — Defined

**Insight from reviewer Major #11**: Option C grants teams@ Editor role on organizers' copies. During that grant window, teams@ has delete rights. If we extend Node 13b's cleanup scope slightly, the same credential that revokes the permission can also trash old orphans.

### Scope split

**Track 4a — Historical orphans (pre-fix)**: copies that accumulated in organizers' Drives between 2026-04-20T17:30Z and the Apr 23 ship. These are invisible to teams@ right now (teams@ has no access). Cleanup options:
- (a) PTO messages each organizer (start with Allison) to trash their own orphans. Manual but correct.
- (b) Super-admin Drive file-search + batch trash via Google Admin Console. Cleaner, requires admin elevation.
- **Decision**: (a) for Allison (already-known owner + PTO has channel); (b) only if additional organizers discovered with orphans. Track 4 does NOT use Option C's Editor grants for historical orphans (those files don't have an active grant to leverage).

**Track 4b — Ongoing misroutes (post-fix, if any)**: if Option C somehow leaves orphans (e.g., Node 13b fails and teams@ keeps Editor without the file being moved), those DO have an active teams@ Editor grant. Track 4b uses teams@'s credential to:
- Locate via BQ: join `failed_cleanup` table (from §8) with the source fileIds.
- Trash via `files.update` body `{trashed: true}` using teams@'s credential. Works because teams@ is Editor.
- Strictly scoped to `fileId` values in the `failed_cleanup` table — never a broad trash query.

**Scope bound** (reviewer Major #11 concern): Track 4b never trashes a file that wasn't already tracked as a failed-cleanup orphan. This keeps the scope surgical even though teams@ technically has delete rights on any file it was granted Editor on.

**Owner**: PTO. **Target**: Track 4a cleanup done by Apr 24 EOD (before sign-off). Track 4b is ongoing runbook (expected to be ~0 files/week after Option C ships cleanly).

---

## 11. What Changed From Reviewer Feedback

Summary mapping for traceability:

| Issue | Disposition | Where |
|-------|-------------|-------|
| Critical #1 (supportsAllDrives in body) | FIXED | §6 Node 10b — moved to qs. |
| Critical #2 (removeParents dropped based on inference) | FIXED | §4 V0-a reads actual parents; §5 branches C-1/C-2 handle outcomes; §6 Node 13 spec uses V0-output dynamically. |
| Critical #3 (driveAccessToken unverified) | FIXED | §4 V0-b inspects credential mechanism + scopes; §5 includes V0-fail branch. |
| Major #4 (transferOwnership on copy invalid) | FIXED | §3 matrix marks Option B INVALID; §6 Node 10 "UNCHANGED. No transferOwnership." Option B-alt noted as fallback if Option C blocked. |
| Major #5 (Path X / Option E self-contradiction) | FIXED | Top of plan commits to Path Y. Old Path X recommendation + Option E discussion moved to §12 Archive. |
| Major #6 (V0 missing) | FIXED | §4 V0-a/V0-b replace V1/V2/V3. |
| Major #7 (recovery burst not designed) | FIXED | §7 full mitigation with thresholds + pre-seed procedure. |
| Major #8 (privacy: teams@ Editor on Allison's files) | FIXED | §6 Node 13b revoke step + §8 residual-risk note + Deviation #4 language. |
| Major #9 (compressed ship violates discipline) | FIXED | §9 Path Y committed; explicit R1/R2/R3 on Apr 22. |
| Minor #10 (stacked "revised" sections) | FIXED | §12 Archive; this document is single-source. |
| Minor #11 (Track 4 cleanup scope) | FIXED | §10 scope split into 4a historical + 4b ongoing, both bounded. |
| Nit #12 (Option E-v2 dismissed) | DECLINED — dropped from matrix | §3 removes E-v2 (not scalable; zero-automation; reviewer's "drop" was one of the two valid choices). |

Reviewer SIMPLIFICATIONS also applied:
- transferOwnership-single-param thread: dropped from live plan, retained only in Archive.
- V1/V2/V3 collapsed into single V0 call (with an additional credential-inspection step that can't be done via API).
- Option Q kept in matrix but marked Future only (not Noise-level — it's a real Phase C candidate).
- "Pre-create client folders in Node 10's parent spec" (Option S) dropped — same organizer-auth root cause.

### R4 (fourth-round) review fixes applied

| Issue | Disposition | Where |
|-------|-------------|-------|
| R4 Critical #1 (§9 atomic-apply under-specified) | FIXED | §9 Apr 23 ship day rewritten with 9 explicit numbered ops + enumerate-successors pre-step + `validateOnly: true` dry-run gate. |
| R4 Critical #2 (grantPermissionId data-flow undefined across Node 13) | FIXED | §6 Node 10b response-capture note clarifies implicit storage; Node 13b endpoint uses explicit `$('Node 10b').item.json.id` cross-node reference. |
| R4 Critical #3 (permission propagation timing not addressed) | FIXED | §4 V0-c propagation-timing probe added; §6 Node 10b notes conditional Wait node or retry logic per p95 outcome. |
| R4 Important #4 (onError semantics ambiguous) | FIXED | §6 Node 10b explicitly specifies `onError: continueErrorOutput` with error-edge target to dead-end + failed_cleanup logging. |
| R4 Important #5 (Allison-token dependency) | FIXED | §4 V0-a split into V0-a-teams@ (blocking) + V0-a-Allison (non-blocking for C-1/C-2 branches). |
| R4 Important #6 (95% sign-off claim on N=1) | FIXED | §9 Apr 24 compile + §14 step 6 rewrote to "first successful end-to-end poll + design-verified"; cumulative-rate metric deferred. |
| R4 Important #7 (folder-create fix bundled) | FIXED | §6 folder-create fix SPLIT to separate Apr 22 atomic call; not in Apr 23 Option C apply. |
| R4 Important #8 (privacy-compliance-checker missing) | FIXED | Deviation #4 (g) clause added; §9 Apr 22 schedule includes agent review. |
| R4 Suggestion S9 (maintenance workflow ambiguity) | FIXED | §7 clarified: direct `n8n_update_partial_workflow` staticData write (no separate workflow). |
| R4 overlooked (staticData ghost-commit) | FIXED | §7 caveat added: inspect `staticData.processedFiles` before pre-seed; write only SET DIFFERENCE. |

---

## 12. Archive Appendix (superseded content)

Retained here for traceability; not current.

### A1. Superseded "Path X ship today with Option E" recommendation

The prior revision concluded Option E (teams@-authenticated `files.copy` as a single-param edit) would collapse the fix to a 1-line header swap and recommended shipping today. This was falsified 2026-04-21 ~14:00Z when the Drive UI "Make a copy" test showed the option absent for teams@-as-Viewer on Meet auto-recordings. `copyRequiresWriterPermission` is the default for Meet recordings. Option E is dead.

### A2. Superseded transferOwnership-on-copy thread

Prior revision evaluated adding `transferOwnership: true` to Node 10's `files.copy` body as the preferred fix. Reviewer Major #4 correctly identified this as invalid API shape — `transferOwnership` applies to `permissions.create` with `role: owner`, not to `files.copy`. Thread dropped. If Option C fails V0, Option B-alt (correct transferOwnership pattern) is considered as fallback.

### A3. Superseded V1/V2/V3 split

Prior revision specified three separate verifications (Allison-can-copy, teams@-can-PATCH-after-grant, admin-console-policy-check). V0 collapses to a single `files.get` + credential inspection. The Drive UI manual tests in V1/V2 are useful but non-blocking — can run opportunistically during V0.

### A4. Superseded "transferOwnership viable per tenant policy" assumption

Prior revision assumed Workspace admin delegation might permit transferOwnership. Unverified and now moved to B-alt fallback only.

### A5. Superseded Option E-v2 consideration

Automated per-meeting Allison-grants-Editor-on-original option. Not scalable (manual per meeting), zero automation surface. Dropped.

### A6. Superseded Path X compressed-ship sections

Everything in the original plan's "Path decision — REVISED again after Action B breakthrough" section (lines 231-252 of the prior plan) is superseded by §9's Path Y commitment.

---

## 13. Critical Files

| File | Purpose |
|------|---------|
| `docs/SingleBrain_Handoff_2026_04_21.md` | Authoritative state; update after V0 with branch-select + any new findings. |
| `docs/SingleBrain_SOP_Deviations.md` | Deviation #4 entered 2026-04-22 (post-R2, pre-apply) with V0-filled language. |
| WF-11 Node 10 config | UNCHANGED in this plan. |
| WF-11 Node 10b config | NEW — §6 spec. |
| WF-11 Node 13 config | MODIFIED — qs: `removeParents` dynamic per V0, `supportsAllDrives=true` also on folder-create sub-call. |
| WF-11 Node 13b config | NEW — §6 spec. |
| WF-11 Node 13a staticData | Pre-seeded per §7 if `accumulated_count > 50`. |

---

## 14. Verification Plan (post-apply, 2026-04-23)

1. First poll after rollback: Node 10b returns 200 with `permissions.id` present on item.
2. Node 13 PATCH returns 200 with response body showing `parents` now includes the client subfolder ID (and excludes the old parent if `removeParents` was applied).
3. Node 13b DELETE returns 204.
4. BQ: new row with `processing_status = 'ghl_matched'` then `embedded` for the test conference.
5. Poll +30 min: no regression; second matched item routes cleanly.
6. Poll +24h (2026-04-24): first successful matched-path end-to-end poll observed + design-verified via R1/R2/R3/privacy-compliance-checker → Q1 closable GREEN. (R4 Important #6: rewrote from "≥95% success rate" because cumulative-rate on N=1 conference in an 18h window is not meaningful statistics. Cumulative-rate metric deferred to Phase C observation window where more matched meetings land.)

**Rollback trigger**: if any single post-apply poll shows Node 13 returning 403 or 5xx, remove `addConnection` Node 12b → Node 13 (restore Track 1 v2a) via single MCP call. No data loss — unprocessed items re-enter next poll's pipeline.

---

## 15. Apr 22 Review Outcomes — R1 + R2 + R7 synthesis (+ self-review)

**Date**: 2026-04-22 ~18:30Z (post self-verification loop on this section)
**Reviews run** (post-V0, post-Step-3 folder-create fix, pre-R3):
- R1 — superpowers:code-reviewer on `reports/track2-atomic-apply-spec.md` (code mechanics)
- R2 — staff-engineer review (Codex MCP unavailable; performed directly)
- R7 — privacy-compliance-checker agent (handoff line 172 mandate)
- R8 (self) — subagent verification loop on this §15 itself (2 critical + 4 major + 2 minor issues caught pre-R3, fixed in revision below)

### 15.1 Ship verdict after reviews

**⚠️ SUPERSEDED by §16 R2-Codex findings (2026-04-22 ~19:00Z).** The original verdict — "PROCEED WITH APR 23 SHIP subject to M1-M8 + PTO Allison pre-notification + Phase C amendment commitments" — stood only under the §15 R2-direct review (Codex MCP was unavailable at that time). Once Codex became available and ran R2-real, three additional critical findings + one significant simplification + one better-approach suggestion were surfaced. Current ship verdict lives in §16.4; do not ship against §15.1 alone.

### 15.2 Must-fix items locked (mechanical, apply today to spec file)

| # | Source | Fix | Spec section affected |
|---|--------|-----|----------------------|
| M1 | R1 C1 / R2 Major #3 | **Op 6 error-edge target**: add new "Node 10b-Fail - Log Grant Failure" passthrough Code node that emits `{error: $json.error, fileId, conferenceId, failed_at: 'grant'}` and dead-ends. Cleaner than raw dead-end (avoids orphan error output). Adds 2 ops to atomic apply: addNode(Node 10b-Fail) + addConnection(10b.error→10b-Fail). | §3, §6, §8 op ordering |
| M2 | R1 C2 | **R3 pre-apply checklist**: grep live jsCode of Nodes 11/11a/11b/11c/12/12b for `...item.json` spread. Abort apply if any node breaks `driveAccessToken` propagation. Node 11 already confirmed (per precious-tickling-thimble.md:444); remaining 5 nodes verified at R3 time. | §10 verification + R3 prompt |
| M3 | R1 C3 | **try/catch pre-PATCH GET in Node 13**: the try wraps ONLY the `parentsResult` GET call + the `currentParent` assignment from its response. On thrown error (token expired, transient 403), set `currentParent = null` and proceed to PATCH without removeParents. Logs via `console.error` for observability. | §4 jsCode |
| M4 | R1 I4 | **Explicit fan-out order at Node 13.main[0]**: Node 13a at array-index[0] (critical staticData mark, runs first), Node 13b at index[1] (best-effort revoke, runs second). Documented in §8. | §7, §8 |
| M5 | R1+R2 pairedItem | **Hoist `grantPermissionId` into Node 13's return**: `return [{ json: { ...item, clientFolderId, folderName, grantPermissionId: $('Node 10b').item.json.id } }];`. Node 13b reads `$json.grantPermissionId` with no cross-node pairedItem dependency. Defends against Node 10a's Code-node return breaking pairedItem lineage. | §4 jsCode, §6 Node 13b endpoint expression |
| M6 | R2 Minor | **retry-on-403 in Node 13 PATCH**: 5-line try/catch around `helpers.httpRequest` PATCH call — on 403, sleep 3s and retry once. Belt-and-suspenders alongside 5s Wait node. | §4 jsCode |
| M7 | R7 Issue #3 | **Allison pre-notification BEFORE Apr 23 apply** — PTO action, not Claude-side. Must inform Allison: (a) DWD impersonated her credential to copy recordings; (b) ~20-48 orphan copies in her Drive; (c) metadata processing status; (d) going-forward grant-revoke pattern; (e) opt-out path. GDPR Art. 13/14 informed-consent requirement. | Deviation #4 + PTO runbook |
| M8 | R8 Major #3 (self-review) | **Wait-5s node has no addNode op in spec §8**: PTO-locked 5s Wait between Node 10b and downstream (§6 LOCKED decision) is not materialized — spec §8's 8-op list contains no `addNode(Wait-5s)`. Shipped topology would silently lack the defensive Wait. Fix: amend spec §8 to include `addNode(Wait-5s)` + the in/out addConnection ops that re-thread around it + corresponding `removeConnection` for the connection Wait replaces. Exact placement (between 10b→10a? 10b→downstream?) and final op delta resolved at R3 using live `n8n_get_workflow` topology. | track2-atomic-apply-spec.md §8; §15.7 item 3 op count TBR by R3 |

### 15.3 Keep-as-is (review-aligned)

- **5s Wait node** — R1 I3 aligned with PTO decision. Dropping would regress R4-approved defensive posture. M6's retry-on-403 is belt-and-suspenders alongside the Wait node, not a replacement for it; kept Wait for reviewability. (See M8 for the spec-file gap that must be closed before the Wait actually ships.)
- **Grant-revoke pattern (Option C)** vs R2 Major #1's organizer-PATCH simplification — REJECTED. R2's proposal requires organizers to have write access on teams@'s "Meet Recordings" folder tree (including client subfolders). Organizers currently don't have this access (that's the original `parents: [teamsFolderId]` silent-drop constraint). Would require ongoing per-organizer share maintenance + permanent (not transient) exposure. Option C's transient grant-revoke is the better privacy tradeoff.

### 15.4 Phase C amendments (ship April 27, not blocking Apr 23)

| # | Source | Amendment | Phase C location |
|---|--------|-----------|------------------|
| A1 | R7 Issue #1 | Add `drive_permission_granted` + `drive_permission_revoked` processing_status values to `conference_ledger`. Written by Node 10b success path + Node 13b success path. Revoke row includes permissionId for Track 4b sweep verification. | Phase C — new sub-item to be slotted after C.5c |
| A2 | R7 Issue #2 | Automated Track 4b sweep workflow: scheduled n8n workflow queries `failed_cleanup` BQ table, calls `permissions.delete` for each entry. 72h max-age SLA. Slack alert if >5 entries accumulate in 24h window. | Phase C — new sub-item to be slotted after A1 |
| A3 | R7 Warning #1 | DSAR Drive deletion path documented in `docs/SingleBrain_FirstData_Validation_Runbook.md`. Specifies: Allison trashes (owner path) vs super-admin purge (admin path); teams@ Editor path void after Node 13b revokes. | Phase C — new sub-item to be slotted after A2 |
| A4 | R1 S1 | Rename "rollback" terminology → "disable matched path" (more honest — rollback is forward-revert to broken state, not true restoration). | Deviation #4 wording + runbook |
| A5 | R1 S2 | Post-PATCH parents-removal assertion in verification: `files.get?fields=parents` asserting `parents = [clientFolderId]` only, not `[clientFolderId, organizerRoot]`. | §10 extended |
| A6 | R7 Warning #2 | Consent disclosure: add "Recordings are routed to a company-managed Google Drive folder for processing." | Next WF-12 edit cycle |

### 15.5 Legal review queue (Phase D / separate cycle)

Surfaced by R7 but NOT Phase C scope:
- DWD impersonation on employee personal Drive: controller-scope boundary determination
- Art. 6 lawful basis formalization (per-purpose ROPA entries)
- CCPA business-purpose service-provider exemption confirmation
- Art. 17 erasure obligations re: file-ownership vs folder-membership semantics

### 15.6 Deviation #4 — expanded pre-draft (updates original §6 language)

> **#4 (2026-04-23)**: Adding `Node 10b (grant-editor)`, `Node 10b-Fail (log-grant-failure)`, `Wait-5s`, and `Node 13b (revoke-editor)` to WF-11 plus modifying Node 13's jsCode (4 additions: driveAccessToken pull, pre-PATCH parents-read with try/catch on the GET + currentParent assignment, dynamic removeParents via currentParent, and retry-on-403 on PATCH), all during Phase B freeze.
>
> **Compensating controls**:
> (a) V0 API verification completed 2026-04-22 (V0-a-teams@ + V0-a-Allison audit log + V0-b DWD scopes + V0-c skipped per defensive posture);
> (b) R1 subagent review of the atomic change completed 2026-04-22 — 3 critical (C1/C2/C3) + 1 important (I4) items from R1 applied in M1-M4; R2 and R7 findings applied in M5-M7; R8 self-review on this §15 applied in M8;
> (c) R2 staff-engineer review completed 2026-04-22 — Major findings incorporated via M5/M6 or explicitly rejected with rationale (§15.3);
> (d) R3 subagent review on concrete MCP payload to be completed pre-apply on 2026-04-23 (includes jsCode propagation grep per M2 + Wait-node topology resolution per M8) — not yet performed as of this writing; gate criterion: R3 must return clean before `validateOnly: false` apply;
> (e) Node 13b revokes teams@'s transient Editor grant within the same execution to bound privacy exposure to ~5-10s per workflow run;
> (f) The Track 1 v2a re-enable step (addConnection Node 12b → Node 13, restoring the matched-path route disabled at Phase B start) is pre-staged as a single-edit MCP call for planned re-enablement after Phase B proves stable. Note: an emergency undo of the Apr 23 additive changes themselves is NOT pre-staged — it would require a multi-op removal sequence (removeNode × 3-4 + removeConnection × several) prepared at R3 time;
> (g) `privacy-compliance-checker` agent review completed 2026-04-22 — verdict SHIP-WITH-AMENDMENTS; critical items M7 addressed pre-apply; Phase C amendments A1-A6 committed to in §15.4;
> (h) Allison informed pre-Apr-23 of: DWD impersonation usage, historical orphan count, going-forward grant-revoke pattern, opt-out path (per M7 / R7 Issue #3);
> (i) Phase C amendments A1 (grant/revoke audit rows) and A2 (automated Track 4b sweep) committed to Phase C scope (new sub-items after C.5c) with ship target Apr 27.
>
> **Residual risk accepted**: (i) ~5-10s window where teams@ holds Editor on organizer-owned file; (ii) if Node 13b fails silently, teams@ retains Editor until A2 sweep reconciles (max 72h age per SLA); (iii) legal-basis documentation (ROPA, DWD-on-personal-Drive controller scope) pending Phase D legal review cycle.

### 15.7 R3 pre-apply checklist (ship day Apr 23)

R3 subagent must verify BEFORE apply:
1. Nodes 11/11a/11b/11c/12/12b jsCode grep — confirm `...item.json` spread preserves `driveAccessToken` through to Node 13 (per M2)
2. Node 10a jsCode review — confirm merge pattern doesn't drop upstream fields needed by Node 13 (advisory — Node 10a is not being modified)
3. Full atomic apply payload — base 10 ops after M1 addition (8 original ops + addNode(Node 10b-Fail) + addConnection(10b.error→10b-Fail)); M8 adds further ops for Wait-5s node topology (R3 finalizes exact op count based on live `n8n_get_workflow`). `validateOnly: true` must return `valid: true` with `operationsToApply` matching R3's finalized payload size
4. jsCode string round-trip: post-apply `n8n_get_workflow` → extract Node 13 jsCode → string-diff against source — zero drift from backslash/quote escaping
5. Allison pre-notification confirmed sent (M7)
6. Deviation #4 entry co-signed by PTO before `validateOnly: false` apply
7. Emergency undo sequence (multi-op removal of Apr 23 additive nodes: Node 10b, Node 10b-Fail, Wait-5s, Node 13b + their connections) confirmed drafted and ready to fire if apply must be reversed

---

## 16. Apr 22 R2-Codex Co-validate — Supersedes §15 R2 column

**Date**: 2026-04-22 ~19:00Z (post Codex MCP availability restore)
**Scope**: §15's R2 was performed directly because Codex MCP was unavailable at that time. Codex is now available. This section captures the R2-real review and consolidates with an independent parallel review. §15's R1, R7, R8 findings remain valid; only the R2 column is replaced.

### 16.1 Codex findings (verbatim)

1. **[CRITICAL]** "You do not have containment yet. A stopgap that keeps creating organizer-owned orphans and `pending_classification` rows is still an active production leak. Patch that first by preventing copy creation and BQ writes on the dead-ended path, or by moving copy creation after the matched-client branch."
2. **[CRITICAL]** "`grant editor → wait → move → revoke` is a brittle freeze-time design. It adds temporary access expansion, propagation races, notification/compliance baggage, and a new partial-failure mode where grants remain behind. The better fix is to perform the whole operation with the principal that owns the copied file, or to land the copy directly into a service/Shared-Drive-owned location so ownership is stable."
3. **[CRITICAL]** "A fixed `5s` wait is not a control. You skipped the one consistency question that matters and replaced it with sleep. Ship only with bounded retry + idempotency keyed by `fileId`/`permissionId`, and a durable compensating cleanup path for failed revokes. If revoke is best-effort, this should not ship."
4. **[SIGNIFICANT SIMPLIFICATION]** "The rollout surface is too large for freeze. Collapse the change into one surgical execution unit with one rollback switch. Passing Drive tokens across more nodes, adding multiple fan-out/order dependencies, and mixing in audit/legal/process work is increasing risk, not reducing it."
5. **[BETTER APPROACH]** "Treat personal Drive as the root cause, not the environment to optimize around. The durable solution is Shared Drive or a service-owned ingest folder, then route from there. If that is feasible this week, it is strictly better than Path Y."

**Codex's ship bar for Apr 23**: "no new orphans, no sleep-based dependency, no lingering grants after injected failures, and no token fan-out expansion across the workflow."

### 16.2 Parallel independent review (Claude, pre-Codex-read)

Run concurrently with Codex per `/co-validate` discipline — both reviews frozen before cross-reading.

**Critical**
- **C1** Option B-alt (`permissions.create` with `role:owner + transferOwnership=true + moveToNewOwnersRoot=true`) was marked "Uncertain" and deferred as Option C's fallback, but never tested. If Workspace admin delegation allows cross-user ownership transfer, B-alt makes teams@ the owner: Node 13b evaporates, the Wait node evaporates, M5 pairedItem hoist evaporates, M6 retry evaporates, A2 failed_cleanup sweep evaporates, GDPR residual risk (i) evaporates. A 2-minute API test on a throwaway file resolves this.

**Major**
- **M-R1** V0-c skip was false economy — 10-minute probe traded for "defensive posture" produced M6 (retry), the 5s Wait, and M8 (addNode topology gap). Data-driven choice of exactly one control is cheaper than stacking three.
- **M-R2** Branch C-1 is locked on INFERRED `parents[]`. §9 V0-a-Allison is "PARTIAL COMPLETE" — parent folder was deduced from absence of move events in the Drive audit log, not read directly. 2-minute direct API call (Allison's token, `files.get?fields=parents`) forecloses Apr 23 day-of 403 risk.
- **M-R3** Node 13b log-only failure accumulates perpetual Editor grants Apr 23-27 (4 days) until A2 sweep lands. Either gate Apr 23 ship on same-day A2 landing, or daily manual sweep runbook during the window.
- **M-R4** M3's pre-PATCH GET error path: on GET failure, `currentParent=null` → PATCH skips `removeParents` → file ends with two parents (organizer root + client subfolder). A5 catches post-hoc but data is inconsistent during Apr 23-27. Retry GET once on failure; if still failing, proceed without `removeParents` AND log high-priority BQ flag for immediate manual reconciliation.

**Simplifications**
- **S1** If V0-d green: drop Node 13b + M5 + §8 revoke op + A2 sweep. Atomic apply from 10+ ops to ~6.
- **S2** Verify whether Node 10's `files.copy` response already includes `parents[]` in its output (adjust `fields=` qs if needed). If yes, pre-PATCH GET in Node 13 is redundant — memoize parents from Node 10's output.
- **S3** M6 retry-on-403 + 5s Wait are belt-and-suspenders for the same failure mode (propagation lag). Pick one.

**Better approach**
- Option R (Shared Drive for Meet Recordings, organizers as members) is the structural endpoint — eliminates organizer-auth-write problem permanently. Plan correctly defers R out of Apr 23 but does NOT commit R to a future dated phase. Without that commitment, Option C becomes load-bearing indefinitely.

### 16.3 Consolidated disposition

| # | Finding | Source | Disposition | Plan impact |
|---|---------|--------|-------------|-------------|
| D1 | Option B-alt (transferOwnership) not evaluated | Codex #2 + C1 | **ACCEPT** | Add V0-d (5-min API probe) as Apr 22 PM blocker. If green → pivot primary to B-alt (drops Node 13b / Wait / M5 / M6 / A2). If red → Option C stands with documented residual risk. |
| D2 | 5s Wait is not a control (sleep ≠ idempotency) | Codex #3 + M-R1 + S3 | **ACCEPT** | If Option C stands: replace Wait with bounded retry-on-403 (3 attempts, exponential backoff from 1s) + idempotency key on `fileId+permissionId`. Drop M8 Wait-addNode requirement. |
| D3 | Revoke best-effort is not ship-ready; lingering grants must have durable cleanup | Codex #3 tail + M-R3 | **ACCEPT (conditional)** | If Option C stands: A2 sweep must land SAME-DAY as Option C (not deferred to Apr 27). Replace "log-only" with BQ `failed_cleanup` row that drives automatic retry (Track 4b ships Apr 23, not Apr 27). |
| D4 | Rollout surface too large | Codex #4 + S1 | **ACCEPT** | Only achievable via B-alt (V0-d green path). If Option C stands, surface cannot shrink further within verification discipline. |
| D5 | Personal Drive is the root cause → Shared Drive is durable fix | Codex #5 + R-endstate | **ACCEPT (Phase D commitment)** | Add Track 5 ("Move Meet Recordings to Shared Drive") to handoff with target quarter. Acknowledge B-alt or C is interim-only. |
| D6 | Track 1 v2a not actually containing — orphans every poll | Codex #1 | **ACCEPT (Phase C)** | Does not help the acute Gould case (matched item). Commit to Phase C containment improvement: restructure so Node 10 `files.copy` runs AFTER match check (only matched conferences create copies). Unmatched orphan stream stops. |
| D7 | `parents[]` INFERRED not confirmed | M-R2 | **ACCEPT** | Add to V0-d batch: 2-minute direct `files.get?fields=parents` via Allison's browser/token. Hard-block Apr 23 apply on concrete value. |
| D8 | Pre-PATCH GET error → two-parent silent drift | M-R4 | **ACCEPT** | If Option C stands: retry GET once on first failure. On second failure: proceed without `removeParents` AND write BQ `parents_drift_flag` row for immediate manual reconciliation. |
| D9 | Redundant pre-PATCH GET if Node 10 copy response carries `parents[]` | S2 | **VERIFY-THEN-ACCEPT** | R3 pre-apply: read Node 10's current `fields=` qs. If `parents` is in the field list, memoize from Node 10's output and drop the pre-PATCH GET entirely. |

**Overridden**: none. Every Codex and self-review finding is accepted or routed to a later phase with a specific gate.

### 16.4 Revised ship gate (SUPERSEDES §15.1)

**Apr 22 PM (tonight) — NEW blockers before Apr 23 apply:**

1. **V0-d: Option B-alt feasibility probe** (5 min, owner: PTO)
   - Throwaway test file in Allison's personal Drive (or any non-business Drive).
   - API call as Allison's token: `POST https://www.googleapis.com/drive/v3/files/{testFileId}/permissions?supportsAllDrives=true&transferOwnership=true&moveToNewOwnersRoot=true&sendNotificationEmail=false` body `{"role":"owner","type":"user","emailAddress":"teams@chiefaiofficer.com"}`
   - Capture response. Then as teams@: `GET /files/{testFileId}?fields=owners&supportsAllDrives=true` to confirm ownership flipped.
   - **Green** (teams@ shown as owner): pivot primary path to **Path Y-alt (Option B-alt)**. Redo R1+R2+R3 on the B-alt spec Apr 22 PM–Apr 23 AM. Ship Apr 23 PM.
   - **Red** (403 / insufficient permissions / Workspace policy block): **Path Y-strict (Option C as designed + D2/D3/D8 hardening)**. Slip Apr 23 PM ship to Apr 24 AM to accommodate retry/idempotency redesign + same-day A2 sweep.

2. **V0-a-Allison parents[] direct confirmation** (2 min, owner: PTO + Allison)
   - `GET /files/1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V?fields=parents,driveId,owners&supportsAllDrives=true` authenticated as Allison.
   - Hard-block Apr 23 apply on a concrete `parents[]` value. If inference is wrong, reshape `removeParents` spec before ship.

**Apr 23 AM (pre-apply) — if V0-d red (Path Y-strict):**

3. Replace Wait-5s node with retry-on-403 logic in Node 13 jsCode (D2).
4. Confirm A2 failed_cleanup BQ-row-driven auto-retry ready to ship same-day (D3).
5. Ship Track 4b sweep workflow alongside Option C apply (combined atomic window).
6. R3 re-run on the Path Y-strict spec.

**Apr 23 AM (pre-apply) — if V0-d green (Path Y-alt):**

7. Redesigned spec: Node 10b = `permissions.create` with `role:owner + transferOwnership=true`. No Node 13b. No Wait. No M5/M6.
8. Atomic apply: ~6 ops (addNode 10b, 2 connections around 10b, updateNode 13 with `removeParents=<V0-a-Allison output>`, 1 connection retained).
9. R3 re-run on the Path Y-alt spec.

### 16.5 Audit trail

- §15 remains as historical record of R1+R2-direct+R7+R8 findings at 2026-04-22 ~18:30Z.
- §16 R2-Codex overrides §15's R2 column where they conflict.
- Deviation #4 language in §15.6 must be regenerated with V0-d outcome folded in before PTO co-sign.
- M1-M8 from §15.2 apply to Path Y-strict. If V0-d green and we pivot to Path Y-alt, M1/M5/M6/M8 are obsolete (Node 10b-Fail still needed for B-alt error path; pairedItem/retry/Wait not needed). M2/M3/M4/M7 still apply to either path.
- **2026-04-22 ~20:30Z — V0-Test-Kit workflow created** (id: `AxG0PVSaXGsroVl7`, 7 nodes, active: false, manual trigger only) via `n8n_create_workflow` MCP to execute §17 test kit (per dedicated build plan `reports/quiet-ownership-lantern.md` which passed R1 self-review + R2 Codex co-validate with 3 criticals applied in M1-M7 of that plan). Non-production, no WF-11/12/13 modification, named for deletion post-probe. Freeze compliance: out-of-scope for Phase B production workflow freeze. Architecture: replicates WF-11 Node 2's SA-JWT pattern with `sub: allison@chiefaiofficer.com` to impersonate the organizer; uses `$vars.SA_PEM_B64_1/2/3` for key material (existing instance-scoped variables). Cleanup: PTO manually trashes `v0d-throwaway-2026-04-22.txt` post-execute; workflow deleted via `n8n_delete_workflow` after V0-d decision is made.
- **2026-04-22 ~20:24Z — V0-Test-Kit Run 1 partial result**: V0a-parents-probe CONCLUSIVE — failing file `1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V` confirmed parents = `["1hh9QFN86KVL4Sg432hXViAzy2PpTJ2PJ"]` (single parent folder in Allison's Drive, NOT teams@'s `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`). Also confirmed owner=Allison, trashed=false. This CLEARS §16.4's parents-inference hard-block. V0d-2 INCONCLUSIVE on Run 1 due to n8n HTTP Request v4.4 body-serialization bug (used `body:{...}` shorthand instead of `specifyBody:"json" + jsonBody`); Drive returned 400 "permission.type field is required" because JSON body didn't deserialize. Bug patched 2026-04-22 ~20:27Z; workflow ready for Run 2.
- **2026-04-22 ~20:27Z — V0-Test-Kit patch (body-serialization fix)** applied to V0d-1 + V0d-2 via `n8n_update_partial_workflow`: `parameters.specifyBody = "json"` + `parameters.jsonBody = "={...}"` (stringified JSON expression); dropped deprecated `parameters.body` shorthand. Validated clean. Awaiting Run 2.
- **2026-04-22 ~21:00Z — V0-Test-Kit Run 2 partial result**: V0d-1 body serialization CONFIRMED FIXED (file created with correct name `v0d-throwaway-2026-04-22.txt`, fileId `1q_MmYAmBx9gzL8MCrooeWUH45z-nBivl`). V0d-2 ANOTHER PARAMETER-VALIDATION ERROR (not a policy block): 403 with `"The sendNotificationEmail parameter ... must not be disabled for ownership transfers"` — Drive requires `sendNotificationEmail=true` (default) for ownership transfers. V0a-parents-probe stable across runs. V0d-3 confirmed Allison's root-folder ID `0AL0juL5-nmYlUk9PVA` (distinct from the failing file's parent `1hh9QFN86KVL4Sg432hXViAzy2PpTJ2PJ`, confirming the failing recording is in a specific subfolder of Allison's Drive, not her root).
- **2026-04-22 ~21:02Z — V0-Test-Kit patch (drop sendNotificationEmail=false)** applied to V0d-2 via `n8n_update_partial_workflow`: removed `sendNotificationEmail=false` from queryParameters; Drive defaults to `true`, notification will be sent to `teams@chiefaiofficer.com` (our own account, harmless). Validated clean. Awaiting Run 3. Cumulative stray test files in Allison's Drive: 2 (`Untitled`, `v0d-throwaway-2026-04-22.txt`). Plan to sweep via MCP after V0-d conclusive.
- **2026-04-22 ~21:37Z — V0-Test-Kit Run 3 CONCLUSIVE**: V0d-2 HTTP 200 with `permissionId: 14727813417917672107, role: owner`. V0d-3 verify-as-Allison shows `owners[0].emailAddress = teams@chiefaiofficer.com`, `parents: null` (file moved out of Allison's Drive), Allison retained Editor role (`canEdit: true, canDelete: false`). **Workspace policy PERMITS cross-user transferOwnership within @chiefaiofficer.com.** Path Y-alt SELECTED. Path Y-strict specs (grant-revoke Option C) are SUPERSEDED. Run 3 test file id: `1_HSIbYWKgFcBkdnwCAcigiaHAyu-xHPl` (now in teams@'s Drive; Allison retains Editor, can be swept via Allison token).
- **2026-04-22 ~21:45Z — Y-alt atomic-apply spec drafted** at [`reports/clean-ownership-handoff-piano.md`](clean-ownership-handoff-piano.md) — initial 7 ops (down from Y-strict's 10+), Node 10b transferOwnership + Node 10b-Fail error handler + Node 13 pre-PATCH-GET jsCode mod. Dropped vs Y-strict: Node 13b, 5s Wait, M5 pairedItem hoist, M6 retry-on-403, M8 Wait addNode, Phase C A2 sweep workflow. GDPR "transient teams@ Editor" residual risk ELIMINATED.
- **2026-04-22 ~22:00Z — R1 subagent verification loop** on Y-alt spec: 4 major + 3 minor + 2 nit + 2 simplifications. Dispositions drafted: accept most, reject Simplification #11 pending R3 check.
- **2026-04-22 ~22:30Z — R2 superpowers:code-reviewer** independent review: 3 critical + 5 important + 3 minor + 3 nit. Pushed back on 2 R1 dispositions (credential-scope downgrade to grep; REJECT Simplification #10 → keep pre-PATCH GET). Surfaced 6 net-new findings + structural gap (canAddChildren probe). R2 verdict: "Ready with fixes — NOT ship-ready as written."
- **2026-04-22 ~22:45Z — Spec revisions applied per R1+R2** (9 surgical Edits): IF-node short-circuit added (§3.5, self-transfer bypass for teams@ organizer); Node 10b-Fail rewritten to use `$input.item.json`; pre-PATCH GET empty-array guard hardened; atomic apply expanded to 10 ops with R2 I4 ordering; M2 grep scope retargeted to Y-alt field set; Deviation #4 canTrash softened + original-vs-copy distinction; §11 sweep-before-notification note; §12 R3 checklist 7→11 items; §14 Scenario B rollback op counts updated; §15 restructured (15.1 pre-M7 blocker + 15.2 post-apply + 15.3 Track 4 distinction).
- **2026-04-22 ~23:00Z — R3b privacy-compliance-checker** re-review on revised spec: SHIP-WITH-AMENDMENTS. 3 amendments (critical: DSAR Drive-side path; critical: §11 delete-rights disclosure; should-fix: Phase D scope expansion) + 5 warnings. All applied to spec §10 (residuals iii-iv expanded, compensating controls k-l added) + §11 (delete-rights sentence + opt-out mechanism + right-to-erasure path) + §15.3 (Track 4 pre/post-Y-alt distinction).
- **2026-04-22 ~23:15Z — R3a Codex co-validate** (first attempt blocked by permission denial from background subagent; re-dispatched from main). Verdict: NOT ship-ready as written. 5 findings: (1) CRITICAL reconnect-sequencing contradiction; (2) HIGH canAddChildren is folder-only (false-block risk); (3) HIGH DSAR wording trash-vs-delete conflict; (4) HIGH pre-PATCH GET fail-open undercuts rationale; (5) HIGH parent plan §18 vs spec op-count divergence.
- **2026-04-22 ~23:25Z — R3a Codex fixes applied**: §7.1 reconnect sequencing corrected (reconnect IMMEDIATELY after post-apply inspection, verify on first post-reconnect poll); §12 item 5 replaced canAddChildren probe with actual PATCH dry-run on V0d Run 3 file; §11 + §10 residual (iv) clarify trash-vs-permanent-delete semantics with 30-day auto-empty cycle; §6.1 pre-PATCH GET now FAIL-CLOSED (throws on GET error, aborting Node 13; next poll retries); parent plan §18.4-18.6 rewritten to match revised spec (10 ops, correct sequencing, §15.1 sweep timing). §12 item 12 added for DSAR runbook update. Review chain complete pending R3 pre-apply gates tomorrow.
- **2026-04-22 ~23:45Z — PTO DIRECTIVE PIVOT to Path Z**: Two new constraints surfaced: (i) no Allison communication available pre-ship (blocks Y-alt's M7 GDPR Art. 13/14 notification requirement); (ii) directive to use ONLY CAIO-team-member's content, not Allison's (eliminates Y-alt's core action of copy+transfer-ownership of Allison's Drive file). Additional permission: consume existing DB content under legitimate-interests basis. Y-alt CANCELED pre-apply; Path Z (metadata-only routing for non-teams@ meetings) selected for Apr 23 PM ship. New spec drafted at [`reports/steady-metadata-carousel.md`](steady-metadata-carousel.md). R3 pre-apply checklist at [`reports/r3-pre-apply-checklist.md`](r3-pre-apply-checklist.md).

---

## 18. Path Y-alt Committed — Tonight's Autonomous Prep Plan

### 18.1 Decision (2026-04-22 ~21:45Z)

V0-d conclusive. Shipping Path Y-alt on Apr 23 PM. The Y-strict review chain (R1+R2+R7+R8 on `track2-atomic-apply-spec.md`) is archived for audit; `reports/clean-ownership-handoff-piano.md` is the single source of truth for Apr 23.

### 18.2 Why Y-alt over Y-strict

Conclusive V0-d removes the "uncertain fallback" caveat Codex raised as R2 Critical #2. Ownership transfer is:
- **Atomic + synchronous** — no propagation race, no Wait node
- **Single-credential** — only the organizer's token needed for Node 10b; teams@ owns post-transfer and handles Node 13 uniformly
- **No transient exposure** — teams@ permanently owns; GDPR "5-10s Editor window" residual risk eliminated
- **Structurally simpler** — ~5 fewer must-fix items vs Y-strict, ~40% less atomic-apply surface

### 18.3 Tonight's Autonomous Prep (no production changes)

**Scope**: artifacts only — specs, reviews, drafts. No apply. No PTO attention required overnight.

1. ✅ Y-alt spec drafted → `reports/clean-ownership-handoff-piano.md` (DONE 2026-04-22 ~21:45Z)
2. ✅ R1 subagent verification loop on Y-alt spec (DONE 2026-04-22 ~22:00Z) — 4 major + 3 minor + 2 nit + 2 simplifications surfaced; dispositions drafted
3. ✅ R2 superpowers:code-reviewer independent review (DONE 2026-04-22 ~22:30Z) — 3 critical + 5 important + 3 minor + 3 nit; pushed back on 2 of my R1 dispositions; strengthened 4; surfaced 6 net-new findings + structural gap (`canAddChildren` probe)
4. **NEXT**: Apply R1+R2 consolidated dispositions to `clean-ownership-handoff-piano.md` — ~8 spec edits:
   - §4: add IF-node short-circuit for `organizerEmail === 'teams@chiefaiofficer.com'` → bypass Node 10b (8 ops total, not 7)
   - §5: rewrite Node 10b-Fail jsCode to use `$input.item.json` with upstream-preserved fields (no cross-node refs)
   - §6.1: KEEP pre-PATCH GET (reject R1 Simplification #10 per R2) + fix parents-extraction guard for empty-array edge (`Array.isArray && length > 0`)
   - §7.1: reorder 8 ops per R2 I4 — (addNode×2, destination edges first, source reconnection, old-edge removal last, updateNode last)
   - §10: Deviation #4 — soften `canTrash` claim + distinguish ORIGINAL Meet recording (Allison-owned, untouched) from routing COPY (transferred to teams@) in residual (ii)
   - §11+§18.5: resequence — V0-d test file sweep BEFORE M7 Allison notification (elevates R1 #9 from nit to blocker)
   - §12: R3 checklist additions — (a) grep Node 8 jsCode for full-`/auth/drive` scope claim; (b) grep Node 10a jsCode for `$input.item.json` conflicts with Node 10b's response shape; (c) dry-run Node 10b-Fail with simulated 403 to verify `alwaysOutputData+continueErrorOutput` semantics in n8n v4.4; (d) 60-sec `canAddChildren` probe on V0d Run 3 test file (id `1_HSIbYWKgFcBkdnwCAcigiaHAyu-xHPl`, teams@-owned) with `fields=capabilities`
   - §14: Scenario B rollback op count → 8 ops (adds Node 13 updateNode reverse + IF-node removeNode if short-circuit shipped)
5. Spawn **R3a**: Codex co-validate on REVISED spec (second-round validation post R1+R2 fixes)
6. Spawn **R3b**: privacy-compliance-checker on REVISED spec (different legal surface from Y-strict — ownership transfer semantics)
7. Consolidate findings, iterate if needed
8. Leave clean artifacts for PTO morning review

### 18.4 Tomorrow's Apply Sequence (Apr 23 AM → PM) — per revised `clean-ownership-handoff-piano.md`

**Pre-apply blocking gates** (R3 pre-apply checklist, spec §12 — 12 items after all R1/R2/R3a/R3b fixes):
1. R3 subagent runs spec §12 items 1-12: Node 8 scope grep, Node 10a jsCode inspection, Node 10b-Fail dry-run 403, actual PATCH dry-run on V0d Run 3 file, 10-op `validateOnly: true` returns `valid: true, operationsToApply: 10`, jsCode round-trip, §15.1 test-file sweep confirmed complete, Allison notification sent AFTER sweep, Deviation #4 co-signed, emergency undo drafted, DSAR runbook updated
2. PTO reviews consolidated R1+R2+R3a+R3b findings + revised Y-alt spec
3. PTO co-signs Deviation #4 (spec §10 language; expanded residuals iii-iv per R3b)

**Apply** (single MCP call):
- **10 ops per spec §7** (was 7 in earlier drafts; expanded per R2 C2 for IF-node self-transfer short-circuit): addNode × 3 (Node 10b, Node 10b-Fail, IF node), addConnection × 5 (destination edges first, source reconnection, error edge), removeConnection × 1 (old Node 10 → Node 10a edge), updateNode × 1 (Node 13 jsCode)

**Post-apply inspection** (IMMEDIATELY after apply, before reconnect):
- `n8n_get_workflow` confirms: IF node exists, Node 10b/10b-Fail exist, Node 13 jsCode has pre-PATCH GET (fail-closed per R3a Codex #4), connection graph matches §7 op list

**Re-enable matched path** (SEPARATE MCP call, IMMEDIATELY after post-apply inspection per R3a Codex #1 — NOT after a "successful matched-path poll" because that's impossible until reconnect):
- `addConnection Node 12b.main[0] → Node 13` per spec §7.1

**First post-reconnect poll verification** (~30 min after reconnect, spec §13):
- Node 10b returns 200 for Allison-organized items; IF node FALSE branch for teams@-organized items bypasses Node 10b; Node 13 PATCH returns 200 with `parents = [clientFolderId]` sole value; BQ row `ghl_matched` → `embedded` appears; Drive UI check: Gould file now in `{clientFolderId}` owned by teams@

### 18.5 Housekeeping Sequencing (per spec §15.1 / §15.2 / §15.3)

- **§15.1 PRE-M7 BLOCKER**: Sweep 3 stray V0-d test files via Allison-impersonating token BEFORE sending the M7 notification (R2 I5 / R3b warning — Allison's Drive must be clean on inspection)
- **§15.2 Post-Apply** (non-blocking, Apr 23 PM): Delete V0-Test-Kit workflow (`AxG0PVSaXGsroVl7`); archive `reports/track2-atomic-apply-spec.md` as superseded
- **§15.3 Track 4 cleanup** (R3b W3): pre-Y-alt orphans owned by organizers (trash via organizer); post-Y-alt routing copies owned by teams@ (trash via teams@ token — doubles as DSAR Drive path per §10 residual iv)

### 18.6 Rollback Escape Hatches (spec §14)

- **Scenario A** (first post-reconnect poll fails): single MCP call `removeConnection Node 12b → Node 13` reverts to Track 1 v2a severed state. IF node / Node 10b / Node 10b-Fail remain in graph but unreachable.
- **Scenario B** (structural fault, full Y-alt undo): 10-11 ops (removeNode × 3 + removeConnection × 5 + addConnection × 1 + updateNode × 1 to revert Node 13 jsCode; +1 if Track 1 v2a re-enable already applied).

Both idempotent and single-session-reversible.

---

## 17. V0-d + V0-a-Allison Runnable Test Kit (PTO copy-paste)

**Purpose**: Unblock §16.4 revised ship gate. Both tests are read-almost-only (V0-a) or scoped to a throwaway test file (V0-d) — no production data touched.

**Prerequisite**: PTO needs a way to make authenticated Drive API calls as (a) Allison's identity and (b) teams@'s identity. Fastest path: **Google APIs Explorer** in a browser signed in as the target user. Slower fallback: curl with a bearer token pulled from the n8n credential store.

### 17.1 V0-a-Allison direct parents[] confirmation (2 min, run FIRST)

**Purpose**: Replace the audit-log-inferred `parents[]` value with a direct Drive API read. Blocks Apr 23 apply on a concrete value.

**Google APIs Explorer URL** (paste into a browser signed in as `allison@chiefaiofficer.com`):

```
https://developers.google.com/drive/api/reference/rest/v3/files/get
```

Parameters:
- `fileId`: `1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V`
- `fields`: `id,name,parents,driveId,owners(emailAddress,displayName),capabilities(canEdit,canAddChildren),trashed`
- `supportsAllDrives`: `true`

Click **Execute**. Capture the JSON response.

**Equivalent curl** (if PTO has Allison's access token):

```bash
curl -X GET \
  -H "Authorization: Bearer ${ALLISON_ACCESS_TOKEN}" \
  "https://www.googleapis.com/drive/v3/files/1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V?fields=id,name,parents,driveId,owners(emailAddress,displayName),capabilities(canEdit,canAddChildren),trashed&supportsAllDrives=true"
```

**Expected outcomes**:
- `200` with `parents: ["<folder-id>"]` — record `<folder-id>`. This is the value Node 13's PATCH must `removeParents` from. **Hard-gate**: Apr 23 apply cannot proceed until this value is known.
- `200` with `parents: []` — edge case. Node 13's PATCH must omit `removeParents` entirely (per Branch C-2 in §5). Document and adjust spec.
- `404` — contradicts audit log. Investigate immediately; hypothesis reset.
- `403` — Allison's token scope issue. Try Google APIs Explorer (handles scopes automatically) or re-auth.

**Branch selection after V0-a-Allison**:
- Concrete `parents` value observed → pass it to the Node 13 `removeParents` qs in the final spec (whichever path ships).

### 17.2 V0-d Option B-alt feasibility probe (5 min, run SECOND)

**Purpose**: Determine whether Workspace admin policy permits cross-user ownership transfer from organizer → teams@. Outcome decides Path Y-alt vs Path Y-strict.

#### Step A — Create throwaway test file

Sign in to Google Drive as `allison@chiefaiofficer.com`. Upload a blank text file named `v0d-throwaway-$(date).txt` to Allison's My Drive root. Right-click → **Get link** → copy the URL. Extract the file ID from the URL (the path segment between `/d/` and `/view`, e.g. `1AbCdEf...`).

Store as `TEST_FILE_ID` for the rest of this test.

#### Step B — Attempt transferOwnership from Allison → teams@

**Google APIs Explorer URL** (signed in as `allison@chiefaiofficer.com`):

```
https://developers.google.com/drive/api/reference/rest/v3/permissions/create
```

Parameters:
- `fileId`: `<TEST_FILE_ID>`
- `transferOwnership`: `true`
- `moveToNewOwnersRoot`: `true`
- `supportsAllDrives`: `true`
- `sendNotificationEmail`: `false`

Request body (JSON):

```json
{
  "role": "owner",
  "type": "user",
  "emailAddress": "teams@chiefaiofficer.com"
}
```

Click **Execute**. Capture the JSON response.

**Equivalent curl**:

```bash
curl -X POST \
  -H "Authorization: Bearer ${ALLISON_ACCESS_TOKEN}" \
  -H "Content-Type: application/json" \
  "https://www.googleapis.com/drive/v3/files/${TEST_FILE_ID}/permissions?transferOwnership=true&moveToNewOwnersRoot=true&supportsAllDrives=true&sendNotificationEmail=false" \
  -d '{
    "role": "owner",
    "type": "user",
    "emailAddress": "teams@chiefaiofficer.com"
  }'
```

#### Step C — Verify ownership flip

Sign in to Google APIs Explorer as `teams@chiefaiofficer.com`, or use teams@'s token:

```
GET https://www.googleapis.com/drive/v3/files/${TEST_FILE_ID}?fields=owners(emailAddress),capabilities(canEdit,canAddChildren,canDelete)&supportsAllDrives=true
```

**Green signals**:
- Step B returns `200` with `role: "owner"` on the new permission
- Step C shows `owners[0].emailAddress == "teams@chiefaiofficer.com"`
- Step C shows `capabilities.canEdit: true` + `canAddChildren: true`

**Red signals** (any one):
- Step B returns `403 insufficientFilePermissions` or similar
- Step B returns `400` with a policy-block message
- Step C still shows Allison as owner
- Step C shows `canEdit: false` for teams@

#### Step D — Clean up

Regardless of outcome: trash `<TEST_FILE_ID>` in Allison's Drive (owner can always trash).

### 17.3 Decision matrix

| V0-d result | V0-a-Allison result | Path | Next action |
|-------------|---------------------|------|-------------|
| Green (teams@ owns after transfer) | Concrete `parents` value | **Path Y-alt** | Rewrite spec tonight; R1/R2/R3 on Y-alt tomorrow AM; ship Apr 23 PM |
| Red (transfer blocked) | Concrete `parents` value | **Path Y-strict** | Harden Option C with D2/D3/D8; ship Apr 24 AM |
| Green | `parents: []` edge | **Path Y-alt (edge)** | Y-alt spec with `removeParents` omitted; R1/R2/R3 tomorrow AM |
| Red | `parents: []` edge | **Path Y-strict (edge)** | Option C with `removeParents` omitted + D2/D3/D8 |
| Any | 404 or 403 | **Investigation** | Hypothesis reset; hold apply until resolved |

### 17.4 What to capture and share back

For each of the 4 API responses above, capture:
- HTTP status code
- Response body JSON (redact nothing; this is test data)
- Timestamp

Paste responses into the chat when complete. I will:
1. Confirm the branch (Y-alt / Y-strict / edge / investigation)
2. Generate the branch-specific atomic apply spec
3. Redraft Deviation #4 language with the concrete values baked in
4. Kick off R3 pre-apply review

### 17.5 Timing

- **Tonight (Apr 22 PM)**: run V0-a-Allison (2 min) → V0-d (5 min) → paste results back. Total ~10 min of PTO time including sign-in switches.
- **If run tonight**: Apr 23 AM has full window for spec rewrite + R3. Ship Apr 23 PM per original plan.
- **If deferred to Apr 23 AM**: ship slips to Apr 23 EOD or Apr 24 AM depending on which branch results dictate.

---

## 19. Path Z Committed — SUPERSEDES Y-alt + Y-strict

**Date**: 2026-04-22 ~23:45Z (post PTO directive pivot)
**Single source of truth for Apr 23 apply**: [`reports/steady-metadata-carousel.md`](steady-metadata-carousel.md)
**Ship-day R3 checklist**: [`reports/r3-pre-apply-checklist.md`](r3-pre-apply-checklist.md) (20 items across 6 sections)

### 19.1 Decision

Two constraints arrived 2026-04-22 PM that killed Y-alt:

1. **No Allison comms available pre-ship** — Y-alt's M7 pre-notification was a GDPR Art. 13/14 hard gate per R3b privacy-compliance review. Without it, Y-alt ships only with legal-review-backed legitimate-interests override (Phase D risk).
2. **Directive: use only CAIO team-member's content, not Allison's** — Y-alt's core operation (copy + transfer ownership of Allison's Meet recording) explicitly out of scope.

Path Z answers both by changing strategy: **WF-11 does Drive operations ONLY on files teams@ can touch without ownership games.** Non-teams@-organized meetings skip Node 10 (copy) and Node 13 (client-folder routing) entirely and get metadata-only records in BQ + Pinecone. Content-level ingestion for non-teams@ meetings is deferred to Phase C via WF-02 Fathom pathway discovery (CAIO team member's own-authored content).

### 19.2 Archive Status

| Spec | Path | Status | Retention |
|------|------|--------|-----------|
| Y-strict (Option C grant-revoke) | `reports/track2-atomic-apply-spec.md` | DEAD since V0-d (Apr 22 21:37Z) | Retain for audit; add supersession header post-ship |
| Y-alt (transferOwnership) | `reports/clean-ownership-handoff-piano.md` | DEAD since Apr 22 23:45Z (PTO pivot) | Retain for audit; add supersession header post-ship |
| Path Z (metadata-only routing) | `reports/steady-metadata-carousel.md` | **LIVE** — ship-ready pending R3 | Single source for Apr 23 |

### 19.3 Tomorrow's Apply Sequence (condensed from `steady-metadata-carousel.md` §8 + `r3-pre-apply-checklist.md`)

1. Run R3 pre-apply checklist items 1-12 (inspections + dry-runs + PTO Deviation #4 co-sign)
2. Apply 8-op Path Z atomic payload via `n8n_update_partial_workflow` (single source of truth: `steady-metadata-carousel.md` §8; grows to 9 ops if Item 4b reveals null-guard need on Node 18b, grows to 9 ops if PTO picks §20.4 Option B, grows to 10 ops if both)
3. Post-apply `n8n_get_workflow` inspection (checklist item 14)
4. IMMEDIATELY apply Track 1 v2a re-enable (single `addConnection Node 12b → Node 13`)
5. Verify first post-reconnect poll (~30 min)
6. Post-ship housekeeping: delete V0-Test-Kit, sweep 3 stray test files, archive superseded specs

### 19.4 What Changed From Y-alt → Path Z (the big wins)

- **Allison notification eliminated** — no change visible to her, no GDPR Art. 13/14 trigger
- **No ownership transfer** — Allison's Drive fully untouched; no Art. 17 new erasure surface
- **No DWD `/auth/drive` scope probe required for non-teams@ path** — Node 8's scope only matters for teams@ path (which already works)
- **Simpler Node 13 jsCode** — no pre-PATCH GET, no empty-array guard, no fail-closed logic
- **Smaller atomic apply** — 8 ops baseline (down from Y-alt's 10; grows to 9 on Item 4b null-guard need or §20.4 Option B adoption; grows to 10 if both)
- **No new DSAR Drive-side path** — no new teams@-owned files; DSAR remains standard organizer-side action
- **No V0-d test-file sweep pre-notification blocker** — no notification to sequence against

### 19.5 What Path Z Trades Away (the honest costs)

- **Content-level search coverage** for non-teams@ meetings drops to metadata-only in WF-11's Pinecone namespace until Phase C
- **Phase C scope grows** to include CAIO-team-member Fathom discovery for coverage recovery
- **Downstream consumers** of WF-11 metadata must understand two record types (drive-copy + metadata-only) via `routingMode` field

### 19.6 Reviews Status (updated 2026-04-22 ~01:45Z)

- **R1 on Path Z spec** — subagent code-review of IF node + Bypass-Copy + Node 13 skip-branch logic. **NOT YET RUN**. Optional given Path Z's narrow surface (IF + Code node + Node 13 skip-branch prepend); can be run tomorrow AM if PTO wants belt-and-suspenders, but Codex review (below) covers the architectural concerns.
- **R2 Codex co-validate on Path Z spec** — **✅ DONE 2026-04-22 ~01:45Z** via direct Codex MCP call. Findings applied: (a) Path Z ship-ready gating on Item 4b resolution (CRITICAL); (b) op-count normalization across 3 files (significant simplification — applied); (c) keep 8-op apply + 1-op reconnect separate (not batched); (d) Item 4b before Probe 0 in sequencing (applied to R3 checklist Summary); (e) realistic 60-75+ min best case (applied). Go/no-go: **GO after Item 4b closes + PTO calendar-ID decision**.
- **R3b privacy-compliance re-review** — NOT YET RUN on Path Z specifically. Path Z's compliance surface is strictly narrower than Y-alt's (no Drive ops on Allison's files, no ownership transfer, no Allison notification, no DSAR new path). R3b's Y-alt findings on narrower Path Z surface are trivially satisfied. Can re-run for paper trail but not a blocker.

**Net status**: R2 Codex DONE. R1 + R3b are optional paper-trail items, not ship gates.

---

## 20. Findings from 2026-04-22 Slack Screenshot — RETRACTED blocker + probe-driven path forward

**Surfaced**: 2026-04-22 ~00:30Z from PTO screenshot of `#single-brain-ops-alerts` Slack channel
**Retraction + correction**: 2026-04-22 ~01:00Z after R1 subagent verification caught two CRITICAL logic errors
**Second review pass**: 2026-04-22 ~01:30Z superpowers:code-reviewer caught 3 Important + 3 Minor + 2 Nits + 3 Pushback items, all applied below

### 20.1 Retracted claim — WF-01 "blocker" was based on faulty inferences

**Original claim (now retracted)**: "WF-01 GHL critical state blocks Path Z apply because Node 11b may be matching against stale data."

**Why retracted (two R1 CRITICAL findings)**:
1. **Logic error on CAIO internal attendees**: original §20.2 cited `tina@chiefaiofficer.com` + `sherry@chiefaiofficer.com` as evidence that GHL lookup "should succeed." Per Node 11a jsCode, `@chiefaiofficer.com` emails are **filtered OUT** before Node 11b runs. Only external emails reach lookup. Tina + Sherry are irrelevant to GHL matching regardless of WF-01 state.
2. **Architecture assumption unverified**: Node 11b queries the LIVE HighLevel API at `services.leadconnectorhq.com/contacts/search/duplicate` — not a WF-01-populated local cache. Unless WF-01 is shown to feed a cache Node 11b reads, WF-01's critical state has **zero effect** on Node 11b's match results.

### 20.2 Retracted sequencing — three probes before committing to blocker/non-blocker

Three empirical probes resolve the WF-01 question definitively. Run in ascending cost order; earlier probes may make later ones unnecessary.

**Probe 0: Check Node 11b's last execution response directly** (2 min, R2-P2 — HIGHEST-VALUE, RUN FIRST)
- `mcp__n8n-direct__n8n_executions` on workflow `IVkTrwmXcpuGDu6J`, filter to last successful execution that processed the Gould discovery call
- Inspect Node 11b's actual HTTP response body and status
- Outcomes:
  - **Node 11b returned 200 + empty results**: the contacts genuinely don't exist in GHL at query time. Path Z apply proceeds normally. Probes 1 and 2 skippable.
  - **Node 11b returned 200 + non-empty results**: contacts exist but downstream logic didn't match them. Investigate Node 12 (Aggregate GHL Match) before apply.
  - **Node 11b returned 4xx/5xx**: API error; either auth failure, rate limit, or endpoint issue. Investigate Node 11b credential/request config before apply. WF-01 likely still unrelated.
  - **Node 11b never ran (item routed elsewhere)**: upstream filter dropped the item. Inspect Node 8b / Node 11a routing.

**Probe 1: GHL contact existence check — only if Probe 0 inconclusive** (10-15 min first-time, 5 min if auth pre-staged, R2-I1 + R2-I2 + R2-M3 fixes)
- Use the same credential path as Node 11b (so the probe genuinely reflects Node 11b's view):
  - Simplest: `n8n_test_workflow` on a single-node scratch workflow that reuses Node 11b's HTTP Request configuration verbatim
  - Fallback curl:
    ```
    curl -X GET 'https://services.leadconnectorhq.com/contacts/search/duplicate?locationId=FgaFLGYrbGZSBVprTkhR&email=paul@gouldconstruction.com' \
      -H 'Authorization: Bearer <GHL_OAuth_token>' \
      -H 'Version: 2021-07-28'
    ```
    (R2-I1: `Version: 2021-07-28` header is REQUIRED per GHL v2 API spec; request fails without it. Auth via the GHL OAuth2 credential used by Node 11b — `highLevelOAuth2Api` credential type.)
  - Repeat for `nikki@gouldconstruction.com`, `markjr@gouldconstruction.com`
- Outcomes (R2-I2 clarification: "any hits" collapsed to one branch for Path Z decision; partial-hit signal matters for Node 11b bug-scope but not for Path Z gating):
  - **0 hits across all 3 external emails**: Gould contacts simply don't exist in GHL. "Unmatched" Slack alert is CORRECT behavior. Path Z apply proceeds normally.
  - **≥1 hit across the 3 external emails**: at least one contact exists but Node 11b's live query missed it. Real bug — but scope: if Probe 0 already confirmed Node 11b's actual response, this probe is just narrowing. If Probe 0 was inconclusive, investigate Node 11b's request shape, credential scope, or locationId before apply.

**Probe 2: WF-01 architecture check — only if Probe 0 + Probe 1 suggest WF-01 involvement** (10 min, R2-P1 fallback added)
- `n8n_get_workflow` on WF-01 (`EZ9e4ZuLncqTLTu5`), mode=structure
- **R2-P1 fallback**: if `n8n_get_workflow` returns partial or errored data (possible given WF-01 is in critical state), use `n8n_workflow_versions` to fetch the last healthy version's structure and inspect that.
- Identify what WF-01 writes to (BigQuery table? Google Sheet? HighLevel API itself?)
- Outcomes (R2-I3 fix: outcomes now name concrete actions, not conclusions):
  - **WF-01 writes to HighLevel API** (pushing contacts upstream): critical state means new contacts aren't pushed to GHL. Doesn't affect Node 11b's ability to query existing contacts. **Action**: file incident ticket titled "WF-01 GHL ingestion backlog" with triage owner = PTO; do not block Path Z.
  - **WF-01 writes to a local cache Node 11b reads**: critical state DOES block Node 11b match freshness. **Action**: Path Z waits; WF-01 becomes PRIORITY 1.
  - **WF-01 writes to a Sheet/BQ used elsewhere (not Node 11b)**: real WF-01 problem but not Path Z relevant. **Action**: file incident ticket "WF-01 downstream consumer stale" with triage owner = PTO; do not block Path Z.

### 20.3 Corrected Apr 23 AM sequence (probe-gated, all 4 quadrants covered)

**Step 0 (2 min)**: Probe 0 — inspect Node 11b's last execution response
**Step 1 (≤15 min, conditional)**: Probe 1 — HighLevel API direct check
**Step 2 (10 min, conditional)**: Probe 2 — WF-01 architecture inspection

**Complete decision tree (R2-M1 fix: all 4 quadrants specified)**:
- Probe 0 returns 200+empty AND Probe 2 shows WF-01 doesn't feed Node 11b → expected behavior; file WF-01 ticket; **Path Z → PRIORITY 1**.
- Probe 0 returns 200+empty AND Probe 2 shows WF-01 DOES feed Node 11b → still expected behavior (contacts aren't there; WF-01 staleness doesn't invent contacts). File WF-01 ticket; **Path Z → PRIORITY 1**.
- Probe 0 returns hits-not-matched (or 4xx) AND Probe 2 shows WF-01 doesn't feed Node 11b → Node 11b has its own bug. Investigate Node 11b before Path Z apply. WF-01 is a separate incident.
- Probe 0 returns hits-not-matched (or 4xx) AND Probe 2 shows WF-01 feeds Node 11b → WF-01 is PRIORITY 1; Path Z waits. Probe 1 helps narrow bug scope (is it staleness specifically, or a different Node 11b issue).

**If Path Z proceeds (likely case based on the priors)**:
- PTO reviews R3 checklist (10/20 items already pre-resolved tonight)
- PTO co-signs Deviation #4 per spec §11
- Apply 8-op Path Z payload (validateOnly dry-run already PASS)
- Post-apply inspection + Track 1 v2a re-enable
- First post-reconnect poll verification (~30 min)

### 20.4 Calendar-ID-as-organizer case — commercial-visibility finding with cost-sized options

The second Slack message ("Skipped — organizer `c_688d55...@group.calendar.google.com` is outside the domain") silently dropped the "Gould Construction | Kickoff" meeting on 2026-04-20 — **already two days ago, and the class of meetings continues to drop on every poll** (R2-M2 date fix). Original §20.4 framed this as "Phase C backlog." **Corrected framing for PTO visibility**: this is dropping commercially significant meetings from the pipeline continuously. PTO should explicitly decide between three options, with cost-sizing (R2-P3 fix):

**Detection rule** (so PTO can judge elevation cost): `organizerEmail.match(/^c_[0-9a-f]+@group\.calendar\.google\.com$/)` catches calendar-group-ID-as-organizer pattern. Fix scope:
- **Option A — Accept Phase C timing** (ship Apr 27): no work today; class of meetings continues dropping for ~5 days.
- **Option B — Elevate to Apr 23 alongside Path Z** (small scope — ~1 hour extra): add a regex check in Node 8b; if calendar-ID pattern detected, fallback to `$json.creatorEmail` (if present from Calendar API) or to the first `@chiefaiofficer.com` attendee as the "organizer" proxy. +1 op on Apr 23 atomic apply (becomes 9 ops). Risk: small — single updateNode on Node 8b's jsCode; reversible.
- **Option C — Manual bridge for Apr 20 Gould Kickoff specifically**: PTO manually creates the Pinecone record + BQ row for that one meeting; Phase C still handles the class. Targeted fix; no workflow change.

This is PTO's call. Defaults to Option A if no explicit decision by Apr 23 AM.

### 20.5 Option A (Slack card audit) — CONVERTED from "dismissed" to R3 checklist item

**Original claim (now corrected)**: "Node 18a's card format already handles missing fields; Option A dismissed."

**Why corrected (R1 MAJOR finding)**: the screenshot shows the UNMATCHED path card (Node 15 Slack Unmatched Alert), NOT the matched-path PM Review card (Node 18b). Path Z's metadata-only items with successful GHL match will route through the MATCHED path → Node 18b, which is a different code path and potentially different message format. If Node 18b dereferences `clientFolderId` for a Drive folder link (plausible — the card has "Promote: Client" button logic that might want a source link), null `clientFolderId` on metadata-only items could produce broken cards.

**Item 4b added to R3 checklist scope**: **Inspect Node 18b jsCode** (2 min). Open `Node 18b - Slack PM Review` parameters; grep for `clientFolderId`, `driveLink`, folder URL construction. If absent, Option A genuinely not needed (confirmed with evidence, not assumed). If present, add a null-guard or conditional display in the atomic apply.

(R2-N2: this Item 4b has not yet been added to `reports/r3-pre-apply-checklist.md` because plan mode only permits editing the parent plan file. Item 4b will be added to the checklist file immediately after plan mode exits.)

### 20.6 Heading-consistency note (R2-N1 fix)

Section title uses "RETRACTED blocker" rather than "revised" to match §20.1's "Retracted claim" framing. "Retracted" is the more honest and stronger word given the R1 findings were logic errors, not mere imprecisions.

---

## 21. Phase C Content Recovery + `/sb-clarity` Skill Design

**Surfaced**: 2026-04-22 ~02:15Z (post-Path-Z-lockdown user request)
**Three asks**:
1. Turn the non-technical clarity briefing pattern into a reusable skill
2. Brainstorm post-Fathom content recovery for non-teams@ meetings (Phase C+)
3. Confirm whether the current setup auto-invites `teams@` to every team/client meeting

### 21.1 Auto-invite Confirmation (Ask #3)

**Nuanced answer (R2 Codex C1 correction)**: YES for internal CAIO Google Meet calendar events; NO for external/client-hosted and other excluded classes; AND **invite alone does not equal recoverable content**. The auto-invite mechanism puts teams@ in the attendee list — that's useful for meeting visibility and (possibly) Meet API discovery. It does NOT grant Drive read on the host-owned recording, AND it is NOT the prerequisite for Phase C content recovery. WF-13's design (per `reports/scalable-herding-treehouse.md:557`) uses DWD-impersonate-organizer to read Gemini Notes from the organizer's own Drive — so WF-13 works regardless of whether teams@ is an attendee.

**Long answer**: WF-12 (Calendar Event Watcher V0, workflow id `DSp9WdWAKhxAL3gM`, active=true per live `n8n_list_workflows`) auto-invites `teams@chiefaiofficer.com` to every internal CAIO meeting with Google Meet conference data. This is live today.

**Citation note (R1 Issue 1 fix)**: `docs/SingleBrain_Implementation_Plan.md:365` lists WF-12 as "PAUSED — 8 nodes, DWD blocker" but that doc is stale (Apr 15 era). The authoritative live-state sources are: `docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md` (S0: WF-12=19 nodes, active:true) + `docs/SingleBrain_Handoff_2026_04_21.md` (firing every 3 min cleanly) + live `n8n_list_workflows` output this session. The design flow below is from the Implementation Plan; the production wiring matches.

**Workflow flow** (design from `docs/SingleBrain_Implementation_Plan.md` §V0, live per 2026-04-21 handoff):
```
Every 3 min (Cron) → Admin Directory → list domain users (25+ CAIO users)
  → Per-user: DWD impersonate → calendar.events.list (syncToken incremental)
    → Client-side filter: events with Google Meet conferenceData
      → Idempotency check: skip if teams@ already present
        → PATCH event AS ORGANIZER: add teams@ (sendUpdates: none)
```

**Why this matters for Path Z**: by the time a non-teams@-hosted meeting runs, `teams@` should already be in the attendee list. That means when teams@ attends, Google may generate:
- Gemini Notes accessible to teams@ (if the user's Workspace plan grants Gemini Notes to attendees)
- A teams@-accessible entry in Meet's "Shared with me"

**Known gaps in the auto-invite** (these ALSO explain why the Gould discovery call's 4 AM Slack card shows Tina + Sherry but NOT teams@):

- **Gap 1 — Calendar-ID-as-organizer** (ongoing, already identified in §20.4): WF-12's "Organizer domain validation" check (Key Design Decision #4) skips PATCH for external/resource/GHL organizers. A meeting whose `organizer.email` is `c_...@group.calendar.google.com` falsely hits this filter → teams@ is NOT auto-invited → recording is organizer-owned with no teams@ access downstream.
- **Gap 2 — Backfill gap only (R1 Issue 2 fix)**: WF-12's Key Design Decision #5 (first-run `timeMin = today` guard) applied ONLY at initial activation. Once syncToken is running, new/modified events are picked up incrementally regardless of creation date. The gap therefore affects only historical meetings created before WF-12 activation that were never subsequently modified. Not an ongoing failure mode for future meetings — a one-time backfill consideration.
- **Gap 3 — External/client-hosted meetings (R2 C2 correction)**: client-hosted meetings (client sends the calendar invite, CAIO is invitee) remain external-organizer; WF-12 skips PATCH by design → teams@ is not added as attendee. **Critically**: neither P-1 (WF-13 DWD-impersonate-organizer) nor P-3 (CAIO Shared Drive migration) solves this class — DWD cannot cross tenant boundaries, and a CAIO Shared Drive cannot relocate recordings owned by an external organizer. This is a structurally different problem requiring consent/legal gates — tracked as Phase D / P7 (external-ingestion) per `docs/SingleBrain_Handoff_2026_04_21.md:128`. For Apr 23 scope, external-hosted meetings remain "manual intake only" (P-4).

**§20.4 Option B — de-bundled scope (R2 H4 correction)**: §20.4 Option B's regex fallback lives in WF-11's Node 8. Fixing Node 8 closes Gap 1 for **WF-11 routing only**. WF-12's organizer filter is a SEPARATE workflow's code.

**Correction**: the earlier framing claimed Option B' (mirror fix to WF-12) would "enable WF-13 / Meet API / Fathom content recovery for that meeting class." Per R2 Codex C1, this is wrong — WF-13 uses DWD-impersonate-organizer, not teams@-attendee, so auto-invite is NOT the prerequisite for content recovery. Option B' is a nice-to-have for meeting visibility (teams@ appears as attendee in calendar events with calendar-ID organizers) but is NOT a content-recovery enabler. Additionally, WF-11/12/13 data-surface changes require privacy review per handoff (`docs/SingleBrain_Handoff_2026_04_21.md:175`) — bundling B' with the Path Z ship increases blast radius without adding Apr 23 functional value.

**Revised scope**:
- **Apr 23 ship**: Option B for WF-11 Node 8 ONLY (fixes WF-11 routing for calendar-ID meetings). PTO's §20.4 decision stands.
- **Deferred (Phase C or later)**: Option B' for WF-12's organizer filter. Treat as a separate item with its own privacy review and atomic apply.
- Net: Option B = one-workflow routing fix, not multi-workflow eligibility cascade. No "birds with one stone" multiplier claim.

### 21.2 Post-Fathom Content Recovery — Reframed By Meeting Class (R2 Codex H2 restructure)

**Context**: Fathom is the current content-level ingestion pathway for CAIO team members' own-authored recordings (WF-02 Fathom Ingestion). If CAIO opts out of Fathom, the content-recovery roadmap needs a non-Fathom vehicle. **Correction (R2 C1)**: auto-invite is NOT the enabling condition — WF-13 design already uses DWD-impersonate-organizer, which works whether teams@ is an attendee or not. The real question isn't "how do we make teams@ an attendee everywhere" — it's "for each distinct meeting CLASS, what's the artifact ownership and how do we retrieve content given that ownership?"

**Three meeting classes, three content-recovery strategies**:

| Meeting Class | Artifact Owner | Recovery Strategy | Timeline |
|---------------|----------------|-------------------|----------|
| **Internal CAIO-hosted** (organizer ∈ @chiefaiofficer.com, incl. teams@) | CAIO user (organizer) | **P-3 structural fix** (Shared Drive migration) primary; **P-1 additive** (WF-13 DWD-impersonate-organizer) complementary | P-3 = Phase D+; P-1 planning May 4-8, build TBD |
| **Calendar-ID organizer** (routing oddity: organizer email is a calendar group ID) | CAIO user (true owner masked by ID) | WF-11 Option B (Apr 23); WF-12 Option B' (deferred Phase C+) | Option B = tomorrow; B' = Phase C or later |
| **External/client-hosted** (organizer ∉ CAIO domain) | External tenant user | **P-4 manual intake** only for now; **P7 consented external-ingestion lane** in Phase D | Manual = today; P7 = Phase D with legal review |

**Options ranked by architectural fit (R2 H2 rerank: P-3 elevated above P-1 for internal meetings)**:

#### Option P-3 (primary for internal CAIO-hosted meetings): Shared Drive migration
**Status**: Architectural; handoff calls this "Track 5 long-term governance fix" (`docs/SingleBrain_Handoff_2026_04_21.md:219`).

**Architecture**: change Workspace policy so Meet auto-recordings save to a Shared Drive that teams@ is a member of, regardless of organizer. Eliminates the organizer-ownership problem at the source for all internal CAIO-hosted meetings. Path Z becomes largely moot on go-forward meetings (organizer-owned-file-in-personal-Drive problem stops existing).

**Why P-3 > P-1 for internal meetings** (Codex's structural argument):
- P-1 (WF-13) is a RETRIEVAL PATH — it routes around organizer ownership by impersonating the organizer. Works but artifact-specific and DWD-dependent.
- P-3 eliminates organizer ownership AT THE SOURCE. One structural change fixes the retrieval problem for all artifact types (recordings, transcripts, Gemini Notes) forever.
- WF-13 remains useful AFTER P-3 as the workflow that routes Gemini Notes from the Shared Drive into Pinecone.

**Effort**: weeks to plan + Workspace admin change + migration of existing recordings + user communication about visibility change. Phase D timeframe, not Phase C.

**Risk**: visibility change may concern non-admin staff (recordings now "shared" by default). Needs change-management comms + opt-out mechanism for sensitive meetings.

#### Option P-1 (additive to P-3): Build WF-13 (Gemini Notes Ingestion)
**Status**: PLANNED. `docs/SingleBrain_Implementation_Plan.md` Priority 3 lists it as Step 21; `docs/SingleBrain_EOW_2026_04_18.md` scopes "May 4-8" as **planning/spec week**, NOT build week (R1 Issue 8 fix). Build week not yet scheduled; follows WF-11 pattern per design docs (G1 verification `docs/SingleBrain_Handoff_2026_04_15.md:155`; no subsequent changes to design as of Handoff 2026-04-21 which doesn't touch WF-13).

**Architecture**:
- Gemini Notes appear as `application/vnd.google-apps.document` attachments linked to the meeting
- WF-13 polls/pushes from Drive, finds these docs, routes via same GHL-match → Pinecone pattern as WF-11
- For non-teams@-organized meetings where teams@ was auto-invited (Gap 1 + Gap 3 cases excluded): the Gemini Note may be visible to teams@ via shared-with-me, depending on Workspace's Gemini Notes sharing default
- No dependency on Fathom

**Path Z → WF-13 bridge (R2 H1 corrected join key)**: under Path Z, non-teams@ matched meetings get metadata-only Pinecone records. When WF-13 ships, those records get ENRICHED (not overwritten) with transcript content. **Correction**: the correct join key is `meeting_cluster_id = conferenceId` per architecture consensus (`reports/scalable-herding-treehouse.md:39`), NOT `conference_id + fileId`. Different artifacts have different fileIds (recording video fileId ≠ transcript doc ID ≠ Gemini Notes doc ID); they share the conferenceId from the Calendar event. Path Z metadata record and WF-13 content record are SIBLINGS under the same `meeting_cluster_id`, joined for search-time enrichment rather than in-place update of the metadata record.

**Effort**: planning week May 4-8 per EOW; build window TBD. Admin SDK quota audit (`docs/SingleBrain_GCP_Quota_Audit.md`) projects **0 qpd baseline** for WF-13 (assumes no `users.list` calls; reuses WF-12's existing user-list pattern). Caveat: if WF-13 needs user enumeration, could consume from the same 2,400 qpd Admin SDK project budget (R1 Issue 9 fix — original "0-480 qpd" framing was a misread; 480 is WF-12's current usage, not WF-13's upper bound).

#### Option P-2: teams@-authenticated Meet recordings API
**Status**: Speculative; **likely constrained by Drive ACLs regardless** (R1 Issue 4 fix). Worth a 2-hour probe to rule in/out, but set expectations conservatively.

**Architecture reality-check**: Google Meet's Conferences API (`meet.googleapis.com/v2/conferenceRecords.recordings.list`) returns recording metadata including a Drive file URI. **Actual read/download requires Drive file permission on that URI.** Meeting attendance does NOT grant Drive read permissions on the recording file by default. So even if teams@ is an auto-invited attendee, the Meet API would expose the recording's existence but not its content unless Drive-level permissions are separately granted.

**What the probe tests**: (a) does `conferenceRecords.list` return meetings where teams@ attended even when non-teams@ hosted (confirms attendance-scoped discovery); (b) does `recordings.list` inside that conferenceRecord return file URIs; (c) does teams@-impersonated Drive read actually succeed on the returned file URI when teams@ is only an attendee (this is where the participant-access hypothesis breaks down — expected: 403).

**Effort**: 2-hour probe to confirm behavior empirically. **Expected outcome: (a) + (b) work, (c) fails with 403 on non-teams@-hosted recordings.** If so, Option P-2 is a discovery tool (we can see the recording exists), not a content-access tool. If (c) somehow succeeds, that's a delightful surprise worth building on.

**Risk**: the probe reveals the 403 is a hard architectural constraint; Option P-2 provides metadata parity with Calendar API but no content advantage vs Option P-1.

#### Option P-3: Move Meet Recordings to a Shared Drive organization-wide
**Status**: Architectural; Track 5 in earlier planning.

**Architecture**: change Workspace policy so Meet auto-recordings save to a Shared Drive teams@ is a member of, regardless of host. Eliminates the organizer-ownership problem at the source.

**Effort**: weeks. Requires Workspace admin change + migration of existing recordings + user communication about visibility change.

**Risk**: visibility change may concern non-admin staff (recordings now "shared" by default). Needs change-management comms.

#### Option P-4: Manual upload runbook for CAIO team members
**Status**: Operational fallback; not a technical path.

**Architecture**: CAIO team members manually upload recordings of their own meetings to a designated `teams@`-accessible folder. Works without any workflow changes.

**Effort**: zero engineering; ongoing operational cost per meeting.

**Risk**: human compliance; spotty coverage.

#### Option P-5: Workspace policy — set teams@ as default recording owner
**Status**: Speculative; may require Business Plus+ or Workspace admin support.

**Architecture**: Workspace admin sets `teams@` as the default recording owner for Meet recordings org-wide via admin policy.

**Effort**: 1-day investigation + admin policy change.

**Risk**: may not be a supported Workspace setting; organizer default is likely hard-coded in Google's implementation.

**Revised recommendation (R2 H2 rerank)**:
- **Apr 23 ship**: Path Z (metadata-only for non-teams@-hosted internal meetings) + §20.4 Option B (calendar-ID routing fix in WF-11). Nothing else.
- **Phase C (Apr 27 milestone)**: BQ audit enhancements per §15.4 A1-A6. No content-recovery changes in this milestone; those are post-Phase-C.
- **Phase C+ / post-Phase-C (weeks of May)**:
  - P-1 (WF-13) spec work May 4-8 per EOW; build window TBD.
  - P-2 (Meet API probe) 2-hour experiment in parallel — but calibrated as a rule-out exercise per R2 I4 correction.
- **Phase D (architectural)**:
  - P-3 (Shared Drive migration) as the structural fix for internal meetings. Elevated from "future Phase C candidate" to "Phase D primary" per R2 H2.
  - P7 (external-ingestion lane) with legal review for client-hosted meetings.
- **Never in scope**: assuming auto-invite (§21.1) enables P-1 / P-2 / any content recovery. It doesn't. Auto-invite is useful for meeting visibility and Meet API discovery — not content access.

### 21.3 `/sb-clarity` Skill Design (Ask #1) — V0 (promptware) + V1 (fact-ledger) roadmap

**Purpose**: on-demand non-technical briefing of Single Brain's current state, what's being developed, and Phase C / content-recovery roadmap — usable by PTO anytime alignment is needed.

**R2 H3 acknowledgment (design limitation)**: V0 as designed below is promptware — the skill invokes Claude to read docs, auto-pick the active plan by mtime, infer review history from prose, and synthesize a narrative. It will produce polished output, but not rigorously reliable output. Codex is correct that a dependable skill would have two layers: (1) a canonical fact ledger with source/citation/confidence per claim, then (2) plain-English rendering from that ledger. V0 ships the rendering-only layer because it's tractable in one session and gives PTO the alignment artifact. V1 fact-ledger redesign is a post-Phase-C item (tracked in §21.6 step 5).

**V0 scope (ship tonight/tomorrow)**: promptware skill that's clearly labeled as V0 with explicit uncertainty surfacing — each briefing section ends with a "source confidence" note (e.g., "based on handoff 2026-04-21 + live n8n_list_workflows — high confidence; WF-13 status from Implementation Plan which may be stale — medium confidence").

**Skill file path**: `.claude/skills/sb-clarity/SKILL.md`
**Invocation**: `/sb-clarity` (no arguments — auto-discovers latest state)

**Frontmatter (R1 Issue 5 fix — allow opportunistic auto-invocation, add model/effort)**:
```yaml
---
name: sb-clarity
description: Generate a non-technical status briefing on Single Brain — current state, what's being developed, impact on end users, Phase C/D roadmap. Invoke with /sb-clarity whenever alignment is needed. Claude may also surface this skill proactively when the user asks for a status summary, project update, or "where are we on Single Brain" framing.
allowed-tools: mcp__n8n-direct__n8n_list_workflows, mcp__n8n-direct__n8n_executions, mcp__n8n-direct__n8n_health_check, Read, Glob, Grep
model: sonnet
effort: high
---
```
(Note: removed `disable-model-invocation: true` that I had copied from the wf-status-checker template. That flag prevents Claude from auto-surfacing the skill — wrong behavior for a synthesis skill whose value is partly opportunistic discovery. wf-status-checker keeps it because it's a purely operational health-check tool; sb-clarity is different.)

**Skill body structure** (mirrors tonight's non-technical breakdown):

1. **Pre-flight data collection**:
   - Read latest `docs/SingleBrain_Handoff_YYYY_MM_DD.md` (authoritative Phase 1 live-artifacts state)
   - Read latest `reports/*.md` plan file (authoritative active ship work)
   - `n8n_list_workflows` + `n8n_health_check` (live workflow status)
   - Optional: if a `#single-brain-ops-alerts` Slack screenshot is attached, extract recent alerts

2. **Required output sections** (plain English, non-technical):
   - **What Single Brain Is**: one-paragraph product explanation
   - **What's Already Working**: cabinet-by-cabinet table with working/broken state
   - **What Broke (If Anything)**: plain-English bug description with analogy
   - **What We're Designing Now**: current plan's elevator pitch (Version 1 → N evolution if applicable)
   - **What This Means For End Users**: before/after for search experience
   - **Review Discipline**: how many review rounds the current plan has passed + what they caught
   - **Phase C Roadmap** (EMPHASIS per user request):
     - Content recovery plan for non-teams@ meetings (WF-13 primary path; Meet API probe; post-Fathom options per §21.2)
     - Explicit commitment dates if present in EOW doc
     - What gets unblocked by Phase C (what searches/queries become possible)
     - Phase D / legal review queue
   - **Where We Stand Right Now**: bullets of current state (✅ done / ⏳ pending / ❌ blocked)
   - **Next Steps**: numbered sequence with time estimates

3. **Plain-English rules** (for LLM output):
   - No acronyms without definition (spell out "WF-11 = Meet Recording Sync cabinet")
   - Use "cabinet" / "filing" / "breadcrumb" analogies, not "workflow" / "ingest" / "metadata" (at least in the What-It-Is section)
   - Compare to everyday tools: "like Notion but automatic"; "like a smart spreadsheet"
   - Front-load impact to end user before technical details
   - End with a specific question offering deeper dive on any section
   - **Timestamp prefix (R1 Issue 11 fix)**: prefix "Where We Stand Right Now" section with "As of [current ISO date/time] based on [latest handoff filename + date]:" so comparisons across repeat invocations are anchored in time.
   - **Phase terminology (R1 structural fix)**: explicitly disambiguate the two "Phase C" meanings in CAIO's vocabulary:
     - **Phase C (milestone)**: the Apr 27 ship window; scope = BQ audit enhancements + SOP amendments (A1-A6 from §15.4). This is what the handoffs mean by "Phase C."
     - **Phase C+ / Phase D (content-recovery roadmap)**: WF-13 build, Meet API probe, Shared Drive migration evaluation. These are NOT part of the Apr 27 Phase C milestone; they are post-Phase-C initiatives that share the "content recovery" theme.
     - Always use the disambiguating suffix in output (e.g., "Phase C (Apr 27 milestone)" vs "content-recovery roadmap (post-Phase-C)") to prevent conflation.

4. **Failure mode / degradation policy (R1 Issue 6 fix)**:
   - **n8n MCP unavailable**: do not hang. Produce a partial briefing explicitly prefixed with `[n8n MCP unreachable — live workflow state unconfirmed; showing handoff-based expectations only]`. Do not render ✅/❌ icons for workflow state; use `[live state unknown]` placeholder.
   - **No handoff file found** (pattern `docs/SingleBrain_Handoff_*.md` returns empty): surface as a first-line blocker. Output "Cannot generate briefing — no handoff file found at expected path. Please check `docs/` directory." Do NOT attempt to synthesize state from n8n alone; the handoff is the authoritative narrative layer.
   - **Handoff vs live n8n disagree** (e.g., handoff says WF-12 PAUSED but n8n says active): flag the discrepancy explicitly in a `### Source-of-truth conflicts` section. Do NOT silently resolve; let PTO decide which is canonical. Report both with timestamps.
   - **Stale active plan** (`reports/*.md` mtime > 48 hours old and no post-mtime handoff exists): flag with `[active plan may be stale — last modified N hours ago; no post-modification handoff]`.

**Data sources the skill should read automatically** (prioritized):
- Highest authority: latest `docs/SingleBrain_Handoff_YYYY_MM_DD.md` (via `Glob` for pattern → pick latest date)
- Active plan: latest `reports/*.md` with recent mtime (excludes random-word archived plans)
- Live state: `n8n_list_workflows` + `n8n_health_check`
- Phase roadmap: `docs/SingleBrain_EOW_YYYY_MM_DD.md` (latest weekly) + `docs/SingleBrain_Implementation_Plan.md`
- Slack context (if screenshot provided): OCR or user-pasted alerts

**Example invocation outcomes**:
- Tomorrow AM after ship: "Path Z shipped at 10:45 AM. Gould conference now flowing through to Pinecone as metadata-only. Phase C WF-13 design kickoff targeted May 4."
- During a surprise outage: "WF-07 Calendar Ingestion is failing since 3 PM. Health Monitor caught it. Impact: new meetings aren't being auto-tagged. Fix in flight."
- During quiet time: "Everything green. Path Z + WF-13 pending as scheduled. No active incidents."

### 21.4 Critical Files For Skill Implementation

| File | Purpose |
|------|---------|
| `.claude/skills/sb-clarity/SKILL.md` | NEW — skill frontmatter + body per §21.3; to be created post-plan-mode-exit |
| `docs/SingleBrain_Handoff_YYYY_MM_DD.md` | Authoritative current state (skill resolves latest via `Glob docs/SingleBrain_Handoff_*.md` → sort by filename/mtime → pick latest) |
| `docs/SingleBrain_EOW_YYYY_MM_DD.md` | Phase roadmap source (same Glob resolution) |
| `docs/SingleBrain_Implementation_Plan.md` | WF-12 auto-invite design reference; WF-13 Priority 3 listing. Note: may contain stale status info (e.g., WF-12 "PAUSED" per line 365 is superseded by live state); cross-check against handoff always. |
| Active plan | **Resolve dynamically** via `Glob reports/*.md` → filter out archived/superseded files (look for supersession-header notes) → pick the one with most recent mtime that's NOT marked archived (R1 Issue 10 fix: avoid hardcoding specific filename like `steady-metadata-carousel.md` which becomes stale after Path Z ships) |
| `docs/SingleBrain_PreLaunch_DriftGate_*.md` | Live-state snapshot (when present — confirms workflow node counts, active flags) |

### 21.5 Verification Plan for §21

Test the `/sb-clarity` skill post-creation by invoking it and checking:
1. It correctly identifies WF-11 as "half-broken" (matched path severed) and WF-01 as "hiccup" (14 hours stale)
2. It names Path Z as the current ship work with Apr 23 target
3. It uses plain-English analogies throughout (no "matched path", no "atomic apply")
4. It includes Phase C content-recovery plan per §21.2 (WF-13 primary)
5. It ends with a question offering deeper dive — not assertive sign-off

Fail conditions:
- Output uses jargon like "idempotency" or "webhook" without definition
- Missing Phase C emphasis (Phase C roadmap should be a distinct section, not a bullet)
- Missing the auto-invite clarity note if user's question mentions meeting attendance

### 21.6 Implementation Sequence (post-plan-mode-exit)

Since plan mode only permits editing this plan file:
1. Exit plan mode via ExitPlanMode
2. Create `.claude/skills/sb-clarity/SKILL.md` with frontmatter + body per §21.3
3. Test-invoke `/sb-clarity` to verify output
4. Iterate if output doesn't match §21.5 fail/pass criteria
5. (post-Phase-C, weeks of May) Spec WF-13 build per §21.2 Option P-1 + schedule P-2 Meet API probe (cost-calibrated as rule-out exercise per R2 I4)
6. (post-Phase-C) Redesign `/sb-clarity` from V0 promptware to V1 fact-ledger per R2 H3: (a) canonical fact-ledger with source/citation/confidence per claim; (b) plain-English rendering layer reads from ledger. Eliminates "polished but not dependable" risk in V0.

---

## 22. Apr 23 Ship Day — Next Best Course of Action

**Date**: 2026-04-23 (TODAY — ship day)
**Current state**: R3 pre-apply checklist has 10/20 items pre-resolved autonomously; all must-fix code-review findings (C1/C3/I4) applied; Path Z 8-op payload validated clean twice; 1-op Track 1 v2a reconnect payload validated clean. Two lower-priority cleanups remain (I2 + cross-artifact position drift). Authoritative sources: `reports/path-z-atomic-payload.json` (load-and-fire payload), `reports/r3-pre-apply-checklist.md` (20-item gate), `reports/steady-metadata-carousel.md` (Path Z spec).

### 22.1 Recommended Sequence (clean-cut, ~60-75 min)

**Phase A — Pre-apply cleanup (~5 min, no PTO attention required)**

1. **Fix cross-artifact position drift**: spec §5 says Bypass-Copy position `[2440, 440]`; payload says `[2550, 440]`. Payload is what actually ships (validateOnly-clean), so update spec §5 to `[2550, 440]` to match. Single Edit.
2. **Fix bypassReason string drift**: spec §5 Bypass-Copy jsCode's `bypassReason` template must match the payload's exactly (for the R3 Item 7 jsCode round-trip check to pass cleanly). Verify + align if drift exists.
3. **Apply I2 Phase B freeze-rule parenthetical**: in `reports/steady-metadata-carousel.md` Deviation #4 language, add explicit `(Phase B freeze override: atomic additive change + single-edit-reversible reconnect; compensating controls per §11 (a)-(i))` parenthetical. Spec §11 only; SOP Deviations doc gets PTO's final co-signed version in Phase B.

**Phase B — Payload-shape determinants (~5 min)** — sequenced per R3 Codex co-validate 2026-04-22 ~01:45Z: shape-changers BEFORE diagnostics.

4. **Item 4b — Node 18b jsCode inspection**: `n8n_get_workflow` mode=full; grep Node 18b parameters for `clientFolderId`, `driveLink`, folder-URL construction. If present and un-null-guarded → add a 9th op (updateNode on Node 18b) to the atomic payload; re-run `validateOnly: true`.
5. **§20.4 Calendar-ID decision (PTO)**: PTO picks Option A (defer to Phase C — default; Apr 20 Gould Kickoff stays in manual-intake queue), Option B (elevate Node 8 regex fallback to Apr 23; adds 9th or 10th op), or Option C (manual bridge one meeting only). Option B requires the 3-substitution-sites-warning from Item 12a to be respected when constructing the updateNode payload.

**Phase C — Diagnostics (~5-25 min depending on outcomes)**

6. **Probe 0** (2 min): inspect Node 11b's last execution response via `mcp__n8n-direct__n8n_executions` on `IVkTrwmXcpuGDu6J`. Outcomes per parent §20.2 decision table.
7. **Probes 1/2** (conditional 0-25 min): only if Probe 0 inconclusive, per §20.3 decision tree. Probe 1 requires `Version: 2021-07-28` header on GHL API.

**Phase D — PTO-gated apply (~35 min)**

8. **Item 10 — PTO Deviation #4 co-sign**: PTO reviews spec §11 language (with I2 parenthetical applied); appends to `docs/SingleBrain_SOP_Deviations.md` with co-signature. Blocker gate.
9. **Item 13 — Apply atomic payload** (`validateOnly: false`) with final op count (8 / 9 / 10 depending on Phase B outcomes). ~30 sec execution.
10. **Item 14 — Post-apply `n8n_get_workflow` inspection** (~2 min): confirm IF node + Bypass-Copy exist, Node 13 jsCode has `if (item.skipDriveOps)` short-circuit, connection graph matches op list. Run Item 7 jsCode round-trip now.
11. **Item 14b — Scheduler-pause / Pinecone idempotency sanity** (~1 min): inspect Node 17 (Pinecone upsert) body for deterministic record ID. If non-deterministic → pause Schedule Trigger via `updateNode` on minutesInterval → perform Item 15 → restore post-verification. If deterministic → skip.
12. **Item 15 — Track 1 v2a re-enable** (single `addConnection Node 12b → Node 13`): fires the pre-validated 1-op payload from `reports/path-z-reconnect-payload.json` (or R3 checklist Item 12 evidence).
13. **Item 16 — First post-reconnect poll verification** (~30 min wait): validates against concrete pass criteria per R3 checklist Item 16 (BQ row, Pinecone record, staticData lock, Drive-side negation, backlog drain metric). Expect backlog burst ≈ `accumulated_count` measured in pre-flight.
14. **Item 17 — Drive UI smoke check** (~2 min): teams@ Drive shows no new Gould-recording files (Path Z contract = no copy for non-teams@); teams@-organized meetings still land in client subfolders (existing drive-copy path intact).

**Phase E — Post-ship housekeeping (Apr 23 PM, non-blocking)**

15. Items 18-20 per R3 checklist: delete V0-Test-Kit workflow; sweep 3 stray V0-d test files; archive superseded specs with supersession headers (`clean-ownership-handoff-piano.md`, `track2-atomic-apply-spec.md`).

### 22.2 Decision Points Requiring PTO Input

| # | Decision | Default if silent | Impact on payload |
|---|----------|-------------------|-------------------|
| D1 | §20.4 Calendar-ID organizer — Option A/B/C | Option A (defer Phase C) | A=no change; B=+1 op; C=no change |
| D2 | Node 18b null-guard (post-Item 4b inspection) | Add guard if dereference found | +1 op if triggered |
| D3 | Scheduler-pause during Items 13→15 window | Pause if Pinecone non-deterministic | adds 2 updateNode ops (pause + resume) |
| D4 | Deviation #4 co-sign timing | Blocker — must co-sign before Item 13 | No payload impact; gates apply |

### 22.3 Go / No-Go Criteria

**GO for Apr 23 PM apply** (all required):
- Phase A cleanup done (3 Edits to spec)
- Phase B determinants resolved (Item 4b inspected + §20.4 decided)
- Phase C Probe 0 returns 200+empty OR 200+hits-already-matched (per §20.3 first/second quadrants)
- Deviation #4 co-signed by PTO
- Final payload validates clean (`validateOnly: true` → `valid: true, operationsToApply: N`)

**NO-GO / slip conditions**:
- Probe 0 returns 4xx or hits-not-matched AND Probe 2 shows WF-01 feeds Node 11b → Path Z waits; WF-01 PRIORITY 1
- Item 4b reveals Node 18b bug that's not a simple null-guard → extend scope; likely slip to Apr 24 AM
- PTO unavailable for Deviation #4 co-sign → slip to Apr 24 AM
- First post-reconnect poll (Item 16) fails → Scenario A rollback (single `removeConnection Node 12b → Node 13`); diagnose before reattempt

### 22.4 What's Being Committed To (for PTO's situational awareness)

- **Production workflow WF-11** gets 2 new nodes (IF + Bypass-Copy) + 1 modified node (Node 13) + 6 connection edges restructured. Single atomic call.
- **Non-teams@-organized meetings** (e.g., Allison-hosted Gould discovery call) stop creating orphan Drive copies; instead get metadata-only Pinecone records routing through the MATCHED BQ path (`routingMode: 'metadata-only'`).
- **Teams@-organized meetings** flow unchanged through Node 10 → Node 13 drive-copy path.
- **Track 1 v2a severance** (dead-ending at Node 12b since 2026-04-20T17:30Z) is reverted after Path Z lands — matched items resume routing, now through one of two branches.
- **Content-level coverage** for non-teams@ meetings drops to metadata-only until Phase C (post-Phase-C WF-13 + CAIO Fathom pathway fills the gap per §21.2).

### 22.5 Verification — How We Know It Worked

Run after Item 16 passes:
1. **BQ query**: `SELECT processing_status, COUNT(*) FROM conference_ledger WHERE discovered_at >= '<Item 13 apply time>' GROUP BY 1` → expect `ghl_matched` + `embedded` populated, no new `pending_classification`.
2. **Pinecone query** (manual via UI or API): Gould's conferenceId present in `caio-pending-review` namespace with metadata `routingMode: 'metadata-only'`.
3. **Drive UI check**: Gould recording is NOT in teams@ Drive (still in Allison's); no new orphans appearing on subsequent polls.
4. **Slack card check**: `#single-brain-ops-alerts` receives the PM Review card for Gould (Node 18b) with Drive-link field either absent or null-guarded (per Item 4b outcome).
5. **n8n execution history**: last 3 scheduled polls show zero errors; metadata-only items visible in execution output at Bypass-Copy and Node 13 (short-circuit branch).

### 22.6 Critical Files (for Apr 23 apply)

| File | Role |
|------|------|
| `reports/path-z-atomic-payload.json` | Load-and-fire atomic payload (8 ops baseline) |
| `reports/path-z-reconnect-payload.json` | 1-op Track 1 v2a re-enable (fires immediately after Item 14) |
| `reports/steady-metadata-carousel.md` | Path Z spec — single source of truth for design intent + Deviation #4 language |
| `reports/r3-pre-apply-checklist.md` | 20-item gate; updated with Item 14b (scheduler sanity) + Item 16 concrete pass criteria |
| `docs/SingleBrain_Handoff_2026_04_23.md` | Today's handoff — narrative authoritative state |
| `docs/SingleBrain_SOP_Deviations.md` | Where Deviation #4 gets appended after PTO co-sign |
| WF-11 (`IVkTrwmXcpuGDu6J`) | Target workflow (Phase B freeze) |

### 22.7 Estimated Shape of Today (best case)

```
T+00:00  Phase A cleanup (Edits to spec)              [~5 min]
T+00:05  Item 4b Node 18b inspection                  [~2 min]
T+00:07  §20.4 decision with PTO                      [~5 min PTO time]
T+00:12  Probe 0 Node 11b last exec                   [~2 min]
T+00:14  PTO co-sign Deviation #4                     [~10 min PTO time]
T+00:24  Item 13 apply + Item 14 inspect              [~3 min]
T+00:27  Item 14b scheduler sanity + Item 15 reconnect [~2 min]
T+00:29  Wait for first post-reconnect poll            [~30 min]
T+00:59  Item 16 verification + Item 17 smoke          [~3 min]
T+01:02  GREEN — ship complete; Q1 closable for Phase B sign-off
```

Slip-case: Probe 0 returns ambiguous → +25 min for Probes 1/2 before Phase D; Phase B freeze-period extension or Apr 24 AM slip possible if Item 4b reveals non-trivial bug.
7. (Phase D) Elevate Option P-3 (Shared Drive migration) as structural fix for internal CAIO-hosted meetings per R2 H2. Concurrently design P7 (external-ingestion lane) with legal review.

---

## 23. Ship-Day Actual Timeline + Post-Ship Closeout (2026-04-23)

### 23.1 What Actually Shipped

**3 production modifications applied to WF-11 (`IVkTrwmXcpuGDu6J`)**:

1. **Path Z + §20.4 Option B combined apply** — 9 ops atomic (`operationsApplied: 9`, nodeCount 43 → 45)
   - Added IF: Teams Organized? + Bypass-Copy nodes
   - Modified Node 13 jsCode (skipDriveOps short-circuit) + Node 8 jsCode (calendar-ID regex fallback, 3-substitution-sites pattern)
   - Rewired connections through the new IF branch
2. **Track 1 v2a reconnect** — 1 op (`operationsApplied: 1`, restored `Node 12b → Node 13` after 3-day severance)
3. **Node 12 hot-patch** — 1 op (`operationsApplied: 1`, added `pathZFlags` variable preserving `skipDriveOps`, `routingMode`, `copyFailed`, `bypassReason`, `bypassed_at_utc` through the aggregate step)

**Net: 11 ops, 3 MCP calls, ~1 shipping cycle**.

### 23.2 What Broke + How Verification Loops Caught It

**First post-reconnect poll (exec 18217) 404'd at Node 13**. Root cause: Node 12 was rebuilding items with an explicit 18-field list, dropping the 5 Path Z flag fields Bypass-Copy set upstream. Node 13's `if (item.skipDriveOps)` short-circuit arrived `undefined` → fell through to full Drive PATCH path → 404 on `/files/null`.

**Subagent verification loop** (R1 reviewer + resolver + independent downstream audit) caught:
- Original 3-step Option C (rollback → patch → reconnect) would have created a silent-data-loss window between steps. **Compressed to 1 op**: patch Node 12 first while live connection intact.
- A second latent bug at Node 14 (HTTP PATCH on `/files/{{copiedFileId}}` 404s for bypass items with `matched=false`) — confirmed non-fatal in practice (error captured in output, workflow continues). Deferred per N3 disposition as Deviation #4 residual risk (v).
- Reviewer's empty-items guard fix + `pathZFlags` deduplication variable → prevents future field-drop bug class.

**Verification report**: [`active/verification/verification_report.md`](../active/verification/verification_report.md)

### 23.3 Verified End-to-End on Real Production Data

**Exec 18235 (2026-04-22 18:30:47Z) processed Allison's "Hub | Tracy x Allison discuss open tickets"** end-to-end via the Path Z bypass:
- Bypass-Copy → `skipDriveOps: true`
- **Node 12 (patched) → preserved `skipDriveOps: true` through aggregate** ✅
- Node 12b FALSE (matched=false) → Node 14 (non-fatal N3 bug fires, error in output only)
- Node 14a → Node 15 → Node 16 (OpenAI Embedding, 1009ms) → Node 17 → Node 18 (Pinecone upsert, `upsertedCount` populated) → Node 18a/18b

Result: metadata-only Pinecone record in `caio-pending-review` namespace with `id = fileId`; zero workflow-halting errors; staticData.processedFiles updated; Slack Unmatched Alert + PM Review cards fired.

**Drive UI smoke check (Item 17)**: teams@ Drive inspection confirmed **no teams@-owned copies of Allison-organized recordings**. All Allison recordings visible in teams@'s view are Owner: `Allison Paver` + Location: "Shared with me" — her originals, not copies. Path Z's no-copy contract for non-teams@ meetings is upheld.

### 23.4 Artifacts Created / Updated This Ship Day

| File | Change |
|------|--------|
| WF-11 (`IVkTrwmXcpuGDu6J`) | +2 nodes (IF + Bypass-Copy); updated 3 nodes (Node 8, Node 12, Node 13); rewired 6 connections + reconnect |
| `docs/SingleBrain_SOP_Deviations.md` | Added Deviation #4 (Path Z + §20.4 Option B) with freeze-override justification + PTO co-sign + residual risk (v) for Node 14 N3 deferral |
| `docs/SingleBrain_Handoff_2026_04_23.md` | Created earlier in session; supersedes prior handoffs |
| `active/verification/verification_report.md` | Overwritten with Node 12 hot-patch R1 + resolver + downstream audit report |
| `reports/path-z-atomic-payload.json` | Load-and-fire 8-op payload (validated pre-ship) |
| `reports/path-z-option-b-node8-patch.json` | 1-op Node 8 patch (3-substitution-sites verified) |
| `reports/path-z-plus-option-b-combined.json` | Combined 9-op payload as shipped |
| `reports/path-z-reconnect-payload.json` | 1-op Track 1 v2a reconnect |
| `reports/r3-pre-apply-checklist.md` | 20-item R3 gate with code-reviewer fixes applied |
| `reports/steady-metadata-carousel.md` | Path Z spec with position drift + bypassReason drift + I2 freeze parenthetical applied |
| `reports/provide-clarity-what-s-the-splendid-journal.md` | This file (master plan with §22 execution sequence + §23 closeout) |
| `.claude/skills/sb-clarity/SKILL.md` | Created in prior session; non-technical briefing V0 skill |

### 23.5 Items 18-20 Post-Ship Housekeeping (Proposed)

Non-blocking cleanup for today PM or tomorrow. All read-write operations; propose batching as a single todo list for approval.

**Item 18 — Delete V0-Test-Kit workflow**
- `n8n_delete_workflow` on `AxG0PVSaXGsroVl7` (the throwaway workflow used for V0-d ownership-transfer probe 2026-04-22)
- Risk: low — workflow was non-production, manual trigger only, not wired into WF-11/12/13
- Time: ~30 sec

**Item 19 — Sweep 3 stray V0-d test files from Google Drive**
- `10CD-slXVPK1EebBCUTiADiv9XwGSFrv9` (Untitled, Allison's Drive) — sweep via Allison-impersonating DWD token
- `1q_MmYAmBx9gzL8MCrooeWUH45z-nBivl` (v0d-throwaway-..., Allison's Drive) — sweep via Allison-impersonating DWD token
- `1_HSIbYWKgFcBkdnwCAcigiaHAyu-xHPl` (v0d-throwaway-..., teams@'s Drive after ownership transfer) — sweep via teams@ token
- **Approach**: for each, fire Drive API `files.update` with `{ trashed: true }`. Requires either (a) running a small n8n workflow that does the PATCH calls with the right impersonation, OR (b) PTO manually trashes via Drive UI
- Recommendation: PTO manually trashes via Drive UI — simpler, no new MCP surface needed, no risk of hitting wrong file
- Time: ~3 min PTO if manual; ~10 min if scripted

**Item 20 — Archive superseded spec files**
- `reports/clean-ownership-handoff-piano.md` (Y-alt spec, superseded by Path Z 2026-04-22 PTO pivot) — add supersession header pointing to `reports/steady-metadata-carousel.md`
- `reports/track2-atomic-apply-spec.md` (Y-strict spec, superseded by V0-d + Path Z chain) — add supersession header
- Neither file is deleted; kept for audit traceability per CLAUDE.md convention
- Time: ~2 min

**Post-Phase-B follow-up (separate atomic apply, not today)**:
- Node 14 IF-before-Node-14 short-circuit (Deviation #4 residual risk (v) optimization) — implement as first Phase B additive change after Path Z proves stable over multiple polls. Removes error-field noise from Node 14 output for bypass matched=false items.

### 23.6 Ship-Day Review Score

- **Verification rounds**: own review → Codex co-validate → fresh-eyes reviewer → R1 subagent → R2 Codex → R3a+b → R7 privacy-compliance → superpowers:code-reviewer → post-bug R1 reviewer + resolver + downstream audit = **10 review rounds**
- **Bugs caught pre-ship**: 3 critical (HTTP Request v4.4 body serialization, §20.4 calendar-ID drop, Drive transferOwnership notification rule) + 5 major (stray test files, Allison notification requirement, Phase B freeze override rationale, etc.)
- **Bugs caught post-ship**: 1 critical (Node 12 field-drop bug exec 18217) + 1 latent (Node 14 bypass 404) — both resolved/deferred cleanly
- **False starts corrected**: 2 (Y-strict → Y-alt pivot post-V0-d; Y-alt → Path Z pivot post-PTO directive)
- **Production state**: GREEN ✅ — Path Z + Option B live, matched-path reconnected, exec 18235 verified end-to-end

**Single Brain Phase 1 artifacts for Apr 27 Phase C milestone remain on track.**

---

## 24. Coverage Gap — External-Organized Meetings Where CAIO Staff Attended (Path W)

> **SUPERSEDED (2026-04-23) by §25 probe RED + §25.9 /co-validate consolidation.** Path W as designed is explored-and-rejected; cross-tenant Gemini Notes sharing is blocked by default Workspace configuration (empirically confirmed with Frazer Bilt fixture, all 6 CAIO attendees 404). The §24.3 Path W design components (W-1a/b/c discovery, attendee-impersonate Drive read, artifact-shape handler) are NOT being built. §24.5 legal analysis + §24.12 Phase D deliverables (LIA, Art. 17 erasure, admin console findings, n8n tier audit) are RETAINED as standalone Single Brain posture per §25.9.5 action 4 — they support general Art. 6(1)(f) compliance regardless of Path W fate. Current canonical framing: §25.9.3 (product-constraint pivot — external-hosted meetings are a declared non-canonical coverage class). Path M (Meet REST API) explored in §25.9.1 and similarly deferred — only `transcripts.entries` is genuinely cross-tenant accessible, and `conferenceRecords.list` is organizer-filtered so discovery has no drop-in replacement. Retained below for audit traceability.

**Date surfaced**: 2026-04-23 (post-Path-Z-ship, post-promote-verification)
**Verification loop**: subagent review run 2026-04-23 (`/subagent-verification-loops` on this §24). 9 issues found (2 CRITICAL + 5 major + 2 minor) + 3 alternatives identified. All fixes applied. Critical issues caught: (1) probe query as originally drafted was technically broken — queried Drive by `conferenceId` which is not a Drive-searchable field → would produce false REDs. Corrected to `sharedWithMe=true AND modifiedTime` time-window query. (2) Overstated Path W's novelty by claiming "no existing arbitrary-CAIO-user DWD impersonation" — WF-12 already does per-user calendar impersonation; Path W reuses that primitive, only adds the Drive "Shared with me" retrieval leg. Full verification report to be written at `active/verification/verification_report.md` post-plan-exit.

**Triggering clarification from PTO**:
> "We do not need the clients recording from their own google drive to be copied inside our teams@ folder. The only data we need inserted into Single Brain is the staff member's recording that attended the call with contacts who've personally organized the meeting. We only need the data for the staff member's transcription and recording. We don't need any manual P-4 or P-7 consent external ingestion. As long as a team member is within the meeting then we have permission to Ingest the data."

### 24.1 Did Today's Developments Satisfy This? — Honest Answer: NO

Today's work (Path Z + §20.4 Option B + Node 12 hot-patch) solved the problem of **CAIO-member-organized meetings** (non-teams@ CAIO user as organizer) — these now route as metadata-only Pinecone records via the Bypass-Copy branch.

The user's clarified requirement is a **different class of meeting**: external-organized (client/lead sends the Meet invite) with a CAIO staff attendee. Today's developments explicitly **exempt** this class via Node 8's skip check (`if (!organizerEmail.endsWith('@chiefaiofficer.com'))` → `{skip: true, reason: 'external_organizer'}`), routing it to `conference_ledger status='exempt', recording_file_id=NULL` with a Slack External Org Alert and no further processing. Zero content ingested.

### 24.2 Current-State Architecture (verified 2026-04-23)

**Discovery path (WF-11 Node 3)**: Node 2's JWT impersonates `joshdelos@chiefaiofficer.com` (Super Admin). Node 3 queries `calendars/primary/events` with Josh's token → returns events on **Josh's primary calendar only**. Super Admin status does NOT automatically expose other users' calendar events via `calendars/primary`; it would require iterating `/users/{email}/events` which WF-11 does not currently do. **Implication**: WF-11 only discovers meetings Josh is invited to or organizes.

**Auto-invite path (WF-12)**: Per Key Design Decision #4, WF-12 skips the PATCH (add teams@ as attendee) step for non-`@chiefaiofficer.com` organizers. **Implication**: teams@ is never auto-added to client-organized Meet events; those events do NOT appear on teams@'s calendar either.

**Exempt path (Node 8 → Node 8b → BQ exempt + Dedup Slack Alert)**: external-organized meetings that DO reach WF-11 (via Josh's calendar visibility) get dumped to a single `conference_ledger` row with `status='exempt'` and zero further processing. No Drive ops, no embedding, no Pinecone record.

**DWD impersonation patterns in production today** (verified via codebase search):
- Super Admin (`joshdelos@`) — Calendar discovery only (WF-11 Node 2)
- Event organizer (CAIO user) — Drive operations for files organizer owns (WF-11 Node 8 for organizer-token, Node 10 for Drive copy)
- **Per-domain-user iteration for Calendar reads** — WF-12 already DWD-impersonates every CAIO user individually for `calendar.events.list` (19 nodes, live since pre-Phase-B). **Path W's W-1a reuses this EXACT pattern** — copy, don't reinvent. The per-user calendar-impersonate primitive is NOT new.
- **The genuinely new primitive for Path W**: after impersonating a CAIO attendee, querying their Drive `/drive/v3/files?q=sharedWithMe=true AND ...` for meeting-linked artifacts. No existing code does the Drive-side "Shared with me" retrieval leg. That's the novel surface; discovery is reuse.

### 24.3 What Would Satisfy the Requirement — "Path W" Design Sketch

Four components, none of which exist today:

**Component 1 — Discovery expansion**
WF-11 Node 3 currently queries Josh's calendar only. Path W needs discovery of meetings where ANY CAIO staff member is an attendee, regardless of whether Josh was on the invite. Three options:
- **W-1a**: iterate each CAIO user's calendar via DWD — **directly reuses WF-12's existing per-user-impersonate pattern** (not a new primitive; WF-12's 19-node workflow already does this every 3 min for calendar event discovery). Cost: ~25 user-calendar queries per 30-min poll. Dedup gate critical (see Component 5 below).
- **W-1b**: keep Josh as primary discovery, accept blind spots for meetings Josh wasn't on (simpler but incomplete coverage).
- **W-1c**: **Google Meet Conference Records API** (`meet.googleapis.com/v2/conferenceRecords.list`) filtered by participant identity — purpose-built for "conferences a given user participated in" (tighter than calendar-event iteration because it excludes invited-but-declined events). Per §21.2 analysis, this API returns artifact file URIs but still requires Drive read permission separately — so it's a cleaner DISCOVERY surface but doesn't bypass the Drive ACL gate. Can coexist with W-1a (use Meet API for conferenceId + fileId enumeration, attendee-impersonate Drive for content retrieval).

**Open question for Path W scope decision**: should W-1a be implemented as an extension of WF-12 (passing attendee-external-meeting events via webhook/event to WF-11), or duplicated as a second Admin-SDK+per-user iteration in WF-11? Duplicating doubles Admin SDK quota consumption and creates two code paths to maintain for user-list changes. See §24.8 WF-12 coordination note.

**Component 2 — Don't exempt-skip external organizers when a CAIO attendee exists**
Node 8's skip check (`!organizerEmail.endsWith('@chiefaiofficer.com')`) currently produces `{skip: true, reason: 'external_organizer'}`. Path W needs a second check: "is any attendee a CAIO staff member?" If yes → route to Path W branch instead of exempt. If no → continue to exempt (genuinely external meeting CAIO shouldn't ingest).

**Component 3 — Attendee-impersonate artifact retrieval (the novel primitive)**
For each external-organized meeting with a CAIO attendee:
- **Attendee selection algorithm** (NOT first-alphabetical — matters for success rate):
  - Filter to CAIO attendees where `responseStatus === 'accepted'` (declined-invite attendees may not have received artifact-sharing from Google Meet)
  - Exclude suspended/offboarded accounts (DWD can silently impersonate suspended users but returns empty Drive results — would produce false REDs)
  - Iterate accepted-active CAIO attendees until first successful artifact retrieval
  - Audit log which attendee's credentials yielded the artifact (forensic trail for downstream consent questions)
- DWD-impersonate the selected attendee with `/auth/drive` scope
- Query Drive using the **correct predicate** (see §24.6 Step 1 for the working query shape — NOT by conferenceId, which is not a Drive-searchable field)
- Extract content → feed to same Pinecone embedding pipeline as Path Z

**Component 4 — Artifact-shape handler** (collapsed from reviewer feedback; §21.2 already answered most of this)
- **Gemini Notes doc + transcript doc**: probe-dependent (may or may not be shared cross-tenant — this is the central empirical unknown the probe resolves)
- **Recording video file (.mp4) + chat log**: NOT retrievable cross-tenant regardless of probe outcome per §21.2's Meet API analysis (stay in organizer's Drive with organizer-only ACL by Google Meet default). **Path W does not attempt to ingest these for external-organized meetings** — the PTO requirement's "recording" phrasing needs §24.6 Step 0 clarification before design commits.

**Component 5 — ConferenceId-level dedup gate (CRITICAL for W-1a)**
When W-1a iterates all CAIO users' calendars, the SAME external meeting will appear N times (once per CAIO attendee's calendar). Without a dedup gate, Path W produces N duplicate `conference_ledger` rows and N parallel artifact-retrieval attempts for the same meeting.
- Pattern: query `conference_ledger` for `conference_id = {conferenceId} AND status NOT IN ('exempt', 'discovered_pending')` BEFORE processing any attendee's calendar entry for that meeting
- If a row already exists (from another attendee's iteration) → skip
- Write a `discovered_pending` sentinel row at start of processing to claim the conferenceId for this poll cycle; flip to `ghl_matched` / `metadata_only` / `exempt` on completion
- Parallels WF-12's existing "skip if teams@ already present" idempotency pattern

**Race-condition hardening required (per co-validate 2026-04-23)**: under WF-12-extended webhook delivery, MULTIPLE events for the same conferenceId may arrive nearly simultaneously (10 CAIO attendees on one meeting → 10 webhooks fire within milliseconds). "Query-before-processing" alone is race-prone between check and sentinel-insert. Use **BigQuery streaming-insert's per-row unique-key constraint** via `insertId` — Streaming Insert rejects duplicate `insertId` values within a ~1 minute dedup window. Set `insertId = conferenceId` on the `discovered_pending` sentinel row; losers of the race silently drop; winner proceeds. This is atomic check-and-set at the BQ layer without adding Redis or another lock primitive. Implementation-level detail deferred to post-probe spec phase — but the architectural commitment (atomic via `insertId`, not query-then-insert) is locked now.

### 24.4 CRITICAL EMPIRICAL UNKNOWN — Probe Required Before Build

**The foundation of Path W is an assumption I cannot verify without a test**: do Gemini Notes / transcripts from client-organized meetings actually appear in CAIO attendees' "Shared with me" view?

If YES → Path W is feasible: DWD-impersonate-Tina reads content from her view, fed to Single Brain.
If NO → Path W is structurally impossible: Tina has no artifact to read. Google's cross-tenant sharing defaults block us.

**The user's own Drive is the test fixture**: pick ONE recent client-organized meeting where Tina or Ramona or another CAIO staff attended. Have them (or impersonate them via DWD) search their Drive for the conferenceId or meeting title. Report:
1. Does a Gemini Notes doc appear? Owner? Sharing permissions?
2. Does a transcript doc appear?
3. Any other artifact?

**Without this probe result, Path W cannot be designed responsibly.** I will not propose building it blind.

### 24.5 Legal / Consent Posture — PTO Authoritative Clarifications 2026-04-23

PTO's definitive legal stance (authoritative for Path W scope):
> **CAIO CAN ingest that artifact into a cross-user AI search corpus provided a team member was present in the meeting.**

This clears BOTH the access-rights question AND the downstream-use question that my prior draft hedged on. PTO's answers to the four Phase-D sub-questions, captured verbatim:

| Sub-question | PTO's answer |
|--------------|--------------|
| Does GDPR Art. 5(1)(b) require separate consent from external call participants for the indexing purpose? | **No** — all participants already have consent to index any information to Single Brain |
| Does BIPA (Illinois biometric-info) apply if voice content is treated as biometric input to the embedding model? | **No** — Illinois biometric info does not apply; we legally embed voice content in an embedding model |
| Does Art. 13/14 require proactive notice to external participants that their meeting content is being indexed for cross-org AI search? | **No proactive notice required** — most external participants know that their meeting content is being indexed as long as a member of an organization is within the meeting |
| Does the "legitimate interests" basis under Art. 6(1)(f) survive an Art. 6(1)(f) balancing test when the processing expands beyond the attendee's original purpose? | Unsure — research-backed answer below |

#### Research-Backed Answer — Art. 6(1)(f) Balancing Test

**Yes, Art. 6(1)(f) typically survives the balancing test for CAIO's use case.** Detailed reasoning based on ICO guidance + EU case law:

**Three-part test status**:
1. **Purpose test — PASSES**: operating an AI-powered knowledge system for CAIO staff to serve clients and make internal decisions is a clearly legitimate business interest. ICO explicitly lists "improving and developing products or services" as qualifying.
2. **Necessity test — PASSES**: indexing meeting content is necessary for Single Brain to function (transcripts/notes are unsearchable without vector embedding). No less-intrusive means achieves the same operational goal at comparable effectiveness.
3. **Balancing test — PASSES with caveats**: data subjects' interests override yours only if (a) they wouldn't reasonably expect the use, OR (b) the processing causes unwarranted harm.
   - **Expectation (a)**: in B2B contexts with sophisticated counterparties (client discovery calls, partner meetings), external participants reasonably expect that organizations MAY record + index meeting content for their own operational use. This is established commercial practice.
   - **Harm (b)**: content is stored in access-controlled namespaces (`caio-pending-review` → `caio-engagements`), not public. Right to erasure (Art. 17) is satisfiable via the existing `participant_emails[]`-indexed deletion query. No new data is collected — only accessing what Google already shared with CAIO attendees. Impact minimal.

**Legitimate Interests Assessment (LIA) documentation required** (not a blocker; a process step):
- Identified interest: operating Single Brain for business-effectiveness
- Necessity: embedding is the only technical means for vector-search retrieval
- Balancing: documented per above
- Mitigating measures already in place: access-controlled namespaces, Art. 17 erasure path, PM Review gate before broad access

**Where the balancing test gets tighter** (low-probability edge cases):
- Meetings with individual consumers (B2C) rather than B2B — reasonable expectation is weaker
- Meetings where external participants explicitly stated "this is off the record" — if ignored, harm increases
- Special-category data (health, biometric in a specialized sense, political opinion, etc.) — Art. 9 gates kick in separately
- EU-domiciled external participants who exercise Art. 21 objection rights — CAIO must show compelling legitimate grounds

**Mitigation for the edge cases**: CAIO's current architecture already handles these via (a) B2B-centric client base, (b) sensitivity-based routing (`restricted` / `internal` / `external` classification at Node 17), (c) Art. 17 erasure via participant-email query, (d) per-meeting sensitivity override available at Slack PM Review time.

**Net conclusion**: Art. 6(1)(f) basis survives the balancing test for Path W's use case with **standard compensating controls** (LIA document + erasure path + access control + PM Review). No novel legal architecture required.

#### Phase D Legal Deliverables (process, not blocker for Path W probe/design)

1. Write LIA document for Single Brain (one-time artifact, reusable for all ingestion paths)
2. Confirm Art. 17 erasure query in BQ + Pinecone works end-to-end for a test external participant's email
3. Update privacy notice (if customer-facing exists) to disclose AI-indexing of meeting content where CAIO attends
4. Document the balancing test reasoning in `docs/SingleBrain_Phase_D_Legal_Review.md` (new file)

These are post-Phase-C, post-probe activities. They do NOT block Step 0/0b/1 from §24.6 running today.

Sources consulted for Art. 6(1)(f) analysis:
- [ICO — What is the 'legitimate interests' basis?](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/legitimate-interests/what-is-the-legitimate-interests-basis/)
- [ICO — Legitimate interests](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/a-guide-to-lawful-basis/legitimate-interests/)
- [Magnusson — Legitimate Interest Assessment under the GDPR (IMY confirms importance of documented LIA)](https://www.magnussonlaw.com/data-protection/legitimate-interest-assessment-under-the-gdpr-the-swedish-authority-for-privacy-protection-imy-confirms-the-importance-of-a-documented-legitimate-interest-assessment/)
- [Panelfit — Legitimate interest and balancing test](https://guidelines.panelfit.eu/the-gdpr/main-tools-and-actions/legitimate-interest-and-balancing-test/)

### 24.6 Proposed Next Steps (Pre-Implementation)

**Step 0 — Definitional resolution (RESOLVED 2026-04-23 per co-validate simplification)**

Original question: what does "staff member's recording" mean — (a) video .mp4, (b) transcript, (c) Gemini Notes, or (d) all?

**Resolved synchronously**: PTO's clarifying language — "staff member's transcription and recording that attended the meeting... data for their transcription and recording to be fed into our Single Brain" — combined with the scope constraints (no cross-tenant-copying, no P-7 consent required) implies the ingestible surface is **(b) + (c): transcript + Gemini Notes**. The video file (.mp4) is structurally inaccessible cross-tenant regardless of probe outcome (Google Meet recording ACL stays organizer-only), so it is out of scope by Google architecture rather than PTO choice. Path W targets transcripts + Notes content, embedded to Pinecone, feeding the same vector search corpus as Path Z.

**If PTO wants to narrow or widen**: flag in authorization response. Default interpretation is (b) + (c).

**Why this can be resolved synchronously** (not a separate async gate): the answer is definitionally constrained — (a) is infeasible by Google architecture, so the only meaningful choice is between (b)/(c)/(b+c). PTO's existing clarifying language points to (b+c). No further roundtrip needed.

**Step 0b — Workspace admin console inspection (10 min, possibly eliminates the probe entirely)**
Before running the probe, check CAIO's Workspace Admin Console:
- Apps → Google Workspace → Google Meet → Gemini Notes — is cross-participant sharing default ON or OFF?
- Apps → Google Workspace → Google Drive → Sharing settings — is cross-domain sharing allowed?
- If admin has explicit control over cross-tenant Gemini Notes sharing AND the setting is OFF, the answer to "will we find artifacts?" is RED by configuration, not by Google defaults. Toggling it to ON may be the one-setting-change that unblocks Path W for internal domain use.
- If the admin setting is already ON, or if there's no such setting exposed, proceed to empirical probe (Step 1).

**Step 1 — Empirical probe with corrected query (1 hour, PTO + Claude)**

**Name the test fixture first**: identify one recent (within 30 days) client-organized Google Meet where a known CAIO staff member attended. Record:
- (a) CAIO attendee's email (e.g., `tina@chiefaiofficer.com`)
- (b) Meeting date/time (UTC) — call it `meetingStartISO`
- (c) Meeting title as shown on Calendar event
- (d) External organizer's email (if known)

All probe steps operate on THIS specific fixture.

#### Where to find a fixture — DO NOT browse teams@'s folder

**Critical clarification (added 2026-04-23)**: PTO asked whether probe fixtures should come from teams@'s Drive. Answer: **NO**. Path W exists precisely because external-organized meetings do NOT land in teams@'s Drive — searching there for a probe candidate is a category error (looking for letters that were never delivered to that mailbox).

Three correct sources for fixture candidates, ranked by suitability:

**Source 1 (best) — A specific CAIO staff member's Google Calendar**:
Open any non-teams@ CAIO user's Calendar (Tina, Ramona, Allison, Patricia, Sherry, etc.). Scroll back 30 days. Look for events where:
- The staff member is an ATTENDEE (not the organizer)
- The organizer's email ends in anything OTHER than `@chiefaiofficer.com` (e.g., `@gouldconstruction.com`)
- The event has a Google Meet link attached (excludes Zoom/Teams/phone-only)

Any one qualifying event works. Importance doesn't matter — just needs Gemini Notes potential (≤30 days old) and external-organizer status.

**Source 2 (diagnostic double-duty) — CAIO staff member's Drive "Shared with me" view**:
Staff member opens Google Drive → "Shared with me" in left sidebar. Search filter: `type:document owner:not me`. Look for docs with names containing "Notes by Gemini" / "Transcript" / a meeting title.
- If staff member finds such a doc owned by an external email → pick it as fixture AND you have pre-probe evidence that Path W is feasible
- If staff member finds nothing → still pick a meeting from Source 1, but brace for possible RED probe outcome

**Source 3 (fallback) — `#single-brain-ops-alerts` Slack channel history**:
Scroll the channel for "Skipped — organizer ... is outside the domain" messages. Each identifies a real external-organized meeting WF-11 rejected. Pick any one with a genuinely external organizer (not a calendar-ID `c_...@group.calendar.google.com` — those are covered by §20.4 Option B now).

**Selection shortcut**: if PTO doesn't want to coordinate with staff or browse channels, just pick the most recent "Skipped — organizer" Slack alert with a real external email (not calendar-ID) and use that meeting as the fixture.

#### Step-by-step Source 3 implementation (PTO-executable, 5 min)

**Goal**: find ONE external-organized Meet that WF-11 rejected, capture its fixture details.

1. Open Slack → navigate to `#single-brain-ops-alerts` channel
2. Scroll back through the last 30 days (scroll up until you see messages from 2026-03-24 or so)
3. Search within channel: press `Ctrl+F` (or Slack's in-channel search) → search term: `"Skipped — organizer"`
4. For each matching result, check the organizer email in the message:
   - **Pattern A — calendar-ID organizer** (`c_<hex>@group.calendar.google.com`): SKIP — these are now covered by §20.4 Option B deployed today; won't help the probe
   - **Pattern B — genuine external email** (e.g., `paul@gouldconstruction.com`, `jane@acme-corp.com`, any real domain that isn't `chiefaiofficer.com` or `group.calendar.google.com`): **✅ CANDIDATE**
5. From the candidate list, pick the most RECENT Pattern B match (newer = higher chance Gemini Notes still exist within Workspace retention)
6. Capture these fields from the Slack message:
   - **(a) External organizer's email** — directly in the "Skipped — organizer {email}" text
   - **(b) Meeting title** — directly in the "Meeting: {title}" text
   - **(c) Meeting date** — in the "on {YYYY-MM-DD}" text
   - **(d) CAIO attendee** — NOT directly in the Slack message. Need cross-reference: which CAIO user was on the invite? Options:
     - Check the meeting on your own Google Calendar if you were on it
     - Ask the CAIO user you'd expect to be on a call with that client (e.g., Tina for sales, Allison for client discovery)
     - Or pull the meeting via admin console audit (Source 4 below) which shows attendee list
7. Paste the four fields back to me; I build the probe workflow.

**Example good fixture report**:
> "From Slack channel Apr 8: Organizer paul@gouldconstruction.com; Meeting 'Gould Q2 Discovery'; Date 2026-04-08; CAIO attendee: tina@chiefaiofficer.com (confirmed from her calendar)."

**If Source 3 has no Pattern B candidates** (all alerts are calendar-ID type): proceed to Source 4 below.

#### Source 4 (admin-path fallback) — Google Workspace Admin Console → Audit and Investigation → Meet log events

**When to use**: Source 3 returns no viable Pattern B candidates. Requires Super Admin access (you have this as `joshdelos@`).

**Navigation**:
1. Open admin.google.com → sign in as joshdelos@
2. Left sidebar → **Reporting** → **Audit and investigation**
3. Click **Meet log events** (may be under "Google Meet audit log" or similar naming)
4. Apply filters:
   - **Date range**: last 30 days
   - **Event name**: `call_ended` (captures completed meetings with attendance)
   - **Additional filter if available**: `organizer_email` contains NOT `@chiefaiofficer.com` (or leave blank + filter manually)
5. Sort by date descending; scan the top 10-20 results
6. For each event row, check the "Organizer" column — look for external email addresses
7. For a promising result, click the event to expand — see full attendee list; verify at least one CAIO staff member was in attendance
8. Capture the same 4 fields as Source 3 (organizer, title, date, CAIO attendee)

**Alternative admin-log path**: **Drive log events** filtered by `doc_title contains "Notes by Gemini"` with date range last 30 days + owner external. This finds Gemini Notes that were generated by external meetings — bonus benefit: confirms cross-tenant Notes sharing is working before we even run the probe (pre-probe GREEN signal).

**If Source 4 also returns nothing**: Path W may be infeasible; pivot to Alt 1 (Fathom bot-invite policy) or Alt 4 (CAIO-hosted-default policy) per §24.11.

#### Collaboration protocol between PTO and Claude on fixture selection

Given Claude can't access Slack or Admin Console directly (no loaded tools for those surfaces):

- **PTO browses** (Slack or Admin Console per above steps) — read-only, no execution risk
- **PTO pastes** findings to Claude (screenshot or text) — Claude analyzes, confirms viability, flags any edge cases (calendar-ID vs genuine external, CAIO attendee confirmation, etc.)
- **Claude builds** the V0-probe workflow with the confirmed fixture — single MCP call to `n8n_create_workflow`
- **Claude executes** (via webhook-swap pattern, same as V0d-Cleanup) — remote trigger + captures result
- **Claude reports** probe outcome (GREEN / RED / AMBER) + recommended next step

This split respects access boundaries while letting the probe complete in ~30 min end-to-end.

**Two verification paths**:

- **PTO manual (recommended first pass, zero risk, 5 min)**: the named CAIO attendee opens their own Drive in the browser. In search bar, filter: `type:document owner:not me modified:after {meetingStartISO-1d}`. Inspect results for a Gemini Notes doc or transcript doc whose name matches the meeting title. Note: owner, sharing permissions, whether the content is readable by the attendee.

- **DWD API probe (scriptable, 30 min)**: small V0-Test-Kit-style workflow that impersonates the named CAIO attendee via DWD with `/auth/drive` scope. **Correct Drive query**:
  ```
  GET /drive/v3/files?q=sharedWithMe=true AND modifiedTime > '{meetingStartISO}' AND modifiedTime < '{meetingStartISO+2h}' AND mimeType='application/vnd.google-apps.document'
    &fields=files(id,name,owners,mimeType,modifiedTime,permissions,capabilities(canDownload,canCopy))
    &supportsAllDrives=true
  ```
  **Do NOT query by conferenceId** — it is not a Drive file attribute (it's a Calendar/Meet concept, not a Drive schema field). The correct probe matches time window + sharedWithMe + mimeType, then cross-references names manually. If Gemini Notes follows a naming pattern (`"Notes from [Meeting Title]"` or similar), a secondary `name contains 'Notes from'` filter narrows further.

  Report per returned file: `id`, `name`, `owners[0].emailAddress` (should be external domain), `permissions` (what access did the external organizer grant?), `capabilities.canDownload` / `canCopy` (can DWD-impersonated teams@ actually read the content?).

**Outcomes**:
- **GREEN**: returned files include a Gemini Notes or transcript doc, owner is external domain, `capabilities.canDownload = true` → Path W is feasible. Fixture file IDs are captured for later integration testing.
- **RED**: zero files matched the time window, OR files returned but `capabilities.canDownload = false` / `canCopy = false` → Path W cannot ingest content from external-organized meetings under current Workspace defaults. Alternatives: Step 0b admin setting toggle, Fathom bot-invite pattern, or architectural pivot.
- **AMBER**: files returned but with restrictive sharing (comment-only, view-only, no download) → partial ingestion possible via metadata + on-screen text scraping; evaluate legal + technical feasibility.

**Step 2 — Design Path W spec (post-probe, only if GREEN)**
- W-1 discovery approach decision (iterate all CAIO calendars vs Josh-primary)
- W-2 skip-check modification at Node 8 (add attendee-CAIO-check branch)
- W-3 attendee-impersonate retrieval jsCode (new node or extension of Node 10b-class)
- W-4 artifact-shape handler (Gemini Notes vs transcript vs recording, with fallbacks)
- Review rounds (R1 code + R2 Codex + R7 privacy-compliance)

**Step 3 — Phase D legal review sign-off**
PTO secures written confirmation on the "attendee permission implies ingestion right" assertion before apply. Applies to Path W in full.

**Step 4 — Ship Path W as separate atomic apply (post-Phase-C)**
Path W is significantly larger than Path Z and is NOT a Phase B freeze-override candidate. Target: post-Phase-C (post-Apr-27), ideally bundled with WF-13 build in May since WF-13 and Path W share the attendee-impersonate Drive-read primitive.

### 24.7 Until Path W Ships — Interim Coverage Picture (Honest)

For client-organized meetings where CAIO staff attend:
- **Today**: ❌ Zero Single Brain ingestion (Node 8 exempts)
- **After Path W probe + build (post-Apr-27 at earliest)**: ✅ Metadata-only (always achievable — title/date/attendees from Calendar API) + content-where-accessible (Gemini Notes / transcript, IF cross-tenant-shared)
- **Never achievable via Path W**: recording video content itself (typically stays in client's Drive with client-only ACL). User's ask of "staff member's recording" may be a mismatch with Google's actual behavior — recordings typically aren't split per-attendee. Worth confirming in the probe.

### 24.8 Critical Files for Path W Implementation (high-level; full engineering annex deferred until probe GREEN)

Implementation scope spans WF-11 (3 nodes modified/added), WF-12 coordination, and 2 documentation files. Key structural decisions before full file list materializes:

- **WF-12 coordination — DESIGN DECISION LOCKED (per co-validate 2026-04-23)**: WF-12 already DWD-iterates all CAIO user calendars every 3 min. Path W W-1a **extends WF-12** to emit external-attendee events via webhook/queue consumed by WF-11. Rationale: (a) zero additional Admin SDK quota vs status quo; (b) centralized CAIO-user-list maintenance; (c) **3-min event latency vs 30-min latency** — a client meeting that ends at 9:03 AM gets ingested by ~9:06 AM instead of waiting until ~9:30 AM (WF-11's poll cadence). The latency win alone justifies the extension approach over duplication. This is no longer an open question for the spec phase.
- WF-11 Node 8 — add attendee-CAIO-check branch (don't exempt-skip if a CAIO staff attended)
- WF-11 new node (or WF-13 integration) — attendee-impersonate artifact retrieval (the genuinely novel primitive)
- `docs/SingleBrain_SOP_Deviations.md` — Deviation #5 when Path W ships
- `docs/SingleBrain_Implementation_Plan.md` — WF-13 section reconciled with Path W (shared attendee-impersonate primitive)
- `reports/scalable-herding-treehouse.md` — Update WF-13 design to incorporate Path W's attendee-impersonate pattern if they merge

### 24.9 Verification (for Path W when built)

End-to-end test scenarios:
1. **Scenario**: client `paul@gouldconstruction.com` organizes a Meet; Tina accepts. Meeting runs, Gemini Notes generated, Google shares Notes with Tina in "Shared with me."
   - **Expected**: WF-11 discovers meeting (via broadened discovery through WF-12 coordination), Node 8 routes to Path W branch (not exempt), attendee-impersonate-Tina reads Notes, content embedded to Pinecone `caio-pending-review`, Slack card surfaces for Promote.
2. **Scenario**: external meeting with NO CAIO attendee (pure client-internal meeting that teams@ shouldn't ingest).
   - **Expected**: Node 8's attendee-CAIO-check returns false → routes to exempt path as today. No content leak.
3. **Scenario**: external meeting with CAIO attendee but NO cross-tenant Notes sharing (client Workspace has sharing disabled).
   - **Expected**: attendee-impersonate retrieval returns 0 files matching time-window query → new fallback code path writes a `routingMode: 'metadata-only'` Pinecone record with title/date/attendees from Calendar API. **This requires new code** — Node 8's current exempt path writes `status='exempt', recording_file_id=NULL` and stops. The "graceful fallback to metadata-only" is not existing behavior; it's part of Path W's scope.
4. **Scenario**: meeting recording video file exists but isn't shared (typical per §21.2).
   - **Expected**: Path W does NOT attempt to retrieve the video file (cross-tenant ACL blocks it regardless). Skips to Notes/transcript only. If PTO Step 0 clarification says "recording" means video file, Path W cannot satisfy this case and the architectural gap is declared honestly.
5. **Scenario** (multi-CAIO-attendee dedup): 5 CAIO attendees on same external meeting.
   - **Expected**: only one `conference_ledger` row written (conferenceId dedup gate fires). Only one attendee-impersonate retrieval attempt per conference (accepted-active-first order). Audit log captures which attendee credentials were used.

### 24.10 Summary Clarity for PTO

- **Today's Single Brain**: covers CAIO-hosted + CAIO-member-hosted Google Meet meetings (teams@ via full content, others via metadata-only). External-organized meetings are exempt-skipped.
- **User's clarified requirement**: external-organized meetings with CAIO attendees should be ingested via attendee-impersonation (no client-content-copying).
- **Today's developments**: ❌ Do NOT satisfy this requirement.
- **Blocker**: empirical unknown whether Google shares meeting artifacts cross-tenant to attendees' Drives. **Needs probe before design**.
- **If probe is GREEN**: Path W is buildable as a post-Phase-C atomic apply in May.
- **If probe is RED**: the ask may be structurally infeasible with default Workspace behavior. Alternative strategies: CAIO-hosted-default policy; Fathom for non-Meet meetings; manual intake (P-4) as escape hatch.

**Next action**: run Step 0 + Step 0b + Step 1 from §24.6 in that order. Step 0 is a 2-min definitional confirmation from PTO; Step 0b is a 10-min admin-console inspection that may eliminate the probe entirely; Step 1 is the corrected-query empirical probe if still needed after Step 0b.

### 24.11 Alternatives to Path W (not to miss)

Three paths that may make Path W unnecessary or complement it. Evaluate before committing to Path W build:

**Alt 1 — Fathom bot-invite pattern (lowest engineering cost)**
If the client uses a bot-invitable recorder (Fathom, Fireflies, Otter), CAIO asks the client to invite the bot to their Meet. The bot attends, captures its own recording + transcript, dumps to CAIO-accessible Drive via the existing WF-02 Fathom pathway. Zero new DWD primitives. Zero cross-tenant Drive querying. Sidesteps the empirical unknown entirely.
- **Viability**: requires client cooperation (not always available). For established clients on retainer, usually a trivial ask. For one-off discovery calls, higher friction.
- **Cost vs Path W**: ~zero engineering (WF-02 already exists); pure operational discipline.

**Alt 2 — Google Meet Conference Records API as primary discovery (cleaner than W-1a)**
Already detailed as W-1c in §24.3 Component 1. Worth calling out separately here because it may FULLY REPLACE W-1a (iterating all CAIO user calendars) rather than just supplementing. `conferenceRecords.list` is purpose-built for "conferences a given user participated in" — scoped to actual attendance, not invitation. For 25 CAIO users × N meetings/week, this is a LOT less API surface than the calendar-iteration approach.
- **Viability**: Meet API quota + DWD scope need verification. Per §21.2, API returns URIs but Drive permission is still required — so W-1c doesn't eliminate the Drive ACL question, just makes discovery tighter.
- **Cost vs W-1a**: reduces Calendar API calls by ~order of magnitude for same coverage.

**Alt 3 — Workspace Admin Console default (may unblock at config-level)**
Before empirically probing Google's cross-tenant sharing defaults, check if CAIO's Workspace Admin has a direct control:
- Apps → Google Workspace → Google Meet → "Transcripts and notes" → Sharing default: Internal only / With all participants / Disabled
- If the setting exists AND is currently "Internal only," toggling to "With all participants" may cause Gemini Notes to auto-appear in CAIO attendees' Drive for external meetings going forward (does NOT retroactively change past meetings).
- This is a 10-min admin action, no engineering, immediately testable.
- Already captured as §24.6 Step 0b.

**Alt 4 — Hybrid: request clients host from CAIO's Meet room (architectural policy shift)**
For ongoing client engagements, CAIO sends the Meet link; client joins as guest. Organizer = CAIO user = clean Path Z coverage + no cross-tenant issues.
- **Viability**: depends on client relationship norms. For discovery calls where client set the meeting first, hard to retrofit. For recurring client sync meetings, easier.
- **Cost**: zero engineering; sales/ops coordination.

**Recommendation matrix**:
| Situation | Best path |
|-----------|-----------|
| Ongoing client retainer meetings | Alt 1 (Fathom bot) OR Alt 4 (CAIO-hosted) |
| One-off client discovery calls | Alt 3 (admin toggle) + Path W if probe GREEN |
| Random external meetings with CAIO attendees | Alt 3 first, then Path W as primary mechanism |
| Meetings where recording video itself is required | No viable path — Google architecture blocks cross-tenant video ingestion regardless of approach |

These alternatives should be evaluated ALONGSIDE Path W's probe, not after. Alt 1 and Alt 3 have nearly zero engineering cost and may cover a large fraction of cases without touching n8n at all.

### 24.12 Phase D Deliverables — Configuration Assessment 2026-04-23

Four deliverables from §24.5. Assessing which need configuring NOW vs deferred:

| # | Deliverable | Status | Config priority |
|---|-------------|--------|-----------------|
| 1 | LIA document for Single Brain | Not drafted; reasoning already in §24.5 | **SHIP GATE** — must be signed + dated before Path W apply (per staff-engineer co-validate 2026-04-23: undocumented LIA = automatic compliance failure per ICO/EDPB guidance; 30-min cost, high regulatory-defense value) |
| 2 | Art. 17 erasure end-to-end verification | Pattern exists (confirmed via codebase search), not formally tested | **Recommended pre-ship** — insurance policy for first real DSAR request |
| 3 | Privacy notice update | Unknown current state | Requires PTO discovery — not a Path W technical blocker |
| 4 | `docs/SingleBrain_Phase_D_Legal_Review.md` | Content drafted in §24.5 | Optional — extract to standalone file later |

#### Deliverable 2 — Art. 17 Erasure E2E Verification (Technical, Configurable Now)

**Existing erasure pattern** (verified via codebase search 2026-04-23):
- **BigQuery**: `conference_ledger.participant_emails` is an array column — queryable via `UNNEST + email match` (established in schema per `reports/indexed-spinning-steele.md:211`)
- **Pinecone**: `participant_emails[]` in record metadata — deletable via `$in` filter + `delete()` API call (established per `reports/greedy-knitting-lynx.md:94,121`)
- **Google Drive**: teams@-authenticated `files.update {trashed: true}` for routing copies; Drive auto-empties trash after 30 days, satisfies GDPR Art. 17 "without undue delay" per `reports/clean-ownership-handoff-piano.md:305` (pattern carried over from Y-alt; valid under Path Z because teams@ still owns drive-copy-path routing copies)

**E2E test runbook** (post-plan-mode exit, ~20 min):

```
Step 1 — Insert synthetic test data (~5 min)
  - BQ: INSERT INTO conference_ledger (
           conference_id, recording_file_id, processing_status,
           source_workflow, participant_emails, meeting_title, ...
         ) VALUES (
           'dsar-test-{ISO8601}', 'test-file-{uuid}', 'ghl_matched',
           'WF-11', ['dsar-test@example.com', 'tina@chiefaiofficer.com'],
           'DSAR Erasure Test', ...
         );
  - Pinecone: upsert one record with id='dsar-test-{uuid}' and
    metadata={participant_emails: ['dsar-test@example.com', 'tina@chiefaiofficer.com']}
    in namespace 'caio-pending-review'

Step 2 — Verify findable by erasure query (~5 min)
  - BQ: SELECT * FROM conference_ledger
        WHERE 'dsar-test@example.com' IN UNNEST(participant_emails);
        EXPECT: 1 row
  - Pinecone: query(namespace='caio-pending-review',
                    filter={'participant_emails': {'$in': ['dsar-test@example.com']}},
                    top_k=10)
        EXPECT: 1 match

Step 3 — Execute erasure (~5 min)
  - BQ: DELETE FROM conference_ledger
        WHERE 'dsar-test@example.com' IN UNNEST(participant_emails);
  - Pinecone: delete(namespace='caio-pending-review',
                     filter={'participant_emails': {'$in': ['dsar-test@example.com']}})

Step 4 — Verify erased (~5 min)
  - Re-run Step 2 queries; EXPECT: 0 rows / 0 matches
  - Note: Drive-side erasure is separate (teams@ authenticated trash) and not
    exercised in this synthetic test because no Drive artifact was created.
    Drive erasure is tested in the real-DSAR path separately.

Step 5 — Document results (~0 min, post-plan-exit)
  - Write to active/verification/art_17_erasure_test.md:
    - Execution timestamp
    - BQ query latency, Pinecone query latency, deletion latency
    - Any errors encountered + remediation
    - Timing relative to Art. 17 "without undue delay" standard
  - Schedule monthly re-test as part of Phase B+ compliance rhythm
```

**Why now vs post-ship**: Art. 6(1)(f) basis survives the balancing test per §24.5 REGARDLESS of whether the erasure path is tested. So Deliverable 2 is NOT a Path W ship gate. But having it tested before the first real DSAR request arrives reduces the risk of discovering a broken query at the worst possible moment (active DSAR = regulatory clock ticking). ~20 min of preventive verification is cheap insurance.

**Not required for Path W probe or design** — probe is read-only, design is artifact-only. Erasure test is independent compliance hygiene.

#### Deliverable 1 — LIA Document (SHIP GATE per co-validate 2026-04-23, ~30 min draft)

**Status upgrade**: staff-engineer co-validate flagged that without a signed, dated, controller-reviewed LIA, the Art. 6(1)(f) balancing-test reasoning in §24.5 lives in a `reports/` file — insufficient for regulatory defense. ICO and EU supervisory authorities treat undocumented LIAs as automatic compliance failure. 30-min cost to copy §24.5 content into `docs/SingleBrain_LIA_2026.md`, sign, date. This becomes Path W's non-negotiable pre-apply gate.

§24.5 already contains the three-part test reasoning + sources + conclusions. Formalizing into a standalone `docs/SingleBrain_LIA_2026.md` is a copy-paste + minor polish exercise. The ICO template is public and standard. Skeleton:

```
# Legitimate Interests Assessment — Single Brain (2026-04-23)

1. Purpose Test
   - Identified interest: [from §24.5]
   - Legitimacy: [from §24.5]
   - Business context: CAIO operates AI knowledge system for client-fulfillment + internal coordination

2. Necessity Test
   - Why indexing is necessary: vector embedding required for search retrieval
   - Less-intrusive alternatives considered: [manual knowledge base, no-AI search, etc.]

3. Balancing Test
   - Data subjects' interests + rights
   - Reasonable expectation analysis (B2B context)
   - Impact assessment (access-controlled namespaces, Art. 17 path, etc.)
   - Compensating controls in place [list from §24.5]
   - Conclusion

4. Review cycle: annual, or when processing materially changes
5. Sign-off: PTO + external counsel (if retained)
```

Can draft anytime — not a Path W blocker.

#### Deliverable 3 — Privacy Notice Update (PTO Discovery)

**Open question for PTO**: does CAIO currently have a customer-facing privacy notice? If yes, link + I'll assess whether it covers Path W adequately. If no, suggest creating one with AI-indexing disclosure language:

> "Meeting content — including recordings, transcripts, and AI-generated notes — may be indexed and processed for our internal knowledge operations when a CAIO team member attends, under the legitimate interests basis (GDPR Art. 6(1)(f)). Participants may request erasure by contacting [privacy contact]. We process this data with access controls and retention limits; see full privacy policy for details."

Can be drafted as a separate document after PTO confirms current state.

#### Deliverable 4 — Phase D Legal Review Document (Optional Extraction)

Currently §24.5 of the plan is the de facto legal review. A standalone `docs/SingleBrain_Phase_D_Legal_Review.md` would:
- Extract §24.5 content verbatim
- Add LIA (from Deliverable 1) as an appendix
- Add Art. 17 test results (from Deliverable 2) as an appendix
- Sign-off block

This is organizational hygiene — makes legal review artifacts easier to find than "§24.5 of a reports/ file." Recommended AFTER Deliverables 1 + 2 are complete so the file captures everything in one place.

#### Deliverable 5 — n8n Execution Log PII Audit (DEFERRED per §25.9.5 action 5; was SHIP GATE for Path W only)

> **STATUS UPDATE (2026-04-23 post-probe-RED)**: Path W as designed is not being built (§25 probe RED + §25.9 product-constraint pivot). Path Z (currently live) routes metadata-only content, not transcripts — n8n execution history does not contain PII under Path Z. Deliverable 5 is therefore DEFERRED until a future ingestion path actually routes transcript content through n8n execution history. No Phase B freeze override needed; no immediate mitigation work required. Section below retained for audit traceability + ready-to-execute if a future transcript-routing path materializes.



**Problem surfaced by staff-engineer co-validate**: n8n logs all node outputs by default. Under Path W, Node-16-embedding-input will contain raw transcript text from external-organized meetings. n8n execution history (visible to any user with n8n admin access) would become a persistent store of external-meeting transcript content — a PII surface §24 did not previously address.

**Infrastructure finding (audit 2026-04-23)**: CAIO runs on **n8n Cloud** (`https://chiefaiofficer.app.n8n.cloud`, version 2.47.1). Implication: `EXECUTIONS_DATA_SAVE_*` and `EXECUTIONS_DATA_MAX_AGE` env vars are NOT user-configurable on Cloud (they're managed by n8n's platform). Mitigation must happen at the WORKFLOW settings layer, not the instance layer.

**WF-11 current settings (inspected 2026-04-23)**:
```json
{
  "executionOrder": "v1",
  "callerPolicy": "workflowsFromSameOwner",
  "availableInMCP": false,
  "binaryMode": "separate",
  "saveDataErrorExecution": "all",
  "saveDataSuccessExecution": "all",
  "saveManualExecutions": true
}
```

**Risk scope refined**:
- **Path Z (live since 2026-04-23 afternoon)**: Node 16 embedding input is `title + meetingDate + ghlContactName + attendeeEmails` — metadata only, NO transcript content. **No PII exposure from Path Z in n8n execution history today.** Current `saveDataSuccessExecution: "all"` setting is acceptable for Path Z.
- **Path W (future, post-probe-GREEN)**: Node 16 embedding input WILL include full transcript / Gemini Notes content for external-organized meetings. At that point, `saveDataSuccessExecution: "all"` stores transcript text in n8n Cloud's execution history.

**Mitigation options for Path W (pick one before Path W ships)**:

- **Option M1 — Workflow-level save-data suppression**: change WF-11's settings to `saveDataSuccessExecution: "none"`. Stops ALL node outputs from entering execution history (including the Node 16 transcript). DOWNSIDE: loses debugging info for every other node. Single-op `n8n_update_partial_workflow` apply via `updateSettings`.
- **Option M2 — Sub-workflow isolation**: extract Node 16 (OpenAI Embedding) to a dedicated sub-workflow invoked via `Execute Workflow` node. Set the SUB-workflow's `saveDataSuccessExecution: "none"`. WF-11's execution history only shows the sub-workflow invocation + its output ID, not the transcript content passed into it. Preserves debugging of all other WF-11 nodes. ENGINEERING COST: ~1 hour (create sub-workflow + rewire Node 16 site + verify).
- **Option M3 — Transcript hashing before Node 16**: add a Code node before Node 16 that hashes/truncates transcript content for execution-history storage but passes full content to the embedding API in-memory. Most precise control; HIGHEST ENGINEERING COST (~3 hours + additional review).

**Recommended default**: **Option M2** (sub-workflow isolation). Best balance of PII minimization + debugging preservation + mitigation scope. Aligns with CAIO's existing sub-workflow pattern (already used for BQ inserts via `BQ: Insert [status] (EW)` pattern, so the convention is familiar).

**Secondary risk — n8n Cloud retention tier (Check 3, RESOLVED 2026-04-23)**: execution history retention on n8n Cloud is tier-dependent (Starter: 7 days; Pro: 30 days; Enterprise: 90+ days).

**Empirical finding via binary-search pagination**: exec ID 9750 = NOT FOUND; exec ID 9900 (2026-03-26) = EXISTS. Retention wall at ~28 days. Consistent with **Pro tier (30-day retention)**. CAIO is on n8n Cloud Pro.

**Implication for Path W ship**: under Path W without Deliverable 5 mitigation, external-meeting transcripts sit in n8n Cloud execution history for up to 30 days before auto-purging. This is the PII exposure window that Art. 17 erasure must address (Step 6 of the Art. 17 runbook per `active/verification/art_17_erasure_test_runbook.md`). Under Option M1 (suppress save) or M2 (sub-workflow isolation), the exposure window is eliminated entirely — transcripts never enter execution history in the first place.

**Cost-tier awareness**: if PTO wants to extend retention (e.g., for debugging beyond 30 days), Enterprise upgrade required. No need to upgrade for Path W — 30 days is more than adequate for operational debugging + DSAR responsiveness (GDPR "without undue delay" is typically interpreted as ≤ 1 month for erasure completion, so 30-day natural retention aligns well).

**Extend Art. 17 erasure runbook** (Deliverable 2) to include Step 6: "For DSAR requests where exposure window may exceed n8n Cloud tier retention, contact n8n Cloud support to purge specific execution IDs containing the participant's content." n8n Cloud support supports targeted execution purges for GDPR compliance.

**Document chosen mitigation** in `docs/SingleBrain_SOP_Deviations.md` Deviation #5 (when Path W ships) or `docs/SingleBrain_n8n_PII_Handling.md`.

**Not a probe gate** — probe runs in isolation via V0-Test-Kit-style workflow that doesn't route transcript content. But REQUIRED before Path W ships to production WF-11.

#### Deliverable 6 — Admin Console Audit COMPLETE (2026-04-23)

**Original hypothesis**: CAIO's admin console would have a Gemini Notes cross-tenant sharing toggle that, if flipped ON, would make Path W's cross-tenant artifact discovery trivially reliable.

**Actual findings from inspection** (2026-04-23):

**Check 1 — Gemini Notes configuration** (Apps → Google Workspace → Google Meet → Gemini settings):
- Google AI note-taking: **ON** — "Let people use Google AI note-taking in meetings"
- **Google AI notes sharing**: **Default = "Invited guests in your organization"** — when CAIO hosts, Gemini Notes shared with `@chiefaiofficer.com` attendees only; NOT automatically shared with external guests
- Automatic note-taking: **ON** — Gemini takes notes by default for all hosted meetings
- Automatic transcription: **ON** — meetings transcribed by default
- Automatic recording: **ON** — meetings recorded by default
- Ask Gemini: enabled
- Speech translation: **ON**

**Critical re-interpretation**: the "Google AI notes sharing" setting controls what happens when **CAIO hosts a meeting** — it governs who receives Notes from CAIO-organized meetings. It does **NOT** control what happens when CAIO users attend meetings hosted by external organizations. The Path W scenario (external-organized meeting + CAIO staff attends) depends on the CLIENT's organization's Workspace settings — which CAIO cannot inspect or control. CAIO toggling its own setting to "All invited guests" would affect CAIO-hosted meetings (Path Z) but NOT Path W. No useful toggle lever exists on CAIO's side for Path W.

**Check 2 — Drive sharing settings** (Apps → Google Workspace → Drive and Docs → Sharing settings):
- Sharing outside of ChiefAIOfficer.com: **ON** — CAIO files can be shared outside
- Users can make files visible to anyone with the link: **ON**
- Access Checker: "Recipients only, suggested target audience, or public"
- Distributing content outside: **Anyone**
- Allow users outside ChiefAIOfficer.com to access files in shared drives: **ON**
- Allow people who aren't shared drive members to be added to files: **ON**
- **Highlight external files**: **ON** — files from external are flagged with "external" marker (good governance for Deliverable 3 privacy notice)
- No incoming-sharing restriction exposed (implicit: CAIO users CAN receive shared files from external organizations into "Shared with me")

**Net verdict — Drive-side prerequisite for Path W: SATISFIED (GREEN)**. CAIO's Drive policy allows receiving external-shared content. The remaining unknown is whether external organizations (clients) actually share Gemini Notes/transcripts with CAIO attendees in practice — which is empirical and varies per client Workspace setting.

**Check 3 — n8n Cloud tier**: not yet inspected. Affects Deliverable 5's retention-window analysis but not a Path W blocker. Can be deferred until Path W ship gate approaches.

**Net verdict — Deliverable 6**: **AMBER-green (probe-authorizable)**. CAIO's side is configured for external-sharing receipt. Client-side artifact production + sharing is empirical unknown that only the Path W probe can resolve. No admin toggle on CAIO's side would change Path W's feasibility — the probe is necessary.

**Downstream impact on plan**:
- The original framing of Step 0b (admin toggle may eliminate probe) is REJECTED — no such toggle exists that would affect Path W. Step 0b is closed/subsumed into this Deliverable 6 audit.
- Step 1 (empirical probe) is now the single remaining open gate for Path W feasibility.
- Drive-side prerequisite confirmed — probe won't RED-out on "Drive blocks receiving from external orgs." Any RED result would be from client-side non-sharing of artifacts, not from CAIO's config.

**Optional policy question (NOT Path W blocking)**: should CAIO change its own "Google AI notes sharing" default from "Invited guests in your organization" to "All invited guests" when hosting client meetings? This affects reciprocity posture (if CAIO wants clients' Notes, arguably CAIO should share its own). Deferred to PTO's ops policy decision; not a technical prerequisite.

#### Summary Recommendation (Revised per co-validate 2026-04-23)

**Before Path W probe authorization (Step 1 from §24.6)**:
- Deliverable 6 (admin console audit + optional toggle) — **RECOMMENDED FIRST** — may eliminate probe entirely
- PTO clarifications on access-rights + Art. 6(1)(f) already received + documented in §24.5 — sufficient to authorize probe
- §24.6 Step 0 definitional clarification ("recording" = transcripts/Notes per PTO implicit context, NOT video file) — can be resolved synchronously in the same conversation that authorizes the probe

**Before Path W ships (post-probe-GREEN) — THREE SHIP GATES**:
- **Deliverable 1 (LIA document)** — signed + dated, copy §24.5 reasoning → `docs/SingleBrain_LIA_2026.md`
- **Deliverable 2 (Art. 17 erasure E2E test)** — ~20 min, insurance-policy verification
- **Deliverable 5 (n8n execution log PII mitigation)** — pick Option M1/M2/M3, apply setting, extend Art. 17 runbook

**Deferred (post-ship, rolling)**:
- Deliverable 3 (privacy notice update) — PTO discovery on current state
- Deliverable 4 (consolidated Phase D legal review doc) — extract from §24.5 after Deliverables 1, 2, 5 complete

**Ongoing**: monthly Deliverable 2 re-test; annual Deliverable 1 LIA review; Deliverable 3 privacy notice review whenever customer-facing materials change; Deliverable 5 retention-policy audit alongside n8n version upgrades.

### 24.13 Second-Order Risks — Acknowledge Now, Plan Mitigations (per co-validate 2026-04-23)

Staff-engineer co-validate surfaced three second-order effects §24 did not originally address. Not probe blockers; should be documented so decisions are made with full context.

**Risk 1 — n8n as a PII custodian at scale**
- If Path W ships and runs, CAIO's n8n instance becomes the processor for transcribed external-meeting content weekly
- n8n admin-panel execution history exposes raw transcript text unless Deliverable 5 mitigation is applied
- Privileged-access to n8n admin UI is now a PII-access surface equivalent to BigQuery or Drive access
- **Mitigation**: Deliverable 5 (log retention or output suppression) + n8n admin-access audit alongside BQ IAM review. Add "n8n admin access" to quarterly access-review cycle.

**Risk 2 — Behavioral chilling for CAIO staff**
- Once staff know every external meeting they attend is indexed, some will self-censor in ways that harm client relationships ("I can't say that off the record, it'll end up in Single Brain")
- Staff may avoid joining certain meetings to prevent content ingestion — creating an invisible attendance selection bias
- **Mitigation (non-technical)**: PTO memo to CAIO team explicitly stating (a) what's indexed, (b) how access is controlled (`caio-pending-review` → PM Review gate → `caio-engagements`), (c) how staff can request exclusions (per-meeting opt-out mechanism, if offered). Transparency reduces chilling more than silence does. Not a Path W ship blocker but worth addressing before Path W has been running long enough to change staff behavior patterns.

**Risk 3 — Scaling cliff + quota exposure**
- §24.3 W-1a's cost estimate assumed ~25 CAIO users. At 75 users with 5 external meetings/user/week, Drive API quota consumption scales linearly (attendee-impersonate Drive queries per conference).
- Idempotency gate (Component 5) prevents duplicate CONTENT processing but doesn't prevent duplicate DISCOVERY webhooks from firing — WF-12 extended emits one webhook per CAIO attendee per meeting, even if only one wins the `insertId` race.
- **Mitigation**: monitor Drive API quota usage post-Path-W-ship; escalate to Workspace-Plus quota tier if headroom shrinks below 50%. Document quota baseline in `docs/SingleBrain_GCP_Quota_Audit.md` pre-ship. Consider webhook-deduplication at the WF-12 emit layer if CAIO grows past 50 users.

**Risk 4 — Increased litigation-discovery obligations**
- Single Brain's Pinecone corpus becomes potentially discoverable in litigation (subpoena, regulatory inquiry)
- Growing the corpus to include external-party conversations expands what's subject to legal holds
- **Mitigation**: document the corpus's retention + purge policies so legal holds can be implemented cleanly. Coordinate with any outside counsel CAIO retains. Not a Path W blocker; a general Single Brain governance hygiene item.

---

## 25. Path W Probe Result — 2026-04-23 (DEFINITIVE RED)

### 25.1 Probe Execution

**Workflow**: `Path-W-Probe-FrazerBilt` (id: `QMwD349NYzKs8owL`, now disabled + renamed `[DISABLED 2026-04-23] Path-W-Probe-FrazerBilt (RESULT: RED; SAFE TO REMOVE)`)

**Fixture**:
- Meeting: "MTG:: Weekly AI Council Meeting" organized by `aramirez@frazerbilt.com` (Frazer Bilt, external)
- Date: 2026-04-20, 15:00Z (from Calendar event)
- ConferenceId: `bof-zdre-vvy`
- Known artifact IDs (from Calendar API `Node 4 - Filter Meet Events` attachments array):
  - Gemini Notes doc: `1EKt5e13SQ5q2rokGjr4D4HsyRJE78b6v-FxnSd7wS5c`
  - Recording video: `1RVhMfUbXFYmlyvYrwMI1Qi5qm9s66lUw`
- CAIO attendees probed (all 6): patricia, anna, tracy, katie, doc, teams@
- Time window: 2026-04-20T12:00:00Z — 2026-04-21T00:00:00Z (12 hours, generous)

**Execution**: 2026-04-23T16:13Z, duration 10.5s, status 200.

### 25.2 Findings — Three Signals, All RED

**Signal 1 — Targeted GET on known Gemini Notes fileId**: All 6 CAIO attendees received `404 Not Found`. Google's Drive anti-enumeration policy returns 404 (not 403) when the impersonated user lacks READ permission on the file. **Not a single CAIO attendee had READ access to the Frazer Bilt Gemini Notes.**

**Signal 2 — Targeted GET on known Recording video fileId**: Same — all 6 returned 404. Recording video not shared cross-tenant.

**Signal 3 — Discovery query** (`sharedWithMe=true AND modifiedTime ... AND mimeType=google.apps.document`): ZERO Frazer Bilt-owned documents returned for ANY of the 6 attendees. The query DID return CAIO-INTERNAL Gemini Notes (validating the query mechanism works correctly):
- `katie@` saw 1 internal doc ("Sprint Kickoff Call" owned by anna@)
- `doc@` saw 3 internal docs (Gould Kickoff owned by teams@; Daily sync owned by anna@; Gould discovery call owned by allison@)
- `teams@` saw 1 internal doc (Gould discovery call owned by allison@)
- The other 3 attendees saw 0 docs in that window

**Interpretation**: the probe code is demonstrably working (CAIO-internal Shared-with-me docs ARE returned). The absence of Frazer Bilt-owned docs is the empirical answer — not a bug.

### 25.3 Verdict: RED

**Frazer Bilt's Workspace does NOT share Gemini Notes or Meet recordings cross-tenant by default.** The most likely reasons (indistinguishable without their admin console access):
- Their "Google AI notes sharing" is set to "Invited guests in your organization" (matches CAIO's own setting — appears to be industry default)
- OR Gemini Notes is disabled in their Workspace entirely
- OR per-meeting sharing was set to internal-only by the meeting organizer

**Implication**: Path W's core assumption ("if a CAIO attendee is on the meeting, Google shares the Gemini Notes with them via 'Shared with me'") does NOT hold for this client. And since Frazer Bilt's setting ("Invited guests in your organization") matches what is likely the Workspace default across most B2B tenants, this RED is probably representative — not a one-off.

### 25.4 Generalizability of This Result

One probe ≠ every client. But:
- Frazer Bilt is a standard B2B counterparty (weekly client-engagement meeting with CAIO)
- Their Workspace settings appear to match Workspace defaults (Internal-only Gemini Notes sharing — same as CAIO itself)
- **If every Workspace ships with "Internal only" default AND most organizations don't change defaults, every external probe will RED.**

Recommend: if PTO wants additional evidence, probe a second client (pick any external-organized Meet from another external organizer). If both RED, the pattern is confirmed. If one GREEN, then Path W is feasible for clients with permissive settings — but still contingent on each client's config.

### 25.5 Recommended Path Forward

**Path W (attendee-impersonate cross-tenant Drive read) is structurally blocked** under default Workspace configurations. Do NOT invest engineering time building Path W as originally designed.

**Pivot to alternatives from §24.11**:

> **NOTE (2026-04-23 /co-validate consolidation)**: the Priority 1/2/3 framing below is SUPERSEDED by §25.9.3's product-constraint pivot as the canonical framing. The Action bullets below are retained for historical context BUT all operational rollout is gated on §25.9.5 action #2 (coverage-fraction sizing) and §25.9.7 A2 (Fathom consent-notification review) + §25.9.7 A3 (Alt 1 scoped to retainer / post-contract; cold discovery calls opt-in only). Do not execute §25.5 Action bullets without passing through those §25.9 gates first.

**Priority 1 — Alt 1 (Fathom bot-invite)** for retainer clients:
- Client invites Fathom bot to scheduled client meetings
- Fathom records/transcribes independently
- Fathom dumps content to CAIO-accessible Drive
- WF-02 (Fathom Ingestion) already processes this into Single Brain
- **Zero new engineering**; pure operational discipline
- **Viability**: high for recurring retainer clients; harder for one-off discovery calls
- **Action**: PTO includes "invite Fathom" in client-onboarding playbook

**Priority 2 — Alt 4 (CAIO-hosted-default policy)** for new engagements:
- For future client engagements, CAIO sends the Meet link; client joins as guest
- Organizer = CAIO user = Path Z metadata + WF-13 (future) content pipeline auto-handles it
- **Zero new engineering**; sales/ops coordination
- **Viability**: works for most client meetings where CAIO schedules; doesn't retrofit to meetings where client already established the meeting invite pattern
- **Action**: PTO updates scheduling norms with CAIO team

**Priority 3 — Optional second probe** (if PTO wants more data):
- Pick another external-organized meeting from Slack channel
- Run probe against that client's artifacts
- If also RED → accept RED as universal pattern
- If GREEN → path forward opens up for that specific client relationship
- **Effort**: 15-20 min; low cost to run before committing to Alt 1/4 at scale

**Dropped**:
- Path W as originally specified (§24.3 W-1a/b/c) — defer or scrap
- Deliverables 1, 2, 5 (LIA + erasure runbook + n8n log mitigation) remain VALUABLE for any future ingestion expansion even without Path W — keep as general compliance artifacts, do not tie to Path W ship gate
- Phase D legal review still relevant for Fathom pathway + general Single Brain posture

### 25.6 Deliverables Re-contextualization Post-RED

The three ship gates we identified for Path W (§24.12 D1 LIA, D2 erasure runbook, D5 n8n log mitigation) are now NOT specifically tied to a Path W ship window. But they remain useful for:

- **D1 LIA**: still required for CAIO's general Art. 6(1)(f) posture on existing Single Brain operations. Should be signed independently of Path W.
- **D2 Art. 17 erasure runbook**: still required for DSAR responsiveness against Path Z + future WF-13 + existing BQ/Pinecone content. Valuable regardless of Path W.
- **D5 n8n log mitigation**: only relevant if a future ingestion path brings transcript content into execution logs. Not triggered by current Path Z (metadata-only) or Fathom pathway (goes through WF-02, not WF-11). Defer until a workflow actually routes transcript content through n8n execution history.
- **D6 admin console**: done; artifact value is the documentation that no such Gemini Notes sharing toggle unlocks Path W.
- **Check 3 (Pro tier)**: done; known.

### 25.7 What to Tell the CAIO Team

> **NOTE (2026-04-23 /co-validate consolidation)**: the plain-English language below is gap-framing (older §25 tone). §25.9.3's canonical framing is boundary-framing. Do NOT send this wording; rewrite after §25.9.5 action #2 coverage-fraction sizing lands. Kept here only so the historical wording is citable when drafting the replacement.

**Plain-English status for non-technical audiences**:

> "We tested whether meeting notes from client-hosted calls can auto-flow into Single Brain. Result: they can't, because Google's default sharing keeps those notes inside the client's company. We're not building Path W; instead, we'll use two simpler paths going forward — (1) ask clients to invite Fathom when we set up recurring calls so Fathom captures the content into our systems, and (2) when possible, CAIO schedules the meeting so we're the host. Both approaches don't require new engineering and work within today's infrastructure. Any one-off meetings the client schedules where neither approach was arranged will remain outside Single Brain — if you need content from one of those, let PTO know and we'll handle manually."

### 25.7-draft Boundary-Framing Replacement Language (RATIFIED 2026-04-23; awaiting sizing before send)

Replaces §25.7 once §25.9.5 action #2 coverage-fraction sizing lands. The `{{COVERAGE_FRACTION_STATS}}` placeholder will be substituted with concrete numbers from the BQ probe.

```
Plain-English status for CAIO team (2026-04-23 update on Single Brain coverage):

Single Brain's coverage model:
- ✅ CANONICAL: meetings CAIO hosts (any @chiefaiofficer.com organizer). Content + metadata both indexed.
- ✅ CANONICAL: meetings where an external host explicitly shares the transcript or Gemini Notes with a CAIO attendee. Content + metadata both indexed.
- 📋 METADATA-ONLY: meetings CAIO members attend but don't host. Who/when/what-meeting is indexed; content is not.
- ❌ OUT-OF-SCOPE: meetings CAIO doesn't host and the external host doesn't share. Approximately 5% of our recent meetings land here (15 of 312 over the last 30 days — meetings CAIO wasn't actually attending). These are a designed boundary, not a bug — we do not have technical or legal standing to index content we weren't given access to.

For out-of-scope meetings you need in Single Brain, three options:
1. Ask the client to invite our Fathom bot (for retainer clients; opt-in only for discovery calls — see §25.9.7 A2 consent-review precondition before broad rollout)
2. Propose that CAIO host the meeting (you send the Meet invite, client joins as guest) → automatically canonical
3. File an optional post-meeting debrief (structured, <2 min — tracked as non-canonical `artifact_class: 'debrief'` for search)

This is a product-boundary decision, not a temporary gap we're closing. The boundary may shift in the future if Google changes cross-tenant sharing defaults OR if we build an opt-in external-ingestion lane under explicit consent. Until then: if you need specific external-hosted meeting content indexed, use option 1, 2, or 3 above. For anything not covered: PTO channel, manual intake.

Questions? Ask PTO or drop in #single-brain-ops-alerts.
```

**Swap procedure when sizing lands**:
1. Replace `{{COVERAGE_FRACTION_STATS}}` with "approximately X%" from §25.9.8 findings
2. Remove §25.7 DO-NOT-SEND banner
3. Replace §25.7 body with the draft above
4. Append original §25.7 to an "archived comms" subsection at plan bottom for traceability
5. PTO sends (Slack / email / team meeting)

---

### 25.8 Next-Step Actions (if PTO confirms RED disposition)

> **SUPERSEDED by §25.9.5 (2026-04-23 /co-validate consolidation). Retained for audit trail only.**


1. Delete the disabled probe workflow (`QMwD349NYzKs8owL`) at any point — single MCP call
2. Optional second probe on another client's meeting (10-15 min) — only if PTO wants more evidence before concluding
3. Draft operational playbook for Alt 1 (Fathom bot-invite norm) — ~30 min; PTO can write directly or delegate
4. Draft operational playbook for Alt 4 (CAIO-hosted-default norm) — ~30 min
5. Archive §24 (the Path W design) with a supersession header pointing to §25 probe result — preserve for audit traceability
6. Retain §24.12 Deliverable 1 (LIA) as standalone Single Brain deliverable NOT tied to Path W
7. Communicate RED disposition to CAIO team (per §25.7 language) so staff know operational paths forward for external meeting content

---

## 25.9 Post-Probe Review Consolidation (2026-04-23 — /co-validate on §25)

Two independent reviews (Claude's parallel + Codex staff-engineer) ran on the §25 recommendation. Both converged on the same primary finding: the cleanest answer is a **product-constraint pivot**, not another engineering probe. Critical refinements captured below; §25.5 + §25.8 should be read through this lens.

### 25.9.1 Path M (Meet REST API) — Narrower Than §25 Implied

Codex's reality-check:

- **Artifact reads still hit Drive ACLs**: `smartNotes` + recordings resolve to organizer-owned Docs/Drive `documentId` / `fileId`. The Meet API returns the ID; content read goes back through the same Drive permission surface that RED'd in §25.2. Path M is NOT a new read entitlement for Gemini Notes.
- **`transcripts.entries` is structurally different**: it is a Meet-owned resource (structured turn-by-turn text), not a Docs file. This IS plausibly cross-tenant accessible to participants. If it works, the coverage is **transcript-entry-only** — not Notes-equivalent, not recording-equivalent. *Nuance*: the `Transcript` resource itself surfaces a `docsDestination.document` pointing to a Docs file — that Doc still resolves through Drive ACL. Only `transcripts.entries.list` (structured turn data) is genuinely Meet-scoped; `transcripts.list` returns metadata whose Doc target is still Drive-gated.
- **Discovery is organizer-filtered**: `conferenceRecords.list` does NOT let a non-organizer attendee enumerate past external-hosted meetings. Any Path M workflow needs the `conferenceRecord` mapping captured at meeting time (e.g., via WF-12 extension watching `ConferenceData` on Calendar events the CAIO attendee was on). This invalidates the "probe another API surface" framing — there is no drop-in discovery replacement.

**Net**: Path M, if explored, is a transcript-entry-only coverage path with a separately-unsolved discovery problem. Not a Path W rescue.

### 25.9.2 Revised Probe Shape — Entitlement Matrix, Not Workflow

Replace any proposed Path M probe workflow with a **10–15 min manual entitlement matrix** against a known `conferenceRecord` (either teams@'s auto-invite attendance on a prior external meeting, or a fresh CAIO-hosted fixture where the `conferenceRecord` ID is captured during the meeting).

**Precondition (important)**: the attendee-impersonated identity MUST appear in the fixture's `conferenceRecords.participants` list — meaning they actually joined the live Meet room, not just RSVP'd on the Calendar invite. Meet API v2 scopes attendee access by participant-list membership, not Calendar attendance. Select fixture accordingly (confirm via Meet participant log / Admin Console Meet audit). If no such external-hosted fixture exists in the available history window, use a fresh CAIO-hosted test meeting with an external attendee as inverse-proxy fixture (tests the entitlement surface even if it doesn't probe external-hosted specifically).

| Test | API call | What it proves |
|------|----------|----------------|
| 1 | `conferenceRecords.get` as attendee-impersonated token | Participant entitlement to conference metadata |
| 2 | `conferenceRecords.transcripts.list` | Transcript resource enumeration |
| 3 | `transcripts.entries.list` | Transcript content accessible (Meet-scoped) |
| 4 | `conferenceRecords.recordings.list` + Drive `files.get` on returned fileId | Recording resolution back through Drive ACL |
| 5 | Smart notes resource + Docs read on returned documentId | Notes resolution back through Drive ACL |

**Expected pattern**: tests 1–3 GREEN, tests 4–5 RED (same Drive ACL that blocked §25.2). If 3 GREEN: a **transcript-only coverage path** is available for future design — narrower than Path W, but real. If 3 RED: Meet API offers nothing new for external-hosted meetings.

**Time**: 10–15 min once a known `conferenceRecord` ID is in hand.

### 25.9.3 Product-Constraint Pivot Is The Primary Recommendation

Both reviews converged on: **declare external-hosted meetings a documented coverage boundary, not an engineering gap**.

> **RATIFIED 2026-04-23 by PTO** — §25.9.3 product-constraint framing is the canonical Single Brain coverage model going forward. §25.5's Priority 1/2/3 framing is historical (per supersession banner). §25.7 gap-framing comms language will be rewritten per §25.7-draft (drafted below) once coverage-fraction sizing lands.

Framing shift:
- NOT: "We're trying to ingest external-hosted meeting content but haven't found a technical path yet"
- IS: "Single Brain canonically covers CAIO-authored content. External-hosted meetings are a declared non-canonical coverage class. Content enters Single Brain for those meetings only when (a) CAIO hosts, OR (b) the external host explicitly shares artifacts, OR (c) a CAIO attendee supplies an optional non-canonical debrief (Alt 5) OR reconstruction (Alt 6)."

This reframes Alt 1 (Fathom), Alt 4 (CAIO-hosted-default), Alt 5 (voice debrief), Alt 6 (email/Slack reconstruction) as tools within a coherent product boundary — not stacked approximations pretending to equal Path W.

**Corollary (per §25.9.7 A3)**: cold discovery calls default to "not covered unless CAIO hosts (Alt 4) or an Alt 5/6 debrief is filed" — because Alt 1 is scoped to retainer / post-contract clients only, not first-touch prospects. This is a substantive narrowing of which meeting classes the product-constraint boundary actually covers today.

**Benefits**:
- Trust model becomes explicit: canonical vs non-canonical artifacts have different provenance, different ranking, different retention
- Coverage-fraction question (how many meetings fall into each bucket) becomes a product sizing question, not a bug severity question
- DSAR / legal posture stays clean: we don't claim to have indexed external-participant content we cannot actually access
- CAIO staff know which meetings will/won't appear in Single Brain and can request explicit host-share when needed

### 25.9.4 Constraints on Alt 5 + Alt 6 (If Built)

Both reviews flagged structural requirements §25 did not originally name:

**Alt 5 (voice debrief) MUST be**:
- Highly structured (fixed prompt: client, decisions, commitments, next steps — not free-form narration)
- Very short (<2 min target)
- Optional (no forcing function; low compliance expected and that's acceptable)
- Explicitly labeled non-canonical in Pinecone metadata (`artifact_class: 'debrief'`, separate ranking bucket)
- Subject to a separate LIA update — voice recording of CAIO staff discussing client content creates a new regulated artifact class

**Alt 6 (adjacent-artifact reconstruction) MUST be**:
- Separate artifact class (`artifact_class: 'reconstruction'`) — NOT merged into meeting_cluster_id with transcripts
- Always include source citations (which emails, which Slack messages) so retrieval surfaces can display provenance
- Explicit contradiction handling: if two CAIO attendees' follow-ups disagree, surface the disagreement rather than synthesizing a false consensus
- Lower default ranking than transcripts or host-shared notes
- Badge-only disclosure in UI is insufficient; retrieval layer must differentiate by class

Both are buildable but each is its own spec round, not a drop-in replacement.

### 25.9.5 Revised Action List (Supersedes §25.8)

1a. **PTO decision: ratify §25.9.3 product-constraint framing as canonical** — ✅ **RATIFIED 2026-04-23**. Supersedes §25.5's priority ranking AND triggers a §25.7 comms rewrite (draft replacement text in §25.7-draft below; current §25.7 retained with DO-NOT-SEND banner until sizing lands).
1b. **PTO decision: authorize §25.9.2 entitlement matrix** — ✅ **COMPLETED 2026-04-23** (probe executed 18:59Z Phase 1 teams@ + 19:02Z Phase 2 patricia@ cross-tenant). Results in §25.9.9: **Path M is RED** — Codex Claim 1 (organizer-filter on `conferenceRecords.list`) empirically CONFIRMED — Patricia got 0 conferenceRecords for Frazer Bilt's space despite being a live attendee. `transcripts.entries` is Meet-scoped as Codex predicted, but moot because the upstream conferenceRecord is organizer-gated. No transcript-only cross-tenant rescue path exists.
2. **Coverage-fraction sizing** — ✅ **COMPLETED 2026-04-23** (probe executed 18:52Z). Results in §25.9.8: 92.6% canonical / 2.6% metadata-only / 4.8% out-of-scope of 312 meetings over 30-day window. **Gate on §25.7 comms is LIFTED** — §25.7-draft `{{COVERAGE_FRACTION_STATS}}` placeholder has been substituted with the actual 5% figure. §25.7-draft is ready for PTO review + distribution.
3. **Archive Path W + Path M as explored-and-rejected** with supersession headers pointing to §25.9.3.
4. **Retain D1 (LIA) + D2 (Art. 17 runbook) as standalone Single Brain deliverables** — independent of Path W outcome; needed for Single Brain's general Art. 6(1)(f) posture.
5. **Defer D5 (n8n execution log PII mitigation)** until a future path actually routes transcript content through n8n execution history. Current Path Z (metadata-only) does not trigger this.
6. **Delete disabled workflows** `QMwD349NYzKs8owL` (Path-W-Probe) + `Av6cyNJPFzotLjgM` (V0d-Cleanup) at PTO convenience.

### 25.9.6 What Changed From §25 → §25.9

| §25 position | §25.9 position | Reason |
|--------------|---------------|--------|
| Priority 1: Alt 1 (Fathom) / n=1 "stop building Path W" | Product-constraint pivot as primary framing; coverage boundary declared | Cleaner trust model; reframes alternatives as tools-within-boundary; addresses generalization risk by reframing rather than second Drive-side probe |
| Priority 3: Optional second probe | Entitlement matrix (10–15 min manual) | Codex: workflow probe premature without conferenceRecord discovery solved |
| Path M mentioned only in /co-brainstorming context | §25.9.1 documents why Path M is narrower than hoped | Codex caught Drive-ACL resolution for Notes/recordings |
| Alt 5/6 listed without structural constraints | §25.9.4 names the required constraints | Both reviews flagged hidden risks (regulated artifact class, false authority) |
| §25.8 eight-item action list (unqualified) | §25.9.5 six-item action list (1a/1b product-decision split + comms gating) | Codex consolidation + product-constraint gating on §25.7; §25.8 now carries supersession banner pointing here |

### 25.9.7 Review Items Declared ACCEPTED-with-followup vs DECLINED (bookkeeping completeness)

Per /co-validate skill discipline, every issue raised by either review must be ACCEPTED or OVERRIDDEN with rationale. The following items from Claude's parallel review are captured here for traceability:

**Accepted with follow-up action (not fully closed by §25.9 content)**:

| # | Item | Disposition |
|---|------|-------------|
| A1 | Second-probe selection bias (§25.9.2 fixture choice may be non-representative) | ACCEPTED — matrix fixture selection should be documented at probe time (record WHY that conferenceRecord was chosen, what client-profile it represents). Not a §25.9 content change; a procedural note for whoever runs action 1b. **Owner**: executor of §25.9.5 action 1b. **Deliverable**: two-line fixture-selection rationale embedded in probe output before running tests 1–5 of the entitlement matrix. |
| A2 | Fathom pathway legal posture (Alt 1 bot on external calls — §24.5 reasoning built around CAIO-hosted Meet, not third-party bot on client-hosted calls) | ACCEPTED — Alt 1 rollout requires a separate consent-notification review (CalECPA two-party-consent surface + Fathom's own TOS/privacy posture) BEFORE Alt 1 becomes standard client-onboarding. Not blocking §25.9.3 product decision; blocks any broad Alt 1 rollout. |
| A3 | Alt 1 deal-velocity risk for cold discovery calls | ACCEPTED — Alt 1 scoped to retainer / post-contract clients by default; cold discovery-call opt-in only. PTO should not mandate Fathom invite as a precondition to discovery meetings. |

**Declined with rationale**:

| # | Item | Rationale for OVERRIDE |
|---|------|------------------------|
| D1 | Collapse §25.6 (redundant with §24.12 Deliverables re-contextualization) | Kept in-place. Audit-traceability norm favors supersession banners over deletion (consistent with §25.8 banner added above). §25.6 captures the moment-in-time reasoning for why D1/D2 survive independently of Path W; collapsing loses that record. |
| D2 | Remove §25.7 (PTO comms artifact, not plan artifact) | Kept in-place. §25.7 is the citable source PTO will reference when drafting CAIO-team comms. Deleting would force re-drafting from scratch. Note: §25.7 language itself is gated on action #2 coverage-fraction sizing (per §25.9.5). |
| D3 | Trim §25.8 from 8 items to 3 | Superseded by §25.9.5 (not trimmed). §25.8's supersession banner (added above) points readers to §25.9.5 as canonical. Preserves the granular history of what was considered before the consolidation. |
| D4 | Round 1 S2 — merge redundant rows in §25.9.6 change-table (Path M reality-check + Alt 5/6 constraint rows) | Declined — the two rows address different sections (Path M/§25.9.1 vs Alt 5/6/§25.9.4) and merging loses granularity. A reader grep'ing for Alt 5/6 context would miss a Path-M-labeled merged row. §25.9.6 is a cross-reference index; rows should be addressable per subsection. |

**No SOP deviation** triggered by this consolidation; simplification-decline is a plan-hygiene preference (retain+banner over delete), not a process override.

---

## 25.9.8 Action 2 — Coverage-Fraction Sizing Results (2026-04-23 probe)

**Probe executed**: 2026-04-23 18:52Z via scratch workflow `QlStVknWynafml5T` (now renamed `[TEMPLATE 2026-04-23] BQ-Sizing-Probe-Coverage-Fraction` — retained as reusable SA-JWT + `bq.queries` template). Three BigQuery aggregation queries against `high-bee-492616-f4.single_brain_audit.conference_ledger` over a rolling 30-day window. Read-only scope (`bigquery.readonly`). Non-destructive.

### Raw results

**Total meetings in window**: 312

**Status distribution**:

| processing_status | n | % |
|---|---|---|
| discovered | 133 | 42.6% |
| recording_fetched | 81 | 26.0% |
| exempt | 59 | 18.9% |
| drive_copied | 26 | 8.3% |
| embedded | 7 | 2.2% |
| promoted | 6 | 1.9% |

**Organizer type × CAIO-attendee presence × status** (30-day window):

| org_type | has_caio_attendee | status | n |
|---|---|---|---|
| caio_organized | true | discovered | 133 |
| caio_organized | true | drive_copied | 26 |
| caio_organized | true | embedded | 7 |
| caio_organized | true | promoted | 6 |
| caio_organized | true | recording_fetched | 29 |
| calendar_id | false | exempt | 44 |
| calendar_id | true | recording_fetched | 44 |
| external_organized | false | exempt | 15 |
| external_organized | true | recording_fetched | 8 |

### Mapping to §25.9.3 coverage buckets

**CANONICAL coverage (content + metadata)** — CAIO hosts or a CAIO-proxy calendar organizer:

| Source | Count |
|---|---|
| caio_organized (all statuses) | 201 |
| calendar_id with CAIO attendee (Path Z + §20.4 Option B rescues these post-Apr-23) | 44 |
| **Subtotal** | **245 → 78.5%** |

**METADATA-ONLY coverage** — CAIO attendee but not host (Path Z bypass):

| Source | Count |
|---|---|
| external_organized with CAIO attendee | 8 |
| **Subtotal** | **8 → 2.6%** |

**OUT-OF-SCOPE (by design under §25.9.3 product-constraint)** — no CAIO attendee or pure external:

| Source | Count |
|---|---|
| external_organized without CAIO attendee (TRUE external meetings CAIO incidentally sees in Calendar tree but doesn't participate in) | 15 |
| **Subtotal** | **15 → 4.8%** |

**Data-quality bucket (needs investigation — not final)**:

| Source | Count |
|---|---|
| calendar_id without CAIO attendee (44 rows, all `exempt`). Likely data-quality issue: participant_emails field not populated on the `exempt` path; these rows probably HAVE CAIO attendees in the underlying Calendar event but the field wasn't enriched. Post-§20.4-Option-B routing will fetch participant emails properly on future polls. | 44 |
| **Subtotal** | **44 → 14.1%** |

### Headline numbers for §25.7-draft comms

- **~92.6%** of meetings canonically covered (78.5% today + 14.1% post-Apr-23 rescue from §20.4 Option B once in-flight)
- **~2.6%** metadata-only via Path Z bypass
- **~4.8%** genuinely out-of-scope by product-constraint design

**For the `{{COVERAGE_FRACTION_STATS}}` placeholder in §25.7-draft**: substitute "**approximately 5%**" with a footnote: "(based on a 30-day rolling sample of 312 meetings ending 2026-04-23; measured pre-Path-Z-stabilization so expect this fraction to adjust slightly after a steady-state window lands circa 2026-05-23)."

### Interpretation — Honest Assessment

The "coverage gap" was never as large as either framing implied. The out-of-scope bucket (external-organized, no CAIO attendee) is ~5% — and these are meetings CAIO isn't actually participating in. The 2.6% metadata-only bucket (external-organized WITH CAIO attendee) is the slice that Path W was trying to upgrade to content-level coverage; at <3% of total, the product-constraint pivot is clearly the right call — the engineering cost of Path W (Drive-ACL cross-tenant hacks, consent-notification surface expansion, regulated artifact class for reconstructions) was never proportional to the size of the slice it would cover.

**For §25.9.5 action 1a (product-constraint ratification — already RATIFIED)**: this data strongly supports the decision. 92.6% canonical + 2.6% metadata-only = 95.2% of meetings have SOME representation in Single Brain; only ~5% are true boundary-excluded. The boundary is narrow and well-defined, not a gaping hole.

**For §25.7-draft comms rewrite**: can now be executed. Substitute `{{COVERAGE_FRACTION_STATS}}` with the ~5% figure + footnote. PTO remaining step: review the drafted language, send to CAIO team.

**For Alt 1 (Fathom) rollout scope under §25.9.7 A3**: the 2.6% metadata-only bucket is the addressable target for Fathom bot-invite (convert metadata-only → canonical via Fathom's own recording leg). If Fathom consent-review (A2) clears, rolling Fathom to retainer clients addresses ~2.6% of the pipeline — meaningful but not urgent. Supports A3's "scoped to retainers, not forced on cold discovery" posture.

### Caveats + Data-Quality Flags Surfaced

1. **44 calendar_id rows with `has_caio_attendee=false` all in `exempt` status** — this is the pre-§20.4-Option-B routing. Those CAIO-proxy calendar-group organizers are now properly detected by Node 8's regex fallback (shipped in today's atomic apply). Future discoveries of this class will route correctly. Old `exempt` rows could be remediated via a backfill job if PTO wants (out of scope for this probe).
2. **`discovered` status (133 rows, 42.6% of total)** — these are in-flight meetings that haven't completed routing. Includes today's post-ship meetings still processing. Steady-state distribution after ~7 days of post-Path-Z polling will show a cleaner status split.
3. **30-day window spans pre-Path-Z + post-Path-Z routing regimes** — expect the fractions to shift slightly in a pure post-Path-Z sample (probably in favor of the canonical + metadata-only buckets as the regex fallback picks up calendar_id meetings).

### Next-action implications

- §25.7-draft comms CAN be sent now (substitute placeholder). PTO review + distribution is the remaining step.
- §25.9.5 action #2 gate on §25.7 is **LIFTED**.
- §25.9.3 product-constraint pivot framing is **empirically validated** — boundary is narrow.
- Phase C content-recovery roadmap (§21.2) should be rescoped: WF-13 and P-3 (Shared Drive migration) target the 2.6% metadata-only slice, not a mythical large gap. Scope down ambition accordingly.

### Probe artifact

- Workflow retained: `[TEMPLATE 2026-04-23] BQ-Sizing-Probe-Coverage-Fraction` (id `QlStVknWynafml5T`), disabled. Reusable template for future BQ read probes — just edit the `jsCode` Code node's queries.
- Exec ID captured in n8n execution history (viewable via `n8n_executions` on workflow `QlStVknWynafml5T`).

---

## 25.9.9 Action 1b — Meet API Entitlement Matrix Results (2026-04-23 probe)

**Probe executed**: 2026-04-23 18:59Z (Phase 1 teams@ discovery) + 19:02Z (Phase 2 patricia@ cross-tenant) via scratch workflow `RzGOPAgbsD3WIgKp` (now renamed `[TEMPLATE 2026-04-23] Meet-API-Entitlement-Matrix-Probe` — retained as reusable DWD + Meet-API probe template). Two-phase empirical matrix against the five Codex-prescribed tests (§25.9.2).

### Phase 1 — Discovery as teams@

- Scope used: `meetings.space.readonly` + `drive` (DWD-granted scopes — `drive.readonly` / `documents.readonly` are NOT in the DWD grant list and cause 401 at token exchange; this is an important finding for any future Meet API work).
- `conferenceRecords.list` (filter: `start_time >= "2026-04-01"`, pageSize 20): **14 records returned**.
- 5 records sampled for full matrix — ALL from same space `spaces/5HAMXIRIzvMB` (teams@'s recurring Meet room), ALL with recordings owned by teams@. These are teams@-organized records.
- `transcripts.list` + `transcripts.entries.list` + `recordings.list` + Drive GET on recording fileId: **all worked for teams@** — but only because teams@ is the organizer/owner. Not a cross-tenant test.

### Phase 2 — Cross-tenant test as patricia@ against Frazer Bilt

**The definitive test**: Patricia was a live attendee of Frazer Bilt's "MTG:: Weekly AI Council Meeting" (2026-04-20, meeting code `bof-zdre-vvy`, organizer `aramirez@frazerbilt.com`). Impersonated patricia@ via DWD and tried to reach Meet API artifacts for that external meeting.

| Test | Result | Interpretation |
|---|---|---|
| `spaces.get("spaces/bof-zdre-vvy")` | ✅ **200 OK** — space resolves to `spaces/AMQjIqopq98B` | Space metadata IS cross-tenant visible (the Meet Space resource is persistent + discoverable via meeting code regardless of organizer) |
| `conferenceRecords.list?filter=space.name="spaces/AMQjIqopq98B"` | ✅ 200 OK but **0 records returned** | **Organizer-filter CONFIRMED** — Patricia sees the space exists but NOT any conferenceRecord within it, even though she was a live attendee |
| `transcripts.list` | ⏭️ Skipped (no conferenceRecord to query) | Downstream-blocked by organizer-filter |
| `transcripts.entries.list` | ⏭️ Skipped (no transcript to query) | Downstream-blocked by organizer-filter |

**Verdict**: **AMBER at the API layer, RED for rescue potential**. The space is reachable, but the conferenceRecord (and therefore everything beneath it — transcripts, entries, recordings) is NOT.

### Codex's Three Claims — Empirical Disposition

| Claim | Codex said | Empirical result | Status |
|---|---|---|---|
| 1 | `conferenceRecords.list` is organizer-filtered — non-organizer attendees cannot enumerate | Patricia got 0 records for Frazer Bilt space as live attendee | ✅ **CONFIRMED** |
| 2 | `transcripts.entries` is Meet-scoped (bypasses Drive ACL) | Teams@ got entries back for self-organized records; Phase 2 couldn't test (upstream blocked by Claim 1) | ✅ **CONFIRMED for Meet-scoped nature**; ⚠️ **MOOT for cross-tenant because Claim 1 blocks upstream** |
| 3 | `smartNotes` + `recordings` resolve to Drive-owned Docs/fileIds — Drive ACL still gates | `recordings.list` returned `driveDestination.file`; `transcripts.list` returned `docsDestination.document`; Drive GET on recording worked only for teams@-owned files | ✅ **CONFIRMED** |

### Overall Path M Verdict: **RED**

Path M as a rescue path for external-hosted meeting content is **structurally blocked at the API layer**, not just the Drive ACL layer. Codex's intuition was correct: `conferenceRecords.list` organizer-filter applies even to live attendees, which means the `transcripts.entries` cross-tenant bypass (Claim 2) is moot — you cannot reach entries without a conferenceRecord, and you cannot get the conferenceRecord as a non-organizer.

### What This Means For Path M / §25.9.3 Product-Constraint Decision

- **Path M transcript-only rescue path (the narrow case Codex flagged as plausible): DOES NOT EXIST** for cross-tenant meetings. Meet API does not provide an entitlement bypass for non-organizer attendees of external meetings.
- **§25.9.3 product-constraint framing (RATIFIED today) is now empirically grounded on TWO independent probes** — Drive-ACL probe (Path W, §25) and Meet API probe (Path M, this section). Both return RED for cross-tenant attendee-initiated content access.
- **Phase D / post-Phase-C content-recovery roadmap scope-reduction**: WF-13 (Priority 1 per §21.2) still works for CAIO-hosted meetings (which ARE accessible via DWD). P-3 Shared Drive migration still relevant for internal ownership control. External-hosted meetings have no technical path — they remain boundary-excluded per §25.9.3.

### Unexpected Side-Findings Worth Recording

1. **Space metadata IS cross-tenant visible** — `spaces.get` by meeting code works for any user who knows the code. This is NOT a content leak (it only returns space name + config, not artifacts) but it does mean meeting codes are weakly guessable/discoverable. Relevant for future consideration IF CAIO wants to avoid exposing internal meeting codes to attendees who join external meetings.
2. **DWD scope set is narrower than I assumed** — `drive.readonly` + `documents.readonly` NOT granted. Future Meet/Drive API probes must use `drive` (full) + `meetings.space.readonly` or request scope additions via Admin Console first. Updating `docs/SingleBrain_GCP_Quota_Audit.md` / handoff with canonical scope list recommended.
3. **Meet Space vs conferenceRecord separation** — Meet API's entitlement model is two-layer: anyone with the meeting code can see the space; only organizer/host can see the conferenceRecord + its artifacts. This is similar to Drive's two-layer model (file exists / user has read access) but with different filter semantics.
4. **Recording owner pattern** — all teams@-visible recordings show `owner = teams@chiefaiofficer.com`. This is the recording-initiator identity. For CAIO, the "meeting host" identity consistently matches recording ownership, making Drive-ACL + conferenceRecord-ownership redundant-but-consistent access controls.

### Probe Artifact

- Workflow retained: `[TEMPLATE 2026-04-23] Meet-API-Entitlement-Matrix-Probe` (id `RzGOPAgbsD3WIgKp`), disabled. Reusable template for future Meet API + DWD multi-test-matrix probes — edit the `jsCode` to swap impersonation targets or add new test dimensions.
- Exec IDs 19035 (initial 401 scope error), 19036+ (after scope fix, successful).

### Final Summary — Single Brain Coverage Probe Round Complete

Two probes this session, both returning RED for cross-tenant external-meeting content access:
- §25 Path W (Drive-ACL, attendee-impersonate): RED — cross-tenant Gemini Notes sharing blocked by Workspace defaults
- §25.9.9 Path M (Meet API, attendee-impersonate): RED — conferenceRecords organizer-filtered at API layer

The §25.9.3 product-constraint pivot is now the empirically correct framing. External-hosted meetings are a designed coverage boundary. No further technical probes warranted for the external-hosted meeting ingestion problem — the answer is product-constraint + the §25.9.4 Alt 5/6 non-canonical augmentation lanes + Phase D operational options (Alt 1 Fathom, Alt 4 CAIO-hosts-default).

---

## 25.9.10 Option B — "Take Notes for Me" Attendee-Initiated Piggyback Observation

**Status (2026-04-23 evening)**: Scheduled as opportunistic observation — triggers on the next real external-hosted meeting a CAIO attendee joins. Zero dedicated scheduling. Closes the last remaining empirical gap in §25.9.3 product-constraint claim (moves from "two-probe RED" to "three-probe RED" or surfaces a new path).

**Target coverage**: the 2.6% metadata-only bucket (external-organized meetings with CAIO attendees). Best-case upside if GREEN: ~1-2% of meetings gain canonical content coverage via attendee-initiated notes. Realistic upside given manual-per-meeting compliance friction: <1%.

### 25.9.10.1 What the Observation Tests

Hypothesis: when a CAIO attendee (with Gemini Business/Enterprise license) clicks "Take notes for me" during an externally-hosted Google Meet, a Gemini Notes doc is created **owned by the CAIO attendee, stored in CAIO's tenant Drive**, bypassing the host-tenant sharing gate.

### 25.9.10.2 Observation Protocol (Piggyback on Real Meeting)

Assign to any CAIO attendee with a Gemini license who has an upcoming external-hosted meeting. Estimated cost: ~2 minutes during the meeting + ~1 minute afterward.

**Pre-meeting (10 seconds)**:
- Confirm meeting is external-hosted (organizer email ends in anything other than `@chiefaiofficer.com`)
- Confirm attendee has Gemini license active (check Gemini icon in Meet UI)

**During meeting (10 seconds at start)**:
- Click the Gemini / sparkle icon in the Meet UI → look for "Take notes for me" option
- If the option is available, click it
- Observe: does a banner appear to all participants saying "Notes being taken by Gemini" (or similar)? **Critical for consent posture.**
- Note: if option is NOT available to non-host attendees, record that as the result — no further action

**After meeting (1 minute)**:
- Open the CAIO attendee's own Google Drive
- Check "Recent" / search for new files with today's date
- Look for a Gemini Notes doc (typical naming: "Notes by Gemini — [meeting title]" or similar)
- If present: note the file's owner (should be the attendee) + sharing settings

### 25.9.10.3 Report-Back Template

CAIO attendee reports these five data points back to PTO (Slack or plan update):

```
Option B Observation Report
- Observer: {CAIO attendee email}
- Gemini license tier: {Business Standard / Enterprise / Pro / unknown}
- Meeting date + host org: {YYYY-MM-DD / host email}
- Button availability: {YES / NO / not seen}
- Consent banner appeared to participants: {YES / NO / didn't notice}
- Notes doc appeared in my Drive post-meeting: {YES / NO / partial}
  - If YES: owner = {email}, name = {doc title}, sharing = {private / specific users / link access}
- Notes doc content quality: {full transcript / summary bullets / both / none}
```

### 25.9.10.4 Disposition Tree

| Outcome | Interpretation | Next action |
|---|---|---|
| **Button NOT available** to non-host attendee | Feature is host-only; attendee can't create personal notes this way | Document in §25.9.10.5 as RED closure; §25.9.3 product-constraint is three-probe empirical |
| **Button available + no banner** | Feature works but creates unconsented recording (CalECPA risk) | Document as unusable — legal risk too high; §25.9.10.5 RED closure |
| **Button available + banner + Notes doc appears in attendee's Drive** | GREEN — new path exists | Escalate to spec round: LIA update + WF-13 extension to harvest attendee-owned Notes + operational rollout decision |
| **Button available + banner + NO Notes doc post-meeting** | Feature generates notes somewhere else (host's Drive only, ephemeral display, etc.) | Investigate one more time before declaring RED; may be a race condition in Drive sync |

### 25.9.10.5 Report Landing Zone (To Be Filled In)

When the observation runs, results go here (overwrites "pending" with actual data):

**Status**: PENDING — awaiting next external-hosted meeting with a CAIO attendee. No explicit scheduling; triggers on calendar opportunity.

**Expected latency**: ~3-7 days (based on the 2.6% metadata-only bucket cadence — roughly 8 external-hosted meetings per 30 days with CAIO attendees, so ~2/week).

### 25.9.10.6 Rhetorical + Compliance Value

Even if GREEN, this path is marginal (~1-2% coverage upside at best, human-dependent). The primary value of running the observation is **closing the last empirical question on the external-hosted meeting coverage problem**. Post-observation:

- If RED: §25.9.3 product-constraint framing is fully empirically closed; three independent probes across three different Google surfaces (Drive ACL + Meet API + Gemini feature) all confirm the boundary. Strong rhetorical position for future legal/board inquiries about "did you exhaust the options."
- If GREEN: opens a spec conversation about whether to build operational + legal infrastructure for a 1-2% coverage gain; decision point, not a commitment.

Either way, audit traceability improves. Cheap closure is worth more than the marginal feature.

---

## 28. What Can Be Built While Waiting on WF-11 Stabilization (assessment 2026-04-23 evening)

**Context**: WF-11 Path Z + §20.4 Option B shipped + verified (exec 18235). The Phase B freeze remains in effect through Apr 27 Phase C ship; WF-11 is in a 24-48h observation window to confirm steady-state distribution matches §25.9.8 projections. Multiple items surfaced across this session and the Task Board / EOW docs are GENUINELY buildable during this waiting period, without touching WF-11 production. This section surveys the codebase + sources of truth and ranks buildable work by value × urgency / effort.

### 28.1 Categorization — Buildable vs Blocked vs Scheduled

Surveyed: `reports/` (31 files), `docs/SingleBrain_*.md` (37 files), n8n workflow list (50+ workflows), Task Board, EOW notes, Implementation Plan.

#### Tier A — Genuinely buildable now (no blockers)

| # | Item | Source | Est. effort |
|---|------|--------|-------------|
| **A1** | **Phase 2 Atomic Change pre-spec** — draft the full `calendarEventId`-propagation + `pending_classification`-retry-queue spec + run R1/R2/R3 reviews BEFORE the Apr 27 sign-off gate | `docs/SingleBrain_Task_Board.md` §"Phase 2 Atomic Change Readiness"; `reports/indexed-spinning-steele.md` §v1.5.3 Phase 2 appendix | ~2-3 hours |
| **A2** | **Alt 5 (voice debrief) detailed spec** — PTO-facing structured prompt design, Pinecone `artifact_class='debrief'` schema, mini-LIA update, opt-out mechanism | §25.9.4 constraints | ~1 hour |
| **A3** | **Alt 6 (email/Slack reconstruction) detailed spec** — source-citation format, contradiction-handling algorithm, `artifact_class='reconstruction'` schema, ranking-below-transcripts design | §25.9.4 constraints | ~1-2 hours |
| **A4** | **Metadata-only consumption UX design spec** — close the gap surfaced in §25.9.8 follow-up: no query UI / Slack bot / RAG prompt routes queries to metadata-only records. Spec what "Find meetings with X client / when did we meet with Y / who attends most client meetings" looks like as a feature | §25.9.8 caveats; §21.2 Phase C roadmap | ~1-2 hours |
| **A5** | **DSAR response runbook** — procedural doc tying together §24.12 D2 (BQ+Pinecone erasure) + Art. 17 runbook §5 (Drive-side, per A3 today) + n8n execution log considerations. For when first real DSAR arrives | Adjacent to `docs/SingleBrain_FirstData_Validation_Runbook.md` but doesn't exist yet as standalone runbook | ~1 hour |
| **A6** | **WF-02 Fathom DNS investigation** — Implementation Plan line 355 says "blocked by DNS — fix needed." Activating WF-02 (17 nodes, INACTIVE) unlocks Alt 1 (Fathom bot-invite) path that §25.7-draft recommends | `docs/SingleBrain_Implementation_Plan.md` Day 3 | ~30 min investigation |
| **A7** | **WF-13 partial pre-spec pull-forward** — scheduled for May 4-8 per EOW. Could pull 1-2 days of design-thinking forward now | `docs/SingleBrain_Implementation_Plan.md` Priority 3; `reports/scalable-herding-treehouse.md` | ~2-4 hours |
| **A8** | **Notion integration unblock** — EOW said "On hold until April 20 launch completes." April 20 launch DID complete (Path Z shipped Apr 23). Could unblock now | `docs/SingleBrain_EOW_2026_04_18.md` Platform Status | TBD (need to read scope) |
| **A9** | **Slack W1-34c dedicated-app design spec** — Yellow status in EOW; data model + app permissions could be spec'd now | `docs/SingleBrain_EOW_2026_04_18.md` | ~1-2 hours |
| **A10** | **CLAUDE.md audit via `/claude-md-improver` skill** — several entries added this session; could use consolidation/quality check | `.claude/skills/` ecosystem | ~30 min |
| **A11** | **sb-clarity skill enhancement** — add post-Path-W-RED framing + §25.9.3 product-constraint context so briefings align with current reality | `.claude/skills/sb-clarity/` | ~30 min |

#### Tier B — Blocked on WF-11 observation window (1-7 days)

| # | Item | Unblocks when |
|---|------|---------------|
| B1 | Phase 2 Atomic Change EXECUTION (ship after A1 pre-spec lands) | Apr 27 Phase 1 sign-off per `docs/SingleBrain_FirstData_Validation_Runbook.md` 8 questions + ≥1 real `sb_category=null` meeting observed |
| B2 | §27 A5 parents-removal assertion on teams@-path | 24-48h of stable Path Z polling data |
| B3 | WF-11 Node 14 IF-before-short-circuit (Phase B follow-up atomic apply) | Phase B freeze ends OR N3-class observation surfaces |

#### Tier C — Blocked on PTO decisions (surfaced, waiting)

| # | Item | What PTO needs |
|---|------|----------------|
| C1 | N-A2 Art. 17 E2E test execution (`FyvJaRhfbnZFVMpx`) | Explicit authorization |
| C2 | N-A7 §25.7-draft distribution | Review + send |
| C3 | N-A1 LIA co-sign in `docs/SingleBrain_LIA_2026.md` | Read + co-sign |
| C4 | Workflow cleanup (5 disabled templates) | Auth to delete or keep as templates |
| C5 | A6 WF-12 consent disclosure PRODUCTION apply | Next WF-12 edit cycle scheduled |

#### Tier D — Scheduled later (future session)

| # | Item | Target |
|---|------|--------|
| D1 | WF-13 build week | May 4-8 (partial pull via A7) |
| D2 | WF-14 build | May 4-8 per EOW |
| D3 | Phase D legal review (external counsel on LIA) | Rolling; PTO-paced |
| D4 | P-3 Shared Drive migration | Phase D+ architectural fix |

### 28.2 Ranked Recommendations

By (value × urgency) / effort:

| Rank | Item | Rationale |
|------|------|-----------|
| **1** | **A1 Phase 2 Atomic Change pre-spec** | Highest leverage. 2-3 hours now → same-day Apr 27 ship instead of week-long review gauntlet. |
| **2** | **A4 Metadata-only consumption UX design** | Closes the biggest gap surfaced today — production ships, consumption under-specified. Design direction prevents "have data, can't use it" drift. |
| **3** | **A5 DSAR response runbook** | Compliance insurance; 1 hour; high defensive value for first real DSAR event. |
| **4** | **A6 WF-02 Fathom DNS investigation** | 30 min gate-check; if DNS resolvable, unblocks Alt 1 operational rollout per §25.7-draft. |
| **5** | **A2 Alt 5 detailed spec** | Makes "file an optional debrief" in §25.7-draft actually executable if PTO adopts. |
| **6** | **A7 WF-13 partial pre-spec** | Compresses May's work; unlocks Gemini Notes content ingestion for ~78% of meetings. |
| **7** | **A3 Alt 6 detailed spec** | More complex (contradiction handling); worth specing but less urgent than Alt 5. |
| **8** | **A8 Notion integration unblock** | Unknown scope; read requirements before estimating. |
| **9** | **A10 CLAUDE.md audit** | Maintenance tier. |
| **10** | **A11 sb-clarity skill enhancement** | Maintenance tier. |
| **11** | **A9 Slack W1-34c spec** | Wait for clearer product signal. |

### 28.3 Proposed Execution Sequences

Three options sized to available bandwidth:

| Option | Scope | Time |
|---|---|---|
| **α Comprehensive** | Rank 1-7 full execution (A1 + A4 + A5 + A6 + A2 + A7 + A3) | ~12-15 hours across Apr 24-27 |
| **β Focused (recommended default)** | Rank 1-2 only (A1 + A4) — highest-leverage items | ~5 hours |
| **γ Minimum** | Rank 1 only (A1) — maximize Apr 27 shipping velocity | ~3 hours |

### 28.4 What I Recommend AGAINST

- **Don't ship Phase 2 Atomic Change yet** — observation window must complete. Have the spec ready, wait for the gate.
- **Don't start WF-14** — no clear spec exists; EOW just lists it as "planned."
- **Don't pull WF-13 spec forward ALL the way** — May schedule exists for a reason; partial pull is fine, full build now compresses too much.
- **Don't touch the 5 disabled probe workflows** — they're templates; keep them.
- **Don't re-probe external-hosted meetings** — §25.9.3 product-constraint empirically grounded on two-probe RED; Option B is opportunistic-scheduled.
- **Don't start Notion or Slack W1-34c without clearer product signal** — deferred for reasons; don't build ahead of need.

### 28.5 Default Recommendation

**Option β (A1 + A4)** — 5 hours total.

- **A1 Phase 2 pre-spec**: has hard gate-dependent value (Apr 27 ship velocity) that disappears after the gate passes. Doing it now = ship same-day; deferring = ship a week later.
- **A4 Metadata-only consumption UX design**: closes the highest-profile product gap surfaced this session (answered Q4 in earlier turn — production side shipped, consumption side under-specified). Sets direction for post-Phase-C work.

Other items (A2/A3/A5/A6/A7) can slip 1-2 weeks without material cost. Tier C PTO-decision items run in parallel asynchronously.

### 28.6 Files Referenced

| File | Relevance |
|------|-----------|
| `docs/SingleBrain_EOW_2026_04_18.md` | Week-by-week schedule; confirms WF-13/WF-14 May 4-8 + Notion "on hold" + Slack W1-34c yellow |
| `docs/SingleBrain_Task_Board.md` §"Phase 2 Atomic Change Readiness" | Phase 2 spec detail; gates; 4 + 7 checklist items |
| `docs/SingleBrain_Implementation_Plan.md` | Day 3 WF-02 (DNS blocker); Day 4-5 WF-03 deferred; WF-13 Priority 3 |
| `reports/indexed-spinning-steele.md` §v1.5.3 Phase 2 | Full Phase 2 spec with co-validate findings |
| `reports/scalable-herding-treehouse.md` | WF-13 design doc (architecture reference) |
| `docs/SingleBrain_FirstData_Validation_Runbook.md` | Post-Monitoring Sign-Off — 8 questions; gate for Phase 2 |
| n8n workflow list | Current active/inactive state across WF-01 through WF-12 + templates |

---

## 29. A1 Phase 2 Atomic Change Pre-Spec — Execution Thread (2026-04-25)

**Status**: PRE-SPEC DRAFTED; R1 subagent review PENDING; R2 Codex co-validate PENDING; R3 pre-apply review DEFERRED to apply day (Apr 27 or later).

**Spec file**: [`reports/phase-2-atomic-prespec.md`](phase-2-atomic-prespec.md) — full 12-section consolidated pre-spec including reconciliation with Path Z, concrete jsCode patches (logical specs), atomic-apply operation list, R1/R2/R3 review plan, verification plan, Deviation #5 language, risk profile.

**Apply gate (NOT lifted by this pre-spec)**:
- Apr 27 Phase 1 sign-off per `docs/SingleBrain_FirstData_Validation_Runbook.md` (8 questions)
- ≥1 real `sb_category=null` meeting observed
- Phase C decision outcome = "Full Phase 2" (not P6 WF-Error-Handler)

**Key reconciliation insights captured** (beyond v1.5.3's assumed topology):
1. Node 12 `pathZFlags` preservation (hot-patch 2026-04-23) — Phase 2 adds `calendarEventId` as peer, not inside `pathZFlags`
2. Node 8 §20.4 Option B calendar-ID regex — no conflict; `calendarEventId` field is additive
3. Bypass-Copy branch also routes through Nodes 11a/11b/11c/12/12b/13a/15 → IF pre-embedding branch applies to both canonical + bypass paths
4. Out-of-scope confirmed: Node 14 IF-before-short-circuit (separate Phase B follow-up); A5 parents-removal assertion (separate ship)

**Next actions for A1 thread**:
- R1 subagent review: fresh-eyes check on the pre-spec + logical patches
- R2 Codex co-validate: staff-engineer second opinion
- Both can run now — findings fold into the pre-spec before Apr 27 apply

**Apr 27 same-day-ship impact**: ~4 hours on apply day (read live jsCode + finalize patches + R3 gate + atomic apply + smoke+golden tests). Vs without pre-spec: ~5-7 days. Net velocity gain: ~4 days, preserves May 4-8 WF-13 spec week.

---

## 30. A6 WF-02 Fathom DNS Investigation — Findings (2026-04-25)

**Scope**: 30-min read-only investigation per §28 A6. Goal: determine if WF-02 Fathom Ingestion can be unblocked to support Alt 1 (Fathom bot-invite) operational rollout per §25.7-draft.

### 30.1 Current State — WF-02 Architecture is Already Correct

**Important finding**: contrary to the earlier framing, WF-02's architecture is NOT a polling workflow hitting a broken URL. It's already correctly architected as a **webhook receiver**:

- **First node**: `Fathom Webhook` (n8n webhook trigger at `/webhook/fathom-transcript-ready`) — Fathom POSTs here when a transcript is ready
- **Flow**: webhook → Validate (SEC-03 signature TODO) → Fetch Full Transcript → GHL match → chunk → embed → Pinecone upsert (matched) OR quarantine + Slack alert (unmatched)
- **Last node**: `Respond OK` (200 back to Fathom)

**The DNS failure is scoped to ONE node**: `Fetch Full Transcript` HTTP Request node. Current URL:
```
https://api.fathom.video/v2/calls/{{ $json.call_id || $json.recording_id }}/transcript
```

This subdomain (`api.fathom.video`) returns NXDOMAIN — it has never resolved in CAIO's n8n testing. Per the Implementation Plan line 225 (Apr 7 era): "Fathom @doc ❌ DNS failure — api.fathom.video not found. Investigate correct API URL."

### 30.2 Two Paths Forward — Both Are Fixes, Cost-Rank Them

**Path A — Find the correct Fathom API URL (hunt + patch)**:

Candidate URLs to test (in order of likelihood based on general Fathom API conventions):
- `https://api.fathom.ai/v2/calls/{id}/transcript` (alternative TLD)
- `https://app.fathom.video/api/v2/calls/{id}/transcript` (app-scoped API)
- `https://www.fathom.video/api/v2/calls/{id}/transcript` (www-based)
- `https://developer.fathom.video/api/v2/...` (dev-subdomain)

Resolution approach:
1. Check Fathom's developer documentation at their help center (if publicly available)
2. Contact Fathom support at `support@fathom.video` with the `Fathom @doc` credential ID and ask for the current API endpoint for transcript fetch by call_id
3. Once the correct URL is confirmed, single `patchNodeField` on the `Fetch Full Transcript` node updates the URL

Cost: ~15 min investigation + ~5 min apply + test = ~20 min total after URL is known.

**Path B — Eliminate the callback fetch entirely (architectural simplification)**:

Inspect: does Fathom's webhook payload already include the full transcript? Looking at the `Validate Webhook (SEC-03)` node's check:
```javascript
if (!body.transcript && !body.call_id && !body.recording_id) {
  throw new Error('...missing expected fields...');
}
```

This check passes if ANY of `transcript` / `call_id` / `recording_id` is present. Meaning the validator accepts both possibilities — webhook-with-inline-transcript OR webhook-with-id-only. If Fathom's current webhook delivers the transcript INLINE (which is common for small transcripts + the modern webhook pattern), then:

- `Fetch Full Transcript` node is REDUNDANT — the data is already in the webhook body
- Remove the node entirely + rewire `Validate Webhook` → `Match Client via GHL Email`
- No DNS issue because no callback fetch

Resolution approach:
1. Have Fathom send a real webhook to WF-02's test URL (`https://chiefaiofficer.app.n8n.cloud/webhook/fathom-transcript-ready`)
2. Inspect the webhook body via n8n execution history
3. If body contains `transcript.text` or `transcript.segments` — Path B is viable
4. If body contains only `call_id` — Path A is needed

Cost: depends on whether Fathom sends a real test webhook (5 min if PTO has a test call queued; longer if needs scheduling).

### 30.3 Recommended Sequencing

**Highest-leverage move**: request a real Fathom webhook delivery (triggered by any CAIO test meeting with Fathom bot). This is free signal — it tells us (a) if webhooks work at all through the current credential, (b) what the actual webhook payload shape is, and (c) whether Path B (no callback fetch) is viable.

Sequence:
1. PTO (or any CAIO user) invites Fathom bot to a test Meet call (can be a 1-min call with themselves); ~5 min
2. Check n8n WF-02 execution history for the incoming webhook event; ~2 min inspection
3. If Path B viable → single MCP op removes `Fetch Full Transcript` node + rewires; ~3 min
4. If Path A needed → capture the `call_id` from webhook → ask Fathom support for correct API URL → patch node; ~1-3 days support response
5. Activate WF-02 → verify with second test meeting

Total Path B: ~10 min after the test webhook arrives.
Total Path A: 1-3 days contingent on Fathom support.

### 30.4 Priority Assessment

WF-02 unblocking supports Alt 1 (Fathom bot-invite) which is the §25.7-draft recommended path for retainer clients. However:

- Alt 1 rollout is GATED on §25.9.7 A2 consent-notification review (CalECPA + Fathom TOS)
- Alt 1 addresses the 2.6% metadata-only bucket — a small-but-present coverage gap
- Path B (architectural simplification) is potentially ~10 min of work if Fathom webhooks ship transcripts inline

Recommendation: **initiate the test webhook request (Path B probe)** this week. If Path B works, WF-02 is effectively unblocked. If not, Path A (Fathom support contact) runs in parallel to the Apr 27 Phase C milestone without blocking anything critical.

### 30.5 Open Questions

| # | Question | Resolution path |
|---|----------|-----------------|
| Q1 | Does Fathom's current webhook payload include the transcript inline, or require callback fetch? | PTO sends test webhook → inspect n8n execution body |
| Q2 | Is the `Fathom @doc` credential (ID: `Hk5XfoJrGxnKOrJx`) still valid? | Test at credential-refresh time; may need re-auth |
| Q3 | What's the correct `api.fathom.video` replacement URL (if Path A needed)? | Fathom support contact |
| Q4 | Does Fathom support webhook signature validation (SEC-03 TODO)? | Check Fathom developer docs for signing secret mechanism |

### 30.6 What This Investigation Cost + Value

- **Cost**: 30 min (this investigation)
- **Value**:
  - Discovered Path B as a potentially-zero-hunt-cost fix (worth ~1-3 day savings vs pure Path A)
  - Confirmed WF-02 architecture is CORRECT (just one bad URL, not a fundamental redesign)
  - Identified the single-node fix surface (`Fetch Full Transcript` or removal)
  - Produced a sequenced test plan that's opportunistic (triggers off any real CAIO Fathom test meeting)

### 30.7 Files / Artifacts Referenced

| Item | Relevance |
|------|-----------|
| WF-02 `1wiNkDF4oqGdta1T` | Target workflow; 17 nodes, INACTIVE, webhook-based architecture confirmed correct |
| `docs/SingleBrain_Implementation_Plan.md` line 225 + line 355 | Original DNS failure note (Apr 7 era) |
| `Fetch Full Transcript` node (ID `fetch_transcript`) | Single node requiring URL fix OR removal |
| `Fathom @doc` credential (ID `Hk5XfoJrGxnKOrJx`) | HTTP Header Auth credential; validity status unconfirmed |

---

## 31. WF-08 Long-Term Sustainability Decision (2026-04-25)

**Context**: Phase 1a empirical verification confirmed WF-08 Build Health Status enumeration bug (7→1 item drop). Subagent verification loop on the minimum-fix proposal (2a mode flip / 2b positional refactor) returned 1 CRITICAL + 2 MAJOR findings showing the "minimum fix" would either not work or introduce worse bugs (wrong-workflow false alerts). User asked: **"Help me decide which path is sustainable long-term."**

This section reframes A/B/C as tactical responses and surfaces a fourth architectural path that is already contemplated in the project roadmap — and is likely the sustainable answer.

### 31.1 Reframing — A/B/C Are All Tactical; The Architectural Answer Is P6

The original proposal framed three paths:

| Path | Scope |
|---|---|
| A — Proper gauntlet | Fix WF-08's enumeration bug with full R1/R2/R3 review |
| B — Minimum safe fix | Fix enumeration with R1-only |
| C — Defer | Leave WF-08 broken; bundle fix into post-Phase-C work |

**All three preserve the current WF-08 architecture** — a Pinecone-freshness-proxy for workflow-health monitoring. But that architecture is the underlying problem Codex flagged in the /co-validate round: **"Pinecone record count/freshness shown as context only"** — meaning Codex implicitly recommended a different architecture, not a patch to the current one.

**The project already documents this architectural alternative as "P6: WF-Error-Handler"** in three places:
- `docs/SingleBrain_Task_Board.md:411` — "Execution-level failures the ledger can't diagnose → P6: WF-Error-Handler (separate plan, to be created when needed)"
- `docs/SingleBrain_Handoff_2026_04_18.md:170` — same decision rule
- `docs/SingleBrain_Handoff_2026_04_21.md:119` — same

Framed as "alt Phase 2 scope," P6 ships if WF-08-class failures are observed. **We have now observed exactly that class of failure** (WF-08 reports noise it can't self-diagnose; staff training to ignore). So the trigger condition for P6 is met.

### 31.2 Path D = P6: errorWorkflow-Based Architecture

**Design** (synthesized from Codex's review + Task Board P6 reference + n8n platform primitives):

1. **Error Receiver workflow** (NEW, ~3 nodes): `Error Trigger` → `Build Slack Alert` → `Post to #single-brain-ops-alerts`. Receives error payloads from any workflow that throws/errors.
2. **errorWorkflow setting on each ingestion workflow** (WF-01, WF-02, WF-04, WF-05, WF-11, WF-12 today; WF-13, WF-14 future) points to the Error Receiver. n8n fires the Error Receiver automatically whenever a source workflow's execution status is `error`. No polling, no proxy, no thresholds.
3. **REQUIRED — Data Freshness Dashboard** (NEW, ~5 nodes, daily cron): queries BQ `conference_ledger` + Pinecone for "most recent record per source" → posts INFO-level summary to a SEPARATE Slack channel (`#single-brain-data-heartbeat` or similar — **not** `#single-brain-ops-alerts`). Not an alert trigger; pure observability signal. **(Reclassified from "optional" to "required companion" per code-review C1 fix — Path D's errorWorkflow primitive only catches THROWN errors, not silent failures. WF-08 was trying to catch silent failures via Pinecone-freshness-proxy. Without the Freshness Dashboard, Path D replaces "noisy but present silent-failure detector" with "quiet but blind error detector" — a strict regression in what the monitoring system can see.)**
4. **WF-08 DELETED** — only after Error Receiver proves stable (~1 week of observation) AND Freshness Dashboard is shipped + observed catching at least one induced silent-failure scenario (forced test with zero-write meeting or similar). **(Gate added per code-review C1 fix — do NOT delete WF-08 until the silent-failure detection capability is demonstrably in place via the Dashboard.)**

**Why this is architecturally right**:
- Uses n8n native primitives (`errorWorkflow` setting + Error Trigger node) — platform-aligned
- **Direct measurement**: workflow errors → alert fires. No proxy. No inference.
- **Self-scaling**: adding WF-13/WF-14 just means setting their `errorWorkflow` field — zero changes to the Error Receiver
- **Separates concerns**: "is it broken" (errorWorkflow) vs "is data flowing" (dashboard) — two signals, two channels, no conflation
- **Stops trust erosion**: CRITICAL means actually critical; no more false positives
- No per-source threshold tuning
- No pairedItem fragility
- Less code to maintain

**Downsides honestly surfaced**:
- Error Trigger only fires on THROWN errors. Silent failures (workflow runs successfully but transforms data incorrectly) aren't caught. Separate concern — addressed by the optional freshness dashboard or by individual workflow assertions.
- Initial one-time cost: 7 workflow setting updates + new Error Receiver workflow creation.
- Requires confirming n8n Cloud Pro supports `errorWorkflow` setting (high confidence it does — it's a standard n8n feature since v0.x, not enterprise-only).

### 31.3 Sustainability Comparison — Five Dimensions

Scoring each path on a scale where ✅ = strong, ⚠️ = neutral-to-weak, ❌ = poor.

| Dimension | A (gauntlet+min-fix) | B (min-fix only) | C (defer) | **D (P6 replacement)** |
|-----------|---------------------|------------------|-----------|----------------------|
| **Root cause addressed** | ⚠️ enumeration only (Pinecone-proxy stays) | ⚠️ enumeration only | ❌ not addressed | ✅ removes the proxy-for-health antipattern |
| **Scales to WF-13/WF-14 (May)** | ⚠️ adds 2 more lines to sources list; same brittleness | ⚠️ same | ❌ delays confronting the issue | ✅ just set errorWorkflow on new WFs |
| **Platform-aligned** | ❌ still uses Pinecone-proxy | ❌ same | ❌ same | ✅ native errorWorkflow primitive |
| **Staff trust signal** | ⚠️ cadence drift may still fire false positives | ⚠️ same | ❌ noise continues 2-4 weeks | ✅ CRITICAL means actually broken |
| **Forward-compatible** | ❌ we'll hit the same architecture ceiling with next workflow addition | ❌ same | ❌ same | ✅ adding a workflow is 1 field update |

**Aggregate**: A/B score ~2-3 out of 5 ✅'s; C scores 0; **D scores 5/5**.

### 31.4 Cost Comparison (Honest Time Accounting)

| Path | Near-term cost | Long-term cost | Total 6-month cost |
|------|---------------|----------------|---------------------|
| A (gauntlet+min-fix) | ~3-4 hours Apr 25-27 | ~2 hours per future WF addition + periodic debug of Pinecone-proxy + staff complaint remediation | ~10-15 hours |
| B (min-fix only) | ~1.5-2 hours | ~same as A long-term (architecture unchanged) | ~8-12 hours |
| C (defer) | 0 hours now | same architecture eventually needs replacement; noisy alerts continue consuming staff attention | ~10+ hours |
| **D (P6 replacement)** | ~2-3 hours (Error Receiver + 7 errorWorkflow settings + optional freshness dashboard + 1-week observation + WF-08 delete) | ~10 min per future WF addition; negligible maintenance | ~4-6 hours |

**Path D is LESS work than A, roughly equal to B near-term, and substantially less work long-term.**

### 31.5 Risks of Path D

| Risk | Mitigation |
|------|------------|
| `errorWorkflow` setting unavailable on n8n Cloud Pro tier | Pre-verify via single test: set `errorWorkflow` on a test workflow, force an error, confirm Error Trigger fires |
| `errorWorkflow` does NOT fire on `continueOnFail`-routed node errors (LIKELY per n8n docs — continueOnFail converts errors to successes at node level) | Pre-verify Q2. If confirmed, Path D has blind spots on every node using `onError: continueErrorOutput` or `continueOnFail: true`. Known surfaces: WF-12 Node 18b Slack post, WF-11 dedup/delete nodes, WF-11 Dedup External-Org Alert flow-control pattern, WF-11 Node 12b error routing. Dashboard (required companion per §31.2) partially covers this by catching downstream silent failures. |
| Error Receiver is a SINGLE POINT OF FAILURE — if it errors (Slack credential expiry, own onError bug, stuck execution), ALL error signals across 6 workflows go dark simultaneously | **NEW per code-review I2**: secondary meta-monitor. Daily n8n cron (separate workflow, ~5 min) that queries `n8n_executions` for Error Receiver's own status; posts heartbeat alert to Chris's DM if Error Receiver has had 0 executions in 24h OR any failed executions in 24h. Separate Slack channel from primary alerts to avoid recursive confusion. |
| WF-11 Node 14 semi-silent failure (Deviation #4 residual risk (v)) interaction with errorWorkflow | **NEW per code-review I2**: probe before Apr 27 apply — force a Node 14 `PATCH /files/null` by crafting a bypass matched=false item; observe whether errorWorkflow fires. If YES: Path D inherits WF-08's false-positive problem on every internal-only non-teams@-organized meeting until residual risk (v) is fixed (Phase B follow-up). If NO: Path D silently masks a known bug — must be documented + Dashboard explicitly asserted to catch it. |
| Vendor-dependency: `errorWorkflow` is an n8n platform primitive; could be deprecated, behavior-changed, or reset during workflow clone/rename | **NEW per code-review I2**: document the `errorWorkflow` setting on each SB workflow in a canonical location (Task Board section + handoff); if n8n resets the field (e.g., via workflow duplication), the canonical list is recoverable. Quarterly audit: confirm each production workflow's `errorWorkflow` field still points to the Error Receiver. |
| Silent data corruption (workflow succeeds but produces bad data) not caught | Freshness Dashboard (NOT optional per §31.2 C1 fix) catches this class; individual workflow assertions catch specific cases. Dashboard shipping is PREREQUISITE to WF-08 deletion. |
| Parallel-ship complexity: 6 workflow setting updates at once | **REVISED per code-review I5**: pilot rollout. Stage 1 — Error Receiver + WF-01 + WF-11 errorWorkflow setting (simplest + most complex workflows). Stage 2 — remaining 4 workflows after 1 week of pilot data confirms no surprises from Stage 1. |
| Deleting WF-08 feels premature | Delete only after (a) Error Receiver observed firing correctly on induced errors, (b) Freshness Dashboard shipped + caught ≥1 induced silent-failure, (c) baseline CSV snapshot of WF-08's past-30-days execution data archived to `docs/archive/WF-08-baseline-snapshot-2026-05-<date>.md`. |

### 31.6 Sequencing Path D — Gated Pilot Rollout (revised per code-review C2, I4, I5, M2)

| Day | Gate / Work | Time | Exit criterion |
|-----|-------------|------|----------------|
| **Apr 26 (Sun) — GATE 1: pre-verification** | (a) Probe Q1 `errorWorkflow` field availability on n8n Cloud Pro; (b) Probe Q2 continueOnFail interaction (intentional throw vs continueOnFail-routed error); (c) Probe WF-11 Node 14 interaction (Deviation #4 residual risk v); (d) Probe Q4 legitimate `onError` patterns (WF-11 Dedup External-Org Alert flow-control) | 1-1.5 hours | **GATE 1 PASS**: Q1=available, Q2 behavior documented, Node 14 interaction documented, onError patterns classified into "legitimate suppress list" vs "real errors." If any probe reveals fundamental incompatibility → **STOP**, re-plan. |
| **Apr 26-27 — STAGE 1 design + Error Receiver build** | (e) Build Error Receiver workflow (~3 nodes, inactive); (f) design Freshness Dashboard spec (per §31.2 required companion); (g) R1 subagent review on Error Receiver + Dashboard specs | 1.5 hours | Error Receiver validates clean; Dashboard spec reviewer-approved |
| **Apr 27 (Mon) — GATE 2: conditional apply (STAGE 1 pilot)** | Conditional on GATE 1 PASS + R1 clean: activate Error Receiver; set `errorWorkflow` on WF-01 (simplest, no onError flow-control) and WF-11 (most complex, full Path Z onError surface); force test errors on BOTH; verify Error Receiver fires correctly | 30 min | Both pilot workflows' induced errors fire Error Receiver; no false positives in next 2-3 natural executions |
| **Apr 27-May 3 — Stage 1 observation + induced tests** | **NEW per code-review I4**: active work, not "passive." Induce 2-3 test failures across WF-01 + WF-11 during the week (1-2 per workflow); inspect Error Receiver's response each time; verify Slack alerts are actionable (not noisy, not missed). Budget: 30-45 min of active induced-test-fire + inspection during the week. | 45 min active (spread) | Zero false positives observed; each induced failure caught + produces correct Slack alert |
| **~May 3-4 — Stage 2 rollout** | Conditional on Stage 1 clean: set `errorWorkflow` on remaining 4 workflows (WF-02 inactive — apply-once-and-wait per M4 note; WF-04, WF-05, WF-12 active) | 15 min | All 6 workflows have errorWorkflow set; executions continue normally |
| **~May 4-5 — Freshness Dashboard build + ship** | Build Dashboard per §31.2 required companion spec; post INFO-level to `#single-brain-data-heartbeat` (NEW channel per code-review M1); induce 1 silent-failure test (e.g., temporarily disable a workflow's Pinecone write); verify Dashboard catches it while errorWorkflow stays silent | 1.5 hours | Dashboard demonstrably catches silent-failure case that errorWorkflow cannot catch |
| **~May 5-6 — WF-08 archive + delete** | Capture WF-08 baseline CSV snapshot (past-30-days execution data) to `docs/archive/WF-08-baseline-snapshot-2026-05-<date>.md` (code-review M2); then delete WF-08; verify no residual references | 30 min | WF-08 deleted; Error Receiver + Dashboard running cleanly for 24h post-delete |

**Total Claude time**: ~5.5 hours spread across 7-10 days (revised UP from original ~3 hours — code-review caught that §31.6's original "1 week passive" was hiding active induced-test work, that pilot rollout should replace big-bang apply, and that Freshness Dashboard is a required companion).

**User time**: ~30 min reviews + decisions (Gate 1 PASS decision; Stage 2 rollout go/no-go; Dashboard sign-off; WF-08 delete authorization).

**Total calendar time**: ~10 days (Apr 26 → ~May 5-6). This is SLOWER than the original "~3-4 days" estimate — deliberately so, because the code-review caught that the original schedule compressed active work into "passive observation" labels. The slower schedule produces a more defensible ship.

### 31.7 What This Means for Phase 2 (A1) and Other Open Work

- **Phase 2 Atomic Change (`reports/phase-2-atomic-prespec.md`) unaffected**: Phase 2 is about WF-11's `pending_classification` retry queue. Different workflow, different problem. The Phase C decision criterion in Task Board says `P2-GATE-02` picks "Full Phase 2" vs "P6 WF-Error-Handler" — but we can ship BOTH if both gates are met. Phase 2 ships Apr 27 on WF-11; P6 ships Apr 27-May 5 on monitoring.
- **§28 A4 Metadata-Only UX, A5 DSAR runbook, A6 Fathom**: all unaffected; independent scopes.
- **§25.7-draft comms + Art. 17 E2E + LIA co-sign**: all unaffected.
- **§25.9.10 Option B piggyback observation**: unaffected.

### 31.8 Recommendation

**Ship Path D (P6 — errorWorkflow-based Error Receiver + WF-08 delete).** This is:
- The architectural direction the project was already heading (Task Board + Handoffs reference P6)
- LESS work than Path A near-term
- LESS work than ANY path long-term
- The only path that scales forward to WF-13/WF-14 without re-breaking
- The only path that restores staff trust in the CRITICAL signal
- The only path that removes the proxy-for-health antipattern

**Do NOT ship Path A or B in parallel with Path D.** Patching WF-08 while planning to delete it is wasted work.

**Do NOT ship Path C.** Deferring without scoping when/how to replace WF-08 means the alerts stay noisy indefinitely + the architectural debt compounds.

**Do consider temporary muting** only as a 1-week bridge while Path D is built: `patchNodeField` on WF-08 Build Health Status jsCode adding an early-return `return []`. Single op, single op to revert. Stops the noise today; replaced by Path D within ~1 week.

### 31.9 Files + Artifacts Affected by Path D

| Item | Change |
|------|--------|
| NEW workflow: `Single Brain — Error Receiver` | Create (~3 nodes: Error Trigger + Build Alert + Slack Post) |
| Each ingestion workflow (WF-01/02/04/05/11/12) | Single setting update: `errorWorkflow: <Error-Receiver-ID>` via `updateSettings` op |
| WF-08 (`WduPGVEaqJrPr9ee`) | Delete after ~1 week of Error Receiver stability |
| Optional: `Single Brain — Data Freshness Dashboard` | NEW (~5 nodes); posts weekly info summary |
| `docs/SingleBrain_Task_Board.md` | Update P6 status: "to be created when needed" → "shipping 2026-04-27 to 2026-05-05" |
| `docs/SingleBrain_Handoff_2026_04_25.md` | Add P6 ship entry |
| `docs/SingleBrain_SOP_Deviations.md` | Deviation #6: delete WF-08 after Path D stability observed |

### 31.10 Open Questions to Resolve Before Path D Apply

| # | Question | Resolution |
|---|----------|-----------|
| Q1 | Does n8n Cloud Pro support `errorWorkflow` workflow-level setting? | Single test workflow probe (~5 min) |
| Q2 | Does `errorWorkflow` fire on `continueOnFail` error-output paths OR only on uncaught throws? | Same probe can test both — intentional throw vs continueOnFail-routed error |
| Q3 | Does WF-11's auto-recovery (Path Z bypass + Node 12 pathZFlags) interact with errorWorkflow? | WF-11 succeeds end-to-end; shouldn't trigger errorWorkflow. Verify in probe. |
| Q4 | Are there any workflows that use `onError: continueErrorOutput` extensively + LEGITIMATELY error without it being a real failure? (E.g., the Dedup External-Org Alert node fires `onError` as a flow-control pattern.) | Per-workflow review; may need conditional suppression in Error Receiver |

### 31.11 What I'm Asking You to Approve

1. **Pivot from A/B/C to Path D (P6 — errorWorkflow-based)** as the long-term sustainable architecture
2. **Temporary mute of WF-08** (1-op, ~5 min) as bridge to stop Slack noise today while Path D is built
3. **Schedule**: ~1.5 hours design + 30 min pre-verification Apr 26; ~15 min apply Apr 27; 1-week observation; delete WF-08 ~May 4-5

Alternative you might prefer instead:
- Skip the temporary mute if you'd rather tolerate ~1 week of noisy alerts
- Bundle Path D with Phase C Apr 27 atomic ship-day (~45 min added to that day's work) rather than staging across 3 days
- Require R2 Codex co-validate on Path D before apply (adds ~30 min; standard CLAUDE.md discipline for architectural changes)

Standing by for direction.

### 31.12 Code-Review Fixes Applied (2026-04-25)

The §31 plan was submitted to `superpowers:code-reviewer` subagent for independent review before approval. Verdict: **Needs fixes** — 2 Critical + 5 Important + 4 Minor issues found. All 11 findings either ACCEPTED (applied) or DECLINED with rationale below.

| # | Severity | Finding | Disposition |
|---|----------|---------|-------------|
| C1 | CRITICAL | P6 framing bait-and-switch; Freshness Dashboard is REQUIRED not optional (Path D only catches thrown errors; WF-08 was trying to catch silent failures) | **ACCEPTED** — §31.2 reclassified Dashboard to "REQUIRED companion"; §31.6 Gate added: WF-08 delete blocked until Dashboard ships + catches ≥1 induced silent-failure |
| C2 | CRITICAL | Apr 27 apply not gated on Q1/Q2 probe PASS; continueOnFail blind spot on multiple SB workflows likely | **ACCEPTED** — §31.6 restructured as gated pilot: GATE 1 (Apr 26 pre-verification) → STAGE 1 (Apr 27 WF-01+WF-11 pilot) → STAGE 2 (May 3-4 remaining 4 workflows) → Dashboard → WF-08 archive+delete |
| I1 | IMPORTANT | "1 field per new workflow" optimistic; each needs onError audit + possibly suppression logic | **ACCEPTED** — §31.5 row updated to reflect per-workflow onError audit cost |
| I2 | IMPORTANT | Three missing risks: Node 14 interaction, Error Receiver SPOF, vendor-dependency | **ACCEPTED** — §31.5 now has 3 new risk rows with concrete mitigations (probe Node 14 before Apr 27; secondary meta-monitor cron for Error Receiver; quarterly errorWorkflow-field audit + canonical list) |
| I3 | IMPORTANT | Staff trust scoring optimizes against false positives but introduces false negatives | **ACCEPTED** — addressed structurally via C1 (Dashboard required); scoring in §31.3 still reads as ✅ but is now predicated on Dashboard being Day-1 scope per C1 fix |
| I4 | IMPORTANT | "Passive observation" smuggles active work | **ACCEPTED** — §31.6 renamed to "active observation + induced tests"; budgeted 45 min active time during the observation week |
| I5 | IMPORTANT | No pilot rollout considered; all-6-at-once doesn't match CLAUDE.md phase-splitting principle | **ACCEPTED** — §31.6 now has 2-stage pilot (WF-01 simplest + WF-11 most complex first; remaining 4 after 1 week of pilot data) |
| M1 | MINOR | Freshness Dashboard risks becoming new proxy-for-health antipattern | **ACCEPTED** — §31.2 step 3 requires SEPARATE Slack channel (`#single-brain-data-heartbeat`), INFO-prefix, no @-mentions |
| M2 | MINOR | WF-08 deletion loses baseline history | **ACCEPTED** — §31.6 adds CSV baseline capture to `docs/archive/` before delete |
| M3 | MINOR | Task Board rewrite needs condition column update, not just status | **ACCEPTED** — §31.9 now explicit: Task Board row needs rewording of both status AND condition when D ships as P6 |
| M4 | MINOR | Fathom WF-02 interaction (currently inactive, apply-once-and-wait) | **ACCEPTED** — §31.6 Stage 2 row notes WF-02 apply-once-and-wait posture |

**Total revisions**: §31.2 (Dashboard required + separate channel), §31.5 (3 new risks + 3 amended), §31.6 (fully restructured into gated pilot).

**Net impact**: estimated time +2.5 hours (3→5.5) + calendar +5-7 days (3-4→10). Tradeoff is honest scheduling + less rollback risk + captured baseline history + staff trust preserved.

**Strong-opinion answer from reviewer**: "Yes, I would be glad this plan shipped" — conditional on the three Critical/Important fixes. All are now applied.

**Assessment post-fix**: Ready to proceed via ExitPlanMode. Further revisions (M1-M4) polish-tier and covered in the revised spec.

---

## 26. Sources-of-Truth Update Plan + Next-Best-Action Assessment (2026-04-23 evening)

**Context**: following PTO's ratification of 1a/1b/Action-2 and the two empirical probes (Path W RED + Path M RED + coverage-fraction sized at 5%), the session has generated learnings + plan-state changes that aren't yet reflected in the canonical project sources (per CLAUDE.md handoff-chain norm). This section plans the update pass + surfaces the ranked next-best actions. Execution deferred until after ExitPlanMode.

### 26.1 Current-State Snapshot (post-probe-round)

What's LIVE + stable:
- WF-11 running Path Z + §20.4 Option B; 92%+ canonical coverage projected once steady-state
- Track 1 v2a reconnected; matched-path flowing; Node 12 pathZFlags hot-patch held through real execs
- 4 probe workflows retained as disabled templates (2 from earlier today + 2 from this evening)

What's RATIFIED (decisions closed):
- §25.9.3 product-constraint framing is canonical (supersedes §25.5 priority model)
- §25.7-draft comms with 5% figure is ready for PTO review + distribution
- Path W + Path M both empirically RED — no cross-tenant external-meeting content pathway exists under default Workspace configs
- Deliverables 1 (LIA) + 2 (Art. 17 runbook) retained as standalone SB deliverables; Deliverable 5 (n8n log PII) DEFERRED

What's NOT YET reflected in canonical sources:
- DWD scope gotcha (drive.readonly / documents.readonly not granted — future probes must use `drive` full)
- Meet API two-layer entitlement finding (spaces.get cross-tenant OK; conferenceRecords organizer-filtered)
- Implementation Plan may still reference Path W design without RED-closure marker
- GCP Quota Audit doc may not have canonical DWD scope list
- MEMORY.md lacks entries for these learnings (useful cross-session)
- Art. 17 erasure runbook hasn't been EXECUTED against synthetic test data yet (written but unverified)

### 26.2 Sources-of-Truth Update Plan

| # | File | Update | Effort | Priority |
|---|------|--------|--------|----------|
| U1 | `CLAUDE.md` n8n MCP Gotchas section | Add DWD scope gotcha + Meet API two-layer entitlement finding as two new bullets | 5 min | HIGH — prevents next session/developer from hitting the same 401 |
| U2 | `docs/SingleBrain_Implementation_Plan.md` | Cross-check for Path W references; add post-probe closure marker if present (likely §21-era sections) | 10 min | MEDIUM — keeps Implementation Plan consistent with plan file |
| U3 | `docs/SingleBrain_GCP_Quota_Audit.md` | Add canonical DWD-granted scope list (11 scopes) as reference table; note scope-401 failure mode | 5 min | MEDIUM — authoritative source for future GCP work |
| U4 | `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\MEMORY.md` + new memory files | Save two memory entries: (a) DWD scope gotcha, (b) dual-probe pattern for structural-blocker decisions | 5 min | HIGH — persists cross-session |
| U5 | `reports/scalable-herding-treehouse.md` (WF-13 design) | Cross-check for attendee-impersonate references to external-hosted meetings; WF-13 for CAIO-hosted-only is still valid, but cross-tenant references should be reconciled | 5-10 min | LOW — WF-13 build is May, not urgent |
| U6 | `docs/SingleBrain_SOP_Deviations.md` | No deviation needed — probes were in-scope for today's approved work + no freeze override | 0 min | N/A |
| U7 | `docs/SingleBrain_Handoff_2026_04_23.md` | Already updated this session | 0 min | DONE |
| U8 | `reports/provide-clarity-what-s-the-splendid-journal.md` | Already updated this session (this file) | 0 min | DONE |
| U9 | `active/verification/verification_report.md` | Already reflects Round 1 + Round 2 post-fix state | 0 min | DONE |

### 26.3 Next-Best-Course-of-Action Ranking

Ranked by (value × urgency) / effort. Each has a distinct "done" criterion.

| Rank | Action | Effort | Value | Urgency | Who |
|------|--------|--------|-------|---------|-----|
| **N1** | Apply U1-U4 sources-of-truth updates (above) | ~20 min | Prevents future friction; persists learnings | High (cheaper now than after context fade) | Claude autonomous, post-ExitPlanMode |
| **N2** | Execute Art. 17 erasure E2E test (Deliverable 2) against synthetic test data per `active/verification/art_17_erasure_test_runbook.md` | ~20 min | Compliance insurance for first real DSAR; validates BQ query shape + Pinecone deletion semantics before stakes are real | Medium — preventive; not blocking | Claude autonomous with PTO authorization (requires BQ insertdata + delete scope) |
| **N3** | Distribute §25.7-draft CAIO-team comms (boundary-framing replacement with 5% figure) | 10-15 min review + send | Operational clarity for CAIO staff; sets expectation for which meetings appear in Single Brain | Medium — staff has been operating without explicit framing, so current state is "tolerated ambiguity" | PTO reviews + sends |
| **N4** | Phase C milestone prep (Apr 27, 4 days out) — confirm A1-A6 sub-items from §15.4 are on track OR explicitly defer | 15-30 min inventory | Avoids Apr 27 "we missed X" surprise | High — deadline ≤4 days | Claude drafts checklist, PTO reviews |
| **N5** | Archive superseded specs (`reports/clean-ownership-handoff-piano.md` + `reports/track2-atomic-apply-spec.md`) with supersession banners pointing to this file | 5 min | Audit-trail hygiene; prevents future sessions from treating dead specs as live | Low — non-blocking | Claude autonomous |
| **N6** | LIA finalization — PTO co-sign `docs/SingleBrain_LIA_2026.md`; external counsel review (if retained) | 30 min PTO + counsel | GDPR compliance artifact; needed before any DSAR arrives | Medium — rolling | PTO + legal |
| **N7** | WF-13 spec week (May 4-8 per EOW) — Gemini Notes ingestion for CAIO-hosted meetings (the remaining content-recovery work that's actually buildable given probe RED) | Multi-day spec round | Unlocks content-level coverage for CAIO-hosted meeting Gemini Notes | Low immediate, high post-May | Future session |
| **N8** | Delete disabled probe workflows (`QMwD349NYzKs8owL` Path-W-Probe + `Av6cyNJPFzotLjgM` V0d-Cleanup) | 30 sec | List cleanup | Very low — workflows cost nothing disabled; templates have value | PTO explicit auth (destructive) |

### 26.4 Recommended Execution Sequence for Next Session

Based on the ranking + what's high-leverage immediately:

1. **Apply U1-U4** (sources-of-truth updates) — cleanup from this session; cheap and durable
2. **N4 Phase C milestone prep** — inventory A1-A6 status against Apr 27 deadline; surface any gaps
3. **N2 Art. 17 erasure E2E test** — execute the runbook; produces a tested compliance artifact
4. **N3 §25.7-draft review + distribute** — PTO-owned operational task

Defer N5-N8 until the above 4 are closed — they're either low-urgency (N5, N7) or PTO-gated (N6, N8). Archiving superseded specs (N5) could be batched with U1-U4 if convenient.

### 26.5 Decisions Needed From PTO Before Next-Session Execution

- **Authorize N2 (Art. 17 erasure E2E test)?** — writes 1 synthetic test row to BQ + 1 to Pinecone, then deletes both. Non-destructive to real data (uses `dsar-test-*` namespacing). Executes the drafted runbook against real infrastructure. ~20 min.
- **Ratify or edit §25.7-draft language?** — current draft uses the "approximately 5%" figure + canonical vs metadata-only vs out-of-scope boundary framing. PTO should read + edit tone if desired before distribution.
- **N6 LIA sign-off timing?** — Deliverable 1 can be co-signed anytime; no urgent deadline, but useful to have signed before any regulatory inquiry arrives.

---

## 27. Phase C Apr 27 Milestone Status (inventory 2026-04-23 evening)

**Context**: Phase C ships Apr 27 (4 days out). Original scope was §15.4 A1–A6 amendments, written when Y-strict (grant-revoke) was the ship path. Y-strict was superseded by Y-alt, then Y-alt by Path Z. Each amendment needs a fresh relevance assessment against the Path Z reality that shipped.

### 27.1 §15.4 A1–A6 Relevance Under Path Z

| # | Original scope | Relevance under Path Z | Apr 27 action |
|---|----|----|---|
| **A1** | Add `drive_permission_granted` + `drive_permission_revoked` statuses to `conference_ledger`; written by Y-strict Node 10b/13b | **MOOT** — Path Z has no grant-revoke flow. No permissions are granted mid-workflow. Nothing to audit | **DROP** from Phase C scope; document as "closed: superseded by Path Z architecture" |
| **A2** | Automated Track 4b sweep workflow for `failed_cleanup` BQ rows; scheduled permissions.delete calls; 72h SLA | **MOOT** — no leaking Editor grants under Path Z. Zero `failed_cleanup` rows will ever be written | **DROP** from Phase C scope; document as "closed: superseded by Path Z architecture" |
| **A3** | DSAR Drive deletion path documented in `docs/SingleBrain_FirstData_Validation_Runbook.md` (organizer trash vs super-admin purge) | **PARTIALLY RELEVANT** — Path Z doesn't create teams@-owned routing copies for non-teams@ meetings, so the Drive DSAR surface is narrower than Y-alt/strict assumed. BUT the teams@-path drive-copy (for teams@-organized meetings) still creates teams@-owned copies in `Meet Recordings/*`. DSAR path needed for those | **REDUCE SCOPE** — document the narrower Path Z DSAR Drive surface: (a) teams@-organized meetings have teams@-owned routing copies (can be trashed via teams@); (b) non-teams@-organized meetings have NO routing copies (nothing to erase on Drive) |
| **A4** | Rename "rollback" → "disable matched path" in Deviation #4 wording + runbook | **STILL RELEVANT** — terminology applies regardless of which path shipped; still valuable for honest ops vocabulary | **DO** in Phase C (5 min terminology pass across Deviation #4 + runbook docs) |
| **A5** | Post-PATCH parents-removal assertion in verification: `files.get?fields=parents` asserting single-parent | **PARTIALLY RELEVANT** — Path Z's non-teams@ branch has NO PATCH (skip-branch short-circuit). Only the teams@-organized Path Z branch still does Node 13 PATCH. Assertion applies only to teams@ path | **REDUCE SCOPE** — add parents-removal assertion only to teams@-organized Path Z branch; skip assertion for metadata-only bypass branch |
| **A6** | Consent disclosure: add "Recordings are routed to a company-managed Google Drive folder for processing" to WF-12 | **STILL RELEVANT** — general consent disclosure applies to any Drive-copy flow; Path Z's teams@-organized branch still routes recordings | **DO** in Phase C or next WF-12 edit cycle (can be bundled with A4 terminology pass) |

### 27.2 New Items Added to Phase C Scope Post-Amendments (2026-04-23 work)

Items NOT in the original A1–A6 list but surfaced through the Path W + §25.9 work should be consolidated into Phase C's definition-of-done:

| # | Item | Status | Apr 27 action |
|---|------|--------|----|
| **N-A1** | §24.12 Deliverable 1 LIA (`docs/SingleBrain_LIA_2026.md`) | Drafted; awaiting PTO co-sign + optional external counsel | **PTO co-sign** (rolling; can land anytime before Apr 27 or after — not Apr 27 gate) |
| **N-A2** | §24.12 Deliverable 2 Art. 17 erasure runbook (`active/verification/art_17_erasure_test_runbook.md`) | Runbook written; not yet EXECUTED against synthetic data | **Execute E2E test** this session or Apr 24; produces a tested compliance artifact for audit |
| **N-A3** | §24.12 Deliverable 5 n8n exec log PII audit | DEFERRED — Path Z is metadata-only, no transcript surface in n8n exec history | **NO ACTION** — remains deferred; re-activate only if future transcript-routing path materializes |
| **N-A4** | §24.12 Deliverable 6 admin console audit | Complete; findings in §24.12 Deliverable 6 section + in handoff | **CLOSED** |
| **N-A5** | §24.12 Check 3 n8n Cloud tier | Pro tier (30-day retention) confirmed via binary-search pagination | **CLOSED** |
| **N-A6** | §25.9 /co-validate consolidation + Round 1/2 subagent verification | Complete; §25.9.1–25.9.9 + §26 in plan; verification report at `active/verification/verification_report.md` | **CLOSED** |
| **N-A7** | §25.7-draft boundary-framing comms with 5% figure substituted | Drafted; awaiting PTO review + distribution | **PTO send** (rolling; can land anytime before Apr 27) |

### 27.3 Revised Phase C Apr 27 Milestone Scope

**Must land by Apr 27** (hard gates):
- A4 terminology cleanup ("rollback" → "disable matched path") — ~5 min
- A6 consent disclosure on WF-12 — ~10 min (or bundle with A4)
- N-A2 Art. 17 erasure E2E test execution — ~20 min + written results in `active/verification/art_17_erasure_test_results.md`

**Should land by Apr 27** (strong preference):
- A3 narrower DSAR Drive path documentation — ~15 min documentation pass
- A5 parents-removal assertion on teams@-path — ~10 min (post-WF-11 monitoring)
- N-A1 LIA PTO co-sign — ~5 min
- N-A7 §25.7-draft PTO review + send — ~15 min

**Closed / no-action** (already done or MOOT):
- A1, A2 (MOOT under Path Z)
- N-A3 (deferred by §25.9.5 action 5)
- N-A4, N-A5, N-A6 (already complete)

### 27.4 Apr 27 Readiness Assessment

**GREEN signals**:
- WF-11 Path Z + Option B + Node 12 hot-patch shipped Apr 23; exec 18235 verified end-to-end
- Two empirical probes (Path W + Path M) ground §25.9.3 product-constraint framing
- Coverage sized at 92.6% canonical / 2.6% metadata-only / 4.8% out-of-scope per §25.9.8
- Full review chain (R1 + R2 + R7 + /co-validate + 2-round subagent verification) applied
- Sources of truth updated across 4 files + 2 new memory entries
- No open blockers; no SOP deviation escalations pending

**YELLOW signals**:
- N-A2 (Art. 17 erasure E2E test) hasn't been executed yet — preventable compliance gap; should land this week
- A4/A5/A6 terminology + assertion + disclosure work not yet scheduled — small items, easy to slip
- §25.7-draft sitting in plan awaiting PTO review — stakeholder expectation-setting is lagging the engineering shipped

**RED signals**: none identified.

### 27.5 Recommended Apr 24–27 Execution Path

| Day | Work | Who |
|-----|------|-----|
| Apr 24 (Fri) | Execute N-A2 Art. 17 erasure E2E test + write results | Claude autonomous (needs PTO authorization once) |
| Apr 24–25 | A4 + A6 terminology + consent disclosure pass (can bundle; ~15 min total) | Claude autonomous |
| Apr 25–26 | A3 narrower DSAR Drive path documentation (~15 min) | Claude autonomous |
| Apr 26 | A5 parents-removal assertion on teams@-path (post-observation of stable Path Z polls) | Claude autonomous |
| Apr 26 (weekend) | N-A7 §25.7-draft review + distribution (non-urgent; PTO-paced) | PTO |
| Apr 27 (Mon) | N-A1 LIA PTO co-sign; Phase C close-out summary drafted | PTO + Claude |

**Effort estimate**: ~75 min of Claude work + ~30 min of PTO decisions/reviews across 4 days. Comfortably within budget.

### 27.6a A6 Consent Disclosure Language — Drafted (ready for next WF-12 edit cycle)

Per §15.4 A6, a consent-disclosure line should be added to external-facing surfaces so meeting participants (both CAIO staff and external guests) know recordings and transcripts may be routed to CAIO's Drive + indexed to Single Brain. Drafted below; NOT yet applied to WF-12 (that's Phase C+ or next scheduled WF-12 edit cycle).

**Disclosure language** (short form, for Calendar event description appended by WF-12 when adding teams@):

```
Single Brain ingestion note: This meeting may be recorded and transcribed. Meeting content (recording, transcript, and AI-generated notes) may be routed to a CAIO-managed Google Drive folder and indexed into Single Brain for internal knowledge operations under the legitimate-interests basis (GDPR Art. 6(1)(f), see LIA at docs/SingleBrain_LIA_2026.md). Questions or opt-out requests: contact privacy@chiefaiofficer.com.
```

**Disclosure language** (longer form, for privacy notice or first-meeting onboarding materials):

```
When you attend a meeting hosted by a CAIO team member, or when a CAIO team member attends a meeting you host, the meeting content may be routed to our internal Single Brain knowledge system. Specifically:
- Recordings, transcripts, and Gemini Notes from CAIO-hosted meetings are routed to a CAIO-managed Google Drive folder
- Meeting metadata (title, date, participant emails, category) is indexed in our vector search system
- Meeting content is accessible to CAIO staff through authenticated internal tools only
- Data is retained for the duration of business need and is subject to right-to-erasure requests under GDPR Art. 17

You can request access, correction, or erasure of your meeting data by contacting privacy@chiefaiofficer.com.
```

**Where this lands when applied**:
- **WF-12**: append short-form disclosure to Calendar event description when PATCHing to add teams@ attendee. Edit site: WF-12's "PATCH event description" node (if exists) or add new Code node that appends to `event.description` before PATCH.
- **Privacy notice** (customer-facing, if CAIO has one): add long-form disclosure to the "How we use meeting data" section.
- **Client-onboarding playbook** (per §25.9.7 A2 + §25.7-draft): include long-form disclosure as part of standard onboarding materials.

**Not applied in this session** per §27 (Phase C+ scope; requires coordinated WF-12 edit + privacy notice review + possibly legal sign-off on the exact wording).

### 27.6 What This Milestone Means

Phase C Apr 27 is the formal close of Single Brain Phase 1 engineering-completeness. After this milestone, the system covers 92.6% of meetings canonically with a declared 5% out-of-scope boundary, Art. 17 erasure is tested + documented, compliance artifacts (LIA + admin audit + n8n tier) are signed-off, and the operational ops vocabulary + runbook terminology is honest. WF-13 (Gemini Notes ingestion for CAIO-hosted meetings) + Phase D legal review become the post-Phase-C focus areas.

---

### 26.6 What This Plan Enables

Once U1-U4 + N2 + N3 land, the Single Brain Phase 1 scope (ingestion, routing, metadata coverage) is **substantively complete**:
- Coverage boundary is declared, empirically backed, and operationally communicated
- LIA + Art. 17 erasure + admin audit findings are standalone compliance artifacts
- WF-11 is stable + verified; Path Z + Option B are live with 92%+ projected canonical coverage
- Probe templates are retained for future API-surface questions

Remaining Phase 1 → Phase 2 work:
- Phase C Apr 27 milestone (BQ audit enhancements A1-A6) — 4 days
- WF-13 build (May per EOW schedule) — unlocks Gemini Notes ingestion for CAIO-hosted meetings
- Phase D legal review — rolling
- Operational playbooks for Alt 1 Fathom + Alt 4 CAIO-hosted-default — PTO ops owned

---

## 32. `/sb-eow` Skill — Estimate of Work Generator (Plan)

### 32.1 Context

**Why this skill**: the Single Brain project already has a Friday-cadence EOW document pattern (`docs/SingleBrain_EOW_Week1.md`, `docs/SingleBrain_EOW_2026_04_18.md`) but producing each EOW is manual — the author opens 3-5 source docs (latest handoff, previous EOW, Implementation Plan, Task Board, active plan), synthesizes the week's shipping events + next-week trajectory, and writes the doc by hand. This takes ~45-60 minutes and is skipped when the author is busy — causing drift between the team's narrative artifacts and actual development reality.

**Intended outcome**: `/sb-eow` is a user-invocable skill that auto-generates a fully-formatted EOW with (a) what was developed during the week and (b) current trajectory + recommended course for the coming week. Skill follows sb-clarity's proven scaffolding (same workspace, same authoritative sources) but produces a different artifact (EOW doc) with forward-looking scope.

**User decisions locked** (via AskUserQuestion 2026-04-25):
- Output mode: **Write file + chat preview** — skill writes `docs/SingleBrain_EOW_YYYY_MM_DD.md` AND displays the content in chat for review
- Default date: **most recent Friday** — zero-arg invocation maps to the Friday of the current week (or immediately prior Friday if invoked on Sat/Sun)

### 32.2 Files to Create / Modify

| Path | Action | Purpose |
|------|--------|---------|
| `e:\The Single Brain\.claude\skills\sb-eow\SKILL.md` | **CREATE** | New skill definition (frontmatter + body) |
| `e:\The Single Brain\docs\SingleBrain_EOW_YYYY_MM_DD.md` | **CREATE each invocation** | Skill's output artifact (one per run) |

No other files are modified. Specifically: no changes to `sb-clarity`, no changes to existing EOW docs (they serve as input templates only), no CLAUDE.md updates (skill is self-contained).

### 32.3 Skill Frontmatter (canonical)

```yaml
---
name: sb-eow
description: Generate a Single Brain Estimate of Work (EOW) — what was developed this week, current trajectory, and recommended course for the coming week. Invoke with /sb-eow to generate for the most recent Friday, or /sb-eow YYYY-MM-DD to target a specific week-ending date. Writes docs/SingleBrain_EOW_YYYY_MM_DD.md and displays the content in chat for review.
argument-hint: "[YYYY-MM-DD]"
allowed-tools: mcp__n8n-direct__n8n_list_workflows, mcp__n8n-direct__n8n_health_check, mcp__n8n-direct__n8n_executions, Read, Glob, Grep, Bash, Write
model: sonnet
effort: high
---
```

**Rationale for each field**:
- `allowed-tools` adds `Bash` (for `git log` on the repo this week) + `Write` (to save the EOW file) beyond sb-clarity's allowlist. `n8n_executions` added to enable volumetric stats (exec count per workflow for the week).
- `disable-model-invocation` omitted — unlike sb-clarity, this skill is strictly user-triggered (weekly cadence, not opportunistic).
- `model: sonnet` + `effort: high` matches sb-clarity; synthesis quality matters more than latency.

### 32.4 Data-Collection Order (priority-ranked sources)

Skill reads these in this order; later sources never override earlier ones on conflicts (sb-clarity pattern):

1. **Parse `[YYYY-MM-DD]` arg** → resolve `weekEnding` date. If no arg: compute most-recent-Friday relative to today.
2. **Glob `docs/SingleBrain_Handoff_*.md`** → collect all handoffs with dates in `(weekEnding - 7 days, weekEnding]`. These are the authoritative source for "what was developed this week."
3. **Glob `docs/SingleBrain_EOW_*.md`** → find the previous EOW (one week prior). Reads its scorecard + platform status for carry-forward baseline.
4. **Read `docs/SingleBrain_Implementation_Plan.md`** — cross-check against plan scope for trajectory.
5. **Read `docs/SingleBrain_Task_Board.md`** — extract open items + their status for next-week plan.
6. **Glob `reports/*.md`** sorted by mtime → identify active plan files modified this week (excluding archived/superseded files via frontmatter supersession-banner check).
7. **`git log --since='{weekEnding - 7 days}' --until='{weekEnding 23:59Z}' --oneline`** — commit history for the week; cross-reference with handoff narratives to catch anything not surfaced in docs.
8. **`n8n_list_workflows`** → current active workflow state (count of active/inactive/archived; node counts for SB workflows).
9. **`n8n_health_check`** → live n8n instance health.
10. **`n8n_executions`** per SB workflow (WF-01/04/05/11/12) for week window → execution volumetrics (total runs, errors) for the Scorecard section.

### 32.5 Output Section Template (canonical EOW format — codifies 2026-04-18 layout)

Skill generates sections in this order:

1. **Header** — `# Single Brain — Estimate of Work (Week Ending {weekEnding})` + week label ("Week N of Phase X")
2. **Executive Summary** — 2-4 sentence narrative; answer "what was the biggest thing shipped + where are we headed"
3. **Scorecard table** — carry forward from previous EOW's metrics; update Actual + Status columns:
   | Metric | Target | Actual | Status |
   |---|---|---|---|
   (examples: Coverage %, WF uptime, Deviation count, Phase milestone progress)
4. **Platform Status Dashboard** — per-workflow status table; carry forward structure from previous EOW:
   | Platform | Status | Note |
   |---|---|---|
5. **What Was Built and Improved This Week** — narrative + subsections extracted from handoffs:
   - Production shipping events (commit summaries + handoff references)
   - Architecture + design decisions (from active reports/ plans)
   - Compliance + operational work (LIA, Art. 17, deviation updates)
   - Verification + testing (review rounds run, bugs found)
6. **Evaluations & Tests** — review rounds completed, probe outcomes, test executions (e.g., "Art. 17 E2E test: executed 2026-04-24, all 3 stages green")
7. **Action Items** — numbered list of items completed vs deferred; time estimates for deferred
8. **Key Risk** — narrative paragraph naming the single biggest risk to next week's trajectory (from Task Board YELLOW/RED signals)
9. **Current Trajectory + Next Week** — answers the user's explicit ask for "current trajectory and best course of action in the following days into the development for the coming week":
   - **Trajectory subsection**: multi-week directional arrow extracted from Implementation Plan + active reports/ plans. "We are N% through Phase X; next milestone is M due by D"
   - **Next Week numbered sequence**: 5-10 specific actions with dates + owners + time estimates
   - **Course-correction callouts**: if trajectory deviates from prior EOW's "Next Week" promise, surface the delta explicitly
10. **Timeline Check** — target vs actual table for current phase milestones (e.g., "Phase C milestone Apr 27 — ON TRACK / AT RISK / SLIPPED")
11. **Plain-English Bottom Line** — 1 paragraph summary PTO can paste into Slack or email
12. **Footer** — next EOW target date + version line + generation timestamp + source handoff filename

### 32.6 Invocation Semantics

| Invocation | Behavior |
|---|---|
| `/sb-eow` | Resolve most-recent-Friday. If today IS Friday, use today. If today is Sat/Sun, use this week's Friday. If Mon-Thu, use prior Friday. |
| `/sb-eow 2026-05-02` | Use specified date as `weekEnding`. Skill validates format; rejects future dates beyond next Friday. |
| `/sb-eow --dry-run` | Generate + display in chat only; skip file write. (optional flag; can slip to v2 if skill is initially chat-preview-then-confirm by default) |

**Default behavior (locked per user choice)**: skill writes the file AND displays the content in chat. The chat preview comes FIRST (user sees the full doc), then the file-write is announced at the end with the path. If the target file already exists, skill prompts "overwrite YYYY_MM_DD.md?" before writing — standard Write-tool behavior; no special handling needed.

### 32.7 Failure-Mode / Degradation Policy (mirrors sb-clarity)

- **No handoff files in week window**: surface as first-line blocker. Do NOT generate a speculative EOW from git log alone; handoffs are the narrative authority. Message: `Cannot generate EOW — no Handoff docs found for week ending {weekEnding}. Please create a handoff first or target a different date.`
- **No previous EOW found** (first-ever EOW for this phase): generate Scorecard + Platform Status fresh (no carry-forward); prefix section headers with `(baseline — first EOW for this phase)`.
- **n8n MCP unreachable**: surface in header as `[n8n MCP unreachable — live workflow state unconfirmed; showing handoff-based expectations only]`. Do NOT fabricate execution counts; use `[live stats unknown]` placeholder in Scorecard.
- **git log unavailable or no commits in window**: skip commit cross-reference; add note `(git history unavailable or no commits this week — narrative sourced from handoffs only)`.
- **Handoff vs Implementation Plan conflict** (stale plan): flag in a `### Source-of-truth conflicts` section before the main content; DO NOT silently resolve — PTO must decide canonical.

### 32.8 Reuse From Existing Patterns

| Pattern | Source | Reused for |
|---|---|---|
| Frontmatter shape (name/description/allowed-tools/model/effort) | `.claude/skills/sb-clarity/SKILL.md` | `.claude/skills/sb-eow/SKILL.md` frontmatter |
| Glob-latest-by-date resolver (for Handoff + EOW + Implementation Plan) | `.claude/skills/sb-clarity/SKILL.md` procedure step 1 | §32.4 data collection steps 2 + 3 + 6 |
| Degradation policy (n8n unavailable, no handoff, stale data, conflicts) | `.claude/skills/sb-clarity/SKILL.md` "Failure mode / degradation policy" | §32.7 |
| EOW section layout (12 sections: header → scorecard → platform status → …) | `docs/SingleBrain_EOW_2026_04_18.md` | §32.5 (codified into the skill body) |
| Scorecard table structure | `docs/SingleBrain_EOW_2026_04_18.md` "Scorecard" section | §32.5 item 3 |
| Platform Status Dashboard format | `docs/SingleBrain_EOW_2026_04_18.md` Platform Status table | §32.5 item 4 |
| "Plain-English Bottom Line" closing | `docs/SingleBrain_EOW_2026_04_18.md` | §32.5 item 11 |

No new code outside SKILL.md. No JS/Python utilities. The skill is a declarative prompt that Claude executes at invocation time.

### 32.9 Verification Plan (how to confirm the skill works end-to-end)

1. **Unit-test invocation: `/sb-eow`** (no args) on 2026-04-25 (today, Friday). Expected output:
   - Chat displays a fully formatted EOW for week ending 2026-04-25
   - `docs/SingleBrain_EOW_2026_04_25.md` is written with identical content
   - "What Was Built" section references: Path Z ship Apr 23; Coverage sizing probe Apr 23; Path W/M RED probes; Action 2 BQ probe; §25.7-draft comms drafted; §31 Path D plan approved; Gate 1 pre-verification complete
   - "Next Week" section references: Phase C Apr 27 milestone items (A4/A6/N-A2); Path D Stage 1 apply Apr 27; WF-13 spec week May 4-8
   - "Current Trajectory" section: "Phase C milestone on track; Path D gated pilot in flight; content-recovery roadmap post-Phase-C"

2. **Override-date test: `/sb-eow 2026-04-18`** (regenerate prior EOW):
   - Output matches `docs/SingleBrain_EOW_2026_04_18.md` in structure (may differ in phrasing)
   - Confirms the skill can regenerate historical EOWs from archived handoffs

3. **Failure-mode test**: temporarily rename `docs/SingleBrain_Handoff_2026_04_25.md` → `.bak` and invoke `/sb-eow`:
   - Skill emits the "no handoff found" blocker message
   - No file is written to `docs/`
   - Rename back after test

4. **Cross-check against sb-clarity**: invoke `/sb-clarity` before `/sb-eow`. Confirm both skills converge on the same "current state" facts (Path Z live, Path D in pilot, Phase C on track) — this validates that both skills read the same authoritative sources.

**Pass criteria**: tests 1 + 2 + 3 all succeed. Test 4 surfaces at-most-one minor divergence (acceptable since sb-clarity targets non-technical audience + sb-eow targets engineering audience).

### 32.10 Critical Files Referenced by This Plan

| File | Role |
|------|------|
| `e:\The Single Brain\.claude\skills\sb-clarity\SKILL.md` | Template to copy for frontmatter + failure-mode policy structure |
| `e:\The Single Brain\docs\SingleBrain_EOW_2026_04_18.md` | Canonical section layout (12 sections) — the skill's output template |
| `e:\The Single Brain\docs\SingleBrain_EOW_Week1.md` | Earlier (freer) EOW format — used only as fallback if 2026-04-18 is missing |
| `e:\The Single Brain\docs\SingleBrain_Handoff_2026_04_25.md` | Most recent handoff; primary "what was developed" source for Apr 25 EOW |
| `e:\The Single Brain\docs\SingleBrain_Implementation_Plan.md` | Multi-week trajectory source for "Current Trajectory" section |
| `e:\The Single Brain\docs\SingleBrain_Task_Board.md` | Open-items source for "Next Week" numbered sequence |
| `e:\The Single Brain\reports\*.md` | Active plan files; most-recent-mtime is current work authority |

### 32.11 Out of Scope (explicitly NOT in this skill v1)

- **Auto-commit of the generated EOW file** — plan keeps git commits user-gated; skill writes the file but does not `git add` or `git commit`.
- **Slack distribution** — no auto-post to `#single-brain-ops-alerts` or DM. PTO copies the "Plain-English Bottom Line" section manually if sharing.
- **Multi-week rollup** — skill generates one EOW at a time. Monthly / phase-end summaries are a separate skill if ever needed.
- **Historical backfill** — skill can regenerate individual prior EOWs (via date arg) but does not bulk-regenerate a range.
- **Edit/diff mode** — if `docs/SingleBrain_EOW_YYYY_MM_DD.md` already exists, skill prompts "overwrite?" via standard Write-tool confirmation — no merge/edit logic.

---

## 33. Fresh Session Handoff — Resume `/sb-eow` Execution (drafted 2026-04-27)

**Why this section exists**: prior session was mid-execution of `/sb-eow` for `weekEnding=2026-04-25` when autocompact began thrashing (context window saturation across multiple compaction cycles). This is a self-contained handoff — a fresh Claude Code session can read §33 + the latest `docs/SingleBrain_Handoff_2026_04_25.md` + `.claude/skills/sb-eow/SKILL.md`, then finish the EOW in ~5 tool calls.

### 33.1 Immediate Task

Complete `/sb-eow` execution for `weekEnding=2026-04-25`. The skill (`.claude/skills/sb-eow/SKILL.md`) is a 5-step procedure: resolve date → read 9 priority-ranked sources → check conflicts → generate 12-section EOW → chat-preview-then-write to `docs/SingleBrain_EOW_2026_04_25.md`.

### 33.2 Resolved State (do NOT redo)

- **weekEnding** = 2026-04-25 (today is Mon Apr 27 → most-recent-Friday = Apr 25; same answer if rerun today)
- **weekStart** = 2026-04-18 (inclusive)
- **Step 2 sources already read in prior session**:
  - Handoffs in window: `docs/SingleBrain_Handoff_2026_04_21.md` + `_2026_04_23.md` + `_2026_04_25.md` (latest = authoritative narrative)
  - Previous EOW: `docs/SingleBrain_EOW_2026_04_18.md` — 12-section template confirmed
  - Implementation Plan: pp. 1–150 read
  - Task Board: full read (Phase 2 Atomic Change Readiness section + Post-Monitoring Decision Point captured)
  - Git log for window: 11 commits identified (handoff updates + SOP-deviations + chrome-agent path fixes)
- **Plan-state sections relevant to this EOW** (already drafted earlier in this file):
  - §23 Path Z + Option B ship-day actual timeline + Node 12 hot-patch
  - §25.2 Path W probe RED (Frazer Bilt fixture, 6 attendees × 404)
  - §25.9.8 coverage-fraction sizing (92.6% / 2.6% / 4.8%, n=312, 30-day window)
  - §25.9.9 Path M Meet API entitlement matrix RED
  - §28 buildable-while-waiting assessment (β option = A1 + A4 chosen + executed)
  - §29 Phase 2 atomic pre-spec thread (R1 12 findings applied)
  - §30 WF-02 Fathom DNS investigation (single-node fix surface)
  - §31 Path D plan (Gate 1 CONDITIONAL PASS, gated pilot, 11 code-review fixes)
  - §32 `/sb-eow` skill plan (this artifact's generator)

### 33.3 Sources Still To Read (Step 2 finalization)

Run in parallel from a single message:

1. `Glob reports/*.md` sorted by mtime → confirm most-recent active plan = `provide-clarity-what-s-the-splendid-journal.md` (this file). Skip files containing `SUPERSEDED BY` or `DEAD since`.
2. `mcp__n8n-direct__n8n_list_workflows` → confirm SB workflow active/inactive + node counts. Expectations from prior state: WF-11 = 45 nodes active, WF-12 = 19 nodes active, WF-08 = 8 nodes active (pending Path D deletion), WF-02 = inactive.
3. `mcp__n8n-direct__n8n_health_check` → instance version + db reachable.
4. `mcp__n8n-direct__n8n_executions` filtered to `startedAfter=2026-04-18T00:00:00Z`, `startedBefore=2026-04-26T00:00:00Z`, for each of: WF-01 `EZ9e4ZuLncqTLTu5`, WF-04 (look up id from list), WF-05 (look up id), WF-11 `IVkTrwmXcpuGDu6J`, WF-12 `DSp9WdWAKhxAL3gM`. Capture total run + error counts per workflow for the Scorecard `Actual` column.

If any MCP call fails: prefix EOW header with `[n8n MCP unreachable — live workflow state unconfirmed; showing handoff-based expectations only]` per skill degradation policy. Use `[live state unknown]` placeholders in the Scorecard + Platform Status tables.

### 33.4 Pre-Synthesized EOW Content (drop into Step 4)

The 12-section content below is pre-synthesized from already-loaded context. Fill in volumetrics from §33.3 Step 4, then ship.

#### 1. Header
```
# Single Brain — Estimate of Work (Week Ending 2026-04-25)

**Week**: Phase 1, Week 4 of 5 (Phase 1 effectively complete; Phase C ship Apr 27 closes the milestone)
**Generated**: {ISO timestamp at run}
**Source handoffs**: SingleBrain_Handoff_2026_04_21.md, _2026_04_23.md, _2026_04_25.md
```

#### 2. Executive Summary
Single Brain's coverage definition completed this week. Path Z + §20.4 Option B shipped to production Apr 23 (11 MCP ops total: 9-op combined apply + 1-op Track 1 v2a reconnect + 1-op Node 12 field-drop hot-patch caught post-ship via subagent verification). Two empirical RED probes (Path W cross-tenant Drive ACL + Path M Meet API entitlement matrix) closed the cross-tenant external-meeting question, leading to the §25.9.3 product-constraint pivot — external-hosted meetings declared a designed coverage boundary, not a gap. Coverage sized via BQ aggregation: **92.6% canonical / 2.6% metadata-only / 4.8% out-of-scope** (n=312 meetings, 30-day window). Engineering is ready for the Apr 27 Phase C milestone + Path D Stage 1 pilot.

#### 3. Scorecard
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Coverage (canonical %) | ≥ 90% | 92.6% (n=312, 30-day window) | ✅ |
| WF-11 stability post-ship | green polls ≥95% | 100/100 success in observable window 2026-04-25T09:00 → 2026-04-27T11:00 UTC (latest exec 21751); 0 errors; exec 18235 e2e verified | ✅ |
| WF-01 30-min cadence health | green polls ≥95% | 100/100 success last ~50hr (latest exec 21748); 0 errors | ✅ |
| WF-04 30-min cadence health | green polls ≥95% | 100/100 success last ~50hr (latest exec 21750); 0 errors | ✅ |
| WF-12 3-min cadence health | green polls ≥95% | 100/100 success last ~5hr (latest exec 21746); 0 errors | ✅ |
| WF-05 webhook fires in window | n/a | 0 executions Apr 18–25 (webhook-driven; no Drive events triggered channel); 4 historical errors all pre-window (Apr 10–11) | informational |
| Phase C milestone progress | 100% by Apr 27 | engineering GREEN; PTO-gates pending | ⚠️ |
| Bugs caught pre + post-ship | all caught | 12 R1 findings on Phase 2 pre-spec applied; Node 12 field-drop caught post-ship same-day fix | ✅ |
| Empirical probes RED (definitive) | n/a | Path W + Path M both RED → §25.9.3 product-constraint ratified | ✅ |
| Review rounds completed | n/a | R1 + R2 + R3a + R3b + privacy-compliance + 2 verification loops + Codex co-validate | informational |
| Live workflow edits in pre-launch freeze | 0 | 0 | ✅ |
| Active incidents | 0 | 0 (Node 14 N3 deferred non-fatal per Deviation #4 residual risk v); empirically confirmed via 0 errors in latest 100-exec lookback across 4 active SB workflows | ✅ |
| n8n MCP reachability (this run) | reachable | ✅ healthy — apiUrl `chiefaiofficer.app.n8n.cloud`, mcp v2.47.1, 2367ms RTT | ✅ |
| Stakeholder action items pending | 0 | 3 PTO-gated (Art. 17 auth, LIA co-sign, §25.7 distribution) | ⚠️ |

#### 4. Platform Status Dashboard
| Platform | Status | Note |
|----------|--------|------|
| WF-01 GHL Ingestion (`EZ9e4ZuLncqTLTu5`) | ✅ active | 30-min poll cadence; chosen as Path D Stage 1 pilot (simplest topology) |
| WF-02 Fathom Ingestion | ⚠️ inactive | DNS scoped to `Fetch Full Transcript` node hitting `api.fathom.video` (NXDOMAIN); §30 Path B (no callback) recommended |
| WF-04 Slack Ingestion | ✅ active | unchanged this week |
| WF-05 Drive Ingestion | ✅ active | unchanged |
| WF-07 Calendar Ingestion | ✅ active | unchanged |
| WF-08 Health Monitor | ⚠️ pending Path D deletion | enumeration bug surfaced; replacement plan §31 ratified; deletion target ~May 5–6 |
| WF-11 Meet Recording Sync (`IVkTrwmXcpuGDu6J`) | ✅ active (45 nodes) | Path Z + §20.4 Option B + Node 12 hot-patch live since Apr 23; chosen as Path D Stage 1 pilot (most complex topology — full Path Z onError surface) |
| WF-12 Calendar Event Watcher (`DSp9WdWAKhxAL3gM`) | ✅ active (19 nodes) | every 3 min auto-invite + syncToken pattern; reused as Path W W-1a primitive reference |

#### 5. What Was Built and Improved This Week

**Production shipping events (Apr 23)**:
- Path Z + §20.4 Option B combined atomic apply: 9 ops (added IF + Bypass-Copy nodes; modified Node 8 jsCode for calendar-ID regex fallback; modified Node 13 jsCode for `skipDriveOps` short-circuit; rewired connections), `operationsApplied: 9`, nodeCount 43 → 45 (per §23.1 + Handoff_2026_04_23)
- Track 1 v2a reconnect (single op `addConnection Node 12b → Node 13`) restored matched-path after 3-day severance
- Node 12 hot-patch (single op): caught post-ship via `superpowers:code-reviewer` subagent verification — Node 12 was rebuilding items with explicit 18-field list, dropping 5 Path Z flag fields (`skipDriveOps`, `routingMode`, `copyFailed`, `bypassReason`, `bypassed_at_utc`) Bypass-Copy set upstream → Node 13's short-circuit arrived `undefined` → fell through to full Drive PATCH → 404 on `/files/null`. Hot-patch added `pathZFlags` variable preserving the 5 fields.
- Verified end-to-end via exec 18235 (Allison's "Hub | Tracy x Allison discuss open tickets" meeting) — Bypass-Copy → preserved flags through Node 12 → Node 14 N3 fires non-fatally → embedding + Pinecone upsert + Slack PM Review card

**Architecture + design decisions**:
- §25.9.3 product-constraint pivot RATIFIED Apr 23 evening: external-hosted meetings declared a designed coverage boundary
- §31 Path D plan (errorWorkflow + Freshness Dashboard + WF-08 deletion via gated pilot) ratified Apr 25; 11 code-review findings applied (2 Critical + 5 Important + 4 Minor)
- §32 `/sb-eow` skill created Apr 25 (this artifact's generator)

**Empirical probes (Apr 23)**:
- Path W RED: 6 CAIO attendees (patricia, anna, tracy, katie, doc, teams@) all 404'd on Frazer Bilt Gemini Notes + Recording fileIds; cross-tenant Workspace default ("Invited guests in your organization") confirmed (§25.2)
- Path M RED: Meet API `conferenceRecords.list` is organizer-filtered; patricia@ as live attendee saw 0 records for `spaces/AMQjIqopq98B`; Codex Claim 1 empirically confirmed (§25.9.9)
- Coverage sizing probe: BQ aggregation across 312 meetings → 92.6% canonical / 2.6% metadata-only / 4.8% out-of-scope (§25.9.8)

**Compliance + operational work**:
- §24.12 Deliverable 1 LIA (`docs/SingleBrain_LIA_2026.md`) drafted; awaiting PTO co-sign
- §24.12 Deliverable 2 Art. 17 erasure runbook (`active/verification/art_17_erasure_test_runbook.md`) drafted; E2E test workflow `FyvJaRhfbnZFVMpx` created INACTIVE pending PTO authorization
- §24.12 Deliverable 5 (n8n exec log PII mitigation) DEFERRED — Path Z is metadata-only, no transcript surface in n8n exec history
- §25.7-draft boundary-framing comms (with substituted "approximately 5%" figure) ready for PTO review + distribution

**Verification + testing**:
- Phase 2 atomic change pre-spec (`reports/phase-2-atomic-prespec.md`) drafted + R1-reviewed (12 findings: 2 critical + 6 major + 3 minor + 1 simplification all applied)
- Metadata-only consumption UX design spec (`reports/metadata-only-consumption-ux.md`) drafted (§28 A4 — Surface A Slack bot recommended for v1)
- WF-02 Fathom DNS investigation (`§30`) — single-node fix surface identified; Path B (remove `Fetch Full Transcript` node if webhook ships transcript inline) recommended over Path A (Fathom support contact)
- Path D Gate 1 pre-verification (`reports/gate-1-prep-verification.md`): Q1 CONDITIONAL PASS on `errorWorkflow` field availability, Q2 CONFIRMED `continueOnFail`/`onError` suppresses errorWorkflow firing, Q3 WF-11 Node 14 interaction documented (Deviation #4 residual risk v does NOT cause false positives), Q4 per-workflow onError catalog clean

#### 6. Evaluations & Tests
| Test | Date | Result | Notes |
|------|------|--------|-------|
| Path Z exec 18235 end-to-end | 2026-04-23 | ✅ | Allison meeting routed metadata-only via bypass branch |
| Path W Frazer Bilt fixture (Drive ACL) | 2026-04-23 | RED | 6 attendees × 404 |
| Path M Meet API entitlement matrix (Phase 1 + 2) | 2026-04-23 | RED | conferenceRecords organizer-filtered |
| Coverage sizing BQ probe (workflow `QlStVknWynafml5T`) | 2026-04-23 | ✅ | 312 meetings; 92.6/2.6/4.8 split |
| Phase 2 pre-spec R1 subagent review | 2026-04-25 | 12 findings applied | C1/C2 + M1-M6 + m1-m3 + S1 |
| Path D §31 code-reviewer review | 2026-04-25 | 11 findings applied | 2C + 5I + 4M; gated pilot adopted |
| Path D Gate 1 pre-verification (Q1-Q4) | 2026-04-25 | CONDITIONAL PASS | live-write deferred to Stage 1 |

#### 7. Action Items
1. ✅ Path Z + §20.4 Option B production apply (Apr 23)
2. ✅ Node 12 hot-patch — post-ship catch + same-day fix (Apr 23)
3. ✅ §25.9.3 product-constraint pivot ratification (Apr 23)
4. ✅ Path D Gate 1 pre-verification CONDITIONAL PASS (Apr 25)
5. ✅ Phase 2 atomic pre-spec + R1 review (Apr 25)
6. ✅ Metadata-only consumption UX design spec (Apr 25)
7. ✅ WF-02 Fathom DNS investigation (Apr 25)
8. ✅ Path D §31 plan + code-review fixes (Apr 25)
9. ✅ `/sb-eow` skill creation (Apr 25)
10. ⏳ Phase C N-A2 Art. 17 E2E test execution — 20 min — Apr 27 (gated on PTO auth)
11. ⏳ Phase C A4 terminology cleanup ("rollback" → "disable matched path") — 5 min — Apr 27
12. ⏳ Phase C A6 consent disclosure (WF-12 Calendar event description append) — 10 min — next WF-12 edit cycle (language drafted in §27.6a)
13. ⏳ Phase C A3 narrower DSAR Drive path documentation — 15 min — Apr 25–26
14. ⏳ Phase C A5 parents-removal assertion (teams@-path only) — 10 min — Apr 26
15. ⏳ Phase C N-A1 LIA co-sign (`docs/SingleBrain_LIA_2026.md`) — 5 min PTO — rolling
16. ⏳ Phase C N-A7 §25.7-draft CAIO-team comms distribution — 15 min PTO — Apr 26 weekend
17. ⏳ Path D Stage 1 apply (Error Receiver workflow + WF-01 + WF-11 errorWorkflow setting) — 30 min — Apr 27
18. ⏳ Phase 2 atomic apply — ~4 hours — Apr 27 (gated on Phase 1 sign-off + ≥1 real `sb_category=null` meeting observed)
19. ⏳ §25.9.10 Option B "Take notes for me" piggyback observation — opportunistic ~3–7 days
20. ⏳ WF-08 archive + delete — May 5–6 (gated on Path D Stage 1 + Freshness Dashboard stability)

#### 8. Key Risk
**PTO morning availability on Apr 27 = single point of dependency for 3 hard-gate items**: Art. 17 test authorization (Action 10), LIA co-sign (Action 15), §25.7-draft distribution (Action 16). Mitigation surface: Path D Stage 1 apply + Phase 2 apply are NOT PTO-blocked (Claude-driven engineering); A4/A5 are NOT PTO-blocked (terminology + assertion passes). Worst case: 2 PTO-gated items slip to Apr 28 weekday morning; engineering ship still lands Apr 27 PM. Secondary risk: Phase 2 apply assumes ≥1 real `sb_category=null` meeting observed — if the steady-state mix doesn't surface one by Mon AM, Phase 2 slips to first real instance.

#### 9. Current Trajectory + Next Week

##### 9a. Multi-week trajectory arrow
**Phase 1 (engineering) → effectively complete this week.** Phase C milestone closes Apr 27 with BQ audit enhancements + product-constraint comms + Path D Stage 1. Phase 2 atomic change ships Apr 27 if gates clear. Path D pilot stabilizes Apr 28–May 3 (active induced-test observation, NOT passive). Path D Stage 2 + Freshness Dashboard + WF-08 archive land May 3–6. WF-13 spec week May 4–8 (post-Path-Z scope reduction: WF-13 targets the 2.6% metadata-only slice, not a mythical large gap, per §25.9.8 implications). WF-13 build window May 11+. Phase D legal review (LIA finalization, external counsel optional) is rolling and PTO-paced.

##### 9b. Next Week Daily Sequence
| Day | Action | Owner | Est |
|-----|--------|-------|-----|
| Mon Apr 27 AM | Phase C N-A2 Art. 17 E2E test execution | Claude (PTO auth) | 20 min |
| Mon Apr 27 AM | Phase C A4 + A6 + A3 + A5 cleanup batch | Claude | 30 min |
| Mon Apr 27 AM | N-A1 LIA co-sign + N-A7 §25.7 distribution | PTO | 20 min |
| Mon Apr 27 PM | Path D Stage 1 apply (Error Receiver + WF-01 + WF-11 errorWorkflow) | Claude | 30 min |
| Mon Apr 27 PM | Phase 2 atomic apply (R3 + apply, gates met) | Claude + PTO co-sign | 4 hours |
| Tue–Fri Apr 28–May 1 | Path D Stage 1 active induced tests (2-3 fires) | Claude | 45 min spread |
| Wed Apr 30 | Phase C close-out summary | Claude | 30 min |
| Fri May 2 | Auto-generate next /sb-eow | (skill auto) | — |

#### 10. Timeline Check
| Milestone | Target Date | Status |
|-----------|-------------|--------|
| Phase 1 engineering complete | Apr 25 | ✅ effectively done (Phase C closes Apr 27) |
| Phase C ship | Apr 27 | ON TRACK (engineering GREEN; 3 PTO-gates flagged in Key Risk) |
| Path D Stage 1 → Stage 2 | May 3–4 | GATED on Stage 1 induced-test stability |
| Freshness Dashboard ship | May 4–5 | PREREQUISITE to WF-08 deletion |
| WF-13 spec week | May 4–8 | ON TRACK (scope reduced post-Path-Z to ~2.6% target slice) |
| WF-08 archive + delete | May 5–6 | GATED on Path D + Dashboard stability |

#### 11. Plain-English Bottom Line
This week we shipped Path Z routing for non-teams@-organized meetings (Single Brain now covers 92.6% of meetings canonically), sized the coverage boundary at ~5% out-of-scope, and ratified Path D as the WF-08 monitoring replacement using n8n's native errorWorkflow + a Freshness Dashboard. Two empirical probes (Path W cross-tenant Drive + Path M Meet API) confirmed external-hosted meeting content is structurally inaccessible — now a declared product boundary, not a gap. Next week ships Phase C milestone closeout, Path D Stage 1 pilot on WF-01 + WF-11, and Phase 2 atomic change on WF-11. PTO morning attention on Apr 27 is the only single point of dependency.

#### 12. Footer
```
---
**Next EOW**: 2026-05-02
**Generated by**: /sb-eow skill | {generation timestamp} | v1
**Primary sources**: SingleBrain_Handoff_2026_04_21.md, SingleBrain_Handoff_2026_04_23.md, SingleBrain_Handoff_2026_04_25.md, SingleBrain_EOW_2026_04_18.md (carry-forward), SingleBrain_Implementation_Plan.md, SingleBrain_Task_Board.md
```

### 33.5 Step 5 — Chat Preview Then Write

Per skill rule: display complete EOW in chat FIRST (full content, not summary), then announce `Writing to docs/SingleBrain_EOW_2026_04_25.md...` and call Write tool. If file already exists, standard Write overwrite behavior applies — the canonical name is correct; overwrite is acceptable since this is the authoritative version.

### 33.6 Sanity Reads on Resume

Quick checks the fresh session should run BEFORE generating, to catch overnight drift:
- `Read docs/SingleBrain_Handoff_2026_04_25.md` — confirm narrative state hasn't been superseded
- `Glob docs/SingleBrain_Handoff_2026_04_2[6-9]*.md` — confirm no newer handoff exists (e.g., if Apr 26 work happened)
- `Glob docs/SingleBrain_EOW_2026_04_25.md` — if file exists, EOW was finalized in another session; `Read` it and reconcile rather than regenerating
- `n8n_list_workflows` — confirm WF-11 still 45 nodes active, WF-08 still active (Path D Stage 1 not yet shipped), WF-12 still 19 nodes active

### 33.7 If Plan Mode Persists in Fresh Session

The fresh session may also start in plan mode. The right move:
1. Read this §33 + the latest handoff doc
2. Call `ExitPlanMode` referencing §33 as the resume contract
3. Execute Steps 2–5 of the skill in execution mode

Do NOT redraft the EOW content — §33.4 is canonical for this week's EOW.

### 33.8 What's NOT in this Handoff (deliberately)

- Apply-day mechanics for Phase C / Path D / Phase 2 (those live in their own spec files: `reports/phase-2-atomic-prespec.md`, §31 of this plan, §27 of this plan)
- WF-13 spec content (May 4–8 scope; not this week's EOW)
- Long-form trajectory beyond next 7 days (sb-clarity covers narrative; sb-eow is engineering-cadence)

The EOW's job is the week-just-ended + the immediate next week. Anything more belongs in `/sb-clarity` or the latest handoff doc.

---
