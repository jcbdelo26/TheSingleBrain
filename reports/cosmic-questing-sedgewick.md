# Plan: Single Brain System — Week 1-2 Implementation via Subagent-Driven Development

> **Context**: Day 0 is complete. CEO approved PRD (D-02). Security review applied (23 findings, all critical/high fixes merged into PRD + Task Board). All planning documents committed. This plan executes the build using SDD — fresh subagent per task, two-stage review (spec compliance + code quality).
>
> **Previous plan (Day 0 Completion)**: All steps completed. Verification results, security review, and Data Environment Guide delivered. See git history for details.

---

## Step 0 — Wire n8n MCP Server

**File**: `.mcp.json`

Add to `mcpServers`:

```json
"n8n": {
  "command": "npx",
  "args": ["-y", "n8n-mcp"],
  "env": {
    "N8N_API_URL": "https://chiefaiofficer.app.n8n.cloud",
    "N8N_API_KEY": "USER_PROVIDED_KEY",
    "MCP_MODE": "stdio",
    "LOG_LEVEL": "error"
  }
}
```

**Security**: The API key goes in `.mcp.json` which is gitignored by default in most setups. Verify `.mcp.json` is in `.gitignore` — if not, move the key to a `.env` file and reference it.

**Verification**: After adding, run `/mcp` to confirm the n8n server shows as connected. Then test with a simple list-workflows call.

---

## Step 1 — Week 1 Configuration Documentation (No n8n Required)

These tasks produce JSON/markdown config files consumed by the n8n workflows. They can be dispatched as subagents in parallel.

### Task 1.1: Agent Clearance Lookup Table (SEC-01 Critical Fix)

**File**: `config/agent_clearance_lookup.json`

**Spec** (from PRD §4 Security Requirements):
- JSON map: `agent_name` → `clearance_level`
- Every agent from PRD §3 must have an entry
- Default for unrecognized agent: `public` (fail-secure)
- Used by the query interface subworkflow to resolve clearance — caller supplies `agent_name` only

**Agents to include**:
| Agent | Clearance |
|-------|-----------|
| intake_agent | internal |
| handoff_agent | internal |
| assignment_agent | internal |
| preparation_agent | internal |
| monitor_agent | internal |
| cs_director_agent | restricted |
| ais_director_agent | restricted |
| world_agent | world_agent |
| learning_agent | internal |
| health_monitor | internal |

Also include: `query_interface_default` → `public`

### Task 1.2: n8n Environment Variable Specification

**File**: `config/n8n_env_vars.json`

**Spec**: Document ALL n8n environment variables the system needs, with:
- Variable name
- Value type (string, JSON array, URL)
- Example value
- Which workflow(s) consume it
- Whether it's a secret (stored in credential store) or config (env var)

**Variables to include** (from PRD §4, §6, Implementation Plan):
- `EMBEDDING_ENDPOINT` — `https://api.openai.com/v1/embeddings`
- `INFERENCE_ENDPOINT` — `https://api.anthropic.com/v1/messages`
- `PATTERN_TAXONOMY` — JSON array of 15 pattern categories
- `CLICKUP_DOMAIN_MAPPING` — JSON: `{"Delivery": "delivery", "Escalation": "signal", "Strategy": "scope"}`
- `SLACK_CHANNEL_OPS_ALERTS` — channel name
- `SLACK_CHANNEL_NEW_CLIENT_HANDOVER` — channel name
- `SLACK_CHANNEL_CAIO_UPDATES` — channel name
- `SLACK_CHANNEL_ESCALATIONS` — channel name
- `SLACK_CHANNEL_PORTFOLIO_DIGEST` — channel name
- `AGENT_CLEARANCE_TABLE` — JSON from Task 1.1
- `WORKFLOW_ALLOWLIST` — JSON array of registered workflow IDs
- `CHUNKING_CONFIG` — JSON from Task 1.4

### Task 1.3: Sensitivity Levels Documentation

**File**: `config/sensitivity_levels.md`

**Spec** (from PRD §3):
- Document all 5 levels with: level name, who can read, what it covers, examples
- Include the clearance mapping array per level (what sensitivity values are visible)
- Include the fail-secure default for unrecognized document types → `restricted`

### Task 1.4: Chunking Boundary Rules

**File**: `config/chunking_config.json`

**Spec** (from PRD §4, Implementation Plan Week 1 decision #24):
- Per-source chunking rules:
  - Fathom: split on speaker turns first, subdivide if >500 tokens with 50-token overlap
  - Drive: split on headings/paragraphs first, subdivide if >500 tokens with 50-token overlap
  - Slack: group by `thread_ts`, combine into single text block
  - GHL: no chunking (single record per contact/deal)
  - ClickUp: no chunking (single record per task, upsert)
  - Calendar: no chunking (single record per event)
  - HUB: no chunking (single record per client per day)
- Include `chunk_index` and `total_chunks` metadata fields for chunked sources
- Token counting method: approximate via character count (1 token ≈ 4 chars)

---

## Step 2 — Week 2 n8n Workflow Builds (Requires n8n MCP)

These are dispatched sequentially via SDD (one subagent per workflow, spec review, quality review).

### Task 2.1: WF-01 — GHL Ingestion Workflow

**Spec** (from Implementation Plan Week 2 Day 1):
- **Trigger**: n8n Schedule (every 15 min)
- **Flow**: GHL API → extract fields → build text block → embed via `{{$env.EMBEDDING_ENDPOINT}}` → upsert to Pinecone namespace `caio-engagements`
- **Record ID**: `ghl_[contact_id]_[timestamp]`
- **Metadata**: `source=ghl`, `record_type=deal_note`, `domain=relationship`, `sensitivity=internal`, `match_confidence=high`, `match_method=custom_field`
- **n8n concurrency**: max 1 execution
- **Verification**: Records visible in Pinecone dashboard for 3 test clients
- **GHL API v2 requirements** (learned from test executions):
  - Header: `Version: 2021-07-28` (mandatory)
  - Query params: `locationId=FgaFLGYrbGZSBVprTkhR`, `limit=100` (only valid params — no `sortOrder` or `sortBy`)
  - Endpoint: `GET https://services.leadconnectorhq.com/contacts/`
  - Auth: HighLevel OAuth2 credential (predefined)

**Debug log:**
- Exec 10210: 401 — missing Version header → FIXED
- Exec 10211: 422 — `sortOrder` not a valid GHL v2 parameter → FIX: remove sortBy + sortOrder, keep only locationId + limit

### Task 2.2: Query Interface Subworkflow (SECURITY-CRITICAL)

**Version Control Requirement**: After every change to the Query Interface, export the workflow JSON to `infra/workflows/exports/query-interface-subworkflow.json` and commit to git. This is the only security-critical workflow with a git export requirement — all modifications must be auditable.

**Spec** (from PRD §4 + Security Review SEC-01, SEC-02):
- **Inputs**: `query_text`, `client_id`, `agent_name`, `domain_filter`, `top_k`, `query_type`
- **Security** (7 requirements from PRD):
  1. Resolve clearance from `AGENT_CLEARANCE_TABLE` env var using `agent_name`
  2. Validate caller workflow ID against `WORKFLOW_ALLOWLIST`
  3. Require `client_id` unless resolved clearance is `executive` or `world_agent`
  4. Exclude entire records (not just text) when sensitivity exceeds clearance
  5. Never query `caio-unmatched` namespace
  6. Wrap returned text with `[BEGIN RETRIEVED CONTEXT]...[END RETRIEVED CONTEXT]`
  7. Log every query: agent_name, clearance, client_id, query_text, timestamp
- **Flow**: Resolve clearance → validate allowlist → embed query → build filter → query Pinecone → filter results → wrap content → log → return
- **Clearance mapping**:
  - `public` → `[public]`
  - `internal` → `[public, internal]`
  - `restricted` → `[public, internal, restricted]`
  - `executive` → `[public, internal, restricted, executive]`
  - `world_agent` → `[public, internal, restricted, executive, world_agent]`

### Task 2.3: WF-02 — Fathom Ingestion Workflow

**Spec** (from Implementation Plan Week 2 Day 3):
- **Trigger**: Webhook (Fathom POST on transcript ready)
- **Webhook auth**: Validate signature or callback verification (SEC-03)
- **Chunking**: Split on speaker turns, subdivide if >500 tokens with 50-token overlap
- **Client matching**: Email lookup in GHL → `match_confidence=medium`, `match_method=email_lookup`
- **Secondary validation**: Matched client must have active deal in GHL
- **Unmatched**: Route to `caio-unmatched` + alert `#ops-alerts`
- **Cross-workflow trigger**: If deal_stage = "Close Pending", trigger Intake Agent
- **Record ID**: `fathom_[transcript_id]_chunk_[index]`
- **Metadata**: `source=fathom`, `record_type=transcript`, `domain=strategic`, `sensitivity=internal`

### Task 2.4: WF-03 — ClickUp Ingestion Workflow

**Spec** (from Implementation Plan Week 2 Days 4-5):
- **Trigger**: Webhook (ClickUp POST on task create/update/comment)
- **Webhook auth**: Validate `X-Signature` HMAC header (SEC-03)
- **Client matching**: Read `client_id` custom field → `match_confidence=high`, `match_method=custom_field`
- **Record ID**: `clickup_[task_id]` (upsert — same ID overwrites, increment version)
- **Metadata**: `source=clickup`, `record_type=task`, `domain` mapped by task list name, `match_confidence=high`, `match_method=custom_field`

---

## SDD Execution Sequence

| Order | Task | Model | Dependencies |
|-------|------|-------|-------------|
| 1a | Task 1.1: Clearance lookup table | haiku | None |
| 1b | Task 1.2: Env var specification | haiku | None |
| 1c | Task 1.3: Sensitivity levels doc | haiku | None |
| 1d | Task 1.4: Chunking config | haiku | None |
| 2 | Step 0: Wire n8n MCP | manual | API key from user |
| 3 | Task 2.1: WF-01 GHL Ingestion | sonnet | n8n MCP live + config files |
| 4 | Task 2.2: Query Interface | opus | WF-01 data in Pinecone |
| 5 | Task 2.3: WF-02 Fathom Ingestion | sonnet | Query Interface live |
| 6 | Task 2.4: WF-03 ClickUp Ingestion | sonnet | Query Interface live |

**Tasks 1a-1d** dispatch in parallel (all independent).
**Tasks 2.1-2.4** dispatch sequentially (each validated before next).
**Query Interface (Task 2.2)** uses opus — it's the security-critical backbone.

## Verification

| Step | How to verify |
|------|---------------|
| Step 0 | `/mcp` shows n8n server connected; list-workflows returns response |
| Task 1.1-1.4 | Config files exist in `config/` with correct structure |
| Task 2.1 | GHL records visible in Pinecone for 3 test clients |
| Task 2.2 | 5+ test queries return correct results; permission isolation passes |
| Task 2.3 | Fathom transcript chunks in Pinecone; "What fears did [client] express?" returns content |
| Task 2.4 | ClickUp task records in Pinecone; domain mapping verified |

---

## CLI-First Infrastructure Management — Tech Stack Connection Strategy

> **Context**: During the WF-01 build session, we managed the entire infrastructure lifecycle from Claude Code CLI via MCP — created Pinecone indexes, built n8n workflows, assigned credentials, debugged API errors, and validated end-to-end — without opening a single platform UI (except one "Execute" click). This section formalizes that pattern as the operational model for connecting all ChiefAIOfficer.com platforms.

### The Pattern That Worked

```
Claude Code CLI → MCP Server → Platform API → Create/Read/Update/Validate
```

**What we proved with WF-01:**
- Created 4 n8n workflows (38 nodes) programmatically via `n8n-mcp`
- Assigned credentials to specific nodes via API (`updateNode` with `credentials.*` path)
- Fixed GHL API v2 issues (Version header, locationId, invalid params) without touching n8n UI
- Validated execution results by pulling execution data via API
- Managed n8n environment variables via REST API (create, delete, recreate)

### Tech Stack Connection Map

| Platform | MCP Server | API Endpoint | What It Enables from CLI |
|----------|-----------|-------------|------------------------|
| **n8n** (workflows) | `n8n-mcp` ✅ CONNECTED | `chiefaiofficer.app.n8n.cloud/api/v1` | Create/update/test workflows, manage credentials, read executions, set variables |
| **Pinecone** (vector DB) | None — use HTTP via n8n | `single-brain-*.pinecone.io` | Upsert/query vectors, manage namespaces (via n8n workflows or direct HTTP) |
| **GHL** (CRM) | None — use HTTP via n8n | `services.leadconnectorhq.com` | Read contacts/deals, manage custom fields, monitor pipeline (via n8n or direct HTTP) |
| **Slack** | `claude.ai Slack` (OAuth proxy) | `slack.com/api` | Read/send messages, manage channels, post alerts. Needs OAuth auth flow. |
| **ClickUp** | None — use HTTP via n8n | `api.clickup.com/api/v2` | Read/create tasks, manage custom fields, query workspaces |
| **Google Drive** | None — use Google API via n8n | `googleapis.com/drive/v3` | List/read files, monitor folders, extract document content |
| **Google Calendar** | None — use Google API via n8n | `googleapis.com/calendar/v3` | Read events, check attendance, query schedules |
| **Fathom** | None — use HTTP via n8n | `api.fathom.video/v2` | Fetch transcripts, register webhooks |
| **Gmail** | `claude.ai Gmail` (OAuth proxy) | `gmail.googleapis.com/v1` | Read email threads (Week 6 WF-09). Needs OAuth auth flow. |
| **OpenAI** (embeddings) | None — direct HTTP | `api.openai.com/v1/embeddings` | Generate embeddings for all ingestion workflows |
| **Anthropic** (inference) | Built-in Claude API | `api.anthropic.com/v1/messages` | Agent reasoning calls in Phase 2 |

### Connection Priority for Week 1-2

| Priority | Platform | Connection Method | Status |
|----------|----------|------------------|--------|
| 1 | n8n | `n8n-mcp` (direct API key) | ✅ CONNECTED — full CRUD on workflows, credentials, variables, executions |
| 2 | Pinecone | Via n8n HTTP Request nodes | ✅ CONNECTED — upsert validated, record confirmed in dashboard |
| 3 | GHL | Via n8n HighLevel OAuth2 credential | ✅ CONNECTED — contacts API v2 working (Version header + locationId) |
| 4 | OpenAI | Via n8n OpenAI credential | ✅ CONNECTED — text-embedding-3-small generating 1536-dim vectors |
| 5 | Slack | Via n8n Slack credential | ⚠️ PARTIAL — credential exists but `#ops-alerts` channel not created yet |
| 6 | ClickUp | Via n8n HTTP Header Auth | 🔲 DEFERRED — credential not yet created |
| 7 | Fathom | Via n8n HTTP Header Auth | ✅ Credential exists (`Fathom @doc`) — webhook not yet registered |
| 8 | Google Drive | Via n8n Google Drive OAuth2 | ✅ Credential exists (`Google Drive account 6`) — workflow not yet built |
| 9 | Google Calendar | Via n8n Google Calendar OAuth2 | ✅ Credential exists (`Google Calendar account 5`) — workflow not yet built |
| 10 | Gmail | Via n8n Gmail OAuth2 | ✅ Credential exists (`doc@chiefaiofficer`) — Week 6 build |

### MCP Servers to Evaluate for Direct CLI Access

Beyond n8n-as-proxy, some platforms would benefit from dedicated MCP servers for faster iteration:

| Platform | MCP Server Candidate | Value Proposition | Priority |
|----------|---------------------|-------------------|----------|
| **Pinecone** | `pinecone-mcp` (if exists) | Direct vector operations from CLI — query, upsert, delete without n8n roundtrip | **High** — TESTING GAP: all Pinecone ops currently route through n8n. No isolated query testing without running full workflow. Evaluate `pinecone-mcp` availability in Week 1. |
| **Slack** | `slack-mcp` or `claude.ai Slack` | Direct channel management, message reading, bot configuration from CLI | Medium — useful for creating `#ops-alerts` and testing notifications |
| **ClickUp** | `clickup-mcp` (if exists) | Direct task/list management, custom field creation from CLI | Medium — useful for audit log setup and agent validation templates |
| **GHL** | Custom MCP wrapping GHL API | Direct contact/deal operations without n8n proxy | Low — n8n proxy is sufficient |
| **Google Workspace** | Google MCP servers | Direct Drive/Calendar/Gmail operations | Low — n8n OAuth credentials already handle this |

### Lessons Learned from WF-01 Build

| Lesson | Impact | Recommendation |
|--------|--------|---------------|
| n8n Cloud blocks `$env` in expressions | All `$env.VARIABLE` references fail at runtime | Use hardcoded values or `$vars.VARIABLE` syntax. Document in CLAUDE.md. |
| n8n active version caches separately from draft | API updates to draft don't affect running workflows | Always deactivate → update → reactivate when modifying active workflows |
| GHL API v2 requires `Version` header | Every GHL HTTP request needs `Version: 2021-07-28` header | Add to all GHL-facing nodes. Document in Implementation Plan. |
| GHL contacts endpoint rejects unknown params | `sortBy`/`sortOrder` cause 422 errors | Only use documented params: `locationId`, `limit`, `query`. Test each endpoint. |
| GHL API gotchas catalog missing | Team learned quirks by trial-and-error; future devs will repeat | Centralized reference needed: (1) v2 requires `Version: 2021-07-28` on all requests, (2) contacts only accepts `locationId`, `limit`, `query`, (3) rate limit 120 req/min, (4) pagination via `limit`+`offset` not cursor |
| n8n IF node routing: output[0]=true, output[1]=false | Easy to wire error alerts to the wrong branch | Always verify IF routing after creation. Label branches explicitly. |
| Manual "Execute workflow" button is only way to test schedule-triggered workflows | API cannot trigger schedule-based workflows | Build a temporary webhook trigger for testing, or accept UI click for schedule triggers |
| Partial ingestion: source returns 500 or truncated payload | Workflow silently processes partial data | Implement per-source retry (3× exponential backoff). If all fail, pause + alert #ops-alerts. Never silently ingest partial data. |
| Credential rotation ceremony undocumented | API keys expire with no advance notice | Rotation process: (1) create new credential, (2) assign to test workflow, (3) verify 24h, (4) bulk-reassign to production, (5) delete old. Quarterly schedule. |
| Webhook auth testing not integrated into build | Webhooks accept unauthenticated POST by default | Add auth header validation to each webhook node. Test auth failure case before production deploy. |
| Cross-workflow trigger testing missing | Workflow A calls B; if B fails silently, A continues unaware | Test in staging: (1) trigger A, (2) confirm B invoked + completes, (3) verify A receives B's response. Document expected response schema. |

### Workflow Build & Verification Checklist

**Before marking any workflow as production-ready:**

1. **IF node output routing** — n8n IF nodes: output[0]=true, output[1]=false. After wiring any IF node:
   - Verify success path connects to output[0]
   - Verify error path connects to output[1]
   - Label both branches explicitly in the node
   - Test with both true and false inputs

2. **Credential assignment** — Verify all HTTP Request nodes have credentials assigned and can reach their endpoints

3. **GHL-specific** — All GHL nodes include `Version: 2021-07-28` header and use only documented parameters

4. **Schedule trigger testing** — Use temporary webhook trigger for testing, then swap to schedule before activation

5. **Query Interface changes** — Export workflow JSON to `infra/workflows/exports/query-interface-subworkflow.json` and commit to git after every change

### Security Review Findings (CLI Infrastructure — 2026-04-08)

**5 new findings from parallel security review of CLI-first strategy:**

| # | Severity | Finding | Mitigation | Task |
|---|----------|---------|-----------|------|
| S2 | **critical** | n8n-mcp has unrestricted credential access — single API key gives full CRUD on all workflows + all stored credentials (GHL, Slack, OpenAI, Pinecone, Google, Fathom) | Create least-privilege API keys per workflow group if n8n Cloud supports it. If not, restrict n8n API key storage to single secured machine. | W1-00 |
| S3 | **critical** | Code nodes in workflows can execute arbitrary JavaScript including `process.env` reads and HTTP exfiltration | Audit all Code nodes in production workflows. Document Code Node Whitelist — only approved Code nodes allowed. Consider moving complex logic to isolated backend functions. | W1-00 |
| S4 | **critical** | n8n is single point of failure for all platform credentials — compromise of n8n API key exposes GHL contacts, Slack channels, Google Drive, Gmail, OpenAI billing | Scope each platform credential to minimum required permissions (e.g., `drive.readonly` not `drive.file`, `gmail.readonly` not `gmail.send`). Create read-only vs write-only credentials per workflow. | W1-10a |
| S7 | **high** | `npx -y n8n-mcp` installs latest version without pinning — supply chain attack vector via typosquatting or compromised npm account | Pin to specific version in `.mcp.json`: `["npx", "-y", "n8n-mcp@2.47.1"]`. Add npm audit to pre-commit hooks. Enable Dependabot. | W1-00 |
| S9 | **high** | Query Interface workflow definition (including clearance table, allowlist logic, filter expressions) is readable via `GET /workflows/{id}` — security logic exposed | Restrict API access to Query Interface. Export workflow to git but strip security-sensitive values. Consider encrypting clearance table in n8n variable. | W2-04 |

**Immediate action (Day 1):**
1. ~~Rotate n8n API key~~ ✅ DONE
2. ~~Pin n8n-mcp to version 2.47.1~~ ✅ DONE
3. Scope OAuth credentials to minimum required permissions

## Step 4 — Credential Account Verification (BEFORE Backfill)

**Why**: Before widening filters to backfill 48h of data, verify each credential connects to the correct production account — not a test/sandbox or wrong team member's personal account.

**Status**: ⏳ PENDING USER VERIFICATION

| # | Credential | n8n Owner | Concern | User Verified? |
|---|-----------|-----------|---------|---------------|
| 1 | `HighLevel account` (GHL) | Chris Daigle | locationId `FgaFLGYrbGZSBVprTkhR` — is this CAIO production? | [ ] |
| 2 | `Slack account 11` | Chris Daigle | Which workspace? Must be ChiefAIOfficer workspace. | [ ] |
| 3 | `Google Calendar account 5` | "My project" (different owner) | ⚠️ Different n8n project owner — which Google email? | [ ] |
| 4 | `Google Drive account 6` | Chris Daigle | Which Google email? Must own `/Clients/` folders. | [ ] |
| 5 | `OpenAi account 5` | Chris Daigle | Which org? Must have billing active. | [ ] |
| 6 | `Fathom @doc` | "by Max" (not Chris) | ⚠️ Created by different team member — still valid? | [ ] |
| 7 | `Pinecone (Header Auth 7)` | Chris Daigle | ✅ VERIFIED — created today, record confirmed | [x] |

**How to verify**: n8n → Credentials → click each one → confirm connected account/email/workspace matches CAIO production.

**Gate**: Do NOT proceed with 48h backfill until credentials 1-4 and 6 are confirmed correct.

## Credential Account Verification & Reconnection Guide

> **Context**: Before backfilling data, we must ensure every credential connects to the correct ChiefAIOfficer production account. Two credentials need reconnecting (Google Calendar, Google Drive). This guide walks through verifying each credential and creating new ones for CEO + Head of Sales.

### Who Needs to Be Synced (and Why)

The Single Brain ingests **client-facing interaction data**. The question is: which team members interact with clients?

| Role | Calendar | Drive | Gmail (Week 6) | Why They Matter |
|------|----------|-------|-----------------|-----------------|
| **CEO** (Chris) | ✅ Sync now | ✅ If owns client folders | Later | Client sessions, strategic calls, kickoffs |
| **Head of Sales** (HoS) | ✅ Sync now | ✅ If owns client folders | Later | Sales calls, deal progression, prospect meetings |
| COO | Phase 2 | Phase 2 | Phase 2 | Operational oversight, less direct client contact |
| Chief AI Officer | Phase 2 | Phase 2 | Phase 2 | Technical sessions — sync when agent ecosystem is live |
| Client Success Manager | Phase 2 | Phase 2 | Phase 2 | Session prep, follow-ups — sync after validation gate |

**Phase 1 (now)**: CEO + Head of Sales calendars and drive access
**Phase 2 (after Week 5 validation)**: Remaining team members added incrementally

### Step-by-Step: Verify & Reconnect Each Credential

---

#### CREDENTIAL 1: GHL — `HighLevel account`

**Current state**: OAuth2, owned by Chris Daigle, last used yesterday (WF-01 test succeeded)
**locationId in use**: `FgaFLGYrbGZSBVprTkhR`

**How to verify (2 min):**
1. Go to **https://chiefaiofficer.app.n8n.cloud** → Credentials
2. Click **"HighLevel account"**
3. Look at the connected account — it should show a GHL sub-account name
4. Cross-check: go to **https://app.gohighlevel.com** → look at the location name in the top-left
5. Confirm this is the location where your **90-day client engagements** are managed

**What to look for**: The location should contain your client contacts (not a test/sandbox location). We already successfully fetched contacts from this location (Loren Ciccia was returned).

**Action needed**: ☐ Verify this is the production CRM location. If correct, check the box.

---

#### CREDENTIAL 2: Slack — `Slack account 11`

**Current state**: API token (not OAuth), owned by Chris Daigle
**Used by**: WF-04 (Slack Ingestion), WF-01/02/03 (error alerts to #ops-alerts)

**How to verify (2 min):**
1. In n8n Credentials, click **"Slack account 11"**
2. It should show a Bot Token starting with `xoxb-`
3. Go to **https://api.slack.com/apps** → find the app this token belongs to
4. Check which **workspace** it's installed in

**What to look for**: Must be the **ChiefAIOfficer team workspace** — the one where you'd create `#client-[ghl_id]` channels and where your team communicates about clients.

**Action needed**: ☐ Verify this connects to the CAIO team Slack workspace.

---

#### CREDENTIAL 3: Google Calendar — NEEDS RECONNECTING

**Current state**: `Google Calendar account 5` — stale, owned by "My project" (different n8n project, created April 2025)

**New credential spotted**: `Google Service Account account - teams calendar and google meet` — created TODAY by Chris Daigle. This may be the right replacement.

**What the Single Brain needs from Google Calendar:**
- Read calendar events from CEO's calendar (client meetings, kickoffs, sessions)
- Read calendar events from Head of Sales' calendar (sales calls, prospect meetings)
- See attendee emails (for GHL client matching)
- See responseStatus (accepted/declined — for attendance tracking)

**Two approaches:**

**Option A: Google Service Account with domain-wide delegation (recommended)**
- One credential accesses ALL team member calendars
- Set up in Google Workspace Admin → Security → API Controls → Domain-wide delegation
- Scopes needed: `https://www.googleapis.com/auth/calendar.events.readonly`
- You may have already started this with the credential you created today

**Option B: Individual OAuth credentials per person**
- One credential per team member (CEO calendar, HoS calendar)
- Each person must authorize in n8n's OAuth flow
- Simpler setup but requires each person to click "Authorize"

**How to reconnect (Option A — Service Account):**
1. In n8n Credentials, click **"Google Service Account account - teams calendar and google meet"**
2. Verify it has the service account JSON key uploaded
3. Verify domain-wide delegation is enabled in Google Admin for this service account
4. Verify the scope includes `calendar.events.readonly`
5. Test: In any workflow, use this credential to call `https://www.googleapis.com/calendar/v3/calendars/{CEO_EMAIL}/events?maxResults=5`
6. If it returns events → credential is working

**How to reconnect (Option B — Individual OAuth):**
1. In n8n, click **"Create credential"** → search **"Google Calendar OAuth2 API"**
2. Name it: `Google Calendar — CEO (Chris)`
3. Click **"Sign in with Google"** → sign in with the CEO's Google account
4. Authorize calendar access
5. Repeat for Head of Sales: `Google Calendar — HoS ([Name])`

**After reconnecting, tell me which credential to assign to WF-07.** I'll update the workflow node via API.

**Action needed**: ☐ Reconnect using Option A or B. Report which credential name + ID to use.

---

#### CREDENTIAL 4: Google Drive — NEEDS RECONNECTING

**Current state**: `Google Drive account 6` — owned by Chris Daigle (Jan 2026), may or may not have access to client folders

**What the Single Brain needs from Google Drive:**
- Read files from `/Clients/[GHL_ID]_[ClientName]/` folders
- Export Google Docs as plain text (for embedding)
- See file metadata (name, modified time, parent folder)
- Scope needed: `drive.readonly` (never writes to Drive)

**How to verify the current credential:**
1. In n8n Credentials, click **"Google Drive account 6"**
2. It will show which Google account is connected (email address)
3. Check: does this Google account have access to the `/Clients/` folder tree?
4. If yes → keep this credential
5. If no → reconnect with the account that does

**How to reconnect (if needed):**
1. In n8n, click **"Create credential"** → search **"Google Drive OAuth2 API"**
2. Name it: `Google Drive — CAIO Client Docs`
3. Click **"Sign in with Google"** → sign in with the account that owns/accesses `/Clients/` folders
4. Authorize drive read access
5. Test: use this credential in a quick workflow to call `https://www.googleapis.com/drive/v3/files?q=name contains 'Clients'`

**Important**: Only ONE Google account needs Drive access — the one that owns or has shared access to the client folder structure. This is typically a shared drive or one team member's account where client documents are organized.

**Action needed**: ☐ Verify or reconnect. Report which credential name + ID to use.

---

#### CREDENTIAL 5: Fathom — `Fathom @doc`

**Current state**: HTTP Header Auth, owned by "by Max" (different team member)

**How to verify (1 min):**
1. In n8n Credentials, click **"Fathom @doc"**
2. Look at the header value — it's an API key
3. Go to **https://fathom.video** → Settings → API → check which account this key belongs to
4. Confirm it's the account where CAIO client call transcripts are stored

**If Max's account has the transcripts**: Keep this credential
**If transcripts are under a different account**: Create new credential with the correct API key

**Action needed**: ☐ Verify Fathom account has CAIO client transcripts.

---

### Credential Reconnection Checklist

Complete these before backfill:

| # | Credential | Action | Status |
|---|-----------|--------|--------|
| 1 | GHL `HighLevel account` | Verify location is production CRM | ☐ |
| 2 | Slack `Slack account 11` | Verify workspace is CAIO team | ☐ |
| 3a | Google Calendar (CEO) | Reconnect — Option A or B | ☐ |
| 3b | Google Calendar (HoS) | Reconnect — Option A or B (or same service account) | ☐ |
| 4 | Google Drive | Verify or reconnect to account with `/Clients/` folders | ☐ |
| 5 | Fathom `Fathom @doc` | Verify account has client transcripts | ☐ |
| 6 | OpenAI `OpenAi account 5` | Verify billing active | ☐ |
| 7 | Pinecone `Header Auth account 7` | ✅ Already verified | ☒ |

**After all checkboxes are filled**: Tell me which credential IDs to assign to which workflows, and I'll update them via API before we proceed with the backfill.

## Step 4B — Deep Credential Scan Results + Fix Plans

**Scan date**: 2026-04-09
**Method**: TEST workflow `IQXSDkaegocYYysx` — 7 parallel API calls

### Final Verified Status

| # | Credential | Status | Account | Action |
|---|-----------|--------|---------|--------|
| 1 | GHL `HighLevel account` | ✅ PASS | 7,286 contacts, location `FgaFLGYrbGZSBVprTkhR` | None |
| 2 | Slack `Slack account 11` | ⚠️ SCOPE FIX | Workspace: Chief AI Officer (`daygull.slack.com`), Bot: `podcast_generator_bot` | Fix A below |
| 3 | OpenAI `OpenAi account 5` | ✅ PASS | `text-embedding-3-small` accessible | None |
| 4 | Pinecone `Header Auth 7` | ✅ PASS | 11 vectors in `caio-engagements`, 1536 dim | None |
| 5 | Fathom `Fathom @doc` | ❌ FAIL | DNS: `api.fathom.video` not found. Wrong URL or wrong product. | Defer — investigate separately |
| 6 | Google Drive `account 6` | ❌ FAIL | OAuth token expired: "Unable to sign without access token" | Fix B below |
| 7 | Google Calendar (Service Acct) | ⚠️ LIMITED | `teams@chiefaiofficer.com` only — no domain delegation | Fix C below |

---

### Fix A — Slack: Create New Slack App with Correct Scopes

**Problem**: Current bot (`podcast_generator_bot`) has only `chat:write, files:write, channels:read`. Missing `groups:read`, `channels:history`, `groups:history` needed for ingestion.

**Why new app instead of editing existing**: The podcast bot may be used by other workflows. Creating a dedicated Single Brain bot avoids breaking existing automations and gives us clean, purpose-scoped permissions.

**Step-by-step:**

1. Go to **https://api.slack.com/apps**
2. Click **"Create New App"** → choose **"From scratch"**
3. App name: `Single Brain Bot`
4. Workspace: **Chief AI Officer** (the `daygull.slack.com` workspace)
5. Click **"Create App"**

6. In the left sidebar, click **"OAuth & Permissions"**
7. Scroll to **"Bot Token Scopes"**
8. Add these scopes one by one (click "Add an OAuth Scope" for each):

| Scope | Purpose |
|-------|---------|
| `channels:read` | List public channels |
| `groups:read` | List private channels (many `#client-*` may be private) |
| `channels:history` | Read messages from public channels |
| `groups:history` | Read messages from private channels |
| `chat:write` | Send alert messages to `#ops-alerts` |
| `users:read` | Resolve user IDs to display names in messages |

9. Scroll up → click **"Install to Workspace"**
10. Authorize when prompted
11. **Copy the Bot User OAuth Token** (starts with `xoxb-`)

12. Go to **https://chiefaiofficer.app.n8n.cloud** → **Credentials**
13. Click **"Add Credential"** → search **"Slack API"**
14. Name: `Slack - Single Brain Bot`
15. Paste the `xoxb-` token
16. Click **Save**

17. **Tell me the new credential ID** — I'll reassign all Single Brain workflows from `Slack account 11` to the new credential via API.

---

### Fix B — Google Drive: Reconnect with `doc@chiefaiofficer.com`

**Problem**: `Google Drive account 6` OAuth token expired. Error: "Unable to sign without access token."

**Step-by-step:**

1. Go to **https://chiefaiofficer.app.n8n.cloud** → **Credentials**
2. Click **"Add Credential"** → search **"Google Drive OAuth2 API"**
3. Name: `Google Drive — doc@chiefaiofficer.com`

4. n8n will show OAuth configuration fields:
   - **Client ID** and **Client Secret** — these come from Google Cloud Console
   - If n8n shows a **"Sign in with Google"** button, click it directly (n8n Cloud handles the OAuth app for you)

5. A Google sign-in popup appears → **sign in with `doc@chiefaiofficer.com`**
6. Authorize n8n to access Google Drive (read-only is sufficient)
7. The credential should show a green checkmark after authorization

8. **Verify**: In the test workflow, swap "Test Google Drive" to use the new credential and re-run. The output should show:
   ```
   user.emailAddress: doc@chiefaiofficer.com
   user.displayName: [Founder's name]
   ```

9. **Tell me the new credential ID** — I'll reassign WF-05 (Drive Ingestion) to use it.

**Important**: After connecting, verify that `doc@chiefaiofficer.com` has access to the `/Clients/[GHL_ID]_[ClientName]/` folder structure. If client folders are on a shared drive or another account's Drive, you may need to share that folder with `doc@chiefaiofficer.com`.

---

### Fix C — Google Calendar: OAuth2 with `joshdelos@chiefaiofficer.com` (Super Admin)

**Previous approach (service account + domain-wide delegation)**: BYPASSED — service account project not locatable in Google Cloud Console. Too many friction points for a non-critical-path fix.

**New approach**: Use `joshdelos@chiefaiofficer.com` directly via Google Calendar OAuth2. As a Google Workspace Super Admin, this account has read access to all team members' calendars natively — no delegation setup required.

**Why this works**: Google Workspace Super Admins can view any user's calendar in their domain by default. When the OAuth2 credential is created with `joshdelos@chiefaiofficer.com`, the Calendar API can query any `@chiefaiofficer.com` user's calendar using the `calendarId` parameter (e.g., `ceo@chiefaiofficer.com`).

**Step-by-step:**

1. Go to **https://chiefaiofficer.app.n8n.cloud** → **Credentials**
2. Click **"Add Credential"** → search **"Google Calendar OAuth2 API"**
3. Name: `Google Calendar — joshdelos (Super Admin)`
4. Click **"Sign in with Google"** → sign in with **`joshdelos@chiefaiofficer.com`**
5. Authorize n8n to access Google Calendar (read-only)
6. Click **Save**

**Credential created**: `GC joshdelos@chiefaiofficer.com` (ID: `YIeb2RovfB9cQGQh`, type: `googleCalendarOAuth2Api`)

**Reassignment plan** — WF-07 (`gCsC7kluZeTg9bcL`) has 2 nodes using the old service account:
1. `Fetch Recent Calendar Events` — change credential from `googleApi` to `googleCalendarOAuth2Api` with ID `YIeb2RovfB9cQGQh`
2. `Lookup Email in GHL` — no change needed (uses GHL credential)

**API operations**:
```
mcp__n8n-direct__n8n_update_partial_workflow:
  id: gCsC7kluZeTg9bcL
  operations:
    - type: deactivateWorkflow
    - type: updateNode
      nodeName: "Fetch Recent Calendar Events"
      updates:
        credentials.googleCalendarOAuth2Api: {id: "YIeb2RovfB9cQGQh", name: "GC joshdelos@chiefaiofficer.com"}
        parameters.authentication: "predefinedCredentialType"
        parameters.nodeCredentialType: "googleCalendarOAuth2Api"
    - type: activateWorkflow
```

**Advantages over service account approach**:
- No Google Cloud Console configuration needed
- No domain-wide delegation setup
- Super Admin already has the required permissions
- Standard OAuth2 flow — same pattern as Drive credential
- Can be done in 2 minutes

**Limitation**: If `joshdelos@chiefaiofficer.com` leaves the org or loses Super Admin, the credential breaks. Mitigated by: this is a Phase 1 testing credential. Service account with delegation can be set up properly in Phase 2 when there's more time for infrastructure.

**Team calendars to query** (Phase 1 — CEO + HoS):

| Team Member | Calendar Email | Role | Priority |
|-------------|---------------|------|----------|
| CEO (Chris) | `[CEO_EMAIL]@chiefaiofficer.com` | Client sessions, strategic calls, kickoffs | Now |
| Head of Sales | `[HoS_EMAIL]@chiefaiofficer.com` | Sales calls, prospect meetings | Now |
| COO | TBD | Phase 2 |
| Chief AI Officer | TBD | Phase 2 |
| Client Success Manager | TBD | Phase 2 |

**Note**: Fill in the actual email addresses after credential is created.

---

### Fix Priority Order

| Order | Fix | Time | Blocks |
|-------|-----|------|--------|
| 1 | **Fix A: Slack** — create new app + scopes | 10 min | WF-04 Slack Ingestion |
| 2 | **Fix B: Google Drive** — reconnect with `doc@chiefaiofficer.com` | 5 min | WF-05 Drive Ingestion |
| 3 | **Fix C: Calendar Delegation** — enable in Google Admin | 10 min | WF-07 Calendar reading CEO/HoS calendars |

**After all 3 fixes**: I reassign credentials to workflows via API, then we proceed with the 48h backfill across GHL + Slack + Calendar + Drive.

---

## Step 5 — Add Notion Ingestion (New Source)

> **Context**: ChiefAIOfficer uses Notion as primary project management platform. No historical ClickUp data exists — ClickUp development is **deferred** (not removed). Notion is added as a new ingestion source (WF-10) alongside existing workflows.

### What Changes

| Component | Change |
|-----------|--------|
| **WF-10** | **New** — Notion Ingestion workflow |
| **WF-03 (ClickUp)** | **Deferred** — built but not activated, no credential needed now |
| **Metadata schema `source` enum** | Add `notion`: `ghl \| fathom \| clickup \| slack \| gdrive \| hub \| gcal \| notion` |
| **`record_type` additions** | `project` (new), `wiki` (new) — added alongside existing types |
| **Task Board P2-12** | Pulled forward to Week 2 as WF-10 |

### Notion Data Model for the Single Brain

**What gets ingested** (all 4 categories selected):

| Notion Content Type | `record_type` | `domain` | `sensitivity` | How Client Is Matched |
|---------------------|--------------|----------|--------------|----------------------|
| Project databases (engagement tracking, task status, deliverables) | `project` | `delivery` | `internal` | `client_id` property on database item |
| Meeting notes / session notes | `document` | `strategic` | `internal` | Page is child of client project, or `client_id` property |
| Knowledge base / wiki pages | `wiki` | `build` | `internal` | No client match — ingested as team knowledge (no `client_id` required for wiki) |
| Client-specific pages/databases | `document` | Varies by content | `internal` or `restricted` | `client_id` property or parent database relation |

### WF-03N: Notion Ingestion Workflow — Spec

**Trigger**: Schedule (every 15 min) — Notion API doesn't support webhooks natively. Use `POST /v1/search` with `filter.timestamp.last_edited_time.after` to find recently modified pages.

**Flow**:
1. **Notion API Search** — `POST https://api.notion.com/v1/search` with `last_edited_time` filter for last 15 min
2. **Filter by database** — Only ingest pages from designated databases (engagement tracking, meeting notes, client pages). Skip personal/drafts.
3. **Fetch page content** — `GET /v1/blocks/{page_id}/children` to get full page content as blocks
4. **Extract client_id** — Read `client_id` property from page/database item. If no `client_id`, check parent database. If wiki page, set `client_id=null` (allowed for `domain=build`).
5. **Build text block** — Convert Notion blocks to readable text (headings, paragraphs, to-do items, tables)
6. **Chunk if needed** — Pages > 500 tokens get chunked by heading (same as Drive chunking)
7. **Embed via OpenAI** → **Upsert to Pinecone** (`caio-engagements`)
8. **Unmatched → quarantine** — Pages without `client_id` that aren't wiki/knowledge base go to `caio-unmatched`

**Record ID format**: `notion_[page_id]` (upsert — same ID overwrites on re-edit, like ClickUp)

**Metadata**:
```
source: notion
record_type: project | document | wiki
domain: delivery (projects) | strategic (meeting notes) | build (wiki)
sensitivity: internal (default) | restricted (if page has sensitive tag)
match_confidence: high (if client_id property exists) | low (if inferred from parent)
match_method: custom_field (client_id property) | folder_path (parent database)
```

**Notion API Requirements**:
- Header: `Authorization: Bearer [NOTION_API_KEY]`
- Header: `Notion-Version: 2022-06-28`
- Credential type: HTTP Header Auth (same pattern as Pinecone)
- API key: Create an internal integration at https://www.notion.so/my-integrations
- Share databases with the integration (Notion requires explicit database sharing)

### Credential Setup for Notion

1. Go to **https://www.notion.so/my-integrations**
2. Click **"New integration"**
3. Name: `Single Brain Ingestion`
4. Associated workspace: ChiefAIOfficer workspace
5. Capabilities: **Read content** only (no insert/update/delete)
6. Copy the **Internal Integration Token** (starts with `ntn_`)
7. In n8n → Credentials → Add **"Header Auth"**:
   - Name: `Notion - Single Brain`
   - Header name: `Authorization`
   - Header value: `Bearer ntn_xxxxxxxxxxxx`
8. **Share each database** you want ingested with the integration:
   - Open the database in Notion
   - Click **"..."** (top-right) → **"Connections"** → **"Connect to"** → select `Single Brain Ingestion`
   - Repeat for every database the Single Brain should read

### WF-03 (ClickUp) — Deferred

- WF-03 (`XfpI2hOXouZVqvsp`) remains built but **inactive** — no credential, no webhook, no activation
- Keep in n8n for future use if ClickUp is adopted
- ClickUp tasks in Task Board (W1-07, W1-09, W1-12, W2-12 through W2-15) are **deferred**, not removed

### PRD Updates Required

| Location | Change |
|----------|--------|
| §4 Source enum | Add `notion` to closed enum (keep `clickup` for future): `ghl \| fathom \| clickup \| slack \| gdrive \| hub \| gcal \| notion` |
| §4 Data Sources table | Add Notion row (row 9) — keep ClickUp row but mark deferred |
| §4 record_type enum | Add `project`, `wiki` |
| §6 Dependencies | Add Notion internal integration setup |
| Task Board | Add WF-10 Notion tasks to Week 2 |

### Implementation Sequence

| Order | Task | Dependencies |
|-------|------|-------------|
| 1 | Create Notion internal integration + get API token | Notion workspace admin access |
| 2 | Share target databases with integration | Know which databases to ingest |
| 3 | Create n8n Header Auth credential for Notion | API token from step 1 |
| 4 | Build WF-10 (Notion Ingestion) workflow via n8n MCP | Credential from step 3 |
| 5 | Test with manual execute | Pages exist in shared databases |
| 6 | Add `notion` source to Health Monitor (WF-08) | WF-10 validated |
| 7 | Activate WF-10 on 15-min schedule | All tests pass |

## Step 3 — Fix $env References in Remaining Workflows

**Context**: n8n Cloud blocks `$env` in expressions. WF-01 was fixed by hardcoding URLs. Apply same fix to Query Interface, WF-02, WF-03.

**Workflows to fix** (IDs from creation):
- `bRR9HP5YbiOK9XuC` — Query Interface: fix "Embed Query Text" + "Query Pinecone" nodes
- `1wiNkDF4oqGdta1T` — WF-02 Fathom: fix "Embed Chunk" + "Upsert to Pinecone" + "Embed Quarantine Record" + "Upsert to Quarantine" + "Alert Quarantine to Slack" nodes
- `XfpI2hOXouZVqvsp` — WF-03 ClickUp: fix "Generate Embedding" + "Upsert to Pinecone" + "Embed Quarantine" + "Upsert Quarantine" + "Alert Missing client_id" nodes

**Replacement values**:
- `$env.EMBEDDING_ENDPOINT` → `https://api.openai.com/v1/embeddings`
- `$env.PINECONE_HOST` → `https://single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`
- `$env.PINECONE_NAMESPACE_PRIMARY` → `caio-engagements`
- `$env.SLACK_CHANNEL_OPS_ALERTS` → `ops-alerts`
- `$env.AGENT_CLEARANCE_TABLE` → hardcode JSON in Code node
- `$env.WORKFLOW_ALLOWLIST` → hardcode `[]` in Code node

**Verification**: After fixes, test Query Interface by calling it with test data against the GHL record already in Pinecone (`ghl_2m3Ro2g1lR0BkKZXxmMg`).

**Also confirmed from previous security review (already in Task Board):**
- SEC-01: Clearance lookup table ✅ implemented in config + Query Interface
- SEC-02: Workflow allowlist ✅ implemented in Query Interface
- SEC-03: Webhook authentication ✅ in Task Board W1-08a
- S1 (API key exposure): ✅ .mcp.json gitignored, key rotation needed
- S5 (credential rotation): ✅ added to Lessons Learned
- S8 (webhook URLs): ✅ SEC-03 covers auth, add UUID randomization to W1-08a

---

### PRD Addition Candidate

**Proposed PRD §4 addition — CLI Infrastructure Management Policy:**

**MUST (security-critical operations):**

> Changes to the Query Interface subworkflow, credential assignment to security-sensitive nodes, webhook authorization setup, clearance table updates, and workflow allowlist modifications MUST be performed via CLI/API/MCP tooling with full audit logging. Manual UI interaction is prohibited for these operations. The Query Interface workflow definition MUST be exported to git after every change.

**SHOULD (operational infrastructure):**

> All other Single Brain infrastructure changes (variable configuration, schedule adjustments, non-security workflow updates) SHOULD be performed via CLI/API/MCP tooling first, with manual UI interaction only when programmatic access is unavailable.

**Acceptable UI-only tasks:**
- Initial OAuth authorization flows (Google, Slack — one-time setup)
- Schedule trigger testing (manual "Execute" click — n8n API limitation)
- Pinecone index creation via dashboard (if no Pinecone MCP available)

**Prohibited as UI-only:**
- Credential assignment to production workflows (must use API)
- Query Interface modification (must use API + git export)
- Environment variable updates for security tables (must use API)

> The n8n-mcp server is the primary interface for all workflow operations. Pinecone, GHL, Slack, and other platforms are accessed via n8n HTTP Request nodes or dedicated MCP servers when available.

---

## Workflow Activation Setup Guide (Non-Technical, Step-by-Step)

> **Audience**: CEO / Product Owner — no coding required. Follow each step in order.
> All 4 workflows are built and waiting in n8n. This guide walks you through the 6 setup inputs needed to activate them.

---

### STEP 1 of 6: Create Your Pinecone Account + Index (10 min)

**What this does**: Pinecone is the vector database — the "brain" that stores all your client data as searchable embeddings.

**1.1 — Create a Pinecone account**
1. Open your browser → go to **https://app.pinecone.io**
2. Click **"Sign Up Free"** (top-right)
3. Sign up with your Google account or email
4. You'll land on the Pinecone dashboard

**1.2 — Create the Single Brain index**
1. On the dashboard, click **"Create Index"** (blue button)
2. Fill in these exact settings:
   - **Index Name**: `single-brain`
   - **Dimensions**: `1536`
   - **Metric**: `cosine`
   - **Cloud**: Choose **AWS** → **us-east-1** (or closest region to you)
   - **Plan**: **Starter (Free)** is fine for testing
3. Click **"Create Index"**
4. Wait ~30 seconds for the index to initialize

**1.3 — Get your Pinecone API key + Host URL**
1. In the left sidebar, click **"API Keys"**
2. You'll see a default key — click the **copy icon** next to it
3. **Save this key somewhere safe** — you'll paste it into n8n in Step 2
4. Go back to **"Indexes"** in the left sidebar
5. Click on **"single-brain"**
6. Look for the **"Host"** field — it looks like: `single-brain-xxxxxxx.svc.aped-xxxx-xxxx.pinecone.io`
7. **Copy this Host URL** — you'll need it in Step 3

**1.4 — Create the two namespaces**
> Namespaces are created automatically when you first write data to them. No manual step needed — the workflows will create `caio-engagements` and `caio-unmatched` on first run.

**You now have**: A Pinecone API key and a Host URL. Keep both copied.

---

### STEP 2 of 6: Add Pinecone Credential to n8n (3 min)

**What this does**: Tells n8n how to authenticate with Pinecone so the workflows can read/write data.

1. Open **https://chiefaiofficer.app.n8n.cloud** in your browser
2. Click the **hamburger menu** (☰) in the top-left
3. Click **"Credentials"** in the sidebar
4. Click **"+ Add Credential"** (top-right)
5. In the search box, type **"Header Auth"** and select **"Header Auth"**
6. Fill in:
   - **Credential Name**: `Pinecone - Single Brain`
   - **Name** (header name): `Api-Key`
   - **Value** (header value): Paste your **Pinecone API key** from Step 1.3
7. Click **"Save"**

**You now have**: A Pinecone credential in n8n named "Pinecone - Single Brain".

---

### STEP 3 of 6: Set n8n Environment Variables (5 min)

**What this does**: Configures the shared settings that all workflows read — API endpoints, channel names, security tables.

1. In n8n, click the **hamburger menu** (☰) → **"Settings"**
2. In the left sidebar, click **"Variables"** (under "General")
3. Click **"+ Add Variable"** and create each of the following:

| # | Variable Name | Value to Enter | What It Does |
|---|--------------|----------------|-------------|
| 1 | `PINECONE_HOST` | `https://` + your Host URL from Step 1.3 (e.g., `https://single-brain-xxxxxxx.svc.aped-xxxx-xxxx.pinecone.io`) | Tells workflows where your Pinecone database lives |
| 2 | `PINECONE_NAMESPACE_PRIMARY` | `caio-engagements` | The main namespace where all matched client records go |
| 3 | `EMBEDDING_ENDPOINT` | `https://api.openai.com/v1/embeddings` | The OpenAI API endpoint for generating text embeddings |
| 4 | `SLACK_CHANNEL_OPS_ALERTS` | `ops-alerts` | Slack channel where error notifications are sent |
| 5 | `AGENT_CLEARANCE_TABLE` | (see below) | Security table mapping agent names to access levels |
| 6 | `WORKFLOW_ALLOWLIST` | `[]` | List of authorized workflow IDs (empty = allow all during setup) |

**For variable #5 (AGENT_CLEARANCE_TABLE)**, paste this exact JSON:
```
{"default_clearance":"public","agents":{"intake_agent":"internal","handoff_agent":"internal","assignment_agent":"internal","preparation_agent":"internal","monitor_agent":"internal","learning_agent":"internal","health_monitor":"internal","cs_director_agent":"restricted","ais_director_agent":"restricted","world_agent":"world_agent"},"clearance_hierarchy":{"public":["public"],"internal":["public","internal"],"restricted":["public","internal","restricted"],"executive":["public","internal","restricted","executive"],"world_agent":["public","internal","restricted","executive","world_agent"]}}
```

4. Click **"Save"** after adding each variable

**You now have**: 6 environment variables configured. All workflows can now reference these.

---

### STEP 4 of 6: ClickUp API Credential — DEFERRED

> ClickUp integration deferred. Will set up when WF-03 is ready for testing.

---

### STEP 5 of 6: Assign Pinecone Credential to Workflow Nodes (5 min)

**What this does**: Connects the Pinecone credential you created in Step 2 to each workflow node that writes/reads Pinecone. Without this, the nodes won't know which API key to use.

**5.1 — Assign Pinecone credential to WF-01**
1. In n8n, go to **"Workflows"** (☰ → Workflows)
2. Find and click **"Single Brain — WF-01: GHL Ingestion"**
3. Double-click the node labeled **"Upsert to Pinecone"**
4. In the node settings panel, find **"Credential to connect with"**
5. Select **"Pinecone - Single Brain"** from the dropdown
6. Click **"Back"** to close the node
7. **Save the workflow** (Ctrl+S)

**5.2 — Assign Pinecone credential to Query Interface**
1. Open **"Single Brain — Query Interface (Subworkflow)"**
2. Double-click **"Query Pinecone"** node
3. Set credential to **"Pinecone - Single Brain"**
4. **Save**

**5.3 — Assign Pinecone credential to WF-02**
1. Open **"Single Brain — WF-02: Fathom Ingestion"**
2. Double-click **"Upsert to Pinecone"** node → set to **"Pinecone - Single Brain"**
3. Double-click **"Upsert to Quarantine"** node → set to **"Pinecone - Single Brain"**
4. **Save**

**5.4 — WF-03 ClickUp** → Deferred (see Step 4)

**You now have**: WF-01, WF-02, and the Query Interface connected to Pinecone.

---

### STEP 6 of 6: Identify 3 Test Clients + First Test Run (5 min)

**What this does**: Selects real clients to test the ingestion pipeline end-to-end.

**6.1 — Choose 3 test clients**

Pick 3 active clients from GHL that meet these criteria:
- Has a GHL contact record with a complete deal
- Has at least 1 Fathom transcript
- Has ClickUp tasks with the `client_id` custom field populated
- Has a Google Drive folder at `/Clients/[GHL_ID]_[ClientName]/`

Write down their **GHL Contact IDs** — you'll need them to verify test results.

**6.2 — Test WF-01 (GHL Ingestion) manually**
1. Open **"Single Brain — WF-01: GHL Ingestion"** in n8n
2. Click **"Test Workflow"** (the play button ▶ in the top-right)
3. The workflow will run once manually
4. Check each node — they should show green checkmarks
5. If any node shows red, click it to see the error message

**6.3 — Verify data landed in Pinecone**
1. Go to **https://app.pinecone.io**
2. Click your **"single-brain"** index
3. You should see a record count > 0 in the `caio-engagements` namespace
4. Click **"Query"** in the sidebar to run a test query

**If everything works**: Congratulations — the Single Brain is ingesting data. You can now activate WF-01 (toggle it to "Active") and it will run every 15 minutes automatically.

**If something fails**: Check the error message in the failed node. Most common issues:
- "Unauthorized" → credential not assigned or wrong API key
- "Not found" → PINECONE_HOST env var not set or wrong URL
- "No contacts" → GHL API may need a `locationId` parameter added

---

### What Happens After Setup

Once all 6 steps are complete:
1. **Activate WF-01** → GHL data flows into Pinecone every 15 min
2. **Register webhooks** for Fathom and ClickUp pointing to your n8n webhook URLs
3. **Activate WF-02 and WF-03** → Fathom transcripts and ClickUp tasks flow in on events
4. **Proceed to Week 3** → Build remaining ingestion workflows (Slack, Drive, Calendar, HUB)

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
