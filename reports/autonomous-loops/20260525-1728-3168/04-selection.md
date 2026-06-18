# 04-selection — Run `20260525-1728-3168`

**consensus-auto-selected** — 0 conflict rows in 03-merge.md; G2.5 not fired.

---

## Selected design

Author `reports/conference-transcripts-bq-pinecone-schema.md` as a single new markdown spec file containing:

### Section 1 — BigQuery `conference_transcripts` DDL

- Partitioned by `ingested_at DATE` (daily); clustered by `client_slug, conference_id`
- Indefinite retention: `partition_expiration IS NULL` (MUST be asserted by sb-preflight-receipts Receipt #2 before any apply)
- Columns: `conference_id STRING NOT NULL`, `chunk_seq INT64 NOT NULL`, `content_hash STRING NOT NULL` (dedup key), `verbatim_text STRING`, `client_slug STRING` (bridge col), `backfill_state STRING` (enum: `pending`/`indexed`/`tombstoned`), `dsar_delete_tombstone BOOL DEFAULT FALSE`, `legal_hold_flag BOOL DEFAULT FALSE`, `ingested_at TIMESTAMP`, `created_at TIMESTAMP`
- Primary key contract: `(conference_id, chunk_seq)` is unique; `content_hash` enables dedup on re-ingest

### Section 2 — Pinecone `caio-engagements-transcripts` namespace

- Namespace: `caio-engagements-transcripts` (separate from `caio-engagements`)
- Vector ID format: `<conf_id>_<chunk_seq:04d>` (e.g. `abc123_0001`)
- Metadata schema: `conference_id`, `client_slug`, `chunk_seq`, `content_hash`
- Re-index safety contract: before re-indexing a conference, execute `delete-by-prefix(conf_id)` to prevent phantom vectors from stale chunk_seq runs

### Section 3 — `pinecone_query_audit` BQ table

- Table: `caio-engagements.pinecone_query_audit`
- Columns: `queried_at TIMESTAMP`, `client_slug STRING NOT NULL`, `namespace STRING NOT NULL`, `query_hash STRING NOT NULL` (SHA-256, non-reversible, no plaintext stored), `top_k INT64`, `result_count INT64`
- R7 P13 substitute for tier-level audit; satisfies GDPR Article 30 records-of-processing

### Section 4 — DSAR completeness note

- BQ tombstone (`dsar_delete_tombstone = TRUE`) MUST be paired with Pinecone `delete-by-prefix(conf_id)` to satisfy erasure completeness (CalECPA / GDPR right-to-erasure)
- Tombstone procedure is a two-step atomic operation; neither step alone is sufficient

### Section 5 — Wave 3 migration contract (self-obsolescence)

- `client_slug` is a **bridge column** per ADR-0002; Wave 3 migration will promote it to `lens_decisions` table
- `client_slug` MUST NOT be used as a join key outside explicit `hermes_authorization`-resolved authz paths (K2 rule)
- Pinecone ID format `<conf_id>_<chunk_seq:04d>` is stable within `caio-engagements-transcripts`; if namespace is merged/split in Wave 3, a full re-index is required (re-keying is not deterministic — document as migration prerequisite)
- **Obsolescence trigger**: when Wave 3 lens-lift lands, update this spec's status to `superseded` and reference the Wave 3 migration ADR

---

## Acceptance signal (from consensus)

All three must pass before G4:

1. `grep -c "CREATE TABLE\|namespace\|pinecone_query_audit" reports/conference-transcripts-bq-pinecone-schema.md` → ≥ 3
2. `grep -c "dsar\|legal_hold\|pii\|tombstone" reports/conference-transcripts-bq-pinecone-schema.md` → ≥ 3
3. `grep -c "backfill_state\|content_hash\|chunk_seq" reports/conference-transcripts-bq-pinecone-schema.md` → ≥ 3
4. `grep -c "Wave 3\|migration\|obsolescence" reports/conference-transcripts-bq-pinecone-schema.md` → ≥ 2
