# Single Brain — Call Storage & Access Control Overview

**For**: Head of Operations
**Date**: 2026-04-15
**Prepared by**: Josh Delos Santos (joshdelos@chiefaiofficer.com)
**Status**: Pre-activation review — WF-11 (Meet Recording Sync) ready to go live

> See [`SingleBrain_Admin_Data_Handling_Guide.md`](SingleBrain_Admin_Data_Handling_Guide.md) for the end-to-end admin overview (ingestion, documentation, processing, organization, routing, and safety posture). This doc remains the drill-down on call storage and access tiers.

---

## Executive Summary

The Single Brain AI system creates a **searchable index of meeting metadata** (who met whom, when, which client). It does NOT make recording content, transcripts, or Gemini Notes accessible to AI agents. Every meeting entry is reviewed and approved by the Project Manager before any AI agent can see it. Legal and HR meetings are completely excluded from the system.

---

## Where Recording Files Are Stored

All recordings are centralized under one Google account per the SOP:

```
teams@chiefaiofficer.com's Google Drive
  Meet Recordings/
    [Client Name]/          e.g., Frazer/, DEB/, Hub/
      Recording.mp4
      Notes by Gemini
    Unmatched/              Meetings with no CRM contact match
```

| Department | Where Recordings Land | Who Has Access |
|-----------|----------------------|----------------|
| Client Fulfillment | `Meet Recordings / [Client Name] /` | teams@ Drive access holders only |
| Sales | `Meet Recordings / [Client Name] /` | teams@ Drive access holders only |
| Internal / Community | `Meet Recordings / Unmatched /` | teams@ Drive access holders only |
| Legal / HR (privileged) | **Not stored by the system** — excluded entirely | Original organizer only |

**Recommendation**: Restrict teams@ Drive sharing to Project Manager + leadership only. Individual team members should access recordings through the PM, not by browsing the Drive directly.

---

## What AI Agents Can and Cannot See

| Data | Accessible to AI? | Notes |
|------|-------------------|-------|
| Meeting title (e.g., "Frazer \| AI Council Weekly") | Yes, after PM approves | Metadata only |
| Meeting date and time | Yes, after PM approves | Metadata only |
| Participant email addresses | Yes, after PM approves | Used for CRM matching |
| Organizer email | Yes, after PM approves | Metadata only |
| Client name (if CRM match) | Yes, after PM approves | From GHL contact lookup |
| Sensitivity level | Yes | Controls which agents can query |
| Department (sales / fulfillment / operations) | Yes | Enables department-level filtering |
| **Recording video/audio content** | **Never** | Stays in Google Drive only |
| **Transcript text** | **Never** | Not ingested by the system |
| **Gemini Notes content** | **Never** | Not ingested by the system |
| **What was discussed in the meeting** | **Never** | Only metadata — not content |

---

## The PM Review Gate

Every meeting recording goes through a mandatory review process before AI agents can access its metadata:

```
Meeting recorded
  |
  v
WF-11 ingests metadata to QUARANTINE (caio-pending-review)
  No AI agent can see it here — fully isolated
  |
  v
Slack DM sent to Project Manager with:
  - Meeting title, date, attendees, sensitivity
  - "Promote" button    "Reject" button
  |
  v
PM reviews and decides:
  Promote --> metadata moves to PRODUCTION (AI agents can query)
  Reject  --> metadata deleted, never queryable
```

There is no automatic promotion. Every meeting requires explicit PM approval.

---

## Access Tiers (Who Sees What After PM Approves)

| Access Level | What They Can Query | Who Has This Level |
|-------------|--------------------|--------------------|
| Public | General client info only | Basic agents |
| Internal | Most meeting metadata (fulfillment + sales + internal) | Operational agents (Intake, Handoff, Assignment, Monitor, etc.) |
| Restricted | Sensitive meetings (exceptions, escalations) | Director-level agents only |
| Executive | Cross-portfolio intelligence | CEO + World Agent only |

---

## Department Segregation

Each meeting record carries an `owning_department` tag:

| Meeting Type | Department Tag | Sensitivity | Meaning |
|-------------|---------------|-------------|---------|
| Client Fulfillment calls | `fulfillment` | `internal` | PM-managed client delivery meetings |
| Sales calls | `sales` | `internal` | Sales-managed prospect/client calls |
| Internal meetings | `operations` | `internal` | Team operational meetings |
| Exception / sensitive | `operations` | `restricted` | Director-level access only |
| Legal / HR 1-on-1s | **Excluded entirely** | N/A | Never enters the system |

The department tag enables future filtering so that sales-specific agents only see sales meetings and fulfillment-specific agents only see fulfillment meetings. This filtering is ready to implement when the query interface is updated.

---

## What Is Excluded (Never Processed)

The following meetings are **automatically skipped** by the system:

1. **Legal/HR privileged meetings** — any meeting tagged `sb_recording_exempt` by WF-12 (matches patterns: 1-on-1s with legal@/hr@, performance reviews, attorney-client, disciplinary, exit interviews)
2. **Pre-April 20, 2026 meetings** — all meetings before the Business Plus cutoff date are permanently excluded
3. **Meetings without recordings** — if no video/mp4 attachment exists, the meeting is skipped
4. **External organizer meetings** — meetings organized by someone outside @chiefaiofficer.com are skipped (recording is in their external Drive, inaccessible)

---

## SOP Alignment

This system is designed to comply with the SOP "Scheduling Client Calls Using Google Meet and Gemini Notes" (v1.0, Owner: Ramona Kokenberger):

| SOP Requirement | How It's Met |
|----------------|-------------|
| All calls via teams@ (Section 3) | System reads teams@'s calendar exclusively |
| PM reviews before sharing (Section 4.5) | Mandatory quarantine + PM Promote/Reject via Slack |
| Raw transcripts internal only (Section 9) | Transcripts are NOT ingested — stays in Drive only |
| Full recordings internal only (Section 9) | Recordings are NOT queryable — stays in Drive only |
| Unreviewed notes never shared (Section 9) | Gemini Notes NOT ingested until future build (WF-13) |
| Naming convention (Section 4.2) | Meeting titles flow through as-is from calendar |
| Co-host requirements (Section 4.3) | Enforced by SOP process, not by the AI system |

---

## Key Reassurance for the Team

1. **AI agents see meeting TITLES and PARTICIPANTS — not what was discussed.** The actual conversation content (recording, transcript, notes) never enters the AI-queryable system.

2. **Every meeting must be approved by the PM** before any agent can see it. There is no automatic approval.

3. **Legal and HR meetings are completely invisible** to the system. They are filtered out before any processing occurs.

4. **Department tags enable future access segregation.** Sales agents can be restricted to sales meetings only, fulfillment agents to fulfillment meetings only.

5. **The recording files stay in Google Drive.** The AI system creates an index — it does not store or redistribute the actual recordings.

---

*Single Brain Call Storage & Access Control Overview v1.0 — 2026-04-15. For questions, contact Josh Delos Santos.*
