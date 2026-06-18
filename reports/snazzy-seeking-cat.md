---
slug: snazzy-seeking-cat
type: plan
workstream: Skill adoption (substrate translation from HITL DEV)
status: pre-stage
created: 2026-05-24
revised: 2026-05-24 (post co-validate — Codex + self-review converged on over-engineering; plan rewritten to copy-first)
operator: Josh
related:
  - reports/adopt-and-copy-this-tranquil-haven.md  # earlier brief on adopt-skills (project memory 6135-6140)
pre_build_gate: PASS (all 3 YES — both skills earn their existence)
autonomy: L2-plan-only
operator_decisions_2026_05_24:
  g4_ceiling: L2-always-plan-only       # sb-autonomous-loop NEVER auto-executes rollout
  preflight_glue: auto-invoke           # sb-autonomous-loop calls sb-preflight-receipts at G4 when live-surface touched
  skill_scope: project-only             # `.claude/skills/sb-*`, committed with repo
---

# Adopt `parallel-streams` + `autonomous-loop` skills with Single Brain substrate translation

## Context

Josh wants to adopt two HITL DEV skills:

- `parallel-streams` — recommends N collision-safe workstreams when multiple Claude sessions run in parallel. Lives at HITL project-scope (`E:\HITL\HITL DEV\.claude\skills\parallel-streams\SKILL.md` + `references/hot-zone-heuristics.md` + `learnings.md`).
- `autonomous-loop` — executes ONE candidate end-to-end through gates G1 → G2.5 → G4. **Lives at USER-scope** (`C:\Users\ADMIN\.claude\skills\autonomous-loop\SKILL.md` + `references/{lens-prompts,gate-format,overrides-schema,curate-mode}.md` + `learnings.md`). The HITL project-scope dir only has `canary-team-fanout.md` (a 1-week Agent-Teams overlay) + `learnings.md` — NOT a full SKILL.md.

**Why now**: Today alone, three parallel Single Brain workstreams ran simultaneously (G-B Layer-2 v1 closeout, verbatim-substrate-pivot 16-PR plan, adopt-skills brief). Collision-safety is informal; the skills become high-leverage when ≥2 sessions are open.

**Pre-build Gate (per `CLAUDE.md § Vocabulary`)** — fires (verb = "create new skill"). Outcome: PASS, both skills, all 3 YES (re-invoked? business-changes? ≥1 other caller?). Pass through to Priorities 1–6.

## What this plan IS

A **copy-first adaptation**. Preserve the original workflow shape (4-criterion gate, G1/G2.5/G4, 3-recon dispatch, lens fan-out, dry-run worktree). Replace ONLY the HITL-specific substrate refs that would cause runtime errors in Single Brain (e.g., a skill that reads `decisions/log.md` Step 1 errors here — that file doesn't exist).

## What this plan is NOT

- A substrate-governance project. (Earlier draft fell into that trap — flagged by Codex co-validate + self-review converging on "over-engineering.")
- A pre-derivation of every HITL→SB translation. Translations land in the SKILL.md at author-time, sourced from CLAUDE.md + Charter directly. Plan stays short.
- An importer of HITL conventions Single Brain doesn't need (HR-NNN numbering, `.claude/.locks/`, `.claude/audit.jsonl`, voice.md, 200-line ceiling as project rule). Those stay HITL-side.

---

## Translation rule (one sentence)

**At author-time, when porting a HITL SKILL.md, replace any path/rule/file ref that would error at runtime in Single Brain with the closest substrate-existing equivalent; if no equivalent exists, drop the reference and document the drop inline.**

Authoring discipline: every cited path in a finished SKILL.md must exist per `git ls-files` (Karpathy "Surgical changes" + Single Brain R3 "validate against live schema"). The skills themselves carry their own substrate citations; the plan does not pre-derive them.

---

## Files to create

```
.claude/skills/sb-parallel-streams/
  SKILL.md                          # port from HITL parallel-streams/SKILL.md (200 lines source); substrate refs replaced
  references/
    hot-zone-heuristics.md          # port from HITL with SB-specific signals (live n8n WF IDs, BQ schemas, Pinecone namespaces, Drive folder IDs, spine docs)
  learnings.md                      # 5-line starter with fenced-data header

.claude/skills/sb-autonomous-loop/
  SKILL.md                          # port from USER-SCOPE autonomous-loop/SKILL.md (138 lines source); preserve 4-criterion gate + G1/G2.5/G4 structure
  references/
    lens-prompts.md                 # port from user-scope; default lens-set adapted to SB (see decision below)
    gate-format.md                  # port from user-scope; preserve AskUserQuestion shapes verbatim
  learnings.md                      # 5-line starter

.claude/skills/sb-parallel-streams/single-brain-adaptation.md   # one-page note: what was replaced, why, and what was dropped
.claude/skills/sb-autonomous-loop/single-brain-adaptation.md    # same
```

**Total: 8 files** (down from 10 in the rejected draft).

**Files NOT created** (versus earlier draft — explicit drops with rationale):
- `references/discipline-citations.md` ×2 — ceremony; cite inline.
- `references/gate-format.md` for sb-parallel-streams — sb-parallel-streams has no gates (L2 recommend-only); no shapes to extract.
- `references/overrides-schema.md` — HITL feature for cross-project overrides; SB skills are project-scope-only (per operator decision), no override mechanism needed.
- `references/curate-mode.md` — HITL feature; defer until SB has a curated candidate-registry (it doesn't today).

## Files to NOT modify

- `.gitignore` — verify `.claude/skills/*/learnings.md` is NOT gitignored (skills ship with their learnings). Confirm at step 6.
- `reports/INDEX.md` — register this plan slug AFTER skills land + dogfood passes. Per `/sb-closeout` convention, INDEX registration is a closeout action, not authoring.
- `docs/SingleBrain_DecisionActionTracker.md` — zero modifications unless Pre-build Gate fires on a follow-on.
- `docs/adr/`, `docs/SingleBrain_SOP_Deviations.md`, Charter, latest handoff, `CLAUDE.md` — zero writes from this plan or from the skills at runtime.

---

## Build sequence (5 steps, each verifiable)

### Step 1 — Confirm authoring context (≤10 min)

Read in this order at author-time:
1. `CLAUDE.md` (substrate + Vocabulary + Single Brain Operations + Coding Behavior sections)
2. `docs/SingleBrain_Substrate_Charter_v0.md` (Charter §1 substrate-vs-lens for gate criterion 5)
3. `docs/SingleBrain_DecisionActionTracker.md` (status enum)
4. latest `docs/SingleBrain_Handoff_YYYY_MM_DD.md` (active workstreams = the "hot zones")
5. `reports/INDEX.md` (enums)
6. `.claude/skills/sb-preflight-receipts/SKILL.md` (will be invoked by G4)
7. `.claude/skills/n8n-workflow-validator/SKILL.md` (may be invoked at fanout)
8. existing `.claude/skills/sb-*/SKILL.md` headers (style match)
9. HITL source: `E:\HITL\HITL DEV\.claude\skills\parallel-streams\` (full directory)
10. user-scope source: `C:\Users\ADMIN\.claude\skills\autonomous-loop\` (SKILL.md + 4 references — NOT the HITL canary)

Done-check: all 10 paths exist per `git ls-files` or filesystem; if any source file moved/disappeared, halt and surface to operator.

### Step 2 — Author `sb-parallel-streams`

Port `E:\HITL\HITL DEV\.claude\skills\parallel-streams\SKILL.md` (200 lines) with surgical replacements at runtime-broken refs:

- HR-007/008/010/014/018/004 → cite the load-bearing rule from CLAUDE.md or Karpathy by name (e.g., "Karpathy Surgical changes" not HR-008). HR-010 (untrusted-data fence) survives verbatim as a skill-internal rule — it's a primitive Single Brain doesn't have and is necessary.
- `decisions/log.md` → `docs/adr/NNNN-*.md` (skill never writes; surfaces ADR-candidate findings as follow-up)
- `references/hard-rules.md` → drop; cite CLAUDE.md sections directly
- `references/glossary.md` → drop; cite Charter §1 directly
- `references/voice.md` → drop (skip reason documented in `single-brain-adaptation.md`)
- `context/priorities.md` → latest handoff + canonical plan slug from INDEX
- `projects/skills/parallel-streams/<run-id>/01-recon/` → `active/verification/skills/sb-parallel-streams/<run-id>/01-recon/`
- `.claude/.locks/` halt-trigger → substitute: `git worktree list` shows active worktrees + grep `active/verification/preflight-receipts-*-Apply-*.json` for in-flight applies
- `.claude/audit.jsonl` last-50 paths → `git log --since="3 days ago" --name-only` + n8n_executions for any WF in candidate scope
- `wise-lobster four-objective stack` → "active workstreams per latest handoff" (dynamic, not hardcoded)
- Sub-agent type: HITL uses `Explore`; SB substitutes `general-purpose` per memory `feedback_explore_subagent_write_restriction` (Explore lacks Edit/Write — recon sub-agents must write reports). Document inline.

Hot-zone heuristics get a rewritten weighted-signal table at `references/hot-zone-heuristics.md`. Source signals (HITL): markdown spine + audit.jsonl + locks. Replacement signals (SB):

| Signal | Weight |
|---|---|
| n8n WF ID in scope is in-flight (per `n8n_executions` last hour) | block |
| `active/verification/preflight-receipts-*-Apply-*.json` exists for candidate's WF | block |
| Canonical spine in candidate writes (CLAUDE.md, Charter, Implementation Plan, Tracker, SOP Deviations, ADR dir, INDEX.md) | block |
| `git status --short` paths in candidate | 10 |
| BQ table schema mutation (`tables.patch`, `ALTER TABLE ADD COLUMN`) | 10 |
| Production WF ID (WF-01/11/12/13) modification | 10 |
| Pinecone namespace upsert/delete | 8 |
| Drive folder ID write (`files.update`, `permissions.create`, `transferOwnership`) | 8 |
| `git log --since="3 days ago" --name-only` includes candidate paths | 5 |
| Tracker row `status=in-flight` cites candidate scope | 8 |
| INDEX.md plan with `status ∈ {active, in-flight}` cites candidate scope | 6 |
| Substrate matrix cell `[F-Sub]`/`[I-Sub]`/`[A-Sub]`/`[CG-Sub]` mutation | 6 |
| Plain `.md` plan in `reports/` (lens-level draft) | 1 |

Done-check: `wc -l` ≤200 SKILL.md body; every cited path exists per `git ls-files`; no `HR-` substring; no `.claude/audit.jsonl` substring; no `decisions/log.md` substring.

### Step 3 — Author `sb-autonomous-loop`

Port `C:\Users\ADMIN\.claude\skills\autonomous-loop\SKILL.md` (138 lines) with replacements:

- Preserve **exactly**: 4-criterion gate, G1/G2.5/G4 structure (G2.5 conditional-on-conflict, not always-on), Step 1–7 sequence, run-brief layout, Red-Flags table, --fanout-n cap at 5.
- `projects/briefs/autonomous-loops/<run-id>/` → `active/verification/skills/sb-autonomous-loop/<run-id>/`
- HITL DEV workspace detection block → SB workspace detection (presence of `docs/SingleBrain_Substrate_Charter_v0.md` AND `docs/SingleBrain_DecisionActionTracker.md`); reads CLAUDE.md + Charter + latest handoff
- `references/hard-rules.md`, `references/voice.md` reads → drop; cite CLAUDE.md inline
- Denylist (criterion 1): `decisions/log.md`/`CLAUDE.md`/`MEMORY.md`/`references/voice.md`/`references/hard-rules.md` → SB equivalent: `CLAUDE.md`, `docs/SingleBrain_Substrate_Charter_v0.md`, `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_DecisionActionTracker.md`, `docs/SingleBrain_SOP_Deviations.md`, `docs/adr/**`, `reports/INDEX.md`, `.secrets/`, `*credentials*`, `*token*`, project Pinecone API keys
- G4 rollout: per operator decision 2026-05-24, **L2 always** — `approve` produces `06-rollout-plan.md` for operator to execute, not auto-merge. The HITL `approve → merge worktree → delete` flow stays, BUT the merge step writes a plan-file, not executes the merge. Document this divergence prominently in `single-brain-adaptation.md`.
- G4 preflight glue: per operator decision, when criterion-5 weight ≥ block-or-10 (live-surface touched), auto-invoke `sb-preflight-receipts` and emit the 9-receipt JSON into the run dir BEFORE G4 prompt. G4 prompt then shows receipts pass/fail alongside the dry-run signal.
- Lens prompts default: HITL has a universal template + diverse-angle. Single Brain default lens-set adapted from CLAUDE.md R1/R2/R3/R7 + adversarial:
  - For non-production candidates (markdown-only, doc edits, scratch artifacts): N=3, lens-set = `{adversarial, simplicity-check (Karpathy), scope-fit}`. R3 + R7 omitted (no MCP payload, no PII surface).
  - For production-touching candidates (any WF mutation, BQ DML, Pinecone upsert, Drive ACL, transcript content): N=4–5, lens-set = `{r1-code-mechanics, r2-staff-plan, r3-pre-apply-mcp, adversarial}` + R7 mandatory if PII/CalECPA surface touched.
  - Criterion-5 weights determine which lens-set fires. Document the rule in `lens-prompts.md`.
  - **Per Codex review feedback: defaults are starting points; operator can override at G2.5 selection time.**
- ADR draft at approve-step (HITL feature) → preserved: G4 approve surfaces `If ADR-worthy, run /log-decision now and paste this draft: <title> | <rationale>`. SB equivalent: `If load-bearing per CLAUDE.md § Pre-build Gate A2 path, write ADR at docs/adr/NNNN-<topic>.md and link Tracker row.` Operator runs; skill does not auto-write.

Done-check: `wc -l` ≤140 SKILL.md body (preserve source's tightness); no auto-write paths to spine; 4-criterion gate appears verbatim in every sub-agent prompt (per HITL hard rule); --fanout-n cap respected.

### Step 4 — Author `single-brain-adaptation.md` for each skill (one page each)

What was replaced (3–5 most load-bearing substitutions), what was dropped (with reason: "Single Brain has no `decisions/log.md` substrate; ADR writes go to `docs/adr/` by operator only"), what diverges from source ("G4 = L2-plan-only here vs. L4-on-approval in HITL source"). Plain prose, ≤80 lines each. Future author returning to update either skill reads this file first to know what's safe to merge from upstream.

### Step 5 — Lightweight validation (per Codex's "validation" framing — no dogfood, no INDEX, no sb-eow integration)

- `git ls-files` confirms every cited path in both SKILL.md files exists, OR is a planned-output-path the skill creates at runtime (the `active/verification/skills/sb-*/<run-id>/` tree).
- `grep -E "HR-|decisions/log\\.md|references/(hard-rules|voice|glossary)\\.md|\\.claude/\\.locks|\\.claude/audit\\.jsonl|wise-lobster" .claude/skills/sb-parallel-streams/ .claude/skills/sb-autonomous-loop/` returns ZERO matches (proves translation, not copy).
- Each skill loads via Claude Code's skill loader without parse errors (`Skill` tool invocation lists them).
- Frontmatter passes the skill-creator's CSO test: `description` starts with "Use when…", third person, ≤500 chars, no workflow-summary leak.
- Per CLAUDE.md `## Git Commit Rules`: one commit per file. 8 commits total (no bundling). Push to current branch (`feature/wf-11-meet-recording-sync`).

### Step 6 — (Optional, separate session) Dogfood

NOT part of authoring. Defer to next parallel-session scenario. Operator invokes `/sb-parallel-streams` against a real scenario, observes output, iterates. Likewise `/sb-autonomous-loop`. Outcomes append to each skill's `learnings.md`. Per Codex: "do not require dogfood for skill creation; that's downstream adoption."

### Step 7 — (Optional, on next `/sb-closeout`) INDEX.md row + Tracker check

When `/sb-closeout` runs against this plan slug, it will register the row in INDEX.md (per existing skill behavior) + flag any orphan/drift. Substrate-extension awareness: `active/verification/skills/**` is new under `active/verification/` (previously only probes/fixtures/apply-results). If `/sb-closeout` Pre-build Gate Priority-0 flags this as a new primitive, surface to operator; otherwise pass.

---

## Open question (carried from earlier round; operator decisions already locked above)

The three originally open questions (G4 ceiling, preflight glue, scope) were answered 2026-05-24 — locked in frontmatter. No remaining open questions.

---

## Risks

| Risk | Mitigation |
|---|---|
| User-scope `autonomous-loop` SKILL.md is read at author-time but lives outside the SB repo; if Josh's machine state changes, future authoring re-port can't find source | Document the source path in `sb-autonomous-loop/single-brain-adaptation.md` so future author knows it lives at user-scope. |
| Lens-set default split (production vs non-production) is novel — not in HITL source | Document the rule + criterion-5 trigger in `lens-prompts.md`; mark as SB-specific divergence in `single-brain-adaptation.md`. Operator can override per-run. |
| Worktree-on-Windows path issues | HITL is also Windows; pattern proven. Carry the `2026-05-22` learning verbatim (explicit rm of rolled-out artifact before `git worktree remove`). |
| `active/verification/skills/**` is a new substrate sub-tree | Step 7 surfaces to `/sb-closeout` Pre-build Gate; if flagged, document the extension in Tracker. Substrate-extension awareness, not a blocker. |
| `sb-` prefix may be unnecessary | Locked to project-scope per operator decision; `sb-` matches convention. Not load-bearing — rename later if needed. |

---

## Co-validate findings (record of reviews against earlier draft, 2026-05-24)

**Codex staff-engineer review** (raw, summarized):
1. Doesn't actually satisfy original request — turns "port two skills" into substrate-governance project
2. Source inventory incomplete — `autonomous-loop/SKILL.md` not listed as required read (verified: lives at user-scope, fixed in this revision)
3. Over-translates before understanding — assumes HITL refs nonsensical, rewrites whole concepts
4. Invents SB conventions as if they exist — `active/verification/skills/**`, soft 200-line ceiling, SR-010, live-surface scoring, G1/G2/G3/G4 (actual structure is G1/G2.5/G4), mandatory lens defaults
5. Confuses creating skills with operationalizing them — dogfood + sb-eow + INDEX bundled into authoring

**Self-review (independent)**:
1. Over-engineering: 10 files for what's structurally a substrate-translation port
2. Re-derives substrate knowledge in plan instead of in SKILL.md (creates third source of truth that drifts)
3. Lens-set defaults wrong for non-production candidates (forces 5-lens fan-out on doc-edits)
4. 200-line ceiling asserted as soft norm without precedent in SB
5. Pre-build Gate re-test (Step 11) hand-wavy — should fire on `active/verification/skills/` extension specifically

**Convergent (4 findings, all ACCEPTED):** over-engineering, premature pre-translation, lens defaults wrong for non-prod, invented conventions without need.

**Codex-only ACCEPTED:** source inventory gap (verified by re-checking — `autonomous-loop/SKILL.md` is at user-scope, not in HITL project dir); authoring-vs-operationalization conflation.

**Self-only ACCEPTED:** `active/verification/skills/**` substrate-extension awareness.

**OVERRIDE Codex on:** "one or two skills" framing — user's request was explicit two; not negotiable. Translation IS load-bearing for runtime correctness (HITL refs DO break in SB) but Codex correctly insists it happen at author-time in the SKILL.md, not pre-derived in a plan body.

This rewrite implements all accepted findings. File count: 10 → 8. Plan body: scoped to authoring sequence, not substrate-governance. Substrate translation: deferred to SKILL.md author-time with a single explicit rule. `sb-autonomous-loop` re-grounded on the actual 138-line source structure (G1/G2.5/G4, 4-criterion gate) not my invented G1/G2/G3/G4 + 5-criterion overlay.
