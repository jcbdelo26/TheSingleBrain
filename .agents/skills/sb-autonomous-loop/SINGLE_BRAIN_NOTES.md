# SINGLE_BRAIN_NOTES — sb-autonomous-loop

Sidecar mapping HITL DEV / user-level autonomous-loop substrate to Single Brain substrate. Authoritative for path resolution; supersedes any HITL path written in SKILL.md or references/.

**Provenance composite**:
- **Base skill bundle** (SKILL.md + references/ except canary): sourced from `C:\Users\ADMIN\.claude\skills\autonomous-loop\` (user-scope) on 2026-05-24. The user-scope skill is the canonical full bundle that HITL DEV's project shard layers on top of.
- **HITL DEV project shard** (canary-team-fanout.md + learnings calibration): sourced from `E:\HITL\HITL DEV\.claude\skills\autonomous-loop\` on 2026-05-24. The operator-named source path in the adoption request.

**Operator decision**: skill installed at project scope as `sb-autonomous-loop` (namespaced) — does NOT shadow the existing user-scope `/autonomous-loop`, which continues to work everywhere unchanged. Inside Single Brain, prefer `/sb-autonomous-loop` for Single Brain-aware substrate behavior; outside Single Brain, use `/autonomous-loop`.

**Adoption plan**: `reports/adopt-and-copy-this-tranquil-haven.md`. Operator: josh@chiefaiofficer.com.

**Patch strategy** (per Codex C3 critique): execution-gating paths translated inline in SKILL.md + curate-mode.md + overrides-schema.md; discipline language (HR-NNN rule references, HITL-named ADR IDs, `/log-decision` slash-command ref) left as inert provenance markers.

## Substrate translation map

| HITL/user-level reference | Single Brain equivalent | Patched in which file? |
|---|---|---|
| `name: autonomous-loop` (frontmatter) | `name: sb-autonomous-loop` | SKILL.md frontmatter |
| Workspace detection: `references/hard-rules.md AND decisions/log.md` | Single Brain detection: `CLAUDE.md` contains "Single Brain Operations" AND `docs/SingleBrain_Handoff_*` files exist | SKILL.md First-actions step 4 |
| `references/voice.md` read (HITL workspace) | N/A (no Single Brain external-voice substrate); read skipped | SKILL.md First-actions step 4 |
| 4-criterion denylist (HITL): `decisions/log.md`, `CLAUDE.md`, `MEMORY.md`, `references/voice.md`, `references/hard-rules.md`, `.secrets/`, `*credentials*`, `*token*` | 4-criterion denylist (Single Brain): `PLAN.md`, `CLAUDE.md`, latest `docs/SingleBrain_Handoff_*.md`, `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_SOP_Deviations.md`, `docs/SingleBrain_DecisionActionTracker.md`, `docs/SingleBrain_Substrate_Charter_v0.md`, `reports/INDEX.md`, MEMORY system path, `.secrets/`, `*credentials*`, `*token*` | SKILL.md 4-criterion gate criterion 1 |
| Default registry path `projects/briefs/autonomous-loops/loop-candidates.md` | Default registry path `reports/loop-candidates.md` (lazy-created on first invocation per Pre-build Gate) | SKILL.md Step 1, references/overrides-schema.md |
| Bounded scan locations: skill `learnings.md` >50 lines, derived index files (e.g., `decisions/index.md`), POV substrate gap TODOs, gitignored brief directories | Bounded scan locations: skill `learnings.md` >50 lines, derived index files (e.g., `reports/INDEX.md` orphan rows per `/sb-closeout` Phase 2 step 7), `docs/adr/` cluster-drift, MEMORY-named POV substrate gaps | SKILL.md Step 1 |
| Run-brief output base: `<project>/projects/briefs/autonomous-loops/<run-id>/` | Run-brief output base: `reports/autonomous-loops/<run-id>/` | SKILL.md Step 1 + Run-brief layout, references/curate-mode.md Steps 1/2/4 |
| `/log-decision` slash-command at G4 approve (ADR draft) | Direct file write at `docs/adr/NNNN-<topic>.md` (Single Brain convention; ADR substrate is lazy-created per CLAUDE.md and now has 0001 + 0002 baseline) | SKILL.md Step 6 approve bullet, references/curate-mode.md Step 6 |
| Learnings target: `<project>/.claude/skills/autonomous-loop/learnings.md` (project shard) OR `~/.claude/skills/autonomous-loop/learnings.md` (user-level) | Learnings target: `.claude/skills/sb-autonomous-loop/learnings.md` (project, this skill) — namespaced; also reads `~/.claude/skills/autonomous-loop/learnings.md` (cross-project taste corpus) at curate-mode | SKILL.md Step 7, references/curate-mode.md Step 3 |
| HR-010 fence in learnings.md | Same fence pattern; valid LLM safety discipline | learnings.md framing block kept |
| HITL ADR `2026-05-22-autonomous-loop-karpathy-simplification` | Single Brain equivalent: not authored. The simplification predates the Single Brain port; Single Brain inherits the post-simplification skill state. Re-evaluation would require new ADR at `docs/adr/NNNN-*.md`. | references/curate-mode.md, references/lens-prompts.md, references/overrides-schema.md (all preserve HITL ADR ID as historical provenance) |
| Slash trigger `/autonomous-loop` | Slash trigger `/sb-autonomous-loop` (namespaced; does NOT shadow user-scope) | SKILL.md frontmatter, Mode dispatch reference |
| `/highest-leverage-next` cross-skill reference | Kept; also adds `/sb-assess` as the Single Brain-specific recommend-one sibling | SKILL.md Boundary table, Hard refusals "policy call" fallback |
| `canary-team-fanout.md` (HITL DEV active 2026-05-22 → 2026-05-29) | Carried as reference pattern only; canary references HITL substrate (`.claude/.hooks-enabled`, `.claude/audit.jsonl`, HITL ADR) that does not exist in Single Brain. Resurrection requires substrate-row additions to this notes file. | canary-team-fanout.md preamble block |

## Empirically-verified Single Brain substrate files at install time (2026-05-24)

- `docs/adr/` exists with `0001-pre-build-gate-design.md`, `0002-substrate-owns-verbatim-drive-ephemeral.md`, `README.md` — translation row for `/log-decision` → direct `docs/adr/NNNN-*.md` write is sound.
- All Single Brain spine docs verified present (see sb-parallel-streams SINGLE_BRAIN_NOTES.md for full list).
- User-scope `autonomous-loop` skill at `C:\Users\ADMIN\.claude\skills\autonomous-loop\` is unmodified by this install (V7 of adoption plan).

## Pre-Gate (Pre-build Gate per CLAUDE.md ## Vocabulary)

Operator override: skill installation directed by operator. Pre-build Gate's 3 questions are operator-acknowledged-and-passed:
1. "Worth answering more than once?" — YES; the loop pattern is reusable across candidates.
2. "Does the answer change as the business changes?" — YES (substrate-level concern); per CLAUDE.md the autonomous loop pattern is durable.
3. "≥1 future caller other than operator-of-the-moment?" — YES (future Claude sessions in Single Brain).

All three YES → install architecturally justified. No Tracker row needed; no ADR needed at install time. (An ADR would be authored later if the skill's usage pattern in Single Brain proves load-bearing and worth promoting.)

## Future ports

If user-scope `autonomous-loop` evolves upstream:
1. Diff user-scope against the version named in section "Provenance composite" above.
2. For each upstream change, decide: substrate-bound (re-translate via this map) vs discipline-only (apply verbatim).
3. Update this notes file with new substrate rows if user-scope adds substrate Single Brain lacks.
4. Bump the "Provenance composite" timestamp.

If HITL DEV `autonomous-loop` shard evolves (canary-team-fanout.md amendments, new learnings entries):
1. Diff HITL DEV shard against current canary-team-fanout.md preamble timestamp.
2. Apply same provenance treatment: copy with preamble marking it inactive in Single Brain unless substrate translation makes it operable.
