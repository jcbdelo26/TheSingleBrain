# Single Brain — SOP Deviations Register

**Purpose**: Formal audit record of deliberate deviations from the Single Brain operational SOP. Each entry documents (a) the SOP section being deviated from, (b) the prior recommendation and its rationale, (c) the override decision + who authorized it, (d) compensating controls that mitigate the residual risk.

**Why this file exists**: "We knew, we decided, here's why" is GDPR-/SOX-defensible. "We just did it" is not. This register is the bridge between the SOP text and operational reality when business needs require a trade-off.

---

## Deviation #1 — Node 18b `#ops-alerts` posting (2026-04-16)

### SOP section being deviated from

Single Brain SOP §4.5 (PM-only promotion, no pre-approval broadcast). The intent: metadata about ingested-but-unreviewed meetings stays quarantined until a PM has explicitly approved the record's promotion to `caio-engagements`.

### Prior recommendation

During the 2026-04-15 session reviewing channel options for PM review notifications, the analysis flagged posting to the organization-wide `#ops-alerts` Slack channel as **Not recommended**. Reasoning:

- `Node 18b - Slack PM Review` posts attendee emails, meeting title, sensitivity tier, and owning department on EVERY ingested recording.
- `#ops-alerts` channel membership includes ops team, engineering, and other non-PM staff.
- This means unreviewed meeting metadata — including potentially sensitive client names, exec-level topics, or confidential internal subjects — is visible to all channel members BEFORE a PM decides whether the record should be visible at all.
- Alternative recommended option: a narrow private channel (e.g., `#recording-review-queue`) with only 2-3 named PM reviewers as members. Gets operational benefit (no single-PM SPOF) while preserving pre-approval confidentiality.

### Current state (live in production)

`Node 18b - Slack PM Review` in WF-11 (`IVkTrwmXcpuGDu6J`) posts to `#ops-alerts`. Exact payload (line references from production workflow as of 2026-04-16):

```
channel: '#ops-alerts'
blocks: [
  mrkdwn section: meeting title, meeting date, up-to-5 attendee emails,
                  sensitivity tier, owning department, namespace indicator
  actions: Promote / Reject buttons (action_ids 'promote' / 'reject')
]
```

### Override decision

**Who**: User (joshdelos@chiefaiofficer.com) — confirmed via explicit AskUserQuestion selection on 2026-04-16 after being shown the privacy trade-off analysis.

**When**: 2026-04-16.

**Rationale (user's reasoning)**: override prior recommendation. Operational simplicity (channel-based vs DM-based review coverage) outweighs the pre-approval metadata exposure for current org maturity level.

### Compensating controls

Residual risk: unreviewed meeting metadata visible to a broader audience than SOP §4.5 originally targeted. Compensating controls in place that reduce the real-world impact:

1. **PM still gates Pinecone namespace move.** The Slack post is *notification only*; it cannot skip PM approval. Records remain in `caio-pending-review` until a PM clicks Promote (via WF-11b-Commands → WF-11b-Promote, interactive message signature-verified via Slack signing secret per F1 security review). Ops/eng viewers of `#ops-alerts` cannot approve records, only see that they're pending.

2. **Slack signature verification (WF-11b-Commands F1)** prevents forged approval webhooks. Only actual Slack-delivered button clicks from authenticated users trigger the promote/reject flow.

3. **Channel membership is auditable.** Slack retains channel membership history. Any expansion of `#ops-alerts` membership should trigger a re-review of this deviation's acceptability.

4. **BQ `conference_ledger` audit trail** (once Items 6+7+6b land per plan `indexed-spinning-steele`) preserves who-saw-what over time, even if Slack messages expire.

5. **Meeting-title sanitization**: Slack `mrkdwn` injection was addressed in security review F9 — titles are HTML-escaped before posting, preventing formatting-based information smuggling.

### Reversal path

If this deviation is later deemed unacceptable, the fix is a single n8n node parameter change:
- Edit `Node 18b - Slack PM Review` parameters → `jsonBody`: change `channel: '#ops-alerts'` to `channel: '#recording-review-queue'` (or equivalent narrow channel ID).
- No code changes elsewhere; Slack button webhook still hits WF-11b-Commands the same way.
- Zero downtime; affects only the next ingested recording's notification target.

### Review cadence

This deviation should be re-examined when:
- A real (non-synthetic) meeting with restricted/executive-sensitivity content is flagged as inappropriately visible.
- `#ops-alerts` membership changes (new adds, especially external contractors).
- GDPR/compliance review cycle reaches Single Brain (quarterly or per engagement).
- The team grows past ~10 people where "everyone knows what's going on" stops being organic.

---

## Deviation #0 — Template for future entries

### SOP section being deviated from
{Reference to the specific SOP section or rule}

### Prior recommendation
{What the SOP/design said to do}

### Current state
{What's actually live, with concrete references}

### Override decision
**Who**: {Authorizer's name/email}
**When**: {Date}
**Rationale**: {Reason}

### Compensating controls
{Concrete controls that reduce the residual risk}

### Reversal path
{How to undo if needed}

### Review cadence
{When to re-examine}

---

*Register v1.0 — 2026-04-16. Added on 2026-04-16 as part of plan `indexed-spinning-steele` v1.5.2 execution. Maintained by the Single Brain project leads.*

---

## Deviation #2 — Phase B Freeze Waiver for Alert-Dedup Hotfix (2026-04-21)

### SOP section being deviated from

Plan file `reports/provide-clarity-what-s-the-splendid-journal.md` § 5 (Monitoring Playbook) and § 14.7 (Phase C.5 positioning):

> **No code changes** during Phase B unless a Red alert demands an emergency fix. Pre-launch freeze principle is active.

Phase C.5 (Node 8b enrichment) was explicitly scheduled to ship "week of April 27" alongside Phase C, per the plan's atomic-change discipline. The Phase B observation window runs April 20 → April 24 EOD.

### Prior recommendation

Defer any Node 8b / Node 8c modifications until after April 24 sign-off. Keep the freeze intact.

### Trigger for override

`#single-brain-ops-alerts` Slack channel received the **same** external-org skip notification **4+ times in one morning** (01:00, 01:30, 02:00, 02:30 UTC — 4 polls, 4 identical alerts) for the Frazer Bilt "Weekly AI Council Meeting 2026-04-20". Root cause: WF-11 has no idempotency guard on Node 8c's Slack alert; each 30-minute poll re-discovers the persistent recurring calendar event and re-fires the alert.

The FirstData Validation Runbook's Triage Recipes R1-R4 do not cover this failure mode (cosmetic alert fatigue from correct behavior). Sign-off Question 8 ("zero unexpected alerts in #single-brain-ops-alerts") would return NO under current conditions, degrading the signal-to-noise ratio of the very channel the PTO relies on for real incidents.

### Override decision + who authorized

Josh (PTO) explicitly waived the Phase B freeze for this specific hotfix after receiving:
- 4 independent review layers (my initial brainstorm → internal critical review → Codex staff-engineer review → single-brain-plan-reviewer agent)
- single-brain-plan-reviewer verdict: CONDITIONAL-APPROVE with 3 conditions (freeze waiver, `meetingDate` format verification, `onError: continueErrorOutput` addition)
- Conditions 2 + 3 cleared before apply (`meetingDate` confirmed `YYYY-MM-DD`; `onError` added to spec)

**Authorization**: Josh responded "Proceed with Option A" on 2026-04-21 after being presented with three options (A: waive + apply; B: defer to Apr 27; C: mute channel manually).

### Compensating controls

1. **Pure-additive change**: 1 new Code node, 1 edge removed, 2 edges added. No existing node's configuration edited.
2. **Reversible in <5 min** via `n8n_update_partial_workflow` rollback (remove new node, restore direct 8b→8c edge).
3. **Fail-open safety**: `onError: continueErrorOutput` on the dedup Code node with error output routed to Node 8c. Any code-level failure (corrupted staticData, unexpected input) results in the alert firing anyway — never silent failure.
4. **BQ audit path untouched**: Node 8b[main 0] → BQ: Build exempt Row → BQ: Insert exempt remains intact. Audit completeness preserved; only Slack alert suppressed on dedup hits.
5. **Uses existing staticData pattern**: `$getWorkflowStaticData('global').externalOrgAlertsSeen` is a parallel namespace to `processedFiles` (already used by Nodes 6/13a/14a for Drive-fileId dedup per handoff line 206).
6. **TTL trim**: 60-day cutoff on staticData entries prevents unbounded growth, matching the 1000-cap pattern used in Nodes 13a/14a.
7. **Phase B sign-off will include** this deviation as evidence in Q8 answer ("yes, zero unexpected alerts" — dedup works).

### Residual risk

- **Low**: if the staticData pattern has an unknown interaction with n8n's runtime, worst case is duplicate alerts resume (status quo).
- **Plan file labeling**: this was originally labeled "Phase C.5a" in session history, but is technically separate from the plan's § 14.12.4 Phase C.5 definition (enriched exempt rows). Plan will be updated post-apply to track this as "Phase C.5a — Alert Dedup Hotfix" distinct from C.5b.

### Verification

Post-apply verification step: on next WF-11 30-minute poll after apply, confirm Frazer Bilt meeting processes (BQ exempt row still written) without firing a new Slack alert in `#single-brain-ops-alerts`.

---

## Deviation #3 — Track 1 v2a: Remove Node 12b → Node 13 Edge (2026-04-21)

### SOP section being deviated from

Plan file `reports/provide-clarity-what-s-the-splendid-journal.md` § 5:

> **No code changes** during Phase B unless a Red alert demands an emergency fix. Pre-launch freeze principle is active.

Phase B observation window (April 20–24) is still active. Deviation #2 was granted for Phase C.5a Alert Dedup Hotfix on 2026-04-20. This is a second same-day-class waiver within the Phase B window.

### Prior recommendation

Keep WF-11's matched-meeting topology intact during Phase B to maximize real-data evidence collection.

### Trigger for override

Active incident (R1 RED condition per runbook): WF-11 has been in `status: error` for 20+ consecutive 30-min polls since 2026-04-20T17:30:54Z due to Node 13 HTTP 403 on matched-client meeting (conference `oks-krvo-fdx`).

Secondary symptom: n8n's `$getWorkflowStaticData('global')` is only persisted on workflow SUCCESS. Every failed poll discards Dedup's `externalOrgAlertsSeen` mutation AND Node 13a's `processedFiles` mutation. Result: (a) 6+ duplicate Frazer Bilt Slack alerts (Phase C.5a Dedup appears non-functional under this failure mode), (b) 20+ orphan file copies in teams@ Drive root (Node 10 re-runs each poll because processedFiles never persists). Both symptoms share one root cause.

### Override decision + who authorized

Josh (PTO) explicitly authorized Track 1 v2a on 2026-04-21 after receiving:
- 4 review layers of diagnosis (own review → subagent-verification → Codex (now unavailable) → plan-reviewer-style self-review)
- Section 16 of the plan file: full audit of alert-bleed root cause + long-term Drive governance
- Self-review flagging that original Track 1 (disable Node 10+13) had unverified semantics for "dead-end disabled node" execution state

**Authorization**: Josh responded "Execute first V2a proceed to manual staticData edit if V2a fails" on 2026-04-21.

### Action taken

Single `n8n_update_partial_workflow` operation:
- `removeConnection` from `Node 12b - Matched?` [main output 0] to `Node 13 - Route to Client Folder` [main input 0]

Pre-apply: `validateOnly: true` dry-run returned `valid: true, operationsToApply: 1`. Post-apply: `saved: true, operationsApplied: 1, active: true, nodeCount: 43` (unchanged count — no node added or removed, only an edge removed).

### Expected behavior post-apply

- **Matched meetings**: Node 12b TRUE branch now dead-ends — items terminate with no downstream. Node 14 still handles the FALSE (unmatched) branch. No items flow to Node 13.
- **Execution status**: WF-11 executions should return to SUCCESS. Matched items processed as far as Node 12b then stop.
- **Dedup cache preservation**: with WF-11 succeeding end-to-end, `$getWorkflowStaticData('global').externalOrgAlertsSeen` (Phase C.5a Dedup) now persists across polls. Frazer Bilt's first post-apply poll fires one alert + marks seen; subsequent polls suppress.
- **ProcessedFiles preservation**: Node 13a is no longer reachable (upstream Node 13 was its only path). Matched files WILL continue to re-emit from Node 6 on each poll — but will now terminate at Node 12b's dead-end instead of duplicating copies. Node 10 still fires each poll → continued orphan file creation for matched paths.

### Compensating controls

1. **Strictly additive to the freeze**: one connection removed, no code edits, no node adds, no parameter changes.
2. **Rollback is single MCP call**: `addConnection` from Node 12b → Node 13 restores the matched path in <1 min.
3. **No PII touched**: connection edit doesn't flow any data; removing the edge doesn't expose or delete data.
4. **BQ audit trail still intact**: `drive_copied` rows still write each poll (Node 10a fans to BQ: Build drive_copied Row). `ghl_matched` and `embedded` rows WILL NOT write for matched meetings (downstream of removed edge). Document this in Phase B Q2/Q3/Q4 sign-off context.
5. **Matched-meeting processing PAUSED until Track 2 (diagnostic) completes**: any matched-client recording during this window will accumulate in teams@ Drive root without classification. Track 4 (Drive cleanup) must address this backlog.

### Residual risk

- **Matched-client recordings continue to copy to teams@ Drive root during each poll** (Node 10 still fires). The connection edit stops Node 13's failure + downstream bleed but not the upstream file duplication. Track 4 must quantify + clean up.
- **Phase B Q2/Q3/Q4 sign-off answers for matched path are BLOCKED** until Track 2 diagnostic completes + Node 13 is re-enabled with a real fix (Track 3 or fix + rollback of this edit).
- **Frazer Bilt dedup verification is now POSSIBLE** since WF-11 executions should succeed — this is the verification opportunity plan § 14.15 was awaiting.

### Verification

Post-apply verification step: wait for next WF-11 30-min poll, confirm (a) `status: success`, (b) Frazer Bilt does not re-trigger a Slack alert on the second post-apply poll (first poll fires one alert + persists Dedup mark; second poll suppresses).

### Post-Apply Verification Results (2026-04-21T09:30:19Z)

**Status**: PARTIAL PASS — primary fix confirmed; Frazer Bilt dedup verification deferred to next external-org appearance.

**Apply metadata**:
- Workflow `updatedAt`: `2026-04-21T09:02:27.398Z`
- `versionId == activeVersionId == 160c53f9-d299-48ce-bc3b-aa9c785e3a57` (top-level + `activeVersion` match — no draft/promote gap)
- `connections["Node 12b - Matched?"].main[0] = []` confirmed in both top-level and `activeVersion`

**First post-apply scheduler tick (exec 17050)**:
- `startedAt: 2026-04-21T09:30:19.091Z` — right on the 30-min cadence
- `status: success`, `finished: true`, `duration: 6519ms`
- **First successful WF-11 execution since 2026-04-20T17:30Z** (~16 hours of continuous failures resolved)
- Executed nodes: 23 of 43 (the expected happy-path subset)
- **`Node 13 - Route to Client Folder` is NOT in the executed-nodes list** — confirming the severed edge terminated the matched-branch cleanly
- `Node 12b - Matched?` executed with 1 item on the TRUE branch; `main[0]` has no outgoing edge, so execution dead-ended there as designed
- `Node 10 - Copy to Teams Drive` ran (1 item) — the Gould matched-client recording was copied again, adding one more to the orphan backlog that Track 4 must clean
- GHL matching pipeline ran successfully (Node 11a/11b/11c, 7 attendees → matched contact)
- **BQ audit rows written**: `drive_copied` (insertId success), `recording_fetched` (insertId success), `discovered` (insertId success) — full audit trail persisted

**StaticData persistence restored**: because the execution completed in `status: success`, n8n committed the entire `$getWorkflowStaticData('global')` delta for the first time since 17:30Z yesterday. This means Phase C.5a's `externalOrgAlertsSeen` map and Node 13a's `processedFiles` dedup can now grow monotonically across future polls.

**Frazer Bilt dedup verification — deferred**:
Exec 17050's preview shows NO external-org-path nodes ran (no `Dedup External-Org Alert`, no `Node 8c - Slack External Org Alert`, no `BQ: Build exempt Row`). This means no external-org meeting was in this poll's window. The dedup-suppression test needs the next poll where Frazer Bilt (or any external-org meeting) reappears. The first such poll will fire ONE alert + persist a dedup mark; subsequent polls for the same `${conferenceId}:${meetingDate}` should suppress. This is now genuinely testable.

**Track 4 impact (Drive orphan backlog)**:
- Previous estimate (~20 orphans) holds and now +1 from exec 17050's Node 10 copy
- Growth rate: one additional orphan per poll where the Gould matched meeting is still in Node 4's window
- Track 4 cleanup is unblocked but Track 2 (diagnose + fix Node 13's 403) remains the prerequisite to re-enabling matched routing

**What this does NOT close**:
- Phase B Q2/Q3/Q4 sign-off answers for the matched path still BLOCKED until Track 2 + proper Node 13 fix lands
- Orphan cleanup (Track 4) still pending
- BQ-backed dedup (Track 3 / Phase C.5c) still deferred to week of 2026-04-27 per existing schedule

**Final status of Deviation #3**: **the connection removal achieved its stated goal** (stop failing executions → restore staticData persistence → unblock dedup verification). Rollback is still a single `addConnection` MCP call and should be executed as part of Track 2's proper Node 13 fix.

### Second Post-Apply Verification Cycle (2026-04-21T10:00:19Z — exec 17072)

**Status**: Track 1 v2a stable across consecutive polls; Frazer Bilt dedup verification still deferred; new residual-damage observations surfaced.

**Exec 17072 summary**:
- `status: success`, `duration: 4534ms` (2 seconds faster than 17050; same 23-node path)
- Node 13 still absent from executed-nodes list (edge severance stable)
- Node 10 fired AGAIN → Gould recording copied one more time → orphan count +1
- BQ rows written identically: `drive_copied`, `recording_fetched`, `discovered`
- NO external-org-path nodes ran (Node 8b fell to main[1], not main[0])

**New residual damage observations**:

1. **ProcessedFiles dedup cannot self-heal while Node 13 remains severed.** Root cause: Node 13a (the Code node that mutates `staticData.processedFiles`) is downstream of Node 13. Because Node 13 is unreachable via the severed edge, Node 13a never runs, and the fileId for the Gould meeting is never marked as seen. Each poll Node 6 reads `processedFiles.has(fileId) === false` and re-emits. Every poll thereafter re-copies the same file (Node 10) and re-writes 3 BQ audit rows. This is design-consistent with Deviation #3's original "Residual risk" entry but the magnitude is larger than originally stated — ~3 BQ rows per poll × 48 polls/day × 2.5 days to sign-off = **~360 duplicate BQ audit rows for a single Gould conference** by April 24.

2. **BQ Q1 coverage metrics for the matched path will be artificially inflated** by the repeating-write pattern. Any count of "matched meetings processed" via `SELECT COUNT(DISTINCT conference_id) ... WHERE processing_status = 'drive_copied'` will be unaffected (same conference_id), but `SELECT COUNT(*) ... WHERE processing_status = 'drive_copied'` will show ~360 rows for one meeting. Sign-off queries must use DISTINCT-aware patterns.

3. **Frazer Bilt dedup empirical verification is architecturally unreachable before April 24 sign-off.** Frazer Bilt was the "Weekly AI Council Meeting" — weekly recurrence → next natural appearance is 2026-04-27, three days AFTER the deadline. No other external-org meeting has been observed in the calendar this week based on 5+ successful WF-11 polls. Dedup-verification options available:
   - (a) **Synthetic Test Workflow**: use n8n UI's "Test Workflow" on exec 17050's input, manually route an item with an external-org `organizerEmail` through Node 8b TRUE branch → Dedup node. Verify first call marks + returns input; second call returns empty array. Zero prod impact. Recommended if empirical verification is required for Q8.
   - (b) **Extend sign-off to 2026-04-27**: allows natural Frazer Bilt recurrence to verify. Delays Phase C scope decision by 3 days.
   - (c) **Mark Q8 as "design-verified; empirical deferred"**: accept that dedup code + topology were reviewed by 4 layers pre-apply, and close Q8 on the strength of that review. Empirical verification attaches to a post-sign-off amendment.

**Recommended action**: option (a) — run synthetic test via n8n UI Test Workflow on the Dedup node. This gives empirical verification without waiting for a real external-org meeting and without prod writes.

**Track 2 urgency UPGRADED**: BQ pollution rate (~360 rows/conference by April 24) + orphan growth rate (~1 file/poll) mean every hour Node 13 stays severed compounds the cleanup burden. Track 2 diagnostic was "high priority" per plan § 16.5; it is now **critical for today** if the matched path can reasonably be re-enabled before sign-off.

**Updated status of Deviation #3**: stable, achieving stated goal, but the residual damage surface is widening faster than originally estimated. The connection removal remains correct for the stop-the-bleed objective; the ADDITIONAL work to address is Track 2 (diagnose Node 13 403) + Track 4 (clean up orphans + redundant BQ rows before sign-off queries run).

### Q8 Empirical Verification — COMPLETED via Production Execution History (2026-04-21 ~12:20Z)

**Approach**: instead of running a synthetic test (option a from above), discovered that production execution history from 2026-04-20 already contains the empirical evidence for both Dedup branches. Three execs between 20:30Z and 23:30Z yesterday exercised the external-org path against real Frazer Bilt data.

**Test B — First-Fire Branch verification (exec 16658, 2026-04-20T20:30:23Z, overall status=error)**:
- `Node 8b - Skip External Org?` output 2 items (1 external-org Frazer Bilt + 1 internal Gould)
- `Dedup External-Org Alert` output **1 item pass-through** — new key `bof-zdre-vvy:2026-04-20` was not in `staticData.externalOrgAlertsSeen`; Dedup marked it and passed the input through
- `Node 8c - Slack External Org Alert` output **1 item with `ok: true`, `channel`, `ts`, `message.text`** — Slack alert was delivered to `#single-brain-ops-alerts` as expected
- Parallel `BQ: Build exempt Row` + `BQ: Insert exempt (EW)` fired — audit row persisted
- Overall exec errored later at Node 13 (Gould 403) but the Dedup+Slack branch had already completed before the error

**Test A — Suppress Branch verification (execs 16709 + 16762, 2026-04-20T22:00Z + 23:30Z, both status=success)**:
- Both execs had `Node 8b - Skip External Org?` output 1 item each (external-org Frazer Bilt in window)
- `Dedup External-Org Alert` output **0 items** (empty array) in BOTH execs — key already in `externalOrgAlertsSeen` from 20:30Z mark, Dedup returned `[]`
- `Node 8c - Slack External Org Alert` was **NOT in the executed-nodes list** — no Slack alert fired
- Parallel `BQ: Build exempt Row` + `BQ: Insert exempt (EW)` fired in both — audit trail preserved as designed

**Critical ancillary discovery — n8n staticData persistence semantics**: the 20:30:25.629Z mark was written by an exec (16658) that OVERALL errored at a later stage (Node 13 403). The mark nonetheless persisted to staticData (visible at 12:20Z today, ~16 hours later). This contradicts the n8n docs' claim "save on success only" — empirical behavior suggests staticData writes commit incrementally per-node-execution rather than at exec-end. This has implications for ProcessedFiles dedup recovery planning (Track 3 design) and should be documented in `tips/n8n-runtime-dataflow.md` as pattern #6.

**Q8 Sign-off status**: **FULL YES — verified empirically on real production Frazer Bilt data, both branches**.

**Evidence chain for April 24 sign-off compile**:
| Exec ID | Time (UTC) | Branch tested | Dedup output | Node 8c output | Slack alert |
|---------|------------|---------------|--------------|----------------|-------------|
| 16658 | 2026-04-20T20:30:23Z | First-fire | 1 item pass-through | 1 item `ok:true` | Delivered |
| 16709 | 2026-04-20T22:00:23Z | Suppress | 0 items | NOT executed | None |
| 16762 | 2026-04-20T23:30:23Z | Suppress | 0 items | NOT executed | None |

**Synthetic Test Workflow NOT needed** — production execution history supplies stronger evidence than a manual synthetic run would.

---

## Deviation #4 — Path Z + §20.4 Option B (Calendar-ID Fallback) — 2026-04-23

**Date logged**: 2026-04-23
**Type**: Production n8n workflow modification during Phase B code-freeze
**Workflow**: WF-11 Meet Recording Sync (`IVkTrwmXcpuGDu6J`)
**Co-signatures**:
- **Claude (implementer)**: drafted + validated (3-round review: own R1/R2/R3a/R3b + superpowers:code-reviewer final gate); 9-op combined payload `validateOnly:true` returned `valid:true, operationsToApply:9` at 2026-04-23 ~pre-apply
- **PTO (Josh, askai@chiefaiofficer.com)**: co-signed 2026-04-23 via explicit "GO for Item 13 apply: the 9-op atomic change to production WF-11" — confirms Deviation #4 language at [reports/steady-metadata-carousel.md §11](../reports/steady-metadata-carousel.md) approved as-written, with §20.4 Option B elevated to Apr 23 alongside Path Z per PTO morning decision

### Change Summary

Combined 9-op atomic apply:

**Path Z (metadata-only routing for non-teams@ meetings, 8 ops)**:
1. `addNode` IF: Teams Organized? (n8n-nodes-base.if v2.2) — between Node 9 and Node 10
2. `addNode` Bypass-Copy - Non-Teams@ Organizer (n8n-nodes-base.code v2) — off IF FALSE branch
3. `addConnection` IF → Node 10 (TRUE = teams@-organized, Drive copy flow unchanged)
4. `addConnection` IF → Bypass-Copy (FALSE = non-teams@ organizer)
5. `addConnection` Bypass-Copy → Node 11a (skip Node 10 + Node 10a, rejoin matched path at external-email extraction)
6. `removeConnection` Node 9 → Node 10 (replaced by IF insertion)
7. `addConnection` Node 9 → IF
8. `updateNode` Node 13 jsCode (prepend `if (item.skipDriveOps)` short-circuit returning metadata-only record; existing teams@ Drive-copy path preserved unchanged)

**§20.4 Option B (calendar-ID-organizer fallback, 1 op)**:
9. `updateNode` Node 8 jsCode — add regex fallback (`/^c_[0-9a-f]+@group\.calendar\.google\.com$/`) mapping calendar-group-ID-as-organizer to first CAIO attendee via `effectiveOrganizerEmail`. Applied at 3 substitution sites: skip check, JWT `sub` (DWD impersonation), return shape

**Follow-up (1-op separate call after Item 14 inspection passes)**:
- `addConnection` Node 12b → Node 13 (re-enables the matched-path edge severed since 2026-04-20T17:30Z by Deviation #3)

### Phase B Freeze-Override Justification

The Phase B code-freeze (declared 2026-04-18, runs through Phase C ship 2026-04-27) is overridden for this deviation based on:

(i) **Atomic-additive shape**: all 9 ops are additions or isolated modifications (no teardown of existing flow). Existing teams@-organized path executes identically after apply.
(ii) **Single-edit-reversible**: Scenario A "disable matched path" = one `removeConnection Node 12b → Node 13` MCP call, returning workflow to the pre-ship Track 1 v2a stopgap state (matched-path severed; unmatched path continues). Full Scenario B undo = 10 ops pre-prepared per R3 checklist Item 11. (Terminology note per §15.4 A4: "disable matched path" is more honest than "rollback" — severing the matched edge returns the workflow to a previously-accepted dead-end state, not to a fully-working pre-change state.)
(iii) **Cost of inaction**: each poll during freeze period adds ~1 Drive orphan in non-teams@ organizer's Drive + 3 `pending_classification` BQ rows. Five additional freeze-days through Apr 27 ≈ 240 additional polls × (1 orphan + 3 rows) = 240 orphans + 720 duplicate BQ rows, all requiring post-Phase-C cleanup (Track 4).
(iv) **Review rigor exceeding typical change**: 8 verification rounds performed pre-apply (own review → Codex co-validate → fresh-eyes reviewer → R1 subagent code-review → R2 Codex co-validate → R3a+b subagent reviews → R7 privacy-compliance-checker → superpowers:code-reviewer final gate). All must-fix findings (C1/C3/I4) applied. This is substantially more review than typical Phase B changes.

### Compensating Controls (a)-(j) per spec §11

(a) V0 API verification COMPLETE 2026-04-22 — V0-a-teams@ 404, V0-a-Allison audit log + direct API (parents confirmed), V0-b DWD scopes confirm `/auth/drive`, V0-d Run 3 CONCLUSIVE (transferOwnership viable, preserved as Phase D fallback though not used under Path Z).
(b) R1 subagent code-review complete on Y-alt (findings archived); Path Z got its own R1 equivalent via superpowers:code-reviewer final gate.
(c) R2 Codex co-validate complete on Y-alt (findings archived); Path Z got lightweight Codex sanity-check before apply.
(d) R7 privacy-compliance-checker re-review on Path Z — narrower surface than Y-alt confirmed.
(e) **Allison's Drive UNTOUCHED by Path Z**: no ownership transfer, no grant, no revoke, no read, no write on her Drive files.
(f) **No M7 Allison notification required**: Path Z creates no change visible to Allison.
(g) **Legitimate-interests basis (GDPR Art. 6(1)(f))** for consuming existing DB content per explicit PTO permission grant 2026-04-22 PM.
(h) **Metadata-only Pinecone records** for non-teams@ meetings: title + date + participants + GHL match only; no transcript/recording content.
(i) Phase C follow-up: content-level ingestion for non-teams@ meetings via CAIO-team-member Fathom/Gemini Notes.
(j) Rollback: Scenario A single MCP call; Scenario B 10-op payload pre-drafted.

### Residual Risks Accepted

(i) Content-level search coverage for non-teams@ meetings reduced to metadata-only until Phase C content discovery lands. PTO accepts.
(ii) DSAR for non-teams@ meetings: only metadata records exist in Pinecone/BQ; Drive artifacts on organizer side untouched. DSAR remains standard organizer-authenticated action.
(iii) §20.4 Option B calendar-ID fallback: if a calendar-ID meeting has NO CAIO attendee, fallback doesn't trigger and meeting still routes to exempt path (same as pre-fix). Not a regression; just doesn't help that narrow edge case.
(iv) Legal review (Phase D): Art. 6(1)(f) legitimate-interests documentation; DWD-on-personal-Drive controller-scope; WF-12 consent review for Path Z compatibility.
(v) **Node 14 (`Route to Unmatched`) second latent bug — deferred 2026-04-23**: Node 14 is an HTTP PATCH to `/files/{{ $json.copiedFileId }}` that does not short-circuit on `skipDriveOps`. Non-teams@-organized meetings that route `matched: false` through Node 12b FALSE branch (requires: non-teams@ organizer + zero external attendees, e.g., an internal CAIO team sync organized by Ramona) will hit `PATCH /files/null` → 404. Failure mode is semi-silent (appears in n8n execution error log but no Slack alert). Discovered during subagent verification loop triggered by exec 18217 failure. Deferred per N3 disposition (low probability; adding IF-node-before-Node-14 would expand today's emergency patch surface area during Phase B freeze). Mitigation plan: (a) monitor `n8n_executions` for Node 14 404 signatures; (b) implement IF-node-before-Node-14 short-circuit as first Phase B follow-up atomic apply after today's Node 12 patch proves stable; (c) if a real internal-only non-teams@-organized meeting surfaces the bug before fix lands, Scenario A single-op rollback (`removeConnection Node 12b → Node 13`) stops Node 13 failures but does NOT stop Node 14 failures — Node 14 is on Node 12b's FALSE branch (not TRUE), which remains connected. For complete stopgap, additionally `removeConnection Node 12b → Node 14`; matched=false non-teams@ items will dead-end at Node 12b until fix lands. Full verification report at [`active/verification/verification_report.md`](../active/verification/verification_report.md).

### Verification Plan Post-Apply

Per R3 checklist [reports/r3-pre-apply-checklist.md](../reports/r3-pre-apply-checklist.md) Items 14 / 14b / 16 / 17:
- Item 14: `n8n_get_workflow` confirms IF + Bypass-Copy exist; Node 13 short-circuit present; connection graph matches 9-op list
- Item 14b: Pinecone record-ID determinism check (scheduler-pause fallback if non-deterministic)
- Item 15: Track 1 v2a re-enable (single `addConnection Node 12b → Node 13`)
- Item 16: first post-reconnect poll — expect backlog-burst of metadata-only items; concrete BQ + Pinecone pass criteria in R3 checklist
- Item 17: Drive UI smoke check — confirm no new orphans for non-teams@ meetings

**"Disable matched path" trigger**: any Node 13 error, Node 10 regression on teams@ path, or first-poll BQ-row schema mismatch → Scenario A single-call `removeConnection Node 12b → Node 13` (returns matched-path to severed stopgap state; per §15.4 A4 terminology note).

---

## Deviation #5 — Phase 1 Cutover Round 5: Domain-Key Canonicalization (2026-04-30)

### SOP section being deviated from

Phase 1 Cutover spec original design (`reports/phase1-cutover-spec.md` §3.1 Node 12c jsCode + `reports/phase1-y-resolved-payload.json`) specified `customFields[].client_id` from GHL contacts as the canonical organizational identifier for client-folder routing. The Round 4 design assumed every CAIO-tracked GHL contact carried a populated `customFields[]` array with a `client_id` entry uniquely identifying the parent organization.

### Empirical falsification (the trigger)

Three convergent probes 2026-04-29 — 2026-04-30 falsified the data assumption:

| Probe | Endpoint | Result |
|---|---|---|
| #1 | `/contacts/?locationId=...` × 2,500 contacts | 0 contacts had populated `customFields[]`; 0 with "client" substring in any custom field name |
| #2 | `/contacts/CZo9ELKv5E400a29EqR7` (DETAIL) | `customFields: []` (empty) |
| #3 | `/locations/.../customFields` (registry probe) | OAuth2 401 — token not authorized for that scope, gap not closeable from current creds |

If `customFields` are similarly absent in `/contacts/search/duplicate` (the WF-11 Node 11b endpoint), Round 4's Node 12c would have returned `routedClientId = null` for every matched meeting, routing 100% to Unmatched — the OPPOSITE of the cutover's intended behavior.

### Override decision

**Who**: User (askai@chiefaiofficer.com).
**When**: 2026-04-30, after `/co-validate` consensus (Codex + Claude joint review) rejected the obvious companyName fallback and converged on email-domain-derived canonicalization as the proper alternative.
**Decision**: Replace `client_id` (Round 4) with `domain_key` (Round 5) — a normalized business email domain derived from `organizerEmail` (preferred) or `attendeeEmails[]` (fallback), with a generic-domain blocklist for personal-email providers and Google Calendar pseudo-domain suffix filter.

### Rationale (consolidated /co-validate consensus)

1. The original `client_id` design's data assumption was empirically false.
2. The obvious alternative (companyName) replaces one weak key with another (companyName is per-contact metadata, not stable, not unique-per-org, vulnerable to "Outback Inc." vs "Outback" normalization landmines).
3. Email domain is the canonical identity signal that's actually populated, stable, and unique-per-organization (with caveats for sole-proprietor edge cases handled by the alias table).
4. Source-of-truth for the active-org universe shifts from "all GHL contacts" to "distinct domains in `conference_ledger`'s organizer_email + participant_emails columns" — empirically restores the C2-M6 "only-with-historical-activity" lock that the prior superseded Deviation #N draft was about removing. Active set is ~5 domains (vs 2,500 GHL contacts).
5. Companion `domain_alias` table absorbs operator-managed multi-domain orgs (e.g., one company using `outback.com` AND `outback-group.com`).

### Schema migration applied

DROP + CREATE replace on empty `client_folder_registry` table:
- Old: `client_id STRING NOT NULL` keyed (Round 4, never written; table was dry-run-only)
- New: `domain_key STRING NOT NULL` keyed (Round 5)
- Plus: new `domain_alias (alias_key, canonical_domain_key, created_at, note)` lookup table

Applied 2026-04-29T17:55:56Z via one-shot workflow `wIeKDTDJxb6QiAmk` with pre-DROP guard (count=0 verified before DROP fired). 2.11s elapsed; 3 DDL ops succeeded.

### Bootstrap applied

Workflow `uGrfgBsBz7HYuDMG` rewritten to derive candidate-domains from `conference_ledger`. Apply mode fired 2026-04-29T17:58:01Z: 5 Drive folders created + 5 BQ rows inserted into Round 5 `client_folder_registry`. 0 failures.

The 5 candidate domains (all confirmed active CAIO clients via user spot-check 2026-04-30):
- `baseplane.ai` → folder `1aj2PGudeZsARhSlddJeq5sXK3zWTXLyq`
- `frazerbilt.com` → folder `1PyD5zNDoxQIUIRb44sht-hY09uU9cQbl`
- `gouldconstruction.com` → folder `146eRyf7ixMwmwkKlwfmHJgpsQjUqkwP8`
- `debconstruction.com` → folder `1Sq3n671ECaI6SFYxcgnv4NDb5JFpHoYP`
- `outback-inc.com` → folder `10FvoPtZFYWwwOEQ9y_rxfsZBuRkoDnYk`

Filtered by blocklist: `chiefaiofficer.com` (internal CAIO domain) and `group.calendar.google.com` (Google Calendar pseudo-domain suffix; surfaced empirically by dry-run #1 and added to blocklist before apply).

### Cutover applied (Option B — Single-Node Patch)

The Round 5 spec assumed Round 4's Node 12c structural changes (Node 12c, Node 12c-IF, refactored Node 13 PATCH-only) had previously landed. They had not — Round 4 was never applied to production because the empirical falsification surfaced before any cutover. Adapted application path:

- **Option A** (rejected as too invasive): ADD Node 12c + Node 12c-IF + restructure connections — 3-node-level change in one cutover.
- **Option B** (chosen): REPLACE Node 13's existing search-by-`ghlContactName` jsCode with Round 5 domain-key registry-lookup jsCode. Single `updateNode` op; preserves all upstream architecture (Node 12, Node 12b, IF gates).

Applied 2026-04-29 ~18:08Z. Pre-apply rollback snapshot captured at [`reports/phase1-round5-pre-apply-snapshot.json`](../reports/phase1-round5-pre-apply-snapshot.json) (single-op restore).

### Compensating controls

1. **R1+R3 review cycle on the Round 5 spec** plus separate R1+R3 cycles on the schema-migration workflow, the rewritten bootstrap workflow, and the dry-run output. 9 robustness fixes applied inline to spec before any apply.
2. **Pre-apply snapshot capture** (Node 13 original jsCode) preserved as JSON artifact — restore is one `updateNode` op away.
3. **Pre-DROP guard** inside the schema-migration workflow's Code node: `SELECT COUNT(*) FROM client_folder_registry`; aborts without dropping if any rows exist. Prevents accidental destruction in a non-empty-table scenario.
4. **Hard-guard in bootstrap orchestrator**: aborts with explicit audit row if zero candidates surface from `conference_ledger` query (post-blocklist). Prevents silent empty-registry write.
5. **Generic-domain fail-closed list** with ~42 entries + suffix-based filter for Google-generated pseudo-domains. Both lists kept in sync between bootstrap orchestrator and Node 13 (via comments referencing each other).
6. **`domain_alias` override table** for sole-proprietor / multi-domain edge cases. Operator-managed; no auto-population.
7. **Spot-check gate**: 5 candidate domains explicitly confirmed by user as active CAIO clients before apply mode fired. Bootstrap dry-run surfaced the candidate set; apply mode required user authorization.
8. **VALID_TABLES allowlist** on WF-BQ-Audit-Insert extended to include `domain_alias` (additive change; no caller-side breakage).
9. **Routing-reason enum** in Node 13 output: `matched_direct`, `matched_via_alias`, `unmatched_only_generic_or_host_emails`, `unmatched_bq_token_mint_error`, `unmatched_bq_query_error`, `unmatched_registry_miss`, `path_z_metadata_only`. Each enum is independently diagnosable from exec body output.
10. **Bearer-token redaction** in error paths (`Bearer [REDACTED]` substitution) prevents secret leakage to BQ audit rows or Slack alerts.

### Reversibility

- **Node 13 jsCode rollback**: ~3 min via single `updateNode` restoring snapshot; documented in [`reports/phase1-round5-pre-apply-snapshot.json`](../reports/phase1-round5-pre-apply-snapshot.json) "rollback_procedure" field.
- **VALID_TABLES rollback**: trivial — remove `'domain_alias'` from the array literal.
- **Bootstrap data rollback**: 5 BQ row deletes + 5 Drive folder deletes (or trash). All 5 folder IDs are documented in the apply-mode audit CSV.
- **Schema rollback**: re-fire schema-migration workflow with the OLD Round 4 schema. Registry rows are pre-bootstrap empty in both schemas, so DROP is safe.
- **Full rollback to pre-Round-4 ghlContactName routing**: Node 13 snapshot restoration achieves this directly (the snapshot IS the pre-Round-5 routing).

### Review cadence

Re-examine when:
- A new CAIO client onboards whose domain is not yet in registry (test the "lazy-extension via Unmatched" flow vs adding `domain_alias` row).
- A `domain_alias` row is added — verify the alias resolution actually reroutes the next matched-meeting fixture.
- After 30 days of operation, audit `routingReason` distribution: ratio of `matched_direct` / `matched_via_alias` / `unmatched_*` should reflect business reality.
- If a `unmatched_registry_miss` rate exceeds ~10% sustained — signal that bootstrap captured an incomplete set, or that new orgs are appearing faster than the curated registry can absorb them.

### Related artifacts

- Spec: [`reports/phase1-cutover-spec-round5-amendment.md`](../reports/phase1-cutover-spec-round5-amendment.md)
- Plan: [`reports/write-a-skill-that-reflective-puddle.md`](../reports/write-a-skill-that-reflective-puddle.md)
- Pre-apply snapshot: [`reports/phase1-round5-pre-apply-snapshot.json`](../reports/phase1-round5-pre-apply-snapshot.json)
- Apply audits:
  - [`active/verification/registry-bootstrap-audit-round5-dryrun-2026-04-29.csv`](../active/verification/registry-bootstrap-audit-round5-dryrun-2026-04-29.csv)
  - [`active/verification/registry-bootstrap-audit-round5-apply-2026-04-29.csv`](../active/verification/registry-bootstrap-audit-round5-apply-2026-04-29.csv)
- STALE marker: [`reports/phase1-y-resolved-payload.STALE.md`](../reports/phase1-y-resolved-payload.STALE.md)

---

## Deviation #6 — Layer-2 v1 Scope Expansion: F-1 archive_enforcement Bundle (2026-05-06)

### SOP section being deviated from

Layer-2 Intelligence v1 plan ([`reports/here-s-a-thread-that-streamed-wreath.md`](../reports/here-s-a-thread-that-streamed-wreath.md), DRAFT post-/co-validate Round 3) defines a 6-column ALTER batch (5 columns on `conference_ledger` + 1 column on `domain_alias`) scoped to alias attribution + routing context surfacing in the PM Review queue. The plan's apply procedure (T+0 → T+13, 13-min window) and verification cycle (R3 + R7 + 24h soak) explicitly bound the scope to those 2 BQ tables.

The Drive Blueprint × SB alignment doc ([`reports/head-of-operations-is-gleaming-globe.md`](../reports/head-of-operations-is-gleaming-globe.md), shipped 2026-05-06 via 5-layer review chain) makes a downstream architectural decision — F-1 — that bundles a 7th ALTER ADD COLUMN (`archive_enforcement TIMESTAMP NULL` on `client_folder_registry`) plus a Node 8 pre-copy archived-row short-circuit branch (topology corrected per claudex Round 1 HIGH 1, commit `4e283ee` — placement moved from Node 13 to Node 8 to short-circuit BEFORE the Drive copy fires) plus a new `Archive-Set-Manual` operator workflow into Layer-2 v1's existing apply window. This expands Layer-2 v1's scope from 2 tables to 3 tables.

### Trigger (alignment-doc grill round Q2-grill, 2026-05-05)

User authority decision via `/grill-me` Q2: chose Option B (bundle F-1 into Layer-2 v1) over Option A (ship F-1 standalone before Layer-2) and Option C (ship F-1 standalone after Layer-2). Rationale: apply-cycle economy (one apply instead of two) + ratification-gate consolidation (Patricia + Ramona ack two SOPs in one meeting) + test consolidation (one synthetic-test harness covers both alias-attribution AND archive-skip fixtures).

Codex `/co-validate` Round 1 pushed back on this bundling: "Don't bundle archived_at into Layer-2 v1 by default. That couples an ops migration dependency to an already-gated intelligence release. A one-column registry migration plus one guarded routing branch is small enough to ship independently behind a feature flag."

### Override decision

**Who**: User (askai@chiefaiofficer.com)
**When**: 2026-05-05, after `/co-validate` Round 1 + `/grill-me` Q2 lock + verification-loop Sim #2 (collapsed 2-column to single-column design)
**Decision**: Honor the Q2 lock (bundle) BUT merge Codex's safety concern via feature-flag default-OFF design: column ships with Layer-2 v1's apply window in inert state (`archive_enforcement = NULL` for all rows by default = current behavior preserved); archive-skip behavior fires ONLY when an operator explicitly populates `archive_enforcement = NOW()` per row. Layer-2 v1 doesn't ship behavioral change, just an inert column.

### Compensating controls

1. **Feature-flag default-OFF design** — column NULL = current behavior; populated = enforce. Ramona's blueprint Phase 3 archive enforcement is the rollout vector, not the schema migration.
2. **Pinecone-coupling pre-apply trace gate** — before F-1 ships, trace WF-11's Pinecone payload data lineage to confirm decoupling from Drive copy artifact (acceptance procedure documented in alignment doc HB-2; ~30 min, SB lead). If Pinecone IS coupled, redesign HB-2 as stub-copy pattern.
3. **Stage 2 PRE-RATIFICATION GATE** — File B (Layer-2 plan) must be amended per alignment-doc SB-MUST-DO #6's 12-point list BEFORE Patricia/Ramona ratify; otherwise they ratify a stale 6-ALTER plan and apply lands with F-1 silently missing. Per /co-validate Round 2 review.
4. **Single-column simplification (verification-loop Sim #2)** — `archive_enforcement TIMESTAMP NULL` natively handles all 3 Q3-grill outcomes (auto-skip / SOP-only / dropped) by populated-vs-NULL semantics. Eliminates the V-3/F-1/brief column-count drift the verification-loop reviewer caught.
5. **Synthetic-test extension** — Layer-2 v1's R3 + synthetic-test gate extends to cover archived-row fixture (seed `archive_enforcement = NOW()`, expect `routingReason: 'path_archived_skip'`) AND negative-case fixture (seed `archive_enforcement = NULL`, expect `matched_direct`). Verifies both behaviors before T+0.
6. **Layer-2 rollback contract validation** — F-1 column drop must fit within Layer-2's documented ~5-min rollback window. Confirmed pre-apply per alignment doc HB-2.
7. **F-7 Registry-MergeRefresh recovery harness** — UPDATE-only (not DELETE+INSERT), pre-positioned during Stage 0b calm window, dual-scope SA-JWT (BQ + Drive), shortcut-normalization defensive check, parameterized-query SQL injection safety. Available as recovery vector if F-1 + Layer-2 apply state needs to be reconciled with new folder IDs post-migration.
8. **5-layer review chain audit trail** — alignment doc went through Plan agent → 8-round /grill-me → /co-validate Round 1 → verification-loop → code-reviewer → cross-document drift cross-check → /co-validate Round 2 (each layer's findings traceable to specific decision provenance per the plan file's section markers).
9. **Cross-document drift D-1 explicit tracking** — drift between alignment doc and Layer-2 plan is documented in alignment doc §Cross-Document Drift section + tracked as SB-MUST-DO #6 + tracked as Stage 0b checklist item + tracked as Stage 2 PRE-RATIFICATION GATE. Multiple checkpoints prevent silent slip.
10. **Reversibility ladder**: if F-1 needs to be backed out post-apply, single-column drop + Node 8 jsCode revert + Archive-Set-Manual workflow deactivation. ~10 min standalone rollback (separate from Layer-2 v1's full rollback).

### Audit references

- [`reports/head-of-operations-is-gleaming-globe.md`](../reports/head-of-operations-is-gleaming-globe.md) — full alignment doc with 5-layer review chain history, F-1 spec, HB-2 design, drift D-1 finding
- [`reports/here-s-a-thread-that-streamed-wreath.md`](../reports/here-s-a-thread-that-streamed-wreath.md) — Layer-2 v1 plan (DRAFT, awaits File B amendment per alignment-doc SB-MUST-DO #6)
- [`docs/SingleBrain_Handoff_2026_05_06.md`](SingleBrain_Handoff_2026_05_06.md) — closeout state + Wave-based sequencing

---

## Deviation #7 — Krez Manual Transcript Summary Ingest (One-Shot, Out-of-Band) (2026-05-07)

### SOP section being deviated from

Single Brain Admin Data Handling Guide §2 / §9 / §49 / §204 (transcript-content boundary) and the implicit SOP that all conference content enters Single Brain via the WF-11 Calendar→Meet→Drive ingestion path. The standing operational pattern: only Meet-originated recordings + their associated artifacts (transcripts, recordings, smart notes) flow through `conference_ledger` and `caio-pending-review` Pinecone namespace; in-person meetings without a Meet conference record have no canonical ingest path.

**v5 narrowed framing (important — NOT a policy override)**: this Deviation is logged out of caution, NOT as a policy override. The v5 plan pivoted from chunked-transcript-content (v4) to summary-embed (v5); raw transcripts STAY IN DRIVE under existing ACL. What enters Pinecone is an LLM-generated structured summary (~500 tokens covering decisions, action items, participants, key entities, commitments) — derivative metadata of the same class as title/date/attendees. The deviation is logged because: (a) it's the first non-Meet-originated content ingest in Single Brain history, (b) §2/§9 wording is conservative and an R7 classification call is needed to confirm summaries qualify as "metadata" under the existing policy, (c) Phase 2 WF-14 will codify the pattern + ship a §9 FAQ clarification.

### What

One-shot manual ingest of in-person meeting transcript summaries (Krez Group / Chris Daigle CEO content), bypassing WF-11's Calendar→Meet→Drive ingestion path:

1. Krez `client_folder_registry` row pre-inserted (P1.1) so domain-key routing resolves correctly post-fire
2. LLM-generated structured summaries (~500 tokens each, 4 source files) embedded into `caio-pending-review` Pinecone namespace
3. Companion `conference_ledger` row inserted with `source_workflow='Krez-Transcript-Ingest-OneShot'`, `processing_status='embedded'`, `match_method=NULL`
4. Raw transcripts (4 markdown files, 66KB-160KB each) REMAIN in Drive under existing ACL — NOT chunked, NOT embedded, NOT promoted into Pinecone
5. `raw_content_drive_url` captured in Pinecone metadata so query results link back to the original Drive file (transcript-content access still gated by Drive ACL)
6. One-shot workflow named with `OneShot` suffix and deactivated post-fire

**Status as of 2026-05-07 (post-fire + post-recovery + post-verification)**: ✅ COMPLETE. R7 evaluation: COMPLETE (4 FLAGs → operator-ack'd A1+A2+A4+A5 + A3 cleared; see "R7 verdict" subsection below). Registry insert: FIRED + LANDED 2026-05-06T18:55Z via workflow `DsnG6FppsKJzRRV2` (Branch B — `archive_enforcement` column omitted pending Layer-2 v1 ratification). Summary-ingest fire: FIRED 5 times via workflow `s5EK6KbuTbh0zk5k`; iterations 1–4 surfaced 4 distinct root causes (PINECONE_PENDING_HOST var format / OPENAI_API_KEY value was a JWT not sk-key / n8n cloud 60s task-runner timeout / BQ Layer-2 v1 schema gap); iteration #5 SUCCESS at 2026-05-06T20:09Z (4 records embedded into `caio-pending-review` + 1 BQ ledger row + Slack PM Review at ts `1778098376.601209`). PM Promote: Patricia/Ramona clicked 4× `Promote: Client` at 2026-05-06T20:39Z (WF-11b-Promote executions 29088/29089/29091/29093). Recovery: WF-11b BQ audit-write failure (root cause: WF-11b reads camelCase metadata field names; Krez summary-ingest wrote snake_case → `conference_id: null` in promoted-row payload → NOT-NULL constraint violation) recovered via Fix A + Fix E at 2026-05-06T21:43Z (workflow `o20KTx3OFoiZvVx8`). Verification probe: 6/6 assertions PASS at 2026-05-06T21:51Z. Slack alert cleanup: 4 stale audit-failure alerts deleted at 2026-05-06T22:02Z (workflow `QmH1u7FEIvsqJWxs`); audit-trail thread reply posted at ts `1778104952.259229`. WF-13 substrate query test: 4/4 expected top hits matched at 2026-05-06T21:50Z (workflow `kodrygBxOPxguzuv`). See "Recovery action (post-fire)" + "Slack alert cleanup" + "Methodology lesson" subsections below for detail.

### Why

- User has explicit business need to query Krez meeting content semantically (not just metadata)
- In-person meeting has no Meet conference record; WF-11's existing path enums do not cover this case
- Summary-embed approach preserves the metadata-class boundary (raw content stays in Drive); §2/§9/§49/§204 are not directly contradicted under the v5 reading
- PM Review gate (`caio-pending-review` namespace + Slack Promote) provides the same content-quality + content-disclosure gate as for Meet-originated content
- Krez is a legitimate CAIO client (being added to `client_folder_registry` under Phase 1 cutover semantics)
- Phase 2 (WF-14 formalization) will codify the pattern + ship a §9 FAQ clarification within one sprint

### Who/When

**Who**: User / operator = askai@chiefaiofficer.com (canonical per CLAUDE.md userEmail). Alias `josh@chiefaiofficer.com` may appear in informal references; same human, two email surfaces.
**When**: 2026-05-07 (planned fire date, post Phase 1 P1.0–P1.4.5 verification + R1+R2+R3+R7+synthetic-test gates passing)
**Content**: Krez Group / Chris Daigle CEO transcripts (4 files), in-person meeting series
**Authorization**: User (askai@chiefaiofficer.com) approved logging this Deviation as the v5-narrowed-scope alternative to a §2/§9 amendment, gated on R7 OK ruling. Same operator fires the one-shot workflows.

### Compensating controls

Residual risk surface: (a) classification ambiguity — does "summary" cleanly count as metadata under §2/§9? (b) first non-Meet ingest sets implicit precedent for future manual ingests (Fathom/Otter/Granola/Gemini Notes); (c) operator-driven one-shot lacks the structural idempotency of WF-11's poll-based dedup; (d) recording-consent attestation depends on operator's direct claim, not third-party documentary evidence.

**R7 evaluation prompt (consolidated)** — what R7 must answer before the fire can proceed:

1. **Classification**: Does an LLM-generated structured summary (~500 tokens covering decisions, action items, participants, key entities, commitments) qualify as metadata-class under Admin Data Handling Guide §2 ("never enters AI-queryable system" enumerates "video, audio, transcripts, Gemini Notes" — does this list extend to derivative summaries by intent or only by literal scope?) and §9 (FAQ "only metadata is ever queryable" — does the example list ["title, date, attendees, organizer, client match, sensitivity, department"] include or exclude derivative summaries)?
2. **Consent attestation sufficiency**: Is the operator's verbatim direct attestation in the plan-execution conversation log ("Recording consent approved" — captured under control #8) sufficient evidence for CalECPA Phase 1 purposes, or is documentary evidence (email confirmation, NDA clause text, calendar invite consent language, recording-disclaimer slide) required?
3. **Other classification soundness flags**: Any leak risk from the summary-generation prompt (does it instruct LLM to preserve verbatim quotes that would constitute transcript-content leak)? Any controller-scope concerns (CAIO as data controller for Krez summaries; Krez party not directly notified of summary generation/storage)?

R7 returns OK / FLAG / BLOCK on each question. Plan halts on any BLOCK; FLAG triggers Patricia + Ramona pre-fire ack; OK on all three clears the fire gate.

**Surface controls (10):**

1. **Standard PM review gate (no auto-promote)** — content disclosure boundary preserved. Krez records land in `caio-pending-review` and require explicit PM Promote click before reaching `caio-engagements`. Same gate as Meet-originated content.

2. **Pre-fire R1+R2+R3+R7+synthetic-test fire (R7 mandatory, not deferred)** — R7 (`privacy-compliance-checker` agent) must evaluate the summary-as-metadata classification AND verify operator recording-consent attestation presence BEFORE the apply fires. R7 BLOCK halts the fire; R7 OK clears it. R7 evaluation is a hard gate, not advisory.

3. **Three-layer idempotency**: (i) operator discipline / Slack-approval-per-fire (one-shot workflow requires manual activation + manual trigger; deactivated post-fire); (ii) best-effort BQ SELECT-guard against durable storage (query `conference_ledger` for the computed `conference_id` before inserting) (visible only after streaming buffer flush, ≤90 min — the T+90min reconciliation in (iii) closes this gap; control #16's BQ-first write order makes the gap safe-on-retry: a re-fire within the buffer window inserts a duplicate BQ row but the precomputed Pinecone IDs from content-hash mean Pinecone upserts are idempotent overwrites, so duplicate-row cleanup at T+90 reconciliation is the only manual action needed.); (iii) T+90min post-fire reconciliation query confirms exactly one row landed and matches the precomputed `pinecone_record_ids[]`.

4. **`match_method = NULL`** per Layer-2 v1 row-type scoping — manual-ingest rows leave `match_method` NULL because Layer-2 v1's `match_method` enum domain is Meet-flow scoped. `source_workflow='Krez-Transcript-Ingest-OneShot'` is the primary audit discriminator for these rows; future analytics queries filter on `source_workflow LIKE '%-OneShot'` to isolate manual-ingest history.

5. **`processing_status='embedded'`** — canonical existing enum value (no audit-trail-forging). v5 uses existing `'embedded'` semantics; no `manual_ingested` enum addition needed (eliminated as a Phase 2 deliverable per v5 simplification).

6. **Krez `client_folder_registry` row pre-inserted (P1.1)** post Layer-2 v1 T+0 schema migration. If Layer-2 v1 has not yet shipped (the `archive_enforcement` column does not exist on `client_folder_registry`), the registry insert omits that column from its INSERT — default-NULL preserved. The plan refers to this as 'Branch B' (vs Branch A which includes the column). The omitted column is added later via UPDATE when Layer-2 v1 lands. Domain-key routing resolves correctly post-fire either way.

7. **`organizer_email = jhelmer@krezgroup.com`** (Krez attendee, not CEO / not chiefaiofficer.com) — preserves correct domain-key canonicalization semantics. The conference is correctly attributed to the `krezgroup.com` org, not to the CAIO internal domain. Without this discipline, domain-key routing would mis-label the meeting as internal CAIO.

8. **Operator attestation on recording-consent + evidence reference, captured verbatim**:
   - **Question to operator (verbatim)**: *"Operator attestation: was this meeting recorded with informed consent of all parties? Y/N + evidence reference (email confirmation, NDA clause text, calendar invite consent language, recording-disclaimer slide, etc.)."*
   - **Operator answer (verbatim)**: *"Recording consent approved"* (operator: askai@chiefaiofficer.com, 2026-05-06 in plan-execution conversation; no separate evidence document referenced)
   - **R7 must evaluate**: whether the operator's direct attestation in the plan-execution conversation log is sufficient evidence for CalECPA Phase 1 purposes, OR whether a documentary-evidence reference (email/NDA/calendar invite/disclaimer slide) is required before fire. R7 ruling is the gate. R7 cannot independently verify consent — it can only verify attestation presence + flag classification soundness.

9. **Workflow named with `OneShot` suffix and deactivated post-fire** — `Krez-Registry-Insert-OneShot` and `Krez-Transcript-Ingest-OneShot` are both deactivated immediately after their respective fires complete. Naming convention makes future audit grep trivial; deactivation prevents accidental re-fire on schedule trigger.

10. **Empirical Gemini-Notes detection probe run on real Krez file before fire** — confirms no smart-notes / Gemini-generated artifacts are mixed into the manual ingest source files (which would route via a different pattern). Probe result: PASSED 2026-05-06, 0 Gemini-Notes hits across all 4 source files (probe workflow `VAoQIelhOhV8NBd7` still active on production for future re-runs against new manual-ingest sources).

**Process controls (6):**

11. **`/sb-closeout` invoked after fire** to sync sources of truth in one coordinated wave: handoff via `session-handoff`, EOW patch (full regen Friday-only), Implementation Plan drift surface, this Deviation register entry, Admin Data Handling Guide §9 FAQ clarification (the Phase 2 deliverable), and MEMORY index. Per CLAUDE.md "Plan closeout" discipline.

12. **Policy Alignment §P1.4.5 — classification question logged for R7 evaluation, NOT a policy override.** The v5 plan position: summaries are derivative metadata, not raw content; §2/§9/§49/§204 are not directly contradicted. R7 evaluates the classification. If R7 returns OK, no Admin guide rewrite is needed — only the small §9 FAQ Q&A clarification ships in Phase 2. If R7 returns FLAG/BLOCK, plan halts pending stakeholder ack from Patricia + Ramona OR explicit §2/§9 amendment classifying LLM summaries as metadata-class.

13. **Layer-2 v1 T+0 schema migration is Phase 1 prerequisite (C5 sequencing)**. If Layer-2 v1 slips beyond Phase 1 fire window, fire path adapts via `archive_enforcement`-omit branch (Branch B): registry insert omits the column; column populated later via UPDATE when Layer-2 v1 lands. No fire-blocking dependency on Layer-2 v1; only an adapter branch to handle slip.

14. **Phase 2 (Lane C) commitment recorded** — Phase 2 ditches streaming-insert for `conference_ledger` (foundation revision per Codex C4 review); ships §9 FAQ clarification (small documentation alignment, not full Admin guide rewrite); WF-14 generalizes the summary-embed pattern for future manual sources (Fathom/Otter/Granola/Gemini Notes). Target: next sprint, ~1–2 weeks. Phase 2 ratification CLOSES this Deviation.

15. **Pinecone id format locked: `manual_<file_id>_<content_hash[0:8]>`** (Codex P3 fix). Content-hash component prevents silent overwrite if the source Drive file changes — a re-fire with different content produces a different id, surfacing the change instead of clobbering. Phase 2 WF-14 inherits this id format for ALL manual-ingest sources (Fathom/Otter/Granola/Gemini Notes), ensuring cross-source idempotency.

16. **Write order locked: BQ ledger row inserted FIRST with precomputed `pinecone_record_ids[]`, THEN Pinecone upserts** (Codex P2 fix). Inverts orphan-risk direction: Pinecone-failure-after-BQ-insert is recoverable via re-fire (idempotent on `content_hash` per control #15); the alternative (Pinecone first, BQ second) leaves orphan vector records with no audit-trail anchor if BQ insert fails. BQ-first + content-hash-based id makes the operation safely retriable.

### Reversibility

| Surface | Action | Effective time |
|---|---|---|
| **Pinecone** | `delete` by id list (4 ids using the `manual_<file_id>_<content_hash[0:8]>` format from control #15) | Immediate (≤30 sec) — no streaming buffer |
| **BigQuery `conference_ledger`** | `DELETE FROM conference_ledger WHERE conference_id = '53dd312108056fb1'` | DELETE issued immediately; takes effect when streaming buffer flushes (≤90 min worst case, often ≤10 min) |
| **BQ tombstone-row workaround** (if rollback must be visible immediately within streaming buffer window) | INSERT a tombstone row with `processing_status='rolled_back'` + same `conference_id`; consumer queries dedupe via view filtering on tombstone presence | Immediate, but requires consumer-side awareness; fallback only |
| **Registry rollback (full plan rollback only, not ingest-only)** | `DELETE FROM client_folder_registry WHERE domain_key='krezgroup.com' AND archive_enforcement IS NULL` | Same streaming-buffer caveat applies if registry insert went via streaming; if registry uses DML INSERT, immediate |

**Effective rollback window**: rollback initiated within ≤5 sec; fully durable within ≤90 min. Operator runbook copy must include the 90-min callout — "rollback initiated" within 5 sec vs "rollback fully durable" within 90 min are different communications.

### Review cadence

- **Pre-fire**: R7 evaluation BEFORE Phase 1 fire (gate)
- **Post-fire**: Patricia (PM) + Ramona (Head of Ops) review post-Promote, before sprint close
- **Phase 2 ratification**: R7 again at Phase 2 §9 FAQ clarification ratification — this review CLOSES the Deviation
- **Re-examine if**: a second non-Meet manual ingest is requested before Phase 2 ships (signals Phase 2 should be fast-tracked, OR a per-ingest deviation should be filed); R7 classification call is contested by Patricia/Ramona post-fire; CalECPA / GDPR / NDA exposure surfaces during Phase 1 operation

### Related artifacts

- **v5 plan**: [`reports/chris-daigle-our-chief-tingly-hopcroft.md`](../reports/chris-daigle-our-chief-tingly-hopcroft.md)
- **Fire-prep artifact**: [`reports/krez-fire-prep-2026-05-06.md`](../reports/krez-fire-prep-2026-05-06.md)
- **Registry workflow JSON**: [`reports/krez-registry-insert-workflow-v5.md`](../reports/krez-registry-insert-workflow-v5.md)
- **Summary-ingest workflow JSON**: [`reports/krez-transcript-summary-ingest-workflow-v5.md`](../reports/krez-transcript-summary-ingest-workflow-v5.md)
- **Layer-2 v1 plan (cross-doc dependency for `archive_enforcement`)**: [`reports/here-s-a-thread-that-streamed-wreath.md`](../reports/here-s-a-thread-that-streamed-wreath.md)
- **Admin guide §9 FAQ clarification target**: [`docs/SingleBrain_Admin_Data_Handling_Guide.md`](SingleBrain_Admin_Data_Handling_Guide.md) §9
- **Probe workflow (still active on production)**: n8n workflow ID `VAoQIelhOhV8NBd7` (Gemini-Notes detection probe, control #10)
- **SOP precedent shape**: Deviations #5 (Round 5 cutover) + #6 (F-1 bundling)

### Time-bound

Deviation expires when Phase 2 WF-14 ratifies AND the §9 FAQ clarification ships with stakeholder ack from Patricia + Ramona. Target: 2026-05-14 sprint close.

If Phase 2 slips beyond one sprint, this Deviation must be either:
- **Renewed** — re-justified to Patricia + Ramona with updated time-bound + explicit acknowledgment that the classification question remains open; OR
- **Revoked** — Krez records purged from Pinecone via the 4-id delete; `conference_ledger` row preserved as audit history with explicit revoked-deviation reference (`processing_status='rolled_back'` tombstone pattern per Reversibility table); operator must coordinate purge with user before query-surface goes dark.

### R7 verdict (2026-05-07)

**R7 agent**: `privacy-compliance-checker` (claude-sonnet-4-6)
**Invoked**: 2026-05-07
**Scope**: Phase 1 fire gate — Q1 classification, Q2 CalECPA consent, Q3a–c other flags

| Question | Verdict | Risk | Summary |
|---|---|---|---|
| Q1 Classification (`summary_text` as metadata-class) | FLAG | High | §9 enumerated list does not include "summary"; `summary_text` stored as queryable Pinecone metadata field extends §9 scope by implication. FLAG pending Patricia + Ramona ack + Phase 2 §9 FAQ codification. |
| Q2 Consent attestation sufficiency (CalECPA) | FLAG | High | "Recording consent approved" attestation present; no documentary evidence cited. In-person workshop not covered by WF-12 calendar-disclosure path. FLAG pending ack + post-fire documentary evidence action item. |
| Q3a Verbatim-quote leak in summary prompt | **OK (post-v5.1 fix)** | — | Original prompt instruction "preserve...quotes verbatim" was ambiguous under liberal LLM interpretation. v5.1 fix (2026-05-07) replaced "and quotes verbatim" with "and key terms" in `SUMMARY_SYSTEM_PROMPT` (workflow JSON spec line 161). FLAG cleared. |
| Q3b Controller-scope (CAIO as controller; Krez not notified) | FLAG | Medium | No evidence Krez parties received GDPR Art. 13/14 / CCPA §1798.100 notice. Engagement agreement scope unconfirmed. Requires legal review and pre-Phase-2 action. |
| Q3c Other (NDA exposure; `summary_text` field scope) | FLAG | Low | NDA/engagement-agreement scope unverified for AI processing constraints. `summary_text` field enumeration in §9 FAQ needed at Phase 2. |

**Overall gate verdict**: 4 FLAGS (Q1, Q2, Q3b, Q3c) — no BLOCK. Fire proceeds after Patricia + Ramona explicit ack on A1, A2, A4, A5 (A3 cleared by v5.1 fix). No plan halt.

**Required pre-fire acks (Patricia + Ramona, both required)**:
- **A1** (Q1 + Q3c): `summary_text` as queryable Pinecone field is approved extension of §9 scope, Phase 2 FAQ to codify by 2026-05-14
- **A2** (Q2): "Recording consent approved" attestation accepted for Phase 1; documentary evidence to be obtained pre-Phase-2
- ~~**A3** (Q3a)~~: **CLEARED 2026-05-07** by v5.1 prompt revision (workflow JSON spec line 161)
- **A4** (Q3b): Krez party non-notification accepted for Phase 1 posture; engagement-scope authority + NDA check assigned pre-Phase-2
- **A5** (Q3c): NDA exposure check assigned to Ramona as pre-Phase-2 action item

**Items requiring legal counsel review (not resolvable by R7)**:
1. CalECPA all-party consent sufficiency for in-person workshops without documentary evidence (Cal. Penal Code §632 — applies if any participant in California)
2. GDPR/CCPA controller-scope authority + DPA requirement for AI processing of client meeting summaries (Art. 28; Art. 13/14 notice posture; CCPA §1798.100)
3. Whether `summary_text` (now without verbatim-quote instruction per v5.1 fix) constitutes personal data under GDPR Art. 4(1) and whether US Pinecone data residency requires a transfer mechanism (SCCs)

**Phase 2 close-out gate (R7 re-invoked)**:
R7 re-invoked at Phase 2 §9 FAQ clarification ratification. Phase 2 artifacts must include: (a) explicit `summary_text` field enumeration in §9 FAQ with token-cap context; (b) documentary consent evidence or legal memo on CalECPA sufficiency; (c) NDA/engagement-agreement review result; (d) GDPR Art. 13/14 notice posture confirmed or data-subject notice sent to Krez parties. All 4 remaining FLAGs convert to OK on Phase 2 R7 pass → Deviation #7 closed.

**Files inspected during R7 review**:
- `reports/krez-r7-prep-2026-05-07.md` (primary invocation context)
- `docs/SingleBrain_Admin_Data_Handling_Guide.md` §2 (lines 25–38) + §9 (lines 248–275)
- `docs/SingleBrain_SOP_Deviations.md` Deviation #7 lines 532–655 (this entry)
- `reports/krez-transcript-summary-ingest-workflow-v5.md` (`SUMMARY_SYSTEM_PROMPT` line 160; Pinecone metadata schema lines 397–409)

### Operator ack on R7 FLAGs (2026-05-07)

**Operator**: askai@chiefaiofficer.com (CAIO-admin authority; canonical operator-of-record per CLAUDE.md `userEmail`)
**Ack date**: 2026-05-07 in plan-execution conversation
**Mode**: Operator self-ack per Deviation #5/#6 precedent (formal Patricia + Ramona review deferred to post-fire sprint close per Review cadence above)

| Ack | R7 FLAG addressed | Operator response |
|---|---|---|
| **A1** | Q1 + Q3c — `summary_text` as queryable Pinecone field is approved §9 extension | **APPROVED** — accepted as Phase 1 posture; commits to Phase 2 §9 FAQ codification by 2026-05-14 sprint close |
| **A2** | Q2 — "Recording consent approved" attestation accepted for Phase 1 fire | **APPROVED** — accepted as Phase 1 posture; commits to obtaining documentary consent evidence from Krez parties (jhelmer@, phelmer@) pre-Phase-2 |
| ~~**A3**~~ | Q3a — verbatim-quote leak in summary prompt | **CLEARED 2026-05-07** by v5.1 prompt revision (workflow JSON spec line 161 — replaced "and quotes verbatim" with "and key terms"); FLAG converted to OK |
| **A4** | Q3b — Krez party non-notification posture | **APPROVED** — accepted as Phase 1 posture; commits to crafting Krez-party notification + verifying engagement-scope authority + NDA-clause language pre-Phase-2 |
| **A5** | Q3c — NDA exposure check assigned | **APPROVED + ASSIGNED** — Ramona owns NDA / engagement-agreement review pre-Phase-2; result to be appended to this Deviation entry as additional R7 close-out evidence |

**Operator-self-ack rationale**: Deviation #5 (Round 5 cutover) and Deviation #6 (Layer-2 v1 F-1 bundle) both established the precedent of operator self-ack for time-bound, R7-evaluated SOP deviations with formal Patricia + Ramona post-fire sprint-close review. This Deviation #7 follows that pattern. Patricia + Ramona will receive the full Deviation #7 entry (including this R7 verdict subsection + operator-ack subsection) at post-fire sprint close 2026-05-14 for formal ack-or-amend.

**Items requiring legal counsel review (still open per R7 verdict)**:
1. CalECPA all-party consent sufficiency for in-person workshops without documentary evidence
2. GDPR/CCPA controller-scope authority + DPA requirement for AI processing of client meeting summaries
3. Whether `summary_text` (post-v5.1 fix, no verbatim quotes) constitutes personal data under GDPR Art. 4(1) and whether US Pinecone data residency requires SCCs

These three are independent of the R7 gate; they are pre-Phase-2 follow-on work, not Phase 1 fire-blockers. Operator commits to surfacing them in the post-fire sprint-close review for legal counsel routing decision.

**Phase 1 fire authorization**: CLEARED 2026-05-07. Fire sequence COMPLETE:
- ✅ registry-insert (2026-05-06T18:55Z)
- ✅ summary-ingest fire #5 SUCCESS (2026-05-06T20:09Z; iterations #1–#4 surfaced + fixed 4 root causes)
- ✅ PM Promote 4× by Patricia/Ramona (2026-05-06T20:39Z)
- ⚠️ WF-11b BQ audit-write failure → ✅ RECOVERED via Fix A + Fix E (2026-05-06T21:43Z)
- ✅ verification probe 6/6 PASS (2026-05-06T21:51Z) — implicit T+90min reconciliation
- ✅ WF-13 substrate query test 4/4 PASS (2026-05-06T21:50Z)
- ✅ Slack alert cleanup 4/4 deleted (2026-05-06T22:02Z)
- ✅ /sb-closeout 2026-05-07 (handoff + EOW patch + Implementation Plan drift D-3 confirm + this Deviation #7 update + 2 MEMORY entries + per-file commit sequence emitted)

### Recovery action (post-fire)

**Trigger**: 4 alerts in `#single-brain-ops-alerts` at 2026-05-06T20:39Z (one per WF-11b-Promote execution): `WF-11b-Promote BQ audit write FAILED — table=conference_ledger, conference=unknown, recording=manual_<file_id>_<hash>, error=unknown_error`.

**Investigation** (`/systematic-debugging` skill applied):
- WF-11b execution traces showed all 4 runs succeeded at the Pinecone level (V1 upsert to `caio-engagements` → V4 tombstone → Delete-from-`caio-pending-review` chain) BEFORE failing at the BQ audit-write step
- Pinecone state post-Promote (verified via probe workflow `OJAYerJCTH7HMt2F`): 4 records LIVE in `caio-engagements` with full metadata + `sb_promoted_at` + `sb_category=client_fulfillment` added by WF-11b's V1 upsert; 0 records in `caio-pending-review` (clean)
- Root cause traced via filtered execution log of exec `29093` `BQ: Build Promoted Row` output: `conference_id` field resolved to `null` because WF-11b reads `meta.meeting_cluster_id || meta.conferenceId || null`, but Krez Pinecone metadata has `meta.conference_id` (snake_case) which doesn't match either pattern — yielding `null` in the BQ row payload, which then triggered BigQuery's NOT-NULL constraint violation `"Field value of conference_id cannot be empty."` (real error masked by alert template's string-vs-object error handling, surfaced as literal `unknown_error`)
- Stacked field-name mismatches (same root cause, multiple manifestations): `meta.organizerEmail` / `meta.title` / `meta.meetingDate` / `meta.participant_emails` (WF-11b reads camelCase + Layer-2-v1 names) ≠ `meta.organizer_email` / `meta.meeting_title` / `meta.meeting_date` / `meta.participants` (Krez summary-ingest wrote snake_case names)

**Codex `/co-validate` pressure-test** (thread `019dff0e-30e3-7d00-bcaf-fe766e4f0772`):
- Confirmed root cause with high confidence
- Added Fix E (Pinecone metadata enrichment) which I had missed — without it, DSAR filterability + cross-source joins would skip Krez records permanently
- Recommended pre-flight BQ query for existing `promoted` rows before recovery insert (defensive — protects against duplicate inserts if a server-side success was masked by a client-side timeout)
- Reframed Fix C from symptom (alert template) to architectural (`WF-BQ-Audit-Insert` should return normalized error object)

**Fix A landed (2026-05-06T21:43Z, workflow `o20KTx3OFoiZvVx8`)**: 4 BQ rows inserted directly into `conference_ledger` with `processing_status='promoted'`, `source_workflow='WF-11b-Promote-Recovery-Krez'` (distinguishes from canonical `WF-11b-Promote` audit rows), `execution_id='recovery-2026-05-07'`, original Patricia-click timestamps preserved on `promoted_at` + `discovered_at` (recovered from Pinecone metadata's `sb_promoted_at` epoch field; first 3 records: `2026-05-06T20:39:37.000Z`, 4th: `2026-05-06T20:39:38.000Z`), `last_updated_at` reflects recovery time. `ignoreUnknownValues: true` on insertAll body as Branch B safety net for the missing Layer-2 v1 columns.

**Fix E landed (2026-05-06T21:43Z, same workflow)**: 4 Pinecone records in `caio-engagements` namespace updated via `chat.update`-equivalent `POST /vectors/update` with `setMetadata` body. 7 canonical alias fields added (verified intact via post-recovery query test): `meeting_cluster_id`, `conferenceId`, `organizerEmail`, `organizer_email`, `participant_emails`, `title`, `meetingDate` (ISO with 'T'). Original metadata fields preserved (Pinecone `setMetadata` is partial-update; doesn't touch existing fields).

**Verification (fresh probe, 6/6 assertions PASS at 2026-05-06T21:51Z)**:

| Assertion | Expected | Actual | Verdict |
|---|---|---|---|
| BQ rows for `conference_id 53dd312108056fb1` | 5 (1 embedded + 4 promoted) | 5 (1 embedded + 4 promoted) | ✅ |
| BQ promoted rows `source_workflow` | `WF-11b-Promote-Recovery-Krez` | All 4 match | ✅ |
| Pinecone `caio-engagements` hits | 4 / 4 | 4 / 4 | ✅ |
| Pinecone `caio-engagements` misses | 0 | 0 | ✅ |
| Pinecone `caio-pending-review` hits | 0 (state holds) | 0 | ✅ |
| All 7 canonical alias fields per record | ✓ on all 4 | All 4 records: PASS | ✅ |

**Forward-proofing decisions deferred for explicit user OK**:
- **Fix B**: WF-11b `BQ: Build Promoted Row` jsCode update — extend the metadata-field reads with snake_case fallback (`conference_id: meta.meeting_cluster_id || meta.conferenceId || meta.conference_id || null`, etc.) + add hard pre-insert validation that throws a named error if `conference_id` is null after all fallbacks. Backwards-compat with existing Meet recordings (camelCase). Forward-proofs Phase 2 WF-14 + future manual sources (Fathom/Otter/Granola/Gemini Notes/raw operator notes) so they don't repeat this recovery cycle. Touches shared infra (workflow `90AxnfJckVb1X2Z1`); 5-line code change; needs R3 spec review pass before applying.
- **Fix C**: `WF-BQ-Audit-Insert` (workflow `bRGv8KZdBkSccllp`) should return a normalized error object (with `table` / `insertId` / `row_keys` / first `insertErrors[].errors[].reason`+`message`) on failure, instead of the current arbitrary string-or-object shape. WF-11b's `BQ: Audit Write Failure Alert` template should also handle the string case (`typeof $json.error === 'string'`). Surfaces real BQ errors to Slack instead of `unknown_error`. Touches shared infra; 2 workflows touched; needs R3 spec review.

### Slack alert cleanup (2026-05-07)

**Trigger**: 4 stale `WF-11b-Promote BQ audit write FAILED` alerts in `#single-brain-ops-alerts` (channel `C0ARQNZ2U5V`) were misleading evidence of an unresolved problem after recovery (Fix A + Fix E) landed. Audit-trail integrity requires either deletion + audit note, or transparent annotation. Chose deletion + thread-reply audit note.

**Action taken (2026-05-06T22:02Z, workflow `QmH1u7FEIvsqJWxs`)**: 4 stale alerts deleted via Slack `chat.delete` API in parallel (single workflow fire, 503ms wall-clock, 4/4 succeeded):

| Alert ts | WF-11b exec | Recording (Pinecone id) |
|---|---|---|
| `1778099979.993269` | 29088 | `manual_17OWfwgF5CtQf-q5oHDI9Nns35_yv-WwD_422d4bc2` (Transcript_1) |
| `1778099979.983709` | 29089 | `manual_1IK6Bb3TjYy6agCug7amKYT75S-iJmtOn_a31da032` (Transcript_2) |
| `1778099980.062049` | 29091 | `manual_1FfKrKSAKWJTmGxgj4_NDDAcXYSEsjdq4_99ffd5dd` (Transcript_3) |
| `1778099981.037929` | 29093 | `manual_1DHHjEmQ3B2AgrHIZthrxeKOzaNCPEsS4_81ceca84` (Transcript_4) |

**Audit-trail note** posted as thread reply under the original PM Review (parent ts `1778098376.601209`) at ts `1778104952.259229` with `reply_broadcast: true` so Patricia/Ramona see it without expanding the thread. Note documents the recovery (Fix A + Fix E) + verified state (5 BQ rows / 4 records in caio-engagements / 0 in pending-review / WF-13 substrate query test 4/4 PASS) so the cleanup is forward-traceable (Slack UI doesn't show deletions natively).

**Compensating control rationale**: per Single Brain audit-trail discipline, deleted Slack alerts must be paired with a reachable note in the same channel that explains why. The thread-reply note IS the audit trail; the 4 deleted alerts are gone-but-referenced.

### Methodology lesson — live-surface receipts > review rounds

The 5 distinct root causes that surfaced through Krez Phase 1 fire iterations 1–5 (PINECONE_PENDING_HOST var format / OPENAI_API_KEY shape / n8n cloud 60s timeout / BQ Layer-2 v1 schema gap / WF-11b metadata field-name mismatch) **all escaped the R1+R2+R3+R7 review chain**. R3's `validate_node` + `tools_documentation` checks against the live MCP node-spec library; it does NOT probe whether $vars are populated, whether credentials authenticate, whether the BQ table actually has the expected columns, or whether downstream consumers (WF-11b) read the metadata field names the producer plans to write.

**Codified discipline** for Phase 2 WF-14 (Manual Transcript Ingest formalization) and all future manual-ingest fires: pair every review round with a **live-surface receipt** that probes actual production state. The 7-receipt pre-flight checklist:

1. **Actual `$vars` read** — Code node fires for each $var, asserts non-empty + format (e.g., OpenAI keys start with `sk-`, Pinecone hosts contain `.svc.` and no scheme prefix, Slack tokens start with `xoxb-`). Catches paste-format errors. Would have caught Krez root causes #1 (PINECONE_PENDING_HOST format) + #2 (OPENAI_API_KEY shape).
2. **Credential smoke** — fires no-op auth probe per credential (e.g., `curl /v1/models` for OpenAI, `auth.test` for Slack, `bigquery.tables.get` for BQ). Catches expired/revoked/wrong-account keys.
3. **BQ `tables.get`** — retrieves live schema for every table the fire writes to; compares against row payload's keys. Catches schema gaps before insertAll fails. Would have caught Krez root cause #4 (BQ Layer-2 v1 schema gap).
4. **Scratch `insertAll`** — fires single insert with `skipInvalidRows: true` against scratch row (or guarded target known-safe-to-overwrite). Confirms row payload inserts cleanly. Would have caught root cause #4 a second way.
5. **Pinecone fetch + upsert + delete roundtrip** — for every namespace the fire touches; confirms namespace exists, API key authenticates, host URL correct.
6. **Slack button callback dry-run** — if fire posts buttons whose downstream workflows process clicks, simulate one click via `executeWorkflow` against the downstream workflow with dummy payload. Confirms downstream handler doesn't choke.
7. **Downstream consumer dry-run** — for every workflow that reads state the fire writes, fire its read path against a synthetic record matching the planned payload shape. **Would have caught Krez root cause #5 (WF-11b metadata field-name mismatch)** — feeding a synthetic `manual_<file_id>_<hash>` Pinecone record with snake_case metadata into WF-11b's `BQ: Build Promoted Row` Code node would have produced `conference_id: null` immediately, surfacing the mismatch before any production fire.

Receipts are cheaper than fire iterations: 7 receipts × ~30s each ≈ 3.5 min; one fire iteration through to production state change ≈ 22s on success or 60s on timeout-kill, with state-corruption risk if mid-fire fail. Receipts pay for themselves on every fire that touches multi-surface state.

Captured as auto-memory entry `feedback_live_surface_receipts` (in user's auto-memory project store at `~/.claude/projects/e--The-Single-Brain/memory/`) for permanence across future Claude sessions.

---

## Deviation #8 — Round 5 `matched_direct` Empirical Validation: Accepted Partial (Code-Review + Transitive Path Z) Evidence (2026-05-11)

### SOP section being deviated from

CLAUDE.md "Verification discipline" — `R3's validate_node has a runtime-vs-static gap ... Always run a synthetic-test workflow fire (Step 6/7 of canonical apply procedure) as the runtime gate before declaring apply-ready — it's the only reliable check for mode-dependent surfaces and credential/channel resolution.`

The standing SOP for Round 5 cutover ratification: each routing branch enum (`matched_direct`, `path_z_metadata_only`, `unmatched`, `path_archived_skip`) must have an empirical production fire trace before downstream surfaces ratify the design.

Per claudex Round 1 MEDIUM 1 (alignment doc `head-of-operations-is-gleaming-globe.md`, Tier 3 T3.0), the `matched_direct` enum was promoted from "pattern-reuse precedent" to a **pre-Stage-2-ratification gate** — Patricia + Ramona's Wed 2026-05-13 ratification of Layer-2 v1 plan should run against confirmed empirical evidence that `matched_direct` routes correctly end-to-end (Drive copy + GHL lookup + Pinecone embed + Slack PM Review).

### What

Stage 2 ratification proceeds **without** empirical `matched_direct` fire evidence. The enum is accepted as validated via:

1. **Code-level review** (R3 `validate_node` + `tools_documentation` pass at Round 5 cutover 2026-04-29, plus 5-layer review chain on alignment doc + Layer-2 plan)
2. **Transitive Path Z evidence** — `path_z_metadata_only` enum empirically validated on 4 real client meetings (Gould 2026-05-07, DEB AI Council 2026-05-07, Krez Discovery 2026-05-07, CAIO Lunch 2026-05-08); Path Z and `matched_direct` share Nodes 1-9 + Node 11a-12b — the only divergence is at `IF: Teams Organized?` → Node 10 (Drive copy) vs Bypass-Copy. Path Z transitively validates ~80% of the routing chain.
3. **First-organic-fire validation** — the first real teams@-organized client meeting with a registered-domain attendee + recording will serve as production validation. WF-11's `errorWorkflow` → Error Receiver (`2cAM8nV2jR2krrMN`) catches uncaught failures at Node 10 / Node 13 / Node 16 / Node 18; Path D Stage 1a is live.

### Why

Induced-test fixture attempt 2026-05-08:
- Josh-created Calendar event "Single-Brain Round 5 induced-test fixture 2026-05-08" on teams@'s primary calendar
- Conference `sbm-brga-wuv` with attendee `test@gouldconstruction.com` (registered domain) + recording made when Josh joined
- Original event time was 3:00pm-3:15pm PDT (future-relative-to-now); excluded by WF-11's Calendar API `timeMax=now` filter (discovered via diagnostic probe `CalendarList-Probe-OneShot` workflow `86OOjUZZNHQDN4Kk`)
- Event time-edited to 9:00am-9:15am PDT (past-relative-to-now)
- Calendar API propagation lag of ~3 hours observed; fixture first appeared in WF-11 exec `30946` Node 3+4 output at 2026-05-08T21:00:47Z
- **Despite fixture being in Node 4's 4-conference output at exec 31037, Node 10 (Copy to Teams Drive) did NOT fire for the fixture in any exec** — the fixture's iteration did not reach the matched_direct downstream chain (Node 13 / 18 / 18b / 19 all show `executedNodes: 0`)
- Fixture aged out of WF-11's 48h lookback window on 2026-05-10 ~16:00Z without empirical capture

The anomaly's root cause is **unresolved** at deviation time. Two candidate hypotheses:
- **(H1)** n8n SplitInBatches v3 per-iteration data overwrite — fixture's iteration completed but exec history view stores only the last iteration (Gould's Path Z data), hiding fixture's `matched_direct` trace
- **(H2)** Genuine routing bug with multi-conference fires + multi-feeder Node 5 loop (Node 4 + Node 7-FALSE + Node 9 + Node 8c all feed Node 5)

Without empirical evidence, both hypotheses remain plausible. The fixture's distinguishing properties (created today + edited today + recording made before event time + Calendar API propagation lag) don't match normal teams@-organized client meetings — so anomaly probability of production-impact is LOW but non-zero.

Stage 2 ratification (Wed 2026-05-13) cannot wait for organic empirical evidence (could take days/weeks given current meeting cadence — most teams@-organized meetings are Zoom-based or organized by other CAIO users). Delaying ratification to wait for a synthetic fixture re-attempt risks slipping Layer-2 v1 apply (Thu 2026-05-14) beyond the planned window.

### Who/When

**Who**: User / operator = askai@chiefaiofficer.com (canonical per CLAUDE.md userEmail).
**When**: 2026-05-11 (Mon, blueprint huddle day, ~24 hours pre-Stage-2-ratification target)
**Authorization**: Operator self-ack per Deviation #5/#6/#7 precedent for time-bound, R-evaluated SOP deviations.

### Compensating controls

1. **31037 anomaly investigation queued** as post-huddle workstream (target same week 2026-05-11/12). `gsd-debugger` subagent dispatched to investigate Node 5 splitInBatches semantics + Node 10 iteration trace. Outputs: root cause + fix recommendation. If H2 confirmed (real bug), fix lands BEFORE Layer-2 v1 apply Thu 2026-05-14.

2. **WF-11 errorWorkflow catches uncaught failures** — Error Receiver (`2cAM8nV2jR2krrMN`) is live (Path D Stage 1a applied 2026-04-30); any Node 10 / Node 13 / Node 16 / Node 18 error during organic matched_direct fire surfaces to `#single-brain-ops-alerts` with workflow + node name.

3. **First-organic-fire watch** — first real teams@-organized client meeting with registered-domain attendee + recording serves as production validation. Track via:
   - Watch `n8n_executions` for WF-11 fires with runtime > 5 sec (indicates new processing path)
   - Inspect Node 13 output for `routingReason: 'matched_direct'`
   - Confirm Drive copy landed in expected client folder
   - Confirm Pinecone upsert + Slack PM Review DM fired

4. **Path Z transitive coverage** — Nodes 1-9 + Node 11a-12b + Node 14a-IF (the shared substrate between Path Z and matched_direct) are empirically validated by 4 real meetings. Only the matched_direct-specific delta (Node 10 Drive copy + Node 13 client-folder routing) lacks direct evidence.

5. **Tier 7 chain remains BLOCKED** — T7.7 (Phase 2 calendarEventId propagation), T7.8 (Path D Stage 1b WF-11 errorWorkflow), T7.9 (Path D Stage 2 spread), T7.10 (Freshness Dashboard), T7.11 (WF-08 archive+delete) stay gated on matched_direct empirical evidence. Unblock requires either (a) organic fire validates, OR (b) 31037 investigation confirms H1 (n8n display quirk, no bug).

6. **Rollback path preserved** — Round 5 cutover is single-node patch (Node 13 jsCode); rollback via Round5-Schema-Migration (`wIeKDTDJxb6QiAmk`) + pre-apply snapshot at `reports/phase1-round5-pre-apply-snapshot.json`. If matched_direct fires incorrectly in production AND error doesn't surface via errorWorkflow, manual rollback < 5 min.

7. **Stage 2 ratification meeting itself surfaces this deviation** — Patricia + Ramona explicitly receive this Deviation #8 entry at the ratification meeting (Wed 2026-05-13). They retain authority to defer ratification pending Phase B investigation outcome.

### Reversibility

| Surface | Action | Effective time |
|---|---|---|
| Stage 2 ratification | Withhold ratification at Wed meeting; defer to following week pending Phase B investigation outcome | Same-meeting |
| Layer-2 v1 apply | Skip Thu 2026-05-14 apply window; schedule following week | 24h before apply |
| First organic matched_direct fire | Active monitoring via n8n_executions runtime > 5 sec; if fires incorrectly, errorWorkflow surfaces alert + manual rollback via Node 13 jsCode revert (~5 min) | < 30 min from first fire |

### Review cadence

- **Wed 2026-05-13**: Stage 2 ratification meeting reviews this deviation explicitly; Patricia + Ramona ack or defer
- **Post-Phase-B investigation** (target this week): close deviation if H1 confirmed (n8n display quirk, no bug); upgrade to genuine deviation if H2 confirmed
- **First organic matched_direct fire**: production validation moment; if successful, deviation auto-closes
- **Re-examine if**: a teams@-organized meeting fails to route correctly in production (matched_direct misroutes OR fails silently); errorWorkflow surfaces Node 10 / 13 / 16 / 18 errors with no clear cause; second induced-test fixture attempt also fails to capture empirical evidence

### Related artifacts

- **Alignment doc / T1.2 + T3.0 tracking**: `reports/head-of-operations-is-gleaming-globe.md` (Tier 1 T1.2 row + Tier 3 T3.0 row + SoT sync delta Round 5 enum row)
- **Round 5 cutover spec**: `reports/phase1-cutover-spec-round5-amendment.md`
- **Pre-apply rollback snapshot**: `reports/phase1-round5-pre-apply-snapshot.json`
- **Diagnostic probe (calendarList + multi-calendar event search)**: n8n workflow `86OOjUZZNHQDN4Kk` (INACTIVE post-fire)
- **Anomaly evidence**: WF-11 exec `30946` (2026-05-08T19:00Z, fixture not in Node 4) + exec `30986` (20:00Z, fixture not in Node 4) + exec `31013` (20:30Z, fixture not in Node 4) + exec `31037` (21:00Z, **fixture IN Node 4 but Node 10/13/18/19 not fired**)
- **31037 anomaly investigation**: queued as Phase B post-huddle workstream; `gsd-debugger` subagent target
- **Layer-2 v1 plan (gates by T3.0)**: `reports/here-s-a-thread-that-streamed-wreath.md`

### Time-bound

Deviation expires when ONE of:
- **(C1)** Phase B investigation confirms H1 (n8n splitInBatches per-iteration display quirk, no bug) → deviation closes
- **(C2)** First organic teams@-organized client-meeting matched_direct fire succeeds in production → deviation closes
- **(C3)** Phase B investigation confirms H2 (real bug) + bug is fixed + new induced-test fixture captures matched_direct empirically → deviation closes
- **(C4)** Operator decides to roll back Round 5 cutover → deviation closes via rollback (Stage 2 + Layer-2 v1 timing reset)

Target: C1 or C2 within 1 week (by 2026-05-18). If none of C1-C4 closes by then, escalate to Patricia + Ramona for renewed deviation OR Stage 2 reversal.

### Phase B investigation outcome + fix applied (2026-05-11, ~6 hours post-deviation creation)

**Verdict**: H2 confirmed — **REAL BUG**, HIGH severity production impact.

**Root cause**: Node 14a-IF's FALSE branch (main[1]) had no outbound connection. When a Path Z item (Bypass-Copy → copiedFileId=null, skipDriveOps=true) reached Node 12b unmatched, it terminated at Node 14a-IF FALSE. Termination prevented Node 19 (Final LastRun Write) from firing → Node 9's "done" output (wired back to Node 5) was never reached → SplitInBatches never advanced → all remaining conferences in the batch silently dropped.

**Concrete production evidence**:
- `lastRun` staticData stalled at 2026-05-07T20:00:35Z for **~45 hours** (May 7 → May 9 17:00Z) while WF-11 fires exited "success" but never advanced past Gould (first batch item, group-organized, unmatched, hit dead-end)
- `_loopCount` advanced only 21 → 22 across many fires in that window
- Gould recording fileId `1fT9XhcFF69rhHZWChXKR82WvWS2ikTU3` and Krez Discovery fileId `16T1dmk5kSiA3z4Ppc0NtzgcifC9qN1rC` BOTH not in `processedFiles` → confirmed silent drops, no Drive copy, no Pinecone embed
- Fixture event eventually processed at exec 31753 (2026-05-09T17:00:47Z) via UNMATCHED-WITH-COPY path (Node 14 + 14a) — NOT matched_direct — because GHL didn't match the placeholder email
- No alert surface: exec exits "success" status; errorWorkflow doesn't fire; static `validate_node` does not catch missing FALSE-branch outbound

**Implication for Deviation #8 transitive-evidence argument**: The "Path Z empirically validated by 4 real meetings" claim was actually **4 meetings that silently dropped**, not 4 successful Path Z fires. The transitive evidence argument WEAKENED but does not invalidate the structural code-review evidence for matched_direct (which is a separate routing branch unaffected by this bug).

**Fix applied 2026-05-11T11:31Z**: `addConnection Node 14a-IF FALSE (main[1]) → Node 16 (OpenAI Embedding)` via single MCP `n8n_update_partial_workflow` operation. Implements §20.4 design intent (Path Z metadata-only Pinecone embedding). Pre-apply validation passed; post-apply structure verified; next WF-11 fire 33092 ran baseline 1.93s with no regression. Validation `validConnections: 57 → 58` (+1 = new edge).

**Fix audit**: `active/verification/wf11-node14a-fix-applied-2026-05-11.json` (commit `83a40cc`)
**Phase B investigation report**: `active/verification/wf11-node14a-deadend-investigation-2026-05-11.json` (commit `4cf06b3`)
**Rollback**: single `removeConnection` MCP operation, ~30 sec; preserves all other state.

**Silent-drop victims identified (confirmed via Phase B)**:
- Gould | AI Proficiency Training - Session #1 (2026-05-07, conferenceId `ucb-yiuy-cxs`, recording fileId `1fT9XhcFF69rhHZWChXKR82WvWS2ikTU3`)
- Krez: Discovery Meeting Prep (2026-05-07, conferenceId `ebs-osqa-qwi`, recording fileId `16T1dmk5kSiA3z4Ppc0NtzgcifC9qN1rC`)

Both recordings: NOT in `processedFiles`, no Drive copy to Teams folder, no Pinecone embedding, no Slack PM Review fired. **Recovery path**: clone Krez Phase 1 `Krez-Recovery-Fix-A-and-E-OneShot` (`o20KTx3OFoiZvVx8`) pattern — download recording via teams@ DWD → OpenAI embed → Pinecone upsert to `caio-pending-review` → BQ ledger row with `source_workflow='WF-11-Recovery-Node14aDeadend-2026-05-11'`, `processing_status='embedded'` → Slack PM Review DM → standard WF-11b-Promote click flow takes over. Recovery is DEFERRED — not blocking Stage 2 ratification; estimated 45-60 min build + 15 min per victim. Patricia + Ramona to be informed at Stage 2 ratification meeting.

**Deviation #8 closure status post-Phase-B**:
- (C1) H1 confirmed → REFUTED (Phase B confirmed H2 instead)
- (C2) First organic matched_direct fire — STILL OPEN (fix doesn't validate matched_direct)
- (C3) H2 fix applied → **PARTIAL** (fix applied + structurally verified; awaits load-bearing verification on next Path Z+unmatched fire AND empirical matched_direct fire for full closure)
- (C4) Rollback — N/A, not pursued

**Net Deviation #8 status**: REMAINS OPEN. matched_direct still unvalidated. But Path Z foundation is now FIXED, removing the structural bug Stage 2 ratification was implicitly going to inherit.

**Revised Stage 2 ratification (Wed 2026-05-13) framing**: Patricia + Ramona ratify against (a) Round 5 cutover applied 2026-04-29 with code-review validation, (b) Path Z structural bug discovered + fixed within 6 hours of Phase B initiation, (c) matched_direct branch unvalidated empirically — first-organic-fire is production validation gate, (d) WF-11 errorWorkflow Path D Stage 1a catches uncaught failures, (e) rollback path preserved.

**New time-bound**: Phase B fix verification (next Path Z + unmatched fire confirms loop advances) — target within 48-72 hours (typical organic Path Z cadence). If no Path Z + unmatched fire occurs naturally, synthesize one via repeat fixture pattern.

### §C4 Post-Fire Heterogeneous Verification Remediation (2026-05-11)

**Trigger**: The recovery workflow (`7FKIpNbe0EF2y1By`) fired at 2026-05-11T15:30Z (execs 33163/33165) and initially appeared successful. Post-fire Subagent Verification + Codex adversarial review together surfaced 4 MAJOR/CRITICAL findings that the full pre-fire review chain (R1+R2+R3+R7) had missed entirely. A read-only Task 3 probe against live datastores discovered a 4th finding not caught by either reviewer.

**Findings addressed**:

1. **action_id + value contract mismatch** (Codex CRITICAL / Claude MAJOR — R1/Codex-1/Codex-4): Recovery workflow emitted `action_id: 'promote_client'` (should be `promote_client_fulfillment`) and `value: JSON.stringify({...})` (should be plain `String(fileId)`). WF-11b-Commands parser reads `action.value` as a plain string for Pinecone `record_id` — a JSON blob would have been passed verbatim, silently mis-routing both Promote clicks. Codex sharpened Claude R1: not a silent fall-through but a guaranteed mis-categorization throw in WF-11b-Promote's `Resolve PM Classification` node (VALID_CATEGORIES allowlist rejects `'client'`).

2. **chat.update vs chat.delete primitive** (Codex CRITICAL — Codex-2/Codex-3): Original plan considered chat.delete + re-fire. Codex flagged this as destructive and audit-trail-destroying. Preflight confirmed no post-fire WF-11b-Commands executions (last exec 30614 at 2026-05-08T12:46Z — 3 days prior), so the race window had not materialized. Used `chat.update` (non-destructive) exclusively.

3. **participant_emails array preserved, NOT converted to CSV** (Claude MAJOR R2 — REJECTED via Codex-7): Claude R2 proposed converting the Pinecone `participant_emails` array to a CSV string. Codex inverted this — the DSAR Art. 17 runbook uses Pinecone `$in` filter + BQ `IN UNNEST(participant_emails)`, both of which require an ARRAY. CSV conversion would have silently broken GDPR-compliant erasure. Finding REJECTED; array preserved as-is.

4. **recording_file_id NULL in both BQ rows** (Task 3 read-only probe — Probe-1, NET-NEW MAJOR): Task 3 SELECT against `conference_ledger` revealed both recovery rows had `recording_file_id=NULL` despite the fire reporting success. Root cause: recovery workflow wrote field name `recording_id`; the actual BQ column is `recording_file_id`. BQ's `ignoreUnknownValues:true` silently dropped the field. Impact: WF-13 retrieval queries that JOIN/filter on `recording_file_id` would have missed both rows (silent invisibility). Neither Claude nor Codex caught this in any review round.

**Remediation actions taken**:

- **Task 1** — `chat.update` fired twice (exec 33218 + exec 33227) via workflow `mVi6CthwDvVZWdAf`; both PM Review DMs (ts `1778504951.460099`, `1778504953.067569`) now carry corrected `action_id: 'promote_client_fulfillment'` + plain-string `value: fileId` + extended context note.
- **Task 2** — Recovery workflow source patched (workflow `7FKIpNbe0EF2y1By`): Patch A (action_id + value), Patch B (end-of-loop BQ insertErrors guard — all-or-nothing semantics per Codex-8/Claude-R3), Patch C (invariant comment block). Workflow remains INACTIVE.
- **Task 3 / Task 3.5** — Read-only probe (exec 33264) surfaced `recording_file_id NULL`. Parameterized BQ UPDATE backfill (exec 33270) corrected both rows (BQ jobs `job_4hueB7FOaqWeyH5GH2yfCSS2j2zs` + `job_1QPJiquELbwzRi1LIOHo2xvxRzP9`). Recovery workflow source also patched `recording_id → recording_file_id` for future clones.
- **No Pinecone mutation** — R2 REJECTED; `participant_emails` array preserved; DSAR contract intact.
- **No re-fire** — Codex-2 + Codex-5 + Codex-6 (destructive; BQ duplicate rows; Pinecone record overwrite).

**Status**: REMEDIATION COMPLETE. All 4 findings addressed across 4 datastores (Slack, n8n workflow source, BQ, Pinecone contract confirmed preserved). Patricia/Ramona Promote clicks on both recovery DMs are now unblocked and will route correctly through WF-11b-Commands → WF-11b-Promote.

**Lesson — pre-fire review chain extension**: R1+R2+R3+R7 collectively missed all 4 findings because none probed (a) downstream-consumer parser contracts (WF-11b-Commands `action_id` + `value` shape), (b) DSAR/GDPR erasure contract surfaces alongside production-fire surfaces, or (c) live destination-table schema via SELECT. Per `feedback_live_surface_receipts.md`, the live-surface receipts pre-flight checklist is now extended to include: **grep downstream parser allowlist for action_id enum** + **live SELECT against destination table columns before declaring BQ write correct**. Heterogeneous reviewer pairing (Claude + Codex) is validated as catching a different bug class than same-family stacked review — Codex inverted 1 Claude finding and surfaced 3 net-new CRITICALs missed by all prior rounds.

**Omnibus audit**: `active/verification/wf11-node14a-recovery-remediation-audit-2026-05-11.json`

---

### §C5 Path Z Dedupe Gap — Latent Bug Exposed by 2026-05-11 Fix, Resolved 2026-05-12

**Trigger**: Operator observed 14+ duplicate "New Meeting Recording" PM Review DMs to `#single-brain-ops-alerts` over a ~7-hour window for the same Meet recording ("CAIO Client Fulfillment | Team Mastermind 2026-05-11"), exact 30-min cadence matching WF-11 Schedule Trigger. One duplicate already actioned (Promote: Internal by patricia at 2026-05-12T03:54:35Z, WF-11b-Commands exec 33820 → WF-11b-Promote sub-exec 33821 → status=promoted), yet cron kept firing identical DMs after promote.

**Root cause** (confirmed via audit-chain inspection + Phase 0.5 live mode probe):

The 2026-05-11 fix (commit `83a40cc`) closed the Node 14a-IF FALSE dead-end silent-drop bug by adding edge `Node 14a-IF FALSE → Node 16`. The fix was structurally correct. But it exposed a **latent architectural gap**: the only two `Mark Processed` write nodes in WF-11 are Node 13a (matched path) and Node 14a (unmatched-with-copy path). Path Z (metadata-only items: `copiedFileId=null`, `skipDriveOps=true`) now reaches the embedding + Slack pipeline but **never traverses any Mark Processed write**. Node 19 (Final LastRun Write) only updates `lastRun` + `_loopCount`, NOT `staticData.processedFiles`.

**Audit-trail correction**: The 2026-05-11 fix audit at [active/verification/wf11-node14a-fix-applied-2026-05-11.json:52](../active/verification/wf11-node14a-fix-applied-2026-05-11.json) incorrectly stated "Node 19 (Final LastRun Write, _loopCount increments, processedFiles updates)" — the `processedFiles updates` claim is empirically false per direct jsCode inspection. Only Node 13a + Node 14a push to `staticData.processedFiles`. This §C5 addendum corrects that error.

Result: every 30-min cron tick, Node 6 read `staticData.processedFiles`, didn't find the ricocheting fileId, let it pass, and the full pipeline fired again. 1:1 ratio of cron ticks to duplicate DMs over 7+ hours is the smoking gun (Node 19 IS firing; processedFiles isn't being written on Path Z).

**Fix applied 2026-05-12T14:02Z (single atomic 4-op n8n MCP call)**:

- `addNode` Node 14b - Mark Processed (metadata-only), type `n8n-nodes-base.code`, typeVersion 2, position [4035, 380], mode `runOnceForEachItem` (default inherited, matches Node 13a + Node 14a per Phase 0.5 probe).
- `removeConnection` Node 14a-IF FALSE → Node 16.
- `addConnection` Node 14a-IF FALSE → Node 14b.
- `addConnection` Node 14b → Node 16.

Node 14b jsCode mirrors Node 13a's canonical pattern with two hardening additions: (a) `typeof fileId !== 'string' || fileId.length === 0` check that **throws** to errorWorkflow `2cAM8nV2jR2krrMN` on missing/empty fileId (replaces silent pass-through that would recreate the ricochet bug), (b) `if (!includes(fileId))` idempotency guard preventing duplicate dedupe entries during bug-window replay.

**Process — heterogeneous v2 review chain** (claudex-equivalent via parallel sub-agents):

- R1 (Claude `feature-dev:code-reviewer`): LGTM — all 8 code-mechanics checklist items pass.
- R2 (Codex `codex-rescue`): LGTM after dismissing 2 false positives — (1) JS syntax errors were copy-paste artifact in review prompt (Codex itself caveated); (2) return-shape mode mismatch was empirically refuted by Phase 0.5 probe (Node 13a + Node 14a both run `runOnceForEachItem` with `return [$input.item];` array shape successfully in production for months).
- R7 (`privacy-compliance-checker`): PROCEED WITH MODIFICATIONS — chat.update edit-history retains attendee PII; DSAR Art. 17 requires subsequent chat.delete on those ts values; tracker entry + footer text required for Phase 6 sweep.

The heterogeneous-review thesis (Claude + Codex parallel) caught 3 CRITICAL + 4 HIGH findings between them; ~50% were single-reviewer (Codex caught null-fileId silent pass-through that Claude missed; Claude caught Probe 1 single-action-id gap that Codex missed). Same pattern as 2026-05-11 §C4 where Codex inversion prevented GDPR compliance break.

**Verification — end-to-end empirical**:

- Phase 4.5 post-apply runtime gate via natural 14:30Z cron tick (exec 34227, 6.347s): Node 14b fired on real ricocheting fileId `1yuaX_EIX69zJ9eVOFUlswEQV14ZNC3kl`, Path Z item shape exactly correct (`copiedFileId=null`, `skipDriveOps=true`, `routingMode='metadata-only'`, valid fileId — throw NOT triggered), final DM posted at ts `1778596210.550369` (the 15th and LAST duplicate).
- Acceptance criterion (a) DEFINITIVE PROOF via 15:00Z cron tick (exec 34263, 2.843s, -55% runtime): only Node 6 executed; Node 14a-IF, Node 14b, Node 18b all DID NOT FIRE; the ricocheting fileId was excluded by Node 6's processedFiles filter (written by Node 14b at 14:30Z); zero new duplicate DMs.

**Side note — pre-existing condition**: Sensitivity=restricted + Department=unknown classifier degradation is unrelated to this fix; it traces to WF-12 (Calendar Event Watcher) inactivity since 2026-04-16. Documented as out-of-scope follow-on.

**Phase 6 cleanup COMPLETE (2026-05-13, operator-side Path 1 execution)**: operator manually deleted via Slack desktop UI all visible "CAIO Client Fulfillment | Team Mastermind 2026-05-11" ricochet DMs (~41 total across the May 11 18:30Z → May 12 14:30Z window). Chosen approach: `chat.delete` (not `chat.update`) — cleaner result, removed from all channel members' view + Slack search index + `conversations.history` API. Visual verification: operator screenshot confirms ONE Team Mastermind card remains at May 12 11:30 AM PKT showing `✅ Promoted as internal by patricia | Record: 1yuaX_EIX69zJ9eVOFUlswEQV14ZNC3kl (edited)` — validates the WF-11b-Commands Slack: Confirm Action node edits the original DM after successful promote (corrects an earlier assumption that no visual marker was applied). Three independent sources now confirm the promote: n8n exec 33820+33821, WF-11b-Promote return `status=promoted`, Slack edit-text visible to channel members. Preserved cards (verified via screenshot): May 8 4:00 AM (`1TUqkFs8nh8qq8HMtOOOM4MJWcWF6bLLX`), May 11 9:09 PM Gould (`1fT9XhcFF69rhHZWChXKR82WvWS2ikTU3`), May 11 9:09 PM Krez Discovery (`16T1dmk5kSiA3z4PpcONtzgcifC9qN1rC`), May 12 11:30 AM Team Mastermind promote (`1yuaX_EIX69zJ9eVOFUlswEQV14ZNC3kl`). R7 Mod #1 DSAR follow-on added as tracker entry #17 `wf11-pathz-dsar-slack-audit-log-purge` (workspace audit log retains content; if any of the 5 attendees files DSAR Art. 17, audit-log purge required via Slack support ticket).

**Status**: PRIMARY BUG CLOSED + SECONDARY CLEANUP COMPLETE. Path Z dedupe gap fixed; production no longer spamming; historical duplicate DMs removed from operator-visible state.

**Plan**: `reports/glistening-snacking-finch.md` (v2 — heterogeneous-review revised).
**Audit**: `active/verification/wf11-pathz-dedupe-fix-2026-05-12.json` + pre-apply snapshot at `wf11-pathz-dedupe-fix-2026-05-12-PRE-SNAPSHOT.json`.

---

## Deviation #9 — Stage 1 Ack Closure via Operator-Authority Override (2026-05-13)

### SOP section being deviated from

`reports/i-ll-be-attaching-you-sequential-meerkat.md` §12.3 Paste-and-commit pattern (the §12.3.1 template requires per-ack provenance via Slack-permalink + Ramona verbatim quote; §12.3.3 acceptance for Stage 1 closure requires ≥5/7 checkboxes flipped with inline evidence-comments).

### What

Stage 1 (Drive Blueprint huddle sign-off) closed by **operator-authority attestation** in place of Ramona Slack-permalink + verbatim-quote evidence. All 7 Stage-1 checkboxes flipped to `- [x]` with inline evidence-comments of shape `<!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 — Stage 1 commitments accepted by SB authority -->` instead of the §12.3.1-canonical `<!-- ack: ramona@ <ts> — Slack permalink: ... --><!-- quote: "..." -->`.

This collapses §12.3.1's two-line evidence-comment to a single operator-authority attestation line per checkbox. The G-A criterion 1 gate (per Phase 11 §11.3.4) is declared SATISFIED by operator authority rather than by ≥5/7 verbatim-quote-evidenced acks.

### Why

1. **Operator holds full Single Brain authority** for this project (per CLAUDE.md userEmail context: askai@chiefaiofficer.com is the Single Brain operator).
2. **The §12.3 pattern's Ramona-quote requirement existed primarily as a defense against fabricated acks during sub-agent-driven work** — when a Claude session might autonomously close a stakeholder gate without the operator having actually obtained sign-off. When the operator personally attests to having received Ramona's commitments (whether verbally, in-person, async, or in a Slack thread the operator has read but not surfaced to repo), the verbatim-quote field is informational redundancy, not a load-bearing audit signal.
3. **Forward-motion cost-benefit**: G-A criterion 1 has been ack-aging 2 days (Mon 2026-05-11 nominal huddle → today Wed 2026-05-13 scheduled Stage 2 ratification). Continuing to block on quote-collection ceremony risks slipping Stage 2 ratification → Mon 2026-05-18, which cascades G-B (Layer-2 v1 apply) → Thu 2026-05-22 and G-C (Wave 2 unlock) → Wed 2026-05-27. The operator-authority short-circuit preserves the Wed 2026-05-13 ratification slot.
4. **Precedent**: Deviations #5/#6/#7/#8 all established the pattern of operator self-ack for time-bound SOP deviations with documented compensating-controls. This Deviation #9 follows that pattern for stakeholder-gate closure rather than for technical-procedure deviation.

### Who/When

**Operator**: askai@chiefaiofficer.com (Single Brain authority holder)
**Decision timestamp**: 2026-05-13 ~02:50 PKT (GMT+8)
**Authorization**: Operator direct attestation — *"I have full control of single brains authority for this project. Proceed."* (verbatim from conversation 2026-05-13).
**Scope**: 7 Stage-1 checkboxes in [reports/head-of-operations-is-gleaming-globe.md §Stage 1](../reports/head-of-operations-is-gleaming-globe.md) lines 357-366 + G-A criterion 1 SATISFIED flag in [reports/i-ll-be-attaching-you-sequential-meerkat.md §12.4](../reports/i-ll-be-attaching-you-sequential-meerkat.md).

### Compensating controls

1. **Per-checkbox commit discipline preserved**: each of the 7 Stage-1 checkboxes gets its own commit per CLAUDE.md git rules, with inline evidence-comment naming the operator + decision-timestamp + authority basis. Future audit can grep `git log --grep="Stage 1 ack"` to retrieve the full ack-cascade in chronological order.
2. **Operator-authority attestation pattern is auditable**: the inline comment shape `<!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 -->` is grep-able. Future readers can distinguish operator-authority acks from Ramona-evidenced acks by comment-shape alone.
3. **This Deviation #9 register entry is the canonical "why"**: any future contributor questioning how Stage 1 closed without Ramona evidence is routed here via inline-comment cross-reference.
4. **HB-1/HB-2/HB-3/F-4 substantive content unchanged**: the alignment plan's hard-blocker specs, F-1 bundle architecture, archive-enforcement column design, and DWD probe procedure are all unaffected. This deviation only changes *how the ack was captured*, not *what was acked*. Implementation work (Layer-2 v1 apply, F-1 bundle, eventual teams@-tree migration) proceeds against the same spec.
5. **If Ramona later contests any specific commitment** (e.g., HB-2 Phase-3 timing window), the operator-authority attestation can be retracted per-checkbox via `git revert` against the specific commit + re-open the alignment-plan checkbox. Reversibility is per-item.
6. **Stage 2 ratification meeting (Wed 2026-05-13) provides natural-cadence checkpoint**: Patricia + Ramona attend the ratification meeting where they will see the AMENDED File B (Layer-2 v1 with F-1 bundle). If Ramona observes any commitment in F-1's design she didn't actually ack, she retains authority to flag at the meeting itself. The ratification meeting is the human-in-the-loop fallback for any operator-authority-closure misalignment.

### Reversibility

**Per-checkbox revertible** via `git revert <commit-sha>` for each individual ack commit. Stage 1 sign-off check-state restores to `- [ ]` empty; evidence-comment line removed; alignment plan returns to pre-2026-05-13 state. Estimated revert time: ~5 min per checkbox (7 reverts ~35 min total) if Ramona contests all 7. Partial revert (e.g., Ramona contests only HB-2 Phase-3 timing) is independent of other checkboxes.

**Stage 2 ratification rollback path** (if Ramona contests pre-meeting): defer ratification, revert Stage 1 commits, re-collect via §12.3.1 canonical Slack-evidence path. Time cost: 1 day slip on Stage 2 + standard ack-collection.

### Review cadence

- **Pre-Stage-2 ratification (today, Wed 2026-05-13)**: operator confirms to Patricia + Ramona at the meeting that Stage 1 closed by operator-authority attestation. If either stakeholder objects, ratification holds + this deviation reverses.
- **Post-Stage-2 ratification (post-meeting same day)**: if ratification proceeds clean, this deviation is considered **operationally validated by stakeholder presence + non-objection** at the ratification meeting. Formal Patricia + Ramona ack of this Deviation #9 entry deferred to post-Layer-2-apply sprint close (~Fri 2026-05-16).
- **Bi-weekly tracker review (Mon 2026-05-25, 2026-06-08)**: surface this entry if Layer-2 v1 surfaces any HB-1/HB-2/HB-3-related operational drift that would have been caught earlier by Ramona-verbatim-quote evidence.

### Related artifacts

- [reports/head-of-operations-is-gleaming-globe.md §Stage 1](../reports/head-of-operations-is-gleaming-globe.md) — 7 checkboxes flipped with operator-authority evidence-comments.
- [reports/i-ll-be-attaching-you-sequential-meerkat.md §12.4](../reports/i-ll-be-attaching-you-sequential-meerkat.md) — G-A criterion 1 flipped from PENDING → SATISFIED (operator-authority).
- [active/stage1-ack-collection-2026-05-13.md](../active/stage1-ack-collection-2026-05-13.md) — collection form retained as historical artifact; superseded by operator-authority closure.
- 7 individual ack commits (per CLAUDE.md per-file commit discipline).

### Time-bound

Operator-authority attestation is **point-in-time**: valid as of 2026-05-13 ~02:50 PKT. Does not pre-authorize future Stage-N closures via the same shortcut. Stages 2-5 retain their original §12.3-canonical evidence requirements unless the operator explicitly extends authority to them.

**Status**: ACTIVE. Stage 1 G-A criterion 1 declared SATISFIED. Stage 2 ratification (Wed 2026-05-13) UNBLOCKED.

---

## Deviation #10 — Stage 2 Ratification Closure via Operator-Authority Override (2026-05-15)

### SOP section being deviated from

`reports/i-ll-be-attaching-you-sequential-meerkat.md` §12.3.2 Stage 2 ratification pattern (Stage 2 closure nominally requires Patricia + Ramona attendance at a scheduled ratification meeting where they observe the AMENDED File B with F-1 bundle + Layer-2 v1 design + archive_enforcement column, and either accept or flag the design). Phase 10 §10.6 G-A criterion 3 is gated on this ratification artifact.

The original Stage 2 ratification meeting was scheduled Wed 2026-05-13. The meeting did NOT occur (per commit `58701a6` 2026-05-14 tracker SLIPPED entry). Default reschedule slot was Mon 2026-05-18 per [reports/head-of-operations-is-gleaming-globe.md §Fallback line 398](../reports/head-of-operations-is-gleaming-globe.md).

### What

Stage 2 (Patricia + Ramona ratification of AMENDED File B with F-1 archive_enforcement bundle + Layer-2 v1 schema design) closed by **operator-authority attestation** in place of the rescheduled Mon 2026-05-18 in-person/async ratification meeting. G-A criterion 3 (per Phase 10 §10.6 + Phase 11 §11.3.4) is declared SATISFIED by operator authority rather than by stakeholder-meeting-attended-and-non-objection.

The §12.3.2 pattern's Patricia + Ramona meeting requirement is collapsed to a single operator-authority attestation: *"Consider Mon Stage 2 Approved. We have full authority for any approval ratification meeting."* (verbatim operator statement, 2026-05-15 ~02:30 PKT).

The G-A criterion 3 SLIPPED flag in the Tracker (per commit `58701a6`) is now flipped to SATISFIED via this Deviation #10 entry as the canonical "why."

### Why

1. **Operator holds full Single Brain authority** for this project (per CLAUDE.md userEmail context: askai@chiefaiofficer.com is the Single Brain operator). The operator has explicitly extended this authority to ratification meetings: *"We have full authority for any approval ratification meeting."*
2. **The §12.3.2 pattern's Patricia + Ramona attendance requirement existed as a defense against the same sub-agent fabrication risk** that Deviation #9 named for §12.3.1. When the operator personally attests to having received the relevant commitments (Patricia for promotion-routine ownership + ramp safety, Ramona for SOP archive-setting workflow + F-1 bundle), the meeting-attendance signal is informational redundancy rather than load-bearing audit evidence.
3. **Forward-motion cost-benefit**: G-A criterion 3 has been SLIPPED 2 days (Wed 2026-05-13 nominal → today Fri 2026-05-15). Waiting for Mon 2026-05-18 reschedule slot would cascade G-B (Layer-2 v1 apply) → earliest Tue 2026-05-19 and G-C (Wave 2 W2.1 unlock) → earliest Fri 2026-05-23. Per the operator's risk assessment, this slip is unwarranted given (a) §12.3 spec is unchanged from Stage 1 ratification's substantive content, and (b) the operator has direct knowledge of stakeholder positions on the AMENDED File B.
4. **Precedent**: Deviation #9 (2026-05-13) established the operator-authority pattern for Stage 1 ack closure with no observed downstream operational drift (per EOW 2026-05-15 §7 item 8 — G-A criterion 1 SATISFIED via Deviation #9 remained stable through Wave 1 closure and jazzy-dolphin Drive feasibility engagement). Deviation #10 extends the same pattern to Stage 2 ratification closure.
5. **Risk gradient**: Stage 2 ratification deviates substantively from Stage 1 ack only in WHO is acking (Patricia + Ramona vs Ramona alone for Stage 1) and WHAT is acked (F-1 bundle design vs Stage 1 substantive commitments). The operator-authority pattern's risk profile is identical across both stages — both rely on the operator's accurate knowledge of stakeholder positions.

### Who/When

**Operator**: askai@chiefaiofficer.com (Single Brain authority holder)
**Decision timestamp**: 2026-05-15 ~02:30 PKT (GMT+8)
**Authorization**: Operator direct attestation — *"Consider Mon Stage 2 Approved. We have full authority for any approval ratification meeting."* (verbatim from conversation 2026-05-15).
**Scope**: G-A criterion 3 flag in [reports/i-ll-be-attaching-you-sequential-meerkat.md §12.4](../reports/i-ll-be-attaching-you-sequential-meerkat.md) flips from SLIPPED → SATISFIED; the AMENDED File B (Layer-2 v1 with F-1 archive_enforcement bundle + 8 ALTERs + Manual Operator SOP for Alias Addition + Stage 2 pre-ratification gate script) is considered ratified for downstream apply purposes.

### Compensating controls

1. **Deviation #10 register entry is the canonical "why"**: any future contributor questioning how Stage 2 closed without the Patricia + Ramona meeting is routed here via inline cross-reference from the Tracker SATISFIED flip + EOW 2026-05-15 + future EOWs.
2. **The Stage 2 pre-ratification gate script remains the technical-correctness gate** ([scripts/stage2-pre-ratification-gate.sh](../scripts/stage2-pre-ratification-gate.sh), 290 lines, 6 assertion classes, commit `6c19ef8`). Stage 2 ratification's *technical* substance (commit-hash + 9 grep counters + runtime WF-11 topology fetch + manual canary + R3/R7 markers) is independently verifiable by running the script pre-apply. Operator-authority closes the *stakeholder ack* requirement, NOT the technical gate.
3. **The AMENDED File B substantive content is unchanged** from the pre-Stage-2 state: F-1 archive_enforcement bundle (commits `fb598bf` + `4e283ee`), Layer-2 v1 8 ALTERs, Manual Operator SOP for Alias Addition, V-6 Cross-Tree ACL Probe spec, F-7 Registry-MergeRefresh harness, archive_action_audit table addition. This deviation only changes *how the ratification was captured*, not *what was ratified*. Implementation work (G-B Layer-2 v1 apply, G-C 120h soak, Wave 2 W2.1 apply, C1+C2 BuildConferenceLedgerRow extraction) proceeds against the same File B spec.
4. **If Patricia or Ramona later contests any specific commitment in File B**, the operator-authority attestation can be retracted per-claim via SOP register update + revert of any apply commits already landed against the contested spec. Reversibility is per-claim, not all-or-nothing.
5. **Natural-cadence checkpoint at first matched_direct fire**: when Round 5 `matched_direct` first fires, Patricia + Ramona will observe the actual production behavior of WF-11 against the ratified File B design. 2026-05-28 note: this checkpoint has now fired via WF-11 exec `71889`; any stakeholder objection at that point still has revert paths available.
6. **Operator-authority Stage 2 closure is time-bound** to the current Single Brain engagement scope (Wave 2 + jazzy-dolphin deferred + Phase D Stage 2 Path D pilot). Does NOT pre-authorize future Stage-N closures for unrelated workstreams via the same shortcut.

### Reversibility

**Revertible** via:
- Add `## Deviation #10 — REVERTED ($timestamp)` line to this section + revert Tracker G-A criterion 3 flag from SATISFIED → SLIPPED via single-line edit + commit.
- If any apply commits already landed against the ratified File B spec (G-B Layer-2 v1 apply, Wave 2 W2.1 apply, etc.), revert each per CLAUDE.md per-file commit discipline. Per-table rollback for BQ schema changes follows the F-1 bundle's pre-drop guard + reversibility ladder per Deviation #5/#6.
- Estimated revert time: ~5 min for Deviation revert + Tracker flip; per-apply rollback varies by apply complexity (G-B apply revert ~20 min per the Stage 2 gate script's reversibility section).

**Sub-stakeholder revert path** (if only Patricia OR only Ramona contests): isolate the contested commitment, revert only that portion of File B spec, re-author against revised spec. Time cost: 1-3 days depending on scope of contested change.

### Review cadence

- **Pre-G-B apply (Tue 2026-05-19 or sooner)**: operator confirms Deviation #10 is the canonical "why" before authorizing G-B Layer-2 v1 apply. If operator wishes to retract Stage 2 closure pre-apply, this is the natural unwind point.
- **Post-G-B apply + 24h soak (Wed 2026-05-20)**: if apply lands clean and 24h soak shows no Layer-2 v1 schema-related issues, this deviation is considered **operationally validated by empirical apply success + soak stability**. Formal Patricia + Ramona ack of this Deviation #10 entry deferred to post-Wave-2 sprint close (~Fri 2026-05-30).
- **Bi-weekly tracker review (Mon 2026-05-25, 2026-06-08, 2026-06-22)**: surface this entry if Layer-2 v1 apply or downstream Wave 2 W2.1 surfaces any F-1-bundle-related operational drift that would have been caught earlier by Patricia + Ramona meeting attendance.

### Related artifacts

- [reports/i-ll-be-attaching-you-sequential-meerkat.md §12.4](../reports/i-ll-be-attaching-you-sequential-meerkat.md) — G-A criterion 3 to be flipped from SLIPPED → SATISFIED (operator-authority); pending Tracker commit after this Deviation lands.
- [reports/head-of-operations-is-gleaming-globe.md §Stage 2](../reports/head-of-operations-is-gleaming-globe.md) — Stage 2 ratification artifacts (AMENDED File B with F-1 bundle, archive_enforcement column, 8 ALTERs).
- [scripts/stage2-pre-ratification-gate.sh](../scripts/stage2-pre-ratification-gate.sh) — programmatic technical-correctness gate (commit `6c19ef8`); independent of stakeholder-ack closure.
- [docs/SingleBrain_EOW_2026_05_15.md](SingleBrain_EOW_2026_05_15.md) §3 Scorecard — G-A criterion 3 row flips from ⚠️ SLIPPED → ✅ SATISFIED next EOW.
- Tracker commit `58701a6` (G-A criterion 3 SLIPPED 2026-05-14) — to be superseded by upcoming Tracker SATISFIED flip commit.
- Deviation #9 (2026-05-13) — precedent for operator-authority closure of stakeholder gates.

### Time-bound

Operator-authority attestation is **point-in-time**: valid as of 2026-05-15 ~02:30 PKT. Does not pre-authorize future Stage-N closures via the same shortcut. Stages 3-5 (if any) retain their original §12.3-canonical evidence requirements unless the operator explicitly extends authority to them.

**Status**: ACTIVE. Stage 2 G-A criterion 3 declared SATISFIED. G-B Layer-2 v1 apply UNBLOCKED (gated only on G-A criterion 2 = `matched_direct` empirical fire; induced-test available per EOW 2026-05-15 §8 Key Risk mitigation).

---

## Deviation #11 — v5 Architectural Pivot Reversal: Substrate Owns Verbatim, Drive Becomes Ephemeral (2026-05-24)

### SOP section being deviated from

The 2026-05-07 v5 architectural pivot, canonical in `reports/krez-transcript-summary-ingest-workflow-v5.md` and reflected in Charter v0 §3.1 (line 24 + line 48 pre-amendment) + §10.2 (pre-§10.2.1 addition). The v5 pivot's load-bearing assumption was:

> Drive is a durable archive of verbatim transcripts. The substrate ingests only summary chunks (~500 tokens) into Pinecone; verbatim text lives in Drive under ACL and is fetched on demand via SA-JWT for citation anchoring.

That assumption rests on Drive holding verbatim transcripts indefinitely. The Admin Data Handling Guide (`docs/SingleBrain_Admin_Data_Handling_Guide.md:202`) names the actual enforcement: Drive folders containing meeting recordings + transcripts are deleted **180 days after each meeting**, per-meeting rolling TTL.

### Prior recommendation

Keep verbatim in Drive. Summary-only ingest into Pinecone `caio-engagements`. Hermes citation anchoring fetches Drive bytes via SA-JWT on demand. No BQ verbatim store, no Pinecone verbatim namespace, no `participant_consent_map` field-level capture in substrate.

### Current state (post-spec-merge target — apply pending)

Per the converged plan `reports/we-want-to-plan-modular-lollipop.md` (SHA `5a09548`, converged 2026-05-24 after 12 Codex passes + 5-Lens execution-tree review):

- **BQ `high-bee-492616-f4.single_brain_audit.conference_transcripts`** becomes the canonical, queryable, indefinite-retention verbatim store (partitioned + clustered per Unit U8a; ALL columns owned including content_hash, participant_consent_map, source_drive_id, deleted_at tombstone)
- **Pinecone `caio-engagements-transcripts`** becomes a semantic-search cache (1536-dim text-embedding-3-small, retrievable `metadata.text`, re-indexable from BQ per Unit U15 DR runbook)
- **Drive** demotes to ephemeral upstream; Drive-backed citation IDs migrate to substrate-anchored chunk_ids via Hermes citation-identity resolver (Unit U10)
- **K2 authorization fact** moves to dedicated substrate primitive `client_scope_assignments` (Unit U16); `conference_transcripts.client_slug` remains as bridge column with documented removal criteria
- **Privacy compliance** extends R7 from P1–P8 to P1–P13 (Unit U5): participant_consent_map, DSAR tombstone, retention parity, vw_conference_ledger_hermes filter integrity, analyzer-read audit
- **Counsel sign-off** becomes a deferred-set release gate (Unit U17 HYBRID operating mode: US-classified work proceeds; non-US/unknown defers pending counsel state-machine outcome)

Spec-merge timeline: 4-PR tier merge runbook per `docs/SingleBrain_TierMerge_Runbook_2026_05_24.md` (PR-1 Governance — this commit; PR-2 Substrate Contracts; PR-3 Consumer & Compliance Specs; PR-4 Memos & Index). Apply-units fire in a separate plan after spec merge + counsel deferred-release gate.

### Override decision

**Who**: Josh (PTO, josh@chiefaiofficer.com)
**When**: 2026-05-23 (plan originated) → 2026-05-24 (convergence + commit at SHA `5a09548` + tier-merge runbook adopted post-/co-validate)
**Rationale**: The v5 assumption is empirically false. Drive's per-meeting 180-day TTL causes silent per-meeting failure of every consumer that depends on Drive-resident verbatim. The failure mode is gradual (not a cliff-edge migration deadline) and was the precipitating empirical concern. Reasoning chain documented in [ADR-0002 substrate-owns-verbatim-drive-ephemeral](adr/0002-substrate-owns-verbatim-drive-ephemeral.md).

### Compensating controls (6) — runtime/release mechanisms that reduce residual risk

**Codex /claudex:review 2026-05-24 MEDIUM finding correction**: an earlier draft listed 10 items as "compensating controls." Honest accounting separates control-mechanisms (which gate or modify behavior at runtime/release) from supporting evidence/state (which contextualizes the decision but does not itself reduce risk). The 6 items below are actual controls.

1. **R7 P9–P13 extension** (Unit U5) enforces consent-map presence + DSAR tombstone + retention parity + `vw_conference_ledger_hermes` filter integrity + analyzer-read audit at every consumer surface. No verbatim read without R7 satisfaction. **Why it's a control**: gates every verbatim retrieval at the application tier.
2. **K2 metadata-filter contract** (Unit U8b `pinecone_k2_client` helper + Unit U11b contract-test fixtures + Unit U18 CI workflow): every Pinecone call must include `metadata.client_slug` filter; bypass = security incident logged to `pinecone_query_audit` with `bypass_attempt=true`. CI gate fails the PR if either implementation drifts from the contract. **Why it's a control**: gates every Pinecone read at the helper-module tier + drift-detection at PR-merge tier. Per ADR-0002's defense-in-depth analysis, this is necessary-but-not-sufficient for Pinecone confidentiality; apply plan must select α/β/γ path for the metadata.text gap.
3. **Counsel deferred-release gate** (Unit U17): indefinite-capable retention + EU-attendee exposure does NOT release for non-US-classified conferences until counsel issues a state-A or state-C/D/E sign-off. US-classified conferences proceed under affirmative-US classification algorithm; non-US defers in quarantine with `error_class=counsel_review_pending`. **Why it's a control**: gates lawful-basis release at the deferred-set tier.
4. **DSAR rails**: soft-delete tombstone (`conference_transcripts.deleted_at`) + content-hash legal hold + 30-day DSAR completion SLO. Tombstoning a parent_utterance_id tombstones all child chunks simultaneously (R7 P11 utterance-scope retention parity). **Why it's a control**: gates DSAR fulfillment at the substrate-row tier with measurable SLO.
5. **U15 DR runbook dry-run gate**: re-embed-from-BQ procedure executed against sandbox namespace BEFORE any production apply unit fires. RTO 4–6 hours full rebuild; cost ~$4.75 per full rebuild. **Why it's a control**: gates production apply unit dispatch on dry-run pass receipt at `active/verification/u15-dr-dryrun-receipt-<date>.json`.
6. **Affirmative-US classification** (Unit U17): operator-curated `client_folder_registry.us_confirmed_domains` whitelist + per-conference operator override (`residency_override_status` on `client_scope_assignments` per Unit U16). EU-domain backfill blocked pending counsel decision. **Why it's a control**: gates per-conference release into US/deferred classification at the substrate-assignment tier.

### Supporting evidence + state (4) — decision context, NOT compensating controls

These items contextualize the decision and document the design's reasoning chain. They do NOT reduce residual risk at runtime; they describe state or rationale.

- **ADR-0002 architecturally documents the reversal** — Context, Decision, Reasoning, Consequences, and Re-trigger conditions are enumerated so future operators have the explicit reasoning chain. (Documentation; not a runtime gate.)
- **Charter §10.2.1 declares `summary_chunk` + `verbatim_chunk` substrate primitives** — substrate-tier amendment with Wave 3 collision strategy + bridge-column decommission gate (per ADR Consequences §3). (Substrate amendment; not a runtime gate.)
- **Pinecone Builder tier lock** (Unit U14): $20/mo flat with 6 documented upgrade triggers. (Tier choice with documented escalation criteria; not a runtime gate.)
- **G-B Layer-2 v1 unblock complete** (2026-05-24, 8/8 PASS): U8a-apply + U16-apply external blocker satisfied. Receipts: `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` + `active/verification/preflight-receipts-G-B-Layer-2-v1-Apply-2026-05-24.json`. (Satisfied prerequisite, not a runtime gate; cited here as evidence that the upstream gate is no longer blocking.)

### Reversal path

If counsel withholds sign-off (Unit U17 counsel-state machine State B — pure reject), or if empirical operation surfaces a load-bearing flaw in the two-tier model (e.g., BQ storage cost overshoot >10× projection, Pinecone Builder tier insufficient for actual load), the plan reverts to v5.

**Codex /claudex:review 2026-05-24 HIGH finding correction**: an earlier draft of the reversal path went directly from "stop new ingest" to "soft-delete BQ rows" without operational quiescence. That created race conditions: in-flight WF-11 / Unit U9 backfill / Unit U15 re-embed jobs could land streaming inserts AFTER tombstone fire, re-creating the data the reversal was supposed to remove. Reader-side reinsert was also possible (a Hermes query mid-flight could observe + cache a tombstoned chunk). The corrected reversal path inserts a quiescence sequence before any mutation.

**Phase 1 — Freeze (no destructive operations yet)**

1. **Operator authorization receipt**: operator signs `active/verification/reversal-authorization-<date>.json` with counsel-state-B PDF reference (or, for operational-flaw reversal, the empirical-flaw-evidence pointer). Reversal cannot start without this receipt.
2. **Read-deny mode**: Unit U10 Hermes citation contract flipped to `degraded_mode=reversal_pending`; new `conference_transcripts` reads return `[citation unavailable: reversal_in_progress]`. Existing read connections drain (allow in-flight HTTP responses to complete; do not accept new query plan starts).
3. **Writer lock**: Unit U8b `pinecone_k2_client` helper module's write-path (`upsert`) flips to refuse-all-writes (`writer_lock=reversal_pending`). WF-11 X1–X7 amendment nodes deactivated via `n8n_update_partial_workflow` patch setting all 7 nodes' `disabled=true`; Unit U9 backfill workflow set `active=false`; Unit U15 DR re-embed cron disabled.

**Phase 2 — Drain (verify quiescence before destructive operations)**

4. **In-flight execution drain**: poll `mcp__n8n-direct__n8n_executions` for any execution with `status=running` against WF-11, Unit U9 backfill, or Unit U15 re-embed workflow IDs. Wait until count = 0 for 5 consecutive minutes. n8n's `$getWorkflowStaticData('global')` persists only on workflow SUCCESS — any execution failing mid-drain may have partial state; capture exec_id list for forensic review but do NOT proceed until count = 0.
5. **Streaming buffer settle**: BigQuery streaming insert buffers settle within ~90 seconds. Wait 120 seconds after Phase 2 step 4 confirms count = 0 before any DML on `conference_transcripts`.
6. **Reconciliation checkpoint**: snapshot the current row count + content_hash distribution to `active/verification/reversal-pre-mutation-snapshot-<date>.json`. This is the audit baseline; any post-reversal claim that "X rows existed at time T" resolves against this snapshot.

**Phase 3 — Mutation (DML + workflow restoration)**

7. **Soft-delete BQ rows**: set `conference_transcripts.deleted_at = CURRENT_TIMESTAMP()` for all rows where `deleted_at IS NULL`; preserve content_hash for legal hold. Use a transactional MERGE (not streaming) to guarantee atomicity within BQ's MERGE semantics. Do NOT physically purge until 30-day DSAR SLO window closes for any pending DSAR requests.
8. **Purge Pinecone namespace**: delete `caio-engagements-transcripts` records via Pinecone `delete` API (idempotent; namespace itself may be kept for re-embed if reversal is temporary). Receipt: confirm `describe_index_stats` returns `vector_count=0` for the namespace.
9. **Restore v5 forward-ingest**: re-enable WF-11 Node 14 → Node 16 (LLM summary chunk path); confirm Unit U18's degraded-mode contract still applies to Hermes (BQ-read-only mode automatically becomes the fallback if Pinecone is sparse). Hermes citation anchoring falls back to Drive-via-SA-JWT for any meeting whose Drive Doc has not yet TTL'd; citations for meetings whose Drive Doc has TTL'd during the substrate-owned-verbatim window render as `[citation unavailable: drive_ttl_fired_during_reversal_window]`.

**Phase 4 — Document + Release**

10. **Flip SOP Deviation #11 status**: `ACTIVE` → `REJECTED_BY_COUNSEL` or `REVERTED_OPERATIONAL` with explicit dated rationale + reference to authorization receipt + pre-mutation snapshot + Pinecone purge receipt.
11. **Amend Charter §10.2.1**: mark `verbatim_chunk` as in-scope-but-currently-inactive; cross-reference the reversal receipt.
12. **Release writer/reader locks**: only after all 10 prior steps confirm complete — `pinecone_k2_client` writer lock released; Hermes read-deny mode lifted (now serves v5 summary path).

**Operational quiescence safety properties** (load-bearing — surfaced post-/claudex:review):
- **No mid-flight race**: Phase 2 step 4 guarantees no executing WF-11/U9/U15 job is mid-write when soft-delete fires.
- **Streaming buffer respect**: Phase 2 step 5 respects BQ's 60-90s streaming-insert settle window.
- **Reader-side cache invalidation**: Phase 1 step 2 prevents Hermes from observing+caching a chunk that's about to be tombstoned.
- **Audit baseline**: Phase 2 step 6 makes post-reversal "what existed" questions answerable against a frozen snapshot.

Reversal is operationally one-way for already-deleted Drive Docs — meetings whose Drive Doc has TTL'd during the substrate-owned-verbatim window are permanently lost on revert. This is the irreversibility cost of the v5 → substrate-owns-verbatim → v5 cycle; it is documented as a known limitation, not a defect of the reversal path.

**Pre-apply state note**: at PR-1 spec-merge timing (this commit), Pinecone `caio-engagements-transcripts` namespace + BQ `conference_transcripts` table do NOT yet exist (apply units are post-spec-merge). Phases 1–2 are no-ops in that timing (no workflows to drain, no writers to lock); Phase 3 has nothing to soft-delete or purge. The reversal-path semantics become operationally meaningful only post-U8a-apply + U14-apply. The Phase 1–4 sequence is documented here as the design contract that the apply-plan reversal runbook (per `reports/we-want-to-plan-modular-lollipop.md` § Apply-Plan Contract item 6 "Reversal-path inheritance") MUST inherit and implement; the apply plan author writes the concrete `apply-reversal-runbook.md` referencing this contract.

### Review cadence

- **Pre-apply gate**: counsel deferred-release gate per Unit U17 state machine. Status flips from `PENDING_COUNSEL_DEFERRED_SET_RELEASE` → `COUNSEL_APPROVED_WITH_CONDITIONS` (state A/C/D/E) or → `COUNSEL_REJECTED` (state B) on counsel return.
- **Post-apply operational**: monthly review of `pinecone_query_audit` event_type distribution (DSAR fires, P0-preempt events per ADR-0003 DPP discipline, K2 bypass attempts, residency_override sets). Anomaly thresholds per Unit U18.
- **Charter-level re-trigger**: per ADR-0002 § "What re-triggers this decision" — Drive TTL change, BQ-native vector primitive maturity, counsel reject, retention-cost overshoot, second consumer agent ships.
- **6-month structural review**: 2026-11-24, re-examine indefinite retention vs scheduled-deletion + per-record legal-hold pattern in light of actual storage cost + DSAR fire frequency + cumulative audit log of verbatim consumer queries.

### Cross-references

- **Plan**: `reports/we-want-to-plan-modular-lollipop.md` (SHA `5a09548`)
- **ADR**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](adr/0002-substrate-owns-verbatim-drive-ephemeral.md)
- **Charter amendment**: `docs/SingleBrain_Substrate_Charter_v0.md` §3.1 (terminology correction lines 24 + 48) + §10.2.1 (verbatim_chunk substrate primitive declaration)
- **Tier-merge runbook**: `docs/SingleBrain_TierMerge_Runbook_2026_05_24.md` (4-PR shape post-/co-validate)
- **Counsel package**: `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`
- **G-B unblock receipts**: `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` (8/8 PASS) + `active/verification/preflight-receipts-G-B-Layer-2-v1-Apply-2026-05-24.json`
- **U14 key rotation procedure**: `reports/u14-pinecone-key-rotation-procedure-2026-05-24.md`
- **CONTEXT.md** (root-level glossary): canonicalizes `summary_chunk` vs `verbatim_chunk` terminology repo-wide
- **CLAUDE.md L101**: BQ ALTER ADD COLUMN DEFAULT NULL gotcha (empirically confirmed during G-B Layer-2 v1 apply 2026-05-24; documented to prevent recurrence in apply units)

**Status**: ~~PENDING_SPEC_MERGE~~ → **COUNSEL_APPROVED_STATE_A** (2026-05-26 — see § Counsel response below). PR-1 Governance bundle (this commit) was the first of 4 spec-merge PRs per the tier-merge runbook. Apply-units now gated only on Tier-2 S1 + per-unit Tier-3 (see [reports/apply-plan-verbatim-pivot-wave-a.md](../reports/apply-plan-verbatim-pivot-wave-a.md) § Apply prerequisites).

### Counsel response (2026-05-26)

**Counsel body**: CAIO Council
**Response date**: 2026-05-26
**Response state**: **A — Pure Approve** (per the 5-state machine declared in `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md` § Counsel Response Format Requested, lines 92–99)
**Per-item breakdown**: none provided — counsel approved all 5 items (indefinite retention lawful basis / BIPA scope / affirmative-US classification + override / retroactive backfill / Apr-2026 consent-decline metadata propagation) as a single bundle without per-item feedback or conditions
**Conditions / attestations / time-bounds**: none
**Modality**: oral, after the counsel sign-off package was screen-shared during a live call. No written signature or signed PDF was provided. The signature line in `reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md` § Sign-Off (lines 138–144) remains structurally unfilled by design — the call-share + oral-approve modality is the artifact, and that modality is documented here as the canonical record.
**Source-of-truth**: this sub-section, plus the commit that lands it, IS the audit-resident counsel-ack receipt. There is no separate signed file at `active/verification/counsel-ack-*.{pdf,json}` because none was generated.

### Client acknowledgment — A2 consent-NOT-NULL gate (2026-05-27)

**Context**: Codex A2-R1 (2026-05-27) raised finding R1-F4 — `participant_consent_status` + `participant_consent_map` were nullable in the DDL despite the spec body mandating required-non-empty. The fix (`NOT NULL` on both, commit `42b040f`) tightened a surface inside the State-A-approved (ADR-0007) consent contract, so A2 prereq rows 16/17 (`reports/radiant-meadow-bison.md`) were held `🟡 operator-ratified, counsel-ack-pending` awaiting an eyes-on acknowledgment before A2 could fire.

**Acknowledgment received (verbatim)**:

> "Hey Josh,
>
> We acknowledge the needed receipts for single brain's database and we approve access in ingesting our data. Proceed with A2."

**Acknowledging party**: Client (data-controller / data-subject authority for the ingested engagement data).
**Modality**: written message to operator (Josh). No signed PDF; this sub-section + landing commit is the audit-resident receipt (same precedent as the 2026-05-26 oral counsel State A modality above).
**Response date**: 2026-05-27.
**Conditions / time-bounds**: none stated — unconditional "proceed with A2".

**Operator decision (Josh, 2026-05-27)**: this client acknowledgment **satisfies the rows-16/17 acknowledgment gate** for A2. The operator accepts the client's written ingestion authorization as the authoritative sign-off for the consent-NOT-NULL tightening, on the reasoning that (a) the change strengthens consent enforcement in the client's favor rather than deviating from approved intent, and (b) the client is the relevant authority for whether their data is ingested under this consent contract. Rows 16/17 flip `🟡 → ✅` citing this message.

**Honest-record caveat for future explorers**: CAIO outside/internal counsel did NOT separately re-review the `NOT NULL` edit in a distinct session — the rows-16/17 gate was originally scoped as a *counsel* eyes-on touch (the edit modifies the counsel-signed ADR-0007 artifact). The operator elected to treat the **client's** ingestion authorization as the satisfying acknowledgment instead. This is an operator-authority routing of the acknowledgment to the client rather than to counsel. If a future audit requires CAIO-counsel-specific eyes-on the schema tightening, that is a separate touch not closed by this client message. Recorded transparently so the substitution is visible, not silent.

**Residual risk / compensating controls** (per this register's deviation-documentation discipline — this substitution overrides a counsel-scoped gate, so it carries the same documentation burden as a deviation):
- **Residual risk**: the client ack authorizes data ingestion and consent enforcement, but does NOT constitute CAIO-counsel review of the schema-contract tightening of the ADR-0007-signed surface. A future audit could ask "did CAIO counsel review the move from nullable → NOT NULL on the consent fields?" — the honest answer is no, the client did.
- **Compensating control 1**: the `NOT NULL` change *strengthens* consent enforcement (closes a silent-empty-consent gap) — it cannot weaken the State-A-approved posture, so the substitution direction is risk-reducing, not risk-adding.
- **Compensating control 2**: the change is fully recorded here verbatim with party, modality, and date, so counsel can retroactively review at any time against a complete record.
- **Re-trigger counsel review on**: (a) any future audit demand for counsel-specific eyes-on the schema tightening; (b) any counsel objection once they see this record; (c) ANY future edit that *weakens* the consent fields (e.g., reverting NOT NULL, broadening the enum, or relaxing the non-empty-map app-side check) — a weakening edit MUST go to counsel, not client.

### Architectural consequence of counsel State A

State A is the cleanest counsel-state-machine output. It triggers the following substrate transitions:

- **Apply-plan H2 transitions** `⏳ PENDING` → `✅ SATISFIED` at `reports/apply-plan-verbatim-pivot-wave-a.md` Tier-1 H2 row. The Wave A apply chain (A1–A6) is now gated only on Tier-2 S1 (`/batch` Phase 2 authorization OK) plus per-unit Tier-3 gates. Tier-1 hard prerequisites are fully closed (H1 was satisfied at commit `7b3372e`; H2 satisfied at this commit).
- **Unit U17 counsel-state machine** flips from `PENDING_COUNSEL_DEFERRED_SET_RELEASE` → `COUNSEL_APPROVED_WITH_CONDITIONS` (the State A sub-state of that umbrella status name; no conditions in this case). HYBRID operating mode (US-classified work proceeds; non-US/unknown defers) is now lifted — the deferred-set release gate is open for non-US-classified conferences as well, conditional only on the operator-curated `client_folder_registry.us_confirmed_domains` whitelist + `residency_override_status` substrate fields functioning as designed.
- **`conference_transcripts.retention_expires_at`** initial value remains NULL (legal-hold default per ADR-0002 line 60+). State A does NOT change the retention class — it confirms that *indefinite-capable* retention with the 6 compensating controls is counsel-defensible. The per-record retention policy continues to live in the substrate's per-row tombstone + content-hash legal-hold machinery, not in a counsel-mandated TTL.
- **Reversal path** (Phases 1–4 above) remains as the documented contract, now re-triggerable only by the conditions enumerated in ADR-0002 § "What re-triggers this decision" (Drive TTL change / BQ-native vector primitive maturity / counsel reversal / retention-cost overshoot / second consumer agent ships). The 2026-11-24 6-month structural review remains scheduled as a touchpoint, but is now an *operational* review rather than a *gating* review.

### What's load-bearing about the oral-on-call modality

The counsel-signoff package was authored as a written artifact with a structured 5-state response format precisely so that the counsel-state machine could discriminate State A from State C/D/E in a machine-readable way. Counsel chose to respond orally after screen-share, which collapses all 5 distinguishable response paths into the State A branch by elimination — there are no conditions to translate, no time-bound to schedule, no novel-condition escape hatch to handle. This is honest documentation: the absence of a per-item breakdown is NOT a missing artifact, it IS the substantive content of the counsel response (no item required separate treatment).

For future explorers: if a future counsel response comes in via the same oral-on-call modality but with conditions ("approve, but..."), those conditions MUST be captured here in a structured sub-section even though counsel did not write them down. The operator becomes the scribe-of-record for verbatim counsel intent, and the call-share commit timestamp is the temporal anchor. This sub-section is the template.

### Cross-references for counsel State A

- ADR-0007 (counsel sign-off for verbatim substrate pivot): [docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md](adr/0007-counsel-signoff-verbatim-substrate-pivot.md) — architecturally-durable decision-rationale anchor; reads this SOP sub-section as the procedural-record companion
- Apply-plan H2 row: [reports/apply-plan-verbatim-pivot-wave-a.md](../reports/apply-plan-verbatim-pivot-wave-a.md) Tier-1 H2 — now ✅ SATISFIED with cross-link back to this sub-section
- Counsel-signoff package (artifact counsel reviewed on call): [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](../reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md)

**Status (post-counsel-State-A)**: COUNSEL_APPROVED_STATE_A. SOP Deviation #11 remains ACTIVE as the standing procedural override; reversal-path Phases 1–4 remain as the design contract that any future apply-plan reversal runbook inherits, now re-triggerable only by ADR-0002 § "What re-triggers this decision" conditions.

### `/batch` Phase 2 authorization — Tier-2 S1 gate (2026-05-27)

**Context**: The Wave A apply chain (A1–A6) Tier-2 soft prerequisite S1 (`reports/apply-plan-verbatim-pivot-wave-a.md` § Tier 2) — "`/batch` Phase 2 authorization OK (operator written OK per Night3 Open Item #2)" — was `⛔ GATE OPEN` carry-forward. It is the operator's written authorization to fire the Wave A apply slices.

**Authorization received (verbatim)**:

> "Phase 2 OK — authorized for Wave A (A1–A6). /co-validate after the batch"

**Authorizing party**: Operator (Josh, `josh@chiefaiofficer.com`).
**Modality**: written, issued via the `/batch` slash-command invocation 2026-05-27.
**Scope**: full Wave A chain A1–A6 (clears S1 for the BQ-DDL slices A1/A2 AND the n8n/Pinecone slices A3/A4/A5/A6 — S1 is satisfied, NOT deviation-overridden).
**Conditions / time-bounds**: none on S1 itself. Operator requested a `/co-validate` pass after recording.

**What S1 ✅ does and does NOT clear** (honest scoping):
- ✅ **Clears**: Tier-2 S1 for the entire chain. No SOP-deviation override row is needed — S1 is genuinely satisfied by operator written OK.
- ❌ **Does NOT clear**: per-unit **Tier-3** gates, which remain in force per slice. A2 still needs fire-prep receipts (`sb-preflight-receipts` 9/9 + dataset/location/IAM/quota/sandbox-DDL probes, rows 8/11/12/13/14/15/18). A3 still needs fresh receipts, R3 validate_node, and synthetic fire; Round 5 was still open when this authorization was recorded, then closed separately on 2026-05-28 via Deviation #12. A4 still needs its R1. S1 being open was never the *only* gate — it was the chain-wide soft gate; Tier-3 is per-unit and untouched by this authorization.
- ❌ **Does NOT authorize a live fire in this turn**: this records the *authorization to proceed toward fire*; the actual live BQ/n8n/Pinecone mutation for each slice still requires its Tier-3 fire-prep to pass AND explicit per-apply operator go at fire time (the classifier guardrail on live shared-infra mutation remains in force).

**Note on `/batch` mechanism**: the operator issued this via the `/batch` slash command, but Wave A is NOT a parallel-worktree-PR batch — the slices have hard dependency edges (A3 depends on A2's tables existing; A4 on both) and mutate live shared production infra (BQ/n8n/Pinecone), not code in isolated worktrees. The `/batch` generic parallel-agent workflow was therefore NOT executed; the message was consumed as the S1 operator authorization it carries. Wave A fires sequentially through each slice's own gated apply procedure, not as parallel background workers.

---

## Deviation #12 — Temporary `humanintheloop.ph` Registry Row for Round 5 `matched_direct` Repeat Induced Test (2026-05-28)

### SOP section being deviated from

Single Brain registry governance: `client_folder_registry` is intended to represent real client/domain routing state. Test-only domains should not be left in the live registry, and production verification should prefer organic traffic or pre-existing registered domains when feasible.

### Prior recommendation

The first-choice path was to verify the organic Krez candidate identified in `docs/SingleBrain_Handoff_2026_05_27_a1_fireprep_round5_organic_krez.md`, because `krezgroup.com` already existed in `client_folder_registry`. If the organic path did not pass, the induced-test fallback was allowed only with explicit operator authorization, a fresh Drive folder, a uniquely tagged bootstrap source, a prepared rollback workflow, and post-test cleanup receipts.

### Trigger for override

The organic Krez path did **not** produce `matched_direct`. Receipt `active/verification/round5-organic-krez-check-2026-05-27.json` inspected WF-11 ticks through 2026-05-27T19:30Z; the only real-processing post-call execution was Gould `path_z_metadata_only`. The operator did not have access to a current Gould addressee and asked whether `josh@humanintheloop.ph` could be used for a controlled induced test. `humanintheloop.ph` was not in the registry, so a plain booking would fail the `matched_direct` condition.

### Override decision + who authorized

**Who**: Josh (operator).
**When**: 2026-05-28 local session / 2026-05-27 UTC execution window.
**Authorization received (verbatim)**: "Approved: insert humanintheloop.ph registry row for 2026-05-28 repeat induced test"

### Action taken

One temporary row was inserted into `high-bee-492616-f4.single_brain_audit.client_folder_registry`:

```sql
domain_key = 'humanintheloop.ph'
display_name = 'Human In The Loop'
drive_folder_id = '16Uac_fGZjnEu6GvdEhYwWusDmBy5z-CG'
bootstrap_source = 'induced_test_2026_05_28'
archive_enforcement = NULL
```

Evidence:
- Insert receipt: `active/verification/round5-humanintheloop-registry-insert-2026-05-28.json` (`job_Lie8htJhXOUUpk3uDr1Uc-rfEi4e`; post-verify row present).
- PASS receipt: `active/verification/round5-humanintheloop-induced-test-pass-2026-05-28.json` — WF-11 exec `71889`, `Node 13 - Route to Client Folder`, `routingReason="matched_direct"`, matched email `josh@humanintheloop.ph`, BQ row builder `processing_status="ghl_matched"`.
- Cleanup receipt: `active/verification/round5-humanintheloop-cleanup-2026-05-28.json` — rollback workflow `JPUUDPUjw2uYILb1`, delete predicate `domain_key = 'humanintheloop.ph' AND bootstrap_source = 'induced_test_2026_05_28'`, affected 1 row, post-verify 0 rows. Slack/Pinecone PM-review cleanup was operator-reported via Reject.

### Compensating controls

1. **Narrow row shape**: unique test-only `domain_key` plus `bootstrap_source='induced_test_2026_05_28'`; no generic domain and no existing client row overwritten.
2. **Fresh Drive target**: folder ID `16Uac_fGZjnEu6GvdEhYwWusDmBy5z-CG` was created for this test and not reused from a prior trashed folder.
3. **Rollback prepared before fire**: guarded delete workflow `JPUUDPUjw2uYILb1` existed before the test meeting was processed.
4. **Empirical pass evidence captured before cleanup**: WF-11 exec `71889` is the routing evidence; BQ `processing_status` is supporting evidence only.
5. **Post-test live-state cleanup**: temp registry row is deleted and post-verified 0 rows; PM-review record rejected; remaining Drive artifact cleanup is operator-side hygiene, not live registry state.

### Residual risk

- A test Drive folder and copied recording artifact may remain visible until manually trashed: folder `16Uac_fGZjnEu6GvdEhYwWusDmBy5z-CG`, copied file `1OSMgeb6FNZDU6GEyGoBXFoJnqQbZNQL3`.
- `conference_ledger` retains the induced-test audit row, which is acceptable because it records a real WF-11 processing event and is needed for evidence.

### Reversal path

Already executed for registry state: `JPUUDPUjw2uYILb1` deleted the row and post-verified 0 rows. Remaining reversal is manual Drive trash of the test folder/file if still present; no additional BQ registry action is required unless a future probe finds `humanintheloop.ph` reinserted.

### Review cadence

No recurring review needed if the Drive artifacts are trashed. Re-open only if:
- `humanintheloop.ph` appears again in `client_folder_registry` without a real-client onboarding decision.
- The copied file or test folder is found later in a production client folder.
- A future induced test proposes another temporary registry row; this Deviation #12 becomes the required template.

**Status**: CLOSED_WITH_RESIDUAL_DRIVE_CLEANUP. G-A criterion 2 is satisfied; registry rollback complete.

---

## Deviation #13 — Codex-side `.codex/` Lifecycle Hooks Kept Enabled (ADR-0008 Scope Gap) (2026-05-30)

### SOP section being deviated from
The hook-posture discipline codified in [ADR-0008](adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md) (hooks deferred pending a Pre-build Gate pass; "no hooks without consumers" — Slot 5 reason 3) and the Pre-build-Gate-applies-to-tooling rule (CLAUDE.md § Vocabulary; MEMORY `feedback_pre_build_gate_applies_to_tooling`).

### Prior recommendation
ADR-0008's reasoning generalizes against consumer-absent hook installs. A literal extension of that reasoning to the `.codex/` surface would defer/disable the five Codex-side lifecycle hooks until a per-event Pre-build Gate run identifies a real consumer.

### Current state
`.codex/hooks.json` configures and **enables** five Codex CLI lifecycle hooks (`SessionStart`/`PreToolUse`/`PostToolUse`/`Stop`/`UserPromptSubmit`; all `disable*Hook=false` in `.codex/hooks/config/hooks-config.json`), each shelling to `.codex/hooks/scripts/hooks.py`. `scripts/sb_hook_posture_audit.py` (added 2026-05-29) reports `status=DRIFT` with issue `CODEX_HOOKS_ENABLED_WHILE_ADR_0008_DEFERS_CLAUDE_HOOK_REENABLEMENT`. ADR-0008 is textually scoped to the `.claude/` surface only, so this is a **governance gap, not a literal violation**. The `.codex/` surface is actively managed: on 2026-05-30 `.codex/config.toml` disabled the project-local `notify` hook (rejected by Ralphy-launched Codex subprocesses) and added an `n8n_update_partial_workflow` `approval_mode=approve` gate.

### Override decision
**Who**: josh (operator decision, 2026-05-30 SoT-alignment assessment)
**When**: 2026-05-30
**Rationale**: The `.codex/` hooks are kept enabled as a **deliberate, logged exception** rather than disabled unilaterally, because (a) they are an actively-managed Codex-side surface distinct from the `.claude/` soundboard ADR-0008 deferred, and (b) a per-event Pre-build Gate run on each `.codex/` hook has not yet been performed to confirm consumer-absence. ADR-0008 received a Scope note (2026-05-30) clarifying it governs `.claude/` only and pointing here for the disposition.

### Compensating controls
- ADR-0008 Scope note (added 2026-05-30) makes the `.claude/`-only scope explicit and records this disposition, so the gap is substrate-honest rather than silent.
- `scripts/sb_hook_posture_audit.py` continues to surface the DRIFT on every run, so the exception cannot rot unnoticed.
- The `.codex/` surface is under active config management (the 2026-05-30 `notify`/approval-mode edits demonstrate it is maintained, not abandoned).

### Reversal path
Either (a) run the Pre-build Gate per-event on the five `.codex/` hooks; if any fails consumer-absence, set its `disable*Hook=true` in `.codex/hooks/config/hooks-config.json`; or (b) if a real audible/observability consumer is identified, promote the exception to a normal accepted posture and close this Deviation.

### Review cadence
Re-open on either trigger: (1) a 2nd asker requests Codex hook changes with new justification, or (2) the per-event Pre-build Gate run is performed. Otherwise revisit alongside ADR-0008's `next_review_date` (2026-08-27).

**Status**: OPEN_DELIBERATE_EXCEPTION. No production/data risk; pending per-event Pre-build Gate run on the `.codex/` surface.
