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

### Day 1: WF-01 — GHL Ingestion

**Trigger**: n8n Schedule (every 15 min)
**Flow**: GHL API (contacts + deals updated in last 15 min) → extract fields → build text block → embed via `{{$env.EMBEDDING_ENDPOINT}}` → upsert to Pinecone
**Record ID**: `ghl_[contact_id]_[timestamp]`
**Metadata**: `source=ghl`, `record_type=deal_note`, `domain=relationship`, `sensitivity=internal`, `match_confidence=high`, `match_method=custom_field`
**n8n concurrency**: max 1 execution

**Verification**: Query Pinecone dashboard — records visible with correct metadata for 3 test clients.

### Day 2: Query Interface Subworkflow

**Build the reusable subworkflow immediately after first ingestion stream.**
**Inputs**: `query_text`, `client_id`, `agent_clearance`, `domain_filter`, `top_k`, `query_type`
**Flow**:
1. Embed `query_text` via `{{$env.EMBEDDING_ENDPOINT}}`
2. Build clearance filter from `agent_clearance` → sensitivity array
3. Query Pinecone with filter + vector
4. Return ranked results with metadata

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

### Days 4-5: WF-03 — ClickUp Ingestion

**Trigger**: Webhook (ClickUp POST on task create/update/comment)
**Client matching**: Read `client_id` custom field. `match_confidence=high`, `match_method=custom_field`. If empty: quarantine + alert.
**Record ID**: `clickup_[task_id]` (upsert — same ID overwrites, increment version)
**Metadata**: `source=clickup`, `record_type=task`, `domain` mapped by task list name, `match_confidence=high`, `match_method=custom_field`

**Verify via query interface**: "What tasks are in progress for [test client]?" should return current task data.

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

**Trigger**: Schedule (every 15 min)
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

---

## Week 4: Health Monitor + Validation

### Days 1-2: WF-08 — Health Monitor

**Trigger**: Schedule (daily, 7:00 AM UTC)
**Checks per source**: last_run timestamp, record count, error count, match failure rate
**Status thresholds**: ok (< 20 min / < 25h daily, 0 errors), warning (< 2x threshold, 1-2 errors), critical (> 2x, 3+ errors)
**Match failure rate**: warning if > 5% match failures per source per day
**Output**: Post to `#ops-alerts`. DM Chris on critical.

### Days 3-5: End-to-End Validation + Buffer

- Verify all 7 sources populating Pinecone with correct metadata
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
- All 7 sources report "ok" in health monitor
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

## Tooling Notes

**All workflows engineered using**:
- **Claude Code skills** — workflow logic, API integration patterns, debugging, code generation
- **n8n MCP** — direct n8n workflow creation, node configuration, and testing via MCP tooling
- **Context7 MCP** — documentation lookup for API syntax (GHL, Slack, Pinecone, OpenAI, Google)
- **Playwright MCP** — browser automation for webhook registration and OAuth setup

This AI-assisted development approach mitigates the developer experience risk. The 5-week timeline assumes this tooling is available from Day 1.

---

*ChiefAIOfficer.com -- Single Brain Implementation Plan -- April 2026 -- Confidential*
