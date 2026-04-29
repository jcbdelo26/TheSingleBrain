# Single Brain — Admin Data-Handling Guide

**Audience**: Ramona Kokenberger (Head of Operations), Patricia (Project Manager), ChiefAiOfficer admin/ops staff
**Use**: Internal alignment on how client data flows through Single Brain and how it's handled safely
**Not for external sharing**: this doc names internal channels, stakeholders, and pending counsel items. A client-facing trust artifact would require a separate draft with counsel sign-off on compliance language.
**Companion docs**: [`SingleBrain_Call_Storage_Access_Overview.md`](SingleBrain_Call_Storage_Access_Overview.md) (deep dive on storage + access tiers) · [`SingleBrain_NonTechnical_Setup_Guide.md`](SingleBrain_NonTechnical_Setup_Guide.md) (activation checklist + legal glossary)
**Version**: v1.0 · **Date**: 2026-04-21

---

## 1. Current Status (2026-04-21) — removable callout

> **⚠ Phase B Monitoring Window Active (April 20 → April 24 EOD)**
>
> Single Brain is live in production but still inside its post-launch sign-off window. Everything in this guide describes the steady-state design; a few in-flight items worth knowing before sign-off:
>
> - **Alert-dedup hotfix shipped 2026-04-21**: recurring external-org meetings (like a weekly client-org sync) now trigger a Slack alert once, not on every 30-minute poll. Empirically verified on live data. [SOP Deviation #2](SingleBrain_SOP_Deviations.md)
> - **Matched-path routing temporarily paused**: while engineering diagnoses a Drive permission issue, matched client meetings still get copied + audited but do not get promoted to production. No data is lost; PMs will see Slack notifications resume once the fix ships. [SOP Deviation #3](SingleBrain_SOP_Deviations.md)
> - **Counsel sign-offs pending**: consent disclosure text, CCPA-specific language, and cross-border transfer stance (Google/OpenAI/Pinecone are US-hosted) are all awaiting external counsel review. See §7.2 — do not claim full CalECPA/GDPR/CCPA compliance externally until these land.
>
> *Remove or update this callout once April 24 sign-off completes and Phase C ships (target: week of 2026-04-27).*

---

## 2. Two-Minute Executive Summary

Single Brain is a searchable index of **meeting metadata** — who met whom, when, which client — that AI agents can query to answer questions like "when did we last review the Frazer engagement?" The actual meeting content (video, audio, transcripts, Gemini Notes) **never enters the AI-queryable system**. Recordings stay in Google Drive behind normal access controls.

Every meeting recording is routed through a mandatory Project Manager review gate. Nothing an AI can query exists until Patricia (or whoever is reviewing) clicks **Promote** on a Slack message and chooses a sensitivity category. This is intentional: classification is a human judgment, and the system is designed to fail safe — a meeting that never gets reviewed never becomes queryable, even if everything else upstream went right.

**What Single Brain does**: indexes metadata (titles, attendees, dates, client match, sensitivity) after PM approval.
**What Single Brain does not**: make recording video/audio, transcripts, or Gemini Notes readable by AI.
**What Single Brain requires**: a human Promote or Reject click for every meeting — no auto-promotion.

**The organizing frame for this guide**: five things happen to every meeting in order — **discovered → documented → processed → organized → routed**. §3 tells the end-to-end story; §4 walks through each function; §5 covers the three paths data can take; §6 is who does what; §7 covers safety.

---

## 3. The End-to-End Story (Plain English)

Here is what happens to a typical client meeting, start to finish, without any n8n / BigQuery / Pinecone jargon.

1. **A meeting happens.** An internal ChiefAiOfficer team member schedules a Google Meet with a client. Business Plus auto-recording policy is on, so Google records the meeting automatically and drops the recording into the *organizer's* Google Drive.

2. **The Calendar Watcher preps.** Every 3 minutes, a small workflow checks upcoming calendar events. On each qualifying event, it (a) adds a standardized recording-disclosure note to the event description (never retroactive — only for future events), and (b) tags meetings matching exempt title patterns (attorney-client, disciplinary, exit interviews, etc.) so they are never ingested. Attendee-email and domain-based exemption requires `config/privilege_carve_out.json` to be populated — currently an empty template; see §7.2.

3. **The Recording Sync polls.** Every 30 minutes, a second workflow checks whether any recent meetings have recordings that are ready. For each eligible meeting, it acts as the meeting organizer (using Google's domain-wide delegation) to copy the recording into a central landing folder at `teams@chiefaiofficer.com` → `/Meet Recordings/[Client Name]/` (or `/Unmatched/` if the CRM doesn't recognize the organizer's email).

4. **The system documents.** Every state change is written as a row to the BigQuery audit trail (`conference_ledger`). One row per status transition: *discovered*, then *recording_fetched*, then *drive_copied*, then *ghl_matched* (if CRM found a client), then *embedded* (metadata prepared for indexing), then *promoted* (after the PM clicks). Exempt meetings get a single row with an `exempt` status and a reason code. This ledger is the compliance record — GDPR Article 30 covered, DSAR cascade-delete supported.

5. **The PM reviews.** Within 5–30 minutes of the meeting ending, Patricia receives a Slack notification in `#single-brain-ops-alerts` with the meeting title, attendees, sensitivity hint, and two buttons: **Promote** and **Reject**. Until she clicks, the metadata sits in a *quarantine* namespace where no AI agent can see it.

6. **Classify-then-promote.** When Patricia clicks Promote, she gets a second prompt with three choices: **Client · Internal · Restricted**. Her choice provides the sensitivity tag the system couldn't confidently infer on its own. On her selection, the record moves from quarantine to production, gets tagged with the chosen sensitivity, and becomes queryable by the appropriate agents. A Slack confirmation flashes back to her.

7. **If she clicks Reject** — the record is deleted from quarantine and never seen again.
8. **If she never clicks anything** — the record stays in quarantine indefinitely. No AI ever sees it. This is the fail-safe.

```
Meeting ends in Google Meet
  |
  v
Business Plus auto-record -> organizer's Drive
  |
  v
Calendar Watcher (every 3 min) -- tags exempt meetings + adds disclosure note
  |
  v
Recording Sync (every 30 min) -- copies recording to teams@'s Meet Recordings/[Client]/
  |                                 + writes audit rows at each step
  |                                 + matches organizer to CRM (if match)
  v
QUARANTINE (caio-pending-review) -- no AI agent can see anything here
  |
  v
Slack DM to Patricia in #single-brain-ops-alerts
  with Promote / Reject buttons
  |
  v
Promote -> classify Client/Internal/Restricted -> PRODUCTION (AI can query metadata)
Reject  -> deleted
No click -> stays in quarantine forever (fail-safe)
```

---

## 4. The Four Functions

### 4.1 Data Ingestion — How meetings enter the system

- **What gets in**: meetings that (a) occurred after 2026-04-20 (the Business Plus auto-record cutoff), (b) have an organizer inside `@chiefaiofficer.com`, (c) have an actual recording file, and (d) are not tagged as legally exempt by the Calendar Watcher.
- **What the system takes from Google**: meeting metadata (title, date, attendees, organizer, calendar event ID, conference ID) plus a *pointer* to the recording file. The recording file itself is copied inside the company's own Drive; its content is never read or transcribed by Single Brain.
- **What gets skipped automatically**:
  - Meetings matching exempt title patterns — attorney-client, disciplinary, exit interviews, etc. (Calendar Watcher tags them `sb_recording_exempt`). **Attendee-email and attendee-domain exemption requires `config/privilege_carve_out.json` to be populated** — the attendee/domain lists are currently empty templates (see §7.2).
  - Meetings organized by someone outside the company (no Drive access to external orgs; also no consent path)
  - Pre-2026-04-20 meetings (no consent existed for those; policy decision)
  - Meetings without a recording file (nothing to ingest)

### 4.2 Data Documentation — The audit trail

Every meaningful event in a meeting's lifecycle is written as a row to BigQuery's `conference_ledger` table. The states a row can carry:

| State | Meaning |
|---|---|
| `discovered` | Recording Sync detected an eligible meeting |
| `recording_fetched` | Recording file pointer pulled from Google |
| `drive_copied` | Recording file copied into teams@'s Drive |
| `ghl_matched` | Organizer email matched a client in the CRM |
| `embedded` | Metadata prepared for the searchable index |
| `promoted` | PM clicked Promote; record is now AI-queryable |
| `exempt` | Meeting skipped (with reason: `external_org` or `legal_carve_out`) |

Each row captures meeting ID, timestamps, status, client match, sensitivity, participant emails, and exempt reason (if applicable). **Retention: 90 days** (partition-level expiry). This ledger is the system of record for "what happened to a meeting, when." It enables GDPR Article 30 compliance, DSAR cascade deletion, and straightforward audit queries like *"how many meetings did we classify as Restricted last month?"*

Write-failure isolation: the audit writes use a fail-open pattern (`onError: continueErrorOutput`). If a BQ write fails, the main workflow does not crash; the failure is logged separately. Audit completeness is a strong guarantee (every discovered meeting gets at least one row) but not an absolute one under BQ outages.

### 4.3 Data Processing — The classify-then-promote pattern

The core human-in-the-loop. After the Recording Sync places a meeting into quarantine, Patricia gets a Slack notification with **Promote** and **Reject** buttons. Clicking Promote opens a second prompt with three sensitivity categories:

- **Client** — the meeting is about a specific paying client; default ops-agent visibility
- **Internal** — a team meeting, not tied to a specific client; default ops-agent visibility with no client routing
- **Restricted** — sensitive subject (escalation, performance, strategic risk); director-level visibility only

Patricia's pick becomes the record's `sensitivity` tag, and the record is promoted to production in one atomic step. Why it's done this way: the system cannot reliably auto-classify sensitivity from meeting metadata alone (a routine "Frazer weekly sync" vs. a "Frazer escalation" read the same in the calendar). The human-in-the-loop gives Patricia the context — she actually saw the meeting — and the fail-safe guarantees that if she doesn't click, the meeting stays invisible. No auto-promote. No manager override. No scheduled sweep. The only path to AI visibility is a PM click.

### 4.4 Data Organization & Routing — Where artifacts live

Meeting data lives across four surfaces. Each has its own access model, retention, and purpose:

| Surface | What lives here | Who can see | How long it stays |
|---|---|---|---|
| **Google Drive (teams@)** | Recording files (mp4) + Gemini Notes + auto-transcripts | teams@ mailbox access holders + anyone teams@ explicitly shared with (PM + leadership only per SOP) | 180 days, then auto-deleted |
| **BigQuery (`conference_ledger`)** | Audit rows (metadata + state transitions, no file content) | Service account + Josh (read-only) for queries | 90 days (partition expiry) |
| **Pinecone — `caio-pending-review`** | Quarantine: metadata of meetings awaiting PM review | Engineering/debug only; no AI agent can query this namespace | Indefinite until Promote (moves it) or Reject (deletes it) |
| **Pinecone — `caio-engagements`** | Production: metadata of Promoted meetings | AI agents at their clearance tier (see §8 Glossary) | Duration of business relationship |
| **Slack `#single-brain-ops-alerts`** | PM review DMs + ops-visible alerts (exempt, errors) | Channel members (Patricia, Ramona, ops) | Slack retention default |

There are **two Google Drive surfaces** the organization uses, and it's worth distinguishing them so that governance conversations don't cross wires:

- **Surface A — CAIO Shared Drive** (the one everyone knows as "the shared drive"). Holds operational documents, client artifacts, compliance files. Managed by Ramona (Manager role) + teams@ (Manager role). **Not ingested by Single Brain today.**
- **Surface B — teams@ personal Drive** (`/Meet Recordings/`). Holds meeting recordings after the Recording Sync copies them. Managed via the teams@ mailbox. **This is the one Single Brain writes to.**

See [`memoized-herding-fern.md`](../reports/memoized-herding-fern.md) for the full Drive governance plan.

---

## 5. The Three Paths Data Can Take

Every meeting follows exactly one of these paths. Admins seeing data in any of the surfaces above can usually identify the path from the audit row:

| Path | Trigger | Copy recorded to teams@ Drive? | AI visibility | What admin/PM does | Audit rows written |
|---|---|---|---|---|---|
| **Matched** | Organizer matches a known CRM client | Yes, to `/Meet Recordings/[Client Name]/` | Only after PM clicks Promote | Patricia: Promote + classify | 5–6 rows (discovered, recording_fetched, drive_copied, ghl_matched, embedded, promoted) |
| **Unmatched** | Organizer in domain but no CRM match | Yes, to `/Meet Recordings/Unmatched/` | Only after PM clicks Promote | Patricia: Promote + classify (or Reject) | 4–5 rows (no `ghl_matched`) |
| **Exempt — external org** | Organizer outside `@chiefaiofficer.com` | No — stays in their Drive, inaccessible to us | Never | Ops alerted once; dedup suppresses re-polls of the same recurring meeting | 1 row (`exempt`, reason: `external_org`) |
| **Exempt — legal/HR** | Calendar Watcher tagged `sb_recording_exempt` | No — not copied | Never | No action required | 1 row (`exempt`, reason: `legal_carve_out`) |

**Key safety property**: every path writes at least one audit row. There is no "silent drop." If a client ever asks whether their meeting was processed, the answer is always "yes, and here's the row with the state it ended up in."

**Disclosure note on external-org meetings**: the Slack alert fired for external-org exempt meetings surfaces the organizer's email, meeting title, and the exempt reason to `#single-brain-ops-alerts` *before* any PM review. Per [SOP Deviation #1](SingleBrain_SOP_Deviations.md), that channel's membership is broader than just the PM group — it includes ops and engineering. This is a documented operational trade-off (operational visibility vs. pre-PM-review metadata confidentiality). Admins should be aware of this when discussing external-org data handling with clients or attendees.

---

## 6. Stakeholder Touchpoints

### 6.1 Patricia (Project Manager)

- **Daily interaction**: Slack DM in `#single-brain-ops-alerts` for every eligible meeting (typically 5–30 minutes after meeting ends). Click **Promote** or **Reject**. If Promote, pick Client / Internal / Restricted.
- **Backup**: optional ad-hoc BigQuery queries to audit her own decisions — "all meetings I promoted last week, grouped by sensitivity."
- **Time cost**: seconds per meeting. No mandatory off-Slack work.
- **What happens if Patricia is out**: nothing breaks. Meetings accumulate in quarantine; no AI sees them; no data is lost. Patricia (or a designated backup) processes the backlog when back online.

### 6.2 Ramona (Head of Operations)

- **Daily interaction**: watches `#single-brain-ops-alerts` for exempt alerts + error alerts (optional — not blocking).
- **Weekly/monthly**: reviews Drive access hygiene on teams@'s `/Meet Recordings/` folder + CAIO Shared Drive membership (per [`memoized-herding-fern.md`](../reports/memoized-herding-fern.md)).
- **Ongoing ownership**: populates and maintains the Privilege Carve-Out list (`config/privilege_carve_out.json`) — this is the list of attendee patterns / email domains / title keywords that mark a meeting as legally exempt. Template exists; population is her judgment call.
- **Compliance role**: point person for DSAR intake coordination and any client-facing questions about data handling (this guide + Call_Storage_Access_Overview are her reference materials).

### 6.3 Admin / Ops staff

- **Periodic**: compliance reporting via BigQuery queries (count of meetings processed, classification breakdown, exempt rates) for internal audit or external compliance requests.
- **On-call**: watch `#single-brain-ops-alerts` during business hours; escalate sustained error alerts to engineering.
- **Maintenance**: quarterly review of the Privilege Carve-Out list against org changes (new legal counsel, new HR rep, new regulated-activity subject matter).

---

## 7. Safety Posture

This section is the most important part of the guide and the one that should NOT be over-claimed in external conversations. Claims here are split into three categories: implemented (evidence-backed), pending (do not claim yet), and failure modes (known sharp edges).

### 7.1 What's Implemented (Evidence-Backed)

| Area | What's in place |
|---|---|
| **Impersonation model** | The pipeline operates under three separate identities depending on the job: acts as the super-admin for calendar discovery, as each meeting organizer for moving recordings (so the organizer retains ownership), and as itself (a service account) for Slack and BigQuery. No single identity has full access to everything. |
| **Consent disclosure (mechanism)** | The Calendar Watcher adds a standardized recording-disclosure note to every future calendar event it processes. Never applied retroactively. Attendees can opt out via `privacy@chiefaiofficer.com`. *Mechanism implemented; adequacy of wording for CalECPA all-party consent is pending counsel review — see §7.2.* |
| **External-org exemption** | The system cannot access Drives outside the company domain, and has no consent path to external organizers. External-org meetings are skipped at the ingestion stage, logged with an exempt audit row, and surface one Slack alert (deduplicated for recurring meetings). *See the disclosure note below §5 on the metadata visible in that alert.* |
| **Privilege carve-out mechanism (title-regex only, today)** | Title-regex exemption is active — the Calendar Watcher tags meetings matching patterns like attorney-client, disciplinary, and exit interviews with `sb_recording_exempt`, and the Recording Sync skips them before any file is touched. **Attendee-email and attendee-domain exemption lists are empty templates**; zero meetings are exempt on those bases until Ramona/Josh populate `config/privilege_carve_out.json` (see §7.2). |
| **PM review gate** | Unreviewed meetings sit in a quarantine namespace that is blocklisted at the config level for every AI agent. No agent clearance tier can read quarantine. There is no automatic promotion. |
| **Audit trail** | Every discovered meeting writes at least one BigQuery row. Audit writes use fail-open error handling so an audit failure does not crash the main flow. Retention is 90 days at the partition level. DSAR cascade-delete is technically supported via `participant_emails`; the identity-verification *procedure* for DSAR requestors is still TBD — see §7.2. |
| **Retention** | Recording copies in teams@'s Drive: 180 days, then auto-deleted (Drive-level enforcement). Audit rows: 90 days (BigQuery partition-level expiry). AI index records (Pinecone): duration of the business relationship *(manually enforced; no Pinecone-level TTL is configured)*. |
| **Slack authentication** | Button clicks from Slack are verified via HMAC-SHA256 signature with length-guarded comparison and a 5-minute replay window. A forged click is rejected before any downstream action fires. |
| **Data minimization (current phase)** | In the current phase, only meeting metadata enters the AI-queryable system. Video, audio, transcripts, and Gemini Notes stay in Drive and are not ingested into the AI index. A future workflow (WF-13) is planned to ingest Gemini Notes after a separate consent and minimization review — this row will require updating before WF-13 activates. |

### 7.2 What's Pending (Do Not Claim Yet)

| Pending item | Status |
|---|---|
| **Counsel sign-off on consent disclosure text** | Logic is sound; exact wording is under review with external counsel. Do not assert full CalECPA/GDPR Article 6 compliance externally until sign-off lands. |
| **CCPA-specific language** | Explicitly requested from counsel; not yet received. Right-to-know / right-to-delete / opt-out-of-sale language is in draft privacy policy but not yet approved. |
| **Cross-border transfer stance** | Google / OpenAI / Pinecone are US-hosted. If any EU data subjects are in scope (clients, prospects, attendees), GDPR Articles 44–50 apply. Counsel input pending. |
| **DSAR identity verification procedure** | The 30-day response SLA is documented. The *procedure* for verifying the identity of a DSAR requestor (portal? email confirmation? doc upload?) is not yet documented. |
| **Privilege carve-out list population** | The mechanism works. The *list itself* is an empty template (`config/privilege_carve_out.json`). Until Ramona or Josh populates it, zero meetings are exempt on the legal/HR basis alone — the only active exemption path is external-org. |
| **Matched-path routing fix** | See §1 Current Status. Matched client meetings are currently paused at the routing step pending a Drive permission diagnostic. No data loss; will be restored. |

### 7.3 Failure Modes Admins Should Know About

- **Drive orphan accumulation during the routing pause** (see §1): each matched meeting is copied into teams@'s Drive root on every 30-minute poll while routing is paused, producing duplicate files. Engineering will clean these up after the routing fix ships.
- **Alert fatigue**: the Slack dedup for recurring external-org meetings has a 60-day TTL. If an external meeting recurs weekly, the first occurrence alerts and the system stays quiet for 60 days; after that, it alerts once more. Behavior is intentional — not a bug.
- **BQ 90-day partition expiry**: DSAR requests arriving more than 90 days after a meeting will find no audit row. Counsel SLA is 30 days, so this window is comfortable, but it's worth knowing for long-tail legal inquiries.
- **Slack outage**: if Slack is down, PM notifications do not fire. Meetings accumulate in quarantine safely; the notifications flush when Slack recovers. No data is lost; there is no retry-loop.
- **If a PM accidentally clicks Reject on a valid meeting**: the metadata is deleted from quarantine, but the recording file itself stays in Drive (accidental rejection does not destroy the source). Engineering can re-queue the meeting if necessary.

---

## 8. Glossary

Extends the [legal + Google terms glossary in `SingleBrain_NonTechnical_Setup_Guide.md`](SingleBrain_NonTechnical_Setup_Guide.md) (lines 411–430) with Single Brain–specific vocabulary. Read that glossary for Admin Console / DSAR / GDPR / CalECPA / BIPA / DWD / Privilege carve-out / Pinecone / n8n / WF-XX.

| Term | Plain-English meaning |
|---|---|
| **Quarantine** (namespace `caio-pending-review`) | Where a meeting's metadata sits between ingestion and PM approval. No AI agent can read from quarantine. |
| **Production** (namespace `caio-engagements`) | Where metadata lives once the PM has clicked Promote. AI agents can query at their clearance tier. |
| **Promote / Reject** | The two buttons Patricia sees in Slack. Promote + sensitivity choice → metadata becomes AI-queryable. Reject → metadata deleted. |
| **Classify-then-promote** | The pattern of requiring the PM to pick a sensitivity (Client / Internal / Restricted) in the same click as promotion. Classification and promotion are one atomic action. |
| **Sensitivity tiers** | `public` / `internal` / `restricted` / `executive` / `world_agent`. Each tier controls which agents can read the record. See [`config/sensitivity_levels.md`](../config/sensitivity_levels.md). |
| **Matched / Unmatched / Exempt paths** | The three routes a meeting can take. Matched: known client. Unmatched: in-domain organizer, no client. Exempt: external organizer OR legal/HR tag. |
| **Audit trail** / `conference_ledger` | The BigQuery table that records every state change. One row per transition. 90-day retention. |
| **Two Drive surfaces** | Surface A = CAIO Shared Drive (ops docs; Ramona governs; not ingested). Surface B = teams@ personal Drive (recordings land here; what the Recording Sync writes to). |
| **PM review gate** | The mandatory human checkpoint between ingestion and AI visibility. No bypass. |
| **`owning_department` tag** | Sales / Fulfillment / Operations / Compliance — lets agents filter to their department. Currently captured per record but enforcement comes online with future query interface work. |
| **`sb_recording_exempt`** | The tag the Calendar Watcher adds to legal/HR/privileged meetings. Causes the Recording Sync to skip ingestion entirely. |
| **Impersonation** | The pipeline acting as a specific user (super-admin, organizer, or service account) for a specific job. Always scoped; no single identity has end-to-end access. |

---

## 9. Frequently Asked

**Does the team need to tag documents manually for sensitivity?**
No. Sensitivity is auto-assigned by the system at ingestion based on source + document type. Location drives classification — a SOW uploaded into a client Drive folder auto-tags `restricted`; the same SOW pasted into a Slack channel auto-tags `internal`. See [`provide-clarity-head-of-logical-mochi.md`](../reports/provide-clarity-head-of-logical-mochi.md) for the detailed Ramona reply.

**Can AI agents read what was said in a meeting?**
No. Only metadata — title, date, attendees, organizer, client match, sensitivity, department — is ever queryable. Video, audio, transcripts, and Gemini Notes stay in Google Drive. See [`Call_Storage_Access_Overview.md`](SingleBrain_Call_Storage_Access_Overview.md) §What AI Agents Can and Cannot See.

**What happens if Patricia is out for a week?**
Meetings pile up in quarantine. No AI agent sees any of them. When she's back, she processes the backlog via the same Slack buttons. There is no SLA-driven auto-approval. This is a feature, not a bug.

**What if the organizer is from another company?**
The external-org exempt path. The system skips the meeting (no access to their Drive, no consent path), writes one audit row with `exempt` + `external_org` reason, and sends one Slack alert to `#single-brain-ops-alerts`. The alert includes the organizer's email and meeting title — per [SOP Deviation #1](SingleBrain_SOP_Deviations.md), this pre-PM-review metadata is visible to the broader ops team as a deliberate trade-off. Recurring external meetings only alert once per 60 days thanks to the dedup hotfix.

**How long do recordings stay?**
180 days in teams@'s Drive, then auto-deleted. Audit rows in BigQuery: 90 days. AI index records in Pinecone: duration of the business relationship.

**A client filed a DSAR — where do I start?**
Intake channel: `privacy@chiefaiofficer.com`. The `conference_ledger` table supports participant-email lookups that cascade-delete from Pinecone and flag the Drive copies. Engineering runs the actual deletion; Ramona owns the client-facing response within the 30-day SLA. Identity verification procedure is still being finalized (see §7.2).

**Who changes the privilege carve-out list?**
Ramona or Josh. The list lives at `config/privilege_carve_out.json`. Adding a new entry (e.g., a new external attorney's email) takes effect on the next Calendar Watcher poll (within 3 minutes). No deploy needed.

**Can we retroactively process old meetings from before April 20?**
No, and this is a policy decision, not a technical limit. Pre-April-20 meetings never got the calendar-disclosure note, which means attendees never had the opportunity to opt out or receive the notice. This is the path we're treating as permanent — counsel has not formally opined on retroactive processing, but the absence of prior disclosure makes this the safer stance.

---

## 10. Cross-Links

- [`SingleBrain_Call_Storage_Access_Overview.md`](SingleBrain_Call_Storage_Access_Overview.md) — deep dive on storage, PM review gate, access tiers, department segregation, SOP alignment
- [`memoized-herding-fern.md`](../reports/memoized-herding-fern.md) — Drive governance plan (two-surface model, role realignment, Ramona's scope)
- [`SingleBrain_NonTechnical_Setup_Guide.md`](SingleBrain_NonTechnical_Setup_Guide.md) — activation checklist + legal/Google glossary (reuse the 19-term table here)
- [`SingleBrain_Handoff_2026_04_21.md`](SingleBrain_Handoff_2026_04_21.md) — current engineering state (updated per session; authoritative for today's system state)
- [`SingleBrain_SOP_Deviations.md`](SingleBrain_SOP_Deviations.md) — governance override register (read when the current-status callout references a deviation number)
- [`tranquil-chasing-marshmallow.md`](../reports/tranquil-chasing-marshmallow.md) — Patricia's Q&A on privilege carve-out, quarantine, PM buttons
- [`provide-clarity-head-of-logical-mochi.md`](../reports/provide-clarity-head-of-logical-mochi.md) — Ramona's team-tagging question reply (source + type auto-assigns; no team tagging needed)
- [`config/sensitivity_levels.md`](../config/sensitivity_levels.md) — canonical 5-tier sensitivity taxonomy + source-to-sensitivity mapping

---

*Admin Data-Handling Guide v1.0 — 2026-04-21. For questions or corrections, contact Josh. Next revision target: after Phase C ships (week of 2026-04-27), update §1 Current Status callout and move any §7.2 items that have cleared counsel review into §7.1.*
