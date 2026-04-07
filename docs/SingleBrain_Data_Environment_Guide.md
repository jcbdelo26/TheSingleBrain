# Single Brain — Data Environment Preparation Guide

**Project**: ChiefAIOfficer.com — Single Brain Intelligence Layer
**Audience**: Executives and team members at ChiefAIOfficer.com
**Purpose**: Operational preparation checklist for the data environment before testing begins
**Date**: April 2026

---

> This is not a developer guide. It is a preparation guide for the CAIO team.
> Before the first ingestion workflow fires in Week 2, your data across all 7 platforms
> must be in a state that allows the Single Brain to match records correctly.
> Every gap documented here translates directly to quarantined records, failed
> validation queries, and delayed build timelines.

---

## Section 1 — The Universal Key Rule

The GHL contact ID is the primary key across the entire Single Brain. It is the
identifier that links a client's records across every platform. Every matching
failure, quarantined record, and ingestion gap can be traced back to one root
cause: the GHL contact ID was missing, inconsistent, or not embedded in the
right place.

**The GHL contact ID must appear in exactly four places:**

| # | Platform | Where It Lives |
|---|----------|---------------|
| 1 | **GHL** | The contact record itself — source of truth |
| 2 | **ClickUp** | The `client_id` custom field on every task |
| 3 | **Google Drive** | The folder path: `/Clients/[GHL_ID]_[ClientName]/` |
| 4 | **Slack** | The channel name: `#client-[ghl_contact_id]` |

**Before checking anything else:** verify these four placements for every test client.
If any of them are missing, client matching will fail or degrade — records land in
the quarantine namespace, agents get incomplete context, and validation queries
return empty or wrong results.

---

## Section 2 — Test Client Selection Criteria

Select **3 real, active clients** for testing. Do not use test accounts or dummy data —
the cross-client validation query (Validation Query 4 at Week 5) requires real
engagement history to produce meaningful results.

| Criterion | Why It Matters |
|-----------|---------------|
| Has a GHL contact record with a complete deal | Primary key source — no GHL ID means no matching |
| Has at least 2 Fathom transcripts (1 sales call + 1 session) | Required for Validation Queries 1 and 3 |
| Has 5+ ClickUp tasks with `client_id` populated | Required for Validation Query 2 |
| Has a Drive folder following the naming convention | Required for document ingestion |
| Has been active for 30+ days (at least 1 client) | Required for Validation Query 4 (cross-client patterns) |
| Has a Slack client channel | Required for communication ingestion |

**Recommendation**: Select at least 2 clients with 30+ days of engagement history.
This enables the cross-client pattern query at Week 5 without deferring it to
Week 6-7.

---

## Section 3 — Platform-by-Platform Preparation

### Platform 1: GHL (CRM & Pipeline)

GHL is the source of truth for the primary key. Every other platform's matching
depends on the GHL contact record being complete.

| Field | Minimum | Optimal |
|-------|---------|---------|
| Contact record exists | ✅ Required | ✅ |
| GHL contact ID assigned | ✅ Required | ✅ |
| Client name + company | ✅ Required | Full company profile |
| Contact email | ✅ Required — used for Fathom + Calendar matching | ✅ |
| Deal stage | ✅ Required | Deal stage + deal notes + custom fields |
| Deal notes / interaction history | At least 1 note | 5+ notes covering key milestones |
| Tags / service tier | — | Populated for segmentation |

**How it matches**: Deterministic — GHL contact ID is read directly → `match_confidence=high`

**What breaks it**: If the contact ID is missing, GHL records cannot serve as the
primary key. The entire cross-platform matching system degrades.

---

### Platform 2: Fathom (Meeting Intelligence)

Fathom matching depends entirely on participant email addresses matching GHL contact
emails. This is the most common source of quarantined records.

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| Transcript exists for sales call | ✅ Required | ✅ |
| Transcript exists for at least 1 client session | ✅ Required | All sessions transcribed |
| Participant emails in transcript match GHL contact email | ✅ Required — matching depends on this | ✅ |
| Transcript is labeled/linked to the correct deal | Recommended | ✅ |

**How it matches**: Email lookup — participant email → GHL contact → `match_confidence=medium`

**What breaks it**: If the client's email in a Fathom transcript differs from their
GHL contact email (e.g., personal vs. work email, or an email alias), the transcript
routes to the quarantine namespace. Validation Query 1 ("What fears did [client]
express?") will return empty results.

**Action required**: Before Week 2, confirm that the client email in each Fathom
transcript exactly matches the email on the corresponding GHL contact record.
Watch for:
- Personal email used in Fathom vs. work email in GHL (or vice versa)
- Email aliases (e.g., `john@company.com` vs. `jsmith@company.com`)

---

### Platform 3: ClickUp (Task & Project)

ClickUp matching depends on a custom field being present and populated on every task.
This is the highest-effort platform to prepare because the custom field must be added
to templates and backfilled on existing tasks.

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| `client_id` custom field exists on all task templates | ✅ Required — must be added before Week 2 | ✅ |
| `client_id` populated on all active tasks for 3 test clients | ✅ Required — 100% population | ✅ |
| Tasks exist in Delivery, Escalation, and Strategy lists | At least 3 tasks per client | 5+ tasks per list per client |
| Task descriptions populated (not just task names) | Recommended | Full context in every task |
| Comments on at least some tasks | — | 2+ comments per task (enriches context quality) |

**How it matches**: Custom field — `client_id` value read directly → `match_confidence=high`

**What breaks it**: If `client_id` is empty on a task, that record routes to quarantine.
If the field doesn't exist on the task template at all, it cannot be populated.

**Action required** (before Week 2 Day 1):
1. Add `client_id` custom field to all ClickUp task list templates
2. Backfill the field on every active task for the 3 test clients
3. Verify: search ClickUp for tasks assigned to test clients where `client_id` is empty — the result should be zero

---

### Platform 4: Slack

Slack matching is the highest-accuracy platform when channels follow the naming
convention — and the highest failure rate when they don't.

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| `#client-[ghl_contact_id]` channel exists per test client | ✅ Required | ✅ |
| Channel has recent message history | At least 10 messages | 30+ messages with thread context |
| Messages are in threads, not all top-level | Recommended | Full thread context preserved |
| `#ops-alerts` channel exists | ✅ Required — agent error notifications | ✅ |
| `#new-client-handover` channel exists | ✅ Required — Intake Agent output | ✅ |
| `#caio-updates` channel exists | ✅ Required — CAIO session logs | ✅ |
| `#escalations` channel exists | ✅ Required — Monitor Agent flags | ✅ |
| `#portfolio-digest` channel exists | ✅ Required — Monday digest | ✅ |
| All 5 channel names stored in n8n environment variables | ✅ Required — never hardcoded in workflows | ✅ |

**How it matches**: Channel name — `#client-[id]` parsed directly → `match_confidence=high`

**What breaks it**: If a client channel is named `#acme-corp` instead of
`#client-[ghl_contact_id]`, the Single Brain cannot deterministically match it to
a GHL contact. It falls back to name parsing → `match_confidence=low` → quarantine.

**Action required** (before Week 2 Day 2):
1. Rename or create client channels to follow `#client-[ghl_contact_id]` for the 3
   test clients
2. Verify all 5 agent channels exist
3. Confirm channel names are stored in n8n environment variables — they must never
   be hardcoded in workflow nodes

---

### Platform 5: Google Drive

Drive matching is deterministic when folders follow the naming convention — folder
paths are parsed to extract the GHL ID embedded in the name.

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| Client folder at `/Clients/[GHL_ID]_[ClientName]/` | ✅ Required — folder name must contain GHL ID | ✅ |
| FORM-001 (Discovery form) in folder | ✅ Required | ✅ |
| FORM-002 (mapping to be confirmed in Week 1) | ⚠️ See note below | ✅ |
| FORM-003 (Strategic context / expressed fears) | ✅ Required — Validation Query 1 depends on it | ✅ |
| FORM-004 (Restricted content) | — | Present in folder |
| SOW | ✅ Required | Present in folder |
| Session notes (CAIO written after every session) | At least 1 present | All sessions documented in Drive |
| Drive folder applied before Week 2 | ✅ Required | ✅ |
| `/System/Prompts/` folder at root level | ✅ Required — created in Week 1 | ✅ |

**How it matches**: Folder path — GHL ID parsed from `/Clients/[GHL_ID]_[ClientName]/`
→ `match_confidence=high`

**What breaks it**: If a folder is named `/Clients/Acme Corp/` without the GHL ID
embedded in the name, matching cannot be deterministic. Records that cannot be
matched route to quarantine.

> **FORM-002 open item**: The record_type and sensitivity mapping for FORM-002 is not
> specified in the Build Specification. The likely mapping is `document / internal`,
> but this must be confirmed in the Week 1 decisions session before WF-05 is built.

**Action required** (before Week 2 Day 1):
1. Apply the naming convention to all 3 test client folders:
   `/Clients/[GHL_ID]_[ClientName]/`
2. Confirm the GHL ID in the folder name exactly matches the GHL contact ID
3. Locate where CAIO session notes are currently stored. If they are in personal
   notes, Slack, or any location outside Drive, this must be resolved before
   ingestion begins — the Single Brain cannot ingest what isn't in Drive
4. Create `/System/Prompts/` folder at the Drive root level

---

### Platform 6: HUB (Engagement Platform)

HUB is the engagement behavioral signal source. Its ingestion depends on API
availability — investigated in Week 3, not Week 1.

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| HUB API availability determined (Week 3 Day 4) | TBD — 4-hour investigation | API returns per-client activity data |
| If no API: CSV export ready for 3 test clients | ✅ Required as fallback | — |
| Data includes login frequency, video completion, project updates | At minimum 2 of 3 metrics | All 3 metrics with timestamps |
| 3 test clients enrolled in HUB | ✅ Required | ✅ |

**How it matches**: Client identifier from CSV or API response

**How it matches**: Confirmed during Week 3 Day 4 investigation
- If client_id is directly provided by the API/CSV: `match_confidence=high`, `match_method=custom_field`
- If client can only be matched by name: `match_confidence=low`, `match_method=name_parse` → route to quarantine + alert

**What breaks it**: If HUB data is entirely unavailable, the Monitor Agent cannot
compute full engagement health. The health monitor degrades HUB signal rather than
bypassing the Single Brain — no agent ever queries HUB directly.

**Action required** (before Week 3 Day 4):
1. Verify all 3 test clients are enrolled in HUB
2. Prepare a CSV export for each test client as a fallback (login frequency,
   project activity, video completion counts) — have it ready regardless of API
   status, in case the API investigation concludes it is unavailable

---

### Platform 7: Google Calendar

Calendar matching uses email-based lookup, same as Fathom. The added complexity
is multi-account access — multiple CAIO calendars require OAuth or service account
configuration.

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| CAIO Google accounts accessible via OAuth or service account | ✅ Required | ✅ |
| 3+ calendar events exist per test client | ✅ Required | 5+ events including kickoff, sessions, office hours |
| Client email appears as attendee on events | ✅ Required — matching depends on this | ✅ |
| Past events have `responseStatus` populated (accepted/declined) | ✅ Required for attendance tracking | ✅ |
| Recurring session cadence established in calendar | — | All 90-day milestone events in calendar |

**How it matches**: Email lookup — attendee email → GHL contact → `match_confidence=medium`

**What breaks it**: If the client email on a calendar invite doesn't match the GHL
contact email, those events are unmatched. Multiple CAIO accounts may require a
service account with domain-wide delegation (higher complexity — Calendar is built
last in Week 3 for this reason).

**Action required** (before Week 3 Day 3):
1. Confirm client emails on calendar invites match GHL contact emails for 3 test
   clients — same email consistency rule as Fathom
2. Set up Google OAuth in Week 1 (Hard Gate #10) before the Calendar workflow
   is built in Week 3

---

## Section 4 — Data Quality Audit Checklist

### Week 1 Pre-Ingestion Audit

Run this audit in Days 1-3 of Week 1. **All gaps must be resolved before Week 2 begins.**

> **Task Board mapping**: Checks 1–8 are data quality audit items (PRD §5) → Task Board W1-26 to W1-30; W1-31 = fix all gaps. Checks 9–10 are infrastructure verification items (PRD §6 Hard Gates) → Task Board W1-13 and W1-14.

| # | Check | How to Verify | Pass Threshold | Task Board |
|---|-------|--------------|---------------|------------|
| 1 | GHL contact ID present on all 3 test client contacts | Pull contacts via GHL API, confirm `contact_id` field is populated | **100%** — no exceptions; this is the primary key | W1-26 |
| 2 | GHL field completeness (name, email, company, deal stage, deal notes) | Pull contacts/deals, count populated required fields | Flag any field < 80% | W1-26 |
| 3 | Fathom participant email = GHL contact email | Compare Fathom participant emails vs. GHL contact email field | 100% match for test clients | W1-27 |
| 4 | Fathom transcript exists for sales call + at least 1 session per client | List transcripts per client in Fathom | 2+ transcripts per client | W1-27 |
| 5 | ClickUp `client_id` custom field exists on all task templates | Check all task list templates for the field | Field exists on 100% of templates | W1-28 |
| 6 | ClickUp `client_id` populated on all active tasks for test clients | Query ClickUp for tasks where `client_id` is empty | 0 tasks with empty `client_id` | W1-28 |
| 7 | Drive folder naming convention applied (`/Clients/[GHL_ID]_[ClientName]/`) | Review folder structure in Drive | 3/3 test client folders named correctly | W1-29 |
| 8 | CAIO session notes location — are notes written to Drive after every session? | Check if notes are in Drive or stored informally in Slack / personal notes | Notes in Drive for all completed sessions | W1-30 |
| 9 | Slack client channel named `#client-[ghl_contact_id]` for each test client | List channels, verify naming convention | 3/3 channels named correctly | W1-13 |
| 10 | All 5 Slack agent channels exist + names stored in n8n env vars | List channels, check n8n environment variables | All 5 channels exist, all env vars set | W1-14 |

**Fix all gaps from checks 1-10 before Week 2 Day 1.**

---

### Week 3 Validation Checks

These checks run during workflow build week — not Week 1.

| # | Check | When | Task Board |
|---|-------|------|------------|
| 11 | Calendar: client email appears as attendee on past events | Week 3 Day 3 (WF-07 build) | W3-12 |
| 12 | HUB API status documented — API available or CSV fallback prepared | Week 3 Day 4 (4-hour investigation) | W3-15 |

---

## Section 5 — Data Completeness and the Engagement Legibility Score

### What is Engagement Legibility?

The north star metric for Phase 1 is **engagement legibility** — the percentage
of known client interactions captured as searchable records in the Single Brain.

**Formula**: `Score = (captured records) / (captured records + email gap estimate)`

**Two distinct thresholds — do not confuse them:**

| Threshold | Value | Meaning |
|-----------|-------|---------|
| North star target | >80% | Goal per active engagement within 30 days of kickoff |
| Week 5 Phase 2 gate | ≥70% | Minimum to proceed to agent builds |

A score of **70–79%** is a **conditional pass** — Phase 2 may begin only after a documented
gap analysis identifying the specific sources causing the deficit and a remediation plan.
It is not a clean pass. A score below 70% blocks Phase 2 entirely until resolved.

**Week 5 action**: Compute legibility score for each test client and record it in
the W5-08 configuration document alongside the email gap estimate.

### What Lowers Your Score

| Gap | Impact |
|-----|--------|
| Email (WF-09 ships Week 6) | ~20-25% gap — the largest single source of missing records |
| Fathom transcripts not linked or missing | Proportional to call volume |
| ClickUp tasks without `client_id` (quarantined) | Each quarantined task is a missed record |
| Drive documents outside the folder naming convention | Cannot be matched — not ingested |

### The Email Gap

Email ingestion (WF-09 / Gmail) is not built until Week 6. It is not in your live
record count, but **it must be included in the denominator** to avoid an artificially
inflated score.

**Conservative estimate**: 20 emails per client per month × engagement weeks elapsed.

**What to do at Week 5**: Document the email gap estimate in the W5-08 configuration
file as: *"Email not yet ingested — WF-09 pending. Estimated gap: [N] records."*
Apply the formula using this estimate. Do not compute the score against only the 7
live sources — that understates the gap.

### Practical Benchmark

A client with complete data on all 7 live sources (GHL, Fathom, ClickUp, Slack,
Drive, HUB, Calendar) but no email ingested yet will score approximately **70-75%
legibility** at Week 5. This is acceptable — it meets the ≥70% gate — but it must
be documented as a known gap, not treated as a measurement error.

Once WF-09 ships at Week 6 and email records are ingested, legibility for that
client will jump to approximately 90-95% (assuming email coverage is complete).

---

*ChiefAIOfficer.com — Single Brain Data Environment Preparation Guide — April 2026 — Confidential*
