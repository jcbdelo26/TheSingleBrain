# Single Brain — Session Handoff (2026-05-25 EOD — sb-parallel-streams v1.1)

**From**: Claude Opus 4.7 session (2026-05-25 ~4:30 PM–5:00 PM GMT+8 — sb-parallel-streams auto-detection + Generative-posture amendment)
**To**: Next Single Brain session OR project lead (Josh)
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (uncommitted as of this handoff: CLAUDE.md, PLAN.md, reports/INDEX.md modified; ~40 untracked files INCLUDING the v1.1 SKILL.md amendment + updated SINGLE_BRAIN_NOTES.md from this session)

---

## How to Use This Document

Supersedes [docs/SingleBrain_Handoff_2026_05_25_LPM_MCP_Config_Fixed.md](SingleBrain_Handoff_2026_05_25_LPM_MCP_Config_Fixed.md) (commit `12eb12f`) as the current-state reference. The prior handoff covered U14 read-side + sb-skills v1.0 adoption; this handoff covers ONLY the v1.1 amendment to `sb-parallel-streams`. All U14 production state, MCP config state, and operator follow-ups from `_LPM_` carry forward unchanged.

Read in this order:
1. **This document** — v1.1 delta + next actions
2. [docs/SingleBrain_Handoff_2026_05_25_LPM_MCP_Config_Fixed.md](SingleBrain_Handoff_2026_05_25_LPM_MCP_Config_Fixed.md) — full prior state (U14 read-side complete, MCP config, v1.0 skill adoption, What's LIVE table)
3. [.claude/skills/sb-parallel-streams/SKILL.md](../.claude/skills/sb-parallel-streams/SKILL.md) — **v1.1 SKILL** (284 lines, 22 sections; new auto-detection First-actions steps 9–12; new 4th recon sub-agent; new SoT-priority weight table; new Generative-posture section)
4. [.claude/skills/sb-parallel-streams/SINGLE_BRAIN_NOTES.md](../.claude/skills/sb-parallel-streams/SINGLE_BRAIN_NOTES.md) — substrate map extended with concurrent-session detection signals + per-signal probe commands + degradation modes
5. [reports/adopt-and-copy-this-tranquil-haven.md](../reports/adopt-and-copy-this-tranquil-haven.md) — v1.0 adoption plan + post-Codex reconciliation (still authoritative for the install rationale)
6. [reports/we-want-to-plan-modular-lollipop-agent-a4273be3e794056f1.md](../reports/we-want-to-plan-modular-lollipop-agent-a4273be3e794056f1.md) — verbatim-substrate-pivot plan (16 PRs + closeout; unchanged this session)

---

## One-Line Summary

**`sb-parallel-streams` upgraded from v1.0 (defensive collision-avoidance, requires operator to narrate the other session) to v1.1 (auto-detects concurrent sessions via 4 empirical signals + SoT-priority-ranks streams + supports both Defensive and Generative modes) — the skill can now propose the next priority-aligned isolated workstream without operator-narration, fed by Single Brain's full Source-of-Truth stack (handoff Next Steps weight 10 → ADR follow-ups weight 3).** Empirically verified at amendment time: Single Brain currently has 2 active worktrees (main `feature/wf-11-meet-recording-sync` + sister `.worktrees/implement-business-plus-6-12` on `implement/business-plus-steps-6-12`) — auto-detection will fire on real concurrent work. Zero production state changes; zero new commits this session (amendment lives uncommitted alongside v1.0 skill bundle files).

---

## Session Work

### ✅ COMPLETE — sb-parallel-streams v1.0 → v1.1 Amendment

- **Deliverable**: [.claude/skills/sb-parallel-streams/SKILL.md](../.claude/skills/sb-parallel-streams/SKILL.md) (284 lines, up from 200 in v1.0; mtime 2026-05-25 16:35)
- **Frontmatter `description:`** rewritten to surface auto-detection capability; verified in available-skills list at amendment time
- **Schema version bumped**: `schema_version: 1.0` → `1.1`
- **Body-length note** added explaining the 200-line ceiling waiver (HR-007 is an inert discipline label in Single Brain per SINGLE_BRAIN_NOTES.md)
- **Evidence**: 22 section headers in amended SKILL.md (was 19); `grep -n "^## "` lists Steps 1–6 + new Generative posture + new output-schema sub-sections (Priorities-deferred / Auto-detected concurrent sessions); MEMORY obs 6536 + 6538 (prior handoff commit checkpoint)

### ✅ COMPLETE — First-Actions Auto-Detection (Steps 9–12)

- **Deliverable**: 4 new First-actions steps in [SKILL.md](../.claude/skills/sb-parallel-streams/SKILL.md) lines 29–35
- **Step 9 — Worktree scan**: `git worktree list` from workspace root. Each non-current row = HIGH-confidence concurrent-session candidate. **Empirically verified**: Single Brain has `.worktrees/implement-business-plus-6-12` at `9880358 [implement/business-plus-steps-6-12]` alongside main at `12eb12f [feature/wf-11-meet-recording-sync]`.
- **Step 10 — Recent Claude session UUIDs**: `ls C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/*.jsonl` sorted by mtime, top 5. Exclude current session UUID. **Empirically verified**: per-project session-UUID directory contains 20+ recent session transcripts.
- **Step 11 — Sub-agent transcript bursts**: per-UUID count of `subagents/agent-*.jsonl` files. >5 in 30 minutes = active heavy-fan-out session (raises MEDIUM → HIGH confidence). **Empirically verified**: this session's UUID dir contains 200+ sub-agent transcripts.
- **Step 12 — IDE process count**: `tasklist | findstr /I "Code.exe Antigravity"`. **Empirically verified**: 20+ Code.exe + 2 codex.exe processes running concurrently — LOW-confidence on its own, used as tie-breaker.
- **Degrade-gracefully discipline**: failure of any single signal does NOT halt the skill; logged to recon dir and other signals proceed.
- **Evidence**: probe-then-write methodology (Bash probes ran first to confirm signals exist; only then written into skill body)

### ✅ COMPLETE — 4th Recon Sub-Agent: concurrent-session-detector

- **Deliverable**: New sub-agent definition in [SKILL.md Step 1](../.claude/skills/sb-parallel-streams/SKILL.md) (around line 83 — joins hot-zone-mapper, cold-zone-inventory, in-flight-scanner)
- **Sub-agent type**: `general-purpose` (not Explore — required for Bash access to call `git -C <worktree-path> status` and `git -C <worktree-path> diff`)
- **Inputs**: First-actions steps 9–12 raw output
- **Task**: for each sister worktree, capture `git status --short` + `git diff --name-only HEAD~5..HEAD`; for each recent UUID, attempt cwd-inference from last `.jsonl` entries
- **Output**: 5-bullet schema to `reports/sb-parallel-streams-<run-id>/01-recon/concurrent-session-detector.md`
- **Excluded-set integration**: Step 2 now consumes `concurrent-session-detector.sister-worktree.modifieds` AND `concurrent-session-detector.sister-worktree.recent-diff` into the Excluded set
- **New refusal pattern (f)**: orphan-worktree HALT — unrecognized worktree triggers operator confirmation before treating as either current-session or other-session
- **Evidence**: SKILL.md Step 1 section now reads "(4 in parallel)" in the header

### ✅ COMPLETE — SoT-Tied Priority Weight Table (Step 5)

- **Deliverable**: 9-row weight table in [SKILL.md Step 5](../.claude/skills/sb-parallel-streams/SKILL.md) (lines 110–131)
- **Weight 10**: Named in latest `docs/SingleBrain_Handoff_*.md` "Next Steps" / "Outstanding" section
- **Weight 9**: Named as open scope in `PLAN.md` (current branch's bundle spec)
- **Weight 8**: Open row in `docs/SingleBrain_Implementation_Plan.md` (not DONE / DEFERRED)
- **Weight 7**: `docs/SingleBrain_DecisionActionTracker.md` row with `unblock_trigger=2nd_asker` AND 2nd-asker is now (Pre-build Gate machinery per CLAUDE.md ## Vocabulary)
- **Weight 6**: Same Tracker, `unblock_trigger=manual_revisit_date` AND past-due
- **Weight 5**: `reports/INDEX.md` `status=open|in-flight` rows (per `reference_reports_index.md` MEMORY entry)
- **Weight 4**: `docs/SingleBrain_SOP_Deviations.md` active rows
- **Weight 3**: ADR follow-ups in `docs/adr/NNNN-*.md`
- **Weight 1**: Generic leverage rationale (fallback only)
- **Algorithm**: sum weights → highest = rank 1; tie-break by collision-risk (lower wins) then scope (smaller wins); streams with zero SoT-signal score ranked below all SoT-tied streams (NOT dropped — flagged "no SoT signal")
- **Auto-mode-selection**: if `--generative` flag OR any stream scores ≥6, output is `mode: generative` in frontmatter; otherwise `mode: defensive`
- **Evidence**: SKILL.md Step 5 section; SINGLE_BRAIN_NOTES.md "Generative-posture priority weights" sub-section (lines 75–85)

### ✅ COMPLETE — Generative Posture Framing Layer

- **Deliverable**: New `## Generative posture (framing layer)` section in [SKILL.md](../.claude/skills/sb-parallel-streams/SKILL.md) (lines 132–157, between Step 5 and Step 6)
- **Two operating modes explicit**:
  - **Defensive** — "what's safe to work on without colliding" (v1.0 behavior; fires when no strong SoT priority signal)
  - **Generative** — "what's the next priority-aligned isolated workstream that compounds with in-flight work" (new; fires when ≥1 SoT signal ≥6 OR `--generative` flag)
- **Composition pipeline** documented: `/sb-parallel-streams` (gen mode, N options) → operator picks rank-1 → `/sb-autonomous-loop candidate=<slug>` (executes in isolated worktree) → optional `/sb-preflight-receipts` if production-touching
- **Generative-mode output additions**: SoT row cited by name + worktree-economy sequencing factor + explicit Priorities-deferred tail listing streams that would have scored ≥6 BUT failed isolation gate
- **Honest-beats-forced rule retained**: skill outputs `streams_surfaced: 0, mode: generative-but-empty` rather than inventing streams to fill the artifact
- **Evidence**: SKILL.md section "Generative posture (framing layer)" present per `grep -n "^## "` output

### ✅ COMPLETE — Output Schema Extensions (Step 6)

- **Deliverable**: Amended output schema in [SKILL.md Step 6](../.claude/skills/sb-parallel-streams/SKILL.md) (lines 159–220)
- **New frontmatter fields**: `mode:`, `auto_detected_sister_worktrees:`, `auto_detected_recent_sessions:`, `sot_signals_fired:`
- **New per-stream fields**: `SoT-score: <N>` in stream header; `SoT signals tied:` bullet list; `Leverage rationale` MUST cite a specific SoT row by name
- **New tail sections**: `## Priorities-deferred (generative mode only)` (streams blocked by isolation gate but ≥6 SoT score); `## Auto-detected concurrent sessions` (worktrees + UUIDs + IDE count with confidence levels)
- **Recon sub-agent outputs section** now lists 4 files (added `concurrent-session-detector.md`)
- **Evidence**: SKILL.md Output schema fenced code block extended ~40 lines

### ✅ COMPLETE — SINGLE_BRAIN_NOTES.md v2 Substrate Map

- **Deliverable**: [.claude/skills/sb-parallel-streams/SINGLE_BRAIN_NOTES.md](../.claude/skills/sb-parallel-streams/SINGLE_BRAIN_NOTES.md) extended from ~50 to 85 lines (mtime 2026-05-25 16:35)
- **New section: "Concurrent-session auto-detection signals (added 2026-05-25)"** — 6-row signal inventory with per-signal probe commands + confidence ceilings + notes
- **New section: "Auto-detection failure modes + degradation"** — 5 explicit degradation paths so the skill never silently fails
- **New section: "Generative-posture priority weights (Step 5 ranking table)"** — explicit Single Brain → HITL DEV equivalence map (which SB SoT artifact maps to which HITL substrate row); documented for porting clarity
- **Evidence**: SINGLE_BRAIN_NOTES.md line count 85 (was 50); see "## Concurrent-session auto-detection signals (added 2026-05-25)" header

### ✅ COMPLETE — V3 Grep Gate Re-Run Post-Amendment

- **Deliverable**: Verified no new HITL substrate leakage from v1.1 additions
- **Pattern grepped**: `projects/briefs/|projects/skills/|\.claude/audit\.jsonl|/log-decision|/handoff-aios`
- **Matches found**: 6 — all in intentional contexts (provenance annotations like "(HITL provenance: was X)", SINGLE_BRAIN_NOTES.md translation-map rows, canary preamble flagged inactive)
- **Zero load-bearing HITL paths** in active skill instructions
- **Evidence**: Grep run logged this session; all 6 matches classified

---

## Current State Dashboard

| Item | Status | Detail |
|---|---|---|
| `sb-parallel-streams` skill | ⏳ v1.1 UNCOMMITTED | SKILL.md 284 lines + SINGLE_BRAIN_NOTES.md 85 lines — files exist on disk, in available-skills list, NOT yet in git |
| `sb-autonomous-loop` skill | ⏳ v1.0 UNCOMMITTED | Unchanged this session; carried forward from `_LPM_` handoff state |
| `reports/adopt-and-copy-this-tranquil-haven.md` | ⏳ UNCOMMITTED | v1.0 adoption plan + post-Codex reconciliation (mtime 2026-05-25 16:03); not modified this session |
| `feature/wf-11-meet-recording-sync` branch | UNCHANGED | HEAD at `12eb12f`; no commits this session |
| Sister worktree `implement-business-plus-6-12` | ACTIVE | HEAD `9880358 [implement/business-plus-steps-6-12]` — auto-detected by v1.1 sb-parallel-streams |
| U14 Pinecone rotation read-side | ✅ COMPLETE | Carried from `_LPM_` handoff — 5 keys minted, leaked key revoked, MCP config bound |
| U14 write-side (WF-11 credential swap) | ⛔ PENDING | Carried from `_LPM_` handoff — pinecone-n8n-rw key minted but NOT yet swapped into n8n WF-11 |
| `/batch` Phase 2 worker spawn | ⛔ PENDING operator authorization | 16 PRs + closeout per verbatim-substrate-pivot plan |
| Counsel signoff package | ⛔ PENDING operator send | `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md` |
| Uncommitted artifacts | ⏳ PENDING commit sequence | 5 handoffs + 2 skill bundles + CLAUDE.md/PLAN.md/INDEX.md/CONTEXT.md + ~25 reports/ files |
| `docs/adr/` | ✅ LIVE | 0001-pre-build-gate-design.md + 0002-substrate-owns-verbatim-drive-ephemeral.md + README.md |

---

## What's LIVE Right Now

| Workflow / Service | ID | Status | Last Modified |
|---|---|---|---|
| WF-11 Google Meet → BQ → Pinecone | `IVkTrwmXcpuGDu6J` | ACTIVE, 47 nodes, Path Z stable | 2026-05-12 |
| WF-11b Promote | `90AxnfJckVb1X2Z1` | ACTIVE, 18 nodes | 2026-05-08 |
| Pinecone `single-brain` index | (data-plane) | LIVE, fully ready, CAIO knowledge namespaces populated | verified obs 6497–6500 (2026-05-25 LPM) |
| Pinecone MCP server | project-scoped | CONFIGURED, PINECONE_API_KEY bound in `.claude/settings.local.json` | 2026-05-25 LPM |
| `sb-parallel-streams` skill (v1.1) | project-scope | REGISTERED in available-skills list; surfaces with v1.1 description | this session |
| `sb-autonomous-loop` skill (v1.0) | project-scope | REGISTERED in available-skills list (carried from LPM) | 2026-05-25 LPM |
| User-scope `autonomous-loop` skill | user-scope | UNCHANGED (V7 from adoption plan) | 2026-05-22 16:11 (pre-install) |

**Reality check (for next session)**: The v1.1 SKILL.md amendment is **live in the available-skills list** (Claude Code re-scans `.claude/skills/` on each turn) but **NOT in git**. If anything goes wrong, the v1.0 version is reconstructible from commit `12eb12f` history (which referenced the skill bundle but didn't commit it).

---

## Next Session Should Focus On

### 2026-05-26 (Tuesday — immediate)

1. **Commit the v1.1 sb-parallel-streams amendment** (separate commits per CLAUDE.md one-file-per-commit rule):
   - `git add .claude/skills/sb-parallel-streams/SKILL.md` → commit: `docs(skill): sb-parallel-streams v1.1 — auto-detection + Generative posture`
   - `git add .claude/skills/sb-parallel-streams/SINGLE_BRAIN_NOTES.md` → commit: `docs(skill): sb-parallel-streams substrate notes v2 — concurrent-session signals`
   - Acceptance criterion: `git log --since="2026-05-25 16:30" --oneline` shows both commits

2. **Inherit all "Next Session" items from prior handoff** [docs/SingleBrain_Handoff_2026_05_25_LPM_MCP_Config_Fixed.md](SingleBrain_Handoff_2026_05_25_LPM_MCP_Config_Fixed.md) Section 7 verbatim. The v1.1 amendment did NOT supersede or alter any of:
   - U14 write-side (swap WF-11 Pinecone credential to `pinecone-n8n-rw`)
   - Commit all uncommitted artifacts (CLAUDE.md, PLAN.md, INDEX.md, CONTEXT.md, sb-autonomous-loop bundle, 5 handoff docs, ~25 reports/ files)
   - Temp file cleanup (`_tmp_gemini_notes_extracted.txt`)
   - V6 optional dry-invoke of skills

3. **Optional — first real `/sb-parallel-streams` v1.1 dispatch**. The sister worktree `.worktrees/implement-business-plus-6-12` is empirically active; running `/sb-parallel-streams` will now auto-detect it, run the 4th sub-agent against it, and propose SoT-priority-ranked next workstreams that don't collide. Natural smoke test for v1.1 mechanics. Acceptance criterion: produces an inventory at `reports/sb-parallel-streams-2026-05-26-<slug>.md` with `mode: generative` if Step 5 finds ≥1 SoT signal ≥6.

### 2026-05-26 to 2026-05-31 (This week)

4. **Register artifacts in reports/INDEX.md** (blocked on commit sequence above). 10+ new files need INDEX rows including `adopt-and-copy-this-tranquil-haven` for the v1.0+v1.1 install record.

5. **`/batch` Phase 2 worker spawn** — gated on counsel send + U14 write-side + INDEX.md registered (carried from prior handoff).

6. **First real `/sb-autonomous-loop` dispatch** — natural candidate: PR-1 Governance bundle drafting (memory S1360 Next Steps).

---

## Open Items Requiring Stakeholder Attention

(Inherited from prior handoff `_LPM_`; no new items this session.)

| Stakeholder | Item | Effort | Blocker |
|---|---|---|---|
| Josh (operator) | Send counsel signoff package | 5 min | `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md` ready; counsel-review clock starts on send |
| Josh (operator) | Authorize `/batch` Phase 2 worker spawn | 5 min | 16 PRs + closeout per verbatim-substrate-pivot plan; gated on counsel send + U14 write-side |
| Josh (operator) | U14 write-side: swap WF-11 Pinecone credential | 10–15 min | n8n WF-11 (`IVkTrwmXcpuGDu6J`) credential update + test fire + retire legacy |

---

## Session-End State (dense roll-up)

- **Engineering**: `sb-parallel-streams` extended to v1.1 with auto-detection (4 signals) + SoT-priority weighting (9 rows) + Generative/Defensive mode framing; 284-line SKILL.md + 85-line SINGLE_BRAIN_NOTES.md uncommitted.
- **Empirical findings**: Single Brain workspace has 2 active worktrees (verified via `git worktree list`); per-project Claude session-UUID directory contains 20+ recent transcripts with sub-agent burst pattern; v1.1 auto-detection signals all empirically present.
- **Sources of truth**: SoT-priority weight table now formally encoded in skill body — handoff Next Steps weight 10, PLAN.md 9, Implementation Plan 8, DecisionActionTracker 2nd-asker 7, past-due 6, INDEX 5, SOP Deviations 4, ADR follow-ups 3, generic 1.
- **Readiness**: skill registered in available-skills list and surfaces with v1.1 description; runtime-ready but **uncommitted** (state is reconstructible from disk, not from git, until tomorrow's commit sequence).
- **Compliance/Security**: zero touches to production state, n8n workflows, BigQuery, Pinecone control-plane, or credential rotation; pure local skill-file edits.

---

## Next Wake-Up Action

`Next wake-up action: Commit .claude/skills/sb-parallel-streams/SKILL.md + SINGLE_BRAIN_NOTES.md as two separate commits per one-file-per-commit rule, then inherit prior handoff (_LPM_) Section 7 priorities — U14 write-side credential swap is the next highest-leverage operator action.`
