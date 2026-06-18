# Hermes Phase 0 HITL Ops Task Packet - 2026-05-29

**Status:** Single Brain-side consumption packet for HITL Ops Phase 0 planning. This does not authorize or execute HITL Ops tasks.

**Scope:** Translate current Single Brain Hermes gates into a bounded Phase 0 packet that HITL Ops can consume later for docs, fixtures, helper contracts, launch-ledger scaffolding, and local harness planning. This packet does not run A1, A4, populate-pass, WF-02 probes, Pinecone writes, BigQuery DDL, Slack actions, n8n mutations, or production Hermes smoke.

## Current Gate State

| Surface | Current state | HITL Ops implication |
|---|---|---|
| A1 `brisk-clover-fjord` | SHIPPED 2026-05-29 (real apply; both BQ tables created, `numRows=0`; `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`) | A4 is no longer blocked on A1, but A4/historical Hermes reads remain blocked on their own gates (A4 fire-prep, populate-pass, KI-15). |
| A3 `lustrous-cascade-otter` | Live apply plus targeted-smoke green | Forward-ingest blocker is cleared for planning, not for Hermes launch. |
| A4 `velvet-harbor-falcon` | Prep-only / NO-GO for fire | Treat backfill/reclaim history as unavailable until A1 proof and A4 fire receipts exist. |
| Historical `client_slug` populate-pass | Standalone design gate; no live populate-pass receipt | Historical K2 reads remain NO-GO until populate/skip buckets and K2 verification are proven. |
| Hermes Phase 0 | GO for docs, fixtures, helper contract, and launch-ledger scaffold only | Build planning artifacts only. |
| Hermes Phase 1 | NO-GO | Do not launch, smoke, promote, or mutate production Hermes flows. |

## Stop Lines

- Do not execute tasks inside HITL Ops from this Single Brain packet.
- Do not edit, trigger, deploy, activate, smoke, or promote any HITL Ops workflow from this packet.
- Do not run production Hermes retrieval, Slack posting, BigQuery DDL, Pinecone writes, Drive reads, or live n8n mutations from this packet.
- Do not treat A3 targeted-smoke green as Hermes production readiness.
- Do not infer `client_slug` from organizer domain, participant email, folder name, `owning_department`, or any non-authoritative source.
- Do not let a read-only analyzer access raw Pinecone, BigQuery base tables, Slack mutation surfaces, helper credentials, caller identity secrets, or raw transcript text.

## Phase 0 Consumption Contract

### 1. Read-Only Analyzer Constraints

The analyzer may plan against sanitized helper outputs, fixture results, resolver metadata, and launch-ledger evidence paths. It must not call raw Pinecone, query BigQuery base tables, hydrate transcript text directly, mutate Slack, or bypass K2.

Minimum analyzer constraints:

- Analyzer reads only post-K2, post-consent payloads from the managed helper.
- Analyzer output cites chunk IDs, content hashes, tombstone reasons, and evidence paths; it does not expose raw transcript text beyond approved display snippets.
- Analyzer never accepts caller-provided `client_slug` as authority.
- Analyzer cannot request broad namespace scans, unfiltered `fetch`, or history retrieval without a launch-ledger green gate.
- Analyzer records every blocked path as a denial/tombstone, not a silent empty success.

### 2. `pinecone_k2_client` Helper Boundary

All Hermes Pinecone access must pass through the managed `pinecone_k2_client` helper.

Helper requirements for HITL Ops Phase 0 planning:

- Resolve caller authority server-side from Hermes identity and `hermes_authorization.client_slug`.
- Enforce `client_slug` through `client_scope_assignments` before hydration.
- Hydrate text from the substrate only after K2 authorization, consent checks, and DSAR/deleted-state checks pass.
- Support `query`, `fetch`, and `describe_index_stats` without exposing raw helper credentials or raw Pinecone access to the analyzer.
- Emit `pinecone_query_audit` rows for allowed, denied, empty, bypass, and tombstone paths.
- Preserve information-hiding behavior: unauthorized reads return safe empty/tombstone payloads while audit rows retain the denial reason.

### 3. U11b Fixture Matrix Requirements

HITL Ops Phase 0 should consume the U11b fixture matrix from `active/verification/contract-tests/pinecone-k2-client-fixtures.json` before implementing or wiring a helper.

Required fixture coverage:

| Fixture class | Required behavior |
|---|---|
| `lookup_success` | Authorized caller receives hydrated allowed chunks and audit rows. |
| `empty_no_records` | Authorized caller receives an empty result without a denial. |
| `denied_authz_mismatch` | Client mismatch returns safe empty output and audit denial. |
| `denied_residency_deferral` | Residency-deferred records do not hydrate. |
| `denied_counsel_pending` | Counsel-pending records do not hydrate. |
| `invalid_slug` | Unknown slug is denied without broad lookup. |
| `bypass_attempt` | Missing or bypassed `client_slug` refuses the helper call. |

Phase 0 acceptance requires the HITL Ops-side harness to preserve caller results and audit-row semantics from the Single Brain fixture. Divergence is a blocker, not a warning.

### 4. Consent-Before-Hydration And Identity Binding

Hermes Phase 0 must keep identity and consent gates ahead of transcript hydration.

Required shape:

- Server-side identity binding resolves the requester before the helper is called.
- The caller cannot self-assert `client_slug`, origin, or authorization scope.
- `participant_consent_map` is checked before text hydration or analyzer access.
- `deleted_at IS NOT NULL`, DSAR tombstones, counsel-pending state, and residency deferral stop hydration.
- Consent failures render explicit unavailable/tombstone reasons and emit audit evidence.

### 5. Launch Ledger Scaffold

The launch ledger must be machine-checkable before Phase 1.

Minimum ledger columns:

| Column | Meaning |
|---|---|
| `gate_id` | Stable gate name, for example `A1_PROOF`, `A4_FIRE_READY`, `POPULATE_PASS`, `K2_FIXTURES`, `CONSENT_IDENTITY`, `WF02_OR_REPLACEMENT`, `RELEASE_ROLLBACK`. |
| `owner` | Named accountable owner. |
| `repo_surface` | Single Brain, HITL Ops, or both. |
| `status` | `NO-GO`, `BLOCKED`, `READY_FOR_REVIEW`, or `GREEN`. |
| `evidence_path` | Receipt, fixture, handoff, or source-of-truth path. |
| `freshness_expires_at` | Date or timestamp after which the evidence must be re-probed. |
| `dependency_order` | Previous gates that must be green first. |
| `rollback_contact` | Named rollback/on-call owner. |
| `on_call_action` | Operator action if the gate regresses. |

The ledger must start red/NO-GO for Phase 1 until every upstream gate has current evidence.

### 6. WF-02 Or Verbatim-Substrate Producer Gate

Hermes Phase 1 cannot rely on stale WF-02 producer assumptions.

One of these must be true before Phase 1:

| Producer path | Required evidence |
|---|---|
| Fresh WF-02 producer | A current WF-02 probe receipt proves the expected producer emits the rows Hermes needs. |
| Explicit replacement producer | A source-of-truth decision states that the verbatim substrate replaces WF-02 for Hermes Phase 1, with evidence that A3/A4/populate-pass coverage is sufficient. |

Until one path is green, Phase 0 can only define the gate and the ledger row.

## Phase 0 Task Inventory For HITL Ops

| Task | Single Brain input | HITL Ops output expected later | Acceptance signal |
|---|---|---|---|
| Analyzer guardrails | This packet plus `reports/hermes-citation-surface-migration-spec.md` | Read-only analyzer contract | Analyzer has no raw Pinecone, raw BigQuery, Slack mutation, or credential path. |
| Helper harness | U11b fixture matrix | Local `pinecone_k2_client` contract harness | All fixture classes preserve caller-result and audit semantics. |
| Identity and consent gate | K2 helper boundary and privacy requirements | Server-side identity/consent pre-hydration tests | Caller self-assertion and no-consent hydration fail closed. |
| Launch ledger | Gate table in this packet | Machine-checkable launch ledger scaffold | Every Phase 1 dependency has owner, evidence path, freshness, rollback, and on-call action. |
| Producer gate | WF-02 / replacement decision boundary | Producer gate row and proof checklist | Phase 1 stays NO-GO until one producer path has current evidence. |
| Release compatibility | Current Phase 0 / Phase 1 boundaries | Release manifest, compatibility matrix, N/N-1 drain plan, kill-switch plan | Release can be reviewed without firing production flows. |

## Phase 1 NO-GO Statement

Hermes Phase 1 remains NO-GO until all of these are green with fresh evidence:

- A1 proof exists for both A1 tables.
- A4 fire-ready evidence exists, including clone/R3 validation and fire-prep receipts.
- Historical `client_slug` populate-pass has a live PASS receipt and K2 allowed/denied verification.
- WF-02 is freshly proven or explicitly replaced by the verbatim substrate producer.
- `pinecone_k2_client` fixtures pass on the HITL Ops implementation.
- Consent-before-hydration and server-side identity binding tests pass.
- Launch ledger has owners, evidence paths, freshness expiries, rollback contacts, on-call actions, release manifest, compatibility matrix, drain plan, and kill switches.

## Validation For This File

Minimum local validation:

- File exists at `reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md`.
- File contains `read-only analyzer`, `pinecone_k2_client`, `U11b`, `consent-before-hydration`, `server-side identity`, `launch ledger`, `WF-02`, `Phase 1 NO-GO`, and `do not execute`.
- File does not contain shell commands or fenced command blocks.
- File does not authorize live HITL Ops, n8n, BigQuery, Pinecone, Slack, Drive, or Hermes execution.

## Source Evidence

- `docs/SingleBrain_Handoff_2026_05_29_a1_evidence_a4_prep.md` - current A1/A3/A4/Hermes gate state.
- `reports/single-brain-hermes-shortest-path-2026-05-29.md` - planning-only path that keeps Hermes in Phase 0.
- `reports/a1-apply-proof-decision-packet-2026-05-29.md` - A1 proof stop line.
- `reports/a4-clone-only-prep-checklist-2026-05-29.md` - A4 clone-only stop line.
- `reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md` - populate-pass runtime receipt criteria.
- `active/verification/contract-tests/pinecone-k2-client-fixtures.json` - U11b K2 fixture matrix.
- `reports/hermes-citation-surface-migration-spec.md` - Hermes citation and K2 migration contract.
