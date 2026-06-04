# Hermes Conference Ledger View Migration Packet - 2026-06-03

**Status:** VIEW DDL APPLIED 2026-06-04 / HERMES PHASE 1 NO-GO  
**Workstream:** Verbatim-Substrate-Pivot Wave A Apply / Hermes  
**Target surface:** `high-bee-492616-f4.single_brain_audit.vw_conference_ledger_hermes`  
**Prepared after:** Hermes authorization split DDL PASS on 2026-06-03

## 0. Stop Line

This packet was documentation-only and did not itself authorize production DDL.
The view DDL was later applied under the separate bounded operator
authorization recorded in
`active/verification/hermes-conference-ledger-view-apply-result-2026-06-04.json`.

This packet still does not authorize:

- BigQuery DML
- grant seeding
- resolver-table DDL
- Pinecone metadata write
- Drive mutation
- Slack mutation
- n8n workflow mutation beyond the already-completed bounded apply helper
  lifecycle
- A4 fire
- Hermes production retrieval
- historical `client_slug` populate-pass write

The next production action still requires its own explicit bounded operator
authorization.

## 1. Resume Context

`active/verification/hermes-authorization-ddl-apply-result-2026-06-03.json`
records `HERMES_DDL_APPLY_PASS` for the Hermes authorization split:

- `hermes_authorization` now exists as caller-to-client authorization.
- `hermes_conference_visibility` now exists as conference-level Hermes visibility.
- Both tables were verified live and empty immediately after apply.
- The one-shot apply helper was deactivated after execution.

The archived Hermes plan view joined `conference_ledger` to
`hermes_authorization` by `conference_id`. That join is no longer valid after
the split. Conference visibility now belongs to `hermes_conference_visibility`;
caller-to-client authorization belongs to `hermes_authorization` and must not be
used as a conference visibility table.

## 2. Purpose

Migrate the Hermes read surface so Hermes can query a coarse, system-level
conference visibility view instead of raw `conference_ledger`.

The view must enforce both Hermes visibility gates:

1. `conference_ledger.processing_status = 'promoted'`
2. A non-deleted `hermes_conference_visibility` row exists with
   `allowed_at IS NOT NULL`

The view must not implement per-caller authorization. Per-caller K2 checks
remain a helper/runtime responsibility using `hermes_authorization` plus
conference-to-client assignment state.

## 3. Pre-Build Gate

| Gate question | Answer | Rationale |
|---|---:|---|
| Does this artifact need to exist? | YES | The archived view spec points at the wrong table after the split. |
| Is this the minimal durable artifact? | YES | A packet is needed before any production view DDL because this view is a load-bearing read boundary. |
| Is its owner and lifecycle clear? | YES | It is a Hermes migration packet under `reports/`; production apply is separately gated. |

## 4. Migration Invariant

`vw_conference_ledger_hermes` is a static, coarse-grained read surface. It may
show only conferences that are both promoted and explicitly Hermes-visible.

It must not:

- infer authorization from organizer email or folder domain
- join `hermes_authorization` by `conference_id`
- make a caller-specific access decision
- grant access by absence of a row
- expose deleted visibility rows

## 5. Candidate View DDL

R1 proved that live `conference_ledger` has no `deleted_at` column. ADR-0011
resolves the ledger-side tombstone predicate as "latest ledger row wins, then
require the active row to be promoted." The SELECT body below was validated with
`dryRun=true` in
`active/verification/hermes-view-tombstone-predicate-resolution-2026-06-03.json`.

This exact SQL was applied under separate bounded operator authorization on
2026-06-04. See Section 17 and
`active/verification/hermes-conference-ledger-view-apply-result-2026-06-04.json`.

```sql
CREATE OR REPLACE VIEW
  `high-bee-492616-f4.single_brain_audit.vw_conference_ledger_hermes`
AS
WITH latest_conference_ledger AS (
  SELECT * EXCEPT(row_rank)
  FROM (
    SELECT
      cl.*,
      ROW_NUMBER() OVER (
        PARTITION BY conference_id
        ORDER BY
          last_updated_at DESC,
          CASE WHEN processing_status = 'promoted' THEN 0 ELSE 1 END DESC,
          promoted_at DESC,
          discovered_at DESC,
          execution_id DESC
      ) AS row_rank
    FROM
      `high-bee-492616-f4.single_brain_audit.conference_ledger` AS cl
  )
  WHERE row_rank = 1
),
active_client_scope AS (
  SELECT
    conference_id,
    ARRAY_AGG(client_slug ORDER BY assigned_at DESC LIMIT 1)[OFFSET(0)] AS client_slug,
    COUNT(*) AS active_assignment_count
  FROM
    `high-bee-492616-f4.single_brain_audit.client_scope_assignments`
  WHERE
    deleted_at IS NULL
    AND supersedes_assignment_id IS NULL
  GROUP BY
    conference_id
)
SELECT
  cl.conference_id,
  cl.processing_status,
  cl.organizer_email,
  cl.meeting_title,
  cl.meeting_date,
  cl.recording_file_id,
  acs.client_slug,
  acs.active_assignment_count,
  hcv.allowed_call_type AS call_type,
  hcv.allowed_at,
  hcv.allowed_by,
  hcv.authorization_source,
  'allowed' AS hermes_visibility
FROM
  latest_conference_ledger AS cl
INNER JOIN
  `high-bee-492616-f4.single_brain_audit.hermes_conference_visibility` AS hcv
ON
  cl.conference_id = hcv.conference_id
LEFT JOIN
  active_client_scope AS acs
ON
  cl.conference_id = acs.conference_id
WHERE
  cl.processing_status = 'promoted'
  AND hcv.allowed_at IS NOT NULL
  AND hcv.deleted_at IS NULL;
```

### Candidate Notes

- `client_slug` is sourced from `client_scope_assignments`, not inferred from
  organizer email and not sourced from caller grants.
- The ledger-side tombstone/demotion predicate is latest-row selection plus
  `processing_status = 'promoted'`; the view must not reference nonexistent
  `conference_ledger.deleted_at`.
- `active_assignment_count` is exposed so downstream review can detect ambiguous
  active conference-to-client assignments before any Hermes retrieval.
- `client_scope_assignments.supersedes_assignment_id IS NULL` keeps display
  state on the current non-superseded assignment row.
- The view still returns zero rows while `hermes_conference_visibility` is empty.
- `CREATE OR REPLACE VIEW` is intentionally used so the same packet can cover
  either initial creation or replacement, after R3 confirms current live state.

## 6. R1 Requirements

R1 must be read-only and must produce concrete evidence for:

- whether `vw_conference_ledger_hermes` currently exists
- live schema for `conference_ledger`
- live schema for `hermes_conference_visibility`
- live schema for `client_scope_assignments`
- existence of latest-row ordering fields on `conference_ledger`:
  `last_updated_at`, `promoted_at`, `discovered_at`, and `execution_id`
- existence and data type of `client_scope_assignments.assigned_at`
- whether `client_scope_assignments.deleted_at` and
  `client_scope_assignments.supersedes_assignment_id` exist
- whether the candidate DDL compiles against live schemas

R1 blocks apply if any referenced column is absent, if the view already exists
with materially different semantics that need migration planning, if the
candidate leaks a raw or inferred authorization path, or if the latest-row
ordering no longer matches ADR-0011.

## 7. R2 Requirements

R2 must review the security boundary:

- confirm the view is coarse system visibility only
- confirm K2 per-caller authorization remains outside the view
- confirm the view does not use `hermes_authorization`
- confirm `client_slug` is not inferred from organizer domain
- confirm ADR-0011 latest-ledger-row ordering is the correct ledger-side
  tombstone/demotion predicate
- confirm ambiguous `client_scope_assignments` rows do not silently authorize a
  caller
- confirm this packet does not unblock Hermes production retrieval by itself

## 8. R3 Requirements

R3 must validate the exact production payload before apply:

- build or clone a bounded inactive one-shot helper
- run static node validation where applicable
- run read-only preflight against all referenced BigQuery objects
- validate the exact `CREATE OR REPLACE VIEW` SQL
- confirm the helper is inactive before and after validation
- emit a JSON receipt under `active/verification/`

R3 must not apply the view DDL unless a later operator authorization explicitly
names this packet and the exact SQL.

## 9. Future Apply Receipt Requirements

A future view DDL apply receipt must include:

- operator authorization text
- one-shot helper workflow ID
- execution ID
- BigQuery job ID
- final helper active state
- post-apply `tables.get` or equivalent view metadata
- a dry read proving the view is queryable
- row-count observation
- explicit confirmation that no DML, grants, resolver DDL, Pinecone writes,
  Drive mutations, Slack mutations, A4 fire, Hermes retrieval, or historical
  `client_slug` populate-pass write occurred

## 10. Post-Apply State

Even after a future `VIEW_DDL_PASS`, these remain blocked:

- Hermes Phase 1 production retrieval
- A4 fire
- historical `client_slug` populate-pass write
- grant seeding
- resolver-table DDL
- Pinecone metadata writes

The view migration only repairs the stale read-surface join from
`hermes_authorization` to `hermes_conference_visibility`.

## 11. Recommended Next Boundary

Recommended next safe step: keep Hermes Phase 1, A4 fire, grant seeding,
resolver-table DDL, Pinecone writes, and historical `client_slug` populate-pass
blocked until their separate gates and authorizations are satisfied.

## 12. R1 Live Schema Review - 2026-06-03

**Receipt:** `active/verification/hermes-conference-ledger-view-r1-schema-review-2026-06-03.json`  
**Helper:** `KCltRjdflSnbXY8Z` (`hermes-view-r1-schema-review-2026-06-03`)  
**Executions:** `99799`, `99806`  
**Final helper active state:** `false`

R1 verdict: `R1_SCHEMA_REVIEW_BLOCKED`.

Live evidence:

- `conference_ledger` exists with `numRows="2881"`, 25 fields, partitioned on
  `discovered_at`, clustered by `conference_id, processing_status`.
- `conference_ledger.deleted_at` is absent.
- `hermes_conference_visibility` exists, is empty, and has the required
  conference visibility fields including `allowed_at`, `allowed_call_type`,
  `authorization_source`, and nullable `deleted_at`.
- `client_scope_assignments` exists, is empty, and has `conference_id`,
  `client_slug`, `assigned_at`, and nullable `deleted_at`.
- `hermes_authorization` exists, is empty, and remains caller-to-client only.
- `vw_conference_ledger_hermes` does not exist; `tables.get` returned 404.
- Candidate view DDL dry-run returned HTTP 400.

R1 blockers:

- `conference_ledger.deleted_at_missing`
- `candidate_view_ddl_dry_run_failed`

No BigQuery DDL, BigQuery DML, grant seeding, resolver-table DDL, Pinecone
write, Drive mutation, Slack mutation, A4 fire, Hermes retrieval, or historical
`client_slug` populate-pass write occurred.

## 13. Tombstone Predicate Resolution - 2026-06-03

**ADR:** `docs/adr/0011-hermes-ledger-visibility-tombstone-predicate.md`  
**Receipt:** `active/verification/hermes-view-tombstone-predicate-resolution-2026-06-03.json`  
**Helper:** `TUpayvJualJzThAN` (`hermes-view-tombstone-resolution-r1-2026-06-03`)  
**Execution:** `99922`  
**Final helper active state:** `false`

Resolution verdict: `TOMBSTONE_PREDICATE_RESOLUTION_PASS`.

Resolved predicate:

- Do not add or reference `conference_ledger.deleted_at`.
- Compute `latest_conference_ledger` by `conference_id`.
- Order rows by `last_updated_at DESC`, fail-closed non-promoted tie-break,
  `promoted_at DESC`, `discovered_at DESC`, and `execution_id DESC`.
- Require the selected row to have `processing_status = 'promoted'`.
- Continue enforcing grant deletion through
  `hermes_conference_visibility.deleted_at IS NULL`.
- Continue filtering assignment display state through
  `client_scope_assignments.deleted_at IS NULL` and
  `supersedes_assignment_id IS NULL`.

The revised SELECT body dry-run passed with `ok=true`, `httpCode=200`,
`totalBytesProcessed="423188"`, and 13 output fields:
`conference_id`, `processing_status`, `organizer_email`, `meeting_title`,
`meeting_date`, `recording_file_id`, `client_slug`,
`active_assignment_count`, `call_type`, `allowed_at`, `allowed_by`,
`authorization_source`, and `hermes_visibility`.

No BigQuery DDL, BigQuery DML, grant seeding, resolver-table DDL, Pinecone
write, Drive mutation, Slack mutation, A4 fire, Hermes retrieval, or historical
`client_slug` populate-pass write occurred.

## 14. R2 Security Boundary Review - 2026-06-03

**Receipt:** `active/verification/hermes-conference-ledger-view-r2-security-review-2026-06-03.json`  
**Review type:** Codex staff-engineer security-boundary review  
**External review status:** not requested

R2 verdict: `R2_SECURITY_BOUNDARY_PASS`.

R2 decision: `ADVANCE_TO_R3_VALIDATION_ONLY`.

Confirmed boundaries:

- The view is a coarse system visibility surface only: latest ledger row must be
  `promoted`, and a non-deleted `hermes_conference_visibility` grant with
  `allowed_at IS NOT NULL` must exist.
- K2 per-caller authorization remains outside this view and must be enforced by
  Hermes helper/runtime logic using `hermes_authorization` plus
  conference-to-client assignment state.
- The candidate SQL does not reference `hermes_authorization` and does not infer
  `client_slug` from organizer email, folder domain, participant domain, or
  caller grants.
- ADR-0011 latest-ledger-row ordering is accepted as the ledger-side
  tombstone/demotion predicate for this view.
- Ambiguous active `client_scope_assignments` rows do not authorize a caller by
  themselves. The view exposes `active_assignment_count`; downstream Hermes
  retrieval must not treat the selected `client_slug` as a K2 pass and must fail
  closed or route to explicit review when `active_assignment_count != 1`.
- This packet still does not unblock Hermes production retrieval, A4 fire,
  historical `client_slug` populate-pass writes, grant seeding, resolver-table
  DDL, Pinecone metadata writes, Drive mutation, or Slack mutation.

R3 must validate the exact production payload and current live state before any
operator authorization request for view DDL. No BigQuery DDL, BigQuery DML,
grant seeding, resolver-table DDL, Pinecone write, Drive mutation, Slack
mutation, n8n workflow mutation, A4 fire, Hermes retrieval, or historical
`client_slug` populate-pass write occurred during R2.

## 15. R3 Pre-Authorization Readiness - 2026-06-03

**Receipt:** `active/verification/hermes-conference-ledger-view-r3-preauth-readiness-2026-06-03.json`

R3 readiness verdict: `R3_HELPER_AUTH_REQUIRED`.

Prepared evidence:

- The exact fenced `CREATE OR REPLACE VIEW` SQL hashes to
  `048343bdcde463fbd0ac52c285607ab98e2c583447e2927a80612ccf4b1b1a8f`,
  matching the prior resolved packet hash.
- Direct local `bq query --dry_run --use_legacy_sql=false` cannot complete
  because Workspace reauthentication fails in the non-interactive shell.
- Existing helper `TUpayvJualJzThAN` remains inactive and validates with zero
  errors, but n8n refuses webhook triggering while inactive.
- Existing helper `TUpayvJualJzThAN` is not sufficient for a full R3 PASS
  because it dry-runs the SELECT body and records the create-view hash, but it
  does not dry-run the exact `CREATE OR REPLACE VIEW` DDL payload.

R3 is therefore blocked on explicit bounded helper-lifecycle authorization. The
next authorization should be limited to cloning or creating an inactive one-shot
n8n helper, running validateOnly/static validation, activating only if needed
for a guarded read-only validation fire, running read-only BigQuery preflight
against the referenced objects, dry-running the exact view DDL, then
deactivating and confirming final active state `false`.

This readiness step did not authorize or perform BigQuery DDL, BigQuery DML,
grant seeding, resolver-table DDL, Pinecone write, Drive mutation, Slack
mutation, n8n workflow creation/update/activation/deactivation/deletion, A4
fire, Hermes production retrieval, or historical `client_slug` populate-pass
write.

## 16. R3 Concrete Payload Validation - 2026-06-03

**Receipt:** `active/verification/hermes-conference-ledger-view-r3-validation-2026-06-03.json`  
**Helper:** `9wRKEQ1iJGZgoCjy` (`hermes-view-r3-validation-2026-06-03`)  
**Execution:** `100141`  
**Final helper active state:** `false`

R3 verdict: `R3_VALIDATION_PASS`.

R3 validation path:

- Created one inactive bounded helper for this validation.
- Pre-create workflow validation passed with zero errors and two expected
  warnings.
- Created-helper workflow validation passed with zero errors and two expected
  warnings.
- Activation operation passed `validateOnly=true`.
- Helper was activated only for the guarded read-only webhook fire, then
  deactivated immediately afterward.
- Final helper state was confirmed inactive at `2026-06-03T16:02:23.472Z`.

R3 live evidence:

- Exact `CREATE OR REPLACE VIEW` SQL hash:
  `048343bdcde463fbd0ac52c285607ab98e2c583447e2927a80612ccf4b1b1a8f`.
- `dryRun:exact_create_or_replace_view` passed with `ok=true`,
  `httpCode=200`, `jobComplete=true`, and `totalBytesProcessed="0"`.
- `conference_ledger` exists with `numRows="2886"`, 25 fields, and no
  `deleted_at` column.
- `hermes_conference_visibility` exists, remains empty, and has 10 fields.
- `client_scope_assignments` exists, remains empty, and has 13 fields.
- `hermes_authorization` exists, remains empty, and has 10 fields.
- `vw_conference_ledger_hermes` still does not exist; `tables.get` returned
  expected 404.
- The resolved SELECT body dry-run passed with 13 output fields and
  `totalBytesProcessed="423452"`.
- The read-only resolved SELECT count returned `row_count="0"`, as expected
  while `hermes_conference_visibility` is empty.

R3 closes the review chain only. It does not authorize production view DDL. No
BigQuery DDL, BigQuery DML, grant seeding, resolver-table DDL, Pinecone write,
Drive mutation, Slack mutation, A4 fire, Hermes retrieval, or historical
`client_slug` populate-pass write occurred.

## 17. Production View DDL Apply - 2026-06-04

**Receipt:** `active/verification/hermes-conference-ledger-view-apply-result-2026-06-04.json`  
**Helper:** `LnKCjfcraLV1dHQY` (`hermes-view-ddl-apply-2026-06-04`)  
**Execution:** `100464`  
**BigQuery job:** `job_pFoFcEv6NXYUBLnmNMYcRctzyUFM`  
**Final helper active state:** `false`

Apply verdict: `VIEW_DDL_APPLY_PASS`.

Operator authorization was explicitly limited to creating or replacing
`high-bee-492616-f4.single_brain_audit.vw_conference_ledger_hermes` with the
exact SQL in this packet, hash
`048343bdcde463fbd0ac52c285607ab98e2c583447e2927a80612ccf4b1b1a8f`.

Apply evidence:

- Preflight `dryRun:exact_create_or_replace_view` passed with `ok=true`,
  `httpCode=200`, and `totalBytesProcessed="0"`.
- `conference_ledger` existed with `numRows="2889"`, 25 fields, and no
  `deleted_at` column.
- `hermes_conference_visibility`, `client_scope_assignments`, and
  `hermes_authorization` all existed and remained empty.
- Pre-apply `vw_conference_ledger_hermes` returned expected 404.
- The authorized `CREATE OR REPLACE VIEW` job completed successfully with job
  `job_pFoFcEv6NXYUBLnmNMYcRctzyUFM`, state `DONE`, and no errors.
- Post-apply `tables.get` confirmed `vw_conference_ledger_hermes` exists as
  type `VIEW`, with 13 fields and view query hash
  `3bbd6059d630ee86d53505d053a00224061a9ace6aba7680462b23f7c95edbc7`.
- Post-apply dry read passed.
- Post-apply read-only count returned `row_count="0"`, expected while
  `hermes_conference_visibility` is empty.

No BigQuery DML, grant seeding, resolver-table DDL, Pinecone write, Drive
mutation, Slack mutation, A4 fire, Hermes retrieval, or historical
`client_slug` populate-pass write occurred.
