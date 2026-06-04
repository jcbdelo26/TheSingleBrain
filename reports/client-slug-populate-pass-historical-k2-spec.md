# Historical `client_slug` Populate-Pass Contract

**Status:** C11 contract plus 2026-06-04 Path A runtime proof PASS. This document does not authorize a live BigQuery DML/DDL, Pinecone write, Drive mutation, Slack mutation, A4 fire, Hermes production retrieval, or further n8n mutation.
**Workstream:** A4/Hermes prep boundary.
**Why it exists:** historical promoted summary records in `caio-engagements` can be missing `client_slug`, while Hermes K2 authorization requires an explicit client slug before any historical read is allowed.

## Decision Summary

| Surface | Contract |
|---|---|
| Unit boundary | Standalone populate-pass. Do not hide this inside `WF-Verbatim-Backfill`. |
| First-pass corpus | `ledger-promoted` Meet records only: ledger rows with `processing_status='promoted'` and `recording_file_id IS NOT NULL`. |
| Out of scope | Blind mutation of the full 1235-vector `caio-engagements` namespace and all non-ledger or non-Meet summary records. |
| Canonical source | `client_scope_assignments` is the only populate-pass source of truth for `client_slug`. |
| Hermes grant surface | If the grant originated in Hermes, the explicit grant must appear as `hermes_authorization.client_slug` and be represented in `client_scope_assignments.assignment_source='hermes_authorization'`. |
| Forbidden sources | Organizer domain, participant email, folder name, `owning_department`, registry fallback, or any inferred value. This is a `no inferred` slug contract. |
| Failure posture | `skip` records that do not resolve to exactly one active assignment and write them to explicit receipt buckets. |
| A4 relationship | A4 writes `client_slug` on new `caio-engagements-transcripts` verbatim chunks; this populate-pass repairs existing `caio-engagements` summary vectors only. |

## Runtime Evidence 2026-06-04

Receipt `active/verification/client-slug-populate-pass-runtime-2026-06-04.json` proved the Path A no-assignment/no-op disposition against live read-only surfaces:

- First-pass corpus: 36 ledger refs / 18 conferences / 34 unique Pinecone vector IDs requested.
- Returned vectors: 33, all missing `client_slug`.
- Assignment authority: `client_scope_assignments` existed but had zero active rows for candidates.
- Runtime buckets: 33 `skip_no_assignment`, 0 would-populate, 0 Pinecone writes.
- Fixture replay: PASS for the allowed/denied matrix, including `skip_ambiguous_assignment` and raw-Hermes-without-CSA denial.

The proof satisfies the runtime receipt requirement as a zero-write no-op. It does not repair historical summary vectors and does not authorize a future write.

## Input Contract

The candidate set for the first pass is bounded to promoted meeting records that can be tied to a ledger conference row:

- The ledger row is a Meet-derived record.
- The ledger row is `ledger-promoted`, meaning `processing_status='promoted'`.
- The ledger row has `recording_file_id IS NOT NULL`.
- The target Pinecone summary vector exists in `caio-engagements`.
- The vector metadata is missing `client_slug` or has a null/empty `client_slug`.

The pass must not select every vector in `caio-engagements`. Full-namespace repair requires a separate source-of-truth decision because that corpus includes non-ledger and non-Meet material.

## Authorization Resolution

For each eligible conference, resolve `client_slug` through `client_scope_assignments`:

1. Match by the stable conference or ledger binding chosen by the eventual populate-pass implementation.
2. Restrict to active assignments at the event or populate-pass effective time.
3. Accept only exactly one active assignment.
4. Write that assignment's `client_slug` to the target vector metadata.

Hermes-originated authority is valid only after it has been normalized into the canonical assignment surface. A direct `hermes_authorization.client_slug` read may seed or explain the assignment source, but the write decision still resolves through `client_scope_assignments`.

## Skip Receipt Buckets

Every non-populated candidate must produce a receipt row. The minimum receipt buckets are:

| Bucket | Meaning | Runtime action |
|---|---|---|
| `skip_no_assignment` | No active `client_scope_assignments` row exists for the conference. | `skip`; no Pinecone metadata write. |
| `skip_multiple_active_assignments` | More than one active assignment exists for the same conference. | `skip`; no Pinecone metadata write. |
| `skip_ambiguous_assignment` | Assignment rows conflict or cannot be matched to the ledger conference with enough certainty. | `skip`; no Pinecone metadata write. |
| `reject_inferred_slug_source` | A candidate slug exists only through a forbidden inference source. | `skip`; no Pinecone metadata write. |

Receipt rows must preserve enough non-secret identifiers for operator/counsel disposition: conference id or ledger id, candidate vector id, reason bucket, observed assignment count, and a timestamp. They must not include transcript text.

## Fixture Outcomes

The companion fixture file encodes the minimum contract matrix:

- `populate_unique_assignment`: one active `client_scope_assignments` row populates `client_slug`.
- `populate_hermes_authorization_source`: a Hermes-originated grant populates only after it appears as `hermes_authorization.client_slug` feeding `client_scope_assignments.assignment_source='hermes_authorization'`.
- `skip_no_assignment`: no active assignment skips into a receipt bucket.
- `skip_multiple_active_assignments`: multiple active assignments skip into a receipt bucket.
- `reject_inferred_slug_source`: organizer/domain/folder/department-only slug evidence is rejected and skipped.

`skip_ambiguous_assignment` is a required runtime receipt bucket even though the C11 acceptance signal only requires the five fixture outcomes above. The implementation fixture keeps the bucket vocabulary explicit so future tests can add a sixth ambiguity case without changing the policy.

## Non-Goals

- No live apply.
- No BigQuery DDL.
- No n8n workflow mutation.
- No Pinecone write without separate bounded write authorization.
- No authorization inference from `domain_key`, email domain, folder path, `owning_department`, or participant list.
- No claim that Hermes Phase 1 is production-ready.

## Acceptance

The original dry-run is accepted only when the C11 registry assertion prints `PASS`, generic structural assertions show only the two allowlisted files changed, and the fixture demonstrates populate/skip behavior for explicit assignment, Hermes-fed assignment, no assignment, multiple active assignments, and inferred-source rejection. The 2026-06-04 Path A runtime proof is accepted when the runtime receipt returns `overall_verdict="PASS"` with zero writes and all current returned candidates classified into explicit skip buckets.
