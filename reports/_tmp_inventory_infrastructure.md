# Infrastructure Inventory — Single Brain

_Generated: 2026-05-22 · bucket: infrastructure · scope: Claude Code platform plumbing_

_Note: this file was recovered from the dispatching agent's chat output after the sub-agent reported completion without invoking Write. Content below is the sub-agent's verbatim report; subject to verification during merge._

## 1. Core paths

| Path | Purpose | Status |
|------|---------|--------|
| `.claude/settings.json` | Master configuration (478 lines); 38 allow + 22 deny permissions; 24 hook events; MCP plugin config | Active, maintained |
| `.claude/settings.local.json` | Personal overrides (13 lines); n8n-direct permissions (create/update/delete); GEMINI_API_KEY hardcoded | Active, security flag for migration |
| `.claude/agents/` | 6 subagents: development-workflows-research, presentation-curator, time-agent, weather-agent, single-brain-plan-reviewer, privacy-compliance-checker | All active |
| `.claude/skills/*/SKILL.md` | 19 skills: 1 user-invocable (time-skill), 13 internal (sb-*, n8n-*, workflow-*, etc.), 5 unclassified | All active |
| `.claude/hooks/scripts/` | Event dispatcher system: hooks.py (18KB), config-guard.py (2.1KB), json-validator.py (1.9KB) | All active |
| `.claude/hooks/config/` | hooks-config.json (28 events, all enabled); hooks-config.local.json (git-ignored personal) | All active |
| `.claude/rules/` | 2 files: markdown-docs.md (doc standards), presentation.md (delegation rule) | All active |
| `CLAUDE.md` | 165 lines; 6 critical patterns + Karpathy principles + 13 n8n gotchas + Git commit rules + Single Brain vocabulary | Active, last update 2026-04-30 |
| `README.md` | 80+ lines; 13 CONCEPTS + 16 hot features + orchestration diagram | Active |
| `PLAN.md` | Bundle Specification v0 authoring brief + Josh Decision Box | Active, 5 review passes complete |
| `.gitignore` | 50+ lines; excludes plan/, .worktrees/, __pycache__, .env*, .mcp.json, settings.local.json, Claude Code logs | Active |

## 2. Configuration layer

### 2.1 .claude/settings.json + settings.local.json

- **Permissions**: All MCP tools allowed; Edit/Write allowed; deny list: rm, docker, gcloud, kill, npm/pip install, git reset --hard, git push --force, destructive bash ops
- **Hooks**: 24 event types (PreToolUse, PostToolUse, UserPromptSubmit, Notification, Stop, SubagentStart/Stop, PreCompact, SessionStart/End, Setup, PermissionRequest, TeammateIdle, TaskCompleted, ConfigChange)
- **Hook handlers**:
  - Default: `hooks.py` dispatcher (async, 5s timeout)
  - Edit/Write config files: `config-guard.py` gate (blocks unversioned `.env*` edits)
  - JSON upserts: `json-validator.py` PostToolUse validator
- **Environment**: `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=80`
- **Status line**: Custom `echo "shayan's best practice status line"`
- **MCP plugins**: Pinecone configured

**Hierarchy (runtime precedence)**:
1. Managed settings (MDM/Registry) — not present
2. Command-line args — not present
3. `.claude/settings.local.json` — personal n8n perms + GEMINI_API_KEY
4. `.claude/settings.json` — team master config
5. `~/.claude/settings.json` — global defaults (not inspected)

### 2.2 .claude/rules/

| File | Trigger glob | Enforcement |
|------|--------------|-------------|
| `markdown-docs.md` | `**/*.md` | Documentation standards (headings, links, structure) |
| `presentation.md` | `presentation/**` | All presentation work MUST route through `presentation-curator` agent |

## 3. Subagents (6 total)

| Agent | Model | Tools | Max Turns | Key Feature | Status |
|-------|-------|-------|-----------|------------|--------|
| development-workflows-research-agent | sonnet | Read/Glob/Grep | 30 | bypassPermissions, read-only research gate | Active |
| presentation-curator | sonnet | All tools | 3 | 3 preloaded presentation skills; self-evolves after execution | Active, delegation-only |
| time-agent | haiku | — | 3 | Displays current PKT time; minimal compute | Active |
| weather-agent | sonnet | — | — | Preloaded weather-fetcher skill (demo agent-skill pattern) | Active |
| single-brain-plan-reviewer | sonnet | Read/Glob/Grep + n8n-direct (get/validate) | 12 | Validates WF-11/12/13 against plan constraints M1-M6, N1-N10, G1-G3, D1-D2 | Active, production-gating |
| privacy-compliance-checker | sonnet | Read/Glob/Grep | 10 | Flags CalECPA/BIPA/GDPR risks; 8-point compliance checklist (P1-P8) | Active, pre-activation gate |

**Hooks**: All agents run PreToolUse + Stop hooks → `hooks.py` dispatcher (voice cues via voice-hook-agent).

## 4. Hooks (.claude/hooks/*)

**Event dispatch** (`hooks.py`):
- 24 event types mapped to Python handlers
- Async execution (5s timeout)
- Silent operation (`disableLogging: true` in config)
- Per-event enable/disable toggles in `hooks-config.json`

**Guard layers**:
- `config-guard.py`: Blocks unversioned edits to `.env`, `.env.*`, settings files
- `json-validator.py`: PostToolUse JSON structure validation

**Sounds** (ElevenLabs TTS):
- `sounds/` folder organized by event (not enumerated per file)
- Event-specific audio cues (e.g., pretooluse-git-committing for commits)

**Local overrides**:
- `hooks-config.local.json` (git-ignored) supersedes `hooks-config.json` per-event

## 5. Internal skills (13 non-user-invocable)

| Skill | Pattern | Purpose | Status |
|-------|---------|---------|--------|
| n8n-workflow-validator | Rigid | 11-constraint validator (C1-C11); preloaded into single-brain-plan-reviewer | Active, production-use |
| weather-fetcher | Agent skill | Fetches temperature from Open-Meteo; preloaded into weather-agent (demo) | Active |
| sb-assess | — | Single Brain best-action recommender; tactical decisions | Active, May 20 created |
| sb-clarity | — | Clarifies Single Brain architecture questions | Active |
| sb-closeout | Rigid | Phase 3 Priority-0 Pre-build Gate enforcement; 7-phase closeout | Active, May 19 shipped |
| sb-eow | — | End-of-week probe; broken 2026-05-12 → 2026-05-20 (stale node names); fixed via keen-plum amendments | Fixed (May 20) |
| sb-preflight-receipts | Rigid | Production pre-flight: live $vars, credential smoke, BQ tables.get, scratch insertAll, Pinecone ops, downstream dry-run | Active, lessons filed |
| session-handoff | — | Handoff doc mechanism for end-of-session capture | Active |
| wf-status-checker | — | Workflow health & execution status checker | Active |
| workspace-cleanup | — | Cleanup utility for workspace management | Active |
| karpathy-guidelines | Rigid | Karpathy Principles enforcer | Active, referenced in CLAUDE.md |
| grill-me | — | Interrogation skill for hypothesis testing | Active |
| subagent-verification-loops | — | 3-round verification discipline (R1 code, R2 plan/staff, R3 MCP pre-apply) | Active, referenced in CLAUDE.md |

**Classification**: 13 internal, 1 user-invocable (`time-skill`).

## 6. Best-practice + implementation + tips docs

**best-practice/** (7 files):
- `claude-cli-startup-flags.md` — CLI argument reference
- `claude-commands.md` — Slash command patterns + built-in command reference
- `claude-mcp.md` — MCP server best practices
- `claude-memory.md` — Memory system patterns
- `claude-power-ups.md` — Power-ups overview
- `claude-settings.md` — Settings configuration patterns
- `claude-skills.md` — Skill definition + invocation patterns
- `claude-subagents.md` — Subagent frontmatter + repository agents

**implementation/** (5 files):
- `claude-agent-teams-implementation.md`
- `claude-commands-implementation.md`
- `claude-scheduled-tasks-implementation.md`
- `claude-skills-implementation.md`
- `claude-subagents-implementation.md`

**tips/** (9 files): 7 Boris Cherny + Thariq tips + 2 verification checklists.

**changelog/** (6 files): `command/`, `settings/`, `skills/`, `subagents/`, `concepts/` + 2 verification-related.

**Last activity**: May 15–19, 2026 (active maintenance).

## 7. Root-level repo state

| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| CLAUDE.md | 165 | Master project instructions | Active, authoritative |
| README.md | 80+ | Overview table (13 CONCEPTS, 16 hot features), orchestration diagram | Active |
| PLAN.md | ~200 | Bundle Specification v0 authoring brief + Josh Decision Box | Active, 5 reviews complete |
| .gitignore | 50+ | Excludes plan/, .worktrees/, __pycache__, .env*, .mcp.json, settings.local.json | Active |
| package.json | — | Not found (Python-heavy project) | N/A |

## 8. Dead code candidates

None confidently identified. All agents, skills, hooks, and config files are referenced or actively maintained. `development-workflows-research-agent` has low usage but serves a defined research-gate purpose.

> **NOTE — conflicts with apps-bucket finding**: The apps sub-agent flagged 10 unreferenced skills in `.claude/skills/` (Agent-Chatrooms, GEMINI, Multi-Chrome variants, etc.) as dead code candidates. This contradicts §8 above. The merge step should reconcile: did the infrastructure sub-agent miss them, or are they in a sub-path the infrastructure scan didn't cover?

## 9. Known bugs / hooks-broken / config drift

**Fixed (May 20, 2026)**:
- **sb-eow broken since May 12**: Stale node/field names in auto-detect probe caused 7-day non-functional state. Fixed via keen-plum spec amendments (commits 5f14f38, fff1a27, 0a1e92c). Root cause: WF-11 node/field mutations not propagated to probe logic.

**Active issues**:
- **GEMINI_API_KEY hardcoded in settings.local.json**: Security flag; should migrate to env var or secure credential store. No current risk (git-ignored), but future audit recommendation.

## 10. Drift signals

- **sb-closeout Phase 3 Priority-0 Pre-build Gate**: Canonical in CLAUDE.md § Vocabulary; enforced at runtime by `sb-closeout`. No drift detected; `docs/adr/` lazy-created on 2026-05-19 with ADR-0001.
- **reports/INDEX.md rosetta**: `/sb-closeout` Phase 2 step 7 enforces drift between disk and INDEX. Last verified 2026-05-19; ~70 random-word slug entries.
- **apps-vs-infrastructure dead-code disagreement** (added in this report): infrastructure §8 says "none"; apps §3 says "10 unreferenced skills". Reconcile during merge.

## 11. Open questions for Stage 2

1. **Hooks sound files**: Is the `sounds/` directory fully mapped to all 24 event types, or selective?
2. **weather-agent skill preloading**: Demo-only pattern, or expected for other domain agents?
3. **presentation-curator delegation enforcement**: No MCP-level guard exists in settings.json; enforcement is documentation-only. Should it become an Edit/Write gate?
4. **Subagent memory isolation**: `weather-agent` uses `acceptEdits: true` + `memory: project`. Pattern for others?
5. **Hook event coverage**: All 24 events defined; are any configured but never actually fired?
