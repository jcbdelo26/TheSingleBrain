# Session Handoff — `/sb-eow` Live-Volumetrics Regen (2026-04-27)

**From**: Claude Code session (Opus 4.7, 1M context, 2026-04-27 mid-day)
**To**: Next Claude Code session OR Single Brain project lead
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (unchanged)
**Output style at handoff time**: Explanatory
**Plan file**: this document is itself the plan-file handoff per `/superpowers` plan-mode constraint

---

## Context

This instance was invoked to **resume `/sb-eow` execution** for `weekEnding=2026-04-25` per `reports/provide-clarity-what-s-the-splendid-journal.md` §33 (the prior session had thrashed in autocompact while running the skill). The §33.4 pre-synthesized 12-section EOW content was already written; what remained was: (1) run the 3 outstanding n8n queries to fill volumetric placeholders, (2) drop them into §33.4 Scorecard, (3) chat-preview-then-overwrite `docs/SingleBrain_EOW_2026_04_25.md`. All three sub-tasks are complete. n8n MCP was reachable this run (the prior draft had `[n8n MCP unreachable]` placeholders).

After the EOW work the user invoked `/superpowers:receiving-code-review` (skill loaded, no review fed in yet) and then asked for this handoff doc — so resume work has not begun.

---

## One-Line Summary

**`/sb-eow weekEnding=2026-04-25` execution is COMPLETE with live volumetrics; `docs/SingleBrain_EOW_2026_04_25.md` overwrites the prior `[unreachable]` placeholder version; §33.4 Scorecard in the active plan was updated with live data; 0 errors observed across 4 active SB workflows in latest 100-exec lookback per workflow (400/400 total).**

---

## What This Instance Did (Concrete Changes)

### 1. Ran 3 outstanding n8n MCP queries (per §33.3)

| Query | Result |
|-------|--------|
| `n8n_health_check` | ✅ healthy — `chiefaiofficer.app.n8n.cloud`, mcp v2.47.1, 2367 ms RTT |
| `n8n_list_workflows` | 72 workflows total; node-counts + active flags for all SB workflows match handoff expectations (WF-11=45, WF-12=19, WF-08=8, WF-01=9, WF-04=11, WF-05=14, WF-07=13, WF-02 inactive=17, WF-BQ-Audit-Insert=4, Art17 inactive=3, WF-11b-Promote=18, WF-11b-Commands=8) |
| `n8n_executions list × 5` (parallel) | 100 execs each for WF-01 / WF-04 / WF-11 / WF-12; only 4 stale execs for WF-05 |

### 2. Live volumetric findings

| Workflow | Sample window | Total fired | Success | Error | Latest exec ID | Status |
|---|---|---|---|---|---|---|
| WF-01 (`EZ9e4ZuLncqTLTu5`) | 2026-04-25T09:00 → 2026-04-27T11:00 UTC (~50hr) | 100 | 100 | 0 | 21748 | ✅ |
| WF-04 (`RaWkhRwhtTZMbXVq`) | 2026-04-25T09:00 → 2026-04-27T11:00 UTC (~50hr) | 100 | 100 | 0 | 21750 | ✅ |
| WF-05 (`o9FijbLbVX6XhlOI`) | EOW window Apr 18–25 | **0** | — | — | 10980 (stale, Apr 11) | ⚠ webhook-quiet anomaly |
| WF-11 (`IVkTrwmXcpuGDu6J`) | 2026-04-25T09:00 → 2026-04-27T11:00 UTC (~50hr) | 100 | 100 | 0 | 21751 | ✅ Path Z stable |
| WF-12 (`DSp9WdWAKhxAL3gM`) | 2026-04-27T06:03 → 2026-04-27T11:00 UTC (~5hr) | 100 | 100 | 0 | 21746 | ✅ |

**Non-obvious finding worth carrying forward**: WF-05 Drive Ingestion fired 0 times in the EOW window. It's webhook-driven from Drive change events (with `GRix7k2qj14flbYq` as the watch-renewal subworkflow). Either no Drive events triggered the channel Apr 18–25, or the watch channel renewed without firing. Likely benign (low Drive-event week), but flagged in EOW Section 8 Key Risk as a tertiary observation: **if next week shows another 0-fire window, investigate the Drive Watch Renewal channel health.**

### 3. File modifications made by this instance (uncommitted)

| File | Change |
|------|--------|
| [reports/provide-clarity-what-s-the-splendid-journal.md](reports/provide-clarity-what-s-the-splendid-journal.md) | §33.4 Scorecard table: added 6 new rows (WF-01/04/12 cadence health, WF-05 webhook-quiet observational, n8n MCP reachability) and enriched the existing WF-11 stability row with concrete exec-ID anchors. Edit lives at the §33.4 Scorecard subsection (~line 3435). |
| [docs/SingleBrain_EOW_2026_04_25.md](docs/SingleBrain_EOW_2026_04_25.md) | **Full overwrite** of prior `[n8n MCP unreachable]` placeholder version. New version (200 lines) carries: (a) 3-source conflict table for WF-12 PAUSED-vs-ACTIVE (now 3-way: Plan / Handoff / live API), (b) 19-row Scorecard with live volumetrics, (c) 15-row Platform Status Dashboard including all SB workflows + 11b subworkflows + retained probe templates, (d) §6 added new test row "Live n8n stability probe — 400/400 success", (e) §11 plain-English bottom line cites the live empirical signal, (f) footer declares MCP REACHABLE + lists the 5 queries run. |

These 2 modifications stack on top of the **7 modified files inherited from prior sessions** (per `git status` at session start): `CLAUDE.md`, `active/verification/verification_report.md`, `docs/SingleBrain_Call_Storage_Access_Overview.md`, `docs/SingleBrain_GCP_Quota_Audit.md`, `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_SOP_Deviations.md`, `reports/provide-clarity-what-s-the-splendid-journal.md` (which received this instance's §33.4 edit).

**Nothing has been committed** — all changes are in the working tree.

---

## Sanity Reads on Resume (do these FIRST)

```
1. Read docs/SingleBrain_Handoff_2026_04_25.md — narrative state up to Apr 25 evening
2. Read this file (reports/provide-a-handoff-document-wondrous-papert.md) — Apr 27 mid-day delta
3. Read docs/SingleBrain_EOW_2026_04_25.md — confirm the live-volumetrics version is on disk (footer should say "REACHABLE this run", not "UNREACHABLE")
4. git status — confirm 9 modified files (7 inherited + 2 from this instance) and the untracked .claude/skills/* artifacts
5. (Optional) Glob docs/SingleBrain_Handoff_2026_04_2[7-9]*.md — check whether a newer handoff has been written
```

---

## What's Queued Next (per latest handoff §9b + EOW §9b)

Today is **Mon Apr 27 — Phase C ship day**. Engineering work that is NOT PTO-blocked and ready for a fresh session to pick up:

| Priority | Item | Owner | Est | Gating |
|----------|------|-------|-----|--------|
| 1 | **Phase 2 R2 Codex co-validate** on `reports/phase-2-atomic-prespec.md` | Claude (background subagent via /co-validate) | 30 min | none — Apr 26 deferred work |
| 2 | **Path D Stage 1 spec finalization** (Error Receiver workflow + Freshness Dashboard spec) | Claude | 30 min | none — Apr 26 deferred work |
| 3 | **Phase C A4 cleanup**: terminology rename "rollback" → "disable matched path" | Claude | 5–10 min | none |
| 4 | **Phase C A5**: parents-removal assertion (teams@-path only) | Claude | 10 min | none |
| 5 | **R3 pre-apply review** on Phase 2 pre-spec (live read of WF-11 jsCode for Nodes 4/6/8/12; finalize concrete find/replace patches; verify Node 12 cardinality + sbCategory provenance per §5.0; draft rollback payload per §7.4.1) | Claude (subagent) | 45–60 min | depends on R2 completion |
| 6 | **Path D Stage 1 apply** (Error Receiver workflow creation → activate → set errorWorkflow on WF-01 + WF-11) | Claude + PTO co-sign | 30 min | depends on Stage 1 spec; PTO co-sign |
| 7 | **Phase 2 atomic apply** (~15 ops) | Claude + PTO co-sign | ~4 hours | depends on R3 clean + ≥1 real `sb_category=null` meeting observed + FirstData runbook sign-off |

**PTO-gated (blocked, NOT for Claude to start)**:
- Phase C N-A2 Art. 17 E2E test execution — needs auth on workflow `FyvJaRhfbnZFVMpx`
- Phase C N-A1 LIA co-sign on `docs/SingleBrain_LIA_2026.md`
- Phase C N-A7 §25.7-draft CAIO-team comms distribution

---

## Apr 27 Phase C Hard Gates (snapshot from EOW Timeline Check)

| Milestone | Status |
|-----------|--------|
| Phase 1 engineering complete | ✅ |
| Phase C ship | AT RISK YELLOW — engineering GREEN; 3 PTO-gated decisions outstanding |
| Path D Stage 1 pilot (WF-01 + WF-11) | ON TRACK pending Stage 1 spec |
| Phase 2 atomic change apply | GATED on P2-GATE-01/02/03 + sb_category=null observed |
| Path D Stage 2 (4 remaining WFs) | GATED on Stage 1 stability (May 3–4 target) |

---

## Verification This Session Already Performed

- ✅ All 5 SB-relevant workflows reachable via n8n MCP this run
- ✅ Node counts confirmed via `n8n_list_workflows`: WF-11=45, WF-12=19, WF-08=8 (still pending Path D deletion), WF-02=17 inactive — all match handoff expectations
- ✅ 400/400 success in latest 100-exec lookback across WF-01/04/11/12 — empirical evidence Path Z + Node 12 hot-patch left production stable
- ✅ EOW file written and verified (200 lines, no `[unreachable]` placeholders remain)
- ✅ §33.4 Scorecard edit verified by `Edit` tool success message

---

## Open Questions a Fresh Session May Want Answered

1. **Should the §33.4 Scorecard edit + EOW overwrite be committed before further work?** Per CLAUDE.md git rule: one file per commit. Two suggested commits:
   - `git add reports/provide-clarity-what-s-the-splendid-journal.md` → "docs(plan): §33.4 — drop live volumetrics into EOW Scorecard from Apr 27 n8n probe"
   - `git add docs/SingleBrain_EOW_2026_04_25.md` → "docs(eow): regenerate Apr 25 EOW with live n8n volumetrics; supersedes [unreachable] placeholder version"

   The other 7 inherited modifications should NOT be bundled — those are prior-session work that needs its own commit cadence.

2. **Should Implementation Plan line 305 ("WF-12 PAUSED") be patched in this session?** Per the conflict table in EOW: live API + handoff both confirm WF-12 ACTIVE. Quick one-line patch is safe but is technically a stakeholder-decision touch — defer to PTO sign-off per existing handoff convention.

3. **Should this handoff doc be promoted to `docs/SingleBrain_Handoff_2026_04_27.md` after it's reviewed?** The naming pattern in `docs/` is the canonical handoff chain; this file lives in `reports/` because it was written under plan-mode constraints. A `git mv` after exit would slot it into the chain.

---

## Critical Files (Reference, Read-Only on Resume)

- [`docs/SingleBrain_Handoff_2026_04_25.md`](docs/SingleBrain_Handoff_2026_04_25.md) — narrative state up to Apr 25
- [`reports/provide-clarity-what-s-the-splendid-journal.md`](reports/provide-clarity-what-s-the-splendid-journal.md) — active plan; §33 = `/sb-eow` resume contract; §33.4 now carries live volumetrics
- [`reports/phase-2-atomic-prespec.md`](reports/phase-2-atomic-prespec.md) — R1-reviewed; awaiting R2 + R3
- [`reports/metadata-only-consumption-ux.md`](reports/metadata-only-consumption-ux.md) — design spec, post-Phase-C build target
- [`docs/SingleBrain_EOW_2026_04_25.md`](docs/SingleBrain_EOW_2026_04_25.md) — final EOW (this instance overwrote)
- [`docs/SingleBrain_SOP_Deviations.md`](docs/SingleBrain_SOP_Deviations.md) — Deviation #4 co-signed; #5 pre-drafted (Phase 2)
- [`docs/SingleBrain_FirstData_Validation_Runbook.md`](docs/SingleBrain_FirstData_Validation_Runbook.md) — Phase 1 sign-off gate for Phase 2 apply
- [`active/verification/art_17_erasure_test_runbook.md`](active/verification/art_17_erasure_test_runbook.md) — Art. 17 PTO-auth test runbook

---

## Session-End State

**Engineering**: live state empirically clean — 0 errors across 4 active SB workflows in the most-recent 100-fire-per-workflow lookback. WF-05 zero-fire observation flagged but not actionable yet.

**Documentation**: §33.4 plan section + Apr 25 EOW now carry live volumetrics; the prior `[n8n MCP unreachable]` framing is replaced by `[REACHABLE this run]` empirical reality.

**Compliance**: no movement this instance — LIA, Art. 17, §25.7-draft all still PTO-gated.

**Empirical closures**: no new probes this instance.

**Sources of truth touched**: 2 files modified (§33.4 plan section; full EOW overwrite). 0 commits.

**Apr 27 readiness**: GREEN on engineering prep work for the 7 queued items; YELLOW on PTO-decision items (bounded effort).

**Next wake-up action recommendation**: pick item 1 from the queue table above (R2 Codex co-validate on Phase 2 pre-spec) — it's the longest-pole work that unblocks R3 + the Phase 2 atomic apply.

---

## Post-Apr-27-mid-day Developments — Folder Structure Plan (Round 4)

**Workstream**: separate from the `/sb-eow` work above. A new plan was authored, reviewed across 4 rounds, and corresponding implementation specs drafted. Still pre-apply; Phase C closure still gates application.

### One-line summary

**Folder-structure-for-call-recordings plan approved (4 review rounds: Codex R1+R2+R3 + Subagent Verification, then `/simplify` cleanup); P1 + P2 specs ship-ready (R1+R3 PASS); Phase 1 cutover spec R1-applied (R3 pending); registry bootstrap outline drafted; nothing applied to production.**

### What was completed (this developments-tail)

1. **Plan authored and approved**: [`reports/help-me-brainstorm-how-partitioned-rocket.md`](reports/help-me-brainstorm-how-partitioned-rocket.md) — Round 4 authoritative spec at the bottom; earlier sections preserved as audit trail. Architecture: `client_id → folderId` registry on existing personal Drive (`1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`); durable BQ-backed pre-copy claim replacing `staticData.processedFiles`; exact-match GHL routing; strict-Unmatched + Patricia-Promote for multi-org. **Phase 1 = teams@-organized only** (Phase 1.5 = Path Z reversal, deferred). ACL explicitly NOT delivered Phase 1 (downgraded to ❌ in brief-verification per Codex R3).

2. **P1 — Node 14 IF-short-circuit spec drafted, fully reviewed**: [`reports/p1-node14-shortcircuit-spec.md`](reports/p1-node14-shortcircuit-spec.md). R1 PASS + R3 PASS (validateOnly clean against live WF-11). Single 4-op atomic apply. Addresses Deviation #4 residual risk (v) — `Node 14 PATCH /files/null` short-circuit. **STATUS: ship-ready**, awaiting Phase C closure + user "apply P1" sign-off.

3. **P2 — BigQuery DDL spec drafted, fully reviewed**: [`reports/p2-bq-ddl-spec.md`](reports/p2-bq-ddl-spec.md) + materialized [`reports/p2-bq-ddl-tables.sql`](reports/p2-bq-ddl-tables.sql). Three new tables: `precopy_claim`, `slack_notification_dedup`, `client_folder_registry`. R3 caught critical wrong-project-name bug (spec said `caio-single-brain.wf_audit`; live is `high-bee-492616-f4.single_brain_audit`); fix applied + re-R3 PASS. R3-confirmed `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp` workflow ID, entry node, current VALID_TABLES (3 entries; `pending_classification` already present so Phase 2 coordination is a no-op). **STATUS: ship-ready**, awaiting Phase C closure + user "apply P2" sign-off.

4. **Phase 1 cutover spec drafted, R1 returned ISSUES_FOUND, fixes applied**: [`reports/phase1-cutover-spec.md`](reports/phase1-cutover-spec.md). ~22-26 op atomic apply (~+3 if Bypass-Copy needs idempotency claims per R3 trace). Inserts Node 12d (BQ pre-copy claim via `executeWorkflow → bRGv8KZdBkSccllp`), Node 12c + 12c-IF (client_id resolution + routing), modifies Node 13 (registry lookup + lazy-create with TOCTOU pre-check + sanitization), 7-node Dedup-External-Org-Alert sub-graph migration to BQ-backed dedup, removes Node 13a. **R1 found 9 issues** (2 critical: missing `"source": "database"` in executeWorkflow params; broken `_passthrough` retrieval idiom — both per [`tips/n8n-executeworkflow-api-quirks.md`](tips/n8n-executeworkflow-api-quirks.md); 3 major: sanitization regression, TOCTOU mitigation needed, Bypass-Copy idempotency replacement; 4 minor). All fixes applied. **STATUS: R3 still pending**.

5. **Registry bootstrap outline drafted**: [`reports/registry-bootstrap-outline.md`](reports/registry-bootstrap-outline.md). One-shot Python script for GHL `/contacts` page-through → `client_folder_registry` seeding + bulk-create per-client subfolders + rename legacy `Paul Jacobson/`/`Nikki Macleod/` in-place. **STATUS: outline only; R1/R3 + Python implementation deferred until P2 applied**.

6. **Memory entries persisted** (under `~/.claude/projects/e--The-Single-Brain/memory/`):
   - `project_folder_structure_plan_approved.md` — the Round 4 plan approval + key decisions, with `MEMORY.md` index updated.

### Files modified this developments-tail (uncommitted)

| File | Action |
|---|---|
| [`reports/help-me-brainstorm-how-partitioned-rocket.md`](reports/help-me-brainstorm-how-partitioned-rocket.md) | NEW — full plan with 4-round audit trail |
| [`reports/p1-node14-shortcircuit-spec.md`](reports/p1-node14-shortcircuit-spec.md) | NEW — R1+R3 PASS |
| [`reports/p2-bq-ddl-spec.md`](reports/p2-bq-ddl-spec.md) | NEW — R1+R3 PASS |
| [`reports/p2-bq-ddl-tables.sql`](reports/p2-bq-ddl-tables.sql) | NEW — materialized DDL artifact |
| [`reports/phase1-cutover-spec.md`](reports/phase1-cutover-spec.md) | NEW — R1 PASS-with-fixes-applied; R3 pending |
| [`reports/registry-bootstrap-outline.md`](reports/registry-bootstrap-outline.md) | NEW — outline; R1/R3 deferred |
| [`~/.claude/projects/e--The-Single-Brain/memory/project_folder_structure_plan_approved.md`](~/.claude/projects/e--The-Single-Brain/memory/project_folder_structure_plan_approved.md) | NEW — auto-memory entry |
| [`~/.claude/projects/e--The-Single-Brain/memory/MEMORY.md`](~/.claude/projects/e--The-Single-Brain/memory/MEMORY.md) | MODIFIED — appended index entry for the above |

### Queued next (folder-structure workstream)

| Priority | Item | Owner | Est | Gating |
|---|---|---|---|---|
| 1 | **Apply P1** (Node 14 IF-short-circuit) | Claude (after sign-off) | ~3 min apply + 30 min observation | Phase C closure + user "apply P1" sign-off |
| 2 | **Apply P2** (BQ DDL via `bq query` from Workspace-admin shell + VALID_TABLES update via MCP) | Workspace admin + Claude | ~7 min apply | Phase C closure + user "apply P2" sign-off |
| 3 | **R3 pre-apply review on Phase 1 cutover spec** | Claude (subagent) | ~30-45 min | After P1 + P2 applied |
| 4 | **Phase 1 cutover apply** | Claude + PTO co-sign | ~10 min apply + 90 min observation | After R3 PASS + post-Phase-C window |
| 5 | **Phase 1b legacy reorg** | Claude + PTO co-sign | ~30-60 min | After Phase 1 stable + R7b PASS |
| 6 | **Registry bootstrap implementation + apply** | Claude (Python) | ~30-60 min wall (incl. dry-run + spot-check) | After P2 applied |
| 7 | **Phase 1.5 (Path Z reversal) plan authoring** | Claude | separate plan | After Phase 1 stable + P3 V0 DWD probe + R7a-equivalent PASS |

### Cross-workstream coordination notes

- **Phase 2 atomic apply (queued in original handoff item 7)** and **P2 BQ DDL (queued here item 2)** both touch `WF-BQ-Audit-Insert.VALID_TABLES`. R3 confirmed Phase 2's `pending_classification` is already in live VALID_TABLES, so Phase 2's VALID_TABLES update is a no-op; whichever ships first does not block the other.
- **Path D Stage 1 apply (original handoff item 6)** modifies `errorWorkflow` setting on WF-01 + WF-11. P1 modifies WF-11 topology. The two changes are orthogonal at the n8n level (different parameters), but cutover-day scheduler-pause windows must not overlap.
- **§25.7-draft CAIO-team comms distribution (original handoff PTO-gated)** is independent of folder-structure work; nothing in folder-structure changes externally-visible communications.

### Sources of truth touched (delta — beyond original handoff's 9 modified files)

- 6 NEW files in `reports/` (folder-structure plan + 4 specs + 1 SQL artifact)
- 2 NEW files in `~/.claude/...memory/` (project memory + MEMORY.md update)
- **0 commits** — all changes are in the working tree.
- Original handoff's WF-12-PAUSED Implementation Plan inconsistency, EOW work, and inherited 7 modifications all remain untouched by this workstream.

### Sync convention going forward

Per user direction 2026-04-28: **all future developments are appended to this handoff document under "Post-Apr-27-mid-day Developments" or subsequent dated subsections.** This file is the canonical session-state record for the current work tail; per the original handoff's open question #3, after PTO review it can be `git mv`-ed to `docs/SingleBrain_Handoff_2026_04_27.md` or `2026_04_28.md` to slot into the canonical handoff chain.

---

## 2026-04-28 Update — Phase 1 Cutover Scope Revision (Path Y')

### What happened

Phase 1 cutover R3 was dispatched but the subagent was permission-denied for `n8n_get_workflow`. Main agent ran the read directly and traced topology. Two architectural gaps surfaced that R1's structural review missed:

**Finding 1**: Removing Node 13a (per original cutover spec) without modifying Node 12d's reach loses dedup for matched-BYPASS items (non-teams@ organizer + GHL match — e.g., Patricia hosting a Gould kickoff). Empirical confirmation: Node 13a's actual production jsCode (per [`reports/r3-pre-apply-checklist.md:197`](reports/r3-pre-apply-checklist.md#L197)) writes `staticData.processedFiles.push(fileId)` for the matched path, including bypass items via Path Z's Node 13 short-circuit.

**Finding 2** (more critical): Node 6 (Get Recordings) READS `staticData.processedFiles` to skip already-processed fileIds (per [`docs/SingleBrain_SOP_Deviations.md:142, 175`](docs/SingleBrain_SOP_Deviations.md#L142)). The cutover spec wrote BQ via Node 12d but did NOT modify Node 6's read. Net effect under original spec: Node 10 would re-fire `files.copy` on every poll for matched items → MORE duplicate Drive copies than the current state.

### Codex Round 4 /co-validate

Dispatched 2026-04-28. Confirmed both diagnoses + sharpened with one more finding: drop runtime lazy-create from Phase 1. Pre-bootstrap registry once; runtime Node 13 is lookup-only; on miss → Unmatched. Eliminates TOCTOU/race/sanitization-on-create complexity. Also flagged that BQ `insertId` is best-effort dedup (~1-min window), NOT durable uniqueness — Phase 1.7 must use actual row-existence reads.

### Path Y' adopted (2026-04-28 by Claude under auto mode user authorization)

Phase 1 cutover scope-revised to **routing change only**. Dedup substrate migration deferred to a new Phase 1.7 plan.

| Was (original cutover) | Now (Path Y') |
|---|---|
| ~22-26 ops | ~6-8 ops |
| Node 12c + 12c-IF + Node 12d (BQ claim) + Node 13a removal + 7-node Dedup migration + Node 13 with lookup-or-lazy-create | Node 12c (resolve + BQ lookup) + Node 12c-IF (route on clientFolderId) + Node 13 simplified to PATCH-only |
| Lazy-create on registry miss | NO lazy-create — bootstrap covers all known clients; runtime miss → Unmatched (matches Patricia-Promote pattern) |
| TOCTOU race + sanitization-on-create + reconciliation debt | Eliminated (no runtime folder creation) |
| Implicitly attempted to fix CX-5 dedup root cause (and failed) | Explicitly defers CX-5 fix to Phase 1.7 (separate plan) |

### Files modified this session

| File | Change |
|---|---|
| [`reports/phase1-cutover-spec.md`](reports/phase1-cutover-spec.md) | Full rewrite to Path Y' scope — routing only; ~6-8 ops; pre-bootstrap registry covers all known clients |
| [`reports/help-me-brainstorm-how-partitioned-rocket.md`](reports/help-me-brainstorm-how-partitioned-rocket.md) | Implementation Status Snapshot updated: cutover marked needs-re-R1 + Phase 1.7 added as deferred follow-up |
| [`reports/provide-a-handoff-document-wondrous-papert.md`](reports/provide-a-handoff-document-wondrous-papert.md) | This update section appended |

### Specs status (post-Path-Y')

| Spec | Status |
|---|---|
| P1 Node 14 short-circuit | ✅ Ship-ready (R1+R3 PASS) — unchanged |
| P2 BQ DDL (3 tables) | ✅ Ship-ready (R1+R3 PASS); precopy_claim + slack_notification_dedup ship empty for Phase 1, consumed by Phase 1.7 (auto-mode decision: keeping all 3 tables; re-narrowing P2 was ceremonial work) |
| Phase 1 cutover (Path Y') | ⚠️ Rewritten; needs new R1 + R3 |
| Registry bootstrap | Outline drafted; **now load-bearing** (was optional; Path Y' makes it mandatory pre-cutover) |
| Phase 1.7 (NEW) | Pre-spec sketched in cutover §12; needs separate authoring + own /co-validate cycle |

### Architectural rationale (Path Y' wins because)

1. **Brief-aligned**: ops team asked for client-folder routing. Path Y' delivers exactly that. Dedup migration was unrequested scope creep.
2. **Simpler runtime**: 6-8 ops vs 22-26; no TOCTOU; no race; no reconciliation debt; no lazy-create
3. **Honors existing operational pattern**: Patricia-Promote already handles ambiguous Unmatched cases. Registry-miss items follow the same flow.
4. **Honest staging**: Phase 1 ships routing; Phase 1.7 ships dedup migration with proper two-stage rollout (parallel writes → switch read → drop staticData) and its own R7-equivalent review.

### Cumulative review-rounds tally for the parent plan (now)

Codex co-validate ×4 (R1 + R2 + R3 + R4-on-Path-Y) + Subagent Verification ×1 + /simplify ×1 + spec-level R1 ×3 (P1, P2, original cutover) + spec-level R3 ×3 (P1, P2, attempt-on-cutover-which-led-to-Path-Y) + Karpathy guidelines invocation ×1. Total subagent dispatches across this plan: 12.

### Next steps queued

Per session-end state at the moment of this update:

| Priority | Item | Owner | Gating |
|---|---|---|---|
| 1 | ~~Re-R1 on Path Y' cutover spec~~ | Subagent | ✅ DONE 2026-04-28 — ISSUES_FOUND with 2 critical + 1 medium + 4 low; all 7 fixes applied to spec |
| 2 | R3 on Path Y' cutover spec | Subagent OR main agent (depending on permissions) | When user authorizes; verifies SA-JWT mint pattern transcribed correctly + final placeholder resolution + validateOnly clean |
| 3 | **Apply P1** | Claude | Phase C closure + sign-off |
| 4 | **Apply P2** | Workspace admin + Claude | Phase C closure + sign-off |
| 5 | Run registry-bootstrap script | Workspace admin | After P2 applied |
| 6 | **Apply Phase 1 cutover (Y')** | Claude | After 1+2+3+4+5 + sign-off |
| 7 | Phase 1.5 (Path Z reversal) | Claude — separate plan | Phase 1 stable + R7a + P3 |
| 8 | Phase 1b (legacy reorg) | Claude — separate apply | Phase 1 stable + R7b |
| 9 | **Phase 1.7** (dedup substrate migration) | Claude — author NEW plan | Phase 1 stable; needs own /co-validate cycle |

### Path Y' R1 findings + fixes (2026-04-28)

R1 returned ISSUES_FOUND. Two CRITICAL ship-blocker bugs caught:

1. **`this.helpers.httpRequest` was wrong binding** — production WF-11 uses bare `helpers.httpRequest` (verified at 3 separate live captures: r3-pre-apply-checklist.md:121, :137, :149). Both Node 12c jsCode and Node 13 jsCode used the wrong form. Without fix, every execution would throw `TypeError`. Fixed.

2. **`data.bqBearerToken` had no upstream producer** — Node 8 mints Drive-scope (`/auth/drive`) tokens, NOT BQ-scope. Per CLAUDE.md DWD scope list, BQ is SA-IAM (no `sub:` claim), not DWD-impersonated. Without fix, the bearer would be empty string → BQ returns 401 → ALL matched items route to Unmatched 100% of the time. Fixed by switching to inline SA-JWT mint inside Node 12c (R3 transcribes verbatim from `bRGv8KZdBkSccllp.Mint BQ Token + Prepare Body`).

Plus 1 MEDIUM correctness bug: **`removeParents=root` was wrong** — copies live under `teamsFolderId` (`1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`), not user's drive root. Fixed to `removeParents=${teamsFolderId}` with fallback to the constant.

Plus 4 LOW items: connection schema standardized to explicit `sourceOutput/sourceIndex` form (matching Path Z payload precedent); R3-resolved list extended to enumerate all open items (BQ mint pattern, field names, position drift, helpers binding final check, rollback pre-draft); §10 node-count expectation rebased against live 45-node baseline + P1's add + Phase 1 Y's adds = 48; CX-5 residual explicitly documented in §1.

Cutover spec now reads cleanly. R3 is the last pre-apply gate — needs live `n8n_get_workflow` access to: (a) verify `helpers` binding form is current, (b) transcribe the verbatim SA-JWT mint code from the audit workflow, (c) confirm `data.teamsFolderId` is set by Node 8, (d) run validateOnly on the resolved payload.

### Cumulative review-rounds tally (updated)

Codex co-validate ×4 + Subagent Verification ×1 + /simplify ×1 + spec-level R1 ×4 (P1, P2, original cutover, Path Y' rewrite) + spec-level R3 ×3 (P1, P2, attempt-on-original-cutover-which-led-to-Path-Y) + Karpathy guidelines ×1. Total subagent dispatches across this plan: 13.

---

**2026-04-28 evening — Canonical chain promotion**: this working-tree handoff is now SUPERSEDED by [`docs/SingleBrain_Handoff_2026_04_28.md`](../docs/SingleBrain_Handoff_2026_04_28.md) per session-handoff skill convention. Future sessions should read the canonical handoff first; this file remains as the working-tree breadcrumb for Apr 27 mid-day → Apr 28 evening delta.

---

**End of handoff. Hand this file to the next session.**
