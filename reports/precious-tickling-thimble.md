# Google Meet Recording Sync — n8n Automation Plan

## Context

ChiefAIOfficer.com is transitioning from Zoom to Google Meet. Two bottlenecks exist:

1. **Auto-recording**: Ensuring all meetings are recorded without manual user action
2. **Artifact routing**: Centralizing recordings from individual user Drives to `teams@chiefaiofficer.com` Google Drive

> **Historical context note** (2026-04-14): This document was written when ChiefAIOfficer.com was on Business Standard. The workspace was upgraded to Business Plus on 2026-04-13, which fundamentally changes the auto-recording story (see Resolution section below). The constraints below describe the original Business Standard research and are retained for institutional history. WF-11 v1 as built/designed in this doc uses Calendar API polling; the eventual v2 rebuild under Step 19 of the Business Plus plan (`reports/scalable-herding-treehouse.md`) will migrate to Workspace Events API Pub/Sub.

**Key constraints discovered through research (Business Standard era):**
- **Business Standard plan** — Admin auto-recording policy was NOT available (required Business Plus+)
- **Google Meet REST API** — Can READ recordings/artifacts but CANNOT start/stop recording
- **Google Calendar API** — Has NO field to pre-set recording per event
- **Google Admin SDK** — Cannot enforce auto-recording on Business Standard
- **Recording ownership** — Recordings ALWAYS save to the **calendar event organizer's** Drive, regardless of who clicks Record or who is co-organizer
- **Meet Participants API** — Returns display names and numeric user IDs, NOT email addresses
- **Fathom** — Already handles AI transcription/summaries + auto-joins meetings as a bot (WF-02 built, 17 nodes, blocked by DNS)

**Decision**: Use **n8n + Calendar API (discovery) + Meet REST API (recordings) + Drive API (routing) with Domain-Wide Delegation** via `joshdelos@chiefaiofficer.com` (Super Admin). Calendar-first architecture: Calendar API provides attendee emails and conferenceIds, Meet API provides recording files, Drive API routes files to central storage.

**DWD authority**: `joshdelos@chiefaiofficer.com` — Super Admin with existing working OAuth2 in n8n (credential `GC joshdelos@chiefaiofficer.com`, ID: `YIeb2RovfB9cQGQh`). Already used for WF-07 (Calendar).

**Dual recording stack**: Fathom handles AI transcripts/summaries (WF-02), Google Meet handles raw video recordings (WF-11). Complementary artifacts, not competing systems.

**Companion workflow — WF-12 (Calendar Event Watcher)**: A 14-node n8n workflow that enforces SOP compliance at event creation time. WF-12 adds `teams@chiefaiofficer.com` as an attendee on Google Meet events across the domain, tags events with SOP categories (`client_fulfillment`, `sales_call`, `internal`, `exception`) via `extendedProperties.shared`, and posts Slack alerts for compliance issues. WF-12 uses syncToken incremental sync (every 3 min) and shares WF-11's DWD service account (with one additional scope: `calendar.events` read+write). WF-11 benefits from WF-12's tags for downstream enrichment but does NOT depend on `teams@` being an attendee — recording routing works independently via DWD. See `reports/prancy-moseying-summit.md` for the full WF-12 design.

---

## Bottleneck 1: Auto-Recording

### Why This Was Hard on Business Standard (Historical)

| Method | Works? | Why Not |
|--------|--------|---------|
| Google Admin auto-recording policy | NO | Requires Business Plus+ |
| Google Meet REST API trigger | NO | API is read-only for recordings |
| Calendar API pre-set recording | NO | No such API field exists |
| Google Admin SDK policy | NO | Cannot enforce on Business Standard |
| Co-organizer with Business Plus | NO | Recordings save to event creator, not co-organizer |

### Resolution: Business Plus Auto-Recording (Primary) + Fathom (Fallback)

**Primary**: Business Plus auto-recording is now enabled domain-wide via Admin Console (2026-04-13). Every Meet conference produces a recording automatically — no host action required. WF-11 v1 (this doc) discovers recordings via Calendar API polling every 30 min with `updatedMin` filter; v2 will migrate to Workspace Events API Pub/Sub per Step 19 of `reports/scalable-herding-treehouse.md`.

**Fallback**: Fathom WF-02 remains as a backup for meetings where auto-recording fails or is exempted (see privilege carve-out policy for legal@/hr@ exemptions). Fathom also provides transcription + AI summaries independently.

**Obsolete**: The previous "pre-meeting Slack reminder" approach (nudging hosts to click Record) is no longer needed and has been removed from this plan.

---

## Bottleneck 2: Artifact Routing — Calendar-First Architecture

### Why Calendar-First (Not Meet-First)

The original approach (Meet API → participants → emails) is broken because:
1. Meet Participants API returns `displayName` (a name string like "Josh Delos"), NOT email addresses
2. `signedinUser.user` returns `users/12345678901234567` — a numeric ID, not email
3. `meetings.space.readonly` scope only returns conferences the impersonated user attended, NOT all domain conferences

**The fix**: Calendar API is the source of truth for discovery. It provides `attendees[].email` directly and `conferenceData.conferenceId` for cross-referencing with Meet API.

```
BROKEN (Meet-first):
  Meet conferenceRecords → Meet participants (display names!) → GHL fails

FIXED (Calendar-first):
  Calendar events (attendees[].email) → conferenceData.conferenceId →
  Meet conferenceRecords/{id}/recordings (FILE_GENERATED) → Drive routing
```

### Architecture: WF-11 (Meet Recording Sync)

```
[n8n Cron: every 30 min]
    │
    ▼
[Code Node 2: Generate JWTs + read lastRun]
    │  Calendar JWT (impersonate joshdelos@ — Super Admin sees all domain calendars)
    │  Meet JWT (service account, no impersonation)
    │  SAFETY: write candidateRun = now() immediately
    ▼
[HTTP Request Node 3: List Calendar events]
    │  GET calendar/v3/calendars/primary/events
    │  impersonate joshdelos@ (Super Admin)
    │  filter: updatedMin=lastRun, conferenceDataVersion=1
    │  → returns events with attendees[].email + conferenceData.conferenceId
    ▼
[Code Node 4: Paginate + filter Meet events + deduplicate]
    │  Loop nextPageToken until exhausted
    │  Keep only hangoutsMeet events with conferenceId
    │  Deduplicate by conferenceId (same meeting on multiple calendars)
    │  Output: [{conferenceId, attendeeEmails[], organizerEmail, title, date}]
    ▼
[Split In Batches Node 5: iterate conferences]
    │
    ▼
[HTTP Request Node 6: Get Meet recordings]
    │  GET /v2/conferenceRecords/{conferenceId}/recordings
    │  Meet API token (service account, no impersonation)
    ▼
[IF Node 7: Any FILE_GENERATED recordings?]
    │  YES                          NO → skip
    ▼
[Code Node 8: Build per-recording items + DWD Drive token]
    │  Extract ALL FILE_GENERATED recordings (not just [0])
    │  Generate DWD Drive token impersonating organizerEmail
    │  Update staticData.lastRun per-recording (failure safety)
    │  SECURITY: SA private key declared locally, never in $json
    ▼
[Split In Batches Node 9: iterate recordings]
    │
    ▼
[HTTP Request Node 10: Route file to teams@ Drive]
    │  PATCH drive/v3/files/{fileId}?addParents={TEAMS_FOLDER_ID}
    │  DWD token as organizer (owns the file → can add parent)
    │  CAVEAT: if addParents fails (single-parent limit), fall back
    │  to download+re-upload two-step
    ▼
[Code Node 11: GHL contact lookup — iterate ALL attendee emails]
    │  Loop attendeeEmails until first GHL match
    │  Filter out @chiefaiofficer.com internal emails first
    ▼
[IF Node 12: GHL match found?]
    │  YES                                    NO
    ▼                                         ▼
[Node 13: Route to client folder]          [Node 14: Route to /Unmatched/]
    │                                         │
    │                                    [Node 15: Slack #ops-alerts]
    ▼                                         │
[HTTP Request Node 16: OpenAI embedding]  ◄───┘
    │  text-embedding-3-small (1536-dim)
    │  input: "{title} {date} {attendeeEmails}"
    ▼
[Code Node 17: Build Pinecone record]
    │  matched → namespace: caio-engagements
    │  unmatched → namespace: caio-unmatched
    ▼
[HTTP Request Node 18: Pinecone upsert]
    ▼
[Code Node 19: Final lastRun write]
```

### Node-by-Node Breakdown (WF-11)

| # | Node Type | Purpose | Config |
|---|-----------|---------|--------|
| 1 | Schedule Trigger | Every 30 min | `minutesInterval: 30` |
| 2 | Code Node | Generate JWTs, read lastRun, write candidateRun | Calendar JWT (joshdelos@) + Meet JWT (SA only) |
| 3 | HTTP Request | List Calendar events | `GET calendar/v3/calendars/primary/events?updatedMin={{lastRun}}&conferenceDataVersion=1&maxResults=250` |
| 4 | Code Node | Paginate, filter Meet events, deduplicate, extract emails | Loop `nextPageToken`; output one item per unique conferenceId |
| 5 | Split In Batches | Iterate conferences | batchSize: 1 |
| 6 | HTTP Request | Get recordings | `GET meet.googleapis.com/v2/conferenceRecords/{{conferenceId}}/recordings` |
| 7 | IF | Any FILE_GENERATED? | `recordings` has items with `state == "FILE_GENERATED"` |
| 8 | Code Node | Build per-recording items + DWD Drive token | Outputs N items per conference; writes lastRun per-recording |
| 9 | Split In Batches | Iterate recordings | batchSize: 1 |
| 10 | HTTP Request | Route to teams@ folder | `PATCH drive/v3/files/{{fileId}}?addParents={{TEAMS_FOLDER_ID}}` |
| 11 | Code Node | GHL lookup — all emails | Iterate attendeeEmails, skip internal, first match wins |
| 12 | IF | Client matched? | `ghlContactId != null` |
| 13 | HTTP Request | Route to client folder | `PATCH drive/v3/files/{{fileId}}?addParents={{CLIENT_FOLDER_ID}}` |
| 14 | HTTP Request | Route to Unmatched | `PATCH drive/v3/files/{{fileId}}?addParents={{UNMATCHED_FOLDER_ID}}` |
| 15 | HTTP Request | Slack alert | `POST slack.com/api/chat.postMessage` to `#ops-alerts` |
| 16 | HTTP Request | OpenAI embedding | `POST /v1/embeddings` — `text-embedding-3-small` (1536-dim) |
| 17 | Code Node | Build Pinecone record | `caio-engagements` or `caio-unmatched` namespace |
| 18 | HTTP Request | Pinecone upsert | `POST /vectors/upsert` with namespace |
| 19 | Code Node | Final lastRun write | Belt-and-suspenders persistence |

**Node count**: 19 nodes

---

## Implementation Code for Key Nodes

### Node 2: JWT Generation + Timestamp Safety

```javascript
// ============================================================
// WF-11 Node 2: Generate Google API tokens + manage timestamps
// SECURITY: SA credentials NEVER returned in $json output
// SAFETY: candidateRun written NOW, not after all recordings
// ============================================================
const crypto = require('crypto');

// --- Service Account Credentials ---
// Declared in scope only — NEVER returned in $json
const SA_EMAIL = "n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com";
const SA_PRIVATE_KEY = `-----BEGIN PRIVATE KEY-----
PASTE_YOUR_KEY_HERE
-----END PRIVATE KEY-----`;
const TOKEN_URI = "https://oauth2.googleapis.com/token";

// --- Timestamp management ---
const staticData = $getWorkflowStaticData('global');
const lastRun = staticData.lastRun
  || new Date(Date.now() - 30 * 60 * 1000).toISOString();

// Write candidateRun NOW — if any recording fails mid-loop,
// lastRun still advances, preventing retry storms
const candidateRun = new Date().toISOString();
staticData.candidateRun = candidateRun;

// --- JWT builder ---
function buildJWT(scopes, impersonateEmail = null) {
  const now = Math.floor(Date.now() / 1000);
  const header = { alg: 'RS256', typ: 'JWT' };
  const payload = {
    iss: SA_EMAIL,
    scope: scopes,
    aud: TOKEN_URI,
    iat: now,
    exp: now + 3600
  };
  if (impersonateEmail) {
    payload.sub = impersonateEmail;
  }
  const b64 = (obj) => Buffer.from(JSON.stringify(obj)).toString('base64url');
  const unsigned = `${b64(header)}.${b64(payload)}`;
  const sign = crypto.createSign('RSA-SHA256');
  sign.update(unsigned);
  const signature = sign.sign(SA_PRIVATE_KEY, 'base64url');
  return `${unsigned}.${signature}`;
}

async function getToken(scopes, impersonateEmail = null) {
  const jwt = buildJWT(scopes, impersonateEmail);
  const res = await fetch(TOKEN_URI, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=${jwt}`
  });
  const data = await res.json();
  if (!data.access_token) throw new Error(`Token failed: ${JSON.stringify(data)}`);
  return data.access_token;
}

// Calendar token: impersonate joshdelos@ (Super Admin sees all shared calendars)
const calendarToken = await getToken(
  'https://www.googleapis.com/auth/calendar.events.readonly https://www.googleapis.com/auth/calendar.readonly',
  'joshdelos@chiefaiofficer.com'
);

// Meet token: service account only, no impersonation
const meetToken = await getToken(
  'https://www.googleapis.com/auth/meetings.space.readonly'
);

// SECURITY: only tokens (1h TTL) in output — private key stays in scope
return [{
  json: {
    calendarToken,
    meetToken,
    lastRun,
    candidateRun
  }
}];
```

### Node 4: Calendar Pagination + Email Extraction + Deduplication

```javascript
// ============================================================
// WF-11 Node 4: Paginate Calendar API, filter Meet events,
// extract real attendee emails, deduplicate by conferenceId
// ============================================================
const calendarToken = $('Node 2').item.json.calendarToken;
const lastRun = $('Node 2').item.json.lastRun;

let allEvents = [];
let pageToken = null;

// Full pagination loop
do {
  let url = `https://www.googleapis.com/calendar/v3/calendars/primary/events`
    + `?conferenceDataVersion=1`
    + `&maxResults=250`
    + `&updatedMin=${encodeURIComponent(lastRun)}`
    + `&singleEvents=true`;
  if (pageToken) {
    url += `&pageToken=${encodeURIComponent(pageToken)}`;
  }

  const res = await fetch(url, {
    headers: { Authorization: `Bearer ${calendarToken}` }
  });
  const data = await res.json();
  if (data.items) allEvents = allEvents.concat(data.items);
  pageToken = data.nextPageToken || null;
} while (pageToken);

// Filter to Google Meet events + deduplicate
const seen = new Set();
const meetEvents = [];

for (const event of allEvents) {
  const cd = event.conferenceData;
  if (!cd) continue;
  if (cd.conferenceSolution?.key?.type !== 'hangoutsMeet') continue;

  const conferenceId = cd.conferenceId;
  if (!conferenceId || seen.has(conferenceId)) continue;
  seen.add(conferenceId);

  // Real attendee emails from Calendar API
  const attendeeEmails = (event.attendees || [])
    .filter(a => a.email && !a.resource)
    .map(a => a.email);

  const organizerEmail = event.organizer?.email || attendeeEmails[0] || null;
  const title = event.summary || 'Untitled Meeting';
  const startTime = event.start?.dateTime || event.start?.date || null;
  const meetingDate = startTime
    ? startTime.split('T')[0]
    : new Date().toISOString().split('T')[0];

  meetEvents.push({
    conferenceId,
    organizerEmail,
    attendeeEmails,
    title,
    meetingDate,
    startTime
  });
}

return meetEvents.map(e => ({ json: e }));
```

### Node 8: Per-Recording Items + DWD Drive Token

```javascript
// ============================================================
// WF-11 Node 8: Extract ALL FILE_GENERATED recordings,
// generate DWD Drive token for organizer, update lastRun
// SECURITY: SA credentials declared locally, never in $json
// ============================================================
const crypto = require('crypto');

// Redeclare SA credentials locally (never pass through $json)
const SA_EMAIL = "n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com";
const SA_PRIVATE_KEY = `-----BEGIN PRIVATE KEY-----
PASTE_YOUR_KEY_HERE
-----END PRIVATE KEY-----`;
const TOKEN_URI = "https://oauth2.googleapis.com/token";

const conferenceId = $input.item.json.conferenceId;
const organizerEmail = $input.item.json.organizerEmail;
const attendeeEmails = $input.item.json.attendeeEmails || [];
const title = $input.item.json.title || 'Untitled Meeting';
const meetingDate = $input.item.json.meetingDate;

// Recordings from Node 6
const allRecordings = $input.item.json.recordings || [];
const readyRecordings = allRecordings.filter(
  r => r.state === 'FILE_GENERATED' && r.driveDestination?.file
);

if (readyRecordings.length === 0) return [];

// Generate DWD Drive token impersonating organizer
function buildJWT(scopes, impersonateEmail) {
  const now = Math.floor(Date.now() / 1000);
  const header = { alg: 'RS256', typ: 'JWT' };
  const payload = {
    iss: SA_EMAIL, sub: impersonateEmail,
    scope: scopes, aud: TOKEN_URI,
    iat: now, exp: now + 3600
  };
  const b64 = (obj) => Buffer.from(JSON.stringify(obj)).toString('base64url');
  const unsigned = `${b64(header)}.${b64(payload)}`;
  const sign = crypto.createSign('RSA-SHA256');
  sign.update(unsigned);
  const signature = sign.sign(SA_PRIVATE_KEY, 'base64url');
  return `${unsigned}.${signature}`;
}

const driveJWT = buildJWT('https://www.googleapis.com/auth/drive', organizerEmail);
const driveRes = await fetch(TOKEN_URI, {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  body: `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=${driveJWT}`
});
const driveTokenData = await driveRes.json();
const driveAccessToken = driveTokenData.access_token;

// Update lastRun per-recording (failure safety)
const staticData = $getWorkflowStaticData('global');
staticData.lastRun = staticData.candidateRun;

// Emit one item per recording (not just [0])
return readyRecordings.map((r, index) => ({
  json: {
    fileId: r.driveDestination.file.replace('files/', ''),
    exportUri: r.driveDestination.exportUri,
    recordingIndex: index,
    conferenceId,
    organizerEmail,
    attendeeEmails,
    title,
    meetingDate,
    driveAccessToken
  }
}));
```

### Node 11: GHL Lookup — All Attendee Emails

```javascript
// ============================================================
// WF-11 Node 11: GHL contact lookup — iterate ALL emails
// Skip @chiefaiofficer.com internal emails, first match wins
// ============================================================
const attendeeEmails = $input.item.json.attendeeEmails || [];

let matchedContact = null;
let matchedEmail = null;

// Filter out internal team emails first
const externalEmails = attendeeEmails.filter(
  e => !e.endsWith('@chiefaiofficer.com')
);

for (const email of externalEmails) {
  const res = await fetch(
    `https://services.leadconnectorhq.com/contacts/search/duplicate`
    + `?locationId=FgaFLGYrbGZSBVprTkhR&email=${encodeURIComponent(email)}`,
    {
      headers: {
        Authorization: `Bearer ${$credentials.ghlApiKey}`,
        Version: '2021-07-28'
      }
    }
  );
  const data = await res.json();
  if (data.contact) {
    matchedContact = data.contact;
    matchedEmail = email;
    break;
  }
}

return [{
  json: {
    ...($input.item.json),
    ghlContactId: matchedContact?.id || null,
    ghlContactName: matchedContact?.firstName
      ? `${matchedContact.firstName} ${matchedContact.lastName || ''}`.trim()
      : null,
    matchedEmail: matchedEmail || null,
    matched: !!matchedContact
  }
}];
```

### Node 17: Build Pinecone Record (Real Embeddings + Correct Namespace)

```javascript
// ============================================================
// WF-11 Node 17: Build Pinecone upsert record
// Real 1536-dim embedding from Node 16, correct namespace
// ============================================================
const conferenceId = $input.item.json.conferenceId;
const recordingIndex = $input.item.json.recordingIndex ?? 0;
const clientId = $input.item.json.ghlContactId || 'unmatched';
const isMatched = $input.item.json.matched === true;

// Real embedding from OpenAI (Node 16)
const embeddingVector = $('Node 16').item.json.data[0].embedding;

// Namespace: matched → caio-engagements, unmatched → caio-unmatched
const namespace = isMatched ? 'caio-engagements' : 'caio-unmatched';

return [{
  json: {
    id: `meet_${conferenceId}_recording_${recordingIndex}`,
    values: embeddingVector,
    namespace,
    metadata: {
      source: 'google_meet',
      record_type: 'recording',
      domain: 'strategic',
      sensitivity: 'internal',
      client_id: clientId,
      meeting_title: $input.item.json.title,
      meeting_date: $input.item.json.meetingDate,
      organizer_email: $input.item.json.organizerEmail,
      participant_emails: ($input.item.json.attendeeEmails || []).join(','),
      drive_file_id: $input.item.json.fileId,
      conference_id: conferenceId,
      recording_index: recordingIndex,
      ingested_at: new Date().toISOString(),
      match_method: isMatched ? 'email_lookup' : 'none',
      match_confidence: isMatched ? 'high' : 'none'
    }
  }
}];
```

### Node 19: Final lastRun Write

```javascript
// Belt-and-suspenders final persistence
const staticData = $getWorkflowStaticData('global');
staticData.lastRun = staticData.candidateRun || staticData.lastRun;
return [{ json: { lastRun: staticData.lastRun, status: 'complete' } }];
```

---

## Prerequisites (One-Time Setup)

### 1. Fix Existing Service Account + DWD Authorization

**Current state** (from n8n credentials page):
- **Credential name**: "Google Service Account account - teams calendar and google meet"
- **Service Account Email**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
- **GCP Project**: `high-bee-492616-f4`
- **Private Key**: Already configured in n8n
- **Impersonate a User**: Enabled, currently set to `teams@chiefaiofficer.com`
- **Error**: `401 unauthorized_client` — DWD not authorized in Admin Console

#### Step-by-Step Fix

**Step 1: Get the service account's OAuth Client ID from GCP**

1. Go to [Google Cloud Console](https://console.cloud.google.com/) → logged in as `joshdelos@chiefaiofficer.com`
2. Select project `high-bee-492616-f4`
3. Navigate to **IAM & Admin → Service Accounts**
4. Click on `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
5. Copy the **Unique ID** (numeric string like `1234567890123456789`) — this is the OAuth Client ID

**Step 2: Enable DWD on the service account in GCP**

1. On the service account details page
2. Click **Edit** → scroll to "Show domain-wide delegation"
3. Check **"Enable G Suite Domain-wide Delegation"** → Save
4. If option isn't visible: go to **APIs & Services → OAuth consent screen** → configure (internal type)

**Step 3: Authorize DWD in Google Admin Console (joshdelos@ Super Admin)**

1. Go to [Google Admin Console](https://admin.google.com/) → as `joshdelos@chiefaiofficer.com`
2. Navigate to **Security → Access and data control → API controls**
3. Click **Manage Domain Wide Delegation** (bottom of page)
4. Click **Add new**
5. Enter:
   - **Client ID**: numeric ID from Step 1
   - **OAuth Scopes** (comma-separated, no spaces):
     ```
     https://www.googleapis.com/auth/drive,https://www.googleapis.com/auth/meetings.space.readonly,https://www.googleapis.com/auth/calendar.events.readonly,https://www.googleapis.com/auth/calendar.readonly,https://www.googleapis.com/auth/admin.directory.user.readonly
     ```
6. Click **Authorize**

**Step 4: Update n8n credential**

1. Go to n8n Credentials → "Google Service Account account - teams calendar and google meet"
2. Change **Email** field from `teams@chiefaiofficer.com` to `joshdelos@chiefaiofficer.com`
3. Click **Retry** to test the connection

**Step 5: Verify**

If it still fails, wait 5-15 minutes (DWD propagation delay). If still failing:

| Error | Cause | Fix |
|-------|-------|-----|
| `unauthorized_client` | DWD not authorized in Admin Console (Step 3) | Verify Client ID matches, all 5 scopes listed |
| `invalid_grant` | Wrong impersonation email | Verify `joshdelos@chiefaiofficer.com` spelling |
| `access_denied` | Missing scopes in DWD | Ensure all 5 scopes listed |
| `invalid_client` | DWD not enabled in GCP (Step 2) | Check delegation checkbox |

#### Required OAuth Scopes

| Scope | Purpose | Used By |
|-------|---------|---------|
| `drive` | Route files across user Drives | Nodes 10, 13, 14 |
| `meetings.space.readonly` | List recordings for conferences | Node 6 |
| `calendar.events.readonly` | Read calendar events with attendee emails | Nodes 3, 4 |
| `calendar.readonly` | Broader calendar read (shared calendars) | Node 3 |
| `admin.directory.user.readonly` | Enumerate domain users (fallback) | Optional |

#### How DWD + joshdelos@ Works

```
┌─────────────────────────────────────────────────────┐
│ Google Cloud Console (project: high-bee-492616-f4)  │
│                                                      │
│  Service Account:                                    │
│  n8n-google-meet-and-gemini@...gserviceaccount.com  │
│  ├── Has private key (stored in n8n credential)     │
│  └── DWD enabled (checkbox in GCP)                  │
└─────────────────┬───────────────────────────────────┘
                  │ Client ID authorized with 5 scopes
                  ▼
┌─────────────────────────────────────────────────────┐
│ Google Admin Console (joshdelos@ Super Admin)       │
│  Security → API Controls → Domain-Wide Delegation   │
│  └── Client ID + scopes authorized                  │
└─────────────────┬───────────────────────────────────┘
                  │ Service account can impersonate
                  │ ANY user in @chiefaiofficer.com
                  ▼
┌─────────────────────────────────────────────────────┐
│ n8n Cloud (chiefaiofficer.app.n8n.cloud)            │
│                                                      │
│  WF-11 Flow:                                        │
│  1. Calendar API as joshdelos@ → all domain events  │
│  2. Meet API as service account → recording files   │
│  3. Drive API as organizer@ → route to teams@ Drive │
└─────────────────────────────────────────────────────┘
```

**Important**: Do NOT change the existing `GC joshdelos@chiefaiofficer.com` credential (ID: `YIeb2RovfB9cQGQh`) — WF-07 depends on it. WF-11 Code nodes generate their own JWTs with dynamic impersonation.

### 2. Share teams@ Drive Folders with Service Account

The `addParents` approach requires the service account to have Editor access on target folders:

1. In `teams@chiefaiofficer.com` Google Drive, right-click `/Meet Recordings/` → Share
2. Add `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com` as **Editor**
3. Repeat for `/Meet Recordings/Unmatched/`
4. For client folders: share each `/Clients/{GHL_ID}_{Name}/Recordings/` with the service account

**Caveat**: Google deprecated multi-parent files (Sept 2020). `addParents` may create shortcuts instead of true multi-parent references. If PATCH fails during implementation, fall back to two-step: impersonate organizer → `files.get?alt=media` (download) → impersonate joshdelos@ → `files.create` in teams@ folder (upload). This is slower but guaranteed to work.

### 3. Central Drive Folder Structure

Create in `teams@chiefaiofficer.com` Google Drive:
```
/Meet Recordings/
  ├── {YYYY-MM-DD}/
  │   └── {meeting-title}/
  │       └── recording.mp4
  └── Unmatched/
```

---

## Critical Implementation Details

| Detail | Value | Why It Matters |
|--------|-------|---------------|
| **Discovery method** | Calendar-first (not Meet-first) | Meet Participants API returns names, not emails |
| **Organizer email source** | `event.organizer.email` from Calendar API | Authoritative for DWD impersonation |
| **Conference ID source** | `conferenceData.conferenceId` from Calendar API | Direct field, no string parsing needed |
| **Recording state filter** | `FILE_GENERATED` (not `ENDED`) | `ENDED` = stopped but file not ready yet |
| **Conference record retention** | 30 days after conference ends | WF-11 must run reliably; missed records are permanent |
| **Recording file delay** | Up to 24 hours post-meeting | Don't alert on "missing" recordings within this window |
| **Last-run timestamp** | `$getWorkflowStaticData('global')` | Written per-recording (Node 8) + at end (Node 19) |
| **Pagination** | Full `nextPageToken` loop in Node 4 | Calendar API can return many pages |
| **File routing** | `addParents` PATCH, not `files.copy` | Avoids storage duplication; fall back to download+upload if needed |
| **Private key handling** | Declared locally per Code node, never in `$json` | Prevents exposure in n8n execution logs |
| **Pinecone namespaces** | `caio-engagements` / `caio-unmatched` | Separate noise from engagement data |
| **Embeddings** | `text-embedding-3-small` (1536-dim) via OpenAI | `values: []` fails Pinecone upsert |
| **GHL matching** | Iterate all external attendee emails | First match wins; skip @chiefaiofficer.com |
| **GHL API** | `Version: 2021-07-28` header required | Reuse WF-01 pattern |

---

## Implementation Steps

### Phase 1: Fix DWD Authorization (Day 1)

1. joshdelos@ gets service account Client ID from GCP Console
2. joshdelos@ enables DWD checkbox in GCP (if not already)
3. joshdelos@ authorizes DWD in Admin Console with 5 scopes
4. Update n8n credential: change impersonation to joshdelos@
5. Test connection in n8n — should succeed
6. Share teams@ Drive folders with service account as Editor
7. Create `/Meet Recordings/` and `/Meet Recordings/Unmatched/` folders

### Phase 2: Build WF-11 Core (Day 1-2)

1. Create workflow, add Schedule Trigger (30 min)
2. Node 2: JWT generation + timestamp management
3. Node 3: Calendar API event listing
4. Node 4: Pagination + Meet event filtering + deduplication
5. Node 5-6: Loop conferences → get Meet recordings
6. Node 7: Filter FILE_GENERATED
7. Node 8: Per-recording items + DWD Drive token
8. **Test**: verify real attendee emails extracted, recordings found

### Phase 3: File Routing + Client Matching (Day 2-3)

1. Node 9-10: Loop recordings → route to teams@ Drive
2. Node 11: GHL contact lookup (all attendee emails)
3. Node 12-14: Branch matched/unmatched → route to folders
4. Node 15: Slack alert for unmatched
5. **Test**: verify files appear in teams@ Drive, client folders populated

### Phase 4: Pinecone Integration + Finalization (Day 3-4)

1. Node 16: OpenAI embedding
2. Node 17-18: Pinecone record build + upsert (correct namespace)
3. Node 19: Final lastRun persistence
4. Add `google_meet` entry to `config/chunking_config.json`
5. **End-to-end test**: GHL booking → meeting → recording → WF-11 → Pinecone

---

## Verification Plan

| Test | What to Verify | Pass Criteria |
|------|---------------|---------------|
| DWD auth | Service account impersonates joshdelos@ | Calendar event list returns results |
| Calendar discovery | Events from all domain users visible | Events from non-joshdelos@ users appear |
| Email extraction | `attendees[].email` returns real emails | Emails match known team members |
| Meet recordings | Can fetch recordings for conferenceId | FILE_GENERATED recordings with Drive file IDs |
| File routing | Recording appears in teams@ Drive | File visible in `/Meet Recordings/{date}/` |
| addParents fallback | If PATCH fails, download+upload works | File in teams@ Drive via two-step |
| Client matching | External attendee email → GHL contact | Recording in `/Clients/{GHL_ID}/Recordings/` |
| Unmatched | External-only meeting, no GHL match | File in `/Unmatched/`, Slack alert sent |
| Pinecone | Metadata record with real embedding | Query returns record with 1536-dim vector |
| Failure safety | Kill WF-11 mid-run, re-run | No duplicate files, timestamp advanced |
| End-to-end | Full pipeline from booking to Pinecone | Both Fathom transcript + Meet video in Pinecone |

---

## Cost Summary

| Item | Monthly Cost | Notes |
|------|-------------|-------|
| n8n Cloud | $0 incremental | Already running |
| Google APIs | $0 | Free tier, DWD is no extra cost |
| OpenAI embeddings | ~$0.01 | ~$0.02/1M tokens, minimal text per recording |
| Pinecone | $0 incremental | Already running |
| Drive storage | Monitor | addParents = no duplication; download+upload = duplication |
| **Total** | **~$0/month** | |

---

## Scope & Limitations

- **All recorded meetings**: WF-11 processes any meeting with a recording, regardless of booking method
- **Auto-recording domain-wide** (Business Plus, enabled 2026-04-13): every Meet conference records automatically. Fathom remains as fallback for exempted or failed recordings.
- **30-day processing window**: Conference records expire. Add WF-11 to WF-08 Health Monitor.
- **Fathom WF-02**: DNS fix is prerequisite for AI transcript layer. This plan covers raw video only.
- **addParents deprecation**: May need download+upload fallback if Google's single-parent policy blocks it

---

## Files to Modify

| File | Action | Purpose |
|------|--------|---------|
| `docs/SingleBrain_Implementation_Plan.md` | Add WF-11 section | Document new workflow |
| `docs/SingleBrain_Task_Board.md` | Add WF-11 tasks | Track implementation |
| `config/chunking_config.json` | Add `google_meet` source entry | Metadata schema |

---

## Appendix: Why Not Claude Managed Agents?

Managed Agents (from [video analysis](../active/video-actions/anthropic-managed-agents-full-demo.md)) are powerful for **judgment-heavy workflows**: transcript parsing, call classification, exception handling. Artifact routing is **deterministic**: route file, match email, organize by date. n8n does this at $0/execution vs $2-5/execution for Managed Agents.

**Future fit**: Validation gate (Week 6+) for data quality review, portfolio digest for cross-client synthesis.

---

## Troubleshooting Log (2026-04-10)

### Issue: `unauthorized_client` error persists after DWD setup

**Error**: `Private key validation failed: 401 - {"error":"unauthorized_client","error_description":"Client is unauthorized to retrieve access tokens using this method, or client not authorized for any of the scopes requested."}`

**Root cause identified**: The Private Key field in n8n contained the **Key ID** (hex fingerprint `7e5b40b39db57e0ddf214631...`) instead of the actual **PEM private key**. These are completely different things:

| Field | What it looks like | Where it's found |
|-------|-------------------|------------------|
| **Key ID** (wrong) | `7e5b40b39db57e0ddf214631f74e314501f128a` | Visible in GCP Keys table |
| **Private Key** (correct) | `-----BEGIN PRIVATE KEY-----\nMIIEvQ...` (2000+ chars) | ONLY in the downloaded JSON file |

The JSON key file downloaded as a `blob:null/...` URL from the Playwright browser, which couldn't be opened. The user pasted the visible Key ID instead.

**Everything else is correctly configured:**
- DWD authorized in Admin Console with 11 scopes (including `drive`) ✅
- Google Drive API enabled in GCP project `high-bee-492616-f4` ✅
- Impersonation set to `joshdelos@chiefaiofficer.com` ✅
- OAuth consent screen: Internal user type ✅
- Service account: Enabled, Active ✅

### Fix: Re-create key and download via regular browser

**The private key is only available at the moment of creation.** Once you leave the page, it cannot be retrieved again. The Apr 10 key (ID: `7e5b40b39...`) should be deleted since we never got its private key.

**Steps to fix:**

1. **Open a regular browser** (not Playwright) — Chrome, Edge, Firefox
2. Go to: `https://console.cloud.google.com/iam-admin/serviceaccounts/details/111110583348493424565/keys?project=high-bee-492616-f4`
3. Sign in as `joshdelos@chiefaiofficer.com`
4. **Delete the Apr 10 key** (ID: `7e5b40b39...`) — it's useless without its private key
5. Click **Add key → Create new key → JSON → Create**
6. The JSON file will download properly in a regular browser
7. Open the JSON file — find the `"private_key"` field (starts with `-----BEGIN PRIVATE KEY-----`)
8. **Copy the entire private key value** including the `-----BEGIN` and `-----END` lines
9. Go to n8n → Credentials → "Google Service Account account - teams calendar and google meet"
10. Paste the private key into the **Private Key** field (replacing whatever is there)
11. Click **Save → Retry**

**Alternative if you want to keep using the existing Apr 8 key:**
- The original key (ID: `7cf2fb38...`, created Apr 8) should have a JSON file somewhere — check the Downloads folder for a file named like `high-bee-492616-f4-7cf2fb38...json`
- If found, extract the `private_key` from it and paste into n8n
- This avoids creating yet another key

### Verification

After pasting the correct PEM private key, the n8n Retry button should show a **green checkmark** with "Connection tested successfully" instead of the red error. If it still fails after using the correct PEM key, the next diagnostic step is to check whether the scopes n8n requests during its connection test match what's authorized in DWD.

---

## Review History

**Co-validation** (2026-04-10): Independent review + Codex staff engineer review.
**Subagent verification** (2026-04-10): Reviewer found 3 critical, 5 major, 4 minor, 1 nit. Resolver addressed all.

**Critical fixes applied:**
1. Calendar-first architecture (Meet Participants API returns names, not emails)
2. Private key never in `$json` output (prevents exposure in execution logs)
3. Domain-wide conference discovery via Calendar API (not Meet scope limitation)

**Major fixes applied:**
4. Full `nextPageToken` pagination in Node 4
5. Per-recording lastRun update (prevents retry storms)
6. All recordings per conference (not just `[0]`)
7. `addParents` instead of `files.copy` (avoids permission + storage issues)
8. GHL lookup iterates all external attendee emails

**Minor fixes applied:**
9. Real OpenAI embeddings (not empty `values: []`)
10. Correct Pinecone namespaces (`caio-unmatched` for unmatched)
11. Credential audit note (don't break WF-07)
12. `conferenceId` from `conferenceData.conferenceId` (not string parsing)
