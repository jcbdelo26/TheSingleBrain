# SingleBrain Handoff 2026-05-27 — Codex Priming: Full-Substrate Multi-Lens Assessment

**Purpose:** Prime Codex to the *entire* Single Brain codebase — governance substrate, live n8n/BQ/Pinecone infra, and the Claude-Code/Codex tooling layer — before it independently re-assesses and proposes its own reshape plan. This handoff **consolidates unresolved diffs, drifts, and discontinued specs** and assesses across architectural / structural / security / compliance / scalability lenses. It does **not** prescribe edits — Codex re-assesses with fresh eyes (operator decision: "independent assessment first").

**Author:** Claude (Opus 4.7), main-context synthesis over 3 parallel Explore/general-purpose sub-agents (one per layer) + direct ground-truth verification of high-stakes claims.
**Branch:** `feature/wf-11-meet-recording-sync` · **As-of:** 2026-05-27 · **Operator:** josh
**Predecessor handoff (live-state authority):** [`SingleBrain_Handoff_2026_05_27_hook_reenablement_deferral_adr_0008.md`](SingleBrain_Handoff_2026_05_27_hook_reenablement_deferral_adr_0008.md) and the 2026-05-26 PM Wave-A handoff. This document is *additive context for Codex*, not a supersession of live-state.

---

## ⚠️ READ FIRST — Verification provenance (do not skip)

This assessment was produced by sub-agents, then **key numeric/severity claims were ground-truth-verified in main context.** Three sub-agent findings were **FALSIFIED** on verification and are corrected below. Codex should trust the corrected values, not re-derive from the raw agent narratives:

| Sub-agent claim | Status | Ground truth |
|---|---|---|
| SOP Deviations register has only 3 entries; #4–#10 "missing/truncated" (flagged HIGH) | ❌ **FALSE** | `docs/SingleBrain_SOP_Deviations.md` is **complete: 11 deviations (#1–#11) + #0 template, 1290 lines.** The agent read a truncated window. **No action needed here.** |
| reports/ = 114 files, 27 orphans, 23.7% INDEX drift | ⚠️ **UNRELIABLE** | `git ls-files reports/*.md` = **180 tracked**; a bare `ls` showed 114. Orphan ratio is real but the *number* is unverified — recompute before asserting. |
| `.agents/` missing all 6 agents | ✅ **TRUE** | `.agents/skills/` has 9 skill dirs, **zero agent definitions.** Confirmed. |
| `session-handoff` SKILL.md drifted between trees | ✅ **TRUE** | `.claude/` = 162 lines (file-based), `.agents/` = 79 lines (chat-only). Confirmed incompatible. |

**Lesson for Codex (load-bearing):** Single Brain has a documented discipline — *live-surface receipts > review rounds* (MEMORY `feedback_live_surface_receipts`). Sub-agent exploration is a review round. Verify counts/severities against `git ls-files`, `wc -l`, and actual file reads before acting on them.

---

## Codebase orientation (what this repo actually is)

The Single Brain is **a documentation/spec/governance substrate layered over external live infrastructure** — it is NOT a conventional application codebase. There is almost no executable code in-repo; the "code" is:
- **Live n8n workflows** (hosted SaaS, mutated via the `n8n-direct` MCP) — WF-11 (47 nodes, Meet→BQ→Pinecone) is the active subject.
- **BigQuery** datasets (`single_brain_audit`, `caio-engagements`) on GCP project `high-bee-492616-f4`.
- **Pinecone** index `single-brain` (Builder tier), namespace `caio-engagements`.
- **Google Drive/Meet/Calendar** via DWD + SA-IAM auth.

The repo governs all of the above through: `CLAUDE.md` (operational handbook), `CONTEXT.md` (glossary), `docs/adr/` (8 ADRs), `docs/SingleBrain_*.md` (Charter, Implementation Plan, Tracker, SOP Deviations, ~55 handoffs), `reports/*.md` (~180 random-word-slug plans, rosetta in `reports/INDEX.md`), and `.claude/` + `.agents/` (skills/agents tooling, dual-tree).

**Authoritative live-state = latest handoff + Tracker + reports/INDEX.** CLAUDE.md explicitly disclaims node-count/ID currency. Do not infer live state from CLAUDE.md.

---

## LAYER 1 — Governance substrate (docs / ADRs / Tracker / reports)

### Confirmed drifts (real, verified)
- **HIGH — Tracker header stale.** `docs/SingleBrain_DecisionActionTracker.md:45` says `## Active entries (17)` but the file contains **27 rows (#1–#27)**. Rows #16/#17 are also out of sequence (#17 at line 272, #16 at line 290). *Why it matters:* any consumer trusting the header count is off by 10.
- **HIGH — Implementation Plan frozen at Week 2 (April 2026).** `docs/SingleBrain_Implementation_Plan.md` stops at WF-01/WF-02 build; says nothing of Phase-1 cutover (shipped 2026-04-30), Wave 2, or the verbatim pivot. ~6-week doc-vs-reality gap. *Why it matters:* it reads as the "step-by-step how/when" but is a stale snapshot; live-state lives in handoffs.
- **MED — CONTEXT.md → Charter broken forward-reference.** `CONTEXT.md` (lines ~76–84) lists Charter amendments (lines 24/48 "Fathom" → canonical `summary_chunk`, source is Google Meet/Gemini not Fathom) as *required* under plan `we-want-to-plan-modular-lollipop` Unit U2 — but the Charter is still v0 and **the amendments have not landed.** Charter §10.2 (~line 266) still says "Fathom recordings" too. Plan status = pre-stage. *Why it matters:* glossary promises a spec change that doesn't exist yet — a change-DAG with no enforcement that C1 (Charter) lands before C2 (CONTEXT) is treated as canon.
- **MED — INDEX self-referential drift.** `reports/INDEX.md:~131` "Drift detection" block hardcodes "69 rows" while the body has grown (74+ primary rows per 2026-05-26 PM Addendum). The drift-counter itself is drifted.
- **MED — `reports/` orphan ratio (number unverified).** There are tracked `reports/*.md` files not present in `INDEX.md` (e.g. `plan-how-we-can-flickering-scone.md` — referenced by ADR-0008 + Tracker #27 but not indexed; the 3 `we-want-to-plan-modular-lollipop*.md` files; `loop-candidates.md`; `_tmp_inventory_*.md`). Real, but **recompute the count** (sub-agent's 27/114 is unreliable; tracked total is 180).
- **LOW — ADR numbering gap.** ADRs are 0001, 0002, 0003, 0005, 0006, 0007, 0008 — **0004 is reserved-not-authored** (operator chose Tracker row #24 over an ADR for the sub-mode-absorption deferral). Risk: a future author could collide on slot 0004.

### ADR substrate (verified inventory — all real)
0001 Pre-build Gate Design · 0002 Substrate-owns-verbatim/Drive-ephemeral · 0003 Non-Meet verbatim adapter DEFERRED · 0005 Pre-build-Gate Deferral-Rationale Pattern · 0006 Loop-candidate registry signal-vs-target discipline · 0007 Counsel sign-off verbatim pivot · 0008 Hook re-enablement deferred. (No 0004.) ADR-0006's appendix enumerates askers but the *ordinal count* is inconsistent across Tracker/handoff/EOW (Codex Finding 2) — a known open audit-trail mismatch.

### Structural / scalability lens
- **Single-source-of-truth is ambiguous.** CLAUDE.md says "read the latest handoff first"; Tracker is the *enforcement* gate (`/sb-eow` blocks on overdue rows); `/sb-context` tries to unify both. Codex should validate ONE canonical answer for "current state."
- **Handoff chain: ~55 files, prose-suffixed filenames** (`_EOD_`, `_Night3_`, `_PM_`) that are **not timestamp-sortable**; up to 8 handoffs share one calendar day. At 2× this is not navigable without a `current-handoff` pointer.
- **Tracker schema creep:** base ~8 fields, but rows #19–#27 each added bespoke fields (`pre_build_gate_eval`, `drift_class`, `action_at_trigger`, `pending_apply` status not in the declared enum). Sustainable now; fragile at 54 rows.

---

## LAYER 2 — Live infra (n8n / BigQuery / Pinecone / auth / compliance)

**Net state:** infra is **stable and frozen** at the WF-11 (47-node) + Phase-1-BQ + U14-Pinecone baseline. Everything verbatim-related is **spec-complete / apply-pending behind a gate stack.** Zero production-state mutations in the last ~2 sessions — all recent work is governance/spec.

### Workflow inventory (IDs from latest handoffs)
| WF | ID | Status |
|---|---|---|
| WF-11 Meet→BQ→Pinecone | `IVkTrwmXcpuGDu6J` | ACTIVE, 47 nodes |
| WF-11b-Commands (Promote) | `90AxnfJckVb1X2Z1` | ACTIVE, 18 nodes |
| WF-08 Health Monitor | — | **DEACTIVATED** 2026-04-30 (enumeration bug) |
| Error Receiver (errorWorkflow target) | `2cAM8nV2jR2krrMN` | ACTIVE |
| SA-JWT one-shot DDL scaffold | `9HBb8qpLat1hdVnL` | INACTIVE (clone-source for one-shot BQ DDL) |
| WF-12 Calendar watcher | — | pre-stage/blocked (DWD runtime failure class) |
| WF-13 | — | reshaped by Business Plus upgrade; **no spec body found** (LOW — possible undocumented surface) |

- **HIGH — errorWorkflow coverage is NARROW** and only on WF-01. Does NOT catch missed Schedule fires, self-handled `continueOnFail`/`continueErrorOutput`, or staleness (→ unbuilt "Freshness Dashboard" workstream). WF-11 itself has **no errorWorkflow yet** (Stage 1b gated on Round 5 `matched_direct`). Don't assume monitoring is comprehensive; WF-08 (old monitor) is dead.
- **HIGH (live defect) — WF-11 splice drift.** A3 apply-plan (`lustrous-cascade-otter`) + U7 spec reference `Node 10 - Calendar Lookup` which **does not exist** live (real node = `Node 10 - Copy to Teams Drive`). Caught by `sb-preflight-receipts` 2026-05-26. ~15 line-edits + operator disambiguation pending. Tracker #26.

### BigQuery
- **Phase 1 audit trail LIVE** since 2026-04-16 (`indexed-spinning-steele` frozen). `conference_ledger` = 25 cols, G-B Layer-2 v1 applied 2026-05-24.
- **Phase 2 DEFERRED** — `pending_classification` needs `calendarEventId` propagation through Nodes 4/6/8/12 (4 invasive existing-node edits). Don't assume calendarEventId flows.
- **Wave A new tables authored, NOT applied:** `conference_transcripts` (+quarantine), `conference_doc_reachability_audit`, `pinecone_query_audit`, `dsar_outbox`, `client_scope_assignments`. Apply-plans A1 (`brisk-clover-fjord`) + A2 (`radiant-meadow-bison`) authored, **0 fired**.
- **Streaming-insert landmines (HIGH for any apply):** `insertAll` ignores `DEFAULT`; sandbox tier blocks streaming (403 = billing not IAM); `ALTER ADD COLUMN ... DEFAULT` → HTTP 400; use `tables.patch` when `bq` CLI broken. SA-JWT one-shot pattern is canonical for DDL when gcloud auth stuck.

### Pinecone
- **U14 rotation COMPLETE** — Node 18 (sole Pinecone write surface) → `pinecone-n8n-rw-2` (`dLsCvbOR6ZiiYtsR`), leaked key deleted.
- **MED — orphan key `f86df6a8`** is INERT but undeleted; DataPlaneEditor role **cannot** delete keys (404) — needs ProjectEditor manual web-console delete. Blocks A6 apply-plan path.
- **`/batch` Phase 2 gate OPEN** (Tier-2 S1) — awaiting operator "spawn workers" for the 16-PR verbatim pivot.
- **HIGH (architectural) — Pinecone is durability cache, NOT confidentiality control.** `metadata.text` stores retrievable verbatim; K2 authz is app-tier only. If bypassed (raw key, non-helper consumer, n8n Code node hitting Pinecone directly), verbatim returns without BQ-side authz. Three hardening paths (α IDs-only+BQ-hydrate / β envelope encryption / γ status-quo+anomaly-detection) **unbound** — Codex assessment input.

### Auth / security lens
- **11 DWD scopes, exact-match required** (narrower variant → 401 at token exchange). NOT granted: `drive.readonly`, `drive.file`, `documents.readonly`, `docs`, `bigquery.readonly`(for DWD). SA-IAM scope universe ≠ DWD universe — don't conflate.
- **Meet API two-layer entitlement (HIGH structural blocker):** `conferenceRecords.list` is organizer-gated; non-organizer attendees see 0 records. Cross-tenant transcript/recording retrieval is **structurally impossible**, not a bug. Dual-probe (Drive-ACL + Meet API both RED) is the canonical "structurally blocked vs unlucky fixture" test.
- **K2 — `client_slug` is the ONLY valid authz fact (HIGH).** `domain_key` = identity, not authz. `hermes_authorization` currently **missing `client_slug` column** (must be added). Any new agent must start with this rule.
- `transferOwnership` rules + credential redaction — see CLAUDE.md "n8n MCP Gotchas".

### Compliance lens
- **R7 round** (`privacy-compliance-checker` agent) is the 4th verification round for PII workflows (CalECPA/BIPA/GDPR). **R7 P9–P13 extension (U5) must land before any verbatim-ingest workflow fires** (HIGH gate).
- **GDPR retroactive-consent residual risk (HIGH):** U9 backfill of pre-Apr-2026 meetings where EU attendees never saw the consent prompt; compensating control = ingest only affirmative-US-classified, EU defer pending counsel.
- **Counsel sign-off State A approved** (oral, 2026-05-26, SOP Deviation #11 + ADR-0007). Verbatim pivot legally cleared at governance layer; apply still gated.
- **`sb-preflight-receipts` 9-receipt gate** mandatory before production mutation (Krez lesson: caught 5 root causes all review rounds missed). Known conflict with clone-template idiom (Receipts #1/#3/#7 assume apply workflow pre-exists).

### Gotchas = risk surface (Codex must internalize all of CLAUDE.md "n8n MCP Gotchas")
14 empirically-confirmed landmines. Highest-impact: **`validate_node` runtime-vs-static gap** (only a synthetic-test fire is a reliable runtime gate — static validation passes mode-dependent Code-node return-shape violations); **HTTP Request v4.4 JSON serialization** (`body:{}` shorthand serializes form-encoded; must use `specifyBody:"json"` + stringified `jsonBody`); the BQ `DEFAULT` family above.

---

## LAYER 3 — Tooling (skills / agents / hooks / MCP)

### Confirmed CRITICAL cross-tree gaps (verified, real)
- **CRITICAL — `.agents/` has NO agent definitions.** All 6 Single Brain agents (`presentation-curator`, `privacy-compliance-checker`, `single-brain-plan-reviewer`, + 3 demo agents) live only in `.claude/agents/`. **Codex cannot invoke any of them.** If Codex's flow calls `privacy-compliance-checker` (the R7 round!) it fails at runtime. *This directly undercuts the compliance gate above.*
- **CRITICAL — `session-handoff` SKILL.md is drifted & protocol-incompatible.** `.claude/` (162 lines) writes a file `docs/SingleBrain_Handoff_*.md`; `.agents/` (79 lines) produces a **chat-only** summary with a different audience and even a different hardcoded user path. If Codex runs `session-handoff` from its tree, **no handoff file is written** and the next Claude Code session finds nothing. Cross-agent continuity breaks silently. (This is exactly the failure class that motivated *this* handoff being written manually.)

### Other tooling findings
- **MED — dead hooks in agent definitions.** `.claude/agents/privacy-compliance-checker.md` declares `PreToolUse`/`Stop` hooks pointing at `.claude/hooks/scripts/hooks.py` — which **does not exist** (post-2026-05-26 nuke, ADR-0008). `.claude/settings.local.json` sets `disableAllHooks: true`, so they're silent no-ops. Confusing to the next reader; should be removed or annotated.
- **MED — skill dual-tree is a drift generator.** 9 sb-* skills are *supposed* to be byte-identical across `.claude/skills/` and `.agents/skills/`; `sb-context` was just mirrored (2026-05-27, commit `0a38b69`) and 8 verified identical — but `session-handoff` already drifted. No mechanism enforces parity. 18+ non-sb skills exist only in `.claude/` (unclear if Codex-exclusive-by-design or migration-incomplete).
- **MED — malformed/legacy skills in `.claude/skills/`.** ~8 dirs lack a canonical `SKILL.md` (e.g. `Agent Chatrooms.md`, `GEMINI (Self Modifying).md`, `Prompt Contracts.md`) → silently undiscoverable by the Skill tool. Cruft.
- **MED — `.mcp.json` incomplete.** Declares `playwright`, `context7`, `deepwiki`, `n8n-direct`. References elsewhere to `filesystem`, `pencil`, `codex` MCPs are not in project config (likely global) — undocumented assumption. `deepwiki` appears unused; `pencil` system-reminder is stale (no `.pen` files).
- **MED — `allowed-tools` underdeclared.** `sb-assess`/`sb-closeout` claim "read-only L2" in prose but don't enforce via `allowed-tools` (policy-vs-mechanism gap). `sb-eow` does declare an explicit list (good model).
- **Hook posture otherwise correct:** no `.claude/settings.json` (✅ per ADR-0008), `.claude/hooks/` is dead (only leftover `__pycache__` — flagged for manual delete), `disableAllHooks: true` in settings.local.

---

## Consolidated "frontier" — where the live work actually is

- **Wave A apply-plans:** 4 of 6 authored (A1–A4), **0 fired.** Tier-1 gate CLOSED (H1 spec ✅ + H2 counsel ✅). **Tier-2 S1 (`/batch` Phase 2 OK) is the single open operator gate** unblocking A1+A2 (BQ DDL). A3+A4 additionally HARD-blocked on Round 5 `matched_direct` induced-test (spec DRAFT). A5 (R7 P9–P13) + A6 (Pinecone, blocked on orphan-key delete) unauthored.
- **EOW 11+ days stale** (latest 2026-05-15); back-fill-vs-skip decision overdue.
- The verbatim-substrate pivot (`we-want-to-plan-modular-lollipop`, ADR-0002/0007) is the dominant in-flight architecture change; the unbound Pinecone confidentiality path (α/β/γ) is the single biggest open architectural decision.

---

## What Codex should do with this (independent re-assessment)

Per operator: **re-assess with fresh eyes, propose your own reshape plan — do not execute surgical edits yet.** Suggested independent-assessment entry points (highest leverage first):

1. **Resolve "single source of truth"** — handoff vs Tracker vs `/sb-context`. Pick one canonical answer; everything else points to it.
2. **Cross-tree integrity** — decide the dual-tree contract: are agents Claude-Code-only (then document in `AGENTS.override.md`), or must `.agents/` get the 6 agents? Resolve `session-handoff` to ONE protocol. Propose a parity-enforcement mechanism (pre-commit / CI byte-diff for sb-* skills).
3. **Stale-state docs** — Implementation Plan (frozen at Week 2) and the Tracker header (17 vs 27) are the two most misleading artifacts; decide refresh vs deprecate.
4. **Wave A apply readiness** — the A3 splice drift (Node 10 name) is a confirmed live defect; the Pinecone α/β/γ confidentiality decision is unbound. These gate real production work.
5. **CONTEXT.md ↔ Charter forward-reference** — close the Fathom→summary_chunk amendment loop, or change the discipline so glossary can't promise un-landed spec.

**Constraints Codex must honor (non-negotiable):**
- Pre-build Gate (ADR-0001) before proposing ANY new artifact — including tooling/config (ADR-0008 precedent).
- `sb-preflight-receipts` 9-receipt gate + synthetic-test fire before any production-state mutation; `validate_node` is NOT sufficient (runtime-vs-static gap).
- R1+R2+R3 verification minimum; +R7 (`privacy-compliance-checker`) for PII/compliance — but note that agent is **not in the Codex tree** (see CRITICAL above).
- K2: `client_slug` explicit authz before any verbatim-access logic.
- Per-file commits (CLAUDE.md Git rule). No pushes (605+ commits ahead of origin; author-rewrite must precede first push).

---

## Critical files for Codex cold-start (in order)
1. This handoff.
2. Latest live-state handoffs: `SingleBrain_Handoff_2026_05_27_hook_reenablement_deferral_adr_0008.md` + the 2026-05-26 PM Wave-A handoff.
3. `CLAUDE.md` (full — esp. "Single Brain Operations", "n8n MCP Gotchas", "Vocabulary"/Pre-build Gate).
4. `CONTEXT.md` (glossary + the open Charter-amendment items).
5. `docs/SingleBrain_DecisionActionTracker.md` (27 active entries; header corrected in Codex addendum below).
6. `reports/INDEX.md` (slug rosetta) + the Wave-A apply-plan cluster (`brisk-clover-fjord`, `radiant-meadow-bison`, `lustrous-cascade-otter`, `velvet-harbor-falcon`).
7. `docs/adr/0001`, `0002`, `0005`, `0007`, `0008`.
8. `docs/SingleBrain_Substrate_Charter_v0.md` §4 (data-layer matrix), §9–§10 (scalability + confidentiality).
9. `AGENTS.override.md` (the Codex-facing adapter).

---

---

## Codex addendum — 2026-05-27 reshape pass

Codex independently re-verified the high-risk claims in this handoff before executing the recommended docs/tooling reshape. Several claims above are now stale or superseded:

- **`.codex/agents` exists.** The three load-bearing Codex agents are present at `.codex/agents/presentation-curator.toml`, `.codex/agents/privacy-compliance-checker.toml`, and `.codex/agents/single-brain-plan-reviewer.toml`. The earlier "Codex cannot invoke any agents" finding is superseded.
- **`session-handoff` mismatch was real and was corrected.** `.agents/skills/session-handoff/SKILL.md` now uses the Single Brain file-based handoff contract: create a new `docs/SingleBrain_Handoff_YYYY_MM_DD_<slug>.md`; chat-only is not sufficient for project continuity.
- **ADR-0004 exists.** `docs/adr/0004-individual-outward-substrate-expansion-deferred.md` is present, so the ADR numbering-gap finding is superseded.
- **Tracker count drift was corrected.** `docs/SingleBrain_DecisionActionTracker.md` now says `## Active entries (27)`.
- **Top-level `reports/INDEX.md` drift was corrected for current files.** The primary table now includes the previously missing high-value top-level slugs, including `we-want-to-plan-modular-lollipop`, `loop-candidates`, `plan-how-we-can-flickering-scone`, U8/U9/U10/U14/U16 specs, and the three `_tmp_inventory_*` audit files. Drift counter now states 113 rows, excluding `reports/INDEX.md` itself.
- **Source-of-truth precedence is now explicit.** `AGENTS.override.md` and `CLAUDE.md` both define: latest handoff = live-state narrative; Tracker = deferred gates/enforcement; ADRs = durable decisions; `reports/INDEX.md` = plan discovery; `sb-context` = read-only condensation layer, not source of truth.
- **Wave A remains blocked.** No production mutation was performed. A3 still requires splice-intent resolution via `reports/a3-splice-point-drift-codex-disambiguation-package.md`, and all production changes remain behind `sb-preflight-receipts` plus the verification-round discipline.
- **ADR-0008 still stands.** Hook re-enablement remains deferred until its unblock trigger fires; no `.claude/settings.json` or project-level Claude hook was installed.

**Reshape pass complete.** Docs/tooling substrate only; no n8n, BigQuery, Pinecone, Drive, credential, or hook mutation.

**Handoff complete. Assessment consolidated across 3 layers and 5 lenses; high-stakes claims verified; 2 sub-agent findings corrected. No edits prescribed — Codex re-assesses independently.**
