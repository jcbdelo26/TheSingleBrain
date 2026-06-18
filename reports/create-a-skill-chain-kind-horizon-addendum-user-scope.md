# Addendum: User-Level Relocation + Context-Discipline

**Slug:** `create-a-skill-chain-kind-horizon-addendum-user-scope`
**Type:** Addendum (extends `create-a-skill-chain-kind-horizon.md`)
**Status:** Draft
**Author:** Claude (plan-discussion mode)
**Date:** 2026-05-19
**Supersession:** Extends — does NOT replace the v2 plan. Read v2 plan first; this addendum is the user-scope overlay.

---

## Context

The v2 plan (`reports\create-a-skill-chain-kind-horizon.md`) sites all four chain skills and the orchestrator command at **project scope** (`e:\The Single Brain\.claude\skills\...`). The operator's follow-on request: make the chain available at **user scope** so it works in any workspace, with two strict constraints:

1. **No context bloat.** The chain must not consume preamble context in projects where it's irrelevant.
2. **Only applies when needed.** Auto-surfacing should fire only on explicit-synthesis intents, not on generic "architecture" or "video" mentions.

Three sub-decisions locked during brainstorming:

- **S2 — Hybrid scope:** Skills live at user level (`C:\Users\ADMIN\.claude\skills\`); behavior degrades gracefully via an optional per-project config at `<workspace>\.claude\concept-chain.json`. Matches the convention-not-precondition pattern that `/watch` and `/improve-codebase-architecture` already follow.
- **D2 + D3-guard hybrid:** Orchestrator gets a tight, gated description that auto-surfaces only on explicit triggers. The three stage skills (`concept-ingest`, `concept-distill`, `concept-map`) get `disable-model-invocation: true` — user-invocable only, never auto-surfaced. Mirrors the Weather System pattern in `CLAUDE.md` (one visible entry point, silent stages).
- **M2 — Separate addendum, no rewrite of v2:** Matches the repo's plan-amendment pattern (keen-plum, golden-brook, jazzy-dolphin Karpathy lean rewrite — all shipped as sibling artifacts indexed in `reports/INDEX.md`, not in-place rewrites).

---

## Relocation Map

| v2 path (project scope) | Addendum path (user scope) |
|---|---|
| `e:\The Single Brain\.claude\skills\concept-ingest\SKILL.md` | `C:\Users\ADMIN\.claude\skills\concept-ingest\SKILL.md` |
| `e:\The Single Brain\.claude\skills\concept-ingest\scripts\ingest.py` | `C:\Users\ADMIN\.claude\skills\concept-ingest\scripts\ingest.py` |
| `e:\The Single Brain\.claude\skills\concept-distill\SKILL.md` | `C:\Users\ADMIN\.claude\skills\concept-distill\SKILL.md` |
| `e:\The Single Brain\.claude\skills\concept-distill\PACK-TEMPLATE.md` | `C:\Users\ADMIN\.claude\skills\concept-distill\PACK-TEMPLATE.md` |
| `e:\The Single Brain\.claude\skills\concept-map\SKILL.md` | `C:\Users\ADMIN\.claude\skills\concept-map\SKILL.md` |
| `e:\The Single Brain\.claude\skills\concept-map\AGENT-PROMPT-TEMPLATE.md` | `C:\Users\ADMIN\.claude\skills\concept-map\AGENT-PROMPT-TEMPLATE.md` |
| `e:\The Single Brain\.claude\skills\concept-map\scripts\build_context_pack.py` | `C:\Users\ADMIN\.claude\skills\concept-map\scripts\build_context_pack.py` |
| `e:\The Single Brain\.claude\commands\synthesize-into-codebase.md` | `C:\Users\ADMIN\.claude\commands\synthesize-into-codebase.md` |

The v2 edit to `improve-codebase-architecture/SKILL.md` is **unchanged** — that skill already lives at user scope (`C:\Users\ADMIN\.claude\skills\improve-codebase-architecture\SKILL.md`, verified by `find` during initial exploration).

---

## Frontmatter Decisions (D2 + D3-guard)

### Orchestrator command — `/synthesize-into-codebase`

**Path:** `C:\Users\ADMIN\.claude\commands\synthesize-into-codebase.md`

**Frontmatter (D2 — surgical, gated triggers, auto-surfacing):**

```yaml
---
description: Synthesize an EXTERNAL source (YouTube/video URL, PDF, .txt/.md
  file) into the current project's architecture via parallel sub-agent lenses.
  Use ONLY when the user explicitly asks to ingest, distill, or synthesize
  external material onto a codebase — NOT for general code review, refactoring,
  or architecture questions (those have /improve-codebase-architecture).
  Triggers: "synthesize this video", "feed this PDF into the codebase",
  "ingest this transcript", or explicit /synthesize-into-codebase invocation.
argument-hint: "<source-url-or-path>"
---
```

**Auto-surface behavior:** Claude will offer this command when the operator's intent matches the triggers. It will NOT surface on generic "review my code" / "what's wrong with this architecture" / "summarize this video" intents.

### Stage skills — `/concept-ingest`, `/concept-distill`, `/concept-map`

**Frontmatter (D3-guard — user-invocable only, never auto-suggested):**

Each of the three stage skills gets these two fields added on top of the v2 frontmatter:

```yaml
disable-model-invocation: true
user-invocable: true
```

**Net effect:** the three stage skills are listed in the available-skills preamble but Claude will **never** decide to invoke them on its own. They run only when:
- The orchestrator command calls them as part of the chain, OR
- The operator types `/concept-ingest`, `/concept-distill`, or `/concept-map` directly (re-run patterns)

**Why this matters for context-bloat:** the frontmatter `description` field is loaded into every session's preamble. Tight descriptions on the stage skills + `disable-model-invocation: true` means they cost ~one line each in the preamble of every unrelated project, and contribute zero to model-invocation reasoning. The orchestrator is the only chain skill that competes for attention in the preamble.

**Stage-skill descriptions (rewritten for tightness vs v2):**

- `concept-ingest`:
  ```yaml
  description: Stage 1 of /synthesize-into-codebase. Ingests a source (video,
    PDF, text) and emits a manifest. User-invocable for re-runs against an
    existing manifest. Not auto-invoked by Claude.
  ```

- `concept-distill`:
  ```yaml
  description: Stage 2 of /synthesize-into-codebase. Reads an ingest manifest
    and emits a Concept Pack for operator review. User-invocable for re-runs
    against an existing manifest. Not auto-invoked by Claude.
  ```

- `concept-map`:
  ```yaml
  description: Stage 3 of /synthesize-into-codebase. Reads an approved Concept
    Pack and dispatches 5–7 parallel lens-agents against the current codebase.
    User-invocable for re-runs against an existing pack. Not auto-invoked by Claude.
  ```

---

## Per-Project Config Schema

**Path:** `<workspace>\.claude\concept-chain.json` (all fields optional; missing fields use defaults)

```json
{
  "enabled": true,
  "output_dir": "reports/",
  "maintain_index": "auto",
  "index_path": "reports/INDEX.md",
  "project_glossary_path": null,
  "slug_strategy": "random-words"
}
```

**Field semantics:**

| Field | Default | Meaning |
|---|---|---|
| `enabled` | `true` | If `false`, the orchestrator aborts with a clear "concept-chain disabled in this workspace" message. Escape hatch for sensitive repos. |
| `output_dir` | `"reports/"` if it exists in workspace, else `"synthesis/"` | Where Concept Pack and concept-map files are written. Relative to workspace root. Created lazily if missing. |
| `maintain_index` | `"auto"` | `"auto"` = append index row if `index_path` file exists, else skip. `"always"` = always append (create the file with a header row if missing). `"never"` = skip entirely. |
| `index_path` | `"reports/INDEX.md"` | Path to the index file to maintain (when `maintain_index` ≠ `"never"`). |
| `project_glossary_path` | `null` | Optional path to a project-specific glossary that augments LANGUAGE.md in the Vocabulary Bridge step. Null = LANGUAGE.md only. |
| `slug_strategy` | `"random-words"` | Slug-generation algorithm. `"random-words"` matches Single Brain convention. Future-extensible (`"date-prefixed"`, `"sequential"`, etc.). |

A reference example file ships at `C:\Users\ADMIN\.claude\skills\concept-distill\concept-chain.example.json` for operators to copy into a new workspace.

---

## Default-Path Resolution Rule

The orchestrator's **first action** (before invoking any skill):

1. Resolve workspace root = current working directory.
2. Look for `<workspace>\.claude\concept-chain.json`. If present, parse it. If `enabled: false`, ABORT with: *"concept-chain disabled in this workspace per `.claude/concept-chain.json`. Edit config (set `enabled: true`) or run from a different workspace."*
3. For each config field not specified, apply the default per the schema above.
4. For `output_dir` auto-resolution: check if `<workspace>/reports/` exists. If yes, use it. If no, use `<workspace>/synthesis/`.
5. Print resolved config to operator: *"Workspace: `<root>`. Output: `<output_dir>`. Index: `<auto/always/never>`. Glossary: `<path or none>`."*
6. Proceed to Stage 1.

Skills downstream (`concept-distill`, `concept-map`) receive the resolved paths as part of the orchestrator's invocation, so they don't re-resolve. **For direct user invocation of a stage skill** (re-run pattern), the stage skill re-runs steps 1–5 itself.

---

## Acceptance Tests

The user-level relocation is operationally complete when all four pass:

**Test A — Single Brain workspace, backward compat:**
```
cd e:\The Single Brain
/synthesize-into-codebase <short-video-url>
```
Expected: identical behavior to v2 plan. Writes to `e:\The Single Brain\reports\concept-pack-<slug>.md`. Appends a row to `reports/INDEX.md`. No deviation from v2.

**Test B — Vanilla workspace, no config:**
```
cd C:\some\other-repo
/synthesize-into-codebase <pdf-path>
```
Expected: graceful fallback. Writes to `C:\some\other-repo\synthesis\concept-pack-<slug>.md` (creates `synthesis/` lazily). No INDEX side effect. Orchestrator prints once: *"no `reports/` directory in this workspace; using `synthesis/` (configurable via `.claude/concept-chain.json`)."*

**Test C — Workspace with `enabled: false`:**
```
cd C:\sensitive-client-repo
# .claude/concept-chain.json contains: {"enabled": false}
/synthesize-into-codebase <anything>
```
Expected: orchestrator aborts immediately with the escape-hatch message. No skills invoked, no files written.

**Test D — Context-bloat sanity check:**
Start a fresh Claude Code session in an unrelated workspace (e.g. a small React app). Verify:
- The `/synthesize-into-codebase` command appears with its full description in the available-skills/commands listing.
- The three stage skills appear in the user-invocable listing but their descriptions are short (~1–2 lines each).
- Asking Claude a generic question like "review my component architecture" or "summarize this YouTube video" does NOT cause it to auto-surface `/synthesize-into-codebase` (the gated trigger phrasing prevents this).
- Asking "synthesize this video into my codebase: <url>" DOES cause it to surface.

---

## Cross-Cutting Risks

| Risk | Severity | Mitigation |
|---|---|---|
| Stage skills auto-surface despite `disable-model-invocation: true` (harness bug or misconfig) | Low | D4 acceptance test verifies. If observed, escalate — likely an environment bug, not a design issue. |
| Operator runs the chain in `~` or another home-directory location and pollutes user-level files | Low | Orchestrator resolves workspace root via current working dir; never writes to `~` or its config directories. Sole user-level write site is `~\.claude\skills\watch\`'s working temp dir (existing `/watch` behavior, unchanged). |
| Config file is malformed JSON | Medium | Orchestrator wraps config parse in try/except; on parse failure, prints the exact JSON error + the offending line, then ABORTS rather than silently falling back to defaults (silent fallback masks operator typos). |
| Operator forgets the chain exists in projects where it'd help | Medium | D2 description's trigger phrases are explicit. Cost of forgetting = the chain isn't used; not a destructive failure. |
| Path resolution fails on non-Windows workstations (operator moves to Mac/Linux) | Low | Skill paths use `${CLAUDE_SKILL_DIR}` and `python` (not `python3`) per `/watch` Windows note. Cross-platform variants in Stage 1's preflight (M2 from v2 plan) handle the `python` vs `python3` split. |

---

## Implementation Order

Independent of v2-plan implementation; can ship together or after. Recommended sequence:

**Phase A — Skills + command at user scope.** Implement the four files per v2-plan specs but write them to the **user-scope paths** in the relocation map above. Apply the D2+D3 frontmatter decisions per skill. Verify each skill validates structurally (frontmatter parses, `description` is present, etc.).

**Phase B — Config helper.** Add config-reading logic to:
- Orchestrator command body: the "first action" section (steps 1–5 of the path-resolution rule).
- `concept-distill` SKILL.md: re-resolve config when invoked directly (re-run pattern).
- `concept-map` SKILL.md: re-resolve config when invoked directly.

The config helper is small (≤30 lines of operator-readable markdown instructing Claude to check-and-parse the file). Not a Python script — no compiled dependency.

**Phase C — Example config + docs.** Write `C:\Users\ADMIN\.claude\skills\concept-distill\concept-chain.example.json` as the canonical reference file. Add a one-line pointer in each stage-skill SKILL.md: *"Per-project config schema documented in `concept-chain.example.json` in this skill's directory."*

**Phase D — Run acceptance tests.** Execute tests A–D in order. Test A is backward-compat (must pass before declaring user-scope ready). Tests B and C are new-functionality. Test D is the context-discipline check.

**Phase E — INDEX update + commit hygiene.** Append a row to `reports/INDEX.md` for this addendum (status: `open`, type: `addendum`, supersession: `extends create-a-skill-chain-kind-horizon.md`). Per the project's per-file commit rule, the relocation work commits as multiple commits — one per skill file + one for the orchestrator + one for the addendum's INDEX row.

---

## INDEX Entry (to be appended to `reports/INDEX.md`)

```
| create-a-skill-chain-kind-horizon-addendum-user-scope.md | User-scope relocation + context-discipline overlay for the concept-synthesis skill chain | addendum | sb-tooling | open | extends create-a-skill-chain-kind-horizon.md |
```

(Schema match: read existing INDEX.md to confirm exact column order before append.)

---

## Open Questions Deferred to Implementation

1. **Stage skill descriptions:** the rewrites in the Frontmatter section are draft; refine during Phase A by reading other user-level skills' descriptions for tone-match.
2. **Config file location precedence:** if both `<workspace>\.claude\concept-chain.json` AND `<workspace>\.claude\settings.json` (with a `concept-chain` section) exist, which wins? Recommendation: `concept-chain.json` is canonical; ignore any `concept-chain` section in settings.json with a one-line warning. Lock during Phase B.
3. **Should the orchestrator detect that it's running in The Single Brain repo and apply slightly different defaults** (e.g. always-on INDEX even if config missing)? Probably no — special-casing one workspace defeats the user-scope generalization. Decline unless a concrete need surfaces in Test A.
