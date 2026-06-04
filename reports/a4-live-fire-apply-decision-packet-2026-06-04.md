# A4 Live Fire / Apply Decision Packet - 2026-06-04

**Status:** A4-L1 AUTHORIZATION READY / OPERATOR AUTHORIZATION REQUIRED / NO LIVE A4 FIRE AUTHORIZED.

**Standing safe approval source:** `reports/safe-remaining-boundaries-standing-approval-2026-06-04.md` authorizes this docs-only packet draft. It does not authorize execution.

**Goal:** Convert the 2026-06-04 A4 fire-prep PASS evidence into explicit, separately authorizable A4 live fire/apply boundaries.

## Current Evidence

- A1 `brisk-clover-fjord` shipped by `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`.
- A2 `radiant-meadow-bison` shipped by `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json`.
- A3 `lustrous-cascade-otter` live apply and targeted smoke are green by `active/verification/lustrous-cascade-otter-live-apply-2026-05-28-210136.json` and `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`.
- Historical `client_slug` Path A no-assignment/no-op runtime proof is PASS at `active/verification/client-slug-populate-pass-runtime-2026-06-04.json`; this proved zero Pinecone writes and does not repair existing historical summary vectors.
- A4 fire-prep validation is PASS at `active/verification/a4-fire-prep-validation-2026-06-04.json`; this proved helper lifecycle, n8n collision/source checks, BigQuery tables/get plus scratch lifecycle, Drive DWD read-smokes, OpenAI embedding, Pinecone synthetic-vector lifecycle, and ADR-0010 predicate verification.
- Final `wf-verbatim-backfill*` workflow creation, activation, cron enablement, real conference ingest, Hermes retrieval, and populate-pass writes remain unauthorized.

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

A4-L1 is ready to present for explicit operator authorization. It is not
authorized until the operator provides the exact A4-L1 authorization text.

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

Allowed only after explicit operator authorization:

- Re-run target-existence probes for `wf-verbatim-backfill*`, source scaffold, WF-11 X1-X7, target BigQuery tables, and Pinecone namespace.
- Clone scaffold `9HBb8qpLat1hdVnL` to final name `wf-verbatim-backfill-YYYY-MM-DD`.
- Keep final workflow inactive.
- Build the A4 patch payload from `reports/velvet-harbor-falcon.md` Step 4.
- Run R3 `validate_node` / `tools_documentation` checks.
- Run `validateOnly: true` against the inactive final workflow.
- If validateOnly passes and authorization allows it, apply the patch to the inactive final workflow.
- Emit receipts under `active/verification/`.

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

Do not authorize A4-L1 through A4-L4 as a single blanket approval. The lowest-risk next operator authorization is A4-L1 only. The final gate review above is green for presenting that authorization request.

Suggested A4-L1 authorization text:

```text
I authorize Codex to run A4-L1 final workflow build/inactive validation on 2026-06-04.

Scope is limited to `reports/a4-live-fire-apply-decision-packet-2026-06-04.md` A4-L1 and `reports/velvet-harbor-falcon.md` Steps 1a through 6. Codex may re-run read-only target-existence probes; clone inactive scaffold `9HBb8qpLat1hdVnL` to final workflow name `wf-verbatim-backfill-2026-06-04`; keep the final workflow inactive; build the A4 patch payload; run R3 validate_node/tools_documentation checks; run validateOnly against the inactive final workflow; apply the patch to the inactive final workflow only if validateOnly is green; emit receipts under `active/verification/`; and confirm final workflow inactive.

No workflow activation, webhook fire, cron enablement, real conference ingest, production `batch` or `reclaim_historical` run, BigQuery DML outside explicitly named validation scratch if any, Pinecone production write/upsert/delete, Drive file content read, Drive mutation, Slack mutation, Hermes production retrieval, historical `client_slug` populate-pass write, final workflow left active, or full namespace scan is authorized.
```

## Stop Lines

- This draft packet is not authorization to execute any A4-L* boundary.
- A4-L1, A4-L2, A4-L3, and A4-L4 should each return to the operator for explicit approval unless the operator deliberately supplies a narrower combined authorization that names every allowed operation and every exclusion.
- Hermes Phase 1 remains separate and must not be bundled with A4 fire/apply.
- Path B `client_scope_assignments` seed DML and any Pinecone populate-pass write remain separate downstream boundaries.
