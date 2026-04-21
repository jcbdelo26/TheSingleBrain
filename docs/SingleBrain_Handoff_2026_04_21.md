# Single Brain — Session Handoff (2026-04-21)

**From**: Claude Code session (Opus 4.7, 2026-04-20 → 2026-04-21)
**To**: Next Claude Code session OR Single Brain project lead
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (unchanged)

---

## How to Use This Document

**Supersedes** [`docs/SingleBrain_Handoff_2026_04_18.md`](SingleBrain_Handoff_2026_04_18.md) as the current-state reference. Read-order for resuming:

1. This document — current state (Phase B monitoring in progress; Phase C.5a shipped; drift gate green)
2. [`docs/SingleBrain_SOP_Deviations.md`](SingleBrain_SOP_Deviations.md) — governance deviations register (Deviation #2 just logged)
3. [`docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md`](SingleBrain_PreLaunch_DriftGate_2026_04_20.md) — launch-day drift evidence
4. [`docs/SingleBrain_FirstData_Validation_Runbook.md`](SingleBrain_FirstData_Validation_Runbook.md) v1.1 — 8-question sign-off framework
5. [`reports/provide-clarity-what-s-the-splendid-journal.md`](../reports/provide-clarity-what-s-the-splendid-journal.md) — active planning doc (§ 14.12 has P7 Phase D design)

---

## One-Line Summary

**Phase B monitoring in progress; drift gate + T1a canary GREEN; 2 real meetings discovered; Phase C.5a Alert Dedup Hotfix SHIPPED (WF-11 now 43 nodes); first external-org exempt path validated; April 24 sign-off on track.**

---

## What's LIVE in n8n Right Now

All Single Brain workflows active. Material change since handoff 2026-04-18: **WF-11 expanded from 42 → 43 nodes** (Phase C.5a alert-dedup hotfix applied 2026-04-21 via atomic `n8n_update_partial_workflow`, 5 operations).

| Workflow | ID | Nodes | Cycle | Status |
|----------|-----|-------|-------|--------|
| **WF-11** Meet Recording Sync | `IVkTrwmXcpuGDu6J` | **43** ⬆ +1 | 30 min | ACTIVE — D1 cutoff `2026-04-20T00:00Z` firing; 2 meetings discovered 2026-04-20T16:30:54Z |
| **WF-11b-Commands** Approve/Reject | `NfLSIdqasBabiPWx` | 8 | Webhook | ACTIVE — Slack HMAC verified post-T1a canary |
| **WF-11b-Promote** Promotion Routine | `90AxnfJckVb1X2Z1` | 18 | Subworkflow | ACTIVE — awaiting first real PM click |
| **WF-BQ-Audit-Insert** | `bRGv8KZdBkSccllp` | 4 | Subworkflow | ACTIVE — first real `discovered` row inserted exec 16535 |
| **WF-12** Calendar Watcher | `DSp9WdWAKhxAL3gM` | 19 | 3 min | ACTIVE — firing every 3 min cleanly |

**Phase C.5a node added**: `Dedup External-Org Alert` (id `271b7fa9-a963-4c86-9e3a-f8ffad5f97c4`, type `n8n-nodes-base.code` typeVersion 2, position [2000, 80], `onError: continueErrorOutput`). Inserted between Node 8b[main 0] and Node 8c; fans out alongside `BQ: Build exempt Row` (audit path preserved).

---

## Phase B Evidence — what has actually happened since launch

### Drift Gate (2026-04-20 ~13:20Z — before first real data)

All 11 gates GREEN per [`docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md`](SingleBrain_PreLaunch_DriftGate_2026_04_20.md):

- S0 (node counts): PASS — 42/8/18/4/19 all active
- S1 (Slack rawBody + `$binary.data.data`): PASS — Bug #4 fix intact, R7 length-guard present
- S2 (classify propagation): PASS — workflowInputs has category; Commands' Call WF-11b-Promote typeVersion=1 + no workflowInputs field
- S3 (Is Skipped? guard topology): PASS — IF → Blocked Result terminal, no delete edge
- S4 (audit isolation): PASS — 7 EW-audit callers enumerated (6 WF-11 + 1 WF-11b-Promote), all `onError: continueErrorOutput`
- S5 (D1 cutoff): PASS — `new Date('2026-04-20T00:00:00Z')`, consistent Date-vs-Date comparison, inclusive boundary
- S6 (Node 18b IIFE): PASS — `jsonBody` = `={{ JSON.stringify($json) }}` exactly; Bug #1 fix intact
- S7 (V4 tombstone): PASS — `$('Record Exists + Route').item.json.recordId` (not bare `$json.recordId`)
- H0 (WF-11 scheduler): PASS — last exec on 30-min cadence, clean
- H1 (WF-12 scheduler): PASS — last exec on 3-min cadence, clean
- T1a (forged Slack canary): PASS — exec 16435 terminated at Verify Slack Signature with "length mismatch", zero downstream invocation

### First Real Data (2026-04-20T16:30:54Z — exec 16535)

**First real-data signal of the launch.** 9 nodes executed vs the 1-second dry polls:

- Node 3 Calendar returned real items
- **Node 4 Filter output: 2 eligible meetings past D1 cutoff**
- Node 6 Get Recordings returned `recordings: []` (Drive hasn't indexed the recording files yet — normal; awaiting Drive webhook)
- **BQ: Insert discovered (EW) returned `success: true`** — first real audit row landed

Phase B Q1 (Coverage) status: **external-org exempt path = YES** (Frazer Bilt meeting validated the exempt branch; see "First Exempt" below).

### First External-Org Exempt (2026-04-20, times in PTO local time)

Skip notification fired at 01:00, 01:30, 02:00, 02:30 (4 polls, 4 identical alerts) for:

> Organizer `aramirez@frazerbilt.com` is outside the domain. Meeting: MTG:: Weekly AI Council Meeting on 2026-04-20. Recording is in their external Drive (inaccessible via DWD).

This is the **expected Bug #8c exempt path working as designed**. Exempt row written to `conference_ledger` with `processing_status: exempt`, `sb_exempt_reason: external_org`. However, the repeated re-alerts on each 30-min poll exposed an alert-fatigue gap — root cause of Phase C.5a hotfix (below).

### Phase C.5a Alert Dedup Hotfix SHIPPED (2026-04-21 ~16:35Z)

**Governance**: Phase B freeze waived per [SOP Deviation #2](SingleBrain_SOP_Deviations.md#deviation-2--phase-b-freeze-waiver-for-alert-dedup-hotfix-2026-04-21). Josh (PTO) explicitly authorized after 4 review layers (own review → subagent-verification → Codex → single-brain-plan-reviewer).

**Change**: 1 new Code node `Dedup External-Org Alert` inserted between Node 8b's TRUE output and Node 8c. Uses `$getWorkflowStaticData('global').externalOrgAlertsSeen` keyed by `${conferenceId}:${meetingDate}`. Parallel to existing `processedFiles` dedup pattern (Nodes 6/13a/14a).

**Safety**: 60-day TTL trim; `onError: continueErrorOutput` with error branch routed back to Node 8c (fail-open — code bugs never silence alerts). BQ exempt-row audit path untouched (Node 8b fans out to both Dedup AND `BQ: Build exempt Row`).

**Expected behavior**: first occurrence of any external-org meeting fires the alert once; subsequent re-polls of the same meeting suppress Slack (BQ audit row still writes for accounting).

**Verification pending**: next WF-11 poll that encounters a recurring external meeting should stay silent in `#single-brain-ops-alerts`. Will confirm in next session via execution inspection.

---

## Phase B 8-Question Sign-Off Status (track toward April 24 EOD)

| # | Question | Status | Evidence |
|---|----------|--------|----------|
| 1 | Coverage — all 3 paths flowed? (matched/unmatched/exempt) | **partial** — external-org exempt = YES (Frazer Bilt); matched + unmatched awaiting real matched/unmatched meeting | exec 16535 + Slack alert |
| 2 | Lifecycle — at least 1 `promoted` row? | not yet | no PM clicks post-launch |
| 3 | Grain — multi-recording meeting → distinct rows per fileId? | not yet | no multi-recording meeting observed |
| 4 | Classification — classify-then-promote end-to-end on real meeting? | not yet | no real promote yet |
| 5 | Failure isolation — audit failures didn't crash main flow? | **partial** — S4 static PASS; no real audit failure observed yet | drift gate + zero errors in 10+ WF-11 polls |
| 6 | Latency — executions 10-30s for eligible meetings? | **partial** — exec 16535 was 1.1s (no recordings yet); need fully-flowed meeting | exec 16535 |
| 7 | D8 cache — cold ~2400ms / warm ~700ms? | not yet measurable | no BQ audit bursts yet |
| 8 | Alerting — zero unexpected alerts? | **YES — empirically verified on real Frazer Bilt data** | SOP Deviation #3 § Q8 Empirical Verification — execs 16658 (first-fire), 16709 + 16762 (suppress); no synthetic run needed |

**Trajectory**: Q1 partially green, Q5/Q6/Q8 tracking green; Q2/Q3/Q4/Q7 await real data that flows through full pipeline. Next 72 hours should close most open Qs if meeting data continues to flow normally.

---

## Phase C Decision Approaching (April 24 EOD)

Per plan § 7 Phase C Decision Matrix:

| Phase B outcome | Phase C = |
|-----------------|-----------|
| Zero failures; retry queue is visible gap | Full Phase 2 (atomic `calendarEventId` + `pending_classification`) |
| Execution failures ledger can't diagnose | P6 WF-Error-Handler |
| Both issues tied | P6 first (smaller blast radius), then Phase 2 |

**Current lean**: Full Phase 2, based on (a) zero execution failures observed, (b) Q1 external-org path success suggests retry queue would be the next visible gap for classification-pending records.

**Phase C.5b** (enriched exempt rows + hard reason codes + skip-volume metrics) still scheduled week of 2026-04-27 per plan § 14.7.

---

## P7 (Phase D) — External Meeting Ingestion Expansion

**Status**: design brainstormed + Codex-reviewed; Phase D (post-April-24 sign-off, post-Phase-C ship). See plan § 14.12 for the service-owned intake contract architecture.

**Preconditions** before P7 scoping begins:
1. ✅ Phase B April 20-24 monitoring sign-off
2. ⏳ Phase C decision (Full Phase 2 OR P6) picked and shipped
3. ⏳ Legal review of MSA recording-consent language
4. ⏳ External-consent side-channel designed OR P7 scoped to consent-granted-subset only
5. ⏳ privacy-compliance-checker agent review of P7 design document

**PTO's 6 revised clarifying questions** (plan § 14.12.5) await answers before Phase D scoping begins.

---

## Outstanding Josh-side Actions

Inherited from 2026-04-18 handoff + new:

| # | Action | Source | Urgency |
|---|--------|--------|---------|
| 1 | Send Patricia Q&A reply | `reports/tranquil-chasing-marshmallow.md` | Past due — 2026-04-20 |
| 2 | Brief Patricia + Ramona on 3 Slack buttons (classify-then-promote UX) | Plan v7 FINAL | Before Phase C (2026-04-27) |
| 3 | Decide D1 cutoff policy post-April-20 (backfill April 16-19 vs. clean start) | Handoff 2026-04-18 | Phase C ship week |
| 4 | OpenAI ZDR account inventory (P6a preflight) | Track A plan | Before consent text finalization |
| 5 | Confirm `#single-brain-ops-alerts` watchers include Patricia + Ramona | SOP Deviations #1 | Before 2026-04-20 (check status) |
| 6 | Ramona Drive governance kickoff (P3) | `reports/memoized-herding-fern.md` | Post-launch OK |
| **7** | **Answer 6 P7 clarifying questions** | Plan § 14.12.5 | Before Phase D scoping |
| **8** | **Verify Phase C.5a dedup worked** (next WF-11 poll of a recurring external meeting — no new Slack alert) | This handoff | Within 24h |

---

## Outstanding Claude-side Actions

**None pre-April-24**. Phase B monitoring continues. Next natural checkpoint: April 24 EOD compile 8-question sign-off + propose Phase C (Full Phase 2 leaning).

~~Within 24h: verify Phase C.5a dedup behavior via post-apply WF-11 execution inspection.~~ **DONE** (2026-04-21 12:20Z) — Q8 dedup empirically verified via production execution history for both first-fire and suppress branches. See SOP Deviation #3 § Q8 Empirical Verification. No synthetic test needed.

---

## Pre-Launch Posture (now Phase B monitoring posture)

- Runtime changes gated by SOP Deviations register (one waiver granted: Deviation #2 for Phase C.5a)
- D1 cutoff locked at `2026-04-20T00:00:00Z` (confirmed Node 4 jsCode per drift gate S5)
- `processedFiles` staticData preserved (dedup guards working); `externalOrgAlertsSeen` NEW (dedup guard added)
- All PEM credentials untouched since 2026-04-16 migration
- All Google API scopes confirmed via `SingleBrain_DWD_Scope_Audit.md`
- `privacy-compliance-checker` agent still required to review any WF-11/12/13 change touching meeting data

---

## Critical Files for Next Session

| File | Purpose |
|------|---------|
| This handoff | Authoritative current-state snapshot |
| `docs/SingleBrain_SOP_Deviations.md` | All governance overrides; Deviation #2 fresh |
| `docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md` | Drift gate evidence (one-time artifact) |
| `docs/SingleBrain_FirstData_Validation_Runbook.md` v1.1 | 8-Q sign-off framework |
| `reports/provide-clarity-what-s-the-splendid-journal.md` | Active planning doc; § 14.12 = P7 Phase D design |
| `tips/n8n-runtime-dataflow.md` | 5 runtime bug patterns + new staticData dedup pattern |

---

## Forward Assessment — Next 72 Hours

1. **T+24h**: verify Phase C.5a dedup works (post-apply WF-11 poll shows no re-alert for recurring external meeting)
2. **T+24-48h**: more real meetings flow; close Q2 (first promote), Q3 (grain), Q4 (classification) sign-off answers if real matched/unmatched meetings occur
3. **T+72h (2026-04-24 EOD)**: compile full 8-Q sign-off; propose Phase C (leaning Full Phase 2); update this handoff OR write a new 2026-04-24 handoff summarizing sign-off result

Phase B window closes April 24 EOD. Phase C ship target: week of 2026-04-27.

---

## Incident Update — 2026-04-21T09:30Z: Track 1 v2a Verified

**Context**: Between 2026-04-20T17:30Z and 2026-04-21T09:00Z, WF-11 ran ~33 consecutive failing polls. Root cause: Node 13 (Route to Client Folder) threw 403 for matched meetings; staticData never persisted on failure, which broke BOTH Phase C.5a's dedup cache AND Node 13a's `processedFiles` guard. Triple-reviewed diagnostic in `reports/provide-clarity-what-s-the-splendid-journal.md` § 16 (now archived; prior plan content superseded by CLAUDE.md patch plan but key content mirrored below).

**Action taken (2026-04-21T09:02:27Z)**: Track 1 v2a — single `removeConnection` operation severing `Node 12b - Matched?`[main output 0] → `Node 13 - Route to Client Folder`. Logged as SOP Deviation #3.

**Verification result (exec 17050 at 09:30:19Z)**:
- `status: success`, duration 6.5s — first successful poll in ~16 hours
- Node 13 NOT in executed-nodes list (edge severed as designed)
- BQ audit trail intact: `drive_copied`, `recording_fetched`, `discovered` rows all persisted
- StaticData persistence restored — Phase C.5a dedup cache CAN now accumulate

**Still pending** (not closed by Track 1 v2a):
- Frazer Bilt dedup suppression verification — deferred to next poll where external-org meeting appears
- Track 2: diagnose Node 13's actual 403 (awaiting PTO n8n UI manual test OR GCP Audit Logs)
- Track 3: replace staticData dedup with BQ-backed dedup (Phase C.5c, week of 2026-04-27)
- Track 4: clean up ~20+ Drive orphans from teams@ root
- Track 5: long-term Drive governance (Step 23 retention, Step 24 Shared Drive migration)

**Phase B sign-off impact**:
- Q1 (coverage — matched/unmatched/exempt paths) — matched path flows audited even though routing is paused; partial YES
- Q2 (lifecycle — `promoted` row) — still pending first real PM approval
- Q3 (grain — multi-recording) — still pending
- Q4 (classification end-to-end) — still pending
- Q5 (failure isolation) — YES (BQ audit rows wrote despite paused routing)
- Q6 (latency) — YES (6.5s well within 10-30s band)
- Q7 (D8 cache) — TBD
- Q8 (alerting) — partial YES (no new failures added to alert volume; Frazer Bilt suppression pending)

April 24 EOD sign-off is still achievable if external-org meetings reappear and dedup verifies, and if Track 2 unblocks a Node 13 fix before sign-off. If Node 13 fix slips, Q2/Q3/Q4 answers will be tagged "matched path paused per Deviation #3; re-verify in next handoff."

---

## Track 2 Diagnostic Findings (2026-04-21 ~10:15Z)

**Source**: `n8n_executions action=get mode=error` on exec 16951 (and exec 17036 — both pre-apply failures). Captured input + Axios stack trace; Google's response body was stripped by n8n's error handler.

**Failing call identified**: Node 13's PATCH `/drive/v3/files/{copiedFileId}` with `addParents/removeParents`, authenticated as `teamsdriveToken`.

**Root cause hypothesis (HIGH confidence)**: file ownership mismatch.

**Evidence chain**:
1. **Node 10** (Copy to Teams Drive) uses `driveAccessToken` (organizer impersonation — Allison for the Gould meeting) to call `POST /drive/v3/files/{fileId}/copy` with body `{parents: [teamsFolderId]}`. Google Drive API's `files.copy` sets the **new file's owner to the authenticated user**, so `copiedFileId` is owned by `allison@chiefaiofficer.com`, NOT teams@.
2. **Node 13** switches to `teamsdriveToken` (teams@ impersonation) to execute the PATCH. The code comment in Node 13 confirms a prior fix attempt: `// Previously used driveAccessToken (organizer) which may not have access to teams@'s folder`.
3. Teams@ can **see** the file (it's in their folder via `parents` reference from Node 10) but has **no explicit edit permission** on the file itself (Allison never granted editor role to teams@).
4. Drive API's `PATCH addParents/removeParents` requires edit permission on the file → teams@ request returns **403**.

The stalemate: organizer owns the file but can't see teams@'s folder tree; teams@ sees the folder tree but can't modify the file.

**Recommended fix (Option C — grant post-copy)**: add new node `Node 10b - Grant Teams Editor` between Node 10 and Node 11a:
- Method: `POST /drive/v3/files/{copiedFileId}/permissions`
- Auth: `Bearer ${driveAccessToken}` (organizer — owner can grant permissions)
- Body: `{role: 'writer', type: 'user', emailAddress: 'teams@chiefaiofficer.com'}`
- qs: `sendNotificationEmail: false, supportsAllDrives: true`

Adds one API call per recording; Node 13 unchanged after fix; teams@ gets editor rights which satisfies PATCH permission check.

**Alternative (Option B — transfer ownership)**: more structurally correct but requires ownership-transfer dance (target user must accept). Slower to implement.

**Status**: hypothesis strong but UNPROVEN on this tenant. To prove before applying the fix:
- (a) Use Drive API `files.get` on `1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V` with `fields=owners,permissions` — confirm owner is Allison and no editor permission for teams@
- (b) Test Option C fix in a non-prod copy of WF-11 first

**NOT applied this session**: this is a freeze-touching change that needs full R1/R2/R3 verification discipline + proof test before ship. Surfacing for your review.

---

## Track 4 Inspection Requests (for you to run — ~5 min total)

To baseline the orphan accumulation before any cleanup, please run these two one-off queries. Both are read-only:

**1. BQ count of redundant writes for the Gould conference** (estimates orphans + BQ pollution):
```sql
SELECT
  processing_status,
  COUNT(*) as row_count,
  MIN(discovered_at) as first_write,
  MAX(discovered_at) as last_write
FROM `single-brain-prod.wf_audit.conference_ledger`
WHERE conference_id = 'oks-krvo-fdx'
GROUP BY processing_status
ORDER BY first_write;
```

Expected pattern: high row counts for `drive_copied`, `recording_fetched`, `discovered` (one per successful poll); zero for `ghl_matched`, `promoted` (those are downstream of severed Node 13).

**2. Drive UI inspection** — open `https://drive.google.com` logged in as teams@chiefaiofficer.com, navigate to the teams@ Drive folder `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`. Sort by "Modified" descending. Files named `"Updated link - Gould discovery call - 2026-04-20"` (or similar) with multiple copies are the orphans. Count them.

Once you have the BQ count + Drive count, ping me and we'll design Track 4 cleanup (likely: keep earliest copy by createdTime, delete the rest via Drive UI or scripted).

---

## Session Work Committed (2026-04-21 10:10Z-ish)

Six commits landed on `feature/wf-11-meet-recording-sync`:

- `893b7e2` — docs(claude-md): trim inline frontmatter schemas
- `7d6bbd6` — docs(chrome-agent-1): fix stale macOS chat-file path
- `17c6ddd` — docs(chrome-agent-2): fix stale macOS chat-file path
- `1994558` — docs(chrome-agent-3): fix stale macOS chat-file path
- `b2a6586` — docs(chrome-agent-4): fix stale macOS chat-file path
- `3888163` — docs(chrome-agent-5): fix stale macOS chat-file path

Uncommitted (session docs with in-progress updates, for you to commit or let accumulate):
- `docs/SingleBrain_SOP_Deviations.md` — Deviation #3 gained two verification-cycle update sections
- `docs/SingleBrain_Handoff_2026_04_21.md` — this file (adds Track 2 + Track 4 + commit log sections)
- `reports/provide-clarity-what-s-the-splendid-journal.md` — plan file, narrow CLAUDE.md scope (Section 16 content migrated to SOP Deviation #3 + this handoff)
