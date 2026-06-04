# A3 Splice-Point Drift — Codex /co-validate Disambiguation Package

**Slug**: `a3-splice-point-drift-codex-disambiguation-package`
**Created**: 2026-05-26 17:28 GMT+8
**Branch**: `feature/wf-11-meet-recording-sync`
**Trigger**: `sb-preflight-receipts` A3 fire 2026-05-26T09:24Z surfaced FAIL_SPLICE_POINT_DRIFT on Receipt #1
**Status**: decision applied 2026-05-27; closed by A3 receipt/clone/live-apply/targeted-smoke chain on 2026-05-28
**Type**: routing package + Codex prompt template
**Workstream**: Verbatim-Substrate-Pivot Wave A Apply (A3 amendment cycle)

---

## §0 — One-line summary

`reports/lustrous-cascade-otter.md` (A3 apply-plan, draft v1, commit `f5e5ed6`) and its base spec `reports/wf11-verbatim-ingest-amendment-spec.md` (U7, commit `7fdcf52`) both referenced the X1 input source as **`Node 10 - Calendar Lookup`** — a node that does not exist in live production WF-11 (`IVkTrwmXcpuGDu6J`, 47 nodes). Live WF-11's Node 10 is named **`Node 10 - Copy to Teams Drive`** (HTTP Request, Drive `files.copy`). The actual calendar lookup happens at `Node 3 - Calendar Events`. Codex disambiguation selected C2 post-route convergence on 2026-05-27; A3 v3 later added X0 source-context enrichment and was closed by the 2026-05-28 receipt/clone/live-apply/targeted-smoke chain.

## §1 — Scope of the drift (verified at A3 preflight time)

### Apply-plan `lustrous-cascade-otter.md` references (6 explicit + 4 indirect)

| Line | Reference | Mutation needed |
|---|---|---|
| 25 | "`verbatim_doc_id` from Node 10's calendar metadata" | Specify which existing node yields `verbatim_doc_id` |
| 28 | "`client_slug` MUST come from Node 10 `hermes_authorization.client_slug`" | Specify which existing node carries `hermes_authorization` |
| 32 | "X1 input wired from `Node 10 - Calendar Lookup`" | Replace with actual source node name |
| 66 | "WF-11 splice point identified: `Node 10 - Calendar Lookup` exists" | Update §2 row 14 to actual node name |
| 108 | "`Node 10 - Calendar Lookup` (or its canonical name; verify exact string) exists" | Update §3 Step 1a row 3 expected-state assertion |
| 122 | "`client_slug` MUST be sourced from Node 10 `hermes_authorization.client_slug`" | Update §3 Step 2 X4 spec |
| 195 | "`client_slug` matches Node 10's `hermes_authorization` lookup" | Update §4 acceptance criteria |
| 376 | Predicted-then-realized risk note (KI catalog) | Either delete (risk realized + mitigated) OR upgrade to "amendment landed" disposition |
| 395 | "Does the Step 2 atomic `update_partial_workflow` patch correctly preserve Node 10's existing outbound connection..." | Refresh in v2 §8 Codex review queue |
| 398 | "K2 enforcement at X4 + X6 sources `client_slug` from `hermes_authorization.client_slug`. If Node 10 has a transient lookup failure..." | Update §8 Codex review queue |

### U7 base spec `wf11-verbatim-ingest-amendment-spec.md` references (5 indirect, same drift class)

| Line | Reference | Mutation needed |
|---|---|---|
| 14 | "Nodes X1–X7 splice into WF-11 after Node 10 (post-calendar-lookup, pre-Slack-notify)" | Either correct to actual splice-point semantic OR clarify what "post-calendar-lookup" means in live topology |
| 26 | "Input: `verbatim_doc_id` from WF-11 Node 10 calendar event metadata" | Specify actual source node |
| 71 | "Input: chunk array from X3 + `conference_id`, `client_slug`, `call_type`, `meeting_date` from WF-11 Node 10" | Specify actual source node |
| 101 | "client_slug in the BQ row MUST be sourced from the WF-11 Node 10 `hermes_authorization.client_slug` lookup" | Specify actual node carrying hermes_authorization |
| 188 | "`client_slug` | Node 10 `hermes_authorization` | STRING | K2 authz fact; domain_key forbidden" | Update table row |

**Total mutation surface**: ~15 line-edits across 2 documents (apply-plan + base spec).

## §2 — Live WF-11 topology (ground-truth as of 2026-05-26T09:24Z)

Captured to: `active/verification/wf11-pre-X1X7-snapshot-2026-05-26.json`

**Linear chain at the relevant region (positions ~680→2440)**:

```
Node 3 - Calendar Events (httpRequest)              ← THE actual calendar lookup
  → Node 4 - Filter Meet Events (code)
    → Node 5 - Split Conferences (splitInBatches)
      → Node 6 - Get Recordings (code)
        → Node 7 - Has Recordings (if)
          → Node 8 - Build Items + Drive Token (code)
            → Node 8b - Skip External Org? (if)
              → Node 9 - Split Recordings (splitInBatches)
                → IF: Teams Organized? (if)
                  → Node 10 - Copy to Teams Drive (httpRequest)   ← THE actual Node 10
                    → Node 10a - Merge CopiedFileId (code)
                      → Node 11a - Extract External Emails (code)
                        → Node 11b - GHL Contact Lookup (httpRequest)
                          → Node 11c - Merge GHL Response (code)
                            → Node 12 - Aggregate GHL Match (code)
                              → Node 12b - Matched? (if)
                                → Node 13 - Route to Client Folder (code)   ← hermes_authorization layer
                                  → Node 13a - Mark Processed (matched) (code)
                                    → Node 16 - OpenAI Embedding (httpRequest)
                                      → Node 17 - Build Pinecone Record (code)
                                        → Node 18 - Pinecone Upsert (httpRequest)
                                          → Node 18a → Node 18b → Node 19
```

## §3 — The 4 candidate interpretations of X1 input source intent

> **Amended 2026-05-26T17:55 GMT+8 per Codex review thread `019e63b7-8c2c-7fa2-b128-7840862c54ef`**:
> - **Finding 3 (HIGH)**: Interpretation C's "2 fan-outs required for unmatched coverage" argument was incorrect — live snapshot shows `Node 14a-IF → Node 14b → Node 16` convergence (Node 14a false-branch dead-end fix per EOW 2026-05-15 line 73 + Path Z dedupe). Unmatched conferences ALREADY converge to embedding. Reframed C's scope below.
> - **Finding 4 (MED)**: Added Interpretation D (post-`Node 10a - Merge CopiedFileId`) — X1 may need the merged `copiedFileId` rather than raw Node 10 output. Snapshot confirms Node 10 → Node 10a is the canonical fan-out for `copiedFileId` propagation.

Codex must score these against U7 §X1 semantics ("Drive `files.get(alt=media)` for `verbatim_doc_id`"):

### Interpretation A — splice after `Node 3 - Calendar Events`

- **Argument for**: U7 says "post-calendar-lookup" → Node 3 IS the calendar lookup. Most semantically literal.
- **Argument against**: At this point in the pipeline there is NO `recording_file_id` yet (Node 6 fetches recordings; Node 10 copies them). X1 would have nothing to `files.get` against. **Likely-wrong because of data-availability**.
- **K2 status**: NO `hermes_authorization` available yet (Node 13 is where client routing happens). Would force quarantine on every fire.

### Interpretation B — splice after `Node 10 - Copy to Teams Drive`

- **Argument for**: After Node 10, `copiedFileId` is the HTTP response field from Drive `files.copy` — that's the Drive ID X1 needs for `files.get`. Most literal "after Node 10" reading.
- **Argument against**: K2 `hermes_authorization` is still not populated at this point — Node 13 routes after Node 12. Would force quarantine if X1 requires K2 at this stage.
- **K2 mitigation**: If X1 only does `files.get` (no BQ insert at X1), and X4 happens AFTER the K2 path joins back in, this works. Need to verify X4's wiring against the joined branch.
- **Note on B vs D**: Node 10 raw output ≠ what downstream consumers receive — Node 10a normalizes/merges before propagating. See Interpretation D below.

### Interpretation C — splice after `Node 13a - Mark Processed (matched)` OR equivalent post-route point

- **Original argument (REFUTED 2026-05-26T17:55)**: claimed splicing after Node 13 would require "2 fan-outs (matched + unmatched paths both need verbatim)" because unmatched conferences wouldn't get verbatim. **Live snapshot (lines 50, 105–110 of wf11-pre-X1X7-snapshot-2026-05-26.json) refutes this**: Node 14a-IF FALSE → Node 14b → Node 16 IS the convergence — unmatched conferences (where Node 14a-IF FALSE branch fires because no copiedFileId was produced) ALREADY converge to Node 16 embedding. The matched-route also flows to Node 16 via Node 13a. So Node 16 is the convergence point, not the divergence point.
- **Corrected scope**: splicing after Node 13a (matched) misses the unmatched-but-have-copiedFileId path (Node 14b → Node 16). To get K2-populated AND coverage-complete, the splice point must be at or after wherever K2 client_slug is available AND both routes have converged. Two sub-options:
  - **C1 (post-Node-13a only)**: matched-only coverage; unmatched conferences DO NOT get verbatim. Scope = 7 nodes + 1 fan-out. Acceptable IF the project decides verbatim is matched-only.
  - **C2 (post-convergence, before Node 16)**: full coverage; both routes splice in. Requires either 2 fan-outs (after Node 13a + after Node 14b) OR splicing AT Node 16's input edge before its existing connection. Scope = 7 nodes + 2 fan-outs OR 7 nodes + 1 fan-out at convergence edge.
- **K2 status (both C1 and C2)**: `hermes_authorization.client_slug` is populated at Node 13 — both sub-options have K2 satisfied for matched-route. For C2, the unmatched-route's K2 status needs explicit decision (likely "no client_slug for unmatched; route to quarantine with `error_class=k2_authz_missing_unmatched`").

### Interpretation D — splice after `Node 10a - Merge CopiedFileId` (NEW per Codex Finding 4)

- **Argument for**: Snapshot shows Node 10 → Node 10a is the canonical fan-out for `copiedFileId` propagation; Node 10a normalizes the Drive `files.copy` response into the merged shape downstream nodes (10a → 11a → 11b → 12 → etc.) consume. If X1's `files.get` needs the same shape downstream consumers see, splicing after Node 10a is more contract-stable than after raw Node 10.
- **Argument against**: K2 status is identical to Interpretation B (still no `hermes_authorization` until Node 13). Splice-point complexity is identical.
- **K2 mitigation**: Same as B — X1 does only `files.get`; K2 enforcement deferred to X4 after path-rejoin.
- **B vs D decision rule**: if X1 needs RAW Drive `files.copy` HTTP response shape → B; if X1 needs the merged-downstream-contract shape (what every node after Node 10a sees) → D. U7 §X1 spec doesn't disambiguate this — Codex review should surface which shape U7 implicitly assumes.

### Cross-interpretation comparison matrix

| Dimension | A (post-N3) | B (post-N10) | C1 (post-N13a) | C2 (post-convergence) | D (post-N10a) |
|---|---|---|---|---|---|
| `recording_file_id` available | ❌ no | ✅ yes (raw) | ✅ yes | ✅ yes | ✅ yes (merged) |
| K2 `client_slug` available | ❌ no | ❌ no | ✅ yes | ✅ matched only | ❌ no |
| Coverage (matched + unmatched) | full | full | matched only | full | full |
| n8n fan-out count | 1 | 1 | 1 | 1-2 | 1 |
| Connection-wiring complexity | low | low | low | medium-high | low |
| Rollback delicacy | low | low | low | medium | low |
| Likely-correct match to U7 §X1 intent | low | medium | low | medium-high | medium-high |

### 2026-05-27 Codex decision

**Selected interpretation: C2 — post-route convergence before `Node 16 - OpenAI Embedding`.**

Rationale:
- A and raw B/D cannot satisfy the K2 timing contract because `hermes_authorization.client_slug` is populated at `Node 13 - Route to Client Folder`, not at calendar lookup, raw `Node 10`, or `Node 10a`.
- C1 is K2-clean for matched conferences but intentionally drops unmatched coverage, which is narrower than the U7 forward-ingest intent.
- C2 preserves both live summary-path routes by adding fan-outs from `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)`, while leaving their existing `Node 16 - OpenAI Embedding` edges intact. Matched conferences can persist with K2-correct `client_slug`; unmatched or missing-authz conferences must quarantine at X4 without Pinecone write.

Applied amendments:
- `reports/lustrous-cascade-otter.md` v2 now names the two source fan-outs and updates operation counts, rollback, acceptance criteria, and review questions.
- `reports/wf11-verbatim-ingest-amendment-spec.md` now defines X1-X7 as a post-route-convergence branch and sources `client_slug` from post-route `hermes_authorization.client_slug`.
- `reports/we-want-to-plan-modular-lollipop.md` now supersedes the older "after Node 10" shorthand.

Remaining gate (updated 2026-05-28): rerun `sb-preflight-receipts` A3 against current v2/live infra. Receipt #1 already flipped `FAIL_SPLICE_POINT_DRIFT` -> PASS on the 2026-05-27 rerun; the independent blockers named in the original package have since moved: `radiant-meadow-bison` apply ✅ shipped 2026-05-27, `/batch` Phase 2 OK ✅ satisfied 2026-05-27, and Round 5 `matched_direct` ✅ passed in WF-11 exec `71889` on 2026-05-27T20:30Z. The live blocker is now fresh A3 receipt/R3/synthetic-test readiness, especially re-smoking the corrected Pinecone host/table/namespace state.

## §4 — Codex /co-validate prompt template

```text
Review the splice-point disambiguation for A3 apply-plan (lustrous-cascade-otter)
of the Single Brain verbatim-substrate-pivot Wave A apply chain.

The apply-plan currently references "Node 10 - Calendar Lookup" as the X1 input
source — this node does not exist in live production WF-11. Live snapshot at
`active/verification/wf11-pre-X1X7-snapshot-2026-05-26.json` confirms Node 10
is "Node 10 - Copy to Teams Drive" (httpRequest, Drive files.copy); the calendar
lookup is `Node 3 - Calendar Events`; hermes_authorization is populated at
`Node 13 - Route to Client Folder`.

Candidate interpretations of X1 input source semantic intent enumerated at
`reports/a3-splice-point-drift-codex-disambiguation-package.md` §3:

  A. splice after Node 3 (post-calendar-lookup, literal U7 reading)
  B. splice after Node 10 (post-copy-to-teams-drive; copiedFileId available)
  C1. splice after Node 13a only (post-K2-resolution; matched-only)
  C2. splice after route convergence before Node 16 (post-K2-resolution; matched + unmatched/quarantine)
  D. splice after Node 10a (merged copiedFileId shape)

Each interpretation has implications for:
  - data availability (recording_file_id, hermes_authorization.client_slug)
  - K2 enforcement timing (immediate vs late)
  - fan-out shape (1 vs 2 splice points)
  - unmatched-conference verbatim coverage (in vs out of scope)

For each interpretation, score:
  1. Semantic fit to U7 §X1 spec intent
  2. K2 contract robustness (which interpretation makes K2 violations least likely?)
  3. Connection-wiring complexity (n8n addConnection count + atomic-patch shape)
  4. Rollback delicacy (which is easiest to remove if A3 v2 needs reversal?)

Recommend ONE interpretation + rationale. Surface any 4th interpretation if the
3 enumerated do not cover the actual U7 intent. Reference U7 base spec
`reports/wf11-verbatim-ingest-amendment-spec.md` lines 14/26/71/101/188 for the
authoritative intent — note that the base spec ALSO carries the same drift.

Read the receipt JSON at `active/verification/preflight-receipts-A3-lustrous-cascade-otter-2026-05-26.json`
for the load-bearing finding details and ADR-0006 12th-asker provenance.

Hard rule: do not propose new nodes to make any interpretation work. The
disambiguation must select among existing WF-11 nodes as the X1 input source.
```

## §5 — Artifacts to attach to Codex /co-validate session

| Artifact | Path | Why |
|---|---|---|
| A3 apply-plan v1 | `reports/lustrous-cascade-otter.md` | Source of the drift |
| U7 base spec v1 | `reports/wf11-verbatim-ingest-amendment-spec.md` | Carries same drift; v2 must amend both |
| A3 preflight receipt JSON | `active/verification/preflight-receipts-A3-lustrous-cascade-otter-2026-05-26.json` | Empirical finding + 3 interpretations enumerated |
| WF-11 snapshot | `active/verification/wf11-pre-X1X7-snapshot-2026-05-26.json` | Ground-truth topology |
| ADR-0006 | `docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md` | Governing discipline; 12th asker |
| Tracker row #26 | `docs/SingleBrain_DecisionActionTracker.md` line ~440-490 | Remediation register |
| U7 §X1 spec text | `reports/wf11-verbatim-ingest-amendment-spec.md` §X1 | Authoritative intent source |
| Memory `feedback_live_surface_receipts` | (user-scope MEMORY) | Why review chain missed this |
| Memory `project_keen_plum_spec_amendments` | (user-scope MEMORY) | Sibling drift instance (same class, 2026-05-19) |

## §6 — Cross-references

- A2 preflight receipt: `active/verification/preflight-receipts-A2-radiant-meadow-bison-2026-05-26.json` (sibling A2 fired clean; baseline calibration for receipt gate)
- Parent apply-plan: `reports/apply-plan-verbatim-pivot-wave-a.md` (Tier-3 per-unit gate substrate)
- Karpathy meta-finding: A3 apply-plan §3 line 376 EXPLICITLY predicted this risk class. Author named the mitigation ("Step 1a row 3 captures the exact current name") but did not fire the probe at authoring time. Receipt gate caught it at preflight time. Pattern-watch for 2nd asker — if another apply-plan author predicts a drift class and defers the mitigation probe, surface as ADR-NNNN candidate for "predicted-risk-must-be-probed-at-authoring-not-fire-prep" discipline.

## Provenance

- **Discovered by**: `sb-preflight-receipts` A3 fire 2026-05-26T09:24Z (Claude Opus 4.7 session)
- **Discovery method**: live WF-11 snapshot via `mcp__n8n-direct__n8n_get_workflow IVkTrwmXcpuGDu6J mode=structure`
- **Triggering memory**: `feedback_live_surface_receipts` (Krez Phase 1 lesson, 2026-05-07)
- **ADR-0006 12th asker**: per ADR-0006 §Decision 1 target-existence probe pattern; new substrate layer (apply-plan-body-vs-live-workflow-node-name)
- **Tracker row**: #26 `lustrous-cascade-otter-splice-point-drift-amendment` (next_review_date=2026-06-02)
- **Pre-build Gate verdict**: N/A as primitive proposal (this is a remediation package, not a new artifact); Tracker row #26 surfaces the underlying drift for downstream consumers
