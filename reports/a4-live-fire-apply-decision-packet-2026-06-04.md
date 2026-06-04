# A4 Live Fire / Apply Decision Packet - 2026-06-04

**Status:** A4-L1 PASS / A4-L2 BLOCKED_PRE_FIRE / NO LIVE A4 FIRE AUTHORIZED.

**Standing safe approval source:** `reports/safe-remaining-boundaries-standing-approval-2026-06-04.md` authorizes this docs-only packet draft. It does not authorize execution.

**Goal:** Convert the 2026-06-04 A4 fire-prep PASS evidence into explicit, separately authorizable A4 live fire/apply boundaries.

## Current Evidence

- A1 `brisk-clover-fjord` shipped by `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`.
- A2 `radiant-meadow-bison` shipped by `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json`.
- A3 `lustrous-cascade-otter` live apply and targeted smoke are green by `active/verification/lustrous-cascade-otter-live-apply-2026-05-28-210136.json` and `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`.
- Historical `client_slug` Path A no-assignment/no-op runtime proof is PASS at `active/verification/client-slug-populate-pass-runtime-2026-06-04.json`; this proved zero Pinecone writes and does not repair existing historical summary vectors.
- A4 fire-prep validation is PASS at `active/verification/a4-fire-prep-validation-2026-06-04.json`; this proved helper lifecycle, n8n collision/source checks, BigQuery tables/get plus scratch lifecycle, Drive DWD read-smokes, OpenAI embedding, Pinecone synthetic-vector lifecycle, and ADR-0010 predicate verification.
- Final inactive workflow `wf-verbatim-backfill-2026-06-04` now exists as n8n workflow `PUwt5g6Vu1O1lWKS` by A4-L1 receipt `active/verification/a4-l1-final-workflow-build-2026-06-04.json`.
- A4-L2 was explicitly authorized on 2026-06-04, then stopped before activation/fire. Receipt `active/verification/synthetic-fires-velvet-harbor-falcon-2026-06-04.json` returned `overall_verdict="BLOCKED_PRE_FIRE"` because the final graph lacks the clone no-write harness and the L2 boundary did not authorize final workflow patching or an auxiliary cleanup helper.
- Workflow activation, webhook fire, cron enablement, real conference ingest, Hermes retrieval, and populate-pass writes remain not run.

## Final Gate Review

`active/verification/a4-l1-authorization-readiness-2026-06-04.json` and
`reports/a4-l1-authorization-readiness-2026-06-04.md` record the final
docs/read-only authorization-readiness pass.

Result:

- n8n read-only workflow list covered 132 workflows over 2 pages and found zero `wf-verbatim-backfill*` matches.
- Source scaffold `9HBb8qpLat1hdVnL`, A4 validation clone `QL6Ey3GVzywrpwCO`, and A4 fire-prep helper `g3v4h5DYPkal86K6` are inactive.
- WF-11 `IVkTrwmXcpuGDu6J` is active with X0-X7 present.
- Required upstream receipts exist and the Path A/A4 receipts parse.
- `scripts/sb_a4_gate_evaluator.py --root .` still stops on A4/Hermes NO-GO by design.

A4-L1 was explicitly authorized on 2026-06-04 and completed as an inactive
build/validation boundary. A4-L2 was then explicitly authorized and stopped
pre-fire by the fail-closed static contract check recorded below.

## A4-L1 Execution Result

`active/verification/a4-l1-final-workflow-build-2026-06-04.json` records the
A4-L1 final workflow build/inactive validation result.

Result:

- Pre-create n8n list covered 132 workflows over 2 pages and found zero
  `wf-verbatim-backfill*` matches.
- Final workflow `wf-verbatim-backfill-2026-06-04` was cloned from scaffold
  `9HBb8qpLat1hdVnL`, restored to a true scaffold-body baseline, patched with
  the A4 graph, and left inactive as workflow `PUwt5g6Vu1O1lWKS`.
- R3 static validation is captured at
  `active/verification/r3-validate-node-velvet-harbor-falcon-2026-06-04.json`;
  all validated node patterns passed, with warnings documented.
- `n8n_update_partial_workflow validateOnly` returned `valid=true` and
  `operationsToApply=22`; the patch then applied 22 operations to the inactive
  final workflow.
- A one-operation warning fix for `A4-01 - Mode Dispatch` validated and
  applied while the final workflow remained inactive.
- Post-apply workflow validation returned `valid=true`, `errorCount=0`,
  `warningCount=22`, `nodeCount=20`, `triggerNodes=3`, and
  `invalidConnections=0`.
- The final workflow has success/error/manual execution saving disabled and
  returned zero execution records.

A4-L1 does not prove runtime behavior. A4-L2 must separately prove synthetic
`single`, `batch`, and `reclaim_historical` fires before any real fire can be
considered.

## A4-L2 Pre-Fire Blocker

`active/verification/synthetic-fires-velvet-harbor-falcon-2026-06-04.json`
records the A4-L2 synthetic runtime validation attempt. Result:
`overall_verdict="BLOCKED_PRE_FIRE"`.

No workflow activation, webhook fire, cron enablement, BigQuery DML, Pinecone
write/delete, Drive content read, Drive mutation, Slack mutation, Hermes
retrieval, or historical `client_slug` populate-pass write occurred.

Blocking findings:

- The final A4-L1 workflow does not contain the previously proven clone
  no-write harness from
  `active/verification/velvet-harbor-falcon-no-write-synthetic-fires-2026-05-30-004726.json`.
- `X1 - Fetch Verbatim Transcript Doc` is still a Drive HTTP Request node.
  `A4-00` can carry `synthetic_transcript_text`, but the graph reaches X1
  before X2 can consume fixture text. No pre-existing synthetic Drive
  transcript fixture file was identified inside the A4-L2 boundary.
- A true substrate-write fire with `no_write=false` can write synthetic rows to
  `conference_transcripts` and vectors to `caio-engagements-transcripts`, but
  the final workflow has no cleanup branch and this A4-L2 authorization did
  not authorize creating or activating an auxiliary cleanup helper.
- Copying the clone hardening into the final workflow would be a production n8n
  workflow mutation beyond the A4-L2 activation/fire/cleanup boundary and
  needs separate explicit authorization.

## Target Procedure Source

The executable A4 procedure remains `reports/velvet-harbor-falcon.md` Steps 1 through 11. This packet does not replace that plan; it splits its live-risk surfaces into explicit operator authorization boundaries.

Authoritative implementation anchors:

- Source scaffold: n8n workflow `9HBb8qpLat1hdVnL` (`P2-DDL-Apply`, inactive).
- A4 validation clone: `QL6Ey3GVzywrpwCO` (`velvet-harbor-falcon-A4-clone-validation-20260529-091226`, inactive).
- WF-11 source workflow: `IVkTrwmXcpuGDu6J` (active, X1-X7 source pattern).
- Final workflow name pattern: `wf-verbatim-backfill-YYYY-MM-DD`.
- Pinecone namespace: `caio-engagements-transcripts`.
- Pinecone n8n credential: `dLsCvbOR6ZiiYtsR`.
- Error Receiver workflow: `2cAM8nV2jR2krrMN`.

## Recommended Boundary Split

### A4-L1 - Final Workflow Build, Inactive Only

Purpose: create and patch the final workflow while keeping it inactive.

Completed under explicit operator authorization:

- Re-ran target-existence probes for `wf-verbatim-backfill*`, source scaffold,
  WF-11 X1-X7, and carried forward current BigQuery/Pinecone target evidence
  from the bounded fire-prep receipt.
- Cloned scaffold `9HBb8qpLat1hdVnL` to final name
  `wf-verbatim-backfill-2026-06-04`.
- Kept final workflow inactive.
- Built and validateOnly-checked the A4 patch payload from
  `reports/velvet-harbor-falcon.md` Step 4.
- Ran R3 `validate_node` / `tools_documentation` checks.
- Applied the patch only after green validateOnly.
- Emitted receipts under `active/verification/`.

Forbidden in A4-L1:

- Workflow activation.
- Webhook fires.
- Cron enablement.
- Real conference ingest.
- BigQuery DML beyond any explicitly named synthetic scratch in the authorization.
- Pinecone production writes.
- Drive file content reads.
- Hermes retrieval.
- historical `client_slug` populate-pass writes.

### A4-L2 - Synthetic Runtime Gate

Purpose: temporarily activate the final workflow for synthetic fires only.

Allowed only after A4-L1 receipt PASS and explicit operator authorization:

- Activate the final workflow only long enough to fire synthetic `single`, `batch`, and `reclaim_historical` modes.
- Keep cron disabled.
- Use synthetic identifiers and fixture data only.
- Verify BQ/Pinecone reconciliation for synthetic chunks.
- Clean up or tombstone synthetic BQ rows and Pinecone vectors if the authorization names cleanup.
- Deactivate or leave in the exact final state named by the authorization.
- Emit `active/verification/synthetic-fires-velvet-harbor-falcon-YYYY-MM-DD.json`.

Forbidden in A4-L2:

- Real conference ingest.
- Cron enablement.
- production historical reclaim.
- Hermes retrieval.
- historical `client_slug` populate-pass writes.
- broad Pinecone scans.

### A4-L3 - One Real Single-Conference Verification Fire

Purpose: prove one real promoted conference can hydrate, chunk, embed, write, upsert, and reconcile through the final workflow.

Allowed only after A4-L2 receipt PASS and explicit operator authorization:

- Select exactly one already-promoted real `conference_id` from `conference_ledger` with `processing_status='promoted'`, `recording_file_id IS NOT NULL`, and no existing `conference_transcripts` row.
- Fire `?mode=single&conference_id=<id>` once.
- Confirm Drive fetch, chunk creation, BQ `conference_transcripts` write, Pinecone `caio-engagements-transcripts` upsert, X7 count reconciliation, and unchanged `conference_ledger.source_workflow`.
- Emit `active/verification/post-activation-fire-velvet-harbor-falcon-YYYY-MM-DD.json`.

Forbidden in A4-L3:

- `batch` mode against production.
- `reclaim_historical` mode against production.
- Cron enablement.
- Hermes production retrieval.
- historical `client_slug` populate-pass writes.
- Drive or Slack mutation.

### A4-L4 - Cron Enablement / Continuous Mode

Purpose: transition from one-shot verified workflow to continuous A4 backfill.

Allowed only after A4-L3 receipt PASS and separate explicit operator authorization:

- Enable the cron trigger exactly as named in `reports/velvet-harbor-falcon.md` Step 10.
- Capture first cron-fired execution and post-enable 60-minute monitoring evidence.
- Emit `active/verification/cron-enable-velvet-harbor-falcon-YYYY-MM-DD.json`.

Forbidden in A4-L4:

- Any Hermes Phase 1 production retrieval.
- historical `client_slug` populate-pass writes.
- changing cron cadence beyond the approved A4 plan.
- leaving unreviewed failure records unresolved.

## Recommended Next Authorization

Do not authorize A4-L2 through A4-L4 as a single blanket approval. After the
pre-fire block, the lowest-risk next authorization is A4-L2a only: inactive
final workflow harness hardening copied from the already proven validation
clone pattern, with validateOnly before apply and no activation in the same
boundary unless the operator explicitly combines those steps.

Suggested A4-L2a authorization text:

```text
I authorize Codex to run A4-L2a inactive final workflow synthetic-harness hardening for wf-verbatim-backfill-2026-06-04 on 2026-06-04.

Scope is limited to `reports/a4-live-fire-apply-decision-packet-2026-06-04.md` A4-L2a and final inactive workflow `PUwt5g6Vu1O1lWKS` (`wf-verbatim-backfill-2026-06-04`). Codex may inspect the prior clone hardening receipts; build a minimal inactive-workflow patch that adds the already proven fixture-text/no-write synthetic harness behavior needed for `single`, `batch`, and `reclaim_historical`; run R3 validate_node/tools_documentation checks as needed; run `n8n_update_partial_workflow` with `validateOnly=true`; apply the patch to the inactive final workflow only if validateOnly is green; emit `active/verification/a4-l2a-final-harness-hardening-2026-06-04.json`; and confirm the final workflow remains inactive with cron disabled.

No workflow activation, webhook fire, cron enablement, real conference ingest, production `batch` or `reclaim_historical` run, BigQuery DML, Pinecone write/upsert/delete, Drive content read, Drive mutation, Slack mutation, Hermes production retrieval, historical `client_slug` populate-pass write, final workflow left active, auxiliary helper creation/activation, or full namespace scan is authorized.
```

## Stop Lines

- This draft packet is not authorization to execute any A4-L* boundary.
- A4-L1, A4-L2, A4-L3, and A4-L4 should each return to the operator for explicit approval unless the operator deliberately supplies a narrower combined authorization that names every allowed operation and every exclusion.
- Hermes Phase 1 remains separate and must not be bundled with A4 fire/apply.
- Path B `client_scope_assignments` seed DML and any Pinecone populate-pass write remain separate downstream boundaries.
