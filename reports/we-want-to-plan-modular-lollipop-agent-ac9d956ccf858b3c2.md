# Promotion-Path Mechanics Lens — Historical-Reclaim Mechanism

**Slug**: `we-want-to-plan-modular-lollipop-agent-ac9d956ccf858b3c2`
**Lens**: Promotion-Path Mechanics (4-of-4 parallel)
**Authored**: 2026-05-24
**Mode**: read-only research; plan-mode harness
**Scope**: thread verbatim chunks into already-promoted records WITHOUT breaking summary chunks, K2, or Hermes citations.

---

## 1. Existing Promotion Semantics

**WF-11b-Promote** is a SEPARATE workflow (`90AxnfJckVb1X2Z1`, 18 nodes, LIVE 2026-05-08) — NOT a node-14 inside WF-11. Per `docs/SingleBrain_Handoff_2026_05_23.md:98`.

The v5 (`reports/krez-transcript-summary-ingest-workflow-v5.md`) ingest semantics establish the namespace transition:

- **Ingest (v5 line 30, 43, 369, 419)**: records land in `caio-pending-review` with `processing_status='embedded'`. Explicitly: "Does NOT enter `caio-engagements` — content lands in `caio-pending-review` until PM Promote (manual gate, separate workflow)" (line 43).
- **Promote (WF-11b-Promote)**: PM-gated transition that re-namespaces `caio-pending-review → caio-engagements` in Pinecone and flips `processing_status` to `promoted` in BQ `conference_ledger`. This is the operator-visible state that `lollipop` plan's reclaim mechanism must NOT disturb.

**Implication for reclaim**: a "promoted" record means (a) one summary chunk exists in Pinecone `caio-engagements` and (b) `conference_ledger.processing_status='promoted'`. Drive verbatim Doc is ephemeral (8-month TTL — the entire driver of the lollipop pivot).

## 2. Additive-Write Feasibility (HIGH-CONFIDENCE YES)

The plan's `caio-engagements-transcripts` is **a separate Pinecone namespace** from `caio-engagements` (lollipop line 37, 875–876: "kept additive, not replaced"). Cross-namespace writes do not collide.

Per U7 spec (lollipop line 167), X1–X7 inject AFTER WF-11 Node 10 (Drive copy complete) and BEFORE WF-11 Node 14 (promote gate) — preserving `matched_direct` routing. For **already-promoted historical records**, X1–X7 cannot fire in-line because Node 14 has already executed and conference_ledger row is in terminal `promoted` state.

**Verdict**: verbatim chunks can be added to `caio-engagements-transcripts` for promoted conferences WITHOUT re-firing promotion-state, WITHOUT touching `caio-engagements` summary, and WITHOUT modifying `conference_ledger.processing_status`. The promotion-state machine is orthogonal to verbatim substrate writes — these are two namespaces and two BQ tables.

## 3. Idempotency Contract for Reclaim

Per U8 (lollipop line 194): BQ uses `MERGE` keyed on `chunk_id`, content_hash detects drift → quarantine `error_class=content_hash_drift`. This covers re-runs of the SAME conference (re-extraction, retry) but NOT the historical-reclaim-vs-forward-ingest collision case.

**Recommended 3-probe RED-on-mutation gate** (per `feedback_red_on_mutation_preflight.md`):
- **Probe R1 (downstream-consumer)**: query `hermes_citation_resolver_map` for `resolved_chunk_id LIKE '<conference_id>_%'` — if any row exists, Hermes is already citing chunks for this conference → STOP (reclaim already ran, or forward-ingest beat us).
- **Probe R2 (BQ canonical)**: `SELECT COUNT(*) FROM conference_transcripts WHERE conference_id=? AND zone='verbatim_transcript'` → if > 0, verbatim already present → STOP.
- **Probe R3 (Pinecone alternate-namespace)**: `vectors/fetch ids=['<conf_id>_0001']` against `caio-engagements-transcripts` → if non-empty, Pinecone already has → STOP.
- All three RED → PROCEED with reclaim apply.

**Idempotency key**: `chunk_id = <conference_id>_<chunk_seq:04d>` is sufficient because chunk_seq is deterministic from the U8 chunking algorithm + content_hash detects drift if the source Doc changed between probes.

U8's existing MERGE-with-content_hash-drift-quarantine **does cover** historical reclaim — `chunk_id` collision behavior is identical whether the writer is forward-ingest X4 or reclaim S3 (see §6). No separate idempotency mechanism needed.

## 4. Hermes Citation Contract for Reclaimed Records

Pre-lollipop, Hermes cited the summary chunk in `caio-engagements` (one record per meeting). Post-lollipop, U10 resolver α/β/γ phases (lollipop lines 264–276) introduce `hermes_citation_resolver_map` mapping legacy citations → new `chunk_id`s.

**For reclaimed historical records**: when verbatim chunks land in `caio-engagements-transcripts`, U10 resolver-map needs new rows mapping each meeting's summary-only legacy citation to the NEW verbatim `chunk_id`s now available. U10 line 269 already specifies the resolver-map is "Maintained by U9 backfill workflow as each meeting ingests." This is correct but assumes U9 owns the row-write; the reclaim mechanism must also fire the resolver-map write or U10's α→β cutover gate (80% historical coverage) will never advance.

**Recommendation**: reclaim S4 (see §6) explicitly populates `hermes_citation_resolver_map` rows on a per-conference basis with `resolved_at=NOW()` and tombstone-reason NULL. Krez Phase 1 records (per U8 line 200) are explicitly out-of-scope for reclaim — they predate verbatim substrate and resolver renders `[citation unavailable: source_pre_dates_verbatim_substrate]`.

## 5. WF-Verbatim-Reclaim-Historical Provenance Pattern

Per Charter line 72 (manual recovery): `source_workflow='WF-11b-Promote-Recovery-<source>'` preserves provenance for human-curated recoveries. Same discipline should apply to reclaim.

**Recommendation**:
- New writes from reclaim use `source_workflow='WF-Verbatim-Reclaim-Historical-<batch_id>'` written to `conference_transcripts.source_workflow` (NOT `conference_ledger.source_workflow` — that column already records the original ingest provenance and MUST NOT be overwritten; doing so would erase the original ingest audit trail).
- This requires adding `source_workflow STRING NOT NULL` to U8's `conference_transcripts` DDL (currently NOT enumerated in U8 column list at lollipop line 173). Audit-trail surface for U8 schema spec — should be added as a Codex Code-Quality follow-on.
- No new `verbatim_ingest_provenance` column needed; `conference_transcripts.source_workflow` per-row is the right grain (each chunk knows whether it came from forward-ingest, backfill, or reclaim).

## 6. Recommended 5-Step Historical-Reclaim Mechanism

**S1 — Inventory promoted-without-verbatim** (read-only):
```sql
SELECT cl.conference_id, cl.meeting_date, cl.client_slug, cl.processing_status
FROM `caio-engagements.conference_ledger` cl
LEFT JOIN (
  SELECT DISTINCT conference_id
  FROM `caio-engagements.conference_transcripts`
  WHERE zone='verbatim_transcript' AND deleted_at IS NULL
) ct USING (conference_id)
WHERE cl.processing_status='promoted'
  AND ct.conference_id IS NULL
  AND cl.deleted_at IS NULL
ORDER BY cl.meeting_date ASC  -- oldest first = closest to TTL
```

**S2 — Drive reachability probe** (Lens 2 audit consumer): `files.get(fileId, fields='id,trashed,modifiedTime')` per record. Reachable → proceed; 404 → quarantine `error_class=drive_404_reclaim_irrecoverable`.

**S3 — Reclaim-mode X1–X7 fire**: invoke the same X1–X7 node sequence (U7) in `?mode=reclaim` parameter, which:
- Skips X4-companion `conference_ledger` insert (record already exists, `processing_status='promoted'` MUST NOT regress).
- Sets `source_workflow='WF-Verbatim-Reclaim-Historical-<batch_id>'` on `conference_transcripts` writes.
- Writes verbatim chunks to `caio-engagements-transcripts` Pinecone namespace (additive — does not touch `caio-engagements` summary).
- 3-probe RED-on-mutation gate (§3) fires BEFORE any write.

**S4 — Resolver-map population**: for each reclaimed conference, insert rows to `hermes_citation_resolver_map`:
- legacy_drive_url=`<original Drive Doc URL from conference_ledger>`
- resolved_chunk_id per new chunk
- resolved_at=NOW()
- tombstone_reason=NULL

**S5 — Reconciliation receipts**: emit per-conference JSON to `active/verification/reclaim-receipts/<conference_id>.json` containing: 3-probe outcomes, BQ MERGE row count, Pinecone upsert count, X7 reconciliation diff, resolver-map row count, source_workflow stamp. Receipts pattern matches `sb-preflight-receipts` skill output shape for operator audit.

## Cross-References

- v5 namespace semantics: `reports/krez-transcript-summary-ingest-workflow-v5.md:28,30,43,369,419`
- Lollipop U7/U8/U10 specs: `reports/we-want-to-plan-modular-lollipop.md:62,167,170-202,251-279`
- WF-11b-Promote workflow ID: `docs/SingleBrain_Handoff_2026_05_23.md:98`
- Recovery provenance pattern: `docs/SingleBrain_Substrate_Charter_v0.md:72`
- RED-on-mutation gate: memory `feedback_red_on_mutation_preflight.md`

## Open Questions for Operator

1. Should reclaim S3 include the affirmative-US classification gate (U17) — i.e., reclaim deferred-set conferences only after counsel sign-off? **Recommendation: YES** — reclaim is structurally identical to U9 backfill from a compliance posture, and U17 line 369 already gates backfill on US-classification. Reclaim should inherit.
2. Does `conference_transcripts.source_workflow` need to be added to U8 DDL (currently missing)? **Recommendation: YES** — audit-trail discipline.
3. Should reclaim be a fourth `?mode=` on U9 backfill workflow, or a separate cloned workflow? **Recommendation: fold into U9** as `?mode=reclaim_historical` — same SA-JWT clone-template (`9HBb8qpLat1hdVnL`), shares priority-score formula, telemetry hooks, and quarantine table. Avoids duplication; Pre-build Gate Q3 ("more than one asker?") arguably fails for a separate workflow.
