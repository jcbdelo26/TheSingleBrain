---
name: session-handoff
description: Use when wrapping a development/coding session and the next session must resume without re-reading the conversation — including before context compact, before a multi-day break, when handing off a branch to a collaborator, or at a pre/post deployment milestone. Triggers on phrases like "wrap this up for next session", "write a handoff", "session handoff", "/handoff".
---

# Session Handoff

## Overview

A handoff is a **forward-looking state document**, not a session diary. The reader is the next session — yourself or a collaborator — who must resume work without access to this conversation.

**Core principle:** State + Next-Action + Supersedes-Chain. Not narrative.

If the next session can't pick up cold and know exactly what to do first, the handoff failed.

## When to Use

- Session wrap before context compact or new session
- Pre/post deployment milestone
- Multi-day break (PTO, weekend, meeting block > 1 day)
- Branch handoff to another developer
- Pivoting to a new workstream and needing to bookmark the current one

**When NOT to use:**
- Mid-session checkpoint → use `TodoWrite`
- Stakeholder status report → use `/sb-eow` instead
- One-off fix already committed + PR'd → commit message + PR description suffice

## File Location & Naming

`docs/SingleBrain_Handoff_YYYY_MM_DD.md`

- ISO date in filename (underscores for filesystem compatibility)
- **Always create a NEW file** — never edit a prior handoff
- The latest handoff supersedes all priors; older handoffs are historical only
- Match local naming convention; substitute project prefix on other repos

## Required Sections (in order)

### 1. Header

```markdown
# {Project} — Session Handoff (YYYY-MM-DD)

**From**: {model} session ({date} — {brief framing})
**To**: Next {Project} session OR project lead
**Repository**: `{abs path}`
**Branch**: `{branch}` ({brief status, e.g., "unchanged" or "ahead of origin/main by 4"})
```

### 2. How to Use This Document

- **First line:** `Supersedes [docs/SingleBrain_Handoff_PRIOR.md](...)` as the current-state reference.
- **Numbered read-order** of every doc the next session must read, each with a one-line "what's in it".
- Cap the list at 6 entries. If more, the doc graph is too sprawling — consolidate first.

### 3. One-Line Summary

Single dense paragraph (2–4 sentences). Lead claim in **bold**. Must answer: "Where are we right now?"

### 4. Session Work

What this session actually produced. Per deliverable:

- Title with status badge (✅ COMPLETE / ⏳ IN PROGRESS / ⛔ BLOCKED / 🔬 INVESTIGATED)
- **Deliverable:** relative link to artifact
- 2–5 bullet findings or sub-items
- **Evidence column:** exec IDs, commit SHAs, file:line refs, line counts. Every "done" claim must carry a primary key.

### 5. Current State Dashboard

Markdown table: `Item | Status | Detail`

- Every active workstream gets a row (not just session-touched ones)
- Detail column = concrete IDs, dates, percentages — no vague prose
- Include both engineering AND business/decision items

### 6. What's LIVE Right Now (when applicable)

Separate table of currently deployed artifacts: `Workflow/Service | ID | Version | Status | Last Modified`.

This section exists to disambiguate **deployed reality** from **in-flight session work**. Skipping this is the #1 cause of next-session rollback mistakes.

### 7. Next Session Should Focus On

- Date-bracketed if multi-day (`### {Date} ({Day})`)
- Numbered, prioritized
- Each item ends with an acceptance criterion or specific next file/command to touch

### 8. Open Items Requiring {Stakeholder} Attention

Bounded items blocked on a human-not-Claude. For each: stakeholder name, estimated effort, blocker description. If empty, omit the section.

### 9. Session-End State (dense roll-up)

~5 lines, one per category — pick from: engineering, compliance, empirical findings, sources of truth, readiness, security. Omit categories with nothing to report (don't pad).

### 10. Next Wake-Up Action

**Single line.** The very first thing the next session should run or read. Sharpest possible.

Example: `Next wake-up action: R2 Codex co-validate on Phase 2 pre-spec (Apr 26 AM).`

## Quick Reference

| Element | Why it exists |
|---------|---------------|
| Supersedes link | Prevents next session reading stale handoff first |
| Read-order list | Saves 10–20 min of re-discovery per resumption |
| Status badges (✅⏳⛔🔬) | Scannable triage |
| Concrete IDs (exec, commit, file:line) | Verification path; bans "I tested it" without proof |
| Next wake-up action | Eliminates "where do I start?" friction |
| Session-end roll-up | Forces honesty about partial coverage |
| What's LIVE separation | Disambiguates deployed vs WIP |

## Workflow

1. **Pull state.** Read prior handoff in full. Run `git log --since="{prior handoff date}"` and `git status` to surface what changed.
2. **Draft sections in order** above. Treat each as a separate `TodoWrite` todo so none are skipped.
3. **Backfill evidence.** For every "✅ done" claim, attach exec ID, commit SHA, or file:line. If you can't, downgrade the badge.
4. **Acid test.** Re-read as if you'd never seen the conversation. Would you know the next move from Section 7 + 10 alone? If not, fix those sections.
5. **Commit per CLAUDE.md rule.** Handoff gets its own commit, separate from any code changes — message format: `docs(handoff): YYYY-MM-DD — {one-line summary}`.
6. **Update MEMORY.md** if the session produced a memory-worthy insight (project / feedback / reference type per the auto-memory taxonomy).
7. **Verify on disk.** Confirm the file exists and is committed. A handoff that lives only in chat is lost.

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Narrative-style ("Today I…") | Reframe as state: what is true *now* |
| Missing supersedes link | Always link prior handoff explicitly |
| "Tested and works" without evidence | Include exec ID, commit, or file:line |
| Burying blockers in prose | Surface in Section 8 table |
| Skipping "What's LIVE" | Reader can't distinguish deployed from local |
| One giant unstructured section | Split per the 10-section template |
| Vague next-action ("continue Phase 2") | Name the file or command |
| Handoff written before final commit lands | Write AFTER commits so SHAs are real |
| Editing prior handoff instead of creating new file | New file every time; chain via supersedes |
| Padded session-end roll-up | Omit empty categories rather than fluff |

## Red Flags — STOP and Fix

- "Mostly complete" → quantify or downgrade badge
- No supersedes link → fix before saving
- Any "✅" without an exec/commit/file reference → fix or downgrade
- Mixing session events with current state → split into Sections 4 vs 5
- "Picking up where we left off" without naming the file → name it
- Handoff filename doesn't match `YYYY_MM_DD` ISO format → rename
- Section 7 is empty or hand-wavy → the handoff has no purpose without it

## Real-World Example

The most recent handoff `docs/SingleBrain_Handoff_2026_04_25.md` is the canonical reference. When in doubt, mirror its section ordering and density.

## Generic-Project Adaptation

For a non–Single Brain repo, swap:
- Filename prefix: `{Project}_Handoff_YYYY_MM_DD.md`
- "PTO" / stakeholder names in Section 8 with the actual humans
- Section 6 "What's LIVE" — substitute the project's deployment surface (workflows / services / Lambdas / branches)

Everything else is project-agnostic.
