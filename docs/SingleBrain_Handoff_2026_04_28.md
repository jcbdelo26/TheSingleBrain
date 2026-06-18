# Single Brain — Session Handoff (2026-04-28)

**From**: Claude Code session (Opus 4.7, 1M context, 2026-04-28 — folder-structure plan authoring + P1 apply + cutover spec amendment)
**To**: Next Single Brain session OR project lead
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (unchanged; many uncommitted spec/plan edits in working tree)

---

## How to Use This Document

**Supersedes**: [`docs/SingleBrain_Handoff_2026_04_25.md`](SingleBrain_Handoff_2026_04_25.md) as the current-state reference. The working-tree handoff at [`reports/provide-a-handoff-document-wondrous-papert.md`](../reports/provide-a-handoff-document-wondrous-papert.md) extends Apr 27 mid-day → Apr 28 evening with full delta.

**Required reads (numbered, capped at 6)**:
1. [`reports/help-me-brainstorm-how-partitioned-rocket.md`](../reports/help-me-brainstorm-how-partitioned-rocket.md) — Folder Structure plan; Round 4 authoritative spec near bottom; latest implementation status snapshot at top of post-Round-4 sections
2. [`reports/phase1-cutover-spec.md`](../reports/phase1-cutover-spec.md) — Phase 1 cutover spec under Path Y' scope; R1 PASS-with-fixes; R3 ISSUES_FOUND→Option-B-applied; needs re-R3
3. [`reports/phase1-y-resolved-payload.json`](../reports/phase1-y-resolved-payload.json) — R3-resolved 8-op payload with Option B fix applied; needs re-validateOnly before apply
4. [`reports/phase1-y-rollback-payload.json`](../reports/phase1-y-rollback-payload.json) — pre-drafted reverse-delta rollback
5. [`reports/p2-bq-ddl-spec.md`](../reports/p2-bq-ddl-spec.md) + [`reports/p2-bq-ddl-tables.sql`](../reports/p2-bq-ddl-tables.sql) — P2 BQ DDL ship-ready; project=high-bee-492616-f4, dataset=single_brain_audit
6. [`reports/p1-node14-shortcircuit-spec.md`](../reports/p1-node14-shortcircuit-spec.md) — P1 spec, ALREADY APPLIED LIVE today; reference for the apply pattern

---

## One-Line Summary

**Folder Structure plan completed 4 review rounds + Round 4 simplification + Path Y' rewrite + R3 CRITICAL discovery + Option B fix; P1 (Node 14 IF-short-circuit) APPLIED LIVE today (`nodeCount: 45→46`, `active: true`, structural verification PASS) but first-poll empirical observation NOT YET CAPTURED (latest exec `22040` at `2026-04-27T20:30Z`); Phase 1 cutover apply BLOCKED on (a) re-R3 of Option-B-amended payload, (b) P2 DDL execution mechanism choice, (c) P2 VALID_TABLES update, (d) registry-bootstrap script run, (e) user sign-off.**

---

## Session Work

### ✅ COMPLETE — Folder Structure plan authored + 4-round-reviewed + Round 4 simplification + Path Y' rewrite

- **Deliverable**: [`reports/help-me-brainstorm-how-partitioned-rocket.md`](../reports/help-me-brainstorm-how-partitioned-rocket.md)
- **Review rounds**: Codex co-validate ×4 (R1+R2+R3+R4-on-Path-Y) + Subagent Verification ×1 + /simplify ×1 + Karpathy guidelines invocation ×1
- **Path Y' adoption**: Phase 1 narrowed to routing-only (Node 12c + 12c-IF + Node 13 modification); dedup substrate migration deferred to NEW Phase 1.7 plan
- **Decisions locked**: O1=stay on personal Drive; O2=P2 pulled forward; O3=strict Unmatched + Patricia-Promote; R7a skipped (Deviation #8); R7b kept; ACL ❌ NOT delivered Phase 1
- **Evidence**: 14 cumulative subagent dispatches across the plan; full audit trail in plan file Round 1-4 sections

### ✅ COMPLETE — P1 (Node 14 IF-short-circuit) APPLIED LIVE

- **Deliverable**: [`reports/p1-node14-shortcircuit-spec.md`](../reports/p1-node14-shortcircuit-spec.md) + live WF-11 modification
- Pre-apply: `validateOnly: true` returned `valid: true, operationsToApply: 4`
- Apply sequence: deactivateWorkflow → 4-op atomic apply → structure verify → activateWorkflow
- Post-apply: `nodeCount: 46` (was 45); `active: true`; `Node 14a-IF - Has copiedFileId?` at `[3650, 340]`; connections per spec §9 (Node 12b.main[1] → Node 14a-IF.main[0]; Node 14a-IF.main[0] → Node 14; Node 14a-IF.main[1] disconnected dead-end)
- **Empirical first-poll status**: NOT YET CAPTURED — latest n8n exec is `22040` at `2026-04-27T20:30Z` (>24hr before this session); cause unknown (real-clock <30 min since activate? OR scheduler not actually polling?)
- **Evidence**: MCP responses captured in conversation; structure read confirmed all 5 §9 verification checks PASS

### ✅ COMPLETE — P2 spec ship-ready (R1 + R3 PASS)

- **Deliverable**: [`reports/p2-bq-ddl-spec.md`](../reports/p2-bq-ddl-spec.md) + materialized [`reports/p2-bq-ddl-tables.sql`](../reports/p2-bq-ddl-tables.sql)
- Three new BQ tables: `precopy_claim`, `slack_notification_dedup`, `client_folder_registry`
- R3 CRITICAL caught wrong project name (was `caio-single-brain.wf_audit`; production is `high-bee-492616-f4.single_brain_audit`); rename fix applied; re-R3 PASS
- WF-BQ-Audit-Insert workflow ID: `bRGv8KZdBkSccllp`; current VALID_TABLES: `['conference_ledger', 'pending_classification', 'query_audit']`
- **Evidence**: re-R3 verdict "PASS minor fixes needed" → 1 stale-reference fix applied → all clean

### ⏳ IN PROGRESS — Phase 1 cutover spec under Path Y' scope (rewritten + R1 fixed + R3 ISSUES_FOUND → Option B applied)

- **Deliverable**: [`reports/phase1-cutover-spec.md`](../reports/phase1-cutover-spec.md) (current); [`reports/phase1-y-resolved-payload.json`](../reports/phase1-y-resolved-payload.json) (Option-B-amended apply payload); [`reports/phase1-y-rollback-payload.json`](../reports/phase1-y-rollback-payload.json)
- R1 returned ISSUES_FOUND with 9 fixes applied (2 critical: `helpers.httpRequest` binding + `bqBearerToken` upstream producer; 1 major: `removeParents=teamsFolderId`; 4 low: schema standardization, R3-list extension, node-count rebase, CX-5 residual sentence)
- R3 returned CRITICAL: production Node 11c/Node 12 do NOT extract GHL `customFields[]` for `client_id` → Path Y' Node 12c's `data.matchedContacts` reference would silently route 100% of matched meetings to Unmatched
- **Option B fix applied 2026-04-28 evening**: Node 12c jsCode now uses `$('Node 11c - Merge GHL Response').all()` to reach back into upstream raw GHL response and extract `client_id` from `customFields[]` via loose key/fieldKey/name match
- **Pending**: re-R3 to validateOnly the Option-B-amended payload + verify GHL customField shape against live response

### ✅ COMPLETE — Registry bootstrap outline drafted

- **Deliverable**: [`reports/registry-bootstrap-outline.md`](../reports/registry-bootstrap-outline.md)
- One-shot Python script: page through GHL `/contacts` API → seed `client_folder_registry` BQ table → bulk-create per-client subfolders inside `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` → rename legacy `Paul Jacobson/` + `Nikki Macleod/` in-place to company names
- Becomes load-bearing under Path Y' (was optional pre-cutover; now mandatory because lazy-create is gone)
- **Pending**: full Python implementation; R1 + R3 review
- **Evidence**: outline only; not coded; not reviewed; not run

### 🔬 INVESTIGATED — System-level signals adopted

- Permission denial during P2 DDL execution-mechanism probe → auto mode disabled mid-session; user-direct interaction adopted
- Sub-agent permission for `n8n_get_workflow` was denied during initial Phase 1 cutover R3 dispatch; main-agent permission worked → main agent ran the live read directly
- Karpathy guidelines invoked once during the "dig further" R3 follow-up to enforce empirical verification before assuming
- **Memory persisted**: `~/.claude/projects/e--The-Single-Brain/memory/project_folder_structure_plan_approved.md` updated with Path Y' note + MEMORY.md index pointer

---

## Current State Dashboard

| Item | Status | Detail |
|---|---|---|
| WF-01 GHL Ingestion | ✅ active | Last exec pre-session: per Apr 25 EOW; not session-touched |
| WF-04 Slack Ingestion | ✅ active | Same |
| WF-05 Drive Ingestion | ⚠ webhook-quiet (per Apr 27 mid-day handoff); not session-touched |
| WF-07 Calendar Ingestion | ✅ active | Not session-touched |
| WF-08 Health Monitor | ⚠ pending-deletion | Path D Stage 1 not session-touched |
| **WF-11 Meet Recording Sync** | ✅ **ACTIVE; nodeCount=46 post-P1** | P1 applied today; latest empirical exec `22040` at `2026-04-27T20:30Z`; first post-P1 poll observation NOT yet captured |
| WF-12 Calendar Event Watcher | ✅ active | Not session-touched |
| WF-BQ-Audit-Insert (`bRGv8KZdBkSccllp`) | ✅ active | VALID_TABLES update for P2 not yet applied; live entries: `['conference_ledger', 'pending_classification', 'query_audit']` |
| Folder Structure plan | ✅ approved + reviewed 4 rounds | Round 4 authoritative; Path Y' adopted; brief-verification ❌ on ACL (honest) |
| P1 Node 14 IF-short-circuit | ✅ APPLIED LIVE | Awaiting empirical first-poll confirmation |
| P2 BQ DDL | ✅ spec + SQL artifact ship-ready | Awaiting execution-mechanism choice |
| P2 VALID_TABLES update | ⏳ ready to apply | MCP-driveable; idempotent; user-already-authorized as part of "Apply P2"; not yet executed |
| Phase 1 cutover spec (Path Y') | ⏳ Option-B-amended | Needs re-R3 (validateOnly + GHL customField shape verify) |
| Phase 1 cutover apply | ⛔ BLOCKED | Pending re-R3 + P2 applied + bootstrap script run + sign-off |
| Registry bootstrap script | ⏳ outline only | Python implementation pending; load-bearing pre-cutover |
| Phase 1.5 (Path Z reversal) | ⛔ DEFERRED | Separate plan; needs P3 DWD probe + R7a-equivalent |
| Phase 1b (legacy reorg) | ⛔ DEFERRED | Separate apply; needs Phase 1 stable + R7b PASS |
| Phase 1.7 (dedup substrate migration) | ⛔ NOT AUTHORED | Separate plan needed; Codex /co-validate cycle required |

---

## What's LIVE Right Now

| Workflow / Service | ID | Version | Status | Last Modified |
|---|---|---|---|---|
| WF-11 Meet Recording Sync | `IVkTrwmXcpuGDu6J` | post-P1 (nodeCount 46) | ✅ active | 2026-04-28 (P1 apply) |
| WF-BQ-Audit-Insert | `bRGv8KZdBkSccllp` | versionId `69aac899-a484-4e32-8ad5-5e3c02428184` | ✅ active | 2026-04-15 (no Apr 28 changes yet) |
| Other SB workflows | — | — | ✅ unchanged | per Apr 25 EOW + Apr 27 mid-day handoff |
| BigQuery `single_brain_audit` dataset | `high-bee-492616-f4.single_brain_audit` | 3 tables (`conference_ledger`, `pending_classification`, `query_audit`) | ✅ active | P2's 3 new tables NOT YET created |
| Drive `Meeting Recordings` folder | `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` | per-person subfolders + Unmatched + ~30-day backlog at root | ✅ unchanged | Phase 1 cutover not yet applied; legacy state intact |

**Disambiguation**: NO production state changed beyond P1's WF-11 modification. P2 tables, VALID_TABLES update, cutover routing, registry, Phase 1.5/1b/1.7 — all deferred or not yet started.

---

## Next Session Should Focus On

### 2026-04-29 (Wednesday) — first priority

1. **Verify P1 first-poll empirically**: `n8n_executions(action: list, workflowId: 'IVkTrwmXcpuGDu6J', limit: 5)`. Expected: a new exec ID > `22040` with `status: success`. If `status: error`, STOP and diagnose via `n8n_executions(action: get, id: <new>, mode: error)`. If still no new execs, check workflow `active` state via `n8n_get_workflow(id: 'IVkTrwmXcpuGDu6J', mode: minimal)` — if `active: false`, an external session/process deactivated; re-activate and re-observe.
2. **Decide P2 DDL mechanism**: A (`bq query` from working Python shell — broken in prior env), B (BQ Console UI by Workspace admin, ~90 sec), C (n8n one-shot workflow with SA-IAM JWT mint via Execute Workflow → BQ jobs.insert).
3. **Apply P2 VALID_TABLES update via MCP**: extend `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp.Mint BQ Token + Prepare Body` Code node's VALID_TABLES Set to include `precopy_claim`, `slack_notification_dedup`, `client_folder_registry`. Idempotent; preserves existing 3 entries.
4. **Re-dispatch R3 on Path Y' cutover spec**: subagent reads live workflow, validateOnly's `reports/phase1-y-resolved-payload.json` (Option-B-amended), confirms GHL customField shape against live response, returns final apply-ready payload OR new findings.

### 2026-04-30+ (after P2 + bootstrap stable)

5. **Run registry-bootstrap Python script**: implement, dry-run, Patricia/Ramona spot-check audit CSV, apply.
6. **Apply Phase 1 cutover** (Path Y'): scheduler pause → 8-op atomic apply (resolved payload from #4 above) → structure verify → activate → monitor 3 polls.
7. **Author Phase 1.7 plan**: dedup substrate migration (staticData → BQ); two-stage rollout (parallel writes → switch read → drop staticData); own /co-validate cycle.

---

## Open Items Requiring Stakeholder Attention

| Stakeholder | Item | Effort | Blocker description |
|---|---|---|---|
| PTO | Phase C closure confirmation | ~5 min | This plan ships AFTER Phase C closure per Round 4 spec; need explicit "Phase C closed" signal before any further apply on this workstream |
| User (Josh) | P2 DDL execution mechanism choice | ~5 min decision | A/B/C; recommended B (BQ Console UI ~90 sec self-execute) |
| User (Josh) | Phase 1 cutover apply sign-off | ~5 min decision | After re-R3 PASS + P2 applied + bootstrap script run; no sign-off captured yet |
| Workspace admin | Shared Drive provisioning | DEFERRED | Not in Phase 1 (per O1 user decision); revisit in dedicated ACL plan |

---

## Session-End State

- **Engineering**: P1 applied LIVE; cutover spec amended for R3 CRITICAL via Option B; 7 new spec/payload files in `reports/` plus 1 SQL artifact; no commits yet (per CLAUDE.md "one file per commit" — work for next session to land per-file commits if directed)
- **Compliance**: R7a skipped under Deviation #8 (Phase 1 doesn't change data flow for non-teams@ organizers); R7b retained for Phase 1b legacy reorg; brief-verification ❌ on ACL (honest about partial delivery)
- **Empirical findings**: WF-BQ-Audit-Insert structure verified `bRGv8KZdBkSccllp`; canonical project/dataset confirmed; live VALID_TABLES = 3 entries; SA = `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`; P1 first-poll observation NOT YET captured (24hr execution gap from before this session — likely external deactivation; my activate today should resume polling but unverified)
- **Sources of truth**: parent plan + cutover spec + handoff doc + memory entry all synced to Path Y' + R3 + Option B; ~10 uncommitted files in working tree
- **Readiness**: gate-by-gate progress; Phase C closure + sign-off + re-R3 + P2 DDL mechanism choice all open; auto mode currently OFF per recent permission-denial signal

---

## Next Wake-Up Action

`Verify P1 first-poll empirically: n8n_executions(action: list, workflowId: 'IVkTrwmXcpuGDu6J', limit: 5) — expect new exec > 22040 with status: success.`
