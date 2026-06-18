---
name: sb-context
description: Generate a hookless fresh-session startup brief for The Single Brain from the project source-of-truth stack. Use when starting or resuming Single Brain work, after a handoff, after context loss, when replacing claude-mem session memory, or when the operator asks for current project context, wake-up action, or session continuity without hooks.
---

# Single Brain Context Brief

Generate a compact fresh-session briefing for The Single Brain. This skill is the hookless replacement for the useful continuity portion of `claude-mem`; it reads curated project sources and writes nothing.

## Contract

- **Read-only:** never edit files, create hooks, start workers, update MEMORY, or commit.
- **Hookless:** do not use `.claude/settings.json`, `Stop` hooks, plugin lifecycle hooks, or automatic transcript capture.
- **Source-first:** latest handoff wins over older narrative state; surface conflicts instead of silently resolving them.
- **Secrets-safe:** never read `.claude/settings.local.json`, environment files, service-account keys, raw transcripts, or credential stores into the brief.

## Inputs

- No argument: produce the standard startup brief.
- Optional focus string: narrow the brief to a workstream, workflow, ADR, report slug, or user concern. Keep the global constraints and next wake-up action even when focused.

## Procedure

### 1. Resolve Sources

Read these sources in order. If a source is missing, note it in `Source Gaps`; do not invent.

1. **Latest handoff:** list `docs/SingleBrain_Handoff_*.md`, sort by filename date suffix, and read the latest in full.
2. **Latest EOW:** list `docs/SingleBrain_EOW_*.md`, prefer files with a `YYYY_MM_DD` suffix, sort those dated files by date, and read the latest enough to capture trajectory, risks, and current recommendation. Ignore legacy non-date names such as `SingleBrain_EOW_Week1.md` when dated EOW files exist.
3. **Project brief:** read `CLAUDE.md` sections `Hooks System`, `Disable Hooks`, and `Single Brain Operations`.
4. **Vocabulary:** read `CONTEXT.md` enough to preserve canonical substrate terms relevant to the brief.
5. **Tracker:** read `docs/SingleBrain_DecisionActionTracker.md` for open/deferred rows matching the current handoff, focus string, `hook`, `memory`, `context`, or `claude-mem`.
6. **SOP deviations:** scan `docs/SingleBrain_SOP_Deviations.md` for open or recent entries that affect the next action.
7. **ADRs:** read `docs/adr/README.md` if present, then list `docs/adr/*.md`; read titles/status lines and any ADR directly referenced by the handoff or focus string. Always include ADR-0008 when hooks, memory, context, or `claude-mem` are in scope.
8. **Reports index:** read `reports/INDEX.md` for active, blocked, ready-for-review, or handoff-referenced slugs. Read a report body only if the latest handoff or focus string names it.
9. **MEMORY index:** read `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\MEMORY.md` if present. Use entries as hints only; source-of-truth docs outrank memory files. Do not read individual memory files unless the latest handoff or focus string makes one necessary.
10. **Git state:** run read-only `git status --short --branch` and, if the latest handoff date is clear, `git log --since="<handoff date>" --oneline`.

### 2. Extract the Brief

Build the answer from source evidence, not general memory:

- Current state in 3-5 bullets.
- Active branch/worktree state from git.
- Hook/memory posture, including ADR-0008 when relevant.
- Next wake-up action, preferring the exact line from the latest handoff.
- Active constraints and gates: Pre-build Gate, receipts discipline, verification rounds, SOP deviations, or production mutation gates.
- Relevant ADRs and Tracker rows.
- Open risks, source conflicts, and missing sources.
- Recommended first command or skill invocation for the resumed session.

### 3. Output Format

Use this shape:

```markdown
## sb-context — Startup Brief @ {ISO timestamp}

### Current State
...

### Next Wake-Up
...

### Constraints
...

### Relevant Decisions
...

### Risks / Gaps
...

### Recommended First Move
...

### Sources
...
```

Keep the whole brief under roughly 900 words unless the operator asks for detail. Cite filenames inline; include line numbers when available from search output.

## Decision Rules

- If the latest handoff conflicts with older docs, treat the handoff as current and list the older doc under `Risks / Gaps`.
- If the brief would recommend creating a new artifact, apply the Pre-build Gate from `CLAUDE.md` before recommending it.
- If the next action touches production n8n, BigQuery, Pinecone, Drive, or live credentials, recommend `sb-preflight-receipts` before mutation.
- If the session is ending or a branch/plan just completed, route to `sb-closeout`; `sb-context` is for session startup and mid-flight reorientation.
- If the operator asks for semantic search over old memory, start with `rg` across docs, reports, and MEMORY; do not introduce a vector store unless a separate Pre-build Gate pass justifies it.

## Failure Modes

- **No handoff found:** output a blocker and fall back only to `CLAUDE.md`, Tracker, ADRs, and git state.
- **MEMORY unavailable:** continue; curated docs are authoritative.
- **Git unavailable:** continue with docs and mark git state unknown.
- **Hook/plugin pressure:** restate ADR-0008 and avoid enabling `claude-mem` or any `Stop` hook as part of this skill.
