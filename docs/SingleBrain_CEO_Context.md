# Single Brain — CEO Context

**Last updated**: 2026-04-25
**Audience**: CEO (askai@chiefaiofficer.com) and Claude Code when extending the project's skills/agents/commands.
**Purpose**: One scannable artifact that loads the full project shape so any "improve a skill" or "create a skill" request can be acted on without re-discovering context.

---

## How to use this document

This doc has three reader modes. Pick yours:

| Reader | Read these sections | Skip these |
|--------|---------------------|------------|
| **CEO skim** (10–15 min) | §1, §2, §6, §10 | §3 §4 §9 (technical surface) |
| **Extending a skill / creating a skill** | §7, §8, §10, Appendix B | §5 (compliance unless skill touches PII) |
| **Onboarding a new operator/engineer** | Read top-to-bottom in order | — |

### Section legend

Every section header is tagged:

- 📌 **stable** — architecture, design decisions; expected to change quarterly or on architectural pivots only
- 🔄 **mutable** — current state; **always verify against the latest [`SingleBrain_Handoff_YYYY_MM_DD.md`](SingleBrain_Handoff_2026_04_25.md) before acting**
- ⚙️ **extension-relevant** — primary lookup surface when extending the Claude Code project

If a single fact inside a stable section is mutable, it's marked inline like this: *(verify against [GCP Quota Audit](SingleBrain_GCP_Quota_Audit.md) before any IAM change)*.

### Authority hierarchy

If this doc disagrees with another source, the other source wins:

1. `CLAUDE.md` (project conventions) — wins on conventions
2. Latest `docs/SingleBrain_Handoff_YYYY_MM_DD.md` — wins on current state
3. `MEMORY.md` and saved memory files — win on CEO preferences and validated patterns
4. `docs/SingleBrain_Implementation_Plan.md` — wins on canonical build spec
5. **This doc** — wins only as the consolidation/index

---

## Table of Contents

1. [Mission & Stakeholders](#1-mission--stakeholders) 📌
2. [Workflow Inventory (WF-01 … WF-13)](#2-workflow-inventory) 📌
3. [Data Surfaces & Ownership Boundaries](#3-data-surfaces--ownership-boundaries) 📌
4. [Identity Model & Entitlements](#4-identity-model--entitlements) 📌
5. [Compliance Frame](#5-compliance-frame) 📌
6. [Coverage Tiers (the 92.6 / 2.6 / 4.8 split)](#6-coverage-tiers) 📌
7. [Operating Model](#7-operating-model) 📌
8. [Claude Code Surface](#8-claude-code-surface) ⚙️
9. [Structural Constraints & Failure Modes](#9-structural-constraints--failure-modes) 📌
10. [Extension Points (improving / creating skills)](#10-extension-points) ⚙️
- [Appendix A — Glossary](#appendix-a--glossary)
- [Appendix B — File Map](#appendix-b--file-map)
- [Appendix C — Latest handoff link](#appendix-c--latest-handoff-link)
- [Appendix D — Where to read deeper](#appendix-d--where-to-read-deeper)

---

## 1. Mission & Stakeholders

### Mission 📌

Single Brain is a **searchable knowledge index of CAIO client engagement metadata** — who met whom, when, what topic, with what artifacts produced — with a **manually-gated promotion step** before any record becomes queryable. It ingests signals from Google Meet recordings, Fathom call transcripts, Google Calendar events, Drive documents, GHL CRM, Slack channels, Gmail threads, and Notion projects, normalizes them onto a shared `client_id` keyspace, and stores them in BigQuery (audit trail) + Pinecone (semantic search) + Drive (artifact custody).

It is **not** an AI note-taker, transcription service, or content summarizer. Recording content stays with the original organizer (canonical) or external organizer (metadata-only); the index captures *that the meeting happened, who was there, and what it concerned* — not *what was said*. Phase 2 introduces an agent ecosystem (Intake, Handoff, Assignment, etc.) that synthesizes the index into operational recommendations.

### Stakeholders 📌

| Role | Name / handle | Authority | What they decide |
|------|---------------|-----------|------------------|
| CEO / PTO | Chris (`askai@chiefaiofficer.com`) | Executive sponsor + technical authority | Ship gates, scope decisions, deviation overrides, PRD direction, architecture trade-offs |
| Head of Operations | Ramona Kokenberger | SOP authority | Recording SOP §3-5, retention policy, Art. 17 DSAR handling, Drive folder governance |
| Project Manager | Patricia | Promotion gate authority | Manual approve/reject of every ingested meeting before it enters the queryable namespace; metadata-only consumption UX design |
| CAIO staff | 25+ user accounts via DWD | Workflow targets | Their meetings are subjects of ingestion; they participate in (don't operate) the system |
| Retainer clients | Variable | Out-of-band | Subjects of the index; future Phase 2+ may surface portfolio dashboards to them |
| Engineering delivery | Claude Code (Opus 4.7) | Implementation | Drafts plans, executes R1/R2/R3 reviews, applies atomic n8n changes via the `n8n-direct` MCP |

### Decision-authority model 📌

- **Architecture / engineering trade-offs**: Chris (PTO) decides. Compensating controls go in [`SOP_Deviations.md`](SingleBrain_SOP_Deviations.md).
- **Compliance scope and regulation interpretation**: Chris + Ramona co-sign.
- **Promotion gate UX and metadata-only consumption design**: Patricia leads.
- **Verification rounds (R1/R2/R3/R7)**: Claude executes; Chris signs off when results are mixed.

---

## 2. Workflow Inventory

📌 **stable structure** — but per-workflow live status changes; *for current status verify against [latest handoff](SingleBrain_Handoff_2026_04_25.md) Current State Dashboard*.

| WF | Source | Cadence | Match key | Status (Apr 25) 🔄 | Plain-English purpose |
|----|--------|---------|-----------|--------------------|----------------------|
| **WF-01** | GHL (HighLevel CRM) | 30 min poll | Custom `client_id` | ✅ Live | Pull contacts + deal notes; baseline of "who are our clients" |
| **WF-02** | Fathom transcript bot | Webhook | Email → GHL | ⏳ DNS fix pending (single-node `api.fathom.video` NXDOMAIN; see [§30 of active plan](../reports/provide-clarity-what-s-the-splendid-journal.md)) | Ingest call transcripts + AI summary; opt-in alternative to Meet for retainer clients |
| **WF-03** | ClickUp | — | — | ❌ Deferred (no historical data) | — |
| **WF-04** | Slack | 30 min poll | Channel name `#client-*` | ✅ Live | Ingest team collaboration signals per client |
| **WF-05** | Google Drive | Webhook | Folder path `/Clients/[GHL_ID]_[Name]/` | ✅ Spec ready | Ingest deal notes, SOWs, session notes |
| **WF-06** | HUB learning platform | 6 AM daily | `client_id` | ⏳ API investigation | Client activity (logins, video completions) |
| **WF-07** | Google Calendar | Push trigger | Attendee email → GHL | ✅ Live (joshdelos@ OAuth) | Meeting invites + attendance signals |
| **WF-08** | Health Monitor | 7 AM daily | N/A | ✅ Spec ready | Daily alert summary across all sources |
| **WF-09** | Gmail | 15 min poll | Email → GHL | ⏳ Phase 2 gate (Week 6) | CAIO ↔ client email threads |
| **WF-10** | Notion | 15 min poll | `client_id` DB property | ✅ Spec ready | Project status + internal wiki |
| **WF-11** | Google Meet recordings | 30 min poll | Email + DWD Drive routing | ✅ **Live** + Path Z stable since 2026-04-22 | Discover meetings, route recordings to teams@ Drive, ingest metadata, quarantine in `caio-pending-review` |
| **WF-12** | Calendar event watcher | 3 min poll | Admin Directory enumeration | ✅ Live | Add `teams@` as co-attendee for SOP compliance + audit |
| **WF-13** | Gemini Notes | 15 min (projected) | Organizer folder navigation | ⏳ Post-Phase-C design | Ingest AI-generated meeting notes |

### Activation phases 📌

- **Phase A (live since 2026-04-20)**: WF-01, WF-04, WF-07, WF-08, WF-11, WF-12, plus Query Interface subworkflow, WF-11b Approve/Reject promotion webhook, WF-BQ-Audit-Insert.
- **Phase 2 (Apr 27 ship target)**: 15-op atomic patch to WF-11 Nodes 4/6/8/12 for `pending_classification` + `calendarEventId` propagation. *(Plan: [phase-2-atomic-prespec.md](../reports/phase-2-atomic-prespec.md); R1 applied; R2 ⏳ Apr 26; R3 ⏳ Apr 27.)*
- **Phase 2+ (May+)**: WF-02 (after DNS fix), WF-09, WF-06, agent ecosystem (Intake/Handoff/Assignment/Preparation/Monitor/Learning/World), Slack-bot metadata-consumption surface.
- **Phase 2++**: WF-10, WF-13, portfolio dashboard.

---

## 3. Data Surfaces & Ownership Boundaries

📌

### BigQuery — `single_brain_audit` dataset (project `high-bee-492616-f4`)

| Table | Purpose | Lifecycle |
|-------|---------|-----------|
| `query_audit` | GDPR Art. 30: every agent query (agent_name, clearance, query_text, result_count, queried_at) | 90-day partition expiration |
| `conference_ledger` | WF-11 state machine: one row per (conferenceId, recording_file_id) per state transition (`discovered` → `recording_fetched` → `drive_copied` → `ghl_matched` → `embedded` → `promoted` / `exempt` / `failed`) | 90-day TTL; reconciliation sweep diffs against this |
| `pending_classification` | Retry queue: meetings awaiting WF-12's `sb_category` tag; flagged with `sb_reclassify_pending: true` for later correction (G3 resolution) | 90-day TTL |

All tables: **Location US** (matches Pinecone `us-east-1`), **partition on date**, **cluster** by agent/namespace (audit) or `conference_id` (ledger).

**Streaming-insert constraint** *(load-bearing)*: BigQuery `tabledata.insertAll` ignores column `DEFAULT` values entirely. Every NOT NULL field must be explicit in the row payload — see CLAUDE.md n8n MCP gotchas.

### Pinecone — `single-brain` index (1536-dim, cosine)

| Namespace | Who writes | Who reads | What's in it |
|-----------|-----------|-----------|--------------|
| `caio-pending-review` | WF-11, WF-02 | **No agents** (deliberately blocked) | Quarantine: every meeting/transcript lands here first |
| `caio-engagements` | WF-11b (post-promotion), WF-07, WF-04, WF-05, WF-10 | Agents per clearance tier | Queryable canonical + metadata-only records |
| `caio-unmatched` | WF-02 (no GHL match), WF-04 (unknown channel), WF-09 | Compliance/ops only | Long-term orphan log (DSAR audit trail) |

**Metadata contract per record** *(load-bearing for cross-source join + DSAR delete-by-email)*:
- `meeting_cluster_id` = `conferenceId` (joins recording + transcript + notes for one meeting)
- `participant_emails[]` (Pinecone `$in` filter for DSAR cascade delete)
- `sensitivity` derived from `sb_category`; missing → fail-closed to `restricted` (never default to `internal`)
- `source`, `record_type`, `domain`, `match_confidence`, `match_method` (audit fields)

### Google Drive — `teams@chiefaiofficer.com` Drive

```
/Meet Recordings/
  /[ClientName]/        ← WF-11 routes recordings (canonical path)
  /Unmatched/           ← no GHL match or orphan state
/Clients/
  /[GHL_ID]_[ClientName]/   ← WF-05 webhook on file create/modify
    FORM-001_Intake.docx    → domain=deal_note, sensitivity=internal
    FORM-003_Assessment.docx → domain=document, sensitivity=internal
    SOW.docx                 → domain=document, sensitivity=restricted
    Session Notes/
/System/Prompts/        ← agent prompt version control
```

**Drive ACL routing constraint** *(load-bearing — root cause of the Apr 21–23 incident chain)*: Drive's `transferOwnership` parameter is **silently ignored on `files.copy`** — valid only on `files.update` and `permissions.create`. Recording copies always land in the *requester's* Drive, not the destination's. WF-11 Node 10 copies as the recording organizer → if organizer ≠ teams@, copy lands in organizer's Drive → Node 13 PATCH to teams@ folder fails 403 (teams@ has no edit permission on organizer-owned file). **Resolution (Path Z)**: if non-teams@ organizer, skip Drive routing → ingest metadata-only. See [§5 of active plan](../reports/provide-clarity-what-s-the-splendid-journal.md) for the full root-cause trace.

### Source systems (read-only consumers)

| System | Owner | What SB reads | Never touched |
|--------|-------|---------------|---------------|
| GHL | Sales + CAIO | Contacts, deals, custom `client_id` field | User accounts, permissions |
| Slack | Team | Channel messages + thread structure (client channels only) | File attachments, user IDs |
| Fathom | Sales team | Transcript + AI summary (webhook delivery only; HMAC-verified) | Raw audio |
| Gmail | CAIO staff | Client-facing threads only | Personal 1-on-1s, non-client mail |
| Calendar (DWD) | CAIO users | Event metadata + attendee lists | Event body / descriptions |
| Meet (DWD) | CAIO users | Recording metadata + space resource | Recording binary content |
| Notion | Team | Pages with `client_id` property | Pages without one (unless domain=build) |
| HUB | Vendor | Activity metrics | User PII |

**Mutation rights**: Single Brain writes only to its own surfaces (BQ, Pinecone, teams@ Drive). It does not modify GHL records, Slack messages, Gmail threads, or Calendar events *except* WF-12 PATCHes Calendar events to add `teams@` attendee and inject consent disclosure into FUTURE event descriptions only.

---

## 4. Identity Model & Entitlements

📌

### Service account

- **Email**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
- **GCP project**: `high-bee-492616-f4` *(billing linked — required for BQ streaming insert; sandbox tier returns misleading 403 PERMISSION_DENIED that's actually billing)*
- **Impersonation target**: `joshdelos@chiefaiofficer.com` (Super Admin) via JWT `sub` claim
- **IAM role on `single_brain_audit` dataset**: BigQuery Data Editor (uses SA-IAM directly; not DWD)

### Canonical 11 DWD-granted scopes

*(verified empirically 2026-04-23 via Meet API probe; see [`reference_dwd_scope_list.md`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\reference_dwd_scope_list.md) and CLAUDE.md "DWD granted-scope list" section. Verify against [GCP Quota Audit](SingleBrain_GCP_Quota_Audit.md) before any scope change.)*

| # | Scope | Used by | Notes |
|---|-------|---------|-------|
| 1 | `admin.directory.user.readonly` | WF-12 user enumeration | 1 call/cycle × 480 cycles/day = 480 qpd (20% of 2,400 limit; **most constrained**) |
| 2 | `calendar` | WF-12 PATCH | Read+write |
| 3 | `calendar.events` | WF-12 PATCH | Narrower variant — DWD requires exact-match grant of #2 OR #3 |
| 4 | `calendar.events.readonly` | WF-11 discovery | Readonly |
| 5 | `meetings.space.created` | Reserved | — |
| 6 | `meetings.space.readonly` | Future WF-13 + Meet API probe | — |
| 7 | `meetings.space.settings` | Reserved | — |
| 8 | `cloud-platform` | BQ via DWD (broad — prefer SA-IAM) | — |
| 9 | `openid` | OIDC token | — |
| 10 | `userinfo.email` | OIDC email claim | — |
| 11 | `drive` (FULL) | WF-11 Node 10 copy + Node 13 PATCH | `drive.readonly` and `drive.file` are NOT granted |

**Denied scopes** (cause 401 at token exchange before the target API ever sees the request): `drive.readonly`, `drive.file`, `documents.readonly`, `docs`, `bigquery.readonly` (for DWD; SA-IAM is separate).

**DWD scope-matching rule** *(load-bearing)*: the JWT `scope` claim must match a granted scope **exactly**. Asking for a narrower variant (e.g., `drive.readonly` when only `drive` is granted) returns 401 — the target API never sees the request. Always use the broadest granted variant.

### Two-layer Meet API entitlement constraint

*(empirically verified 2026-04-23; see [`feedback_dual_probe_structural_blocker.md`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\feedback_dual_probe_structural_blocker.md))*

| Operation | Cross-tenant resolvable? | Implication |
|-----------|--------------------------|-------------|
| `spaces.get(meetingCode)` | ✅ Yes — anyone with the code can fetch the Space resource + opaque space name | Returns metadata only; not artifacts |
| `conferenceRecords.list` | ❌ Organizer/host-filtered per-record — non-organizer attendees see 0 records even when verifiably present | **External-organized meetings cannot be enumerated by attendee-initiated probes** |
| `transcripts.entries` | ❌ Meet-scoped but requires upstream `conferenceRecord` (organizer-gated) | Meet-scoped bypass is moot for cross-tenant |
| `smartNotes` + `recordings` | ❌ Resolve to Drive `documentId` / `fileId` → route through Drive ACL | Organizer or `teams@` must have Drive access |

**Why this matters**: external-organized meetings (Frazer Bilt hosting, CAIO attending) are **structurally unreachable for content extraction via DWD** — not because of a config bug. The dual-probe pattern ([Path W Drive ACL] + [Path M Meet API], both RED) confirmed it as architecture, not unlucky fixture. This is the foundation of the §6 coverage tier model.

---

## 5. Compliance Frame

📌

### Regulations in scope

- **GDPR** — EU data subjects (some CAIO clients have EU presence)
- **CalECPA** — California electronic communications (applies to California-resident CAIO staff and Fathom bot transcript analysis)
- **BIPA** — Illinois biometric (considered; not primary driver since SB indexes metadata, not biometric data)

### Control matrix

| Control | Implementation | Owner | Where to verify |
|---------|----------------|-------|-----------------|
| **GDPR Art. 6(1)(f) Legitimate Interests** | LIA drafted; demonstrates proportionality of automation vs manual synthesis burden | Chris + Ramona co-sign | [`SingleBrain_LIA_2026.md`](SingleBrain_LIA_2026.md) |
| **GDPR Art. 17 (Right to Deletion)** | Pinecone batch delete by `participant_emails $in` filter; cascade via `meeting_cluster_id`. BQ rows kept (regulatory retention requirement); deletion request *itself* logged | Ramona | [`SingleBrain_FirstData_Validation_Runbook.md`](SingleBrain_FirstData_Validation_Runbook.md) §5 (narrower DSAR Drive scope applied 2026-04-23) |
| **Data retention** | BQ: 90-day TTL on operational tables, 7-year on regulatory audit; Pinecone: lifetime of engagement; Drive: per SOP | Ramona | Phase 2 TTL details still pending |
| **Recording consent** | SOP §4.3 requires co-host (WF-12 enforces by adding teams@); recordings auto-store in teams@ per SOP §3; consent disclosure injected into FUTURE event descriptions only | Ramona (SOP) + Patricia (Fathom variant) | A6 consent disclosure drafted 2026-04-23 |
| **PM review gate** *(critical control)* | Every meeting waits in `caio-pending-review` until Patricia clicks Approve/Reject (Slack HMAC-verified) — zero automatic promotion | Patricia | WF-11b promotion webhook |
| **Audit trail** | Append-only BQ `conference_ledger` + `query_audit`; immutable | System | Section 3 above |
| **Legal/HR exclusion** | WF-11 tags meetings with legal@ / hr@ attendees, performance-review titles, attorney-client, disciplinary as `sb_exempt_reason: legal_or_hr` → never embedded | Chris (WF-11 logic) | WF-11 Node tagging |

### SOP Deviations register

A deliberate-deviation log lives at [`SingleBrain_SOP_Deviations.md`](SingleBrain_SOP_Deviations.md). **As of 2026-04-25**: 4 active deviations (#1 ops-alerts posting, #2 Phase B freeze waiver, #3 Track 1 v2a edge severance, #4 Path Z + §20.4 Option B), plus a `#0` template. A **Deviation #5** (Phase 2 atomic patches) is pre-drafted, awaiting R2/R3 sign-off.

Each entry logs: SOP section affected, prior recommendation, override authority, compensating controls, reversal path, re-review cadence. This is the artifact that makes "we knew, we decided, here's why" defensible to a GDPR/SOX auditor.

### R7 — privacy-compliance verification round

Any change touching PII scope, consent boundary, or DSAR path requires a 4th review round (R7) executed by the [`privacy-compliance-checker`](.claude/agents/privacy-compliance-checker.md) agent in addition to the standard R1/R2/R3. Catches CalECPA/BIPA/GDPR surface (DSAR Drive paths, informed-notice wording, controller-scope) that the engineering reviews miss. *(See §7 for the full R-round model.)*

---

## 6. Coverage Tiers

📌 *(empirically derived 2026-04-23; coverage fractions infrequently mutate — re-measured per quarter or after major source addition)*

A 30-day sample of 312 CAIO meetings (executed 2026-04-23) produced this distribution. **The tier boundaries are product-constraint design, not coverage gaps.**

### Tier 1 — Canonical (92.6%)

- **Full content + metadata indexed**
- Either (a) CAIO hosts the call (recording in teams@ Drive, content fully accessible) or (b) calendar-ID-organizer with CAIO attendee per §20.4 Option B fallback (live Apr 23)
- **Why accessible**: CAIO controls the organizer slot or §20.4 fallback derives metadata from CAIO-side Calendar
- **What's queryable**: title, attendees, date, transcript, smart notes, summary, semantic embeddings — full Pinecone semantic search

### Tier 2 — Metadata-only (2.6%)

- **Title + date + attendees only; no content**
- External organizer (Frazer Bilt, Paul Jacobson, etc.) WITH CAIO attendee → recording lives in external organizer's Drive (single-tenant auth wall) → Meet API `conferenceRecords.list` is organizer-gated → empirically zero records returned for attendee
- **Why architecturally bounded**: see §4 "two-layer Meet API entitlement constraint." There is no DWD bypass; this is product design, not a bug.
- **What's queryable**: "meetings with paul@gouldconstruction.com", "meetings last week", "external-hosted meetings," title keyword search
- **What's NOT queryable**: "what did we discuss about pricing?", "did we commit to a deliverable?", semantic search on content
- **Phase 2+ workarounds**: Fathom bot opt-in (records transcript separately) for retainer clients; Phase D explicit consent flow (ask external org to share recording back to CAIO) for higher-value engagements

### Tier 3 — Out-of-scope (4.8%)

- **External meetings; CAIO did not participate**
- External organizer + zero CAIO attendees → meeting visible in CAIO's calendar tree only via shared calendar IDs → CAIO not a party → not ingested by design
- **Why excluded**: no compliance obligation to capture; organizer owns recording and consent

### Implication for product strategy

Phase 2 (Fathom bot + Shared Drive migration) targets the **2.6% metadata-only slice**, not a large coverage gap. The 92.6% canonical tier already covers the substantive majority. Engineering ROI must be evaluated against this slice size — at <3% of pipeline, the metadata-only product-constraint design is right-sized. *(See §25.9.3 of [active plan](../reports/provide-clarity-what-s-the-splendid-journal.md) for the ratification trail.)*

---

## 7. Operating Model

📌

### Handoff cadence

- **Pattern**: latest dated [`SingleBrain_Handoff_YYYY_MM_DD.md`](SingleBrain_Handoff_2026_04_25.md) supersedes all prior handoffs
- **Frequency**: ~daily during active sprints; ~weekly during steady-state
- **Authority**: handoff is the source of truth for current node IDs, schema state, in-flight work, and ship readiness — **always read latest before assuming any "current state" claim in this doc or CLAUDE.md**

### Plan lifecycle

```
Need identified
  ↓
New plan drafted in reports/ with random-3-word filename
  (e.g., reports/provide-clarity-what-s-the-splendid-journal.md)
  ↓
Pre-spec (atomic change list) drafted in reports/ if needed
  ↓
R1 — subagent review (code mechanics)
  ↓
R2 — Codex co-validate (architecture, staff-engineer review)
  ↓
R3 — subagent pre-apply check (concrete MCP payload audit)
  ↓
[R7 — privacy-compliance-checker, if PII-touching]
  ↓
Atomic apply via n8n-direct MCP (single update_partial_workflow call)
  ↓
Smoke test on real meeting data
  ↓
Outcome logged in next handoff
```

### Verification rounds

| Round | Trigger | Tool | Reviewer | Catches |
|-------|---------|------|----------|---------|
| **R1** | Code/n8n modification | [`Subagent Verification`](.claude/skills/Subagent%20Verification/SKILL.md) skill | Fresh-eyes subagent | Implementation bugs, validation gaps, credential persistence, retry settings |
| **R2** | Plan changes | `/co-validate` (Codex via MCP) | Staff engineer / architect persona | Architectural soundness, data-model grain, transaction boundaries, rollout posture |
| **R3** | Pre-apply on concrete MCP payload | `Subagent Verification` (resolver round) | Subagent + manual orchestrator | Topology pre-read, node-output shape mismatches, junction guard-clauses |
| **R7** | PII / consent / DSAR scope changes | [`privacy-compliance-checker`](.claude/agents/privacy-compliance-checker.md) agent | Compliance reviewer | CalECPA/BIPA/GDPR surface (DSAR Drive paths, notice wording, controller-scope) |

**Saved feedback**: [`feedback_verification_loops.md`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\feedback_verification_loops.md) — the 3-round cascade is **required, not optional**. R1 alone in 2026-04-16 missed silent data loss + PII leak that R3 caught. Cost of skipping: empirically high.

### Compliance-specific reviews

- [`single-brain-plan-reviewer`](.claude/agents/single-brain-plan-reviewer.md) — validates WF changes against active plan constraints (M1–M6 consensus, N1–N10 gaps, G1–G3 resolutions, D1–D2 decisions). Run after implementing any WF-11/WF-12/WF-13 change.
- [`privacy-compliance-checker`](.claude/agents/privacy-compliance-checker.md) — see R7 above.

### Diagnostic discipline

When a Slack alert or health report suggests a node failure: **inspect that node's last execution via `n8n_executions` FIRST** before inferring causation from aggregate health metrics. Live per-node response body is authoritative; workflow-level health correlations are speculative. Saves 30+ minutes of wrong-direction investigation. *(Codified in CLAUDE.md "Diagnostic order for WF failures.")*

### Phase splitting

When verification reveals one feature needs invasive existing-node edits but others don't, **split scope**. Ship the additive-only phase first; defer the invasive phase to a separate plan after the first proves stable. *(Codified in CLAUDE.md "Phase splitting.")*

### Commit discipline

**One file per commit** (CLAUDE.md "Git Commit Rules"). If `README.md`, `claude-subagents.md`, and a skill file all change → 3 separate commits with file-specific messages. Makes git history reviewable, revertable, cherry-pickable.

---

## 8. Claude Code Surface

⚙️ **This is the primary lookup surface when extending the project.**

### 8.1 Skills inventory (22 total)

📂 [`.claude/skills/`](../.claude/skills/)

| Name | Scope | Purpose |
|------|-------|---------|
| **n8n-workflow-validator** | SB | Validates n8n workflows against ~11 operational constraints (sendUpdates, DWD targets, Pinecone metadata, sensitivity derivation, namespace routing, recording exemptions, consent injection, idempotency). Auto-fires on n8n MCP modifications. |
| **Subagent Verification** | SB | The R1/R2/R3 review-loop skill. Spawns fresh-eyes subagents for code review, architecture review, pre-apply integration check. |
| **sb-clarity** | SB | Generate non-technical CEO status briefing (current state, what's developing, end-user impact, milestones). `/sb-clarity` |
| **sb-eow** | SB | Generate engineering Estimate of Work for week-ending Friday. Writes `docs/SingleBrain_EOW_YYYY_MM_DD.md`. `/sb-eow` or `/sb-eow YYYY-MM-DD` |
| **wf-status-checker** | SB | Workflow health check (likely used by health monitor / WF-08) |
| **presentation** *(folder)* | SB | Three substyles for presentation styling — used by `presentation-curator` agent only |
| **Multi-Chrome Agent Workspace** | General | Orchestrate 1–5 parallel Chrome browsers (chrome-agent-1..5, ports 9223–9227); shared `chat.md` coordination file |
| **Multi-Agent Chrome Agent Skill** | General | Coordination layer for Multi-Chrome Agent Workspace |
| **agent-browser** | General | Browser automation CLI for E2E testing / scraping |
| **GEMINI (Self-Modifying)** | Community | Self-correcting rules engine; appends rule corrections from feedback; higher-numbered wins on conflict |
| **karpathy-guidelines** | Community | Behavioral guidelines (pause-before-output, systematic thinking) |
| **Model Chat Skill** | Community | Spawn 5+ Claude instances in parallel for multi-model comparison |
| **Multi-Agent MCP Orchestration** | Community | MCP-based agent coordination |
| **Agent-Chatrooms** | Community | Multi-agent discussion framework |
| **Prompt Contracts** | Community | Contract-style prompt patterns |
| **Reverse Prompting** | Community | Reverse-engineering prompt techniques |
| **Stochastic Multi-Agent Consensus** | Community | Voting/consensus pattern for multi-agent decisions |
| **Video-to-Action via Gemini Passthrough** | Community | Use Gemini as video analysis → executable steps |
| **time-skill** | General | Display current time in configurable timezone |
| **weather-fetcher** | General | Open-Meteo API fetch instructions |
| **weather-svg-creator** | General | SVG weather card visualization |
| **workspace-cleanup** | General | Project workspace cleanup utility |

**Special callouts** for extension work:
- **`n8n-workflow-validator`**: when adding a new constraint to live workflows, *first* register it as a C-rule in this skill so future workflows enforce it.
- **`Subagent Verification`**: when adding a new verification round (e.g., R8 security), extend the skill's loop spec rather than creating a parallel skill.
- **`sb-clarity` / `sb-eow`**: the natural place to extend status-reporting logic. Both follow a section-based template; new sections can be added per Patricia / Ramona / Chris audience.

### 8.2 Agents inventory (6 top-level + 5 nested)

📂 [`.claude/agents/`](../.claude/agents/)

| Name | Scope | Purpose |
|------|-------|---------|
| [`single-brain-plan-reviewer`](.claude/agents/single-brain-plan-reviewer.md) | SB | Post-implementation plan-compliance reviewer (M1–M6, N1–N10, G1–G3, D1–D2). Voice hooks. Sonnet, max 12 turns. |
| [`privacy-compliance-checker`](.claude/agents/privacy-compliance-checker.md) | SB | R7 privacy/legal reviewer for meeting workflows (CalECPA/BIPA/GDPR/CCPA). Voice hooks. Sonnet, max 10 turns. |
| [`presentation-curator`](.claude/agents/presentation-curator.md) | SB | **Mandatory** for ALL presentation updates per [`.claude/rules/presentation.md`](.claude/rules/presentation.md). Maintains slide structure, journey-bar levels, numbering. Loaded with 3 presentation skills. |
| [`development-workflows-research-agent`](.claude/agents/development-workflows-research-agent.md) | General | Research agent for development workflow best practices |
| [`time-agent`](.claude/agents/time-agent.md) | General | Time-based scheduling agent (pairs with time-skill) |
| [`weather-agent`](.claude/agents/weather-agent.md) | General | Weather fetching agent (pairs with weather-fetcher skill) |

**Nested workflow research agents** at `.claude/agents/workflows/best-practice/`: `workflow-claude-commands-agent.md`, `workflow-claude-settings-agent.md`, `workflow-claude-skills-agent.md`, `workflow-claude-subagents-agent.md`, `workflow-concepts-agent.md`. Used by the `/workflows:*` commands to research and update best-practice docs in this repo.

### 8.3 Commands inventory (2 top-level + 6 nested)

📂 [`.claude/commands/`](../.claude/commands/)

| Name | Scope | Purpose |
|------|-------|---------|
| `/time-command` | General | Display current time |
| `/weather-orchestrator` | General | Demo orchestration: weather-fetcher + weather-svg-creator (the public best-practice example) |

**Nested at `.claude/commands/workflows/`**: `/workflows:development-workflows`, `/workflows:best-practice:workflow-claude-commands`, `/workflows:best-practice:workflow-claude-settings`, `/workflows:best-practice:workflow-claude-skills`, `/workflows:best-practice:workflow-claude-subagents`, `/workflows:best-practice:workflow-concepts`. These maintain the public README's CONCEPTS / DEVELOPMENT WORKFLOWS tables.

**Note**: there is no `/sb-*` command yet — `sb-clarity` and `sb-eow` are skills invoked by name, not commands.

### 8.4 Hooks

📂 [`.claude/hooks/`](../.claude/hooks/) — cross-platform sound notification system (15+ hook events).

- **Configured events** (per [`.claude/settings.json`](../.claude/settings.json)): PreToolUse, PostToolUse, UserPromptSubmit, Notification, Stop, SubagentStart, SubagentStop, PreCompact, SessionStart, SessionEnd, Setup, PermissionRequest, TeammateIdle, TaskCompleted, ConfigChange.
- **Handler**: [`scripts/hooks.py`](../.claude/hooks/scripts/hooks.py).
- **Configuration layers**: [`config/hooks-config.json`](../.claude/hooks/config/hooks-config.json) (team-shared) overridden by `config/hooks-config.local.json` (personal, git-ignored).
- **Sounds**: organized under [`sounds/<event>/`](../.claude/hooks/sounds/), generated via ElevenLabs TTS.
- **Special handling**: git commits trigger `pretooluse-git-committing` sound.
- **Disable**: set `"disableAllHooks": true` in `.claude/settings.local.json`.
- **`single-brain-plan-reviewer` and `privacy-compliance-checker`** declare additional `voice-hook-agent` PreToolUse + Stop hooks in their YAML frontmatter.

### 8.5 Rules

📂 [`.claude/rules/`](../.claude/rules/)

| File | Glob | Purpose |
|------|------|---------|
| [`markdown-docs.md`](.claude/rules/markdown-docs.md) | `**/*.md` | Doc standards: relative links only, hierarchical headings, tables for comparisons, `best-practice/`/`reports/`/`tips/`/`implementation/` folder discipline |
| [`presentation.md`](.claude/rules/presentation.md) | `presentation/**` | **STRICT delegation**: ALL presentation updates must go through `presentation-curator` agent — never edit `presentation/index.html` directly |

### 8.6 Memory layer

📂 `~/.claude/projects/e--The-Single-Brain/memory/` (persists across sessions; **always loaded** at session start via `MEMORY.md` index)

**As of 2026-04-25**, 8 saved memories:

**Feedback memories (CEO preferences — load-bearing for any new skill)** *(4)*:

| Name | Lesson |
|------|--------|
| [`feedback_verification_loops`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\feedback_verification_loops.md) | 3-round verification (R1/R2/R3) is mandatory; R3 alone caught silent data loss + PII leak that R1 missed |
| [`feedback_probe_transfer_ownership_first`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\feedback_probe_transfer_ownership_first.md) | For third-party-owned files, API-test `transferOwnership` FIRST (5-min probe) before designing grant-revoke flows |
| [`feedback_promote_categorization`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\feedback_promote_categorization.md) | PM Review Promote: Client vs Internal decided by **topic** not attendee composition; internal-CAIO meetings about client work = `client_fulfillment` |
| [`feedback_dual_probe_structural_blocker`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\feedback_dual_probe_structural_blocker.md) | One RED probe could be unlucky fixture; **two RED probes at different entitlement layers** is architecture. Foundation of §6 coverage tier ratification. |

**Project memories (current operational context)** *(3)*:

| Name | Content |
|------|---------|
| [`project_business_plus_upgrade`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\project_business_plus_upgrade.md) | 2026-04-13 Workspace upgrade reshaped WF-11/WF-13 architecture |
| [`project_phase1_bq_audit`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\project_phase1_bq_audit.md) | 2026-04-16 Wave 2 Items 6+7 Phase 1 live; 6 bugs found + fixed |
| [`project_drive_governance`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\project_drive_governance.md) | Two Drive surfaces; Ramona = Head of Ops, Patricia = PM; classify-then-promote alignment |

**Reference memories (factual lookups)** *(1)*:

| Name | Content |
|------|---------|
| [`reference_dwd_scope_list`](C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\reference_dwd_scope_list.md) | Canonical 11 DWD scopes; `drive.readonly` / `documents.readonly` NOT granted; BQ uses SA-IAM |

**When extending a skill**: read relevant feedback memories first. They encode validated patterns.

### 8.7 Settings hierarchy

Order of precedence (highest wins):

1. `managed-settings.json` (organization MDM) — none configured
2. CLI args — single-session
3. `.claude/settings.local.json` — personal, git-ignored
4. [`.claude/settings.json`](../.claude/settings.json) — team-shared (permissions allowlist for Edit/Write/Bash/MCP, ask-list for destructive ops, custom spinnerVerbs, hooks events)
5. `~/.claude/settings.json` — global personal defaults
6. `hooks-config.local.json` overrides `hooks-config.json`

**Permissions notable detail**: Edit/Write are auto-allowed; destructive Bash (`rm`, `chmod`, `gcloud`, `kill`, package managers, `docker`, `kubectl`, `firebase`) require user approval via the `ask` list.

---

## 9. Structural Constraints & Failure Modes

📌 *(translated from CLAUDE.md "n8n MCP Gotchas" + empirical incident archaeology)*

### Constraints to design around

| Constraint | Architectural lesson |
|------------|---------------------|
| **`executeWorkflow` v1.2 auto-injects `workflowInputs: {value: null}`** which silently breaks workflow lookup | Match the proven WF-11b-Commands pattern exactly: typeVersion 1.2, plain string `workflowId`, no `workflowInputs` field |
| **n8n validation rejects disconnected nodes** | `addNode` + `addConnection` must be a single atomic `update_partial_workflow` call |
| **Subworkflow return value = last terminal node's output** | Adding nodes after a terminal node changes caller contract; use a passthrough Code node (`return [{ json: $('Original Terminal').item.json }]`) to preserve |
| **BigQuery streaming insert ignores column `DEFAULT` values** | Every NOT NULL field must be explicit in the row payload — `tabledata.insertAll` does not apply `DEFAULT CURRENT_TIMESTAMP()` etc. |
| **BigQuery sandbox tier blocks streaming entirely** | Verify the GCP project has billing linked (standard tier) before building streaming-insert features. The 403 PERMISSION_DENIED is misleading — it's billing, not IAM. |
| **gcloud Workspace reauth fails in non-interactive shells** | Bypass via SA JWT through n8n helper workflow for any GCP operation |
| **n8n HTTP Request v4.4 JSON body serialization** | `body: {...}` shorthand with `contentType: "json"` does NOT send JSON — uses form-encoded. Required pattern: `specifyBody: "json"` + `jsonBody: "={\"key\":\"value\"}"` (expression-wrapped stringified JSON). Symptom: "field X required" from APIs even when X is in the body. |
| **Drive API `transferOwnership` param** | Valid only on `files.update` + `permissions.create`; **silently ignored on `files.copy`**. On ownership transfers, `sendNotificationEmail=false` is FORBIDDEN — Drive returns 403. |
| **Credential data redacted on `n8n_manage_credentials get`** | Returns metadata only; actual `data` field never exposed. To discover impersonation/scope config, read the consumer node's `jsCode` (Node 2's JWT builder reveals SA email + scope claim). |
| **DWD scope-matching is binary** | JWT `scope` claim must match a granted scope **exactly**; narrower variants return 401 at token exchange before the target API ever sees the request |
| **Meet API two-layer entitlement** | `spaces.get` cross-tenant OK; `conferenceRecords.list` organizer-gated → external-org meetings unreachable for content via DWD-attendee probes |
| **Permission-propagation eventual consistency** | Editor grant at T=0 may not propagate to grantee's token until T+1s to T+10s. Need Wait node or retry logic between grant (Node 10b) and dependent PATCH (Node 13). |
| **Schema changes via `tables.patch`** | When `bq` CLI breaks or gcloud auth stuck, the SA's `BigQuery Data Editor` role supports `tables.patch` (GET schema → append field → PATCH). No `bigquery.jobs.create` permission needed. |

### Cross-cutting design rules

- **Fail-closed on missing sensitivity**: if `sb_category` is missing, derive `sensitivity = "restricted"` — never default to `"internal"`.
- **Idempotent record IDs**: deterministic IDs like `${conferenceId}:pending` not non-deterministic `Date.now()`-suffixed values. Otherwise retries create dupes.
- **Pre-apply topology read**: before any atomic apply, read live workflow topology — don't trust prior session's belief about node count or edge cardinality.
- **Probe before grant-revoke**: for third-party-owned files, API-test `transferOwnership` first (5-min probe). Cheap; collapses 50% of grant-revoke spec complexity. *(Saved as feedback memory.)*
- **Topic-based promote categorization**: Slack PM Review Promote categorization is by **topic** not attendee composition. Internal-CAIO meeting *about* client work = `client_fulfillment`. *(Saved as feedback memory.)*

---

## 10. Extension Points

⚙️ **CEO's primary use case: "I want Claude to improve / create a skill."**

Each subsection below is a recipe with file paths and conventions.

### 10.1 "I want to improve an existing skill"

**Steps**:

1. **Read the skill** at `.claude/skills/<name>/SKILL.md`. Skills are folders; check for `references/`, `scripts/`, `examples/` subdirectories.
2. **Check feedback memories** (§8.6) for any CEO preference that constrains how this skill should behave. Especially:
   - If the skill touches verification → respect the 3-round R1/R2/R3 cascade
   - If the skill touches PII / consent / DSAR → R7 privacy-compliance-checker round required
   - If the skill outputs CEO-facing content → use plain English, link to authoritative sources for mutable claims
3. **Edit `SKILL.md`**. Frontmatter fields: `name`, `description` (the *trigger*, not a summary — write it for the model: "when should I fire?"), `argument-hint`, `allowed-tools`, `model`, `effort`, `context` (`fork` to isolate in subagent), `agent` (subagent type if forking), `hooks`. *(Full reference: [`best-practice/claude-skills.md`](../best-practice/claude-skills.md).)*
4. **Test the skill** by invoking it via the `Skill` tool or `/skill-name` slash command.
5. **If it touches a live workflow**: run R1/R2/R3 before applying. R7 if PII.
6. **Commit**: one commit for the SKILL.md change. *(CLAUDE.md "Git Commit Rules": one file per commit.)*

### 10.2 "I want to create a new skill"

**Decision tree first**:

- If knowledge to inject into existing context with progressive disclosure → **skill** (`.claude/skills/<name>/SKILL.md`)
- If autonomous actor needing fresh isolated context, custom tools/permissions/model/memory → **subagent** (`.claude/agents/<name>.md`)
- If user-invoked workflow template → **command** (`.claude/commands/<name>.md`)
- *(See [`reports/claude-agent-command-skill.md`](../reports/claude-agent-command-skill.md) for the full reference.)*

**For SB-specific skills**:
- Naming convention: `sb-<purpose>` (e.g., `sb-clarity`, `sb-eow`, hypothetical `sb-deviation-log`)
- Place in `.claude/skills/sb-<purpose>/SKILL.md`
- If it touches n8n workflows → register a constraint check inside [`n8n-workflow-validator`](.claude/skills/n8n-workflow-validator/SKILL.md) rather than duplicating validation logic
- If it generates a status doc → write to `docs/SingleBrain_*.md` (matches existing convention) and follow [`.claude/rules/markdown-docs.md`](.claude/rules/markdown-docs.md)

**Skill frontmatter cheat sheet** (full reference: [`best-practice/claude-skills.md`](../best-practice/claude-skills.md)):

```yaml
---
name: sb-deviation-log
description: When the user wants to log a new SOP deviation with compensating controls. Trigger on /sb-deviation-log or "log a deviation".
allowed-tools: Read, Write, Edit
effort: medium
---
```

**Pattern to follow**: read [`sb-clarity`](.claude/skills/sb-clarity/SKILL.md) and [`sb-eow`](.claude/skills/sb-eow/SKILL.md) as reference implementations. Both are SB-specific status-output skills with section-based templates.

### 10.3 "I want to add a new verification round"

- Extend [`Subagent Verification`](.claude/skills/Subagent%20Verification/SKILL.md) with a new round in the loop spec rather than creating a parallel skill.
- Or create a new agent (modeled on `single-brain-plan-reviewer` or `privacy-compliance-checker`) with explicit hooks + max turns + sonnet model + voice-hook PreToolUse/Stop.
- Document the new round in CLAUDE.md "Single Brain Operations" section under "Verification discipline."

### 10.4 "I want to change documentation conventions"

- Edit [`.claude/rules/markdown-docs.md`](.claude/rules/markdown-docs.md). The glob `**/*.md` makes it apply to every Markdown file.
- If adding a new doc category beyond `best-practice/` / `implementation/` / `reports/` / `tips/` / `changelog/`, document it in the rule.

### 10.5 "I want to add or modify a presentation slide"

**STRICT delegation rule** ([`.claude/rules/presentation.md`](.claude/rules/presentation.md)): always invoke `presentation-curator` via the Agent tool — never edit `presentation/index.html` directly. The curator self-evolves its preloaded skills after each execution to prevent knowledge drift.

```
Agent(subagent_type="presentation-curator", description="...", prompt="...")
```

### 10.6 Cross-reference: "I want to X" → relevant files

| Goal | Read | Edit / create |
|------|------|---------------|
| Improve `/sb-clarity` audience tailoring | [`sb-clarity/SKILL.md`](.claude/skills/sb-clarity/SKILL.md), latest handoff | `sb-clarity/SKILL.md` |
| Add new EOW section to `/sb-eow` | [`sb-eow/SKILL.md`](.claude/skills/sb-eow/SKILL.md), latest EOW under `docs/` | `sb-eow/SKILL.md` |
| Tighten n8n validator constraints | [`n8n-workflow-validator/SKILL.md`](.claude/skills/n8n-workflow-validator/SKILL.md) | `n8n-workflow-validator/SKILL.md` |
| Add a privacy check beyond R7 | [`privacy-compliance-checker.md`](.claude/agents/privacy-compliance-checker.md) | `.claude/agents/privacy-compliance-checker.md` |
| Add a plan-compliance constraint (M-, N-, G-, D-rule) | [`single-brain-plan-reviewer.md`](.claude/agents/single-brain-plan-reviewer.md), latest active plan | `single-brain-plan-reviewer.md` |
| Add a new doc category (e.g., `audits/`) | [`.claude/rules/markdown-docs.md`](.claude/rules/markdown-docs.md) | `.claude/rules/markdown-docs.md` + create the directory |
| Save a new CEO preference / pattern | n/a (auto-memory system writes this on its own when feedback is given) | `~/.claude/projects/e--The-Single-Brain/memory/feedback_<topic>.md` + `MEMORY.md` index entry |
| Add a slide / fix presentation | [`.claude/rules/presentation.md`](.claude/rules/presentation.md), [`presentation-curator.md`](.claude/agents/presentation-curator.md) | (delegate via Agent tool — never edit directly) |
| Add a new workflow source (WF-XX) | [`SingleBrain_Implementation_Plan.md`](SingleBrain_Implementation_Plan.md), [`SingleBrain_Call_Storage_Access_Overview.md`](SingleBrain_Call_Storage_Access_Overview.md) | new plan file in `reports/<3-random-words>.md` → R1/R2/R3 → atomic apply |

---

## Appendix A — Glossary

| Term | Definition |
|------|------------|
| **CAIO** | Chief AI Officer (Chris's company / domain `chiefaiofficer.com`) |
| **DWD** | Domain-Wide Delegation — Workspace mechanism that lets a service account impersonate users via JWT `sub` claim |
| **DSAR** | Data Subject Access Request (GDPR Art. 15 access; Art. 17 deletion) |
| **LIA** | Legitimate Interest Assessment (GDPR Art. 6(1)(f) lawful-basis documentation) |
| **PM** | Project Manager (Patricia) — owns the promotion gate |
| **PTO** | Project Technical Officer (Chris, the CEO, in this context) |
| **PII** | Personally Identifiable Information |
| **CalECPA** | California Electronic Communications Privacy Act |
| **BIPA** | (Illinois) Biometric Information Privacy Act |
| **SOP** | Standard Operating Procedure |
| **WF-XX** | Workflow with the index XX (live in n8n) |
| **R1 / R2 / R3 / R7** | Verification rounds: code (subagent), architecture (Codex), pre-apply (subagent), privacy (privacy-compliance-checker) |
| **Path Z** | The 2026-04-23 architectural decision: skip Drive routing for non-teams@ organizers, ingest metadata-only |
| **Path W / Path M** | Two empirical probes used to establish §6 tier boundaries: W = Drive ACL, M = Meet API |
| **§20.4 Option B** | Calendar-ID organizer fallback path (live since 2026-04-23) |
| **conferenceId** | Google Meet conference identifier; primary join key across recording / transcript / notes |
| **`sb_category`** | Calendar event tag set by WF-12 used to derive sensitivity + namespace routing |
| **`meeting_cluster_id`** | Pinecone metadata field equal to `conferenceId`; enables cross-source DSAR cascade |
| **`caio-engagements` / `caio-pending-review` / `caio-unmatched`** | Pinecone namespace names |
| **Phase A / Phase 2 / Phase 2+ / Phase D** | Activation phases (see §2) |

---

## Appendix B — File Map

| File | Authoritative scope |
|------|---------------------|
| [`CLAUDE.md`](../CLAUDE.md) | Project conventions, n8n MCP gotchas, commit rules, Single Brain Operations summary |
| [`docs/SingleBrain_Implementation_Plan.md`](SingleBrain_Implementation_Plan.md) | Canonical build spec (deep, technical) |
| [`docs/SingleBrain_Handoff_YYYY_MM_DD.md`](SingleBrain_Handoff_2026_04_25.md) | Current execution state — supersession-chain (latest wins) |
| [`docs/SingleBrain_SOP_Deviations.md`](SingleBrain_SOP_Deviations.md) | Deviation ledger (4 active + template as of Apr 25) |
| [`docs/SingleBrain_Call_Storage_Access_Overview.md`](SingleBrain_Call_Storage_Access_Overview.md) | Data surfaces (Drive, BQ, Pinecone) and access boundaries |
| [`docs/SingleBrain_GCP_Quota_Audit.md`](SingleBrain_GCP_Quota_Audit.md) | GCP project layout, SA, DWD grants, quota utilization |
| [`docs/SingleBrain_LIA_2026.md`](SingleBrain_LIA_2026.md) | Legitimate Interest Assessment (GDPR Art. 6(1)(f)) |
| [`docs/SingleBrain_FirstData_Validation_Runbook.md`](SingleBrain_FirstData_Validation_Runbook.md) | Production gating procedure + Art. 17 DSAR runbook §5 |
| [`docs/SingleBrain_EOW_YYYY_MM_DD.md`](.) | Weekly Estimate of Work (generated by `sb-eow` skill) |
| [`reports/<3-words>.md`](../reports/provide-clarity-what-s-the-splendid-journal.md) | Active planning docs (random-word filenames) |
| [`reports/phase-2-atomic-prespec.md`](../reports/phase-2-atomic-prespec.md) | Phase 2 atomic-change pre-spec (R1-applied) |
| [`reports/metadata-only-consumption-ux.md`](../reports/metadata-only-consumption-ux.md) | Metadata-only Slack-bot UX design spec |
| `~/.claude/projects/e--The-Single-Brain/memory/MEMORY.md` | Auto-memory index (always loaded at session start) |
| [`.claude/settings.json`](../.claude/settings.json) | Team-shared settings (permissions, hooks events, spinner verbs) |
| [`.claude/rules/`](../.claude/rules/) | Glob-scoped behavior rules |
| [`.claude/skills/`](../.claude/skills/) | 22 skills |
| [`.claude/agents/`](../.claude/agents/) | 6 top-level agents + 5 nested |
| [`.claude/commands/`](../.claude/commands/) | 2 top-level commands + 6 nested workflows |
| [`.claude/hooks/`](../.claude/hooks/) | Cross-platform sound hook system |

---

## Appendix C — Latest handoff link

The current handoff is [`docs/SingleBrain_Handoff_2026_04_25.md`](SingleBrain_Handoff_2026_04_25.md). Always update this appendix entry when superseded; or just `Glob docs/SingleBrain_Handoff_*.md` to find the newest by name.

---

## Appendix D — Where to read deeper

| Topic | Drill-down source |
|-------|-------------------|
| Coverage tier ratification (§6) | §25.9.3 + §25.9.8 of [`provide-clarity-what-s-the-splendid-journal.md`](../reports/provide-clarity-what-s-the-splendid-journal.md) |
| Phase 2 atomic patch list | [`reports/phase-2-atomic-prespec.md`](../reports/phase-2-atomic-prespec.md) |
| Metadata-only consumption UX | [`reports/metadata-only-consumption-ux.md`](../reports/metadata-only-consumption-ux.md) |
| WF-02 Fathom DNS Path A/B | §30 of [`provide-clarity-what-s-the-splendid-journal.md`](../reports/provide-clarity-what-s-the-splendid-journal.md) |
| Path Z architectural decision | §5 + §20.4 of [`provide-clarity-what-s-the-splendid-journal.md`](../reports/provide-clarity-what-s-the-splendid-journal.md) |
| n8n MCP gotchas (full list) | "n8n MCP Gotchas" section of [`CLAUDE.md`](../CLAUDE.md) |
| Skill / agent / command frontmatter reference | [`best-practice/claude-skills.md`](../best-practice/claude-skills.md), [`best-practice/claude-subagents.md`](../best-practice/claude-subagents.md), [`best-practice/claude-commands.md`](../best-practice/claude-commands.md) |
| Settings hierarchy + permissions | [`best-practice/claude-settings.md`](../best-practice/claude-settings.md) |
| GDPR Art. 17 DSAR procedure | §5 of [`SingleBrain_FirstData_Validation_Runbook.md`](SingleBrain_FirstData_Validation_Runbook.md) |
| Memory system structure | "auto memory" section of system instructions; live at `~/.claude/projects/e--The-Single-Brain/memory/` |

---

*End of doc. To suggest improvements, edit this file directly and bump the `Last updated` line.*
