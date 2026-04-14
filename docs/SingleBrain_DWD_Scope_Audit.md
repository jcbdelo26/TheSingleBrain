# Single Brain — DWD Scope Audit

**Date**: 2026-04-14
**Service Account**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
**Purpose**: Identify the minimum-viable set of DWD scopes required by the Single Brain workflows. Reduce Admin Console authorization to this set.

---

## TL;DR

- Currently authorized: **9 scopes**
- Minimum viable: **4 scopes**
- Recommended removal: **5 scopes**

---

## Current State (9 scopes authorized)

The 9 scopes are inferred from multiple references across the codebase
(`docs/SingleBrain_Implementation_Plan.md` line 327, `reports/prancy-moseying-summit.md` line 47,
`docs/SingleBrain_Session_Handoff.md` line 98). The 6 confirmed functional scopes are explicitly
named in workflow code and design docs. The 3 additional scopes are not named in any single
authoritative source — they were likely added during the initial DWD setup session (the troubleshooting
log mentions "11 scopes" during one test, later settled to 9). The most likely candidates for those
3 additional scopes are noted below.

| # | Scope URI | Source of Evidence | Status |
|---|-----------|-------------------|--------|
| 1 | `https://www.googleapis.com/auth/drive` | Named in WF-11 design (Node 8 JWT); `reports/precious-tickling-thimble.md` §Prerequisites | **Confirmed** |
| 2 | `https://www.googleapis.com/auth/meetings.space.readonly` | Named in WF-11 design (Node 2 JWT); `reports/precious-tickling-thimble.md` §Prerequisites | **Confirmed** |
| 3 | `https://www.googleapis.com/auth/calendar.events.readonly` | Named in WF-11 design (Node 2 JWT); `docs/SingleBrain_Implementation_Plan.md` | **Confirmed** |
| 4 | `https://www.googleapis.com/auth/calendar.readonly` | Named in WF-11 design (Node 2 JWT); `docs/SingleBrain_Implementation_Plan.md` | **Confirmed** |
| 5 | `https://www.googleapis.com/auth/admin.directory.user.readonly` | Named in WF-12 Node 2 code (live workflow); `docs/SingleBrain_Implementation_Plan.md` | **Confirmed** |
| 6 | `https://www.googleapis.com/auth/calendar.events` | Named as "6th scope" for WF-12 read+write; `docs/SingleBrain_Task_Board.md` W12-02 | **Confirmed** |
| 7 | `https://www.googleapis.com/auth/cloud-platform` | Likely added by n8n's `googleApi` service-account credential test; common with SA DWD setups | **Inferred** |
| 8 | `https://www.googleapis.com/auth/drive.metadata.readonly` | Likely added as companion to full `drive` scope during initial setup | **Inferred** |
| 9 | `https://www.googleapis.com/auth/userinfo.email` | Likely added by n8n credential test flow for identity verification | **Inferred** |

> **Note on inferred scopes 7–9**: These cannot be confirmed without Admin Console access. joshdelos@
> should compare the actual scope list in Admin Console against the 6 confirmed scopes. Any scope not
> in the confirmed list and not in the minimum-viable union (Section 5) should be removed.

---

## Per-Workflow API Inventory

### WF-07: Google Calendar Ingestion (`gCsC7kluZeTg9bcL`)

**Credential**: `googleCalendarOAuth2Api` (OAuth2, NOT DWD service account)
**DWD usage**: None — WF-07 uses joshdelos@'s personal OAuth2 credential, not the service account.

| Node | HTTP | Endpoint | Google API | DWD Required? |
|------|------|----------|------------|---------------|
| Fetch Recent Calendar Events | GET | `https://www.googleapis.com/calendar/v3/calendars/primary/events` | Calendar API v3 | **NO** — uses OAuth2 credential `YIeb2RovfB9cQGQh` |
| Lookup Email in GHL | GET | `https://services.leadconnectorhq.com/contacts/search/duplicate` | GoHighLevel API | NO (non-Google) |
| Generate Embedding | POST | `https://api.openai.com/v1/embeddings` | OpenAI API | NO (non-Google) |
| Embed Quarantine | POST | `https://api.openai.com/v1/embeddings` | OpenAI API | NO (non-Google) |
| Upsert to Pinecone | POST | `https://single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io/vectors/upsert` | Pinecone API | NO (non-Google) |
| Upsert Quarantine | POST | `https://single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io/vectors/upsert` | Pinecone API | NO (non-Google) |

**WF-07 DWD scope requirement: ZERO** — this workflow contributes no DWD scope requirements.

---

### WF-11: Meet Recording Sync (`IVkTrwmXcpuGDu6J`)

This workflow has 5 live nodes (partial build) and 14 planned nodes documented in
`reports/precious-tickling-thimble.md`. Both sets are inventoried below.

#### WF-11 — Live Nodes (5 built, partial)

| Node | HTTP | Endpoint | Google API | Minimum Scope |
|------|------|----------|------------|---------------|
| List Calendar Events | GET | `https://www.googleapis.com/calendar/v3/calendars/primary/events` | Calendar API v3 | `calendar.events.readonly` |
| (OAuth token exchange) | POST | `https://oauth2.googleapis.com/token` | Google OAuth | (not a DWD scope — infra call) |

**Credential**: `googleApi` (service account with DWD), impersonating `joshdelos@chiefaiofficer.com`.

#### WF-11 — Planned Nodes (from `reports/precious-tickling-thimble.md`)

| Node | HTTP | Endpoint | Google API | Minimum Scope |
|------|------|----------|------------|---------------|
| Node 3: List Calendar events (joshdelos@ DWD) | GET | `https://www.googleapis.com/calendar/v3/calendars/primary/events?conferenceDataVersion=1&updatedMin=...` | Calendar API v3 | `calendar.events.readonly` |
| Node 4: Paginate Calendar (loop) | GET | `https://www.googleapis.com/calendar/v3/calendars/primary/events?pageToken=...` | Calendar API v3 | `calendar.events.readonly` |
| Node 6: Get Meet recordings | GET | `https://meet.googleapis.com/v2/conferenceRecords/{conferenceId}/recordings` | Meet API v2 | `meetings.space.readonly` |
| Node 8: DWD Drive token (organizer impersonation) | POST | `https://oauth2.googleapis.com/token` | Google OAuth | (infra — the `drive` scope is claimed *in* the JWT) |
| Node 10: Route to teams@ Drive | PATCH | `https://www.googleapis.com/drive/v3/files/{fileId}?addParents={TEAMS_FOLDER_ID}` | Drive API v3 | `drive` |
| Node 13: Route to client folder | PATCH | `https://www.googleapis.com/drive/v3/files/{fileId}?addParents={CLIENT_FOLDER_ID}` | Drive API v3 | `drive` |
| Node 14: Route to /Unmatched/ | PATCH | `https://www.googleapis.com/drive/v3/files/{fileId}?addParents={UNMATCHED_FOLDER_ID}` | Drive API v3 | `drive` |
| Node 15: Slack alert | POST | `https://slack.com/api/chat.postMessage` | Slack API | NO (non-Google) |
| Node 16: OpenAI embedding | POST | `https://api.openai.com/v1/embeddings` | OpenAI API | NO (non-Google) |
| Node 18: Pinecone upsert | POST | `https://...pinecone.io/vectors/upsert` | Pinecone API | NO (non-Google) |

**Scope selection rationale for WF-11:**

- **`calendar.events.readonly`** — WF-11 only reads calendar events (never creates/modifies them). This is narrower than `calendar.events` (which also grants write) and narrower than `calendar.readonly` (which covers all calendar resources but is redundant when `.events.readonly` suffices for events list).
- **`meetings.space.readonly`** — WF-11 only reads recordings from conference records. No write operations against Meet API.
- **`drive`** — Full Drive scope is required because WF-11 must impersonate the event *organizer* (any domain user) and call `PATCH files/{id}?addParents=...` on files owned by that user. `drive.file` would only cover files created by the service account itself, not organizer-owned recordings. `drive.readonly` would not permit the PATCH. The narrower `drive.appdata` or `drive.metadata` are insufficient — the operation modifies file parentage.

**WF-11 DWD scope requirement**: `calendar.events.readonly`, `meetings.space.readonly`, `drive`

---

### WF-12: Calendar Event Watcher (`DSp9WdWAKhxAL3gM`)

**Status**: V0 — 8 nodes built, inactive (DWD blocker). V1 (14 nodes) deferred.

#### WF-12 — Live Nodes (8 built)

| Node | HTTP | Endpoint | Google API | Minimum Scope |
|------|------|----------|------------|---------------|
| Node 2: Admin Token + State (JWT build) | POST | `https://oauth2.googleapis.com/token` | Google OAuth | (infra — scope claimed in JWT: `admin.directory.user.readonly`) |
| Node 3: List Domain Users | GET | `https://admin.googleapis.com/admin/directory/v1/users?domain=chiefaiofficer.com&maxResults=500` | Admin SDK Directory v1 | `admin.directory.user.readonly` |
| Node 6: Sync Calendar + Find Events (JWT exchange per user) | POST | `https://oauth2.googleapis.com/token` | Google OAuth | (infra — scope in JWT: `calendar.events`) |
| Node 6: Sync Calendar + Find Events (calendar sync) | GET | `https://www.googleapis.com/calendar/v3/calendars/primary/events?syncToken=...` | Calendar API v3 | `calendar.events` |
| Node 6: Organizer token exchange | POST | `https://oauth2.googleapis.com/token` | Google OAuth | (infra — scope in JWT: `calendar.events`) |
| Node 8: PATCH: Add teams@ | PATCH | `https://www.googleapis.com/calendar/v3/calendars/primary/events/{eventId}?sendUpdates=none&conferenceDataVersion=1` | Calendar API v3 | `calendar.events` |

**Scope selection rationale for WF-12:**

- **`admin.directory.user.readonly`** — Used only to list domain users (GET). No user creation or modification.
- **`calendar.events`** — WF-12 both reads events (via incremental sync using syncToken) and writes events (via PATCH to add attendees). `calendar.events.readonly` is insufficient because of the PATCH. `calendar` (full calendar management) is broader than needed — `calendar.events` covers read+write on individual events without granting access to calendar metadata or creation.

**WF-12 DWD scope requirement**: `admin.directory.user.readonly`, `calendar.events`

---

## Minimum-Viable Union

Deduplicated union of all per-workflow required scopes:

| # | Scope URI | Required By | Operation |
|---|-----------|-------------|-----------|
| 1 | `https://www.googleapis.com/auth/calendar.events.readonly` | WF-11 | Read calendar events for Meet conference discovery |
| 2 | `https://www.googleapis.com/auth/meetings.space.readonly` | WF-11 | Read Meet conference recording records |
| 3 | `https://www.googleapis.com/auth/drive` | WF-11 | PATCH Drive file parentage (impersonating organizers) |
| 4 | `https://www.googleapis.com/auth/admin.directory.user.readonly` | WF-12 | List domain users for per-user calendar sync |
| 5 | `https://www.googleapis.com/auth/calendar.events` | WF-12 | Read+write calendar events (sync + PATCH attendees) |

> **Note on `calendar.events` vs `calendar.events.readonly`**: WF-11 only needs readonly. WF-12 needs
> read+write (`calendar.events`). Since `calendar.events` is a superset of `calendar.events.readonly`
> for a single DWD authorization, only `calendar.events` needs to be authorized — it satisfies both
> WF-11's read needs and WF-12's write needs. However, keeping **both** scopes declared is explicit
> and harmless. The recommendation is to keep only `calendar.events` (which covers WF-11's read needs)
> and remove `calendar.events.readonly` to reduce the authorized scope count.
>
> **Final minimum-viable count: 4 scopes** (merging `calendar.events.readonly` into `calendar.events`).

**Confirmed 4-scope minimum-viable set** (Note: after completing Step 17 BigQuery tables, a 5th scope `https://www.googleapis.com/auth/bigquery.insertdata` must be added. See `docs/SingleBrain_BigQuery_Setup_Guide.md` Step 7.):

1. `https://www.googleapis.com/auth/calendar.events`
2. `https://www.googleapis.com/auth/meetings.space.readonly`
3. `https://www.googleapis.com/auth/drive`
4. `https://www.googleapis.com/auth/admin.directory.user.readonly`

---

## Scopes to Remove

Scopes currently authorized but **not** in the minimum-viable union:

| Scope to Remove | Why It Was Added | Why It Can Be Removed |
|-----------------|------------------|-----------------------|
| `https://www.googleapis.com/auth/calendar.events.readonly` | Added for WF-11 read-only calendar access | Redundant — `calendar.events` (kept for WF-12) already covers reads |
| `https://www.googleapis.com/auth/calendar.readonly` | Added as broader calendar read companion | `calendar.events` covers all event list/get operations WF-11 needs; `calendar.readonly` adds access to free/busy, settings, ACLs — none used |
| `https://www.googleapis.com/auth/cloud-platform` (inferred) | Likely auto-added by n8n SA credential test | No workflow node calls a Cloud Platform API via DWD |
| `https://www.googleapis.com/auth/drive.metadata.readonly` (inferred) | Likely added as narrower companion to `drive` | `drive` already grants metadata access; this is fully redundant |
| `https://www.googleapis.com/auth/userinfo.email` (inferred) | Likely added by n8n credential verification flow | No workflow uses identity endpoints via DWD impersonation |

> **If inferred scopes 7–9 are different**: joshdelos@ should identify the actual 3 unknown scopes
> by opening Admin Console → Security → API Controls → Domain-wide Delegation → click the service
> account entry. Any scope not in the 4-scope minimum-viable set above should be removed.

---

## Action Plan for joshdelos@

1. **Open Google Admin Console** in a browser as `joshdelos@chiefaiofficer.com`
   - URL: `https://admin.google.com`

2. **Navigate to Domain-Wide Delegation**
   - Go to: Security → Access and data control → API controls
   - Click **Manage Domain Wide Delegation** at the bottom of the page

3. **Locate the service account entry**
   - Find the row for client ID matching `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
   - (The Client ID is the numeric unique ID from GCP, not the email — it looks like `111110583348493424565`)

4. **Click Edit (pencil icon)**
   - The current scope list appears in the OAuth Scopes field

5. **Record what you see** — copy the current scope list to a text file before making any changes.
   Compare against the 9 scope table in Section 1. This resolves which scopes 7–9 actually are.

6. **Replace the scope list with the minimum-viable set (4 scopes)**:
   ```
   https://www.googleapis.com/auth/calendar.events,https://www.googleapis.com/auth/meetings.space.readonly,https://www.googleapis.com/auth/drive,https://www.googleapis.com/auth/admin.directory.user.readonly
   ```
   - **KEEP**:
     - `https://www.googleapis.com/auth/calendar.events`
     - `https://www.googleapis.com/auth/meetings.space.readonly`
     - `https://www.googleapis.com/auth/drive`
     - `https://www.googleapis.com/auth/admin.directory.user.readonly`
   - **REMOVE** (all others, including confirmed and inferred):
     - `https://www.googleapis.com/auth/calendar.events.readonly`
     - `https://www.googleapis.com/auth/calendar.readonly`
     - Any additional scopes not in the KEEP list above

7. **Click Save** — Google will show a confirmation dialog. Confirm the change.

8. **Wait 1–2 minutes** for DWD authorization to propagate across Google's servers.

9. **Run smoke tests** by triggering each workflow manually in n8n (see Verification section).

---

## Verification

After scope reduction, confirm each workflow still executes green:

| Workflow | Manual Test | Pass Criteria |
|----------|-------------|---------------|
| **WF-07 Calendar Ingestion** | n8n → WF-07 → Execute | Returns non-empty events list; vectors upserted to Pinecone. Note: WF-07 uses personal OAuth2, NOT DWD — this test confirms scope reduction did not accidentally affect WF-07. |
| **WF-12 Calendar Event Watcher** | n8n → WF-12 → Execute | Returns non-empty user list from Admin Directory AND at least one calendar sync result. PATCH node executes without 401/403. |
| **WF-11 Meet Recording Sync** | Deferred until Phase B DWD fix is resolved | Once DWD token generation is unblocked, WF-11 should be tested with all 4 minimum-viable scopes. |

**Key test for WF-12**: After scope reduction, if you see `access_denied` or `insufficient scope` errors in WF-12, check whether the removed scope was actually needed. The most likely false negative would be if `calendar.readonly` was being used somewhere — but live code inspection of WF-12 Node 6 confirms it requests `calendar.events` explicitly, not `calendar.readonly`.

---

## Ambiguous Scope Decisions

The following scope decisions involved non-obvious tradeoffs:

| Scope Decision | Ambiguity | Resolution |
|---------------|-----------|------------|
| `drive` (full) vs `drive.file` for WF-11 | `drive.file` only covers files the service account created. Meet recordings are owned by the event organizer (a domain user), not the service account. DWD impersonation of the organizer + `drive.file` still doesn't grant access to organizer's pre-existing files. | Full `drive` scope is required. Cannot use narrower variant. |
| `calendar.events` vs `calendar.events.readonly` for WF-11 | WF-11 itself never PATCHes calendar events (only WF-12 does). WF-11 read operations would work with readonly. | Since `calendar.events` (kept for WF-12) is a superset, WF-11 gets read access via the same scope. No separate readonly scope needed. |
| `calendar.readonly` removal | The original WF-11 design doc listed both `calendar.events.readonly` AND `calendar.readonly` as required for "shared calendars." | Investigation of the live WF-11 node (Node 3) shows it calls `calendars/primary/events` — the primary calendar only. `calendar.readonly` adds free/busy, settings, and ACL access that no node uses. Safe to remove. |
| Inferred scopes 7–9 | Three scope slots are unaccounted for without Admin Console access. | joshdelos@ must verify the actual scope list before Step 6 of the action plan. The 4-scope minimum-viable set is the authoritative target regardless of what scopes 7–9 turn out to be. |

---

## References

- WF-07 live nodes: n8n workflow `gCsC7kluZeTg9bcL` (inspected via MCP)
- WF-11 live nodes: n8n workflow `IVkTrwmXcpuGDu6J` (inspected via MCP)
- WF-11 planned design: `reports/precious-tickling-thimble.md` §Node-by-Node Breakdown
- WF-12 live nodes: n8n workflow `DSp9WdWAKhxAL3gM` (inspected via MCP, code reviewed)
- Current scope count baseline: `docs/SingleBrain_Implementation_Plan.md` line 327; `reports/prancy-moseying-summit.md` line 47
- Companion quota audit: `docs/SingleBrain_GCP_Quota_Audit.md` — API call volume math per scope
- Google Calendar API scopes: https://developers.google.com/calendar/api/auth
- Google Drive API scopes: https://developers.google.com/drive/api/guides/api-specific-auth
- Admin SDK Directory scopes: https://developers.google.com/admin-sdk/directory/v1/guides/authorizing
- Google Meet API scopes: https://developers.google.com/meet/api/guides/overview
