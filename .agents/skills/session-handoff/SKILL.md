---
name: session-handoff
description: Use when wrapping a Single Brain development session and the next session must resume from repository source-of-truth files. Creates a new docs/SingleBrain_Handoff_YYYY_MM_DD_<slug>.md handoff; never edits an older handoff.
---

# Session Handoff

## Contract

A handoff is a **forward-looking state document**, not a session diary. The reader is the next Single Brain session, in Claude Code or Codex, with no conversation context.

Core rule: **State + Next Action + Supersedes Chain.** The handoff must land on disk under `docs/` so `sb-context` and future sessions can discover it. Chat-only summaries are not sufficient for Single Brain continuity.

## When to Use

- User says "session handoff", "wrap up session", "write a handoff", "handoff summary", or equivalent.
- Before clearing context after a material Single Brain workstream.
- At a pre/post production-mutation milestone.
- When handing a branch or workstream between Claude Code and Codex.

Do not use this for stakeholder status. Use `sb-eow` or `sb-clarity` instead.

## File Location and Naming

Create a new file:

```text
docs/SingleBrain_Handoff_YYYY_MM_DD_<short_slug>.md
```

Rules:

- Always create a new file. Never edit or overwrite an older handoff.
- Include the local date in the filename.
- Use a short snake_case suffix that names the session outcome.
- The latest handoff supersedes older handoffs for live-state narrative.
- If the user only asks for a chat handoff, state that Single Brain's project skill writes the repository handoff file because `sb-context` depends on it.

## Source Pull

Before drafting, read:

1. Latest `docs/SingleBrain_Handoff_*.md` in full.
2. `git status --short --branch`.
3. `git log --since="<prior handoff date>" --oneline` when the prior handoff date is clear.
4. Current session artifacts you changed or created.
5. Any plan/report/ADR/Tracker row that drove the session.

Secrets-safe rule: do not read service-account keys, environment files, raw transcripts, credential stores, or local private settings.

## Required Sections

Use this order.

### 1. Header

```markdown
# SingleBrain Handoff YYYY-MM-DD - <Title>

**Supersedes:** [docs/SingleBrain_Handoff_PRIOR.md](SingleBrain_Handoff_PRIOR.md)
**Session window:** YYYY-MM-DD HH:MM -> HH:MM <timezone>
**Branch:** `<branch>`
**Operator:** josh
**Outcome:** <one dense sentence>
```

### 2. Read First

Numbered read-order list, capped at 6 items. Each item must say why it matters.

### 3. One-Line Summary

Two to four dense sentences answering: what is true now, what changed, what is still blocked, and what the next session should do first.

### 4. Session Work

For each deliverable:

- Status: `COMPLETE`, `IN PROGRESS`, `BLOCKED`, or `INVESTIGATED`
- Artifact path
- Evidence: commit SHA, file:line, receipt path, or command output summary
- Notes: 2-5 bullets only

Every "done" claim needs evidence. If evidence is missing, downgrade the status.

### 5. Current State Dashboard

Markdown table:

```markdown
| Surface | Status | Evidence / detail |
|---|---|---|
```

Include active workstreams even if untouched during the session when their state matters for the next move.

### 6. Live / Production State

If the session touched or assessed live surfaces, include:

```markdown
| Workflow / Service | ID | Status | Last verified |
|---|---|---|---|
```

If no live surfaces were touched, say so explicitly.

### 7. Next Session Should Focus On

Prioritized list. Each item needs an acceptance criterion or exact next file/command.

### 8. Human Attention

Bounded items blocked on Josh or another human. Include estimated effort when known. If empty, write `None`.

### 9. Session-End State

Five-line maximum roll-up across the relevant categories: engineering, governance, compliance, security, readiness, source-of-truth.

### 10. Next Wake-Up Action

Single line. The first command or file read the next session should perform.

## Workflow

1. Pull source state using the Source Pull list.
2. Draft the handoff using the Required Sections.
3. Backfill evidence for every completed claim.
4. Create the new handoff file with `apply_patch`.
5. Verify the file exists and `git diff -- docs/SingleBrain_Handoff_*.md` shows only the intended new file.
6. Do not commit unless the user explicitly asked for a commit.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Chat-only handoff | Write the `docs/SingleBrain_Handoff_*.md` file |
| Missing supersedes link | Link the prior handoff explicitly |
| Editing an older handoff | Create a new handoff |
| Vague next action | Name the exact file, command, or gate |
| Done claim without evidence | Add evidence or downgrade status |
| Mixing deployed state and local work | Split Sections 4, 5, and 6 |

## Codex Notes

- Use `apply_patch` for the new handoff file.
- Preserve unrelated user changes in the worktree.
- Follow `CLAUDE.md` commit discipline if the user asks for commits: one commit per file.
- This project-level skill intentionally differs from generic chat-only handoff skills. Single Brain continuity is file-based: latest handoff plus hookless `sb-context`.
