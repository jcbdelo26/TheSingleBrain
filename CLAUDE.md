# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is a best practices repository for Claude Code configuration, demonstrating patterns for skills, subagents, hooks, and commands. It serves as a reference implementation rather than an application codebase.

## Key Components

### Weather System (Example Workflow)
A demonstration of two distinct skill patterns via the **Command → Agent → Skill** architecture:
- `/weather-orchestrator` command (`.claude/commands/weather-orchestrator.md`): Entry point — asks user for C/F, invokes agent, then invokes SVG skill
- `weather-agent` agent (`.claude/agents/weather-agent.md`): Fetches temperature using its preloaded `weather-fetcher` skill (agent skill pattern)
- `weather-fetcher` skill (`.claude/skills/weather-fetcher/SKILL.md`): Preloaded into agent — instructions for fetching temperature from Open-Meteo
- `weather-svg-creator` skill (`.claude/skills/weather-svg-creator/SKILL.md`): Skill — creates SVG weather card, writes `orchestration-workflow/weather.svg` and `orchestration-workflow/output.md`

Two skill patterns: agent skills (preloaded via `skills:` field) vs skills (invoked via `Skill` tool). See `orchestration-workflow/orchestration-workflow.md` for the complete flow diagram.

### Skill Definition Structure
Skills in `.claude/skills/<name>/SKILL.md` use YAML frontmatter:
- `name`: Display name and `/slash-command` (defaults to directory name)
- `description`: When to invoke (recommended for auto-discovery)
- `argument-hint`: Autocomplete hint (e.g., `[issue-number]`)
- `disable-model-invocation`: Set `true` to prevent automatic invocation
- `user-invocable`: Set `false` to hide from `/` menu (background knowledge only)
- `allowed-tools`: Tools allowed without permission prompts when skill is active
- `model`: Model to use when skill is active
- `context`: Set to `fork` to run in isolated subagent context
- `agent`: Subagent type for `context: fork` (default: `general-purpose`)
- `hooks`: Lifecycle hooks scoped to this skill

### Presentation System
See `.claude/rules/presentation.md` — all presentation work is delegated to the `presentation-curator` agent.

### Hooks System
Cross-platform sound notification system in `.claude/hooks/`:
- `scripts/hooks.py`: Main handler for Claude Code hook events
- `config/hooks-config.json`: Shared team configuration
- `config/hooks-config.local.json`: Personal overrides (git-ignored)
- `sounds/`: Audio files organized by hook event (generated via ElevenLabs TTS)

Hook events configured in `.claude/settings.json`: PreToolUse, PostToolUse, UserPromptSubmit, Notification, Stop, SubagentStart, SubagentStop, PreCompact, SessionStart, SessionEnd, Setup, PermissionRequest, TeammateIdle, TaskCompleted, ConfigChange.

Special handling: git commits trigger `pretooluse-git-committing` sound.

## Critical Patterns

### Subagent Orchestration
Subagents **cannot** invoke other subagents via bash commands. Use the Agent tool (renamed from Task in v2.1.63; `Task(...)` still works as an alias):
```
Agent(subagent_type="agent-name", description="...", prompt="...", model="haiku")
```

Be explicit about tool usage in subagent definitions. Avoid vague terms like "launch" that could be misinterpreted as bash commands.

### Subagent Definition Structure
Subagents in `.claude/agents/*.md` use YAML frontmatter:
- `name`: Subagent identifier
- `description`: When to invoke (use "PROACTIVELY" for auto-invocation)
- `tools`: Comma-separated allowlist of tools (inherits all if omitted). Supports `Agent(agent_type)` syntax
- `disallowedTools`: Tools to deny, removed from inherited or specified list
- `model`: Model alias: `haiku`, `sonnet`, `opus`, or `inherit` (default: `inherit`)
- `permissionMode`: Permission mode (e.g., `"acceptEdits"`, `"plan"`, `"bypassPermissions"`)
- `maxTurns`: Maximum agentic turns before the subagent stops
- `skills`: List of skill names to preload into agent context
- `mcpServers`: MCP servers for this subagent (server names or inline configs)
- `hooks`: Lifecycle hooks scoped to this subagent (all hook events are supported; `PreToolUse`, `PostToolUse`, and `Stop` are the most common)
- `memory`: Persistent memory scope — `user`, `project`, or `local` (see `reports/claude-agent-memory.md`)
- `background`: Set to `true` to always run as a background task
- `effort`: Effort level override: `low`, `medium`, `high`, `max` (default: inherits from session)
- `isolation`: Set to `"worktree"` to run in a temporary git worktree
- `color`: CLI output color for visual distinction

### Configuration Hierarchy
1. **Managed** (`managed-settings.json` / MDM plist / Registry): Organization-enforced, cannot be overridden
2. Command line arguments: Single-session overrides
3. `.claude/settings.local.json`: Personal project settings (git-ignored)
4. `.claude/settings.json`: Team-shared settings
5. `~/.claude/settings.json`: Global personal defaults
6. `hooks-config.local.json` overrides `hooks-config.json`

### Disable Hooks
Set `"disableAllHooks": true` in `.claude/settings.local.json`, or disable individual hooks in `hooks-config.json`.

## Answering Best Practice Questions

When the user asks a Claude Code best practice question, **always search this repo first** (`best-practice/`, `reports/`, `tips/`, `implementation/`, and `README.md`) before relying on training knowledge or external sources. This repo is the authoritative source — only fall back to external docs or web search if the answer is not found here.

## Workflow Best Practices

From experience with this repository:

- Keep CLAUDE.md under 200 lines per file for reliable adherence
- Use commands for workflows instead of standalone agents
- Create feature-specific subagents with skills (progressive disclosure) rather than general-purpose agents
- Perform manual `/compact` at ~50% context usage
- Start with plan mode for complex tasks
- Use human-gated task list workflow for multi-step tasks
- Break subtasks small enough to complete in under 50% context

## Coding Behavior (Karpathy Principles)

- **Think before coding** — surface assumptions, ask when unclear, present options when multiple valid approaches exist
- **Simplicity first** — minimum code that solves the stated problem; no speculative features, no single-use abstractions, no impossible-scenario error handling
- **Surgical changes** — touch only what the task requires; match surrounding style; don't clean up or refactor outside your change scope
- **Goal-driven execution** — define what "done" looks like before starting; verify against those criteria before claiming completion

### Debugging Tips

- Use `/doctor` for diagnostics
- Run long-running terminal commands as background tasks for better log visibility
- Use browser automation MCPs (Claude in Chrome, Playwright, Chrome DevTools) for Claude to inspect console logs
- Provide screenshots when reporting visual issues

## n8n MCP Gotchas

From experience modifying live n8n workflows via the n8n-direct MCP:

- **`executeWorkflow` v1.2 API creation bug**: creating via MCP auto-injects `workflowInputs: {value: null}` which silently breaks workflow lookup. Match the proven WF-11b-Commands pattern: typeVersion 1.2, plain string `workflowId`, no `workflowInputs` field.
- **`addNode` requires connections**: n8n validation rejects disconnected nodes. Always combine `addNode` + `addConnection` in a single atomic `update_partial_workflow` call.
- **Subworkflow return value = last terminal node's output**: adding nodes after a terminal node changes what the caller receives. Use a passthrough Code node (`return [{ json: $('Original Terminal').item.json }]`) to preserve the caller contract.
- **BigQuery streaming insert ignores column `DEFAULT` values**: `tabledata.insertAll` does NOT apply `DEFAULT CURRENT_TIMESTAMP()`. Every NOT NULL field must be explicit in the row payload.
- **BigQuery sandbox tier blocks streaming entirely**: always verify the GCP project has billing linked (standard tier) before building streaming-insert integrations. The 403 PERMISSION_DENIED is billing, not IAM.
- **Schema changes via `tables.patch`**: when `bq` CLI is broken or gcloud auth is stuck, the SA's `BigQuery Data Editor` role supports `tables.patch` (GET schema → append field → PATCH). No `bigquery.jobs.create` permission needed.
- **gcloud Workspace reauth**: non-interactive shells can't handle Workspace session-reauth prompts. Bypass: use SA JWT via n8n helper workflow for any GCP operation.

## Git Commit Rules

When committing changes, **create separate commits per file**. Do NOT bundle multiple file changes into a single commit. Each file gets its own commit with a descriptive message specific to that file's changes.

For example, if `README.md`, `best-practice/claude-subagents.md`, and a skill file all changed:
- Commit 1: `git add README.md` → commit with README-specific message
- Commit 2: `git add best-practice/claude-subagents.md` → commit with subagents-doc-specific message
- Commit 3: `git add .claude/skills/weather-fetcher/SKILL.md` → commit with skill-specific message

This makes the git history cleaner and easier to review, revert, or cherry-pick individual changes.

## Documentation

See `.claude/rules/markdown-docs.md` for documentation standards. Key docs:
- `best-practice/claude-subagents.md`: Subagent frontmatter, hooks, and repository agents
- `best-practice/claude-commands.md`: Slash command patterns and built-in command reference
- `orchestration-workflow/orchestration-workflow.md`: Weather system flow diagram

## Single Brain Operations

Active project-specific context for WF-11 / BigQuery audit trail development:

- **Handoff chain**: always read the LATEST `docs/SingleBrain_Handoff_YYYY_MM_DD.md` first (supersedes prior handoffs). Plans live in `reports/` with random-word filenames (e.g., `indexed-spinning-steele.md`).
- **SOP Deviations register**: `docs/SingleBrain_SOP_Deviations.md` — any deliberate SOP override must be logged here with who/when/why/compensating-controls.
- **Verification discipline**: for production n8n modifications touching PII or compliance, run 3 rounds: R1 (subagent on code), R2 (Codex co-validate on plan), R3 (subagent on concrete modification pre-apply). Each catches different issue classes.
- **Phase splitting**: when verification reveals one feature needs existing-node edits but others don't, split scope. Ship the additive-only phase first; defer the invasive phase to a separate plan after the first proves stable.
- **Phase 1 live artifacts**: `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`), WF-11 (41 nodes), WF-11b-Promote (15 nodes). Schema: `conference_ledger` has `recording_file_id STRING NULLABLE` (D9). Token cache in subworkflow staticData (D8, 5-min expiry).
- **Phase 2 deferred**: `pending_classification` writes need `calendarEventId` propagation through Nodes 4/6/8/12 (4 existing-node edits). Separate plan.
