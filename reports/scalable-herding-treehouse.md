# Plan: Session Alignment + Best Next Course of Action

## Context

Two Claude Code sessions have been working on the Single Brain. **Session A** (this one) designed the architecture: PRD, Implementation Plan, Task Board, Chatroom debate, Co-Validate, Verification Loops, Walkthroughs. **Session B** (the other) executed Weeks 1-4 of the actual build, discovering real-world constraints and making pivots.

A handoff document (`docs/SingleBrain_Session_Handoff.md`) was created by Session B to enable continuation. This plan aligns both sessions and identifies the best next actions.

## Current System State (from Handoff + Exploration)

### What's Built (10 workflows, 94 n8n nodes)

| Workflow | Status | Blocker |
|----------|--------|---------|
| WF-01: GHL Ingestion | **ACTIVE** (11+ vectors in Pinecone) | None |
| Query Interface | **Ready** (6 nodes, SEC-01 through SEC-07) | Needs E2E test |
| WF-02: Fathom | **Ready** (17 nodes) | Webhook not registered; `api.fathom.video` DNS fails |
| WF-03: ClickUp | **DEFERRED** (built but inactive) | No historical data; Notion is primary PM |
| WF-04: Slack | **ACTIVE but broken** | Missing Slack app scopes (6 required) |
| WF-05: Google Drive | **Ready** | Credential expired — needs reconnect |
| WF-06: HUB (CSV) | **Held** | Test data only |
| WF-07: Calendar | **ACTIVE** | None |
| WF-08: Health Monitor | **Held** | Needs `#ops-alerts` Slack channel |
| WF-10: Notion | **Spec ready** | Not yet built; integration not created |

### What's Complete (34/103 tasks = 33%)
- All Week 1 infrastructure decisions
- GHL ingestion active in production
- Query Interface built with security hardening
- All Week 3 workflow *builds* done (Fathom, Drive, Slack, Calendar, HUB)
- Health Monitor built
- 4 config files created (agent clearance, chunking, env vars, sensitivity levels)
- 23 security findings identified and tracked

### What's Broken / Blocked
1. **Slack (WF-04)**: Active but missing scopes — needs new Slack app with 6 scopes
2. **Google Drive (WF-05)**: Token expired — needs `doc@chiefaiofficer.com` reconnect
3. **Fathom (WF-02)**: DNS failure on `api.fathom.video` — webhook can't register
4. **`#ops-alerts` channel**: Does not exist yet — blocks Health Monitor activation
5. **Notion (WF-10)**: Spec ready, not built — integration not created yet

### Key Architectural Pivots (from Session B)
- **ClickUp DEFERRED** → Notion is primary PM platform (WF-10 pulled forward to Week 2)
- **n8n Cloud blocks `$env`** → All URLs hardcoded in workflow nodes (not env vars)
- **GHL API v2** quirks discovered: mandatory `Version` header, limited query params
- **23 security findings** merged into PRD (SEC-01 through SEC-23)
- **5 CLI infrastructure security findings** (S2-S4, S7, S9) added

## Drift Analysis: Our Docs vs. Ground Truth

| Document | Our Version | Ground Truth | Drift |
|----------|------------|-------------|-------|
| **PRD** | Has Chatroom consensus, dual-plane deferral, Gmail WF-09 | Session B added 23 security findings, Notion source, ClickUp deferral, n8n constraints, design invariants | **Synced** — Session B updated the PRD directly |
| **Implementation Plan** | Our original Week 1-5 sequence | Session B annotated with ✅ BUILT markers, n8n IDs, learned constraints, credential details | **Synced** — Session B updated inline |
| **Task Board** | Our original checkbox structure | Session B updated with 34 completions, 5 skips, credential tasks, security tasks, Notion tasks | **Synced** — Session B updated inline |
| **Ingestion Deep Dive** | Created in our session | Not referenced by Session B | **Uncommitted** — needs commit |
| **Walkthrough** | Created in our session | Not referenced by Session B | **Uncommitted** — needs commit |
| **Chatroom Report** | Created in our session | Not referenced by Session B | **Uncommitted** — needs commit |

## Best Next Course of Action

### Priority 1: Unblock Broken Credentials (Blocking for Data Backfill)

These 3 credential issues block 3 of the 7 data sources from actually flowing data:

1. **Slack: ~~Create new app~~** ✅ DONE — Credential `Slack — Single Brain Bot` updated with 6 scopes. WF-04 execution 10822 confirmed `ok: true`, 32 channels returned, 2 monitored channels matched.

2. **Google Drive: Reconnect + Fix Shared Drive Params** — Client documents live on a **Google Shared Drive**.
   - **Step A (human)**: Reconnect `Google Drive account 6` (ID: `DbtUZ12Rtg7mM1jJ`) in n8n UI. Sign in as `doc@chiefaiofficer.com` (must have Shared Drive access to `/Clients/` folders). If `doc@` doesn't have access, use any account that does.
   - **Step B (Claude via MCP)**: Fix 2 nodes missing `supportsAllDrives=true`:
     - "Resolve Parent Folder Name" — append `&supportsAllDrives=true` to URL
     - "Export File Content" — append `&supportsAllDrives=true` to URL
     - "Fetch File Metadata" already has the param ✅
   - **Step C (Claude via MCP)**: Register `changes.watch` on the Shared Drive with `supportsAllDrives=true` + `includeItemsFromAllDrives=true` to activate the webhook trigger

3. **Fathom: Domain rebranded** — `fathom.video` → `fathom.ai`. Developer docs now at `developers.fathom.ai`. API base URL needs confirmation from the developer portal. WF-02 hardcoded URLs must be updated.

Items 2 and 3 require human action (OAuth flows, URL verification). Claude Code can update n8n workflows via MCP once credentials are refreshed.

### Priority 2: Create `#ops-alerts` Channel + Activate Health Monitor

The Health Monitor (WF-08) is built but held because `#ops-alerts` doesn't exist. Creating the channel and activating the workflow enables monitoring for all sources.

### Priority 3: Build WF-10 (Notion Ingestion)

Spec is ready in the Implementation Plan. Notion is the replacement for ClickUp. Requires:
- Create Notion internal integration at `notion.so/my-integrations`
- Share target databases with the integration
- Build the n8n workflow using n8n MCP

This is the one remaining workflow that needs to be *built* (not just fixed).

### Priority 4: 48-Hour Backfill Run

Once credentials are fixed and all sources are flowing:
- Widen time filters on all scheduled workflows (e.g., `updatedAt >= 30 days ago` instead of 15 min)
- Manual execute each workflow once
- Revert filters to normal 15-min windows
- This populates the Single Brain with historical data for validation

### Priority 5: Query Interface E2E Test + Week 5 Validation Gate

With data flowing from all sources:
- Run 5+ queries through the Query Interface
- Test permission isolation (all 5 sensitivity levels)
- Run the 4 validation queries from the PRD
- Score results for relevance (18/20 threshold)

### Priority 6: Commit Uncommitted Work from This Session

Our session created 3 files that aren't committed:
- `docs/SingleBrain_Ingestion_Deep_Dive.md`
- `docs/SingleBrain_Walkthrough.md`
- `active/chatroom/` (chat.json + chatroom_report.md)

Plus 10 skill directories in `.claude/skills/` that the user added.

## Critical Files

| File | Purpose |
|------|---------|
| `docs/SingleBrain_Session_Handoff.md` | Ground truth for system state |
| `docs/SingleBrain_Implementation_Plan.md` | Annotated build guide (updated by Session B) |
| `docs/SingleBrain_Task_Board.md` | Checkbox-level tracking (updated by Session B) |
| `reports/cosmic-questing-sedgewick.md` | Week 1-2 detailed build plan + lessons learned |
| `config/agent_clearance_lookup.json` | Security-critical agent permissions |
| `config/chunking_config.json` | Per-source text splitting rules |

## Verification

After executing priorities 1-5:
- All 7 active data sources have records in Pinecone (`caio-engagements` namespace)
- Health Monitor reports "ok" for all sources
- Query Interface returns relevant, permission-isolated results
- 4 validation queries pass per PRD Section 5
- Task Board shows Week 5 complete
