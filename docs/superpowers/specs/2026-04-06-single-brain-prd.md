# Product Requirements Document: The Single Brain

**Project**: ChiefAIOfficer.com -- Single Brain Intelligence Layer
**Framework**: Dorsey/Botha Intelligence Model ("From Hierarchy to Intelligence")
**Priority**: Build Before All Agent Work
**Date**: April 6, 2026
**Status**: Pre-Build (Day 0)

---

## 1. Vision & Framework Alignment

### The Dorsey/Botha Thesis

In March 2026, Jack Dorsey and Roelof Botha published "From Hierarchy to Intelligence," arguing that companies move fast or slow based on information flow -- and that AI systems can maintain a continuously updated model of an entire business, performing what hierarchy previously required humans to do.

Their model defines four layers:

1. **Capabilities Layer** -- atomic primitives the business operates on
2. **Company World Model** -- a continuously updated representation of all business operations
3. **Intelligence Layer** -- composes capabilities into proactive solutions at the right moment
4. **Interfaces** -- delivery surfaces where humans and systems interact

The critical insight: "In a conventional company, the intelligence is spread throughout the people and the hierarchy routes it. In this model, the intelligence lives in the system. The people are on the edge."

### The Single Brain as Two-Sided World Model

The Single Brain is ChiefAIOfficer.com's implementation of the Company World Model. It is a continuously updated vector database that ingests data from every platform in the company's stack every 15 minutes and makes it semantically queryable by every AI agent in the system.

The Dorsey/Botha model describes two complementary sides of the world model. Both must be designed into the Single Brain schema from day one:

**Side 1 -- Internal Operations** (built in Weeks 1-5): Client intelligence, engagement health, delivery signals, task status, communication history. This is the core build covered by the Build Specification.

**Side 2 -- Customer Behavior Intelligence** (populated from Month 3+): What the system learns about how client organizations adopt AI. Which stakeholder dynamics predict successful council activation. Which pilot archetypes produce the fastest KPI movement. Which engagement patterns correlate with renewal. Which early signals predicted engagements that failed. This second side is the real moat -- a competitor can copy the agents, but they cannot copy two years of accumulated engagement pattern data.

| Dorsey/Botha Concept | Single Brain Implementation |
|---|---|
| Company World Model (Side 1) | Pinecone vector store ingesting from 7 operational sources every 15 min |
| Company World Model (Side 2) | Portfolio-level pattern records written by the Learning Agent across engagements |
| Intelligence Layer | Agent ecosystem (Intake, Handoff, Assignment, Preparation, Monitor, Learning) + World Agent *(consumers of the Single Brain; out of scope for this PRD)* |
| Capabilities Layer | Underlying platforms: GHL, ClickUp, Fathom, Slack, Drive, HUB, Calendar |
| ICs / DRIs | CAIOs owning 90-day client engagements; each engagement treated as a DRI with its own agent configuration |
| Hierarchy replaced by intelligence | Agents read shared context instead of humans routing information |

This is not a dashboard, a search tool, or a reporting system. It is the shared memory layer that all agents read from and write to -- so that no agent ever needs to query GHL, ClickUp, Slack, or Google Drive directly. One source of truth. All context flows in. All agents read from the same place.

### Design Invariants

Two principles apply to every agent built in Phase 2 and must not be violated:

**Input amplifier, not decision delegator.** The Single Brain is an input amplifier. Agents surface, synthesize, and score. CAIOs decide, commit, and relationship-manage. No agent takes a client-facing action without a human decision point.

**80/20 split — non-negotiable.** Agents produce the first 80%: context synthesis, pattern flagging, and relevance scoring. CAIOs provide the last 20%: judgment, creativity, and client relationship. This split applies to every agent built in Phase 2 without exception.

*See §5 for the north star metric (engagement legibility) that operationalizes these invariants.*

**The Single Brain must be built and validated before any agent workflow is constructed. Every agent in the system depends on this. Build the brain first.**

The north star metric for Phase 1 is **engagement legibility** — the percentage of known client interactions captured as searchable vector records. Target: >80% per active engagement within 30 days of kickoff. *See §5 Validation Gate for full definition and measurement procedure.*

---

## 2. Problem Statement & Business Case

### The Coordination Tax

ChiefAIOfficer.com runs 90-day client engagements across multiple CAIOs, each managing a portfolio of clients. Today, understanding a single client's state requires checking 7 platforms manually. This creates:

1. **Information lag** -- Client health signals (missed meetings, stalled tasks, escalation messages) sit in siloed platforms until a human notices them
2. **Context fragmentation** -- A CAIO preparing for a session must manually pull from GHL (deal status), Fathom (last call transcript), ClickUp (task progress), and Drive (SOW/forms) -- assembling context that should already exist
3. **Coordination overhead** -- Status meetings, Slack check-ins, and escalation threads exist because no single system holds the full picture
4. **Agent impossibility** -- Without a shared memory layer, every future agent would need direct API access to every platform, duplicating auth, rate limits, and data transformation logic

### Business Case

The Single Brain eliminates the coordination tax for an estimated ~$100-125/month in infrastructure cost. It enables the entire downstream agent ecosystem -- none of which can be built without it. This is the prerequisite investment for all AI-driven operations at ChiefAIOfficer.com.

| Service | Monthly Cost | Notes |
|---------|-------------|-------|
| Pinecone | $0 -- ~$70 | Free tier covers initial build. Upgrade at ~500K vectors |
| Embedding API | ~$5-10 | OpenAI text-embedding-3-small — decision resolved, see §8. $0.02/1M tokens: likely <$10/month for 10 clients. Build Spec estimate of $30-50 assumed Claude API — superseded. |
| n8n | $0 additional | Existing instance handles all 8 workflows |
| Google Cloud (Drive + Calendar API) | $0-5 | Generous free tiers |
| **Total** | **~$75-85/month** | Embedding model resolved (§8): OpenAI text-embedding-3-small. Upper end reflects Pinecone paid tier at ~500K vectors. |

---

## 3. Users & Consumers

### Agent Consumers (Primary)

Agents read from the Single Brain via a standard query subworkflow. Each agent has a defined clearance level that restricts what data it can access.

| Agent | Clearance | Primary Domains | Example Query |
|-------|-----------|----------------|---------------|
| Intake Agent | internal | strategic, relationship | "What fears did [client] express in their sales call?" |
| Handoff Agent | internal | scope, relationship | "What was sold to [client] and what are their KPIs?" |
| Assignment Agent | internal | relationship, delivery | "Which CAIO has capacity and relevant experience for [client]?" |
| Preparation Agent | internal | delivery, strategic | "What happened in [client]'s last session?" |
| Monitor Agent | internal | delivery, signal | "What is [client]'s engagement health this week?" |
| CS Director Agent | restricted | signal, delivery | "Which clients have escalation history in the last 30 days?" |
| AIS Director Agent | restricted | signal, build | "What strategic risks exist across the current portfolio?" |
| World Agent | executive | all domains | "What patterns exist across clients with first-30-day friction?" |

### Human Consumers (Future -- not in initial build scope)

- CAIOs querying the brain directly for session preparation
- Chris (CEO) querying cross-portfolio patterns
- CS Director reviewing escalation context

### Permission Model

Sensitivity-based access control, enforced at query time via Pinecone metadata filters -- never trusted from the calling agent.

| Level | Who Can Read | What It Covers |
|-------|-------------|----------------|
| public | All agents | Client name, company, industry, deal stage, service tier, general engagement status |
| internal | All operational agents (Intake, Handoff, Assignment, Preparation, Monitor) | Transcript content, task notes, session logs, HUB activity, calendar attendance, channel messages |
| restricted | CS Director Agent, AIS Director Agent only | Escalation history, scope dispute records, strategic risk assessments, CAIO performance, agent prediction records |
| executive | World Agent + Chris (CEO) only | Cross-portfolio patterns, competitive intelligence, CAIO assignment reasoning |
| world_agent | World Agent + Chris (CEO) only | Reserved for World Agent synthesis outputs, cross-agent conflict arbitration records, and portfolio-level predictive models. No records written here during Weeks 1-5; level exists in the schema to avoid query interface rework later. *[A8]* |

---

## 4. Architecture Overview

### System Diagram

```
[8 Data Sources] --> [Ingestion Layer] --> [Vector Store] --> [Query Interface] --> [Agents]
                                                 ^
                                        [Health Monitor]
```

### Component Summary

| Component | What It Is | Implementation |
|-----------|-----------|----------------|
| Vector Store | Database holding all embedded content | Pinecone (start) --> Qdrant (later) |
| Ingestion Layer | 8 n8n workflows, one per data source (ClickUp deferred, Notion added) | n8n + embedding API. Note: n8n Cloud blocks `$env` in expressions — all workflows use hardcoded values or `$vars` syntax. |
| Query Interface | Reusable subworkflow all agents call | n8n + Pinecone query API |
| Permission Model | Metadata filters controlling agent data access | Pinecone metadata + n8n logic |
| Health Monitor | Daily ingestion status check + alerting | n8n + Slack MCP |

### Vector Store Configuration

- **Index**: `single-brain`
- **Dimensions**: 1536 (matches OpenAI text-embedding-3-small; see Open Decision #1). Note: The Build Spec specifies 1536 as "Claude embedding output size" and uses the Claude Messages API for embeddings. This PRD departs from the Build Spec by recommending a dedicated embedding model instead -- the Claude Messages API approach will not produce real embeddings. The 1536 dimension is retained because it matches OpenAI text-embedding-3-small. If a model with different dimensions is chosen, the index must be recreated.
- **Metric**: cosine (semantic similarity)
- **Namespace**: `caio-engagements`
- **Pod type**: p1.x1 (upgrade as data grows)
- **Migration path**: Pinecone (managed) --> Qdrant (self-hosted) once architecture is validated

### Data Sources (7 Ingestion Streams)

| # | Source | Content | Trigger | Frequency |
|---|--------|---------|---------|-----------|
| 1 | **GHL** (CRM & Pipeline) | Deal records, contact records, pipeline stages, deal notes, custom fields, communication history, invoice status, tags | Scheduled | Every 15 min |
| 2 | **Fathom** (Meeting Intelligence) | Call transcripts (full text), call summaries, action items, speaker-labeled dialogue, meeting metadata, participant emails | Webhook | On transcript ready |
| 3 | ~~**ClickUp**~~ *(DEFERRED — no historical data; Notion is primary PM platform)* | ~~Task name, description, status, assignee, due date, comments, custom fields~~ | ~~Webhook~~ | ~~On task create/update/comment~~ |
| 3N | **Notion** (Project Management & Knowledge Base) | Project databases (engagement tracking, task status, deliverables), meeting/session notes, knowledge base pages, client-specific pages | Scheduled | Every 15 min |
| 4 | **Slack** (Internal Communication) | Messages from monitored channels: `#new-client-handover`, `#caio-updates`, `#escalations`, plus `#client-*` and `#caio-*` pattern channels. Thread context preserved. | Scheduled | Every 15 min |
| 5 | **Google Drive** (Document Intelligence) | SOW documents, FORM-001/002/003/004, CAIO session notes, CEO Strategic Alignment Summaries, AI Readiness Assessments, Gemini meeting notes | Webhook | On file create/modify |
| 6 | **HUB** (Engagement Behavioral Signals) | Member login frequency, project updates, video completion status, AI Council activity signals | Scheduled | Daily (6 AM UTC) |
| 7 | **Google Calendar** (Scheduling & Attendance) | Meeting schedules, confirmed vs. actual attendance, office hours bookings, kickoff dates, 90-day milestone dates | Scheduled | Every 30 min |
| 8 | **Gmail** (Email Communication) | Client-CAIO email threads, inbound client questions, scheduling confirmations, relationship-touch messages | Scheduled | Every 15 min | *[WF-09 — DEFER-W6: build at start of Week 6 before Intake Agent]* |

**WF-09 Schema Extension** *[added at Week 6, WF-09 — do not implement until that planning session]*:

- `source` enum extension: add `gmail` to the closed enum. Updated enum: `ghl | fathom | clickup | slack | gdrive | hub | gcal | gmail`
- `record_type` disambiguation: Slack already uses `record_type=message`. Gmail must use `record_type=email_message` (new enum value) to prevent agents querying "messages" from receiving mixed Slack + email results without a source filter. Any query for `record_type=message` without a `source=slack` filter returns Slack messages only; Gmail content is returned only when `record_type=email_message` or `source=gmail` is specified.
- `domain`: `relationship` | `sensitivity`: `internal`
- `match_method`: `email_lookup` (match sender/recipient email to GHL contacts) | `match_confidence`: `medium` for matched; unmatched → quarantine namespace
- Record ID format: `gmail_[thread_id]_[message_id]`

### Metadata Schema

Every record ingested into Pinecone carries a metadata envelope. This is the nervous system of the Single Brain -- it enables agents to filter before semantic search.

**Required fields** (every record):
- `client_id` -- GHL contact ID (primary key across the entire system)
- `client_name` -- human-readable
- `source` -- ghl | fathom | clickup | slack | gdrive | hub | gcal | notion *(clickup deferred; notion added as primary PM source)*
- `record_type` -- transcript | deal_note | task | message | document | activity | event | pattern | prediction | project | wiki *(project + wiki added for Notion ingestion)*
- `phase` -- 0 | 1 | 2 | 3 | 4 | 5 | portfolio (engagement phase; 0 = pre-engagement / discovery)
- `domain` -- relationship | strategic | scope | delivery | signal | build
- `sensitivity` -- public | internal | restricted | executive | world_agent
- `created_at` / `updated_at` -- ISO 8601 UTC
- `author` -- role or agent name
- `version` -- incremented on update

**Conditional fields** (when applicable):
- `text` -- raw text the vector represents (omitted for structured metric records like HUB)
- `chunk_index` -- chunk position for chunked documents
- `total_chunks` -- total chunks for the source document
- `source_doc_id` -- Google Drive file ID or Fathom transcript ID
- `engagement_day` -- day in 90-day cycle (-1 if pre-engagement)
- `caio_id` -- assigned CAIO if applicable
- `engagement_config_id` -- unique ID for the client's engagement configuration (generated when Preparation Agent fires; used by Monitor Agent to scope queries to a specific engagement context) *[A4]*
- `pattern_category` -- taxonomized label for signal domain records used by Learning Agent to cluster similar signals across clients (e.g., "stakeholder_resistance", "timeline_compression", "council_abandonment") *[A1]*
- `prompt_version` -- version of the agent prompt that produced this record (for prediction/pattern records) *[A6]*
- `match_confidence` -- confidence of client_id match: `high` (deterministic ID from custom field/folder/channel name), `medium` (email lookup, single result), `low` (name parsing, multiple candidates). Records with `low` confidence route to quarantine namespace. *[Chatroom]*
- `match_method` -- how client_id was determined: `custom_field` | `folder_path` | `channel_name` | `email_lookup` | `name_parse` | `manual` *[Chatroom]*

**Initial pattern taxonomy** (define in Week 1, store in n8n environment variables as shared constant) *[A1]*:
1. `stakeholder_resistance` -- key stakeholders blocking or slowing adoption
2. `timeline_compression` -- engagement timeline being compressed or accelerated
3. `council_abandonment` -- AI Council participation dropping off
4. `pilot_stall` -- pilot project stalling or failing to launch
5. `scope_creep` -- requests exceeding contracted scope
6. `champion_loss` -- internal champion leaving or disengaging
7. `data_access_block` -- client unable to provide required data/access
8. `executive_misalignment` -- C-suite not aligned on AI strategy
9. `quick_win_achieved` -- early measurable success in engagement
10. `high_engagement` -- above-average participation and responsiveness
11. `kpi_movement` -- measurable KPI improvement detected
12. `renewal_signal` -- positive indicators toward contract renewal
13. `escalation_pattern` -- recurring escalation on same topic
14. `communication_gap` -- periods of low/no client communication
15. `resource_constraint` -- client lacks internal resources to execute

**HUB structured metrics -- queryability note**: HUB engagement metrics (login frequency, project updates, video completion) are structured data, not semantic text. The Build Spec (WF-06) suggests storing them with zero vectors or in ClickUp custom fields. Zero-vector records cannot be found by semantic search, which means the Monitor Agent's "What is the engagement health?" query would miss HUB data. **Recommended approach**: embed HUB metrics with descriptive text (e.g., "Client X logged in 5 times this week, completed 3/4 required videos, updated 2 projects") so they are semantically queryable alongside all other records. **Fallback**: if HUB API is unavailable, ingest a structured HUB snapshot (manual CSV export or ClickUp custom field values) into the Single Brain via a lightweight ingestion workflow. The "no agent queries any platform directly" invariant must hold -- no exceptions. If HUB data is temporarily missing, the Monitor Agent degrades health scoring for that signal rather than bypassing the Single Brain.

**Domain definitions**:

| Domain | What It Holds | Example Records |
|--------|--------------|-----------------|
| relationship | Who the client is and how they behave | Stakeholder profiles, communication patterns, HUB login frequency |
| strategic | Why they bought and what they need | Sales transcript extractions, expressed fears, success definitions |
| scope | What was sold and contracted | SOW content, KPI agreements, out-of-scope request logs |
| delivery | How the engagement is going | Task status, AI Council attendance, office hours, pilot status |
| signal | Real-time engagement health | Early flags, escalation history, health scores, risk trends |
| build | What has been built and learned | Tools deployed, AI usage policy, pilot outcomes, drive documents |

### Source-to-Domain and Source-to-Sensitivity Mappings

These mappings are applied during ingestion. They determine how records are categorized and who can access them.

**ClickUp task list --> domain mapping** (starting point, to be finalized in Week 1):
- Delivery list --> `delivery`
- Escalation list --> `signal`
- Strategy list --> `scope`

**Slack channel --> domain mapping**:
- `#escalations` --> `signal`
- `#new-client-handover` --> `scope`
- `#caio-updates` --> `delivery`
- `#client-*` --> `relationship`

**Google Drive document type --> record_type and sensitivity mapping**:
- FORM-001 --> `deal_note` / `internal`
- FORM-002 --> `document` / `internal` *(mapping not specified in Build Spec -- confirm correct record_type and sensitivity in Week 1)*
- FORM-003 --> `document` / `internal`
- FORM-004 --> `document` / `restricted`
- SOW --> `document` / `restricted`
- Session Notes --> `document` / `internal`
- Transcript --> `transcript` / `internal`
- **Unrecognized document type** --> `document` / `restricted` (fail-secure default) + alert `#ops-alerts` for manual classification *[Security Review]*

### Cross-Workflow Triggers

Ingestion workflows can trigger downstream agent workflows:
- **WF-02 (Fathom)**: If GHL deal stage = "Close Pending" at time of transcript ingestion, trigger the Intake Agent workflow after ingestion completes. This is a built-in hook in the ingestion layer, not an agent-initiated action.

### Query Interface

A reusable n8n subworkflow called by every agent. No agent queries any platform directly.

**Inputs**: `query_text`, `client_id`, `agent_name`, `domain_filter` (optional), `top_k` (default 10), `query_type` (optional, default `semantic`) *[Chatroom]*

**Security requirements** *[Security Review 2026-04-07]*:

1. **Clearance resolution from lookup table** — the caller supplies `agent_name` only. The subworkflow resolves `agent_clearance` from a trusted lookup table (n8n environment variable mapping `agent_name` → `clearance_level`). The `agent_clearance` parameter is NOT accepted from the caller. Any unrecognized `agent_name` defaults to `public` (fail-secure) and logs to `#ops-alerts`.
2. **Workflow allowlist** — only production agent workflows registered in an allowlist (n8n env var) may invoke the subworkflow. Calls from unregistered workflows are rejected and logged.
3. **Mandatory client_id** — `client_id` is required on all queries unless the resolved clearance is `executive` or `world_agent`. Queries without `client_id` from agents below `executive` clearance are rejected.
4. **Full-record exclusion** — when a record's `sensitivity` exceeds the caller's clearance, the record is excluded entirely from results. No metadata (record ID, pattern_category, author, or any other field) from above-clearance records may be returned.
5. **Quarantine isolation** — the query subworkflow MUST NOT query the `caio-unmatched` namespace under any circumstances. Quarantine review is a separate admin-only workflow.
6. **Content delimiters** — all text returned from Pinecone is wrapped with `[BEGIN RETRIEVED CONTEXT]...[END RETRIEVED CONTEXT]` delimiters so agents can distinguish retrieved content from system instructions.
7. **Query audit logging** — every call logs: `agent_name`, resolved clearance, `client_id`, `query_text`, timestamp to a dedicated append-only audit store. This log is the only detective control for permission abuse.

**Query types** *[Chatroom]*:
- `semantic` (default) -- Embed query → build clearance filter → query Pinecone → return ranked text chunks with metadata. Used for context, meaning, and pattern queries.
- `structured` (Month 4+ -- evaluate with dual-plane architecture, §9) -- Query ClickUp custom fields for numeric/threshold data. Used for metric-based queries ("which clients have health score below X?"). Same clearance enforcement and audit logging as semantic path. Designed in Week 1, built when Monitor Agent needs it.

**Flow (semantic)**: Embed query (OpenAI text-embedding-3-small via `{{$env.EMBEDDING_ENDPOINT}}`) --> Build clearance filter --> Query Pinecone --> Return ranked text chunks with metadata

**Clearance mapping** (enforced at query time):
- `public` --> can see: [public]
- `internal` --> can see: [public, internal]
- `restricted` --> can see: [public, internal, restricted]
- `executive` --> can see: [public, internal, restricted, executive] *(explicitly excludes world_agent records)*
- `world_agent` --> can see: [public, internal, restricted, executive, world_agent] *[A8]*

Note: `executive` clearance does NOT include `world_agent` records. Only the `world_agent` clearance level can access records tagged `sensitivity=world_agent`. This ensures World Agent synthesis outputs remain isolated from all other agents.

### Health Monitor

Daily watchdog (7:00 AM UTC) checks all 8 sources (ClickUp deferred, Notion added):

| Status | Condition |
|--------|-----------|
| ok | Last run < 20 min ago (or < 25h for daily workflows like HUB), 0 errors |
| warning | Last run > threshold but < 2x threshold (40 min / 50h), or 1-2 errors |
| critical | Last run > 2x threshold, or 3+ errors |

Alerts to Slack `#ops-alerts` via Slack MCP. Critical failures DM Chris directly.

### n8n Cloud Operational Constraints *[Learned during Week 1-2 build]*

1. **`$env` blocked in expressions** — n8n Cloud sets `N8N_BLOCK_ENV_ACCESS_IN_NODE`. All `{{$env.VARIABLE}}` references fail at runtime. Use hardcoded values in workflow nodes or `{{$vars.VARIABLE}}` syntax (n8n Variables, configured in Settings → Variables). All ingestion workflows use hardcoded URLs for OpenAI and Pinecone endpoints.
2. **Active version caches separately from draft** — API updates to a workflow's draft do NOT affect the running active version. To update an active workflow: deactivate → update → reactivate. This is a mandatory sequence.
3. **Schedule triggers cannot be fired via API** — Only manual "Execute workflow" button or waiting for the schedule interval. Build temporary webhook triggers for testing schedule-based workflows.
4. **GHL API v2 requires `Version` header** — Every HTTP request to `services.leadconnectorhq.com` must include header `Version: 2021-07-28`. Also: contacts endpoint only accepts `locationId` + `limit` as query params — `sortBy`/`sortOrder` cause 422 errors.

### CLI Infrastructure Management Policy *[Security Review 2026-04-08]*

**Security-critical operations (MUST):** Changes to the Query Interface subworkflow, credential assignment, webhook authorization, clearance table updates, and workflow allowlist modifications MUST be performed via CLI/API/MCP tooling with audit logging. The Query Interface workflow MUST be exported to `infra/workflows/exports/query-interface-subworkflow.json` in git after every change.

**Operational infrastructure (SHOULD):** All other infrastructure changes SHOULD be performed via CLI/API/MCP first, with manual UI interaction only when programmatic access is unavailable (e.g., initial OAuth flows, schedule trigger testing).

**Configuration files** (referenced by all workflows):
- `config/agent_clearance_lookup.json` — agent name → clearance level mapping (SEC-01)
- `config/n8n_env_vars.json` — all n8n environment variable specifications
- `config/sensitivity_levels.md` — 5-level sensitivity reference with fail-secure defaults
- `config/chunking_config.json` — per-source chunking rules for 8 data sources

### Forward-Compatibility: Agent Ecosystem Constraints

*The following sections (A3, A5, A6, A2) define operational policies that affect the Single Brain's schema design, query interface, and infrastructure decisions — even though the agents themselves are out of scope for this PRD. They are included here because they must be designed into the architecture now to avoid rework when agents are built. Schema fields like `pattern_category` [A1], `engagement_config_id` [A4], `prompt_version` [A6], and the `world_agent` sensitivity level [A8] exist in the metadata schema for the same reason.*

### Agent Security & Conflict Resolution Protocol *[A3]*

Eric Siu's implementation at Single Grain nearly emailed a client's financial data to the wrong contact because two agents operated on the same record simultaneously. This is not hypothetical -- it is a failure mode that happens when multiple agents share a data layer without a conflict resolution protocol.

**Weeks 1-5 (Single Brain build — no agents running):**

1. **Upsert idempotency** -- all record IDs are deterministic (`ghl_[contact_id]_[timestamp]`, `fathom_[transcript_id]_chunk_[index]`, etc.). Pinecone's native upsert semantics handle concurrent writes: same ID = overwrite, no collision between different source workflows. *[Chatroom — replaces ClickUp write-lock]*
2. **n8n concurrency controls** -- set workflow concurrency to max 1 execution per ingestion workflow. This prevents the same workflow from running twice simultaneously. *[Chatroom]*
3. **Agent identity on every write** -- every Single Brain upsert must include the `author` field set to the agent name. Already in the schema. Enforce it without exception.

**From Week 6 (first agent build):**

4. **Sensitivity filter enforcement** -- the query interface subworkflow must enforce the permission model and cannot be bypassed by a calling workflow. Test this explicitly.
5. **Query audit logging** -- every call to the query subworkflow logs: agent name, clearance claimed, client_id queried, timestamp. Store in a lightweight ClickUp list. This is the only way to detect permission violations after the fact. *[Chatroom]*
6. **Action log before external output** -- every agent action that produces an external output (Slack message, ClickUp task, email) must be logged to a dedicated ClickUp task *before* execution. Log first, act second. This creates an audit trail and rollback reference.

**Month 3-4 (future):** Formal conflict resolution protocol in the World Agent -- priority hierarchy for conflicting agent assessments (e.g., Monitor Agent health flag overrides Preparation Agent go-ahead). Evaluate workflow-level credential scoping so each agent workflow uses minimum required permissions only.

### Three Surfaces Only -- No Dashboard *[A5]*

The Dorsey framework is explicit: surfaces should meet humans where they already work. For ChiefAIOfficer.com, that means three surfaces and only three:

1. **Slack** -- all alerts, flags, approval requests, and agent notifications
2. **ClickUp** -- all human decisions and task completions that trigger agent workflows
3. **Monday digest** -- weekly portfolio visibility for CS Director and AIS Director

**No dashboard until Month 7+.** Dashboards require humans to remember to open them. Slack and ClickUp are already open. A dashboard built before the agents are stable is a distraction.

**Slack channel structure** (reference via n8n environment variables, never hardcoded):

| Channel | Purpose | Who Posts |
|---------|---------|-----------|
| `#ops-alerts` | Agent errors, health warnings, ingestion failures | Health Monitor, all agents |
| `#new-client-handover` | Structured posts for deal progression | Intake Agent, Handoff Agent |
| `#caio-updates` | CAIO weekly check-ins and session logs | CAIOs (human), Preparation Agent |
| `#escalations` | Formal escalation flags | Monitor Agent |
| `#portfolio-digest` | Monday morning digest for CS Director and AIS Director (read-only channel, agent writes only) | Monitor Agent, World Agent (future) |

### Prompt Versioning & Improvement Loop *[A6]*

Agent quality compounds only if prompts improve. Prompts improve only if output is measured against real outcomes.

**Implement from first agent build (Week 6):**

1. **Prompt version control** -- store all production prompts in Google Drive under `/System/Prompts/[agent_name]/`. File naming: `[agent]_prompt_v[version]_[date].txt`. The active prompt is always the highest version number. n8n workflows fetch the current version from Drive -- never hardcoded in workflow nodes.
2. **Output logging** -- every agent extraction/assessment result is stored in the Single Brain as a `prediction` record with `sensitivity=restricted`. Fields include: predicted outcome, prompt_version used, and the raw prediction content.
3. **Delta scoring (Month 3+)** -- Learning Agent compares prediction records against actual delivery domain records at 30-day marks and writes a `delta_score` back to the Single Brain: percentage of predictions that proved accurate, specific fields that were wrong.

**Monthly Prompt Review Session (starting Month 3):** AIS Director and CS Director review delta scores for all engagements that completed or hit 30 days. Identify the 1-3 fields with lowest prediction accuracy. Update extraction prompt. Increment version. Deploy. Goal: extraction accuracy improving measurably each quarter.

### Inference Endpoint Architecture *[A2]*

At current scale, all calls through the Claude API (or chosen embedding API) is correct. At 20+ concurrent engagements, costs compress margins on high-volume routine calls.

**Design now (Week 1), build later (Month 4-5):**

1. **Tag every n8n workflow node** with its call category in a comment: `CALL_TYPE: high_stakes` or `CALL_TYPE: high_volume_routine`. Costs nothing now, makes future migration straightforward.
2. **Use environment variables for API endpoints** -- configure at minimum two n8n environment variables: `{{$env.EMBEDDING_ENDPOINT}}` for the embedding API (resolved by Open Decision #1) and `{{$env.INFERENCE_ENDPOINT}}` for reasoning/agent calls (Claude API). Never hardcode URLs in workflow nodes. When local inference is added for routine calls, change the relevant environment variable.

**Call type classification:**
- **High-stakes reasoning** (always Claude API): extraction prompts, strategic risk assessment, CAIO briefing generation, cross-portfolio pattern analysis
- **High-volume routine** (migrate to local inference at scale): health monitoring checks, ingestion record embedding, routine flag evaluation, weekly digest generation, HUB activity scoring

**Month 4-5 evaluation path** (based on concurrent engagement count): (1) Ollama on Mac Mini M4 Pro 36GB -- 10-15 engagements, ~$800 one-time. (2) Mac Studio Ultra -- 20-30 engagements. (3) NVIDIA DGX Spark equivalent -- 30+ engagements. Recommended local models for routine calls: Gemma 3, Llama 3.1.

---

## 5. Success Criteria & Validation

### Validation Gate (Week 5)

The build is not done until all 4 validation queries return accurate, coherent, relevant results against a real active client. If results are noisy or irrelevant, the chunking strategy, metadata, or embedding model needs adjustment.

| # | Domains | Query | Expected Signal |
|---|---------|-------|----------------|
| 1 | Relationship + Strategic | "What are the expressed fears and anxieties for [client]?" | Fathom transcript chunks + FORM-003 Section B. Specific fears, not generic. |
| 2 | Delivery + Signal | "What is the current engagement health for [client]?" | ClickUp task status + HUB activity + calendar attendance. Current state picture. |
| 3 | Signal | "What stakeholder dynamics have been flagged for [client]?" | Fathom content + Slack escalations + CAIO notes. Named individuals, specific dynamics. |
| 4 | Cross-client (portfolio) | "What patterns exist across all clients with first-30-day friction?" | Cross-client signal domain records from multiple engagements. Validates portfolio synthesis. **Note**: This query requires signal domain data from multiple clients with 30+ days of engagement history. If only 3 test clients are in the system at Week 5 and not all have 30 days of data, this query may return thin results. Minimum threshold: at least 2 clients with 30+ days of ingested data across signal domain. If insufficient, defer this validation to Week 6-7 when more data has accumulated — do not skip it. |

### Engagement Legibility Score (North Star Metric)

**Definition**: Percentage of known client interactions captured as searchable vector records in the Single Brain.

**Formula**: `Score = (captured records) / (captured records + email gap estimate)`

**Target**: >80% legibility per active engagement within 30 days of kickoff.

**Week 5 gate**: Compute legibility score for each test client. Any client below 70% triggers a gap analysis before Phase 2 begins.

**Denominator measurement procedure**: Email is a known gap — WF-09 (Gmail ingestion) ships at Week 6 and is not in the denominator as a live count. However, it must be accounted for to avoid an artificially inflated score:

1. Estimate email volume: N emails per client per month × weeks of engagement since kickoff = email gap estimate for this client.
2. Document this estimate in the **W5-08 configuration document** (already a Task Board deliverable) as: *"Email not yet ingested — WF-09 pending. Estimated gap: [N] records."*
3. Apply the formula above using the documented estimate in the denominator.
4. Record the legibility score per client in the W5-08 document alongside the gap estimate.

This procedure must be completed before the Phase 2 go/no-go decision. Under delivery pressure, a missing email estimate defaults to the conservative assumption of 20 emails/month × engagement weeks elapsed.

**Note**: The denominator includes all 8 sources (email counted as a documented gap even though WF-09 ships at Week 6). Do not compute the score against only the 7 live sources — this understates the gap.

---

### Executive Visibility Mechanism (Board/Exec Digest)

**Format**: Weekly, produced from WF-08 (Health Monitor) output. Three wins / one watch / one open decision.

**Delivery**: Posted to `#portfolio-digest` every Monday morning alongside the CAIO digest (same channel defined in §4 [A5]).

**Contents**:
- **3 wins**: Clients with measurable positive signals this week (`quick_win_achieved`, `high_engagement`, `kpi_movement` patterns; or health monitor "ok" after a prior "warning")
- **1 watch**: The single highest-risk client based on Health Monitor signal flags (`escalation_pattern`, `communication_gap`, `council_abandonment`)
- **1 open decision**: Any pending item requiring a human decision that has been open > 5 business days (sourced from ClickUp action log)

**Timing**: Define format now. Wire automation after WF-08 is validated (Week 6+). Do not build automation in Phase 1 — the Health Monitor must be stable first.

**Note**: This digest is read-only for board/exec stakeholders. No action is taken from the digest alone — all decisions route back through ClickUp tasks.

---

### Operational Metrics (tracked from Week 2)

- **Ingestion freshness**: All scheduled sources updated within 2x their trigger interval
- **Query relevance**: Manual spot-check of 20 queries across 3 client IDs -- at least 18/20 must return semantically relevant results (human judgment)
- **Permission isolation**: Confirmed that public-level queries cannot return restricted/executive records
- **Health monitor coverage**: All 7 sources reporting status daily with correct thresholds

### Data Quality Audit (Week 1, before first ingestion) *[A9]*

The Single Brain is only as good as the data flowing into it. Before Week 2 begins, run this audit across the 3 test clients:

1. **GHL completeness** -- what % of required fields are populated per contact/deal? Flag any field below 80%.
2. **Fathom coverage** -- is there a transcript for every sales call associated with these deals? List gaps.
3. **ClickUp client_id field** -- is the custom field populated on every task for these clients?
4. **Google Drive structure** -- does each client have a folder following `/Clients/[GHL_ID]_[ClientName]/`?
5. **CAIO session notes** -- are notes consistently written to Drive after every client session, or stored informally elsewhere?

Document audit results. Fix gaps before ingestion starts. Agents cannot fix data hygiene -- only the team can.

**Month 2+ (future):** Add data quality scores to the Monday digest. Per active client: GHL record completeness %, Fathom transcript coverage %, ClickUp task coverage %, Drive document count. Any score below 70% triggers a flag.

### Sequential Agent Build Validation Protocol *[A7]*

Eric Siu ran parallel agent builds -- multiple agents on the same data layer before it was stable -- producing conflicts, cascading failures, and security gaps requiring weeks to resolve. Strict sequential validation is required.

**Mandated build order** (each agent validated before the next begins):

```
Single Brain → Intake Agent → Handoff Agent → Assignment Agent →
Preparation Agent → Monitor Agent Phase A → Learning Agent →
Monitor Agent Phase B → World Agent
```

**Go/no-go validation checklist per agent** (store as ClickUp task template: "Agent Validation -- [Agent Name]"):

1. Agent has processed 10+ real records without errors
2. Output quality reviewed by AIS Director or CS Director and confirmed accurate
3. Single Brain records written by the agent return correct results in standard query interface
4. Agent security -- no records accessed above the agent's clearance level (test explicitly)
5. Conflict test -- agent behaves correctly when a record it needs is being written by another workflow simultaneously

The next agent build does not start until all 5 criteria pass.

**Month 5+ (future):** Agent integration test suite -- a scheduled n8n workflow running a synthetic deal through the full pipeline end-to-end. Run weekly. Alert `#ops-alerts` on failure.

### Definition of Done

All 4 validation queries pass + all operational metrics meet their thresholds (ingestion within 2x interval, 18/20 query relevance, permission isolation confirmed, all 7 sources reporting) + data quality audit completed and gaps resolved + query interface subworkflow is documented for the agent team.

---

## 6. Dependencies, Risks & Constraints

### Pre-Build Dependencies *[Chatroom — reorganized into hard gates + time-boxed]*

**Hard Gates (must complete before Day 1 code):**
1. Pinecone account created and index configured (name: `single-brain`, dimensions: 1536, metric: cosine) + quarantine namespace `caio-unmatched` *[Chatroom]*
2. All n8n credentials configured and connection-tested (8 credential sets per Build Spec Section 11)
3. Embedding model confirmed: OpenAI text-embedding-3-small (Decision #1 — RESOLVED)
4. Two API endpoint environment variables configured: `{{$env.EMBEDDING_ENDPOINT}}` and `{{$env.INFERENCE_ENDPOINT}}` *[A2]*
5. Google Drive folder naming convention applied: `/Clients/[GHL_ID]_[ClientName]/`
6. ClickUp `client_id` custom field added to all task templates and backfilled on all active client tasks
7. Slack channel naming convention established: `#client-[ghl_contact_id]`
8. Fathom webhook URL registered pointing to n8n. **Security**: webhook endpoint MUST validate request authenticity via HMAC signature or callback verification. Webhook URLs MUST include a random path component.
9. ClickUp webhook registered pointing to n8n. **Security**: validate `X-Signature` HMAC header on all incoming payloads. Reject unsigned requests with 401.
10. Google OAuth configured for Drive and Calendar access
11. 3 test clients identified with existing GHL records, Fathom transcripts, ClickUp tasks, and Drive documents
12. All 5 metadata sensitivity levels (including `world_agent`) defined and team informed
13. Data quality audit completed across 3 test clients; gaps documented and fixed *[A9]*
14. Slack agent channel structure created and channel names stored in n8n environment variables *[A5]*
15. CEO review and approval of this specification

**Time-Boxed Decisions (15 min each on Day 1-2 — use defaults if unresolved):**
16. Initial pattern taxonomy — default: 15 categories listed in metadata schema *[A1]*
17. ClickUp task list --> domain mapping — default: as specified in Build Spec *[A1]*
18. HUB API availability — default: assume unavailable, build CSV fallback *[A9]*
19. `engagement_config_id` field — add to schema, defer design to Preparation Agent build *[A4]*
20. `CALL_TYPE` tagging — add incrementally as workflows are built *[A2]*
21. Google Drive `/System/Prompts/` folder — create it, not blocking for Single Brain *[A6]*
22. Agent validation ClickUp template — create it, not used until Week 6 *[A7]*
23. Learning Agent output tagging convention — document it *[A8]*
24. Semantic chunking boundary rules per source (Fathom: speaker turns, Drive: headings) *[Chatroom]*

**Platform integration decisions:**
25. **Notion** is the primary project management platform. Notion integration (WF-10) is pulled forward to Week 2 as an active ingestion source (`source=notion`, `record_type=project|document|wiki`). ClickUp (WF-03) is **deferred** — no historical data exists, credential not configured. ClickUp may be re-enabled in future phases if adopted.
26. **Credential verification gate** — Before any ingestion workflow is activated or backfill is run, all credentials must be verified against production accounts (not test/sandbox). Verification confirms: correct GHL location, correct Slack workspace, correct Google account email, correct Fathom account. See `config/` files for reference.

### Risks

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| HUB API unavailable | No engagement behavioral data | Medium | Fallback: ingest structured HUB snapshot (CSV/ClickUp export) into Single Brain via lightweight workflow. Monitor Agent degrades health scoring if data is missing — never queries platforms directly. |
| ~~Embedding model choice~~ | ~~RESOLVED~~ | -- | Decision #1 resolved: OpenAI text-embedding-3-small (1536 dim, $0.02/1M tokens). Build Spec's Claude API code superseded. |
| Embedding quality insufficient | Validation queries return noise after model is chosen | Low-Medium | Adjust chunking (token size, overlap); evaluate alternative embedding models |
| Metadata schema locked in early | Changing domains/sensitivity post-launch requires full re-ingestion | Medium | Invest in Week 1 decisions; explicit sign-off on schema before first upsert |
| Google OAuth complexity | Calendar workflow delayed (multiple CAIO accounts) | Medium | Use service account with domain-wide delegation; build Calendar workflow last |
| GHL contact ID coverage gaps | Records can't be matched to clients, skipped ingestion | Low | Enforce client_id as required field everywhere; alert on match failures to #ops-alerts |
| Multi-agent write conflicts *[A3]* | Data corruption when agents read/write same records simultaneously | Medium (mitigated) | Pinecone upsert idempotency (deterministic record IDs) + n8n concurrency-of-1 per workflow for Weeks 1-5. Agent identity on every write, query audit logging + action log from Week 6. ClickUp write-lock replaced per Chatroom consensus (TOCTOU race condition). *[Chatroom]* |
| Silent wrong-match in client ID mapping *[Chatroom]* | Wrong client context delivered to agents — trust erosion, incorrect CAIO briefings | Medium-High | `match_confidence` field on every record. Low-confidence matches (name parsing, ambiguous email) route to `caio-unmatched` quarantine namespace. Daily human review via `#ops-alerts`. Secondary validation: matched client must have active deal/engagement in GHL. |
| Data quality gaps in source systems *[A9]* | Weak agent outputs erode team trust in critical early months | Medium | Pre-ingestion data quality audit in Week 1. Monthly quality scores in Monday digest from Month 2. |
| Prompt drift without versioning *[A6]* | Month 6 agent quality identical to Month 1 -- no compounding | Medium | Prompt version control in Drive from first agent. Delta scoring from Month 3. Quarterly prompt review sessions. |
| n8n-mcp unrestricted credential access *[S2]* | Single API key gives full CRUD on all workflows + all stored credentials | High | Create least-privilege API keys per workflow group if n8n Cloud supports it. Restrict n8n API key storage to single secured machine. |
| Code node arbitrary JavaScript execution *[S3]* | Code nodes can read `process.env` and exfiltrate data via HTTP | Medium | Audit all Code nodes in production workflows. Maintain Code Node Whitelist — only approved Code nodes allowed. |
| n8n single point of failure for all credentials *[S4]* | Compromise of n8n API key exposes GHL, Slack, Google, OpenAI, Pinecone | High | Scope each platform credential to minimum permissions (`drive.readonly`, `gmail.readonly`, `calendar.events.readonly`). Quarterly credential rotation. |
| MCP npm supply chain *[S7]* | `npx -y n8n-mcp` installs unpinned version — typosquatting risk | Medium | Pin to specific version: `n8n-mcp@2.47.1`. Enable Dependabot. npm audit in pre-commit hooks. |
| Query Interface security logic readable via API *[S9]* | Clearance table, allowlist, filter logic exposed via `GET /workflows/{id}` | Medium | Export workflow to git after every change. Consider encrypting clearance table in n8n variable. |

### Constraints

- **Budget**: ~$75-125/month ceiling for the entire intelligence layer (range reflects embedding model choice)
- **Infrastructure**: Existing n8n instance handles all workflows -- no additional compute
- **Embeddings**: RESOLVED — OpenAI text-embedding-3-small (see Decision #1)
- **Timeline**: 5-week build with hard validation gate at Week 5 before any agent work begins
- **Primary key**: GHL contact ID is the single identifier across all 7 data sources
- **Re-ingestion**: If a metadata schema flaw is discovered after ingestion has begun, the recovery path is: (1) fix the schema, (2) delete the affected records from the Pinecone namespace (or delete the entire `caio-engagements` namespace if the flaw is systemic), (3) re-run all ingestion workflows from their data sources. This is why Week 1 schema decisions are critical — re-ingestion is possible but costly in time.
- **Architecture note**: Codex review suggested defining the Single Brain as two planes (semantic memory + structured operating state) rather than a single vector store. This is deferred to the Qdrant migration evaluation (Month 4+). For v1, Pinecone is the semantic plane and ClickUp is the formal structured query layer for numeric/threshold data (see Query Interface `query_type` parameter). *[Chatroom]*
- **Developer capability**: All workflows will be engineered using Claude Code skills and n8n MCP tooling. This mitigates the developer experience risk flagged by Agent Chatroom — the AI-assisted development approach provides n8n expertise via MCP context and Claude Code handles workflow logic, API integration patterns, and debugging. The 5-week timeline assumes this tooling is available from Day 1.

---

## 7. Build Sequence

### Phase 1: Single Brain Foundation (Weeks 1-5)

| Week | Days | Deliverable |
|------|------|------------|
| **Week 1** | Days 1-2 | **Decisions + Supplemental Design** -- Confirm vector store, naming conventions, field mappings, HUB API status. Additionally: finalize pattern taxonomy (15 categories) *[A1]*, design engagement_config_id field *[A4]*, establish Slack channel structure with env vars *[A5]*, create `/System/Prompts/` folder in Drive *[A6]*, tag n8n nodes with CALL_TYPE *[A2]*, configure API endpoint env vars *[A2]*, add world_agent sensitivity level to schema *[A8]*. Begin data quality audit across 3 test clients *[A9]*. Document all decisions in config. *Note: Days 1-2 are decision-heavy by design. The data quality audit may extend into Day 3 -- it must be complete before the first ingestion workflow is built. Infrastructure setup (Days 3-5) can begin in parallel once audit criteria are defined.* |
| **Week 1** | Days 3-5 | **Infrastructure** -- Create Pinecone index, store all credentials in n8n, register webhooks, create test client data structures. Complete data quality audit if still in progress. Fix data quality gaps found in audit. Create "Agent Validation" ClickUp task template *[A7]*. |
| **Week 2** | Day 1 | **WF-01: GHL Ingestion** -- Build with `match_confidence` field (all GHL matches are `high`). Test against 3 clients, verify metadata. *[Chatroom]* |
| **Week 2** | Day 2 | **Query Interface Subworkflow** -- Build immediately after first ingestion stream. Test against GHL data with 5+ queries. Every subsequent workflow validated same-day through this interface. *[Chatroom — moved from Week 4 Day 5]* |
| **Week 2** | Day 3 | **WF-02: Fathom Ingestion** -- Configure webhook. Semantic chunking: split on speaker turns first, subdivide if > 500 tokens. `match_confidence=medium` for email matches. Validate through query interface same-day. *[Chatroom]* |
| **Week 2** | Days 4-5 | **WF-03: ClickUp Ingestion** -- Build, test against 5 tasks. `match_confidence=high` (custom field). Verify domain mapping. Validate through query interface. |
| **Week 3** | Day 1 | **WF-05: Google Drive Ingestion** -- Build folder watcher. Semantic chunking: split on headings/paragraphs first, subdivide if > 500 tokens. `match_confidence=high` (folder path). Validate through query interface. *[Chatroom]* |
| **Week 3** | Day 2 | **WF-04: Slack Ingestion** -- Build channel monitor. `match_confidence=high` for `#client-*` channels, `low` for name-parsed shared channels (route to quarantine). Channel refs via env vars only *[A5]*. Validate through query interface. |
| **Week 3** | Day 3 | **WF-07: Google Calendar Ingestion** -- Build, set up OAuth/service account. `match_confidence=medium` (attendee email match). Verify attendance tracking. |
| **Week 3** | Days 4-5 | **WF-06: HUB Ingestion** -- Time-boxed to 1 day max *[Chatroom]*. 4 hours API investigation, 4 hours build or CSV fallback. If no API, implement fallback and move on. |
| **Week 4** | Days 1-2 | **WF-08: Health Monitor** -- Build daily check with match failure rate tracking per source (warning at >5% match failures/day *[Chatroom]*). Configure Slack alerts to `#ops-alerts`. Test all 7 source status checks. |
| **Week 4** | Days 3-5 | **End-to-End Validation** -- Verify all 7 sources populating, run 20 test queries, confirm permission isolation (including world_agent level). Review quarantine namespace for unresolved records. Buffer day for rework. |
| **Week 5** | Full week | **Validation Gate** -- Run all 4 validation queries against real active client. All must pass. Adjust chunking, metadata, or embedding approach and re-test until passing. Document final configuration. |

### Phase 2: Agent Ecosystem (Weeks 6-24+) -- Sequential Build *[A7]*

Each agent must pass the 5-point validation checklist before the next build begins.

| Weeks | Agent / Task | Key Supplemental Requirements |
|-------|-------------|------------------------------|
| Week 6 Days 1-2 *(time-boxed)* | **WF-09: Gmail Ingestion** *(prerequisite to Intake Agent)* | Gmail OAuth, thread grouping, `source=gmail`, `record_type=email_message`, `domain=relationship`, `sensitivity=internal`, `match_confidence=medium`. 2-day hard time-box. If WF-09 slips past Day 2, Intake Agent begins on Day 3 regardless — WF-09 continues as parallel track and merges at Week 7. Verify via query interface before Intake Agent starts. |
| 6-8 | **Intake Agent** | First implementation of: agent security protocol (write locks, action log) *[A3]*, prompt versioning *[A6]*, prediction record logging. Run agent validation checklist. |
| 9-10 | **Handoff Agent** | Conflict resolution testing -- two agents now writing to same records *[A3]*. Validate sequentially *[A7]*. |
| 11-12 | **Assignment Agent** | Uses internal-clearance data for capacity-based CAIO matching. Predictive outcome-based matching is a World Agent function (Month 6+). Design query patterns to be extensible for future portfolio-level queries when World Agent is live. |
| 13-15 | **Preparation Agent** | Implement DRI engagement configuration *[A4]*: engagement_config_id generation, structured config JSON in ClickUp + Single Brain. ClickUp Active/Closed status operational. Three surfaces fully operational *[A5]*. |
| 16-20 | **Monitor Agent Phase A + Learning Agent** | Learning Agent implements delta scoring and prompt improvement signal *[A6]*. First Prompt Review Session at Month 3. Data quality scores in Monday digest *[A9]*. |
| Month 4-5 | **Local Inference Evaluation** | Evaluate based on concurrent engagement count *[A2]*. Migrate high_volume_routine calls if 15+ engagements. |
| Month 6+ | **Monitor Agent Phase B** | Enhanced with Learning Agent pattern data. Integration test suite *[A7]*. |
| Month 6+ | **World Agent** | Requires 90+ days of Single Brain data. Functions: conflict arbitration, pattern synthesis, predictive CAIO matching, portfolio risk ranking *[A8]*. Runs as daily scheduled workflow, not real-time. |
| Month 7+ | **Portfolio Dashboard Phase A** | Slack-native Monday digest (already built via Monitor Agent). Phase B (visual dashboard) only after Phase A validated for 6+ weeks *[A5]*. |
| Month 4+ | **Dual-Plane Architecture Evaluation** | Evaluate semantic + structured plane (see Section 9). Proceed only if v1 is validated, structured workarounds have caused friction, and Qdrant migration is under review. |
| Future | **Notion Integration** | Notion as project management platform + future Single Brain ingestion stream (`source=notion`). |

### Month 5-6 Planning Notes

These items are deferred and must not be designed into Phase 1 or Phase 2 agent builds. Review at Month 5 before Monitor Agent Phase B begins.

**Entropy Mechanism**: The Single Brain will accumulate stale records over time — clients who have churned, outdated relationship context, superseded strategic assessments. By Month 6, stale volume will affect query relevance for active engagements. At Month 5-6 planning, design a time-decay or explicit archival mechanism. Options: (a) scheduled n8n workflow marking records older than 180 days with `sensitivity=archived` (queryable but deprioritized), (b) separate Pinecone namespace for archived records, (c) explicit deletion of records for closed engagements. Decision gates: v1 validated, Monitor Agent Phase A live, Learning Agent producing delta scores. Do not design before Month 5 — the right approach depends on observed query degradation patterns.

**Proactive Intelligence Layer**: The current Single Brain is reactive — agents query it when triggered. The north star for Phase 2 is a proactive layer where the Monitor Agent pushes intelligence to CAIOs before they ask. This is the natural extension of the `#portfolio-digest` surface. Frame: "From query-on-demand to pattern-push." Design this into Monitor Agent Phase B at Month 5-6. Prerequisite: Learning Agent must be live and producing reliable delta scores. Do not attempt proactive push before delta scoring is validated.

---

## 8. Resolved Decisions

### Decision #1: Embedding Model — RESOLVED

The build spec describes using Claude's Messages API (`claude-sonnet-4-6`) with a system prompt instructing it to return a 1536-float array. **This does not work** -- Claude chat models are not embedding models and will not produce deterministic, high-quality vector representations suitable for semantic search. Agent Chatroom debate (3 agents, unanimous) confirmed this is a guaranteed failure, not a risk.

**Decision**: Use **OpenAI text-embedding-3-small** (1536 dimensions, $0.02/1M tokens). This is the default embedding model for the Single Brain. The Build Spec's Claude Messages API embedding code samples are superseded by this decision. All ingestion workflows and the query interface must use `{{$env.EMBEDDING_ENDPOINT}}` pointing to the OpenAI embeddings API.

**Fallback**: If Anthropic ships a dedicated embedding endpoint before build starts, evaluate it. Otherwise, text-embedding-3-small is final. Do not reopen this decision.

---

## 9. Post-V1: Dual-Plane Architecture (Semantic + Structured)

*This section is deferred. Do not implement until v1 is fully validated (all 4 validation queries passing, all 7 sources operational, all operational metrics green). Evaluate during the Qdrant migration window (Month 4+).*

### The Problem V1 Exposes

The single-plane design (Pinecone only) works for semantic queries — "What fears did the client express?" — but creates workarounds for structured data:

- **HUB metrics** embedded as prose ("Client X logged in 5 times") because zero-vector records are unsearchable
- **Threshold queries** ("Which clients logged in fewer than 3 times?") cannot be answered reliably by cosine similarity
- **Aggregations** ("Count of records per source per client") are not what vector databases optimize for
- **Write locks and audit logs** stored in ClickUp because they are transient operational state, not semantic content
- **Engagement configs** (structured JSON) stored in ClickUp custom fields rather than a queryable structured store
- **Delta scores** (numeric prediction accuracy) need exact comparison, not fuzzy similarity

The v1 `query_type` parameter (`semantic` vs `structured`) acknowledges this gap. The structured path routes to ClickUp custom fields as a stopgap.

### The Dual-Plane Design

After v1 validation, introduce a formal structured plane alongside the semantic plane:

```
                    ┌─────────────────────────────────┐
                    │        THE SINGLE BRAIN          │
                    │   (Query Interface Subworkflow)   │
                    └──────────┬──────────┬────────────┘
                               │          │
                 ┌─────────────▼──┐  ┌────▼─────────────┐
                 │ Semantic Plane  │  │ Structured Plane  │
                 │  (Pinecone →    │  │  (Postgres/       │
                 │   Qdrant)       │  │   Supabase)       │
                 │                 │  │                   │
                 │ Transcripts     │  │ HUB metrics       │
                 │ Documents       │  │ Health scores      │
                 │ Slack threads   │  │ Engagement configs │
                 │ Deal notes      │  │ Write locks        │
                 │ Session notes   │  │ Audit logs         │
                 │                 │  │ Prediction records │
                 │ Queried by      │  │ Delta scores       │
                 │ meaning         │  │ Pattern counts     │
                 │                 │  │                   │
                 │                 │  │ Queried by exact   │
                 │                 │  │ value, threshold,  │
                 │                 │  │ aggregation        │
                 └─────────────────┘  └───────────────────┘
```

### What Changes

- The **query interface subworkflow** remains the single entry point. Agents do not know which plane serves their query. The subworkflow routes internally based on `query_type`.
- **Semantic queries** (default) → Pinecone/Qdrant, unchanged from v1
- **Structured queries** → Postgres/Supabase, answering threshold, count, aggregation, and exact-match questions
- **Hybrid queries** → both planes, results merged
- Both planes share `client_id` as primary key and enforce the same sensitivity model

### What It Unlocks

| Capability | V1 (single-plane) | V2 (dual-plane) |
|-----------|-------------------|-----------------|
| "What fears did the client express?" | Works (semantic search) | Same |
| "Which clients logged in < 3 times this week?" | Unreliable (cosine similarity on prose) | Exact (SQL WHERE clause) |
| "Count of escalations per client this month" | Not possible | Direct aggregation |
| Write lock coordination | ClickUp API round-trip (TOCTOU risk) | Database row with TTL (atomic) |
| Prediction accuracy tracking | Embedded as text, hard to compare | Numeric column, direct comparison |
| Portfolio risk ranking (World Agent) | Approximate | Exact scoring with real aggregation |

### Evaluation Criteria (Month 4+)

Proceed with dual-plane only if:
1. V1 is fully validated and stable (all 4 queries pass, health monitor green for 30+ days)
2. At least 2 structured-data workarounds have caused friction during agent builds (Weeks 6-15)
3. The Qdrant migration is already being evaluated (natural architecture review window)
4. The structured plane can be implemented on Supabase free tier or equivalent (~$0-25/month)

### Estimated Cost

- Supabase free tier: $0 (up to 500MB, 50K monthly active users)
- Supabase Pro: $25/month if free tier exceeded
- No change to Pinecone/Qdrant costs
- Implementation: ~1 week to build structured plane + migrate relevant data + update query interface routing

---

## 10. Post-Phase 2 Expansion: Customer-of-Client Intelligence (Month 6+)

The two-sided world model (§1) is complete when both sides are populated: Side 1 (internal operations, Weeks 1-5) and Side 2 (portfolio-level engagement patterns, Month 3+). This section describes a post-Phase 2 initiative that extends the Single Brain's intelligence outward — not a third side of the world model, but an outward-facing intelligence layer about the clients' own customers and markets.

**What it is**: Structured intelligence about each client organization's customers, competitive environment, and market signals — ingested from sources the client provides or consents to share. Examples: customer NPS trends, win/loss data from the client's CRM, market intelligence reports.

**Why it matters**: CAIOs currently advise on AI adoption without visibility into the client's own customer dynamics. A CAIO who knows that a client's customer churn is accelerating can target the AI Council session very differently than one operating blind on the client's internal environment.

**What it is not**: This is not a second implementation of the Company World Model. It does not add a new Pinecone index or change the query interface. It extends the existing schema with a new domain value (`customer`) and a new source category (`client_provided`) under the existing ingestion architecture.

**Prerequisites**: Monitor Agent Phase B live, World Agent live, at least 3 engagements with active Learning Agent delta scores, explicit client consent and data-sharing agreement for each client enrolled.

**Build trigger**: Do not design until Month 6 planning. At that point, evaluate: (1) which clients are willing to share customer data, (2) what sources are tractable (NPS tools, client CRMs), (3) whether the query interface needs extension for the `customer` domain.

---

## 11. References

- **Build Specification**: `docs/SingleBrain_Build_Specification.pdf` (source PDF) / `docs/SingleBrain_Build_Specification.txt` (text extract) -- complete technical spec with workflow details, code patterns, credential reference, and metadata schema
- **Supplemental Technical Advisory**: `docs/SingleBrain_Supplemental_Technical_Advisory.pdf` / `docs/SingleBrain_Supplemental_Technical_Advisory.txt` -- 9 architectural recommendations (A1-A9) from framework review session incorporating Eric Siu / Single Grain implementation experience
- **Framework**: Dorsey & Botha, "From Hierarchy to Intelligence" (March 31, 2026) -- [Sequoia Capital](https://sequoiacap.com/article/from-hierarchy-to-intelligence/)
- **Ingestion workflow details**: Build Spec Sections 6-7 (n8n workflow specifications, shared embedding/upsert patterns)
- **Credential reference**: Build Spec Section 11 (all 8 credential sets with sources)
- **Cost breakdown**: Build Spec Section 12

### Supplemental Advisory Cross-Reference

| Advisory | Category | PRD Sections Affected |
|----------|----------|-----------------------|
| A1: Two-sided world model | Build Now | Section 1 (Vision), Section 4 (Metadata Schema -- pattern_category, taxonomy) |
| A2: Local inference layer | Design Now, Build Later | Section 4 (Inference Endpoint Architecture), Section 7 (Week 1 + Month 4-5) |
| A3: Agent security | Build Now | Section 4 (Agent Security Protocol), Section 6 (Risks), Section 7 (Week 6-8) |
| A4: DRI agent teams | Design Now, Build Later | Section 4 (Metadata -- engagement_config_id), Section 7 (Week 13-15) |
| A5: Three surfaces only | Build Now | Section 4 (Three Surfaces), Section 7 (all Slack references) |
| A6: Prompt versioning | Build Now | Section 4 (Prompt Versioning), Section 6 (Risks), Section 7 (Week 6+) |
| A7: Sequential validation | Build Now | Section 5 (Validation Protocol), Section 7 (Phase 2 agent sequence) |
| A8: World Agent data model | Design Now, Build Later | Section 3 (Permission Model -- world_agent), Section 4 (Clearance mapping), Section 7 (Month 6+) |
| A9: Data quality audit | Build Now | Section 5 (Data Quality Audit), Section 6 (Risks), Section 7 (Week 1) |

---

*ChiefAIOfficer.com -- Single Brain PRD -- April 2026 -- Confidential*
