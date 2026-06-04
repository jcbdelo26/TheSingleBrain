# A4 Fire-Prep Validation Boundary - 2026-06-04

**Status:** EXECUTED / PASS RECEIPT EMITTED / NO LIVE A4 FIRE AUTHORIZED.

**Scope:** Bounded A4 `velvet-harbor-falcon` fire-prep validation after Path A historical `client_slug` no-op runtime proof. This packet prepares the next authorization boundary only. It does not run, create, clone, activate, trigger, patch, or delete any n8n workflow.

**Operator prompt handled:** "proceed with next safe boundary" was treated as authorization to prepare this docs-only boundary packet. The later exact authorization block naming this file authorized the bounded helper lifecycle only.

**Execution receipt:** `active/verification/a4-fire-prep-validation-2026-06-04.json` returned `overall_verdict="PASS"` on 2026-06-04. Temporary helper `g3v4h5DYPkal86K6` was created inactive, validated before activation, activated only for guarded probe windows, and ended inactive with zero saved n8n execution records. This receipt does not authorize live A4 apply.

## Pre-Build Gate

This is a new `reports/` artifact, so the Pre-build Gate was applied.

| Question | Answer |
|---|---|
| Q1: worth answering more than once? | YES. Every A4 fire-prep or Hermes launch session must know exactly which probes are safe before live fire. |
| Q2: answer changes as business changes? | YES. A4 prerequisites, credentials, helper shape, and zero-row authz tables can drift. |
| Q3: future caller beyond operator-of-moment? | YES. A4 apply operator, `/sb-context`, `/sb-closeout`, A4 gate evaluator, and Hermes launch-ledger author all consume this boundary. |

Gate verdict: **PASS**. This artifact narrows a live-production boundary; it does not authorize execution.

## Evidence Read

- `docs/SingleBrain_Handoff_2026_06_04_hermes_view_populate_boundaries.md`
- `reports/remaining-boundaries-authorization-wrapup-2026-06-04.md`
- `reports/velvet-harbor-falcon.md`
- `reports/a4-clone-only-prep-checklist-2026-05-29.md`
- `docs/SingleBrain_DecisionActionTracker.md` row #28
- `active/verification/client-slug-populate-pass-runtime-2026-06-04.json`
- `active/verification/velvet-harbor-falcon-cleanup-and-fire-prep-gate-2026-05-30-062517.json`
- `active/verification/a4-pinecone-query-reconciliation-reproof-2026-05-31-20260531070828.json`
- `CLAUDE.md` n8n gotchas and verification discipline

## Current Proven State

- A1, A2, and A3 are receipt-backed.
- Path A historical `client_slug` runtime proof is PASS as a zero-write no-op.
- `CLIENT_SLUG_POPULATE_PASS` is PASS in `scripts/sb_sot_reader.py --root .`.
- `A4_FIRE` and `HERMES_PHASE_1` remain NO-GO in `scripts/sb_a4_gate_evaluator.py --root .`.
- Pinecone query reconciliation for `caio-engagements-transcripts` was re-proven green through the n8n-managed credential on 2026-05-31.
- The final `wf-verbatim-backfill*` production workflow must not exist before this boundary runs.

## Boundary Objective

Run a fresh A4 fire-prep validation helper lifecycle that proves the live surfaces A4 depends on are reachable now, without creating the final A4 workflow, enabling cron, firing real A4, writing historical `client_slug`, retrieving Hermes production data, or mutating user-facing Drive/Slack surfaces.

This boundary is validation only. The successful receipt may support a later live A4 fire authorization decision, but it is not that decision.

## Authorized Surface Applied After Operator Approval

The exact operator authorization allowed only the following:

1. Create or clone temporary inactive one-shot n8n helper(s) for A4 fire-prep validation.
2. Run validateOnly/static validation before activation.
3. Activate helper(s) only long enough for guarded probe fires.
4. Deactivate and delete or confirm inactive after each fire.
5. Emit a consolidated receipt at `active/verification/a4-fire-prep-validation-2026-06-04.json`.

Final state: helper workflow `g3v4h5DYPkal86K6` is inactive, source scaffold `9HBb8qpLat1hdVnL` is inactive, A4 validation clone `QL6Ey3GVzywrpwCO` remains inactive and was not activated, WF-11 `IVkTrwmXcpuGDu6J` remains active, and no final `wf-verbatim-backfill*` workflow exists.

The helper may perform only the probes below.

## Required Probe Matrix

| Surface | Probe | PASS condition | Mutation allowance |
|---|---|---|---|
| Local SoT | `sb_sot_reader` and `sb_a4_gate_evaluator` snapshot in receipt | `CLIENT_SLUG_POPULATE_PASS=PASS`; A4/Hermes still NO-GO until later authorization | none |
| n8n target collision | List workflows matching `wf-verbatim-backfill*` | zero matches | read-only |
| n8n source scaffold | `n8n_get_workflow` for `9HBb8qpLat1hdVnL` | inactive and last-known-good SA-JWT invariants recorded | read-only |
| n8n A4 validation clone | `n8n_get_workflow` for `QL6Ey3GVzywrpwCO` if still present | inactive, hardened settings, no activation by this boundary | read-only |
| n8n WF-11 source | `n8n_get_workflow` for `IVkTrwmXcpuGDu6J` | active WF-11 with X0-X7 source-context/ingest pattern present | read-only |
| BigQuery table presence | SA-JWT `tables.get` for A1/A2/A4 tables and authz tables | HTTP 200, field counts recorded | read-only |
| BigQuery permissions | `iam.testIamPermissions` or equivalent scoped probe | jobs/create and required read/write permissions for A4 target tables are explicit | read-only IAM probe |
| BigQuery scratch smoke | ephemeral synthetic smoke against A4 target write surfaces | create/insert/count/drop or insert/delete synthetic rows succeed and are cleaned up | synthetic scratch only |
| Pinecone namespace | `describe_index_stats` for `caio-engagements-transcripts` | namespace present | read-only |
| Pinecone write smoke | synthetic vector lifecycle through n8n-managed credential | upsert, fetch, unfiltered exact-vector query, delete, post-delete absence PASS | one synthetic vector only |
| Drive DWD read | `files.get` under `teams@chiefaiofficer.com` and `joshdelos@chiefaiofficer.com` | both read-smokes return expected reachable/blocked classification without content persistence | read-only |
| OpenAI embedding | one-token or fixture-token embedding smoke | embedding endpoint reachable; model and dimensions recorded | one minimal request |
| ADR-0010 P0-preempt guard | static predicate check in helper receipt | predicate is exactly `days_until_ttl < 7 AND error_class NOT IN ('counsel_review_pending','operator_flagged_non_us','drive_404')` | none |

## Receipt Requirements

The future receipt must include:

- `overall_verdict`;
- operator authorization excerpt;
- helper workflow IDs and names;
- activation/deactivation timestamps;
- execution IDs if saved, or proof that execution data saving was disabled;
- final active/deleted state for every helper;
- BigQuery job IDs for every BigQuery probe;
- Pinecone synthetic vector ID hash, not raw vector values;
- Drive file IDs or hashes only, not transcript text;
- OpenAI model and dimensions, not raw embedding vector values;
- explicit `forbidden_surfaces_not_run` list;
- local SoT gate output after the probe.

Minimum pass conditions:

- all probes in the matrix PASS or record an explicitly accepted skip;
- all synthetic writes are cleaned up in the same helper lifecycle;
- no helper remains active;
- no final `wf-verbatim-backfill*` workflow exists;
- A4 live fire remains not authorized.

## Stop Lines

- Do not run this packet without exact operator authorization naming this file.
- Do not create, patch, activate, or fire the final `wf-verbatim-backfill*` workflow.
- Do not activate the A4 validation clone `QL6Ey3GVzywrpwCO` unless a later authorization names that clone explicitly.
- Do not enable any Schedule Trigger or cron path.
- Do not run live A4 apply or a real conference ingest fire.
- Do not write Pinecone production backfill records; only one synthetic smoke vector in `caio-engagements-transcripts` is in scope after authorization.
- Do not write or repair historical `client_slug` metadata.
- Do not run BigQuery DDL/DML except the explicitly named synthetic scratch smoke after authorization.
- Do not mutate Drive, Slack, or Hermes production retrieval state.
- Do not scan the full `caio-engagements` namespace.
- Do not treat a PASS fire-prep receipt as live A4 fire authorization.

## Exact Authorization Text For Next Live Boundary

```text
I authorize Codex to run the bounded A4 fire-prep validation boundary on 2026-06-04.

Scope is limited to the helper lifecycle and probe matrix in `reports/a4-fire-prep-validation-boundary-2026-06-04.md`. Codex may create or clone inactive one-shot n8n helper(s), validate them before activation, activate only long enough for guarded A4 fire-prep probe fires, emit `active/verification/a4-fire-prep-validation-2026-06-04.json`, then deactivate and delete or confirm inactive.

The validation may perform read-only n8n workflow state probes; BigQuery `tables.get`, IAM/permission checks, and explicitly named synthetic scratch smoke for A4 target tables; Pinecone `caio-engagements-transcripts` describe plus one synthetic vector upsert/fetch/unfiltered-query/delete/post-delete lifecycle through the n8n-managed credential; Drive `files.get` read-smokes under `teams@chiefaiofficer.com` and `joshdelos@chiefaiofficer.com`; one minimal OpenAI embedding smoke; and static ADR-0010 P0-preempt predicate verification.

No live A4 apply, final `wf-verbatim-backfill*` workflow creation/activation, cron enablement, real conference ingest fire, Pinecone production backfill write, historical `client_slug` populate-pass write, BigQuery DDL/DML outside the explicitly named synthetic scratch smoke, grant seeding, resolver-table DDL, Drive mutation, Slack mutation, Hermes production retrieval, or full `caio-engagements` namespace scan is authorized.
```

## Expected Post-Boundary State

Validation PASSed:

- `reports/velvet-harbor-falcon.md` records A4 fire-prep validation PASS.
- `scripts/sb_a4_gate_evaluator.py` still reports `A4_FIRE: NO-GO` until a separate live A4 fire authorization exists.
- The next boundary is an explicit A4 live fire/apply decision packet, not an automatic fire.

If the future validation FAILs or BLOCKs:

- keep A4/Hermes NO-GO;
- record the blocker in the receipt and Tracker row #28 or a new A4 tracker row;
- do not continue to live A4 fire.

## Validation For This File

Minimum local validation:

- File exists at `reports/a4-fire-prep-validation-boundary-2026-06-04.md`.
- `reports/INDEX.md` has a row for this packet.
- Latest handoff names this packet as the next boundary.
- `scripts/sb_sot_reader.py --root .` still reports `CLIENT_SLUG_POPULATE_PASS: PASS`.
- `scripts/sb_a4_gate_evaluator.py --root .` still reports A4/Hermes NO-GO until a later authorization changes evidence.
