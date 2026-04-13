# Single Brain — Session Handoff Document

**Date**: 2026-04-10 (last full handoff update); 2026-04-14 (live status added at top)
**Purpose**: Full context handoff for continuing Single Brain development in a new Claude Code session
**Repository**: `e:\The Single Brain`
**Active branch**: `implement/business-plus-steps-6-12` (worktree at `.worktrees/implement-business-plus-6-12/`)

---

## 🚦 Live Status (2026-04-14)

**Currently in**: Business Plus Ingestion Simplification — Human Prerequisites phase

**Prereq 1**: ✅ Done 2026-04-14 afternoon. Admin Console toggles confirmed by joshdelos@:
- Meet auto-recording ON
- Meet auto-transcription ON
- Smart features default = "Workspace services"
- Gemini for Workspace settings accessible
- Service Status ON for everyone (Calendar/Drive/Gmail/Meet)
- 46 active Business Plus users (was estimated at 25 — quota math updated)

**Prereq 2**: ⏸ Blocked on 24h propagation. **Earliest run: 2026-04-15 afternoon.**

**Prereq 3**: 🟡 Ready. Counsel email package assembled at `docs/SingleBrain_Counsel_Email_Package.md`. joshdelos@ to send to outside counsel today.

**Prereq 4**: 🟡 Ready. Template + default config at `docs/SingleBrain_Privilege_Carve_Out_Template.md` + `config/privilege_carve_out.json` (skeleton with safe defaults). joshdelos@ to fill in account list.

**When all 4 done**: joshdelos@ replies "Prereqs 1-4 done, proceed with Step 13+." and Claude resumes WF-12 refactor.

**Critical files for resuming work after wait**:
- [docs/SingleBrain_Human_Prerequisites_Runbook.md](./SingleBrain_Human_Prerequisites_Runbook.md) — technical reference
- [docs/SingleBrain_NonTechnical_Setup_Guide.md](./SingleBrain_NonTechnical_Setup_Guide.md) — joshdelos@'s click-by-click guide
- [docs/SingleBrain_Counsel_Email_Package.md](./SingleBrain_Counsel_Email_Package.md) — Step 3 ready-to-send package
- [docs/SingleBrain_Privilege_Carve_Out_Template.md](./SingleBrain_Privilege_Carve_Out_Template.md) — Step 4 fill-in template
- [reports/scalable-herding-treehouse.md](../reports/scalable-herding-treehouse.md) — full Business Plus plan with 24-step execution sequence

---

## What Is the Single Brain?

ChiefAIOfficer.com's intelligence layer — a Pinecone vector database (1536-dim, OpenAI text-embedding-3-small, cosine) that ingests data from 8 operational platforms every 15-30 minutes. All AI agents read from this shared memory layer via a secured Query Interface subworkflow. No agent queries any platform directly.

**PRD**: `docs/superpowers/specs/2026-04-06-single-brain-prd.md`
**Implementation Plan**: `docs/SingleBrain_Implementation_Plan.md`
**Task Board**: `docs/SingleBrain_Task_Board.md`
**Week 1-2 Build Plan**: `reports/cosmic-questing-sedgewick.md`
**Data Environment Guide**: `docs/SingleBrain_Data_Environment_Guide.md`
**Security Review**: `active/verification/security_review_report.md`
**Config Files**: `config/agent_clearance_lookup.json`, `config/n8n_env_vars.json`, `config/sensitivity_levels.md`, `config/chunking_config.json`

---

## Current System State (as of 2026-04-09)

### Pinecone

- **Index**: `single-brain` (1536 dim, cosine, serverless, AWS us-east-1)
- **Host**: `https://single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`
- **Namespace**: `caio-engagements` (primary), `caio-unmatched` (quarantine)
- **Records**: 11+ vectors (GHL contacts ingested via WF-01)
- **Credential in n8n**: `Header Auth account 7` (ID: `dLsCvbOR6ZiiYtsR`)

### n8n Instance

- **URL**: `https://chiefaiofficer.app.n8n.cloud`
- **MCP**: Connected via `n8n-direct` in `.mcp.json` (gitignored, API key rotated 2026-04-07)
- **MCP package**: `n8n-mcp@2.47.1` (pinned)

### Workflows Built (10 total, 94 nodes)

| Workflow | n8n ID | Nodes | Trigger | Status | Credential |
|----------|--------|-------|---------|--------|-----------|
| **WF-01: GHL Ingestion** | `EZ9e4ZuLncqTLTu5` | 9 | Schedule 15 min | ✅ **ACTIVE** | HighLevel account (`a3jBHy73FnrIUIqF`) |
| **Query Interface** | `bRR9HP5YbiOK9XuC` | 6 | Subworkflow | ✅ Ready | OpenAI + Pinecone |
| **WF-02: Fathom** | `1wiNkDF4oqGdta1T` | 17 | Webhook | ✅ Ready (webhook not registered) | Fathom @doc (`Hk5XfoJrGxnKOrJx`) — DNS fails on `api.fathom.video` |
| **WF-03: ClickUp** | `XfpI2hOXouZVqvsp` | 12 | Webhook | ⏸ **DEFERRED** — no historical data | None configured |
| **WF-04: Slack** | `RaWkhRwhtTZMbXVq` | 11 | Schedule 15 min | ⚠️ **ACTIVE but broken** — missing scopes | Slack account 11 (`NpdCtykdIkaO27xc`) |
| **WF-05: Google Drive** | `o9FijbLbVX6XhlOI` | 14 | Webhook | ❌ Ready but credential expired | Google Drive account 6 (`DbtUZ12Rtg7mM1jJ`) |
| **WF-06: HUB (CSV)** | `TCgiNVz7TgHMahSV` | 5 | Schedule daily | ⏸ Held — test data only | OpenAI + Pinecone |
| **WF-07: Calendar** | `gCsC7kluZeTg9bcL` | 12 | Schedule 30 min | ✅ **ACTIVE** | GC joshdelos@chiefaiofficer.com (`YIeb2RovfB9cQGQh`) |
| **WF-08: Health Monitor** | `WduPGVEaqJrPr9ee` | 8 | Schedule daily | ⏸ Held — needs `#ops-alerts` channel | Pinecone + Slack |
| **WF-10: Notion** | Not yet built | — | Schedule 15 min | Spec ready in plan | Not yet created |
| **WF-11: Meet Recording Sync** | Not yet built | 19 | Schedule 30 min | PLANNED — blocked by DWD runtime failure | DWD SA + joshdelos@ impersonation. Business Plus auto-recording ensures recordings exist. |
| **WF-12: Calendar Event Watcher** | `DSp9WdWAKhxAL3gM` | 8 (V0) | Schedule 3 min | PAUSED — built but DWD runtime token fails | SOP compliance only. Recording handled by Business Plus admin toggle. |

### Test Workflows (can be deleted)

- `XHXPxsC2kHXVvw0f` — Google Calendar Service Account Validation
- `IQXSDkaegocYYysx` — Deep Credential Validation (All Services)

---

## Critical n8n Cloud Constraints

1. **`$env` is blocked** — All workflows use hardcoded URLs, not `{{$env.VARIABLE}}`.
2. **Active version caches separately** — Must deactivate → update → reactivate.
3. **Schedule triggers can't be fired via API** — Only manual "Execute workflow" click.
4. **GHL API v2** — Requires `Version: 2021-07-28` header. Only `locationId` + `limit` as query params.

---

## Credential Verification Status

| # | Credential | Status | Action Needed |
|---|-----------|--------|--------------|
| 1 | GHL `HighLevel account` | ✅ Verified | None |
| 2 | Slack `Slack account 11` | ⚠️ Missing scopes | Create new app with `channels:read`, `groups:read`, `channels:history`, `groups:history`, `chat:write`, `users:read` |
| 3 | OpenAI `OpenAi account 5` | ✅ Verified | None |
| 4 | Pinecone `Header Auth 7` | ✅ Verified | None |
| 5 | Fathom `Fathom @doc` | ❌ DNS failure | Investigate correct API URL |
| 6 | Google Drive `account 6` | ❌ Token expired | Reconnect with `doc@chiefaiofficer.com` |
| 7 | Google Calendar | ✅ Verified | `joshdelos@chiefaiofficer.com` Super Admin OAuth2 |
| 8 | Notion | Not created | Create internal integration at notion.so/my-integrations |

---

## Architecture Decisions

- **ClickUp deferred** — No historical data. Notion is primary PM platform.
- **Notion added as WF-10** — `source=notion`, `record_type=project|document|wiki`. Spec in plan.
- **Hardcoded URLs** — n8n Cloud blocks `$env`. All URLs direct in nodes.
- **CLI-first infrastructure** — All workflow CRUD via n8n-mcp API.
- **Super Admin OAuth2 for Calendar** — Bypassed service account delegation.
- **Clearance table hardcoded** — JSON in Code node (not env var) because `$env` blocked.
- **WF-12 SOP compliance** — Adding teams@ as Calendar API attendee does NOT grant Meet co-host. WF-12 is compliance enforcement, not recording routing (WF-11 handles that independently).
- **syncToken over push** — WF-12 uses incremental sync, not push notifications. Push self-triggers on PATCHes and requires channel renewal infrastructure.
- **Business Plus upgrade (April 11)** — Admin auto-recording resolves the Zoom transition recording gap. WF-12 is paused (DWD blocker); recording is no longer dependent on WF-12.
- **DWD persistent blocker** — PEM key is valid (verified by Node.js crypto), injected into Code nodes via n8n MCP, but runtime JWT signing fails. DWD scopes are authorized (9 scopes). Root cause unknown — blocks both WF-11 and WF-12.

---

## Deferred Actions (Priority Order)

### Blocking for Data Backfill

1. **Slack: Create new app** with 6 scopes → replace `Slack account 11` → reassign WF-04
2. **Google Drive: Reconnect** with `doc@chiefaiofficer.com` → reassign WF-05
3. **Fathom: Investigate API** — `api.fathom.video` DNS fails
4. **Create `#ops-alerts` Slack channel** — all error alerts route here

### Blocking for Full Phase 1

5. **Build WF-10 (Notion)** — create integration, credential, workflow
6. **48h backfill run** — widen filters, manual execute, then revert
7. **Query Interface E2E test** — 5+ queries, permission isolation
8. **Week 5 Validation Gate** — 4 validation queries + legibility score

---

## Security Summary

- 23 PRD-level findings applied (SEC-01 through SEC-23)
- 5 CLI infrastructure findings (S2-S4, S7, S9) in PRD §6
- API key rotated, n8n-mcp pinned to v2.47.1
- Query Interface has SEC-01 (clearance lookup), SEC-02 (allowlist), SEC-05 (quarantine isolation), SEC-06 (content delimiters), SEC-07 (audit logging)

---

## How to Resume

1. Connect n8n MCP: `.mcp.json` has `n8n-direct`. Run `/mcp` to verify.
2. Check workflows: `mcp__n8n-direct__n8n_list_workflows` — 3 should be active (WF-01, WF-04, WF-07).
3. Check Pinecone: `mcp__n8n-direct__n8n_executions` on WF-01 — verify runs every 15 min.
4. Read Task Board: `docs/SingleBrain_Task_Board.md` for checkbox-level status.
5. Pick next action from Deferred Actions above.
6. **WF-12 context**: Read `docs/SingleBrain_WF12_Handoff.md` for full brainstorm context, review findings, and integration map. Design plan at `reports/prancy-moseying-summit.md`.

---

## Git History (Last 25 Commits)

```
eadf6be update plan — Fix C calendar OAuth2 with joshdelos
140989d sync task board — ClickUp deferred, Notion added, credential tasks
87b0fff sync implementation plan — WF-01 details, Notion WF-10 spec
385f172 sync PRD — Notion, ClickUp deferred, n8n constraints, security risks
07fd2f9 update task board — Week 3 workflows built
4f8f038 update task board — D-02, W1 infrastructure, W2 builds complete
c093b15 update verification report — CLI infra review
b4139a3 update plan — CLI infra strategy, 11 lessons, 5 security findings
82edfde add chunking boundary rules config
c2d078f add sensitivity levels reference
8ee5430 add n8n environment variable specification
1b7601b add agent clearance lookup table
69b3e94 add .env and .mcp.json to .gitignore
c08d503 add Anthropic claude-code-security-review repo
5174367 add security review report — 23 findings
2b87489 add security tasks to task board
fa23db9 add security requirements to PRD
a6762f4 fix data environment guide
4af986c fix task board — expand W5-06 criteria
697cb40 fix implementation plan — WF-04/WF-06 metadata
81c5a2f update plan — Day 0 completion
f3fdb22 add Gemini API domain to WebFetch permissions
d7eda59 add subagent-verification-loops SKILL.md
b00a0e8 annotate build specification
67d492b update subagent verification report
```

---

*Generated 2026-04-09. For the most current state, always read the Task Board first.*
