---
name: sb-closeout
description: Use when a development branch, plan from reports/, or workstream phase has just finished and the project's source-of-truth docs (handoff, EOW, Implementation Plan, SOP Deviations, MEMORY index) need synchronizing before moving to the next workstream. Triggers on phrases like "close out this plan", "wrap up branch", "finished WF-NN", "post-plan sync", "/sb-closeout".
---

# Single Brain — Plan/Branch Closeout + Next-Best-Action

## Overview

Closes out a finished plan or development branch by syncing the project's distributed sources of truth in a single coordinated pass and recommending the single next best course of action with tradeoffs and prerequisites.

**Core principle:** Sync the SoT wave first; recommend forward motion second; never auto-commit, never override a stale Implementation Plan silently.

This skill fills the gap between `superpowers:finishing-a-development-branch` (git merge/PR decisions only — does not touch docs) and `session-handoff` (state capture only — does not recommend forward motion).

## When to Use

- A plan in `reports/*.md` reached its done state (review rounds done, apply landed, or scope completed)
- A development branch is about to merge and you need the docs synced before the merge commit
- A phase milestone closed (e.g., "Phase C closure confirmed", "Path D pilot complete")
- Before pivoting to a new workstream and you need to bookmark current state with a recommended next move
- Phrase triggers: "close out", "wrap up", "what's next now that X is done", "finished WF-NN"

**When NOT to use:**
- Mid-session checkpoint → use `TodoWrite`
- Friday weekly roll-up → use `/sb-eow`
- Forward-state capture without recommendation → use `/handoff`
- Non-technical PTO briefing → use `/sb-clarity`
- Git merge/PR/discard decisions → use `superpowers:finishing-a-development-branch`

## Core Pattern (4 phases)

```
Detect  →  what just finished, what's in working tree
Sync    →  handoff, EOW patch (or new on Friday), Implementation Plan drift, SOP Deviations, MEMORY
Assess  →  apply the priority algorithm to surface 1 primary + 2 alternative next actions
Report  →  recommendation block + per-file commit-message sequence (surface only, no auto-commit)
```

## Workflow

### Phase 1 — Detect

1. Read the most recent `docs/SingleBrain_Handoff_*.md` in full (it's the authoritative current-state baseline).
2. Run `git log --since="<date of latest handoff>" --oneline` and `git status --short` to enumerate what's changed since the prior handoff.
3. Read the working-tree `reports/*.md` files modified most-recently (sorted by mtime, last 3). Identify which one is the "just-finished plan" — typically the file the user references in their closeout invocation, or the most recently modified non-superseded plan.
4. Determine completion type: was a plan **authored**, **applied**, or **closed-out** (multiple review rounds + apply + verification)? This affects which SoT files need touching.

### Phase 2 — Sync (in this order, never skip a check)

For each SoT file, perform the listed action. Surface what was done; do NOT auto-commit.

1. **Handoff** (`docs/SingleBrain_Handoff_YYYY_MM_DD.md`)
   - Invoke the `session-handoff` skill via the Skill tool. Do not duplicate its file-creation logic.
   - The new handoff captures the just-finished plan in Session Work, current dashboard state, and a placeholder for "Next Session Should Focus On" that Phase 4 (Report) will populate.

2. **EOW** (`docs/SingleBrain_EOW_*.md`) — Friday-cadence-only regeneration
   - If today is Friday → invoke the `sb-eow` skill (full regeneration).
   - If today is NOT Friday → patch the most recent EOW's "Weekly Delta" / "What Was Built" section in place with one bullet for the just-finished plan. Do NOT regenerate. Preserves the Friday-rhythm contract that PTO briefings depend on.
   - If no EOW exists yet → skip; flag in the Report phase that an EOW is overdue.

3. **Implementation Plan** (`docs/SingleBrain_Implementation_Plan.md`) — drift surface
   - Read the file's phase-status sections (e.g., "Phase 1 status", "Phase 2 status").
   - Compare each claimed status against the new handoff's Current State Dashboard and What's LIVE table.
   - For each conflict: emit a `### Drift detected` block listing both values, both source files, and a proposed patch. Ask the user to confirm before applying. Never silently overwrite.

4. **SOP Deviations** (`docs/SingleBrain_SOP_Deviations.md`) — scan + propose
   - Diff the just-finished plan against SOP-deviation signals: out-of-band Slack channel posts, non-canonical auth scopes, billing-tier shortcuts, hard-coded ID fallbacks, skipped review rounds, scope reductions vs. original spec.
   - For each detected signal: draft an entry (who/when/why/compensating-control) and ask the user to confirm before appending. Never auto-append.
   - If no signals detected: state explicitly "No new SOP deviations detected" — silence is not the same as a clean scan.

5. **MEMORY** (`C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\`)
   - Read `MEMORY.md` index. Check whether the just-finished plan already has a memory entry.
   - If absent: write a `project_*.md` memory file summarizing the plan + add a single-line index entry to `MEMORY.md`. Use the auto-memory schema (frontmatter: name, description, type=project).
   - If present and stale (e.g., status was "in progress" but plan now done): update the existing memory file in place.

6. **Reports working tree** — surface uncommitted plan files
   - Run `git status reports/` and list every uncommitted plan file.
   - Do NOT commit. Phase 4 surfaces a per-file commit-message sequence the user runs.

7. **`reports/INDEX.md` drift** — orphan + stale-row detection
   - Compare the disk file list (`ls reports/*.md`, excluding `INDEX.md` itself) against the slugs listed in `reports/INDEX.md` (extract from column 1 of the markdown table rows).
   - **Orphan**: a `reports/*.md` file exists with no matching INDEX row. Surface as: `Orphan: {slug} — needs INDEX row classifying as {type} / {workstream} / {status} / <one-line purpose>`. Propose a draft row; ask the user to confirm before appending to INDEX.
   - **Stale**: an INDEX row points to a slug that doesn't exist on disk (file renamed, deleted, or moved). Surface as: `Stale row: {slug} — INDEX references {slug}.md but file missing; suggest removing row or updating supersession`. Ask before mutating.
   - If both counts zero: state explicitly "reports/INDEX.md is in sync (N rows = N files)." Silence is not the same as a clean scan.
   - Never auto-edit `INDEX.md` — same rule as Implementation Plan + SOP Deviations.

### Phase 3 — Assess (next-best-action algorithm)

Apply each signal in priority order, **starting with Priority 0 (Pre-build Gate), which auto-gates entry to Priorities 1–6 whenever a candidate proposes a new artifact.** Stop at the first signal that fires; that signal's action becomes the RECOMMENDED NEXT.

| Priority | Signal | Source | Trigger condition |
|---|---|---|---|
| **0** | **Pre-build Gate (new-artifact architectural vetting)** | `CLAUDE.md` § Single Brain Operations § Vocabulary § Pre-build Gate (read at runtime — that block is the canonical source; do not paraphrase the 3 questions here) | A recommended-next candidate proposes building a **new** named primitive — skill / command / workflow / substrate table / Pinecone namespace / `reports/` slug / new mode-Interface on an existing skill. **Trigger detection**: candidate summary line contains any verb in {create, add new, build, implement, introduce, scaffold, ship, register} OR introduces a new named primitive regardless of verb. Verbs {fix, patch, update, rename, extend without new Interface, promote, verify} pass through. **On fire**: load the 3 questions from CLAUDE.md, surface them to operator, capture YES/NO answers. **All YES** → fall through to Priority 1 ranking. **Any NO** → write row to `docs/SingleBrain_DecisionActionTracker.md` with `unblock_trigger` ∈ {`2nd_asker`, `business_change`, `manual_revisit_date`} + `notes` capturing the reason. **Any NO with load-bearing reasoning** → ALSO write `docs/adr/NNNN-pre-build-gate-rejection-<topic>.md` and set Tracker `unblock_trigger` to `"see ADR-NNNN"`. **Re-evaluation**: grep `docs/SingleBrain_DecisionActionTracker.md` on every Phase 3 run for slug / conceptual-cluster matches against the current candidate; if a match exists, surface as *"You previously deferred this on YYYY-MM-DD because <reason>. Is this the 2nd asker? Re-apply the 3 questions."* |
| 1 | **Hard blocker resolution (apply + verify)** | New handoff Session Work + diff vs. prior handoff blocker list + Current State Dashboard "verified" / "first-poll captured" cells | Just-finished plan unblocks a previously-blocked item AND the unblock is empirically verified (production change has been observed running, not just applied). **An applied-but-unverified change still fires Priority 1 — but the recommended action is the verification probe, not the next downstream apply.** |
| 2 | **Stakeholder gate pending** | New handoff "Open Items Requiring Stakeholder Attention" + EOW Scorecard PTO row | A sign-off / PTO-gate is the prerequisite for the obvious next coding task → recommend "WAIT ON {owner}" with what to ask |
| 3 | **Risk register RED (severity-driven)** | EOW "Key Risk" narrative + handoff items explicitly tagged as risk/severity (NOT operational ⛔-blocks) | A severity-RED risk has been open >1 week → burn down before milestone work. Do NOT confuse this with ⛔-on-prereq dashboard rows; those are operational gates, not risks (they belong to Priorities 2 or 4). |
| 4 | **Phase milestone proximity** | `Implementation_Plan.md` phase roadmap + EOW Timeline Check | Closer to a milestone (within 1 week) → milestone-critical items rank higher than nice-to-haves |
| 5 | **Open SOP deviation needing compensating control** | `SOP_Deviations.md` open-status entries | Any deviation open >2 weeks → compensating control becomes "next" |
| 6 | **Deferred items in handoff** | Latest handoff "Deferred / Not Authored" section | Lowest priority — only if 1–5 all empty |

**⛔ disambiguation rule.** A `⛔` row in the Current State Dashboard means "blocked on a prerequisite," not "high risk." Map each `⛔` to the cause:
- `⛔ BLOCKED on {sign-off / PTO}` → Priority 2 signal (stakeholder gate)
- `⛔ BLOCKED on {prior-phase apply / probe / spec}` → Priority 4 signal (milestone-critical prereq)
- `⛔ DEFERRED to a separate plan` → Priority 6 signal (deferred item)
- A risk is RED only if it has a severity label in EOW Key Risk or handoff Session-End State; `⛔` alone does not promote to Priority 3.

**Tie-breaking rule.** If two signals at the same priority fire simultaneously (e.g., two Priority 2 stakeholder gates pending), pick the action with **fewer prerequisites**. If still tied, pick the one whose deferral consequence has the shorter time-to-impact (e.g., "milestone slips this week" beats "compensating control overdue by 2 weeks"). Document which tie-breaker fired in the `Why:` field of the Report output.

**Picking the two alternatives**: from the same priority table, take the next two signals that fired (or the next-priority items within the same signal class). Each ALT must have a tradeoff line that is concrete — not "more risk" but *which* risk and *which* prerequisite makes it second-best.

### Phase 4 — Report

Output to chat (and append to the new handoff's "Next Session Should Focus On" section):

```
RECOMMENDED NEXT: <one-line action>
  Why: <which signal fired, in plain language>
  Owner: <user / Claude / external stakeholder name>
  Prereqs: <what must be true first; "none" if directly actionable>
  Effort: <S/M/L with hour estimate>
  Risk if deferred: <concrete consequence, not "things might break">

ALT 1: <one-line alternative>
  Tradeoff vs. recommended: <one line — which prerequisite or risk demotes this>

ALT 2: <one-line alternative>
  Tradeoff vs. recommended: <one line>

---

Per-file commit sequence — current working-tree status PRECEDES each line (per ADR-0006 §Decision component 1: cite file existence/contract status before any write instruction):

  Working-tree audit (run before authoring the sequence below — fill brackets with `git status --short` output):
    [STAGED|MODIFIED|UNTRACKED|ABSENT] docs/SingleBrain_Handoff_YYYY_MM_DD.md
    [STAGED|MODIFIED|UNTRACKED|ABSENT] docs/SingleBrain_Implementation_Plan.md
    [STAGED|MODIFIED|UNTRACKED|ABSENT] docs/SingleBrain_SOP_Deviations.md
    [STAGED|MODIFIED|UNTRACKED|ABSENT] reports/<just-finished-plan>.md
    ...one status line per file referenced in commit sequence...

  Lines marked ABSENT MUST be removed from the commit sequence below OR explicitly noted as "deferred — file not yet created" with the reason. Do NOT propose `git add` against a file the working tree does not contain.

  Commit sequence (run when ready):
    git add docs/SingleBrain_Handoff_YYYY_MM_DD.md && git commit -m "docs(handoff): YYYY-MM-DD — <one-line>"
    git add docs/SingleBrain_Implementation_Plan.md && git commit -m "docs(impl-plan): sync Phase X status post-<plan-name>"
    git add docs/SingleBrain_SOP_Deviations.md && git commit -m "docs(sop-deviations): Deviation #N — <one-line>"
    git add reports/<just-finished-plan>.md && git commit -m "docs(plan): <plan-name> — closed out"
    ...one git add+commit per touched file...

Drift confirmations needed (if any):
  [list each Drift block from Phase 2 step 3 awaiting user yes/no]

SOP deviations to confirm (if any):
  [list each draft entry from Phase 2 step 4 awaiting user yes/no]
```

## Quick Reference — SoT update matrix

| File | Trigger condition | Update mechanism | User confirmation needed? |
|---|---|---|---|
| `Handoff_YYYY_MM_DD.md` | Always on closeout | New file via `session-handoff` skill | No (skill handles its own) |
| `EOW_YYYY_MM_DD.md` | Friday only | New file via `sb-eow` skill | No (skill handles its own) |
| Most recent `EOW_*.md` | Non-Friday closeout | Patch "Weekly Delta" in place | No (additive, traceable in git diff) |
| `Implementation_Plan.md` | Drift detected vs. handoff | Surface conflict + proposed patch | **YES — never silently overwrite** |
| `SOP_Deviations.md` | Deviation signal in plan diff | Draft entry, propose append | **YES — never auto-append** |
| `MEMORY.md` + memory file | Plan absent from memory OR stale | Add new entry / update in place | No (auto-memory consistent) |
| `reports/*.md` working-tree | Always | Surface `git status`, output commit sequence | **N/A — never auto-commit** |
| `reports/INDEX.md` | Orphan OR stale row detected vs. disk | Surface drift block; propose row add/remove/update | **YES — never auto-edit** |

## Common Mistakes

| Mistake | Fix |
|---|-----|
| Generating a new handoff without invoking `session-handoff` skill | Always invoke the skill — don't duplicate its 10-section logic |
| Regenerating EOW on a non-Friday closeout | Patch in place; preserve Friday-rhythm contract |
| Silently overwriting a stale `Implementation_Plan.md` section | Always surface drift as a `### Drift detected` block, ask before patching |
| Auto-appending to `SOP_Deviations.md` | Always draft + ask; deviations are compliance artifacts, not bookkeeping |
| Skipping the deviation scan because "no obvious deviations" | Run the scan and state "No new SOP deviations detected" explicitly — silence ≠ clean scan |
| Auto-committing the SoT updates | Never. Surface a per-file commit sequence; user runs it. Per CLAUDE.md "one file per commit" rule |
| Recommending 3 ranked options without picking a primary | Locked design: 1 RECOMMENDED + 2 ALTs with tradeoff lines. Take a stance |
| Picking RECOMMENDED without applying the priority table | The algorithm is the discriminator; "feels important" is not a justification |
| Tradeoff lines that say "more risk" or "harder" | Concrete only: name *which* prerequisite or *which* risk. Vague tradeoffs hide signal |
| Calling `sb-clarity` from inside `sb-closeout` | Different audiences; clarity = non-technical PTO briefing, closeout = engineering forward motion |
| Calling `superpowers:finishing-a-development-branch` from inside `sb-closeout` | Out of scope; that skill makes git merge/PR decisions, this skill syncs docs |

## Red Flags — STOP and Fix

- Generated handoff has no `Supersedes` link to the prior handoff → use the `session-handoff` skill, don't write directly
- Implementation Plan touched without a Drift block → revert and ask user
- SOP Deviations appended without confirmation → revert and re-draft as a proposal
- "Recommended next" picks a deferred item while a hard-blocker resolution exists → re-run the priority table
- "Recommended next" is a coding task while a stakeholder gate is pending → re-run; gate-pending should produce "WAIT ON {owner}"
- Output ends with `git commit` having actually been executed → undo and re-emit as a surface-only sequence
- EOW regenerated on a non-Friday → revert; patch in place

## Real-World Self-Check (dogfood scenario — FROZEN reference)

> **DO NOT UPDATE THIS SECTION.** It is a frozen ground-truth example from `2026-04-28` used to verify the algorithm produces the right answer on real input. State has moved on; this section is a unit test, not a status report. To validate a fresh closeout, run the algorithm against the current handoff and compare to its Next Wake-Up Action line.

Invoked on `2026-04-28` against the then-current handoff state (P1 Node 14 just-applied, first-poll empirical observation NOT YET captured, latest exec `22040` from 24+ hours before session):

- **Phase 1 (Detect)** identifies the just-finished work as: P1 Node 14 IF-short-circuit apply + Folder Structure plan Round 4 + Phase 1 cutover Path Y' rewrite.
- **Phase 2 (Sync)** writes a new handoff (already exists for Apr 28), surfaces ~10 uncommitted `reports/` files, scans for drift in `Implementation_Plan.md`, drafts an SOP deviation entry for "R7a skipped under Deviation #8" (already documented).
- **Phase 3 (Assess)** fires on Priority 1 (hard-blocker resolution): the just-applied P1 created an unverifiable production state — no exec since `22040`, 24hr gap. Verifying first-poll IS the blocker for everything downstream (P2 apply, cutover apply, all gated on P1 actually running). RECOMMENDED NEXT must be: "Verify P1 first-poll empirically: `n8n_executions(action: list, workflowId: 'IVkTrwmXcpuGDu6J', limit: 5)`."
- **ALT 1**: Decide P2 DDL mechanism (gated on P1-stable signal — tradeoff: assumes P1 is healthy without proof).
- **ALT 2**: Re-dispatch R3 on Path Y' cutover spec (tradeoff: useful work but doesn't unblock anything until P1 verified + P2 mechanism chosen).

This converges with the actual handoff's Section 7 item #1 and Next Wake-Up Action — confirming the algorithm produces the right answer on real input. If a future closeout invocation produces a different RECOMMENDED than the next-wake-up line in the generated handoff, that's a signal the algorithm misweighted — re-check Phase 3 priority assignment.

## Generic-Project Adaptation

For a non–Single Brain repo, swap:
- `docs/SingleBrain_*` → `docs/{Project}_*`
- "PTO / Patricia / Ramona" stakeholder names → actual project stakeholders
- Memory directory path → the project's auto-memory location
- The Quick Reference matrix is the structural contract; only filename prefixes change.

The 4-phase Detect → Sync → Assess → Report pattern is project-agnostic.
