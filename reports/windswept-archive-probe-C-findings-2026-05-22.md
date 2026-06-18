# Probe C Findings — n8n Executions Diff

_Generated: 2026-05-22 · companion to [windswept-archive-alignment-memo-2026-05-22.md](windswept-archive-alignment-memo-2026-05-22.md) §5_
_Slug: `windswept-archive-probe-C-findings-2026-05-22`_

## What I queried

Listed last 100 executions for each workflow via n8n MCP, `includeData: false`:

- WF-11 (`IVkTrwmXcpuGDu6J`) — 100 returned, cursor indicates more available
- PM's pipeline (`1CiiVHU70LtdM5qf`) — 100 returned, cursor indicates more available

Then pulled the error-mode detail for execution `43023` (the PM pipeline's first trigger failure).

## What I found (cuts against memo assumptions)

### Finding 1 — Volume asymmetry is enormous

**WF-11**: 100 executions in ~50 hours, all `mode: trigger`, all `status: success`, perfect 30-min cadence (every :00 and :30 UTC).
- Window: 2026-05-19T20:30Z → 2026-05-21T22:00Z
- Cadence: 100 fires / 50 hours = exactly 2 fires/hour
- Success rate: 100%

**PM's pipeline**: 100 executions but in a totally different shape:
- 5 trigger-mode fires in the 4-day window (one per Gemini email arrival)
- 1 manual-mode `success` and 1 trigger-mode `error` on 2026-05-19 morning
- 90+ manual-mode executions clustered on **2026-05-18 between 18:53Z and 20:24Z** (~1.5 hours of dev iteration)
- Of those 90+ manual executions: roughly half are `status: error`

**Interpretation**: The PM's pipeline went production on 2026-05-18 evening or 2026-05-19. Before that it was being iterated manually. After that it fires sparsely — once per Gemini email, which appears to be ~1-2/day.

Trigger-mode executions in detail:

| Execution ID | Time (UTC) | Mode | Status |
|---|---|---|---|
| 43023 | 2026-05-19T13:42Z | trigger | **error** (folderPrefix null) |
| 45453 | 2026-05-20T20:18Z | trigger | success |
| 45499 | 2026-05-20T20:52Z | trigger | success |
| 48206 | 2026-05-21T13:53Z | trigger | success |
| 49013 | 2026-05-21T18:48Z | trigger | success |
| 49445 | 2026-05-21T21:28Z | trigger | success |

So in 4 calendar days: 6 trigger fires, 1 failure, 5 successes. NOT "polls every minute and produces files constantly." This is **emerging-system volume**, not steady-state.

### Finding 2 — The PM team tried to expand the workflow, hit an error, and reverted (RESOLVED via workflow-shape probe)

**Sequence of events reconstructed from execution timeline + live workflow probe:**

- **2026-05-18 18:53Z → 20:24Z**: 90+ manual-mode executions, ~50% errors. Whoever owns the workflow was iterating on an expansion that added client-folder-routing logic INSIDE n8n (nodes named "Prepare Client Name" and "Check Client Folder Match" — neither in the PM's doc).
- **2026-05-19 13:42Z**: First real production trigger fire (exec `43023`). The expansion hit a bug — `folderPrefix is missing or null`. 14 items dropped on the floor.
- **Sometime between 2026-05-19 14:00Z and 2026-05-20 20:18Z**: The expansion was reverted. The live workflow (probed 2026-05-22) is back to the 6-node shape that matches the PM's doc exactly:
  ```
  When Email Arrives from Gemini → Extract Google Drive Links →
  Split Drive Links → Extract File ID and Type →
  Get File Metadata → Upload File to Meeting Recordings
  ```
- **2026-05-20T20:18Z onward**: 5 successful trigger fires, no errors.

**Implication**: The PM doc is **accurate to the current production state**. The 13-node error trace is the persisted snapshot of a previous version that no longer exists. n8n correctly stores the workflow shape AT execution time even after the workflow is reverted.

**This is the more important finding**: the PM team has just experienced exactly the kind of incident that Single Brain has built discipline for (Round 5 amendment pattern, SOP Deviation register, R3 validate_node gate, sb-preflight-receipts). They hit the production-error → revert pattern WITHOUT those tools, which is honestly impressive given the constraints, but also a strong empirical argument that the two teams operating on the same Drive surface would benefit from **sharing the discipline**, not necessarily merging the workflows.

Crossing this off as a separate drift; the empirical answer is "doc is accurate; pipeline is currently the 6-node shape; previous 13-node experiment was reverted."

### Finding 3 — The 2026-05-19 trigger failure was a real production miss

Execution `43023` fired on `gemini-notes@google.com` email at 13:42Z, ran for 75 seconds, and failed at "Check Client Folder Match" with `folderPrefix is missing or null`.

Upstream node "Prepare Client Name" emitted **14 items** (one per Drive link from the email, presumably). Sample:
```
item 0: {output: '{"isInternal": false, "clientName": "Asep Saepulloh"}', folderPrefix: null, fileId: ...}
item 1: {output: '{"isInternal": false, "clientName": null}', folderPrefix: null, fileId: ...}
```

So: client name was *resolved* for item 0 (Asep Saepulloh — note: this looks like a personal name, not a company name; possible PII leak into BQ if WF-11 also processes this meeting), but `folderPrefix` came back null for ALL items. That's a structural bug in whatever "Prepare Client Name" computes the prefix from — the LLM (or BQ lookup, or whatever it is) returned a clientName without a matching folderPrefix.

The downstream node correctly threw rather than silently propagating null. But the meeting did NOT get filed — those 14 items effectively dropped on the floor. **The PM's pipeline has at least one known production miss; it is not silent.**

### Finding 4 — Zero timestamp overlap between the two pipelines

WF-11 fires at :00 and :30 of every hour. The PM's pipeline fires at irregular times based on Gemini email arrival. Across all 6 PM-pipeline trigger fires, none happen within the same minute as any WF-11 execution. There is no race-condition collision window — they don't temporally overlap.

This **changes the dedup story** (D17 in memo): the risk isn't "they fire at the same instant and one wins"; the risk is "they process different copies of the same source meeting" — which is a logical collision, not a timing one.

## What this means for the memo's findings

The alignment memo §3 (the co-tenancy finding) is still correct in shape but needs scope corrections:

| Memo claim | Probe C reality |
|---|---|
| "Both pipelines write to the same Drive surface" | ✅ Still true (PM doc says folder ID `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`; WF-11 writes to teams@ root then per-client). Probe A still needed to confirm tree-level overlap. |
| "Two pipelines × one Drive folder × different classification logic" | ✅ True, but the PM's "different logic" is now ambiguous — n8n-side routing OR Zapier-side OR both |
| "PM pipeline has no audit-trail substrate (D14)" | ✅ True (no BQ writes visible in execution data) |
| "Routing-key authority mismatch (D15)" | ✅ True. The "Prepare Client Name" node uses an LLM-style output (`{"clientName": "Asep Saepulloh"}`) which is a free-text extract, not a per-conference grant |
| Volume comparison ("Meetings PM's pipeline processed but WF-11 didn't record" = co-tenancy size) | ⚠️ Smaller than implied. 5 successful PM trigger fires in 4 days. Maybe 5-10 meetings of co-tenancy total. |
| Urgency framing ("structural finding requiring Stage 3") | ⬇️ **De-escalated**. The PM's pipeline is new (≤4 days production). Approach 1 (recognize/document) becomes more defensible. |

## New finding (additive to D13-D18) — REFRAMED after workflow-shape probe

### D19. PM team is reinventing Single Brain discipline solo (without the tooling)
- **Drift**: Between 2026-05-18 and 2026-05-19 the PM team attempted a workflow expansion that added in-n8n client-routing nodes ("Prepare Client Name", "Check Client Folder Match"). They hit a `folderPrefix is missing or null` error on first production fire (exec `43023`, 14 items dropped). They then reverted to the 6-node shape that the doc describes. This entire incident has NO record in Single Brain's SOP Deviations register, NO entry in the Decision-Action Tracker, NO appearance in any handoff document.
- **Citation**: PM doc 6-node description (`pm-automation-doc-source.txt:141-153`) matches live workflow probe (2026-05-22) exactly. Execution `43023` errorInfo (2026-05-19T13:42Z, 13-node trace) is the persisted snapshot of the briefly-expanded version. SOP Deviations register has 10 entries, none referencing `1CiiVHU70LtdM5qf`.
- **Why it matters**: The two teams are independently re-living the same incidents and re-discovering the same disciplines. The PM team experienced what Single Brain would call an "R3 validate_node gap" + "live-surface receipts gap" (per CLAUDE.md gotchas) and resolved it the same way Single Brain would — by reverting to a known-good shape — but without the documentation/learning capture that turns each incident into substrate. This is the strongest argument yet for **Approach 1 with a handshake**: don't merge pipelines, share the discipline.

> Originally D19 was "PM doc is out-of-date." Workflow-shape probe refuted that. Reframed to the empirical finding that actually emerged.

## D17 Dedup-policy divergence — refined

Probe C strengthens this: execution `43023` produced 14 items (Drive links) from ONE Gemini email. So the splitting from email-to-links is working. But none of these 14 items appear in WF-11's `conference_ledger` (Probe B will confirm). So whatever meeting that email referenced is **invisible to Single Brain** even though n8n processed it (badly).

## Workflow-shape probe — COMPLETED 2026-05-22

`n8n_get_workflow(id="1CiiVHU70LtdM5qf", mode="structure")` returned:
- `nodeCount: 6`, `connectionCount: 6`, `active: true`
- Node graph matches PM doc §3 + §5 exactly: Gmail Trigger → HTML Extract → SplitOut → Code → Drive Download → Drive Upload
- No reference to BQ, no reference to `conference_ledger`, no reference to any Single Brain substrate
- No HTTP nodes — pipeline is pure n8n native (Gmail/HTML/Code/Drive nodes only)

**Conclusion**: PM pipeline is currently exactly what its doc describes. The 13-node anomaly in exec `43023` was a transient experimental state that has been reverted.

## Probe C decision matrix

Given Probe C alone (without A, B, D), the data already supports:

| Question | Empirical answer |
|---|---|
| Are the two pipelines colliding in the wild today? | **Not at the timestamp level**; logical collision possible but volume is tiny (~5 PM fires in 4 days) |
| How urgent is harmonization? | **Less urgent than the memo implied** — the PM's pipeline is new and may still be in shakedown |
| Has the PM's pipeline missed meetings? | **Yes, at least one** (exec `43023` on 2026-05-19) |
| Does the PM doc accurately describe production? | **No** — D19 shows the doc is out of date (6 nodes documented; ≥13 nodes live) |
| Should Stage 3 fire on D13-D16? | **Probably no, yet** — first resolve D19 by reading the live workflow, then re-evaluate |

## Adjustment to the original memo recommendations — POST-PROBE

The memo §6 originally recommended **Approach 2 (one-way reconciliation)** as a build of a new n8n workflow that ingests PM-pipeline files into BQ.

**Revised recommendation after Probe C + workflow-shape probe:**

**Approach 1.5 — Recognize + Handshake + Light Reconciliation**

1. **Recognize** (Approach 1 core): Add Deviation #11 to `docs/SingleBrain_SOP_Deviations.md`. Add a Tracker row capturing the co-tenancy as a deferral with `unblock_trigger: 2nd_asker` (volume re-evaluation) or `business_change` (PM pipeline scope-changes).
2. **Handshake** (the new bit): Have a 30-min conversation with the PM team. Share the SOP Deviations register, the live-surface receipts gate, the R3 validate_node pattern. Find out who owns `1CiiVHU70LtdM5qf` (PM doc §11 has empty owner fields — this is suspicious). Offer pairing on the next iteration.
3. **Light Reconciliation** (smaller than Approach 2): Instead of a brand-new n8n workflow, add a Probe-style scheduled query that runs weekly: count files in "Meet Recordings" folder vs `conference_ledger` rows for the same week. Emit one row to a small table or Slack message. **This is a 1-node n8n addition, not a 5-node workflow.**

**Pre-build Gate re-check on Approach 1.5's light reconciliation:**
- Q1 worth answering more than once? YES (weekly cadence)
- Q2 does the answer change as business changes? YES (PM pipeline volume will grow)
- Q3 more than one future asker? YES (Patricia + Ramona + substrate health)
- **All YES → passes.** But it's a smaller artifact than Approach 2 — defer building until handshake clarifies whether the PM team is moving away from this pipeline anyway.

**Volume re-calibration**: ~5 successful PM-pipeline fires in 4 days. At that rate, the co-tenancy is producing maybe 5-15 meetings/week of "ghost" data (recorded by PM pipeline, invisible to BQ). Probe B will confirm exact count.

---

_End Probe C findings · 2026-05-22._
