# 04-selection — Run `20260525-1829-717c`

**consensus-auto-selected** — G2.5 not fired.

---

## G2.5 fire check result

The `⚠ conflict` row in `03-merge.md` (ACCEPTANCE SIGNAL supplementary terms) is a **complement conflict**, not an incompatible-design conflict:
- All 3 agents recommend `ship-with-caveat` (unanimous)
- All 3 agents agree on blast radius (single file)
- The conflict is purely on which supplementary grep terms to require — additive, not contradictory
- All three supplementary requirements are satisfiable by writing the spec to include all caveat content, which is fully decision-free given prior ADRs

No operator pick is needed between competing designs. Advancing to dry-run.

---

## Selected design

Write `reports/wf11-verbatim-ingest-amendment-spec.md` as a comprehensive single-file spec covering all three supplementary planes from the fan-out:

**Required sections:**
1. Overview + trigger shape (webhook on Meet-ended event, not cron)
2. Node X1–X7 sequence with per-node inputs/outputs/n8n-type/failure-handling
3. Security Contract: K2 at X4/X6 (`client_slug` ONLY — `domain_key` forbidden as authz), DSAR cascade (Pinecone delete by `content_hash` when BQ `deleted_at` tombstone fires)
4. Data contracts: `chunk_id` = `{conference_id}_{chunk_seq:04d}`, `content_hash` = SHA-256 of UTF-8 normalized text, Pinecone metadata schema (field names + types)
5. Failure modes: X1 retry/backoff, X2 absent-zone guard, X4/X6 partial-write divergence, X7 re-drive logic
6. X7 reconciliation assertion: BQ `COUNT(*) WHERE conference_id=X` vs Pinecone fetch by `chunk_id` prefix
7. References: SOP Deviation #11, ADR-0002

**Compound acceptance signal:**
- `grep -c "metadata\.text\|chunk_seq\|content_hash\|K2\|client_slug"` ≥5
- `grep -c "DSAR\|tombstone"` ≥2
- `grep -c "retry\|backoff\|reconcil"` ≥3
- `grep "chunk_id"` ≥1
- `grep "SHA-256"` ≥1
