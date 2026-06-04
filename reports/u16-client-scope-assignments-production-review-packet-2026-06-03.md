# U16 Client Scope Assignments - Production Review Packet - 2026-06-03

**Status:** REVIEW PACKET ONLY / PRODUCTION APPLY BLOCKED.

**Scope:** Prepare the production review surface for the U16 BigQuery table
`high-bee-492616-f4.single_brain_audit.client_scope_assignments`.

This packet does not authorize production BigQuery DDL, production BigQuery DML,
Pinecone writes, Drive mutation, Slack mutation, n8n workflow mutation, A4 fire,
Hermes production retrieval, or a historical `client_slug` populate-pass write.

## Pre-build Gate For This Packet

This packet is a new `reports/` artifact, so the Pre-build Gate was applied:

| Question | Verdict | Reason |
|---|---|---|
| Worth answering more than once? | YES | Apply reviewers, the operator, and future closeout sessions need one stable U16 production-review surface. |
| Changes as the business changes? | YES | Live table existence, authorization posture, review evidence, and HITL OPS ownership state can change. |
| More than one recurring asker? | YES | Josh, R1/R2/R3 reviewers, A4/Hermes gate evaluators, and HITL OPS consumers all read this boundary. |

Verdict: PASS. This packet is justified as an apply-readiness artifact for an
existing passing substrate primitive. It does not create a new substrate
primitive.

## Current Live State

Fresh read-only check, 2026-06-03T00:41:13+08:00:

| Table | Result |
|---|---|
| `high-bee-492616-f4.single_brain_audit.client_scope_assignments` | NOT_FOUND |
| `high-bee-492616-f4.single_brain_audit.hermes_authorization` | NOT_FOUND |
| `high-bee-492616-f4.single_brain_audit.conference_ledger` | REACHABLE, `numRows=2838`, partition field `discovered_at` |

Interpretation:

- `client_scope_assignments` remains absent and is still the U16 production DDL target.
- `conference_ledger` reachability proves the read-only BigQuery shell is not generally broken.
- `hermes_authorization` remains missing, but it is not bundled into this U16 DDL. Its dataset, IAM boundary, retention, and ownership remain HITL OPS apply-owner/TBD.

## Existing Evidence

| Evidence | Status | Meaning |
|---|---|---|
| `docs/SingleBrain_Handoff_2026_06_02_bq_auth_authz_table_alignment.md` | Current handoff | Identifies missing authz tables as the live blocker. |
| Tracker row #21 | `pending_apply` | U16 table has a passing Pre-build Gate and canonical placement in `high-bee-492616-f4.single_brain_audit`. |
| Tracker row #28 | `in-progress` | Historical `client_slug` populate-pass remains blocked until canonical authz tables exist and no-write skip buckets can be computed. |
| `active/verification/authz-table-presence-readonly-2026-06-02-222857.json` | BLOCKED | Read-only presence check found `client_scope_assignments` and `hermes_authorization` missing while `conference_ledger` was reachable. |
| `active/verification/u16-apply-dryrun-2026-06-02-230503.json` | PASS_SANDBOX_ONLY | BigQuery accepted the exact U16 schema in sandbox with `assigned_at` day partitioning and `client_slug, conference_id` clustering; sandbox table was dropped. |
| `active/verification/preflight-receipts-u16-client-scope-assignments-2026-06-02-230503.json` | BLOCKED | Production apply blocked because production authorization was not granted, n8n-direct/SA-JWT receipts were unavailable, and R1/R2/R3 had not run. |

## Candidate Production DDL

Production apply must use StandardSQL and must not add `IF NOT EXISTS`. If the
table exists at apply time, halt and compare schema instead of silently no-oping.

```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.client_scope_assignments` (
  assignment_id STRING NOT NULL,
  conference_id STRING NOT NULL,
  client_slug STRING NOT NULL,
  assignment_source STRING NOT NULL,
  assignment_basis STRING,
  assigned_at TIMESTAMP NOT NULL,
  assigned_by STRING NOT NULL,
  deleted_at TIMESTAMP,
  supersedes_assignment_id STRING,
  residency_override_status STRING,
  residency_override_by STRING,
  residency_override_at TIMESTAMP,
  residency_override_reason STRING
)
PARTITION BY DATE(assigned_at)
CLUSTER BY client_slug, conference_id;
```

PowerShell and n8n payloads must avoid the prior multi-line truncation failure
recorded in the sandbox dry-run. Use either a JSON-string body or a single-line
query string:

```text
CREATE TABLE `high-bee-492616-f4.single_brain_audit.client_scope_assignments` (assignment_id STRING NOT NULL, conference_id STRING NOT NULL, client_slug STRING NOT NULL, assignment_source STRING NOT NULL, assignment_basis STRING, assigned_at TIMESTAMP NOT NULL, assigned_by STRING NOT NULL, deleted_at TIMESTAMP, supersedes_assignment_id STRING, residency_override_status STRING, residency_override_by STRING, residency_override_at TIMESTAMP, residency_override_reason STRING) PARTITION BY DATE(assigned_at) CLUSTER BY client_slug, conference_id;
```

Expected final shape:

- field count: 13
- required fields: `assignment_id`, `conference_id`, `client_slug`, `assignment_source`, `assigned_at`, `assigned_by`
- nullable fields: `assignment_basis`, `deleted_at`, `supersedes_assignment_id`, `residency_override_status`, `residency_override_by`, `residency_override_at`, `residency_override_reason`
- time partitioning: `DAY`, field `assigned_at`
- clustering: `client_slug`, `conference_id`
- initial row count: `0`

## Cross-reference Lint

Checked sources:

| Source | Result |
|---|---|
| `reports/conference-transcripts-bq-pinecone-schema.md` | References `client_scope_assignments` as the authoritative source for the bridge `client_slug` cache, DSAR tombstone cascade, and Pinecone-side decommission criteria. |
| `reports/pinecone-k2-client-contract.md` | References `client_scope_assignments` for lookup, K2 mismatch filtering, residency checks, DSAR delete pre-checks, and helper contract semantics. |
| `reports/hermes-citation-surface-migration-spec.md` | References `hermes_authorization.client_slug` and the `client_scope_assignments` backfill dependency for the Hermes auth chain. |
| `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md` | Records why the K2 authorization fact belongs in `client_scope_assignments` and defines bridge-column decommission gates. |
| U17 affirmative-US classification spec | GAP: `reports/affirmative-us-classification-counsel-gate.md` is still a forward-ref, not present on disk. U16 owns the residency columns; U17 owns semantics. Do not treat this packet as U17 implementation evidence. |

## Required Review Gates Before Apply

Production apply remains blocked until all of these are satisfied.

### R1 - Code/schema mechanics review

Reviewer scope:

- Verify the DDL exactly matches `reports/client-scope-assignments-substrate-primitive.md`.
- Verify no `DEFAULT NULL`, no inferred slug source, no `IF NOT EXISTS`, and no bundled tables.
- Verify the sandbox proof covers the same 13 fields, partitioning, clustering, and cleanup.
- Verify the U17 forward-ref gap is understood as semantics-only, not a schema blocker for U16.

R1 acceptance:

- PASS only if the DDL is exact and the review finds no schema/mechanics blocker.
- BLOCK if any field, mode, partitioning, clustering, or bundled payload differs from this packet.

### R2 - Co-validation / staff-engineer review

Reviewer scope:

- Challenge whether creating only `client_scope_assignments` is the right next move.
- Challenge whether missing `hermes_authorization` should block U16 DDL itself or only later populate-pass/Hermes gates.
- Check stop lines and authorization boundaries.
- Check whether the production apply result can be evaluated without ambiguity.

R2 acceptance:

- PASS only if reviewers agree U16 DDL may be applied independently under its own authorization and receipt, while downstream gates remain red.
- BLOCK if reviewers find the U16 table creates a misleading green state for A4, Hermes Phase 1, or populate-pass writes.

### R3 - Concrete SA-JWT/n8n payload pre-apply review

R3 cannot pass in the current Codex session because n8n-direct tools are not exposed.

Reviewer scope when tools are available:

- Inspect the concrete one-shot workflow or helper payload, not just this prose packet.
- Verify BigQuery query body serialization uses the proven JSON body pattern and preserves the full SQL string.
- Verify the credential scope and service identity can run BigQuery DDL only for this target.
- Verify activation/fire/deactivation or equivalent lifecycle is captured.
- Verify the apply-result receipt will capture workflow ID, execution ID, BigQuery job ID, final `bq show`, row count, partitioning, clustering, and explicit no-DML/no-Pinecone/no-Hermes statements.

R3 acceptance:

- PASS only on a concrete payload with live-tool validation.
- BLOCK if n8n-direct remains unavailable or the payload cannot be inspected before apply.

## Required Production Preflight

Run fresh `sb-preflight-receipts` for the U16 production DDL candidate before
apply. The existing preflight is BLOCKED and cannot be reused as a production
green light.

Minimum fresh preflight requirements:

- explicit operator authorization for U16 production DDL apply
- n8n-direct or approved SA-JWT equivalent available for credential/workflow receipt collection
- read-only absence proof for `client_scope_assignments`
- control proof for `conference_ledger`
- proof that no production DML, Pinecone write, Drive mutation, Slack mutation, A4 fire, Hermes retrieval, or populate-pass write is in scope

## Authorization Text Required

Before production apply, capture an operator statement with at least this shape:

```text
I authorize the U16 production BigQuery DDL apply for client_scope_assignments on 2026-06-03.
Scope is limited to creating high-bee-492616-f4.single_brain_audit.client_scope_assignments with the schema, partitioning, and clustering in reports/u16-client-scope-assignments-production-review-packet-2026-06-03.md.
No hermes_authorization DDL, resolver-table DDL, BigQuery DML, Pinecone metadata write, Drive mutation, Slack mutation, n8n workflow mutation beyond the bounded one-shot apply helper, A4 fire, Hermes production retrieval, or historical client_slug populate-pass write is authorized by this statement.
```

If the statement is narrower, follow the narrower statement. If the statement is
broader, this packet still limits the action to U16 table creation only.

## Apply-result Receipt Requirements

If production apply is later authorized and all review gates pass, emit:

`active/verification/u16-client-scope-assignments-apply-result-<date>.json`

The receipt must include:

- operator authorization text or source reference
- git HEAD at fire time
- UTC/local start and finish timestamps
- execution mechanism: n8n workflow ID/execution ID or approved equivalent
- service identity used
- BigQuery job ID
- final `bq show` or REST `tables.get` proof for `client_scope_assignments`
- normalized schema proof with all 13 fields and modes
- partitioning proof: `assigned_at`
- clustering proof: `client_slug`, `conference_id`
- `numRows="0"`
- explicit no-DML/no-Pinecone/no-Drive/no-Slack/no-A4/no-Hermes/no-populate-pass statements
- failure/partial-apply disposition if any step is not clean

## Downstream State After A U16 PASS

A U16 apply-result PASS would mean only this:

- `client_scope_assignments` exists with the approved empty schema.
- Historical populate-pass can rerun a no-write preview far enough to query CSA-derived assignment buckets, subject to `hermes_authorization` still being resolved.

A U16 apply-result PASS would not mean:

- `hermes_authorization` exists or is placed.
- any assignments have been inserted.
- historical `client_slug` write proof is authorized.
- A4 fire is green.
- Hermes Phase 1 is green.

## Stop Lines

- Do not apply `hermes_authorization` in the same fire.
- Do not create resolver tables in the same fire.
- Do not run any BigQuery DML.
- Do not write Pinecone metadata.
- Do not mutate Drive or Slack.
- Do not mutate production n8n workflows except the bounded one-shot helper lifecycle if explicitly authorized.
- Do not run A4 fire-prep/apply.
- Do not run Hermes production retrieval.
- Do not run a historical `client_slug` write proof.

## Recommended Next Step

1. Obtain explicit U16 production DDL authorization.
2. Re-run fresh production preflight with n8n-direct/SA-JWT access or a documented approved equivalent.
3. Run R1, R2, and R3 against this packet plus the concrete payload.
4. Only if all gates pass, apply only the U16 DDL and emit the apply-result receipt.
5. After U16 PASS, resolve `hermes_authorization` ownership/placement before claiming populate-pass or Hermes readiness.

## Source Evidence

- `docs/SingleBrain_Handoff_2026_06_02_bq_auth_authz_table_alignment.md`
- `docs/SingleBrain_DecisionActionTracker.md` rows #21 and #28
- `reports/client-scope-assignments-substrate-primitive.md`
- `reports/pinecone-k2-client-contract.md`
- `reports/hermes-citation-surface-migration-spec.md`
- `reports/velvet-harbor-falcon.md`
- `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md`
- `active/verification/authz-table-presence-readonly-2026-06-02-222857.json`
- `active/verification/u16-apply-dryrun-2026-06-02-230503.json`
- `active/verification/preflight-receipts-u16-client-scope-assignments-2026-06-02-230503.json`
