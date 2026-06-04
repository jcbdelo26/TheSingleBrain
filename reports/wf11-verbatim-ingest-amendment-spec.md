# WF-11 Verbatim Ingest Amendment Spec (X0–X7)

**Unit**: U7 of `reports/we-want-to-plan-modular-lollipop.md`  
**Status**: Applied in A3 on 2026-05-28; targeted post-apply smoke GREEN. Organic production-meeting proof is still observational, not the A3 runtime blocker.
**Authorization**: SOP Deviation #11 (verbatim-pivot, 2026-05-24) + ADR-0002 (substrate owns verbatim)  
**Branch**: `feature/wf-11-meet-recording-sync`

---

## Overview

WF-11 currently writes only Gemini-summary chunks (~500 tokens each) to Pinecone `caio-engagements`. Under the verbatim-substrate-pivot (SOP Deviation #11 / ADR-0002), WF-11 must also capture the full verbatim transcript text in BQ `conference_transcripts` and index it in Pinecone `caio-engagements-transcripts`.

Nodes X0–X7 splice into WF-11 **after route-context convergence** as a parallel branch: fan out from `Node 13a - Mark Processed (matched)` for matched conferences and from `Node 14b - Mark Processed (metadata-only)` for the unmatched/metadata-only convergence path into X0, preserving both existing outbound connections to `Node 16 - OpenAI Embedding`. X0 is the upstream source-context enrichment step before X1. This supersedes the earlier "after Node 10" shorthand, which drifted against live WF-11 (`Node 10` is `Node 10 - Copy to Teams Drive`, not a calendar lookup). The verbatim branch does not gate the existing summary-ingest path. If the verbatim branch fails, the summary path continues unaffected.

**Post-apply evidence**: live structural apply receipt `active/verification/lustrous-cascade-otter-live-apply-2026-05-28-210136.json`; targeted X0-X7 runtime receipt `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`. The smoke confirmed BQ `conference_transcripts`, Pinecone namespace `caio-engagements-transcripts`, and X7 reconciliation without storing transcript text in Pinecone metadata.

**Trigger shape**: webhook-driven on Google Workspace Meet-ended calendar event. NOT cron-polled. This minimizes the window between meeting end and Drive availability, reducing but not eliminating the X1 race condition (see §Failure modes).

---

## Node sequence: X0–X7

### X0 — Build Verbatim Source Context

**n8n node type**: Code (runOnceForAllItems)
**Purpose**: normalize the post-route WF-11 item before X1 so existing live branches do not need to already carry A3-only fields.

**`verbatim_doc_id` source precedence**:
1. Use `verbatim_doc_id` if already present on the item.
2. Otherwise, select a transcript-shaped Google Drive/Meet artifact from the live item (`attachments[]`, `conference_artifacts[]`, `meet_artifacts[]`, or equivalent source field). The artifact must be a Google Doc/exportable Doc and its title/name/description must indicate transcript content. A generic video recording attachment is not sufficient.
3. Synthetic-test only: map C5 fixture `conference_ledger_row.recording_file_id` to `verbatim_doc_id` so the fixture can exercise the X1 path without claiming that production `recording_file_id` is a transcript source.

If no transcript Doc is resolved, X0 writes `reconciliation_state=skipped_no_transcript` to the ledger and exits the verbatim branch cleanly before X1.

**K2 source**: X0 resolves the active `client_scope_assignments` row by `conference_id` and writes:

```json
{
  "hermes_authorization": {
    "client_slug": "<client_scope_assignments.client_slug>",
    "source": "client_scope_assignments",
    "conference_id": "<conference_id>",
    "checked_at": "<ISO timestamp>"
  }
}
```

`domain_key`, `canonical_domain_key`, folder names, and raw item-level `client_slug` are identity/routing context, not authorization. They MUST NOT populate `hermes_authorization.client_slug`. If no active assignment exists, X0 writes quarantine `error_class=k2_authz_missing` and exits before X1/X4/X6.

### X1 — Drive `files.get(alt=media)` — fetch verbatim transcript Doc

**n8n node type**: HTTP Request v4.4  
**Auth**: DWD service account JWT (scope: `drive`)  
**Input**: `verbatim_doc_id` emitted by X0. If X0 cannot resolve a transcript Doc, X1 is not executed.
**Output**: raw MIME bytes of the Google Doc

**Failure handling — X1 race condition**:  
Drive file visibility after Meet ends has an observed 30–120s propagation delay. If `files.get` returns 404:
- Retry with exponential backoff: 3 retries at 30s / 60s / 120s intervals
- After 3 failures: write a `reconciliation_state=pending` row to `conference_ledger.verbatim_ingest_status` and exit the verbatim branch cleanly (does NOT fail WF-11)
- The U9 backfill workflow reclaim sub-mode picks up `pending` rows and re-drives them

If `verbatim_doc_id` is NULL (Workspace Automatic Transcription was not enabled for this meeting):
- X0 skips before X1; writes `reconciliation_state=skipped_no_transcript` to ledger
- Downstream X2–X7 do not execute

---

### X2 — Parse Gemini two-zone Doc (`📝 Notes` + `📖 Transcript` anchors)

**n8n node type**: Code (runOnceForAllItems)  
**Input**: raw Doc bytes from X1  
**Output**: verbatim zone text only (content between `📖 Transcript` anchor and end of doc, or next `📝` anchor)

**Absent-zone guard**: If the `📖 Transcript` anchor is not present in the document:
- Log `zone=absent` to `conference_ledger.verbatim_ingest_status` with `reconciliation_state=skipped_no_verbatim_zone`
- Exit verbatim branch cleanly; this is a meeting where Workspace Notes produced only the AI summary section and no raw transcript

Speaker label preservation: retain speaker attribution lines in the format `{SpeakerName}: {utterance_text}` — do NOT strip during zone extraction.

---

### X3 — Chunk verbatim zone (~800 tokens, 100-token overlap)

**n8n node type**: Code (runOnceForAllItems)  
**Input**: verbatim zone text from X2  
**Output**: array of chunk objects, each containing: `chunk_seq`, `text`, `speaker` (nullable — populated if text opens with a speaker line), `start_ts_ms` (nullable), `end_ts_ms` (nullable), `token_count`

**Chunking spec**:
- Target: ~800 tokens per chunk, 100-token overlap with preceding chunk
- Speaker label splits: if a speaker boundary falls within a chunk, split at the boundary (prefer speaker-aligned chunks over pure token-count chunks)
- Sub-chunk linking: if a single speaker turn exceeds 800 tokens, sub-chunks share a `parent_utterance_id` (stable UUID per utterance act) + `utterance_chunk_seq` (1..N). Single-chunk turns have NULL for both.
- SQL literal safety: X3 is the node that constructs the X4 MERGE SQL. Its helper must escape backslashes, apostrophes as backslash-apostrophe, CR/LF, and emit typed NULL/DATE literals (`CAST(NULL AS STRING)`, `CAST(NULL AS INT64)`, `CAST(NULL AS DATE)`). Doubled-apostrophe string escaping is forbidden for transcript text because clone runtime fire `74188` reproduced a BigQuery Standard SQL concatenated-literal failure on natural apostrophes.

---

### X4 — BQ MERGE into `conference_transcripts`

**n8n node type**: HTTP Request v4.4 (BQ `jobs.insert` via SA-JWT helper)  
**Input**: chunk array from X3 + `conference_id`, `hermes_authorization.client_slug`, `call_type`, `meeting_date` from X0-normalized WF-11 item context. Missing `hermes_authorization.client_slug` means X0 should already have quarantined; if X4 still receives a missing value, it fails closed to K2 quarantine and exits without Pinecone write.
**Output**: inserted row count + any quarantine entries

#### chunk_id format

```
{conference_id}_{chunk_seq:04d}
```

Example: `abc123_0000`, `abc123_0001`. Supports up to 9999 chunks/conference (~13 hours at 800 tokens). Meetings exceeding 9999 chunks route to quarantine with `error_class=chunk_count_overflow`.

#### content_hash canonicalization

SHA-256 of a UTF-8 encoded JSON string with these exact fields (no extras):

```json
{"version": "v1", "conference_id": "<id>", "zone": "verbatim_transcript", "speaker": "<speaker or null>", "chunk_seq": <N>, "normalized_text": "<text>"}
```

`normalized_text`: strip trailing whitespace from each line, normalize line endings to `\n`, apply NFC Unicode normalization.

#### Idempotency (MERGE, not INSERT)

Use BQ `MERGE` keyed on `chunk_id`:
- If `chunk_id` absent → INSERT new row
- If `chunk_id` present + `content_hash` matches → no-op
- If `chunk_id` present + `content_hash` differs → write quarantine entry with `error_class=content_hash_drift`; do NOT overwrite

#### K2 enforcement at X4 (Security Contract)

`client_slug` in the BQ row MUST be sourced from `hermes_authorization.client_slug` populated by X0 from active `client_scope_assignments` — the explicit per-conference authz grant. **`domain_key` is identity-not-authz and MUST NOT be used as a substitute or fallback** for `client_slug` at insert time. If `client_slug` cannot be resolved from `hermes_authorization`, the row is quarantined with `error_class=k2_authz_missing` and the verbatim branch exits cleanly. This is the K2 rule per `reports/pinecone-k2-client-contract.md`.

#### DSAR cascade rule

When a `conference_transcripts` row has `deleted_at` set (DSAR tombstone), the corresponding Pinecone record(s) with matching `content_hash` in namespace `caio-engagements-transcripts` MUST also be deleted. BQ tombstone alone is insufficient because Pinecone can still return semantic matches for deleted chunks even though Path α keeps text out of metadata. The DSAR cascade is initiated at tombstone-write time by calling the Pinecone delete-by-metadata API filtered on `content_hash`. This cascade is the responsibility of the DSAR processor workflow, documented here for spec completeness.

---

### X5 — OpenAI batch embed

**n8n node type**: HTTP Request v4.4 (OpenAI `/v1/embeddings`)  
**Model**: `text-embedding-3-small` (1536 dimensions)  
**Input**: chunk `text` array from X3 (up to 2048 tokens per item; 800-token chunks are well under limit)  
**Output**: embedding vectors array (one per chunk, index-aligned)

**Partial failure**: if OpenAI returns an error for a batch:
- Retry once with 10s backoff
- On second failure: mark chunks as `reconciliation_state=embed_failed` in BQ; Pinecone upsert skipped for affected chunks; X7 reconciliation detects the gap and flags for re-drive

---

### X6 — Pinecone upsert to `caio-engagements-transcripts`

**n8n node type**: HTTP Request v4.4 (Pinecone `/vectors/upsert`)  
**Credential**: `pinecone-n8n-rw-2` (credential ID `dLsCvbOR6ZiiYtsR`, DataPlaneEditor)  
**Namespace**: `caio-engagements-transcripts`

#### Pinecone record schema (Path α: no text in metadata)

```
id:        {chunk_id}          // matches BQ PK — enables round-trip sync
values:    [1536 floats]       // from X5

metadata:
  conference_id: "{conference_id}"
  client_slug:   "{client_slug}"           // K2 filter field — MANDATORY on every query
  chunk_seq:     {N}
  content_hash:  "{SHA-256 hex}"           // for tombstone-sync + drift detection
  speaker:       "{speaker}"               // omit when null/empty
  start_ts_ms:   {N}                       // omit when null
  end_ts_ms:     {N}                       // omit when null
  call_type:     "{call_type}"
  zone:          "verbatim_transcript"
```

**metadata.text field rule**: `metadata.text` is forbidden under U8a Path α. Verbatim text lives in BQ `conference_transcripts.text`; Pinecone stores IDs, vectors, and minimal non-text metadata only. Raw embedding floats MUST NOT appear in metadata — they belong in the `values` field exclusively.

**Null metadata rule**: Pinecone rejects null metadata values. X6 MUST construct metadata by filtering out `null`, `undefined`, and empty-string values before upsert. The required fields (`conference_id`, `client_slug`, `chunk_seq`, `content_hash`, `call_type`, `zone`) must remain present; nullable fields (`speaker`, `start_ts_ms`, `end_ts_ms`) are omitted when absent.

#### K2 enforcement at X6

The `client_slug` metadata field MUST be sourced from `hermes_authorization.client_slug` (same as X4). If X4 was quarantined for `k2_authz_missing`, X6 does not execute. No Pinecone record is written without a resolved `client_slug`.

#### Partial-write divergence between X4 and X6

If X4 BQ INSERT succeeded but X6 Pinecone upsert fails:
- The BQ row exists with `reconciliation_state=pinecone_pending`
- X7 detects the divergence and re-drives the upsert
- Do NOT retry X6 inline more than once — the re-drive path is the canonical recovery route

---

### X7 — Reconciliation

**n8n node type**: Code (runOnceForAllItems) using helper HTTP requests
**Purpose**: terminal status + reconciliation node; verify BQ and Pinecone are in sync for this conference's verbatim chunks after X4+X6 complete

#### Reconciliation assertion

1. BQ query: `SELECT COUNT(*) as bq_count FROM conference_transcripts WHERE conference_id='{id}' AND deleted_at IS NULL AND zone='verbatim_transcript'`
2. Pinecone fetch: `GET /vectors/fetch?ids={chunk_id}&namespace=caio-engagements-transcripts` with one repeated `ids` query parameter per chunk ID, plus `Api-Key` and `X-Pinecone-Api-Version: 2025-10` headers; count returned vectors. Do NOT use `POST /vectors/fetch` with JSON body. Clone debug receipt `active/verification/lustrous-cascade-otter-x7-reconciliation-debug-2026-05-28-195600.json` confirmed POST-body fetch returns zero vectors despite a successful X6 upsert, while GET query-param fetch returns the vector immediately.
3. Assert: `bq_count == pinecone_count`

**Mismatch handling** (re-drive logic, not just log):
- If `bq_count > pinecone_count`: identify missing chunk_ids by diffing the BQ set against the Pinecone fetch response; re-drive X5+X6 for missing chunks only
- If `bq_count < pinecone_count`: log `error_class=pinecone_surplus` to quarantine (orphaned Pinecone records from a prior partial run); schedule cleanup via maintenance workflow
- If counts match: set `reconciliation_state=confirmed` in BQ for all rows in this batch
- Retry: X7 reconciliation runs with 3 retries at 30s backoff to account for Pinecone eventual-consistency propagation delay (per ADR-0002 Consequence §1 "Pinecone is cache, not canonical")

---

## Data contract summary

| Field | Source | Format | Notes |
|---|---|---|---|
| `chunk_id` | X3 | `{conference_id}_{chunk_seq:04d}` | BQ PK = Pinecone vector ID |
| `content_hash` | X3 | SHA-256 hex | Input: JSON-encoded normalized fields (see X4) |
| `chunk_seq` | X3 | INT, 0-indexed | Max 9999; overflow → quarantine |
| `verbatim_doc_id` | X0 | Drive file ID | Existing item field or transcript-shaped Meet/Drive artifact; fixture may alias `conference_ledger_row.recording_file_id` |
| `hermes_authorization.client_slug` | X0 via active `client_scope_assignments.client_slug` | STRING | K2 authz fact; domain_key/raw client_slug forbidden as fallback |
| `client_slug` | X4/X6 from `hermes_authorization.client_slug` | STRING | BQ bridge + Pinecone filter field; domain_key forbidden |
| `metadata.text` | N/A | N/A | Forbidden under U8a Path α; text hydrates from BQ |
| `parent_utterance_id` | X3 | UUID or NULL | NULL for single-chunk turns |

---

## Security contract

1. **K2 — client_slug is the ONLY valid authz fact** (per ADR-0002 + `reports/pinecone-k2-client-contract.md`): `domain_key` MUST NOT be used as a substitute. K2 enforcement applies at X4 (BQ insert) and X6 (Pinecone upsert). Missing authz → quarantine, not silent drop.

2. **DSAR tombstone cascade**: when a BQ row receives `deleted_at` (DSAR erasure), all Pinecone records in `caio-engagements-transcripts` with matching `content_hash` MUST be deleted. BQ tombstone alone does not satisfy DSAR because Pinecone can still surface deleted-chunk vectors even without `metadata.text`. Cascade is the DSAR processor workflow's responsibility; this spec documents the requirement.

3. **Path α confidentiality scope**: `metadata.text` is forbidden, and every query against `caio-engagements-transcripts` MUST go through the `pinecone_k2_client` helper module (per U8b contract) so text hydration happens from BQ only after K2 authz. Direct Pinecone API key access bypassing the helper is a security incident (`bypass_attempt=true` audit row). See `reports/pinecone-k2-client-contract.md` for the full helper contract.

---

## References

- **SOP Deviation #11** (`docs/SingleBrain_SOP_Deviations.md`): authorizes the verbatim-pivot reversal of v5 architecture
- **ADR-0002** (`docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md`): substrate owns verbatim; Drive is ephemeral; BQ canonical + Pinecone cache
- **U8a spec** (`reports/conference-transcripts-bq-pinecone-schema.md`): BQ DDL + Pinecone namespace + `pinecone_query_audit` table
- **U8b spec** (`reports/pinecone-k2-client-contract.md`): K2 enforcement helper contract
- **U9 spec** (`reports/wf-verbatim-backfill-workflow-spec.md`): backfill workflow (reclaim sub-mode handles X1 failed-fetch rows)
- **R7 rules P9–P13** (`.claude/agents/privacy-compliance-checker.md`): consent-map, DSAR procedure, retention parity, analyzer-read audit log
- Canonical plan: `reports/we-want-to-plan-modular-lollipop.md` §U7

---

## Acceptance criteria

This spec is considered complete when ALL of the following pass:

```bash
# Base structural terms (≥5)
grep -c "metadata\.text\|chunk_seq\|content_hash\|K2\|client_slug" reports/wf11-verbatim-ingest-amendment-spec.md

# DSAR + tombstone coverage (≥2)
grep -c "DSAR\|tombstone" reports/wf11-verbatim-ingest-amendment-spec.md

# Operational failure modes (≥3)
grep -c "retry\|backoff\|reconcil" reports/wf11-verbatim-ingest-amendment-spec.md

# Data contract definitions
grep "chunk_id" reports/wf11-verbatim-ingest-amendment-spec.md
grep "SHA-256" reports/wf11-verbatim-ingest-amendment-spec.md
```
