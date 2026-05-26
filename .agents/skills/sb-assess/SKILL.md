---
name: sb-assess
description: Use mid-flight (not at branch closeout) when the operator wants a project-wide assessment of where to focus next — reads the Single Brain source-of-truth stack (latest handoff, EOW, Implementation Plan, Decision-Action Tracker, ADRs, SOP Deviations, reports/INDEX.md, MEMORY, git state) and recommends ONE next-best-action with two alternatives + rejection reasons. Read-only L2 — no SoT writes, no commits, no auto-execution. Triggers on phrases like "what should I focus on next", "where's the highest leverage", "assess project state", "/sb-assess".
---

# Single Brain — Mid-Flight Next-Best-Action Assessor

## Overview

A **read-only** assessor that aggregates across the Single Brain source-of-truth stack and applies the canonical 6-priority + Pre-build Gate algorithm to surface a ranked recommendation — without the SoT-sync side effects that `sb-closeout` performs.

**Core principle:** Assess, don't mutate. Inputs are read; outputs go to chat. The operator decides; the operator commits.

## When to Use

- Mid-session pivot: a workstream is in-flight (not closed), and the operator wants to confirm they're working on the highest-leverage thing
- Returning after a break and wanting an oriented "where do we stand + what's next" without performing a closeout
- After reading a handoff and wanting the algorithm applied across **all** SoT files, not just that one handoff
- Phrase triggers: "where should I focus", "what's the next best action", "assess project state", "highest leverage", "/sb-assess"

**When NOT to use** (route to the right skill instead):
- A plan or branch just finished → `/sb-closeout` (it both syncs SoT and assesses)
- Need a state snapshot for the next session → `/handoff` or `session-handoff`
- Friday weekly roll-up → `/sb-eow`
- Non-technical PTO briefing → `/sb-clarity`
- Generic-context fork outside Single Brain layout → `highest-leverage-next` (HITL source layout)

## Distinction from neighbouring skills

| Skill | Reads SoT? | Writes SoT? | Recommends next? | Trigger context |
|-------|-----------|-------------|------------------|-----------------|
| `session-handoff` | latest handoff only | yes — new handoff file | one-line wake-up only | end-of-session |
| `sb-closeout` | full SB SoT stack | yes — handoff/EOW/Implementation Plan/MEMORY/INDEX | yes (1 + 2 ALT) | plan/branch finished |
| **`sb-assess`** | **full SB SoT stack** | **no** | **yes (1 + 2 ALT)** | **mid-flight pivot** |
| `highest-leverage-next` | HITL-shaped sources | no | yes (1 + alternatives) | generic forks |

## Core Pattern (3 phases)

```
Read     →  aggregate the SB SoT stack in fixed priority order
Score    →  apply Pre-build Gate + 6-priority algorithm (single-sourced from sb-closeout)
Report   →  RECOMMENDED + 2 ALT + rejection reasons + sources cited + blind-spots
```

## Workflow

### Phase 1 — Read (fixed priority order; do not skip)

Read each source. If a source is absent, state that explicitly in the Report — silence is not a clean read.

1. **Latest handoff** — `docs/SingleBrain_Handoff_YYYY_MM_DD.md` (highest mtime). Read in full. This is the authoritative current-state baseline. Pay attention to Current State Dashboard, Next Session Focus, and Stakeholder Attention sections.
2. **Latest EOW** — `docs/SingleBrain_EOW_*.md` (highest mtime). Read in full. Pull Key Risk + Trajectory + What Was Built.
3. **Implementation Plan** — `docs/SingleBrain_Implementation_Plan.md`. Read phase-status sections only. Note any phase whose claimed status conflicts with the handoff's Current State Dashboard — surface as **drift** in Report, but do NOT patch (that's `sb-closeout`'s job).
4. **Decision-Action Tracker** — `docs/SingleBrain_DecisionActionTracker.md`. Read in full. Two purposes:
   - Find rows whose `unblock_trigger` has fired (date-passed `manual_revisit_date`, business-change signal, observed 2nd-asker).
   - **Pre-build Gate re-check**: grep for slug / conceptual-cluster matches against the candidate(s) emerging from steps 1–3. If a deferred row matches, surface as "previously deferred — is this the 2nd asker?"
5. **ADRs** — `docs/adr/*.md`. Read titles + status lines. If a candidate matches an ADR with status `accepted` (rejection), surface the rejection reason in the Report rather than re-proposing.
6. **SOP Deviations** — `docs/SingleBrain_SOP_Deviations.md`. Read in full. Note any deviation open > 2 weeks (Priority 5 signal).
7. **reports/INDEX.md** — read in full. Look for status column values `Active`, `Blocked`, `Ready-for-review` — these are candidate sources. Ignore `Superseded` and `Shipped` unless they recently flipped.
8. **Recent reports** — list `reports/*.md` by mtime, top 5. Read titles (don't read full bodies unless step 7 flagged the file).
9. **Git state** — `git status --short` (working-tree drift) + `git log --since="<latest handoff date>" --oneline` (commits since baseline). Note uncommitted files and recent activity.
10. **MEMORY index** — `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\MEMORY.md`. Scan one-line entries for context tags relevant to the candidates. Do NOT re-read individual memory files unless a candidate is ambiguous.

### Phase 2 — Score (algorithm by-pointer; do NOT redefine here)

Apply the **canonical 6-priority + Pre-build Gate algorithm** defined in `.claude/skills/sb-closeout/SKILL.md` § Phase 3. Single source of truth — if you find yourself paraphrasing priorities, you're drifting. Re-read sb-closeout Phase 3.

**Two SB-specific rules that govern scoring here:**

- **Pre-build Gate (Priority 0)** — read the 3-question gate from `CLAUDE.md` § Single Brain Operations § Vocabulary § Pre-build Gate at runtime. Do NOT paraphrase. Surface YES/NO to operator. Any NO → recommend "defer to Tracker + (optionally) ADR" as the action; do NOT execute the deferral here (sb-assess is read-only).
- **`⛔` disambiguation** — `⛔` in the Current State Dashboard is `BLOCKED ON A PREREQUISITE`, not severity-RED risk. Map per sb-closeout Phase 3:
  - `⛔ BLOCKED on {sign-off / PTO}` → Priority 2
  - `⛔ BLOCKED on {prior-phase apply / probe / spec}` → Priority 4
  - `⛔ DEFERRED to a separate plan` → Priority 6

**Tie-break:** identical to sb-closeout Phase 3 — fewer prerequisites wins; if still tied, shorter time-to-impact wins. Document which tie-breaker fired.

### Phase 3 — Report

Emit a single chat block, no file writes:

```
## sb-assess — Recommendation @ {ISO timestamp}

### RECOMMENDED NEXT
{One-sentence action, verb-first.}
- Why: {priority that fired + signal source line, e.g., "P1 hard-blocker resolution — handoff Session-End State line 47"}
- Prerequisites: {none / list}
- Reversibility: {trivial / moderate / hard}
- Operator cost estimate: {≤15min / ≤1h / ≤half-day / multi-day}

### ALT 1
{One-sentence action.}
- Why considered: {priority that fired}
- Why not chosen: {tie-break reason or lower priority}

### ALT 2
{One-sentence action.}
- Why considered: {priority that fired}
- Why not chosen: {tie-break reason or lower priority}

### Pre-build Gate result (only emit if a candidate proposed a new primitive)
- Q1 worth-answering-more-than-once: {YES / NO + reason}
- Q2 changes-as-business-changes: {YES / NO + reason}
- Q3 multi-caller-recurring: {YES / NO + reason}
- Verdict: {all-YES → fall through to ranking / any-NO → recommend defer-to-Tracker}

### Sources cited
- handoff: {filename + section}
- EOW: {filename + section}
- Implementation Plan: {section heading or "no drift detected"}
- Tracker: {row IDs touched or "no matching rows"}
- ADRs: {ADR numbers consulted or "no relevant ADRs"}
- INDEX.md: {plan slugs surfaced as candidates}
- git: {commit SHAs since handoff baseline or "clean since handoff"}

### Drift detected (Implementation Plan vs. handoff)
{list each conflict — both values + both source files; do NOT propose patches; defer to sb-closeout}

### Blind spots (what this run did NOT check)
- Live n8n execution health: not probed
- BigQuery row counts: not probed
- Pinecone namespace stats: not probed
- Slack alert backlog: not probed
{If any of these would change the ranking, state "recommend a follow-up sb-preflight-receipts run before acting on RECOMMENDED NEXT."}
```

## Autonomy & Constraints

- **Autonomy: L2.** Recommends + cites. Operator decides. **Never** auto-execute the recommended action. **Never** mutate any SoT file. **Never** create commits.
- **No writes anywhere** — including no Tracker row append, no ADR draft, no MEMORY update. If a Pre-build Gate NO fires, surface "recommend deferring via sb-closeout or a manual Tracker append" — do not perform the append.
- **Live-state blind by design** — this skill is doc-bound. If the recommendation depends on production state (workflow execution timestamps, BQ row counts, Pinecone vector counts), the Report's Blind Spots section MUST surface that, and the operator should run `sb-preflight-receipts` before acting.

## Anti-patterns

- ❌ Redefining the 6-priority algorithm inside this skill → drift risk. Always read sb-closeout Phase 3.
- ❌ Paraphrasing the Pre-build Gate 3 questions → drift risk. Always read CLAUDE.md § Vocabulary at runtime.
- ❌ Writing to any SoT file during assessment → that's sb-closeout's contract.
- ❌ Skipping the Blind Spots section when the recommendation is live-state dependent → false confidence.
- ❌ Firing on a closeout context — route to `/sb-closeout` instead so SoT gets synced.

## Cross-references

- Algorithm source of truth: `.claude/skills/sb-closeout/SKILL.md` § Phase 3
- Pre-build Gate source of truth: `CLAUDE.md` § Single Brain Operations § Vocabulary § Pre-build Gate
- Live-state probe escalation: `.claude/skills/sb-preflight-receipts/SKILL.md`
- Generic-context (non-SB) alternative: `highest-leverage-next` skill
