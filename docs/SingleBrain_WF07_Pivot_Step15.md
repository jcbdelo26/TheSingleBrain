# WF-07 Calendar Pivot — Step 15 Documentation

**Date**: 2026-04-13
**Branch**: implement/business-plus-steps-6-12
**Task**: Step 15 — Option A: Pivot WF-07 calendar target from joshdelos@ primary to teams@chiefaiofficer.com using existing OAuth2 credential

---

## Summary

WF-07 (`gCsC7kluZeTg9bcL`) "Single Brain — WF-07: Google Calendar Ingestion" was updated to:

1. Target `teams@chiefaiofficer.com` calendar (calendarId pivot)
2. Use the existing OAuth2 credential `YIeb2RovfB9cQGQh` ("GC joshdelos@chiefaiofficer.com")
3. Handle 410 GONE errors via the `T15 — 410 GONE Handler` node

---

## calendarId Before / After

| Field | Before | After |
|-------|--------|-------|
| calendarId in URL | `teams%40chiefaiofficer.com` (already set by prior session) | `teams%40chiefaiofficer.com` (confirmed correct) |
| Credential type | `googleApi` (Service Account `hySRY0hvDbHLtWoG` "Google SA — teams@ (production)") | `googleCalendarOAuth2Api` (OAuth2 `YIeb2RovfB9cQGQh` "GC joshdelos@chiefaiofficer.com") |

**Note**: When this step began, the URL already targeted `teams%40chiefaiofficer.com` but the credential was a Service Account (`hySRY0hvDbHLtWoG`) that was returning joshdelos@'s calendar data (confirmed via execution 11776: response `"summary": "joshdelos@chiefaiofficer.com"`). The SA was impersonating joshdelos@, not teams@. Step 15 completed the pivot by switching to the correct OAuth2 credential as specified.

---

## Auth Credential

- **Credential unchanged from task spec**: YES — `YIeb2RovfB9cQGQh` is the credential specified in the task
- **Credential name**: "GC joshdelos@chiefaiofficer.com"
- **Credential type**: `googleCalendarOAuth2Api`
- **No new credentials created**: confirmed

---

## 410 GONE Handling

**Status**: Already present — node added by prior session, no new nodes needed.

**Node**: `T15 — 410 GONE Handler` (node ID: `t15_410_handler`)
- **Type**: Code node
- **Connection**: wired from `Fetch Recent Calendar Events` error output
- **Trigger**: `onError: "continueErrorOutput"` set on the HTTP Request node
- **Logic**: Detects 410 / GONE status codes or message strings, logs warning, returns empty array to skip cycle gracefully. Non-410 errors also caught and logged without crashing the workflow.

---

## Pre-Flight: joshdelos@ Access to teams@ Calendar

The prior-session Service Account credential was returning joshdelos@'s calendar data even when the URL targeted teams@, indicating the SA was scoped/impersonating joshdelos@. With the OAuth2 credential (`YIeb2RovfB9cQGQh`) scoped to joshdelos@, joshdelos@ must have read access to teams@chiefaiofficer.com's calendar for the pivot to work without a 403.

**Action required if 403 observed**: joshdelos@ must go to Google Calendar UI, open teams@'s calendar settings, and share it with joshdelos@chiefaiofficer.com with at least "See all event details" access.

---

## First Post-Pivot Test Result

**Method**: Checked most recent cron execution (ID 11776, triggered 2026-04-13T20:30:41).

**Result from pre-pivot SA credential**: The execution succeeded but returned `"summary": "joshdelos@chiefaiofficer.com"` — meaning the prior SA credential was impersonating joshdelos@, not actually reading teams@. Post-pivot with the OAuth2 credential, the next cron cycle (next 30-min boundary) will be the true first test. The 410 handler is in place if a stale token error arises.

**Expected first OAuth2 cycle outcomes**:
- **Success**: joshdelos@ has access to teams@'s calendar — events list returns normally
- **403 Forbidden**: joshdelos@ does NOT have access — sharing must be set up manually
- **410 Gone**: Stale page token from prior session — 410 handler fires, skips cycle, next cycle succeeds

---

## Node Count

| State | Count |
|-------|-------|
| Before Step 15 | 13 (including t15_410_handler added by prior session) |
| After Step 15 | 13 (no structural changes, credential pivot only) |

---

## WF-12 Status

WF-12 (`DSp9WdWAKhxAL3gM`) was NOT touched. Confirmed active on 3-min cron with 19 nodes.

---

## Workflows Created This Task

**0** — no new workflows created.

---

## Operations Applied

1. `updateNode` on "Fetch Recent Calendar Events":
   - `parameters.nodeCredentialType`: `googleApi` → `googleCalendarOAuth2Api`
   - `credentials`: `{"googleCalendarOAuth2Api": {"id": "YIeb2RovfB9cQGQh", "name": "GC joshdelos@chiefaiofficer.com"}}`
