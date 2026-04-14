# Single Brain — Human Prerequisites Runbook

**Owner**: joshdelos@chiefaiofficer.com
**Purpose**: Unblock Steps 1–4 of the Business Plus Ingestion Simplification plan. Until all 4 prerequisites are complete, Step 19 (WF-11 rebuild) cannot activate.
**Source plan**: [reports/scalable-herding-treehouse.md](../reports/scalable-herding-treehouse.md)
**Created**: 2026-04-14
**Last status update**: 2026-04-14 — Prereq 1 complete, 24h propagation wait active

---

## 🔄 Live Status Tracker

| Prereq | Status | Notes |
|--------|--------|-------|
| **Prereq 1** (Admin Console) | ✅ **DONE 2026-04-14** | All toggles ON; Gemini bundled w/ Business Plus (46 active users); Service Status ON for all services. 24h propagation wait → Step 2 ready 2026-04-15. |
| **Prereq 2** (Test meeting) | ⏸ **READY 2026-04-15** | Run after 24h propagation completes. [Non-Technical Guide](./SingleBrain_NonTechnical_Setup_Guide.md) §2. |
| **Prereq 3** (Legal review) | 🟡 **SEND TODAY** | [Counsel Email Package v2](./SingleBrain_Counsel_Email_Package.md) (concise, ready to copy-paste). 1-2 week turnaround. |
| **Prereq 4** (Privilege carve-out) | 🟡 **FILL TODAY** | [Carve-Out Template](./SingleBrain_Privilege_Carve_Out_Template.md) + `config/privilege_carve_out.json` skeleton. |
| **Step 17** (BigQuery tables) | 🟡 **CREATE THIS WEEK** | [BigQuery Setup Guide](./SingleBrain_BigQuery_Setup_Guide.md) — 8 copy-paste steps in GCP Console. ~15 min. |
| **Step 18** (Workspace Events) | 🟡 **CREATE THIS WEEK** | [Workspace Events Design](./SingleBrain_WorkspaceEvents_Step18.md) — Pub/Sub + subscription in GCP Console. ~20 min. |

**Critical reminder**: Steps 3 and 4 do NOT depend on the propagation wait. Start them today to keep Prereq 3 (longest-pole) on track.

---

## TL;DR Timeline

**Start all 4 prerequisites on Day 1 in parallel.** Prereq 3 (legal review) is the longest-pole at 1–2 weeks. Running it after the others would delay WF-11 activation by two full weeks.

| Day | Prereq 1 (Admin) | Prereq 2 (Test) | Prereq 3 (Legal) | Prereq 4 (Carve-Out) |
|-----|------------------|-----------------|------------------|----------------------|
| 1   | Enable policies (30 min) | — (24h wait) | Email counsel + draft consent (30 min) | Enumerate privileged accounts (30 min) |
| 2   | Propagation complete | Run test meeting (15 min) | Counsel review in progress | Draft policy memo (2–3 hrs) |
| 3–6 | — | Verify artifacts | Counsel review | Policy memo sign-off; config committed |
| 7–14| — | — | Counsel sign-off + publish | Done (integrates with Step 13 later) |

**Unblocks**: WF-11 rebuild (Step 19), which is the highest-risk item in the plan.

---

## Master Completion Checklist

Tick each box as it completes. When all four prereqs are checked, WF-11 activation is unblocked.

- [ ] **Prereq 1**: Admin Console policies enabled (3 toggles ON + Gemini licenses assigned + 24h elapsed)
- [ ] **Prereq 2**: Test meeting produced MP4 + transcript Doc + smart notes Doc in organizer's Drive
- [ ] **Prereq 3**: Privacy policy v2 published at `chiefaiofficer.com/privacy`; DSAR intake live; counsel sign-off archived
- [ ] **Prereq 4**: `config/privilege_carve_out.json` committed; policy memo signed; allowlists populated

---

# Prereq 1: Enable Business Plus Policies in Admin Console

**Time**: 30 min active work + 24 hour propagation wait
**Who**: joshdelos@ (requires Super Admin)
**Authoritative reference**: [Google Workspace Admin Help — Turn recording on or off](https://support.google.com/a/answer/9308979)

## Steps

### 1a. Enable Meet auto-recording

1. Open [admin.google.com](https://admin.google.com) → sign in as `joshdelos@chiefaiofficer.com`
2. Navigate: **Apps** → **Google Workspace** → **Google Meet**
3. Click **Meet video settings**
4. Under **Recording**:
   - Toggle **"Let people record their meetings"** → ON
   - Toggle **"Record meetings automatically"** → ON *(Business Plus only — if this option is absent, your license tier is not Business Plus yet; verify billing)*
5. Apply to: **All organizational units** (or a test OU first if phased rollout is preferred)
6. Click **Save**

**Evidence to capture**: Screenshot of the Meet video settings page showing both toggles ON.

### 1b. Enable Meet auto-transcription

1. Stay on the **Meet video settings** page
2. Scroll to **Meet transcripts** section
3. Toggle **"Let people transcribe their meetings"** → ON
4. Toggle **"Transcribe meetings automatically"** → ON
5. Click **Save**

**Evidence**: Screenshot of transcript section.

### 1c. Enable Gemini smart notes (auto-generation)

1. Navigate: **Apps** → **Google Workspace** → **Gemini for Google Workspace**
2. Click **Smart features** (or similar — UI varies)
3. Toggle **"Take notes for me in Meet"** → ON domain-wide
4. Click **Save**

**Evidence**: Screenshot of Gemini smart features page.

**Reference**: [Google — Use "take notes for me" in Google Meet](https://support.google.com/meet/answer/14754931)

### 1d. Verify Gemini license assignment

1. Navigate: **Billing** → **Subscriptions** → **Gemini for Google Workspace** → **Licenses**
2. Confirm all domain users (~25) have a Gemini license assigned
3. If any are missing: click **Assign licenses** → select users → click **Assign**

**Evidence**: Screenshot of license assignments showing total count ≥ domain user count.

### 1e. Propagation wait

1. Record the enable timestamp (wall-clock, note the time you finished 1a–1d)
2. Wait **24 hours minimum** (Google documents 24–48h propagation)
3. Do NOT proceed to Prereq 2 before 24 hours elapse — artifacts may not generate reliably during propagation

**Archive evidence**: Create a Drive folder `/Admin Records/BusinessPlus-Enable-YYYY-MM-DD/` and save all screenshots from 1a–1d.

## Troubleshooting

| Symptom | Likely Cause | Resolution |
|---------|--------------|-----------|
| "Record meetings automatically" toggle is absent | Not on Business Plus license | Verify Subscriptions page shows Business Plus (not Standard) |
| Setting saved but test meeting in 1h doesn't record | Propagation incomplete | Wait the full 24h before Prereq 2 |
| Gemini licenses not visible | Gemini add-on not purchased separately | Check **Billing → Subscriptions** for Gemini for Google Workspace line item |
| Some users don't auto-record | Per-OU policy override | Check **Organizational units** tree; the policy may be disabled in a sub-OU |

---

# Prereq 2: Verification Test Meeting

**Time**: 15 min active + 15–30 min wait for artifact generation
**Who**: joshdelos@ + 1 other domain user
**Start after**: Prereq 1 has had 24 hours to propagate

## Steps

### 2a. Schedule the test meeting

1. Open [calendar.google.com](https://calendar.google.com) as joshdelos@
2. Create event:
   - **Title**: `WF-11 Verification Test - YYYY-MM-DD` (use today's date)
   - **Time**: 5 minutes (enough for all artifacts to trigger)
   - **Attendees**: joshdelos@ + 1 other domain user (e.g., co-founder, teams@, or any domain user with a Gemini license)
   - **Google Meet video conferencing**: ENABLED (click "Add Google Meet video conferencing" if not auto-added)
3. Save

### 2b. Run the meeting

1. Both attendees join the Meet at the scheduled time
2. Confirm in the Meet UI that recording starts automatically (you should see a red recording indicator + a notice "This meeting is being recorded")
3. **Speak 3–5 sentences of varied content** — this triggers transcript generation and gives Gemini enough to summarize. Example:
   - "This is a test meeting to verify Business Plus auto-recording, transcription, and smart notes are all working end-to-end."
   - "Once we confirm these artifacts land in Drive, we can proceed with the WF-11 rebuild."
   - "Let's end the meeting cleanly to ensure all artifacts generate successfully."
4. End the meeting via the hangup button (do NOT just close the tab — artifacts may be incomplete)

### 2c. Verify Drive artifacts (wait 15–30 min post-meeting)

Open joshdelos@'s Drive and navigate to the recordings folder. Folder name varies; check both:
- `My Drive` → `Meet Recordings`
- `My Drive` → `[Your Name]'s recordings`

**Expected three artifacts for the test conference:**

- [ ] **Video MP4 file**: ~5–50 MB depending on resolution and participant count. File name format: `[Meeting Title] ([date]) - Recording.mp4` or similar
- [ ] **Transcript Google Doc**: Text of what was said, with speaker labels and timestamps. File name usually includes "Transcript"
- [ ] **Smart Notes Google Doc**: Gemini-generated summary with Sections like "Summary", "Action Items", "Key Topics". File name usually includes "Notes" or "Meeting notes"

### 2d. Verify API visibility (optional but recommended)

This confirms WF-11's future Meet API discovery will see the record:

1. In n8n, open or create a quick test workflow with a single HTTP Request node:
   - **Method**: GET
   - **URL**: `https://meet.googleapis.com/v2/conferenceRecords?pageSize=5`
   - **Auth**: Use the validated `googleApi` credential from Phase 0 gate test (see [docs/SingleBrain_Phase0_Credential_Gate.md](./SingleBrain_Phase0_Credential_Gate.md))
   - **Delegated user**: `joshdelos@chiefaiofficer.com`
2. Execute the node
3. Confirm the test conference appears in the response (look for your `conferenceId` — matches the Meet link code)

## Troubleshooting

| Symptom | Likely Cause | Resolution |
|---------|--------------|-----------|
| No recording indicator shown in Meet | Auto-record propagation not complete | Wait additional 24h; re-verify Prereq 1 settings |
| Video file appears but no transcript | Auto-transcribe disabled per-OU | Re-verify 1b applied to user's OU |
| Video + transcript appear but no smart notes | Gemini license missing on organizer | Re-verify 1d; assign Gemini license to organizer |
| All 3 artifacts generated in a DIFFERENT folder | Organizer's Drive org has a custom recordings path | Note the actual path; WF-11 design assumes `/Meet Recordings/` but can be parameterized |
| Artifacts appear after > 1 hour | Normal for larger meetings | Not an issue for 5-min test; watch for if 5-min tests consistently take >30 min |

## Acceptance

All three Drive artifacts present + Meet API returns the conference record. Archive one screenshot of the Drive folder showing all three files.

---

# Prereq 3: Legal Review — Consent + Privacy Policy + DSAR Intake

**Time**: 1–2 weeks (longest-pole item — START DAY 1)
**Who**: joshdelos@ + outside counsel
**Reference gaps**: N6 (privilege carve-out) + N7 (consent framework) in the source plan

## 3a. Draft Consent Disclosure Language

**Template for WF-12 to inject into `event.description` on FUTURE events with external attendees** (counsel will refine):

```
This meeting may be recorded, transcribed, and summarized using AI-assisted
systems (Google Meet auto-recording, Google Gemini for Workspace). Recordings
and AI-generated summaries may be processed by ChiefAIOfficer.com's internal
AI intelligence system for business operations (customer success monitoring,
deal progression, meeting summaries). Content is not shared externally.

External participants who do not consent may opt out by notifying
privacy@chiefaiofficer.com before the meeting; upon opt-out, the meeting's
artifacts will be excluded or deleted from AI processing.

For data subject requests (access, rectification, deletion), contact
privacy@chiefaiofficer.com.

Last updated: YYYY-MM-DD
```

**Placement strategy** (per N3 gap resolution in source plan):

- **Primary**: Injected by WF-12 into `event.description` on FUTURE events only; PATCH uses `sendUpdates=none` so attendees are NOT re-emailed
- **Secondary**: Standing clause in GHL scheduling form footer (booking-time disclosure)
- **Tertiary**: Link to full privacy policy in every Calendar invite footer

**Never retroactive**: past events are not edited. This is a policy decision — retroactive consent injection would both spam attendees and be ethically questionable (consent after the fact is not consent).

## 3b. Privacy Policy Additions

Send these drafts to counsel for review + inclusion in the public privacy policy at `chiefaiofficer.com/privacy`.

### Addition 1 — AI processing disclosure

```
We use AI-assisted tools (Google Gemini for Workspace, OpenAI) to
summarize, index, and query meeting content, Slack messages, CRM records,
and internal documents. These tools process data for internal business
operations only. No AI-processed content is shared with third parties or
used to train external models.
```

### Addition 2 — Retention terms

```
Meeting recordings are retained for 180 days (archived to cold storage
after 90 days). AI-generated embeddings in our internal intelligence
system are retained for the duration of the business relationship with
the client. Query audit logs are retained for 90 days in BigQuery. Upon
account closure or data subject erasure request, all artifacts are
deleted within 30 days.
```

### Addition 3 — Data subject rights (expanded)

Explicitly enumerate:
- Right to access
- Right to rectification
- Right to erasure ("right to be forgotten")
- Right to restrict processing
- Right to data portability

Reference the DSAR intake (3c).

### Addition 4 — Legal basis (GDPR Article 6)

- **Current clients**: Article 6(1)(b) — contract performance
- **External attendees on prospect calls**: Article 6(1)(a) — explicit consent via the 3a disclosure
- **Internal employee meetings**: Article 6(1)(f) — legitimate interests (balanced against Prereq 4 privilege carve-out)

### Addition 5 — Cross-border transfer

If EU/UK data subjects are common, document the transfer mechanism:
- Standard Contractual Clauses (SCCs), OR
- Adequacy decision reliance, OR
- Other mechanism per counsel's advice

**Counsel must confirm** the appropriate mechanism for ChiefAIOfficer.com's specific EU/UK exposure.

## 3c. DSAR Intake Endpoint

**Recommendation: Option A** (simplest for current scale).

### Option A (recommended): Dedicated email

1. Create alias `privacy@chiefaiofficer.com` → routes to joshdelos@ (or a designated privacy lead)
2. Document SLA in the privacy policy: **30 days** (per GDPR Article 12)
3. Human-driven process:
   1. Requester emails `privacy@chiefaiofficer.com` with subject `DSAR Request - [type]` where type is `access` / `deletion` / `rectification` / etc.
   2. Privacy lead acknowledges receipt within **3 business days**
   3. Lead runs query against BigQuery `query_audit` table + Pinecone `participant_emails[]` `$in` filter (per M2 metadata contract) to locate all records
   4. For erasure: lead deletes from Pinecone (`participant_emails` filter), deletes from BigQuery audit tables, marks any record in `caio-pending-review` for purge
   5. Lead replies with confirmation + evidence of deletion within 30 days total

### Option B: Web form

`chiefaiofficer.com/privacy/dsar` routing to Notion inbox or Linear ticket. Premature for current scale but revisit at 100+ external contacts.

### Option C: Automated API

Premature. Revisit at 500+ external contacts.

## 3d. Outside Counsel Sign-off

1. Identify engagement counsel (use existing CAIO business counsel)
2. Send package:
   - 3a consent text
   - 3b policy additions (5 items)
   - 3c DSAR process
3. Budget: 1–2 billable hours for review + 1 round of edits
4. Counsel signs off via signed email, counsel memo, or engagement letter addendum
5. Archive signed sign-off at secure location (e.g., `Drive: /Legal Records/Privacy Policy v2 Sign-off YYYY-MM-DD.pdf`)
6. Publish updated privacy policy at `chiefaiofficer.com/privacy` with new version date
7. Verify the public URL returns the new policy (simple cache-busted fetch from incognito)

## Acceptance

- [ ] Privacy policy v2 published at public URL with new version date
- [ ] `privacy@chiefaiofficer.com` email alias exists, tested (receive test email from external address, confirm delivery to joshdelos@)
- [ ] Counsel sign-off archived
- [ ] Internal record of all decisions made (which sections of consent text counsel modified; which optional clauses were declined; what SCCs decision was made)

## Troubleshooting

| Symptom | Resolution |
|---------|-----------|
| Counsel takes > 2 weeks | Schedule a 30-min call to walk through; written review is slow, verbal is fast |
| Counsel pushes back on "auto-ingestion of recordings" as high-risk | Offer the carve-out policy (Prereq 4) and the `caio-pending-review` quarantine as mitigations |
| EU clients concerned about US processing | Counsel may recommend a separate EU instance or data residency controls; this is a significant architectural conversation |
| External attendees opt out via email | Process: mark their email in a `opted_out_emails` list; WF-11 must check this list and skip any event with ≥1 opted-out attendee; update Prereq 4 config to include this list |

---

# Prereq 4: Privilege Carve-Out Policy

**Time**: 1 week active + sign-off
**Who**: joshdelos@ (+ HR/legal counterpart if applicable)
**Integrates with**: Step 13 WF-12 refactor (reads this config)

## 4a. Enumerate Privileged Accounts/Groups

Meetings involving these accounts must be exempt from auto-recording (`sb_recording_exempt: true`). Fail-closed by default.

| Category | Pattern | Rationale |
|----------|---------|-----------|
| Legal | `legal@chiefaiofficer.com`, `*@[counsel-firm-domain]`, named attorney emails | Attorney-client privilege waiver if recorded |
| HR | `hr@chiefaiofficer.com`, `people@chiefaiofficer.com`, named HR rep emails | HR discovery exposure, employee privacy |
| Compliance | `compliance@` (if exists) | Regulatory privilege |
| Executive 1-on-1s (optional) | CEO-direct-report pairs identified by calendar title pattern | Sensitive personnel context; org-choice |
| Opted-out external attendees | Emails from 3c opt-out list | Respects individual consent revocation |

**joshdelos@ action**:
1. List every specific account/domain in the config from 4d
2. If no such accounts yet exist (small company), document that fact — current rule set is title-pattern-only
3. Schedule a quarterly review cadence in a recurring calendar event

## 4b. Pattern-Matching Rules

WF-12's Node 8 (to be built in Step 13) evaluates each event. An event is PRIVILEGED if ANY of:

1. **Attendee match**: any attendee email matches the allowlist from 4a (exact match OR wildcard domain)
2. **Title regex**:
   ```
   /1:?1|1on1|performance review|attorney.client|privileged|confidential (HR|legal)|exit interview|disciplinary/i
   ```
3. **Privileged calendar**: event is on a calendar explicitly marked privileged (e.g., `hr-calendar@chiefaiofficer.com`)
4. **External-counsel domain**: any attendee's email domain is in the external-counsel allowlist from 4a

WF-11 checks `sb_recording_exempt` before ingestion and SKIPS any event with this tag — no recording is discovered, no Pinecone write attempted, no Drive access.

## 4c. Policy Memo

**Location**: Drive `/Policies/Privilege Carve-Out/privilege-carve-out-policy-v1.pdf` (NOT in repo — signed PDF stored securely)

**Contents** (1-2 pages):

1. **Scope**: what the policy covers (auto-recording + AI processing of meeting artifacts)
2. **Exempted accounts**: cite `config/privilege_carve_out.json`
3. **Event-matching rules**: cite 4b
4. **Enforcement**: WF-12 tags → WF-11 skips
5. **Audit trail**: BigQuery `conference_ledger` logs exempted events (event ID, timestamp, reason triggered) for compliance review
6. **Override procedure**: if a non-privileged meeting is miscategorized, joshdelos@ manually clears `sb_recording_exempt` in `extendedProperties` via a short script
7. **Review cadence**: quarterly re-review of allowlists + regex patterns
8. **Sign-off**: joshdelos@ + HR/legal counterpart if applicable

## 4d. Config File

**Create**: `config/privilege_carve_out.json` in the repo with this structure:

```json
{
  "_description": "Privilege carve-out rules for auto-recording. WF-12 evaluates events against these and sets sb_recording_exempt=true. WF-11 skips any event with that tag.",
  "_updated": "YYYY-MM-DD",
  "_policy_memo": "See /Policies/Privilege Carve-Out/ in company Drive for full signed policy",
  "_review_cadence": "Quarterly — next review YYYY-MM-DD",
  "exempt_attendees": [
    "legal@chiefaiofficer.com",
    "hr@chiefaiofficer.com"
  ],
  "exempt_attendee_domains": [
    "counsel-firm-name.com"
  ],
  "exempt_title_regex": "/1:?1|1on1|performance review|attorney.client|privileged|confidential (HR|legal)|exit interview|disciplinary/i",
  "exempt_calendars": [],
  "opted_out_emails": [],
  "fail_closed": true,
  "fail_closed_description": "If WF-12 cannot evaluate an event for any reason (network error, config parse failure, missing field), default to exempt=true to avoid accidental recording of potentially privileged content."
}
```

**Populate**:
- `exempt_attendees`: from 4a — list every specific privileged email
- `exempt_attendee_domains`: from 4a — any outside counsel firm domains (use bare domain, e.g., `counsel-firm-name.com` matches `*@counsel-firm-name.com`)
- `exempt_calendars`: calendar IDs of any explicitly-privileged calendars
- `opted_out_emails`: starts empty; populated over time as external attendees opt out via 3c

## Acceptance

- [ ] `config/privilege_carve_out.json` committed to the `implement/business-plus-steps-6-12` branch (or merged to main)
- [ ] Policy memo PDF signed and stored in Drive `/Policies/Privilege Carve-Out/`
- [ ] Quarterly review event on joshdelos@'s calendar
- [ ] (If applicable) HR/legal counterpart review + sign-off recorded

## Troubleshooting

| Symptom | Resolution |
|---------|-----------|
| No `legal@` or `hr@` group emails exist in the domain | Fine; leave `exempt_attendees` empty. Rely on title regex + opted-out email list. Add groups only when the domain grows to that scale. |
| False positives — normal 1-on-1 meeting skipped | Add the specific meeting's `eventId` to a `forced_record_override` list (future enhancement); or add a specific email override |
| False negatives — privileged meeting got recorded | Add to `forced_skip_override` list; manually delete the Pinecone records using DSAR process; update rules to catch similar events going forward |

---

# Integration with Remaining Plan Steps

Once all 4 prerequisites are checked above:

1. **Unlocks Step 18**: Provision initial Workspace Events API subscription (Claude via GCP)
2. **Unlocks Step 19**: WF-11 rebuild — the highest-risk item, now fully unblocked with consent framework + privilege carve-out + initial subscription in place
3. **Reads into Step 13**: WF-12 refactor consumes `config/privilege_carve_out.json` to implement Node 8 exempt-matching logic + consent injection on future events

Notify Claude that prerequisites are complete via: `Prereqs 1-4 done, proceed with Step 13+ of the Business Plus plan.`

---

# Appendix: Quick Reference — Who Does What

| Action | Owner | Tool |
|--------|-------|------|
| Admin Console toggles | joshdelos@ | admin.google.com |
| Test meeting + artifact verification | joshdelos@ | Calendar + Drive |
| Consent text drafting | joshdelos@ (initial draft) + counsel (refinement) | Doc |
| Privacy policy updates | counsel + joshdelos@ (publish) | chiefaiofficer.com CMS |
| DSAR email alias creation | joshdelos@ | admin.google.com → Apps → Gmail → Routing |
| Privilege carve-out enumeration | joshdelos@ (+ HR/legal counterpart) | Internal memo + JSON config |
| `config/privilege_carve_out.json` commit | Claude (after joshdelos@ provides data) | via n8n MCP / git |
| Quarterly carve-out review | joshdelos@ | Calendar recurring event |
| DSAR request handling (ongoing) | joshdelos@ (privacy lead) | Email + BigQuery + Pinecone |

---

*Runbook version 1.0 — 2026-04-14. Update the `_updated` field in the config and the `Last updated` in the consent text any time this runbook changes materially.*
