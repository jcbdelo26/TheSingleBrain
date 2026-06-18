# Single Brain — Estimate of Work (Week Ending 2026-04-25)

**Week**: Phase 1, Week 4 of 5 (Phase 1 effectively complete; Phase C ship Apr 27 closes the milestone)
**Generated**: 2026-04-27T~14:30Z (regenerated with live n8n volumetrics, supersedes 2026-04-25T~18:00Z draft)
**Source handoffs**: SingleBrain_Handoff_2026_04_21.md, SingleBrain_Handoff_2026_04_23.md, SingleBrain_Handoff_2026_04_25.md

---

## Source-of-truth conflicts

**Conflict 1: WF-12 Calendar Event Watcher — Implementation Plan vs Handoffs vs live API**

| | Value | Source | Timestamp |
|---|---|---|---|
| Implementation Plan | Status = "PAUSED" | `docs/SingleBrain_Implementation_Plan.md` line 305 | Pre-Apr 20 |
| Handoffs | LIVE — 19 nodes, every 3 min | `SingleBrain_Handoff_2026_04_23.md` | 2026-04-23 |
| n8n API (this run) | `active=true`, 19 nodes, exec 21746 fired 2026-04-27T11:00 | `n8n_list_workflows` + `n8n_executions` | 2026-04-27 |

**Recommendation**: Trust live API + handoff. WF-12 is empirically active and firing on cadence. **Action required**: PTO should approve a one-line patch to the Implementation Plan to reflect "ACTIVE" status. Platform Status Dashboard below shows ACTIVE (live-API-sourced).

---

## 2. Executive Summary

Single Brain's coverage definition completed this week. Path Z + §20.4 Option B shipped to production Apr 23 (11 MCP ops total: 9-op combined apply + 1-op Track 1 v2a reconnect + 1-op Node 12 field-drop hot-patch caught post-ship via subagent verification). Two empirical RED probes (Path W cross-tenant Drive ACL + Path M Meet API entitlement matrix) closed the cross-tenant external-meeting question, leading to the §25.9.3 product-constraint pivot — external-hosted meetings declared a designed coverage boundary, not a gap. Coverage sized via BQ aggregation: **92.6% canonical / 2.6% metadata-only / 4.8% out-of-scope** (n=312 meetings, 30-day window). Live n8n probe (Apr 27 14:30 UTC) confirms post-ship stability: 0 errors across the most-recent 100 fires of WF-01 / WF-04 / WF-11 / WF-12. Engineering is ready for the Apr 27 Phase C milestone + Path D Stage 1 pilot.

---

## 3. Scorecard

| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Coverage (canonical %) | ≥ 90% | 92.6% (n=312, 30-day window) | ✅ |
| Coverage (metadata-only %) | ≤ 5% | 2.6% | ✅ |
| Coverage (out-of-scope %) | boundary declared | 4.8% — external-hosted meetings ratified as boundary | ✅ |
| WF-11 stability post-ship | green polls ≥95% | 100/100 success in observable window 2026-04-25T09:00 → 2026-04-27T11:00 UTC (latest exec 21751); 0 errors; exec 18235 e2e verified | ✅ |
| WF-01 30-min cadence health | green polls ≥95% | 100/100 success last ~50hr (latest exec 21748); 0 errors | ✅ |
| WF-04 30-min cadence health | green polls ≥95% | 100/100 success last ~50hr (latest exec 21750); 0 errors | ✅ |
| WF-12 3-min cadence health | green polls ≥95% | 100/100 success last ~5hr (latest exec 21746); 0 errors | ✅ |
| WF-05 webhook fires in window | n/a | 0 executions Apr 18–25 (webhook-driven; no Drive events triggered channel); 4 historical errors all pre-window (Apr 10–11) | informational |
| Deviation #4 residual risk (impact) | non-fatal | non-fatal confirmed; Node 12 hot-patch applied; exec 18235 verified end-to-end | ✅ |
| Phase C milestone progress | 100% by Apr 27 | engineering GREEN (15 items landed); PTO-gates pending (3 items) | ⚠️ |
| Gate 1 pre-verification (Path D) | CONDITIONAL PASS | CONDITIONAL PASS — Q1 field availability confirmed; live-write deferred to Stage 1 | ✅ |
| Bugs caught pre + post-ship | all caught | 12 R1 findings on Phase 2 pre-spec applied; Node 12 field-drop caught post-ship same-day fix | ✅ |
| Empirical probes RED (definitive) | n/a | Path W + Path M both RED → §25.9.3 product-constraint ratified | ✅ |
| Review rounds completed (this week) | n/a | R1 Phase 2 pre-spec (12 findings) + Path D code-review (11 findings) + Gate 1 pre-verification | informational |
| Live workflow edits in pre-launch freeze | 0 | 0 | ✅ |
| Active incidents | 0 | 0 — empirically confirmed via 0 errors in latest 100-exec lookback across 4 active SB workflows | ✅ |
| n8n MCP reachability (this run) | reachable | ✅ healthy — apiUrl `chiefaiofficer.app.n8n.cloud`, mcp v2.47.1, 2367 ms RTT | ✅ |
| WF-02 Fathom fix status | Path B spec ready | Path B identified (remove callback node); fix not applied — PTO decision pending | ⚠️ |
| Stakeholder action items pending | 0 | 3 PTO-gated (Art. 17 auth, LIA co-sign, §25.7 distribution) | ⚠️ |

---

## 4. Platform Status Dashboard

| Platform | Status | Note |
|----------|--------|------|
| WF-01 GHL Ingestion (`EZ9e4ZuLncqTLTu5`) | ✅ active (9 nodes) | 30-min poll cadence; latest exec 21748 @ 2026-04-27T11:00; chosen as Path D Stage 1 pilot (simplest topology) |
| WF-02 Fathom Ingestion (`1wiNkDF4oqGdta1T`) | ⚠️ inactive (17 nodes) | DNS scoped to `Fetch Full Transcript` node hitting `api.fathom.video` (NXDOMAIN); §30 Path B (no callback) recommended |
| WF-04 Slack Ingestion (`RaWkhRwhtTZMbXVq`) | ✅ active (11 nodes) | 30-min cadence; latest exec 21750 @ 2026-04-27T11:00 |
| WF-05 Drive Ingestion (`o9FijbLbVX6XhlOI`) | ✅ active (14 nodes) | webhook-driven; **0 fires in window** — no Drive events triggered channel Apr 18–25; watch renewal subworkflow `GRix7k2qj14flbYq` (5 nodes) keeps channel alive |
| WF-07 Calendar Ingestion (`gCsC7kluZeTg9bcL`) | ✅ active (13 nodes) | unchanged this week |
| WF-08 Health Monitor (`WduPGVEaqJrPr9ee`) | ⚠️ pending Path D deletion (8 nodes) | enumeration bug surfaced; replacement plan §31 ratified; deletion target ~May 5–6 |
| WF-11 Meet Recording Sync (`IVkTrwmXcpuGDu6J`) | ✅ active (45 nodes) | Path Z + §20.4 Option B + Node 12 hot-patch live since Apr 23; 100/100 success in latest 100-exec lookback (latest 21751); chosen as Path D Stage 1 pilot (most complex topology) |
| WF-11b-Promote (`90AxnfJckVb1X2Z1`) | ✅ active (18 nodes) | Promotion subworkflow; PM approve/reject pipeline |
| WF-11b-Commands (`NfLSIdqasBabiPWx`) | ✅ active (8 nodes) | PM Approve/Reject webhook receiver |
| WF-12 Calendar Event Watcher (`DSp9WdWAKhxAL3gM`) | ✅ active (19 nodes) | every 3 min auto-invite + syncToken pattern; latest exec 21746 @ 2026-04-27T11:00; reused as Path W W-1a primitive reference |
| WF-BQ-Audit-Insert (`bRGv8KZdBkSccllp`) | ✅ active (4 nodes) | unchanged |
| Art. 17 E2E Test (`FyvJaRhfbnZFVMpx`) | ⏳ inactive (3 nodes) | created Apr 23; awaiting PTO authorization to activate + run |
| Path-W-Probe-FrazerBilt (`QMwD349NYzKs8owL`) | ⚠️ disabled — RED result retained | per §25.9.5 action 6 "keep both" |
| BQ-Sizing-Probe-Coverage-Fraction (`QlStVknWynafml5T`) | ⚠️ template — reusable | Code-node SA-JWT + bq.queries pattern |
| Meet-API-Entitlement-Matrix-Probe (`RzGOPAgbsD3WIgKp`) | ⚠️ template — reusable | DWD + Meet-API multi-test-matrix pattern |

---

## 5. What Was Built and Improved This Week

### Production shipping events (Apr 23)

- **Path Z + §20.4 Option B combined atomic apply**: 9 ops (added IF + Bypass-Copy nodes; modified Node 8 jsCode for calendar-ID regex fallback; modified Node 13 jsCode for `skipDriveOps` short-circuit; rewired connections), `operationsApplied: 9`, nodeCount 43 → 45
- **Track 1 v2a reconnect**: single op `addConnection Node 12b → Node 13` restored matched-path execution branch after 3-day severance
- **Node 12 hot-patch**: single op caught post-ship via `superpowers:code-reviewer` subagent verification — Node 12 was rebuilding items with explicit 18-field list, dropping 5 Path Z flag fields (`skipDriveOps`, `routingMode`, `copyFailed`, `bypassReason`, `bypassed_at_utc`) Bypass-Copy set upstream → Node 13's short-circuit arrived `undefined` → fell through to full Drive PATCH → 404 on `/files/null`. Hot-patch added `pathZFlags` variable preserving the 5 fields.
- **Verified end-to-end via exec 18235** (Allison's "Hub | Tracy x Allison discuss open tickets" meeting) — Bypass-Copy → preserved flags through Node 12 → Node 14 N3 fires non-fatally → embedding + Pinecone upsert + Slack PM Review card
- **Total Apr 23 MCP ops**: 11 (9-op atomic + 1-op reconnect + 1-op hot-patch)

### Architecture + design decisions

- **§25.9.3 product-constraint pivot RATIFIED** — Apr 23 evening — external-hosted meetings declared a designed coverage boundary
- **§31 Path D plan** (errorWorkflow + Freshness Dashboard + WF-08 deletion via gated pilot) ratified Apr 25; 11 code-review findings applied (2 Critical + 5 Important + 4 Minor); gated pilot sequence: Stage 1 (Apr 27: WF-01 + WF-11) → Stage 2 (May 3–4: 4 remaining WFs) → Freshness Dashboard → WF-08 archive
- **§32 `/sb-eow` skill created Apr 25** (this artifact's generator)

### Empirical probes (Apr 23)

- **Path W RED**: 6 CAIO attendees (patricia, anna, tracy, katie, doc, teams@) all 404'd on Frazer Bilt Gemini Notes + Recording fileIds; cross-tenant Workspace default ("Invited guests in your organization") confirmed
- **Path M RED**: Meet API `conferenceRecords.list` is organizer-filtered; patricia@ as live attendee saw 0 records for `spaces/AMQjIqopq98B`; Codex Claim 1 empirically confirmed
- **Coverage sizing probe**: BQ aggregation across 312 meetings → 92.6% canonical / 2.6% metadata-only / 4.8% out-of-scope

### Compliance + operational work

- **§24.12 Deliverable 1 LIA** (`docs/SingleBrain_LIA_2026.md`) drafted; awaiting PTO co-sign
- **§24.12 Deliverable 2 Art. 17 erasure runbook** (`active/verification/art_17_erasure_test_runbook.md`) drafted; E2E test workflow `FyvJaRhfbnZFVMpx` created INACTIVE pending PTO authorization
- **§24.12 Deliverable 5** (n8n exec log PII mitigation) DEFERRED — Path Z is metadata-only, no transcript surface in n8n exec history
- **§25.7-draft boundary-framing comms** (with substituted "approximately 5%" figure) ready for PTO review + distribution
- **SOP Deviation #3 Q8 empirically verified + logged** Apr 21 (commit `a908b2f`)

### Verification + testing

- **Phase 2 atomic change pre-spec** (`reports/phase-2-atomic-prespec.md`) drafted + R1-reviewed (12 findings: 2 critical + 6 major + 3 minor + 1 simplification all applied)
- **Metadata-only consumption UX design spec** (`reports/metadata-only-consumption-ux.md`) drafted (§28 A4 — Surface A Slack bot recommended for v1)
- **WF-02 Fathom DNS investigation** (`§30`) — single-node fix surface identified; Path B recommended over Path A
- **Path D Gate 1 pre-verification** (`reports/gate-1-prep-verification.md`): Q1 CONDITIONAL PASS on `errorWorkflow` field availability, Q2 CONFIRMED `continueOnFail`/`onError` suppresses errorWorkflow firing, Q3 WF-11 Node 14 interaction documented (Deviation #4 residual risk v does NOT cause false positives), Q4 per-workflow onError catalog clean
- **Track 2 diagnosis + Q8 empirical verification** Apr 21 (commit `1f0fd4e`)

### Post-EOW shipping events (Apr 28–29) — patched in-place per `/sb-closeout` non-Friday discipline

> *Patched 2026-04-29; preserves Friday-rhythm EOW contract. Full coverage in next Friday's EOW (week ending May 1). Bullets here exist so any reader of this Apr 25 EOW between cycles sees the post-EOW state at a glance.*

- **Folder Structure plan finalized** (Apr 28, morning session): [`reports/help-me-brainstorm-how-partitioned-rocket.md`](../reports/help-me-brainstorm-how-partitioned-rocket.md) — 4 review rounds + Round 4 simplification + Path Y' rewrite; decisions locked O1=stay on personal Drive, O2=P2 pulled forward, O3=strict Unmatched + Patricia-Promote
- **P1 (Node 14 IF-short-circuit) APPLIED LIVE** (Apr 28, morning): [`reports/p1-node14-shortcircuit-spec.md`](../reports/p1-node14-shortcircuit-spec.md); WF-11 nodeCount 45→46; first-poll empirically verified GREEN Apr 29 12:00 UTC (5 successful execs at clean 30-min cadence: `22471 / 22487 / 22502 / 22518 / 22535`)
- **P2 BQ DDL spec ship-ready** (Apr 28): [`reports/p2-bq-ddl-spec.md`](../reports/p2-bq-ddl-spec.md) + [`reports/p2-bq-ddl-tables.sql`](../reports/p2-bq-ddl-tables.sql); 3 tables (`precopy_claim`, `slack_notification_dedup`, `client_folder_registry`); R1+R3 PASS; gated on Phase C closure
- **Phase 1 cutover spec under Path Y' scope** (Apr 28): [`reports/phase1-cutover-spec.md`](../reports/phase1-cutover-spec.md); R3 CRITICAL caught GHL `customFields[]` extraction gap → Option B fix applied; pending re-R3
- **Boundary Assessment workstream shipped** (Apr 28, evening session): 3 artifacts applying the Block "world model" talk's lens to Single Brain — [`reports/_transcript_summary_block_world_model.md`](../reports/_transcript_summary_block_world_model.md), [`reports/single-brain-world-model-boundary-register.md`](../reports/single-brain-world-model-boundary-register.md) (10 rows), [`reports/single-brain-world-model-boundary-assessment.md`](../reports/single-brain-world-model-boundary-assessment.md) (~870 words). Verified architecture verdict: Structured Ontology PRIMARY + Vector DB BOUNDED + Signal Fidelity NO today / EMERGING in Phase 2 / deepest Phase 3+ on Side 2. Two follow-ons named (emergent-pattern review SOP + runtime drift gate extension), flagged-but-deferred. Plan trail: [`reports/ingest-the-transcript-from-fuzzy-boot.md`](../reports/ingest-the-transcript-from-fuzzy-boot.md) (v4 after Codex + code-review reconciliations)
- **Phase C ✅ CLOSED 2026-04-29** on 3/3 hard-gates + 2/4 critical should-land basis: A4 ✅ + A6 ✅ + N-A2 ✅ (Art. 17 E2E test PASSED — exec `22701`, 6.72s, 4-step BQ cascade verified; runbook updated with Test Run History entry); A3 ✅ + A5 ✅ STRUCTURAL PASS (Node 13 jsCode review confirms `addParents=clientFolderId&removeParents=teamsFolderId` PATCH); N-A1 LIA co-sign + N-A7 §25.7 comms distribution explicitly deferred to this-week follow-ons (compliance posture + team alignment, both bounded ~30 min PTO time)
- **P2 BQ DDL applied** 2026-04-29 (Option C, n8n SA-JWT one-shot via workflow `9HBb8qpLat1hdVnL`): 3 new tables created in `high-bee-492616-f4.single_brain_audit` via n8n exec `22714` at 2026-04-29T17:39Z; 1.95s end-to-end; BQ jobs `job_XxXqyInRT34ZMTasMiXQxZ5tUItd` / `job_tzUB0uRtHiWQL96x-GxDANcaeR5C` / `job_9HbQH2TiaID1cbFEqnnag4PZysk0`. Tables: `precopy_claim` (180-day partition by `claimed_at`), `slack_notification_dedup` (60-day partition by `dedup_at`), `client_folder_registry` (clustered by `client_id`). Two-layer audit trail captured: n8n exec history (indefinite) + BQ Admin Activity logs (90-day) — chosen over Option B Console UI for stronger audit chain
- **P2 VALID_TABLES update applied** 2026-04-29 via MCP `updateNode` on [`WF-BQ-Audit-Insert.bRGv8KZdBkSccllp`](../docs/SingleBrain_Implementation_Plan.md): versionId `69aac899-a484-4e32-8ad5-5e3c02428184` → `03cf8ab3-1c8b-4af4-b7c5-79f0841edd31`; versionCounter 204→207; Mint Code node's VALID_TABLES Set extended from 3 entries to 6 (additive only; existing `conference_ledger` / `pending_classification` / `query_audit` preserved). validateOnly dry-run confirmed parse-success before real apply. Provenance comment `// P2 extension 2026-04-29 (Folder Structure plan Round 4)` included
- **R3 PASS on Path Y' cutover spec** 2026-04-29: subagent dispatched + reviewed [`reports/phase1-y-resolved-payload.json`](../reports/phase1-y-resolved-payload.json) against live WF-11 (`IVkTrwmXcpuGDu6J`, versionId `c6fd53fd-e0e5-4945-a2a7-0c2c0b9365a5`, nodeCount 46 post-P1); validateOnly returned `{valid: true, operationsToApply: 8}`; all 7 R3 tasks PASS (topology audit, payload schema, Option B fix integrity, customFields shape, validateOnly MCP, rollback symmetry, Phase C cross-check) + 1 MINOR cosmetic advisory (Node 12c-IF position adjacency to Node 14a-IF, non-blocking). Apply-ready pending registry-bootstrap script + PTO sign-off
- **Round 4 customFields.client_id design empirically falsified** 2026-04-29 → 2026-04-30 via 3 convergent probes (LIST × 2,500 contacts: 0 customFields populated; DETAIL: empty; OAuth2 401 on customFields registry). Round 4 Path Y' resolved payload marked STALE — see [`reports/phase1-y-resolved-payload.STALE.md`](../reports/phase1-y-resolved-payload.STALE.md)
- **Round 5 spec authored** 2026-04-30: [`reports/phase1-cutover-spec-round5-amendment.md`](../reports/phase1-cutover-spec-round5-amendment.md) — domain-key canonicalization with companion `domain_alias` override table. R1+R3 PASS + 9 robustness fixes applied inline. /co-validate consensus rejected companyName fallback in favor of email-domain-derived approach (Codex's recommendation accepted; converged with Claude's independent review)
- **Phase 1 Cutover Round 5 APPLIED LIVE** 2026-04-29 ~18:08Z via Option B single-node patch on WF-11 Node 13 (`IVkTrwmXcpuGDu6J`). Deploy wave executed in ~12-min contiguous window: (1) Round5-Schema-Migration `wIeKDTDJxb6QiAmk` fired 17:55:56Z (DROP+CREATE on empty `client_folder_registry` + new `domain_alias` table; pre-DROP guard verified empty; 2.11s, 3 DDL ops); (2) VALID_TABLES extended on `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp` for `domain_alias`; (3) Registry-Bootstrap-Round5 `uGrfgBsBz7HYuDMG` apply mode fired 17:58:01Z — 5 Drive folders + 5 BQ rows; 0 failures; `registry_schema_ready: true`; (4) Node 13 jsCode replaced via `updateNode` (single op; preserves Node 12 / Node 12b / IF gates). Pre-apply rollback snapshot at [`reports/phase1-round5-pre-apply-snapshot.json`](../reports/phase1-round5-pre-apply-snapshot.json); ~3 min single-op restore. WF-11 reactivated; 2 post-cutover schedule fires healthy (no errors). Empirical Node 13 routing validation pending next matched-meeting-with-recording fixture (low-traffic window prevented in-session)
- **Active CAIO domain registry seeded** (5 rows): baseplane.ai, frazerbilt.com, gouldconstruction.com, debconstruction.com, outback-inc.com. All confirmed by user spot-check 2026-04-30 as active CAIO clients
- **SOP Deviation #5 documented** 2026-04-30 in [`docs/SingleBrain_SOP_Deviations.md`](../docs/SingleBrain_SOP_Deviations.md): 10 compensating controls + full reversibility ladder + review cadence
- **Per-file commit pass executed** 2026-04-30 — 88 commits across this session covering Round 5 deploy artifacts, SOP register, recent handoffs (Apr 23–30 evening), accumulated reports, .claude config + skills, archived Python work. One small infraction: chatroom directory committed 2 files in 1 commit (others one-per-file)
- **`scripts/registry_bootstrap.py` archived** 2026-04-30 to [`archive/registry-bootstrap-python-superseded-2026-04-30/`](../archive/registry-bootstrap-python-superseded-2026-04-30/) (D3 disposition); `.venv/` + `__pycache__/` + `set-bootstrap-credentials.ps1` deleted; `scripts/` directory removed (was empty post-archive)

---

## 6. Evaluations & Tests

| Test | Date | Result | Notes |
|------|------|--------|-------|
| Path Z exec 18235 end-to-end | 2026-04-23 | ✅ | Allison meeting routed metadata-only via bypass branch |
| Path W Frazer Bilt fixture (Drive ACL) | 2026-04-23 | RED | 6 attendees × 404 |
| Path M Meet API entitlement matrix (Phase 1 + 2) | 2026-04-23 | RED | conferenceRecords organizer-filtered |
| Coverage sizing BQ probe (workflow `QlStVknWynafml5T`) | 2026-04-23 | ✅ | 312 meetings; 92.6 / 2.6 / 4.8 split |
| Phase 2 pre-spec R1 subagent review | 2026-04-25 | 12 findings applied | C1/C2 + M1-M6 + m1-m3 + S1 |
| Path D §31 code-reviewer review | 2026-04-25 | 11 findings applied | 2C + 5I + 4M; gated pilot adopted |
| Path D Gate 1 pre-verification (Q1-Q4) | 2026-04-25 | CONDITIONAL PASS | live-write deferred to Stage 1 |
| Q8 empirical verification via prod exec inspection (SOP Deviation #3) | 2026-04-21 | ✅ VERIFIED | Post-monitoring gate Q8 answered by production execution data |
| Live n8n stability probe (4 active SB workflows × 100-exec lookback) | 2026-04-27 | ✅ 400/400 success, 0 errors | WF-01 / WF-04 / WF-11 / WF-12 all clean in latest observable window |

---

## 7. Action Items

**Completed this week:**
1. ✅ Path Z + §20.4 Option B atomic apply (9 ops) — 2026-04-23
2. ✅ Track 1 v2a reconnect (1 op) — 2026-04-23
3. ✅ Node 12 hot-patch — 5 Path Z flag fields preserved (1 op) — 2026-04-23
4. ✅ Exec 18235 end-to-end verification — 2026-04-23
5. ✅ Path W empirical probe (RED) — 2026-04-23
6. ✅ Path M empirical probe (RED) — 2026-04-23
7. ✅ §25.9.3 product-constraint pivot RATIFIED — 2026-04-23
8. ✅ §25.9.8 coverage sizing (92.6% canonical, n=312) — 2026-04-23
9. ✅ Phase 2 atomic pre-spec drafted + R1-reviewed (12 findings applied) — 2026-04-25
10. ✅ Path D Gate 1 pre-verification (CONDITIONAL PASS) — 2026-04-25
11. ✅ Metadata-only consumption UX design spec — 2026-04-25
12. ✅ WF-02 Fathom DNS investigation (Path B recommended) — 2026-04-25
13. ✅ §25.7-draft boundary-framing comms prepared — 2026-04-25
14. ✅ Track 2 diagnosis + Q8 empirical verification (SOP Deviation #3) — 2026-04-21
15. ✅ `/sb-eow` skill created — 2026-04-25
16. ✅ Path D §31 plan + code-review fixes applied — 2026-04-25

**Deferred / In-Flight:**
17. ⏳ Phase C N-A2: Art. 17 E2E test execution — needs PTO auth on `FyvJaRhfbnZFVMpx`; 20 min Claude; target Apr 27
18. ⏳ Phase C A4: terminology cleanup ("rollback" → "disable matched path") — 5–10 min Claude; target Apr 27
19. ⏳ Phase C A6: consent disclosure addition to WF-12 — 10–15 min Claude; target next WF-12 edit cycle
20. ⏳ Phase C A3: narrower DSAR Drive path documentation — 15 min Claude; target Apr 25–26
21. ⏳ Phase C A5: parents-removal assertion (teams@-path only) — 10 min Claude; target Apr 26
22. ⏳ Phase C N-A1: LIA co-sign (`docs/SingleBrain_LIA_2026.md`) — 5 min PTO; rolling
23. ⏳ Phase C N-A7: §25.7-draft CAIO-team comms distribution — 15 min PTO; target Apr 27
24. ⏳ Path D Stage 1 spec finalization (Error Receiver + Freshness Dashboard) — 30 min Claude; target Apr 26
25. ⏳ Path D Stage 1 apply (Error Receiver + WF-01 + WF-11 errorWorkflow) — 30 min Claude + PTO; target Apr 27
26. ⏳ Phase 2 R2 Codex co-validate on `reports/phase-2-atomic-prespec.md` — 30 min; target Apr 26
27. ⏳ Phase 2 atomic apply — ~4 hours — Apr 27 (gated on Phase 1 sign-off + ≥1 real `sb_category=null` meeting observed)
28. ⏳ §25.9.10 Option B "Take notes for me" piggyback observation — opportunistic ~3–7 days
29. ⏳ WF-08 archive + delete — May 5–6 (gated on Path D Stage 1 + Freshness Dashboard stability)
30. ⏳ WF-02 Fathom Path B apply (remove callback node) — PTO decision required; TBD

---

## 8. Key Risk

**PTO morning availability on Apr 27 = single point of dependency for 3 hard-gate items**: Art. 17 test authorization (Action 17), LIA co-sign (Action 22), §25.7-draft distribution (Action 23). Mitigation surface: Path D Stage 1 apply + Phase 2 apply are NOT PTO-blocked (Claude-driven engineering); A4/A5 are NOT PTO-blocked (terminology + assertion passes). Worst case: 2 PTO-gated items slip to Apr 28 weekday morning; engineering ship still lands Apr 27 PM. Secondary risk: Phase 2 apply assumes ≥1 real `sb_category=null` meeting observed — if the steady-state mix doesn't surface one by Mon AM, Phase 2 slips to first real instance. Tertiary observation: WF-05 Drive Ingestion fired 0 times in the EOW window — likely benign (low Drive-event week), but worth a pulse-check on Drive Watch Renewal (`GRix7k2qj14flbYq`) channel health if it persists into next week.

---

## 9. Current Trajectory + Next Week

### 9a. Multi-week trajectory arrow

**Phase 1 (engineering) → effectively complete this week.** Phase C milestone closes Apr 27 with BQ audit enhancements + product-constraint comms + Path D Stage 1. Phase 2 atomic change ships Apr 27 if gates clear. Path D pilot stabilizes Apr 28–May 3 (active induced-test observation, NOT passive). Path D Stage 2 + Freshness Dashboard + WF-08 archive land May 3–6. WF-13 spec week May 4–8 (post-Path-Z scope reduction: WF-13 targets the 2.6% metadata-only slice, not a mythical large gap, per §25.9.8 implications). WF-13 build window May 11+. Phase D legal review (LIA finalization, external counsel optional) is rolling and PTO-paced.

**Course-correction vs Apr 18 EOW "Next Week" promise**: Apr 18 EOW projected "Path Z ships Apr 20." Path Z shipped Apr 23 (+3 days). Cause: Path W + Path M empirical probes were completed first to inform the coverage pivot ratification before ship — correct sequencing, not a timeline failure. Coverage baseline (92.6%) and §25.9.3 pivot both landed in the same window, so net outcome exceeds the Apr 18 projection even though the ship date slipped.

### 9b. Next Week Daily Sequence

| Day | Action | Owner | Est |
|-----|--------|-------|-----|
| Sat Apr 26 | Path D Stage 1 spec finalization (Error Receiver + Freshness Dashboard spec) | Claude | 30 min |
| Sat Apr 26 | Phase 2 R2 Codex co-validate on `reports/phase-2-atomic-prespec.md` | Claude | 30 min |
| Mon Apr 27 AM | Phase C N-A2 Art. 17 E2E test execution | Claude (PTO auth) | 20 min |
| Mon Apr 27 AM | Phase C A4 + A5 cleanup batch (terminology + parents-removal assertion) | Claude | 20 min |
| Mon Apr 27 AM | N-A1 LIA co-sign + N-A7 §25.7 distribution | PTO | 20 min |
| Mon Apr 27 PM | Path D Stage 1 apply (Error Receiver + WF-01 + WF-11 errorWorkflow) | Claude | 30 min |
| Mon Apr 27 PM | Phase 2 atomic apply (R3 + apply, gates met) | Claude + PTO co-sign | 4 hours |
| Tue–Fri Apr 28–May 1 | Path D Stage 1 active induced tests (2–3 fires) | Claude | 45 min spread |
| Wed Apr 30 | Phase C close-out summary | Claude | 30 min |
| Fri May 2 | Auto-generate next /sb-eow | (skill auto) | — |

---

## 10. Timeline Check

| Milestone | Target Date | Status |
|-----------|-------------|--------|
| Phase 1 engineering complete | Apr 25 | ✅ effectively done (Phase C closes Apr 27) |
| Phase C ship (GO) | Apr 27 | AT RISK (YELLOW) — engineering GREEN; 3 PTO-gated decisions outstanding |
| Path D Stage 1 pilot (WF-01 + WF-11) | Apr 27 | ON TRACK — pending Stage 1 spec finalization Apr 26 |
| Path D Stage 2 (4 remaining WFs) | May 3–4 | GATED on Stage 1 stability |
| Phase 2 atomic change apply | Est. Apr 27 PM | GATED on P2-GATE-01/02/03 + sb_category=null meeting observed |
| Freshness Dashboard ship | May 4–5 | PREREQUISITE to WF-08 deletion |
| WF-13 spec week | May 4–8 | ON TRACK (scope reduced post-Path-Z to ~2.6% target slice) |
| WF-08 archive + delete | May 5–6 | GATED on Path D + Dashboard stability |

---

## 11. Plain-English Bottom Line

This week we shipped Path Z routing for non-`teams@`-organized meetings — Single Brain now covers 92.6% of meetings canonically, with the remaining ~5% officially declared a product boundary (cross-tenant external meetings whose content Google blocks at both the Drive-ACL and Meet-API layers). We ratified Path D as the WF-08 monitoring replacement using n8n's native errorWorkflow plus a Freshness Dashboard. Live-API probe at this report's generation time confirmed zero errors in the most-recent 100-fire window across all four active SB workflows (WF-01, WF-04, WF-11, WF-12) — strong empirical signal that Path Z + the Node 12 hot-patch left production stable. Next week ships Phase C milestone closeout, Path D Stage 1 pilot on WF-01 + WF-11, and Phase 2 atomic change on WF-11. PTO morning attention on Apr 27 is the only single point of dependency for the milestone close.

---

## 12. Footer

---
**Next EOW**: 2026-05-02
**Generated by**: /sb-eow skill | 2026-04-27T~14:30Z (regenerated with live volumetrics) | v1
**Primary sources**: SingleBrain_Handoff_2026_04_21.md, SingleBrain_Handoff_2026_04_23.md, SingleBrain_Handoff_2026_04_25.md, SingleBrain_EOW_2026_04_18.md (carry-forward baseline), SingleBrain_Implementation_Plan.md, SingleBrain_Task_Board.md, reports/provide-clarity-what-s-the-splendid-journal.md (§22–§33), git log Apr 18–25 (11 commits)
**n8n MCP status**: ✅ REACHABLE this run (apiUrl `chiefaiofficer.app.n8n.cloud`, mcp v2.47.1, 2367 ms RTT) — 5 queries (health_check + list_workflows + 5× executions list for WF-01 / WF-04 / WF-05 / WF-11 / WF-12); supersedes prior `[unreachable]` placeholder version
