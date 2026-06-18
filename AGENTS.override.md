# AGENTS.override.md — Codex adapter for The Single Brain

> **Why this file exists.** Codex reads `AGENTS.md` and `AGENTS.override.md`
> from the project root, with `override.md` winning. The plain `AGENTS.md`
> in this repo may exist as local, gitignored context, but Single Brain does
> **not** rely on `claude-mem` for fresh-session memory. Session continuity
> comes from the latest handoff plus the hookless `sb-context` skill. This
> file is the **hand-authored, committed, Codex-facing adapter**. When the
> two disagree, this file wins.
>
> **Source of truth.** All real project knowledge lives in:
>
> - [`CLAUDE.md`](CLAUDE.md) — repository conventions, n8n gotchas, Single
>   Brain Operations, Pre-build Gate vocabulary. Read this first.
> - [`CONTEXT.md`](CONTEXT.md) — canonical substrate primitives + glossary.
> - [`docs/SingleBrain_Substrate_Charter_v0.md`](docs/SingleBrain_Substrate_Charter_v0.md) — charter v0.
> - [`docs/SingleBrain_Implementation_Plan.md`](docs/SingleBrain_Implementation_Plan.md) — implementation plan.
> - [`docs/SingleBrain_DecisionActionTracker.md`](docs/SingleBrain_DecisionActionTracker.md) — deferred decisions + unblock triggers.
> - [`docs/SingleBrain_SOP_Deviations.md`](docs/SingleBrain_SOP_Deviations.md) — SOP override register.
> - [`reports/INDEX.md`](reports/INDEX.md) — rosetta for ~70 random-word plan slugs.
> - Latest `docs/SingleBrain_Handoff_YYYY_MM_DD.md` — supersedes prior handoffs.
> - `docs/adr/` — architectural decision records (ADR-0001 and onward).
>
> Do **not** duplicate those documents here. This file is an adapter.

---

## 0. Source-of-truth precedence

When sources disagree, resolve in this order:

1. **Latest `docs/SingleBrain_Handoff_*.md`** — current live-state narrative
   and next wake-up action. The latest handoff supersedes prior handoffs.
2. **`docs/SingleBrain_DecisionActionTracker.md`** — deferred decisions,
   unblock gates, review dates, and enforcement state.
3. **`docs/adr/`** — durable architectural decisions and load-bearing
   rejection rationale.
4. **`reports/INDEX.md`** — report/plan slug discovery and supersession
   rosetta.
5. **`CLAUDE.md` + `CONTEXT.md` + Charter/Implementation Plan** —
   operating rules, vocabulary, and longer-lived architectural framing.

`sb-context` is a read-only condensation layer over these sources; it is not
itself a source of truth. If this file conflicts with the list above, patch
this adapter.

---

## 1. Repository Overview

This is a working repository for **The Single Brain**, a meeting-to-vector
pipeline for ChiefAIOfficer (CAIO). It hosts:

- A complete n8n workflow stack (WF-01 … WF-13) under the operator's
  `n8n-direct` MCP, mutated only via the receipts-gated procedure described
  in §3 below.
- A growing substrate of BigQuery tables (`high-bee-492616-f4.single_brain_audit`)
  + Pinecone indexes (`single-brain`, `caio-engagements`, etc.) accessed
  through service accounts with strict DWD scope rails.
- Source-of-truth markdown documents in `docs/` + `reports/` that govern
  every change to the live infrastructure.
- Tooling for two coding agents: **Claude Code** (`.claude/`, `CLAUDE.md`)
  and **Codex** (`.codex/`, `.agents/skills/`, `AGENTS.override.md`).

If you are Codex and you are reading this file: you are on the right page.

---

## 2. Project Map

```
The Single Brain/
  CLAUDE.md                # Claude Code project brief — also the source of truth for Codex
  CONTEXT.md               # canonical vocabulary + substrate primitives
  AGENTS.md                # local/gitignored context if present; not a source of truth
  AGENTS.override.md       # THIS FILE — Codex adapter, committed
  PLAN.md                  # operator-decision-ready bundle spec v0
  README.md                # public-facing repo overview

  docs/
    SingleBrain_Substrate_Charter_v0.md
    SingleBrain_Implementation_Plan.md
    SingleBrain_DecisionActionTracker.md
    SingleBrain_SOP_Deviations.md
    SingleBrain_Handoff_*.md            # latest one wins
    SingleBrain_EOW_*.md                # weekly estimate-of-work
    adr/                                # 0001..0007 + README
    runbooks/

  reports/
    INDEX.md                            # slug → purpose/type/workstream/status rosetta
    <random-word>-<random-word>-<random-word>.md   # plans, post-mortems, reviews

  active/
    verification/                        # preflight receipt JSONs

  config/                                # n8n / Pinecone / sensitivity config
  presentation/                          # the public presentation (HTML)
  scripts/                               # one-off helper scripts
  tests/                                 # n8n workflow fixtures + spec tests

  .claude/                               # Claude-side: skills, agents, hooks, settings
  .codex/                                # Codex-side: config.toml, hooks.json, agents/
  .agents/skills/                        # Codex-side skills (Single Brain set)
```

The three layers from the tool-agnostic setup map to:

| Layer | Where |
|---|---|
| **1. Shared knowledge** | `CLAUDE.md`, `CONTEXT.md`, `docs/`, `reports/`, `README.md`, `PLAN.md` |
| **2. Workflows (Skills)** | `.claude/skills/` (Claude) ↔ `.agents/skills/` (Codex) |
| **3. Tool-specific config** | `.claude/` (Claude) ⟂ `.codex/` (Codex) — do not merge |

---

## 3. Doing Single Brain work — non-negotiable rules

These are abbreviated. The canonical text lives in `CLAUDE.md` § "Single
Brain Operations" — read it before any change to the live infrastructure.

1. **Read the latest handoff first.** `docs/SingleBrain_Handoff_YYYY_MM_DD.md`
   supersedes everything older. Plans referenced by slug live in `reports/`;
   `reports/INDEX.md` is the rosetta. Use `sb-context` for a hookless
   fresh-session brief when you need the startup state condensed.
2. **3-round verification minimum** for any production n8n modification:
   - R1 (sub-agent: code mechanics)
   - R2 (Codex `/co-validate` or equivalent staff-engineer review)
   - R3 (sub-agent: concrete MCP payload pre-apply, using
     `validate_node` + `tools_documentation`)
   - For PII/compliance workflows: add R7 via the
     `privacy-compliance-checker` agent (`.codex/agents/privacy-compliance-checker.toml`).
3. **Live-surface receipts > review rounds.** Before any one-shot fire,
   run the `sb-preflight-receipts` skill — it emits a 9-receipt JSON
   audit to `active/verification/`. Don't rely on review chains to catch
   live-state drift; probe production state directly.
4. **`/sb-closeout` after every plan or development branch.** Syncs
   handoff + EOW + Implementation Plan + SOP Deviations + MEMORY index.
   Never auto-commits.
5. **SOP deviations log to `docs/SingleBrain_SOP_Deviations.md`.** Any
   override of the standard procedure needs a row with
   who/when/why/compensating-controls.
6. **Pre-build Gate** (3-question discipline) gates artifact creation —
   skills, commands, workflows, substrate tables, namespaces, plan slugs.
   Full text in `CLAUDE.md` § Vocabulary. Defer-then-ADR pattern for
   load-bearing rejections (see `docs/adr/0001-*` for the template).
7. **Git commit discipline.** One commit per file (per `CLAUDE.md` § "Git
   Commit Rules"). Co-author tag: `Co-Authored-By: Claude <noreply@anthropic.com>`
   on Claude-assisted commits; Codex commits should use
   `Co-Authored-By: Codex <noreply@openai.com>` for symmetry. Never bundle.
8. **Karpathy principles** (CLAUDE.md § "Coding Behavior"): think before
   coding; simplicity first; surgical changes; goal-driven execution.

---

## 4. n8n Gotchas (must-read before touching workflows)

The full list with empirical evidence is in `CLAUDE.md` § "n8n MCP Gotchas".
Codex MUST read that section before any n8n MCP mutation. The 8 highest-pain
gotchas, summarized:

1. **`executeWorkflow` v1.2 API creation bug** — MCP auto-injects
   `workflowInputs: {value: null}` which breaks lookup. Match WF-11b-Commands
   pattern: typeVersion 1.2, plain string `workflowId`, NO `workflowInputs`.
2. **`addNode` requires connections** — atomic `update_partial_workflow`
   with `addNode` + `addConnection` together.
3. **BigQuery streaming insert ignores column `DEFAULT`** — every NOT NULL
   field must be explicit in the row payload.
4. **BigQuery `ALTER TABLE ADD COLUMN` rejects `DEFAULT` clause** — omit
   `DEFAULT NULL`; nullable columns implicitly default to NULL.
5. **gcloud Workspace reauth** is broken in non-interactive shells — use
   the SA-JWT helper workflow for any GCP op.
6. **n8n HTTP Request v4.4 JSON body** — `body: {...}` shorthand serializes
   as form-encoded. Use `specifyBody: "json"` + `jsonBody:
   "={\"key\":\"value\"}"` (expression-wrapped stringified JSON).
7. **Drive `transferOwnership`** — valid ONLY on `files.update` +
   `permissions.create`; silently ignored on `files.copy`. On ownership
   transfers, `sendNotificationEmail=false` is FORBIDDEN.
8. **Meet API v2 entitlement is two-layer** — `spaces.get` is cross-tenant;
   `conferenceRecords.list` is organizer/host-filtered. Cross-tenant
   transcript reach is structurally blocked, not unlucky-fixture.
9. **`validate_node` runtime-vs-static gap** — accepts mode-dependent
   runtime contract violations as static-valid. Always run a synthetic-test
   workflow fire before declaring apply-ready.

---

## 5. Skills available to Codex

Located at `.agents/skills/<name>/SKILL.md`. Ported from `.claude/skills/`
on 2026-05-26 (Single Brain operations subset).

| Skill | Purpose |
|---|---|
| `sb-assess` | Mid-flight project-wide state assessment + next-best-action |
| `sb-closeout` | Post-plan synchronization of handoff/EOW/Implementation Plan/SOP/MEMORY |
| `sb-eow` | Generate a weekly Estimate-of-Work for Friday week-endings |
| `sb-clarity` | Non-technical status briefing for stakeholder alignment |
| `sb-preflight-receipts` | 9-receipt JSON audit before production mutations |
| `sb-parallel-streams` | Plan a collision-safe next workstream when ≥2 sessions running |
| `sb-autonomous-loop` | Long autonomous dev loop on a curated workspace candidate |
| `sb-context` | Hookless fresh-session startup brief from handoff/EOW/Tracker/ADRs/MEMORY |
| `session-handoff` | File-based end-of-session handoff writer for `docs/SingleBrain_Handoff_*.md` |

The full general-purpose / experimental skill set (`co-validate`, `diagnose`,
`grill-me`, `prototype`, etc.) remains Claude-side at `.claude/skills/` and
is **not** ported. If Codex needs one, port on demand and append to the
table above in the same PR.

---

## 6. Sub-agents available to Codex

Located at `.codex/agents/<name>.toml`. TOML siblings of the Claude `.md`
agents in `.claude/agents/`:

| Agent | Purpose | Source |
|---|---|---|
| `single-brain-plan-reviewer` | Reviews WF-* changes against active plan constraints (M1-M6 / N1-N10 / G1-G3 / D1-D2) | `.claude/agents/single-brain-plan-reviewer.md` |
| `privacy-compliance-checker` | 13-check CalECPA/BIPA/GDPR compliance review (P1–P13, expanded for verbatim substrate) | `.claude/agents/privacy-compliance-checker.md` |
| `presentation-curator` | Presentation slide / structure / styling edits | `.claude/agents/presentation-curator.md` |

Demo agents (`weather-agent`, `time-agent`) remain Claude-only — they are
example scaffolding, not load-bearing for Single Brain work.

---

## 7. Maintenance habits (§8 of the tool-agnostic setup)

- **Project instructions:** `CLAUDE.md` is the source of truth. This file
  is an adapter — keep it short and pointer-driven. Do not duplicate
  CLAUDE.md sections; reference them.
- **New Claude skill?** If Codex should also use it, copy
  `.claude/skills/<name>/` → `.agents/skills/<name>/` in the same PR and
  add it to the §5 table above.
- **New Claude sub-agent?** If Codex should also spawn it, mirror
  `.claude/agents/<name>.md` → `.codex/agents/<name>.toml` (TOML
  `developer_instructions = """..."""` wraps the Claude body verbatim)
  and add it to the §6 table.
- **New shared knowledge?** Lives in `docs/`, `reports/`, `CONTEXT.md`, or
  `CLAUDE.md`. NOT in `.claude/` and NOT in `.codex/`.
- **Drift catch-points:** the `presentation-curator` agent self-evolves
  after every execution (§5d of its TOML); the rest of the agents/skills
  rely on you to keep them synced. Run `sb-closeout` after any plan ends.

---

## 8. Codex CLI quick-start (Windows / PowerShell)

```powershell
# From the project root (e:\The Single Brain):
codex                            # interactive session, picks up AGENTS.override.md + .codex/config.toml
codex -m gpt-5 "your prompt"     # one-shot

# Hooks (already wired in .codex/hooks.json) require python3 on PATH:
python3 --version                # if missing, install Python 3.11+ and re-open shell

# A handoff between Claude Code and Codex:
#   1. End the source session with /session-handoff.
#   2. Start the target session with /sb-context or paste:
#      "continue docs/SingleBrain_Handoff_<latest>.md"
# Single Brain handoffs are repository files, not chat-only summaries.
```

---

_This file is the adapter described in the "Tool-Agnostic Coding Agent Setup"
guide (`C:/Users/ADMIN/Downloads/Claude to Codex/tool-agnostic-setup.html`).
Last reviewed 2026-05-26._
