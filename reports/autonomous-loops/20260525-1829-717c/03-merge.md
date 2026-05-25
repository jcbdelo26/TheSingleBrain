# 03-merge — Run `20260525-1829-717c`

Candidate: C3 — U7 WF-11 Verbatim Ingest Amendment Spec  
Fan-out: 3 sub-agents (security / operational / completeness angles)

---

## Merge table

| Dimension | Sub-agent 1 (Security) | Sub-agent 2 (Operational) | Sub-agent 3 (Completeness) | Conflict? |
|---|---|---|---|---|
| **SOLUTION angle** | Dedicated "Security Contract" section — K2 enforcement + DSAR cascade explicit | Explicit failure-handling clauses for each node (retry, absent-zone, partial-write) | Concrete chunk_id format + SHA-256 canonicalization + explicit Pinecone metadata schema | Complementary — no conflict |
| **BLAST RADIUS** | `reports/wf11-verbatim-ingest-amendment-spec.md` only | `reports/wf11-verbatim-ingest-amendment-spec.md` only | `reports/wf11-verbatim-ingest-amendment-spec.md` only | ✅ Consensus |
| **ACCEPTANCE SIGNAL (base)** | grep ≥5 required terms PLUS grep ≥2 for `DSAR\|tombstone\|cascade` | grep ≥9 (required 5 + operational 4: retry, backoff, reconcil, absent-transcript) | grep ≥5 required terms PLUS grep for `chunk_id` definition + `SHA-256` | ⚠ conflict — agents disagree on the minimum grep count and which supplementary terms to require |
| **RECOMMENDATION** | ship-with-caveat | ship-with-caveat | ship-with-caveat | ✅ Consensus |
| **Top risk #1** | K2 gap: domain_key short-circuit at X4/X6 insert | X1 race condition: Drive file not visible 30-120s after Meet ends | X7 reconciliation under-specified: ambiguous which BQ query vs Pinecone endpoint | Complementary — different risk planes |
| **Top risk #2** | DSAR cascade: Pinecone records must be deleted by content_hash when BQ row tombstoned | X4/X6 partial-write divergence: BQ success + Pinecone failure leaves stores out of sync | metadata.text field name collision: spec must forbid raw embeddings in metadata | Complementary — different risk planes |

---

## Conflict analysis

### ⚠ conflict — ACCEPTANCE SIGNAL supplementary terms

The three agents agree on the base 5-term grep (`metadata\.text\|chunk_seq\|content_hash\|K2\|client_slug`). They diverge on what **additional** terms to require:

| Agent | Supplementary requirement |
|---|---|
| 1 (Security) | `grep -c "DSAR\|tombstone\|cascade"` ≥2 |
| 2 (Operational) | `grep -c "retry\|backoff\|reconcil\|absent.*transcript"` ≥4 |
| 3 (Completeness) | `grep` for `chunk_id` definition + `SHA-256` both present |

These are not contradictory — they are additive demands on the spec's content. All three acceptance signals can be AND-ed into a compound signal without operator adjudication needed. This is a **complement conflict** (each agent is right about its own plane) rather than a **design conflict** (contradictory proposals for the same element).

**G2.5 assessment**: The conflict is on supplementary acceptance-signal terms only, not on BLAST RADIUS, RECOMMENDATION, or the core spec approach. All 3 agents recommend `ship-with-caveat` and agree the file touches only the single allowlisted path. The conflict does NOT require operator pick between incompatible designs — it requires the spec to include content satisfying all three planes. This qualifies as a **complement conflict** that can be resolved by writing the spec to include all caveat items (K2 + DSAR cascade + retry/absent-zone + chunk_id + SHA-256), which is purely mechanical and decision-free.

**G2.5 fire check**: The spec's 4-criterion criterion 3 (decision-free interior) holds because all three caveats are fully specified by prior ADRs + plan sections:
- K2 enforcement: ADR-0002 §Confidentiality + U8b spec (already on branch)
- DSAR cascade: ADR-0002 Consequence §2 ("R7 P9-P13 extended to verbatim") + U5 rules
- Retry / absent-zone: U7 plan section states "webhook-driven, not cron-polled" and X7 reconciliation is explicitly described
- chunk_id format: U8a spec `{conf_id}_{chunk_seq:04d}` + content_hash SHA-256 canonicalization documented

All caveat resolutions are look-up-and-transcribe, not policy invention.

**Conclusion**: consensus design — write the spec to include all three supplementary planes. G2.5 does NOT fire (no incompatible designs; single compound acceptance signal). Auto-select the consensus design.

---

## Consensus design

Write `reports/wf11-verbatim-ingest-amendment-spec.md` as a single spec file covering:

**Required structural sections:**
1. Overview + trigger shape (webhook on Meet-ended event)
2. Node X1–X7 sequence with per-node: inputs, outputs, n8n node type, failure handling
3. Security Contract: K2 enforcement at X4/X6 (client_slug ONLY — domain_key forbidden), DSAR cascade (Pinecone delete by content_hash when BQ tombstone fires)
4. Data contracts: chunk_id format (`{conference_id}_{chunk_seq:04d}`), content_hash canonicalization (SHA-256 of UTF-8 normalized text), Pinecone metadata schema (field names + types; text string in `metadata.text`, NOT raw embeddings)
5. Failure modes: X1 retry/backoff for Drive race, X2 absent-zone guard, X4/X6 partial-write divergence handling, X7 re-drive logic
6. Acceptance signal + reconciliation assertion (X7: BQ COUNT(*) WHERE conference_id=X vs Pinecone fetch by chunk_id prefix)
7. ADR/SOP references: SOP Deviation #11, ADR-0002

**Compound acceptance signal (all must pass):**
- `grep -c "metadata\.text\|chunk_seq\|content_hash\|K2\|client_slug" ...` ≥5
- `grep -c "DSAR\|tombstone" ...` ≥2
- `grep -c "retry\|backoff\|reconcil" ...` ≥3
- `grep "chunk_id" ...` returns ≥1 match
- `grep "SHA-256" ...` returns ≥1 match
