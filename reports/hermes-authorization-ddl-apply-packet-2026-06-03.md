# Hermes Authorization Split DDL Apply Packet - 2026-06-03

**Status:** APPLIED 2026-06-03 / DDL PASS; DOWNSTREAM GATES REMAIN NO-GO.

**Scope:** Prepare the bounded production DDL review surface for the confirmed
Hermes authorization split in
`high-bee-492616-f4.single_brain_audit`:

1. `hermes_authorization` - caller-to-client authority grants.
2. `hermes_conference_visibility` - conference-level Hermes visibility grants.

This packet did not itself authorize BigQuery DDL. Production DDL was applied
only after explicit bounded operator authorization, R1/R2/R3 review, fresh live
absence checks, and receipt capture. The completed apply did not authorize
BigQuery DML, grant seeding, Pinecone writes, Drive mutation, Slack mutation,
Hermes production retrieval, A4 fire, view migration, resolver-table creation,
or a historical `client_slug` populate-pass write.

## Apply Result

Production DDL applied successfully on 2026-06-03:

- Receipt:
  `active/verification/hermes-authorization-ddl-apply-result-2026-06-03.json`
- Helper workflow: `gt6JsfTFrZIofn3s`
  (`hermes-authorization-split-DDL-r3-helper-2026-06-03`), final active state
  `false`.
- Apply execution: `99614`.
- BigQuery jobs:
  - `hermes_authorization`: `job_6TdD7Ltv36aOjr8ELqbsXJPpbRv7`
  - `hermes_conference_visibility`: `job_2FOmyizkgqcmIJKvube7lxmeD7Wx`
- Final table proofs: both tables exist in
  `high-bee-492616-f4.single_brain_audit`, have matching schemas,
  partitioning, clustering, and `numRows="0"`.

Downstream gates remain red: no grants were seeded, no view was migrated, no
K2 helper was implemented, no historical `client_slug` populate-pass write was
authorized, A4 remains NO-GO, and Hermes Phase 1 remains NO-GO.

## Resume Context

The prior session closed U16 and confirmed the Hermes split:

- U16 receipt:
  `active/verification/u16-client-scope-assignments-apply-result-2026-06-03.json`
- U16 result: `client_scope_assignments` exists, has the approved 13-field
  schema, `assigned_at` DAY partitioning, `client_slug, conference_id`
  clustering, and `numRows="0"`.
- Hermes state during the U16 fresh preflight/apply checks:
  `hermes_authorization` returned 404 / `NOT_FOUND`.
- Decision packet:
  `reports/hermes-authorization-placement-schema-review-packet-2026-06-03.md`
- Decision: `hermes_authorization` is caller-to-client only;
  `hermes_conference_visibility` owns conference visibility; Josh owns
  schema/migration decisions; analyzer is view-only; helper must not trust a
  caller-supplied slug; both tables soft-delete through `deleted_at`.

`hermes_conference_visibility` is a new named substrate table, so its
Pre-build Gate paper trail is recorded in Tracker row #30 before any DDL fire.

## Pre-build Gate For This Packet

This packet is a new `reports/` artifact, so the Pre-build Gate was applied:

| Question | Verdict | Reason |
|---|---|---|
| Worth answering more than once? | YES | Future R1/R2/R3 reviewers, operator authorization, apply receipts, and closeout sessions all need one stable review surface. |
| Changes as the business changes? | YES | Live table existence, exact schemas, IAM, retention, review status, and downstream view/helper readiness can change. |
| More than one recurring asker? | YES | Josh, R1/R2/R3 reviewers, A4/Hermes gate evaluators, HITL OPS apply owners, and future K2 consumers all read this boundary. |

Verdict: PASS. The report artifact is justified. It does not itself create any
live object.

## Pre-build Gate For `hermes_conference_visibility`

The table itself also passes the Pre-build Gate:

| Question | Verdict | Reason |
|---|---|---|
| Worth answering more than once? | YES | Every Hermes queue/view check re-asks whether a conference is visible to Hermes. |
| Changes as the business changes? | YES | Visibility grants, allowed call types, authorization source, revocation, retention, and DSAR/legal-hold posture evolve. |
| More than one recurring asker? | YES | Hermes analyzer, HITL OPS apply owner, A4/Hermes launch ledger, security/audit review, and future retrieval agents need the answer. |

Verdict: PASS. Tracker row #30 records this table-level disposition.

No ADR is required for this passing gate. Per `docs/adr/README.md`, ADRs are
for load-bearing Pre-build Gate rejections or equivalent architectural
rejections.

## Current Live State

Last available live proof from the U16 apply receipt, 2026-06-03:

| Surface | Result |
|---|---|
| `client_scope_assignments` | LIVE / EMPTY, schema match, `numRows="0"` |
| `hermes_authorization` | NOT_FOUND during U16 preflight/apply checks |
| `hermes_conference_visibility` | Not checked in the U16 receipt; future preflight must prove absence or halt on existing shape |
| `conference_ledger` | Reachable control table; U16 receipt saw `numRows` 2865/2867 across preflight/apply windows |

Interpretation:

- U16 existence is no longer the blocker.
- Hermes DDL remains blocked because no separate production authorization,
  R1/R2/R3 review, or fresh two-table live absence/shape receipt exists.
- `hermes_conference_visibility` must not be assumed absent. Fresh preflight
  must verify it.

## Candidate Production DDL

Production apply must use StandardSQL. Do not add `IF NOT EXISTS`. If either
table exists at apply time, halt and compare its live shape instead of silently
no-oping.

### `hermes_authorization`

Purpose: verify that a caller identity may claim a `client_slug` for Hermes K2
helper calls.

```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.hermes_authorization` (
  authorization_id STRING NOT NULL,
  user_email STRING NOT NULL,
  client_slug STRING NOT NULL,
  granted_at TIMESTAMP NOT NULL,
  granted_by STRING NOT NULL,
  grant_source STRING NOT NULL,
  rationale STRING,
  deleted_at TIMESTAMP,
  deleted_by STRING,
  deletion_reason STRING
)
PARTITION BY DATE(granted_at)
CLUSTER BY client_slug, user_email;
```

Expected final shape:

- field count: 10
- required fields: `authorization_id`, `user_email`, `client_slug`,
  `granted_at`, `granted_by`, `grant_source`
- nullable fields: `rationale`, `deleted_at`, `deleted_by`,
  `deletion_reason`
- time partitioning: `DAY`, field `granted_at`
- clustering: `client_slug`, `user_email`
- initial row count: `0`
- active-grant predicate:
  `user_email = @caller_identity AND client_slug = @caller_client_slug AND deleted_at IS NULL`

Single-line DDL string for n8n/JSON payload serialization:

```text
CREATE TABLE `high-bee-492616-f4.single_brain_audit.hermes_authorization` (authorization_id STRING NOT NULL, user_email STRING NOT NULL, client_slug STRING NOT NULL, granted_at TIMESTAMP NOT NULL, granted_by STRING NOT NULL, grant_source STRING NOT NULL, rationale STRING, deleted_at TIMESTAMP, deleted_by STRING, deletion_reason STRING) PARTITION BY DATE(granted_at) CLUSTER BY client_slug, user_email;
```

### `hermes_conference_visibility`

Purpose: record whether Hermes may see a conference at all, independent of
caller-to-client authority.

```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.hermes_conference_visibility` (
  visibility_id STRING NOT NULL,
  conference_id STRING NOT NULL,
  allowed_at TIMESTAMP NOT NULL,
  allowed_by STRING NOT NULL,
  allowed_call_type STRING NOT NULL,
  authorization_source STRING NOT NULL,
  rationale STRING,
  deleted_at TIMESTAMP,
  deleted_by STRING,
  deletion_reason STRING
)
PARTITION BY DATE(allowed_at)
CLUSTER BY conference_id, allowed_call_type;
```

Expected final shape:

- field count: 10
- required fields: `visibility_id`, `conference_id`, `allowed_at`,
  `allowed_by`, `allowed_call_type`, `authorization_source`
- nullable fields: `rationale`, `deleted_at`, `deleted_by`,
  `deletion_reason`
- time partitioning: `DAY`, field `allowed_at`
- clustering: `conference_id`, `allowed_call_type`
- initial row count: `0`
- active-visibility predicate:
  `conference_id = @conference_id AND deleted_at IS NULL`

Single-line DDL string for n8n/JSON payload serialization:

```text
CREATE TABLE `high-bee-492616-f4.single_brain_audit.hermes_conference_visibility` (visibility_id STRING NOT NULL, conference_id STRING NOT NULL, allowed_at TIMESTAMP NOT NULL, allowed_by STRING NOT NULL, allowed_call_type STRING NOT NULL, authorization_source STRING NOT NULL, rationale STRING, deleted_at TIMESTAMP, deleted_by STRING, deletion_reason STRING) PARTITION BY DATE(allowed_at) CLUSTER BY conference_id, allowed_call_type;
```

## Required Fresh Production Preflight

Before any apply, run a fresh `sb-preflight-receipts` pass or an approved
equivalent that emits a receipt under `active/verification/`.

Minimum fresh preflight requirements:

- explicit operator authorization naming both exact table identifiers and this
  packet path,
- n8n-direct or approved SA-JWT equivalent available for credential/workflow
  receipt collection,
- read-only absence or shape proof for `hermes_authorization`,
- read-only absence or shape proof for `hermes_conference_visibility`,
- control proof for `conference_ledger`,
- proof that `client_scope_assignments` remains live with the U16 shape,
- proof that the helper lifecycle will deactivate after apply,
- explicit no-DML/no-grant-seeding/no-Pinecone/no-Drive/no-Slack/no-A4/no-Hermes/no-populate-pass
  scope lines.

The U16 receipt cannot be reused as this green light because it did not check
`hermes_conference_visibility` and did not authorize Hermes DDL.

## Required Review Gates Before Apply

### R1 - Schema Mechanics

Reviewer scope:

- Verify both DDL statements exactly match this packet.
- Verify no `DEFAULT NULL`, no `IF NOT EXISTS`, no inferred `client_slug`
  source, and no mixed-purpose rows.
- Verify `hermes_authorization` has only caller-to-client fields.
- Verify `hermes_conference_visibility` has only conference visibility fields.
- Verify partitioning/clustering matches the expected query patterns.
- Verify this packet does not bundle view DDL, resolver-table DDL, grant
  seeding, DML, or production retrieval.

R1 acceptance:

- PASS only if both schemas are exact and no table contract is ambiguous.
- BLOCK on any field/mode/partition/clustering drift or any bundled scope.

### R2 - Staff-engineer Boundary Review

Reviewer scope:

- Challenge whether the two-table split preserves two independent gates.
- Challenge whether adding `authorization_id` / `visibility_id` and revocation
  metadata is sufficient without overloading the tables.
- Challenge whether the analyzer view-only/helper boundary is preserved.
- Challenge whether a green DDL receipt could be mistaken for A4 or Hermes
  Phase 1 readiness.
- Challenge whether the stale `vw_conference_ledger_hermes` references are
  clearly deferred to a separate view-migration packet.

R2 acceptance:

- PASS only if reviewers agree this DDL can be applied independently while
  downstream view/helper/populate-pass gates stay red.
- BLOCK if the packet creates a misleading green state or smuggles view/helper
  semantics into table creation.

### R3 - Concrete Payload Review

R3 cannot pass from this prose packet alone.

Reviewer scope when live n8n-direct tools are available:

- Inspect the concrete one-shot workflow or approved equivalent.
- Verify BigQuery query body serialization preserves both full SQL strings.
- Verify the credential/service identity and exact scope.
- Verify live absence/shape checks run before DDL.
- Verify activation/fire/deactivation or equivalent lifecycle is captured.
- Verify the apply-result receipt captures workflow ID, execution ID, BigQuery
  job IDs, final table shapes, row counts, partitioning, clustering, and final
  active/deactivated helper state.

R3 acceptance:

- PASS only on a concrete payload with live-tool validation.
- BLOCK if the payload cannot be inspected, helper final state is not provable,
  or either SQL string is truncated/reformatted unsafely.

## Authorization Text Required

Before production apply, capture an operator statement with at least this shape:

```text
I authorize the bounded production BigQuery DDL apply for Hermes authorization split tables on 2026-06-03.
Scope is limited to creating high-bee-492616-f4.single_brain_audit.hermes_authorization and high-bee-492616-f4.single_brain_audit.hermes_conference_visibility with the exact schemas, partitioning, and clustering in reports/hermes-authorization-ddl-apply-packet-2026-06-03.md.
No BigQuery DML, grant seeding, view DDL, resolver-table DDL, Pinecone metadata write, Drive mutation, Slack mutation, n8n workflow mutation beyond the bounded one-shot apply helper, A4 fire, Hermes production retrieval, or historical client_slug populate-pass write is authorized by this statement.
```

If the statement is narrower, follow the narrower statement. If it is broader,
this packet still limits the action to the two table creations only.

## Apply-result Receipt Requirements

If production apply is later authorized and all review gates pass, emit:

`active/verification/hermes-authorization-ddl-apply-result-<date>.json`

The receipt must include:

- operator authorization text or source reference,
- git HEAD at fire time,
- UTC/local start and finish timestamps,
- execution mechanism: n8n workflow ID/execution ID or approved equivalent,
- service identity used,
- BigQuery job ID for each table creation,
- pre-apply absence/shape proof for both tables,
- final `tables.get` proof for both tables,
- normalized schema proof with all fields and modes,
- partitioning proof for `granted_at` and `allowed_at`,
- clustering proof for `client_slug, user_email` and
  `conference_id, allowed_call_type`,
- `numRows="0"` for both tables,
- helper final active state,
- explicit no-DML/no-grant-seeding/no-Pinecone/no-Drive/no-Slack/no-A4/no-Hermes/no-populate-pass
  statements,
- failure/partial-apply disposition if any step is not clean.

## Downstream State After A DDL PASS

A future Hermes DDL PASS would mean only this:

- `hermes_authorization` exists as an empty caller-to-client grant table.
- `hermes_conference_visibility` exists as an empty conference visibility
  table.
- The schema split is live and can be consumed by later view/helper work.

A future Hermes DDL PASS would not mean:

- any caller grants have been seeded,
- any conference visibility grants have been seeded,
- `vw_conference_ledger_hermes` has been migrated to
  `hermes_conference_visibility`,
- the K2 helper is implemented or green,
- `client_scope_assignments` is complete,
- historical `client_slug` populate-pass write proof is authorized,
- A4 fire is green,
- Hermes Phase 1 is green.

## View Migration Follow-on

The archived HITL OPS view joined `hermes_authorization` by `conference_id`.
That is no longer valid after the split. A separate packet must migrate
`vw_conference_ledger_hermes` to use `hermes_conference_visibility` for:

- `allowed_call_type`,
- `allowed_at`,
- `deleted_at IS NULL`,
- the `processing_status='promoted'` belt-and-suspenders gate.

This packet intentionally does not create or replace that view. View migration
should run after table DDL exists and after reviewers confirm whether it belongs
in the same authorization boundary or in a separate HITL OPS view packet.

## Stop Lines

- Do not apply DDL from this packet without explicit operator authorization.
- Do not add `IF NOT EXISTS`.
- Do not run BigQuery DML.
- Do not seed `hermes_authorization` grants.
- Do not seed `hermes_conference_visibility` grants.
- Do not create or replace `vw_conference_ledger_hermes` in this fire.
- Do not create resolver-map, lifecycle, quota, claim, or audit tables in this
  fire.
- Do not write Pinecone metadata.
- Do not mutate Drive or Slack.
- Do not mutate production n8n workflows except the bounded one-shot helper
  lifecycle if separately authorized.
- Do not run A4 fire-prep/apply.
- Do not run Hermes production retrieval.
- Do not run a historical `client_slug` populate-pass write proof.

## Recommended Next Step

1. Run R1 schema mechanics review against this packet.
2. Run R2 staff-engineer boundary review.
3. Build the concrete one-shot payload and run R3 with `validate_node`,
   `tools_documentation`, live absence/shape checks, and final deactivation
   proof.
4. Only after R1/R2/R3 PASS, ask Josh for the explicit bounded production DDL
   authorization text.
5. After any future DDL PASS receipt, draft the separate view-migration packet
   before re-running historical `client_slug` no-write preview.

## Source Evidence

- `docs/SingleBrain_Handoff_2026_06_03_u16_applied_hermes_decision_confirmed.md`
- `reports/hermes-authorization-placement-schema-review-packet-2026-06-03.md`
- `docs/SingleBrain_DecisionActionTracker.md` rows #21, #28, and #30
- `reports/pinecone-k2-client-contract.md`
- `reports/hermes-citation-surface-migration-spec.md`
- `reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md`
- `active/verification/u16-client-scope-assignments-apply-result-2026-06-03.json`
- `E:\HITL OPS\PLAN.md`
- `E:\HITL OPS\reports\hermes-plan-v1-postgrill-archived-2026-05-27.md`
