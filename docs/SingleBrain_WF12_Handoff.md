# WF-12 Brainstorm Handoff — Google Calendar Event Watcher

**Date**: 2026-04-10
**Purpose**: Full context handoff for WF-12 design brainstorm, review findings, and integration decisions
**Branch**: `feature/wf-11-meet-recording-sync`

---

## What Was Brainstormed

WF-12 is a **Google Calendar Event Watcher** that enforces the ChiefAIOfficer.com SOP for scheduling client calls. It was designed in a multi-round brainstorm + review session:

1. **Input analysis**: Two SOP documents (`quick_ref_scheduling_client_calls.md`, `sop_scheduling_client_calls.md`) defining the human process for requesting, scheduling, recording, and reviewing client calls
2. **Codebase exploration**: WF-11 (Meet Recording Sync), WF-07 (Calendar ingestion), DWD infrastructure, chunking config, n8n env vars
3. **Design decisions**: 3 clarifying questions (scope, trigger, tagging, Slack), 3 approach options
4. **Reviews**: Independent review, Codex staff engineer review, Verification Round 1 (10 issues found and fixed)

---

## Key Design Decisions Made

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Scope** | All events, smart filtering | Catch everything; tag/categorize so WF-11 only ingests what matters |
| **Trigger** | syncToken incremental polling (3 min) | Push notifications are unreliable, self-trigger on PATCHes, require channel renewal infrastructure |
| **Tagging** | SOP-aligned categories | client_fulfillment, sales_call, internal, exception — matches the SOP's own classification |
| **Slack** | Ops alerts only | Alert for compliance issues; don't duplicate the human Slack workflows (/request-client-call, /confirm-client-call) |
| **Architecture** | Standalone WF-12 (not extending WF-11) | Separation of concerns — WF-12 handles event preparation, WF-11 handles recording ingestion |

---

## Critical Findings from Reviews

### Codex Staff Engineer (4 findings)

1. **Co-host via Calendar API PATCH does NOT grant Meet co-host status** — The Calendar API `attendees[]` field has no co-host concept. WF-12 was reframed from "ensures recordings are routable" to "enforces SOP compliance."
2. **Push notifications are overengineered** — Self-triggering risk, unreliable delivery, complex channel renewal. Replaced with syncToken.
3. **Gemini Notes were missing** — The SOP requires Gemini Notes on every call. Added `sb_has_google_meet` tracking and future chunking config.
4. **WF-11 assumption conflict** — WF-11 assumes joshdelos@ `primary` calendar sees all domain events. This is a WF-11 issue to address separately.

### Verification Round 1 (10 issues, all fixed)

| # | Severity | Issue | Fix |
|---|----------|-------|-----|
| 1 | critical | syncToken doesn't auto-skip SA changes → infinite PATCH churn | Idempotency guard: skip if teams@ present AND tags match |
| 2 | critical | syncToken is parameter-sensitive; conference filter is client-side | Documented; identical params on all sync calls |
| 3 | major | Mixed-conference (Meet + Zoom) events unhandled | Explicit `isMixedConference` branch |
| 4 | major | External/resource organizer → DWD fails | Organizer domain validation before PATCH |
| 5 | major | Primary calendar only; team/shared missed | Documented as V1 limitation |
| 6 | major | Node 15 placement ambiguous | Renamed to Log Metrics; syncTokens written in Node 6 |
| 7 | minor | DWD scope framing misleading | Clarified JWT scope claim independence |
| 8 | minor | maxResults=100 drops users silently | Changed to 500 with nextPageToken |
| 9 | minor | Slack alerts not deduplicated | alertedEventIds rolling 24h map |
| 10 | minor | geminiEligible overstates | Renamed to sb_has_google_meet |

---

## Current Architecture

**WF-12**: 14-node n8n workflow, Schedule Trigger (3 min)

```
Nodes 1-6:  Schedule → Admin DWD → List Users → Build Items → Iterate Users → Incremental Sync
Nodes 7-10: Iterate Events → SOP Categorize → Idempotency + PATCH Payload → PATCH Event
Nodes 11-13: Alert IF → Slack #ops-alerts → Log Metrics
```

**SOP Tags** (set via `extendedProperties.shared`):
- `sb_category`: client_fulfillment / sales_call / internal / exception
- `sb_tagged_at`: ISO timestamp
- `sb_tagged_by`: "wf-12"
- `sb_teams_added`: "true" / "false"
- `sb_has_google_meet`: "true" / "false"

---

## Integration Map

```
WF-12 (Event Watcher, 3 min) ──tags──→ Google Calendar events
    │                                       │
    │                                       ├──→ WF-07 (Calendar ingestion, 30 min)
    │                                       │      reads extendedProperties → Pinecone
    │                                       │
    │                                       └──→ WF-11 (Recording sync, 30 min)
    │                                              routes recordings via DWD → teams@ Drive
    │
    └──alerts──→ Slack #ops-alerts
                  (exception, sales_call, PATCH errors)
```

---

## Shared Infrastructure

| Resource | Used By | Notes |
|----------|---------|-------|
| DWD Service Account | WF-11, WF-12 | Same SA, WF-12 adds `calendar.events` scope |
| joshdelos@ Super Admin | WF-07, WF-11, WF-12 | OAuth2 for WF-07; DWD impersonation for WF-11/WF-12 |
| `#ops-alerts` Slack channel | WF-02, WF-04, WF-08, WF-11, WF-12 | All workflows alert here |
| Pinecone `single-brain` index | WF-01 through WF-11 | WF-12 doesn't write to Pinecone directly (WF-07 does via tags) |

---

## Prerequisites for WF-12 Build

**Hard dependency on WF-11 Phase 1 (DWD Authorization)**:
- [ ] W11-01 through W11-05 must complete first (DWD enabled + tested)
- [ ] W12-01: Add 6th scope (`calendar.events`) to DWD authorization
- [ ] `#ops-alerts` Slack channel must exist

**No dependency on**:
- WF-11 Phases 2-5 (WF-12 can be built before WF-11's n8n workflow exists)
- WF-07 changes (WF-07 can read extendedProperties without modification, though enrichment is optional)

---

## V1 Known Limitations

1. **Primary calendar only** — Team, shared, and secondary calendars are not polled
2. **Attendee, not co-host** — Calendar API cannot assign Google Meet co-host status
3. **Gemini Notes tracking only** — WF-12 flags events; actual Gemini Notes ingestion requires future WF-13
4. **GHL source detection is heuristic** — Sales calls vs. GHL-scheduled calls distinguished by naming convention, not source system
5. **Business Standard auto-recording** — WF-12 cannot enforce recording; users must click Record or Fathom bot auto-joins

---

## Files Modified in This Session

| File | Change |
|------|--------|
| `reports/prancy-moseying-summit.md` | **NEW** — WF-12 design plan (reviewed, verified) |
| `docs/SingleBrain_Implementation_Plan.md` | Added WF-12 section + updated WF-11 DWD scopes to 6 |
| `docs/SingleBrain_Task_Board.md` | Added WF-12 tasks (W12-01 through W12-18) + updated WF-11 scope count + updated workflow totals |
| `config/n8n_env_vars.json` | Added WF-12 to SLACK_CHANNEL_OPS_ALERTS consumed_by |
| `config/chunking_config.json` | Added `gemini_notes` source entry (future-proofing for WF-13) |
| `reports/precious-tickling-thimble.md` | Added WF-12 cross-reference in WF-11 design doc context |
| `active/verification/verification_report.md` | Verification report for WF-12 design (10 issues, all fixed) |
| `docs/SingleBrain_WF12_Handoff.md` | **NEW** — this handoff document |

---

## How to Resume

1. Read the design plan: `reports/prancy-moseying-summit.md`
2. Check prerequisites: WF-11 Phase 1 (DWD authorization) status in Task Board
3. Pick up at Phase 1 (W12-01) once DWD is authorized
4. Build order: Phase 2 (sync) → Phase 3 (categorization + PATCH) → Phase 4 (alerts) → Phase 5 (integration test)

---

## Source SOP Documents

The two SOP documents that drove this design are external to the repo:
- `quick_ref_scheduling_client_calls.md` — Cheat sheet for the scheduling process
- `sop_scheduling_client_calls.md` — Full SOP with procedures, roles, compliance checklist, appendices

Key SOP requirements captured in WF-12:
- All client calls must use Google Meet (WF-12 detects exceptions)
- `teams@chiefaiofficer.com` must be organizer or co-host (WF-12 adds as attendee)
- Naming convention: `Client Name | Type of Call` (WF-12 detects violations)
- Recording, transcript, Gemini Notes must be enabled (WF-12 tracks Gemini eligibility)
- Artifacts stay internal until PM review (outside WF-12 scope — human process)

---

## 2026-04-13 Update — Root Cause Identified

### TL;DR

The original blocker description ("DWD JWT signing failure") was incorrect. The actual blocker is that n8n Cloud's Code node sandbox **disallows all HTTP mechanisms**: `fetch`, `$helpers.httpRequest`, `this.helpers.httpRequest`, and even Node stdlib `https` module are all blocked. The JWT signing code itself works fine — `crypto.createSign('RSA-SHA256')` produces a valid signature.

### Investigation Timeline

| Iteration | Tried | Result |
|-----------|-------|--------|
| 1 | `fetch(url, ...)` | `ReferenceError: fetch is not defined` |
| 2 | `$helpers.httpRequest({...})` | `ReferenceError: $helpers is not defined` |
| 3 | `this.helpers.httpRequest({...})` | Validator suggested `$helpers` (which itself doesn't work) |
| 4 | `require('https')` + Node stdlib | `Error: Module 'https' is disallowed` |

### Sandbox Constraints (Confirmed)

n8n Cloud Code nodes (running `js-task-runner`) only permit:
- `crypto` module (RS256 PEM signing works ✓)
- Pure JavaScript / data transformation
- `$input`, `$json`, `$execution`, `$getWorkflowStaticData('global')`
- **Blocked**: `fetch`, `$helpers`, `this.helpers`, `https`, `axios`, `node-fetch`

This is intentional security hardening — Code nodes are restricted to data transformation; HTTP is the responsibility of HTTP Request nodes.

### Required Refactor

**Current state**: 8-node V0 workflow (`DSp9WdWAKhxAL3gM`) is **inactive** — test webhook removed, schedule trigger only.

**Refactor strategy**: Split each Code node that does HTTP into Code (data prep) + HTTP Request node + Code (response handling).

#### Node 2 (Admin Token + State) — Split into 3 nodes

- **Node 2a** (Code): Build JWT only, output `{ jwt, scopes, impersonateEmail }`
- **Node 2b** (HTTP Request): POST to `https://oauth2.googleapis.com/token`
  - Headers: `Content-Type: application/x-www-form-urlencoded`
  - Body: `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion={{$json.jwt}}`
- **Node 2c** (Code): Read syncToken state, output `{ adminToken, syncTokens }`

#### Node 6 (Sync Calendar + Find Events) — Most complex refactor

Currently does multiple HTTP calls in a loop (per-user JWT exchange, paginated calendar.list, per-organizer JWT exchange). Splitting requires careful loop restructuring.

**Approach**: Use HTTP Request nodes inside SplitInBatches loop. Pagination needs separate Code-decide-next-page → HTTP-fetch-page → repeat pattern.

This is the trickiest node to refactor. Allocate the most time.

#### Node 8 (PATCH: Add teams@) — Easy refactor

Replace entire Code node with HTTP Request node:
- Method: PATCH
- URL: `https://www.googleapis.com/calendar/v3/calendars/primary/events/{{$json.eventId}}?sendUpdates=none&conferenceDataVersion=1`
- Headers: `Authorization: Bearer {{$json.organizerToken}}`, `Content-Type: application/json`
- Body: `{"attendees": {{ JSON.stringify($json.updatedAttendees) }} }`
- onError: `continueErrorOutput` (route failures to alert)

### Confirmed Working (Don't Touch)

- Service Account credential: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
- PEM key: parses correctly via `crypto.createSign('RSA-SHA256')` — valid signature
- DWD authorization in Google Admin Console: 9 scopes authorized for `joshdelos@chiefaiofficer.com` impersonation
- JWT structure (header.payload.signature, base64url) — verified valid

### Sister Workflow: WF-11 (Meet Recording Sync)

WF-11 (`IVkTrwmXcpuGDu6J`, 5 nodes, inactive) shares the same DWD architecture pattern. **Apply the same refactor** when WF-12 V0 is unblocked. The 19-node WF-11 design in `reports/precious-tickling-thimble.md` should be revised before further build to use HTTP Request nodes from the start instead of inline `fetch`.

### Recommended Next Session Sequence

1. **Refactor Node 8 first** (easiest — single PATCH HTTP node) → validates the pattern
2. **Refactor Node 2** (split into 3 nodes)
3. **Refactor Node 6** (most complex — loop + pagination)
4. Activate WF-12 V0 and verify first cycle posts `teams@` to upcoming events
5. Apply same pattern to WF-11 design before building

Estimated total: 30-90 min depending on Node 6 complexity.

---

*Updated 2026-04-13. Root cause identified: HTTP-from-Code-node is blocked, not JWT signing.*
