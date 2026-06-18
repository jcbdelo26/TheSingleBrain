# 01-candidate — Run `20260525-1728-3168`

**Picked at G1**: 2026-05-25 17:30 GMT+8  
**Operator selection**: U8a — BQ/Pinecone schema spec

---

## Candidate entry

**ID**: U8a  
**Target**: `reports/conference-transcripts-bq-pinecone-schema.md` (new file)  
**Purpose**: Author the full DDL spec + Pinecone namespace definition + `pinecone_query_audit` BQ table spec for the verbatim-substrate-pivot. This is the foundational schema document that all subsequent units (U7 amendment spec, U9 backfill spec) depend on before applying to production.

**File allowlist**: `reports/conference-transcripts-bq-pinecone-schema.md` (single new file)

**4-criterion evaluation**:
1. ✅ Bounded blast radius — single new file in `reports/`; zero production state touched
2. ✅ Acceptance signal — `grep -c "CREATE TABLE\|namespace\|pinecone_query_audit" reports/conference-transcripts-bq-pinecone-schema.md` returns ≥3; file is non-empty and well-formed markdown
3. ✅ Decision-free interior — schema shape prescribed in `reports/we-want-to-plan-modular-lollipop.md` §Critical Files + plan constraints (partitioning, clustering, K2 `client_slug` as bridge column per ADR-0002 ref, indefinite retention, DSAR tombstone)
4. ✅ Operator-gated at boundaries only — spec authoring only; live DDL apply is a separate gate requiring sb-preflight-receipts

**Key constraints from plan**:
- `conference_transcripts` BQ table: partitioned + clustered; indefinite retention (`partition_expiration IS NULL`); DSAR via soft-delete tombstone + content-hash legal hold
- `caio-engagements-transcripts` Pinecone namespace: separate from existing `caio-engagements` (summary namespace); semantic-search cache, re-indexable from BQ
- `pinecone_query_audit` BQ table: R7 P13 substitute for tier-level audit; queryable from BQ; per-query rows with `client_slug` + namespace + query_hash
- `client_slug` column: **bridge column** in `conference_transcripts`; Wave 3 migration to `lens_decisions` planned per ADR-0002; K2 rule: explicit authz fact, never inferred from domain_key
- Pattern reuse: BQ partitioning/clustering from `reports/p2-bq-ddl-tables.sql:28,47,66`
- Pinecone ID format: `<conf_id>_<chunk_seq:04d>` (extended from Krez Phase 1 `manual_<file_id>_<content_hash>`)
