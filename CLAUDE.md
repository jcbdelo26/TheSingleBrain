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
Skills live in `.claude/skills/<name>/SKILL.md` with YAML frontmatter. For the full field reference (`name`, `description`, `argument-hint`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `model`, `effort`, `context`, `agent`, `hooks`, `paths`, `shell`), see `best-practice/claude-skills.md`. Live examples live in `.claude/skills/`.

### Presentation System
See `.claude/rules/presentation.md` — all presentation work is delegated to the `presentation-curator` agent.

### Hooks System
**Hooks deliberately not installed** pending Pre-build Gate pass — see [ADR-0008](docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md). The 27-event Python-soundboard template (`.claude/settings.json` + `.claude/hooks/`) was deleted 2026-05-26 after Windows-incompatibility incident. Workspace runs on `~/.claude/settings.json` user-level fallback. When a downstream consumer for `.claude/audit.jsonl` ships (e.g., `/sb-closeout` enrichment, an analyst skill, or a SOP-deviation incident demanding forensic record), the 1-hook MVP implementation spec is ready-to-execute at [`reports/plan-how-we-can-flickering-scone.md`](reports/plan-how-we-can-flickering-scone.md) §7. Tracked as Tracker row #27 — `hook-reenablement-deferred-pre-build-gate-fail` (next review 2026-08-27 or sooner on unblock-gate trigger).

## Critical Patterns

### Subagent Orchestration
Subagents **cannot** invoke other subagents via bash commands. Use the Agent tool (renamed from Task in v2.1.63; `Task(...)` still works as an alias):
```
Agent(subagent_type="agent-name", description="...", prompt="...", model="haiku")
```

Be explicit about tool usage in subagent definitions. Avoid vague terms like "launch" that could be misinterpreted as bash commands.

### Subagent Definition Structure
Subagents live in `.claude/agents/*.md` with YAML frontmatter. For the full field reference (`name`, `description`, `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `background`, `effort`, `isolation`, `initialPrompt`, `color`), see `best-practice/claude-subagents.md`. Live examples live in `.claude/agents/`.

### Configuration Hierarchy
1. **Managed** (`managed-settings.json` / MDM plist / Registry): Organization-enforced, cannot be overridden
2. Command line arguments: Single-session overrides
3. `.claude/settings.local.json`: Personal project settings (git-ignored)
4. `.claude/settings.json`: Team-shared settings
5. `~/.claude/settings.json`: Global personal defaults
6. `hooks-config.local.json` overrides `hooks-config.json`

### Disable Hooks
No project-level hooks are installed on The Single Brain — see § Hooks System above + [ADR-0008](docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md). User-level hooks from `~/.claude/settings.json` (if any) can be disabled by setting `"disableAllHooks": true` in `.claude/settings.local.json`. The `hooks-config.json` mechanism referenced in prior versions of this section belonged to the deleted soundboard template and no longer applies.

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
- **BigQuery `ALTER TABLE ADD COLUMN` rejects `DEFAULT` clause**: `ALTER TABLE ... ADD COLUMN col TIMESTAMP DEFAULT NULL` returns HTTP 400. BQ DDL does not support `DEFAULT` expressions in `ADD COLUMN` statements. Fix: omit `DEFAULT NULL` entirely — nullable columns implicitly default to NULL. Empirically confirmed 2026-05-24 during G-B Layer-2 v1 apply (step7 remediation via `dbcEuCrAbDRU2LqN`).
- **gcloud Workspace reauth**: non-interactive shells can't handle Workspace session-reauth prompts. Bypass: use SA JWT via n8n helper workflow for any GCP operation.
- **n8n HTTP Request v4.4 JSON body serialization**: `body: {...}` shorthand with `contentType: "json"` does NOT send as JSON — n8n serializes form-encoded instead, and Drive/OpenAI/GHL see empty fields. Required pattern: `specifyBody: "json"` + `jsonBody: "={\"key\":\"value\"}"` (expression-wrapped stringified JSON). Symptom: "field X is required" from APIs even when X is clearly in the body.
- **Drive API `transferOwnership` param rules**: (a) valid ONLY on `files.update` + `permissions.create`; silently ignored on `files.copy`. (b) on ownership transfers, `sendNotificationEmail=false` is FORBIDDEN — Drive returns 403 requiring notification to new owner. Accept default (true) or omit.
- **Credential data is redacted on `n8n_manage_credentials get`**: returns metadata only; actual `data` field (SA keys, OAuth tokens, impersonation targets) is never exposed via API. To discover impersonation/scope config, read the consumer node's jsCode (e.g., Node 2's JWT builder reveals SA email + `scope` claim; Node 10's HTTP Request headers reveal auth pattern).
- **DWD granted-scope list is narrower than intuition suggests** (empirically verified 2026-04-23 Meet API probe): the SA JWT's `scope` claim must match the DWD-grant exactly — requesting a narrower variant returns 401 at token exchange before you ever see the target API. Canonical CAIO DWD grant list: `admin.directory.user.readonly`, `calendar`, `calendar.events`, `calendar.events.readonly`, `meetings.space.created`, `meetings.space.readonly`, `meetings.space.settings`, `cloud-platform`, `openid`, `userinfo.email`, `drive` (full). **NOT granted**: `drive.readonly`, `drive.file`, `documents.readonly`, `docs`, `bigquery.readonly` (for DWD — SA-IAM is different). For Docs/Sheets reads via DWD, use Drive API `files.get` via `drive` scope (equivalent), not Docs API direct. For BQ reads via SA (no impersonation), `bigquery.readonly` IS valid as an SA-IAM scope.
- **Meet API v2 entitlement is two-layer** (empirically verified 2026-04-23): `spaces.get` by meeting code is cross-tenant resolvable (anyone with the meeting code can fetch the Space resource + get its opaque space name). `conferenceRecords.list` is organizer/host-filtered per-record — non-organizer live attendees see 0 records even when they verifiably attended. Implication: attendee-initiated DWD probes cannot retrieve transcript/recording content for external-organized meetings. `transcripts.entries` is Meet-scoped (not Drive-backed) BUT reaching entries requires the upstream conferenceRecord which is organizer-gated, so the Meet-scoped bypass is moot for cross-tenant. `smartNotes` + `recordings` resolve to `documentId` / `fileId` that still route through Drive ACL. Dual probe (Drive-ACL + Meet API) both-RED is the empirical pattern for "structurally blocked" vs "unlucky fixture."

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

> **Charter pointer (Wave 1, W1.6 patch)**: `docs/SingleBrain_Substrate_Charter_v0.md` is the canonical substrate architecture document. Every Single Brain change should reference its matrix cell (`[F-Sub]` / `[F-Lens]` / `[I-Sub]` / `[I-Lens]` / `[A-Sub]` / `[A-Lens]` / `[CG-Sub]` / `[CG-Lens]`) per `docs/SingleBrain_Implementation_Plan.md` Appendix. The 13-section Charter is the organizing axis; this section is the operational handbook. For deferred decisions and unblock-triggers, see `docs/SingleBrain_DecisionActionTracker.md`. For drift alignment, see `reports/i-ll-be-attaching-you-sequential-meerkat.md` §11 (handoff drift) + §12 (action-item configuration) + §13 (Wave 1 execution).

Active project-specific context for WF-11 / BigQuery audit trail development:

- **Source-of-truth precedence**: when sources disagree, resolve in this order: (1) latest `docs/SingleBrain_Handoff_YYYY_MM_DD*.md` for current live-state narrative and next wake-up action, (2) `docs/SingleBrain_DecisionActionTracker.md` for deferred decisions / unblock gates / review enforcement, (3) `docs/adr/` for durable architectural decisions, (4) `reports/INDEX.md` for plan/report discovery and supersession, (5) `CLAUDE.md` + `CONTEXT.md` + Charter/Implementation Plan for operating rules, vocabulary, and long-lived framing. `/sb-context` condenses these sources; it is not itself a source of truth. Read-only/fail-closed helpers resolve these facts mechanically: `scripts/sb_sot_reader.py` (latest non-superseded handoff + local gate snapshot) and `scripts/sb_a4_gate_evaluator.py` (fail-closed A4/Hermes verdict); `scripts/sb_receipt_validator.py` normalizes receipt verdicts. See [ADR-0009](docs/adr/0009-control-plane-validator-suite-read-only-fail-closed.md) — these never return GREEN for missing/ambiguous evidence.
- **Handoff chain**: always read the LATEST `docs/SingleBrain_Handoff_YYYY_MM_DD*.md` first (supersedes prior handoffs). Plans live in `reports/` with random-word filenames (e.g., `indexed-spinning-steele.md`) — see [reports/INDEX.md](reports/INDEX.md) for the slug → purpose / type / status / supersession rosetta. `/sb-closeout` surfaces orphan + stale-row drift between disk and INDEX.
- **Fresh-session context**: invoke `/sb-context` (the hookless read-only startup-brief skill) at session start or after context loss to condense the latest handoff, EOW, Tracker, ADRs, SOP Deviations, reports/INDEX, MEMORY index, and git state. This replaces reliance on `claude-mem` startup injection for Single Brain continuity; do not enable plugin lifecycle hooks or a `Stop` hook to create context. The skill is dual-maintained: `.claude/skills/sb-context/SKILL.md` (Claude Code) mirrors `.agents/skills/sb-context/SKILL.md` (Codex) — keep both in sync, like the other `sb-*` skills.
- **Plan closeout**: when a `reports/` plan or development branch finishes, invoke `/sb-closeout` to sync sources of truth in one coordinated wave (handoff via `session-handoff`, EOW patch — full regen Friday-only, Implementation Plan drift surface, SOP Deviations scan, MEMORY index) and emit a next-best-action recommendation (1 primary + 2 alternatives via priority algorithm). Surfaces a per-file commit sequence; never auto-commits, never silently overwrites a stale Implementation Plan section.
- **SOP Deviations register**: `docs/SingleBrain_SOP_Deviations.md` — any deliberate SOP override must be logged here with who/when/why/compensating-controls.
- **Verification discipline**: for production n8n modifications, run 3 rounds minimum: R1 (subagent on code mechanics), R2 (Codex co-validate on plan / staff-engineer review), R3 (subagent on concrete MCP payload pre-apply — uses `validate_node` + `tools_documentation` to verify op-type strings, credential names, and node parameter shapes against live MCP schema). For PII/compliance workflows specifically, add R7 (`privacy-compliance-checker` agent) as a 4th round — catches CalECPA/BIPA/GDPR surface the other 3 miss (DSAR Drive paths, informed-notice wording, controller-scope). **R3's `validate_node` has a runtime-vs-static gap** (empirically validated 2026-04-30 Path D Stage 1a apply): it accepts mode-dependent runtime contract violations as static-valid. Specifically, n8n Code-node return shape is mode-dependent (`runOnceForAllItems` → `[{json:{...}}, ...]`; `runOnceForEachItem` → `{json:{...}}`), and validate_node won't catch a mismatch. **Always run a synthetic-test workflow fire (Step 6/7 of canonical apply procedure) as the runtime gate before declaring apply-ready** — it's the only reliable check for mode-dependent surfaces and credential/channel resolution.
- **Health-monitoring ground truth (post-Path-D Stage 1a, applied 2026-04-30 18:24Z)**: WF-08 (the legacy Health Monitor with the known enumeration bug) deactivated. `errorWorkflow` + Error Receiver workflow (`2cAM8nV2jR2krrMN`) is the canonical surface for uncaught workflow-level errors on WF-01. Coverage explicitly NARROW: errorWorkflow does NOT catch missed Schedule Trigger fires, self-handled `continueOnFail`/`onError=continueErrorOutput` suppressions, or staleness — those belong to the **Freshness Dashboard** workstream (deferred, separate plan). For diagnosing "is WF-X healthy?" post-Stage-1a: inspect last `n8n_executions` for that workflow ID + check Error Receiver inbox for entries naming that workflow. Do NOT infer health from WF-08 (deactivated). Stage 1b (WF-11 errorWorkflow) prerequisite is MET — Round 5 `matched_direct` CLOSED 2026-05-28 (WF-11 exec `71889`; commits `f2815c0`/`637ab9c`); Stage 1b build itself remains operator-gated (no longer Round-5-blocked). Stage 2 (WF-04, WF-05, WF-07, WF-12) remains a deferred follow-on. (Stage scheduling/calendar targets are stale; the latest handoff is authoritative for current sequencing.)
- **Diagnostic order for WF failures**: when a Slack alert or health-report suggests a node failure, inspect THAT node's last execution via `n8n_executions` FIRST before inferring causation from aggregate health metrics. Live per-node response body is authoritative; workflow-level health correlations are speculative. Saves 30+ minutes of wrong-direction investigation.
- **Phase splitting**: when verification reveals one feature needs existing-node edits but others don't, split scope. Ship the additive-only phase first; defer the invasive phase to a separate plan after the first proves stable.
- **Phase 1 live artifacts**: see latest `docs/SingleBrain_Handoff_YYYY_MM_DD.md` for current node counts, workflow IDs, and schema state (these mutate on every modification — handoff is the authoritative source, not CLAUDE.md).
- **Phase 2 deferred**: `pending_classification` writes need `calendarEventId` propagation through Nodes 4/6/8/12 (4 existing-node edits). Separate plan.

### Vocabulary

Project-specific terms with single canonical definitions. Future term-adds land here, not scattered through CLAUDE.md.

**Pre-build Gate** — A 3-question discipline that ANY proposed new artifact (skill / command / workflow / substrate table / Pinecone namespace / `reports/` plan slug / new mode-Interface on an existing skill) must pass before being scoped or built. The gate is the canonical source read at runtime by `/sb-closeout` Phase 3 Priority-0. Synthesized from `reports/concept-pack-dataeng-silver-platter.md` (concept #3, source `[00:38:46]-[00:39:52]`).

**The 3 questions** (verbatim — `sb-closeout` reads this block at runtime; do not paraphrase):

1. **Is this question worth answering more than once?** (Will the artifact be re-invoked / re-read / re-queried, or is it a one-shot deliverable?)
2. **Does the answer change as the business changes?** (Substrate-level concern that benefits from durable shape, or lens-level / season-of-the-year concern that should remain ad-hoc?)
3. **Will more than one person or agent want to ask it on a recurring basis?** (Is there ≥1 future caller other than the operator-of-the-moment?)

**Trigger** (per Fork 2 of grilling `reports/concept-map-dataeng-silver-platter.md`): Priority-0 fires when a Phase-3 candidate's summary line contains any verb in {`create`, `add new`, `build`, `implement`, `introduce`, `scaffold`, `ship`, `register`} OR when the candidate would create a new named primitive (skill / workflow / table / namespace / `reports/` slug / new mode-Interface on an existing skill) regardless of verb. Verbs {`fix`, `patch`, `update`, `rename`, `extend` *without new Interface*, `promote`, `verify`} pass through to Priorities 1–6.

**Outcome rules**:
- **All three YES** → pass through to existing Priorities 1–6 ranking. Build is architecturally justified.
- **Any NO** → defer. Write a row to `docs/SingleBrain_DecisionActionTracker.md` with `unblock_trigger` ∈ {`2nd_asker`, `business_change`, `manual_revisit_date`} and a `notes` field capturing the NO reason. `sb-closeout` Phase 3 grep's the Tracker on every future run for slug / conceptual-cluster matches; if a future candidate resembles a deferred one, surface as "is this the 2nd asker? Re-apply the 3 questions."
- **Any NO with load-bearing reasoning** (future explorers need to know *why*, not just *that* it was deferred) → ALSO write an ADR at `docs/adr/NNNN-pre-build-gate-rejection-<topic>.md`. Tracker row's `unblock_trigger` becomes `"see ADR-NNNN"`. Self-evident or ephemeral reasons stay Tracker-only.

**Pre-build Gate vs other disciplines** (do not conflate):
- *Karpathy principles* (above, "Coding Behavior") gate code-implementation level: "Do I write this function?"
- *Substrate-vs-Lens* (Charter §1) gates placement: "Where does this primitive live, substrate or lens?"
- *Pre-build Gate* gates existence: "Should this artifact be built at all?"
The three are orthogonal — applying all three at the right moments is the discipline.
