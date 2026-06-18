---
name: workspace-cleanup
description: Use when the project workspace root has accumulated loose files — screenshots, temp artifacts, stray code files, or junk from development sessions — and needs to be tidied up
---

# Workspace Cleanup

## Overview

Scan the project workspace root for loose files that don't belong there, classify each one, then either delete it or move it to an appropriate subfolder. **Always dry-run first** — show the plan and get user approval before touching anything.

## When to Use

- Workspace root has accumulated screenshots from Playwright validation sessions
- Loose `.py`, `.js`, `.ts`, `.txt`, `.csv`, `.json` files sitting in the root
- Temp artifacts from shell mistakes (empty files, `=` files, `.tmp`, `.log`, `.bak`)
- User asks to "clean up", "tidy", or "organize" the workspace

## When NOT to Use

- Cleaning inside a project subfolder (e.g., `Project-RevTry/`) — that's project-specific
- Reorganizing the framework structure itself (`.claude/`, `.agents/`)

## Core Process

```dot
digraph cleanup {
    rankdir=TB;
    "Scan workspace root" -> "Classify each loose file";
    "Classify each loose file" -> "Build cleanup plan";
    "Build cleanup plan" -> "Present dry-run to user";
    "Present dry-run to user" -> "User approves?" [label="show plan"];
    "User approves?" -> "Execute cleanup" [label="yes"];
    "User approves?" -> "Adjust plan" [label="no / partial"];
    "Adjust plan" -> "Present dry-run to user";
    "Execute cleanup" -> "Report summary";
}
```

### Step 1 — Scan

List all files in the workspace root (not recursively). Ignore:
- `CLAUDE.md` — framework file, never touch
- `.claude/`, `.agents/`, `.git/` — framework directories
- `Project-*/` — project directories
- `.mcp.json`, `.gitignore`, `.env` — config files

Everything else is a candidate for cleanup.

### Step 2 — Classify

Assign each candidate file to one of these categories:

| Category | File Patterns | Action |
|----------|--------------|--------|
| **Screenshot** | `*.png`, `*.jpg`, `*.jpeg`, `*.gif`, `*.webp` | Move to `screenshots/` |
| **Temp artifact** | Empty files, `=`, `*.tmp`, `*.log`, `*.bak`, `*.swp`, `~*` | Delete |
| **Stray code** | `*.py`, `*.js`, `*.ts`, `*.jsx`, `*.tsx`, `*.sh` | Ask user — move to relevant project or delete |
| **Data file** | `*.csv`, `*.json`, `*.xml`, `*.yaml`, `*.yml` | Ask user — move to relevant project or delete |
| **Document** | `*.txt`, `*.md` (not CLAUDE.md), `*.pdf`, `*.docx` | Ask user — move to `docs/` or delete |
| **Playwright temp** | `.playwright-mcp/`, `.playwright/` dirs | Delete contents (these regenerate) |
| **Unknown** | Anything else | Ask user |

### Step 3 — Build and Present Dry-Run Plan

Format the plan as a clear table:

```
## Cleanup Plan

### Will DELETE (temporary/junk):
- `=` (empty shell artifact)
- `.playwright-mcp/` (regenerates automatically)

### Will MOVE to `screenshots/`:
- `cold-outbound-post-fix.png`
- `followups-viewport.png`
- ... (N files)

### Need your decision:
- `analysis.py` — move to Project-X? delete?
- `notes.txt` — move to docs/? delete?
```

**CRITICAL:** Never execute without showing this plan first and getting explicit approval.

### Step 4 — Execute

After user approval:

1. Create destination folders if they don't exist (`screenshots/`, `docs/`)
2. Move files using `mv` (not copy+delete)
3. Delete temp files using `rm`
4. For screenshot folders with many files, consider date-based subfolders if >50 files

### Step 5 — Report

Show a summary:
- Files deleted (count + total size freed)
- Files moved (count + destinations)
- Files skipped (if any)

## Screenshot Organization

When moving screenshots to `screenshots/`, use this naming convention:

- If screenshots have clear feature prefixes, group into subfolders by extracting the prefix (everything before the last `-` segment that looks like a description):
  ```
  screenshots/
    cold-outbound/       # cold-outbound-*.png
    followups/           # followups-*.png
    dispatch/            # dispatch-*.png
    briefing/            # briefing-*.png
    audit/               # audit-*.png
    warm-channel/        # warm-channel-*.png
    autoresearch/        # autoresearch-*.png
    analytics/           # analytics-*.png
    misc/                # anything without a clear prefix match
  ```
- If <20 screenshots total, keep flat in `screenshots/`
- If >50 screenshots and no clear grouping, organize by date: `screenshots/2026-03/`

## Protected Files — NEVER Touch

These files/dirs are part of the framework and must never be moved or deleted:

- `CLAUDE.md`
- `.claude/` (and all contents)
- `.agents/` (and all contents)
- `.git/` (and all contents)
- `.mcp.json`
- `.gitignore`
- `.env`, `.env.*`
- `Project-*/` directories

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Deleting screenshots without asking | Always move to `screenshots/` — user may need them for documentation |
| Cleaning inside project folders | This skill is for the workspace ROOT only |
| Not showing dry-run first | ALWAYS present plan before executing |
| Deleting `.mcp.json` or config files | These are framework configs — protected list above |
| Moving files into wrong project | When in doubt, ask the user which project a file belongs to |
