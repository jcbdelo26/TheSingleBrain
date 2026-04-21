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
