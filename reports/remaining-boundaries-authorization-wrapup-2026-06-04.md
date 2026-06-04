# Remaining Boundaries And Authorization Wrap-Up - 2026-06-04

**Status:** PATH A RUNTIME PROOF PASS / A4 FIRE-PREP VALIDATION PASS / SAFE DOCS-READONLY BOUNDARIES APPROVED / NO LIVE A4 FIRE AUTHORIZED.

**Goal:** Collapse the remaining A4/Hermes historical `client_slug` work into
one sequenced control goal while preserving separate authorization boundaries
for each production-risk surface.

This packet does not authorize BigQuery DML, BigQuery DDL, Pinecone metadata
write, Drive mutation, Slack mutation, A4 fire, Hermes production retrieval, or
n8n mutation beyond an explicitly scoped helper lifecycle. The A4 fire-prep
validation scope in `reports/a4-fire-prep-validation-boundary-2026-06-04.md`
has now passed; the remaining safe standing approval is docs-only/read-only and
is recorded in
`reports/safe-remaining-boundaries-standing-approval-2026-06-04.md`.

## Operator Disposition

**2026-06-04:** Josh selected **Path A - No-Assignment / No-Op Runtime Proof**.

The separately authorized Path A runtime proof completed and emitted
`active/verification/client-slug-populate-pass-runtime-2026-06-04.json` with
`overall_verdict="PASS"`. The separately authorized A4 fire-prep validation
then completed and emitted
`active/verification/a4-fire-prep-validation-2026-06-04.json` with
`overall_verdict="PASS"`. This is not live A4 fire authorization.

**2026-06-04:** Josh approved all safe remaining boundaries and instructed
Codex to loop back for any explicit operator authorization. This is recorded in
`reports/safe-remaining-boundaries-standing-approval-2026-06-04.md`; it
authorizes docs-only/read-only planning and packet drafting, not production
mutation or live execution.

## Current Proven State

The latest no-write preview receipt is
`active/verification/client-slug-populate-pass-no-write-refresh-2026-06-04-20260604024940.json`.

It proves:

- No-write preview verdict: `PASS`.
- First-pass corpus: 36 ledger record refs / 18 distinct conferences / 36
  ledger Pinecone refs in `caio-engagements`.
- Bounded Pinecone fetch: 34 unique IDs requested, 33 returned.
- `client_slug` state: all 33 returned vectors lack `client_slug`.
- Skip buckets: all 33 returned in-scope vectors classify as
  `skip_no_assignment`.
- Exclusion: 3 ledger refs still point to one missing duplicated target vector.
- `client_scope_assignments`: live, 0 rows.
- `hermes_authorization`: live, 0 rows.
- `hermes_conference_visibility`: live, 0 rows.
- `vw_conference_ledger_hermes`: live, row_count 0.
- K2 fixture replay: PASS, including `skip_ambiguous_assignment` and
  raw-Hermes-without-CSA denial.

The Path A runtime receipt is
`active/verification/client-slug-populate-pass-runtime-2026-06-04.json`.

It proves:

- Runtime proof verdict: `PASS`.
- Helper lifecycle: reused inactive helper `aSJq7jqX4iEUOKI8`, validateOnly
  activation PASS, one guarded HTTP 200 webhook fire, final state inactive.
- Saved n8n execution records: 0, by helper settings.
- Runtime buckets: 33 `skip_no_assignment`, 0 would-populate, 0 Pinecone writes.
- C11/K2 fixture replay: PASS.
- Forbidden surfaces: BigQuery DDL/DML, Pinecone write, A4 fire, Hermes
  production retrieval, Drive mutation, and Slack mutation not run.

After this proof, `scripts/sb_a4_gate_evaluator.py` still stops A4/Hermes
because live A4 fire and Hermes Phase 1 remain separate downstream
authorizations. The populate-pass runtime receipt gate itself is now PASS:

```text
A4_FIRE: NO-GO
HERMES_PHASE_1: NO-GO
STOP: A4_FIRE:NO-GO
STOP: HERMES_PHASE_1:NO-GO
```

The runtime receipt closes the old `CLIENT_SLUG_POPULATE_PASS_RECEIPT:UNKNOWN`
audit hole as a no-op. It does not authorize writes and does not make A4 or
Hermes production-ready.

## One Goal, Sequential Boundaries

The remaining goal is:

> Establish an auditable historical `client_slug` disposition for the first-pass
> corpus, then use that disposition to decide whether A4 fire-prep and Hermes
> Phase 1 can proceed.

The goal has three possible paths. Only one should be active at a time.

### Path A - No-Assignment / No-Op Runtime Proof

Use this path if Josh/HITL Ops confirms that the current first-pass corpus has no
authoritative `client_scope_assignments` rows yet.

Boundary:

1. Operator explicitly chooses no-assignment/no-op disposition.
2. Run a bounded runtime proof that performs read-only BQ/Pinecone checks and
   emits `active/verification/client-slug-populate-pass-runtime-<date>.json`.
3. The runtime proof must perform zero Pinecone writes and classify current
   candidates as skips.

2026-06-04 result: complete. Receipt
`active/verification/client-slug-populate-pass-runtime-2026-06-04.json`
returned `PASS`, with 33 candidates skipped for no assignment and zero Pinecone
writes.

Effect:

- Closes the "runtime proof exists" audit hole as a no-op.
- Does not repair historical summary vectors.
- A4 may reference the no-op disposition, but Hermes historical K2 remains
  functionally limited because historical summary vectors still lack
  `client_slug`.

Authorization text:

```text
I authorize Codex to run a bounded no-op runtime proof for the historical client_slug populate-pass on <DATE>.
Scope is limited to creating or cloning an inactive one-shot n8n helper as needed, validating it, activating only long enough for a guarded runtime proof fire, and deactivating/confirming inactive. The runtime proof may perform read-only BigQuery checks against conference_ledger, client_scope_assignments, hermes_authorization, hermes_conference_visibility, and vw_conference_ledger_hermes; bounded read-only Pinecone describe/fetch in caio-engagements for the ledger-derived first-pass corpus; and C11/K2 fixture replay. It must emit active/verification/client-slug-populate-pass-runtime-<DATE>.json and must perform zero Pinecone writes when no unique active client_scope_assignments rows exist.

No Pinecone metadata write/upsert/update/delete, BigQuery DDL, BigQuery DML, grant seeding, resolver-table DDL, Drive mutation, Slack mutation, A4 fire, Hermes production retrieval, historical client_slug populate-pass write to Pinecone, or full caio-engagements namespace scan is authorized.
```

### Path B - Seed Authoritative Assignments, Then Re-Preview

Use this path if Josh/HITL Ops can provide exact conference-to-client authority
for some or all of the first-pass corpus.

Boundary:

1. Create a seed manifest with exact `client_scope_assignments` rows and a stable
   row hash.
2. Run R1/R2/R3 review on the manifest and exact helper payload.
3. Apply bounded BigQuery DML only after explicit seed authorization.
4. Re-run the no-write preview after the seed apply.
5. Only after the refreshed preview shows `would_populate_no_write > 0`, seek
   separate Pinecone metadata write authorization.

Effect:

- Creates the authoritative `client_slug` source.
- Keeps Pinecone writes gated until the post-seed preview proves the write set.
- Maintains the no-inferred-slug K2 rule.

Seed authorization text:

```text
I authorize the bounded BigQuery DML seed apply for historical client_scope_assignments on <DATE>.
Scope is limited to inserting the exact rows in <SEED_MANIFEST_PATH>, hash <HASH>, into high-bee-492616-f4.single_brain_audit.client_scope_assignments.
The helper lifecycle may create or clone an inactive one-shot n8n helper, validate it, activate only long enough for the guarded apply fire, and deactivate/confirm inactive.

No Pinecone metadata write/upsert/update/delete, BigQuery DDL, resolver-table DDL, Drive mutation, Slack mutation, A4 fire, Hermes production retrieval, historical client_slug populate-pass write, full caio-engagements namespace scan, or DML outside the named seed rows is authorized.
```

Post-seed no-write preview authorization text:

```text
I authorize Codex to run a bounded no-write post-seed preview for the historical client_slug populate-pass on <DATE>.
Scope is limited to creating or cloning an inactive one-shot n8n helper as needed, validating it, activating only long enough for a guarded read-only preview fire, and deactivating/confirming inactive. The preview may perform read-only BigQuery checks against conference_ledger, client_scope_assignments, hermes_authorization, hermes_conference_visibility, and vw_conference_ledger_hermes; bounded read-only Pinecone describe/fetch in caio-engagements for the ledger-derived first-pass corpus; and C11/K2 fixture replay. It must emit a no-write receipt under active/verification/ and compute candidate counts, would-populate counts, skip buckets, and fixture behavior.

No Pinecone metadata write/upsert/update/delete, BigQuery DDL, BigQuery DML, grant seeding, resolver-table DDL, Drive mutation, Slack mutation, A4 fire, Hermes production retrieval, historical client_slug populate-pass write, or full caio-engagements namespace scan is authorized.
```

Populate-pass write authorization text, if the post-seed preview proves writes:

```text
I authorize the bounded Pinecone metadata write for the historical client_slug populate-pass on <DATE>.
Scope is limited to updating client_slug metadata for the exact vector IDs and client_slug values proven by <POST_SEED_PREVIEW_RECEIPT>, hash <HASH>, in Pinecone namespace caio-engagements. The helper lifecycle may create or clone an inactive one-shot n8n helper, validate it, activate only long enough for the guarded write fire, perform post-write bounded fetch verification for the same IDs, emit active/verification/client-slug-populate-pass-runtime-<DATE>.json, and deactivate/confirm inactive.

No BigQuery DDL, BigQuery DML, grant seeding, resolver-table DDL, Drive mutation, Slack mutation, A4 fire, Hermes production retrieval, writes outside the exact proven vector IDs, deletes, upserts of vector values, or full caio-engagements namespace scan is authorized.
```

### Path C - Defer

Use this path if there is no authoritative assignment decision yet.

Boundary:

1. Record explicit defer disposition in Tracker row #28.
2. Do not run runtime proof, seed DML, Pinecone write, A4 fire, or Hermes Phase
   1.

Effect:

- Preserves fail-closed posture.
- Keeps A4 and Hermes NO-GO.
- Avoids producing misleading no-op evidence before the business authority
  decision is ready.

Authorization text is not needed for Path C because it performs no live action.

## A4 Boundary After Populate-Pass Disposition

A4 can only move from prep-only into a fresh fire-prep boundary after one of
these is true:

- Path A produced a no-op runtime receipt and the operator accepts that A4 may
  proceed despite historical summary vectors remaining `client_slug`-less; or
- Path B produced a post-write runtime receipt proving the historical summary
  vectors were populated where authorized; or
- the operator explicitly defers the populate-pass as non-blocking for A4, with
  a written risk acceptance.

The A4 fire-prep packet
`reports/a4-fire-prep-validation-boundary-2026-06-04.md` passed on
2026-06-04. The current docs-only live-fire decision draft is
`reports/a4-live-fire-apply-decision-packet-2026-06-04.md`.

Earlier generic A4 authorization text:

```text
I authorize the bounded A4 fire-prep validation boundary on <DATE>.
Scope is limited to the A4 fire-prep receipts and helper lifecycle named in <A4_PACKET_PATH>. It may create or clone inactive one-shot helpers as needed, validate them, activate only for guarded fire-prep probes, and deactivate/confirm inactive. It may perform read-only or explicitly smoke-test operations only as named in the packet and must emit receipts under active/verification/.

No live A4 apply, final wf-verbatim-backfill workflow activation, cron enablement, Pinecone production backfill write, Drive mutation beyond named read/smoke probes, Slack mutation, Hermes production retrieval, or populate-pass write is authorized.
```

Live A4 fire requires a later authorization that names the final workflow/helper,
receipt prerequisites, and exact production mutation surface. The live-fire
decision draft now splits that surface into A4-L1 through A4-L4 and recommends
operator authorization for A4-L1 only as the next execution boundary.

## Hermes Phase 1 Boundary

Hermes Phase 1 remains NO-GO until a launch ledger or handoff references:

- populate-pass runtime disposition;
- K2 allowed/denied verification for historical summary reads;
- `vw_conference_ledger_hermes` live and security-reviewed;
- any required `hermes_conference_visibility` grants;
- caller-to-client authorization behavior through `hermes_authorization`;
- consent/identity and audit posture from the HITL Ops packet.

Hermes Phase 1 authorization must be drafted after those receipts exist. It
must not be bundled with seed DML, populate-pass writes, or A4 fire.

## Current Recommendation

Do not seed, write, fire A4, or start Hermes Phase 1 yet.

Path A is complete as a no-op runtime proof, and A4 fire-prep validation is
complete as a PASS receipt. The next safe work is docs-only/read-only packet
drafting under
`reports/safe-remaining-boundaries-standing-approval-2026-06-04.md`; the next
execution boundary is an explicit operator decision on A4-L1 in
`reports/a4-live-fire-apply-decision-packet-2026-06-04.md`.

If the business state changes and authoritative client assignments become
available, switch back to Path B with a seed manifest before any Pinecone write.

Ask Josh/HITL Ops for one explicit next execution boundary:

1. **A4-L1 build/inactive validation:** create and patch the final workflow
   inactive only, if the operator authorizes the exact A4-L1 text.
2. **Seed:** provide a seed manifest for `client_scope_assignments`, then run
   Path B under separate DML authorization.
3. **Defer:** stop this workstream with A4/Hermes still blocked.

Given current evidence, Path B is only useful if an authoritative seed manifest
exists. Otherwise the Path A receipt is the correct audit boundary for the
current zero-assignment state.

## Stop Lines

- Do not treat this one-goal wrap-up as blanket production authorization.
- Do not treat the safe standing approval as authorization for n8n mutation,
  A4-L1/L2/L3/L4, seed DML, Pinecone writes, or Hermes Phase 1.
- Do not cross BigQuery DML, Pinecone write, A4 fire, or Hermes Phase 1 with a
  single combined authorization.
- Do not infer `client_slug` from non-authoritative metadata.
- Do not run a populate-pass write when `client_scope_assignments` has zero
  active rows.
- Do not claim Hermes historical K2 retrieval is green unless historical reads
  have allowed/denied K2 evidence.
- Do not claim A4 live fire is green from a no-op populate-pass receipt alone.
