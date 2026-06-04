# Client Scope Assignments Historical Disposition Packet - 2026-06-04

**Status:** PATH A RUNTIME PROOF PASS / NO DML AUTHORIZED / POPULATE-PASS WRITE NOT AUTHORIZED.

**Scope:** Decide the next authority boundary for historical `client_slug`
population over the first-pass `caio-engagements` corpus. This packet does not
seed `client_scope_assignments`, run a populate-pass, write Pinecone metadata,
fire A4, or start Hermes Phase 1.

## Pre-build Gate For This Packet

This is a new `reports/` artifact, so the Pre-build Gate was applied:

| Question | Answer |
|---|---|
| Q1: worth answering more than once? | YES. Every A4/Hermes historical-read checkpoint needs to know whether CSA absence is a deliberate no-assignment disposition or an unseeded blocker. |
| Q2: answer changes as business changes? | YES. Assignment rows, grant sources, counsel state, and conference-to-client ownership can change as Josh/HITL Ops resolves the corpus. |
| Q3: future caller beyond operator-of-moment? | YES. A4 fire-prep, populate-pass runtime proof, Hermes K2 helper, and future audit review all consume this disposition. |

Gate verdict: **PASS**. The packet records a decision boundary; it does not
authorize execution.

## Evidence Read

- `active/verification/client-slug-populate-pass-no-write-refresh-2026-06-04-20260604024940.json`
- `active/verification/client-slug-populate-pass-runtime-2026-06-04.json`
- `reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md`
- `docs/SingleBrain_DecisionActionTracker.md` row #28
- `reports/INDEX.md`
- `reports/velvet-harbor-falcon.md`
- `reports/u16-client-scope-assignments-production-review-packet-2026-06-03.md`
- `reports/hermes-authorization-ddl-apply-packet-2026-06-03.md`

Local `bq` candidate listing was attempted after the preview and remains blocked
by Workspace reauthentication in this non-interactive shell:

```text
Reauthentication failed. cannot prompt during non-interactive execution.
```

Any fresh candidate manifest therefore needs either an interactive operator-side
read or an explicitly authorized bounded read-only n8n helper.

## Current State

The 2026-06-04 no-write refresh proved:

- `conference_ledger` first-pass corpus: 36 ledger record refs / 18 distinct
  conferences / 36 ledger Pinecone refs in `caio-engagements`.
- Pinecone bounded fetch: 34 unique IDs requested, 33 returned, all 33 missing
  `client_slug`.
- Missing target vector: 3 ledger refs still point to one missing duplicated
  target ID and remain excluded until reconciled.
- `client_scope_assignments`: exists with 13 fields, 0 total rows, 0 active
  rows.
- `hermes_authorization`: exists with 10 fields, 0 total rows, 0 active rows.
- `hermes_conference_visibility`: exists with 10 fields, 0 total rows, 0 active
  rows.
- `vw_conference_ledger_hermes`: exists with 13 fields and row_count 0.
- Live skip buckets reconcile: 33 returned in-scope vectors classify as
  `skip_no_assignment`.
- K2 fixture replay passed, including `skip_ambiguous_assignment` and
  raw-Hermes-without-CSA denial.

The 2026-06-04 Path A runtime proof then proved the same corpus as a zero-write
no-op: 33 returned vectors classified as `skip_no_assignment`, zero active
`client_scope_assignments` rows existed for candidates, C11/K2 fixture replay
passed, and `pinecone_metadata_write_count=0`.

Interpretation: the no-write preview prerequisite and Path A runtime proof are
green, but there is no authorized `client_slug` source row for any returned
in-scope historical summary vector. A write-authorized populate-pass against
current state would write zero vectors.

## Decision Needed

Josh/HITL Ops must choose one of these dispositions before any populate-pass
write/no-op runtime proof:

| Option | Meaning | Effect |
|---|---|---|
| A. No assignment / no-op disposition | Confirm that the current first-pass corpus has no authoritative conference-to-client assignments yet. | A separately authorized runtime proof may emit a no-op receipt with zero Pinecone writes and all returned candidates skipped. A4/Hermes remain limited because historical summary records still lack `client_slug`. |
| B. Seed authoritative assignments | Provide or approve a seed manifest mapping specific `conference_id` values to exact `client_slug` values through `client_scope_assignments`. | Requires separate BigQuery DML authorization and review. After seeding, rerun a no-write preview before any Pinecone metadata write. |
| C. Defer | Leave CSA empty and keep the populate-pass gate open. | A4 live fire and Hermes Phase 1 remain NO-GO; no additional production work follows from this packet. |

Recommended next boundary: **Option B only if Josh/HITL Ops can provide an
authoritative seed manifest. Otherwise choose Option A explicitly and run a
bounded no-op runtime proof to record that no current writes are available.**

## Selected Disposition

**2026-06-04 operator disposition:** Josh selected **Option A / Path A**.

Interpretation:

- Current first-pass corpus is treated as having no authoritative
  conference-to-client assignments available for this boundary.
- The separately authorized Path A runtime proof emitted
  `active/verification/client-slug-populate-pass-runtime-2026-06-04.json` with
  `overall_verdict="PASS"` and zero Pinecone writes.
- The completed proof does not authorize BigQuery DML or DDL, Pinecone metadata
  write, A4 fire, Hermes production retrieval, Drive mutation, or Slack
  mutation.
- The next safe boundary is A4 fire-prep validation authorization if Josh/HITL
  Ops accepts proceeding with the no-assignment/no-op disposition. It is not
  live A4 fire authorization.

## Seed Manifest Requirements

Before any BigQuery DML seed apply, the manifest must be a repo artifact or
receipt-scoped payload that records:

- exact target table: `high-bee-492616-f4.single_brain_audit.client_scope_assignments`;
- exact row count and a stable hash of the seed rows;
- `assignment_id`;
- `conference_id`;
- `client_slug`;
- `assignment_source`;
- `assignment_basis`;
- `assigned_at`;
- `assigned_by`;
- optional residency override fields, if applicable;
- `deleted_at = NULL` for active grants;
- proof that no `client_slug` was inferred from organizer domain, participant
  email, folder name, `owning_department`, registry fallback, or raw
  `hermes_authorization` outside normalized CSA.

Allowed `assignment_source` values for this boundary should be one of:

- `manual_operator`;
- `hermes_authorization`, but only when the Hermes-origin authority is
  normalized into `client_scope_assignments`;
- another explicitly documented source approved in the seed packet.

Do not use `auto_organizer_domain` for this historical first-pass unless a
separate ADR or operator disposition explicitly promotes that source; the
current K2 stop line rejects inferred slug sources.

## Review Rounds Required Before DML

Any seed apply packet must pass:

1. R1 live read-only review: target table schema, current row count, duplicate
   active assignment check, candidate manifest hash, and no inferred-source
   evidence.
2. R2 security/K2 review: verifies `client_slug` source authority, multi-active
   conflict behavior, and Hermes raw grant normalization.
3. R3 concrete helper validation: validate the exact BigQuery DML helper payload
   and run a dry-run or read-only preflight where available.

If the seed touches PII/compliance-sensitive fields, add R7 privacy/compliance
review before authorization.

## Authorization Text Required For Future Seed Apply

```text
I authorize the bounded BigQuery DML seed apply for historical client_scope_assignments on <DATE>.
Scope is limited to inserting the exact rows in <SEED_MANIFEST_PATH>, hash <HASH>, into high-bee-492616-f4.single_brain_audit.client_scope_assignments.
The helper lifecycle may create or clone an inactive one-shot n8n helper, validate it, activate only long enough for the guarded apply fire, and deactivate/confirm inactive.

No Pinecone metadata write/upsert/update/delete, BigQuery DDL, resolver-table DDL, Drive mutation, Slack mutation, A4 fire, Hermes production retrieval, historical client_slug populate-pass write, full caio-engagements namespace scan, or DML outside the named seed rows is authorized.
```

This seed authorization text is intentionally not sufficient until a seed
manifest exists and R1/R2/R3 pass.

## Completed No-Op Runtime Proof Authorization

Josh chose Option A and authorized this scope. Codex bound `<DATE>` to the
project-local current date, `2026-06-04`, and emitted
`active/verification/client-slug-populate-pass-runtime-2026-06-04.json`.

Reference text:

```text
I authorize Codex to run a bounded no-op runtime proof for the historical client_slug populate-pass on <DATE>.
Scope is limited to creating or cloning an inactive one-shot n8n helper as needed, validating it, activating only long enough for a guarded runtime proof fire, and deactivating/confirming inactive. The runtime proof may perform read-only BigQuery checks against conference_ledger, client_scope_assignments, hermes_authorization, hermes_conference_visibility, and vw_conference_ledger_hermes; bounded read-only Pinecone describe/fetch in caio-engagements for the ledger-derived first-pass corpus; and C11/K2 fixture replay. It must emit active/verification/client-slug-populate-pass-runtime-<DATE>.json and must perform zero Pinecone writes when no unique active client_scope_assignments rows exist.

No Pinecone metadata write/upsert/update/delete, BigQuery DDL, BigQuery DML, grant seeding, resolver-table DDL, Drive mutation, Slack mutation, A4 fire, Hermes production retrieval, historical client_slug populate-pass write to Pinecone, or full caio-engagements namespace scan is authorized.
```

## Stop Lines

- Do not seed `client_scope_assignments` without a seed manifest, row hash,
  R1/R2/R3, and explicit DML authorization.
- Do not infer `client_slug` from organizer domain, participant email, folder
  name, `owning_department`, registry fallback, or raw caller-supplied slug.
- Do not run a Pinecone metadata write from this packet.
- Do not claim A4 fire-ready from a no-op CSA disposition or runtime proof.
- Do not claim Hermes historical K2 retrieval is green while historical summary
  vectors still lack `client_slug`.
- Do not mutate Drive, Slack, Pinecone, or BigQuery from this docs-only packet.
