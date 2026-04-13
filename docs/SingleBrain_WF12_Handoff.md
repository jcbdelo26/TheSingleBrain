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

*Generated 2026-04-10. For the most current state, read the Task Board first.*
