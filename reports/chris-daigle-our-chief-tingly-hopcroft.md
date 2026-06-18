> ⚠️ HISTORICAL PRE-FIRE ARTIFACT — Krez Phase 1 ingest landed 2026-05-06 / 2026-05-07; recovered via Fix A + Fix E. Superseded by [Deviation #7](../docs/SingleBrain_SOP_Deviations.md) + [Handoff 2026-05-07](../docs/SingleBrain_Handoff_2026_05_07.md) for current state. **Do not execute or copy as current runbook** — known-stale internal checklists/status lines remain intentionally preserved for forensic / replay context.

# Krez Group In-Person Meeting — Transcript Ingest Plan

**Plan kind**: Hybrid (Lane B today, Lane C next sprint) — *non-Meet manual ingest, first occurrence; **summary-embed approach** (raw transcripts stay in Drive)*
**Status**: DRAFT v5 — pre R2 / R3 / R7 / synthetic-fire. v5 = architectural pivot from chunked-content to summary-embed, after Codex `co-validate` adversarial review (2026-05-07) converged with parallel Claude review on the same Best Simplification recommendation. **The chunked-content approach (v4) is superseded** but its corrections-history is preserved below for audit trail.
**Branch**: `feature/wf-11-meet-recording-sync` (existing; do not branch off)
**Date drafted**: 2026-05-06
**Trigger**: User request — Chris Daigle (CEO) had an in-person meeting with **Krez Group**; transcripts placed manually in Drive folder [`1dMLHhlUJkIqWq7fcb0ggiA45ucX00Utc`](https://drive.google.com/drive/folders/1dMLHhlUJkIqWq7fcb0ggiA45ucX00Utc).

## Architecture-pivot corrections (v4 → v5, 2026-05-07) — SUPERSEDES v4 CHUNKING APPROACH

Folded in after Codex `co-validate` adversarial review (thread `019dfe1d-2dc4-7c73-a9b6-c61779076e64`) + parallel Claude independent review. **Both reviewers independently surfaced the same architectural pivot recommendation**: embed LLM-generated summaries (~4 records) instead of chunked raw transcripts (~248 records). User chose this approach via plan-mode AskUserQuestion 2026-05-07.

| # | Severity | Issue | v5 Fix |
|---|---|---|---|
| P1 | ARCHITECTURAL | **Chunking raw transcripts is the wrong first cut.** Both reviewers (Codex #6 "Best Simplification" + Claude parallel review item #5) independently recommended summary-embed. Chunking creates ~248 records with PII content, requires Admin Guide §2/§9/§49/§204 policy override, introduces orphan-vector risk, content-hash idempotency hole, WF-13 dedup dependency, and chunk-token-budget fragility. | **PIVOT to summary-embed**: per file, generate LLM structured summary (~500 tokens covering decisions/action items/participants/key entities), embed the summary, upsert as ONE Pinecone record per file. 4 records total. **Raw transcripts stay in Drive** (preserves §2/§9/§49/§204 invariants — summaries are derivative metadata, not raw content). |
| P2 | BLOCKER | **Write-order creates orphan vectors** (Codex #2). v4 wrote ~248 Pinecone records BEFORE the BQ ledger row. If BQ insert failed after, Pinecone had live transcript chunks with no audit trail. | **Inverted write order**: BQ ledger row inserted FIRST with precomputed Pinecone IDs (`pinecone_record_ids[]` filled from content-hash before Pinecone fires). Then Pinecone upserts. If Pinecone fails after BQ: BQ row references non-existent vectors → **recoverable** (re-run summary+embed step is idempotent on content-hash). Inverse direction is the safer orphan. |
| P3 | BLOCKER | **Pinecone IDs under-versioned for file changes** (Codex #4). v4's `manual_<file_id>_chunk_<idx>` silently overwrites if Drive file changes. Krez files were modified 2026-05-05/06; if operator updates them again, re-fire produces same IDs but different vectors → silent data corruption. | **Content-hash in id**: `manual_<file_id>_<content_hash[0:8]>` (Codex's recommended format, adapted to summary-embed where there's one record per file, not per chunk). If Drive file changes, content_hash changes → new id → no silent overwrite. Old id can be deleted in cleanup. |
| P4 | FLAG | **Governance gap** (Codex #1). v4 had Patricia + Ramona ack at Phase 2 ratification, not Phase 1 fire. Codex argued for pre-fire stakeholder ack on policy override. | **Resolves naturally with summary-embed**: §2/§9/§49/§204 policy is preserved (summaries are metadata-class). SOP Deviation #7 narrows to "out-of-band manual one-shot using existing patterns" rather than "policy override for transcript-content-into-Pinecone." R7 evaluation gate retained but with much narrower scope (summary-as-metadata classification question). Pre-fire stakeholder ack downgraded from "required" to "recommended if R7 surfaces ambiguity." |
| P5 | FLAG | **organizer_email semantics** (Codex #5). Codex argued explicit `domain_key` field should be default, not fallback. | **Override** — using a real Krez attendee email (`jhelmer@krezgroup.com`) is more semantically truthful than synthesizing a routing-only field. v4's fallback shape preserved. (Caveat: Phase 2 WF-14 may revisit when ingesting sources without clear "organizer" — e.g., Otter export.) |
| P6 | FLAG | **Phase 1 too large for "today"** (Codex #7). | **Resolves**: summary-embed approach reduces fire scope to ~30 min instead of ~3-4 hrs. ~4 LLM calls + ~4 embed calls + ~4 Pinecone upserts + 1 BQ row + 1 Slack message. Trivial. |
| P7 | FLAG | **Token-approximation heuristic fragility** (Claude review item a, ~chars/token underestimates dense markdown). | **Dissolves** — summary-embed has no chunking; LLM summary call has its own context window (8K-128K depending on model); embed input is ~500 tokens of summary, well under 8191 limit. |
| P8 | FLAG | **Synthetic-test fire infrastructure undefined** (Claude review item c). | **Spec added in v5 §P1.4**: synthetic-fire uses `session_n=999` to bump conference_id; uses same Pinecone namespace `caio-pending-review` (records distinguishable by id prefix); cleanup query deletes `WHERE source_workflow='Krez-Transcript-Ingest-OneShot' AND meeting_title LIKE '%[synthetic-test]%'`. |
| P9 | FLAG | **WF-13 dedup is also a Krez verification problem** (Claude review item d). | **Dissolves** — 4 records total; even without dedup, queries return at most 4 results per Krez query. No result-explosion problem. WF-13 dedup gate is no longer a Krez prerequisite or verification gate. (Layer-2 v1 owners may still want it for general WF-11 ingestion at scale, but it's truly out of Krez scope now.) |

## Chunking-alignment corrections (v3 → v4, 2026-05-07) — SUPERSEDED BY v5

Folded in after dual Explore-agent review of `head-of-operations-is-gleaming-globe.md`, `here-s-a-thread-that-streamed-wreath.md`, and 9 other sources of truth. **Trigger**: empirical Drive `files.list` probe on 2026-05-06 (exec via `Krez-Folder-Probe-OneShot` workflow `VAoQIelhOhV8NBd7`) revealed Krez transcripts are 66KB-160KB markdown files — exceeding `text-embedding-3-small`'s 8191-token (~32KB) input limit. Naive single-record-per-file embedding would fail or silently truncate. v3's first-pass amendment (1000-token chunks, `${cid}__${file_id}__c${idx}` id format) was made without checking against existing Single Brain conventions; the validation pass surfaced 6 alignment issues.

| # | Severity | Issue | Fix |
|---|---|---|---|
| A1 | BLOCKER | **Chunking convention mismatch with Implementation Plan**. Plan documents WF-02 (Fathom) chunking at lines 144+148 and WF-05 (Drive) at lines 176+179: pattern is `<source>_<external_id>_chunk_<index>` with **500-token chunks + 50-token overlap**, "split on speaker turns / headings/paragraphs first; subdivide if > 500 tokens." v3's amendment used 1000-token chunks + `${cid}__${file_id}__c${idx}` format — fragmenting the convention. | **Match existing Impl Plan convention**: 500-token target chunks, 50-token overlap, paragraph/heading-based recursive split. Record-id format: **`manual_<file_id>_chunk_<index>`** (new `manual` source prefix joins existing `ghl_*` / `fathom_*` / `gdrive_*` family). `conference_id` moves to Pinecone metadata block (not in the id). Phase 2 WF-14 inherits this prefix for all manual-ingest sources. |
| A2 | BLOCKER | **Recalculated record count**: at 500-token chunks, Krez's 4 files (~123K tokens total) → **~248 Pinecone records**, not v3's ~41 estimate. `pinecone_record_ids[]` ARRAY in BQ row carries ~248 entries. Verification checklist's expected-record-count is wrong by ~6×. | All record-count references updated: P1.3 row preview, Verification checklist, Risks table (added "high record-count load" risk + Pinecone free-tier capacity check). |
| A3 | FLAG | **Admin Data Handling Guide policy override is bigger than v3 acknowledged**. v3's §P1.4.5 scoped the override to §204 only. But §2 (executive summary: *"meeting content (video, audio, transcripts, Gemini Notes) never enters the AI-queryable system"*) and §9 (FAQ: *"Can AI agents read what was said in a meeting? → No. Only metadata is ever queryable."*) and §49 (lifecycle states) ALSO contradict transcript-content ingest. | **Policy Alignment scope expanded to §2 + §9 + §49 + §204**. Same mechanism (Deviation #7 override + R7 verdict gate); larger scope. R7 must evaluate whether the expanded scope is acceptable for Krez Phase 1, OR halt for full Admin Guide rewrite first. |
| A4 | FLAG | **WF-13 query response shape contradicts chunking** (cross-doc collision with Layer-2 v1). Layer-2 v1 plan lines 328–342 spec WF-13 response as 1 row per `meeting_uid` with single `score` / `match_method` / `match_confidence`. Chunking creates N hits per meeting. WF-13 either needs explicit dedup gate (group-by `meeting_uid`, return first chunk as representative) OR queries BQ-side using Pinecone for semantic-search-then-meeting-id-lookup. | **Out of Krez scope** — flag as Layer-2 v1 amendment needed. Krez's chunking choice forces this question now; Layer-2 v1 owners must address before Layer-2 v1 ratifies Stage 2. Cross-doc dependency added to plan. |
| A5 | FLAG | **`pinecone_record_ids[]` cardinality semantics undocumented in BQ Schema Step17**. Doc implies ~1 record per row; chunking → ~248 per row. Schema supports it (ARRAY type unbounded), but the comment + DSAR cascade-delete logic depend on accurate cardinality understanding. | Sources-of-truth update: BQ Schema Step17 line 87-90 + line 109 + line 225 comment block needs cardinality clarification. Listed in §Sources of truth update list (post-plan, /sb-closeout). |
| A6 | FLAG | **Phase 2 WF-14 design constraint**: whatever record-id format Krez Phase 1 ships becomes the Phase 2 inheritance. Picking right now = picking precedent for next 5 sources (Fathom, Otter, Granola, Gemini Notes, in-person notes). | v4 explicit: `manual_<file_id>_chunk_<index>` is the canonical Phase 2 WF-14 record-id format for non-auto-discovery ingest. Deviation #7 control #4 amended; Phase 2 deliverable #5 names this. |

## Code-reviewer corrections (v2 → v3, 2026-05-06)

Folded in after `superpowers:code-reviewer` senior pass on v2:

| # | Severity | Issue | Fix |
|---|---|---|---|
| C1 | BLOCKER | **`match_method='path_manual_transcript_ingest'` collides with Layer-2 v1's enum domain.** Layer-2 v1 plan owns the canonical enum (7 values: `registry_direct | registry_via_alias | path_z_metadata_only | unmatched_*`) and explicitly scopes the field to GHL-matched rows only — manual-ingest rows MUST leave it NULL per row-type scoping (line 110 of `here-s-a-thread-that-streamed-wreath.md`). v2's fix introduced a new collision while solving the sentinel leak. | **`match_method = NULL`** on Krez row. `source_workflow='Krez-Transcript-Ingest-OneShot'` is the audit discriminator. Drop `match_method` row from P1.3 row-shape table. |
| C2 | BLOCKER | **`processing_status='embedded'` is audit-trail forgery, not just debt.** `conference_ledger` is one-row-per-lifecycle-transition by design (Admin guide §49). Downstream consumers filtering `WHERE processing_status='embedded'` for ready-to-promote rows would pick up Krez and treat it as if it had transitioned `discovered → fetched → copied → embedded`. DSAR delete-readiness verification breaks. | **Promote `manual_ingested` enum value to Phase 1 prerequisite** (was Phase 2 deliverable #3). One ALTER (or VIEW rewrite) before P1.1. Krez ships with canonical status from day 1 — no Phase 2 backfill needed. |
| C3 | BLOCKER | **DML INSERT vs streaming `insertAll` ambiguity in P1.2 runbook.** Operator can't safely choose between two paths with different permission surfaces (`bigquery.jobs.create` vs Data Editor); permission isn't asserted in CLAUDE.md. | **Pick `tabledata.insertAll` + SELECT-guard** (proven in Round 5, same SA permission surface). Drop DML alternative from runbook. |
| C4 | BLOCKER | **SELECT-guard against streaming buffer doesn't work as primary dedupe.** Streaming buffer hides recent inserts from `SELECT` for ~90 min — same staleness window as rollback DELETE. Re-fire within window passes guard and inserts duplicate. v2 over-correction. **Also**: Phase 2's planned `MERGE` DML pattern is broken at foundation — DML against streaming-buffered rows fails with "would affect rows in the streaming buffer." | **Reframe SELECT-guard** as best-effort early-abort (catches re-fires *after* buffer flush), not primary idempotency. **Add T+90min reconciliation query** as Phase 1 checklist item. **Phase 2 must ditch streaming-insert for `conference_ledger`** entirely — use load jobs or DML-only flow (foundation revision in Phase 2 scope). |
| C5 | BLOCKER | **`archive_enforcement` column dependency on Layer-2 v1.** P1.1 INSERT explicitly populates this column; column is added by Layer-2 v1's F-1 schema migration which has NOT applied yet (gated on Stage 2 ratification, cross-doc drift D-1 still active). Krez fire before Layer-2 v1 = INSERT fails with "Unrecognized name." | **Sequence Phase 1 fire AFTER Layer-2 v1 T+0 schema migration.** Add prerequisite gate to P1.0. If Layer-2 v1 slips, OMIT `archive_enforcement` from Krez INSERT (default-NULL behavior preserved). |
| I1 | FLAG | Decision table line 53 still says `routing_method='manual_synthetic'` while P1.3 was updated. Stale claim. | Decision table updated to NULL + source_workflow discriminator |
| I2 | FLAG | R3's "BigQuery node op-type (DML vs streaming)" coverage asserted but `validate_node` accepts mode-dependent runtime contract violations as static-valid. R3 alone can't green-light op-type choice. | P1.4 reframed: **synthetic-fire is the only gate for op-type runtime correctness**; R3 only verifies op-string-matches-MCP-schema for the chosen op-type. |
| I3 | FLAG | R7 surface (a) CalECPA recording-consent: privacy-compliance-checker can't independently verify whether informed consent was obtained in a Krez conference room. Box-ticking risk. | **P1.0 input #8: operator attestation** on recording-consent + evidence reference. R7 verifies the attestation is captured + referenced in Deviation #7, not the consent itself. |
| I4 | FLAG | Gemini-Notes detection used `metadata.creator` in P1.0 vs `owner` in P1.2 — inconsistent + likely wrong field name. | Specified `lastModifyingUser.emailAddress` + `description` field check. **Empirical probe required** before fire (5-min probe on real Krez file). |
| I5 | FLAG | Rollback DELETE missing `archive_enforcement IS NULL` guard. If operator-set archive state exists, rollback wipes it silently. | Rollback DELETE adds guard: `AND archive_enforcement IS NULL` — abort to operator if archived. |
| I6 | FLAG | Pinecone `id` collision check missing at R3 — if Krez's truncated sha256 collides with a real WF-11 conference_id, namespace stats are corrupted. | R3 sub-check: query Pinecone for `id` prefix matching computed `conference_id` before fire. Zero hits required. |
| I7 | FLAG | P2.1 §204 rewrite has no acceptance criteria (Patricia/Ramona ack? handoff? MEMORY index?). Deviation #7 expiration trigger undefined. | P2.1 row #4 expanded with explicit acceptance criteria: R7 review + Patricia + Ramona ack + handoff section + EOW patch + MEMORY index entry. |
| I8 | FLAG | Verification checklist "WF-13 query test (pending-review)" may be unverifiable if WF-13 only queries `caio-engagements`. | Replaced with "Pinecone direct query confirms records present in `caio-pending-review`" — don't claim WF-13 verification if WF-13 isn't actually exercised. |

## Co-brainstorm corrections (v1 → v2, 2026-05-06)

Folded in after Codex `co-brainstorm` + independent Claude critique convergence:

| # | Issue | Source | Fix |
|---|---|---|---|
| 1 | **Policy violation**: current Admin Data Handling Guide §204 says transcripts stay in Drive, only metadata enters AI-queryable storage. Plan was silently overriding this. | Codex | New "Policy Alignment" section + Deviation #7 explicitly acknowledges first-transcript-content-ingest scope |
| 2 | **`organizer_email = chris@chiefaiofficer.com` breaks domain-routing**: Node 13 derives `domain_key` from organizer's email domain → matches CAIO internal, not Krez. Registry row would be inert. | Claude | P1.0 + P1.3 changed: organizer-of-record must be a Krez attendee (or explicit `domain_key` override) |
| 3 | **BQ idempotency claim was inverted**: `tabledata.insertAll` is append-only; CLAUDE.md confirms. Re-fire would duplicate. | Both | P1.2 adds pre-fire SELECT-guard node; risk table inverted |
| 4 | **`match_method='manual_synthetic'` sentinel will leak** via in-flight Layer-2+4 v1 plan adding `match_method` to WF-13 + PM Review surfaces. | Both | Switched directly to `match_method='path_manual_transcript_ingest'` (canonical Phase 2 enum, no temporary sentinel) |
| 5 | **R7 (privacy-compliance) deferred to Phase 2 was wrong**. Krez is external party; CalECPA/DSAR/NDA are real for this ingest. | Both | R7 moved into P1.4 verification ladder before synthetic-fire |
| 6 | **Streaming buffer rollback not truly ≤5 min**: ~90-min BQ streaming buffer window. | Codex | P1.6 rollback section updated with realistic timing + tombstone-row workaround |
| 7 | **`processing_status='embedded'` skips audit lifecycle** (one-row-per-transition design per Admin guide §49). | Codex | Documented as known Phase 1 debt; Phase 2 schema patch adds canonical `manual_ingested` status |

---

## Context

WF-11's ingestion path is **Calendar→Meet API→Drive** — Schedule trigger fires every 30 min, pulls calendar events, asks Meet API for recordings, copies to client folder. **It does not watch Drive.** Manually-placed files are invisible to it.

**Empirical state (verified via MCP, 2026-05-06):**

| Check | Result |
|---|---|
| Last 50 WF-11 executions reference Krez folder or "Krez"? | **No** — pipeline has not touched the file |
| Krez folder ID in `client_folder_registry`? | **No** — 5 active rows are baseplane / frazerbilt / gould / deb / outback |
| Documented manual-ingest pattern in repo? | **None** — Fathom / Otter / Granola / Gemini Notes all deferred |
| WF-11 trigger type (verified) | `n8n-nodes-base.scheduleTrigger` v1.2, every 30 min, fetches Calendar events |
| Pinecone upsert site | Inside WF-11: Node 16 (OpenAI embed) → Node 17 (build record) → Node 18 (Pinecone upsert httpRequest) |
| One-shot scaffold | `9HBb8qpLat1hdVnL` (P2 DDL Schema Migration, idle, proven SA-JWT + SQL pattern) |

**Why this matters as a precedent**: Krez is the wedge case for *every* future non-Meet ingestion source (Fathom recordings, Otter exports, Granola summaries, Gemini Notes, raw operator notes). How we handle it now determines whether the next one is fast or messy. The Hybrid lane separates "ship Krez today" from "set the foundation correctly", logging the today-action under SOP Deviation #7 explicitly as an exception.

---

## Decision

**Hybrid — Lane B fires today (one-shot, Deviation #7); Lane C formalizes WF-14 next sprint.**

| Choice | Locked answer |
|---|---|
| Krez registration | **Permanent client** — `client_folder_registry` + `domain_alias` rows added (post Layer-2 v1 T+0 schema migration) |
| Approach | **(v5 PIVOT)** Summary-embed: per file, generate LLM structured summary (~500 tokens), embed the summary, upsert as ONE Pinecone record per file. Raw transcripts STAY IN DRIVE. **4 Pinecone records total** (one per Krez transcript file), not ~248 chunks. |
| Files | Multiple files, single meeting → one `conference_id`, **4 Pinecone records (one summary per file)** |
| PM review | Standard — lands in `caio-pending-review`, requires Slack Promote → `caio-engagements` |
| Path tagging | **(v3 corrected; preserved in v5)** `match_method = NULL` per Layer-2 v1 row-type scoping (manual-ingest rows leave it NULL). `source_workflow='Krez-Transcript-Ingest-OneShot'` is the audit discriminator. |
| Status tagging | **(v5 simplified)** `processing_status='embedded'` — uses existing canonical lifecycle value. **No `manual_ingested` enum addition needed** (v3's prereq dissolves) because summaries fit the existing "embedded" semantics: content was prepared (summarized) and stored as searchable metadata. |
| Pinecone id format | **(v5 — Codex P3 fix)** `manual_<file_id>_<content_hash[0:8]>` — content-hash prevents silent overwrite if Drive file changes; deterministic for idempotent re-fires. |
| Write order | **(v5 — Codex P2 fix)** BQ ledger row inserted FIRST with precomputed `pinecone_record_ids[]`, THEN Pinecone upserts. Inverts orphan-risk direction (BQ-row-references-non-existent-vectors is recoverable; vs Pinecone-has-PII-with-no-ledger which isn't). |
| Branch | Stay on `feature/wf-11-meet-recording-sync`; no new branch |
| Prerequisite | **(v3 added; preserved in v5)** Layer-2 v1 T+0 schema migration must have applied before Phase 1 fire. If slipped, omit `archive_enforcement` from Krez INSERT (Branch B path). |

---

## Phase 1 — Lane B: One-Shot Ingest (target: today, ~3–4 hours)

### P1.0 Inputs needed from user (collected before fire)

These are concrete data inputs the operator provides as Phase 1 input fields. Without them the one-shot cannot build a valid `conference_ledger` row. **Verification gate: cannot fire R3 until all eight inputs + two prerequisites are confirmed.**

**Phase 1 prerequisites (v3 added — must be confirmed BEFORE inputs are collected):**

1. **Layer-2 v1 T+0 schema migration applied (C5 fix)** — confirm via SELECT probe that `client_folder_registry.archive_enforcement` column is queryable. If Layer-2 v1 has not yet ratified Stage 2, OMIT `archive_enforcement` from the Krez INSERT column list (default-NULL preserved); document the omission in the fire log.
2. **`processing_status='manual_ingested'` enum value added (C2 fix)** — Phase 1 prerequisite ALTER (or VIEW rewrite). Run as a separate one-shot via `9HBb8qpLat1hdVnL` clone before P1.1. Schema verification: `SELECT column_name FROM INFORMATION_SCHEMA.COLUMNS WHERE table_name='conference_ledger' AND column_name='processing_status'` — confirm enum domain (if CHECK-constrained) includes `manual_ingested`. If `processing_status` is currently free STRING (no CHECK), the ALTER is documentation-only — update Admin guide §49 lifecycle table to enumerate the new canonical value.

1. **Krez canonical email domain** (e.g., `krezgroup.com`) — required for `client_folder_registry.domain_key`. Used for routing-domain lookup, NOT directly for organizer field.
2. **Krez alternate email domains** if any (e.g., subsidiary or personal addresses Krez uses) — optional `domain_alias` rows
3. **Krez attendee email used as `organizer_email` (organizer-of-record)** — REQUIRED. *(Corrected v2)*: Node 13's `domain_key` lookup derives from the organizer email's domain. If we use `chris@chiefaiofficer.com`, the domain matches CAIO internal, not Krez, and the Krez registry row is operationally inert. Use a Krez attendee email so domain matches Krez's canonical domain. If no Krez attendee email is available (rare for in-person), use an explicit `domain_key` override field on the synthetic row (requires confirming whether downstream nodes honor this override — additional R3 check).
4. **Meeting date** (in-person session date, ISO 8601) — required for `conference_ledger.meeting_date`. Will be normalized to `YYYY-MM-DD` before hash input.
5. **Meeting title** (one-line description) — required for `conference_ledger.meeting_title` and Pinecone metadata. Will be normalized (lowercase + collapse-whitespace + strip) before hash input.
6. **Participant emails** (Krez-side attendees + CAIO-side attendees) — required for `conference_ledger.participant_emails[]`
7. **Session-N qualifier** (default `1`) — for collision-resistance if multiple meetings happened on the same date with same title (e.g., morning + afternoon strategy sessions). Hash input includes this; default `1` for the single-session case. Also surfaces in `meeting_title` UX as `[session N]` suffix when N > 1.
8. **(v3 added — I3 fix) Operator attestation: recording consent for the in-person meeting** — required by R7 surface (a). Operator answers Y/N + provides evidence reference (email confirmation, NDA clause text, calendar invite consent language, recording-disclaimer slide, etc.). Captured verbatim in Deviation #7 entry — R7 verifies the **attestation is captured + referenced**, not the consent itself (R7 cannot independently witness in-person meeting consent). If attestation is N or evidence is empty, plan halts pending consent confirmation from Krez.

Operator also provides: **list of files in Krez folder** — derivable via Drive `files.list` on parent folder (the workflow does this in P1.2); operator pre-confirms expected count + MIME types.

**(v3 corrected — I4 fix) Gemini-Notes-creator check**: if any file has `metadata.mimeType=application/vnd.google-apps.document` AND (a) `lastModifyingUser.emailAddress` matches `meet-recordings-noreply@google.com` or `gemini@*` pattern, OR (b) `description` field contains Gemini watermark/attribution string, flag and pause — system explicitly defers Gemini Notes ingest (per `SingleBrain_Admin_Data_Handling_Guide.md:23`) and Phase 1 should not silently override this without the user's explicit acknowledgment. **Empirical pre-fire probe required**: run `files.get` on one file in the actual Krez folder, inspect `lastModifyingUser.emailAddress` + `description` fields, confirm detection signal works on real Krez data BEFORE building the workflow's Gemini-check Code node. 5-min probe; saves a fail-loud-on-real-fire fiasco if the field name is wrong.

### P1.1 Add Krez to `client_folder_registry` + optional `domain_alias`

Use the SA-JWT one-shot scaffold pattern (memory entry: *SA-JWT One-Shot Workflow Pattern for BQ DDL*):

- Clone scaffold `9HBb8qpLat1hdVnL` → name **`Krez-Registry-Insert-OneShot`** (inactive, manual trigger only)
- Replace SQL node body with **(v3 corrected — C5 fix conditional on Layer-2 v1 T+0)**:
  ```sql
  -- Branch A: Layer-2 v1 T+0 has applied (archive_enforcement column exists)
  INSERT INTO `<project>.<dataset>.client_folder_registry`
    (domain_key, drive_folder_id, created_at, archive_enforcement)
  VALUES
    ('<krez_canonical_domain>', '1dMLHhlUJkIqWq7fcb0ggiA45ucX00Utc', CURRENT_TIMESTAMP(), NULL);

  -- Branch B: Layer-2 v1 T+0 has NOT applied — omit archive_enforcement column
  -- INSERT INTO `<project>.<dataset>.client_folder_registry`
  --   (domain_key, drive_folder_id, created_at)
  -- VALUES
  --   ('<krez_canonical_domain>', '1dMLHhlUJkIqWq7fcb0ggiA45ucX00Utc', CURRENT_TIMESTAMP());

  -- Optional: 0..N alias rows
  INSERT INTO `<project>.<dataset>.domain_alias`
    (alias_domain, canonical_domain_key, created_at, created_by, note)
  VALUES
    ('<alt1>', '<krez_canonical_domain>', CURRENT_TIMESTAMP(), 'manual_seed_chris_daigle_krez', 'Krez Group seed 2026-05-06');
  ```
- Activate → manual trigger → verify exec PASS → deactivate immediately
- **Rollback (v3 corrected — I5 fix)**: 2 DELETE statements with `archive_enforcement IS NULL` guard:
  ```sql
  DELETE FROM `<project>.<dataset>.client_folder_registry`
    WHERE domain_key='<krez_canonical_domain>' AND archive_enforcement IS NULL;
  -- If rowcount=0 after DELETE, archive state was set by an operator post-insert; abort rollback,
  -- surface to operator to decide whether to preserve archived state or force-delete.
  DELETE FROM `<project>.<dataset>.domain_alias`
    WHERE canonical_domain_key='<krez_canonical_domain>';
  ```

### P1.2 Build the one-shot ingest workflow

Clone scaffold `9HBb8qpLat1hdVnL` → name **`Krez-Transcript-Ingest-OneShot`**. Topology (linear, ~18 nodes after v3 corrections):

```
Manual Trigger
  → Setup (operator inputs: meeting_date, meeting_title, participants[], domain, krez_organizer_email,
                            session_n, consent_attestation_yn, consent_evidence_ref)
  → Code: normalize hash inputs (lowercase + collapse-whitespace title, ISO date, sorted participants)
  → Code: build conference_id (sha256(domain + iso_date + normalized_title + session_n) → first 16 hex)
  → BigQuery SELECT-guard (best-effort early-abort, NOT primary dedupe — see v3 idempotency note):
        SELECT conference_id FROM conference_ledger WHERE conference_id = $cid LIMIT 1
        — if row exists → IF: hard-stop "duplicate conference_id (visible in durable storage)"
        — if no row → continue (NOTE: misses re-fires within ~90 min streaming-buffer window)
  → Pinecone id-prefix collision check (R3 verified): query Pinecone for vectors with id prefix = $cid in
        caio-pending-review + caio-engagements namespaces. If non-zero hits → hard-stop "id prefix collision"
  → Drive: files.list(parent='1dMLHhlUJkIqWq7fcb0ggiA45ucX00Utc',
                      fields='files(id,name,mimeType,createdTime,lastModifyingUser,description,owners)')
  → Code: Gemini-Notes detection check (v3) —
        if any file: lastModifyingUser.emailAddress matches Gemini bot patterns
                  OR description contains Gemini watermark
        → fail-loud "Gemini Notes deferred per Admin Data Handling Guide §23"
  → **(v5 PIVOT — summary-embed; was chunked content in v4)** SplitInBatches outer #1 (one item per file): READ + SUMMARIZE phase
    → Branch by mimeType:
        · application/vnd.google-apps.document → Drive: files.export(mimeType='text/plain')
        · text/plain / text/markdown            → Drive: files.get(alt='media')   ← Krez probe confirms all 4 files are this branch
        · application/vnd.openxmlformats-…docx  → Drive: files.export(mimeType='text/plain')
        · text/vtt / application/x-subrip       → Drive: files.get + parse-subtitles Code node
        · audio/* (m4a/mp3/wav)                 → fail-loud "audio detected; Phase 1 has no Whisper step"
        · other                                 → fail-loud (do not silently skip)
    → Code: compute `content_hash = sha256(raw_text)[0:8]` (v5 — Codex P3 fix: prevents silent overwrite if Drive file changes)
    → **(v5) OpenAI Chat completion**: generate structured summary
        · Model: `gpt-4o-mini` (cost-effective; ~$0.0001 per file at typical sizes) — or `claude-haiku-4-5-20251001` if Anthropic-side preferred
        · Prompt: "You are summarizing a meeting transcript for a searchable knowledge base. Generate a structured summary in ~500 tokens covering: (1) key decisions made, (2) action items + owners + deadlines, (3) participants mentioned by name + role, (4) key entities/topics/products discussed, (5) any commitments or open questions. Use markdown headings. Preserve specific names, numbers, and quotes verbatim where they signal a decision or commitment."
        · Input: full raw transcript text (~30-40K tokens; well within model context window)
        · Output: structured markdown summary (~500 tokens)
        · Stored in Pinecone metadata as `summary_text`
    → Code: build Pinecone record (precompute id + metadata; vector filled next):
        · **id = `manual_<file_id>_<content_hash>`** (v5 — Codex P3 fix: content-hash in id)
        · metadata block: `{ conference_id, file_id, file_name, content_hash, summary_text, raw_content_drive_url, meeting_title, meeting_date, participants, domain_key, source_workflow }`
        · `raw_content_drive_url` = `https://drive.google.com/file/d/<file_id>/view` — links back to raw transcript in Drive (preserves "raw stays in Drive" invariant)
    → OpenAI embed (text-embedding-3-small, 1536 dims) of `summary_text` — reuse cred from WF-11 Node 16
    → Code: collect record into accumulator (do NOT upsert yet — write order P2 fix)
  ← end outer batches #1
  → **(v5 — Codex P2 fix: write order) Code: build conference_ledger row payload**
        · `pinecone_record_ids[]` = ALL 4 precomputed record IDs (filled before Pinecone fires)
        · `processing_status = 'embedded'` (existing canonical lifecycle value; no enum addition needed)
        · `match_method = NULL`, `source_workflow = 'Krez-Transcript-Ingest-OneShot'`
  → BigQuery tabledata.insertAll → conference_ledger (BQ row written FIRST — orphan direction inverted: if Pinecone fails after, BQ references non-existent vectors → recoverable via re-fire on same content_hash)
  → SplitInBatches outer #2 (one item per accumulated Pinecone record): UPSERT phase
    → Pinecone upsert httpRequest (namespace='caio-pending-review') — reuse pattern from WF-11 Node 18
  ← end outer batches #2
  → Code: build Slack PM Review payload (mirror Node 18a structure; embed summary_text excerpts as preview)
  → Slack httpRequest → PM Review channel (mirror Node 18b)
  → Mark exec OK
```

**(v5 simplification note)**: Topology drops from ~18 nodes (v4 chunked) to ~14 nodes (v5 summary-embed). The chunking Code node + nested SplitInBatches inner are removed. Outer batch loops remain (one for read+summarize+precompute-id, one for Pinecone upsert after BQ insert lands). 4 OpenAI Chat calls + 4 OpenAI embed calls + 4 Pinecone upserts + 1 BQ insert + 1 Slack send.

**(v3 corrected) Idempotency layering for Phase 1**:

Idempotency is NOT auto-enforced; it's three operator-mediated layers:

1. **Layer 1 — operator discipline**: single-fire-from-manual-trigger is the primary dedupe. Operator confirms via Slack approval before each fire; never re-fire blindly.
2. **Layer 2 — best-effort SELECT-guard**: catches re-fires *after* streaming buffer flush (~90 min worst case). Reads durable storage only. Within the buffer window, SELECT-guard returns "no row" even if a row was just inserted; layer 1 protects this window.
3. **Layer 3 — post-fire reconciliation query at T+90min**: `SELECT conference_id, COUNT(*) FROM conference_ledger WHERE conference_id = $cid GROUP BY conference_id HAVING COUNT(*) > 1` — added to verification checklist; if duplicate detected, escalate to manual cleanup (DELETE one of the rows, dedupe Pinecone if needed).

**(v3 corrected) Phase 2 idempotency note**: WF-14's planned `MERGE` DML pattern is **broken at the foundation** — DML statements against tables with rows in BigQuery's streaming buffer fail with `UPDATE or DELETE statement over table … would affect rows in the streaming buffer, which is not supported`. Phase 2 must ditch streaming-insert for `conference_ledger` writes entirely and use either (a) load jobs (batch INSERT) or (b) DML-only INSERT (no streaming buffer involvement). This is a foundation revision in Phase 2 scope, not a Phase 1 concern.

**Critical pattern reuses (from CLAUDE.md gotchas + memory):**

- BigQuery streaming insert: every NOT NULL column explicit in row payload (no DEFAULT reliance) — `conference_id`, `processing_status='embedded'`, `source_workflow='Krez-Transcript-Ingest-OneShot'`, `discovered_at`, `last_updated_at`
- HTTP Request v4.4: use `specifyBody: "json"` + `jsonBody: "={\"…\":\"…\"}"` form — NOT `body: {…}` shorthand
- Subworkflow contract: this workflow is invoked manually only, not as subworkflow — does not need passthrough Code node
- `validate_node` runtime gap: synthetic-test fire is the canonical runtime gate (see `CLAUDE.md` Single Brain Operations §Verification discipline)

### P1.3 `conference_ledger` row shape (one row, shared by all files in the meeting)

| Column | Value | Source |
|---|---|---|
| `conference_id` | `sha256(domain + iso_date + normalized_title + session_n)[0:16]` | computed |
| `processing_status` | `'embedded'` | **(v5 simplified)** Existing canonical lifecycle value. Summary-embed naturally fits the `'embedded'` semantics — content was prepared (summarized) and stored as searchable metadata. **`manual_ingested` enum addition is no longer needed** (v3's prereq dissolves; v4's audit-trail-forgery concern doesn't apply because summaries genuinely match the "embedded for semantic search" lifecycle). |
| `source_workflow` | `'Krez-Transcript-Ingest-OneShot'` | static — **primary audit discriminator (v3)** for cleanup, reclassify, and DSAR queries |
| `discovered_at` | `CURRENT_TIMESTAMP()` | computed |
| `last_updated_at` | `CURRENT_TIMESTAMP()` | computed |
| `recording_file_id` | `null` | no Meet recording |
| `organizer_email` | **Krez attendee email** (operator input) | **(v2 corrected)** Was `chris@chiefaiofficer.com`. Node 13 derives `domain_key` from organizer's email domain — using CEO email would route to CAIO internal, NOT Krez, making the registry row inert. Use a Krez attendee. If unavailable, set explicit `domain_key` override field on synthetic row + verify R3 that downstream consumers honor the override. |
| `participant_emails[]` | `[krez@…, chris@…, …]` | operator input (full attendance list including CEO) |
| `meeting_title` | operator input (with `[session N]` suffix when N > 1) | operator input |
| `meeting_date` | operator input (ISO 8601) | operator input |
| `pinecone_namespace` | `'caio-pending-review'` | static |
| `pinecone_record_ids[]` | `['manual_<file1_id>_<hash1>', 'manual_<file2_id>_<hash2>', 'manual_<file3_id>_<hash3>', 'manual_<file4_id>_<hash4>']` | **(v5 PIVOT)** Exactly **4 ids** (one summary record per Krez transcript file), not ~248. IDs are **precomputed before BQ insert** (Codex P2 write-order fix) using deterministic content-hash (Codex P3 idempotency fix). |
| `match_method` | **`NULL`** | **(v3 corrected — C1 fix)** Layer-2 v1 plan owns the `match_method` enum domain (7 GHL-routing values) and explicitly scopes the field to GHL-matched rows only (line 110 of `here-s-a-thread-that-streamed-wreath.md`: "rows written by `BQ: Build ghl_matched Row` populate the 5 new conference_ledger columns. Other row types ... leave them NULL"). Manual-ingest rows are exactly the "other row types" Layer-2 v1 references. Krez row leaves NULL; `source_workflow` is the audit discriminator. **Replaces v2's wrong attempt to seed `'path_manual_transcript_ingest'` (not in Layer-2 v1's enum domain).** |
| `match_confidence` | `null` | no GHL match performed |
| `routing_alternatives` | `null` | n/a |

**Row-shape note**: this matches the Round 5 schema as documented in [`reports/here-s-a-thread-that-streamed-wreath.md`](here-s-a-thread-that-streamed-wreath.md) §Live topology pin (2026-05-02). The 2026-05-06 F-1 amendment adds `archive_enforcement` to `client_folder_registry` only — `conference_ledger` is unchanged for Phase 1 fire purposes (apart from the Phase 1 prerequisite `manual_ingested` enum value addition).

**(v3) Row-type-scoping consistency**: Krez row's NULL `match_method` + populated `processing_status='manual_ingested'` matches Layer-2 v1's row-type design. Future query consumers (`routing_context` observability — Layer-2 v1 lines 423–436 GROUP BY `match_method`) will see Krez as one of the NULL bucket alongside other non-routed rows, not a one-off enum value. Audit hygiene preserved.

### P1.4 Verification (4-round + synthetic fire)

Per Single Brain verification discipline (`CLAUDE.md`). **(v2 corrected)** R7 is now Phase 1 mandatory, not Phase 2 deferred — see Policy Alignment section below for the basis.

- **R1 — self-review** of the one-shot workflow JSON before commit: node connections atomic, BQ row payload explicit, HTTP body form correct, SELECT-guard wired before insert
- **R2 — Codex `/co-validate`** on the workflow JSON: staff-engineer review of the synthetic provenance shape, idempotency on re-fire (now via SELECT-guard, not insertAll dedupe), error paths, fail-loud branches on unrecognized MIME / Gemini-Notes-creator
- **R3 — concrete-MCP-payload subagent** with `validate_node` + `tools_documentation` against live MCP schema for: BigQuery `tabledata.insertAll` op-string (v3: locked to streaming-insert path; not DML), Drive `files.export` parameters + `files.list` field set including `lastModifyingUser` + `description` (I4 fix), Pinecone httpRequest shape (incl. metadata block) + **Pinecone id-prefix collision check op (I6 fix)**, Slack httpRequest shape — flags any cred name / op string drift before fire. Also verifies: does the Pinecone `update` endpoint support the metadata-only update pattern referenced in P2.2? **(v3 reframed — I2 fix)**: R3's role is to verify the chosen-by-runbook op string matches the live MCP schema for that op-type. R3 *cannot* green-light the streaming-insert choice's runtime correctness on mode-dependent surfaces (e.g., Code-node return-shape, BQ row-payload field-coverage) — that gap is owned by synthetic-test fire (the runtime gate per CLAUDE.md `feedback_validate_node_pre_apply.md`).
- **R7 — `privacy-compliance-checker` agent (Phase 1 mandatory, v2 corrected)** — runs BEFORE synthetic-test fire. Surfaces to check: (a) CalECPA recording-consent for the in-person meeting (was the meeting recorded? consent obtained?); (b) DSAR delete-readiness for Krez records in BQ + Pinecone (verify rollback path is invocable on operator request); (c) controller-scope clarity (CAIO as data controller for Krez transcript content); (d) NDA exposure (does any standing Krez NDA constrain storage outside Drive?); (e) policy override against Admin Data Handling Guide §204 (transcripts → AI-queryable storage) — must be explicitly logged in Deviation #7. **R7 BLOCK or FLAG findings must be addressed before fire**, not deferred.
- **Synthetic-test fire** — manual trigger with one tiny test file (single-line transcript) placed alongside real files; verify (i) SELECT-guard triggers no-row path, (ii) BQ row appears, (iii) Pinecone vectors searchable in pending-review, (iv) Slack PM payload lands, (v) re-fire of same input produces SELECT-guard hard-stop (idempotency proof). **Only after all 5 PASS** do we re-fire on the real meeting.

### P1.4.5 Policy Alignment — Admin Data Handling Guide (v5 narrowed scope: classification question, not policy override)

**(v2 new section, Codex catch; v4 expanded scope; v5 NARROWED scope after summary-embed pivot)**

The v4 plan's chunked-content approach contradicted §2/§9/§49/§204 directly. **The v5 summary-embed approach does not.**

What's actually entering Pinecone in v5:
- **NOT** raw transcript text
- **NOT** quotes from the meeting verbatim
- **YES** an LLM-generated structured summary (~500 tokens) covering decisions, action items, participants mentioned, key entities, commitments — derivative metadata of the same class as title/date/attendees

What stays in Drive:
- All raw transcript text (4 markdown files, 66KB-160KB each)
- Drive ACL preserved
- `raw_content_drive_url` is in Pinecone metadata so query results link back to the original

**Classification question for R7**: Does an LLM-generated structured summary of a transcript count as "transcript content" (subject to §2/§9/§49/§204) or as "derivative metadata" (consistent with current policy)?

Reading the existing policy strictly:
- §2 enumerates what does NOT enter: "video, audio, transcripts, Gemini Notes." A summary is not in this enumeration.
- §9 FAQ says "Only metadata is ever queryable" + lists "title, date, attendees, organizer, client match, sensitivity, department" — non-exhaustive list of what IS metadata. A summary plausibly fits.
- §49 lifecycle `embedded` already exists and applies (summary embed = canonical use).
- §204 "metadata only enters AI-queryable system." Summary is metadata-class.

**v5 position**: summaries are derivative metadata, not raw content. **No policy override is needed under this reading.** SOP Deviation #7 is logged out of caution as an "out-of-band manual one-shot using existing patterns" deviation (vs v4's "policy override for transcript-content-into-Pinecone"), with R7 evaluating whether the classification holds.

If R7 returns FLAG/BLOCK on the classification (i.e., R7 reads summaries as transcript-content per a stricter interpretation), plan halts pending stakeholder ack from Patricia + Ramona OR Admin guide §2/§9 amendment to explicitly classify LLM summaries as metadata-class.

**Why the override is justified for this ingest:**

1. The user has explicit business need to query Krez meeting content semantically (not just metadata)
2. PM Review gate (`caio-pending-review` namespace + Slack Promote) provides the same content-quality + content-disclosure gate as for Meet-originated content
3. Krez is a legitimate CAIO client (being added to `client_folder_registry` under Phase 1)
4. Phase 2 (WF-14 formalization) will codify this content-storage policy change as a durable update to §204, not a per-ingest exception

**Why it's NOT a generic license:**

1. Override is logged as SOP Deviation #7 with explicit time-bound scope (Phase 1 ingest only; Phase 2 supersedes)
2. R7 must verify the override is acceptable for this specific party (Krez NDA + CalECPA + controller scope)
3. Future non-Meet content ingests (Fathom, Otter, Granola) cannot inherit this override informally — they must wait for Phase 2's formalized §204 update OR file their own SOP deviation
4. The override does NOT change the metadata-only namespace ceiling; transcript content remains in `caio-pending-review` until PM Promote, same as Meet content

**Phase 2 deliverable (v5 narrowed)**: small Admin guide §9 FAQ clarification — add Q&A: *"Q: Are LLM-generated summaries of transcripts queryable? → A: Yes, structured summaries are metadata-class derivatives that enter the AI-queryable system. Raw transcripts remain in Drive under ACL."* This is documentation alignment, not policy change. **No §2 / §49 / §204 rewrite needed.**

**(v5) R7 evaluation gate clarification**: R7's job is to evaluate the classification (summary-as-metadata vs summary-as-transcript-content). Expected outcome: R7 OK if (a) summaries are clearly derivative and don't reproduce verbatim quotes that would constitute transcript-content leak, (b) raw transcripts demonstrably stay in Drive (Pinecone metadata's `raw_content_drive_url` field exists + works), (c) Krez records are isolated in `caio-pending-review` until PM Promote, (d) recording-consent attestation captured. R7 BLOCK if classification is contested OR if Krez NDA/CalECPA exposure is unverifiable.

### P1.5 SOP Deviation #7 (logged before fire)

Add entry to [`docs/SingleBrain_SOP_Deviations.md`](../docs/SingleBrain_SOP_Deviations.md):

- **What**: One-shot manual ingest of in-person meeting transcripts (Krez Group), bypassing WF-11 Calendar→Meet→Drive ingestion path
- **Why**: In-person meeting has no Meet conference record; WF-11's existing path enums do not cover this case; user has business need to query the content via WF-13
- **Who/when**: 2026-05-06, Chris Daigle CEO content, operator = josh@chiefaiofficer.com
- **Compensating controls** (mirror Deviation #5/#6 structure — 14 items after v3 corrections; reorganized into Reversibility / Review-cadence / Related-artifacts subsections per recommendation 8 of code review):

  **Surface controls (10):**
  1. Standard PM review gate (no auto-promote) — content disclosure boundary
  2. Pre-fire R1+R2+R3+**R7**+synthetic-test fire (v2: R7 mandatory, not deferred)
  3. **(v3 expanded)** Three-layer idempotency: (i) operator discipline / Slack-approval-per-fire; (ii) best-effort BQ SELECT-guard against durable storage; (iii) T+90min post-fire reconciliation query — see P1.2 idempotency note
  4. **(v3 corrected — C1 fix)** `match_method = NULL` per Layer-2 v1 row-type scoping (manual-ingest rows leave it NULL); `source_workflow='Krez-Transcript-Ingest-OneShot'` is the primary audit discriminator
  5. **(v3 corrected — C2 fix)** `processing_status='manual_ingested'` (canonical enum, Phase 1 prerequisite); not the audit-trail-forging `'embedded'` placeholder
  6. Krez `client_folder_registry` row + `domain_alias` rows pre-inserted (P1.1) post Layer-2 v1 T+0
  7. `organizer_email` is a Krez attendee email (not CEO) — preserves correct domain-key routing semantics
  8. **(v3 added — I3 fix)** Operator attestation on recording-consent + evidence reference, captured verbatim in this Deviation entry; R7 verifies attestation presence (cannot independently verify consent)
  9. Workflow named with `OneShot` suffix and deactivated post-fire
  10. **(v3 added)** Empirical Gemini-Notes detection probe run on real Krez file before fire (I4 fix)

  **Surface controls (4 process):**
  11. `/sb-closeout` invoked after fire to sync handoff + EOW + Implementation Plan + this register + **(v5 narrowed)** Admin guide §9 FAQ clarification (Q&A on summary-as-metadata) + MEMORY index entry
  12. **(v5 narrowed)** Policy Alignment §P1.4.5 — classification question (summary-as-metadata) logged for R7 evaluation, NOT a policy override. If R7 returns OK on classification, no Admin guide rewrite needed.
  13. **(v3 added — C5 sequencing; preserved in v5)** Layer-2 v1 T+0 schema migration is Phase 1 prerequisite; if slipped, fire path adapts via `archive_enforcement`-omit branch
  14. **(v5 simplified)** Phase 2 (Lane C) commitment recorded — Phase 2 ditches streaming-insert for `conference_ledger` (foundation revision per C4); §9 FAQ clarification added (small documentation alignment, not full Admin guide rewrite); WF-14 generalizes summary-embed pattern.
  15. **(v5 — Codex P3 fix)** Pinecone id format locked: `manual_<file_id>_<content_hash[0:8]>` — content-hash prevents silent overwrite if Drive file changes. Phase 2 WF-14 inherits this format for all manual-ingest sources (Fathom/Otter/Granola/Gemini Notes).
  16. **(v5 — Codex P2 fix)** Write order locked: BQ ledger row inserted FIRST with precomputed `pinecone_record_ids[]`, THEN Pinecone upserts. Inverts orphan-risk direction; Pinecone-failure-after-BQ-insert is recoverable via re-fire (idempotent on content_hash).

- **Reversibility (v3 added subsection)**: P1.6 rollback table specifies surface-by-surface effective time. Pinecone clears in ≤30 sec; BQ streaming-buffer rollback durable in ≤90 min worst case. T+90min reconciliation query is the audit gate for "fully clean" state. Operator runbook copy must include the 90-min callout — telling operator "rollback initiated" within 5 min vs "rollback fully durable" within 90 min are different communications.

- **Review cadence (v3 added subsection)**: Deviation #7 entry reviewed by R7 BEFORE Phase 1 fire; reviewed by Patricia + Ramona at the end of Phase 1 (post-Promote, before sprint close); reviewed by R7 again at Phase 2 §204 rewrite ratification (closes the deviation).

- **Related artifacts (v3 added subsection)**:
  - This plan: `reports/chris-daigle-our-chief-tingly-hopcroft.md`
  - Layer-2 v1 plan (cross-doc dependency): `reports/here-s-a-thread-that-streamed-wreath.md`
  - Policy override target: `docs/SingleBrain_Admin_Data_Handling_Guide.md` §204
  - SOP precedent shape: Deviations #5 (Round 5 cutover) + #6 (F-1 bundling)
  - Workflow artifacts (post-fire): `Krez-Registry-Insert-OneShot` + `Krez-Transcript-Ingest-OneShot` (deactivated, JSON archived)
  - Reconciliation query (post-fire T+90): see Verification checklist line for `conference_id` duplicate detection

- **Time-bound**: Deviation expires when Phase 2 WF-14 ratifies AND §204 is rewritten with stakeholder ack. If Phase 2 slips beyond one sprint, Deviation must be either renewed (re-justified to Patricia + Ramona) or revoked (Krez records purged from Pinecone; conference_ledger row preserved as audit history with explicit revoked-deviation reference).

### P1.6 Rollback (realistic timing, v2 corrected)

**(v2 corrected — Codex catch on streaming buffer)**: BQ `tabledata.insertAll` writes go through a streaming buffer that may persist ~90 minutes before flushing to durable storage. During that window, BQ DELETE statements are **delayed** (not rejected — they take effect when the buffer flushes). The original "≤5 min rollback" claim was wrong for the BQ side.

| Step | Surface | Action | Effective time |
|---|---|---|---|
| 1 | Pinecone | `delete` by id list (the N Pinecone record IDs from P1.3) | Immediate (≤30 sec) — Pinecone has no streaming buffer |
| 2 | BigQuery | `DELETE FROM conference_ledger WHERE conference_id = '<computed>'` (run via `9HBb8qpLat1hdVnL` clone) | DELETE issued immediately; takes effect when streaming buffer flushes (≤90 min worst case, often ≤10 min) |
| 3 | BigQuery (streaming-buffer workaround if rollback needs to be visible immediately) | INSERT a tombstone row with `processing_status='rolled_back'` + same `conference_id`; consumer queries dedupe via view filtering on tombstone presence | Immediate, but requires consumer-side awareness; fallback only |
| 4 | Registry (full-plan rollback only, not ingest-only) | `DELETE FROM client_folder_registry WHERE domain_key='<krez_canonical>'` + `DELETE FROM domain_alias WHERE canonical_domain_key='<krez_canonical>'` | Same streaming-buffer caveat applies if registry inserts went via streaming; if registry uses DML INSERT, immediate |

**Effective rollback window**: Pinecone clears in seconds; BQ clears within 90 minutes worst-case. Operator should expect "rollback initiated" within 5 min, "rollback fully durable" within 90 min.

**Pre-fire snapshot** (still required, takes ~2 min): capture current `conference_ledger` row count + `client_folder_registry` row count + Pinecone namespace stats for `caio-pending-review` BEFORE fire. Compare post-rollback to confirm restoration.

---

## Phase 2 — Lane C: Formalize WF-14 (target: next sprint, ~1–2 weeks)

### P2.1 Deliverables (v5 simplified)

1. **(v3 deferred; v5 preserved)** **`path_manual_transcript_ingest` enum extension** — pursued only if Layer-2 v1's `match_method` enum domain is amended to include manual-ingest values. If Layer-2 v1 owners decline, Phase 2 keeps `match_method=NULL` for manual-ingest rows permanently and uses `source_workflow` as the canonical discriminator.
2. **`conference_ledger` schema patch**: `ALTER TABLE … ADD COLUMN ingest_method STRING` with values `meet_auto | manual_summary | fathom_api | otter_export | granola_export | gemini_notes | other` — applied via SA-JWT scaffold, future-proofs all non-Meet sources. **(v5 amended)** value name `manual_summary` (was `manual_transcript` in v4) reflects summary-embed semantics.
3. **(v5 dissolved)** ~~Canonical `manual_ingested` `processing_status` value~~ — no longer needed. Existing `'embedded'` lifecycle value covers summary-embed semantics naturally.
4. **(v5 narrowed — was full Admin guide rewrite in v4)** **`Admin_Data_Handling_Guide.md` §9 FAQ clarification** with explicit acceptance criteria:
   - (a) §204 draft rewrite reviewed by R7 (`privacy-compliance-checker` agent) for compliance soundness
   - (b) Patricia (PM) acks the operational impact (PM Review gate language)
   - (c) Ramona (Head of Ops) acks the policy text + scope of authorization
   - (d) Handoff section in next dated `SingleBrain_Handoff_*.md` calling out the policy change
   - (e) EOW patch in next Friday's `SingleBrain_EOW_*.md` with policy-change rationale
   - (f) MEMORY index entry updated if relevant (e.g., supersede prior `project_drive_governance.md` boundary mention)
   Closes the Phase 1 SOP Deviation #7 policy-override scope only when (a)–(f) all complete. Phase 2 cannot ratify without all six.
5. **(v3 corrected — C4 foundation revision)** **WF-14: Manual Transcript Ingest** workflow — clean, reusable, parameterized over source type. Topology generalizes Phase 1's one-shot but with: webhook trigger (not manual), source-type discriminator, per-source extraction adapters, shared embedding + upsert + ledger + Slack PM review tail. **Foundation revision**: WF-14 must NOT use `tabledata.insertAll` for `conference_ledger` writes (DML against streaming-buffered tables fails). Two viable patterns: (a) **load jobs** (batch INSERT via `bigquery.jobs.create` permission) — atomic, no streaming buffer, slower (~10s vs sub-second); (b) **DML INSERT only** with the table converted to non-streaming-buffer write surface — requires schema migration to a non-streaming-write table, larger scope. Phase 2 spec to choose between (a) and (b). MERGE DML for concurrent-fire idempotency works on either surface (since neither uses streaming buffer).
6. **R7 privacy-compliance full pass** on WF-14 — durable surface change requires the agent for the formalized version even though Phase 1 also ran R7
7. **(v3 simplified) Krez Phase 1 row backfill** — single targeted UPDATE adds `ingest_method='manual_transcript'` once Phase 2 schema migration adds the column. **No `match_method` reclassification needed** (already NULL per C1 fix). **No `processing_status` reclassification needed** (already `manual_ingested` per C2 fix Phase 1 prerequisite).
8. **Decommission `Krez-Transcript-Ingest-OneShot`** workflow (deactivate + archive JSON in `reports/`)
9. **SOP Deviation #7 closeout**: amend register entry to "RESOLVED — pattern formalized, policy §204 rewritten with stakeholder ack, `ingest_method` backfilled, streaming-buffer foundation revision applied"

### P2.2 Migration of Krez artifacts into WF-14 (v3 simplified)

- The synthetic `conference_id` does not change (sha256 of inputs is stable)
- **(v3)** Pinecone records do not need re-upsert AND do not need metadata-only update either — Krez never carried `match_method` (C1 fix locked it to NULL); no metadata change required
- BQ row gets a single targeted UPDATE adding `ingest_method='manual_transcript'` (only the new Phase 2 column needs backfill)
- Krez stays in `client_folder_registry` — no change required
- **(v3)** No `processing_status` migration needed — Phase 1 already shipped with canonical `manual_ingested` (C2 fix Phase 1 prerequisite)

### P2.3 Future non-Meet ingest sources (unblocked by P2)

Once WF-14 is live, these become single-PR adapter additions instead of fresh deviations:

- Fathom transcripts (planned per `cosmic-questing-sedgewick.md`, was blocked on cred auth + path enum)
- Otter.ai transcript exports
- Granola meeting summaries
- Gemini Notes (currently deferred to "WF-13 future build")
- Raw operator notes (typed Doc files)

---

## Critical files & artifacts to be modified

| Path | Phase | Edit type |
|---|---|---|
| n8n workflow `Krez-Registry-Insert-OneShot` (new, clone of `9HBb8qpLat1hdVnL`) | P1 | create |
| n8n workflow `Krez-Transcript-Ingest-OneShot` (new, clone of `9HBb8qpLat1hdVnL`) | P1 | create |
| BigQuery `client_folder_registry` | P1 | INSERT 1 row |
| BigQuery `domain_alias` | P1 | INSERT 0..N rows (alias domains) |
| BigQuery `conference_ledger` | P1 | INSERT 1 row |
| Pinecone namespace `caio-pending-review` | P1 | upsert N records (one per transcript file) |
| Slack PM Review channel | P1 | 1 message |
| [`docs/SingleBrain_SOP_Deviations.md`](../docs/SingleBrain_SOP_Deviations.md) | P1 | append Deviation #7 |
| [`docs/SingleBrain_Implementation_Plan.md`](../docs/SingleBrain_Implementation_Plan.md) | P1 | drift-surface (via `/sb-closeout`) |
| [`docs/SingleBrain_Handoff_2026_05_06.md`](../docs/SingleBrain_Handoff_2026_05_06.md) (new) | P1 | create at end-of-day via `session-handoff` |
| WF-11 Node 13 jsCode | P2 | add `path_manual_transcript_ingest` enum to canonical list |
| BigQuery `conference_ledger` | P2 | `ALTER TABLE ADD COLUMN ingest_method STRING` |
| n8n workflow `WF-14: Manual Transcript Ingest` | P2 | create |
| WF-14 R7 privacy-compliance review | P2 | new doc in `reports/` |
| SOP Deviation #7 | P2 | amend to RESOLVED |

## Reused functions / utilities (do not re-implement)

| Reuse target | Where | Why |
|---|---|---|
| SA-JWT one-shot scaffold | `9HBb8qpLat1hdVnL` (P2 DDL Schema Migration, idle) | Proven pattern for SA-JWT + BQ ops; ~1.95s exec budget; clone-and-swap-SQL is canonical |
| Pinecone upsert pattern | WF-11 Node 18 (httpRequest) | Headers + `jsonBody` form already validated against Pinecone API contract |
| OpenAI embed pattern | WF-11 Node 16 | `text-embedding-3-small` (1536 dims), cred reuse |
| Slack PM payload structure | WF-11 Node 18a | mirror exactly so PM Review UX is identical to Meet-originated meetings |
| Slack httpRequest | WF-11 Node 18b (id `55098a45-ecf6-4ee3-a742-0041491c1943`) | already validated topology pin |
| WF-11b-Promote subworkflow | id `90AxnfJckVb1X2Z1` (Promotion Routine) | handles `caio-pending-review → caio-engagements` move on Slack Promote click; reuse unchanged |

---

## Open assumptions (call out before fire; verify with user)

1. **Krez has a single canonical email domain.** If Krez uses multiple domains for the same business entity (e.g., `krezgroup.com` + `krez.io`), pick one canonical and add the rest as `domain_alias` rows.
2. **The "transcripts" placed in the folder are text-extractable.** If they're audio files (e.g., `.m4a`, `.mp3`), Phase 1 fails-loud at P1.2's MIME branch — operator must convert to text or add Whisper adapter (out of Phase 1 scope). **Confirm by Drive `files.list` MIME types in P1.2.**
3. ~~**The CEO is the organizer-of-record.**~~ **(v2 resolved)** — `organizer_email` must be a **Krez attendee email** for Node 13 domain-key routing to match. If no Krez attendee email exists (rare for in-person), use explicit `domain_key` override field with R3 verification of downstream node behavior.
4. **WF-13 (Query Interface) consumes the `caio-engagements` namespace post-Promote.** Verified — WF-13 (id `bRR9HP5YbiOK9XuC`) does Pinecone search only; no upsert. Once promoted, content is queryable.
5. ~~**No special legal / privacy / NDA handling required for Krez beyond standard SOP.**~~ **(v2 resolved)** — R7 privacy-compliance-checker now runs in Phase 1 (P1.4) BEFORE synthetic-fire. R7 BLOCK or unaddressed FLAG halts the plan. Specific surfaces R7 must check: CalECPA recording-consent for the in-person meeting, DSAR delete-readiness, controller scope, NDA exposure, §204 policy override scope.
6. **(v2 new)** **Krez transcript content is appropriate for AI-queryable storage.** This plan is the first content-into-Pinecone case. The user has explicit business need; Krez is a legitimate client; PM Promote gate provides the disclosure boundary. R7 must affirm this. If R7 returns FLAG on policy override, plan halts pending §204 rewrite (which becomes Phase 1 prerequisite, not Phase 2 deliverable).

---

## Verification checklist (E2E test path, v2 expanded)

After Phase 1 fire:

- [ ] **(v3) Phase 1 prerequisites PASS**: (a) Layer-2 v1 T+0 applied — `archive_enforcement` column queryable; (b) `manual_ingested` enum value added to schema (or Admin guide §49 lifecycle table updated if free STRING); (c) Operator attestation on recording-consent collected (Y/N + evidence)
- [ ] **R3 PASS**: `validate_node` + `tools_documentation` against live MCP schema — no BLOCKERs (BQ `tabledata.insertAll` op-string, Drive export + `files.list` extended field set, Pinecone upsert + update + id-prefix-collision-query shape, Slack httpRequest shape). **Pinecone id-prefix collision check**: zero hits required for computed `conference_id` prefix.
- [ ] **(v3 reframed) R3 boundary**: R3 verifies op-string-matches-MCP-schema only; runtime correctness on mode-dependent surfaces is owned by synthetic-fire
- [ ] **(v2) R7 PASS**: privacy-compliance-checker returns no BLOCK or unaddressed FLAG (CalECPA / NDA / DSAR / consent-attestation-captured / §204 override scope all confirmed)
- [ ] **(v3) Empirical Gemini-Notes-detection probe**: run `files.get` on one real Krez file, confirm detection signal works (`lastModifyingUser.emailAddress` + `description` field readable)
- [ ] **Synthetic-test fire PASS** (5 sub-checks): (i) SELECT-guard no-row path, (ii) BQ row inserted with `processing_status='manual_ingested'` + `match_method=NULL`, (iii) Pinecone vector queryable in `caio-pending-review`, (iv) Slack PM payload received, (v) **idempotency proof** — re-fire of same input AFTER ~10 min triggers SELECT-guard hard-stop (within streaming buffer window, layer 1 operator-discipline applies, not auto-detect)
- [ ] **(v5 PIVOT) Real fire PASS**: all 4 transcript files summarized + embedded, single `conference_id = 53dd312108056fb1`, **exactly 4 Pinecone records** under `manual_<file_id>_<content_hash[0:8]>` id format (one summary per file), single BQ row with `pinecone_record_ids[]` length = 4 + `processing_status='embedded'` + `match_method=NULL`
- [ ] **(v3 corrected — I8 fix) Pinecone direct query (pending-review verification)**: Pinecone direct API query confirms records present in `caio-pending-review` namespace with correct metadata block; do NOT claim WF-13 verification at this stage (WF-13 only queries `caio-engagements` post-Promote)
- [ ] **Slack Promote click**: PM (Patricia) clicks Promote → WF-11b-Promote (`90AxnfJckVb1X2Z1`) runs → records move to `caio-engagements`. **Confirm Promote handles `processing_status='manual_ingested'` rows without GHL match data** (R3 should have flagged any incompatibility; if Promote enum-checks `ghl_matched`, this is a Promote-side change scope — flag in v3 review)
- [ ] **WF-13 query test (engagements, post-Promote)**: query a Krez-specific term that should appear in transcript; confirm result includes Krez records from `caio-engagements`
- [ ] **(v3 added — C4 fix) T+90min reconciliation query**: `SELECT conference_id, COUNT(*) FROM conference_ledger WHERE conference_id = $cid GROUP BY conference_id HAVING COUNT(*) > 1` — must return zero rows. If duplicates detected, escalate to manual cleanup. Run via SA-JWT scaffold clone.
- [ ] **(v3 corrected) Audit trail**: `conference_ledger` row has `match_method=NULL` + `processing_status='manual_ingested'` + `source_workflow='Krez-Transcript-Ingest-OneShot'` + `organizer_email` is Krez-domain (NOT CEO domain) + populated `pinecone_record_ids[]`
- [ ] **`/sb-closeout`**: handoff + EOW patch + Implementation Plan drift surface + Deviation #7 entry + MEMORY index + per-file commit sequence

After Phase 2 ratification:

- [ ] WF-14 active and serving
- [ ] `conference_ledger.ingest_method` populated on all rows (backfill where needed)
- [ ] **(v2)** `conference_ledger.processing_status='manual_ingested'` backfilled on Krez row (replaces Phase 1's `'embedded'` placeholder)
- [ ] **(v2)** `Admin_Data_Handling_Guide.md` §204 rewritten — closes the policy-override scope of Deviation #7
- [ ] Node 13 emits `path_manual_transcript_ingest` enum on WF-14-routed records (no Krez row reclassification needed; canonical value already seeded in Phase 1)
- [ ] Krez one-shot workflow deactivated and JSON archived
- [ ] Deviation #7 amended to RESOLVED
- [ ] First non-Krez source onboarded under WF-14 to validate generalization (Fathom or Otter)

---

## Sources of truth update list (v4 added — consumed by post-execution `/sb-closeout`)

This list captures every doc that needs updating to align with the chunking amendment. Plan mode prohibits editing these files directly; they are updated post-fire via `/sb-closeout` per Single Brain convention. **Each entry must produce a separate atomic commit** per the project's per-file commit rule (CLAUDE.md §"Git Commit Rules").

### Phase 1 fire prerequisites (must be addressed BEFORE fire)

| # | Source of truth | Update needed | Trigger | Owner |
|---|---|---|---|---|
| 1 | `docs/SingleBrain_Admin_Data_Handling_Guide.md` §49 lifecycle table | Add `manual_ingested` as a canonical `processing_status` value (Phase 1 prerequisite #2) | Before P1.1 fire | Plan execution (post-plan-mode) |
| 2 | Same file §2 + §9 + §204 | Acknowledge override scope in Deviation #7 entry. **Documentary rewrite of §2/§9/§204 is Phase 2 deliverable** (acceptance criteria in §P2.1 row 4); for Phase 1, override is logged in Deviation #7 as time-bound exception. | Before P1.2 fire (Deviation #7 written) | Plan execution |
| 3 | `docs/SingleBrain_SOP_Deviations.md` | Append Deviation #7 entry (matching #5/#6 structure with Surface/Process/Reversibility/Review-cadence/Related-artifacts subsections) | Before P1.2 fire | Plan execution |

### Phase 1 post-fire updates (`/sb-closeout` invocation)

| # | Source of truth | Update needed | Trigger | Owner |
|---|---|---|---|---|
| 4 | `docs/SingleBrain_Handoff_2026_05_07.md` (new) | Document Krez Phase 1 fire: 4 files / ~248 Pinecone records / 1 BQ row / Slack PM Promote pending; reference Deviation #7 + this plan + fire-prep artifact | Post-fire | `/sb-closeout` |
| 5 | `docs/SingleBrain_EOW_2026_05_08.md` (Friday regen) | Phase 1 ingest line item; chunking convention codified; precedent set for non-Meet ingest sources | EOW Friday 2026-05-08 | `/sb-closeout` |
| 6 | `docs/SingleBrain_Implementation_Plan.md` | Add WF-11 chunking section parallel to WF-02 (line 144+148) and WF-05 (line 176+179): reference `manual_<file_id>_chunk_<idx>` format + 500-token chunks + paragraph/heading-based recursive split. Document this is the canonical Phase 2 WF-14 inheritance. | Post-fire | `/sb-closeout` |
| 7 | `docs/SingleBrain_BigQuery_Schema_Step17.md` | Update `pinecone_record_ids[]` ARRAY field comment (currently implies ~1 per row): "1..N record IDs per recording (depends on chunking strategy; metadata-only WF-11: ~1; chunked transcript ingest: ~248 for typical 500KB-of-text meeting). DSAR cascade-delete must iterate full array." Lines 87-90, 109, 225. | Post-fire | `/sb-closeout` |
| 8 | `reports/single-brain-world-model-boundary-register.md` Row 5 (Pinecone Top-K Query Response) | Add a "Status (2026-05-07)" sub-row noting Krez Phase 1 introduced chunked Pinecone records; cross-link to this plan; flag that WF-13 dedup-by-`meeting_uid` is now a Layer-2 v1 prerequisite per cross-doc dependency. | Post-fire | `/sb-closeout` |
| 9 | `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\MEMORY.md` (auto-memory) | New entry: `project_krez_phase1_ingest_live.md` — "2026-05-07 Krez Phase 1 chunked transcript ingest fired; manual_<file_id>_chunk_<idx> convention codified; SOP Deviation #7 active until §2/§9/§49/§204 rewrite ratifies." | Post-fire | `/sb-closeout` |
| 10 | `reports/krez-fire-prep-2026-05-06.md` (companion artifact) | Update with v4 chunking amendment details: 500-token chunks, manual_<file_id>_chunk_<idx> format, ~248 record-count expectation, runtime-actual record IDs after fire. | Post-fire | `/sb-closeout` |

### Phase 2 (next sprint) updates

| # | Source of truth | Update needed | Trigger | Owner |
|---|---|---|---|---|
| 11 | Admin guide §2 + §9 + §49 + §204 | Full rewrite per §P2.1 row 4 acceptance criteria: R7 review + Patricia + Ramona ack + handoff section + EOW patch + MEMORY index entry | Phase 2 ratification | Phase 2 execution |
| 12 | Layer-2 v1 plan (`reports/here-s-a-thread-that-streamed-wreath.md`) — WF-13 query response section | **Cross-doc dependency (A4)**: add WF-13 dedup-by-`meeting_uid` gate OR confirm BQ-side meeting-id-lookup-after-semantic-search is the response source. Layer-2 v1 owners must address before Stage 2 ratification. | Layer-2 v1 Stage 2 prep | Layer-2 v1 owners (NOT Krez plan execution) |
| 13 | `reports/head-of-operations-is-gleaming-globe.md` synthetic-test plan (line 108-110) | Update Pinecone cardinality verification gate: expect N records for chunked ingest, not 1. | Pre-flight test re-spec | Plan execution / Drive blueprint owners |

### Cross-doc dependencies (NOT updated by this plan)

- **Layer-2 v1 plan** (`here-s-a-thread-that-streamed-wreath.md`): WF-13 dedup gate (#12 above) is OUT of Krez plan scope. Krez chunking forces the question; Layer-2 v1 owners decide. If Layer-2 v1 ratifies Stage 2 before WF-13 dedup is added, WF-13 queries against `caio-engagements` post-Krez-Promote will return ~248 result rows for queries that hit Krez content — operational issue but not a data-integrity issue.
- **Implementation Plan** WF-02 / WF-05 chunking specs: existing convention is the source of truth Krez Phase 1 inherits FROM. No change needed to WF-02 / WF-05 specs.

---

## Risks & mitigations

| Risk | Likelihood | Severity | Mitigation |
|---|---|---|---|
| Drive folder contains audio (not text) — Phase 1 ingest fails | Medium | Medium | P1.2 fail-loud on `audio/*` MIME; if audio detected, add Whisper node before re-fire (out of scope for Phase 1) |
| Drive folder contains Gemini-Notes-generated docs (system explicitly defers Gemini Notes) | Medium | Medium | **(v2)** P1.2 fail-loud on Gemini-bot creator email; operator must explicitly acknowledge override before re-fire |
| Krez attendees include only @gmail.com / generic addresses — Node 13 routing fails to match registry | Medium | Medium | **(v2 corrected)** Use a Krez **business-domain** attendee email (e.g., `someone@krezgroup.com`) as `organizer_email`. If only generic addresses exist, fall back to explicit `domain_key` override field on synthetic row + R3-verify downstream nodes honor override |
| Operator runs ingest twice within ~90 min streaming-buffer window → duplicate Pinecone records (idempotent overwrite) + duplicate BQ row (SELECT-guard misses) | Medium | High | **(v3 corrected — C4 fix)** Three-layer idempotency: (i) operator discipline / Slack-approval-per-fire; (ii) best-effort BQ SELECT-guard against durable storage (catches re-fires *after* buffer flush); (iii) T+90min reconciliation query as audit gate. SELECT-guard is NOT primary dedupe — operator discipline is. Phase 2 fixes this at foundation by ditching streaming-insert. |
| ~~`match_method='path_manual_transcript_ingest'` value seeded before Phase 2 enum-emit logic ships~~ | — | — | **(v3 superseded — C1 fix)** Risk no longer applies: Krez row leaves `match_method=NULL` per Layer-2 v1 row-type scoping. `source_workflow` is the audit discriminator. |
| **(v3 added — C1)** `match_method` enum domain collision with Layer-2 v1 plan | — | — | Resolved by writing NULL on Krez row; Layer-2 v1 explicitly scopes `match_method` to GHL-matched rows. No collision possible. |
| **(v3 added — C2)** `processing_status='embedded'` on Krez row would be picked up by ready-to-promote queries as if it had transitioned through `discovered/fetched/copied` | — | — | Resolved by Phase 1 prerequisite: `manual_ingested` enum value added to schema before fire. Krez writes the canonical lifecycle marker. |
| **(v3 added — C5)** Krez registry INSERT fails with "Unrecognized name: archive_enforcement" if Layer-2 v1 hasn't applied | Low | Medium | Phase 1 prerequisite gate: Layer-2 v1 T+0 must apply first; if slipped, INSERT path adapts via `archive_enforcement`-omit branch (preserves default-NULL behavior). |
| **(v3 added — C4 forward-looking)** Phase 2's planned BQ MERGE DML pattern is broken on streaming-buffered tables | High (will manifest if not addressed) | High | Phase 2 deliverable #5 expanded: WF-14 must use load jobs OR DML-only INSERT (non-streaming-buffer write surface). Foundation revision in Phase 2 spec. |
| PM Patricia rejects the ingest at Slack review (content not promote-worthy) | Low | Low | Standard rejection path keeps content in pending-review namespace; ingest itself is not undone |
| WF-13 queryable date-window excludes the synthetic `meeting_date` | Low | Medium | Confirm WF-13 has no date-floor before fire; if it does, set `meeting_date` to a date within the window |
| **(v2 new)** R7 surfaces a privacy block (CalECPA / NDA / DSAR / consent) | Medium | High | Plan halts at R7 verdict; Krez ingest deferred until Krez party confirms recording consent + (if applicable) NDA scope is amended. Registry rows can stay (passive) or roll back per operator preference |
| **(v2 new)** §204 policy override is challenged by future audit | Low | Medium | Deviation #7 entry + Policy Alignment section §P1.4.5 + time-bound expiration = clear audit trail; Phase 2 supersedes within one sprint |
| **(v2 new)** Streaming-buffer rollback delay (~90 min) confuses operator into thinking rollback failed | Low | Low | P1.6 rollback table + tombstone-row workaround documented; operator runbook copy includes "rollback fully durable in ≤90 min" callout |
| **(v2 new)** Same-day same-title meeting collision on `conference_id` | Low | Medium | `session_n` qualifier in P1.0 inputs + hash inputs (default 1; bump for second session) |
| **(v2 new)** Hash-input normalization drift (operator types title differently across re-fires) | Low | Low | Normalization Code node in P1.2 (lowercase + collapse-whitespace + ISO date) — same logical inputs always hash to same `conference_id` |
| ~~**(v4 — A1)** Chunking convention drift~~ | — | — | **(v5 dissolved)** No chunking; convention question moot. |
| ~~**(v4 — A2)** ~248 records exceed scale~~ | — | — | **(v5 dissolved)** 4 records, no scale concern. |
| ~~**(v4 — A4 cross-doc)** WF-13 result-explosion from chunks~~ | — | — | **(v5 dissolved)** 4 records per meeting; no dedup needed. |
| **(v5 amended — A3)** R7 surfaces classification challenge (summary-as-metadata vs summary-as-transcript-content) | Low | Medium | Pre-fire R7 dispatch with explicit classification framing. If FLAG/BLOCK, plan halts; remediate via Admin guide §9 FAQ pre-fire clarification + Patricia/Ramona Slack ack. Much narrower scope than v4's full Admin Guide rewrite. |
| **(v5 new)** LLM summary quality is poor / misses key decisions or commitments | Medium | Medium | Synthetic-test fire (P1.4 sub-check) inspects summary text quality. Operator reviews PM-Slack-payload summary preview before clicking Promote. If summary quality unacceptable, re-fire with refined prompt (idempotent on content_hash but new prompt → new summary). Worst case: roll back, refine, re-fire. |
| **(v5 new)** LLM summary leaks verbatim quotes that R7 would consider transcript-content (defeating the §2/§9 preservation argument) | Low | Medium | Summary prompt explicitly instructs: "Preserve specific names, numbers, and quotes verbatim ONLY where they signal a decision or commitment." R7 reviews summary samples for verbatim-quote density. If R7 flags excess quoting, re-fire with prompt amendment (e.g., "paraphrase rather than quote unless legally binding language"). |
| **(v5 new — Codex P3)** Drive file changes mid-fire-window cause content_hash mismatch | Low | Low | Content-hash computed at read time; embedded in Pinecone id. If Drive file changes after read but before BQ insert, BQ row references id with hash from pre-change content. Re-fire produces new id (new content_hash); old id can be cleaned up or kept as snapshot. Operator-discipline avoids mid-fire updates. |
| **(v5 new — Codex P2 write-order)** Pinecone failure after BQ insert leaves "BQ references non-existent vectors" orphan | Low | Low | This is the SAFER orphan direction (no PII in Pinecone with no audit trail). Recovery: re-fire summary+embed step (idempotent on content_hash). Pinecone id stability means re-upsert overwrites cleanly. T+90 reconciliation query verifies BQ↔Pinecone consistency. |

---

## Next action (after plan approval, v4 amended)

**Already complete as of 2026-05-07** (executed under earlier plan version + Auto Mode session before plan-mode re-entry):

1. ✅ P1.0 inputs collected (8 items, see fire-prep artifact)
2. ✅ Drive `files.list` probe fired (workflow `VAoQIelhOhV8NBd7`, exec PASS, recommendation: PROCEED) — confirmed 4 markdown files, no Gemini-bot creator, all extractable. **Probe workflow is currently still ACTIVE on production** awaiting deactivate authorization (low priority — webhook-only, idle cost zero).

**Remaining steps post-v4-approval:**

3. **Address Phase 1 prerequisites** (per §P1.0): Layer-2 v1 T+0 status verified (Branch B confirmed) + Admin guide §49 documents `manual_ingested` + Admin guide §2 + §9 + §204 override scope acknowledged in Deviation #7 entry
4. **Deactivate** probe workflow `VAoQIelhOhV8NBd7` (one-shot complete; awaiting auth)
5. **Draft `Krez-Registry-Insert-OneShot` JSON** (Branch B path — omit `archive_enforcement`) → R1 → R2 `/co-validate` → R3 → activate → fire → verify (registry rows visible via SELECT probe) → deactivate
6. **Draft `Krez-Transcript-Ingest-OneShot` JSON** with **v4 chunking topology** (500-token chunks, paragraph/heading recursive split, `manual_<file_id>_chunk_<idx>` id format, ~248 records expected) + v3 controls (SELECT-guard, Pinecone collision check, Gemini-creator check, fail-loud audio + non-extractable branches, hash-input normalization) → R1 → R2 → R3 → **R7 privacy-compliance with expanded §2/§9/§49/§204 override scope** → synthetic-test fire (5 sub-checks incl. idempotency proof) → real fire → verify
7. **Draft SOP Deviation #7 entry** in `docs/SingleBrain_SOP_Deviations.md` (matching Deviation #5/#6 structure with Surface/Process/Reversibility/Review-cadence/Related-artifacts subsections)
8. **Slack PM Review** lands → wait for Promote click → confirm WF-11b-Promote handles `processing_status='manual_ingested'` rows correctly (R3 pre-check)
9. **T+90min reconciliation query** to confirm no duplicate `conference_id` rows
10. **`/sb-closeout`** to sync sources of truth per **§Sources of truth update list** above (10 post-fire items + 3 Phase 2 items + 1 cross-doc dependency flag) + per-file commit sequence
11. **Phase 2 spec** drafted in a separate `reports/` plan file next sprint with explicit Admin guide §2 + §9 + §49 + §204 rewrite (with stakeholder ack acceptance criteria) + canonical `manual_ingested` status + WF-14 webhook topology + load-jobs/DML-only ledger writes (foundation revision per C4) + Layer-2 v1 WF-13 dedup gate dependency resolution

---

## Appendix A: Path 3 `$vars` Setup Guide (n8n UI — operator action, ~5 min)

**Trigger**: Summary-ingest workflow `s5EK6KbuTbh0zk5k` fired 2× (2026-05-07 19:00, 19:07 UTC) and erred at line 53: `OPENAI_API_KEY var missing`. Five `$vars` referenced by the workflow's jsCode are not yet defined on the n8n instance. Path 3 (chosen) = operator adds the 5 vars on n8n UI; path preserves the audit-clean drafted workflow.

**Why this path** (vs restructuring to native httpRequest + credential dropdowns): the v5 single-Code-node design is reviewed + approved + R3-passed + R7-cleared; restructuring re-triggers the review chain. Adding 5 `$vars` is a 5-minute UI action that uses the same project-blessed pattern that `SA_PEM_B64_1/2/3` already use successfully (and that `Krez-Registry-Insert-OneShot` just proved at 2026-05-07 18:55 UTC).

### Prerequisites

- n8n cloud Owner role on `https://chiefaiofficer.app.n8n.cloud` (required to add instance-level Variables)
- Browser-tab access to n8n cloud + the existing credentials listed below (tabs to open in parallel for faster copy-paste)

### Step 1 — Open the n8n Variables UI

1. In n8n cloud, click **Settings** (gear icon, lower-left).
2. Click **Variables** in the side menu.
3. Confirm the page loads with a "Add new variable" button. (If absent, your n8n plan does not include Variables — escalate; restructuring to native httpRequest + credentials would be needed instead.)

### Step 2 — Add 5 variables (in order; case-sensitive names)

For each variable below, click **"Add new variable"**, paste the **Key** exactly (uppercase + underscores; case-sensitive), paste the **Value**, and click **Save**.

| # | Key (exact, case-sensitive) | Value source |
|---|---|---|
| 1 | `OPENAI_API_KEY` | n8n Credentials → **OpenAi account 5** (id `YqxXkKURCyKobC9u`). Click the credential → click "Edit" → copy the **API Key** field value → paste as variable Value. |
| 2 | `PINECONE_PENDING_HOST` | n8n Workflows → **WF-11: Meet Recording Sync** (id `IVkTrwmXcpuGDu6J`) → Node 18 - Pinecone Upsert → copy the URL field's host portion (everything between `https://` and `/vectors/upsert`). Surface in chat for the literal value if you'd prefer; it's a Pinecone serverless index host. |
| 3 | `PINECONE_API_KEY` | n8n Credentials → **Header Auth account 7** (id `dLsCvbOR6ZiiYtsR`). Click → Edit → copy the **Value** field of the `Api-Key` header → paste as variable Value. |
| 4 | `SLACK_PM_REVIEW_CHANNEL` | n8n Workflows → WF-11 → Node 18b - Slack PM Review (id `55098a45-...`) → copy the `channel` field from the request body. Or use the channel ID found in Slack desktop → channel details → "Channel ID: CXXXXXXXXX". (Slack API accepts both `#channel-name` and `CXXXXXXXXX` — channel ID is more reliable.) |
| 5 | `SLACK_BOT_TOKEN` | n8n Credentials → **Slack — Single Brain Bot** (id `NpdCtykdIkaO27xc`). Click → Edit → copy the **Access Token** field (or `Bearer xoxb-...` token) → paste as variable Value. |

### Optional 6th variable (non-blocking)

- `PINECONE_ENGAGEMENTS_HOST` — host for the `caio-engagements` Pinecone namespace (post-Promote). If absent, the workflow's collision check skips the engagements namespace. Same source pattern as `PINECONE_PENDING_HOST` but for the engagements index. **Skip if uncertain** — Phase 1 fire is into pending-review only.

### Step 3 — Verify the 5 vars are saved

1. Refresh the Variables page; confirm all 5 keys appear in the list with non-empty Values.
2. Spot-check capitalization: `OPENAI_API_KEY` (not `OpenAI_API_Key` or `openai_api_key`). The workflow's `if (!OPENAI_API_KEY) throw` guard at line 53 is case-exact.

### Step 4 — Signal ready in chat

Reply with **"vars added"** or **"ready"** — agent will:
1. Re-activate workflow `s5EK6KbuTbh0zk5k` via `n8n_update_partial_workflow`
2. Fire webhook via `curl POST https://chiefaiofficer.app.n8n.cloud/webhook/krez-transcript-ingest-2026-05-07`
3. Wait ~30-60 sec (4× LLM summary + 4× embed + 4× Pinecone upsert + 1× BQ insert + 1× Slack send)
4. Read response from `n8n_executions` (success → `overall_pass:true` + 4 Pinecone upsertedCount=1 + 1 BQ insertId + 1 Slack ts)
5. Deactivate workflow
6. Surface diagnostics + next-step (Slack PM Promote — operator clicks button in PM Review channel)

### Common pitfalls + recovery

| Pitfall | Symptom | Recovery |
|---|---|---|
| Case mismatch on var key | Same `OPENAI_API_KEY var missing [line 53]` (or another var name) error | Re-check spelling on the Variables UI; rename to exact uppercase form |
| Project-scope vs user-scope variable | Same error if scope is wrong | n8n cloud Variables are instance-level project-scoped by default; verify by checking that other workflows already using `$vars.SA_PEM_B64_*` work (they do — registry insert just succeeded) |
| Propagation delay after save | Same error within ~10 sec of saving | n8n caches some var lookups; wait 30 sec after save before retry |
| Slack channel name with `#` prefix | Slack `chat.postMessage` returns `error: 'channel_not_found'` | Try the channel ID `CXXXXXXXXX` form instead (find via Slack desktop channel details) |
| Pinecone host URL has trailing path | Workflow `pineconeFetch` errors with `URL parse error` or 404 | `PINECONE_PENDING_HOST` should be **just the host** (e.g., `xyz.svc.region.pinecone.io`), no `/vectors/upsert` suffix |
| Pinecone API key wrong format | Workflow errors with `pinecone_collision_check` 401 / 403 | Pinecone keys start with `pcsk_...` (serverless) or are random hex (legacy). Confirm by trying the key against Pinecone CLI `pc auth login` if available |

### Rollback if Phase 1 fire goes badly post-vars-fix

Documented in §P1.6 Rollback (above). Specifically:
- Pinecone delete by id list (4 ids); ≤30 sec
- BQ DELETE on `conference_id='53dd312108056fb1'` (90-min streaming-buffer caveat)
- Registry row stays (Krez is a permanent client per Decision table)

---

*This plan was drafted under `superpowers:writing-plans` discipline + Single Brain operations conventions (`CLAUDE.md`). v5.1 + Path 3 setup guide added 2026-05-07. Once vars are added, fire sequence resumes per Appendix A Step 4.*
