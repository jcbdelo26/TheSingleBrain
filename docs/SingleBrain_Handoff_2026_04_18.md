# Single Brain — Session Handoff (2026-04-18)

**From**: Claude Code sessions (Opus 4.7, ~2026-04-17 into 2026-04-18)
**To**: Next Claude Code session OR Single Brain project lead
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (unchanged)

---

## How to Use This Document

Supersedes [`docs/SingleBrain_Handoff_2026_04_16.md`](SingleBrain_Handoff_2026_04_16.md) as the current-state reference. Read-order for resuming:

1. This document — current state (2 days post-handoff-16, pre-April-20 launch)
2. [`docs/SingleBrain_EOW_2026_04_18.md`](SingleBrain_EOW_2026_04_18.md) — the executive-level view of the same period
3. [`reports/indexed-spinning-steele.md`](../reports/indexed-spinning-steele.md) — plan file with Track A P5 DONE + Parallel Development Plan v2 at bottom
4. [`docs/SingleBrain_FirstData_Validation_Runbook.md`](SingleBrain_FirstData_Validation_Runbook.md) **v1.1** — triage actions + monitoring playbook + sign-off questions
5. [`docs/SingleBrain_Task_Board.md`](SingleBrain_Task_Board.md) — new § Phase 2 Atomic Change Readiness + Post-Monitoring Decision Point
6. [`tips/n8n-runtime-dataflow.md`](../tips/n8n-runtime-dataflow.md) — NEW FILE, 5 runtime patterns from classify-then-promote debugging

---

## One-Line Summary

**Single Brain is production-ready for April 20 first-real-data launch.** 8 bugs fixed in the Slack → Promote → BigQuery chain, classify-then-promote verified end-to-end via real Slack button click, PEM rotation runbook shipped, Phase A docs sweep complete (tips + runbook + task board). No runtime changes on live workflows since commit 2b8ca04 (2026-04-17). Phase 2a execution killed via co-validate (topology + schema violations). April 20 plan: monitor per runbook v1.1, then pick ONE atomic Phase C change (Full Phase 2 OR P6).

---

## What Happened — Past 2 Days (2026-04-17 + 2026-04-18)

### Session 2026-04-17 — The 8-Bug Session

Ran the classify-then-promote flow end-to-end for the first time with real data. Each bug exposed the next; all 8 were fixed + verified via direct invocation AND real Slack button click.

| # | Bug | Workflow | Fix |
|---|-----|----------|-----|
| 1 | Node 18b IIFE expression corrupted | WF-11 | Added Node 18a (Code v2) + simplified `jsonBody` to `={{ JSON.stringify($json) }}` |
| 2 | Blocked promotes delete record from Pinecone | WF-11b-Promote | Added `Is Skipped?` IF + `Blocked Result` Code (18 nodes now) |
| 3 | V4 tombstone `$json.recordId` undefined after JSON rebuild | WF-11b-Promote | Changed to `$('Record Exists + Route').item.json.recordId` |
| 4 | Slack signature HMAC mismatch (rawBody parsing) | WF-11b-Commands | Enabled `rawBody: true` on webhook, read `$binary.data.data` |
| 5 | `recordId` vs `record_id` field name mismatch | WF-11b-Commands → WF-11b-Promote | Renamed output to `record_id` to match receiver contract |
| 6 | EW v1.2 `workflowInputs` bug on `Call WF-11b-Promote` | WF-11b-Commands | Downgraded to typeVersion 1 |
| 7 | `Validate + Route` discards `category` field | WF-11b-Promote | Explicit `const category = input.category \|\| null;` + include in return |
| 8 | Execute Workflow Trigger `workflowInputs.values` silently filters unknown fields | WF-11b-Promote | Added `{name: 'category'}` to Trigger's workflowInputs.values |

**Verification executions** (all clean):
- `13754` — Test A: WF-11b-Promote lifecycle (13 nodes, all success)
- `13759` — Test B: Slack notification payload delivery (`ok: true`)
- `13798` — Slack signature verification passes
- `13836` — Full 34-node WF-11 pipeline clean
- `14148` — Classify-then-promote direct invocation (`status: 'promoted'`)
- `~14160` — Real Slack "Promote: Client" button click, confirmation posted "✅ Promoted as client_fulfillment by jcbdelossantos.va"

**Test data cleanup**: Pinecone record `1f2l3iwNwYNuCFdEHw44yzaLzeLsaSjsH` deleted from `caio-engagements` post-verification. BigQuery audit rows retained (GDPR Art. 30 + debug evidence). Drive file + Calendar event retained (blocked from re-ingestion by D1 cutoff at April 20).

**Additional security work**: EW v1 `onError: continueErrorOutput` empirically verified — no v1.2 upgrade needed.

### Session 2026-04-18 — Track A + Parallel Development Plan

Continued from session-17 wrap-up. Delivered:

| # | Deliverable | File | Commit |
|---|-------------|------|--------|
| 1 | P5 PEM Rotation Runbook (90-day cadence, 6 PEM-touching nodes, 6-step rotation + D8 cache clear) | `docs/SingleBrain_PEM_Rotation_Runbook.md` | `676c5bc` |
| 2 | Track A P5 DONE record (scope corrected 4→6 PEM locations during authoring) | `reports/indexed-spinning-steele.md` | `5035b95` |
| 3 | Tip #10: Execute Workflow Trigger `workflowInputs.values` filter | `tips/n8n-executeworkflow-api-quirks.md` | `f4b9c14` |
| 4 | NEW FILE: 5 runtime data-flow tips (Slack rawBody, Validate+Route field loss, IIFE corruption, Is Skipped IF, cross-node references) | `tips/n8n-runtime-dataflow.md` | `542a5f6` |
| 5 | FirstData Validation Runbook v1.1 (triage R1-R4 + monitoring playbook + 8-question sign-off + Phase C criterion) | `docs/SingleBrain_FirstData_Validation_Runbook.md` | `3c3832c` |
| 6 | Task Board § Phase 2 Atomic Change Readiness + Post-Monitoring Decision Point | `docs/SingleBrain_Task_Board.md` | `6e4057b` |
| 7 | Parallel Development Plan v1 + v2 co-validate (Phase 2a killed on topology + schema grounds) | `reports/indexed-spinning-steele.md` | `4a67bd2` |

Zero runtime changes to any live n8n workflow this session. Pre-launch principle honored (Codex rule: reversible changes only until real failure modes observed).

---

## What's LIVE in n8n Right Now (unchanged since 2026-04-17 session wrap)

| Workflow | ID | Nodes | Cycle | Status |
|----------|-----|-------|-------|--------|
| **WF-11** Meet Recording Sync | `IVkTrwmXcpuGDu6J` | **42** | 30 min | ACTIVE — D1 cutoff at `2026-04-20T00:00:00Z` |
| **WF-11b-Commands** PM Approve/Reject | `NfLSIdqasBabiPWx` | **8** | Webhook | ACTIVE — Slack signature verification live |
| **WF-11b-Promote** Promotion Routine | `90AxnfJckVb1X2Z1` | **18** | Subworkflow | ACTIVE — `Resolve PM Classification` node live |
| **WF-BQ-Audit-Insert** | `bRGv8KZdBkSccllp` | **4** | Subworkflow | ACTIVE — R1-hardened, D8 cache verified |
| **WF-12** Calendar Event Watcher | `DSp9WdWAKhxAL3gM` | **19** | 3 min | ACTIVE — PEM migrated to `$vars`, F6 regex applied |
| **WF-07, WF-01, WF-04** | — | — | — | ACTIVE (untouched past 2 days) |

All PEM-touching nodes (6 across WF-11, WF-12, WF-BQ-Audit-Insert) read from `$vars.SA_PEM_B64_1/2/3`. Next rotation due 2026-07-16 at latest; runbook at [`docs/SingleBrain_PEM_Rotation_Runbook.md`](SingleBrain_PEM_Rotation_Runbook.md).

---

## Evaluations and Tests Validated Last Week

### Week of 2026-04-13 → 2026-04-18

#### Architectural validations (passed)

| Test | Evidence | Outcome |
|------|----------|---------|
| BigQuery streaming insert works post-billing upgrade | Execution 13037 (HTTP 200 + row in `query_audit`) | PASS |
| D8 token cache behavior (5-min expiry buffer) | Cold 2387ms → warm 732ms, 3.3× speedup | PASS |
| WF-11 Phase 1 fanout topology clean | 20+ post-mod executions `success`, zero Slack alerts | **C4 gate PASSED** |
| `_noEvents` guard returns empty (prevents 48 Slack alerts/day) | Execution 13350 preview: Builder executed with `_noEvents: true` → Insert EW never fired | PASS |
| EW typeVersion 1 `onError: continueErrorOutput` honored | Empirical test: error correctly routed to output 1 | PASS (resolves M4) |
| Full 34-node WF-11 pipeline cleanness | Execution 13836 (zero errors, all status transitions captured in BQ) | PASS |
| WF-11b-Promote full lifecycle (13 nodes) | Execution 13754 (Pinecone namespace move + BQ promoted row) | PASS |
| Slack Block Kit 3-button notification delivery | Execution 13759 (`ok: true`, buttons rendered in `#single-brain-ops-alerts`) | PASS |
| Slack signature verification (HMAC-SHA256 with rawBody) | Execution 13798 (valid signature → pass; invalid signature → 401) | PASS |
| Classify-then-promote direct invocation (Resolve PM Classification) | Execution 14148 (`status: 'promoted'`, correct sensitivity + owning_department resolved from `client_fulfillment`) | PASS |
| Real Slack button click end-to-end | Execution ~14160 (real user clicked "Promote: Client", Slack confirmation posted) | **PRODUCTION READY** |

#### Verification rounds (subagent + codex)

| Round | Method | Target | Key outcome |
|-------|--------|--------|-------------|
| R7 | Opus subagent | Post-Test-A+B issues | Identified 3 P0 issues (EW onError unverified, Slack signature rawBody, sb_category gap) |
| R8 | Sonnet subagent | WF-11b-Commands modifications | Caught field name mismatch `recordId` vs `record_id` |
| R9 | Codex co-validate | Solution A (default-to-'internal') vs Solution B (classify-then-promote) | Rejected Solution A; accepted classify-then-promote design |
| R10 | Opus subagent | Classify-then-promote implementation pre-apply | 10 findings; C1 critical: BQ row reads pre-update Pinecone metadata → added Resolve PM Classification node centralizer |
| R11 | Opus subagent | Final classify-then-promote operations list | Clean |
| Co-validate (2026-04-18) | Codex + self-review | Parallel Development Plan v1 | 7 accepted, 1 overridden; killed Phase 2a on topology + schema grounds |

### Production bugs found and fixed (8 total)

All 8 bugs listed above under "Session 2026-04-17". Each had pre-apply subagent verification catch it OR real-data exposure + same-session fix. Zero bugs shipped to a real-data window.

---

## Evaluations and Tests Monitored This Week (2026-04-18 → 2026-04-24)

The monitoring playbook is codified in [`docs/SingleBrain_FirstData_Validation_Runbook.md`](SingleBrain_FirstData_Validation_Runbook.md) v1.1. Summary:

### Continuous monitoring (24/7 automated)

| What | Where | Red threshold |
|------|-------|---------------|
| WF-11 execution status | n8n Executions UI (30-min cadence) | Any `status: "error"` → Triage R1 |
| Audit write failures | `#single-brain-ops-alerts` Slack | Any `BQ: Audit Write Failure Alert` → Triage R2 |
| Conference_ledger row arrival | BigQuery Query 1 (row counts by status) | Zero rows after 3+ eligible meetings → Triage R3 |
| WF-11b-Promote `promoted` rows | BigQuery Query 3 | Missing after PM approval → Triage R4 |

### Scheduled checkpoints

| When | Check | Source |
|------|-------|--------|
| 2026-04-20 00:00 UTC | D1 cutoff lifts — first eligible meetings start flowing | Node 4 jsCode `D1_CUTOFF` constant |
| 2026-04-20 evening | First meeting should have flowed through; verify BQ Query 1 shows rows | Runbook § Query 1 |
| 2026-04-21 AM | First PM Promote click should have fired; verify BQ Query 3 | Runbook § Query 3 |
| 2026-04-24 EOD | 8-question Post-Monitoring Sign-Off | Runbook § Post-Monitoring Sign-Off |

### 8 explicit sign-off questions (Phase B "done" definition)

Phase B is complete when all 8 answers are YES. From runbook v1.1:

1. Coverage — matched path (5 rows) + unmatched path (4 rows) + external-org exempt path both observed
2. Lifecycle closure — at least 1 `promoted` row after PM approval
3. Grain correctness — multi-recording meetings produce distinct per-fileId rows
4. Classification — classify-then-promote works end-to-end for a real meeting
5. Failure isolation — any audit write failure does NOT crash main flow
6. Latency — executions in 10-30s band for eligible meetings
7. Token cache — D8 cold/warm timings match expected (2400ms / 700ms)
8. Alerting — zero unexpected alerts in `#single-brain-ops-alerts`

### Phase C decision criterion (post-sign-off)

Based on observed failure modes, pick ONE atomic change:

| Observed | Phase C ships |
|----------|---------------|
| Zero failures, `pending_classification` retry gap visible | **Full Phase 2** (pending_classification + 4-node calendarEventId propagation) |
| Execution-level failures ledger can't diagnose | **P6: WF-Error-Handler** for `failed` status coverage |
| Both tied | P6 first (smaller blast radius), then Phase 2 |

Never ship both in parallel — each is its own atomic change with R1/R2/R3 gates.

---

## Current State Summary

### Production-stable artifacts

- 5 live n8n workflows (WF-11, WF-11b-Commands, WF-11b-Promote, WF-BQ-Audit-Insert, WF-12)
- 4 BigQuery tables (`conference_ledger`, `pending_classification`, `query_audit`, `sb_schema_migrations`) — `conference_ledger` has `recording_file_id` column live
- 1 shared Slack channel (`#single-brain-ops-alerts`) with Promote/Reject buttons + triage signals
- 1 Pinecone index, 2 namespaces (`caio-pending-review` pending PM review, `caio-engagements` production)
- 1 Service account with DWD-delegated access across 6 Google scopes

### Documentation state (all current as of 2026-04-18)

- [`docs/SingleBrain_Handoff_2026_04_18.md`](SingleBrain_Handoff_2026_04_18.md) — this document
- [`docs/SingleBrain_EOW_2026_04_18.md`](SingleBrain_EOW_2026_04_18.md) — executive summary (new, this session)
- [`docs/SingleBrain_PEM_Rotation_Runbook.md`](SingleBrain_PEM_Rotation_Runbook.md) — 90-day rotation procedure (new, 2026-04-18)
- [`docs/SingleBrain_FirstData_Validation_Runbook.md`](SingleBrain_FirstData_Validation_Runbook.md) — v1.1 with triage + playbook + sign-off
- [`docs/SingleBrain_Task_Board.md`](SingleBrain_Task_Board.md) — Phase 2 atomic readiness + Phase C decision tracking
- [`docs/SingleBrain_SOP_Deviations.md`](SingleBrain_SOP_Deviations.md) — Deviation #1 (Node 18b #ops-alerts) formally logged
- [`docs/SingleBrain_BigQuery_Schema_Step17.md`](SingleBrain_BigQuery_Schema_Step17.md) — canonical DDL reference (includes `recording_file_id` at line 90)
- [`tips/n8n-executeworkflow-api-quirks.md`](../tips/n8n-executeworkflow-api-quirks.md) — 10 build-time MCP quirks
- [`tips/n8n-runtime-dataflow.md`](../tips/n8n-runtime-dataflow.md) — 5 runtime patterns (NEW)
- [`reports/indexed-spinning-steele.md`](../reports/indexed-spinning-steele.md) — frozen Phase 1 plan + Parallel Development Plan v2
- [`reports/tranquil-chasing-marshmallow.md`](../reports/tranquil-chasing-marshmallow.md) — Patricia Q&A reply draft (awaiting Josh send)
- [`reports/memoized-herding-fern.md`](../reports/memoized-herding-fern.md) — Drive governance 3-track plan (awaiting Ramona coordination)

### Pre-launch posture (2026-04-18 → 2026-04-20 00:00 UTC)

- NO runtime changes to any live workflow (enforced)
- D1 cutoff locked at `2026-04-20T00:00:00Z` (confirmed in Node 4 jsCode)
- `processedFiles` staticData preserved (dedup guards working)
- All PEM credentials untouched since 2026-04-16 migration
- All Google API scopes confirmed via `SingleBrain_DWD_Scope_Audit.md`

### Outstanding Josh-side actions

| # | Action | Source | Urgency |
|---|--------|--------|---------|
| 1 | Send Patricia Q&A reply | `reports/tranquil-chasing-marshmallow.md` | Before 2026-04-20 |
| 2 | Brief Patricia + Ramona on 3 Slack buttons (classify-then-promote UX) | Context in plan v7 FINAL | Before 2026-04-20 |
| 3 | Decide D1 cutoff policy post-April-20 (backfill April 16-19 vs. clean start) | This document | By 2026-04-20 |
| 4 | OpenAI ZDR account inventory (P6a preflight) | Track A plan | Before consent text finalization |
| 5 | Confirm `#single-brain-ops-alerts` Slack watchers include Patricia + Ramona | `docs/SingleBrain_SOP_Deviations.md` Deviation #1 | Before 2026-04-20 |
| 6 | Ramona Drive governance kickoff (P3) | `reports/memoized-herding-fern.md` | Post-launch OK |

### Outstanding Claude-side actions

**None pre-April-20**. Phase A docs sweep complete. All pre-launch reversible work shipped.

**Post-April-20**:
- Assist monitoring per Runbook v1.1 § Monitoring Support Playbook (on-demand)
- Execute Triage R1-R4 recipes when red alerts fire (on-demand)
- After Phase B sign-off: execute ONE atomic Phase C change (Full Phase 2 OR P6)

---

## Recent Commit Trail (past 2 days)

```
4a67bd2 docs(plan): Parallel Development Plan v1 + v2 — co-validate applied, Phase 2a killed
6e4057b docs(task-board): add Phase 2 atomic change readiness + post-monitoring decision point
3c3832c docs(runbook): v1.1 — triage actions + monitoring playbook + sign-off questions
542a5f6 docs(tips): create n8n-runtime-dataflow — 5 patterns from 2026-04-17 debug session
f4b9c14 docs(tips): add Tip #10 — Execute Workflow Trigger workflowInputs.values silently filters unknown fields
5035b95 docs(plan): Track A P5 DONE — PEM runbook shipped, scope corrected 4→6 locations
676c5bc docs(security): P5 PEM rotation runbook — 6 PEM locations, 6-step rotation, D8 cache-clear enforced
2b8ca04 fix(plan+handoff): v9 FINAL + v1.5 — real Slack button path verified + test cleanup + forward assessment
902e70d fix(plan+handoff): v8 FINAL — 8 bugs fixed, classify-then-promote VERIFIED end-to-end
4ff320b docs(handoff): v1.3 — classify-then-promote deployed + 6 bugs fixed + exec 13836 clean
130798c fix(plan): v7 FINAL — exec 13836 confirms classify-then-promote production-stable
ab3136a docs(verification): R7-R11 report — 3 confirmed issues, EW v1 onError verified, classify-then-promote reviewed
f5c58ff fix(plan): session wrap-up — 6 bugs fixed, classify-then-promote deployed, R7-R11 verification
0b3692e docs(handoff): v1.2 — Tests A+B passed, V4 fix, sb_category gap, signature issue
```

All commits are single-file per CLAUDE.md § Git Commit Rules.

---

## Key Insights for Next Session

1. **Subagent verification + Codex co-validate caught ~20 issues pre-apply across the past 2 days.** The pattern works. Continue applying it to any live-workflow modification.

2. **Phase 2a is dead** — don't revisit the partial-implementation idea. Topology (pending branch must be PRE-embedding, not at Node 17→18) + schema (`calendar_event_id` NOT NULL) make it non-viable independently. See [`reports/indexed-spinning-steele.md`](../reports/indexed-spinning-steele.md) § Parallel Development Plan Co-Validate Revision for full reasoning.

3. **The runbook v1.1 triage tables are the operational contract**. When an alert fires at 3 AM, consult the table; don't improvise. Claude's job during monitoring is to run the recipe, not to invent new diagnostics.

4. **Tips files are now structured by phase** — build-time MCP quirks in `n8n-executeworkflow-api-quirks.md`, runtime behavior in `n8n-runtime-dataflow.md`. Future debugging should start with the runtime file (matches observed symptom) and jump to the MCP file when diagnosis points to workflow creation/update issues.

5. **8 bugs in one session proves real-data exposure finds things that design review misses.** Monitoring April 20-24 will likely reveal more. Have patience; don't over-engineer fixes for hypothetical failures (Codex REFRAMED on P7).

---

*Handoff v1.0 — 2026-04-18. Supersedes Handoff 2026-04-16. System production-ready for 2026-04-20 D1 cutoff lift. Next handoff triggered by either (a) first real-meeting flow producing meaningful signal, or (b) Phase B sign-off completion, or (c) next substantive code change post-launch.*
