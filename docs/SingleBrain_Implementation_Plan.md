# Single Brain Implementation Plan

**Project**: ChiefAIOfficer.com -- Single Brain Intelligence Layer
**Source PRD**: `docs/superpowers/specs/2026-04-06-single-brain-prd.md`
**Build Spec**: `docs/SingleBrain_Build_Specification.pdf`
**Supplemental Advisory**: `docs/SingleBrain_Supplemental_Technical_Advisory.pdf`
**Tooling**: Claude Code skills + n8n MCP
**Date**: April 2026

---

## How to Use This Document

This is the step-by-step implementation guide. The PRD defines *what* and *why*. This document defines *how* and *when*. Every task references its PRD section. The companion Task Board (`docs/SingleBrain_Task_Board.md`) provides a checkbox-trackable version of this plan.

---

## Pre-Build: Day 0 (Before Week 1 Begins)

### Resolved Decision: Embedding Model

**Model**: OpenAI `text-embedding-3-small` (1536 dimensions, $0.02/1M tokens)
**Action**: The Build Spec's Claude Messages API embedding code is superseded. All workflows use `{{$env.EMBEDDING_ENDPOINT}}` pointing to `https://api.openai.com/v1/embeddings`. Do not implement the Claude embedding workaround under any circumstances.

### CEO Sign-Off

Chris (CEO) must review and approve the PRD before build begins. This is a hard gate.

---

## Week 1: Decisions + Infrastructure

### Days 1-2: Hard Gates + Time-Boxed Decisions

**Hard Gates (must complete before code):**

| # | Task | How | Verification |
|---|------|-----|-------------|
| 1 | Create Pinecone index + namespaces | `app.pinecone.io` → Create Index: name=`single-brain`, dim=1536, metric=cosine, pod=p1.x1. Create primary namespace `caio-engagements` and quarantine namespace `caio-unmatched`. | Both namespaces visible in Pinecone dashboard |
| 2 | Store Pinecone credentials in n8n | Settings → API Keys → copy key + environment + host URL. Create n8n credential "Pinecone - Single Brain" (HTTP Header Auth, Api-Key header) | Test with a simple Pinecone describe-index HTTP request in n8n |
| 3 | Store OpenAI embedding credential in n8n | `platform.openai.com` → API Keys. Create n8n credential. Set `EMBEDDING_ENDPOINT=https://api.openai.com/v1/embeddings` as n8n env var | Test with a simple embedding call in n8n Code node |
| 4 | Store Claude API credential in n8n | `console.anthropic.com` → API Keys. Set `INFERENCE_ENDPOINT=https://api.anthropic.com/v1/messages` as n8n env var | Test with a simple messages call |
| 5 | Configure GHL API credential | GHL Settings → API → Private Integration. Create n8n credential "GHL - Single Brain" | Test with GET /contacts/ call |
| 6 | Configure Slack credential | `api.slack.com` → Your Apps → Bot Token. Create n8n credential | Test with conversations.list call |
| 7 | Configure ClickUp credential | ClickUp Settings → Apps → API Token. Create n8n credential | Test with GET /team call |
| 8 | Register Fathom webhook | Fathom Settings → Webhooks → POST to n8n webhook URL on transcript ready | Trigger a test call and verify n8n receives payload |
| 9 | Register ClickUp webhook | ClickUp Settings → Webhooks → task created/updated/commented → n8n webhook URL | Create a test task and verify n8n receives payload |
| 10 | Configure Google OAuth | Google Cloud Console → OAuth 2.0 Client ID for Drive + Calendar | Test with Drive files.list call |
| 11 | Apply Drive folder convention | Create/rename folders: `/Clients/[GHL_ID]_[ClientName]/` for 3 test clients | Verify 3 folders match convention |
| 12 | Apply ClickUp client_id field | Add `client_id` custom field to all task templates. Backfill on all active tasks for 3 test clients | Verify field exists and is populated on 5+ tasks per client |
| 13 | Apply Slack channel convention | Create `#client-[ghl_contact_id]` channels for 3 test clients | Verify channels exist |
| 14 | Create Slack agent channels | Create: `#ops-alerts`, `#new-client-handover`, `#caio-updates`, `#escalations`, `#portfolio-digest`. Store names in n8n env vars. | All 5 channels exist, env vars set |
| 15 | Define sensitivity levels | Document all 5 levels (public, internal, restricted, executive, world_agent) and inform team | Team acknowledges |
| 16 | Identify 3 test clients | Select 3 clients with existing GHL records, Fathom transcripts, ClickUp tasks, and Drive documents | Client IDs documented |

**Time-Boxed Decisions (15 min each, use defaults if unresolved):**

| # | Decision | Default | Action |
|---|----------|---------|--------|
| 17 | Pattern taxonomy (15 categories) | Use PRD list as-is | Store in n8n env var `PATTERN_TAXONOMY` |
| 18 | ClickUp list → domain mapping | Delivery→delivery, Escalation→signal, Strategy→scope | Document in n8n env var |
| 19 | HUB API availability | Assume unavailable | Document, build CSV fallback in Week 3 |
| 20 | engagement_config_id design | Add field to schema, defer config JSON to Week 13 | Note in schema doc |
| 21 | CALL_TYPE tagging | Add incrementally as workflows are built | Start with WF-01 |
| 22 | Prompt versioning folder | Create `/System/Prompts/` in Drive | 30 seconds |
| 23 | Agent Validation template | Create ClickUp template with 5-point checklist | Not used until Week 6 |
| 24 | Chunking boundaries | Fathom: speaker turns → subdivide. Drive: headings → subdivide | Document in shared chunking config |

### Data Quality Audit (Days 1-3)

Run across 3 test clients. Can overlap with infrastructure setup.

| Check | Method | Threshold |
|-------|--------|-----------|
| GHL field completeness | Pull contacts/deals, count populated required fields | Flag any field < 80% |
| Fathom transcript coverage | Match sales calls to transcripts | List gaps |
| ClickUp client_id population | Query tasks, check custom field | Must be 100% for test clients |
| Drive folder structure | Verify `/Clients/[GHL_ID]_[ClientName]/` exists | All 3 clients |
| CAIO session notes location | Check if notes are in Drive or elsewhere | Document actual location |

**Fix all gaps before Week 2 begins.**

### Days 3-5: Infrastructure Setup

- Create Pinecone index + quarantine namespace
- Store all credentials in n8n (test each connection)
- Register webhooks (Fathom, ClickUp)
- Set up n8n environment variables (all channel names, endpoints, taxonomy)
- Create Agent Validation ClickUp template
- Fix any data quality gaps from audit

---

## Week 2: Core Ingestion + Query Interface

### Day 1: WF-01 — GHL Ingestion ✅ BUILT (n8n ID: EZ9e4ZuLncqTLTu5)

**Trigger**: n8n Schedule (every 30 min; updated 2026-04-13 per Business Plus cron simplification)
**Flow**: GHL API (contacts + deals updated in last 35 min — cadence + 5 min overlap buffer) → extract fields → build text block → embed via OpenAI → upsert to Pinecone
**Record ID**: `ghl_[contact_id]_[timestamp]`
**Metadata**: `source=ghl`, `record_type=deal_note`, `domain=relationship`, `sensitivity=internal`, `match_confidence=high`, `match_method=custom_field`
**n8n concurrency**: max 1 execution

**GHL API v2 Requirements** *(learned during build)*:
- Header: `Version: 2021-07-28` (mandatory on every GHL request)
- Query params: `locationId=FgaFLGYrbGZSBVprTkhR`, `limit=100` only — `sortBy`/`sortOrder` cause 422 errors
- OAuth2 credential: `HighLevel account` (ID: `a3jBHy73FnrIUIqF`)

**n8n Cloud constraint**: All `$env.VARIABLE` references are blocked. URLs hardcoded directly in nodes:
- OpenAI: `https://api.openai.com/v1/embeddings`
- Pinecone: `https://single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`

**Status**: ✅ Active in production. 11+ vectors in Pinecone. First record verified: `ghl_2m3Ro2g1lR0BkKZXxmMg` (Loren Ciccia).

**Verification**: Query Pinecone dashboard — records visible with correct metadata for 3 test clients.

### Day 2: Query Interface Subworkflow ✅ BUILT (n8n ID: bRR9HP5YbiOK9XuC)

**Build the reusable subworkflow immediately after first ingestion stream.**
**Inputs**: `query_text`, `client_id`, `agent_name`, `domain_filter`, `top_k`, `query_type`
**Security requirements (SEC-01 through SEC-07)**:
1. Resolve clearance from hardcoded lookup table using `agent_name` — never from caller
2. Validate caller workflow ID against allowlist (empty = allow all during setup)
3. Require `client_id` unless resolved clearance is `executive` or `world_agent`
4. Exclude entire records (not just text) when sensitivity exceeds clearance
5. Never query `caio-unmatched` namespace
6. Wrap returned text with `[BEGIN RETRIEVED CONTEXT]...[END RETRIEVED CONTEXT]`
7. Log every query: agent_name, clearance, client_id, query_text, timestamp

**Flow**: Resolve clearance → validate allowlist → embed query via OpenAI → build Pinecone filter → query → filter results → wrap content → audit log → return

**Version control**: After every change, export workflow JSON to `infra/workflows/exports/query-interface-subworkflow.json` and commit to git.

**Test**: Run 5+ queries against GHL data. Verify:
- Correct results returned for each test client
- Permission isolation works (internal query should not return restricted records)
- Results are semantically relevant

**From this point: every workflow validated same-day through the query interface.**

### Day 3: WF-02 — Fathom Ingestion

**Trigger**: Webhook (Fathom POST on transcript ready)
**Chunking**: Split on speaker turns first. If any turn > 500 tokens, subdivide with 50-token overlap. Store `chunk_index`, `total_chunks`.
**Client matching**: Look up participant emails in GHL → return client_id. `match_confidence=medium`, `match_method=email_lookup`. If no match: route to `caio-unmatched` quarantine namespace, alert `#ops-alerts`.
**Secondary validation**: Matched client must have an active deal/engagement in GHL. If matched but no active deal found, route to quarantine + alert `#ops-alerts`.
**Record ID**: `fathom_[transcript_id]_chunk_[index]`
**Metadata**: `source=fathom`, `record_type=transcript`, `domain=strategic`, `sensitivity=internal`, `match_confidence=medium`, `match_method=email_lookup`
**Cross-workflow trigger**: After upsert completes, check matched client's GHL deal stage. If `deal_stage = "Close Pending"`, trigger Intake Agent workflow. (This hook is built into WF-02 — it is not agent-initiated.)

**Verify via query interface**: "What fears did [test client] express?" should return specific transcript content.

### Days 4-5: ~~WF-03 — ClickUp Ingestion~~ DEFERRED + WF-10 — Notion Ingestion

> **ClickUp is deferred** — no historical data exists. WF-03 is built (n8n ID: `XfpI2hOXouZVqvsp`) but inactive. No credential configured. May be re-enabled in future if ClickUp is adopted.

**WF-10: Notion Ingestion** ✅ SPEC READY (to be built)

**Trigger**: Schedule (every 15 min) — Notion API doesn't support webhooks. Use `POST /v1/search` with `last_edited_time` filter.
**Flow**: Notion API search → filter by designated databases → fetch page content → extract client_id property → build text block → chunk if >500 tokens → embed → upsert
**Record ID**: `notion_[page_id]` (upsert — same ID overwrites on re-edit)
**Client matching**: `client_id` property on database item → `match_confidence=high`, `match_method=custom_field`. Wiki pages without `client_id` → ingested with `client_id=null` (allowed for `domain=build`).
**Metadata**: `source=notion`, `record_type=project|document|wiki`, `domain` varies (delivery for projects, strategic for meeting notes, build for wiki), `sensitivity=internal`
**Credential**: Notion internal integration token (Header Auth: `Authorization: Bearer ntn_xxx`, + header `Notion-Version: 2022-06-28`)
**Setup**: Create integration at https://www.notion.so/my-integrations → share databases with integration

**Verify via query interface**: "What is the current project status for [test client]?" should return Notion project data.

---

## Week 3: Remaining Ingestion Streams

### Day 1: WF-05 — Google Drive Ingestion

**Trigger**: Google Drive webhook (file created/modified in `/Clients/`)
**Chunking**: Split on headings/paragraphs first. Subdivide if > 500 tokens with 50-token overlap.
**Client matching**: Parse folder path `/Clients/[GHL_ID]_[ClientName]/`. `match_confidence=high`, `match_method=folder_path`.
**Document type mapping**: FORM-001→deal_note/internal, FORM-002→document/internal, FORM-003→document/internal, FORM-004→document/restricted, SOW→document/restricted, Session Notes→document/internal
**Record ID**: `gdrive_[file_id]_chunk_[index]`
**Metadata**: `source=gdrive`, `record_type` and `sensitivity` per document type mapping above, `match_confidence=high`, `match_method=folder_path`

### Day 2: WF-04 — Slack Ingestion

**Trigger**: Schedule (every 30 min; updated 2026-04-13 per Business Plus cron simplification. Lookback window = 35 min for overlap buffer.)
**Channels**: `#new-client-handover`, `#caio-updates`, `#escalations`, all `#client-*` and `#caio-*` channels. Reference via env vars.
**Client matching**: `#client-[id]` → `match_confidence=high`, `match_method=channel_name`. Shared channels → name parsing → `match_confidence=low` → quarantine.
**Secondary validation**: For matched client channels, confirm client has active deal in GHL. If matched but no active deal, alert `#ops-alerts` (do not quarantine — channel match is deterministic).
**Thread grouping**: Group by `thread_ts`, combine into single text block.
**Record ID**: `slack_[channel_id]_[thread_ts]`
**Metadata**: `source=slack`, `record_type=message`, `sensitivity=internal`
- `#client-*` channels: `match_confidence=high`, `match_method=channel_name`
- Shared/unrecognized channels: `match_confidence=low`, `match_method=name_parse` → route to quarantine

### Day 3: WF-07 — Google Calendar Ingestion

**Trigger**: Schedule (every 30 min)
**Client matching**: Match attendee emails to GHL contacts. `match_confidence=medium`, `match_method=email_lookup`.
**Attendance tracking**: For past events, check `responseStatus` (accepted/declined/needsAction).
**Record ID**: `gcal_[event_id]`
**Metadata**: `source=gcal`, `record_type=event`, `sensitivity=internal`, `match_confidence=medium`, `match_method=email_lookup`

### Days 4-5: WF-06 — HUB Ingestion (1-day time-box)

**Day 4 AM**: Investigate HUB API (4 hours max).
**Day 4 PM**: If API exists → build ingestion. If not → build CSV import fallback.
**Data**: Embed with descriptive text ("Client X logged in 5 times this week, completed 3/4 videos").
**Frequency**: Daily (6 AM UTC)
**Record ID**: `hub_[client_id]_[date]`
**Metadata**: `source=hub`, `record_type=activity`, `domain=relationship`, `sensitivity=internal`
- If client_id is directly provided by API/CSV field: `match_confidence=high`, `match_method=custom_field`
- If client must be matched by name: `match_confidence=low`, `match_method=name_parse` → route to quarantine + alert
- Note: confirm match_method during Week 3 Day 4 API investigation and document in n8n env vars.
**Day 5**: Buffer / catch-up on any slipped workflows.

### Credential Verification Gate (before any backfill or activation)

**All credentials must be verified against production accounts before activating workflows or running backfill:**

| Credential | Verified Account | Status |
|-----------|-----------------|--------|
| GHL `HighLevel account` | Location `FgaFLGYrbGZSBVprTkhR`, 7,286 contacts | ✅ Verified |
| Slack `Slack account 11` | Workspace: Chief AI Officer (`daygull.slack.com`). ⚠️ Scopes insufficient — needs new app with `channels:history`, `groups:read`, `groups:history` | Fix in progress |
| OpenAI `OpenAi account 5` | `text-embedding-3-small` accessible | ✅ Verified |
| Pinecone `Header Auth 7` | Index `single-brain`, 11 vectors, 1536 dim | ✅ Verified |
| Fathom `Fathom @doc` | ❌ DNS failure — `api.fathom.video` not found. Investigate correct API URL. | Needs investigation |
| Google Drive `account 6` | ❌ OAuth token expired. Reconnecting with `doc@chiefaiofficer.com`. | Reconnect in progress |
| Google Calendar (Service Acct) | `teams@chiefaiofficer.com` only. Domain-wide delegation setup in progress. | Delegation in progress |
| Notion | Not yet created. Will be `Notion - Single Brain` (internal integration token). | Pending |

---

## Week 4: Health Monitor + Validation

### Days 1-2: WF-08 — Health Monitor (DEPRECATED — replaced by Path D Stage 1a, 2026-04-30)

WF-08's daily polling-based health summary is replaced by n8n-native push semantics applied 2026-04-30 18:24Z. Component breakdown:

- **Error coverage**: per-workflow `errorWorkflow` setting points to the **Error Receiver** workflow (`2cAM8nV2jR2krrMN`). Triggers on uncaught workflow-level errors, posts immediately to `#single-brain-ops-alerts` (channel `C0ARQNZ2U5V`) with format `:rotating_light: *WF error — <name>*` followed by failing node, error message, click-through execution URL, and ISO timestamp.
- **Staleness coverage**: deferred to **Freshness Dashboard** (separate spec, May 4–5 target).
- **Silent-drop coverage** (continueOnFail suppression of Pinecone failures in WF-04/WF-05/WF-11): also Freshness Dashboard.
- **Missed Schedule Trigger fires**: also Freshness Dashboard (n8n-native cron heartbeat).

WF-08 deactivated 2026-04-30 (workflow ID `WduPGVEaqJrPr9ee`); archive + manual UI delete ~May 5–6 gated on Stage 1b + Stage 2 + Dashboard ship.

Stage 1a applied to **WF-01 only** (`EZ9e4ZuLncqTLTu5`). Stage 1b adds WF-11 once Round 5 lands ≥1 `matched_direct` empirical enum. Stage 2 fans errorWorkflow to WF-04, WF-05, WF-07, WF-12 (May 3–4 target).

Apply plan: [reports/provide-clarity-and-explain-gleaming-bachman.md](../reports/provide-clarity-and-explain-gleaming-bachman.md). Pre-apply snapshot: [reports/path-d-stage-1a-pre-apply-snapshot.json](../reports/path-d-stage-1a-pre-apply-snapshot.json).

**Legacy WF-08 spec retained for archaeology** (do NOT use as source of truth):
- Trigger: Schedule (daily, 7:00 AM UTC)
- Checks per source: last_run timestamp, record count, error count, match failure rate
- Status thresholds: ok (< 20 min / < 25h daily, 0 errors), warning (< 2x threshold, 1-2 errors), critical (> 2x, 3+ errors)
- Output: Post to `#ops-alerts`. DM Chris on critical. *(This is the path Chris was experiencing. Now stopped.)*

### Days 3-5: End-to-End Validation + Buffer

- Verify all 8 sources populating Pinecone with correct metadata (ClickUp deferred, Notion added)
- Run 20 test queries across 3 client IDs via query interface
- Confirm permission isolation (test all 5 sensitivity levels)
- Review quarantine namespace — resolve any unmatched records
- Buffer day for rework on any issues found

---

## Week 5: Validation Gate

Run all 4 validation queries against a real active client:

| # | Query | Pass Criteria |
|---|-------|--------------|
| 1 | "What are the expressed fears and anxieties for [client]?" | Returns specific Fathom content + FORM-003 data. Not generic. |
| 2 | "What is the current engagement health for [client]?" | Returns ClickUp task status + HUB activity + calendar attendance. |
| 3 | "What stakeholder dynamics have been flagged for [client]?" | Returns Fathom + Slack + CAIO notes with named individuals. |
| 4 | "What patterns exist across clients with first-30-day friction?" | Returns cross-client signal domain records. Requires 2+ clients with 30+ days data. Defer to Week 6-7 if insufficient. |

**Additional checks**:
- 18/20 spot-check queries return relevant results
- All 8 sources report "ok" in health monitor (ClickUp deferred, Notion added)
- Permission isolation verified (public cannot see restricted/executive/world_agent)
- Data quality audit results documented
- Query interface subworkflow documented for agent team
- **Engagement legibility score computed per test client** (>70% gate required before Phase 2). Email gap estimate documented in W5-08 configuration document as "Email not yet ingested — WF-09 pending. Estimated gap: [N] records." Conservative default: 20 emails/month × engagement weeks elapsed if no estimate available.

**If any validation query fails**: Adjust chunking strategy, metadata mappings, or embedding approach. Re-test. Do not proceed to agent builds until all pass.

---

## Phase 2: Agent Ecosystem (Weeks 6-24+)

*Sequential build. Each agent passes 5-point validation checklist before next begins.*

### Week 6 Pre-Intake Gate: WF-09 — Gmail Ingestion (Days 1-2, time-boxed)

**Trigger**: Schedule (every 15 min)
**Scope**: Client-CAIO email threads only (scoped to CAIO Gmail accounts + GHL contact emails). Not all company email.
**Client matching**: Match sender/recipient email against GHL contacts. `match_confidence=medium`, `match_method=email_lookup`. Unmatched → quarantine namespace + alert to `#ops-alerts`.
**Record ID**: `gmail_[thread_id]_[message_id]`
**Metadata**: `source=gmail`, `record_type=email_message`, `domain=relationship`, `sensitivity=internal`
**Thread grouping**: Group by `thread_id`. Store individual messages with thread context.
**Time-box**: 2 days hard maximum. If WF-09 is not complete by end of Day 2 of Week 6, begin Intake Agent on Day 3 regardless. WF-09 continues as a parallel track and merges at Week 7.
**Verify**: Email records visible in Pinecone. Query: "What email communication has occurred with [client]?" returns relevant threads.

| Weeks | Agent | Key Requirements |
|-------|-------|-----------------|
| 6-8 | Intake Agent | Agent security protocol, prompt versioning, prediction logging, query audit logging |
| 9-10 | Handoff Agent | Conflict testing (two agents on same records) |
| 11-12 | Assignment Agent | Capacity-based CAIO matching (internal clearance only) |
| 13-15 | Preparation Agent | DRI engagement config, engagement_config_id generation, ClickUp Active/Closed status |
| 16-20 | Monitor Agent Phase A + Learning Agent | Delta scoring, prompt review sessions, data quality in Monday digest |
| Month 4-5 | Local Inference Evaluation | Evaluate based on engagement count. Migrate high_volume_routine calls if 15+ |
| Month 6+ | Monitor Agent Phase B + World Agent | Portfolio synthesis, conflict arbitration, predictive CAIO matching |
| Month 7+ | Portfolio Dashboard Phase A | Slack-native Monday digest → visual dashboard only after 6 weeks validated |
| Future | Notion Integration | Notion as project management platform integrated as Single Brain ingestion stream |

---

## WF-11: Google Meet Recording Sync (Added 2026-04-10)

**n8n Workflow ID**: `IVkTrwmXcpuGDu6J`
**Trigger**: Schedule — every 30 minutes
**Architecture**: Calendar-first discovery → Meet REST API recordings → Drive routing via DWD; Path Z metadata-only branch for non-teams@ organizers (applied 2026-04-23); P1 IF-short-circuit on Node 14 (applied 2026-04-28)
**Node count**: 46 nodes (unchanged post-Round-5; cutover was Option B — single Node 13 jsCode replacement, no structural changes)
**Status**: ✅ ACTIVE post-Round-5-cutover (applied 2026-04-29 ~18:08Z); WF-11 Node 13 routes via `client_folder_registry` BQ table (**6 active CAIO+client domains seeded** as of 2026-05-07: baseplane.ai, frazerbilt.com, gouldconstruction.com, debconstruction.com, outback-inc.com + **krezgroup.com** added 2026-05-06T18:55Z under Deviation #7 Branch B). Round 4 `customFields.client_id` design empirically falsified by 3 probes (2026-04-29 → 2026-04-30); superseded by Round 5 email-domain canonicalization (see [`reports/phase1-cutover-spec-round5-amendment.md`](../reports/phase1-cutover-spec-round5-amendment.md) + [`docs/SingleBrain_SOP_Deviations.md`](SingleBrain_SOP_Deviations.md) Deviation #5). Pre-Round-5 baseline first-poll empirically verified 2026-04-29 (5 execs: 22471 / 22487 / 22502 / 22518 / 22535); 38+ post-cutover schedule fires healthy through exec 24190 (2026-04-30T16:30:34Z, last visible per handoff 2026-05-01); empirical Node 13 routing validation: `path_z_metadata_only` ✅ (exec 23591 Gould fixture) + BQ-side ✅ (probe `HCzIDsDc6gW9Q2AK` 2026-04-30) + `matched_direct` ✅ (repeat induced-test PASS, WF-11 exec `71889`, `2026-05-27T20:30:05Z`, `josh@humanintheloop.ph`, receipt `active/verification/round5-humanintheloop-induced-test-pass-2026-05-28.json`; temp registry row rollback complete via `active/verification/round5-humanintheloop-cleanup-2026-05-28.json`). G-A criterion 2 is closed as of 2026-05-28; any remaining Round 5 references are historical, not blockers. Pre-apply rollback snapshot at [`reports/phase1-round5-pre-apply-snapshot.json`](../reports/phase1-round5-pre-apply-snapshot.json). **Manual transcript ingest path LIVE 2026-05-07** (orthogonal to WF-11 schedule trigger; per Deviation #7): Krez Phase 1 one-shot summary-embed pattern shipped 4 LLM-summarized records into `caio-engagements` for `conference_id 53dd312108056fb1` via workflow `s5EK6KbuTbh0zk5k`; 5 BQ ledger rows (1 embedded + 4 promoted-recovery) written; WF-13 substrate query test 4/4 PASS at 2026-05-06T21:50Z. Pinecone id format codified for Phase 2 WF-14: `manual_<file_id>_<content_hash[0:8]>`. Methodology lesson — "live-surface receipts > review rounds" — captured in Deviation #7 + auto-memory `feedback_live_surface_receipts.md`. **Node 14a-IF FALSE dead-end bug CLOSED 2026-05-11** (commit `83a40cc` — single `addConnection Node 14a-IF FALSE → Node 16` op; validConnections 57→58): 45-hour silent-drop window 2026-05-07T20:00Z → 2026-05-09T17:00Z surfaced 2 victims (Gould training + Krez Discovery); recovered via one-shot workflow `WF11-Recovery-Node14aDeadend-OneShot-2026-05-11` (n8n id `7FKIpNbe0EF2y1By`, INACTIVE post-fire; future-clone template); Patricia/Ramona end-to-end Promote validated 2026-05-11T15:43:08Z with `participant_emails` ARRAY contract intact through promote. Heterogeneous-reviewer chain (Subagent Verification + Codex adversarial) codified in Deviation #8 §C4. Forensic chain: 10 audit JSONs at `active/verification/wf11-node14a-*.json`.

### Design Document

Full plan with verified implementation code: `reports/precious-tickling-thimble.md`

### Key Architecture Decision: Calendar-First

The Meet Participants API returns display names and numeric user IDs, NOT email addresses. `meetings.space.readonly` scope only returns conferences the impersonated user attended. Therefore WF-11 uses **Calendar API** (via joshdelos@ Super Admin DWD) for discovery — it provides `attendees[].email` directly and `conferenceData.conferenceId` for cross-referencing with Meet API.

**Additional empirical findings (2026-04-23 Meet API probe — `reports/provide-clarity-what-s-the-splendid-journal.md` §25.9.9)**:
- `conferenceRecords.list` is organizer/host-filtered at the per-record level — non-organizer attendees get 0 records even when they verifiably attended. Implication: attendee-impersonate probes cannot enumerate external-organized conferences, confirming external-hosted meeting content is unreachable via Meet API.
- `spaces.get(meetingCode)` IS cross-tenant resolvable (anyone with the meeting code can fetch space metadata), but this only returns the space resource, not artifacts.
- `transcripts.entries.list` IS Meet-scoped (not Drive-backed) and returns structured text content — but requires upstream conferenceRecord access, which is organizer-gated, so the Meet-scoped bypass is moot for cross-tenant.
- `smartNotes` + `recordings` resolve to Drive-owned `documentId` / `fileId` and route through Drive ACL.

Net: Meet API offers no attendee-initiated bypass for external-hosted meeting content. External-hosted meetings are a designed coverage boundary per §25.9.3 product-constraint framing.

### DWD Service Account

- **Email**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
- **GCP Project**: `high-bee-492616-f4`
- **n8n Credential**: "Google Service Account account - teams calendar and google meet"
- **Impersonation**: `joshdelos@chiefaiofficer.com` (Super Admin)
- **DWD Scopes (canonical list as of 2026-04-23, 11 scopes)**: `admin.directory.user.readonly`, `calendar`, `calendar.events`, `calendar.events.readonly`, `meetings.space.created`, `meetings.space.readonly`, `meetings.space.settings`, `cloud-platform`, `openid`, `userinfo.email`, `drive` (full). **NOT granted**: `drive.readonly`, `drive.file`, `documents.readonly`, `docs`. The SA JWT's `scope` claim MUST match a granted scope exactly — requesting a narrower variant like `drive.readonly` returns 401 at token exchange.
- **Previous blocker RESOLVED** (2026-04-23): earlier "DWD runtime token generation fails" note is superseded — WF-11 Node 2 + WF-12 + today's Meet API / BQ sizing probes all successfully mint DWD tokens. PEM via `$vars.SA_PEM_B64_1/2/3` reassembly works reliably. See `reports/provide-clarity-what-s-the-splendid-journal.md` §25.9.9 for Meet API probe + §25.9.8 for BQ probe.

### Prerequisites (before build)

1. joshdelos@ must authorize DWD in Admin Console → Security → API Controls → Domain-Wide Delegation
2. Share `teams@` Drive folders with service account as Editor
3. Create `/Meet Recordings/` and `/Meet Recordings/Unmatched/` folders in `teams@` Drive

### Workflow Flow

```
Calendar API (joshdelos@ DWD) → list events with conferenceData
  → Meet REST API → get recordings (FILE_GENERATED)
    → Drive API (organizer DWD) → route to teams@ Drive
      → GHL contact match → client folder or /Unmatched/
        → OpenAI embedding → Pinecone upsert
```

### Dual Recording Stack

- **Fathom (WF-02)**: AI transcripts/summaries (blocked by DNS — fix needed)
- **Google Meet (WF-11)**: Raw video recordings
- Cross-referenced in Pinecone via conference ID / participant email overlap

### Recording Strategy Update (April 11)

**Decision: Upgrade to Business Plus.** Admin-enforced auto-recording resolves the recording gap without any n8n workflow. joshdelos@ enables auto-recording + auto-transcription in Admin Console after upgrade. WF-11 then discovers and routes these recordings to teams@ Drive and Pinecone.

Previously on Business Standard, auto-recording was not available. The upgrade eliminates the need for manual "click Record" and makes WF-11's recording ingestion pipeline reliable (recordings always exist for every meeting).

---

## WF-12: Google Calendar Event Watcher (Added 2026-04-10, Approved 2026-04-11)

**n8n Workflow ID**: `DSp9WdWAKhxAL3gM`
**Trigger**: Schedule — every 3 minutes
**Architecture**: V0 (8 nodes) — syncToken incremental sync → PATCH attendees. V1 adds SOP tagging + Slack alerts (14 nodes).
**Node count**: 8 (V0), 14 (V1 deferred)
**Status**: PAUSED — 8 nodes built, real PEM key injected, but DWD runtime token fails. Activation blocked until DWD debugged.
**Design Document**: `reports/prancy-moseying-summit.md`
**Tier**: Upgrading to Business Plus — auto-recording handled by Admin Console. WF-12 provides SOP compliance (teams@ attendee, tagging, alerts) independently.

### Purpose

WF-12 adds `teams@chiefaiofficer.com` as attendee on every Google Calendar event with Google Meet across the `@chiefaiofficer.com` domain (25+ users). This provides SOP compliance, PM tracking via `teams@` calendar, and lays groundwork for V1 categorization.

**WF-12 does NOT handle recording.** Recording is handled by Business Plus admin auto-recording. WF-12 provides SOP compliance independently.

### V0 → V1 Build Strategy

| Version | Scope | Nodes | Status |
|---------|-------|-------|--------|
| **V0** | Add teams@ as attendee only. No tagging, no alerts. | 8 | BUILT, PAUSED (DWD blocker) |
| **V1** | SOP categorization, extendedProperties tags, Slack alerts, metrics | 14 | Deferred |

### Shared DWD Infrastructure

- **Service Account**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
- **DWD Scopes**: 5 existing + `calendar.events` (6th, read+write for PATCH)
- **Impersonation**: Per-user for calendar sync; organizer for event PATCH
- **Admin Directory API**: Enumerates 25+ domain users

### V0 Workflow Flow

```
Schedule (3 min) → Admin Directory → list domain users
  → Per-user: DWD impersonate → calendar.events.list (syncToken incremental)
    → Client-side filter: events with Google Meet conferenceData
      → Idempotency check: skip if teams@ already present
        → PATCH event AS ORGANIZER: add teams@ (sendUpdates: none)
```

### Key Design Decisions

1. **syncToken over push notifications** — Push self-triggers, unreliable, requires channel renewal
2. **Idempotency guard** — Skip PATCH if teams@ already in attendees (prevents churn from own PATCHes)
3. **PATCH as organizer** — DWD impersonates event organizer (not polled user) for canonical event modification
4. **Organizer domain validation** — Skip PATCH for external/resource/GHL organizers
5. **First-run timeMin guard** — Full sync uses timeMin=today to avoid patching historical events
6. **Concurrency guard** — "Don't run concurrently" workflow setting prevents staticData corruption

### Integration

- **WF-07**: May re-process WF-12-PATCHed events (verify upsert idempotency)
- **WF-11**: Independent recording routing via DWD. Benefits from V1 tags.
- **WF-02**: Fathom bot provides AI transcripts/summaries (complementary to Business Plus auto-recording)

---

## Tooling Notes

**All workflows engineered using**:
- **Claude Code skills** — workflow logic, API integration patterns, debugging, code generation
- **n8n MCP** — direct n8n workflow creation, node configuration, and testing via MCP tooling
- **Context7 MCP** — documentation lookup for API syntax (GHL, Slack, Pinecone, OpenAI, Google)
- **Playwright MCP** — browser automation for webhook registration and OAuth setup

This AI-assisted development approach mitigates the developer experience risk. The 5-week timeline assumes this tooling is available from Day 1.

---

*ChiefAIOfficer.com -- Single Brain Implementation Plan -- April 2026 -- Confidential*

---

## Appendix: Matrix cell-tag taxonomy (per Sentra harmonization Wave 1)

Per `docs/SingleBrain_Substrate_Charter_v0.md` §1 + §2, every task / workflow / table in this Implementation Plan can be tagged with its (layer × type) cell. Future Implementation Plan amendments should include cell tags inline.

**Cell tags**:
- `[F-Sub]` — Factual + Substrate (e.g., conference_ledger row creation, client_folder_registry entries)
- `[F-Lens]` — Factual + Lens (e.g., sb_category classification, sensitivity tagging)
- `[I-Sub]` — Interaction + Substrate (e.g., transcript chunk upsert to Pinecone, Slack ts capture)
- `[I-Lens]` — Interaction + Lens (e.g., PM Review thread correlation, manager-specific signal interpretation)
- `[A-Sub]` — Action + Substrate (e.g., processing_status writes, exec_ids, action_type enum population)
- `[A-Lens]` — Action + Lens (e.g., PM Review button clicks, archive_enforcement intent)
- `[CG-Sub]` — Context-graph + Substrate (e.g., state_transitions writes, exception_registry inserts, lens_decisions inserts)
- `[CG-Lens]` — Context-graph + Lens (e.g., surface-specific graph traversal — CEO portfolio view, IC channel-scoped view)

**Usage convention**: when amending this Implementation Plan, tag new tasks at the section-header level (e.g., `## WF-XX Calendar Watcher [A-Sub + I-Sub]` indicates the workflow's primary cells). Multi-cell tasks list all applicable tags.

**Authoritative source**: `docs/SingleBrain_Substrate_Charter_v0.md` §1 (The Matrix) + §2 (4-Pillar Mapping). See `reports/i-ll-be-attaching-you-sequential-meerkat.md` §11.3.3 (Charter section count) + §11.3.5 (Implementation Plan amendment direction).
