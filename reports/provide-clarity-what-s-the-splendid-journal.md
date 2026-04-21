# Plan: CLAUDE.md Patches — Update 2 (trim inline frontmatter) + Update 3 (fix chrome-agent path)

**Date**: 2026-04-21
**Supersedes**: Prior Single Brain operational plan content (now archived in `docs/SingleBrain_Handoff_2026_04_21.md` and `docs/SingleBrain_SOP_Deviations.md`; live Phase B monitoring context lives in those docs + the scheduled wake-up at 09:34Z).
**Task type**: Surgical documentation patch (read-only for production systems).
**Plan mode**: Active. This plan authorizes the two patches below.

---

## Context

The `/claude-md-improver` audit graded `./CLAUDE.md` at 82/100 (B) and the 5 chrome-agent worker CLAUDE.md files at 55/100 (C) with a CRITICAL stale-path issue. The user approved **Update 2** (trim 25-30 lines of inline frontmatter reference and replace with pointers to `best-practice/` docs) and **Update 3** (fix the hardcoded macOS chat-file path that's broken on this Windows environment).

**Preconditions verified via Explore agent (read-only):**
- `best-practice/claude-subagents.md` exists with all 16 frontmatter fields documented (including `initialPrompt` which CLAUDE.md's inline list is missing)
- `best-practice/claude-skills.md` exists with all 13 frontmatter fields documented (including `paths` and `shell` which CLAUDE.md's inline list is missing)
- `e:\The Single Brain\.claude\skills\Multi-Chrome Agent Workspace\chat.md` is the actual chat-file location
- Orchestrator does NOT inject the chat path — it's hardcoded in each agent template
- Patch scope for Update 3: 5 files (`chrome-agent-1` through `chrome-agent-5`), each with the same stale absolute macOS path on line 7

**Why these specific patches:** trimming inline frontmatter reduces drift risk (any new field must be updated in two places today); fixing the stale path unblocks chrome-agent workers on Windows.

---

## Files to modify

| # | File | Change | Lines affected |
|---|------|--------|----------------|
| 1 | `e:\The Single Brain\CLAUDE.md` | Update 2: replace lines 20-31 (Skill Definition Structure) with a 2-line pointer | ~10 lines removed |
| 2 | `e:\The Single Brain\CLAUDE.md` | Update 2: replace lines 57-73 (Subagent Definition Structure) with a 2-line pointer | ~15 lines removed |
| 3-7 | `e:\The Single Brain\.claude\skills\Multi-Chrome Agent Workspace\chrome-agent-[1-5]\CLAUDE.md` | Update 3: line 7 — replace macOS absolute path with workspace-relative path | 1 line per file × 5 files |

**Total**: 7 files, ~25-30 lines net reduction in CLAUDE.md, 5 one-line path fixes.

**NOT touched**:
- `.worktrees/implement-business-plus-6-12/CLAUDE.md` — worktree snapshot; will sync via branch merge
- Hook/subagent/skill implementations — this is a docs patch only
- `n8n MCP Gotchas`, `Git Commit Rules`, `Single Brain Operations`, `Coding Behavior` sections of root CLAUDE.md — all high-signal and current

---

## Concrete diffs

### Patch 1 — Root CLAUDE.md § Skill Definition Structure (replaces lines 20-31)

```diff
-### Skill Definition Structure
-Skills in `.claude/skills/<name>/SKILL.md` use YAML frontmatter:
-- `name`: Display name and `/slash-command` (defaults to directory name)
-- `description`: When to invoke (recommended for auto-discovery)
-- `argument-hint`: Autocomplete hint (e.g., `[issue-number]`)
-- `disable-model-invocation`: Set `true` to prevent automatic invocation
-- `user-invocable`: Set `false` to hide from `/` menu (background knowledge only)
-- `allowed-tools`: Tools allowed without permission prompts when skill is active
-- `model`: Model to use when skill is active
-- `context`: Set to `fork` to run in isolated subagent context
-- `agent`: Subagent type for `context: fork` (default: `general-purpose`)
-- `hooks`: Lifecycle hooks scoped to this skill
+### Skill Definition Structure
+Skills live in `.claude/skills/<name>/SKILL.md` with YAML frontmatter. For the full field reference (`name`, `description`, `argument-hint`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `model`, `effort`, `context`, `agent`, `hooks`, `paths`, `shell`), see `best-practice/claude-skills.md`. Live examples live in `.claude/skills/`.
```

### Patch 2 — Root CLAUDE.md § Subagent Definition Structure (replaces lines 57-73)

```diff
-### Subagent Definition Structure
-Subagents in `.claude/agents/*.md` use YAML frontmatter:
-- `name`: Subagent identifier
-- `description`: When to invoke (use "PROACTIVELY" for auto-invocation)
-- `tools`: Comma-separated allowlist of tools (inherits all if omitted). Supports `Agent(agent_type)` syntax
-- `disallowedTools`: Tools to deny, removed from inherited or specified list
-- `model`: Model alias: `haiku`, `sonnet`, `opus`, or `inherit` (default: `inherit`)
-- `permissionMode`: Permission mode (e.g., `"acceptEdits"`, `"plan"`, `"bypassPermissions"`)
-- `maxTurns`: Maximum agentic turns before the subagent stops
-- `skills`: List of skill names to preload into agent context
-- `mcpServers`: MCP servers for this subagent (server names or inline configs)
-- `hooks`: Lifecycle hooks scoped to this subagent (all hook events are supported; `PreToolUse`, `PostToolUse`, and `Stop` are the most common)
-- `memory`: Persistent memory scope — `user`, `project`, or `local` (see `reports/claude-agent-memory.md`)
-- `background`: Set to `true` to always run as a background task
-- `effort`: Effort level override: `low`, `medium`, `high`, `max` (default: inherits from session)
-- `isolation`: Set to `"worktree"` to run in a temporary git worktree
-- `color`: CLI output color for visual distinction
+### Subagent Definition Structure
+Subagents live in `.claude/agents/*.md` with YAML frontmatter. For the full field reference (`name`, `description`, `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `background`, `effort`, `isolation`, `initialPrompt`, `color`), see `best-practice/claude-subagents.md`. Live examples live in `.claude/agents/`.
```

### Patch 3-7 — chrome-agent-[1-5]/CLAUDE.md line 7

```diff
-1. Read the chat file at `/Users/nicksaraev/Business/active/multi-chrome-agent/chat.md` to get your task assignment
+1. Read the chat file at `.claude/skills/Multi-Chrome Agent Workspace/chat.md` (relative to repo root — `e:\The Single Brain\` on this environment) to get your task assignment
```

Applied identically to all 5 files: `chrome-agent-1/CLAUDE.md`, `chrome-agent-2/CLAUDE.md`, `chrome-agent-3/CLAUDE.md`, `chrome-agent-4/CLAUDE.md`, `chrome-agent-5/CLAUDE.md`.

**Path choice rationale:** relative path (`.claude/skills/Multi-Chrome Agent Workspace/chat.md`) is the most portable option — Claude Code sets CWD to the project root when spawning agents, so a relative path resolves correctly on any machine. Including the absolute path hint in a parenthetical documents the current environment without hard-coding it.

---

## Execution sequence (read-only until plan exits)

1. **Exit plan mode** (via ExitPlanMode with the summary below)
2. **Apply Patch 1 + Patch 2** to root CLAUDE.md via a single Edit call per patch (2 edits total)
3. **Apply Patch 3-7** to the 5 chrome-agent files — these use identical old_string/new_string so each file is one Edit call (5 edits)
4. **Verify** by re-reading the first ~35 lines of root CLAUDE.md (confirms Patch 1 took), then line 7 of chrome-agent-1 (confirms Patch 3 took; the other 4 follow the same template and need only spot-check)
5. **Report**: 7 diffs applied, net ~25 lines removed from root CLAUDE.md, 5 chrome-agent worker files unblocked on Windows

Target time: 5 minutes. No n8n touches, no git commits (per CLAUDE.md Git Commit Rules, separate commits per file is the convention — but no commits are part of this plan; user can commit after review).

---

## Verification (how we'll know the patch worked)

| # | Check | Pass criteria |
|---|-------|---------------|
| V1 | Root CLAUDE.md line count | Reduced from 156 → ~131 lines |
| V2 | Root CLAUDE.md § Skill Definition Structure | Contains single-line pointer to `best-practice/claude-skills.md`; no inline field list |
| V3 | Root CLAUDE.md § Subagent Definition Structure | Contains single-line pointer to `best-practice/claude-subagents.md`; no inline field list |
| V4 | `best-practice/claude-skills.md` | Unchanged (was already authoritative) |
| V5 | `best-practice/claude-subagents.md` | Unchanged (was already authoritative) |
| V6 | chrome-agent-[1-5]/CLAUDE.md line 7 | All 5 reference `.claude/skills/Multi-Chrome Agent Workspace/chat.md` — no remaining `/Users/nicksaraev/` strings |
| V7 | Grep for `/Users/nicksaraev/` across repo | Zero matches (or document any intentional historical references) |

V7 is the belt-and-suspenders check that the macOS path is fully purged from active worker templates.

---

## Non-goals (explicitly out of scope)

- No edits to `n8n MCP Gotchas`, `Single Brain Operations`, `Coding Behavior`, `Git Commit Rules` sections — they're high-signal
- No addition of auto-memory reference or active-session-skills section — that was proposed Update 1 in the audit, deferred per user's explicit selection of "Update 2 + Update 3" only
- No worktree CLAUDE.md edits — will sync via branch merge
- No commits — separate-commits-per-file policy is the convention but commit timing is user's call
