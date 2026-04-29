# Assessment: `thedotmack/claude-mem` vs. Single Brain Development Workspace

**Scope**: Evaluate whether the `claude-mem` Claude Code plugin should be adopted for Single Brain development sessions (WF-11/12/13 work, meeting-transcript ingestion, DWD credentials, BigQuery audit, Pinecone `caio-engagements` / `caio-pending-review`).
**License consideration**: AGPL-3.0 noted as a risk flag, not a blocker (per user scoping 2026-04-15).
**Date**: 2026-04-15
**Decision requested**: Adopt (plugin-wide) · Adopt selectively · Don't adopt · Build in-repo equivalent.

---

## Context

A recent session activated WF-11 in production after 8 review passes and a handoff chain now ~5 docs deep ([docs/SingleBrau_Handoff_2026_04_15.md](../docs/SingleBrain_Handoff_2026_04_15.md), the `reports/*` master + session plans, `active/verification/verification_report.md`). As the Single Brain plan grows (WF-13 Gemini Notes next, Pub/Sub migration after that), the effort of writing high-fidelity session handoffs is becoming non-trivial, and specific decisions ("why Path C JWT?", "when did we decide to delete WF-11b-Sweep?") are only findable by grepping across `reports/`, `docs/`, `active/`, and `git log`.

`claude-mem` (github.com/thedotmack/claude-mem, v6.5.0, ~56k stars, AGPL-3.0) promises to fix that by auto-capturing tool observations, compressing them with AI, storing them in SQLite + Chroma vector DB, and auto-injecting relevant prior context on `SessionStart`. This assessment determines whether that's a net win for Single Brain work or redundant with what already exists.

---

## What `claude-mem` actually is (factual summary from its README + repo listing)

| Component | What it does | Where it lives |
|-----------|-------------|----------------|
| 5 lifecycle hooks | `SessionStart`, `UserPromptSubmit`, `PostToolUse`, `Stop`, `SessionEnd` | Registered via `/plugin install claude-mem` |
| Worker service (Bun) | HTTP API + web viewer on `localhost:37777` with 10 search endpoints | Background process |
| SQLite DB | Stores sessions, observations, summaries | `~/.claude-mem/` (user-global, NOT in repo) |
| Chroma vector DB | Hybrid semantic + FTS5 keyword search | `~/.claude-mem/` (uses `uv`-managed Python) |
| 4 MCP tools | `search`, `timeline`, `get_observations` — 3-layer token-efficient retrieval | Exposed to Claude Code sessions |
| `mem-search` skill | Natural-language query over stored observations | Skill form |
| Extra runtimes | Auto-installs Bun + `uv` if missing | System PATH |
| Capture model | Every `PostToolUse` hook fires → observation generated → stored globally | Runs on ALL sessions after install |
| Privacy control | `<private>` tag in prompts excludes content from storage (requires user discipline) | Per-prompt |
| License | AGPL-3.0 (plugin-as-tool usage likely safe; modifying + redeploying triggers obligations) | — |

**Key architectural fact**: observations are **user-global**, not repo-scoped. If installed, claude-mem captures every session in every project (`The Single Brain`, any other repo, scratch work) into the same SQLite DB at `~/.claude-mem/`, then cross-pollinates context on `SessionStart`.

---

## What the Single Brain repo already has

Mapped in detail by Phase 1 Explore pass. Summary only:

| Layer | Mechanism | File/path |
|-------|-----------|-----------|
| 1 | Project patterns | [CLAUDE.md](../CLAUDE.md) |
| 2 | User auto-memory (native Claude) | `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\MEMORY.md` + typed memory files |
| 3 | Session handoff narratives | [docs/SingleBrain_Handoff_2026_04_15.md](../docs/SingleBrain_Handoff_2026_04_15.md), `SingleBrain_Session_Handoff.md` |
| 4 | Scoped behavioral rules | [.claude/rules/presentation.md](../.claude/rules/presentation.md), `markdown-docs.md` |
| 5 | Per-agent persistent memory | [.claude/agent-memory/weather-agent/MEMORY.md](../.claude/agent-memory/weather-agent/MEMORY.md) (pattern for `memory: project` agents) |
| 6 | Agent definitions | `.claude/agents/*.md` (with `memory` + `skills` + `hooks` frontmatter) |
| 7 | Plan files (master + session) | [reports/scalable-herding-treehouse.md](scalable-herding-treehouse.md), [reports/shimmying-churning-quasar.md](shimmying-churning-quasar.md) |
| 8 | Session activity artifacts | `active/chatroom/`, `active/consensus/`, `active/verification/verification_report.md` |
| 9 | Hook config (27 events) | [.claude/settings.json](../.claude/settings.json) + [.claude/hooks/scripts/hooks.py](../.claude/hooks/scripts/hooks.py) |
| 10 | Hook audit log | `.claude/hooks/logs/hooks-log.jsonl` (tool metadata only, not responses) |
| 11 | Per-file git commits as activity log | `git log --name-only` |
| 12 | Versioned operational config | [config/chunking_config.json](../config/chunking_config.json), `agent_clearance_lookup.json`, `privilege_carve_out.json` |

**Explicit gaps in the current system** (the real test for claude-mem):

- **G-A**: No semantic search across session history. "Why did we pick Path C JWT?" requires `grep -r "Path C"` across `reports/`, `docs/`, `active/`.
- **G-B**: No auto-capture if a session ends abruptly (crash, context overflow before a handoff is written).
- **G-C**: Hook logs store tool *inputs* only — no outcome/rationale, no full responses.

---

## Assessment: three tests

### Test 1 — Does `claude-mem` fill the three gaps?

| Gap | Would claude-mem fix? | How |
|-----|----------------------|-----|
| G-A semantic search | ✅ Yes, well | Chroma vector search + FTS5 + MCP `search`/`timeline`/`get_observations` tools |
| G-B abrupt session end | ✅ Partial | `PostToolUse` captures observations mid-session, so even a crash preserves most of the session log |
| G-C rationale/response capture | ✅ Yes | Observations are AI-compressed semantic summaries of what Claude did and why |

Raw capability is strong. **On feature fit alone, claude-mem looks attractive.**

### Test 2 — Does it conflict with infrastructure already in place?

| Existing | claude-mem interaction | Severity |
|----------|------------------------|----------|
| Custom `hooks.py` on 27 events (PreToolUse, PostToolUse, SessionStart, SessionEnd, etc.) | Registers 5 parallel hooks. Claude Code supports multiple hooks per event, but `PostToolUse` will now fire both `hooks.py` (sound + jsonl log) and claude-mem's AI-summarization call. The AI call is synchronous with a model round-trip — **this can meaningfully slow every tool call**. | Medium |
| Handoff narrative discipline (docs/SingleBrain_Handoff_*.md) | Auto-injected context on SessionStart would compete with the explicit "read this FIRST" handoff contract. Risk of Claude reading injected observations instead of the authoritative handoff, or mixing stale observations with current plan. | Medium |
| Per-agent `memory: project` scope (`.claude/agent-memory/<agent>/MEMORY.md`) | claude-mem observations live at `~/.claude-mem/*.sqlite`, which is user-global, not repo-scoped. Different scope, no direct collision, but two parallel memory systems diverge over time. | Low |
| Self-evolving skill pattern (presentation-curator updates its own skills; `claude-md-management:revise-claude-md`) | The existing model is "extract *reviewed* learnings into scoped artifacts." claude-mem's model is "auto-capture everything, rely on vector search later." These are philosophically opposite. | Low (philosophical) |
| `superpowers:finishing-a-development-branch` skill | Already covers structured session closure. claude-mem's `SessionEnd` observations may duplicate. | Low |
| n8n credentials (DWD service account PEMs in `$vars.SA_PEM_B64_1/2/3`) | If Claude ever echoes a credential during a session (even briefly in error output), claude-mem's `PostToolUse` would capture it into user-global SQLite. `<private>` tag requires discipline, not enforcement. | **High for regulated work** |

### Test 3 — Does it fit Single Brain's data-governance model?

This is where the assessment turns decisive. The Single Brain plan ([reports/scalable-herding-treehouse.md](scalable-herding-treehouse.md)) has explicit constraints that auto-capture fights against:

| Constraint | Source | How claude-mem violates / strains it |
|-----------|--------|---------------------------------------|
| **N6** — Privilege carve-outs: `legal@` / `hr@` 1-on-1 transcripts MUST be excluded from ingestion (attorney-client privilege waiver risk; HR discovery exposure) | Plan line 55 | If a session examines a privileged meeting (debugging WF-11's `sb_recording_exempt` filter, for instance), observations will capture the fact of the meeting + any quoted content into `~/.claude-mem/`. The legal exemption that WF-11 honors in Pinecone is bypassed by claude-mem at the dev-tool layer. |
| **N7** — External-attendee consent framework (CalECPA/BIPA/GDPR disclosure + DSAR intake) | Plan line 56 | claude-mem creates a second data store with *no* DSAR machinery. If `participant_emails[]` appear in observations (they will — these are plan-line items regularly discussed), there's no `$in`-filter equivalent to purge them on DSAR request. |
| **N9** — Query audit log routed to BigQuery with 90d TTL + column-level access | Plan line 58 | claude-mem creates a third audit surface (SQLite at `~/.claude-mem/`) with no TTL, no access controls, and no column-level restrictions — subject to GDPR Art. 30 the moment it records PII. |
| **PM-only promotion SOP** — Pinecone writes to `caio-pending-review` require explicit PM approval via WF-11b-Commands; WF-11b-Sweep was deleted as an SOP violation | Plan M6, handoff "DELETED" table | A developer session exploring quarantined content would have that content captured in observations. Auto-capture weakens the "quarantine" guarantee because a parallel store exists outside the SOP chain. |
| **Privacy-Compliance-Checker agent** — already configured to fire on WF-11/12/13 changes per [.claude/agents/privacy-compliance-checker.md](../.claude/agents/privacy-compliance-checker.md) | Agent file | The existing compliance-check model is *pre-commit review of code changes*. claude-mem operates *during* the session, on tool outputs. The existing check doesn't see it. |
| **AGPL-3.0 (flag-level per user scoping)** | claude-mem LICENSE | Plugin-as-tool usage does not infect Single Brain code. However, claude-mem being AGPL + running as a networked worker service (port 37777) means any modification-and-deployment obligation must be respected. Low risk as long as we don't fork/patch/redistribute. |

**Data governance verdict**: claude-mem's auto-capture model is architecturally at odds with Single Brain's "capture is a privilege, not a default" compliance posture. The `<private>` tag mitigates but doesn't solve — it requires developers to remember to tag every sensitive discussion, and silently fails when forgotten.

---

## Recommendation

**Do not install `claude-mem` for Single Brain development sessions.**

The gap-filling feature wins in Test 1 are real, but they're outweighed by Test 3's data-governance misalignment. Installing would create a **fourth audit surface** (git log, hooks-log.jsonl, BigQuery query_audit, and now claude-mem SQLite) with the weakest access controls and the most indiscriminate capture semantics — in a repo whose plan explicitly routes every other data path through PM approval, BigQuery TTL, and privilege carve-outs.

Instead, close the three real gaps (G-A semantic search, G-B abrupt-end capture, G-C rationale capture) with targeted additions that reuse infra already paid for in this repo:

### Targeted alternative — four small changes, all in-repo

| # | Change | Fills gap | Uses existing |
|---|--------|-----------|---------------|
| 1 | Enrich [.claude/hooks/scripts/hooks.py](../.claude/hooks/scripts/hooks.py) to also record the `tool_response` (truncated to N KB) on `PostToolUse`, not just `tool_input`. Add to `hooks-log.jsonl`. Gate behind `hooks-config.local.json` flag so local dev can enable without forcing team-wide. | G-C | Existing hook script + config split (project `hooks-config.json` vs personal `hooks-config.local.json`) |
| 2 | Add a `session-retrospective` skill that reads `git log --name-status` for the current session's commit window + relevant `hooks-log.jsonl` slice + any newly-created `active/**` files, and drafts a `docs/SingleBrain_Handoff_YYYY-MM-DD.md` template for the developer to review/edit before committing. Invoked manually via `/session-retrospective` or auto-triggered via `SessionEnd` hook. | G-B | CLAUDE.md already mandates per-file commits as session log; skill pattern already proven (weather-fetcher, revise-claude-md) |
| 3 | Add a `decision-log` skill that appends to a new `reports/decisions.md` append-only ledger whenever a Plan-mode ExitPlanMode fires or a chatroom/consensus concludes. Entry format: `{date, decision_id, question, outcome, rationale, links to plan+chatroom files}`. | G-A (structured) | Existing chatroom + consensus agents already produce decisions; just need a consolidation sink |
| 4 | Stand up a BigQuery `decision_search` table (same GCP project as `query_audit`) and load `reports/decisions.md` entries into it via n8n. Query with standard BQ SQL. Reuses the 90d TTL + column-level access controls from N9. | G-A (semantic) | Existing BigQuery 3-table setup ([docs/SingleBrain_BigQuery_Schema_Step17.md](../docs/SingleBrain_BigQuery_Schema_Step17.md)); joshdelos@ already owns BQ; DWD scope already has `bigquery.insertdata` |

Total cost: ~2 skill files + 1 hooks.py enrichment + 1 BQ table + 1 small n8n workflow. All inside the Single Brain repo's existing compliance perimeter. All DSAR-queryable via `participant_emails[]`-style SQL. All under team-shared git review.

### If you still want to pilot claude-mem somewhere

It's a legitimately well-built tool; the issue is fit, not quality. If a pilot is desired:

- **Install on a non-Single-Brain machine or separate Windows user account.** Never on a machine that holds DWD PEMs, Pinecone API keys, or GHL credentials.
- **Use it for `claude-code-best-practice` showcase work only** (README, tips/, orchestration-workflow/, public skills). No `docs/SingleBrain_*`, no `reports/*`, no `active/*`, no WF-* node edits via `n8n-direct` MCP.
- **Do not install the plugin in this repo's `.claude-plugin/` or via `/plugin install` while the Single Brain branch is active.** If piloted, do so on a checkout of this repo where `docs/`, `reports/`, `active/`, `config/`, `.mcp.json`, and the n8n MCP are deleted or disabled.
- Revisit after 30 days: does semantic search across session history pay for the operational load (Bun + uv + worker on port 37777)?

---

## Critical files referenced

If the targeted alternative (Changes 1–4 above) is approved, these are the files that would be modified or created:

- [.claude/hooks/scripts/hooks.py](../.claude/hooks/scripts/hooks.py) — enrich `PostToolUse` branch to log truncated `tool_response`
- [.claude/hooks/config/hooks-config.json](../.claude/hooks/config/hooks-config.json) — add `logToolResponses` flag (default `false`)
- `.claude/skills/session-retrospective/SKILL.md` — NEW
- `.claude/skills/decision-log/SKILL.md` — NEW
- `reports/decisions.md` — NEW append-only ledger
- [docs/SingleBrain_BigQuery_Schema_Step17.md](../docs/SingleBrain_BigQuery_Schema_Step17.md) — add `decision_search` table spec
- New n8n workflow WF-15 (Decision Log Sync) — small (3–4 nodes): File read → transform → BQ insert
- [CLAUDE.md](../CLAUDE.md) — add one-paragraph section linking the three skills + decision ledger

No changes to WF-11, WF-11b-*, WF-12, WF-07 production workflows. No changes to Pinecone namespaces. No changes to DWD scope (already includes `bigquery.insertdata`).

---

## Verification

If the recommendation (**don't adopt claude-mem**) is approved with no further action: nothing to verify; status quo remains.

If the targeted alternative is approved, verify end-to-end:

1. **Hook enrichment** — run any tool (e.g., Read), inspect `.claude/hooks/logs/hooks-log.jsonl` to confirm the new `tool_response_preview` field appears when `logToolResponses: true` in the local config, absent when `false`. Confirm truncation to N KB.
2. **Session retrospective skill** — end a session with 5+ commits, invoke `/session-retrospective`, confirm it drafts a handoff template that names every file touched, every agent invoked, and every plan file read. Confirm it does *not* auto-commit; developer must review.
3. **Decision log skill** — exit plan mode on a trivial plan, confirm `reports/decisions.md` gains one entry with `decision_id`, `question`, `outcome`, `rationale`, link to plan file. Confirm chatroom conclusion also fires the skill.
4. **BQ sync** — run WF-15 manually via n8n MCP, confirm `decision_search` table receives the row with correct schema and TTL set to 90d. Confirm column-level access: `joshdelos@` can read `rationale`, a test DWD user cannot.
5. **DSAR test** — insert a test entry containing a fake `participant_emails` array `["test-dsar@example.com"]`, run the DSAR purge query (same pattern as Pinecone `$in` filter), confirm row is removed from `decision_search`.
6. **Handoff-chain integrity** — resume a fresh session with no auto-injected context (current state), confirm reading `docs/SingleBrain_Handoff_*.md` + `reports/*.md` still produces a complete picture without needing `mem-search`. (This validates that the existing system carries sufficient context; if #6 fails, the recommendation itself is wrong and we should reconsider claude-mem.)

If #6 surfaces repeated cases where a developer has to grep across many files to find a decision, that's evidence the semantic-search gap is larger than estimated and Change 4 (BQ decision_search) needs prioritization — or, at the margin, a scoped claude-mem pilot becomes the cheaper solution after all. That reopens this assessment cleanly.

---

## Summary one-liner

**`claude-mem` is a well-built tool solving a real problem (semantic search + auto-capture across Claude Code sessions), but its "capture everything by default into a user-global SQLite" model is architecturally wrong for a workspace whose plan treats data capture as a gated, PM-approved, DSAR-deletable act. Close the three real gaps with four small in-repo additions that reuse existing BigQuery + hook + skill infrastructure instead.**
