# SINGLE_BRAIN_NOTES — sb-parallel-streams

Sidecar mapping HITL DEV substrate (skill provenance) to Single Brain substrate (runtime resolution). Authoritative for path resolution; supersedes any HITL path written in SKILL.md or references/.

**Provenance**: HITL DEV `parallel-streams` skill, sourced from `E:\HITL\HITL DEV\.claude\skills\parallel-streams\` on 2026-05-24. Adoption plan: `reports/adopt-and-copy-this-tranquil-haven.md`. Operator: josh@chiefaiofficer.com.

**Patch strategy** (per Codex C3 critique): execution-gating paths translated inline in SKILL.md; discipline language (HR-NNN rule references, voice.md cross-refs, HITL-named ADR IDs) left as inert provenance markers.

## Substrate translation map

| HITL DEV reference | Single Brain equivalent | Patched in SKILL.md? |
|---|---|---|
| `decisions/log.md` (last 5 ADR tail) | `docs/adr/` (newest 5 files) | Yes — First-actions step 6 |
| `.claude/audit.jsonl` (last 50 lines) | `git log --since="3 days ago" --name-only` + MEMORY observation tail | Yes — First-actions step 7, Step 1 sub-agent 3 inputs, hot-zone-heuristics.md weight table |
| `references/hard-rules.md` (HR-007/008/010/014/018) | `CLAUDE.md` narrative discipline; no HR-NNN numbering in Single Brain | No — discipline labels inert, kept as provenance |
| `references/glossary.md` | `CLAUDE.md ## Vocabulary` section | First-actions step 4 reads it if present, otherwise no-op; CLAUDE.md ## Vocabulary is canonical glossary |
| `references/voice.md` | None (no Single Brain external-voice substrate) | Skill explicitly skips per Step 7 of First-actions |
| `context/priorities.md` | Latest `docs/SingleBrain_Handoff_YYYY_MM_DD.md` + `PLAN.md` + `docs/SingleBrain_Implementation_Plan.md` | Yes — Step 1 sub-agent 2 leverage rationale, Step 5 ranking |
| `projects/skills/parallel-streams/<run-id>/01-recon/` | `reports/sb-parallel-streams-<run-id>/01-recon/` | Yes — Step 1 dispatch path, Outputs section |
| `projects/skills/parallel-streams/<date>-<slug>.md` | `reports/sb-parallel-streams-<date>-<slug>.md` | Yes — Step 6, Outputs |
| `.claude/.locks/*` | None (Single Brain has no lock substrate); forward-compat check kept | No — runtime check via `git status` proxy |
| `.scratch/*resume-marker*` / `*workflow-state*` | `reports/_tmp_*` glob + MEMORY tail (in-flight observations) | Yes — Step 1 sub-agent 3 inputs |
| HITL spine (`CLAUDE.md`/`MEMORY.md`/`decisions/log.md`/`references/voice.md`/`references/hard-rules.md`/`references/glossary.md`) | Single Brain spine: `CLAUDE.md`, `PLAN.md`, latest `docs/SingleBrain_Handoff_*.md`, `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_SOP_Deviations.md`, `docs/SingleBrain_DecisionActionTracker.md`, `docs/SingleBrain_Substrate_Charter_v0.md`, `reports/INDEX.md`, MEMORY system path | Yes — Step 2 Excluded set, Red Flags |
| `/parallel-streams` slash trigger | `/sb-parallel-streams` slash trigger | Yes — frontmatter `name:`, Trigger section |
| `/autonomous-loop` hand-off | `/sb-autonomous-loop` hand-off | Yes — Refusal patterns, Step 6 hand-off bullet, Boundary table |
| `/handoff-aios` skill ref | `session-handoff` skill | Yes — Boundary table |
| `CLAUDE.md ## Skill evolution loop`, `## Token discipline`, `## Memory discipline`, `## This horizon` | Single Brain CLAUDE.md does not have these sections by name; closest: `## Single Brain Operations`, `## Vocabulary`, `## Coding Behavior (Karpathy Principles)` | No — cross-refs kept as HITL provenance; reader treats as narrative discipline reminders |
| HR-007 (200-line skill body ceiling) | Single Brain has no enforced ceiling; sb-* skills (sb-assess, sb-closeout) freely exceed 200 lines | Discipline label kept; not enforced |
| HR-008 (no invented file paths) | Single Brain narrative discipline (CLAUDE.md ## Coding Behavior: "No invented file paths") | Discipline label kept; semantically equivalent |
| HR-010 (untrusted-data fence) | Single Brain narrative discipline (general LLM safety; not formally numbered) | Discipline label kept; technique still valid |
| HR-014 (gitignored output substrate) | Single Brain `reports/` is git-tracked (NOT gitignored). Outputs go to `reports/sb-parallel-streams-*/` and ARE committed via `/sb-closeout` workflow. | Patched in Hard rules section (line 168) |
| HR-018 N/A (internal artifact) | Same in Single Brain (internal artifact) | Kept as-is |

## Empirically-verified Single Brain substrate files at install time (2026-05-24)

- `docs/adr/` exists with `0001-pre-build-gate-design.md`, `0002-substrate-owns-verbatim-drive-ephemeral.md`, `README.md` — translation row for `decisions/log.md` is sound.
- `docs/SingleBrain_Handoff_2026_05_24.md` exists (uncommitted; latest handoff)
- `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_DecisionActionTracker.md`, `docs/SingleBrain_SOP_Deviations.md`, `docs/SingleBrain_Substrate_Charter_v0.md` all exist (tracked)
- `PLAN.md`, `CLAUDE.md`, `reports/INDEX.md` all exist (tracked)
- MEMORY system: `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\` with `MEMORY.md` index

## Concurrent-session auto-detection signals (added 2026-05-25)

Added in v2 of this skill (post-install amendment per operator request) to support Generative-posture framing. Empirically verified on Single Brain workspace at amendment time:

| Signal | Probe command | What it detects | Confidence ceiling | Notes |
|---|---|---|---|---|
| Sister worktrees | `git worktree list` from workspace root | Active concurrent worktrees besides the current one. Empirically at amendment time: 2 worktrees — main on `feature/wf-11-meet-recording-sync` + sister at `.worktrees/implement-business-plus-6-12` on `implement/business-plus-steps-6-12`. | HIGH | Gold signal. Always run as First-actions step 9. |
| Per-worktree hot files | `git -C <worktree-path> status --short` + `git -C <worktree-path> diff --name-only HEAD~5..HEAD` | The files that sister-worktree is actively touching | HIGH | Feeds Excluded-set via concurrent-session-detector sub-agent |
| Recent Claude session UUIDs | `ls C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/*.jsonl` sorted by mtime, top 5 | Per-project Claude session transcript files. Each UUID = one Claude Code session in this workspace. Many recent UUIDs = many concurrent or recently-active sessions. | MEDIUM | Distinguish current vs concurrent by mtime delta (current = mtime in last 60s) |
| Sub-agent transcript bursts per UUID | `ls C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/<uuid>/subagents/agent-*.jsonl` | Count of sub-agent dispatches per session. Burst (>5 in 30 min) = active heavy-fan-out session. | MEDIUM → HIGH | Burst presence raises confidence one level |
| Inferred cwd per UUID | Read last entries of session `.jsonl` for tool-call cwd / `Bash` working dir | Maps session UUID → likely workstream / branch / worktree | LOW–MEDIUM | Best effort; user may have cd'd around mid-session |
| IDE process count | `tasklist | findstr /I "Code.exe Antigravity"` OR PowerShell `Get-Process` | Forward-compat: many Code.exe processes hint at multiple IDE windows; can't bind to workspace without window-title introspection (not available) | LOW | Tie-breaker only |

### Auto-detection failure modes + degradation

- **Worktree command fails** (rare; only if git binary missing): step 9 skipped, log "git worktree list unavailable" to recon dir, fall through to steps 10–12.
- **No recent session files** (fresh workspace or session-dir disabled): step 10 returns empty list, no MEDIUM-confidence candidates from this signal. Still safe.
- **No sub-agent transcripts** (lightweight workspace): step 11 returns zero bursts. Sister-worktree signals from step 9 remain authoritative.
- **Process tasklist fails** (rare; only on locked-down Windows): step 12 skipped, tie-breaker unavailable. Other signals still resolve most cases.
- **All four signals return zero candidates**: refusal pattern (a) fires — surface what was tried + ask operator to either provide info or accept "single-session, proceed in defensive collision-avoidance mode."
- **Sister worktree found but unrecognized by operator**: refusal pattern (f) fires — orphan-worktree HALT until operator identifies the owner (may be unsalvaged in-progress work).

### Generative-posture priority weights (Step 5 ranking table)

The SoT-tied priority weights (10/9/8/7/6/5/4/3/1) in SKILL.md Step 5 are **Single Brain-specific**, not portable to HITL DEV's substrate. They map to:
- Weight 10: `docs/SingleBrain_Handoff_*.md` "Next Steps" section (highest authority per CLAUDE.md "always read the LATEST handoff first")
- Weight 9: `PLAN.md` current-branch bundle spec (active workstream definition)
- Weight 8: `docs/SingleBrain_Implementation_Plan.md` open rows (drift surface per `/sb-closeout` Phase 2)
- Weight 7: `docs/SingleBrain_DecisionActionTracker.md` Pre-build Gate `unblock_trigger=2nd_asker` rows (Single Brain-specific machinery per CLAUDE.md ## Vocabulary)
- Weight 6: same Tracker, `manual_revisit_date` past-due
- Weight 5: `reports/INDEX.md` `status=open|in-flight` rows (per `reference_reports_index.md`)
- Weight 4: `docs/SingleBrain_SOP_Deviations.md` active rows
- Weight 3: ADR follow-ups in `docs/adr/NNNN-*.md`
- Weight 1: Generic leverage rationale (fallback only)

HITL DEV equivalents would re-map these weights to `decisions/log.md`, `context/priorities.md`, etc. Documented for porting clarity; not needed for Single Brain operation.

## Future ports

If HITL DEV's parallel-streams evolves upstream, the recommended porting workflow is:
1. Diff the HITL DEV upstream against the version named in section "Provenance" above.
2. For each upstream change, decide: substrate-bound (re-translate via this map) vs discipline-only (copy verbatim).
3. Update this notes file with new substrate rows if HITL adds substrate Single Brain lacks (e.g., new lock substrate, new audit log shape).
4. Bump the "Provenance" timestamp.
