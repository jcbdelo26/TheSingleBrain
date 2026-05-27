# conference_transcripts — BQ + Pinecone Schema Specification

**Slug**: `conference-transcripts-bq-pinecone-schema`
**Authored**: 2026-05-24
**Author**: Claude (Opus 4.7) under tier-merge runbook PR-2 dispatch
**Type**: substrate-primitive-spec
**Plan source**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) § U8a (canonical plan, SHA `5a09548`)
**Status**: RATIFIED_BY_OPERATOR_CLIENT_ACK (2026-05-27) — moved off `draft — pending PR-2 review` by operator `go` after Codex A2-R1 review. One substantive change landed: `participant_consent_status` + `participant_consent_map` → `NOT NULL` (Codex A2-R1-F4, closes the silent-empty-consent R7 P9 gap; enforces what the spec body at §participant_consent_map already mandated). **Acknowledgment gate CLOSED**: the consent-NOT-NULL tightening of the State-A-approved (ADR-0007) surface was acknowledged 2026-05-27 by the **client** (data-controller written ingestion authorization — "we approve access in ingesting our data. Proceed with A2"), which the operator (Josh) accepted as the satisfying sign-off for A2 prereq rows 16/17. **CAIO-counsel-specific re-review of the NOT NULL edit was NOT performed** — the originally-scoped counsel eyes-on touch was substituted by the client ack. See [docs/SingleBrain_SOP_Deviations.md §11 § Client acknowledgment (2026-05-27)](../docs/SingleBrain_SOP_Deviations.md) including its Residual-risk / compensating-controls note. Remaining A2 fire gates are operational only (fire-prep receipts; `/batch` Phase 2 S1 already satisfied).
**ADR linkage**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) (architectural reversal; §"Why Pinecone metadata.text is a defense-in-depth gap" — this spec implements **Path α (BQ-hydration)** per ADR's recommended default)
**Post-ratification correctness fix (2026-05-27)**: `dsar_outbox.target_chunk_ids` + `target_conference_ids` changed from `ARRAY<STRING> NOT NULL` → `ARRAY<STRING>` (no NOT NULL). BigQuery rejects `NOT NULL` on ARRAY columns (HTTP 400 at DDL parse — arrays are inherently non-nullable; an absent array is `[]`, never NULL). Caught by the A2 full-canonical-DDL sandbox (`active/verification/preflight-receipts-radiant-meadow-bison-2026-05-27-095955-fulldll.json`); the representative-column sandbox had missed it. This is a correctness fix to a ratified artifact, NOT a semantic weakening — the constraint was an unenforceable no-op BQ won't even parse; non-emptiness remains an app-side invariant (same pattern as `participant_consent_map`). Same bug class as CLAUDE.md L101 (BQ ALTER ADD COLUMN DEFAULT rejection).

---

## Purpose

`high-bee-492616-f4.single_brain_audit.conference_transcripts` is the canonical, indefinite-capable substrate store for verbatim meeting transcripts. Paired with Pinecone namespace `caio-engagements-transcripts` (semantic-search cache, re-indexable from BQ per Unit U15 DR runbook). Together they implement the substrate-owned-verbatim architectural reversal of the 2026-05-07 v5 pivot (see SOP Deviation #11 + ADR-0002).

> **BQ identifier discipline note (added 2026-05-25 post-empirical-probe)**: This spec previously used unqualified `caio-engagements.<table>` BQ identifiers conflated with the Pinecone namespace `caio-engagements`. The verbatim-pivot's BQ substrate lives in the existing `high-bee-492616-f4.single_brain_audit` dataset (empirically confirmed via SA-JWT `datasets.list` probe — receipt at [`active/verification/brisk-clover-fjord-disambig-probe-2026-05-25.json`](../active/verification/brisk-clover-fjord-disambig-probe-2026-05-25.json)). The `caio-engagements` GCP project DOES NOT EXIST (HTTP 404). All BQ identifiers in this spec are now qualified as `high-bee-492616-f4.single_brain_audit.<table>`. `caio-engagements` (unqualified) remains the canonical Pinecone namespace name. Substrate-correction commit applied per ADR-0006 (8th in-session asker of registry-vs-target drift class).

This spec also defines two supporting tables: `pinecone_query_audit` (R7 P13 analyzer-read audit log) + `conference_transcripts_quarantine` (Unit U9 failed-extraction queue).

---

## Path α (BQ-hydration) confidentiality framing — load-bearing for this spec

Per ADR-0002 §"Why Pinecone metadata.text is a defense-in-depth gap" (Codex /claudex:review CRITICAL finding 2026-05-24):

> Pinecone is a *durability* cache (re-indexable from BQ) — NOT a *confidentiality* control. K2 enforcement at the application tier is necessary-but-not-sufficient for Pinecone confidentiality if helper-bypass occurs.

**This spec implements Path α**: Pinecone stores IDs + vectors + minimal non-text metadata only. Verbatim text NEVER lives in Pinecone `metadata.text`. After K2 authorization succeeds at the helper-module tier (Unit U8b), caller hydrates `text` from BQ row by `chunk_id`.

**Operational implication**: every Hermes citation anchoring + agent retrieval performs (1) Pinecone semantic search returning `chunk_id` + minimal metadata, (2) U8b K2 helper authorizes the candidate set against `client_scope_assignments`, (3) BQ point-lookup by `chunk_id` to retrieve `text` + speaker labels + timestamps. The two-step pattern adds one BQ JOIN per retrieval; latency cost is ~50-100ms additional p95 (BQ point-lookup on clustered key) — acceptable for Hermes's ~3-8s tool-call budget per turn.

**What if apply-plan author chooses Path β (encrypted metadata.text) instead**: U8a schema does NOT change. Pinecone metadata schema below remains the canonical for either Path α or Path β. Only Path γ (status-quo retrievability + documented residual risk) would force `text` into Pinecone metadata — and Path γ requires explicit operator authorization per ADR-0002.

---

## BQ table: `conference_transcripts`

### DDL

```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.conference_transcripts` (
  -- Primary key
  chunk_id              STRING    NOT NULL,            -- format: '<conference_id>_<chunk_seq:04d>' OR '<conference_id>_<chunk_seq:04d>_u<utterance_chunk_seq:02d>' if sub-chunked

  -- Identity
  conference_id         STRING    NOT NULL,            -- matches conference_ledger.conference_id
  client_slug           STRING,                        -- BRIDGE column (Path α: also lives in Pinecone metadata for index-side filter); authoritative source is client_scope_assignments
  call_type             STRING,                        -- bridge column; Wave 3 lens-lift moves this to lens_decisions

  -- Chunk metadata
  chunk_seq             INT64     NOT NULL,            -- 1..N per conference (0001..9999); overflow → conference_transcripts_quarantine
  zone                  STRING    NOT NULL,            -- enum: 'gemini_summary' | 'verbatim_transcript'
  speaker               STRING,                        -- nullable for gemini_summary zone; populated for verbatim_transcript
  start_ts_ms           INT64,                         -- milliseconds from meeting start; populated for verbatim_transcript
  end_ts_ms             INT64,                         -- milliseconds from meeting start; populated for verbatim_transcript

  -- Utterance-aware sub-chunking (per /grill-with-docs Q2 resolution)
  parent_utterance_id   STRING,                        -- stable UUID per utterance act; NULL for single-chunk utterances
  utterance_chunk_seq   INT64,                         -- 1..N within an utterance; NULL for single-chunk utterances

  -- Content (Path α: this is the canonical text store; Pinecone does NOT cache this)
  text                  STRING    NOT NULL,            -- the verbatim chunk text; ~800 tokens typical with 100 overlap
  token_count           INT64,                         -- tiktoken-based count for the chunk
  content_hash          STRING    NOT NULL,            -- SHA-256 of canonicalized JSON input (see canonicalization below)

  -- Privacy compliance (R7 P9-P13)
  participant_consent_status STRING NOT NULL,          -- enum: 'all_consented' | 'mixed_consent' | 'deferred_review' (backfill rows use 'deferred_review' per below); NOT NULL per Codex A2-R1-F4 (2026-05-27) — closes silent-empty-consent gap
  participant_consent_map    JSON   NOT NULL,          -- per-attendee consent state; required non-empty per R7 P9; NOT NULL per Codex A2-R1-F4 (BQ enforces null-ness; producer + U9 backfill MUST app-side-enforce non-empty-object, incl. a non-empty sentinel map for deferred_review rows)

  -- Provenance
  source_drive_id       STRING,                        -- Drive Doc fileId the chunk was extracted from
  source_workflow       STRING,                        -- e.g., 'WF-11-X1-X7' (forward-ingest), 'WF-Verbatim-Reclaim-Historical-<batch_id>' (U9 reclaim)
  meeting_date          DATE      NOT NULL,            -- partition key per Codex Code-Quality #1; derived from conference_ledger
  ingested_at           TIMESTAMP NOT NULL,

  -- Lifecycle
  deleted_at            TIMESTAMP,                     -- DSAR tombstone (R7 P11 cascades from client_scope_assignments)
  retention_expires_at  TIMESTAMP,                     -- NULL = legal-hold default; populated per counsel state-machine outcome (per ADR-0002 retention reasoning)
  reconciliation_state  STRING,                        -- enum: 'pending' | 'confirmed' | 'mismatch'; per Codex Code-Quality #7
  reconciliation_at     TIMESTAMP                      -- last X7 reconciliation timestamp
)
PARTITION BY meeting_date                              -- per Codex Code-Quality #1: query filter is by meeting_date (event time), not ingest_at
CLUSTER BY client_slug, conference_id;                 -- per Codex Code-Quality #1: callers filter by client first
```

### Field semantics

**`chunk_id`**: deterministic format `<conference_id>_<chunk_seq:04d>` for single-chunk utterances; extended format `<conference_id>_<chunk_seq:04d>_u<utterance_chunk_seq:02d>` for sub-chunked utterances. Stable across re-embeds; matches Pinecone record ID for round-trip sync.

**`chunk_seq`**: 1-indexed within a conference. `:04d` zero-pad supports up to 9999 chunks per conference (~13 hours of dialogue at 800-token chunks — sufficient for any plausible meeting). Per Codex Code-Quality #5: meetings exceeding 9999 chunks route to `conference_transcripts_quarantine` with `error_class=chunk_count_overflow`.

**`zone`**: distinguishes the two extraction zones from a Gemini Meet Doc:
- `gemini_summary` — extracted from the `📝 Notes` anchor zone (Gemini's auto-summary)
- `verbatim_transcript` — extracted from the `📖 Transcript` anchor zone (word-for-word)

**`parent_utterance_id` + `utterance_chunk_seq`** (per `/grill-with-docs` Q2): when a single speaker's continuous turn exceeds 800 tokens, sub-chunks are linked. Single-chunk utterances have NULL for both. Hermes-side rendering uses these fields to show provenance: "Allison Paver (mid-utterance ~min 8 of 12): <chunk text>". DSAR semantics: tombstoning a `parent_utterance_id` tombstones ALL child chunks simultaneously (R7 P11 utterance-scope retention parity).

**`content_hash`** (per Codex Code-Quality #4): canonical hash input is JSON-encoded:
```json
{
  "version": "v1",
  "conference_id": "<id>",
  "zone": "<zone>",
  "speaker": "<speaker_or_null>",
  "chunk_seq": <int>,
  "normalized_text": "<NFC-normalized, trailing-whitespace-stripped, line-ending-normalized text>"
}
```
SHA-256 of the JSON byte representation. Drift detection: if `chunk_id` exists but `content_hash` differs on re-ingest, raise quarantine entry `error_class=content_hash_drift`. Per Codex Code-Quality #2: idempotency is keyed on `chunk_id` (MERGE), NOT on `content_hash` — content_hash detects drift, chunk_id detects duplicate.

**`participant_consent_map`** (R7 P9): JSON object per-attendee:
```json
{
  "alice@acme.com": {"consent_given": true, "consent_source": "in_meeting_apr_2026", "consent_ts": "2026-05-14T15:23:11Z"},
  "bob@globex.com": {"consent_given": false, "consent_source": "in_meeting_apr_2026_decline", "consent_ts": "2026-05-14T15:23:14Z"}
}
```
Per R7 P9: required non-empty on every row. Pre-Apr-2026 meetings backfilled by U9 have `participant_consent_status='deferred_review'` and route through U17 affirmative-US gate.

**`meeting_date`** (partition key per Codex Code-Quality #1): event time, NOT ingest_at. Hermes queries filter by `client_slug + conference_id` which correlate with `meeting_date`. Partition pruning on `meeting_date` reduces scan cost on time-bounded queries (e.g., "all meetings from Q1 2026 for client X").

**`retention_expires_at`** (per ADR-0002 retention reasoning + Codex /claudex:review HIGH #2 correction): NULLABLE; default NULL = legal-hold-default until counsel resolves. The substrate is *capable* of indefinite retention; the *policy* is counsel-bound via Unit U17 state machine. Apply plan binds the default policy class per counsel-state-A/C/D/E outcome.

**`reconciliation_state`** (per Codex Code-Quality #7): tracks X7 reconciliation (BQ COUNT vs Pinecone vector_count). Eventual consistency requires retry/backoff:
- `pending` — initial insert state; X7 reconciliation not yet fired
- `confirmed` — X7 reconciliation completed; BQ + Pinecone counts match
- `mismatch` — X7 reconciliation found drift; quarantine entry written

### Idempotency mechanism (Codex Code-Quality #2)

BQ writes use explicit `MERGE` keyed on `chunk_id`:

```sql
MERGE `high-bee-492616-f4.single_brain_audit.conference_transcripts` AS target
USING (SELECT @chunk_id AS chunk_id, @text AS text, @content_hash AS content_hash, ...) AS source
ON target.chunk_id = source.chunk_id
WHEN NOT MATCHED THEN
  INSERT (chunk_id, conference_id, client_slug, ..., content_hash, ingested_at, reconciliation_state)
  VALUES (source.chunk_id, source.conference_id, source.client_slug, ..., source.content_hash, CURRENT_TIMESTAMP(), 'pending')
WHEN MATCHED AND target.content_hash != source.content_hash THEN
  -- Drift detected — write to conference_transcripts_quarantine
  -- (handled by separate INSERT in the workflow's Code node)
  UPDATE SET reconciliation_state = 'mismatch'
WHEN MATCHED AND target.content_hash = source.content_hash THEN
  -- Idempotent re-fire; no-op update of reconciliation_at only
  UPDATE SET reconciliation_at = CURRENT_TIMESTAMP();
```

Per Codex Code-Quality #2: do NOT collapse rows by content_hash alone — boilerplate speaker turns ("yes", "right", "uh-huh") would collide across conferences.

### MERGE-vs-streaming-insert note

Per CLAUDE.md n8n MCP Gotchas: BQ streaming insert (`tabledata.insertAll`) **does NOT apply DEFAULT values** + **ignores DDL DEFAULT clauses**. This spec uses MERGE (DML) not streaming. WF-11 X4 node must use DML pattern (BQ.query against `bigquery.jobs.create`), not streaming pattern. Apply plan U8a-apply documents this constraint in the workflow build.

### Pre-Apr-2026 EU consent gap residual risk

Per ADR-0002 + Charter §10.2.1 retroactive EU consent callout: pre-Apr-2026 meetings whose attendees never received in-meeting consent prompt have `participant_consent_map` shape with `consent_source='backfill_inferred_no_consent_prompt_existed'`. Compensating control: Unit U9 backfill workflow gates on `participant_emails` domain-whitelist (only affirmative-US-classified attendees auto-backfill pre-Apr-2026). EU-domain attendees defer per Unit U17.

---

## Pinecone namespace: `caio-engagements-transcripts`

### Index configuration

- **Index**: `single-brain` (existing CAIO Pinecone index per Unit U14 Builder tier lock)
- **Namespace**: `caio-engagements-transcripts` (NEW; additive to existing `caio-engagements` summary-chunk namespace)
- **Dimension**: 1536 (text-embedding-3-small)
- **Metric**: cosine
- **Region**: us-east-1 (Builder tier lock; upgrade trigger per Unit U14 if region requirement emerges)

### Record schema (Path α: NO text in metadata)

Per ADR-0002 Path α confidentiality framing — **Pinecone metadata does NOT contain verbatim chunk text**. Caller hydrates `text` from BQ via Unit U8b helper after K2 authz succeeds.

Each Pinecone record:
- **ID**: `chunk_id` (matches BQ PK for round-trip sync)
- **Vector**: 1536-dim embedding of the chunk's `text` (computed via OpenAI text-embedding-3-small at ingest time)
- **Metadata**: minimal non-text fields only

#### Metadata schema (Path α)

```json
{
  "conference_id": "<conference_id>",
  "client_slug": "<client_slug>",
  "call_type": "<call_type>",
  "chunk_seq": <int>,
  "zone": "<gemini_summary|verbatim_transcript>",
  "speaker": "<speaker_or_null>",
  "start_ts_ms": <int>,
  "end_ts_ms": <int>,
  "parent_utterance_id": "<uuid_or_null>",
  "utterance_chunk_seq": <int_or_null>,
  "content_hash": "<sha256>",
  "meeting_date": "YYYY-MM-DD",
  "participant_consent_status": "<all_consented|mixed_consent|deferred_review>"
}
```

**Notably absent from metadata** (per Path α):
- `text` — verbatim chunk content. Lives ONLY in BQ. Path α confidentiality is the reason.
- `participant_consent_map` — too large for Pinecone metadata (could exceed 40KB cap per Codex F2 LIMITS); lives in BQ.
- `source_drive_id` — provenance metadata, not query-time-needed.
- `retention_expires_at` — counsel-policy, BQ-side enforcement only.
- `deleted_at` — DSAR tombstone. Pinecone-side enforcement is **purge**, not soft-delete (per DSAR cascade in U16 spec § DSAR contract).

### Metadata size accounting (per Codex F2 LIMITS)

Pinecone Builder tier:
- 40KB metadata per record cap
- 100KB full-text field cap (not applicable in Path α since text is absent)
- 2MB document cap

Path α metadata size estimate:
- `conference_id` (16 bytes hex) + `client_slug` (~20 bytes) + `call_type` (~30 bytes) + 6 integer fields (~48 bytes) + 3 string fields ~30 bytes each + `content_hash` (64 bytes) + `meeting_date` (10 bytes) + `participant_consent_status` (~20 bytes) ≈ **~350 bytes per record**

Comfortably under 40KB cap. Headroom for future metadata additions (e.g., Wave 3 lens_decision_id reference) is ~39.6KB.

### Pinecone retrievability lock (Codex F1, amended under Path α)

The original Codex F1 retrievability lock (plan §U8a) stated:
> Pinecone records carry retrievable verbatim chunk text in `metadata.text`, ordered chunk_id sequence guarantees reconstruction order, speaker + start_ts_ms + end_ts_ms preserved, source_hash for tombstone-recovery. **Agents retrieve verbatim text from Pinecone metadata, not just semantic match.**

**Path α amendment**: agents retrieve `chunk_id` from Pinecone metadata, then **hydrate `text` from BQ point-lookup**. The retrievability lock is preserved at the *agent-call surface* — Hermes still gets verbatim text per query — but the storage location is BQ, not Pinecone. Per ADR-0002 reasoning: Pinecone is durability cache; BQ is canonical + confidentiality-enforcing.

### Wave 3 collision strategy (`client_slug` bridge in Pinecone metadata)

Pinecone metadata's `client_slug` field is a **denormalized cache** used for Pinecone filter-side K2 enforcement (`metadata.client_slug == <authorized_slug>` filter per Unit U8b). Authoritative source: `client_scope_assignments.client_slug` (Unit U16). The Pinecone-side `client_slug` decommissions when:
- (1) All Pinecone queries route through U8b helper which hydrates from `client_scope_assignments` post-Pinecone-filter (not pre-filter)
- (2) Pinecone-side filter is replaced by BQ-side JOIN (acceptable latency cost: ~50-100ms p95 additional)
- (3) `client_scope_assignments` shape stable for ≥30 days

This is a *secondary* decommission criterion to ADR-0002 Consequences §3 (which governs the BQ `conference_transcripts.client_slug` bridge column). The Pinecone-side decommission may lag or lead the BQ-side decommission depending on apply-plan choice.

---

## BQ table: `pinecone_query_audit` (R7 P13 analyzer-read audit log)

### DDL

```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.pinecone_query_audit` (
  -- Identity
  query_id              STRING    NOT NULL,            -- UUID per Pinecone read
  query_at              TIMESTAMP NOT NULL,
  requester_email       STRING    NOT NULL,            -- Hermes-side: the human user's email; system: 'system_<workflow_name>'
  requester_origin      STRING    NOT NULL,            -- enum: 'hermes' | 'manager_surface' | 'ic_surface' | 'dr_runbook' | 'system_other'

  -- Query shape
  namespace             STRING    NOT NULL,            -- 'caio-engagements-transcripts' | 'caio-engagements' | 'caio-pending-review'
  filter_client_slug    STRING,                        -- the K2 metadata filter applied; NULL = bypass attempt (Unit U8b refuses)
  filter_other          JSON,                          -- other filter shape (chunk_seq range, speaker, etc.)
  top_k                 INT64,
  query_vector_hash     STRING,                        -- SHA-256 of the query vector; for repeated-query detection

  -- Outcome
  result_class          STRING    NOT NULL,            -- enum: 'lookup_success' | 'empty_no_records' | 'denied_authz_mismatch' | 'denied_residency_deferral' | 'denied_counsel_pending' | 'invalid_slug' | 'bypass_attempt'
  returned_chunk_ids    ARRAY<STRING>,                 -- list of chunk_ids returned post-K2-filter (empty for denied_*)
  bypass_attempt_flag   BOOL      NOT NULL,            -- TRUE if helper module refused to execute (no client_slug filter)
  latency_ms            INT64,                         -- end-to-end latency from helper call to caller-result return

  -- Cross-reference
  event_type            STRING,                        -- additional event tag: 'p0_preempt_fire' | 'dsar_cascade_fire' | 'residency_override_set' | 'reembed_p0_preempt' | etc.
  related_record_id     STRING                         -- e.g., DSAR ticket ID, residency override assignment_id
)
PARTITION BY DATE(query_at)
CLUSTER BY requester_email, namespace;
```

### Operational use

Per R7 P13: every Hermes / consumer-agent / DR-runbook Pinecone read writes a row. Bypass-attempt detection (Unit U8b helper module refuses calls without `client_slug` filter; writes `bypass_attempt_flag=TRUE` + `result_class='bypass_attempt'`).

Unit U18 operator dashboard surfaces aggregate query patterns:
- `denied_authz_mismatch` rate > 5/min from single requester → P1 Slack alert (potential credential compromise)
- `bypass_attempt_flag = TRUE` count > 0 → P0 preempt per DPP (ADR-0003); immediate operator urgency
- `result_class='lookup_success'` rate vs `denied_*` ratio → baseline health metric

### DPP event_type catalog

Per ADR-0003 (Unit U18 sibling commit), `event_type` field captures DPP P0-preempt events from 6 surfaces:
- `dsar_p0_preempt` — DSAR fulfillment overrode routine work
- `reembed_p0_preempt` — U15 DR re-embed overrode routine work
- `wave3_p0_preempt` — Wave 3 lens-lift migration overrode routine work
- `counsel_reversal_p0_preempt` — SOP Deviation #11 reversal overrode routine work
- `backfill_p0_preempt` — U9 backfill (TTL emergency) overrode forward-ingest
- `wf11_p0_preempt` — forward-ingest overrode background work (rare)

Other event types capture lifecycle:
- `dsar_cascade_fire` — DSAR soft-delete cascade fired (per U16 § DSAR contract)
- `residency_override_set` — operator set `residency_override_status` on a `client_scope_assignments` row
- `bypass_attempt` — Unit U8b helper refused a Pinecone call (no `client_slug` filter)

---

## BQ table: `dsar_outbox` (Unit U8b DSAR cascade durability — Codex /claudex:review PR-2 HIGH #4 fix)

### DDL

```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.dsar_outbox` (
  dsar_outbox_id        STRING    NOT NULL,
  dsar_ticket_id        STRING    NOT NULL,
  target_chunk_ids      ARRAY<STRING>,    -- BQ rejects ARRAY NOT NULL (arrays are inherently non-nullable; absent = empty []); non-emptiness enforced app-side per A2 full-DDL sandbox 2026-05-27
  target_conference_ids ARRAY<STRING>,    -- BQ rejects ARRAY NOT NULL; non-emptiness enforced app-side (same as target_chunk_ids)
  outbox_status         STRING    NOT NULL,    -- enum: 'pinecone_delete_pending' | 'pinecone_delete_succeeded' | 'pinecone_delete_failed'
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

### Operational use

Per U8b § DSAR contract (helper-module surface): DSAR cascade from BQ to Pinecone is NOT atomic across storage tiers. The outbox pattern guarantees durable incomplete-state tracking:

- Helper writes outbox row with `outbox_status='pinecone_delete_pending'` BEFORE firing Pinecone delete
- Post-fire reconciliation updates the row to `pinecone_delete_succeeded` (delta matches expected) OR `pinecone_delete_failed` (P1 alert + `requires_manual_reconciliation=TRUE`)
- DSAR fulfillment receipt blocks until `pinecone_delete_succeeded`; 30-day SLO clock continues
- Idempotent retry: stale `pending` rows older than 5 minutes auto-retry (Pinecone delete-by-filter is idempotent)

Operator dashboard (Unit U18) surfaces `outbox_status='pinecone_delete_failed'` rows; manual reconciliation procedure documented in U8b § "Operation flow: delete".

---

## BQ table: `conference_transcripts_quarantine` (Unit U9 failed-extraction queue)

### DDL

```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.conference_transcripts_quarantine` (
  quarantine_id         STRING    NOT NULL,            -- UUID
  conference_id         STRING    NOT NULL,
  chunk_id              STRING,                        -- nullable for conference-level failures
  attempted_at          TIMESTAMP NOT NULL,
  attempt_count         INT64     NOT NULL,            -- incremented per re-attempt
  error_class           STRING    NOT NULL,            -- enum: 'drive_404' | 'gemini_parse_fail' | 'chunking_oversized' | 'chunk_count_overflow' | 'embedding_rate_limit' | 'bq_insert_dupe_violation' | 'pinecone_upsert_fail' | 'content_hash_drift' | 'counsel_review_pending' | 'operator_flagged_non_us' | 'drive_404_during_counsel_wait'
  error_detail          STRING,                        -- free-text error message + stack trace summary
  remaining_ttl_days    INT64,                         -- days until Drive Doc TTL fires (negative = already past TTL)
  last_attempt_at       TIMESTAMP NOT NULL,
  status                STRING    NOT NULL,            -- enum: 'pending_retry' | 'escalated_p1' | 'escalated_p0' | 'unreclaimable' | 'resolved' | 'wont_fix'
  resolved_at           TIMESTAMP                      -- when status flipped to 'resolved' or 'unreclaimable' or 'wont_fix'
)
PARTITION BY DATE(attempted_at)
CLUSTER BY status, conference_id;
```

### Operational flow

Per Unit U9 multi-factor priority + Unit U18 quarantine workflow:
1. Failed extraction writes a row with `status='pending_retry'`
2. After 3 failures, escalate to operator Slack P1 (`status='escalated_p1'`)
3. After `days_until_ttl < 7` AND `attempt_count > 0`, escalate to P0 (`status='escalated_p0'`)
4. Operator triages via Slack slash command (`/sb-quarantine-replay <quarantine_id>`); successful re-ingest flips to `status='resolved'`; permanent failure flips to `status='unreclaimable'` or `wont_fix` with operator rationale in `error_detail`

---

## Wave 3 collision strategy (Charter §9.2)

`conference_transcripts.client_slug` is a bridge column with named decommission gate per ADR-0002 Consequences §3. The four AND-ed conditions:
1. Closed consumer set has migrated to JOIN through `client_scope_assignments` (Unit U16)
2. Bridge-cache reconciliation runs ZERO-mismatch CLEAN for ≥30 consecutive days
3. Decommission owner attestation in Tracker
4. Sandbox rollback dry-run pass

Until all four hold, the bridge column remains. Same for `conference_transcripts.call_type` (bridge for future Wave 3 `lens_decisions.lens_value` lookup).

---

## Krez Phase 1 disposition

The 4 existing v5 summary_chunk records in `caio-engagements` (conference_id `53dd312108056fb1`) stay as summary-only with NO verbatim companion. Per ADR-0002 Consequences §6: Krez sourced markdown, not Meet recording — there is no Drive Doc verbatim source to backfill. Hermes citation requests for Krez chunks render as `[citation unavailable: source_pre_dates_verbatim_substrate]` via Unit U10 resolver tombstone.

---

## Apply prerequisites

Before U8a-apply fires:

1. **G-B Layer-2 v1 complete**: ✅ COMPLETE 2026-05-24 per `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` (8/8 PASS)
2. **PR-2 specs merged**: U16 + this spec (U8a) + U8b sibling
3. **U14 Pinecone Builder tier configured**: tier upgrade complete 2026-05-23; key rotation pending per `reports/u14-pinecone-key-rotation-procedure-2026-05-24.md`
4. **Pinecone API key scope discipline (Codex /claudex:review PR-2 HIGH self-finding 2026-05-24)**: per ADR-0002 confidentiality framing, K2 enforcement at the application tier (Unit U8b helper) is necessary-but-not-sufficient. The credential tier must enforce scope separation. U14 key rotation procedure MUST produce three distinct Pinecone API keys with non-overlapping scopes:
   - **`pinecone-hermes-readonly`**: read-only access to `caio-engagements-transcripts` + `caio-engagements` namespaces. Used by Hermes runtime + U8b helper for `query` + `fetch` + `describe_index_stats` operations. NO delete capability.
   - **`pinecone-n8n-rw`**: read-write access restricted to `caio-engagements-transcripts` namespace. Used ONLY by WF-11 X1-X7 + WF-Verbatim-Reclaim-Historical workflows. Pinecone permits restricting by workflow source-IP if available; otherwise n8n credential vault stores the key with workflow-scoped access patterns.
   - **`pinecone-dsar-delete`**: delete-only access restricted to `caio-engagements-transcripts` + `caio-engagements` Pinecone namespaces. Used ONLY by a DSAR-processor service account. **[FLAG: SA email `dsar-processor-sa@caio-engagements.iam.gserviceaccount.com` is phantom — `caio-engagements` GCP project DOES NOT EXIST per 2026-05-25 empirical probe (receipt: `active/verification/brisk-clover-fjord-disambig-probe-2026-05-25.json`). Either (a) provision DSAR SA in existing `high-bee-492616-f4` project, OR (b) decide to provision a new isolated GCP project for verbatim-substrate concerns. Resolve before U17 DSAR machinery ships. Apply-plan consumers MUST NOT use this SA email as-written.]** NO query/fetch capability.
   - **No human-accessible raw keys**: rotation to operator break-glass key (`pinecone-operator-emergency`) exists outside Vault but is documented as audit-logged-on-use; routine human access is forbidden.
   - **Vault rotation cadence**: 90 days (Pinecone API keys); 30 days (operator break-glass).
   - **PR-merge gate for new Pinecone consumers**: any new code path invoking Pinecone API must declare which key it uses + justify why an existing key's scope doesn't suffice. Reviewed at PR-time by operator.
5. **Apply plan binds Path α**: per ADR-0002 § confidentiality framing — apply plan author must explicitly select Path α (BQ-hydration, recommended), Path β (per-client encryption), or Path γ (status-quo + residual-risk doc with operator authorization). This spec assumes Path α; β does not change schema; γ requires schema amendment to add `metadata.text` field.
6. **Counsel deferred-release gate state**: per Unit U17 state machine. Note: U8a DDL itself does NOT release deferred conferences; it creates the substrate primitive + Pinecone namespace. Release applies to data writes via WF-11 X1-X7 + U9 backfill.
7. **U15 DR runbook dry-run pass**: re-embed-from-BQ procedure executed against sandbox namespace; receipt at `active/verification/u15-dr-dryrun-receipt-<date>.json`
8. **Sandbox DDL dry-run**: U8a-apply's 4 BQ DDLs (`conference_transcripts` + `pinecone_query_audit` + `conference_transcripts_quarantine` + `dsar_outbox`) + Pinecone `create_namespace` applied to sandbox first via SA-JWT one-shot pattern + Pinecone Builder API key. Receipt: `active/verification/u8a-apply-dryrun-<date>.json`.
9. **`sb-preflight-receipts`** with fixture `active/verification/fixtures/verbatim-pivot-seed.json` (Unit U11a) — PASS verdict.

---

## E2E test recipe (spec-only)

Per [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) §"End-to-End Test Recipe":

This is a spec-only unit. The spec-side e2e:

1. **Cross-reference lint** (mandatory): grep U16 + U8b + U10 + U17 + U18 specs to verify they cite `conference_transcripts.chunk_id` format + `pinecone_query_audit` event_type catalog + `conference_transcripts_quarantine` error_class enum with consistent naming.
2. **DDL syntax validation**: run all 3 BQ `CREATE TABLE` statements + `MERGE` template against a BigQuery sandbox via SA-JWT helper workflow. Confirm BQ accepts the DDL without error (no `DEFAULT NULL` clauses per CLAUDE.md L101). Receipt: `active/verification/u8a-spec-ddl-syntax-validation-<date>.json`.
3. **Pinecone namespace creation validation**: invoke `create-index-for-model` or `describe-index-stats` against a sandbox namespace name; confirm Builder tier accepts 1536-dim namespace creation. Delete sandbox after pass.
4. **Path α metadata size validation**: construct synthetic Path α metadata record with all fields populated at max plausible string lengths; serialize JSON; confirm < 40KB Pinecone metadata cap.
5. **`co-validate` on the diff**: Codex staff-engineer review of the new spec content.

Skip runtime writes/reads — those happen post-apply.

---

## Cross-references

- **Plan**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) §U8a (SHA `5a09548`)
- **ADR**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) (Path α canonical decision)
- **Charter §10.2.1**: [docs/SingleBrain_Substrate_Charter_v0.md](../docs/SingleBrain_Substrate_Charter_v0.md)
- **U16 client_scope_assignments**: [client-scope-assignments-substrate-primitive.md](client-scope-assignments-substrate-primitive.md) (PR-2 sibling 1/6)
- **U8b pinecone_k2_client contract**: `pinecone-k2-client-contract.md` (PR-2 sibling 3/6 — forward-ref)
- **U10 Hermes citation resolver**: `hermes-citation-surface-migration-spec.md` (PR-2 sibling 4/6 — forward-ref)
- **U11a verbatim-pivot-seed**: `active/verification/fixtures/verbatim-pivot-seed.json` (PR-2 sibling 5/6 — forward-ref)
- **U14 Pinecone Builder tier**: `pinecone-tier-upgrade-rationale-2026-05-23.md` (PR-4 forward-ref)
- **U15 DR runbook**: `pinecone-re-embed-from-bq-runbook.md` (PR-3 forward-ref)
- **U18 ops runbook + ADR-0003 DPP**: `operator-on-call-degraded-mode-recovery-runbook.md` (PR-3 forward-ref)
- **K2 rule memory**: `feedback_client_slug_explicit_authz_K2.md`
- **CLAUDE.md L101**: BQ ALTER ADD COLUMN DEFAULT NULL gotcha (informs all DDL — no DEFAULT NULL clauses)
- **CLAUDE.md n8n MCP Gotchas**: BQ streaming insert behavior (MERGE pattern required, not insertAll)
