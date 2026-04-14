# Single Brain — Session Handoff (2026-04-14)

**From**: Claude Code session `59ac862a` (Opus 4.6)
**To**: Any new Claude Code session
**Repository**: `e:\The Single Brain`
**Date**: 2026-04-14

---

## How to Use This Document

Read this document FIRST when resuming Single Brain development. It captures the complete state after a major implementation session that completed Steps 6-18 of the Business Plus Ingestion Simplification plan.

**Critical files to read after this handoff**:
1. This document (current state + what's next)
2. `reports/scalable-herding-treehouse.md` (the full 24-step plan with dependency chain)
3. `docs/SingleBrain_Session_Handoff.md` (in the worktree — has workflow IDs + credential IDs)

---

## What the Single Brain Is

ChiefAIOfficer.com's AI intelligence layer. A Pinecone vector database (1536-dim, `text-embedding-3-small`, cosine) that ingests data from Google Meet recordings, Calendar events, Slack messages, GHL CRM, and Google Drive via n8n workflows. AI agents query it through a secured Query Interface subworkflow. No agent queries any platform directly.

**n8n instance**: `https://chiefaiofficer.app.n8n.cloud`
**Pinecone index**: `single-brain` (host: `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`)
**Namespaces**: `caio-engagements` (primary), `caio-unmatched` (quarantine), `caio-pending-review` (new — WF-11b promotion gate)
**MCP**: `n8n-direct` in `.mcp.json` (gitignored)

---

## What Happened This Session (2026-04-14)

Google Workspace was upgraded from Business Standard to **Business Plus** on 2026-04-13. This session executed Steps 6-18 of a 24-step plan to take advantage of Business Plus features (auto-recording, auto-transcription, Gemini Notes, Workspace Events API).

### Completed Work

| Step | What | Status |
|------|------|--------|
| 6-7 | Retuned WF-01 (GHL) + WF-04 (Slack) crons from `*/15` to `*/30`, lookback 15 to 35 min | ✅ Live in n8n |
| 8 | Removed obsolete Pre-Meeting Slack Reminder from WF-11 design doc | ✅ Committed |
| 9 | DWD Scope Audit — 9 scopes to 4 minimum-viable; `docs/SingleBrain_DWD_Scope_Audit.md` | ✅ Committed |
| 10 | GCP Quota Audit — Admin SDK at 20% utilization; `docs/SingleBrain_GCP_Quota_Audit.md` | ✅ Committed |
| 11 | Phase 0 Credential Gate — Test 1 PASSED, Approach A (native googleApi credential); `docs/SingleBrain_Phase0_Credential_Gate.md` | ✅ Committed |
| 12 | Updated `config/chunking_config.json` — added `meeting_cluster_id`, `participant_emails[]`, `transcript` source | ✅ Committed |
| 13 | WF-12 refactored: 8 to 19 nodes (Approach A native credential, sb_recording_exempt filter, consent injection, organizer PATCH tokens, 410 recovery, pagination) | ✅ Live in n8n |
| 14 | WF-12 activated, 4 successful 3-min cycles verified | ✅ Live |
| 15 | WF-07 pivoted from joshdelos@ to teams@ calendar (OAuth2) | ✅ Live |
| 17 | BigQuery schema designed (3 tables: query_audit, conference_ledger, pending_classification); `docs/SingleBrain_BigQuery_Schema_Step17.md` + `docs/SingleBrain_BigQuery_Setup_Guide.md` | ✅ Design committed; joshdelos@ creates in GCP |
| 18 | Workspace Events subscription designed; `docs/SingleBrain_WorkspaceEvents_Step18.md` | ✅ Design committed; joshdelos@ provisions in GCP |

### Key Discoveries

1. **`helpers.httpRequest(...)` works in n8n Cloud Code nodes** (bare name, no `$` prefix). The original "HTTP sandbox blocker" from April 10 was a naming misunderstanding — tested `fetch`, `$helpers`, `this.helpers`, `require('https')` but never the bare `helpers` binding. WF-11's existing Code-node JWT pattern is viable. Updated in plan as "RESOLVED."

2. **WF-11 was found fully built at 27 nodes** by a prior session (not 5 as documented). It was incorrectly ACTIVE. Deactivated immediately. Pinecone audit found 1 quarantine record from an internal-only meeting — zero compliance exposure.

3. **46 domain users** (not 25 as originally estimated). Quota math updated — still green across all APIs.

4. **Step 3 (counsel email) decoupled from all technical work.** No code, automation, or build step depends on it. Legal insurance only. Send when convenient.

### Verification Passes Completed

| Pass | Issues Found | Issues Fixed |
|------|-------------|-------------|
| R1: Subagent Verification (plan fidelity) | 7 | 7 |
| R2: Code Review (plan quality) | 3 | 3 |
| R3: Co-Validate (Codex + my review) | 4 + 4 | 8 |
| R4: Pre-merge Code Review (full session) | 5 Important + 1 Minor | 5 fixed, 1 deferred |
| **Total** | **24** | **23 fixed, 1 deferred** |

**Deferred issue**: Workspace Events API target resource format in `docs/SingleBrain_WorkspaceEvents_Step18.md` may use wrong path format (project-level vs workspace-level). Must validate against API docs before joshdelos@ runs the gcloud command. Does NOT block Wave 1.

---

## What's LIVE in n8n Right Now

| Workflow | ID | Nodes | Cycle | What it does |
|----------|----|-------|-------|-------------|
| **WF-12** Calendar Event Watcher | `DSp9WdWAKhxAL3gM` | 19 | 3 min | Adds teams@ to Meet events; tags sb_category + sb_recording_exempt; injects consent; sendUpdates=none |
| **WF-07** Calendar Ingestion | `gCsC7kluZeTg9bcL` | 13 | 30 min | Queries teams@'s calendar; embeds to Pinecone |
| **WF-01** GHL Ingestion | `EZ9e4ZuLncqTLTu5` | 9 | 30 min | GHL CRM ingestion (retuned from 15 min) |
| **WF-04** Slack Ingestion | `RaWkhRwhtTZMbXVq` | 11 | 30 min | Slack channel ingestion (retuned from 15 min) |

**DEACTIVATED**: WF-11 Meet Recording Sync (`IVkTrwmXcpuGDu6J`, 27 nodes). Needs Step 19 hardening.

---

## What's Next — Step 19: WF-11 Hardening

### Split into Two Waves

**Wave 1 (no GCP dependency — can start immediately):**

| # | Item |
|---|------|
| 1 | Move PEM from Node 2 + Node 8 jsCode to `$getWorkflowStaticData('global').pem` |
| 10 | Pivot DWD impersonation from joshdelos@ to teams@ in Node 2 JWT `sub` claim |
| 2 | Add `sb_recording_exempt` check (read extendedProperties from Calendar event before ingesting) |
| 3 | Add `meeting_cluster_id` + `participant_emails[]` to Pinecone metadata (M1/M2) |
| 4 | Add sensitivity derivation from `sb_category` with fail-closed to restricted (M5/G3) |
| 5 | Route to `caio-pending-review` namespace instead of direct to `caio-engagements` (M6) |
| 8 | Add D1 cutoff: skip meetings before 2026-04-20 |

**Wave 2 (after joshdelos@ completes Steps 17 + 18 GCP provisioning):**

| # | Item |
|---|------|
| 6 | Add BigQuery `conference_ledger` writes per processing step |
| 7 | Add BigQuery `pending_classification` queue for missing sb_category (G3) |
| 9 | Add Webhook Trigger for Pub/Sub + keep Schedule Trigger as M4 fallback |

### joshdelos@ Action Items (blocking Wave 2 only)

| Action | Guide | Time |
|--------|-------|------|
| Run test meeting (Step 2) | `docs/SingleBrain_NonTechnical_Setup_Guide.md` Section 2 | 30 min |
| Create BigQuery tables (Step 17) | `docs/SingleBrain_BigQuery_Setup_Guide.md` | 15 min |
| Add `bigquery.insertdata` DWD scope | In BigQuery Setup Guide Step 7 | 5 min |
| Provision Workspace Events subscription (Step 18) | `docs/SingleBrain_WorkspaceEvents_Step18.md` | 20 min |
| Populate privilege carve-out list (Step 4) | `docs/SingleBrain_Privilege_Carve_Out_Template.md` | 30-60 min |
| Send counsel email (Step 3) | `docs/SingleBrain_Counsel_Email_Package.md` — decoupled, no code dependency | 15 min |

### After Step 19 Completes (Steps 20-24)

| Step | What |
|------|------|
| 20 | Workspace Events subscription renewal + reconciliation sweep (Cloud Scheduler + Cloud Function) |
| 21 | WF-13 Gemini Notes Ingestion |
| 22 | WF-08 enhancements (silence detector, holiday exclusion, subscription health) |
| 23 | Drive retention policy (archive 90d, delete 180d) |
| 24 | Migrate WF-05 Drive watch to Workspace Events API (Phase 2) |

---

## Credential State

| Credential | ID | Type | Status |
|-----------|-----|------|--------|
| Google SA (joshdelos@ DWD) | `dl5FSMoE2LKSAdMG` | `googleApi` | ✅ Fixed via MCP. PEM with real newlines. 4 scopes (calendar.events, meetings.space.readonly, drive, admin.directory.user.readonly). Default delegatedEmail: joshdelos@. |
| OAuth2 (joshdelos@ personal) | `YIeb2RovfB9cQGQh` | `googleCalendarOAuth2Api` | ✅ Used by WF-07 for teams@ calendar access |
| Pinecone | `dLsCvbOR6ZiiYtsR` | `httpHeaderAuth` | ✅ Active |
| OpenAI | `YqxXkKURCyKobC9u` | `openAiApi` | ✅ Active |
| Slack | `NpdCtykdIkaO27xc` | `slackApi` | ✅ Active — Single Brain Bot |
| GHL | `a3jBHy73FnrIUIqF` | `highLevelOAuth2Api` | ✅ Active |

---

## Git Branch State

### `feature/wf-11-meet-recording-sync` (main checkout)

Contains: plan file updates (scalable-herding-treehouse.md), hooks, skills, agent definitions. Has uncommitted changes:
- `CLAUDE.md` (Karpathy guidelines section added)
- `active/verification/verification_report.md` (Karpathy skill verification)
- `config/agent_clearance_lookup.json` (blocked_namespaces for caio-pending-review)
- `reports/scalable-herding-treehouse.md` (next-phase plan section)
- Several untracked skill directories + chatroom artifacts

### `implement/business-plus-steps-6-12` (worktree at `.worktrees/implement-business-plus-6-12/`)

Contains: ALL implementation documentation (33 commits, 20 files, +3,400 lines). Clean working tree. Key files:

| File | What |
|------|------|
| `config/chunking_config.json` | Updated with mandatory_metadata_fields + transcript source |
| `config/privilege_carve_out.json` | Skeleton with fail_closed defaults |
| `docs/SingleBrain_DWD_Scope_Audit.md` | 9 to 4 scopes + BigQuery 5th scope note |
| `docs/SingleBrain_GCP_Quota_Audit.md` | All APIs green, Admin SDK 20% |
| `docs/SingleBrain_Phase0_Credential_Gate.md` | Approach A PASS result |
| `docs/SingleBrain_Production_Credential_Setup.md` | How dl5FSMoE2LKSAdMG was fixed |
| `docs/SingleBrain_WF12_Refactor_T13_2.md` | WF-12 Approach A architecture (12 to 19 nodes) |
| `docs/SingleBrain_WF12_Features_T13_3.md` | sb_recording_exempt + consent injection |
| `docs/SingleBrain_WF12_Hardening_T13_3b.md` | Organizer tokens, 410 recovery, pagination |
| `docs/SingleBrain_WF07_Pivot_Step15.md` | Calendar target pivot to teams@ |
| `docs/SingleBrain_BigQuery_Schema_Step17.md` | DDL for 3 BigQuery tables |
| `docs/SingleBrain_BigQuery_Setup_Guide.md` | Non-technical GCP Console guide |
| `docs/SingleBrain_WorkspaceEvents_Step18.md` | Pub/Sub + Workspace Events design |
| `docs/SingleBrain_Human_Prerequisites_Runbook.md` | Technical runbook for Steps 1-4 |
| `docs/SingleBrain_NonTechnical_Setup_Guide.md` | Click-by-click guide for joshdelos@ |
| `docs/SingleBrain_Counsel_Email_Package.md` | Ready-to-send counsel email (v2, concise) |
| `docs/SingleBrain_Privilege_Carve_Out_Template.md` | Fillable template for Step 4 |
| `docs/SingleBrain_Session_Handoff.md` | In-repo handoff with live status tracker |
| `docs/SingleBrain_Implementation_Plan.md` | Updated cadence values (30min/35min) |
| `reports/precious-tickling-thimble.md` | WF-11 design doc with Business Plus updates |

---

## Architecture Overview (How WF-11 + WF-12 Work Together)

```
Google Workspace Business Plus (Admin Console)
  Auto-records every Meet call
  Auto-transcribes every Meet call
  Auto-generates Gemini smart notes
        |
        v
WF-12 (LIVE, 19 nodes, every 3 min)
  - Lists all 46 domain users via Admin API
  - Syncs each user's calendar (incremental, syncToken)
  - Finds Meet events
  - Checks privilege carve-out (sb_recording_exempt)
  - Adds teams@ as attendee (if missing)
  - Injects consent text (future events, external attendees)
  - PATCHes with organizer-specific token, sendUpdates=none
        |
   teams@ is now on every Meet event
        |
        v
WF-07 (LIVE, 13 nodes, every 30 min)
  - Queries teams@'s calendar (post-pivot)
  - Extracts event metadata
  - Embeds into Pinecone (caio-engagements)
        
WF-11 (DEACTIVATED, 27 nodes)
  When activated after Step 19 hardening:
  - Discovers recordings via teams@'s calendar
  - Copies to teams@ Drive (Meet Recordings folder)
  - Routes to client subfolder (GHL match) or /Unmatched/
  - Checks sb_recording_exempt -> skips privileged
  - Derives sensitivity from sb_category
  - Embeds metadata to Pinecone (caio-pending-review)
  - Logs to BigQuery (conference_ledger)
  - PM reviews and promotes to caio-engagements (via WF-11b)
```

**Drive folder structure** (confirmed from WF-11 Node 2):
```
teams@chiefaiofficer.com Drive
  Meet Recordings/ (ID: 1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD)
    [GHL Contact Name]/  <- auto-created per client match
    Unmatched/           <- auto-created
```

---

## Critical Decisions Made This Session

| Decision | What | Why |
|----------|------|-----|
| D1 (resolved) | Pre-upgrade backfill OUT OF SCOPE; cutoff 2026-04-20 | Retroactive embedding = new processing purpose requiring fresh CCPA/GDPR legal basis |
| D2 (resolved) | Reconciliation cron on Cloud Scheduler + Cloud Function (outside n8n) | Independent failure domains; original HTTP sandbox rationale now obsolete but separation-of-concerns still valid |
| M6 (resolved) | Option B: `caio-pending-review` quarantine namespace with PM promotion | Preserves existing SOP gate while making the technical mechanism explicit |
| Step 3 (decoupled) | Counsel email removed from all technical dependency chains | No code depends on it. Legal insurance only. Send when convenient. |
| Approach A | Native `googleApi` credential for WF-12 (not subworkflow auth) | Phase 0 test PASSED: MCP-written credentials preserve PEM newlines; n8n handles JWT+token exchange internally |

---

## Lessons Learned (for next session)

1. **Subagent test-scaffold hygiene**: Three implementers created rogue test workflows named "WF-11: Meet Recording Sync" with PEM in plaintext jsCode. Always name test scaffolds with `T<taskid>-test-*` prefix and verify deletion via `n8n_list_workflows` at end of every task.

2. **n8n `nodeCount` in `list_workflows` response is stale**: The API returns cached counts. Always use `get_workflow mode=structure` for authoritative node counts.

3. **Plan documents accumulate deliberation artifacts**: Paths A/B/C deliberation text lingered after the decision was made, creating contradictions. Clean up deliberation sections immediately when a decision is taken.

4. **The `helpers.httpRequest` binding**: n8n Cloud Code nodes support `helpers.httpRequest(...)` (bare name). This was never documented in any n8n docs we found. If this breaks in a future n8n update, WF-11 and the existing Code-node JWT pattern will fail. Monitor after n8n updates.

5. **WF-12's PEM is in `staticData.global.pem`**: Not in jsCode (good) but still visible in `n8n_get_workflow` full mode API response (acceptable tradeoff — documented in T13.2 refactor doc).

---

## Resume Instructions

**To continue with Step 19 Wave 1:**

```
Read docs/SingleBrain_Handoff_2026_04_14.md for full context.
Then read reports/scalable-herding-treehouse.md "Next Phase: Step 19 Split Execution" section.

Start Wave 1 (7 items, no GCP dependency):
1. PEM out of jsCode -> staticData
2. DWD pivot joshdelos@ -> teams@
3. sb_recording_exempt check
4. meeting_cluster_id + participant_emails metadata
5. Sensitivity derivation from sb_category
6. Route to caio-pending-review namespace
7. D1 cutoff 2026-04-20

Use /subagent-driven-development for each task.
WF-11 workflow ID: IVkTrwmXcpuGDu6J
Working branch: implement/business-plus-steps-6-12 (worktree at .worktrees/implement-business-plus-6-12/)
```

**To continue with Step 19 Wave 2 (after joshdelos@ GCP provisioning):**

```
Confirm BigQuery tables exist: query single_brain_audit.INFORMATION_SCHEMA.TABLES
Confirm Workspace Events subscription active: gcloud workspace-events subscriptions list
Then implement items 6, 7, 9 from the Step 19 scope.
```

**To verify current n8n state:**

```
mcp__n8n-direct__n8n_list_workflows  -- check active workflows
mcp__n8n-direct__n8n_get_workflow id=DSp9WdWAKhxAL3gM mode=minimal  -- WF-12 (should be active)
mcp__n8n-direct__n8n_get_workflow id=IVkTrwmXcpuGDu6J mode=minimal  -- WF-11 (should be INACTIVE)
mcp__n8n-direct__n8n_executions action=list workflowId=DSp9WdWAKhxAL3gM limit=3  -- recent WF-12 runs
```

---

*Handoff document v1.0 — 2026-04-14. This is the single entry point for resuming Single Brain development after this session.*
