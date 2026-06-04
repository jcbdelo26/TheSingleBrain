# Hermes Authorization Placement + Schema Review Packet - 2026-06-03

**Status:** DECISION CONFIRMED / PRODUCTION APPLY BLOCKED.

**Scope:** Resolve the next blocker after U16: the live path for
`hermes_authorization`, including dataset ownership, IAM boundary, retention,
and schema semantics before any DDL fires.

This packet records a schema/ownership decision only. It does not authorize
BigQuery DDL, BigQuery DML, Pinecone writes, Drive or Slack mutation, n8n
workflow mutation, Hermes production retrieval, A4 fire, or a historical
`client_slug` populate-pass write.

## Current Trigger

U16 `client_scope_assignments` was applied on 2026-06-03:

- Receipt: `active/verification/u16-client-scope-assignments-apply-result-2026-06-03.json`
- Table: `high-bee-492616-f4.single_brain_audit.client_scope_assignments`
- Result: 13-field approved schema, `assigned_at` day partitioning,
  `client_slug, conference_id` clustering, `numRows="0"`

The next handoff blocker is `hermes_authorization`. The placement/schema
decision is now confirmed, but it is not apply-ready until a separate DDL apply
packet passes R1/R2/R3 and receives explicit production DDL authorization.

## Decision Recorded

Operator confirmation received on 2026-06-03:

1. Final BigQuery placement is
   `high-bee-492616-f4.single_brain_audit`.
2. `hermes_authorization` is caller-to-client only.
3. Conference visibility grants live in `hermes_conference_visibility`.
4. Ownership and migrations are owned by Josh.
5. IAM boundary is: analyzer gets view-only access; helper has no raw
   caller-supplied slug trust and must use a stored procedure/security view or
   explicitly documented base-table residual; audit-role access is required for
   raw denial events.
6. Retention/deletion semantics are: soft-delete via `deleted_at`; no physical
   purge without legal-hold/DSAR review; grant and visibility rows retain under
   the same audit retention policy as `pinecone_query_audit` until superseded.
7. This is a schema/ownership decision only; it does not authorize DDL, DML,
   grants seeding, Pinecone writes, A4 fire, Hermes production retrieval, or
   populate-pass writes.

## Why This Was Blocked

The current source stack uses `hermes_authorization` for two different gates:

1. **Conference visibility gate**: "May Hermes see this conference at all?"
   - Shape in archived HITL OPS v1 SQL:
     `conference_id`, `allowed_at`, `allowed_by`, `allowed_call_type`,
     `authorization_source`, `rationale`
   - Consumed by `vw_conference_ledger_hermes` with
     `LEFT JOIN hermes_authorization ha USING (conference_id)` and
     `ha.allowed_at IS NOT NULL`

2. **Caller-to-client authority gate**: "May this caller claim this
   `client_slug`?"
   - Shape in the current K2 contract:
     `user_email`, `client_slug`, `deleted_at`
   - Verification query:
     `SELECT 1 FROM hermes_authorization WHERE user_email = @caller_identity AND client_slug = @caller_client_slug AND deleted_at IS NULL`

Those are not the same table contract. Combining them into one DDL would either:

- omit fields required by the view queue gate,
- omit fields required by caller authorization,
- create nullable mixed-purpose rows with ambiguous semantics, or
- silently make `hermes_authorization` mean two incompatible things.

## Source Evidence

| Source | Evidence |
|---|---|
| `docs/SingleBrain_Handoff_2026_06_02_bq_auth_authz_table_alignment.md` | `hermes_authorization` is missing / placement TBD; HITL OPS apply-owner must confirm placement, IAM boundary, retention, and ownership before DDL fires. |
| `reports/hermes-citation-surface-migration-spec.md` | Hermes authorization and resolver-map tables are apply-owner/TBD; `single_brain_audit` is a candidate, not final. It also describes an ALTER of `client_slug` on an assumed existing `hermes_authorization` table. |
| `reports/pinecone-k2-client-contract.md` | The K2 helper expects caller authority through `user_email + client_slug + deleted_at IS NULL`. |
| `E:\HITL OPS\PLAN.md` v2.10 | The plan says real BQ project/dataset is `high-bee-492616-f4.single_brain_audit`, but also preserves dataset placement as apply-owner-confirmed before DDL. It defines a two-table authority model in prose while the queue query still joins `hermes_authorization` by `conference_id`. |
| `E:\HITL OPS\reports\hermes-plan-v1-postgrill-archived-2026-05-27.md` | Archived SQL defines `hermes_authorization` as a conference visibility table, not a caller-to-client grant table. |

## Pre-build Gate

This packet itself passes the Pre-build Gate:

| Question | Result | Rationale |
|---|---|---|
| Worth answering more than once? | YES | Single Brain, HITL OPS, Hermes Phase 0/1, populate-pass, and A4 all re-read this boundary. |
| Changes as the business changes? | YES | Dataset ownership, IAM, retention, caller grants, visibility grants, and helper semantics evolve. |
| More than one recurring asker? | YES | Josh, HITL OPS apply-owner, Hermes helper implementer, A4/populate-pass reviewers, and launch-ledger checks all depend on it. |

If the decision introduces a new table name such as
`hermes_conference_visibility`, that table also needs its own Pre-build Gate
row or ADR/Tracker entry before DDL.

## Recommended Decision Shape

Decision confirmed: do not apply a single mixed-purpose
`hermes_authorization` table.

Confirmed split:

1. `hermes_authorization`
   - Purpose: caller-to-client grant.
   - Required by: `pinecone_k2_client` authority verification.
   - Core fields: `user_email`, `client_slug`, `granted_at`, `granted_by`,
     `deleted_at`.

2. `hermes_conference_visibility`
   - Purpose: conference-level Hermes visibility / queue gate.
   - Required by: `vw_conference_ledger_hermes`.
   - Core fields: `conference_id`, `allowed_at`, `allowed_by`,
     `allowed_call_type`, `authorization_source`, `rationale`, `deleted_at`.

The one-table alternative is rejected for this decision.

## Required Apply-owner Decisions

Confirmed before DDL:

1. Final BigQuery project and dataset:
   `high-bee-492616-f4.single_brain_audit`.

2. Ownership: Josh owns schema/migration decisions for this boundary.

3. IAM boundary:
   - Analyzer: view-only, no base-table read.
   - Helper: no raw caller-supplied slug trust; use stored procedure/security
     view or explicitly documented base-table residual.
   - Audit-role access required for raw denial events.

4. Retention/deletion:
   - Soft-delete via `deleted_at`.
   - No physical purge without legal-hold/DSAR review.
   - Grant and visibility rows retain under the same audit retention policy as
     `pinecone_query_audit` until superseded.

5. Schema split:
   - `hermes_authorization`: caller-to-client authority.
   - `hermes_conference_visibility`: conference visibility.

6. Launch-ledger order:
   - `client_scope_assignments` completeness check precedes both
     populate-pass and any `hermes_authorization.client_slug` grant path.

## R1/R2/R3 Gates Before Any DDL

### R1 - Schema Mechanics

PASS only if:

- exact table name(s), fields, modes, partitioning/clustering, and retention
  semantics are listed,
- no `DEFAULT NULL` BigQuery syntax appears,
- no inferred `client_slug` source appears,
- conference visibility and caller authority are not conflated.

### R2 - Staff-engineer Challenge

PASS only if:

- reviewers agree the chosen schema enforces two distinct gates,
- reviewers agree the dataset/IAM boundary is correct,
- reviewers agree the downstream view/helper queries can be evaluated without
  ambiguity,
- reviewers agree a green DDL receipt would not imply Hermes Phase 1 readiness.

### R3 - Concrete Payload

PASS only on a concrete one-shot payload or approved equivalent that:

- re-runs live absence/shape checks,
- preserves full SQL serialization,
- captures service identity, BigQuery job IDs, table-shape proof, and final
  active/deactivated helper state,
- emits explicit no-DML/no-Pinecone/no-A4/no-Hermes/no-populate-pass statements.

## Stop Lines

- Do not apply `hermes_authorization` DDL from this packet.
- Do not create resolver-map or lifecycle tables in the same fire.
- Do not seed grants.
- Do not run BigQuery DML.
- Do not write Pinecone metadata.
- Do not mutate Drive or Slack.
- Do not run A4 fire-prep/apply.
- Do not run Hermes production retrieval.
- Do not run historical `client_slug` populate-pass write proof.

## Next Safe Step

Draft a separate apply packet with exact DDL for the confirmed split, including
a Pre-build Gate row or ADR/Tracker entry for `hermes_conference_visibility`,
then run R1/R2/R3. Do not apply DDL until the operator separately authorizes the
bounded production fire.
