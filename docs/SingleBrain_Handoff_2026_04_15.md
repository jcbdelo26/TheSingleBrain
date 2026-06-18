# Single Brain — Session Handoff (2026-04-15)

**From**: Claude Code session (Opus 4.6, ~63 commits)
**To**: Any new Claude Code session
**Repository**: `e:\The Single Brain`
**Date**: 2026-04-15

---

## How to Use This Document

Read this document FIRST when resuming Single Brain development. It captures the complete state after a major session that activated WF-11 in production.

**Critical files to read after this handoff**:
1. This document (current state + what's next)
2. `reports/shimmying-churning-quasar.md` (session plan with WF-11b design, security review, SOP alignment)
3. `reports/scalable-herding-treehouse.md` (master 24-step plan)
4. `docs/SingleBrain_Call_Storage_Access_Overview.md` (stakeholder overview for Head of Ops)

---

## What the Single Brain Is

ChiefAIOfficer.com's AI intelligence layer. A Pinecone vector database (1536-dim, `text-embedding-3-small`, cosine) that ingests data from Google Meet recordings, Calendar events, Slack messages, GHL CRM, and Google Drive via n8n workflows. AI agents query it through a secured Query Interface subworkflow.

**n8n instance**: `https://chiefaiofficer.app.n8n.cloud`
**Pinecone index**: `single-brain` (host: `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`)
**Namespaces**: `caio-engagements` (production), `caio-unmatched` (legacy), `caio-pending-review` (quarantine — WF-11 writes here, PM promotes to engagements)

---

## What Happened This Session (2026-04-15)

### Major Accomplishments

| # | What | Status |
|---|------|--------|
| 1 | Karpathy Guidelines skill instantiated + verified | Committed |
| 2 | Branch merge (worktree 10 commits into feature branch) | Committed |
| 3 | Wave 1: 7 WF-11 hardening items (8 node updates via MCP) | Live in n8n |
| 4 | PEM migrated: staticData → base64 n8n Variables (`$vars.SA_PEM_B64_1/2/3`) | Live + smoke tested |
| 5 | All pre-flight fixes P2-P9 applied (timezone, loop guard, sanitize, token fix, alert, dedup) | Live in n8n |
| 6 | Auth architecture decided: Path C (all manual JWT) via 3-agent chatroom | Documented |
| 7 | GCP provisioned: BigQuery 3 tables + Pub/Sub topic + subscription. joshdelos@ promoted to Owner. | Live in GCP |
| 8 | WF-11b built: Commands (webhook) + Promote (subworkflow) + Sweep (deleted for SOP) | Live in n8n |
| 9 | Slack App interactivity configured + signature verification (F1) | Live |
| 10 | Security audit: 13 findings, all P0 blockers resolved | Documented |
| 11 | SOP alignment verified: PM-only promotion, no auto-promote, owning_department metadata | Live |
| 12 | P0 recording discovery verified: 3 real `video/mp4` attachments confirmed | PASS |
| 13 | **WF-11 ACTIVATED** — live in production, polling every 30 min | **ACTIVE** |
| 14 | Post-activation verification: 11/11 PASS | Confirmed |

### Review Passes Completed (8 total)

| Pass | Method | Key Findings |
|------|--------|-------------|
| R1 | Subagent Verification | Node 12 data flow bug, mislabeled audit field |
| R2 | Agent Chatroom (3 agents, 3 rounds) | Path C confirmed, Shared Drive redirect debunked |
| R3 | Co-Validate (Codex + independent) | P4 deleted (regression), P3 misordered, activation gate gaps |
| R4 | Code Review (superpowers:code-reviewer) | Loop-back risk, timezone bug, uncommitted plan |
| R5 | Subagent Verification (WF-11b) | Inverted move sequence, list pagination, webhook auth |
| R6 | Co-Validate (SOP alignment) | Auto-promote violation, department segregation |
| R7 | Security Review (n8n audit + manual) | Webhook auth, Drive access, sweep deletion, mrkdwn injection |
| R8 | Post-Activation Verification | 11/11 PASS |

---

## What's LIVE in n8n Right Now

| Workflow | ID | Nodes | Cycle | Status |
|----------|----|-------|-------|--------|
| **WF-11** Meet Recording Sync | `IVkTrwmXcpuGDu6J` | 28 | 30 min | **ACTIVE** |
| **WF-11b-Commands** PM Approve/Reject | `NfLSIdqasBabiPWx` | 8 | Webhook | **ACTIVE** |
| **WF-11b-Promote** Promotion Routine | `90AxnfJckVb1X2Z1` | 11 | Subworkflow | **ACTIVE** |
| **WF-12** Calendar Event Watcher | `DSp9WdWAKhxAL3gM` | 19 | 3 min | **ACTIVE** |
| **WF-07** Calendar Ingestion | `gCsC7kluZeTg9bcL` | 13 | 30 min | **ACTIVE** |
| **WF-01** GHL Ingestion | `EZ9e4ZuLncqTLTu5` | 9 | 30 min | **ACTIVE** |
| **WF-04** Slack Ingestion | `RaWkhRwhtTZMbXVq` | 11 | 30 min | **ACTIVE** |

**DELETED**: WF-11b-Sweep (auto-promote — SOP violation, permanently deleted)

---

## Credential State

| Credential | Location | Notes |
|-----------|----------|-------|
| PEM (SA private key) | `$vars.SA_PEM_B64_1/2/3` (n8n Variables, base64) | NOT in workflow JSON or staticData. Decoded at runtime in Node 2 + Node 8. |
| Slack Signing Secret | `$vars.SLACK_SIGNING_SECRET` (n8n Variable) | Used by WF-11b-Commands for request verification |
| Google SA credential | `dl5FSMoE2LKSAdMG` (n8n credential, type `googleApi`) | Used by WF-12 only. WF-11 uses manual JWT via $vars PEM. |
| Pinecone | `dLsCvbOR6ZiiYtsR` (httpHeaderAuth) | Used by WF-11, WF-11b-Promote |
| Slack | `NpdCtykdIkaO27xc` (slackApi) | Used by WF-11 Node 18b, WF-11b-Commands |
| OpenAI | `YqxXkKURCyKobC9u` (openAiApi) | Used by WF-11 Node 16 |
| GHL | `a3jBHy73FnrIUIqF` (highLevelOAuth2Api) | Used by WF-11 Node 11b |

---

## Git Branch State

### `feature/wf-11-meet-recording-sync` (HEAD)

~63 commits this session. Key files changed:
- `.claude/skills/karpathy-guidelines/SKILL.md` — new skill
- `CLAUDE.md` — Karpathy coding behavior section
- `config/agent_clearance_lookup.json` — blocked_namespaces
- `reports/shimmying-churning-quasar.md` — full session plan
- `reports/scalable-herding-treehouse.md` — master plan updated
- `active/verification/verification_report.md` — 8 review passes
- `docs/SingleBrain_Call_Storage_Access_Overview.md` — stakeholder doc
- `docs/SingleBrain_Handoff_2026_04_15.md` — this document

### `implement/business-plus-steps-6-12` (worktree)

MERGED into feature branch this session. Worktree at `.worktrees/implement-business-plus-6-12/` still exists — can be removed.

---

## BigQuery State

| Table | Dataset | Status |
|-------|---------|--------|
| `query_audit` | `single_brain_audit` | Created (empty — not yet wired into WF-11) |
| `conference_ledger` | `single_brain_audit` | Created (empty — Wave 2 Item 6) |
| `pending_classification` | `single_brain_audit` | Created (empty — Wave 2 Item 7) |

Service account has BigQuery Data Editor on dataset. joshdelos@ has BigQuery Data Viewer. No DWD scope needed for BigQuery (uses SA IAM directly).

---

## What's Next — Recommended Priority Order

### Priority 1: Monitor WF-11 First Executions

```
Check #ops-alerts in Slack for PM review DMs.
If eligible meetings exist (post April 20, non-exempt, with recordings):
  - Verify Slack DM arrives with meeting title, attendees, sensitivity
  - Click Promote on one record
  - Verify record moves from caio-pending-review to caio-engagements
  - Query caio-engagements to confirm the record is there

If no eligible meetings found:
  - Check WF-11 execution history in n8n
  - Verify Node 4 filter is working (D1 cutoff may filter everything if no post-April-20 meetings with recordings exist yet)
```

### Priority 2: Wire BigQuery into WF-11 (Wave 2 Items 6+7)

Tables exist but no WF-11 nodes write to them yet. Add:
- **Item 6**: HTTP Request nodes after key processing steps to write `conference_ledger` entries
- **Item 7**: Code node + HTTP Request in Node 17 area to write `pending_classification` when sb_category is missing (G3 retry queue)

Both use SA's own IAM credentials (not DWD). Build JWT without `sub` claim for BigQuery token.

### Priority 3: Build WF-13 Gemini Notes Ingestion (Step 21)

G1 verification confirmed Gemini Notes appear as `application/vnd.google-apps.document` attachments. WF-13 follows the same pattern as WF-11:
- Same DWD auth (teams@ impersonation)
- Same `$vars.SA_PEM_B64_1/2/3` PEM source
- Same quarantine → PM promote flow
- Same metadata: meeting_cluster_id, participant_emails, sensitivity, owning_department
- Different: chunking (headings-based per chunking_config.json), different record_id pattern

### Priority 4: Deferred Security Items

| Item | Effort | Source |
|------|--------|--------|
| WF-12 PEM migration to $vars (CRED-004) | 30 min (same pattern as WF-11) | n8n audit |
| WF-12 regex fix `attorney.client` → `attorney[-\s]client` (F6) | 5 min | Security review |
| Key rotation runbook (F12) | 30 min doc | Security review |
| OpenAI ZDR + consent update (F5) | 1 hour | Security review |

### Priority 5: Future Steps (20-24)

| Step | What | Blocked by |
|------|------|-----------|
| 20 | Workspace Events renewal workflow | Pub/Sub OIDC (needs GCP Owner for subscription config) |
| 22 | WF-08 enhancements | Nothing — can start anytime |
| 23 | Drive retention policy (archive 90d, delete 180d) | Admin Console access |
| 24 | Migrate WF-05 to Workspace Events | Step 20 |

---

## Key Decisions Made This Session

| Decision | What | Why |
|----------|------|-----|
| Path C (all manual JWT) | Auth architecture for WF-11/WF-13 | 3-agent chatroom consensus: hybrid adds complexity, PEM still needed for dynamic impersonation |
| Deactivate then delete WF-11b-Sweep | No auto-promote | SOP §4.5: PM MUST review. Co-validate unanimous. |
| $vars for PEM (not staticData) | Credential storage | Removes PEM from workflow JSON/API responses. Base64 prevents newline corruption. |
| Polling mode (no Pub/Sub) | WF-11 trigger | Workspace Events subscription needs special OAuth scopes. M4 polling fallback is self-sufficient. |
| owning_department metadata | Department segregation | Co-validate consensus: sensitivity ≠ department. Separate fields for separate concerns. |
| BigQuery doesn't need DWD scope | SA uses IAM directly | Chatroom + architecture analysis confirmed. |

---

## Resume Instructions

**To continue development:**

```
Read docs/SingleBrain_Handoff_2026_04_15.md for full context.
Then read reports/shimmying-churning-quasar.md for session plan detail.

Priority 1: Check WF-11 execution history — has it processed any meetings?
  mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=5

Priority 2: Wire BigQuery writes (Wave 2 Items 6+7)
  Tables: high-bee-492616-f4.single_brain_audit.conference_ledger
          high-bee-492616-f4.single_brain_audit.pending_classification

Priority 3: Build WF-13 Gemini Notes Ingestion (Step 21)
  Same auth pattern as WF-11. Gemini Notes confirmed as calendar attachments
  with mimeType application/vnd.google-apps.document.
```

---

*Handoff document v1.0 — 2026-04-15. This is the entry point for resuming Single Brain development after this session.*
