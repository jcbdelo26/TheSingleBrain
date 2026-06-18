# Install Skills + Plugins on Global `.claude`

## Context

You asked to install a list of plugins/skills onto your global `.claude` profile (`C:\Users\ADMIN\.claude\`). After auditing the current state of that profile, **2 of the 8 items are already installed and enabled** — those become no-ops. The remaining 6 items need action, split across two execution surfaces:

- **Slash commands** (`/plugin install …`, `/plugin marketplace add …`): Claude Code built-ins that only run from the interactive prompt. I cannot invoke these for you — they have no programmatic API. You type them yourself.
- **Shell command** (`npx get-shit-done-cc --claude --global`): Regular CLI. I can run this via Bash on your approval.

## Current Global State (audited 2026-05-04)

Source: `C:\Users\ADMIN\.claude\settings.json` (`enabledPlugins`) + `C:\Users\ADMIN\.claude\plugins\installed_plugins.json` + `known_marketplaces.json`.

**Marketplaces already added:**
- `claude-plugins-official` (anthropics/claude-plugins-official, last updated 2026-03-26)
- `openai-codex` (github.com/openai/codex-plugin-cc)

**Plugins already enabled globally:**
- `superpowers@claude-plugins-official` (v5.0.5)
- `frontend-design@claude-plugins-official`
- `claude-md-management`, `code-review`, `context7`, `pyright-lsp`, `playwright`, `feature-dev`, `code-simplifier`, `claude-code-setup`, `github`, `codex@openai-codex`

## Per-Item Status

| # | Requested | Status | Action |
|---|-----------|--------|--------|
| 1 | `/plugin install skill-creator@claude-plugins-official` | NOT installed | Run as written |
| 2 | `/plugin install superpowers@claude-plugins-official` | **Already enabled (v5.0.5)** | **Skip** — no-op |
| 3 | `npx get-shit-done-cc --claude --global` | External tool | I can run, with your approval |
| 4 | `/plugin marketplace add mksglu/context-mode` | NOT added | Run as written |
| 5 | `/plugin install context-mode@context-mode` | NOT installed | Run after #4 |
| 6 | `/plugin marketplace add thedotmack/claude-mem` | NOT added | Run as written |
| 7 | `/plugin install claude-mem` | NOT installed | Run after #6 |
| 8 | `/plugin install frontend-design@claude-plugins-official` | **Already enabled** | **Skip** — no-op |

## Execution Methodology — Subagent-Driven Development (scoped)

You invoked `/subagent-driven-development`. That skill is built around an **implementer → spec reviewer → code-quality reviewer** triad for coding tasks. This task isn't traditional coding — it's mostly typing slash commands and running one `npx`. Honest mapping:

| Sub-task | Coding work? | SDD applicable? |
|----------|-------------|-----------------|
| `/plugin install …` × 5 | No — interactive Claude Code CLI commands. Subagents can't invoke slash commands either (no programmatic API). | **No** — must be user-typed |
| `npx get-shit-done-cc --claude --global` | One bash invocation, no source files modified. | **Partial** — SDD overkill for one command, but a fresh subagent provides safe isolation + structured output capture |
| Post-install verification | Multi-file audit of `settings.json`, `installed_plugins.json`, `known_marketplaces.json`, plus filesystem diff. | **Yes** — clean SDD fit (fresh-context audit, structured findings report) |

I'll use SDD machinery for the parts where it adds value (the `npx` execution + the verification audit) and let you do the slash-command parts directly.

## Recommended Execution Order

The order matters because `/plugin install <plugin>@<marketplace>` requires the marketplace to already be registered. Group marketplace adds before their installs.

### Step 1 — You type these in Claude Code (in this exact order)

```text
/plugin install skill-creator@claude-plugins-official
/plugin marketplace add mksglu/context-mode
/plugin install context-mode@context-mode
/plugin marketplace add thedotmack/claude-mem
/plugin install claude-mem
```

Notes:
- `claude-mem` is given without an `@marketplace` suffix in your list. If Claude Code complains about ambiguity, retry as `/plugin install claude-mem@claude-mem`.
- Each `/plugin install` will prompt you to confirm enabling the plugin globally — accept.
- These commands cannot be delegated to a subagent — slash commands only run from the interactive prompt.

### Step 2 — Snapshot pre-state (I do this directly, no subagent needed)

Before the `npx` runs, capture the current state of `C:\Users\ADMIN\.claude\` so we can diff after. Just `ls -la` + cached copies of the three config JSONs to a temp location. This is a 30-second op; SDD overhead would dwarf the work.

### Step 3 — Dispatch `get-shit-done-cc` installer subagent

**SDD pattern (collapsed to a single implementer pass — no spec/quality review since there's no code):**

- **Subagent type:** `general-purpose`, model: `haiku` (cheap, mechanical)
- **Task:** Run `npx get-shit-done-cc --claude --global`, capture full stdout/stderr, then diff `C:\Users\ADMIN\.claude\` against the Step-2 snapshot. Return a structured report listing every new/modified file with one-line summaries.
- **Why a subagent at all:** isolates the install output (which can be noisy) from my main context, and gives you a clean structured diff instead of raw npx logs. This is the closest SDD-style execution makes sense for a one-shot install command.
- **Status handling:** if the subagent reports `BLOCKED` (e.g., npx auth, network, package-not-found), I escalate to you with the error rather than retry blindly.

### Step 4 — Dispatch verification subagent (full SDD-style review)

After Steps 1–3, dispatch a fresh `general-purpose` subagent (model: `haiku`) with no prior session context. Its spec:

- **Inputs given:** the full list of expected installs (from this plan's table), paths to the three config files, and the Step-2/Step-3 file diff.
- **Required output:** a structured pass/fail report verifying:
  1. Every new plugin in the request list shows `true` in `settings.json` → `enabledPlugins`.
  2. Every new marketplace appears in `known_marketplaces.json` with a non-stale `lastUpdated`.
  3. `installed_plugins.json` contains a manifest entry for each new plugin with valid `installPath` and `gitCommitSha`.
  4. The `get-shit-done-cc` files match the official tool's expected install footprint (subagent should fetch the tool's docs/README to verify).
- **Pass criterion:** all four checks ✅. If any fail, the subagent returns specific remediation steps and I escalate to you before declaring success.

This verification subagent is the part where the SDD discipline (fresh isolated context, structured spec compliance) most clearly pays off — exactly the use case the skill describes.

### Step 5 — Skipped (already done)

- `superpowers@claude-plugins-official` — already at v5.0.5
- `frontend-design@claude-plugins-official` — already enabled

If you want to **force-reinstall** either of these (e.g., to pick up a new version), say so explicitly and I'll add the appropriate commands.

## Manual Verification (if you want to spot-check)

```bash
# from any shell
cat /c/Users/ADMIN/.claude/settings.json | python -c "import json,sys; d=json.load(sys.stdin); [print(k) for k,v in d.get('enabledPlugins',{}).items() if v]"
```

Expected new entries (in addition to what's already there):
- `skill-creator@claude-plugins-official`
- `context-mode@context-mode`
- `claude-mem@claude-mem` (or whatever the marketplace identifier ends up being)

Also check that the new marketplaces appear in `known_marketplaces.json`:
- `mksglu/context-mode` → resolves to a `context-mode` entry
- `thedotmack/claude-mem` → resolves to a `claude-mem` entry

## Critical Files (read-only references)

- `C:\Users\ADMIN\.claude\settings.json` — global plugin enablement
- `C:\Users\ADMIN\.claude\plugins\installed_plugins.json` — installed-plugin manifest
- `C:\Users\ADMIN\.claude\plugins\known_marketplaces.json` — registered marketplaces

These three files are mutated automatically by the `/plugin` commands and by `npx get-shit-done-cc`. You shouldn't edit them by hand.
