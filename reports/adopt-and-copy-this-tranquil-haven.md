# Adopt parallel-streams + autonomous-loop into Single Brain — tranquil-haven

**Status:** Plan (planning mode, awaiting ExitPlanMode)
**Date:** 2026-05-24
**Workstream:** Tooling / skill adoption
**Type:** project-scope skill install + substrate translation
**Operator:** josh@chiefaiofficer.com
**Plan slug:** `adopt-and-copy-this-tranquil-haven` (per `reports/INDEX.md` random-word convention)

---

## Context

The operator asked to adopt two existing skills from a sibling project (`E:\HITL\HITL DEV\.claude\skills\`) into Single Brain's project workspace:

1. **`parallel-streams`** — L2 recommend-only skill that surfaces N collision-safe parallel workstreams when ≥2 Claude sessions run concurrently. Dispatches 3 recon sub-agents (hot-zone-mapper, cold-zone-inventory, in-flight-scanner), applies a 5-criterion isolation gate, outputs a ranked inventory. New to Single Brain (no existing copy at project or user scope).
2. **`autonomous-loop`** — L2 executor sibling to `/highest-leverage-next`. Picks one candidate from a curated registry, fans out N parallel diverse-angle sub-agents, dry-runs in a worktree, rolls out on operator gate G4. **Already exists at user scope** (`C:\Users\ADMIN\.claude\skills\autonomous-loop\`); the source HITL DEV copy is the project shard layered on top — primarily a `learnings.md` + `canary-team-fanout.md` add-on.

**Why now:** The pre-flight + tier-merge runbook chain (memory S1358–S1360, commit 5a09548) and the upcoming 4-PR verbatim-substrate-pivot bundle are likely workloads where `/autonomous-loop` (one curated candidate, gate-driven worktree dry-run) and `/parallel-streams` (multi-session safety) would compose with existing Single Brain skills (`sb-closeout`, `sb-preflight-receipts`, `co-validate`).

**Intended outcome:** Both skills installed at project scope (`e:\The Single Brain\.claude\skills\`), with HITL DEV substrate references (decisions/log.md, hard-rules.md, projects/briefs/, .claude/audit.jsonl) translated to Single Brain equivalents (docs/adr/, CLAUDE.md, reports/, MEMORY/git-log). Project-scope `autonomous-loop` shadows the user-scope version when working inside Single Brain.

---

## Operator decisions captured this turn

| Decision | Choice | Implication |
|---|---|---|
| Adoption mode | **Verbatim copy + translation patches** | Copy files as-is, then in-place edit HITL paths/HR-rules to Single Brain equivalents. |
| Scope | **Project scope** (`e:\The Single Brain\.claude\skills\`) | Skills live alongside `sb-*` family. project-scope `autonomous-loop` will shadow user-scope copy inside Single Brain. |

**Pre-build Gate note** (per CLAUDE.md `## Vocabulary`): The Gate's 3 questions apply when *creating* a new skill. This task is *adopting* existing skills under explicit operator direction — Gate is operator-overridden. Noting here for substrate-discipline traceability; no Tracker row needed.

---

## Substrate translation map (HITL DEV → Single Brain)

This is the load-bearing translation table. Every HITL-substrate reference in the copied SKILL.md / supporting files is rewritten per this map:

| HITL DEV reference | Single Brain equivalent | Notes |
|---|---|---|
| `decisions/log.md` | `docs/adr/` directory | Single Brain uses ADR-NNNN files per CLAUDE.md ("lazy-created with ADR-0001") |
| `references/hard-rules.md` (HR-007/008/010/014/018) | `CLAUDE.md` (narrative discipline) | Single Brain has no HR-NNN numbering; map to existing CLAUDE.md sections (Coding Behavior, Single Brain Operations, Vocabulary). The 200-line skill-body ceiling becomes "keep concise" — Single Brain's own skills (sb-assess, sb-closeout) don't enforce HR-007 strictly. |
| `context/priorities.md` | latest `docs/SingleBrain_Handoff_YYYY_MM_DD.md` + `PLAN.md` | Authoritative "what matters now" lives in the latest handoff per CLAUDE.md "always read the LATEST handoff first" |
| `projects/briefs/autonomous-loops/<run-id>/` | `reports/autonomous-loops/<run-id>/` | Single Brain's plan substrate is `reports/` per `reports/INDEX.md` convention. Sub-dir for run artifacts. |
| `projects/skills/parallel-streams/<date>-<slug>.md` | `reports/parallel-streams-<date>-<slug>.md` | Flatten into `reports/` to match Single Brain's slug-based plan-file convention |
| `.claude/audit.jsonl` | (no equivalent — drop) | Single Brain has no audit log; replace with `git log --since="3 days ago"` + MEMORY observation tail |
| `references/glossary.md` | `CLAUDE.md ## Vocabulary` section | Single Brain's named-entity registry |
| `references/voice.md` | (no equivalent — drop / mark N/A) | Single Brain has no voice/audience substrate |
| `loop-candidates.md` registry | `reports/loop-candidates.md` (new file, single-line bootstrap) | Per CLAUDE.md `## Vocabulary` Pre-build Gate, this file is created lazily on first `/autonomous-loop` invocation, not pre-built. Plan does NOT create it. |
| `CLAUDE.md ## Skill evolution loop`, `## Token discipline`, `## Memory discipline`, `## This horizon` | Single Brain CLAUDE.md doesn't have these sections by name | Drop the cross-reference or replace with closest equivalent. For "This horizon" → `## Single Brain Operations`. For "Skill evolution loop" → narrative discipline already implicit. |
| `connections.md` | (no equivalent — drop) | MCP server inventory lives elsewhere in Single Brain |
| HITL workspace fingerprint detection (`references/hard-rules.md` + `decisions/log.md` presence) | Single Brain workspace fingerprint (`CLAUDE.md` mentioning "Single Brain Operations" + `docs/SingleBrain_Handoff_*` presence) | Update the auto-detect in autonomous-loop SKILL.md First-actions step 3 |

---

## Critical files to be created / modified

**All files are new** (project-scope skill install). No existing Single Brain files modified.

### `parallel-streams` bundle (3 files)
- `e:\The Single Brain\.claude\skills\parallel-streams\SKILL.md` — copy of `E:\HITL\HITL DEV\.claude\skills\parallel-streams\SKILL.md` (200 lines), then patched per translation map. Key patches:
  - First actions step 1: drop `learnings.md` HR-010 framing reference (keep the file, drop the "per HR-010" phrasing)
  - First actions step 2: drop reference to `references/hard-rules.md`; replace with one sentence pointing at CLAUDE.md
  - First actions step 3: keep `references/glossary.md` IF we create a stub OR drop and inline glossary terms
  - First actions step 5: replace `decisions/log.md last 5 ADR tail` with `docs/adr/ tail (most recent 5)` OR `latest handoff + DecisionActionTracker tail`
  - First actions step 6: replace `.claude/audit.jsonl last 50 lines` with `git log --since="3 days ago" --name-only` + MEMORY observation tail (1500-token MEMORY.md scan)
  - Step 1 sub-agent #3 (in-flight-scanner): retarget paths — replace `.claude/.locks/`, `*resume-marker*`, `*workflow-state*`, `projects/briefs/*/loop-candidates.md` with Single Brain equivalents (git status, reports/INDEX.md, MEMORY index)
  - Step 6 output path: `projects/skills/parallel-streams/<date>-<slug>.md` → `reports/parallel-streams-<date>-<slug>.md`
  - Hard rules section: drop HR-NNN numbering; replace with narrative ("Keep this SKILL.md concise; promote sections to references/ if it grows. Never invent file paths. Never auto-append to ADRs.")
  - Boundary table: keep `/parallel-streams` vs `/autonomous-loop` vs `/highest-leverage-next` rows; drop `/handoff-aios` row (Single Brain uses `session-handoff` instead — substitute)
  - Cross-references at bottom: rewrite per translation map
- `e:\The Single Brain\.claude\skills\parallel-streams\references\hot-zone-heuristics.md` — copy, then patch substrate-not-covered table for Single Brain shape (`.env`/credentials/`npmrc` already absent; check WF n8n state files, Pinecone indexes per `reference_jazzy_dolphin_lessons.md`)
- `e:\The Single Brain\.claude\skills\parallel-streams\learnings.md` — copy verbatim. HITL-specific dogfood entries (2026-05-22, 2026-05-23) marked with HR-010 fence stay as past-data; the discipline rule still holds.

### `autonomous-loop` bundle (project-scope shard)

Decision point: copy as full bundle (replicates user-scope SKILL.md) OR copy as overrides-only (lighter, but the canary-team-fanout protocol won't ship). Plan chooses **full bundle copy** for self-containment — project-scope skill should be invokable without referring to user-scope.

- `e:\The Single Brain\.claude\skills\autonomous-loop\SKILL.md` — copy of `C:\Users\ADMIN\.claude\skills\autonomous-loop\SKILL.md` (139 lines), patched per translation map. Key patches:
  - First actions step 3: HITL DEV workspace detection (`references/hard-rules.md AND decisions/log.md`) → Single Brain detection (`CLAUDE.md mentions "Single Brain Operations" AND docs/SingleBrain_Handoff_*` exists). Replace `references/voice.md` read with "N/A in Single Brain".
  - First actions step 4: project overrides path — `<project>/.claude/skills/autonomous-loop/overrides.md` — keep the path shape; project-scope copy can choose to omit the overrides.md file.
  - 4-criterion gate criterion 1 denylist: add Single Brain spine — `PLAN.md`, `CLAUDE.md`, latest `docs/SingleBrain_Handoff_*.md`, `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_SOP_Deviations.md`, `docs/SingleBrain_DecisionActionTracker.md`, `docs/SingleBrain_Substrate_Charter_v0.md`, `reports/INDEX.md`, MEMORY system path, `.secrets/`, `*credentials*`, `*token*`. Drop HITL-specific paths (`references/voice.md`, `references/hard-rules.md`).
  - Step 1 discovery: registry path default → `reports/loop-candidates.md`. Bounded scan locations → Single Brain shapes (skill learnings >50 lines, `docs/adr/` index drift, `reports/INDEX.md` orphans per `sb-closeout` Phase 2 step 7).
  - Step 1 output path: `<project>/projects/briefs/autonomous-loops/<run-id>/00-discovery.md` → `reports/autonomous-loops/<run-id>/00-discovery.md`. All run-brief sub-paths similarly.
  - Step 7 learnings target: project shard → `.claude/skills/autonomous-loop/learnings.md`. User-level fallback path stays as-is.
  - "ADR-worthy" surfacing at Step 6 approve: replace `/log-decision` (HITL command) with `docs/adr/NNNN-<topic>.md` direct-file creation per Single Brain convention.
- `e:\The Single Brain\.claude\skills\autonomous-loop\learnings.md` — start fresh with HR-010 framing kept (it's just a discipline blockquote; harmless). Do NOT copy HITL-specific dogfood entries (they reference HITL substrate and would confuse Single Brain runs). Use the `C:\Users\ADMIN\.claude\skills\autonomous-loop\learnings.md` empty template (only the framing blockquote).
- `e:\The Single Brain\.claude\skills\autonomous-loop\references\` — copy from `C:\Users\ADMIN\.claude\skills\autonomous-loop\references\` (user-scope), with per-file translation rules confirmed by grep-pass against `projects/briefs|decisions/log\.md|references/hard-rules|references/voice|context/priorities|\.claude/audit\.jsonl|HR-007|HR-008|HR-010|HR-014`:
  - `gate-format.md`, `lens-prompts.md` → **copy verbatim** (grep clean)
  - `curate-mode.md`, `overrides-schema.md` → **translate** (grep dirty; specific patches enumerated in build-sequence step 3)
  - `_archive/fingerprint-mapping-v1.md` → **skip** (archival lens DSL, not load-bearing)
- `e:\The Single Brain\.claude\skills\autonomous-loop\canary-team-fanout.md` — copy from HITL DEV with timestamp + scope translation. **Note:** this is a *canary* (experimental, time-bounded 2026-05-22 → 2026-05-29 per source doc). Two options:
  - **(a)** Copy and mark CLOSED with a note "originally a HITL DEV canary; preserved here as reference pattern only" (since the canary window has nearly elapsed)
  - **(b)** Skip the file entirely (canary doesn't apply to Single Brain; was operator-driven for HITL DEV's Agent Teams flag)
  - **Recommendation: (b) skip.** The canary tests `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` which is HITL DEV's settings flag, not Single Brain's. Operator can resurrect manually if desired. Saves a file's worth of confused future-grep.

### Other supporting infrastructure (NOT created by this plan)

- `reports/loop-candidates.md` — Per Pre-build Gate discipline, this registry file is created LAZILY on first `/autonomous-loop` invocation, not by this install plan. The skill itself falls back to bounded scan if the registry is missing.
- `reports/autonomous-loops/` directory — created on first run by the skill itself (`mkdir -p` shape).
- `reports/parallel-streams-*.md` — created on first `/parallel-streams` invocation, not pre-built.
- No new ADR. The adoption is operator-directed; no novel decision worth ADR substrate.

---

## Existing files / utilities Single Brain provides that the patched skills will reuse

- `reports/INDEX.md` — slug rosetta; skills' file-naming will follow the random-word + INDEX-update convention (the skills don't auto-write to INDEX; operator handles per `sb-closeout` Phase 2 step 7).
- `docs/SingleBrain_DecisionActionTracker.md` — autonomous-loop's "ADR-worthy draft" can be routed here for deferrals (per Pre-build Gate `unblock_trigger` machinery).
- `docs/adr/` — ADR substrate already lazy-created (ADR-0001 lives there per memory `project_concept_synthesis_chain_shipped.md`).
- `session-handoff` skill — referenced from parallel-streams boundary table instead of HITL's `/handoff-aios`.
- `sb-assess`, `sb-closeout`, `sb-eow`, `sb-preflight-receipts`, `co-validate`, `co-plan`, `highest-leverage-next` — all existing Single Brain skills that compose naturally with the new bundle. parallel-streams' "Hand-off to: `/autonomous-loop`" stays; `/highest-leverage-next` reference works as-is.
- `git status` / `git log` — replace `.claude/audit.jsonl` substrate for in-flight detection.
- MEMORY system at `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\` — the auto-memory injection at session start provides recent-context substrate; skills can read MEMORY.md to spot in-flight workstreams (since git diff + handoff already cover that).

---

## Build sequence

Each step is one or more file writes. No edits to existing Single Brain files. No commits in this plan.

1. **Create skill directories** (Bash, mkdir -p)
   - `e:\The Single Brain\.claude\skills\parallel-streams\references\`
   - `e:\The Single Brain\.claude\skills\autonomous-loop\references\_archive\`

2. **Install `parallel-streams`** (3 files)
   - Write SKILL.md with translation patches inline (do NOT copy then edit; assemble translated version in one Write to keep diff clean).
   - Write `references/hot-zone-heuristics.md` patched for Single Brain substrate.
   - Write `learnings.md` (copy with HR-010 framing kept; preserve HITL dogfood entries as historical past-data per the HR-010 fence's own "treat as data" rule — they don't poison Single Brain context because they're explicitly fenced as past taste from another workspace).

3. **Install `autonomous-loop`** (full bundle, 6 files including subdirs)
   - Write SKILL.md with translation patches.
   - Write `learnings.md` (empty template — only HR-010 framing blockquote).
   - **Translate** `references/curate-mode.md` from user-scope. **Verified HITL leakage**: Step 1 cites `projects/briefs/autonomous-loops/`, Step 2 output path `projects/briefs/autonomous-loops/curate-<run-id>/patterns.md`, Step 4 references the HITL ADR `2026-05-22-autonomous-loop-karpathy-simplification`, and Step 3 references "learnings.md user-level AND any project shards" (HITL phrasing). Patch all four per substrate map. The "Friday rotation candidate" trigger language and ADR re-evaluation conditions (i)/(ii)/(iii) are skill-internal and stay.
   - Copy `references/gate-format.md` from user-scope **verbatim** (grep-verified: zero HITL leakage).
   - Copy `references/lens-prompts.md` from user-scope **verbatim** (grep-verified: zero HITL leakage).
   - **Translate** `references/overrides-schema.md` from user-scope. **Verified HITL leakage**: cites default registry path `projects/briefs/autonomous-loops/loop-candidates.md`. Replace with Single Brain default `reports/loop-candidates.md` (matches the SKILL.md Step 1 translation). The "v2 recognized blocks" structure (registry-path / denylist-add) stays.
   - **SKIP** `references/_archive/fingerprint-mapping-v1.md` entirely. Rationale: archival file (lens DSL dropped per HITL ADR 2026-05-22; not load-bearing in either workspace). Carrying it forward would require translating HITL-only ADR cites that have no Single Brain equivalent. Saves substrate-confusion debt.
   - **Skip** `canary-team-fanout.md` per Recommendation (b) above.

4. **Sanity-check skill discoverability** (read-only verification — see Verification section).

---

## Verification

End-to-end checks after build (no commits, no production fire — pure local install validation):

### V1. File presence (Bash `ls`)
```
ls "e:\The Single Brain\.claude\skills\parallel-streams"
# Expected: SKILL.md, learnings.md, references/

ls "e:\The Single Brain\.claude\skills\parallel-streams\references"
# Expected: hot-zone-heuristics.md

ls "e:\The Single Brain\.claude\skills\autonomous-loop"
# Expected: SKILL.md, learnings.md, references/

ls "e:\The Single Brain\.claude\skills\autonomous-loop\references"
# Expected: curate-mode.md, gate-format.md, lens-prompts.md, overrides-schema.md, _archive/
```

### V2. Frontmatter parse check
Read both SKILL.md files; verify YAML frontmatter has `name:` and `description:` fields. Confirm `name:` matches folder name (`parallel-streams`, `autonomous-loop`). If frontmatter is malformed, the Claude Code skill loader silently drops the skill.

### V3. No orphan HITL references (Grep — load-bearing gate)
```
Grep pattern: "decisions/log\.md|references/hard-rules\.md|references/voice\.md|context/priorities\.md|\.claude/audit\.jsonl|projects/briefs/|projects/skills/|HR-007|HR-008|HR-010|HR-014|HR-018|/handoff-aios|connections\.md"
Glob: e:\The Single Brain\.claude\skills\{parallel-streams,autonomous-loop}/**/*.md
Expected: zero matches (all HITL substrate translated away)
```
**Iteration discipline**: if V3 returns matches, identify the missed file/line, edit, re-grep. Do NOT declare install done with any V3 match outstanding. The grep is the gate; honest failure-to-translate beats silent leakage.

### V3b. CLAUDE.md cross-ref sanity (Grep)
```
Grep pattern: "CLAUDE\.md ## (Memory discipline|Token discipline|Skill evolution loop|This horizon)"
Glob: e:\The Single Brain\.claude\skills\{parallel-streams,autonomous-loop}/**/*.md
Expected: zero matches
```
**Rationale**: those four sections exist in HITL DEV CLAUDE.md, not Single Brain's. The translation map says "drop or replace with closest equivalent" — V3b enforces "drop entirely" rather than fake-mapping to non-existent SB sections.

### V4. Single Brain substrate references resolve
For each path the patched SKILL.md files cite, verify it exists:
- `docs/adr/` directory exists (lazy-created per CLAUDE.md; check)
- `reports/INDEX.md` exists (known yes per session context)
- Latest `docs/SingleBrain_Handoff_2026_05_24.md` exists (known yes per git status)
- `docs/SingleBrain_DecisionActionTracker.md` exists
- `docs/SingleBrain_SOP_Deviations.md` exists
- `docs/SingleBrain_Implementation_Plan.md` exists
- `docs/SingleBrain_Substrate_Charter_v0.md` exists

### V5. Skill registration (operator action; outside plan-mode reach)
Operator restarts Claude Code session OR reloads skills (Claude Code re-scans `.claude/skills/` on session start). Then:
- New session: skills list should include `parallel-streams` and `autonomous-loop` (project-scope).
- The user-scope `autonomous-loop` should be shadowed by project-scope (per CLAUDE.md "Configuration Hierarchy" — project-scope wins for skill resolution when running inside the project).
- `/parallel-streams` slash trigger should resolve (skills with `user-invocable: true` or matching slash-name appear as commands).

### V6. Dry-invoke (operator manual, post-restart)
- Invoke `/parallel-streams` with a mock other-session description. Expect either:
  - (a) Skill runs, reads First-actions files, completes recon → ranked inventory at `reports/parallel-streams-<date>-mock.md`.
  - (b) Skill halts with a clean refusal pattern (missing `other_session_summary` → refuses, asks operator).
- Invoke `/autonomous-loop curate` (curate mode, side-effect-free per `references/curate-mode.md`). Expect curate-mode flow without spawning sub-agents.

### V7. No regression to user-scope autonomous-loop
- Outside the Single Brain workspace (e.g., from HITL DEV cwd), the user-scope `autonomous-loop` at `C:\Users\ADMIN\.claude\skills\autonomous-loop\` should remain unchanged.
- `diff` user-scope SKILL.md before/after this plan's execution → no changes expected.

---

## Risks + watch-outs

| Risk | Likelihood | Mitigation |
|---|---|---|
| Patched SKILL.md still cites a HITL path I missed | Medium | V3 grep gate catches this pre-handoff |
| Project-scope skill doesn't shadow user-scope as expected | Low–Medium | V5 dry-invoke surfaces it. **Fallback if shadowing fails**: rename project-scope folders to `sb-autonomous-loop` and `sb-parallel-streams` to namespace-disambiguate (Single Brain's existing `sb-*` skill family naming convention). Then both user-scope and project-scope versions are independently invokable by distinct slash-names. Operator preference for either approach captured at V5 outcome. |
| `learnings.md` HITL dogfood entries (parallel-streams) confuse Single Brain context | Low | HR-010 fence is the discipline; entries are explicitly past-data from another workspace. Conservative alt: strip entries on copy. **Decision in build step 2: keep entries (HR-010 fence is the substrate-discipline).** |
| Skills assume YAML frontmatter fields Single Brain's loader doesn't recognize (`schema_version`, `bike-method-phase`, `three-ms-attribution`) | Low | These are inert metadata; Claude Code skill loader ignores unrecognized frontmatter. Verified by reading skill discovery in `best-practice/claude-skills.md`. Keep as-is for HITL DEV provenance. |
| `references/curate-mode.md` or `references/lens-prompts.md` contains HITL substrate refs not surfaced in this plan | Medium | Read both files before copying in build step 3; patch if needed. Hold for plan-execution time, not plan-write time. |
| Operator already has uncommitted `.claude/skills/` modifications | Low | git status (top of session context) shows none. Safe. |
| `autonomous-loop` project-scope shard breaks an in-flight loop run | Very low | No active loop runs in Single Brain per memory. The skill is being installed cold. |

---

## What this plan does NOT do

- Does NOT commit the changes (operator-gated; per CLAUDE.md "Only create commits when requested by the user")
- Does NOT create `reports/loop-candidates.md` (lazy-created on first run per Pre-build Gate)
- Does NOT create `reports/autonomous-loops/` directory (skill creates on first run)
- Does NOT update `reports/INDEX.md` (no new plan row; this plan file IS the row that should later be added by `sb-closeout`)
- Does NOT modify CLAUDE.md, PLAN.md, or any Single Brain spine doc
- Does NOT install `canary-team-fanout.md` (HITL-DEV-specific Agent-Teams canary; out of scope)
- Does NOT translate HR-NNN rule numbers into a new Single Brain HR-NNN ruleset (Single Brain uses narrative discipline; respect that)
- Does NOT touch user-scope `autonomous-loop` (no overwrite)
- Does NOT run sb-preflight-receipts (no production state mutation; skills are local-install only)

---

## Post-plan follow-ups (surface, do not execute)

After operator approves and skills install successfully:

1. **Optional**: Add a row to `reports/INDEX.md` referencing this plan (`/sb-closeout` would normally surface this; can be done in next closeout cycle).
2. **Optional**: First real `/autonomous-loop` dispatch in Single Brain — natural candidates include the 4-PR verbatim-substrate-pivot bundle assembly (PR-1 Governance bundle drafting per memory S1360 Next Steps).
3. **Optional**: First real `/parallel-streams` dispatch — applicable when a second Claude session opens against Single Brain (e.g., during multi-PR review parallelism in the tier-merge runbook).
4. **Optional ADR**: If skill adoption proves load-bearing across multiple workstreams, log `docs/adr/NNNN-adopt-hitl-skills-parallel-streams-autonomous-loop.md` capturing the substrate-translation map (this plan file already documents it; ADR would be a promotion of this artifact). Per CLAUDE.md `## Vocabulary` Pre-build Gate, decision deferred to "2nd asker" trigger.

---

## Critical files referenced in this plan

| Path | Role |
|---|---|
| `E:\HITL\HITL DEV\.claude\skills\parallel-streams\SKILL.md` | Source: parallel-streams skill body (200 lines) |
| `E:\HITL\HITL DEV\.claude\skills\parallel-streams\references\hot-zone-heuristics.md` | Source: parallel-streams substrate-scoring rubric |
| `E:\HITL\HITL DEV\.claude\skills\parallel-streams\learnings.md` | Source: parallel-streams taste-calibration |
| `C:\Users\ADMIN\.claude\skills\autonomous-loop\SKILL.md` | Source: user-scope autonomous-loop (clean — no HITL-specific shard contamination) |
| `C:\Users\ADMIN\.claude\skills\autonomous-loop\references\*` | Source: lens DSL + gate format (generic, lightly verify for HITL refs) |
| `C:\Users\ADMIN\.claude\skills\autonomous-loop\learnings.md` | Source: empty template |
| `e:\The Single Brain\CLAUDE.md` | Reference: Single Brain narrative discipline + Vocabulary section |
| `e:\The Single Brain\reports\INDEX.md` | Reference: random-word plan-file convention |
| `e:\The Single Brain\docs\SingleBrain_Handoff_2026_05_24.md` | Reference: latest authoritative project state |

---

## Post-Codex reconciliation + execution log (2026-05-25)

The plan above represents the pre-execution state. Codex's `/co-validate` review surfaced 5 critical/major findings that materially restructured the implementation. Recording the reconciliation + actual install here for traceability.

### Codex findings + dispositions

| # | Codex finding | Disposition | Rationale |
|---|---|---|---|
| C1 | "Plan violates original request — operator named HITL DEV path for autonomous-loop, but plan mostly copies from user-scope" | **ACCEPT (operator-clarified)** | Operator confirmed via AskUserQuestion: source is "HITL DEV shard + user-scope base, but namespaced." HITL DEV path contains only 2-file shard (canary + learnings); user-scope provides SKILL.md + references/ that the shard was designed to layer onto. Composite source documented in `SINGLE_BRAIN_NOTES.md` per skill. |
| C2 | "Plan keeps HR-010 framing in copied learnings.md but V3 expects zero HR-010 refs — internally inconsistent" | **ACCEPT (V3 gate rescoped)** | V3 grep scope reduced to execution-breaking paths only (`projects/briefs/`, `projects/skills/`, `.claude/audit.jsonl`, `/log-decision`, `/handoff-aios`). HR-NNN labels are inert discipline markers; kept as provenance. V3 pass criterion: all matches must be in provenance annotation / translation-map / canary preamble context (classified at execution time). |
| C3 | "Over-translates skill instructions before proving they need translation; copy-first + patch-only-when-broken is safer" | **ACCEPT (patch strategy revised)** | Skill bodies copied close to source; only execution-gating paths patched inline. Discipline language (HR-NNN, voice.md cross-refs, HITL ADR IDs, `/log-decision` slash-command) left as inert provenance markers. SINGLE_BRAIN_NOTES.md sidecar carries the full substrate-translation catalog. Smaller diff; easier to track HITL/user-scope upstream drift. |
| C4 | "'No existing files modified' is not enough safety. Project-scope shadows user-scope; needs explicit compatibility check" | **ACCEPT (namespace-rename promoted to default)** | Skills installed as `sb-parallel-streams` + `sb-autonomous-loop`. No shadowing. Both user-scope `/autonomous-loop` and project-scope `/sb-autonomous-loop` resolve as distinct slash-commands. Available-skills list at install time confirmed both register independently. |
| C5 | "Skipping canary-team-fanout.md is a product decision without showing skill-contract boundary" | **OVERRIDE → INCLUDE** | Original plan recommended skip. Codex correctly flagged that the canary IS part of the operator's literal HITL DEV source pointer (50% of files in that directory). Copied verbatim with preamble marking it "reference pattern only — not active in Single Brain" pending substrate translation. Resurrection workflow documented in canary preamble + SINGLE_BRAIN_NOTES.md. |
| C6 (simplification) | "Inventory first → copy as-is → SINGLE_BRAIN_NOTES.md sidecar for mappings → patch only execution-breakers → grep gate" | **ACCEPT (structural)** | This shape adopted as the implementation pattern. Substrate-translation map lives in per-skill SINGLE_BRAIN_NOTES.md, not baked into skill body. |

### My own independent findings (pre-Codex)

| # | Finding | Disposition |
|---|---|---|
| S1 | `curate-mode.md` / `overrides-schema.md` had HITL leakage I'd marked "verify if needed"; promoted to "translate per substrate map" | Applied during execution |
| S2 | Project-scope shadowing might not work; namespace-rename as fallback | Promoted to default per Codex C4 |
| S3 | V3 grep gate iteration discipline | Applied (gate scope narrowed per C2) |
| S4 | Canary skip rationale weak | **Overturned by Codex C5** — canary included with preamble |
| S5 | Drop CLAUDE.md cross-refs that point at HITL-only sections | **Subsumed by Codex C3** — left as inert provenance instead of dropping |
| S6 | No composition examples for new skill family | Captured in SKILL.md Boundary-vs-sibling-skills table; no extra example doc needed |

### Files actually created (execution log)

```
e:\The Single Brain\.claude\skills\sb-parallel-streams\
  SKILL.md                                    14469B
  SINGLE_BRAIN_NOTES.md                        5578B  ← sidecar substrate map (Codex C6 pattern)
  learnings.md                                 1388B  ← HITL dogfood entries kept as past-data
  references\
    hot-zone-heuristics.md                     3444B  ← Single Brain substrate signal table

e:\The Single Brain\.claude\skills\sb-autonomous-loop\
  SKILL.md                                    12789B
  SINGLE_BRAIN_NOTES.md                        7428B  ← sidecar substrate map (Codex C6 pattern)
  canary-team-fanout.md                       10191B  ← HITL DEV shard, preamble-flagged inactive (Codex C5)
  learnings.md                                  582B  ← empty template, HR-010 fence kept
  references\
    gate-format.md                             3563B  ← copied verbatim (grep-clean)
    lens-prompts.md                            2772B  ← copied verbatim (grep-clean)
    curate-mode.md                             4963B  ← translated (execution-gating paths only)
    overrides-schema.md                        1812B  ← translated (registry path only)

Files explicitly NOT created:
  references\_archive\fingerprint-mapping-v1.md  ← skipped (archival, not load-bearing, no SB equivalent ADR)
```

### Verification gate results

| Gate | Status | Evidence |
|---|---|---|
| V1 file presence | ✅ | All 9 files present at expected paths (sizes above) |
| V2 frontmatter parse | ✅ | Available-skills list at install time showed `sb-parallel-streams` + `sb-autonomous-loop` rendered with descriptions intact |
| V3 grep gate (execution-breakers only) | ✅ | 22 matches found; all classified as provenance annotation / translation-map row / canary preamble. Zero load-bearing HITL paths in active skill instructions. |
| V4 SB substrate refs resolve | ✅ | `docs/adr/` (with 0001 + 0002 + README.md), `docs/SingleBrain_*`, `PLAN.md`, `reports/INDEX.md`, `CLAUDE.md` all verified present |
| V5 skill registration | ✅ | Both new skills + user-scope `/autonomous-loop` appear as distinct entries in available-skills list — no shadowing |
| V6 dry-invoke | Deferred (operator action) | Optional: invoke `/sb-parallel-streams` with mock other-session description and `/sb-autonomous-loop curate` to confirm runtime behavior |
| V7 user-scope unchanged | ✅ | `C:\Users\ADMIN\.claude\skills\autonomous-loop\SKILL.md` mtime May 22 16:11 (pre-install); byte-count 11187B unchanged |

### Pre-build Gate disposition (CLAUDE.md ## Vocabulary)

3 questions answered in SINGLE_BRAIN_NOTES.md sidecars:
1. **Worth answering more than once?** YES — loop / multi-session safety patterns reusable across many candidates and many Claude sessions
2. **Does the answer change as business changes?** YES (substrate-level) — durable shape
3. **≥1 future caller other than operator-of-the-moment?** YES — future Claude sessions in Single Brain workspace

All YES → install architecturally justified. No DecisionActionTracker deferral row. No ADR at install time (an ADR could be authored later if usage patterns prove load-bearing enough to warrant promotion).

### Outstanding follow-ups (surface only)

1. **Optional**: First real `/sb-autonomous-loop` dispatch — natural candidate: PR-1 Governance bundle drafting from tier-merge runbook (memory S1360).
2. **Optional**: First real `/sb-parallel-streams` dispatch — applicable when ≥2 Claude sessions open against Single Brain (multi-PR review parallelism).
3. **Optional**: Add row to `reports/INDEX.md` for this plan slug. Defer to next `/sb-closeout` Phase 2 step 7 (drift surface will catch it).
4. **Optional**: Commit the 9 new files. Per CLAUDE.md `## Git Commit Rules`, one commit per file with descriptive message. Operator-gated; this plan does not auto-commit.
5. **Not planned**: ADR for the adoption. Per Pre-build Gate disposition above, no ADR needed at install time. If skill usage proves load-bearing across multiple workstreams (2nd-asker trigger), promote the SINGLE_BRAIN_NOTES.md substrate map to `docs/adr/NNNN-adopt-hitl-skills.md`.

### Net result

Both skills are installed at project scope with composite provenance preserved (HITL DEV operator pointer + user-scope canonical bundle), execution-gating paths translated to Single Brain substrate (`reports/autonomous-loops/`, `docs/adr/`, `PLAN.md`/handoff spine, `git log` substrate, etc.), discipline language kept as inert HITL provenance, namespace-disambiguated as `sb-*` to avoid shadowing user-scope, and verified across 7 gates (V6 deferred to operator). Codex's 5 critical findings + my own 6 independent findings reconciled — 4 ACCEPT, 1 OVERRIDE (C5 canary inclusion), 1 SUBSUMED (S5 by C3).
