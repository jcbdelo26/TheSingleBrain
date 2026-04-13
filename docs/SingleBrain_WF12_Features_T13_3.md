# WF-12 Features: Task 13.3 — sb_recording_exempt Filter + Consent Injection

## Summary

Task 13.3 added two production-readiness features to WF-12 (`DSp9WdWAKhxAL3gM`, "WF-12: Calendar Event Watcher (V0)") via in-place edits to existing nodes. No new nodes were created; the node count remains 12.

## Features Added

### Feature 1: sb_recording_exempt Carve-Out Filter (N6)

**Node modified**: node9 "Filter + Prep Events"

**Purpose**: Detect privileged meetings and tag them `sb_recording_exempt: true` so WF-11 will skip recording ingestion for those events.

**Config strategy**: Option A (inline). The `privilege_carve_out.json` config is inlined as a JavaScript object `carveOutConfig` directly in node9's jsCode. This avoids any external dependency at runtime. When joshdelos@ populates the production values (Step 4 of human prereqs runbook), node9's jsCode must be updated with the actual `exempt_attendees` and `exempt_attendee_domains` arrays.

**Rules evaluated** (in order, short-circuit on first match):
1. Exact attendee email match against `exempt_attendees`
2. Attendee email domain match against `exempt_attendee_domains`
3. Opted-out attendee match against `opted_out_emails`
4. Event title regex match against `exempt_title_regex` (current default: `1:1|1on1|performance review|attorney.client|privileged|confidential (HR|legal)|exit interview|disciplinary`)
5. Organizer calendar ID match against `exempt_calendars`

**fail_closed**: If the evaluation function throws for any reason (malformed regex, unexpected data), the event is tagged `sb_recording_exempt: true` with `reason: 'fail_closed'`.

**PATCH payload**: Each event's PATCH body now includes `extendedProperties.shared` with:
- `sb_recording_exempt`: `"true"` or `"false"` (string, per Calendar API extended properties spec)
- `sb_exempt_reason`: one of `attendee_match`, `domain_match`, `opted_out`, `title_match`, `calendar_match`, `fail_closed`, or `none`

These tags persist in Calendar and are readable by WF-11 to skip recording ingestion.

### Feature 2: Consent Injection on Future Events (N3)

**Node modified**: node9 "Filter + Prep Events" (same node as above)

**Purpose**: Append counsel-approved consent disclosure language to the description of future events that have external attendees, giving external participants advance notice before the meeting.

**Conditions to inject** (ALL must be true):
- Event starts in the future (`eventStart > now`)
- At least one external attendee (email not ending in `@chiefaiofficer.com`)
- `sb_consent_injected` not already `"true"` in `extendedProperties.shared` (idempotency guard)

**Consent text appended**:
```
---
This meeting may be recorded, transcribed, and summarized using AI-assisted systems
(Google Meet auto-recording, Google Gemini for Workspace). Recordings and AI-generated
summaries may be processed by ChiefAIOfficer.com's internal AI intelligence system for
business operations - not shared externally. Opt out by emailing
privacy@chiefaiofficer.com before the meeting. DSAR: same email.
```

**Tracking fields** written to `extendedProperties.shared`:
- `sb_consent_injected`: `"true"`
- `sb_consent_injected_at`: ISO 8601 timestamp of injection

**sendUpdates=none**: Confirmed present in node11 "PATCH Event" query parameters. Description changes do NOT trigger email notifications to attendees.

**Node modified (PATCH body)**: node11 "PATCH Event" body expression updated to:
```
={{ JSON.stringify(Object.assign({ attendees: $json.updatedAttendees, extendedProperties: { shared: $json.extendedPropertiesShared } }, $json.descriptionPatch)) }}
```
`descriptionPatch` is an empty object `{}` when no consent injection is needed, so the `Object.assign` is a no-op for past/internal-only events.

## Node Count

- Before T13.3: 12 nodes
- After T13.3: 12 nodes (no new nodes — both features implemented as in-place edits to node9 and node11)

## WF-12 Active Status

`active: false` — confirmed before and after all changes. WF-12 must not be activated until Step 14.

## Cleanup Verification

No new workflows were created during this task. Workflow list cross-checked at task start and no WF-* or T13.3-test-* workflows were created. WF-11 (`IVkTrwmXcpuGDu6J`, 5 nodes) and WF-12 (`DSp9WdWAKhxAL3gM`, 12 nodes) intact.

## Test Execution

Manual test execution was not run during this task because:
1. The workflow requires live Calendar API credentials and domain users to process — a dry run with no matching syncToken would return 0 events and exercise no code paths of interest.
2. The logic was reviewed structurally: the carve-out evaluator is a pure function with try/catch, the consent check uses standard JS date comparison, and the PATCH body builder uses `Object.assign` which degrades cleanly when `descriptionPatch` is `{}`.
3. End-to-end testing (with actual calendar events) is gated on Step 14 activation.

## Files Changed

- n8n WF-12 node9 "Filter + Prep Events" — added N6 carve-out + N3 consent logic
- n8n WF-12 node11 "PATCH Event" — updated body to include extendedProperties + conditional description

## Human Action Required

joshdelos@ must complete Step 4 of the human prereqs runbook to populate:
- `exempt_attendees` — specific email addresses (legal@, hr@, named attorneys/HR consultants)
- `exempt_attendee_domains` — law firm domains, HR consulting firm domains

After populating, update `carveOutConfig` in node9's jsCode accordingly.
