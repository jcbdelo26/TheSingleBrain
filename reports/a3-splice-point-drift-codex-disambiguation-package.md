# A3 Splice-Point Drift — Codex /co-validate Disambiguation Package

**Slug**: `a3-splice-point-drift-codex-disambiguation-package`
**Created**: 2026-05-26 17:28 GMT+8
**Branch**: `feature/wf-11-meet-recording-sync`
**Trigger**: `sb-preflight-receipts` A3 fire 2026-05-26T09:24Z surfaced FAIL_SPLICE_POINT_DRIFT on Receipt #1
**Status**: pre-stage (Codex /co-validate not yet fired)
**Type**: routing package + Codex prompt template
**Workstream**: Verbatim-Substrate-Pivot Wave A Apply (A3 amendment cycle)

---

## §0 — One-line summary

`reports/lustrous-cascade-otter.md` (A3 apply-plan, draft v1, commit `f5e5ed6`) and its base spec `reports/wf11-verbatim-ingest-amendment-spec.md` (U7, commit `7fdcf52`) both reference the X1 input source as **`Node 10 - Calendar Lookup`** — a node that does not exist in live production WF-11 (`IVkTrwmXcpuGDu6J`, 47 nodes). Live WF-11's Node 10 is named **`Node 10 - Copy to Teams Drive`** (HTTP Request, Drive `files.copy`). The actual calendar lookup happens at `Node 3 - Calendar Events`. Codex /co-validate must disambiguate the X1 input source semantic intent across 3 candidate interpretations before A3 v2 can land.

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

## §3 — The 3 candidate interpretations of X1 input source intent

Codex must score these against U7 §X1 semantics ("Drive `files.get(alt=media)` for `verbatim_doc_id`"):

### Interpretation A — splice after `Node 3 - Calendar Events`

- **Argument for**: U7 says "post-calendar-lookup" → Node 3 IS the calendar lookup. Most semantically literal.
- **Argument against**: At this point in the pipeline there is NO `recording_file_id` yet (Node 6 fetches recordings; Node 10 copies them). X1 would have nothing to `files.get` against. **Likely-wrong because of data-availability**.
- **K2 status**: NO `hermes_authorization` available yet (Node 13 is where client routing happens). Would force quarantine on every fire.

### Interpretation B — splice after `Node 10 - Copy to Teams Drive` (most likely intent)

- **Argument for**: After Node 10, `copiedFileId` is available — that's the Drive ID X1 needs to do `files.get` against. Node 10's existing connection to Node 10a stays intact; X1 is a parallel fan-out.
- **Argument against**: K2 `hermes_authorization` is still not populated at this point — Node 13 routes after Node 12. Would force quarantine if X1 requires K2 at this stage.
- **K2 mitigation**: If X1 only does `files.get` (no BQ insert at X1), and X4 happens AFTER the K2 path joins back in, this works. Need to verify X4's wiring against the joined branch.

### Interpretation C — splice after `Node 13 - Route to Client Folder`

- **Argument for**: `hermes_authorization.client_slug` is populated by Node 13. K2 enforcement at X4 is straightforward — `client_slug` is available immediately.
- **Argument against**: At this point the branch has already committed to the summary path. Splicing here means the verbatim branch is downstream of the matched-vs-unmatched fork; unmatched conferences would not get verbatim ingest unless an additional Node-14b-equivalent splice is added.
- **Implication**: Increases X1-X7 scope from "7 nodes + 1 fan-out" to "7 nodes + 2 fan-outs" (matched + unmatched paths both need verbatim).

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

Three candidate interpretations of X1 input source semantic intent enumerated
at `reports/a3-splice-point-drift-codex-disambiguation-package.md` §3:

  A. splice after Node 3 (post-calendar-lookup, literal U7 reading)
  B. splice after Node 10 (post-copy-to-teams-drive; copiedFileId available)
  C. splice after Node 13 (post-K2-resolution; client_slug available)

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
