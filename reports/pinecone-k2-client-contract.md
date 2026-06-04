# pinecone_k2_client — Contract Specification

**Slug**: `pinecone-k2-client-contract`
**Authored**: 2026-05-24
**Author**: Claude (Opus 4.7) under tier-merge runbook PR-2 dispatch
**Type**: contract-spec
**Plan source**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) § U8b (canonical plan, SHA `5a09548`)
**Status**: draft — pending PR-2 review
**ADR linkage**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) (Path α BQ-hydration as the recommended default; this contract implements α)

---

## Purpose

`pinecone_k2_client` is the canonical helper module wrapping ALL Pinecone reads + writes for the substrate. It enforces the K2 authorization rule at the application tier (per memory `feedback_client_slug_explicit_authz_K2.md`), implements Path α BQ-hydration of verbatim text (per ADR-0002 confidentiality framing), and emits structured audit rows to `pinecone_query_audit` (Unit U8a) for every operation.

**BQ identifier discipline (2026-06-02 drift correction)**: `caio-engagements` is a Pinecone namespace, not a BigQuery project. Single Brain-owned BigQuery tables in this contract use `high-bee-492616-f4.single_brain_audit.<table>`. Hermes-owned authorization tables use `<AUTH_PROJECT>.<AUTH_DATASET>.<table>` until the HITL OPS apply-owner confirms placement and IAM boundary; `single_brain_audit` is only the candidate dataset for those grants.

The helper exists as **two parallel implementations** governed by one canonical spec + one contract-test fixture set (Unit U11b) + one CI workflow (Unit U18 sibling commit):
- **n8n Code-node JavaScript** — invoked from WF-11 X1-X7 amendment nodes + WF-Verbatim-Reclaim-Historical subworkflow
- **HITL OPS runtime Python/Node** — invoked from Hermes citation contract + future Manager-surface / IC-surface agents

Both implementations MUST pass the same contract-test fixtures (Unit U11b). Drift between them = security incident.

---

## K2 enforcement contract (mandatory)

Every Pinecone `query`, `fetch`, `describe_index_stats`, AND `delete` call from ANY consumer MUST go through this helper. Direct Pinecone API calls without the helper are FORBIDDEN. Enforcement operates at TWO tiers:
1. **Application tier (this helper)**: enforces `client_slug` metadata filter on Pinecone calls + verifies caller authority before accepting claimed slug
2. **Credential tier (Pinecone API key scopes per Unit U14)**: separates `pinecone-hermes-readonly` from `pinecone-n8n-rw` from `pinecone-dsar-delete`; no human-accessible raw keys outside operator break-glass surface

Both tiers are required. Application tier alone is necessary-but-not-sufficient (Codex /claudex:review PR-2 self-finding 2026-05-24).

Inputs (caller):
- `caller_client_slug`: the K2 fact the caller CLAIMS authorization for — **must be verified, never trusted**
- `caller_identity`: caller email (Hermes user) OR `system_<workflow_name>` (system caller)
- `caller_origin`: enum `hermes` | `manager_surface` | `ic_surface` | `dr_runbook` | `dsar_processor` | `system_other` (post-/claudex:review HIGH #3 fix: `dsar_processor` added to canonical enum; mirrors `pinecone_query_audit.requester_origin` enum in U8a)
- `pinecone_params`: the underlying Pinecone API params (vector, top_k, filter, etc.)
- `pinecone_operation`: enum `query` | `fetch` | `describe_index_stats` | `delete`

### Caller authority verification (Codex /claudex:review PR-2 CRITICAL #1 fix)

**The helper MUST verify `caller_identity` is authorized for `caller_client_slug` BEFORE accepting the claim.** Without this step, a caller with helper access could claim any valid `client_slug` and receive BQ-hydrated text — violating the K2 rule's identity-vs-authorization distinction.

Verification path per `caller_origin`:

| `caller_origin` | Authority source | Verification query |
|---|---|---|
| `hermes` | `<AUTH_PROJECT>.<AUTH_DATASET>.hermes_authorization` table | `SELECT 1 FROM hermes_authorization WHERE user_email = @caller_identity AND client_slug = @caller_client_slug AND deleted_at IS NULL` — must return ≥1 row |
| `manager_surface` (future) | `<AUTH_PROJECT>.<AUTH_DATASET>.manager_authorization` table | `SELECT 1 FROM manager_authorization WHERE user_email = @caller_identity AND client_slug = @caller_client_slug AND deleted_at IS NULL` — must return ≥1 row (table DDL deferred until manager surface ships per Tracker entry) |
| `ic_surface` (future) | `<AUTH_PROJECT>.<AUTH_DATASET>.ic_authorization` table | Equivalent pattern; deferred until IC surface ships |
| `dr_runbook` | Service-principal ACL via JWT claim | `caller_identity` MUST match `<DR_RUNBOOK_SERVICE_ACCOUNT>`; `caller_client_slug` must be `*` (wildcard for DR namespace-rebuild only) |
| `dsar_processor` | Service-principal ACL via JWT claim | `caller_identity` MUST match `<DSAR_PROCESSOR_SERVICE_ACCOUNT>`; `caller_client_slug` may be any valid slug (DSAR operates per-client) |
| `system_other` | Per-workflow allowlist in `high-bee-492616-f4.single_brain_audit.pinecone_k2_client_caller_allowlist` BQ table | DDL: `(caller_identity STRING PK, allowed_client_slugs ARRAY<STRING>, deleted_at TIMESTAMP)`; verify `@caller_client_slug IN UNNEST(allowed_client_slugs)` |

`<DR_RUNBOOK_SERVICE_ACCOUNT>` and `<DSAR_PROCESSOR_SERVICE_ACCOUNT>` MUST resolve to service accounts in `high-bee-492616-f4` or another explicitly selected GCP project. Do not use `@caio-engagements.iam.gserviceaccount.com`; that project does not exist.

**Authority verification failure**: if any of the above returns 0 rows OR identity mismatch, the helper emits `result_class='denied_authz_mismatch'` with `event_type='caller_authority_verification_failed'` and returns empty array. From the caller's perspective, this is indistinguishable from a slug-mismatch deny (information-hiding).

**Authority verification cache**: per-`(caller_identity, caller_client_slug)` pair, the verification result is cached in process memory for 60 seconds. Cache invalidation: any write to `hermes_authorization` / `manager_authorization` / `ic_authorization` / `pinecone_k2_client_caller_allowlist` via the operator slash command surface MUST emit a `cache_invalidate` event to all helper instances (n8n via subworkflow trigger; HITL OPS via Redis pub/sub or equivalent). Cache TTL alone is the fallback; eager invalidation prevents stale-grant exploitation.

### K2 metadata filter merge

After authority verification passes, the helper module computes the actual Pinecone filter:
```
final_filter = pinecone_params.filter ∪ {"client_slug": {"$eq": caller_client_slug}}
```
The `client_slug` filter is non-optional. Caller-supplied `pinecone_params.filter` is merged via AND.

**Bypass refusal**: if `caller_client_slug` is missing, empty, or `null`, the helper refuses to execute. It writes `result_class='bypass_attempt'` + `bypass_attempt_flag=TRUE` to `pinecone_query_audit` and returns empty array. Per Unit U18: `bypass_attempt_flag=TRUE` triggers P0 preempt (active attack signal).

---

## Path α (BQ-hydration) execution flow

**Codex /claudex:review PR-2 HIGH #2 fix**: an earlier draft documented only the `query` flow with "fetch / describe_index_stats / delete use same K2 enforcement." That underspecified the three other operations and left known-chunk-id fetch + namespace stats as potential leak surfaces. The corrected spec documents each operation's flow explicitly.

### Operation flow: `query` (the dominant path)

1. **Caller authority verification** (per "Caller authority verification" subsection above): verify `caller_identity` is authorized for `caller_client_slug`. Failure → `result_class='denied_authz_mismatch'` + `event_type='caller_authority_verification_failed'`; return empty array.
2. **Pinecone semantic search**: invoke Pinecone `query` with `final_filter` including `metadata.client_slug == caller_client_slug`. Pinecone returns N candidate records with metadata (chunk_id, conference_id, client_slug, etc.) but NOT verbatim text (per Path α — U8a Pinecone metadata schema excludes `text`).
3. **BQ client_scope_assignments lookup**: for each candidate's `conference_id`, lookup the active assignment:
   ```sql
   SELECT conference_id, client_slug, residency_override_status, assignment_basis, deleted_at
   FROM `high-bee-492616-f4.single_brain_audit.client_scope_assignments`
   WHERE conference_id IN UNNEST(@candidate_conf_ids)
     AND deleted_at IS NULL
     AND supersedes_assignment_id IS NULL
   ```
4. **K2 mismatch filter**: keep only candidates where `caller_client_slug == client_scope_assignments.client_slug`. Mismatches → `result_class='denied_authz_mismatch'` per candidate; emit per-candidate audit row, filter out, continue.
5. **Residency-override check**: if `residency_override_status='operator_flagged_non_us'` AND no counsel-state-A sign-off → `result_class='denied_residency_deferral'` per candidate; emit audit row, filter out, continue.
6. **Counsel-state-C pending check**: if `assignment_basis` contains `counsel-review-pending` substring → `result_class='denied_counsel_pending'` per candidate; emit audit row, filter out, continue.
7. **DSAR tombstone check**: fetch `conference_transcripts.deleted_at` for each remaining chunk_id; if non-NULL → silently drop (DSAR-honoring; no per-candidate audit row, but call-level audit row notes the silent-drop count).
8. **BQ text hydration** (Path α core step): for surviving chunk_ids, batch-fetch `text` + utterance metadata + `participant_consent_map` + `content_hash`:
   ```sql
   SELECT chunk_id, text, speaker, start_ts_ms, end_ts_ms, participant_consent_map, content_hash, parent_utterance_id, utterance_chunk_seq
   FROM `high-bee-492616-f4.single_brain_audit.conference_transcripts`
   WHERE chunk_id IN UNNEST(@surviving_chunk_ids)
     AND deleted_at IS NULL
   ```
9. **Caller result assembly**: return array of records `{chunk_id, text, score, speaker, start_ts_ms, end_ts_ms, participant_consent_map, content_hash}` — caller sees `text` from BQ, not Pinecone.
10. **Audit emission**: write **one call-level audit row** with `result_class='lookup_success'` + `returned_chunk_ids` array + `silent_dropped_count` (DSAR tombstoned drops) + `latency_ms`. Per-candidate denial rows from steps 4-6 are emitted independently as separate audit rows.

### Operation flow: `fetch` (fetch-by-id path)

For known chunk_ids (e.g., Hermes re-rendering a prior proposal's citation):

1. **Caller authority verification** (same as query): failure → `denied_authz_mismatch`.
2. **Pinecone fetch (BYPASSED in Path α)**: Pinecone fetch is NOT invoked. Per Path α, Pinecone holds no canonical text; fetching by ID adds nothing beyond what BQ provides.
3. **BQ identity lookup**: for each requested `chunk_id`, fetch the assignment + chunk in one combined query:
   ```sql
   SELECT
     ct.chunk_id, ct.conference_id, ct.text, ct.speaker, ct.start_ts_ms, ct.end_ts_ms,
     ct.participant_consent_map, ct.content_hash, ct.parent_utterance_id, ct.utterance_chunk_seq,
     ct.deleted_at AS chunk_deleted_at,
     csa.client_slug AS resolved_client_slug,
     csa.residency_override_status,
     csa.assignment_basis,
     csa.deleted_at AS assignment_deleted_at
   FROM `high-bee-492616-f4.single_brain_audit.conference_transcripts` ct
   LEFT JOIN `high-bee-492616-f4.single_brain_audit.client_scope_assignments` csa
     ON ct.conference_id = csa.conference_id
     AND csa.deleted_at IS NULL
     AND csa.supersedes_assignment_id IS NULL
   WHERE ct.chunk_id IN UNNEST(@chunk_ids)
   ```
4. **K2 mismatch + residency + counsel + DSAR filtering**: same logic as query steps 4-7, applied to the JOIN result set.
5. **Caller result assembly**: same shape as query.
6. **Audit emission**: one call-level row with `result_class='lookup_success'` + `returned_chunk_ids` + per-id denial reasons in `denied_chunk_ids_with_reasons` JSON field.

### Operation flow: `describe_index_stats` (namespace stats path)

Namespace-wide stats are inherently cross-client (vector counts span all client_slugs in the namespace). To prevent stats from being a side-channel for tenant-distinction:

1. **Caller authority verification**: same as query.
2. **Pinecone describe_index_stats with filter**: invoke Pinecone `describe_index_stats` with `filter={"client_slug": {"$eq": caller_client_slug}}`. Pinecone returns count of vectors matching the filter — scoped to the caller's slug.
3. **Audit emission**: one call-level row with `result_class='lookup_success'` + `returned_chunk_ids=[]` (no chunks returned) + `event_type='describe_index_stats_invocation'` + the count in `filter_other.vector_count_returned` JSON field.

**Restriction**: `describe_index_stats` without `client_slug` filter is FORBIDDEN at the helper-API surface. The only caller with legitimate cross-client stats need is `dr_runbook` (per U15 DR pre-flight); for that caller, the helper accepts `caller_client_slug='*'` IFF `caller_origin='dr_runbook'` AND identity matches the dr-runbook SA.

### Operation flow: `delete` (DSAR cascade path)

Restricted to `caller_origin='dsar_processor'` (per HIGH #3 enum fix). Other origins receive `denied_authz_mismatch`.

1. **Caller authority verification**: identity must match `<DSAR_PROCESSOR_SERVICE_ACCOUNT>`.
2. **Pre-fire BQ check**: verify target chunk_ids have `conference_transcripts.deleted_at IS NOT NULL` AND their conference_id's `client_scope_assignments.deleted_at IS NOT NULL`. If any chunk_id fails the pre-check → emit `result_class='bypass_attempt'` + `event_type='dsar_pre_check_failed'`; refuse to delete from Pinecone. This prevents Pinecone-side state divergence from BQ.
3. **DSAR outbox write** (Codex /claudex:review HIGH #4 fix — see U16 § DSAR contract amendment): write a row to `high-bee-492616-f4.single_brain_audit.dsar_outbox` with `status='pinecone_delete_pending'` BEFORE firing Pinecone delete.
4. **Pinecone delete invocation**: invoke Pinecone `delete` with `filter={"chunk_id": {"$in": <target_chunk_ids>}}`. Capture HTTP status + Pinecone-side count.
5. **Post-fire reconciliation**: invoke Pinecone `describe_index_stats` filtered by `client_slug` to verify the delta. If counts match expected → update DSAR outbox row to `status='pinecone_delete_succeeded'`; if mismatch → `status='pinecone_delete_failed'` + `requires_manual_reconciliation=TRUE` + P1 alert per Unit U18.
6. **Audit emission**: one call-level row with `result_class='lookup_success'` + `event_type='dsar_cascade_fire'` + `related_record_id` (DSAR ticket ID) + `dsar_outbox_id`.

**Latency budget**: typical p95 ~150-300ms for query/fetch (Pinecone ~50ms + 1-2 BQ lookups ~50-100ms each + helper overhead ~20-50ms). `describe_index_stats` ~100-150ms. `delete` ~300-500ms (Pinecone delete is slower than other operations; plus outbox + reconciliation steps). All acceptable for their respective use cases.

**Single-caller batching**: when a single Hermes query returns 10 candidates, the BQ lookups batch into ≤2 queries total (step 3 + step 8). BQ point-lookup on clustered `(client_slug, conference_id)` + `chunk_id` is sub-100ms.

---

## Information-hiding contract (per `/grill-with-docs` Q14 HYBRID resolution)

**Caller-side behavior**: every K2 mismatch returns an identical empty result. Caller cannot distinguish:
- "no matching records" from
- "denied due to authz mismatch" from
- "denied due to residency deferral" from
- "denied due to counsel pending" from
- "invalid slug" from
- "bypass attempt"

Attacker probing `client_slug` values learns nothing useful from caller-side responses.

**Audit-side behavior**: every K2 mismatch writes a row to `pinecone_query_audit` with `result_class` field set to the precise outcome. Full-fidelity observability for operator/security review at the audit-log surface.

**Tradeoff acknowledged**: caller debuggability is lost. Hermes engineer cannot tell "did the slug not exist?" vs "did I query the wrong slug?" from caller-side. Engineer accesses `pinecone_query_audit` via operator dashboard (Unit U18) for debugging. Substrate-trust-favoring posture; chosen over caller-debuggability per the K2 rule.

---

## result_class catalog (6 + bypass = 7 outcomes)

| `result_class` | Trigger | Caller sees | Audit captures |
|---|---|---|---|
| `lookup_success` | All filters passed; ≥1 record returned | Hydrated text + metadata array | `returned_chunk_ids` populated |
| `empty_no_records` | All filters passed; 0 records returned | Empty array | `returned_chunk_ids=[]` |
| `denied_authz_mismatch` | `caller_client_slug` ≠ `client_scope_assignments.client_slug` for at least one candidate | Empty array (information-hiding) | mismatch counts per conference_id |
| `denied_residency_deferral` | `residency_override_status='operator_flagged_non_us'` AND no counsel-state-A | Empty array | flagged conference_ids |
| `denied_counsel_pending` | `assignment_basis` matches `counsel-review-pending` | Empty array | counsel-pending conference_ids |
| `invalid_slug` | `caller_client_slug` does not exist in `client_folder_registry.client_slug` | Empty array | the invalid value |
| `bypass_attempt` | helper called without `caller_client_slug` (NULL/empty/missing) | Empty array | full attempted call shape |

For `fetch`, `describe_index_stats`, and `delete` operations: same K2 enforcement applies, same result_class semantics. `delete` additionally verifies BQ-side `deleted_at IS NOT NULL` before firing Pinecone delete (per U16 § DSAR contract step 5).

---

## Helper architecture (two surfaces, one contract)

### n8n Code-node JavaScript implementation

Lives in n8n workflow `WF-K2-Client-Helper` (subworkflow, callable from WF-11 X1-X7 + WF-Verbatim-Reclaim-Historical). Invocation pattern:

```javascript
// In n8n Code node (mode: runOnceForEachItem):
const callerClientSlug = $json.caller_client_slug;
const callerIdentity = $json.caller_identity;
const callerOrigin = $json.caller_origin;
const pineconeParams = $json.pinecone_params;
const pineconeOperation = $json.pinecone_operation;

// Invoke subworkflow `WF-K2-Client-Helper` via executeWorkflow node (v1.2 contract:
// typeVersion 1.2, plain string workflowId, no workflowInputs field — per
// CLAUDE.md n8n MCP gotchas)
return { json: { /* pass-through inputs to the subworkflow */ } };
```

Subworkflow `WF-K2-Client-Helper` (3 + nodes per the SA-JWT one-shot pattern, but persistent/active not deactivated):
- Webhook trigger (POST `/k2-client/v1`)
- Code node: input validation + bypass refusal check
- HTTP Request: BQ `client_scope_assignments` lookup via SA-JWT
- HTTP Request: Pinecone query with merged filter
- HTTP Request: BQ `conference_transcripts` text hydration via SA-JWT
- Code node: result assembly + audit row construction
- HTTP Request: BQ `pinecone_query_audit` insert via SA-JWT (MERGE pattern)
- Respond to Webhook: caller result array

### HITL OPS runtime Python/Node implementation

Lives in `E:\HITL OPS\src\substrate\pinecone_k2_client.py` (Python; Node version TBD). Invocation pattern:

```python
from substrate.pinecone_k2_client import PineconeK2Client

client = PineconeK2Client(
    pinecone_api_key=os.environ["PINECONE_HERMES_READONLY_KEY"],
    bq_credentials=service_account_credentials(),
    audit_table="high-bee-492616-f4.single_brain_audit.pinecone_query_audit",
)

result = client.query(
    caller_client_slug="acme_corp",
    caller_identity="user@example.com",
    caller_origin="hermes",
    pinecone_params={"vector": query_vec, "top_k": 10, "filter": {...}},
)
# result is an array of hydrated records, OR empty array if any deny path fired
```

The Python class implements the same 9-step Path α flow + 6 `result_class` outcomes + audit emission. Method signatures:
- `query(caller_client_slug, caller_identity, caller_origin, pinecone_params) -> List[Record]`
- `fetch(caller_client_slug, caller_identity, caller_origin, chunk_ids) -> List[Record]`
- `describe_index_stats(caller_client_slug, caller_identity, caller_origin) -> Dict`
- `delete(caller_client_slug, caller_identity, caller_origin, filter) -> int` — verifies BQ `deleted_at IS NOT NULL` first

### Contract-test discipline (CI gate)

Both implementations MUST pass the same contract-test fixture set (Unit U11b `pinecone-k2-client-fixtures.json`). The CI workflow (Unit U18 sibling commit `.github/workflows/k2-contract-test.yml`) runs on every PR to either Single Brain or HITL OPS that touches K2-relevant code paths. Fails the PR if either implementation drifts.

**Drift detection cadence**: per-PR for code changes; weekly cron for production-state validation (a separate "scheduled contract-test sweep" fires against a sandbox namespace + sandbox BQ tables).

---

## DSAR contract (helper-module surface)

Superseded by the "Operation flow: `delete`" subsection above (per Codex /claudex:review PR-2 HIGH #2 + #4 fix). The 6-step delete operation flow IS the helper-module DSAR contract; this section retained as a pointer.

**Outbox pattern (Codex /claudex:review PR-2 HIGH #4 fix)**: DSAR cascade from BQ to Pinecone is NOT atomic across the two storage tiers. To avoid silent incomplete-DSAR state, the helper writes a `dsar_outbox` row BEFORE firing Pinecone delete + updates the outbox row AFTER reconciliation. Outbox state machine:
- `pinecone_delete_pending` — outbox row written; Pinecone delete in flight
- `pinecone_delete_succeeded` — post-fire reconciliation confirmed expected count delta
- `pinecone_delete_failed` — Pinecone delete returned error OR post-fire reconciliation found mismatch; `requires_manual_reconciliation=TRUE`; P1 alert

DSAR fulfillment receipt (the operator-facing "DSAR completed for X" artifact) is BLOCKED until outbox row reaches `pinecone_delete_succeeded`. The 30-day DSAR SLO clock continues counting; if Pinecone reconciliation cannot complete within SLO, the DSAR-processor escalates to operator for manual Pinecone intervention. Idempotent retry: a stale `pinecone_delete_pending` row older than 5 minutes is auto-retried (the underlying Pinecone API is idempotent for delete-by-filter).

`dsar_outbox` table DDL (lives in U8a § supporting tables, referenced here):
```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.dsar_outbox` (
  dsar_outbox_id        STRING    NOT NULL,
  dsar_ticket_id        STRING    NOT NULL,
  target_chunk_ids      ARRAY<STRING> NOT NULL,
  target_conference_ids ARRAY<STRING> NOT NULL,
  outbox_status         STRING    NOT NULL,   -- enum per state machine above
  pinecone_delete_fired_at  TIMESTAMP,
  pinecone_delete_succeeded_at TIMESTAMP,
  expected_delta_count  INT64,
  actual_delta_count    INT64,
  requires_manual_reconciliation BOOL NOT NULL,
  last_retry_at         TIMESTAMP,
  retry_count           INT64     NOT NULL,
  created_at            TIMESTAMP NOT NULL,
  resolved_at           TIMESTAMP                     -- when outbox_status reaches succeeded OR manual reconciliation closes
)
PARTITION BY DATE(created_at)
CLUSTER BY outbox_status, dsar_ticket_id;
```

(U8a spec must be amended in this PR-2 fix sequence to add this table to its supporting-tables section.)

---

## DPP scheduling integration (per ADR-0003)

The helper subscribes to DPP P0-preempt events via `pinecone_query_audit.event_type` polling. Implementation:

- **At call entry**: if any recent (`query_at > NOW() - INTERVAL 30 SECOND`) audit row has `event_type ∈ ('dsar_p0_preempt', 'reembed_p0_preempt', 'counsel_reversal_p0_preempt')`, the helper applies back-off:
  - 30s initial delay
  - Exponential to 5 min max (`30s → 60s → 120s → 240s → 300s`)
  - Retry-after metadata returned to caller (caller may surface to Hermes as "degraded mode for ~30 seconds, retry")
- **At completion**: emit standard `lookup_success` / `denied_*` audit row + optional `event_type` if the DPP preempt actually fired during this call

---

## Cross-references

- **Plan**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) §U8b (SHA `5a09548`)
- **ADR**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) § "Why Pinecone metadata.text is a defense-in-depth gap" (Path α canonical)
- **U16 client_scope_assignments**: [client-scope-assignments-substrate-primitive.md](client-scope-assignments-substrate-primitive.md) (PR-2 sibling 1/6) — authoritative K2 source
- **U8a conference_transcripts schema**: [conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) (PR-2 sibling 2/6) — BQ-hydration target + audit table
- **U11b contract-test fixtures**: `active/verification/contract-tests/pinecone-k2-client-fixtures.json` (PR-2 sibling 6/6 — forward-ref)
- **U18 CI workflow**: `.github/workflows/k2-contract-test.yml` (PR-3 sibling commit — forward-ref)
- **U18 ops runbook DPP integration**: `operator-on-call-degraded-mode-recovery-runbook.md` (PR-3 forward-ref)
- **K2 rule memory**: `feedback_client_slug_explicit_authz_K2.md`
- **CLAUDE.md n8n MCP Gotchas**: executeWorkflow v1.2 + JSON body serialization + BQ streaming behavior
