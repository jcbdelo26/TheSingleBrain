# Stage-1 Codebase Inventory — windswept-archive

_Generated: 2026-05-22 · Stage 1 of the meeting-recording-automation alignment exercise_
_Slug: `windswept-archive-inventory-2026-05-22`_
_Branch: `feature/wf-11-meet-recording-sync`_

## What this document is

This is a **codebase-side** inventory across three semantic buckets — **apps**, **infrastructure**, **services** — produced by 3 parallel sub-agents on 2026-05-22 in service of Stage 2 (the Diagnostic Alignment Memo comparing the PM's Google Doc proposal against current Single Brain reality).

This document does NOT include:
- Live n8n MCP probes (codebase-only inventory)
- Live BQ queries or Pinecone reads
- The PM's Google Doc contents (gathered separately in Stage 2)

Source temp files (preserved for audit): `reports/_tmp_inventory_apps.md` (113 lines), `reports/_tmp_inventory_infrastructure.md` (164 lines), `reports/_tmp_inventory_services.md` (193 lines).

## Executive summary

**Apps** (user-facing surfaces) — Stable but quiet. Presentation deck (76 slides) is wired to `presentation-curator` but content-stale since 2026-03-19. Weather orchestration demo is healthy. Only 1 truly user-invocable skill (`time-skill`). **10 unreferenced skills** in `.claude/skills/` flagged as dead-code candidates.

**Infrastructure** (Claude Code plumbing) — Active and well-organized. 6 subagents, 19 skills (13 internal + 1 user-invocable + 5 unclassified), 24 hook events, 7 best-practice + 5 implementation + 9 tips docs. `sb-eow` auto-detect was broken for 7 days (2026-05-12 → 2026-05-20), fixed via 3-commit keen-plum amendments. One security flag: `GEMINI_API_KEY` hardcoded in `.claude/settings.local.json` (git-ignored, no current risk).

**Services** (operational AIOS) — The substrate is mid-flight. Stage gates are all open at once: G-A criterion 2 (`matched_direct` organic fire) PENDING, Charter §10.2 amendment PENDING (Tracker #18), Bundle Spec v0 (PLAN.md) PENDING Josh decision, Wave 2 BQ tables (`state_transitions`, `exception_registry`, `lens_decisions`, `latency_observations`) NOT YET CREATED, Hermes (council-calls bundle) NOT YET BUILT. **16 of 17 Tracker rows overdue as of today.**

## 1. Core paths (cross-bucket roll-up)

| Bucket | Path | Purpose | Authority |
|--------|------|---------|-----------|
| apps | `presentation/index.html` | 76-slide deck | Delegated to `presentation-curator` agent |
| apps | `orchestration-workflow/` | Weather demo flow | Drives demo skill pattern |
| apps | `.claude/commands/weather-orchestrator.md` | Demo entry-point | Slash command |
| apps | `.claude/skills/time-skill/SKILL.md` | **Only user-invocable skill** | `user-invocable: true` |
| infra | `.claude/settings.json` | Master config (478 lines, 24 hooks) | Team-shared |
| infra | `.claude/settings.local.json` | Personal overrides (13 lines) | Git-ignored |
| infra | `.claude/agents/*.md` | 6 subagents | Active |
| infra | `.claude/hooks/` | Event dispatch (hooks.py + guards) | Active |
| infra | `.claude/rules/` | 2 enforcement rules (markdown-docs, presentation) | Glob-triggered |
| infra | `CLAUDE.md` | 165-line project instructions + Vocabulary | **Authoritative** |
| infra | `PLAN.md` | Bundle Spec v0 (uncommitted) | Draft |
| svc | `docs/SingleBrain_Handoff_2026_05_19.md` | Live-state truth-source | **Truth-source** |
| svc | `docs/SingleBrain_Substrate_Charter_v0.md` | 13-section 4×2 matrix | **Truth-source** |
| svc | `docs/SingleBrain_DecisionActionTracker.md` | 17 deferral rows | **Truth-source** (16 overdue) |
| svc | `docs/SingleBrain_SOP_Deviations.md` | 10 deviations on record | **Truth-source** |
| svc | `docs/adr/0001-pre-build-gate-design.md` | Pre-build Gate ADR | Truth-source (architectural) |
| svc | `reports/INDEX.md` | Slug rosetta (~78 rows; self-reports 69 — stale) | Truth-source (with drift) |

## 2. Apps bucket — user-facing surfaces

### 2.1 Presentation (`presentation/index.html`)

- 76 slides, monolithic HTML; embedded CSS (~200 lines) + inline JS
- Last content commit: 2026-03-19 (renaming-only since)
- Wired to `presentation-curator` agent with 3 preloaded skills (vibe-to-agentic-framework, presentation-structure, presentation-styling)
- **Status: agent architecturally ready but slides dormant.** Coupling enforced via `.claude/rules/presentation.md` (delegation-only, doc-level enforcement, no MCP guard).

### 2.2 Orchestration demo (`orchestration-workflow/`)

- 5 files: doc + diagram + GIF + sample SVG output + sample markdown output
- Demo pattern: `/weather-orchestrator` command → `weather-agent` (with preloaded `weather-fetcher` skill) → `weather-svg-creator` skill writes outputs
- **Status: stable**, outputs consistent with CLAUDE.md claims

### 2.3 User-invocable surfaces

| Surface | Type | Entry point | Status |
|---|---|---|---|
| time-skill | Skill (`user-invocable: true`) | `/time` | Stable |
| weather-orchestrator | Slash command | `/weather-orchestrator` | Stable |
| time-command | Slash command | `/time-command` | Stable |

**Skill-tool routing question**: `time-skill` is both user-invocable AND paired with `/time-command`. Two entry points; unclear if intentional.

### 2.4 Dead-code candidates (10 unreferenced skills)

Apps-bucket finding — these 10 skills in `.claude/skills/` have zero external references:

1. `Agent-Chatrooms`
2. `GEMINI (Self-Modifying)`
3. `Model Chat Skill` (only self-reference in `model_chat.py` helper)
4. `Multi-Agent Chrome Agent Skill` (only in a CEO Context doc, not invoked)
5. `Multi-Agent MCP Orchestration`
6. `Multi-Chrome Agent Workspace` (only in CEO Context as infrastructure ref)
7. `Prompt Contracts`
8. `Reverse Prompting`
9. `Stochastic Multi-Agent Consensus`
10. _(10th referenced but unnamed in source report — needs verification)_

No deprecation markers. Some have `.md` docs but not `SKILL.md` frontmatter — suggesting experimental or archived.

> **Cross-bucket reconciliation**: Infrastructure bucket §8 said "no dead code candidates identified." The discrepancy is because the infrastructure scan focused on agents/skills referenced from CLAUDE.md and rules, while the apps scan grepped for any external reference. **Apps finding wins** — needs operator triage.

## 3. Infrastructure bucket — Claude Code plumbing

### 3.1 Configuration

- `.claude/settings.json`: 478 lines, 38 allow + 22 deny permissions, 24 hook events, MCP plugin config (Pinecone)
- `.claude/settings.local.json`: 13 lines, n8n-direct write perms, **`GEMINI_API_KEY` hardcoded** (git-ignored)
- Environment: `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=80`
- Status line: custom echo
- Hierarchy: managed → CLI args → settings.local.json → settings.json → `~/.claude/settings.json`

### 3.2 Subagents (6)

| Agent | Model | Key role | Status |
|---|---|---|---|
| `presentation-curator` | sonnet | Delegated presentation-edit gate; 3 preloaded skills; self-evolves | Active |
| `single-brain-plan-reviewer` | sonnet | Validates WF-11/12/13 against plan constraints M1-M6/N1-N10/G1-G3/D1-D2 | **Active, production-gating** |
| `privacy-compliance-checker` | sonnet | CalECPA/BIPA/GDPR pre-activation gate (R7 round) | Active |
| `development-workflows-research-agent` | sonnet | Read-only research gate | Active, low usage |
| `weather-agent` | sonnet | Demo agent-skill pattern (preloaded `weather-fetcher`) | Active (demo) |
| `time-agent` | haiku | PKT time display | Active (demo) |

### 3.3 Hooks

- `hooks.py` (18 KB) — main dispatcher, 24 event types, async 5s timeout
- `config-guard.py` (2.1 KB) — blocks unversioned `.env*` edits
- `json-validator.py` (1.9 KB) — PostToolUse JSON structure validator
- `hooks-config.json` (team) + `hooks-config.local.json` (personal, git-ignored)
- `sounds/` (ElevenLabs TTS) — per-event audio cues

### 3.4 Internal skills (13)

| Skill | Discipline | Status |
|---|---|---|
| `n8n-workflow-validator` | 11-constraint C1-C11 validator | Production-use |
| `sb-closeout` | Rigid; Phase 3 Priority-0 Pre-build Gate enforcement | Shipped 2026-05-19 |
| `sb-preflight-receipts` | Rigid; 9-receipt JSON audit | Active |
| `sb-eow` | Weekly digest | **Fixed 2026-05-20** after 7-day break |
| `sb-assess` | Tactical next-action recommender | Created 2026-05-20 |
| `sb-clarity` | Architecture Q&A | Active |
| `session-handoff` | End-of-session capture | Active |
| `wf-status-checker` | Workflow health | Active |
| `workspace-cleanup` | Tidy utility | Active |
| `karpathy-guidelines` | Code-impl discipline enforcer | Active |
| `grill-me` | Hypothesis-testing interrogation | Active |
| `subagent-verification-loops` | 3-round verification discipline | Active |
| `weather-fetcher` | Demo agent-skill | Active |

### 3.5 Documentation surface

- `best-practice/` (7 files) — CLI flags, commands, MCP, memory, power-ups, settings, skills, subagents
- `implementation/` (5 files) — agent teams, commands, scheduled tasks, skills, subagents walkthroughs
- `tips/` (9 files) — Boris Cherny + Thariq tips + 2 verification checklists
- `changelog/` (6 files) — command/settings/skills/subagents/concepts + 2 verification

### 3.6 Infrastructure-bucket bugs / drift

- **Fixed**: `sb-eow` stale-name break (2026-05-12 → 2026-05-20, commits 5f14f38/fff1a27/0a1e92c)
- **Active flag**: `GEMINI_API_KEY` hardcoded in settings.local.json — git-ignored, but future audit recommendation
- **Open**: presentation-curator delegation enforcement is doc-only (no Edit/Write MCP guard like `config-guard.py` has)

## 4. Services bucket — operational AIOS

### 4.1 n8n workflow surface (codebase-side, no live probe)

| WF ID | Status | Nodes | Last-known issue |
|---|---|---|---|
| **WF-01 GHL Ingestion** | ✅ Active | 9 | None; errorWorkflow attached |
| WF-02 Fathom Ingestion | ⚠️ Inactive | 17 | DNS/webhook unresolved |
| WF-04 Slack Ingestion | ✅ Active | 11 | Sub-500ms fast-exit |
| WF-05 Drive Ingestion | ✅ Active (skeleton) | 14 | **Zero confirmed fires** (≥20d stale per EOW Probe 6) |
| WF-05a Drive Watch Renewal | ✅ Active | 5 | None |
| WF-07 Calendar Ingestion | ✅ Active | 13 | None |
| WF-08 Health Monitor (legacy) | ⛔ Deactivated 2026-04-30 | — | Enumeration bug; archive pending |
| **WF-11 Meet Recording Sync** | ✅ Active | **47** | G-A criterion 2 (`matched_direct`) PENDING induced-test fire |
| WF-11b-Promote | ✅ Active | 18 | No spec doc — handoff prose only |
| WF-11b-Commands | ✅ Active | 8 | Sig-verified |
| WF-12 Calendar Watcher | ✅ Active | 19 | 3-min polling |
| WF-BQ-Audit-Insert | ✅ Active | 4 | Fix C deferred (Tracker #2) |
| Error Receiver (errorWorkflow target) | ✅ Active | 3 | NARROW coverage (no missed-Schedule, no staleness) |
| Round5-BQLookup-Probe | ✅ Available | — | Last fire 2026-05-19 exec 43985 PASS — stakeholder gate CLOSED |
| Krez-Registry-Insert-OneShot | ✅ Shipped 2026-05-07 | — | Fix B/C deferred |
| Krez-Transcript-Summary-Ingest-OneShot | ✅ Shipped 2026-05-07 | — | Live in `caio-engagements` (4 records under conf `53dd312108056fb1`) |
| HumanInTheLoop registry insert | ⛔ Not yet built | — | Blocks Hermes Phase-1 graduation |

### 4.2 BigQuery substrate (`single_brain_audit` dataset)

| Table | Status | Notes |
|---|---|---|
| `conference_ledger` | ✅ Phase 1 baseline (20 cols) + `recording_file_id` | Layer-2 v1 (5 cols) **NOT applied** per probe 2026-05-14 `xqBFGZMxfBkvh4M9` |
| `client_folder_registry` | ✅ Stable since 2026-04-29 | Keyed by `domain_key STRING NOT NULL` (was `client_id`); 5 active CAIO domains |
| `domain_alias` | ✅ Stable since 2026-04-29 | Operator-managed |
| `state_transitions` | ⛔ Not created | Charter §4.2 gap; Wave 2.3 deferred |
| `exception_registry` | ⛔ Not created | Charter §8 / §2.1; Wave 2.6 deferred; required for M7 (≥4 wks data) |
| `lens_decisions` | ⛔ Not created | Wave 2.5 |
| `latency_observations` | ⛔ Not created (view) | Wave 2.4 gate |
| `vw_conference_ledger_hermes` + `hermes_*` | ⛔ Not created | Hermes blocked on fail-closed client_slug preflight + dedicated SA/DWD |
| `guardrail_receipts` | DEFERRED | Receipts are filesystem artifacts today; wait for ~50+ organic rows |

### 4.3 Pinecone namespaces

| Index | Namespace | Corpus | Consumers |
|---|---|---|---|
| caio main | `caio-engagements` | Matched/promoted meeting content | WF-11b-Promote (W), surfaces (R) |
| caio main | `caio-pending-review` | Unreviewed metadata pre-PM-approval | WF-11 Node 18b (W), Slack-bridge (R) |
| caio main | `raw-events` (M4) | DEFERRED — ontology-agnostic substrate | Tracker #3; unblock = second-vertical commitment |

**Substrate-vs-lens warning**: Charter §1.1 finding — `caio-engagements` is **substrate-pretending** (its domain enums bake one vertical's lens into supposed-raw substrate). `raw-events` is the substrate-honest decoupling.

### 4.4 Drive governance

- **teams@ Drive** — organizer-tier landing zone (Node 10 copies recording, Node 10b moves to per-client folder)
- **Path Z** — Deviation #4: non-teams@ organizers get metadata-only routing (no Drive copy)
- **Shared Drives in play**:
  - `0AP5Cm7984RIpUk9PVA` (Client Fulfillment) — **OUTSIDE Charter §10.2 scope** per jazzy-dolphin; Tracker #18 next review 2026-05-26
  - "Single Brain — Raw" + "Single Brain — Promoted" — only Drives in ingestion scope
- **DWD scope list** (verified 2026-04-23): `admin.directory.user.readonly`, `calendar`, `calendar.events`, `calendar.events.readonly`, `meetings.space.*`, `cloud-platform`, `openid`, `userinfo.email`, `drive` (full). NOT granted: `drive.readonly`, `drive.file`, `documents.readonly`, `docs`, `bigquery.readonly` (DWD). SA-IAM has `bigquery.readonly`.
- **Folder-structure plan** (`partitioned-rocket`) — APPROVED 2026-04-27; ships post-Phase-C; first action = P1 Node 14 short-circuit fix (SHIPPED 2026-04-28)

### 4.5 reports/INDEX.md health

- INDEX rows: **~78** (INDEX.md self-reports 69 at line 99 — **stale**)
- `*.md` files on disk: 81 (including INDEX itself) → 80 reports
- Orphans (on disk, not in INDEX): `round5-induced-test-operator-runbook.md`, possibly `a-peer-in-chiefaioffcer-golden-brook.md`, plus `_tmp_inventory_*.md` siblings (ignored prefix)
- Status distribution: ~13 active, ~36 shipped, 3 superseded, ~6 frozen, ~6 pre-stage, 0 abandoned

### 4.6 Services-bucket known bugs / open incidents

1. n8n executeWorkflow v1.2 auto-injection bug (CLAUDE.md)
2. n8n HTTP Request v4.4 JSON body serialization (CLAUDE.md)
3. BQ streaming insert ignores column DEFAULTs (CLAUDE.md)
4. R3 `validate_node` runtime-vs-static gap (CLAUDE.md, 2026-04-30)
5. WF-05 zero-fires (20+ days stale per EOW)
6. WF-02 INACTIVE (Fathom DNS unresolved)
7. **G-A criterion 2 PENDING** — `matched_direct` organic fire never observed; induced-test now production-state-accurate, awaiting operator fire
8. Tracker rows mass-overdue (16 of 17, `next_review_date: 2026-05-18`)
9. Fix B (WF-11b snake_case fallback) + Fix C (WF-BQ-Audit-Insert normalization) deferred (Tracker #1 + #2)
10. `.claude-code-security-review` gitlink mode 160000 without `.gitmodules` registration (Tracker #16)

## 5. Drift signals (highest-value section)

Each drift = 1 line + citations.

### Cross-bucket drifts

D1. **Apps-vs-infrastructure dead-code disagreement** — Apps §2.4 lists 10 unreferenced skills; Infra §3.6 says "no dead code". Apps finding wins; needs operator triage. Citation: `_tmp_inventory_apps.md:58-70` vs `_tmp_inventory_infrastructure.md:128`.

### Apps-bucket drifts

D2. **Presentation slides dormant** — `presentation-curator` agent + 3 skills wired, but `presentation/index.html` last content-modified 2026-03-19. Architecturally ready, content-stale. Citation: `CLAUDE.md:24` vs `presentation/index.html` (git log).

D3. **time-skill double-entry-point** — `time-skill` (user-invocable) AND `/time-command` both exist. Intentional or retire one? Citation: `.claude/skills/time-skill/SKILL.md` vs `.claude/commands/time-command.md`.

### Infrastructure-bucket drifts

D4. **Pre-build Gate runtime read unverified** — MEMORY says canonical in CLAUDE.md § Vocabulary; CLAUDE.md DOES contain the block; `/sb-closeout` Phase 3 Priority-0 *should* read at runtime — needs next-closeout verification. Citation: `CLAUDE.md` § Vocabulary vs `.claude/skills/sb-closeout/SKILL.md` Phase 3.

### Services-bucket drifts

D5. **INDEX.md self-report stale** — Declares 69 rows at line 99; table has ~78 rows. Citation: `reports/INDEX.md:99` vs `reports/INDEX.md` table rows.

D6. **PLAN.md tri-source conflict** — `git status` shows `M PLAN.md` (uncommitted); Handoff 2026-05-19 says "Josh Decision Box pending"; MEMORY (2026-05-17) says "operator-decision-ready". Three states reported. Citation: `git status` vs `docs/SingleBrain_Handoff_2026_05_19.md:144` vs `MEMORY.md` Bundle Spec entry.

D7. **Tracker rows mass-overdue** — 16 of 17 rows have `next_review_date: 2026-05-18`; today is 2026-05-22 (4 days past). Per Tracker §Enforcement, `/sb-eow` should block Friday 2026-05-22 EOW publication. Citation: `docs/SingleBrain_DecisionActionTracker.md:57+` vs upcoming EOW.

D8. **Charter §10.2 amendment status** — jazzy-dolphin lessons (Tracker #18) require amendment before Client Fulfillment Drive ingest. Charter unchanged since 2026-05-12. Citation: `reports/verify-and-provide-clarity-jazzy-dolphin-lessons.md` §6 vs `docs/SingleBrain_Substrate_Charter_v0.md` §10.2.

D9. **G-A criterion 3 status alignment** — EOW 2026-05-15 initially reported SLIPPED; post-EOW addendum says SATISFIED via Deviation #10; Handoff 2026-05-19 says ✅ SATISFIED. Implementation Plan may not yet reflect §10 ratification. Citation: `docs/SingleBrain_EOW_2026_05_15.md:35` vs `docs/SingleBrain_Handoff_2026_05_19.md:96`.

D10. **Registry probe staleness self-resolved within handoff** — Handoff 2026-05-19 line 47 says 19d stale; line 102 says re-fired and gate closed. Same handoff, two states (later wins). Confirms handoff was patched mid-document. Citation: `docs/SingleBrain_Handoff_2026_05_19.md:47` vs `:102`.

D11. **WF-08 deactivation echo** — Older reports (`indexed-spinning-steele`) still reference WF-08 health pattern as authoritative. CLAUDE.md says errorWorkflow `2cAM8nV2jR2krrMN` is canonical. Citation: `CLAUDE.md` § "Health-monitoring ground truth" vs `reports/indexed-spinning-steele.md` (frozen).

D12. **WF-11 node count delta unstated** — Handoff 2026-05-19 says 47 nodes; CLAUDE.md mentions 14a-IF FALSE fix (recovery WF `7FKIpNbe0EF2y1By`); node count delta from prior 43 → 47 not re-stated in Implementation Plan. Citation: `docs/SingleBrain_Handoff_2026_05_19.md` § "What's LIVE" vs `docs/SingleBrain_Implementation_Plan.md`.

## 6. Open questions for Stage 2 (alignment memo)

The codebase does NOT clarify these — the PM's Google Doc would (some of them):

### About the meeting-recording mapping pipeline (services side)

Q1. **What triggers `matched_direct` vs `ghl_matched`?** Code shows Node 13 routes by `domain_key` derived from organizer + attendees, but the **deliberate intent** ("when should matched_direct fire?") vs the **mechanic** (routingReason enum) is not separated in any spec.

Q2. **What is the production contract between WF-11 and WF-11b-Promote when PM clicks Promote?** WF-11b-Promote has 18 nodes but no spec doc — only handoff prose. What columns does it mutate in `conference_ledger`? Does it intend to write a `state_transitions` row (which doesn't exist yet)?

Q3. **What is the recording-fileId reconciliation policy on Fathom replacement?** `processedFiles` staticData dedup behavior is documented for the dedup *direction* but not the *forward direction* (legitimate replace).

Q4. **What is the contract for the transition window before `hermes_authorization` exists?** Per MEMORY K2 rule, production auth must come from explicit per-conference grant. WF-11 PM-Review TODAY uses implicit auth (`domain_key` + `client_folder_registry`). Transition window contract unspecified.

Q5. **What is Patricia/Ramona's human-facing definition of "client meeting"?** Charter §3 says PM-Review is W3-aligned (human keeps agency), but PM's mental model for Promote vs Reject is not encoded.

### About app-surface alignment

Q6. **Orphaned skills policy** — Are the 10 unreferenced skills experimental, archived, or deletion candidates? No deprecation markers found.

Q7. **presentation-curator activation** — Agent wired with 3 skills but slides dormant since 2026-03-19. Active maintenance or template awaiting activation?

### About infrastructure-surface alignment

Q8. **`presentation-curator` enforcement mechanism** — Currently doc-only (`.claude/rules/presentation.md`). Should it become an Edit/Write MCP guard like `config-guard.py`?

Q9. **Hook event coverage** — 24 events defined in `hooks-config.json`; usage across agents/commands not fully mapped. Are any configured-but-never-fired?

## 7. Stage 2 readiness

To proceed to the Diagnostic Alignment Memo:

1. ✅ **Inventory complete** (this document)
2. ⏳ **Google Doc contents needed** — `docs.google.com/document/d/1fAOOe2SXsuYAW8GL0oTfhF7ugLInWEsCoWUBuzZQgbc` is not readable from this session without OAuth. Operator to paste contents OR export to `e:\The Single Brain\` as `.md`/`.txt`
3. ⏳ **Operator to confirm**: which of the 9 open questions (Q1-Q9) the Google Doc is expected to answer, so Stage 2 can be scoped accordingly

After Stage 2, Stage 3 (divergent lens-sub-agents) fires **conditionally** on whether the alignment memo surfaces ≥1 drift between the PM's proposal and current Single Brain reality.

---

_End windswept-archive inventory · 2026-05-22._
