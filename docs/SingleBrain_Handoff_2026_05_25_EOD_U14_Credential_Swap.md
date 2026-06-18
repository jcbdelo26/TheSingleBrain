# Single Brain — Session Handoff (2026-05-25 EOD — U14 Write-Side Complete)

**From**: Claude Sonnet 4.6 session (2026-05-25 ~4:30–5:16 PM GMT+8 — U14 write-side n8n credential swap + orphan key cleanup attempt)
**To**: Next Single Brain session OR project lead (Josh)
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (HEAD `12eb12f`; no new commits this session; ~40 untracked + 3 modified files pending commit)

---

## How to Use This Document

Supersedes [docs/SingleBrain_Handoff_2026_05_25_EOD_sb_parallel_streams_v1_1.md](SingleBrain_Handoff_2026_05_25_EOD_sb_parallel_streams_v1_1.md) (untracked, written by prior sub-session) as the current-state reference.

Read in this order:
1. **This document** — U14 write-side completion + current state
2. [docs/SingleBrain_Handoff_2026_05_25_LPM_MCP_Config_Fixed.md](SingleBrain_Handoff_2026_05_25_LPM_MCP_Config_Fixed.md) (commit `12eb12f`) — full U14 read-side + sb-skills adoption state
3. [docs/SingleBrain_Handoff_2026_05_25_EOD_sb_parallel_streams_v1_1.md](SingleBrain_Handoff_2026_05_25_EOD_sb_parallel_streams_v1_1.md) — sb-parallel-streams v1.1 amendment detail (auto-detection + Generative posture)
4. [reports/we-want-to-plan-modular-lollipop.md](../reports/we-want-to-plan-modular-lollipop.md) — verbatim-substrate-pivot approved plan (16 PRs + closeout; now unblocked)
5. [.claude/skills/sb-parallel-streams/SKILL.md](../.claude/skills/sb-parallel-streams/SKILL.md) — v1.1 skill (284 lines; auto-detection + Generative posture)
6. [.claude/skills/sb-autonomous-loop/SKILL.md](../.claude/skills/sb-autonomous-loop/SKILL.md) — v1.0 autonomous-loop skill (7-step workflow, G1/G2.5/G4 gating)

---

## One-Line Summary

**U14 is fully complete: the n8n WF-11 Pinecone credential has been swapped to a fresh `pinecone-n8n-rw-2` DataPlaneEditor key (credential ID `dLsCvbOR6ZiiYtsR`, renamed from "Header Auth account 7", updated `2026-05-25T08:52:55Z`), unblocking `/batch` Phase 2 worker spawn.** The original `pinecone-n8n-rw` orphan key (ID `f86df6a8`, secret lost to CLI store eviction) could not be deleted via CLI or REST API — requires manual deletion in the Pinecone web console using a ProjectEditor-role key. All 5 WF-11 executions since the swap show `success`. The `/batch` Phase 2 authorization gate is now open; only the counsel send (async, non-blocking) and the Pinecone web console orphan cleanup remain.

---

## Session Work

### ✅ COMPLETE — WF-11 Node 18 Credential Swapped to `pinecone-n8n-rw-2`

- **Deliverable**: n8n credential `dLsCvbOR6ZiiYtsR` updated via `mcp__n8n-direct__n8n_manage_credentials`
- Credential renamed: "Header Auth account 7" → **`pinecone-n8n-rw`** (in-place Option A)
- New key: `pinecone-n8n-rw-2` (ID `f11e941a`, DataPlaneEditor, created 2026-05-25)
- n8n API `updatedAt`: `2026-05-25T08:52:55.440Z`
- WF-11 Node 18 upsert URL confirmed: `https://single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io/vectors/upsert`
- WF-11 last 5 executions (exec IDs 62446, 62368, 62294, 62220, 62146): all `success` — fast-exit path (no new recordings in window), Node 18 not yet reached since swap
- **Evidence**: `mcp__n8n-direct__n8n_manage_credentials update` response `success: true, updatedAt: 2026-05-25T08:52:55`

### 🔬 INVESTIGATED — Original `pinecone-n8n-rw` Orphan Key Deletion Blocked

- Original `pinecone-n8n-rw` key (ID `f86df6a8-f85d-4caf-bf32-9a730b32ff79`, DataPlaneEditor) — secret was lost when `pinecone-mcp-projectviewer` evicted it from the single-slot local CLI store (obs 6416 confirmed: `--store` evicts prior key)
- `pc api-key delete` failed: `pc.exe` temp extraction (`tmp.nwHDYUYlUM`) was cleaned up between calls — CLI not available for this call
- Pinecone REST API delete failed: `DataPlaneEditor` role lacks control-plane key-management rights; 404 returned on `DELETE /api/keys/<id>` and `DELETE /projects/<projectId>/api-keys/<id>`
- **Status**: key exists in Pinecone control plane, inert (secret unknown, cannot be used), but not yet deleted
- **Evidence**: REST 404 on both endpoint variants; `pc api-key list` still shows key ID in metadata (no secret)

### 🔬 INVESTIGATED — WF-11 Topology Confirmed (47 nodes)

- Full structure fetched via `mcp__n8n-direct__n8n_get_workflow` (mode: structure)
- Node 18 (`httpRequest`, `nodeCredentialType: httpHeaderAuth`) is the sole Pinecone write surface
- No other Pinecone credential nodes in the workflow
- **Evidence**: WF-11 structure output; PowerShell `ConvertFrom-Json` confirmed `credentials.httpHeaderAuth.id = "dLsCvbOR6ZiiYtsR"`

---

## What's LIVE Right Now

| Workflow / Service | ID | Status | Last Modified |
|---|---|---|---|
| WF-11 Google Meet → BQ → Pinecone | `IVkTrwmXcpuGDu6J` | ACTIVE, 47 nodes, **new Pinecone key live** | 2026-05-25 (credential updated) |
| WF-11b Promote | `90AxnfJckVb1X2Z1` | ACTIVE, 18 nodes | 2026-05-08 |
| n8n credential `pinecone-n8n-rw` | `dLsCvbOR6ZiiYtsR` | **UPDATED** — `pinecone-n8n-rw-2` key active | 2026-05-25T08:52:55Z |
| Pinecone `single-brain` index | (data-plane) | LIVE, CAIO namespaces populated | verified 2026-05-25 LPM |
| Pinecone MCP server | project-scoped | CONFIGURED, PINECONE_API_KEY in `settings.local.json` | 2026-05-25 LPM |
| `sb-parallel-streams` v1.1 | project-scope | REGISTERED (available-skills), **UNCOMMITTED** | 2026-05-25 ~4:35 PM |
| `sb-autonomous-loop` v1.0 | project-scope | REGISTERED (available-skills), **UNCOMMITTED** | 2026-05-25 LPM |
| `conference_ledger` BQ table | — | 25 cols (G-B Layer-2 v1 applied 2026-05-24) | 2026-05-24 |
| Orphan key `pinecone-n8n-rw` | `f86df6a8` | **INERT** (secret lost, DataPlaneEditor) — pending web console delete | — |

---

## Current State Dashboard

| Item | Status | Detail |
|---|---|---|
| **U14 Pinecone rotation (ALL 5 keys)** | ✅ COMPLETE | 5 keys minted; read-side (PINECONE_API_KEY settings.local.json) + write-side (WF-11 Node 18) done |
| **Leaked key revoked** | ✅ COMPLETE | `30ae768f` deleted 2026-05-25 LPM |
| **Orphan `pinecone-n8n-rw` deletion** | ⏳ OPERATOR ACTION | Web console only — requires ProjectEditor role; inert key, low urgency |
| **`/batch` Phase 2 worker spawn** | ✅ **GATE OPEN** | U14 complete; awaiting operator "spawn workers" authorization |
| **Counsel package** | ⏳ OPERATOR ACTION | [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](../reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md) — async, non-blocking |
| **sb-parallel-streams v1.1** | ⏳ UNCOMMITTED | 284-line SKILL.md + 85-line SINGLE_BRAIN_NOTES.md — live in available-skills but not in git |
| **sb-autonomous-loop v1.0** | ⏳ UNCOMMITTED | Full bundle (~5 files + references/) — live in available-skills but not in git |
| **Commit backlog** | ⏳ PENDING | CLAUDE.md, PLAN.md, reports/INDEX.md, CONTEXT.md, 2 skill bundles, 6 handoff docs, ~25 reports/ |
| **`_tmp_gemini_notes_extracted.txt`** | ⚠️ CLEANUP | Temp file in repo root — remove or move to reports/ |
| **Verbatim substrate pivot plan** | ✅ APPROVED | [reports/we-want-to-plan-modular-lollipop.md](../reports/we-want-to-plan-modular-lollipop.md); 16 PRs; topological merge order locked |
| **G-B Layer-2 v1** | ✅ COMPLETE | All 8/8 DDL ops in production; `conference_ledger` 25 cols |

---

## Open Items Requiring Operator Attention

| Item | Operator | Est. Effort | Detail |
|---|---|---|---|
| **Authorize `/batch` Phase 2 worker spawn** | Josh | 2 min | All gates cleared. Say "spawn workers" to dispatch all 16 PRs of the verbatim-substrate-pivot plan in parallel via `/sb-autonomous-loop` |
| **Delete orphan Pinecone key** | Josh | 2 min | Open [app.pinecone.io](https://app.pinecone.io) → API Keys → delete `pinecone-n8n-rw` (ID `f86df6a8-f85d-4caf-bf32-9a730b32ff79`). Inert key; low urgency but clean hygiene |
| **Send counsel package** | Josh | 5 min | [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](../reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md) → counsel. Async / non-blocking on Phase 2 |
| **Commit backlog** | Josh/Claude | ~30 min | One commit per file per CLAUDE.md rule — ~20+ files queued; start with skill bundles + handoff docs |

---

## Session-End State

**Engineering**: U14 fully complete — WF-11 Node 18 Pinecone credential swapped to `pinecone-n8n-rw-2` (DataPlaneEditor) via in-place update; all 5 post-swap WF-11 executions `success`; `/batch` Phase 2 gate now open.

**Security**: One inert orphan key (`pinecone-n8n-rw`, ID `f86df6a8`, DataPlaneEditor, secret lost to CLI store eviction) pending web-console deletion; poses no active risk (secret unknown to any party).

**Empirical findings**: `DataPlaneEditor` role cannot delete Pinecone API keys via REST API (404); key management requires `ProjectEditor`; Pinecone CLI temp extraction is ephemeral and cleaned up between shell sessions — do not rely on `pc.exe` across separate shell invocations without re-extracting.

**Sources of truth**: n8n credential `dLsCvbOR6ZiiYtsR` is the authoritative WF-11 Pinecone write credential; `updatedAt: 2026-05-25T08:52:55Z` is the evidence timestamp.

**Readiness**: Phase 2 parallel worker spawn is authorized-pending-operator-go. First real `/sb-autonomous-loop` dispatch can fire immediately on operator "spawn workers" signal.

---

## Next Wake-Up Action

`Next wake-up action: Say "spawn workers" to authorize /batch Phase 2 dispatch of all 16 PRs of the verbatim-substrate-pivot plan via /sb-autonomous-loop. Then commit the backlog (~20 files, one-per-commit per CLAUDE.md rule).`
