# Plan: Single Brain System — Day 0 Completion & Build Readiness

> **Context**: All three planning documents are finalized (PRD 9 sections, Implementation Plan Weeks 1-5 + Phase 2, Task Board full task sequence). The system is at Day 0 (pre-build). Two gates block Day 1: uncommitted changes in git, and CEO approval of the PRD (D-02). One critical Build Spec error must be corrected before any developer references it.

---

## Pre-Implementation Verification Results

**Verification date**: 2026-04-07
**Method**: Direct document analysis — PRD, Implementation Plan, and Task Board read in full and cross-referenced.

### CRITICAL Issues (build-breaking if not fixed before Week 2)

| # | Doc | Location | Problem | Fix |
|---|-----|----------|---------|-----|
| C-01 | Implementation Plan + Task Board | Week 1 Hard Gate #1 / W1-01 | `caio-engagements` namespace never created. Only `caio-unmatched` (quarantine) is mentioned. PRD §4 specifies `namespace: caio-engagements` as the primary ingestion namespace. Every upsert in WF-01 through WF-08 would fail or land in the wrong namespace. | Add to Hard Gate #1 and W1-01: "Create primary namespace `caio-engagements` AND quarantine namespace `caio-unmatched`." |

### MAJOR Issues (functional gaps that affect ingestion quality or agent reads)

| # | Doc | Location | Problem | Fix |
|---|-----|----------|---------|-----|
| M-01 | Implementation Plan | Week 2 WF-02 Metadata | Missing `match_confidence=medium` and `match_method=email_lookup` from the Metadata line. Only listed in prose. When building the workflow node, developer will miss these fields. | Add to Metadata line: `, match_confidence=medium, match_method=email_lookup` |
| M-02 | Implementation Plan | Week 2 WF-03 Metadata | Missing `match_confidence=high` and `match_method=custom_field` from the Metadata line. | Add to Metadata line: `, match_confidence=high, match_method=custom_field` |
| M-03 | Implementation Plan | Week 3 WF-05, WF-04, WF-07 | No `Metadata:` summary block for Drive, Slack, or Calendar workflows. Source/record_type/sensitivity/match_confidence/match_method all absent as build reference. | Add Metadata blocks: WF-05: `source=gdrive, record_type=document, sensitivity=varies (see mapping), match_confidence=high, match_method=folder_path`. WF-04: `source=slack, record_type=message, sensitivity=internal, match_confidence=high (client-*) or low (shared)`. WF-07: `source=gcal, record_type=event, sensitivity=internal, match_confidence=medium, match_method=email_lookup`. |
| M-04 | Implementation Plan | Cross-workflow triggers section | WF-02 → Intake Agent trigger on "Close Pending" deal stage is completely absent. PRD §4 explicitly specifies: "WF-02 (Fathom): If GHL deal stage = Close Pending at time of transcript ingestion, trigger the Intake Agent workflow after ingestion completes." | Add to WF-02 build instructions: "After embedding + upsert, check GHL deal stage for matched client. If deal_stage = 'Close Pending', trigger Intake Agent workflow." |
| M-05 | Implementation Plan | All ingestion workflows | Secondary GHL validation never specified. PRD §6 Risks states: "Secondary validation: matched client must have active deal/engagement in GHL." No workflow includes this check. | Add note to WF-02 (Fathom) and WF-04 (Slack) client matching sections: "Secondary validation: matched client must have active deal stage in GHL — alert if client matched but no active deal found." |
| M-06 | PRD | §4 Metadata Schema | `phase` enum includes `0.5` which is undefined. The schema lists: `0 | 0.5 | 1 | 2 | 3 | 4 | 5 | portfolio`. Phase 0.5 has no definition anywhere in the PRD, Implementation Plan, or Task Board. | Either define `phase=0.5` (e.g., "discovery complete, contract not yet signed") or remove it from the enum. Decision required in W1-17 decisions session. |
| M-07 | PRD | §4 Query Interface | Inconsistency: `structured` query type described as "Month 16+ build" in §4, but §9 (Dual-Plane Architecture) evaluates at "Month 4+." These conflict. | Change §4 structured query type timing to "Month 4+ (evaluate with dual-plane architecture, §9)" to align with §9. |

### MINOR Issues (documentation inconsistencies, low operational risk)

| # | Doc | Location | Problem | Fix |
|---|-----|----------|---------|-----|
| m-01 | PRD | §2 Business Case | Embedding cost row says "Actual cost determined by Open Decision #1" — but Decision #1 is RESOLVED (§8). Table presents it as an open question. | Update row note: "OpenAI text-embedding-3-small — decision resolved, see §8. Estimated <$10/month at 10 clients." Remove "Actual cost determined by Open Decision #1." |
| m-02 | Task Board | W1-32 | "Create Pinecone index (if not done in W1-01)" duplicates W1-01 which already creates the index. Creates ambiguity about which task owns index creation. | Remove W1-32 or merge into W1-01 description. Mark W1-32 as duplicate. |
| m-03 | PRD + Task Board | §5 Operational Metrics, W4-02 | "All 7 sources reporting" appears in PRD §5 and Task Board W4-02. These are intentional (Gmail is Week 6) and tracked by the WF-09 Atomic Update Checklist — but currently misleading before that update runs. | Already tracked by Atomic Update Checklist at W6-00. No immediate action needed — note that checklist covers this. |

### Data Environment Guide — Status

Cross-checked against PRD, Implementation Plan, and Task Board: **no critical discrepancies found.** The guide correctly:
- Splits audit checklist into Week 1 (10 items) and Week 3 (2 items)
- Maps all task IDs to the correct Task Board items
- Flags FORM-002 as an open item consistent with PRD §4 annotation
- Includes CAIO session notes check (W1-30) that aligns with PRD §5 audit item #5

Note: The guide's Week 1 audit table (items 9-10) covers Slack channel checks (W1-13, W1-14) which are categorized as "infrastructure setup" in the Task Board, not "data quality audit." This is a classification difference only — operational impact is zero.

### Verification Summary

| Category | Count | Action |
|----------|-------|--------|
| CRITICAL | 1 | Fix before Week 2 Day 1 — `caio-engagements` namespace |
| MAJOR | 7 | Fix in Implementation Plan before workflow build begins |
| MINOR | 3 | Fix before commit — low risk, documentation only |
| Data Env Guide | 0 | Clean — no action needed |

**Recommended fix sequence**: Apply C-01 first (Implementation Plan + Task Board). Apply M-01 through M-07 to Implementation Plan. Apply m-01 through m-03 in same pass. Fixes are all to `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_Task_Board.md`, and `docs/superpowers/specs/2026-04-06-single-brain-prd.md`.

---

---

## Deliverable: Data Environment Preparation Guide

**File**: `docs/SingleBrain_Data_Environment_Guide.md`

**Audience**: Executives and team members at ChiefAIOfficer.com preparing the operational data environment for Single Brain testing.

**Purpose**: Before the first ingestion workflow fires, data across all 7 platforms must be in a state that allows optimal ingestion. This guide maps what each platform's data must look like to satisfy the Single Brain's metadata schema and match_confidence requirements. It is not a technical guide for developers — it is an operational preparation guide for the CAIO team.

### Document Structure

#### Section 1 — The Universal Key Rule

The GHL contact ID is the primary key across the entire Single Brain. It is the identifier that links a client's records across every platform. Every matching failure, quarantined record, and ingestion gap can be traced back to one root cause: the GHL contact ID was missing, inconsistent, or not embedded in the right place.

**Four places where the GHL contact ID must appear**:
1. GHL: the contact record itself (the source of truth)
2. ClickUp: the `client_id` custom field on every task
3. Google Drive: the folder path `/Clients/[GHL_ID]_[ClientName]/`
4. Slack: the channel name `#client-[ghl_contact_id]`

Before checking any platform-specific requirements, verify these four placements for every test client. If any of them are missing, client matching will fail or degrade to `match_confidence=low` → quarantine.

#### Section 2 — Test Client Selection Criteria

Select 3 clients with the following characteristics. These are not sample or test accounts — they should be real, active clients to ensure the cross-client validation query (Validation Query 4) has meaningful data.

| Criterion | Why It Matters |
|-----------|---------------|
| Has a GHL contact record with a complete deal | Primary key source |
| Has at least 2 Fathom transcripts (1 sales call + 1 session) | Required for Validation Query 1 and 3 |
| Has 5+ ClickUp tasks with client_id populated | Required for Validation Query 2 |
| Has a Drive folder following the naming convention | Required for document ingestion |
| Has been active for 30+ days (at least 1 client) | Required for Validation Query 4 (cross-client patterns) |
| Has a Slack client channel | Required for communication ingestion |

Ideally: at least 2 of the 3 clients have 30+ days of engagement history. This enables the cross-client pattern query at Week 5 without deferring to Week 6-7.

#### Section 3 — Platform-by-Platform Preparation

For each of the 7 platforms: what fields must be populated, what constitutes the minimum bar for ingestion, and what constitutes an optimal data state.

---

**Platform 1: GHL (CRM & Pipeline)**

| Field | Minimum | Optimal |
|-------|---------|---------|
| Contact record exists | ✅ Required | ✅ |
| GHL contact ID assigned | ✅ Required | ✅ |
| Client name + company | ✅ Required | Full company profile |
| Contact email | ✅ Required (used for Fathom + Calendar matching) | ✅ |
| Deal stage | Required | Deal stage + deal notes + custom fields |
| Deal notes / interaction history | At least 1 note | 5+ notes covering key milestones |
| Tags / service tier | — | Populated for segmentation |

**Matching method**: `custom_field` (deterministic → `match_confidence=high`)
**Failure mode**: If contact ID is missing, GHL records cannot be the primary key — the entire system degrades.

---

**Platform 2: Fathom (Meeting Intelligence)**

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| Transcript exists for sales call | ✅ Required | ✅ |
| Transcript exists for at least 1 client session | ✅ Required | All sessions transcribed |
| Participant emails in transcript match GHL contact email | ✅ Required (matching depends on this) | ✅ |
| Transcript is labeled/linked to the correct deal | Recommended | ✅ |

**Matching method**: `email_lookup` → `match_confidence=medium`
**Failure mode**: If participant email doesn't match GHL contact, transcript routes to `caio-unmatched` quarantine → Validation Query 1 fails.
**Action required**: Confirm the client email in Fathom matches the email on the GHL contact record exactly (no alias differences, no personal vs. work email variation).

---

**Platform 3: ClickUp (Task & Project)**

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| `client_id` custom field exists on all task templates | ✅ Required — must be added before Week 2 | ✅ |
| `client_id` populated on all active tasks for 3 test clients | ✅ Required — 100% population | ✅ |
| Tasks exist in Delivery, Escalation, and Strategy lists | At least 3 tasks per client | 5+ tasks per list per client |
| Task descriptions populated (not just names) | Recommended | Full context in every task |
| Comments on at least some tasks | — | 2+ comments per task (enriches context) |

**Matching method**: `custom_field` → `match_confidence=high`
**Failure mode**: If `client_id` is empty, record routes to quarantine. If the field doesn't exist on the template, it can't be populated — this must be added and backfilled before Week 2.
**Action required**: Add `client_id` custom field to all task templates. Backfill all existing active tasks for 3 test clients. Verify: query ClickUp for tasks without `client_id` populated before Week 2 starts.

---

**Platform 4: Slack**

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| `#client-[ghl_contact_id]` channel exists per client | ✅ Required | ✅ |
| Channel has recent message history | At least 10 messages | 30+ messages with thread context |
| Messages are in threads (not all top-level) | Recommended | Full thread context preserved |
| `#ops-alerts`, `#new-client-handover`, `#caio-updates`, `#escalations`, `#portfolio-digest` channels exist | ✅ Required (agent infrastructure) | ✅ |
| Channel names stored in n8n env vars | ✅ Required — never hardcoded | ✅ |

**Matching method**: `channel_name` → `match_confidence=high` for `#client-*` channels
**Failure mode**: If channel is named `#acme-corp` instead of `#client-[id]`, match degrades to name parsing → `match_confidence=low` → quarantine.
**Action required**: Create or rename client channels to follow `#client-[ghl_contact_id]` convention for the 3 test clients. Verify all 5 agent channels exist.

---

**Platform 5: Google Drive**

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| Client folder at `/Clients/[GHL_ID]_[ClientName]/` | ✅ Required — folder name must contain GHL ID | ✅ |
| FORM-001 (Discovery form) in folder | ✅ Required | ✅ |
| FORM-002 | ⚠️ Open item — `record_type` and `sensitivity` mapping not specified in Build Spec. **Confirm in Week 1 Decision session.** Likely: `document / internal`. | ✅ |
| FORM-003 (Strategic context / expressed fears) | Required — Validation Query 1 depends on it | ✅ |
| FORM-004 (Restricted content) | — | Present + mapped as `document / restricted` |
| SOW | Required | Present + mapped as `document / restricted` |
| Session notes (CAIO written after every session) | At least 1 present | All sessions documented in Drive (not stored informally elsewhere) |
| Drive folder created/renamed before Week 2 | ✅ Required | ✅ |
| `/System/Prompts/` folder created at root | ✅ Required (Week 1 time-boxed decision #21) | ✅ |

**Matching method**: `folder_path` → `match_confidence=high`
**Failure mode**: If folder is named `/Clients/Acme Corp/` without the GHL ID, matching cannot be deterministic. Records that cannot be matched route to quarantine.
**Action required**: Apply naming convention to all 3 test client folders before Week 2. Confirm the GHL ID in the folder name matches the GHL contact ID exactly. Confirm where CAIO session notes are currently stored — if informally in Slack or personal notes rather than Drive, this must be resolved before ingestion (PRD §5 data quality audit item #5).

---

**Platform 6: HUB (Engagement Platform)**

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| HUB API available (investigate Day 4 of Week 3) | TBD — 4-hour investigation | API returns activity data per client |
| If no API: CSV export ready for 3 test clients | ✅ Required as fallback | — |
| Data includes: login frequency, video completion, project updates | At minimum 2 of 3 metrics | All 3 metrics with timestamps |
| 3 test clients enrolled in HUB | Required | ✅ |

**Matching method**: Structured CSV or API — match by client identifier
**Failure mode**: If HUB data is entirely unavailable, the Monitor Agent cannot compute full engagement health. Health Monitor degrades HUB signal — it does not query HUB directly.
**Action required**: Before Week 3 Day 4: determine if HUB API exists and whether it returns per-client activity data. If not, prepare a CSV export for each of the 3 test clients with login frequency, project activity, and video completion counts.

---

**Platform 7: Google Calendar**

| Requirement | Minimum | Optimal |
|-------------|---------|---------|
| CAIO Google accounts accessible via OAuth or service account | ✅ Required | ✅ |
| 3+ calendar events exist per test client | ✅ Required | 5+ events including kickoff, sessions, office hours |
| Client email appears as attendee on events | ✅ Required (matching depends on this) | ✅ |
| Past events have responseStatus populated (accepted/declined) | Required for attendance tracking | ✅ |
| Recurring session cadence established in calendar | — | All 90-day milestone events in calendar |

**Matching method**: `email_lookup` (attendee email → GHL contact) → `match_confidence=medium`
**Failure mode**: If client email in calendar doesn't match GHL contact email, records are unmatched. Note: multiple CAIO accounts may require service account with domain-wide delegation (higher complexity — build Calendar workflow last).
**Action required**: Confirm client emails in calendar invites match GHL contact emails for 3 test clients. Set up Google OAuth in Week 1 before Calendar workflow is built in Week 3.

---

#### Section 4 — Data Quality Audit Checklist

**Week 1 Pre-Ingestion Audit** (Days 1-3 — maps to PRD §5 + Task Board W1-26 to W1-31). All gaps resolved before Week 2 begins.

| # | Check | Method | Pass Threshold | Task Board |
|---|-------|--------|---------------|------------|
| 1 | GHL contact ID present on all 3 test client contacts | Pull contacts via GHL API, verify contact_id field | 100% | W1-26 |
| 2 | GHL field completeness (name, email, company, deal stage, deal notes) | Pull contacts/deals, count populated required fields | Flag any field < 80% | W1-26 |
| 3 | Fathom participant email = GHL contact email | Compare transcript participant emails vs. GHL contact email field | 100% match for test clients | W1-27 |
| 4 | Fathom transcript exists for sales call + at least 1 session per client | List transcripts per client in Fathom | 2+ transcripts per client | W1-27 |
| 5 | ClickUp `client_id` custom field exists on all task templates | Check all task list templates for the field | Field exists on 100% of templates | W1-28 |
| 6 | ClickUp `client_id` populated on all active tasks for test clients | Query ClickUp for tasks where client_id is empty | 100% of tasks for test clients | W1-28 |
| 7 | Drive folder naming convention applied (`/Clients/[GHL_ID]_[ClientName]/`) | Review folder structure in Drive | 3/3 test client folders named correctly | W1-29 |
| 8 | CAIO session notes location — are notes written to Drive after every session? | Check if notes are in Drive or stored informally in Slack/personal notes | Notes in Drive for all completed sessions | W1-30 |
| 9 | Slack client channel named `#client-[ghl_contact_id]` per test client | List channels, verify naming convention | 3/3 channels named correctly | W1-13 |
| 10 | Slack agent channels exist + channel names stored in n8n env vars | List channels, check n8n env vars | All 5 channels exist, all env vars set | W1-14 |

**Fix all gaps from checks 1-10 before Week 2 Day 1.**

---

**Week 3 Validation Checks** (run during each workflow's build week — not Week 1 pre-ingestion)

| # | Check | When | Task Board |
|---|-------|------|------------|
| 11 | Calendar: client email appears as attendee on past events | Week 3 Day 3 (WF-07 build) | W3-12 |
| 12 | HUB API status documented — API available or CSV fallback prepared | Week 3 Day 4 (4-hour investigation) | W3-15 |

#### Section 5 — Data Completeness and the Engagement Legibility Score

The target for Phase 1 is **>80% engagement legibility** per client within 30 days of kickoff. Legibility is the percentage of known client interactions captured as searchable records.

**What lowers legibility**:
- Email (WF-09 ships at Week 6, not Week 1-5) — must be estimated and included in the denominator
- Fathom transcripts not yet processed or linked
- ClickUp tasks without `client_id` (they are ingested as unmatched → quarantine)
- Drive documents outside the client folder convention

**Conservative email gap estimate**: 20 emails per client per month × engagement weeks elapsed. Document this in the W5-08 configuration file.

**Practical implication**: A client with perfect GHL, Fathom, ClickUp, Drive, Slack, Calendar data but no email data will score approximately 70-75% legibility at Week 5 (email gap accounts for ~20-25%). This is acceptable — it meets the ≥70% gate — but it must be documented explicitly as a known gap, not a measurement error.

---

### Output File

Write to: `docs/SingleBrain_Data_Environment_Guide.md`

This document is for the ChiefAIOfficer.com team. It should be written in non-technical language where possible, with clear action items per platform. The tone is operational — "here's what you need to do before we build" — not architectural.

---

## State Assessment

| Document | Status |
|----------|--------|
| PRD (`docs/superpowers/specs/2026-04-06-single-brain-prd.md`) | ⚠️ Verified — 7 fixes required (M-01 phase enum, M-07 query timing, m-01 business case, others) |
| Implementation Plan (`docs/SingleBrain_Implementation_Plan.md`) | ⚠️ Verified — 1 CRITICAL + 5 MAJOR fixes required before workflow builds begin |
| Task Board (`docs/SingleBrain_Task_Board.md`) | ⚠️ Verified — 1 CRITICAL fix (W1-01 namespace) + 1 duplicate removal (W1-32) |
| Data Environment Guide (`docs/SingleBrain_Data_Environment_Guide.md`) | 🔲 Not yet created — write from plan Sections 1-5 |
| Build Spec (`docs/SingleBrain_Build_Specification.txt`) | ⚠️ Superseded — critical embedding code error in Section 6 |
| Git changes | ⚠️ ~12 files uncommitted across 3 sessions |
| Day 0 gate D-02 | ⏳ Pending CEO approval |

---

## Step 0 — Apply Verification Fixes (Before Committing Anything)

Apply fixes from the Pre-Implementation Verification section above. In order:

**C-01 — Task Board W1-01** (`docs/SingleBrain_Task_Board.md`):
Change: `Create Pinecone index (\`single-brain\`, 1536, cosine) + \`caio-unmatched\` namespace`
To: `Create Pinecone index (\`single-brain\`, 1536, cosine) + primary namespace \`caio-engagements\` + quarantine namespace \`caio-unmatched\``

**C-01 — Implementation Plan Week 1 Hard Gate #1** (`docs/SingleBrain_Implementation_Plan.md`):
Change: `Also create namespace \`caio-unmatched\` for quarantine.`
To: `Create primary namespace \`caio-engagements\` and quarantine namespace \`caio-unmatched\`. Verification: both namespaces visible in Pinecone dashboard.`

**M-01 — WF-02 Metadata line** (Implementation Plan Week 2 Day 3):
Add to Metadata line: `, match_confidence=medium, match_method=email_lookup`

**M-02 — WF-03 Metadata line** (Implementation Plan Week 2 Days 4-5):
Add to Metadata line: `, match_confidence=high, match_method=custom_field`

**M-03 — Add Metadata blocks** to WF-05, WF-04, WF-07 (Implementation Plan Week 3):
- WF-05: Add `**Metadata**: source=gdrive, record_type=document, sensitivity=varies (see document type mapping), match_confidence=high, match_method=folder_path`
- WF-04: Add `**Metadata**: source=slack, record_type=message, sensitivity=internal, match_confidence=high (#client-* channels) or low (shared channels → quarantine), match_method=channel_name`
- WF-07: Add `**Metadata**: source=gcal, record_type=event, sensitivity=internal, match_confidence=medium, match_method=email_lookup`

**M-04 — Cross-workflow trigger** (Implementation Plan WF-02 section):
Add after the Verify line: `**Cross-workflow trigger**: After upsert, check matched client's GHL deal stage. If deal_stage = "Close Pending", trigger Intake Agent workflow. (This trigger is built into WF-02, not initiated by an agent.)`

**M-05 — Secondary GHL validation** (Implementation Plan WF-02 and WF-04 sections):
Add to WF-02 client matching: `Secondary validation: matched client must have an active deal/engagement in GHL. If matched but no active deal, route to quarantine + alert #ops-alerts.`
Add same note to WF-04 client matching section.

**M-06 — phase=0.5 definition** (PRD §4 Metadata Schema):
Change `phase -- 0 | 0.5 | 1 | 2 | 3 | 4 | 5 | portfolio` to `phase -- 0 | 1 | 2 | 3 | 4 | 5 | portfolio`
Remove `0.5` unless defined. If a "discovery complete / pre-contract" state is needed, define it as `phase=0` with an `engagement_day=-1` convention (already in the schema). Decision: remove 0.5 from enum.

**M-07 — structured query type timing** (PRD §4 Query Interface):
Change `structured (Month 16+ build)` to `structured (Month 4+ — evaluate with dual-plane architecture, see §9)`

**m-01 — Business case note** (PRD §2):
Update embedding API row note to remove "Actual cost determined by Open Decision #1" — decision is resolved, see §8.

**m-02 — Task Board W1-32** (`docs/SingleBrain_Task_Board.md`):
Remove W1-32 or annotate as: `~~W1-32~~ Duplicate of W1-01 — index creation handled there.`

---

## Step 1 — Annotate the Build Specification (Critical Fix)

**File**: `docs/SingleBrain_Build_Specification.txt`

Add this notice at the very top of the file:

```
⚠️ IMPORTANT — READ BEFORE BUILDING

This document is superseded by:
  docs/superpowers/specs/2026-04-06-single-brain-prd.md

CRITICAL CORRECTION (Section 6 — Shared Embedding Pattern):
The code samples use the Claude Messages API to generate embeddings.
Claude chat models do NOT produce vector embeddings — this will fail silently.
Use OpenAI text-embedding-3-small (1536 dim, $0.02/1M tokens) per PRD Decision #1 (RESOLVED).

Metadata fields in the PRD that are NOT in this Build Spec (use PRD as authoritative):
  - match_confidence, match_method
  - engagement_config_id, prompt_version
  - sensitivity=world_agent (5th level)
  - phase="portfolio" enum value
  - record_type: pattern, prediction, email_message

For all schema and architecture decisions, follow the PRD, not this document.
```

---

## Step 2 — Commit All Staged Changes

**Prerequisite**: Step 0 fixes applied first. PRD, Implementation Plan, and Task Board fixes are already committed in their respective commits below.

Per CLAUDE.md: **one commit per file**. Run in this order:

| # | File(s) | Commit message |
|---|---------|----------------|
| 1 | `docs/SingleBrain_Build_Specification.txt` + `.pdf` | `add Single Brain build specification source documents` |
| 2 | `docs/SingleBrain_Supplemental_Technical_Advisory.txt` + `.pdf` | `add Single Brain supplemental technical advisory source documents` |
| 3 | `docs/superpowers/specs/2026-04-06-single-brain-prd.md` | `finalize Single Brain PRD — consensus improvements, verification, schema extensions` |
| 4 | `docs/SingleBrain_Implementation_Plan.md` | `add Single Brain implementation plan — Weeks 1-5 + Phase 2 agent sequence` |
| 5 | `docs/SingleBrain_Task_Board.md` | `add Single Brain task board — full task sequence + W6-00 WF-09 + atomic update checklist` |
| 6 | `active/consensus/consensus_report.md` | `add stochastic consensus report — 10-agent analysis of 9 PRD improvements` |
| 7 | `active/verification/verification_report.md` | `add subagent verification report — reviewer/resolver loop, all issues fixed` |
| 8 | `.claude/skills/Video-to-Action via Gemini Passthrough/SKILL.md` | `update video-to-action skill — error handling, scope placeholder fix, auto-execute gate, wired config table` |
| 9 | `.claude/skills/Subagent Verification/SKILL.md` | `add subagent-verification-loops as SKILL.md — enables slash command discovery` |
| 10 | `rm ".claude/skills/Subagent Verification/Subagent Verification Loops.md"` | *(deletion, no commit needed — git rm will stage it)* |
| 11 | `reports/cosmic-questing-sedgewick.md` | `update plan — mark video-to-action complete, add Single Brain Day 0 plan` |
| 12 | `.claude/settings.json` | `add Gemini API domain to WebFetch permissions allow list` |

**Skip for now**: untracked skill directories (Agent-Chatrooms, GEMINI, Model Chat Skill, etc.), `.playwright-mcp/`, `active/chatroom/`, `active/video-actions/` — commit separately when those features are being worked.

---

## Step 3 — CEO Approval (D-02)

The PRD is the review document. No separate exec summary needed. Sections most relevant for CEO review:

- **§1 Vision** — the thesis + design invariants (input amplifier, 80/20 split)
- **§2 Problem Statement** — coordination tax + $75-125/month budget
- **§5 Success Criteria** — what Phase 1 completion looks like (engagement legibility ≥70%)
- **§6 Dependencies & Risks** — 15 hard gates, 9 time-boxed decisions, 8 risks with mitigations

Once approved: check D-02 in the Task Board and proceed to Day 1.

---

## Step 4 — Day 1 Pre-Flight Checklist

After D-02, these must complete before writing the first n8n workflow node:

1. Create Pinecone index: `caio-single-brain`, text-embedding-3-small, 1536 dim, cosine similarity, us-east-1
2. Store all credentials in n8n env vars — never inline in workflow nodes
3. Create `/System/Prompts/` folder in Google Drive
4. Add `engagement_config_id` custom field to all ClickUp task templates
5. Backfill `client_id` on all active ClickUp tasks (hard gate D-06)
6. Apply GHL ID folder naming convention to all existing Drive client folders (hard gate D-05)
7. Create Slack channels: `#caio-updates`, `#escalations`, `#portfolio-digest`, `#ops-alerts`
8. Complete data quality audit on 3 test clients (GHL completeness %, Fathom coverage, ClickUp field population, Drive structure)
9. Complete 9 time-boxed decisions (15 min each; defaults defined in PRD §6 — accept defaults unless strong reason to deviate)

First build: **WF-01 (GHL ingestion)** — earliest workflow in the build sequence.

---

## Verification

| Step | How to verify |
|------|---------------|
| Step 1 | Open `docs/SingleBrain_Build_Specification.txt` — first lines contain deprecation notice |
| Step 2 | `git log --oneline` shows ~12 separate commits with file-specific messages |
| Step 3 | Task D-02 has `[x]` in Task Board |
| Step 4 | All D-01 through D-16 checked in Task Board; data quality audit documented; Pinecone index queryable |

---

---

# Archive: Video-to-Action Skill Instantiation + Single Brain PRD Analysis

> **Status: COMPLETE** — All 6 steps executed. SKILL.md created, WebFetch pattern live, video analysis at `active/video-actions/jack-dorsey-every-company-can-now-be-a-mini-agi.md`, PRD merge done. Co-validated 2026-04-07.

## Context

The `video-to-action` skill exists as a raw `.md` file in a non-standard location
and cannot be discovered by Claude Code's skill system. It also references a
`gemini-design` MCP server with an `execute_task` tool — but research confirms
this MCP does not exist in any standard package. The Gemini CLI (`gemini --mcp`)
is an MCP *client*, not a server, and exposes no `execute_task` tool.

**The fix**: Two-part correction:
1. Rename the file to `SKILL.md` so Claude Code's skill discovery picks it up
2. Replace the non-existent `execute_task` MCP pattern with direct WebFetch calls
   to the Gemini REST API — which natively accepts YouTube URLs in `file_data.file_uri`

**Goal after instantiation**: Analyze `https://www.youtube.com/watch?v=YTVSwOY19Qs`
in 3 phases (overview → step-by-step → conceptual), then cross-reference extracted
insights against the Single Brain PRD to surface improvement candidates.

---

## Files to Modify

| File | Change |
|------|--------|
| `.claude/skills/Video-to-Action via Gemini Passthrough/Video-to-Action via Gemini Passthrough.md` | Write updated content as `SKILL.md` (new file), then delete old file |
| `.claude/skills/Video-to-Action via Gemini Passthrough/SKILL.md` | New canonical file — updated frontmatter + WebFetch execution pattern |
| `.claude/settings.local.json` | Add `GEMINI_API_KEY` to `env` block (gitignored — never in tracked `settings.json`) |
| `.claude/settings.json` | Add `WebFetch(domain:generativelanguage.googleapis.com)` to `permissions.allow` (note: `WebFetch(domain:*)` wildcard already covers this — redundant but harmless) |

No changes to `.mcp.json` — the MCP approach is replaced by direct REST API.

---

## Step-by-Step Implementation

### Step 1 — Rename skill file to SKILL.md

Create `.claude/skills/Video-to-Action via Gemini Passthrough/SKILL.md` by copying
and updating the existing file content. Delete the old `Video-to-Action via Gemini Passthrough.md`.

**Why**: Claude Code skill discovery scans for files named `SKILL.md`. Files with
any other name are invisible to the `/` slash menu and to auto-discovery.

### Step 2 — Update skill frontmatter

Change `allowed-tools` in the YAML frontmatter to include `WebFetch`:

```yaml
---
name: video-to-action
description: >
  Use Gemini as a video analysis passthrough to extract actionable steps from
  YouTube videos, tutorials, and demos. Claude queries Gemini about video content
  and converts it into executable instructions. Triggers on "watch this video",
  "learn from this video", "extract steps from video", "video to action",
  "analyze this YouTube", or /video-to-action.
allowed-tools: Read, Grep, Glob, Bash, Task, Write, Edit, WebFetch
---
```

### Step 3 — Replace execute_task with WebFetch Gemini REST calls

In the skill's **Phase 1 / Phase 2 / Phase 3** sections, replace:
```
Call `execute_task` with:
task: "..."
context: |
  VIDEO URL: {url}
  ...
```

With this WebFetch pattern (repeated for each phase with a different prompt):
```
POST https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent
Headers:
  Content-Type: application/json
  x-goog-api-key: {$GEMINI_API_KEY}

Body:
{
  "contents": [{
    "parts": [
      {
        "file_data": {
          "file_uri": "https://www.youtube.com/watch?v=YTVSwOY19Qs"
        }
      },
      {
        "text": "{phase-specific prompt}"
      }
    ]
  }],
  "generationConfig": {
    "temperature": 0.2,
    "maxOutputTokens": 8192
  }
}
```

**Model**: `gemini-2.5-flash` — best cost/capability balance for long video analysis.
Switch to `gemini-2.5-pro` if the video is dense or technical (significantly more capable
at complex reasoning, ~10x cost increase).

**Phase prompts** to use (replacing the old `execute_task` context blocks):

- **Phase 1** (overview): Extract title, length, 2-3 sentence summary, prerequisites,
  major sections with timestamps, key outcomes
- **Phase 2** (steps): For each major step — number, title, timestamp, action in
  imperative form, specific values/settings, expected visual result, common mistakes
- **Phase 3** (technical/conceptual): All code snippets, commands, configs, file paths,
  dependencies, API/environment values, and — **for Single Brain analysis** — any
  architectural concepts, data flow patterns, or agent/memory design ideas shown

### Step 4 — Add Gemini API key + domain permission to settings.json

In `.claude/settings.json`:

1. Add to `"env"` block:
```json
"GEMINI_API_KEY": "USER_PROVIDED_KEY"
```

2. Add to `"permissions" > "allow"` array:
```json
"WebFetch(domain:generativelanguage.googleapis.com)"
```

**Security**: Key goes in `.claude/settings.local.json` (gitignored per `.claude/.gitignore`)
— NOT in `settings.json` (tracked). Only the WebFetch domain permission goes in `settings.json`.
Create `settings.local.json` if it doesn't exist:
```json
{
  "env": {
    "GEMINI_API_KEY": "USER_PROVIDED_KEY"
  }
}
```

### Step 5 — Execute the video analysis (3 phases)

After wiring is complete, invoke the skill against:
`https://www.youtube.com/watch?v=YTVSwOY19Qs`

Run all 3 phases sequentially (each is a separate WebFetch call):
1. Phase 1: Overview → understand scope and key sections
2. Phase 2: Detailed steps → operational procedure extraction
3. Phase 3: Conceptual/technical extraction → architecture and design patterns

### Step 6 — Compile output document

Write to `active/video-actions/{sanitized-video-title}.md` following the procedure
doc template defined in the skill. Include a **Single Brain PRD Analysis** section
at the bottom:

```markdown
## Single Brain PRD Analysis

### Concepts that strengthen existing PRD sections
- {concept} → maps to PRD section {N}

### Concepts not in the PRD (new candidates)
- {concept}: {why it matters for the Single Brain}

### Suggested PRD additions
- {specific addition, phrased as a PRD requirement}
```

Cross-reference against:
- `docs/superpowers/specs/2026-04-06-single-brain-prd.md`
- `docs/SingleBrain_Build_Specification.txt`
- `docs/SingleBrain_Supplemental_Technical_Advisory.txt`

---

## Critical Prerequisites (Hard Gates)

| # | Prerequisite | Status |
|---|-------------|--------|
| 1 | **GEMINI_API_KEY** — Gemini API key from `aistudio.google.com` | ❓ Unconfirmed |
| 2 | YouTube video must be public (not private/unlisted) | ✅ URL is public |
| 3 | Gemini API free tier: 8 hrs/day YouTube video limit | ✅ Single video, well within limit |

---

## Verification

After implementation, confirm:

1. **Skill discovered**: Type `/` in Claude Code — `video-to-action` appears in the menu
2. **WebFetch succeeds**: Gemini REST API returns HTTP 200 with `candidates[0].content.parts[0].text`
3. **Output written**: `active/video-actions/{video-title}.md` exists with all 3 phases populated
4. **PRD section present**: File contains "Single Brain PRD Analysis" section with actionable candidates
5. **No MCP errors**: No "MCP server gemini-design not found" errors — old MCP reference is fully replaced

---

## Architecture Note on the Execute Pattern

The skill was originally designed around a `gemini-design` MCP that would act as a
Gemini proxy (similar to how `validate-plans-and-brainstorm-ideas` wraps Codex). This
is a valid architectural pattern for when you want to hide API key management behind
an MCP layer. However, since no such MCP exists for Gemini in this repo today, the
WebFetch approach is functionally equivalent and requires zero additional infrastructure.
If a Gemini MCP server is added in the future, the skill can be updated to use it —
the `execute_task` → WebFetch swap is reversible.
