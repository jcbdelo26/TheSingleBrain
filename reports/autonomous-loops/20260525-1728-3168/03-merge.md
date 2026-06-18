# 03-merge — Run `20260525-1728-3168`

Candidate: U8a — `reports/conference-transcripts-bq-pinecone-schema.md`  
Sub-agents: 3 | Conflicts: 0 | Over-cap: 0

---

## Merge table

| Dimension | Sub-agent 1 (Security/Compliance) | Sub-agent 2 (Idempotency/Ops) | Sub-agent 3 (Schema Evolution) |
|---|---|---|---|
| **SOLUTION angle** | DSAR tombstone paired with Pinecone delete; `pii_fields_inventory`; SHA-256 non-reversible `query_hash` | `backfill_state` column (`pending`/`indexed`/`tombstoned`); `content_hash` dedup key; delete-by-prefix before re-index | Self-obsolescence section; Wave 3 migration contract for `client_slug` + Pinecone ID re-keying |
| **RISKS (1)** | BQ tombstone without paired Pinecone delete = DSAR erasure gap | `backfill_state` write-contention hotspot under parallel workers | `client_slug` bridge column silently becomes join key before Wave 3 migration |
| **RISKS (2)** | `query_hash` re-identification risk via namespace+client_slug if hash is reversible | Stale phantom vectors if `chunk_seq` numbering changes between re-chunking runs | No deterministic re-keying path for Pinecone IDs if namespace is merged/split in Wave 3 |
| **BLAST RADIUS** | `reports/conference-transcripts-bq-pinecone-schema.md` only | `reports/conference-transcripts-bq-pinecone-schema.md` only | `reports/conference-transcripts-bq-pinecone-schema.md` only |
| **BASE ACCEPTANCE SIGNAL** | `grep -c "CREATE TABLE\|namespace\|pinecone_query_audit" ≥ 3` | `grep -c "CREATE TABLE\|namespace\|pinecone_query_audit" ≥ 3` | `grep -c "CREATE TABLE\|namespace\|pinecone_query_audit" ≥ 3` |
| **ADDITIONAL SIGNAL** | `grep -c "dsar\|legal_hold\|pii" ≥ 3` | `grep -c "backfill_state\|content_hash\|chunk_seq" ≥ 3` | `grep -c "Wave 3\|migration\|obsolescence" ≥ 2` |
| **RECOMMENDATION** | ship-with-caveat | ship-with-caveat | ship-with-caveat |

---

## Conflict analysis

No `⚠ conflict` rows — all 3 sub-agents agree on:
- BLAST RADIUS (identical)
- Base ACCEPTANCE SIGNAL (identical)
- RECOMMENDATION (unanimous `ship-with-caveat`)

The 3 caveats are **additive** (not contradictory): DSAR erasure completeness + idempotency contract + Wave 3 migration contract. All 3 can be incorporated into a single design without conflict.

**G2.5 does NOT fire** — consensus auto-select proceeds.

---

## Consensus design (to carry into 04-selection.md)

Author `reports/conference-transcripts-bq-pinecone-schema.md` incorporating all 3 caveat requirements:

1. **DSAR completeness** — spec includes a note that BQ tombstone MUST trigger paired Pinecone vector delete by `conf_id` prefix; `pinecone_query_audit.query_hash` is non-reversible SHA-256 with no plaintext stored
2. **Idempotency contract** — `backfill_state` enum column (`pending`/`indexed`/`tombstoned`) + `content_hash` dedup key + delete-by-prefix safety contract for re-index runs; per-`conf_id` advisory lock requirement noted
3. **Wave 3 migration contract** — self-obsolescence section documenting `client_slug` promotion trigger + Pinecone ID re-keying procedure; `client_slug` must not be used as a join key outside explicit authz paths
