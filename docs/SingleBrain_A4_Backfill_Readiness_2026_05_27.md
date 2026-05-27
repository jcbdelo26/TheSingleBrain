# A4 Backfill Readiness — "Can Hermes Pull Workshop History?"

**Date**: 2026-05-27
**Author**: Opus 4.7 (read-only assessment; no SoT writes, no production mutation)
**Scope**: A4 = `velvet-harbor-falcon` = the `WF-Verbatim-Backfill` build whose `?mode=reclaim_historical` sub-mode is the **only** mechanism that routes *previously-promoted* meeting artifacts into the verbatim substrate (BQ `conference_transcripts` + Pinecone `caio-engagements-transcripts`).
**Why this doc exists**: The Hermes use case "immediately pull transcript summary from BigQuery + Pinecone retrieval for **workshop history**" depends on historical meetings being in the verbatim store. Forward-ingest (A3) only captures *new* meetings. **A4 is the historical-workshop enabler** — and it is the last, largest, most-chained unit in Wave A. This doc states what must be true before it can fire, with the empirical gaps that can be closed independently *now* to de-risk the eventual build.

> **One-line verdict**: A4 is **SPEC-ONLY, pre-stage v1, structurally last in Wave A**. It cannot fire until A1 + A2 + A3 all apply (all currently ⛔ BLOCKED) plus two governance gates (`/batch` S1, Round 5 `matched_direct`). **But** ~6 of its empirical prerequisites (population sizing, Pinecone-ID-format probe, OpenAI/Pinecone/Drive quota baselines, `client_slug`-on-historical-records check) are **decoupled from the apply chain and can be closed today** via read-only probes — doing so removes the only *unbounded-uncertainty* risk from the eventual backfill.

---

## 1 · Where A4 sits in the critical path

```
   [governance gates — operator-authz'd]
   S1 (/batch Phase 2)  ──┐
   Round 5 matched_direct ─┤
                          ▼
   A1 brisk-clover-fjord ──┐   (BQ DDL: quarantine + reachability_audit)
   A2 radiant-meadow-bison ┤   (BQ DDL: conference_transcripts + audit tables)  ← fire-prep GREEN, NOT FIRED
                          ▼
   A3 lustrous-cascade-otter   (WF-11 X1-X7 splice — NEW meetings get verbatim)
                          ▼
   A4 velvet-harbor-falcon     (WF-Verbatim-Backfill — HISTORICAL workshops reclaimed)  ◀── THIS DOC
                          ▼
   U10 resolver-map populated → Hermes can cite + hydrate workshop history
```

A4's own plan states it plainly (`velvet-harbor-falcon.md` §2): *"this plan's fire-day is the LAST in the Wave A apply-sequence by construction."* Minimum critical path: **S1+Round5 close → A1 fire → A3 fire → A4 fire** (A2 parallelizes with A1).

**Implication for Hermes**: even after A2+A3 land and forward-ingest is live, the verbatim store will contain **only meetings recorded after A3's fire-date**. Every workshop before that date stays summary-only (citation tombstone `migration_pending`) **until A4 reclaims it** — and only if that workshop's Drive Doc is still inside its 180-day TTL window when A4 runs.

---

## 2 · Readiness ledger — A4's 26 prerequisites, triaged for the Hermes-history goal

A4's plan enumerates 26 rows. This assessment re-buckets them by **what blocks vs what can be pre-closed now**, against the operator's actual goal.

### Bucket A — HARD upstream blockers (cannot pre-close; gated on other applies / authz)

| A4 row | Blocker | State | Owner |
|---|---|---|---|
| 9 | `/batch` Phase 2 S1 (HARD for n8n slices; **no SOP-deviation override** per KI-1) | ⛔ GATE OPEN | Josh |
| 10 | Round 5 `matched_direct` induced-test (G-A criterion 2) | ⛔ BLOCKED (spec DRAFT) | Josh + Claude |
| 11 | A1 (`brisk-clover-fjord`) applied — quarantine + reachability_audit tables exist | ⛔ BLOCKED (pre-stage v2) | Josh + Claude |
| 12 | A2 (`radiant-meadow-bison`) applied — `conference_transcripts` exists | ⛔ BLOCKED (fire-prep GREEN, not fired) | Josh + Claude |
| 13 | A3 (`lustrous-cascade-otter`) applied — WF-11 X1-X7 production-validated | ⛔ BLOCKED (chained on A2 + Round 5) | Josh + Claude |

These five are the genuine gate. Nothing about A4 can fire until they clear, in order. There is no shortcut — the backfill *clones the X1-X7 pattern A3 establishes on live WF-11*, so A3 must be production-validated first (KI-3).

### Bucket B — Empirical unknowns that are **decoupled and pre-closable NOW** (the de-risking opportunity)

These are read-only probes. None mutates production. Closing them now means A4's eventual fire-prep is not gated on discovery work, and — more importantly — it surfaces whether the historical reclaim is even *sized* the way the plan assumes.

| A4 row | Unknown | Probe (read-only) | Why it matters to Hermes-history |
|---|---|---|---|
| (plan §U9 P-Probe-A) | **Historical population count** — how many promoted meetings lack verbatim? | `SELECT processing_status, recording_file_id IS NULL AS no_drive_doc, COUNT(*), MIN/MAX(meeting_date) FROM conference_ledger GROUP BY 1,2` | Sizes the workshop-history corpus Hermes will eventually see. If most historical Docs are already past 180-day TTL, the reclaimable set is *smaller than the promoted set* — Hermes history will have permanent gaps regardless of A4. **This is the single most decision-relevant unknown.** |
| (plan §U9 P-Probe-B) | **Namespace state** — record counts per namespace | `SELECT pinecone_namespace, COUNT(*), SUM(ARRAY_LENGTH(pinecone_record_ids)) FROM conference_ledger WHERE processing_status='promoted' GROUP BY 1` | Confirms today's promoted chunks all live in `caio-engagements` (summary) and the verbatim namespace is empty. (P-Probe-B already ran 2026-05-24 per agent finding — **re-confirm at fire-prep**.) |
| 21 (LU1) | **OpenAI rate-limit tier** of project API key | `/v1/embeddings` 1-token smoke + tier check | If Tier 1, bulk reclaim of a large historical set risks 500K-TPM breach concurrent with WF-11 forward-ingest (KI-7). Affects how long the full history takes to become Hermes-visible. |
| 20 (LU2) | **Pinecone QPS headroom** under bulk upsert | `describe_index_stats` + static tier docs | Bulk X6 upsert during reclaim may exceed namespace QPS (KI-8); determines safe batch sizing. |
| 22 (LU3) | **Drive API quota baseline** | `files.get` probe-only fast-lane (`?mode=probe-only`, ~8-10 min for full inventory) | The reclaim races the 180-day TTL; Drive quota interaction with concurrent WF-11 load (KI-4) sets the achievable reclaim throughput → how fast workshop history fills in. |
| (plan §U9 line 362) | **`client_slug` presence on historical records** | Pinecone sample `fetch` on `caio-engagements` records | K2 authz keys on `client_slug`. If historical records lack it (Krez Fix E named 7 alias fields, none was `client_slug`), a populate-pass is needed **before** Hermes K2 gates can authorize reads of that history. **Directly blocks Hermes retrieval even after reclaim.** |
| (plan §U9 line 360) | **WF-11 summary-chunk Pinecone ID format** | `describe_index_stats` + sample `fetch` on `caio-engagements` | The U10 resolver must bridge old summary-IDs ↔ new verbatim `chunk_id`s. Format is "NOT empirically documented anywhere in the repo." Without it, the α→β cutover gate (S4) can't map citations. |

### Bucket C — Fire-prep mechanics (run at A4 fire-time; not pre-closable, low risk)

Rows 15–19, 23–25: `sb-preflight-receipts` 9/9, SA-JWT scaffold re-probe + dual-scope (BigQuery **and** Drive) mint, IAM `testIamPermissions`, `caio-engagements-transcripts` namespace + `pinecone-n8n-rw-2` cred smoke, `validate_node` R3 on ≥12 nodes, `n8n_list_workflows` name-collision probe, errorWorkflow wiring. These are the standard one-shot-fire checklist; they ride the existing `radiant-meadow-bison` fire-prep precedent.

### Bucket D — Graceful-degradable / deferred (not a blocker)

- Row 26 / KI-5: **U10 `hermes_citation_resolver_map`** — if absent at A4 fire, S4 no-ops with `hermes_resolver_status=deferred`; operator runs a U10 retro-pass later. A4 *fires fine without U10*, but **Hermes citation resolution stays incomplete until the retro-pass runs** — flag this for the Hermes-history goal specifically (a reclaimed chunk exists in BQ/Pinecone but its legacy-citation bridge is unmapped).
- KI-15: **DPP-discipline ADR** 2nd-asker question — operator decision at fire-prep (Tracker row vs ADR-NNNN); not a hard blocker.

---

## 3 · The two permanent-gap facts Hermes-history must account for

1. **Krez Phase 1 (conf `53dd312108056fb1`, 4 summary chunks)** — *not reclaimable, by design*. Sourced from markdown, not a Meet recording → no Drive verbatim source. Renders as `[citation unavailable: source_pre_dates_verbatim_substrate]` (schema spec § Krez Phase 1 disposition). A4's S1 inventory query explicitly excludes it (`recording_file_id IS NOT NULL`).

2. **TTL-expired Drive Docs** — any promoted workshop whose Gemini Doc passed its 180-day TTL before A4 runs is `error_class=drive_404` / `unreclaimable` (reachability state S4). Workshop history for those meetings is **permanently summary-only**. This is why P-Probe-A's `meeting_date` MIN/MAX matters: it reveals how much of the historical corpus is already past-TTL today.

> **Operator takeaway**: the achievable Hermes workshop-history corpus = (promoted meetings with a Meet recording) − (Krez markdown rows) − (Drive Docs already past 180-day TTL when A4 fires). Every day A4 slips, the third term grows. The *spec'd* mechanism handles all of this correctly; the *clock* is the uncontrolled variable.

---

## 4 · Recommended sequencing (lowest-regret order)

1. **Now (decoupled, read-only, no apply gate)** — run Bucket B probes via a cloned read-only scaffold (`HCzIDsDc6gW9Q2AK` per U9 line 296, or the `?mode=probe-only` fast lane). Closes P-Probe-A/B + LU1/LU2/LU3 + the two ID/`client_slug` flags. **This is the highest-leverage move available today** because it (a) sizes the corpus, (b) reveals the past-TTL erosion already incurred, (c) removes discovery-risk from A4's eventual fire-prep — all without touching the apply chain.
2. **Next (existing handoff next-action)** — fire **A2** (`radiant-meadow-bison`); it's the substrate-existence threshold and already fire-prep GREEN.
3. **Then** — Round 5 `matched_direct` → A1 → A3, per the Wave A sequence.
4. **Last** — A4 fire-prep (Bucket C) + fire. By then Bucket B is closed, so fire-prep is mechanical.
5. **Post-A4** — U10 resolver-map retro-pass (closes KI-5 deferral) so Hermes citations fully resolve against reclaimed history.

---

## 4a · Bucket-B probe results (RUN 2026-05-27T12:57Z — read-only, zero mutation)

Bucket-B probes fired post-A2-ship via two deactivated-after-use clones (BQ: `zo2UO4KTTOnkIg5Q`; Pinecone: `xYhTZAzkVLZXHZBR`). Full receipt: [`active/verification/a4-bucketb-probes-2026-05-27.json`](../active/verification/a4-bucketb-probes-2026-05-27.json). **6 of 7 unknowns CLOSED**; LU1/LU2 moot-by-sizing; LU3 deferred to fire-prep.

| Probe | Result | Decision impact |
|---|---|---|
| **P-Probe-A** population | GREEN | A4 scope = `promoted` + `recording_file_id IS NOT NULL` = **35 ledger rows** (large `discovered`/`recording_fetched`/`exempt` buckets are pre-promotion, out of scope) |
| **S1 reclaimable size** | **35 rows** (fewer distinct conferences — dup ledger rows seen) | Corpus is **tiny**, not the spec's ~500. A4 reclaim is a ~$0.02 single-batch op |
| **TTL exposure** | **0 past-TTL; all 35 `gt_30d`** | No erosion today; first TTL fire ≈ **2026-10-13**. A4 has runway; clock starts mid-Oct 2026 |
| **P-Probe-B** namespace | GREEN | All 35 in `caio-engagements` (summary). Verbatim ns `caio-engagements-transcripts` **ABSENT** (uncreated). Index `single-brain`, dim 1536, 1248 total vectors (1235 in caio-engagements > 35 ledger-Meet set — namespace includes non-Meet ingest) |
| **Summary-chunk ID format** (Lens-1) | **CLOSED** | = **Drive fileId, 33-char** (WF-11 Node 17 sets `id=fileId`). U10 resolver needs an explicit `conference_id` join (summary fileId → ledger.recording_file_id → conference_id → verbatim `<conf_id>_NNNN`), NOT a derivable mapping |
| **`client_slug` presence** (Lens-1) | **CLOSED — ABSENT (hard finding)** | Promoted records carry `sb_category`/`sensitivity`/`meeting_cluster_id` but **no `client_slug`**. A populate-pass is a **HARD prerequisite for Hermes K2 reads** of reclaimed history — blocks Hermes even after A4 reclaim |
| LU1 OpenAI tier / LU2 Pinecone QPS | **MOOT-BY-SIZING** | At 35 records, single-batch; KI-7/KI-8 bulk-rate-limit regimes do not apply |
| LU3 Drive quota | DEFERRED (low-risk) | ~35×1s files.get sweep ≈ 35s; run at A4 fire-prep with the dual-scope SA-JWT mint |

**Net effect on A4 readiness**: discovery/sizing risk is **eliminated** — A4's eventual fire-prep is now mechanical (Bucket C). The single NEW item surfaced is the **`client_slug` populate-pass** (a decision item for Hermes authz, not a discovery item) — the existing summary chunks stay `client_slug`-less unless separately backfilled.

---

## 5 · Cross-references

- A4 apply-plan: [reports/velvet-harbor-falcon.md](../reports/velvet-harbor-falcon.md)
- U9 backfill spec (authoritative): [reports/wf-verbatim-backfill-workflow-spec.md](../reports/wf-verbatim-backfill-workflow-spec.md)
- Canonical plan §U9: [reports/we-want-to-plan-modular-lollipop.md](../reports/we-want-to-plan-modular-lollipop.md) (lines 245–363)
- U8a schema (Krez disposition + Path α): [reports/conference-transcripts-bq-pinecone-schema.md](../reports/conference-transcripts-bq-pinecone-schema.md)
- A2 sibling: [reports/radiant-meadow-bison.md](../reports/radiant-meadow-bison.md)
- Hermes merge-readiness (cross-repo): `E:\HITL OPS\agents-rnd\council-calls\HERMES_MERGE_READINESS_HANDOFF.md`
- Latest handoff: [docs/SingleBrain_Handoff_2026_05_27_a2_fireprep_green_hermes_assessment.md](SingleBrain_Handoff_2026_05_27_a2_fireprep_green_hermes_assessment.md)

---

## Provenance

Read-only assessment, 2026-05-27, Opus 4.7. Grounded in 2 parallel read-only ground-truth sub-agents (applied-vs-spec verification + orchestration-tree snapshot) + direct read of `velvet-harbor-falcon.md`, the U8a schema spec, and the modular-lollipop §U9 mechanism. No source-of-truth doc was mutated; no production state touched. Not committed by this session unless operator runs the commit sequence.
