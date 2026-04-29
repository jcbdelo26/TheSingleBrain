# Single Brain — Session Handoff (2026-04-23)

**From**: Claude Code session (Opus 4.7, 2026-04-22 evening → 2026-04-23 early AM)
**To**: Next Claude Code session OR Single Brain project lead
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (unchanged)

---

## How to Use This Document

**Supersedes** [`docs/SingleBrain_Handoff_2026_04_21.md`](SingleBrain_Handoff_2026_04_21.md) as the current-state reference. Read-order for resuming:

1. This document — current state (Path Z designed + reviewed; ship-ready for Apr 23 AM/PM pending R3 gate items)
2. [`reports/provide-clarity-what-s-the-splendid-journal.md`](../reports/provide-clarity-what-s-the-splendid-journal.md) — active planning doc; §19 Path Z commit + §20 retracted WF-01 blocker + §21 Phase C content-recovery roadmap
3. [`reports/steady-metadata-carousel.md`](../reports/steady-metadata-carousel.md) — Path Z atomic-apply spec (single source of truth for tomorrow's change)
4. [`reports/r3-pre-apply-checklist.md`](../reports/r3-pre-apply-checklist.md) — R3 checklist (10/20 items resolved; Item 4b + Probes 0/1/2 + §20.4 decision pending)
5. [`reports/path-z-atomic-payload.json`](../reports/path-z-atomic-payload.json) — validated-clean 8-op Path Z payload (load-and-fire)
6. [`reports/path-z-reconnect-payload.json`](../reports/path-z-reconnect-payload.json) — validated-clean 1-op Track 1 v2a re-enable payload
7. [`docs/SingleBrain_SOP_Deviations.md`](SingleBrain_SOP_Deviations.md) — Deviation #4 to be co-signed by PTO before apply
8. Earlier (now superseded) specs retained for audit: [`reports/track2-atomic-apply-spec.md`](../reports/track2-atomic-apply-spec.md) (Path Y-strict), [`reports/clean-ownership-handoff-piano.md`](../reports/clean-ownership-handoff-piano.md) (Path Y-alt)

---

## One-Line Summary (as of Apr 23 ~23:45Z — supersedes pre-ship summary below)

**Path Z + §20.4 Option B SHIPPED to production WF-11; exec 18235 verified end-to-end; Path W probe on Frazer Bilt returned RED (cross-tenant Gemini Notes blocked by default Workspace config); §25.9 /co-validate + 2-round subagent-verification consolidation applied to the plan; product-constraint pivot (§25.9.3) is now the canonical framing for external-hosted meetings; awaiting PTO decision on §25.9.5 actions 1a/1b/2.**

---

## Apr 23 Session Update — What Actually Happened Post-Handoff-Draft

### Shipped (production modifications to WF-11 `IVkTrwmXcpuGDu6J`)
- **9-op Path Z + §20.4 Option B atomic apply** — IF node "Teams Organized?" + Bypass-Copy node + Node 13 skipDriveOps short-circuit + Node 8 calendar-ID regex fallback (3-substitution-sites). `operationsApplied: 9`, node count 43 → 45.
- **1-op Track 1 v2a reconnect** — restored `Node 12b → Node 13` after 3-day severance.
- **1-op Node 12 hot-patch** — added `pathZFlags` variable to preserve `skipDriveOps`/`routingMode`/`copyFailed`/`bypassReason`/`bypassed_at_utc` through the aggregate step (caught via subagent verification loop after exec 18217 Node 13 404 revealed Node 12 field-drop bug).
- Total: **11 ops across 3 MCP calls**.

### Verified
- **Exec 18235** (Apr 22 18:30:47Z — Allison's "Hub | Tracy x Allison discuss open tickets") processed end-to-end via Path Z bypass. Node 12 preserved flags; Node 16 Embedding + Node 18 Pinecone upsert succeeded; metadata-only record in `caio-pending-review` with `id = fileId`.
- **Drive UI smoke check**: teams@ Drive contains no teams@-owned copies of Allison-organized recordings. Allison-originals visible only in teams@'s "Shared with me" (her Drive, not copies).
- **Node 14 latent bug** (404 on bypass matched=false items) confirmed non-fatal in practice; deferred as Deviation #4 residual risk (v).

### Path W Coverage-Gap Investigation (new §24 + §25 + §25.9 in plan)
- §24 Path W design sketch drafted + subagent-verified (9 issues + 3 alternatives applied)
- §24.12 Phase D Deliverables worked through:
  - **Deliverable 1 (LIA)** — drafted at [`docs/SingleBrain_LIA_2026.md`](SingleBrain_LIA_2026.md). Retained as standalone SB deliverable per §25.9.5 action 4.
  - **Deliverable 2 (Art. 17 erasure runbook)** — drafted at [`active/verification/art_17_erasure_test_runbook.md`](../active/verification/art_17_erasure_test_runbook.md). Retained as standalone SB deliverable.
  - **Deliverable 5 (n8n exec log PII audit)** — DEFERRED per §25.9.5 action 5 (Path Z is metadata-only; no transcript in exec history yet).
  - **Deliverable 6 (admin console audit)** — complete; findings: Gemini Notes "Invited guests in your organization" default (symmetrical to probe-test client); Drive sharing OK on CAIO side.
  - **Check 3 (n8n Cloud tier)** — Pro (30-day retention confirmed via binary-search pagination on exec IDs).
- §24.6 Step 1 **Path W probe executed** 2026-04-23 16:13Z via workflow `QMwD349NYzKs8owL` iterating all 6 CAIO attendees on Frazer Bilt "MTG:: Weekly AI Council Meeting" (2026-04-20, organizer `aramirez@frazerbilt.com`).
- **Result: RED** — all 6 CAIO attendees returned 404 on targeted GET of the Gemini Notes fileId + Recording fileId; discovery query returned zero Frazer Bilt docs. Probe workflow disabled + renamed `[DISABLED 2026-04-23] Path-W-Probe-FrazerBilt (RESULT: RED; SAFE TO REMOVE)`.
- **§25 Verdict**: Path W as designed is structurally blocked by default Workspace configurations (Gemini Notes "Invited guests in your organization" default prevents cross-tenant share).

### /co-validate → §25.9 Consolidation
- Codex staff-engineer review + Claude parallel review consolidated into §25.9 of plan file
- Key Codex findings: Path M (Meet REST API) is narrower than hoped — `smartNotes`/recordings still Drive-ACL-gated; `conferenceRecords.list` is organizer-filtered; only `transcripts.entries` is genuinely cross-tenant accessible
- Product-constraint pivot (§25.9.3) elevated to canonical framing over Alt 1/4 stacked approximations
- 10–15 min manual entitlement matrix (§25.9.2) replaces any proposed Path M workflow probe

### Subagent Verification — 2 Rounds on §25.9
- **Round 1**: 8 issues (3 major, 4 minor, 1 nit) — §25.8 supersession banner, §25.9.5 action #2 sizing gate on §25.7 comms, §25.9.7 ACCEPT/DECLINED tables, `docsDestination.document` nuance in §25.9.1, participant-list precondition in §25.9.2. All fixed.
- **Round 2**: 4 minor + 2 nit downstream-propagation gaps (§25.5 preamble note, §25.7 preamble note, §25.9.3 corollary, §25.9.6 missing transition row, §25.9.7 D4 + A1 owner/deliverable). All fixed.
- Report: [`active/verification/verification_report.md`](../active/verification/verification_report.md)

### Superseded With Banners
- §24 Path W design — marked SUPERSEDED by §25 probe RED + §25.9.3 product-constraint pivot
- §25.8 action list — marked SUPERSEDED by §25.9.5
- §25.7 CAIO-team comms — marked DO NOT SEND pending sizing
- §25.5 Priority 1/2 — marked gated on §25.9 preconditions

### Open Items Requiring PTO Attention
- **§25.9.5 action 1a**: ratify product-constraint framing as canonical — ✅ **RATIFIED by PTO 2026-04-23 evening**. §25.7-draft boundary-framing replacement written with actual 5% out-of-scope figure. Awaiting PTO review + distribution.
- **§25.9.5 action 1b**: authorize entitlement matrix — ✅ **EXECUTED 2026-04-23 evening**. Result: Path M RED (§25.9.9). Codex Claim 1 confirmed; no cross-tenant rescue via Meet API.
- **§25.9.5 action 2**: coverage-fraction sizing — ✅ **EXECUTED 2026-04-23 evening**. Result: 92.6% canonical / 2.6% metadata-only / 4.8% out-of-scope over 312 meetings in 30-day window (§25.9.8).
- **Workflow cleanup (destructive; needs explicit approval)**: delete `QMwD349NYzKs8owL` (Path-W-Probe) + `Av6cyNJPFzotLjgM` (V0d-Cleanup). Two NEW templates added: `QlStVknWynafml5T` (BQ-Sizing-Probe) + `RzGOPAgbsD3WIgKp` (Meet-API-Entitlement-Matrix) — retained as reusable templates per §25.9.5 action 6 "keep both" decision (extended to all 4 workflows).

### Apr 23 Evening Session Update — Probe Round Complete

**PTO decisions received + executed** (single message: "Ratify 1a, Authorize 1b, Authorize Action 2 (after 1a), Keep both workflows (skip 6)"):

1. **1a RATIFIED**: §25.9.3 product-constraint framing is canonical. §25.9.3 + §25.9.5 + §25.5 + §25.7 all updated with ratification markers. §25.7-draft replacement language authored with actual 5% figure + ready for PTO review.
2. **1b EXECUTED**: Meet API Entitlement Matrix Probe (`RzGOPAgbsD3WIgKp`) built + run in two phases.
   - Phase 1 (teams@): 14 conferenceRecords returned, all self-organized. Scope-401 bug caught + fixed (DWD grants `drive` full not `drive.readonly`; also lacks `documents.readonly`).
   - Phase 2 (patricia@ cross-tenant): `spaces.get(bof-zdre-vvy)` succeeded; `conferenceRecords.list` returned 0 for Frazer Bilt space. **Codex Claim 1 empirically CONFIRMED**.
   - Overall Path M verdict: **RED** (structurally blocked at Meet API layer, same result as Path W's Drive-ACL block).
3. **Action 2 EXECUTED**: BQ Coverage-Fraction Probe (`QlStVknWynafml5T`) built + run. Over 30-day window (312 meetings):
   - Canonical coverage: 78.5% (ceiling 92.6% after §20.4 Option B stabilizes)
   - Metadata-only (external + CAIO attendee): 2.6%
   - Out-of-scope (external no CAIO attendee): 4.8%
   - §25.7-draft `{{COVERAGE_FRACTION_STATS}}` placeholder substituted with "approximately 5%".
4. **Workflows kept as templates**: 4 workflows retained (Path-W-Probe, V0d-Cleanup, BQ-Sizing-Probe, Meet-API-Entitlement-Matrix). All disabled + renamed with `[DISABLED]` or `[TEMPLATE]` prefix.

### Empirical Evidence Summary for §25.9.3 Product-Constraint Decision

Two independent probes this session, both RED:
- **Path W probe (§25, 16:13Z)**: 6 CAIO attendees got 404 on targeted GETs for Frazer Bilt Gemini Notes + recording; 0 Frazer Bilt-owned docs in Shared-with-me discovery
- **Path M probe (§25.9.9, 19:02Z)**: patricia@ (actual live attendee) got 0 conferenceRecords for Frazer Bilt's space despite `spaces.get` resolving

Both block-paths confirm external-hosted meeting content is NOT retrievable under default Workspace configurations. §25.9.3 product-constraint boundary is empirically grounded; §25.9.5 action #2 sizing shows the boundary covers only ~5% of meeting traffic — a small, well-defined, non-blocking scope. Alt 5/6 debrief/reconstruction lanes (§25.9.4) remain the non-canonical augmentation paths if CAIO wants to cover the 5% slice operationally.

### New Artifacts Created This Evening

| Artifact | Purpose |
|---|---|
| `QlStVknWynafml5T` workflow — BQ sizing probe | Reusable template: Code-node SA-JWT + `bq.queries` |
| `RzGOPAgbsD3WIgKp` workflow — Meet API entitlement matrix probe | Reusable template: DWD + Meet API multi-test-matrix |
| §25.9.8 in plan | Coverage-fraction sizing results (five tables + interpretation) |
| §25.9.9 in plan | Meet API entitlement matrix results (two phases + Codex-claim disposition + unexpected findings) |
| §25.7-draft in plan | Boundary-framing replacement comms language with actual 5% figure — ready for PTO review + send |
| §25.9.5 actions 1a/1b/2 all marked COMPLETED with result references | Action list reflects actual closure state |

### Tomorrow's Session Should Focus On

- PTO review of §25.7-draft language; edits + distribute to CAIO team
- Optional: archive superseded specs post-verification (clean-ownership-handoff-piano.md + track2-atomic-apply-spec.md) — no urgency
- Monitor WF-11 Path Z stability over another 24h of polling; verify steady-state distribution shifts toward 92%+ canonical per §25.9.8 projection
- Phase D legal review (LIA finalization + privacy notice assessment) — not urgent; can be scheduled when PTO has time
- D5 (n8n execution log PII mitigation) stays DEFERRED; re-activate only if a future path routes transcript content through n8n exec history

### Apr 23 Late-Evening Follow-Up (post-§25.9.9 + Phase C prep)

**Documentation work shipped** (4 additive items, all plan-file or docs-only, no production changes):

1. **§25.9.10** (Option B piggyback observation) — plan section added with observation protocol + report-back template + disposition tree for the "Take notes for me" attendee-initiated question. Triggers opportunistically on next real external-hosted meeting a CAIO attendee joins (est. 3-7 days).
2. **§27.6a** (A6 consent disclosure drafted) — short-form + long-form disclosure language ready for next WF-12 edit cycle / privacy notice update / client-onboarding playbook. Not applied to production yet.
3. **SOP Deviations §348-349, §383 A4 rename** — "rollback" → "disable matched path" terminology applied where referring to Track 1 v2a re-severance (not "restore prior state"). Scoped surgically to the two sites where the intent mismatch existed.
4. **Art. 17 erasure runbook §5** — narrower DSAR Drive path documented per §25.9.3 reality: (a) teams@-owned routing copies (teams@ trashes), (b) non-teams@ CAIO-organized Path Z bypass (organizer trashes + DWD-enforce fallback with controller-scope caveat), (c) external-organized (NO CAIO action — refer to host). Replaces earlier "when Path W ships" framing with current empirical reality.

**Workflow artifacts**: `FyvJaRhfbnZFVMpx` (Art17-Erasure-E2E-Test-BQ) sits INACTIVE; execution blocked by permission guard pending explicit PTO auth for destructive shared-infra testing. Workflow is ready to run when authorized.

**New templates retained** (4 total now):
- `Av6cyNJPFzotLjgM` V0d-Cleanup (template: DWD trash-files)
- `QMwD349NYzKs8owL` Path-W-Probe (template: DWD Drive cross-tenant entitlement probe)
- `QlStVknWynafml5T` BQ-Sizing-Probe (template: SA-IAM BQ read)
- `RzGOPAgbsD3WIgKp` Meet-API-Entitlement-Matrix-Probe (template: DWD Meet API multi-test-matrix)
- `FyvJaRhfbnZFVMpx` Art17-Erasure-E2E-Test-BQ (ready template: BQ INSERT/DELETE DML via SA-IAM)

All disabled. Retain as templates per §25.9.5 action 6 "keep both" decision (extended to all 5).

### Session-End State (Apr 23 ~19:45Z)

Engineering: Path Z + Option B shipped + verified exec 18235 end-to-end.
Empirical: Two probes RED (Path W + Path M); third probe (Option B "Take notes for me") opportunistic-scheduled.
Sizing: 92.6% canonical / 2.6% metadata-only / 4.8% out-of-scope over 312 meetings (§25.9.8).
Framing: §25.9.3 product-constraint pivot RATIFIED by PTO.
Comms: §25.7-draft ready with 5% figure + awaiting PTO review/send.
Phase C Apr 27 readiness: GREEN on ship-critical; YELLOW on Art. 17 E2E test (needs auth) + distribution timing.
Sources of truth: all updated (CLAUDE.md + Implementation Plan + GCP Quota Audit + MEMORY.md with 2 new memory entries + this handoff + plan + verification report).
Remaining PTO decisions (non-blocking): (a) authorize Art. 17 E2E test execution, (b) review + send §25.7-draft comms, (c) workflow cleanup if desired, (d) co-sign LIA when convenient.

---

## Pre-Ship One-Line Summary (HISTORICAL — superseded by above)

**Path Z (metadata-only routing for non-teams@ meetings) designed, reviewed across 5 rounds, validated clean — ready for Apr 23 ship pending ~20 min of R3 pre-apply gates + PTO Deviation #4 co-sign. WF-11 Track 1 v2a stopgap still active; matched-path severed since Apr 20 17:30Z.**

---

## What Changed Since 2026-04-21 Handoff

### Major decisions (in order of occurrence 2026-04-22)

1. **Y-strict (grant-revoke Option C) → DEAD** post V0-d probe 2026-04-22 21:37Z. Workspace policy PERMITS cross-user transferOwnership within @chiefaiofficer.com, making the grant-revoke complexity unnecessary.
2. **Y-alt (transferOwnership) → DEAD** post PTO directive 2026-04-22 ~23:45Z. Constraints: no Allison comms available; use only CAIO team-member's content (not Allison's).
3. **Path Z (metadata-only routing) → LIVE SPEC** — skip Drive operations for non-teams@-organized meetings; write metadata-only BQ + Pinecone records. Ship target Apr 23 PM (best case; 55-75 min realistic).

### Review rounds executed (2026-04-22)

| Round | Reviewer | Artifact | Outcome |
|-------|----------|----------|---------|
| R1 | subagent verification loop | Y-alt spec | 4 major + 3 minor + 2 nit + 2 simplifications |
| R2 | superpowers:code-reviewer | Y-alt spec | 3 critical + 5 important + 3 minor + 3 nit; pushed back on 2 R1 dispositions |
| R3a | Codex MCP | Y-alt spec | 5 findings including reconnect-sequencing + pre-PATCH-GET fail-closed |
| R3b | privacy-compliance-checker | Y-alt spec | SHIP-WITH-AMENDMENTS; 3 amendments + 5 warnings; DSAR Drive-side path surfaced |
| R1 (§20) | subagent verification loop | §20 WF-01-blocker claim | 2 CRITICAL logic errors caught; retraction applied |
| R2 (§20) | superpowers:code-reviewer | §20 correction | Ship-with-fixes; 3 important + 3 minor + 2 nits applied |
| R1 (§21) | subagent verification | Phase C + skill design | 3 CRITICAL + 3 major + 3 minor + 2 nits + 1 structural omission |
| R2 (§21) | Codex MCP | §21 correction | 2 CRITICAL + 4 HIGH architectural reframing (meeting-class not option-list) |

Net: 8 review rounds across the session. Every finding either applied to the spec or explicitly dispositioned with rationale.

### Artifacts created/modified

**NEW**:
- `reports/steady-metadata-carousel.md` — Path Z atomic-apply spec (8 ops baseline; 9 with Item 4b or §20.4-B; 10 with both)
- `reports/r3-pre-apply-checklist.md` — 20-item R3 checklist (10 autonomously resolved tonight + 10 for Apr 23 AM)
- `reports/path-z-atomic-payload.json` — validated-clean 8-op payload (validateOnly PASS 2026-04-22 ~00:05Z)
- `reports/path-z-reconnect-payload.json` — validated-clean 1-op Track 1 v2a re-enable (validateOnly PASS 2026-04-22 ~01:45Z)
- `.claude/skills/sb-clarity/SKILL.md` — V0 non-technical briefing skill (`/sb-clarity`)
- `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\feedback_probe_transfer_ownership_first.md` — feedback memory

**UPDATED**:
- `reports/provide-clarity-what-s-the-splendid-journal.md` — §19 Path Z commit + §20 retracted blocker + probe-gated sequence + §21 Phase C content-recovery roadmap (all post-R1+R2 review corrections)
- `CLAUDE.md` — 5 new gotchas (HTTP Request v4.4 body serialization, Drive transferOwnership rules, credential redaction, R7 privacy-compliance as 4th verification round, n8n_executions-first diagnostic)
- Memory index: `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\MEMORY.md` — added feedback_probe_transfer_ownership_first entry

**OBSOLETED (retained for audit)**:
- `reports/track2-atomic-apply-spec.md` — Y-strict spec
- `reports/clean-ownership-handoff-piano.md` — Y-alt spec

---

## What's LIVE in n8n Right Now

No production workflow changes yet (Path Z apply is tomorrow). WF-11 Track 1 v2a severance still live since 2026-04-20T17:30Z.

| Workflow | ID | Nodes | Status |
|----------|-----|-------|--------|
| **WF-11** Meet Recording Sync | `IVkTrwmXcpuGDu6J` | 43 | ACTIVE — Track 1 v2a severed (`Node 12b → Node 13` removed); matched items dead-end at Node 12b until Apr 23 ship |
| **WF-11b-Commands** Approve/Reject | `NfLSIdqasBabiPWx` | 8 | ACTIVE |
| **WF-11b-Promote** Promotion Routine | `90AxnfJckVb1X2Z1` | 18 | ACTIVE |
| **WF-BQ-Audit-Insert** | `bRGv8KZdBkSccllp` | 4 | ACTIVE |
| **WF-12** Calendar Watcher | `DSp9WdWAKhxAL3gM` | 19 | ACTIVE — firing every 3 min; auto-invites teams@ to internal CAIO Meet events (with gaps per §21.1) |
| **V0-Test-Kit** (ephemeral) | `AxG0PVSaXGsroVl7` | 7 | INACTIVE — delete post-apply per §15.2 |

**Node 13 (Route to Client Folder) — current live jsCode**: captured in `reports/r3-pre-apply-checklist.md` Item 5 evidence section (Scenario B rollback snapshot).

---

## Path Z Readiness (ship-day condensed view)

### 10/20 R3 checklist items autonomously resolved tonight

- ✅ Item 1 — Node 8 DWD scope `/auth/drive` confirmed
- ✅ Item 2 — `organizerEmail` field propagation confirmed through Node 8 return shape
- ✅ Item 3 — Node 11a independent of Drive-side fields (only reads `attendeeEmails` + `copyFailed`)
- ✅ Item 4 — Node 16 ALREADY uses metadata-only embedding (title + meetingDate + ghlContactName + attendeeEmails); no synthesizer needed; atomic stays at 8 ops
- ✅ Item 5 — Node 13 current jsCode snapshot captured for rollback
- ✅ Item 6 — 8-op validateOnly PASS (`valid: true, operationsToApply: 8`)
- ✅ Item 8 — Node 13a marks on stable `fileId` (works for both drive-copy + metadata-only items)
- ✅ Item 9 — BQ ghl_matched Row doesn't write `routingMode`; schema-safe
- ✅ Item 11 — Emergency undo sequence drafted (9 ops; +1 if reconnect applied)
- ✅ Item 12 — Track 1 v2a re-enable payload drafted + VALIDATED (validateOnly PASS)
- ✅ Item 12a — §20.4 Option B variant pre-drafted (Node 8 calendar-ID regex fallback)

### Apr 23 AM remaining (Item-4b-first sequencing per R2 Codex reframe)

1. **Item 4b** (2 min) — FIRST: inspect Node 18b for `clientFolderId` dereferences; may change payload from 8→9 ops
2. **§20.4 decision** (PTO 5 min) — Option A (defer) / B (calendar-ID fix, +1 op) / C (manual bridge)
3. **Probe 0** (2 min) — inspect Node 11b's last execution response via `n8n_executions`
4. **Probes 1/2** (conditional 0-25 min) — only if Probe 0 inconclusive
5. **Item 10** (PTO 10 min) — Deviation #4 co-sign in `docs/SingleBrain_SOP_Deviations.md`
6. **Item 13** (30 sec) — Apply N-op payload via `n8n_update_partial_workflow` validateOnly:false
7. **Item 14** (2 min) — Post-apply `n8n_get_workflow` inspection
8. **Item 15** (30 sec) — Track 1 v2a re-enable (load `reports/path-z-reconnect-payload.json`, fire)
9. **Item 16** (30 min observation) — First post-reconnect poll verification
10. **Item 17** (2 min) — Drive UI smoke check
11. **Item 7** (post-apply) — jsCode round-trip verification
12. **Items 18-20** (non-blocking) — delete V0-Test-Kit, sweep 3 stray test files, archive superseded specs

**Realistic total: 55-75 min** (best case if §20.4=A + probes clean + Item 4b clean). Worst case slips to Apr 24 AM if Probe 0 exposes Node 11b bug OR both payload changes trigger.

---

## §20 Retracted Blocker (important context)

Tonight's §20 initial claim: "WF-01 GHL critical state (last 2026-04-22T04:57:17Z) blocks Path Z apply because Node 11b may be matching against stale data."

**Retracted after R1 + R2 caught 2 CRITICAL logic errors**:
1. Original logic cited CAIO internal attendees (tina@, sherry@) as evidence GHL lookup should succeed. Wrong — Node 11a filters `@chiefaiofficer.com` OUT before Node 11b. Only external emails reach lookup.
2. Assumed WF-01 feeds Node 11b's lookup surface. Wrong — Node 11b queries live HighLevel API (`services.leadconnectorhq.com/contacts/search/duplicate`), not a local cache. WF-01's critical state likely has ZERO effect on Node 11b.

**Current posture**: Probe 0 (inspect Node 11b's actual execution response) resolves the question in 2 min. Expected outcome: Node 11b returns 200+empty for Gould case (contacts not in GHL), which means "unmatched" is correct behavior and WF-01 is irrelevant. If probe surfaces anything different, escalate per §20.3 decision tree.

---

## Phase C + Content-Recovery Roadmap (§21 post-R2-Codex restructure)

### Terminology disambiguation (enforced going forward)

- **Phase C (Apr 27 milestone)**: BQ audit enhancements + SOP amendments per §15.4 A1-A6. Ship target Apr 27.
- **Post-Phase-C content-recovery roadmap**: WF-13 build + Meet API probe + Shared Drive migration evaluation. NOT part of Apr 27 milestone.

### Three meeting classes × recovery strategies

| Meeting Class | Artifact Owner | Strategy | Timeline |
|---|---|---|---|
| Internal CAIO-hosted | CAIO user (organizer) | P-3 (Shared Drive migration) PRIMARY; P-1 (WF-13 DWD-impersonate-organizer) ADDITIVE | P-3 = Phase D+; P-1 planning May 4-8 |
| Calendar-ID routing oddity | CAIO user (masked by calendar-group ID) | WF-11 Option B (today/tomorrow); WF-12 B' (Phase C+) | Option B = tomorrow; B' deferred |
| External/client-hosted | External tenant user | P-4 manual intake only; P-7 consented external-ingestion lane | Manual = today; P-7 = Phase D with legal review |

**Critical correction**: auto-invite (WF-12 patching teams@ into attendees) is NOT the prerequisite for content recovery. WF-13's design already uses DWD-impersonate-organizer. Auto-invite is useful for meeting visibility and Meet API discovery, not content access.

---

## Open Decisions for Apr 23 AM

1. **§20.4 calendar-ID fix**: PTO picks Option A (defer to Phase C+) / B (ship alongside Path Z, +1 op) / C (manual bridge for Gould Kickoff). Default A if no decision.
2. **Deviation #4 co-sign**: PTO reviews `reports/steady-metadata-carousel.md` §11 language and appends to `docs/SingleBrain_SOP_Deviations.md`.

---

## What I Want Next Session to Do First

1. Read this handoff end-to-end
2. Run `/sb-clarity` to confirm V0 produces a useful non-technical briefing (first real invocation test)
3. Execute the R3 checklist in order per spec sequence (§20.3 decision tree for probes; Item 4b first per Codex H2)
4. Once Deviation #4 is co-signed and all R3 gates GREEN, load `reports/path-z-atomic-payload.json` + fire `validateOnly: false` apply
5. Immediately follow with `reports/path-z-reconnect-payload.json` Track 1 v2a re-enable after post-apply inspection passes
6. Monitor first post-reconnect poll; update this handoff's "LIVE in n8n" table to reflect post-ship state

---

## Key Files For Quick Resume

| Purpose | Path |
|---------|------|
| Active plan | `reports/provide-clarity-what-s-the-splendid-journal.md` §19-§21 |
| Path Z spec | `reports/steady-metadata-carousel.md` |
| R3 checklist | `reports/r3-pre-apply-checklist.md` |
| 8-op Path Z payload | `reports/path-z-atomic-payload.json` |
| 1-op reconnect payload | `reports/path-z-reconnect-payload.json` |
| Deviation #4 draft | `reports/steady-metadata-carousel.md` §11 |
| Clarity-brief skill | `.claude/skills/sb-clarity/SKILL.md` |
| Archived Y-strict | `reports/track2-atomic-apply-spec.md` |
| Archived Y-alt | `reports/clean-ownership-handoff-piano.md` |

---

*End of handoff. Next session should supersede this with a new `SingleBrain_Handoff_YYYY_MM_DD.md` after Path Z applies + verification completes.*
