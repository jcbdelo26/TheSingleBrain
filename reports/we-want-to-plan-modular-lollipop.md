# Plan — Verbatim Substrate Pivot (`we-want-to-plan-modular-lollipop`)

**Slug**: `we-want-to-plan-modular-lollipop`
**Authored**: 2026-05-23
**Author**: Claude (Opus 4.7, 1M ctx) under `/batch` plan-mode orchestration
**Type**: substrate-pivot-plan
**Workstream**: WF-11 + new `conference_transcripts` substrate
**Status**: draft v2 (post-co-validate Codex pass + operator tier choice)
**Supersedes**: aspects of v5 pivot (2026-05-07, EOW line 340; `reports/krez-transcript-summary-ingest-workflow-v5.md`)
**Co-validate signal**: Codex 2026-05-23 returned 7 findings; 5 accepted in full + 2 with operator-acknowledged compromise. My parallel review surfaced 10 issues; 8 accepted, 2 overridden. Net 13/14 issues integrated. See "Co-Validate Findings Applied" section at end.

---

## Section 0 — The Plan in 4 Deliverables (Codex Reframe, Accepted)

Codex's "Better Shape" reframe — collapsed conceptual model overlaid on the 14 git-worktree units below. The 14 units remain (for git-worktree isolation), but they group into these 4 deliverables ordered by importance to substrate trust:

| Deliverable | Purpose | Units | Why first/last |
|---|---|---|---|
| **1. PRESERVE** | BQ canonical store + chunk schema + content-hash + idempotency | U8, U11 | **Highest priority** — every day this is missing, meetings drift toward irrecoverable Drive deletion |
| **2. INDEX** | Pinecone chunk index with retrievable verbatim text + ordered metadata | U7, U8 (Pinecone half), U14 | Activates Pinecone reads for agents; requires PRESERVE first |
| **3. BACKFILL** | Continuous TTL-aware worker + multi-factor priority + failed-extraction quarantine | U9 | Race against per-meeting 180-day TTL |
| **4. MIGRATE CONSUMERS** | Hermes citation resolver (Drive→BQ); R7 P9-P13; governance ratification | U1, U2, U3, U4, U5, U6, U10, U12, U13 | Governance follows preservation, not blocks it |

**Per Codex F5**: Do NOT block PRESERVE on governance. Spec units (U7, U8, U11) can land in parallel with governance units (U1-U6). Only the *apply* of PRESERVE work waits on governance ratification.

---

## Context

**Why this change is being made.** Drive folders containing meeting recordings and transcripts are deleted after 180 days by Drive-level retention enforcement (per-meeting rolling TTL, canonical per `docs/SingleBrain_Admin_Data_Handling_Guide.md:202`). The 2026-05-07 v5 architectural pivot — which keeps verbatim transcripts in Drive under ACL and only embeds summaries (~500 tokens) in Pinecone — assumed Drive was a durable archive. That assumption is empirically false: Drive is a cache, not an archive.

Consequence: any agent (Hermes, future retrieval agents, post-call analytics) that depends on Drive-resident verbatim for citation anchoring or full-text recall **will silently break per-meeting on each transcript's 180-day anniversary** (canonical Drive TTL per `docs/SingleBrain_Admin_Data_Handling_Guide.md:202`). The substrate must own the verbatim record.

**Intended outcome.** Single Brain becomes the canonical store for every word of every meeting:
- **BigQuery `high-bee-492616-f4.single_brain_audit.conference_transcripts`** — canonical, queryable, indefinite retention, partitioned + clustered for scale
- **Pinecone `caio-engagements-transcripts`** — semantic-search cache, re-indexable from BQ, separate from existing `caio-engagements` (summary recall) namespace

Two-tier means Pinecone schema evolution (Wave 3 lens-lift per Charter §9.2) does not destroy the corpus — BQ is source-of-truth, Pinecone is cache.

**This plan reverses the v5 pivot deliberately.** v5 was correctly chosen for the Drive-durable assumption that has since become false. SOP Deviation #11 will log the reversal explicitly.

---

## Decision Locks (from clarifying-question phase)

| Decision | Value | Rationale |
|---|---|---|
| E2E recipe | WF-11 synthetic test + per-unit preflight-receipts JSON | Per Path D Stage 1a lesson: runtime gate beats static validation |
| Retention | **Indefinite — never auto-delete** | Substrate owns the record forever; DSAR via soft-delete tombstone + content-hash legal hold |
| G-B Layer-2 v1 | Hard prerequisite for W3+ | Prevents `client_folder_registry` ALTER collision |

---

## Constraints Summary (from 3 research agents + 6 lens reports)

1. **G-B Layer-2 v1 COMPLETE (2026-05-24)**. All 8 DDL ops applied successfully per `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` (8/8 PASS, step7 via remediation workflow `dbcEuCrAbDRU2LqN` after BQ ALTER ADD COLUMN DEFAULT NULL gotcha — now documented in [CLAUDE.md:101](CLAUDE.md#L101)). Preflight gate passed per `active/verification/preflight-receipts-G-B-Layer-2-v1-Apply-2026-05-24.json`. Original BLOCKED state and 5-receipt sequence per `feedback_preflight_gate_clone_template_idiom.md` (fixture-first → clone → SA-JWT health → re-gate) successfully traversed. U8a-apply + U16-apply unblocked.
2. **K2 authorization rule**: `client_slug` is the only valid authz fact; `domain_key` is identity-not-authz. `hermes_authorization` table currently missing `client_slug` column — must be added.
3. **Charter §9.2 Wave 3 lens-lift collision risk**: `call_type` and `client_slug` are scheduled to move OUT of substrate via `lens_decisions`. New `conference_transcripts.client_slug` is documented as **bridge column** with explicit Wave 3 migration plan in ADR-0002.
4. **Fixture-first pattern mandatory**: every unit that runs sb-preflight-receipts requires `active/verification/fixtures/<unit-slug>-seed.json` to exist before gate PASS.
5. **R7 P1-P8 only today**: extension to P9-P13 must land before any verbatim-ingest workflow fires.
6. **WF-11 splice points**: amendment nodes X1-X7 inject **after route-context convergence** via fan-outs from `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)`, preserving both existing connections into `Node 16 - OpenAI Embedding`. This supersedes the earlier "after Node 10" shorthand after A3 preflight found live WF-11's Node 10 is `Node 10 - Copy to Teams Drive`, not a calendar lookup.
7. **SA-JWT clone-template**: `9HBb8qpLat1hdVnL` (P2-DDL-Apply, 3 nodes, INACTIVE) is canonical clone-source for both forward-ingest amendment and backfill workflow.

---

## Critical Files to be Modified

| Path | Purpose | Worker unit |
|---|---|---|
| `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md` | NEW — architectural reversal | U1 |
| `docs/SingleBrain_Substrate_Charter_v0.md` §10.2 | AMEND — substrate owns verbatim | U2 |
| `docs/SingleBrain_SOP_Deviations.md` | APPEND — Deviation #11 | U3 |
| `docs/SingleBrain_DecisionActionTracker.md` | APPEND — Pre-build Gate outcome rows | U4 |
| `.claude/agents/privacy-compliance-checker.md` | EXTEND — P9-P13 rules | U5 |
| `docs/SingleBrain_Admin_Data_Handling_Guide.md` §2/§9/§49/§204 | AMEND — substrate now owns verbatim | U6 |
| `reports/wf11-verbatim-ingest-amendment-spec.md` | NEW — WF-11 X1-X7 node spec | U7 |
| `reports/conference-transcripts-bq-pinecone-schema.md` | NEW — DDL + Pinecone namespace + pinecone_query_audit spec | U8a |
| `reports/pinecone-k2-client-contract.md` | NEW — canonical spec for K2 enforcement helper (per `/grill-with-docs` Q14+Q16) | U8b |
| `reports/wf-verbatim-backfill-workflow-spec.md` | NEW — clone of `9HBb8qpLat1hdVnL` for backfill (continuous + reclaim sub-mode) | U9 |
| `high-bee-492616-f4.single_brain_audit.conference_doc_reachability_audit` (BQ table) | NEW — 5-state Drive reachability audit table (per Q17 Lens 2) | U9 (folded into reclaim sub-mode) |
| `active/verification/reclaim-receipts/<conference_id>-<date>.json` | NEW — per-conference reclaim reconciliation receipts (per Q17 Lens 3 S5) | U9 (folded into reclaim sub-mode) |
| `reports/hermes-citation-surface-migration-spec.md` | NEW — Hermes Drive→BQ migration spec | U10 |
| `active/verification/fixtures/verbatim-pivot-seed.json` | NEW — fixture for sb-preflight-receipts (consumed by U5) | U11a |
| `active/verification/contract-tests/pinecone-k2-client-fixtures.json` | NEW — contract-test fixture set covering 6 `result_class` outcomes (per Q16, consumed by U8b CI gate) | U11b |
| `reports/INDEX.md` | APPEND — register all new slugs | U12 |
| `MEMORY.md` (claude-mem index) | APPEND — pointer entries for plan | U13 (closeout-action, non-PR) |
| `reports/pinecone-tier-upgrade-rationale-2026-05-23.md` | NEW — Pinecone tier decision memo (Builder lock + 6 upgrade triggers + 4-lens synthesis) | U14 |
| `reports/pinecone-re-embed-from-bq-runbook.md` | NEW — DR procedure (substrate-trust gate replacing Standard backup) | U15 |
| `reports/client-scope-assignments-substrate-primitive.md` | NEW — third substrate table separating K2 authz from transcripts (Architecture lens + residency_override_* columns absorbed per BLOCKER #3) | U16 |
| `reports/affirmative-us-classification-counsel-gate.md` | NEW — counsel-signoff gate + affirmative-US classification + 5-state counsel response machine (3 Compliance BLOCKERS) | U17 |
| `reports/operator-on-call-degraded-mode-recovery-runbook.md` | NEW — operational machinery the plan depends on (Operations findings) | U18 |
| `docs/adr/0003-default-to-progress-p0-preempt-scheduling-discipline.md` | NEW — ADR for DPP pattern (per `/grill-with-docs` Q7+Q8, absorbed into U18 PR per BLOCKER #4) | U18 (sibling commit) |
| `.github/workflows/k2-contract-test.yml` | NEW — CI workflow for U8b/U11b K2 contract-test drift gate | U18 (sibling commit) |

---

## Existing Functions / Patterns to Reuse

| Pattern | Source | Reuse in unit |
|---|---|---|
| SA-JWT one-shot workflow (3 nodes: webhook→code→respond) | `9HBb8qpLat1hdVnL` (template) | U7 + U9 |
| BQ partitioning + clustering DDL pattern | `reports/p2-bq-ddl-tables.sql:28,47,66` | U8a |
| Pinecone ID generation `manual_<file_id>_<content_hash>` | Krez Phase 1 (line 514 v5 spec) | U7 + U9 (extend to `<conf_id>_<chunk_seq:04d>`) |
| 9-receipt sb-preflight-receipts skill | `.claude/skills/sb-preflight-receipts/SKILL.md:69-169` | All units that touch production state |
| R7 P1-P8 rule frontmatter shape | `.claude/agents/privacy-compliance-checker.md:43-98` | U5 |
| Two-zone Gemini doc parser (`📝 Notes` + `📖 Transcript` anchors) | Empirical from Gould 2026-05-22 sample | U7 |
| ADR template + frontmatter | `docs/adr/0001-pre-build-gate-design.md` + `docs/adr/README.md` | U1 |
| SOP Deviation row format | `docs/SingleBrain_SOP_Deviations.md:76-99` Deviation #0 template | U3 |

---

## Work Unit Decomposition (16 PRs + 1 closeout-action)

Each unit is self-contained, git-worktree-isolatable, and mergeable as an independent PR without depending on another unit's merge. Units are NOT sequenced by PR-merge order — they are sequenced by **activation order** (when the artifact is referenced by another live system).

**U14 added 2026-05-23** in response to operator question on Pinecone tier sizing: Starter tier is insufficient for indefinite-retention substrate workload (no backup/restore, no GDPR commitment, no RBAC). Upgrade to Builder ($20/mo flat) is load-bearing per 4-lens synthesis (3:1 STAY-ON-BUILDER consensus); Standard is documented upgrade target with 6 triggers.

**Restructure 2026-05-24 (per 5-lens Codex execution-tree review)** — 3 BLOCKERS + 4 structural fixes integrated:

| Restructure | Reason | Before | After |
|---|---|---|---|
| **U8 splits into U8a + U8b + reachability-into-U9** | Lens 3 BLOCKER — U8 carried 3 atomic surfaces | U8 = core schema + reachability audit + k2-client-contract | **U8a** = core schema + Pinecone namespace + pinecone_query_audit; **U8b** = k2-client-contract spec; reachability audit moves into U9 (its actual consumer) |
| **U11 splits into U11a + U11b** | Lens 3 BLOCKER — different consumers | U11 = both fixtures | **U11a** = verbatim-pivot-seed.json (consumed by U5); **U11b** = pinecone-k2-client-fixtures.json (consumed by U8b CI gate) |
| **U17 schema field moves to U16** | Lens 3 BLOCKER — hidden cross-PR dependency | U17 introduced `residency_override_status` column on `client_scope_assignments` | U16 owns ALL columns of `client_scope_assignments` including residency_override_*; U17 owns ONLY classification/state-machine semantics |
| **U1-U4 bundle into one governance PR (UG)** | Lens 3 HIGH — mutual cross-references | U1, U2, U3, U4 as 4 PRs | **UG (Governance Bundle)** = U1+U2+U3+U4 in one PR with 4 commits per CLAUDE.md "one commit per file" |
| **U18 + U19 merge into U18** | Lens 3 HIGH — U18 §8 references ADR-0003 from U19 | U18 PR + U19 PR | **U18** absorbs ADR-0003 authoring + K2 contract-test CI workflow authoring (U19 deleted; ADR-0003 + CI YAML become sibling commits in U18 PR) |
| **U13 removed from unit count** | Lens 3 MEDIUM + Lens 2 unit-count drift | U13 listed as non-PR closeout-action in 19-count | U13 moved entirely to "Post-Merge Operator Actions" section below; not counted as a unit |
| **U14 stays as memo-only PR** | Lens 3 confirms | (no change) | U14 unchanged |

### Canonical PR-unit count

**16 PRs total + 1 closeout-action (U13).** This is the canonical dispatch count for `/batch` Phase 2. The earlier "18 PRs" / "19 units" / "21 units" framings are SUPERSEDED.

| Bucket | Units | Count |
|---|---|---|
| Governance bundle (1 PR, 4 commits) | UG = U1 + U2 + U3 + U4 | 1 PR |
| Standalone spec/code PRs | U5, U6, U7, U8a, U8b, U9, U10, U11a, U11b, U12, U14, U15, U16, U17, U18 | 15 PRs |
| **Total PRs** | | **16 PRs** |
| Closeout-action (non-PR, user-scope) | U13 (MEMORY.md amendments) | 1 closeout |

### U1 — ADR-0002: Substrate owns verbatim, Drive ephemeral
**Files**: `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md` (new)
**Change**: Write ADR documenting the reversal of v5 pivot. Sections: Context (Drive 180-day TTL per canonical Admin Data Handling Guide), Decision (two-tier BQ+Pinecone), Reasoning (load-bearing: future architects need to understand why v5 was correct then wrong now), Consequences (indefinite retention, R7 extension, Hermes citation migration), Supersedes (cites v5 pivot decision), Tracker linkage.
**E2E**: skip e2e because doc-only.

### U2 — Charter §10.2 amendment + terminology correction (per `/grill-with-docs` 2026-05-23 Q1)
**Files**: `docs/SingleBrain_Substrate_Charter_v0.md` (edit §3.1 lines 24, 48 + add §10.2.1)
**Terminology correction (load-bearing, per Q1 resolution)**: Charter currently refers to "Fathom transcript chunks" at lines 24 and 48. This is wrong on two axes: (1) primary source is **Google Meet** via Gemini Notes, not Fathom; (2) what's currently in Pinecone `caio-engagements` is **summary chunks** (~500-token LLM summaries via WF-11 Node 16), NOT verbatim transcript chunks. Rename inline:
  - Line 24: `Fathom transcript chunks, conference_id linking` → `Google Meet summary_chunks (Gemini Notes via WF-11), conference_id linking`
  - Line 48: `Fathom transcript chunks (Pinecone caio-engagements)` → `Google Meet summary_chunks (Pinecone caio-engagements)`
**Change**: Add subsection §10.2.1 introducing **two distinct substrate primitives** for meeting content:
  - **`summary_chunk`** (existing, source = Gemini Meet Notes via WF-11): the post-v5-pivot baseline. Lives in Pinecone `caio-engagements`. One record per meeting. ~500 tokens.
  - **`verbatim_chunk`** (NEW): word-for-word slice of Google Meet verbatim transcript Doc (produced by Workspace Automatic Transcription). Lives canonically in BQ `conference_transcripts` (U8a); cached in Pinecone `caio-engagements-transcripts`. ~800 tokens per chunk with 100 overlap, preserving speaker labels. ~40 chunks per typical meeting.
  
  Declare verbatim_chunk as in-scope substrate primitive (was out-of-scope under v5). Reference ADR-0002. Document Wave 3 collision (new `conference_transcripts.client_slug` is bridge column; canonical authz fact moves to U16 `client_scope_assignments`).
**Retroactive EU consent callout** (per my-review Issue 10): explicitly note that U9 backfill retroactively ingests pre-Apr-2026 meetings whose attendees never received the in-meeting consent prompt (it didn't exist when their meeting was recorded). Legal basis for indefinite-retention backfill of pre-Apr-2026 EU attendees is weaker than forward-ingest. Charter §10.2.1 documents this as a known-residual-risk with compensating control: per-conference operator review before backfill of any meeting with non-US attendee domain; counsel re-review trigger if any pre-Apr-2026 EU attendee is identified.
**Glossary cross-link**: U2's PR also touches/creates `CONTEXT.md` (root-level glossary, created 2026-05-23 during grill-with-docs Q1 resolution) to canonicalize `summary_chunk` vs `verbatim_chunk` terminology repo-wide.
**E2E**: skip e2e because doc-only (cross-reference lint per recipe Step 6).
**Retroactive EU consent callout** (per my-review Issue 10): explicitly note that U9 backfill retroactively ingests pre-Apr-2026 meetings whose attendees never received the in-meeting consent prompt (it didn't exist when their meeting was recorded). Legal basis for indefinite-retention backfill of pre-Apr-2026 EU attendees is weaker than forward-ingest. Charter §10.2.1 documents this as a known-residual-risk with compensating control: per-conference operator review before backfill of any meeting with non-US attendee domain; counsel re-review trigger if any pre-Apr-2026 EU attendee is identified.
**E2E**: skip e2e because doc-only (cross-reference lint per recipe Step 6).

### U3 — SOP Deviation #11
**Files**: `docs/SingleBrain_SOP_Deviations.md` (append)
**Change**: Add Deviation #11 entry per canonical format (line 76-99 template). SOP section: v5 pivot (2026-05-07). Override: substrate owns verbatim. Compensating controls: ADR-0002, R7 P9-P13, indefinite retention with DSAR tombstone. Reversal path: restore v5 pivot (functionally one-way — backfill would have to delete from BQ + Pinecone).
**E2E**: skip e2e because doc-only.

### U4 — Pre-build Gate re-run + Tracker entries
**Files**: `docs/SingleBrain_DecisionActionTracker.md` (append)
**Change**: Document Pre-build Gate outcomes:
  - **PASSING entries** (all 3-Q YES): BQ `conference_transcripts`, Pinecone `caio-engagements-transcripts`, BQ `client_scope_assignments` (per U16). Rows: tracker_id, decision, unblock_trigger=N/A (passing), ADR linkage (ADR-0002).
  - **DEFERRED entry** (per `/grill-with-docs` Q9): `non_meet_verbatim_substrate_adapter_class` — pluggable source-of-text adapters for PDFs/Slack threads/email/manual transcripts/non-Meet recordings. Pre-build Gate Q1 cannot pass until first concrete use case exists. `unblock_trigger=first_non_meet_verbatim_use_case`. Notes: "Krez Phase 1 summary-only one-shot pattern remains available for non-Meet content via cloned v5 workflows; verbatim substrate is Meet-only until this Tracker entry unblocks."
**E2E**: skip e2e because doc-only.

### U5 — R7 privacy-compliance-checker P9-P13 extension
**Files**: `.claude/agents/privacy-compliance-checker.md` (edit, add 5 rules)
**Change**: Append P9 (participant_consent_map present + non-empty), P10 (BQ JSON-column DSAR procedure documented), P11 (verbatim retention parity with parent record), P12 (`vw_conference_ledger_hermes` filter integrity), P13 (analyzer-read audit log present — points to `pinecone_query_audit` BQ table per U8a). Add Apr-2026 in-meeting-consent-decline metadata propagation requirement to P9. Indefinite-retention DSAR rails: soft-delete tombstone + content-hash legal hold + 30-day DSAR completion SLO.
**E2E** (per my-review Issue 7 — reframed): R7 is an *agent*, not a CLI tool — a worker in an isolated git worktree cannot easily invoke it. E2E is therefore **static lint**, not runtime agent fire:
  1. **YAML frontmatter parse** — validate the agent's frontmatter is well-formed YAML; rules array contains P1-P13
  2. **Rule-text grep** — for each rule P9-P13, verify required keywords present (e.g. P9 must contain `participant_consent_map`, P10 must contain `DSAR` + `tombstone`, P13 must contain `pinecone_query_audit`)
  3. **Cross-reference validate** — P13 references `pinecone_query_audit` table → grep that U8a spec contains DDL for that table; P12 references `vw_conference_ledger_hermes` → grep U10 spec contains the view shape
  4. **Sanity dry-run via fixture** (optional, not gated) — if worker has time, load fixture `verbatim-pivot-seed.json` and verify P9 rule's keyword extraction logic returns the expected `participant_consent_map` value. Skip if fixture not yet present.
Runtime agent invocation deferred to post-merge integration test (separate workstream).

### U6 — Admin Data Handling Guide §2/§9/§49/§204 amendments
**Files**: `docs/SingleBrain_Admin_Data_Handling_Guide.md` (edit §2 line 27, §7.1 line 197, §49 + §204 if present)
**Change**: Amend "meeting content never enters AI-queryable system" statement (§2 line 27) — now: "verbatim transcript text is canonical substrate, queryable via BQ + Pinecone, indefinite retention, DSAR via tombstone". Update §7.1 with consent-map requirement. Counsel sign-off: re-route §7.1 line 197 ("adequacy of wording for CalECPA pending counsel review") to include Apr-2026 in-meeting-decline metadata.
**Retroactive EU consent callout** (per my-review Issue 10): Add §7.2.1 documenting the retroactive backfill consent gap explicitly. Pre-Apr-2026 EU attendees did not receive in-meeting consent prompt; legal basis under GDPR Art. 6(1)(f) legitimate-interests must be re-examined by counsel before any pre-Apr-2026 EU-attendee meeting is backfilled. U9 backfill workflow gates on `participant_emails` domain-whitelist check (only US-domain attendees pre-Apr-2026 are auto-backfilled; EU-domain attendees deferred pending counsel decision).
**E2E**: skip runtime e2e because doc-only (cross-reference lint per recipe Step 6). Counsel sign-off is OUT OF SCOPE for this PR (separate review thread).

### U7 — WF-11 verbatim-ingest amendment spec (X1-X7 nodes)
**Files**: `reports/wf11-verbatim-ingest-amendment-spec.md` (new)
**Change**: Write canonical spec for nodes X1-X7 that splice after WF-11 route-context convergence via fan-outs from `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)`, preserving the existing summary path into `Node 16 - OpenAI Embedding`. X1 Drive `files.get(alt=media)`, X2 parse Gemini two-zone Doc (`📝 Notes` + `📖 Transcript` anchors), X3 chunk verbatim zone (~800 tokens, 100 overlap, preserve speaker labels), X4 BQ INSERT to `conference_transcripts` (idempotent via content_hash), X5 OpenAI batch embed, X6 Pinecone upsert to `caio-engagements-transcripts`, X7 reconciliation (BQ COUNT vs Pinecone fetch). **Trigger shape: webhook-driven on Meet-ended Workspace event** (not cron-polled), minimizing the window where Drive-only-verbatim could be lost before substrate captures it. Include R1/R2/R3 verification protocol per CLAUDE.md.
**E2E**: skip e2e because spec-only (apply happens in separate units after G-B unblock).

### U8a — `conference_transcripts` BQ DDL + Pinecone namespace spec (post-restructure: U8 split per 5-lens BLOCKER #1)
**Files**: `reports/conference-transcripts-bq-pinecone-schema.md` (new)
**Restructure note**: Split from original U8 per Codex Atomicity Lens BLOCKER. U8a holds **core schema + Pinecone namespace + pinecone_query_audit table**. The k2-client-contract spec moves to U8b (separate PR). The `conference_doc_reachability_audit` table moves to U9 (its actual consumer in the reclaim sub-mode).
**Change**: Write BQ DDL for `high-bee-492616-f4.single_brain_audit.conference_transcripts`:
  - **Columns**: chunk_id PK (format `<conf_id>_<chunk_seq:04d>`), conference_id, client_slug bridge column, call_type, chunk_seq, zone (`gemini_summary` | `verbatim_transcript`), speaker (nullable for summary zone), start_ts_ms, end_ts_ms, text STRING NOT NULL, token_count INT64, content_hash STRING NOT NULL SHA-256, participant_consent_status, participant_consent_map JSON (per R7 P9), source_drive_id, ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP(), retention_expires_at NULLABLE (NULL = indefinite), deleted_at NULLABLE (DSAR tombstone)
  - **Partition**: `DATE(ingested_at)`, **cluster**: `(conference_id, client_slug)`
  - **Pinecone namespace `caio-engagements-transcripts`**: 1536-dim text-embedding-3-small; ID = `chunk_id` (matches BQ PK for round-trip sync); metadata fields enumerated:
    - **Per Codex F2 LIMITS**: Pinecone metadata cap = 40KB/record; full-text field cap = 100KB; document cap = 2MB. **Chunking spec enforces 800 tokens (~4KB text) + ~1KB metadata per record = well under limits**. text field stored as Pinecone metadata `text` field (retrievable on query, not just embedded).
    - **Per Codex F1 RETRIEVABILITY LOCK**: Pinecone records carry retrievable verbatim chunk text in `metadata.text`, ordered chunk_id sequence guarantees reconstruction order, speaker + start_ts_ms + end_ts_ms preserved, source_hash for tombstone-recovery. **Agents retrieve verbatim text from Pinecone metadata, not just semantic match.**
  - **Utterance-aware sub-chunking (per `/grill-with-docs` Q2 resolution)**: when a single speaker's continuous turn exceeds 800 tokens, sub-chunks are linked via `parent_utterance_id STRING NULLABLE` (stable UUID per utterance act) + `utterance_chunk_seq INT64 NULLABLE` (1..N within the utterance). Single-chunk utterances have NULL for both. Hermes-side rendering uses these fields to show "Allison Paver (mid-utterance ~min 8 of 12): <chunk text>" provenance instead of treating the chunk as a standalone statement. DSAR semantics: tombstoning a parent_utterance_id tombstones ALL child chunks simultaneously (R7 P11 retention parity extended to utterance-scope).
  - **K2 enforcement contract**: see **U8b** for the canonical K2 metadata-filter contract, helper-module architecture, result_class enum, and CI contract-test discipline. U8a establishes that the `client_slug` filter is mandatory on every Pinecone call; U8b owns the spec doc + fixture + CI gate that enforce it.
  - **Partitioning correction (Codex Code-Quality #1)**: Partition by `DATE(meeting_date)` not `DATE(ingested_at)` — Hermes queries filter by `client_slug + conference_id`, which correlate with meeting_date (event time), not ingest time. Cluster by `(client_slug, conference_id)` — client first because callers filter by client before drilling to specific conference. Add `meeting_date DATE NOT NULL` column derived from conference_ledger.
  - **Idempotency mechanism (Codex Code-Quality #2)**: BQ INSERT uses explicit `MERGE` statement keyed on `chunk_id` (not content_hash). content_hash detects drift — if `chunk_id` exists but `content_hash` differs, raise quarantine entry `error_class=content_hash_drift`. Do NOT collapse rows by content_hash alone (boilerplate speaker turns would collide).
  - **content_hash canonicalization (Codex Code-Quality #4)**: hash input = JSON-encoded `{"version": "v1", "conference_id": X, "zone": Y, "speaker": Z, "chunk_seq": N, "normalized_text": "..."}`. Normalized text strips trailing whitespace, normalizes line endings, NFC-Unicode.
  - **chunk_id ceiling (Codex Code-Quality #5)**: `:04d` supports up to 9999 chunks/conference (~13 hours of dialogue at 800-token chunks — sufficient for any plausible meeting). For meetings exceeding 9999 chunks, route to quarantine `error_class=chunk_count_overflow`; spec a future v2 chunk_id format with delimiter-safe versioned shape.
  - **X7 reconciliation eventual consistency (Codex Code-Quality #7)**: spec retry/backoff window of 30 seconds with 3 retries; "pending propagation" state in BQ row `reconciliation_state` field (`pending` | `confirmed` | `mismatch`); reconciliation by deterministic chunk_id fetch, not `describe_index_stats` (too coarse).
  - **Document Wave 3 collision strategy**: `client_slug` is bridge column; migration plan = adopt `lens_decisions.client_slug` lookup when Wave 3 lifts. ADR-0002 lays out the bridge contract.
  - **Add `pinecone_query_audit` BQ table** (per Builder tier — replaces Pinecone-tier audit logs for R7 P13): query_id, query_at TIMESTAMP, requester_email, namespace, filter_client_slug, top_k, latency_ms.
  - **Krez Phase 1 disposition (per `/grill-with-docs` Q9 resolution — A on Krez + C on future non-Meet)**: Krez Phase 1 ingested markdown files (not Google Meet transcripts); there is no Drive-Doc verbatim source to fetch via U7-apply for these records. The existing 4 v5 summary_chunk records in `caio-pending-review` (conference_id `53dd312108056fb1`) **stay as summary-only with NO verbatim companion**. They predate the verbatim_chunk primitive and document the historical v5-pivot baseline. Retrieval semantics: Hermes treats summary-only conferences as "summary recall available, no verbatim citation possible" — citation requests for a Krez chunk render as `[citation unavailable: source_pre_dates_verbatim_substrate]` via U10 resolver tombstone.
  - **Future non-Meet verbatim substrate (DEFERRED per Q9)**: Pluggable source-of-text adapters (PDFs, Slack threads, email chains, manual call transcripts, non-Meet recordings) are explicitly deferred. Tracker entry added in U4: `non_meet_verbatim_substrate_adapter_class` with `unblock_trigger=first_non_meet_verbatim_use_case`. Pre-build Gate verdict: cannot pass Q1 (worth answering more than once?) until first concrete use case exists. The Krez-Phase-1-style summary-only one-shot pattern remains available for non-Meet content via cloned v5 workflows; verbatim substrate is Meet-only until Tracker unblocks.
**E2E**: skip e2e because spec-only.

### U8b — `pinecone_k2_client` contract spec (post-restructure: extracted from U8 per 5-lens BLOCKER #1)
**Files**: `reports/pinecone-k2-client-contract.md` (new)
**Restructure note**: Extracted from original U8 per Codex Atomicity Lens BLOCKER #1. U8b owns the K2-enforcement contract as a standalone PR so the spec can ship independently of schema work. The contract-test fixture lives in U11b (separate PR); CI workflow authoring lives in U18.
**Change**: Author the canonical K2 enforcement spec consumed by both n8n (Code-node JS) and HITL OPS (Python/Node) implementations.

  - **MANDATORY K2 METADATA FILTER CONTRACT (Codex Security CRITICAL #2)**: every Pinecone `query`, `fetch`, AND `describe_index_stats` call from ANY consumer MUST include `metadata.client_slug == <authorized_slug>` filter. Direct fetch-by-ID without filter is FORBIDDEN. Application-tier enforcement contract: a single helper module `pinecone_k2_client.py` (or equivalent in n8n) wraps ALL Pinecone calls and refuses to execute without `client_slug` parameter. Bypass = security incident logged to `pinecone_query_audit` with `bypass_attempt=true` flag.

  - **K2 mismatch failure-mode (per `/grill-with-docs` Q14 resolution — HYBRID information-hiding-to-caller + structured-audit-log)**:
    - **Caller-side behavior**: every K2 mismatch returns an identical empty result. Caller cannot distinguish "no matching records" from "denied due to authz" from "denied due to residency deferral" from "invalid slug." Attacker probing slugs learns nothing.
    - **Audit-side behavior**: every K2 mismatch writes a row to `pinecone_query_audit` (DDL in U8a) with `result_class` field ∈ {`empty_no_records`, `denied_authz_mismatch`, `denied_residency_deferral`, `denied_counsel_pending`, `invalid_slug`, `bypass_attempt`}. Full-fidelity observability for operator/security review.
    - **Helper module contract**: `pinecone_k2_client` (Python or n8n equivalent) is the SOLE path for Pinecone reads. It computes `result_class` internally based on the query result + `client_scope_assignments` lookup (per U16) + `residency_override_status` check (per U16) + counsel-gate check (per U17), then returns empty array to caller while writing the structured audit row.

  - **Helper architecture (per `/grill-with-docs` Q16 resolution — spec-only with contract test in CI)**: the `pinecone_k2_client` exists as **two parallel implementations** (n8n Code-node JavaScript snippet + HITL OPS runtime Python/Node) governed by a **canonical spec + contract test suite** in Single Brain:
    - **Spec (this U8b artifact)**: `reports/pinecone-k2-client-contract.md` — defines the input shape (Pinecone query params + caller `client_slug` + caller identity), the lookup chain (`client_scope_assignments` resolution → `residency_override_status` check → counsel-gate check), the output shape (always empty array to caller) + the audit-row contract (which `result_class` values fire under which conditions).
    - **Contract test suite (owned by U11b)**: `active/verification/contract-tests/pinecone-k2-client-fixtures.json` — fixture set covering all 6 `result_class` outcomes plus edge cases (deferred-set with valid auth, expired counsel-gate, slug match with deleted_at NOT NULL, etc.). Each fixture row: `input → expected_caller_result → expected_audit_row`.
    - **Surface runners**: each implementation surface ships a thin test runner that loads the fixture file + invokes its native implementation + asserts caller_result + audit_row match. n8n side: subworkflow `WF-K2-Contract-Test`. HITL OPS side: Python pytest harness.
    - **CI enforcement (owned by U18 ops infrastructure)**: GitHub Actions workflow `.github/workflows/k2-contract-test.yml` runs on every PR to either Single Brain or HITL OPS that touches K2-relevant code paths. Fails the PR if either implementation drifts from the contract fixture.
    - **Apply-plan ownership**: spec plan (this U8b) authors the canonical spec doc; fixture plan (U11b) authors the fixture set; ops plan (U18) authors the CI workflow. Apply plan authors the two surface implementations + the surface runners.
    - **Drift detection**: contract-test CI run is the K2-enforcement drift gate. If the test fails, the corresponding surface's K2 enforcement is broken and must be fixed before merge. No spec-doc + prose-sync alternative — the fixture file IS the contract.

  - **Anomaly detection at operator-dashboard tier (owned by U18)**: U18 operator dashboard surfaces query patterns by `result_class`. Thresholds (per U18): `denied_authz_mismatch` rate > 5/min from single requester = P1 Slack alert (potential credential compromise); `bypass_attempt > 0` = P0 preempt per DPP (immediate operator urgency, possible active attack).

  - **Tradeoff acknowledged**: caller debuggability is lost (Hermes engineer cannot tell "did the slug not exist?" vs "did I query the wrong slug?" without consulting audit log). This is the substrate-trust-favoring posture; operator-side audit-log access for Hermes engineer debugging is fine.

  - **Cross-references**: U8a (`pinecone_query_audit` DDL), U11b (fixture), U16 (`client_scope_assignments` + `residency_override_status`), U17 (counsel-gate state machine), U18 (CI workflow + anomaly thresholds).
**E2E**: skip runtime e2e because spec-only (contract-test execution happens in apply plan once both implementations exist + CI workflow lands per U18-apply). Cross-reference lint mandatory per recipe Step 6.

### U9 — Verbatim backfill workflow spec (continuous, multi-factor priority)
**Files**: `reports/wf-verbatim-backfill-workflow-spec.md` (new)
**Change**: Spec a clone of `9HBb8qpLat1hdVnL` for historical backfill operating in **continuous-mode** (the rolling 180-day TTL means "old meetings" continuously enter the deletion window as time passes — backfill is steady-state, not one-time). Inputs: `?mode=single` (manual single-meeting fire by `conference_id`) or `?mode=batch` (cron-driven, batch size N).

**Per Codex F6 — Multi-factor prioritization** (not just closest-to-TTL):
```
priority_score =
    (1.0  × ttl_proximity_weight)        -- days_until_ttl: lower = higher priority
  + (0.8  × missing_from_durable_store)  -- conference_id NOT IN conference_transcripts → 1.0
  + (0.5  × client_legal_importance)     -- per client_folder_registry.priority_tier
  + (0.3  × transcript_availability)     -- Drive Doc reachable now: 1.0; 404: -∞ (skip)
  + (0.4  × retry_failure_age)           -- meetings failed N times, M days ago: backoff factor
```
SQL: `ORDER BY priority_score DESC LIMIT N`. Reweight quarterly based on operator feedback.

**Quarantine queue for failed extractions** (per Codex F6):
- `conference_transcripts_quarantine` BQ table: failed conference_id, last_attempt_at, attempt_count, error_class (`drive_404`, `gemini_parse_fail`, `chunking_oversized`, `embedding_rate_limit`, `bq_insert_dupe_violation`, `pinecone_upsert_fail`)
- After 3 failures, escalate to operator Slack P1 with conference_id + error_class + remaining_ttl
- After `days_until_ttl < 7` AND attempt_count > 0, page operator P0 (Drive may already be at-risk)

**OpenAI rate-limit handling** (per my-review Issue 6):
- Batch embedding calls in groups of 100 chunks (text-embedding-3-small limit)
- Exponential backoff on 429 (1s, 2s, 4s, 8s)
- Hard cap: 1M tokens per backfill batch (safe under any tier rate limit)

**Forward-ingest vs backfill load-balancing (per `/grill-with-docs` Q6 resolution — HYBRID rule)**:
- **Default**: WF-11 X1-X7 forward-ingest has priority over U9 backfill. n8n executor pool serves WF-11 first under contention; backfill jobs queue behind forward-ingest jobs.
- **Preemption gate**: U9 backfill cron checks at scheduling time:
  ```sql
  SELECT COUNT(*) FROM conference_transcripts_quarantine
  WHERE error_class NOT IN ('counsel_review_pending', 'operator_flagged_non_us', 'drive_404')
    AND days_until_ttl < 7
  ```
  If `count > 0`: U9 elevates priority to **P0-PREEMPT** mode. P0-PREEMPT backfill jobs jump ahead of WF-11 forward-ingest in the executor pool until the P0 backlog clears. Forward-ingest queues normally during P0-PREEMPT.
- **Rationale**: protects user-facing predictability 99% of the time (forward-ingest is the user contract) while preventing silent permanent loss of historical meetings whose TTL is about to fire.
- **Telemetry**: log every preemption event to `pinecone_query_audit` with `event_type=p0_preempt_fire` so operator can see when/why preemptions happened. If preemptions become frequent (>1/day), operator escalates to investigate why P0 backlog is accumulating (could indicate: cron not running, OpenAI rate-limit storm, quarantine error_class triage backlog).
- **Plan-wide HYBRID pattern**: this rule mirrors Q3's HYBRID counsel-review-wait operating mode — default-to-progress + escalate-on-emergency is the substrate-trust posture for both surfaces.

**Continuous-mode cron**:
- Hourly: priority-score recompute + enqueue next batch of size 10
- `days_until_ttl < 30` → P1 alert (Slack `#single-brain-ops`)
- `days_until_ttl < 7` → P0 alert + accelerate to 15-min batches
- `days_until_ttl < 1` → page operator (manual recovery — Drive may already be unreachable)

**Meetings whose Drive Doc is already deleted are irrecoverable**; backfill must run before per-meeting TTL fires. Quarantine the IDs with `error_class=drive_404` for forensic record.

**Historical Reclaim sub-mode (per Q17 4-lens synthesis 2026-05-24)** — U9 absorbs the historical-reclaim mechanism as `?mode=reclaim_historical` instead of spawning a new unit (Lens 3 recommendation; Pre-build Gate fails for separate primitive). Historical reclaim threads verbatim chunks into already-promoted records without touching summary chunks or re-firing promotion.

**Three load-bearing corrections from 4-lens synthesis**:
1. **Drive TTL = 180 days fixed** (per `docs/SingleBrain_Admin_Data_Handling_Guide.md:202`, NOT operator's ~8 months estimate). All TTL math throughout the plan uses 180 days; storage-fullness is a separate quarantine signal documented in U18.
2. **n8n concurrency = 1 project convention** (per `docs/SingleBrain_Implementation_Plan.md:102` + PRD 2026-04-06:338,548). Parallelism happens via cron-frequency, NOT worker count. The earlier "4-8 worker parallel pool" framing is incorrect; correct posture is serial-within-execution + faster-cron under P0-preempt.
3. **Historical population sizes are unprobed** (sb-assess blind spot per `handoff_2026_05_22:77`). Apply plan MUST run two empirical probes via cloned `HCzIDsDc6gW9Q2AK` scaffold BEFORE U9-apply fires:
   - **P-Probe-A**: `SELECT processing_status, recording_file_id IS NULL AS no_drive_doc, COUNT(*) c, MIN(meeting_date), MAX(meeting_date) FROM conference_ledger GROUP BY 1, 2` — closes P1/P2/P3 population counts
   - **P-Probe-B**: `SELECT pinecone_namespace, COUNT(*) c, SUM(ARRAY_LENGTH(pinecone_record_ids)) total_records FROM conference_ledger WHERE processing_status='promoted' GROUP BY 1` — closes namespace state

**Reclaim 5-step mechanism (Lens 3)**:
- **S1 — Inventory promoted-without-verbatim**: 
  ```sql
  SELECT cl.conference_id, cl.recording_file_id, cl.meeting_date,
    DATE_DIFF(DATE_ADD(cl.meeting_date, INTERVAL 180 DAY), CURRENT_DATE(), DAY) AS days_until_ttl
  FROM `high-bee-492616-f4.single_brain_audit.conference_ledger` cl
  LEFT JOIN (SELECT DISTINCT conference_id FROM `high-bee-492616-f4.single_brain_audit.conference_transcripts` WHERE deleted_at IS NULL) ct
    ON cl.conference_id = ct.conference_id
  WHERE cl.processing_status = 'promoted'
    AND cl.recording_file_id IS NOT NULL   -- P1 population only; P2 Krez records out-of-scope per U8a Krez Phase 1 disposition rule
    AND ct.conference_id IS NULL            -- no verbatim chunks yet
  ORDER BY days_until_ttl ASC
  ```
- **S2 — Drive reachability probe (Lens 2)**: bulk pre-flight sweep writes to NEW BQ table `conference_doc_reachability_audit` (DDL below). Dual-probe per conference: first impersonate `teams@chiefaiofficer.com` (canonical post-copy owner), then if S3/S4 ambiguous re-probe as super-admin `joshdelos@chiefaiofficer.com` for disambiguation. Reachability states S1-S5 enumerated below.
- **S3 — Reclaim ingest in `?mode=reclaim_historical`**: fires same X1-X7 nodes as forward path (U7) but: (a) SKIPS Node-14-style promotion re-fire (`processing_status` stays `promoted`); (b) writes verbatim chunks only to NEW namespace `caio-engagements-transcripts`, does NOT touch existing summary chunk in `caio-engagements`; (c) populates `conference_transcripts.source_workflow='WF-Verbatim-Reclaim-Historical-<batch_id>'` (Lens 3 names the provenance pattern); (d) does NOT overwrite `conference_ledger.source_workflow` (preserves original audit trail).
- **S4 — Hermes citation resolver-map population**: reclaim MUST emit rows to `hermes_citation_resolver_map` (per U10 α/β/γ phase semantics) — old summary-only citations get mapped to new verbatim chunk_ids. Without this step, U10 α→β cutover gate stalls.
- **S5 — Reconciliation receipts**: per-conference JSON to `active/verification/reclaim-receipts/<conference_id>-<reclaim_date>.json` with bq_chunk_count + pinecone_chunk_count + reachability_state + content_hash_drift_status.

**`conference_doc_reachability_audit` BQ DDL** (Lens 2):
```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.conference_doc_reachability_audit` (
  conference_id        STRING   NOT NULL,
  recording_file_id    STRING,
  probed_at            TIMESTAMP NOT NULL,
  reachability_state   STRING   NOT NULL,   -- S1..S5 enum
  http_status          INT64,
  error_class          STRING,              -- 'acl_blocked'|'not_found'|'quota'|'network'|NULL
  retry_after_at       TIMESTAMP,
  capabilities         JSON,                -- raw files.get capabilities object
  trashed              BOOL,
  probed_as            STRING   NOT NULL,   -- 'teams@...' or 'joshdelos@...'
  disambiguated        BOOL     NOT NULL DEFAULT FALSE
)
PARTITION BY DATE(probed_at)
CLUSTER BY conference_id, reachability_state;
```

**Reachability state machine (Lens 2 enumeration)**:
| State | Probe signal | Recovery posture |
|---|---|---|
| **S1** extant + fetchable | HTTP 200, trashed=false, capabilities.canDownload=true | Reclaim S3 proceeds |
| **S2** extant but trashed | HTTP 200, trashed=true | Operator-gated untrash before reclaim |
| **S3** ACL blocks SA | HTTP 403 (or 404 if ACL hides existence) | Quarantine; needs dual-probe disambiguation |
| **S4** deleted | HTTP 404 after S3 disambiguation | Mark `unreclaimable`; operator-visible row |
| **S5** probe failed | 5xx, 429, network | Exponential backoff retry; retry_after_at populated |

**Efficiency posture (Lens 4 corrections)**:
- **Concurrency = 1** (n8n project convention; NOT 4-8 worker pool). Reclaim runs serial-within-execution.
- **Acceleration mechanism under P0-preempt**: cron frequency increases (hourly → 15-min) per ADR-0003 DPP discipline. NOT parallel worker spawn.
- **Batch sizing aligned with existing posture**: 100-chunk OpenAI batches + 100-record Pinecone upserts + MERGE-on-chunk_id BQ idempotency.
- **Cost ceiling for full historical reclaim**: 500-record × ~31K tokens = 15.5M tokens × $0.02/1M = **~$0.31 OpenAI one-time + ~$0 Pinecone/BQ**. Well under $1.
- **[NEW] Exponential backoff jitter**: add jitter to 1s/2s/4s/8s backoff to prevent thundering-herd retry on tier-wide 429s. Plan U9's existing backoff spec implicit; this lens delta makes it explicit.
- **[NEW] `?mode=probe-only` fast lane**: pre-flight Drive `files.get` for top-N by `days_until_ttl ASC` without firing embed/upsert. ~1s/conference × 500 = ~8-10 min wall-clock full inventory. Decouples sizing from cost.

**Empirical uncertainties named (Lens 4)**:
- OpenAI tier of project's API key is undocumented in repo
- Pinecone Builder per-tier QPS not pulled from pinecone.io
- Historical population count unknown (closed by P-Probe-A above)
- Drive API quota usage baseline not measured (interaction with WF-11 forward + reclaim concurrent load unknown)

**WF-11 forward-path Pinecone ID format (Lens 1 flag)**: NOT empirically documented anywhere in the repo. Plan U8a chunk_id format `<conf_id>_<chunk_seq:04d>` (per Q13 + Code-Quality lens) applies to verbatim chunks; for summary chunks the WF-11 format must be confirmed by apply-plan via direct Pinecone `describe_index_stats` + sample fetch BEFORE U10 resolver-map can correctly bridge old↔new IDs.

**`client_slug` presence on historical Krez records (Lens 1 flag)**: NOT empirically confirmed. The Krez Fix E enrichment named 7 alias fields, none was `client_slug`. Apply plan MUST verify whether existing Krez records carry `client_slug` metadata; if not, a backfill-pass populates it before K2 enforcement gates fire.
**E2E**: skip e2e because spec-only (workflow build happens in separate post-merge unit).

### U10 — Hermes citation surface migration spec (with citation-identity resolver per Codex F7)
**Files**: `reports/hermes-citation-surface-migration-spec.md` (new)
**Change**: Spec the Hermes amendment (per `E:\HITL OPS\PLAN.md:259` modification):
  - Drop SA-JWT Drive `files.get(alt=media)` from citation-anchoring
  - Replace with BQ `conference_transcripts` query + Pinecone `caio-engagements-transcripts` semantic search
  - Citation-validator: hash-check against BQ row's `content_hash`, not Drive bytes
  - K2 fix: add `client_slug` column to planned `hermes_authorization` DDL (per Security lens finding)
  - This spec is consumed by HITL OPS repo; produces a diff-spec, not a code change to E:\The Single Brain

**Per Codex F7 — Citation-Identity Compatibility Resolver** (load-bearing addition):
The breaking surface in Hermes migration is **citation identity**, not just surface. Pre-existing Hermes proposals, audit records, and Slack-card payloads carry Drive-backed citation IDs (Drive URLs, paragraph anchors, meeting folder IDs). When the surface migrates, those identities must continue to resolve OR be explicitly tombstoned.

Spec must include a **citation-identity resolver layer** between Hermes callers and the new BQ+Pinecone surface:

1. **Resolver responsibilities**:
   - Input: legacy Drive-backed citation ID (URL + paragraph anchor) OR new chunk_id format (`<conf_id>_<chunk_seq:04d>`)
   - Output: canonical `chunk_id` if resolvable; explicit `tombstone:<reason>` if not
   - Tombstone reasons: `drive_doc_deleted` (TTL fired), `migration_pending` (BQ row not yet backfilled), `acl_denied` (K2 client_slug mismatch), `participant_declined_redaction` (Apr-2026 consent decline)
2. **Resolver storage**: BQ table `hermes_citation_resolver_map` — legacy_drive_url, legacy_paragraph_anchor, resolved_chunk_id, tombstone_reason (nullable), resolved_at, last_validated_at. Maintained by U9 backfill workflow as each meeting ingests.
3. **Migration cutover order**:
   - Phase α: Resolver returns BOTH old and new IDs (dual-write period); Hermes proposes still cite Drive URL but include resolved chunk_id as audit trail
   - Phase β: Resolver returns chunk_id primarily, Drive URL secondary; new Hermes proposals use chunk_id as primary citation
   - Phase γ: Resolver returns ONLY chunk_id or tombstone; Drive URLs deprecated in new proposals (existing audit records still readable via resolver)
   - Cutover gates: each phase requires backfill coverage threshold (α→β at 80% of historical meetings indexed; β→γ at 100% OR explicit operator decision)
4. **Failed-resolution behavior**: tombstone IDs render in Slack cards as `[citation unavailable: <tombstone_reason>]` with link to operator escalation. Never silently drop a citation; tombstone is auditable.

This subsystem closes the silent-Hermes-breakage gap that Codex F7 flagged: without it, the moment Pinecone gets a non-Hermes-aware namespace rename or the moment Drive deletes a folder, existing Hermes audit records become unverifiable.
**E2E**: skip e2e because spec-only (resolver implementation is a separate post-merge unit in HITL OPS repo).

### U11a — Preflight-receipts fixture for sb-preflight-receipts skill
**Files**: `active/verification/fixtures/verbatim-pivot-seed.json` (new)
**Restructure note**: Split from original U11 per Codex Atomicity Lens BLOCKER #2. U11a serves the R7 + sb-preflight-receipts consumer chain. The K2 contract-test fixture moves to U11b (different consumer: CI contract-test runner per U8b).
**Change**: Author the fixture per `sb-preflight-receipts` requirement (fixture-first pattern). Include: 1 synthetic `conference_transcripts` row matching post-G-B + post-U8a schema, 1 synthetic Pinecone record metadata shape with retrievable `metadata.text`, 1 mock Gemini-Doc two-zone parse output (`📝 Notes` + `📖 Transcript` anchors).
**Consumers**: U5 (R7 P9-P13 static-lint validation); future U7-apply preflight gate; future U9-apply preflight gate (reclaim sub-mode); any apply unit invoking `sb-preflight-receipts`.
**E2E**: Run sb-preflight-receipts skill with this fixture as input — output JSON with no missing-fixture blockers.

### U11b — K2 contract-test fixtures (post-restructure: extracted from U11 per 5-lens BLOCKER #2)
**Files**: `active/verification/contract-tests/pinecone-k2-client-fixtures.json` (new)
**Restructure note**: Extracted from original U11 per Codex Atomicity Lens BLOCKER #2. U11b serves the U8b K2 contract-test CI gate consumer chain. Different consumer surface than U11a (CI runner vs sb-preflight-receipts), different fixture shape (input/expected-output rows vs single-record synthetic), different drift-detection cadence (per-PR vs per-apply).
**Change**: Author the contract-test fixture set covering all 6 `result_class` outcomes from U8b spec:
  - `empty_no_records` — query returns 0 records despite valid auth (legitimate empty result)
  - `denied_authz_mismatch` — caller `client_slug` does not match any `client_scope_assignments` row for the conference
  - `denied_residency_deferral` — `client_scope_assignments.residency_override_status='operator_flagged_non_us'` (per U16)
  - `denied_counsel_pending` — `client_scope_assignments.assignment_basis` indicates counsel-review pending (per U17)
  - `invalid_slug` — caller supplied a `client_slug` that does not exist in `client_scope_assignments`
  - `bypass_attempt` — caller attempted fetch-by-ID without `client_slug` filter (helper module refused to execute)
  - Edge cases: deferred-set with valid auth; expired counsel-gate (per U17 State E time-bounded approval); slug match with `deleted_at NOT NULL` on `conference_transcripts` row; slug match with `assignment_basis` indicating amendment-pending (per U17 State C)
  - Each fixture row: `{input: {pinecone_params, caller_client_slug, caller_identity}, expected_caller_result: [], expected_audit_row: {result_class, requester_email, namespace, filter_client_slug, ...}}`
**Consumers**: U8b CI workflow (`.github/workflows/k2-contract-test.yml`, owned by U18); n8n subworkflow `WF-K2-Contract-Test`; HITL OPS Python pytest harness.
**E2E**: skip runtime e2e because fixture authoring; contract-test execution happens in apply plan once implementations + CI workflow land.

### U12 — `reports/INDEX.md` rosetta registration
**Files**: `reports/INDEX.md` (append rows)
**Change**: Register all new `reports/*.md` slugs created in U7, U8a, U8b, U9, U10, U14, U15, U16, U17, U18 plus this plan (`we-want-to-plan-modular-lollipop`). Each row: slug, purpose, type, workstream, status, supersession-of.
**E2E**: skip e2e because doc-only.

### U13 — MEMORY entries amendment (RECLASSIFIED 2026-05-23: closeout-action, NOT repo PR)
**Files**: User-scope `MEMORY.md` (claude-mem index at `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\MEMORY.md`) — **outside repo, no PR**
**Reclassification per Codex Structural lens**: `MEMORY.md` is user-scope, outside repo, so this cannot be a GitHub PR unit. Reclassified as a **closeout-action** executed by the operator (or claude session) after all repo PRs land. **Per canonical count at line 133 (post-5-lens restructure): U13 is the 1 closeout-action alongside the 16 PRs; earlier "15-unit GitHub-PR count" and "18-unit count" framings are SUPERSEDED.**
**Change**: Append memory entries: (a) `project_verbatim_substrate_pivot.md` documenting the workstream as committed-to, (b) supersession marker on `feedback_live_surface_receipts.md` (Krez Phase 1 lesson still valid but its v5 conclusion is superseded), (c) new reference entry pointing to ADR-0002.
**E2E**: skip e2e because memory-only AND non-repo. Verification = MEMORY.md cross-reference lint at closeout.

### U14 — Pinecone tier LOCKED at Builder ($20/mo flat) — 4-lens validation 2026-05-23
**Files**: `reports/pinecone-tier-upgrade-rationale-2026-05-23.md` (new memo documenting decision rationale + 4-lens synthesis)
**Operator status (2026-05-23)**: Upgrade to **Builder** ($20/mo flat) confirmed by operator screenshot.

**4-lens validation result (2026-05-23)**: After operator asked whether to escalate Builder→Standard, dispatched 4 parallel lens agents:
  - **Lens A Scalability** → SCALES-ON-BUILDER (1,000-namespace ceiling won't bind 3+ yrs)
  - **Lens B Compliance** → UPGRADE-RECOMMENDED-CONDITIONAL (K2 multi-consumer RBAC is strongest argument, but future-state — fires only when 2nd consumer agent ships)
  - **Lens C Cost** → STAY-ON-BUILDER ($360/yr delta buys non-functional features per Codex F3 + already-planned Builder-tier substitutes)
  - **Lens D DR** → BUILDER-DR-ACCEPTABLE (Standard's backup is speculative spend at our FTS index shape; re-embed-from-BQ runbook is the bigger gap — see U15)
  - **Consensus 3:1 STAY-ON-BUILDER** with 6 documented upgrade triggers below.

**What Builder gets** (per pinecone.io/pricing fetched 2026-05-23):
  - **SOC 2 + GDPR + ISO 27001** vendor commitments — sufficient for EU-resident data subject exposure under indefinite retention
  - **1,000 namespaces, 10 indexes** — plenty of headroom for current substrate (2-3 active namespaces, 1 index)
  - **us-east-1 only** — acceptable for current operations; upgrade trigger documented if region requirement emerges

**What Builder does NOT include** (acknowledged trade-offs):
  - **No backup/restore** — Codex F3 noted backups are Standard+ only AND Pinecone backups don't currently support full-text-search document-schema indexes anyway. **Mitigation**: BQ `conference_transcripts` is the absolute durable source-of-truth; Pinecone is purely re-indexable cache. Loss of Pinecone state is recoverable via re-embed-from-BQ batch (acceptable RTO: ~hours for full re-index).
  - **No RBAC at tier level** — K2 client_slug enforcement stays application-tier (metadata filter on every Hermes query). Acceptable since Hermes is the only consumer today and its auth chain enforces client_slug per `hermes_authorization` table.
  - **No Dedicated Read Nodes (DRN)** — Hermes citation latency unchanged from Starter. Acceptable for current ~3-8s tool-call budget per turn.
  - **No region choice** — pinned us-east-1. Document residency upgrade trigger if future EU customers require local-region storage.
  - **No audit logs at tier level** — R7 P13 satisfied at application tier via BQ `pinecone_query_audit` table logging every Hermes query.

**Configuration after upgrade** (operator actions, post-merge of this plan):
  - (a) Create API keys: separate `pinecone-hermes-readonly` key (used by Hermes for queries) + `pinecone-n8n-rw` key (used by WF-11 for upserts). Both at-tier project-scoped (Builder limitation — not namespace-scoped).
  - (b) Billing alert threshold at $40/mo (2× monthly flat = early-warning for unexpected usage)
  - (c) Configure `pinecone_query_audit` BQ table per R7 P13 specification (in U8a schema spec)
  - (d) **Upgrade triggers (locked from 4-lens synthesis)** — any ONE fires → revisit Standard:
    1. **Pinecone lifts Codex F3 limitation** (full-text-search backup support shipped) — backup feature becomes functional for our index shape
    2. **Second EU customer onboarded** — region requirement bites; us-east-1 lock becomes contractual problem
    3. **Second Pinecone consumer agent ships** — Manager-surface / IC-surface agent joins Hermes; K2 multi-consumer RBAC becomes load-bearing (Lens B's strongest argument)
    4. **Hermes commits to >99.9% availability SLO** — region SPOF becomes contractual exposure
    5. **Namespace count exceeds 750** — Builder 1,000-namespace ceiling approaches (Lens A horizon)
    6. **Sustained Hermes QPS > 5** — DRN value reaches ROI threshold (Lens C; currently 0.0001-0.0006 QPS)

**Activation gate**: Builder tier is sufficient for U7/U8a/U8b/U9/U10 production-state work to proceed. No tier-block on apply units.

**E2E**: Console screenshot confirming "Current: Builder" already provided by operator. Verify API keys created with correct scope. Verify `pinecone_query_audit` BQ table created (U8a dependency).

**Cost projection (Codex F4 — sized)**: 
  - **Sizing assumptions**: 20 meetings/week × 60 min × ~200 words/min × 1.3 tokens/word = ~31K tokens/meeting; chunked at 800 tokens with 100 overlap = ~40 chunks/meeting; ~800 chunks/week; ~42K chunks/year; ~290K chunks at 7yr horizon
  - **Pinecone**: $20/mo flat (Builder); record count well under Builder limits
  - **OpenAI embedding** (text-embedding-3-small @ $0.02/1M tokens): 31K × 20 = 620K tokens/week = ~$0.012/wk steady-state = ~$0.65/yr. Backfill of ~50 historical meetings = ~1.5M tokens = ~$0.03 one-time.
  - **BQ storage**: ~290K rows × ~5KB/row = ~1.5GB at 7yr = ~$0.03/mo
  - **Total monthly all-in**: ~$20/mo Pinecone + ~$0.05/mo OpenAI/BQ ≈ **$20.05/mo steady-state**
  - **Budget headroom**: 2-3× growth absorbable without tier change. 10× growth (200 meetings/wk) → still under Builder limits but cost rises to ~$24/mo
  - **Standard upgrade delta avoided**: $360/yr ($30/mo × 12). Per Lens C: features bought would be non-functional (F3 backup) or redundant (already-planned Builder substitutes). Engineering effort redirected to U15 instead.

### U16 — `client_scope_assignments` substrate primitive (Architecture lens finding + residency-override columns absorbed per 5-lens BLOCKER #3)
**Files**: `reports/client-scope-assignments-substrate-primitive.md` (new spec) + amendment to U8a schema spec
**Why this exists**: Codex Architecture lens identified that `client_slug` as a column on both `conference_transcripts` (substrate) AND planned `lens_decisions` (lens) confuses authorization identity with interpretive classification. K2 says `client_slug` is the only valid authz fact; therefore it belongs in a **substrate identity/scope mapping table**, not directly on transcripts and not on lens.
**Restructure note (per 5-lens BLOCKER #3)**: original plan had U17 introducing `residency_override_*` columns on `client_scope_assignments`. That created a hidden cross-PR dependency (U17 couldn't merge without U16, and U16 couldn't define a complete table without U17's columns). Resolution: **U16 owns ALL columns of the `client_scope_assignments` table including residency-override columns**; U17 owns ONLY classification semantics and the counsel-state-machine.
**Change**: Spec the new substrate primitive `high-bee-492616-f4.single_brain_audit.client_scope_assignments`:
  - **Core columns** (identity + scope):
    - `assignment_id STRING PK` (UUID)
    - `conference_id STRING NOT NULL` (FK-style reference into `conference_transcripts` + `conference_ledger`)
    - `client_slug STRING NOT NULL` (the K2 authz fact)
    - `assignment_source STRING NOT NULL` ∈ `{auto_organizer_domain, manual_operator, hermes_authorization}`
    - `assignment_basis STRING NULLABLE` (legal/contractual citation; populated when counsel-state C requires `legal_basis_documented` per U17)
    - `assigned_at TIMESTAMP NOT NULL`
    - `assigned_by STRING NOT NULL` (operator email or `system_auto`)
    - `deleted_at TIMESTAMP NULLABLE` (DSAR tombstone; tombstoning here cascades to all `conference_transcripts` chunks for the conference per R7 P11)
    - `supersedes_assignment_id STRING NULLABLE` (audit chain for re-classifications)
  - **Residency-override columns (absorbed from U17 per restructure BLOCKER #3)**:
    - `residency_override_status STRING NULLABLE` ∈ `{NULL (auto-classified by domain only), 'operator_flagged_non_us', 'operator_attested_all_us'}`
    - `residency_override_by STRING NULLABLE` (operator email who set the override)
    - `residency_override_at TIMESTAMP NULLABLE` (when override was applied)
    - `residency_override_reason STRING NULLABLE` (free-text rationale; surfaces in audit + Slack quarantine messages)
  - **Partition + cluster**: `PARTITION BY DATE(assigned_at)`, `CLUSTER BY (client_slug, conference_id)` — mirrors U8a pattern; callers filter by client first.
  - **Purpose**: canonical record of "which client does conference X belong to" + "is the conference residency-overridden away from auto-classification" — separate from "what was said" (transcripts) and "how did roles interpret" (lens_decisions).
  - **K2 contract**: every read of `conference_transcripts.text` MUST resolve `client_slug` via `client_scope_assignments`, not via the transcripts.client_slug bridge column. Resolution chain (consumed by U8b's `pinecone_k2_client`): (1) lookup `client_scope_assignments` by `conference_id` + `client_slug` + `deleted_at IS NULL`; (2) check `residency_override_status` — if `operator_flagged_non_us` AND no counsel-state-A sign-off → `result_class=denied_residency_deferral`; (3) check `assignment_basis` for counsel-pending — if so → `result_class=denied_counsel_pending`; (4) otherwise authorized.
  - **Bridge column migration**: U8a's `conference_transcripts.client_slug` remains as a bridge but is **denormalized cache only** — authoritative source is `client_scope_assignments`. Mark bridge column with explicit removal criteria in ADR-0002: removable when (a) all consumers query via `client_scope_assignments` JOIN, (b) reconciliation between bridge cache and assignment table runs clean for 30 days.
  - **Cross-references**: U8a (transcripts.client_slug bridge contract), U8b (helper-module resolution chain), U17 (classification + counsel-state-machine semantics consuming these columns), U18 (operator dashboard surfaces residency-override events).
**Activation gate**: U16 must merge before any apply unit writes to `conference_transcripts`; the bridge column is acceptable for spec/DDL but consumers must use the assignment table from day 1.
**E2E**: skip e2e because spec-only.

### U17 — Affirmative-US classification + counsel-signoff gate (Compliance BLOCKER resolution)
**Files**: `reports/affirmative-us-classification-counsel-gate.md` (new)
**Why this exists**: Codex Compliance lens returned 3 BLOCKERS:
  - BL1: Indefinite retention + EU exposure requires counsel sign-off PRE-merge (Charter §10.2.1 amendment alone is documentation, not legal posture)
  - BL2: EU-domain whitelist is structurally wrong — must be **affirmative-US classification**, not absence-of-EU-suffix
  - BL3: Apr-2026 consent-decline propagation cannot ship without counsel re-review; U9 backfill must be blocked pending sign-off
**Change**: Spec the gate that resolves all 3 BLOCKERS:
  1. **Counsel-signoff checklist** (PRE-merge requirement, not post-merge): GDPR Art 5/6/13/14/17 retention-schedule + lawful-basis assessment; BIPA §15 written retention/destruction schedule (if voiceprints/biometric in scope); Apr-2026 consent-decline propagation legal basis review. Counsel sign-off captured as PDF artifact + commit reference + ADR-0002 amendment.
  2. **Affirmative-US classification algorithm** (replaces flawed EU-domain whitelist): a conference attendee is classified as US-resident ONLY IF email domain matches positive-confirmed-US-domain list (curated manually, maintained in `client_folder_registry.us_confirmed_domains` JSON array) OR explicit operator override per conference. Unknown/EU/non-US domains default to **deferred** (not "EU" — defer-with-rationale state).
  3. **Backfill block-list**: U9 backfill runs ONLY on conferences where ALL attendees are affirmative-US-classified. Any deferred-attendee conference enters quarantine with `error_class=counsel_review_pending` until per-conference counsel sign-off.
  4. **Live-ingest contract**: U7 WF-11 forward ingest also respects affirmative-US classification — non-US-attendee meetings get `participant_consent_map.deferred_review=true` and operator review queue.
  5. **Reversal path**: if counsel withholds sign-off, plan reverts to v5 pivot (no verbatim ingest); existing partial backfill BQ rows soft-deleted via tombstone; Pinecone records purged; SOP Deviation #11 status flips to "rejected by counsel" with documented rollback.
**Activation gate (refined per `/grill-with-docs` Q3 resolution — HYBRID operating mode)**: 
U17 counsel sign-off is **NOT a global merge gate** — it is a **deferred-set release gate** for non-US-classified conferences. The narrower posture:
  - **No counsel pre-approval required for**: affirmative-US classification algorithm itself (pure technical filter, no lawful-basis claim attached); WF-11 X1-X7 apply units to fire for US-classified conferences only; backfill workflow to fire for US-classified historical conferences only
  - **Counsel sign-off IS required for**: releasing deferred (non-US/unknown-domain) conferences from quarantine into backfill; merging Charter §10.2.1 amendment to main; finalizing SOP Deviation #11 status from "pending counsel" to "counsel-approved with conditions"
  - **During counsel-review wait** (estimated 2-8 weeks): substrate operates in HYBRID mode. US conferences flow through full WF-11 X1-X7 amendment + backfill (Drive TTL race won). Non-US/unknown conferences land in `conference_transcripts_quarantine` with `error_class=counsel_review_pending`. Pinecone namespace `caio-engagements-transcripts` exists and is queried by Hermes ONLY for US-classified conferences.
  - **Counsel-response state machine (per `/grill-with-docs` Q12 resolution — 5 outcomes + escape hatch)**: U17 explicitly handles 5 counsel-response shapes:

    **State A — Pure approve**: counsel returns "approve as-spec'd." Deferred-set release fires; backfill processes quarantined conferences in priority order (closest-to-TTL first per U9 algorithm); SOP Deviation #11 status flips to `counsel-approved`. Conferences whose Drive Doc already expired during the wait are permanently irrecoverable (logged as `error_class=drive_404_during_counsel_wait`).

    **State B — Pure reject**: counsel returns "reject indefinite retention." Full reversal-path fires per SOP Deviation #11: backfill stops; BQ rows soft-deleted via tombstone; Pinecone records purged; substrate reverts to v5 pivot for new ingest; SOP Deviation #11 status flips to `counsel-rejected`. US-classified work also rolls back (because pure-reject is global).

    **State C — Conditional approval requiring NEW substrate field**: counsel returns "approve only if per-conference `legal_basis_documented` field is required on every `client_scope_assignments.assignment_basis`." Handler procedure: (1) operator authorizes a substrate-amendment apply unit (cloned from U8a-apply pattern) that ALTERs `client_scope_assignments` to enforce the new requirement; (2) existing US-classified records get a backfill-pass to populate `legal_basis_documented` field; (3) WF-11 + backfill workflows amended to populate field on new writes; (4) Hermes citation contract amended to respect the field; (5) SOP Deviation #11 status = `counsel-approved-with-substrate-amendment`. Apply plan absorbs the amendment unit; no new plan needed.

    **State D — Conditional approval with operational constraint**: counsel returns "approve, with monthly counsel touchpoint reviewing aggregate metrics." Handler procedure: (1) operator creates monthly cron `wf-counsel-monthly-report` that aggregates `pinecone_query_audit` + `conference_transcripts` ingest metrics + `conference_transcripts_quarantine` summary; (2) report posts to Slack channel `#counsel-touchpoint` first business day of each month; (3) SOP Deviation #11 status = `counsel-approved-with-monthly-touchpoint`; (4) failure to deliver monthly report by EOM triggers P0-preempt per DPP (ADR-0003); substrate continues at default priority but operator urgency alert.

    **State E — Time-bounded approval**: counsel returns "approve for 90 days; re-review required." Handler procedure: (1) operator sets `counsel_review_due_at` field on SOP Deviation #11 entry; (2) cron `wf-counsel-deadline-watch` runs daily checking remaining days; (3) at `days_until_review < 30` → P1 Slack alert; `< 7` → P0 preempt per DPP, operator urgent; `< 1` → substrate auto-flips to deferred-only mode (US ingest pauses, deferred-set freeze) until re-review completes; (4) re-review outcome re-enters this state machine.

    **State F — Operator-judgment-required escape hatch**: counsel returns something the 5 named states don't cover (e.g., "approve only for clients listed in attached schedule" or "approve with mandatory in-product disclosure within 30 days"). Handler procedure: (1) operator opens a new `reports/<random-slug>.md` plan grilling the specific conditions and authoring necessary substrate amendments; (2) substrate operates in *frozen* mode (no new ingest, no backfill) until the escape-hatch plan lands; (3) SOP Deviation #11 status = `counsel-approved-with-novel-conditions-pending-amendment-plan`; (4) escape-hatch plan must explicitly cite which condition triggered the new plan + the resolution procedure.

**Per-conference operator override semantics (per `/grill-with-docs` Q5 resolution; columns owned by U16 per restructure BLOCKER #3)**: affirmative-US classification is the **default** but not the **only** signal. Many real meetings have all-US-domain email lists but include EU-resident attendees (e.g., a German citizen working remotely for a US entity on a `.com` address). To preserve compliance honesty without requiring per-attendee resident-country attestation infrastructure, U17 specifies the **semantics** of residency overrides; the **columns** that record overrides (`residency_override_status`, `residency_override_by`, `residency_override_at`, `residency_override_reason`) are owned by U16's `client_scope_assignments` DDL.
  - **Semantic contract** (consumed by U16 columns + U8b helper module):
    - `residency_override_status=NULL` → auto-classified by domain only (counsel-defensible "best-effort under available operator knowledge")
    - `residency_override_status='operator_flagged_non_us'` → forced into deferred-set quarantine (`error_class=operator_flagged_non_us`) even if all domains are US; ineligible for backfill/citation until counsel-state-A sign-off OR operator un-flag
    - `residency_override_status='operator_attested_all_us'` → operator has attested all attendees are US-resident despite domain ambiguity; eligible for US-classified path
  - **Operator workflow**: Slack slash command `/sb-flag-residency <conference_id> <status> <reason>` writes to U16 columns + emits to `pinecone_query_audit.event_type=residency_override_set`. Audit surface visible to operator dashboard per U18.
  - **No per-utterance redaction at substrate level**: per-utterance redaction (Option #3 from Q5) is a future-work item logged to Decision-Action Tracker if/when per-attendee resident-country attestation becomes available. Until then, the per-conference override is the entire mitigation.
  - **Hermes-side rendering**: when querying `conference_transcripts`, Hermes joins `client_scope_assignments` (via U8b helper module) and respects `residency_override_status`. Flagged conferences are NOT cited until counsel sign-off lands or the operator un-flags them.
**E2E**: skip runtime e2e because doc + gate spec. Counsel sign-off itself is the verification artifact.

### U18 — Operator on-call + degraded-mode + recovery runbook + ADR-0003 DPP (Operations findings + Q7/Q8 ADR; U19 absorbed per 5-lens BLOCKER #4)
**Files**: `reports/operator-on-call-degraded-mode-recovery-runbook.md` (new) + `docs/adr/0003-default-to-progress-p0-preempt-scheduling-discipline.md` (new — absorbed from former U19) + `.github/workflows/k2-contract-test.yml` (new — CI workflow for U8b/U11b contract test)
**Restructure note (per 5-lens BLOCKER #4)**: original plan had U19 as a standalone ADR-0003 PR. Lens 3 flagged a circular reference: U18 §8 references ADR-0003 from U19, but U19 has no other dependencies on U18; the two artifacts ship together logically. Resolution: **U18 absorbs ADR-0003 authoring as a sibling file in the same PR**. U18 now creates three files in one PR (4 commits per CLAUDE.md "one commit per file"): ops runbook, ADR-0003, and the K2 contract-test CI workflow consumed by U8b/U11b.
**Why this exists**: Codex Operations lens identified 2 P0 + 4 P1 issues from the plan assuming machinery that doesn't exist (no on-call rotation, no degraded-mode contract, no telemetry feedback loop, billing alert too coarse, no quarantine workflow, no worker-failure recovery). Q7+Q8 ran the ADR offering checklist on DPP and confirmed all three criteria (hard-to-reverse + surprising-without-context + real-trade-off); ADR-0003 ships in this PR.
**Change**: Document the operational machinery the plan depends on:
  1. **On-call model for single-operator project**: U9 alerting tiers reframed — P1<30d (Slack #single-brain-ops urgent, waking hours OK), P0<7d (Slack + SMS), `<1d` (operator manual recovery during waking hours only — NOT paging). Replace "page operator" language with "operator urgent action during business hours" — acknowledges single-operator reality.
  2. **U15 degraded-mode contract**: during full Pinecone rebuild, Hermes operates in **BQ-read-only mode** — queries served against `conference_transcripts.text` with simple full-text search (no semantic), citation hash-check still works. Document the mode-table: `normal | rebuilding | degraded | failed` with explicit cutover semantics.
  3. **Priority-formula telemetry hook**: `conference_transcripts_priority_telemetry` BQ table — logs score distribution, top-N promoted items, operator overrides, false-positive/false-negative tags, quarantine/promote rates. Operator dashboard query for weight-tuning evidence.
  4. **Service-specific billing alerts** (replaces single $40/mo guardrail): OpenAI daily spend > $1, 7-day projected > $5, embedding job token-volume anomaly (>2σ from 30-day baseline), Pinecone upsert-volume anomaly. Keep the $40 Pinecone guardrail as a baseline floor.
  5. **Quarantine operator workflow**: Slack channel `#sb-verbatim-quarantine`, message payload schema (conference_id, error_class, attempt_count, last_attempt, recommended_action), manual-replay slash command, poison-message procedure, dashboard showing oldest quarantined item.
  6. **16-PR coordinator failure recovery** (matches canonical 16-PR count at line 133): stalled-worker detection (no PR URL after N minutes), log capture, mark failed slice, retry in fresh worktree, rebase surviving PRs, close abandoned PRs, merge-order definition.
  7. **G-B Layer-2 v1 completion-receipt owner (post-2026-05-24 reframe)**: this plan formally accepts G-B as external dependency. **Status as of 2026-05-24: ✅ COMPLETE** — all 8 DDL ops applied per `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` (8/8 PASS) + `preflight-receipts-G-B-Layer-2-v1-Apply-2026-05-24.json` (PASS). The operator owns the **completion receipts** (canonical apply-result JSON + preflight-receipts JSON). Original framing was "unblock owner = operator; expected duration 0.5-1 day if credentials ready, 1-3 days if SA-JWT fails; go/no-go checkpoint" — that prediction held (G-B unblocked within ~1 day of credential remediation). Going forward, U8a-apply + U16-apply cite these completion receipts as G-B-gate-satisfied evidence; no further G-B unblock work required.
  8. **Default-to-Progress, P0-Preempt-on-Emergency scheduling discipline (per `/grill-with-docs` Q7 resolution)**: name + canonicalize the pattern that emerged across Q3 (HYBRID counsel-review-wait operating mode) and Q6 (HYBRID forward-vs-backfill load-balancing). All future substrate-scheduling decisions inherit this pattern by reference, eliminating re-litigation.

     **The pattern**: when a system has both routine work (steady-state value generation) AND emergency work (preventing irreversible loss or harm), routine wins by default + emergency preempts when an objective threshold fires. The substrate operates progressively unless interrupted by P0 conditions.

     **Pattern application to four future operations** (named here to lock the rule):
     - **DSAR fulfillment (R7 P10, U5)**: default-priority for DSAR work; P0-preempt when DSAR deadline within 7 days of 30-day SLO (i.e., > 22 days since DSAR received). Forward-ingest and backfill yield to DSAR work in P0 mode.
     - **U15 Pinecone re-embed runbook**: re-embed fires at default priority (background) with WF-11 forward-ingest staying active under degraded-Pinecone mode (per Lens D mode-table); P0-preempt when re-embed is fired due to confirmed data-loss (not preventive); during P0 re-embed, forward-ingest queues in n8n staging buffer + replays after re-embed completes.
     - **Wave 3 lens-lift migration (Charter §9.2 client_slug → lens_decisions)**: migration runs at default priority as a slow background bridge-column-decommission; P0-preempt when migration health-check detects active query failures on the bridge column (e.g., consumer-side ALTER drops the column unexpectedly).
     - **Counsel-rejection reversal-path (U17 SOP Deviation #11 reversal)**: purge of EU/deferred-set fires at P0-preempt (compliance emergency); operator triggers; forward-ingest pauses for the duration of the purge to prevent re-ingest race; restart after reversal acknowledged complete.

     **Pattern boundaries — when NOT to apply**:
     - Pure-batch operations (e.g., monthly cost reconciliation) — neither default-progress nor emergency-preempt applies; cron at off-peak.
     - One-shot DDL (e.g., new BQ table creation) — runs in maintenance window, not scheduled-progressive.
     - Counsel-approved single-event work (e.g., audit-export to counsel) — operator-controlled, not pattern-governed.

     **Telemetry contract**: every preemption event (across all four scenarios) logs to `pinecone_query_audit` with `event_type ∈ {dsar_p0_preempt, reembed_p0_preempt, wave3_p0_preempt, counsel_reversal_p0_preempt, backfill_p0_preempt, wf11_p0_preempt}` so operator dashboard surfaces preemption frequency and triages root cause when preemptions become anomalous.

     **Naming for cross-reference**: the pattern is referenced throughout the plan and apply plan as **DPP (Default-to-Progress, P0-Preempt)**. Hermes-handoff section + apply plan adopt this acronym verbatim.

  9. **ADR-0003 DPP authoring (absorbed from former U19 per `/grill-with-docs` Q7+Q8)**: U18 PR creates `docs/adr/0003-default-to-progress-p0-preempt-scheduling-discipline.md` as a sibling commit to the ops runbook. ADR-0003 sections follow the `docs/adr/0001-pre-build-gate-design.md` template structure:
     - **Title, Date** (2026-05-24), **Status** (Accepted)
     - **Triggering decision**: Q7 of `/grill-with-docs` on plan `we-want-to-plan-modular-lollipop`
     - **Supersedes**: none; **Superseded-by**: none
     - **Context**: substrate has dual-load nature (routine value-generation + emergency loss-prevention); without explicit discipline, surfaces invent ad-hoc scheduling
     - **Decision**: adopt DPP — default-priority for routine + P0-preempt when objective threshold fires
     - **Reasoning (load-bearing)**: full rationale chain from Q3 + Q6 + Q7 + telemetry contract + 6-surface application (DSAR, re-embed, Wave-3, counsel-reversal, backfill, WF-11) + telemetry-contract rationale
     - **Consequences**: 6 surfaces inherit DPP by reference; `pinecone_query_audit.event_type` becomes parsing contract; future scheduling decisions consult ADR-0003 before alternative designs; Hermes-side back-off (30s default + exponential to 5min) on P0-preempt events
     - **Tracker linkage**: future "should X surface adopt DPP" decisions route to Decision-Action-Tracker with `unblock_trigger=see ADR-0003`
     - **Cross-references**: referenced from U18 §8 (this section) + Hermes handoff §6 + CONTEXT.md (DPP entry to be added when CONTEXT.md ratified post-merge)

  10. **K2 contract-test CI workflow authoring (consumed by U8b + U11b)**: U18 PR creates `.github/workflows/k2-contract-test.yml` as a sibling commit. Workflow runs on every PR to either Single Brain or HITL OPS that touches K2-relevant code paths. Loads `active/verification/contract-tests/pinecone-k2-client-fixtures.json` (U11b), invokes both surface runners (n8n `WF-K2-Contract-Test` + HITL OPS pytest harness), fails the PR if either implementation drifts from the contract fixture per U8b spec.

**E2E**: skip runtime e2e because spec-only. Telemetry tables + Slack channel creation route through apply-unit work post-plan. ADR-0003 + CI workflow get cross-reference lint per recipe Step 6 (verify U8b + Hermes handoff cite ADR-0003 correctly; verify CI workflow YAML parses).

### U15 — Re-embed-from-BQ DR runbook (substrate-trust gate)
**Files**: `reports/pinecone-re-embed-from-bq-runbook.md` (new)
**Why this exists**: Per 4-lens synthesis (Lens D), the bigger DR gap is NOT the Pinecone tier — it's the absence of a tested re-embed procedure. Standard's backup feature is non-functional at our FTS index shape (Codex F3), so the substrate-trust gate that Standard *would have provided* must be authored as a procedure instead. This unit closes the load-bearing gap that the Builder tier exposes.
**Change**: Document the canonical DR procedure for full Pinecone namespace rebuild from BQ canonical store. Sections:
  1. **Trigger conditions** — namespace accidentally dropped, schema corruption from bad upsert, us-east-1 multi-hour outage with restore-on-resume requirement, API key compromise + suspected modification
  2. **Procedure**:
     a. ``SELECT chunk_id, text, content_hash, conference_id, client_slug, call_type, chunk_seq, zone, speaker, start_ts_ms, end_ts_ms, participant_consent_status, participant_consent_map FROM `high-bee-492616-f4.single_brain_audit.conference_transcripts` WHERE deleted_at IS NULL ORDER BY ingested_at`` — streaming export to GCS staging bucket
     b. Batch via n8n batch worker or Cloud Function: 100 chunks/request → OpenAI `embeddings.create` (text-embedding-3-small, 1536-dim)
     c. Stream embeddings to Pinecone `upsert` 100 records/batch with retrievable `metadata.text` per Codex F1 + F2 limits
     d. Reconciliation: `SELECT COUNT(*) FROM conference_transcripts WHERE deleted_at IS NULL` vs Pinecone `describe_index_stats.namespaces[ns].vector_count`
     e. Sample verification: pull 10 random chunk_ids from BQ, fetch from Pinecone, compare `metadata.text` byte-for-byte
  3. **Cost model**: ~$4.65 OpenAI for 290K chunks at 7yr horizon + ~$0 Pinecone upsert + ~$0.10 GCS egress = **~$4.75 total full rebuild**
  4. **Wall-clock target (RTO)**: 4-6 hours for 290K records (per Lens D timing analysis)
  5. **Dry-run sub-procedure** (substrate-trust gate before plan exits): rebuild a sandbox `caio-engagements-transcripts-drrunbook-test` namespace from a 100-record subset; validate procedure end-to-end without touching production; delete sandbox after pass
  6. **Operator playbook**: who fires this, what authorization required, Slack channel for DR coordination, communication template for downstream consumers (Hermes goes into degraded mode)
**Activation gate**: U15 must be authored AND dry-run tested BEFORE any apply unit (U7/U9 implementation) fires. This is the substrate-trust gate that replaces Standard's backup feature.
**E2E**: spec-only for the runbook PR. Dry-run execution happens as a separate post-merge action, gated against any apply unit fire.

---

## Activation Sequence (preservation-first per Codex F5 reframe)

Codex F5 grilled the original sequence as "too governance-heavy for an active deletion risk." Reordered: PRESERVE specs (U7, U8a, U8b, U11a, U11b, U15) race ahead in parallel with governance bundle UG (U1-U4) + governance-consuming Wave B (U5, U6); the *apply* of preservation work waits on governance ratification, but the *spec authoring* does not.

```
PARALLEL WAVE A (preservation-first specs)            PARALLEL WAVE B (governance ratification)
─────────────────────────────────────────              ─────────────────────────────────────────
U8a conference_transcripts schema spec                 UG = U1 ADR-0002 + U2 Charter §10.2 +
U8b pinecone_k2_client contract spec                        U3 SOP Deviation #11 +
U11a verbatim-pivot-seed.json fixture                       U4 Pre-build Gate Tracker rows
U11b pinecone-k2-client-fixtures.json                       (one PR, 4 commits)
U7 WF-11 X1-X7 amendment spec                          U6 Admin Data Handling Guide amends
U9 backfill workflow spec (continuous)
U15 re-embed-from-BQ DR runbook                        Wave B governance-consuming PRs:
U10 Hermes citation-identity resolver spec             U5 R7 P9-P13 extension (depends on U11a)
U16 client_scope_assignments substrate primitive       U17 affirmative-US classification +
                                                              counsel-signoff gate
                          \\___ both waves complete ___//
                                        ↓
                          U12 INDEX + U13 MEMORY sync
                          U14 Pinecone tier memo + U18 ops runbook + ADR-0003 + CI workflow
                                        ↓
                            PLAN MERGED (this scope ends)
                                        ↓
                       Apply-units (separate post-plan PRs — 10 production-state per lines 728-737)
                            ↑
                            Requires ALL of:
                              (1) G-B Layer-2 v1 unblock (external) — COMPLETE 2026-05-24
                              (2) U14 Builder tier configured (tier upgrade complete 2026-05-23; key rotation pending per `reports/u14-pinecone-key-rotation-procedure-2026-05-24.md`)
                              (3) U15 DR runbook dry-run passed
                              (4) Governance wave merged (UG + U5 + U6)
                              (5) Apply-unit-specific preflight-receipts PASS
```

**Critical path blockers** (external to this plan):
1. **G-B Layer-2 v1 unblock** — ✅ **COMPLETE 2026-05-24** per `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` (8/8 ops) + `preflight-receipts-G-B-Layer-2-v1-Apply-2026-05-24.json` (PASS); U8a-apply + U16-apply unblocked.
2. **U14 Builder configuration** — operator completed tier upgrade 2026-05-23; key-rotation procedure authored 2026-05-24, operator execution pending.
3. **U15 dry-run** — substrate-trust gate before any apply unit fires (replaces Standard's backup feature).

**Per Codex F5**: Do NOT block PRESERVE specs on governance docs. The activation order above reflects this — Wave A and Wave B run in parallel; governance only gates *apply*, not *spec authoring*. This recovers ~50% of wall-clock time vs the original governance-first sequencing.

---

## End-to-End Test Recipe

Per `/batch` Phase 1: **WF-11 synthetic-test fire + per-unit preflight-receipts JSON**.

**Per worker, after implementing the unit:**

1. **If unit touches production state** (BQ, Pinecone, n8n workflow):
   - Invoke `sb-preflight-receipts` skill with fixture from U11a (verbatim-pivot-seed.json) — or U11b (pinecone-k2-client-fixtures.json) if the unit is K2-contract-test-relevant
   - Emit `active/verification/preflight-receipts-<unit-slug>-2026-05-23.json`
   - Verdict must be PASS or explicit BLOCKED with documented blockers
   - If applicable: fire synthetic WF-11 test workflow via n8n MCP and validate output shape
2. **If unit is doc-only** (ADR, Charter, SOP Deviation, INDEX, MEMORY, spec) — per my-review Issue 2, doc-only e2e abdication is risky for load-bearing references:
   - **Cross-reference lint** (mandatory): for each doc that other live systems will cite, grep the citing documents to verify they correctly reference the new artifact. E.g.:
     - U1 ADR-0002 → grep U2 Charter §10.2 and U3 SOP Deviation #11 for `ADR-0002` reference
     - U2 Charter §10.2 → grep U1 ADR-0002 for "Supersedes" link back
     - U3 SOP Deviation #11 → grep U1 ADR-0002 for SOP Deviation #11 cross-reference
     - U5 R7 P13 → grep U8a schema spec contains `pinecone_query_audit` DDL
   - **Markdown lint** (mandatory): run any project markdown linter (e.g. `markdownlint`) on the file; verify YAML frontmatter parses if present
   - **`co-validate` on the diff** (mandatory): Codex pass on the new/modified content
   - Skip *runtime* e2e with comment: `skip runtime e2e because doc-only — static lint + cross-reference + co-validate completed`
3. **All units**:
   - Run `simplify` skill on the diff
   - Run project test suite if applicable (Python tests in `.claude/hooks/scripts/`, etc.)
   - Commit with descriptive message per `CLAUDE.md` git rules (one commit per file)
   - Push branch + create PR via `gh pr create`
   - Report final line: `PR: <url>` or `PR: none — <reason>`

---

## Worker Instructions Template (verbatim, for /batch Phase 2 spawn)

The following shared template will be injected into each worker's prompt verbatim:

```
After you finish implementing the change:
1. **Simplify** — Invoke the `Skill` tool with `skill: "simplify"` to review and clean up your changes.
2. **Run unit tests** — Run the project's test suite (check for package.json scripts, Makefile targets, or common commands like `npm test`, `bun test`, `pytest`, `go test`). If tests fail, fix them.
3. **Test end-to-end** — Follow the e2e test recipe from the coordinator's prompt:
   - If your unit touches production state (BQ/Pinecone/n8n): invoke `sb-preflight-receipts` skill with fixture `active/verification/fixtures/verbatim-pivot-seed.json` (created by U11a). Emit `active/verification/preflight-receipts-<your-unit-slug>-2026-05-23.json`. Verdict must be PASS.
   - If your unit is doc-only (ADR, Charter, SOP, INDEX, MEMORY, spec markdown): skip e2e with comment `skip e2e because doc-only`. Instead invoke `co-validate` skill on your diff.
4. **Commit and push** — Commit all changes with a clear message (per CLAUDE.md git rules: one commit per file), push the branch, and create a PR with `gh pr create`. Use a descriptive title matching your unit (e.g. "U1: ADR-0002 substrate owns verbatim").
5. **Report** — End with a single line: `PR: <url>` so the coordinator can track it. If no PR was created, end with `PR: none — <reason>`.
```

---

## Risk Callouts

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| G-B Layer-2 v1 unblock takes longer than this plan's worker cycle | **HISTORICAL-RISK-MITIGATED (G-B Layer-2 v1 completed 2026-05-24)** | U8a-apply + U16-apply would have been delayed; spec units unaffected | Spec-only PRs land first; apply units sequence after G-B unblock. **Resolution**: G-B Layer-2 v1 completed 2026-05-24 per `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json`; risk no longer active. |
| Indefinite retention creates GDPR/CCPA DSAR storm if a client requests deletion | Medium | Operational cost on every DSAR | R7 P10 + U5: hard SLO 30-day DSAR completion via tombstone-first then physical delete pass |
| Charter §9.2 Wave 3 lift collides with `conference_transcripts.client_slug` | Medium | Schema migration required when Wave 3 fires | ADR-0002 documents bridge-column status + migration plan |
| Hermes mid-flight breakage when Pinecone `caio-engagements-transcripts` namespace appears but Hermes still queries `caio-engagements` | Low | Hermes can fall back to existing namespace; new namespace is additive | U10 spec ensures Hermes migration is opt-in flag, not breaking switch |
| Embedding cost (~$2.30 one-time backfill + ~$0.04/wk steady state) exceeds budget | Very Low | Reschedule backfill to off-peak | Cost projection in U8a spec; alert at 2× projection |
| Fixture authoring (U11a) blocks U5 e2e | High during execution | U5 cannot e2e without fixture | U11a sequenced first in worker spawn order; U5 explicitly depends on U11a |
| Pinecone Starter tier insufficient for indefinite retention (no backup, no GDPR, no RBAC) | Was high before U14 added; now mitigated | Corpus loss irreversible on Starter; compliance gap | U14 lock at Builder tier ($20/mo flat) per 4-lens synthesis; Standard upgrade gated on 6 documented triggers; doc-only units unaffected |
| WF-11 amendment fires before U14 upgrade lands | Medium during execution | Production verbatim ingested without backup/restore safety net | Apply-unit gate explicitly checks U14 status before fire; documented in apply-unit prereqs section |
| Meeting Drive Doc deleted before backfill captures it | Continuous after plan lands | Verbatim for that meeting irrecoverable | U9 cron P0 alert at `days_until_ttl < 7`; operator escalation at `< 1`; accept residual loss for meetings already past TTL when plan lands |
| Pinecone namespace dropped / state lost — Builder has no backup feature | Low | 4-6h RTO via U15 re-embed | U15 runbook authored + dry-run tested before any apply unit fires; BQ canonical store is the actual safety net |
| Pre-Apr-2026 EU attendee backfill creates retroactive consent gap | Medium | GDPR Art 6(1)(f) re-review required | U6 §7.2.1 + U9 domain-whitelist gate: only US-domain attendees auto-backfilled pre-Apr-2026; EU deferred to counsel decision |
| Hermes citation IDs break silently when Drive folder TTL fires or namespace renames | Medium (continuous) | Existing audit records become unverifiable | U10 citation-identity resolver + `hermes_citation_resolver_map` BQ table + tombstone semantics |
| U11a fixture chicken-and-egg (its own e2e depends on the skill the fixture seeds) | High during execution | U11a unverifiable in isolation | U11a ships first in spawn order; its e2e is "manual schema-lint + sample-record-parses" not "fixture-validates-itself" |

---

## Out of Scope (for this plan) — with explicit apply-plan handoff per Q4

- **Apply work routes through a SEPARATE PARALLEL APPLY PLAN** (per `/grill-with-docs` Q4 resolution). Sequencing:
  - This spec plan dispatches its 16-PR `/batch` Phase 2 worker spawn on ExitPlanMode approval (16 PRs + U13 closeout-action per canonical count at line 133)
  - **Simultaneously** (not after), operator authorizes creation of `reports/apply-verbatim-substrate-pivot-<new-random-slug>.md` — the apply plan
  - Apply plan inherits this plan's specs as input contracts; inherits SOP Deviation #11 governance; inherits Builder tier choice; inherits HYBRID operating mode + affirmative-US gate; inherits K2 metadata-filter contract; inherits all 16 PR specs (UG, U5, U6, U7, U8a, U8b, U9, U10, U11a, U11b, U12, U14, U15, U16, U17, U18) verbatim
  - Apply plan ships ~1 week after this spec plan; substrate begins capturing US-classified verbatim within ~1-2 weeks of operator approval

- **What the apply plan WILL contain** (preview, not in scope here — apply-unit IDs match canonical Apply-Plan Contract at the bottom of this plan). **G-B Layer-2 v1 status as of 2026-05-24**: ✅ COMPLETE (all 8 DDL ops applied per `g-b-layer-2-v1-apply-result-2026-05-24.json`); preflight-receipts gates on U8a-apply + U16-apply described below are SATISFIED — the procedural language ("FAIL the gate until G-B clears") describes the gate's *behavior contract* (what it would have done if G-B were still pending), which is now passing through to the next gate-check (apply-unit-specific receipts):
  - U7-apply: WF-11 X1-X7 node creation via n8n MCP (matches U7 spec exactly) — **G-B-INDEPENDENT, spawns immediately**
  - U8a-apply: BQ DDL execution for `conference_transcripts` + `pinecone_query_audit` + `conference_transcripts_quarantine` (matches U8a spec) — **G-B GATE SATISFIED 2026-05-24** (per `/grill-with-docs` Q10 resolution); preflight-receipts cite G-B apply receipts (`g-b-layer-2-v1-apply-result-2026-05-24.json` 8/8 + `preflight-receipts-G-B-Layer-2-v1-Apply-2026-05-24.json` PASS) and proceed subject to apply-unit-specific receipts
  - U8b-apply: `pinecone_k2_client` two-surface implementation (n8n Code-node JS + HITL OPS Python/Node) per U8b spec; CI workflow lands via U18-apply — **G-B-INDEPENDENT, spawns immediately**
  - U9-apply: Backfill workflow clone of `9HBb8qpLat1hdVnL` + continuous-mode cron + multi-factor priority + reclaim sub-mode (matches U9 spec) — **G-B-INDEPENDENT, spawns immediately** (but cannot fire until U8a-apply lands since it depends on `conference_transcripts` table)
  - U10-apply: Hermes citation resolver layer build (consumed by HITL OPS repo) — **G-B-INDEPENDENT, spawns immediately**
  - U14-apply: Pinecone namespace creation `caio-engagements-transcripts` + key rotation (matches U14 config) — **G-B-INDEPENDENT, spawns immediately**
  - U15-apply: DR runbook dry-run execution against sandbox namespace + reconciliation (gates production fire) — **G-B-INDEPENDENT, spawns immediately**
  - U16-apply: BQ DDL execution for `client_scope_assignments` table including residency_override_* columns (matches U16 spec) — **G-B GATE SATISFIED 2026-05-24** (paired with U8a-apply per Q10; same completion receipts apply)
  - U17-apply: Affirmative-US classification algorithm implementation + counsel-review queue + Slack channel `#sb-verbatim-quarantine` — **G-B-INDEPENDENT, spawns immediately**
  - U18-apply: CI workflow `.github/workflows/k2-contract-test.yml` activation + operator dashboard build + Slack channel provisioning — **G-B-INDEPENDENT, spawns immediately**
  - Plus preflight-receipts JSON per apply unit (9-receipt gate per `sb-preflight-receipts`)

  **Q10 sequencing rule (now SATISFIED post-2026-05-24)**: G-B Layer-2 v1 is a **per-unit gate (U8a-apply + U16-apply only), NOT a global gate**. The apply plan dispatches all 10 production-state apply units in parallel via `/batch` Phase 2 (the 4 spec-propagation units are spec-side updates, not parallel-dispatch workers — see Apply-Plan Contract at line 1248). **Historical note on the gate design**: U8a-apply + U16-apply preflight-receipts would have explicitly cited G-B unblock status and failed the gate until G-B cleared; operator would have manually fired U8a-apply + U16-apply post-G-B with no auto-spawn. **Actual outcome**: G-B Layer-2 v1 completed within ~1 day of credential remediation (matched the "0.5-1 day if credentials ready" prediction in U18 §7). U8a-apply + U16-apply now cite G-B completion receipts as gate-satisfied evidence; they proceed subject to apply-unit-specific receipts only.

- **What the apply plan WILL NOT re-litigate**: K2 contract (locked per U8b); Builder tier choice (locked per U14); HYBRID operating mode (locked per U17); affirmative-US gate (locked per U17); chunking algorithm + parent_utterance_id semantics (locked per Q2 / U8a); citation-identity resolver α/β/γ phases (locked per U10); residency-override columns (locked per U16). Apply plan's job is execution discipline, not architectural decisions.

- **G-B Layer-2 v1 unblock work** (covered by `preflight-receipts-G-B-Layer-2-v1-2026-05-23.json` BLOCKED state — now superseded by `preflight-receipts-G-B-Layer-2-v1-Apply-2026-05-24.json` PASS verdict + `g-b-layer-2-v1-apply-result-2026-05-24.json` 8/8 DDL ops complete) — **COMPLETE as of 2026-05-24**; U8a-apply + U16-apply unblocked
- **Counsel re-review for Admin Data Handling Guide amendment** — counsel-signoff PDF gates only the *deferred set* per U17 HYBRID mode; not a global blocker
- **Hermes implementation in HITL OPS repo** (U10 spec is consumed by HITL OPS repo for separate PR there)

---

## Verification

After all 16 PRs land as merged + U13 closeout-action complete (per canonical count at line 133), verify end-to-end:

1. `git log` shows 16 PR merges with one commit per file per CLAUDE.md rules (UG bundle = 4 commits; U18 = 3 sibling commits; all other PRs = 1+ commits per their unit's file list)
2. `reports/INDEX.md` lists all 11 `reports/*.md` slugs introduced or owned by this plan (this plan itself + 10 unit-owned reports: U7 + U8a schema + U8b k2-client-contract + U9 + U10 + U14 memo + U15 runbook + U16 + U17 + U18 ops-runbook)
3. `docs/adr/0002-*.md` exists and is referenced by Charter §10.2, SOP Deviation #11, Tracker, and R7 frontmatter; `docs/adr/0003-*.md` (DPP) exists per U18 sibling commit and is referenced by U18 §8 + Hermes handoff §6
4. R7 `privacy-compliance-checker.md` shows rules P1-P13 (was P1-P8); P13 references `pinecone_query_audit` table from U8a
5. `active/verification/fixtures/verbatim-pivot-seed.json` (U11a) exists and is consumed by U5 e2e
6. `active/verification/contract-tests/pinecone-k2-client-fixtures.json` (U11b) exists and is consumed by U8b CI gate via `.github/workflows/k2-contract-test.yml` (U18 sibling commit)
7. `MEMORY.md` shows new `project_verbatim_substrate_pivot` entry (U13 closeout)
8. `/sb-closeout` Phase 2 drift surface returns CLEAN on this plan
9. ADR-0002 is referenced as `Supersedes` from any future apply-unit PR
10. U14 memo documents Builder-tier lock + 6 upgrade triggers + 4-lens synthesis
11. U15 runbook documents re-embed-from-BQ procedure + dry-run sub-procedure
12. Cross-reference lint passes: ADR↔Charter↔SOP↔Tracker↔R7↔U8a↔U8b↔U16↔U17↔U18 all cite each other correctly per restructure table (lines 121-129) + canonical count (line 133)

**Substrate trust verification**: After apply units land (post-plan), fire a synthetic WF-11 test meeting. Verify:
- 1 row in `conference_ledger` (existing behavior)
- N rows in `conference_transcripts` (N = chunks)
- N records in Pinecone `caio-engagements-transcripts` namespace
- All carry `client_slug` + `call_type` + `participant_consent_status` + `participant_consent_map` metadata
- Reconciliation node X7 reports `bq_count == pinecone_count`
- `pinecone_query_audit` table receives a log row when Hermes queries the new namespace
- U15 dry-run procedure executed successfully against a sandbox namespace (substrate-trust gate)

**Substrate trust verification**: After apply units land (post-plan), fire a synthetic WF-11 test meeting. Verify:
- 1 row in `conference_ledger` (existing behavior)
- N rows in `conference_transcripts` (N = chunks)
- N records in Pinecone `caio-engagements-transcripts` namespace
- All carry `client_slug` + `call_type` + `participant_consent_status` metadata
- Reconciliation node X7 reports `bq_count == pinecone_count`

---

## Co-Validate Findings Applied

### Codex review (mcp__validate-plans-and-brainstorm-ideas__codex, 2026-05-23) — 7 findings

| # | Finding | Disposition | Where applied |
|---|---|---|---|
| F1 | "Every word in Pinecone" requirement vs two-tier framing — needs explicit retrievable-text lock | **ACCEPTED** | U8 — `metadata.text` field carries retrievable verbatim per chunk |
| F2 | Pinecone limits: 40KB metadata, 100KB full-text, 2MB doc — chunking must respect | **ACCEPTED** | U8 — chunk sizing 800 tokens (~4KB) well under limits documented |
| F3 | Pinecone backups don't support full-text-search document-schema indexes — Standard's backup is non-functional at our index shape | **ACCEPTED (load-bearing)** | U14 acknowledges; U15 added as substitute substrate-trust gate |
| F4 | $50/mo cost projection unsupported by sizing model | **ACCEPTED** | U14 cost section now has full sizing (290K chunks, ~$20.05/mo all-in) |
| F5 | Sequencing too governance-heavy for active deletion risk — preserve before governance | **ACCEPTED (reframe)** | Activation Sequence reordered: Wave A (preserve specs) ∥ Wave B (governance); §0 4-deliverable framing added |
| F6 | Backfill needs multi-factor priority + failed-extraction quarantine queue | **ACCEPTED** | U9 — multi-factor priority_score formula + `conference_transcripts_quarantine` table + OpenAI rate-limit handling |
| F7 | Hermes citation-identity migration underspecified — old Drive citation IDs must continue to resolve or be tombstoned | **ACCEPTED (load-bearing)** | U10 — citation-identity resolver + `hermes_citation_resolver_map` + α/β/γ cutover phases |
| Better Shape | Collapse 14→4 deliverables (Preserve / Index / Backfill / Migrate Consumers) | **PARTIAL ACCEPT** | §0 Section 0 added as conceptual framing; 14→15 units kept for git-worktree isolation |

### My parallel review — 10 issues

| # | Issue | Disposition | Where applied |
|---|---|---|---|
| 1 | U11 fixture chicken-and-egg | **ACCEPTED** | Risk Callouts; U11 e2e reframed |
| 2 | Doc-only e2e abdication | **ACCEPTED** | E2E recipe now requires cross-reference lint + co-validate for doc-only units |
| 3 | K2 fix scope ambiguity (Single Brain vs HITL OPS) | **ACCEPTED** | U10 explicitly notes "consumed by HITL OPS repo" |
| 4 | v5 Krez records disposition undefined | **ACCEPTED** | U8 explicit disposition: stay as additive summary records alongside new verbatim chunks |
| 5 | U12+U13 collapse | **OVERRIDDEN** | Kept separate: repo INDEX vs user-scope MEMORY are different file domains |
| 6 | OpenAI rate-limit during backfill | **ACCEPTED** | U9 explicit batch/backoff/rate-limit handling |
| 7 | U5 e2e impossible in worktree (agent not CLI) | **ACCEPTED** | U5 e2e reframed as static lint + cross-reference (runtime agent fire deferred) |
| 8 | Apply-unit forward-pointers missing | **PARTIAL ACCEPT** | Activation Sequence diagram shows apply-unit gates; full inventory deferred to post-plan |
| 9 | Webhook trigger assumption unverified | **ACCEPTED with caveat** | U7 includes webhook-driven note + caveat: if Workspace event-subscription unavailable, fall back to ~minute-cadence poll |
| 10 | Retroactive EU consent gap | **ACCEPTED** | U2 + U6 retroactive consent callout; U9 domain-whitelist gate |

### 4-Lens Pinecone tier upgrade assessment (2026-05-23, in response to operator question on Builder→Standard)

| Lens | Verdict | Key finding |
|---|---|---|
| A — Scalability | SCALES-ON-BUILDER | 1,000-namespace ceiling won't bind 3+ yrs; K2 namespace-per-client could force upgrade in 3-5 yrs |
| B — Compliance | UPGRADE-RECOMMENDED (conditional) | K2 multi-consumer RBAC strongest argument but future-state; DSAR-without-restore fragile |
| C — Cost | STAY-ON-BUILDER | $360/yr delta buys non-functional features (F3) + redundant capability (BQ already safety net) |
| D — DR | BUILDER-DR-ACCEPTABLE | Re-embed-from-BQ runbook is the real gap (now U15); Standard backup speculative spend at FTS shape |

**Consensus 3:1 STAY-ON-BUILDER.** 6 upgrade triggers documented in U14 — any one fires → revisit Standard. Tier lock in this plan does not foreclose future Standard upgrade (admin-console toggle, zero migration cost).

### Net findings integration

- **8 of 8 Codex findings integrated** (F1-F7 + Better Shape as Section 0)
- **9 of 10 self-review issues integrated** (1 overridden with rationale)
- **15 unit decomposition** (was 14; added U15 re-embed runbook)
- **Plan now reflects empirically-grounded substrate trust**: Builder tier + BQ canonical + U15 runbook is stronger than Standard tier + speculative backup

Plan is ready for ExitPlanMode (subject to U17 counsel-signoff gate satisfaction before Wave B merge).

---

## 6-Lens Codex Review (2026-05-23, post-co-validate v2 pass)

After operator request, dispatched 6 lensed Codex reviews (Security, Code-Quality, Architecture, Structural, Compliance, Operations) directly from main thread (sub-agent path blocked by plan-mode harness restrictions on MCP). All 6 returned. Severity summary:

| Lens | CRITICAL/BLOCKER | HIGH/P1 | MEDIUM/P2 | Biggest gap |
|---|---|---|---|---|
| Security | 2 CRITICAL | 4 HIGH | 1 MEDIUM | K2 enforced by application discipline only; Pinecone `metadata.text` is largest bypass on Builder |
| Code-Quality | 0 | 5 HIGH | 4 MEDIUM | Idempotency keys + reconciliation semantics underspecified under retries/concurrency |
| Architecture | 0 | 5 net fixes | — | `client_slug` should be third substrate primitive (`client_scope_assignments`), not on transcripts or lens |
| Structural | 0 | 4 HIGH | 3 MEDIUM | U13/U14 not normal repo PRs; SOP Deviation #6 ID collision (renumbered #7); slug convention violation; missing skills in worker context |
| **Compliance** | **3 BLOCKERS** | 4 HIGH | 1 Medium-High | **Indefinite retention + EU backfill requires counsel-approved lawful-basis BEFORE merge** |
| Operations | 2 P0 | 4 P1 | 1 P2 | Single-operator on-call model assumes machinery that doesn't exist |

**Net: 5 CRITICAL/BLOCKER + 26 HIGH/P1 + 10 MEDIUM/P2 findings.**

### Findings → Plan Integration Mapping

| Finding | Severity | Disposition | Where applied |
|---|---|---|---|
| Compliance BL1: Indefinite retention needs counsel sign-off PRE-merge | BLOCKER | **ACCEPTED** | U17 (new) — counsel-signoff PDF gate before Wave B merge |
| Compliance BL2: EU-domain whitelist structurally wrong | BLOCKER | **ACCEPTED** | U17 (new) — affirmative-US classification replaces EU-whitelist |
| Compliance BL3: Apr-2026 consent-decline propagation needs counsel re-review | BLOCKER | **ACCEPTED** | U17 (new) — U9 backfill blocked pending sign-off |
| Security CRITICAL #1: K2 not enforced at every read path | CRITICAL | **ACCEPTED** | U8 — mandatory K2 metadata-filter contract added; helper module `pinecone_k2_client` wraps ALL calls |
| Security CRITICAL #2: Pinecone metadata.text bypass on Builder | CRITICAL | **ACCEPTED** | U8 — fetch-by-ID without client_slug filter is FORBIDDEN |
| Architecture: `client_slug` should be third substrate primitive | HIGH | **ACCEPTED** | U16 (new) — `client_scope_assignments` table; transcripts.client_slug demoted to bridge cache |
| Architecture: U10 resolver α/β/γ hysteresis | HIGH | **ACCEPTED** | U10 — audit counts canonical resolved citation IDs only, not raw refs |
| Architecture: Pinecone "cache" vs canonical | HIGH | **ACCEPTED** | U8 — explicit no-write-back invariant; Pinecone described as "denormalized retrievable projection for search, not canonical transcript storage" |
| Code-Quality: BQ partitioning misaligned (ingested_at vs meeting_date) | HIGH | **ACCEPTED** | U8 — partition by DATE(meeting_date); cluster by (client_slug, conference_id) |
| Code-Quality: BQ idempotency mechanism unspecified | HIGH | **ACCEPTED** | U8 — explicit MERGE keyed on chunk_id; content_hash detects drift not identity |
| Code-Quality: Chunking edge cases (turn<100, utterance>800, UTF-8) | HIGH | **ACCEPTED** | U7 — token-based not byte-slicing; forward-progress invariant; sub-chunking metadata repeats speaker/zone |
| Code-Quality: content_hash canonicalization missing | MEDIUM | **ACCEPTED** | U8 — versioned JSON hash input spec |
| Code-Quality: chunk_id ceiling | MEDIUM | **ACCEPTED** | U8 — `:04d` supports 9999 chunks (~13h dialogue); quarantine on overflow |
| Code-Quality: Priority formula instability | MEDIUM | **ACCEPTED** | U9 — explicit COALESCE/normalize for retry_failure_age |
| Code-Quality: X7 reconciliation false-negative | HIGH | **ACCEPTED** | U8 — retry/backoff window + reconciliation_state field |
| Code-Quality: Quarantine taxonomy incomplete | MEDIUM | **ACCEPTED** | U9 — expanded error_class list + transient-vs-terminal distinction |
| Code-Quality: U15 concurrency-unsafe | HIGH | **ACCEPTED** | U15 — job lock + reembed_job_id + compare-and-swap state |
| Structural: U13 not a repo PR | HIGH | **ACCEPTED** | U13 reclassified as closeout-action; unit count was 15→18 at this review pass (includes U16/U17/U18; U13 listed for closeout). **Subsequently restructured to 16 PRs + 1 closeout-action per 5-lens execution-tree review; see canonical count at line 133.** |
| Structural: SOP Deviation #6 ID collision | HIGH | **ACCEPTED** | Renumbered #6 → #7 throughout plan |
| Structural: Slug convention violation (functional-descriptors vs random-words) | MEDIUM | **OVERRIDDEN** | Functional-descriptors retained for substrate-spec readability; future random-word convention preserved for ephemeral plans. INDEX.md row format accommodates both. |
| Structural: Cross-reference lint targeting | MEDIUM | **ACCEPTED** | E2E recipe Step 6 — lint targets exact headings/body strings, not generic grep |
| Structural: Missing skills in worker context | HIGH | **ACCEPTED** | Worker template now includes fallback procedures if simplify/co-validate unavailable |
| Operations P0 #1: G-B not just external | P0 | **ACCEPTED** | U18 — names operator as G-B unblock owner + duration estimate + go/no-go |
| Operations P0 #2: Page-at-<1d unsustainable | P0 | **ACCEPTED** | U18 — replaces "page" with "urgent action during business hours" |
| Operations P1: WF-11 latency SLO undefined | P1 | **ACCEPTED** | U7 — explicit SLO "Slack summary visible within N minutes p95"; consider async split |
| Operations P1: U15 degraded-mode undefined | P1 | **ACCEPTED** | U18 — explicit mode-table; BQ-read-only fallback during rebuild |
| Operations P1: Priority weights no telemetry | P1 | **ACCEPTED** | U18 — `conference_transcripts_priority_telemetry` BQ table |
| Operations P1: Billing alert too coarse | P1 | **ACCEPTED** | U18 — service-specific alerts (OpenAI daily >$1, 7-day projected >$5) |
| Operations P1: Quarantine workflow undefined | P1 | **ACCEPTED** | U18 — Slack channel + payload schema + replay command + dashboard |
| Operations P2: 15-worker recovery undefined | P2 | **ACCEPTED** | U18 — coordinator runbook for stalled-worker recovery |

**Net: 28 findings accepted, 1 overridden with rationale (slug convention). Plan grew from 15 → 18 units at this 6-Lens review pass. Subsequently restructured to 16 PRs + 1 closeout-action per 5-lens execution-tree review (see canonical count at line 133 and restructure table at lines 121-129).**

### Critical Pre-Merge Blocker Status

⚠️ **U17 counsel-signoff gate is BLOCKING for Wave B (governance) merge.** This plan cannot fully merge to main until:
1. Counsel reviews indefinite-retention lawful basis (GDPR Art 5/6/13/14/17, BIPA §15)
2. Counsel approves affirmative-US classification + non-US deferral procedure
3. Counsel reviews Apr-2026 consent-decline propagation
4. Sign-off PDF lands in repo + ADR-0002 amendment references it
5. SOP Deviation #11 status updates to "counsel-approved with conditions"

Wave A (preservation specs) can proceed in parallel because spec authoring does not constitute substrate mutation. Apply units cannot fire until U17 gate satisfies.

### Plan State at End of 6-Lens Review

- **18 work units at end of 6-Lens review** (was 15; added U16 client_scope_assignments, U17 counsel gate, U18 ops runbook; U13 reclassified as closeout-action) — **subsequently restructured to 16 PRs + 1 closeout-action per 5-lens execution-tree review; see canonical count at line 133**
- **8 new `reports/*.md` files at end of 6-Lens review** (was 6; added U16, U17, U18 spec memos) — **subsequently 11 total per 5-lens restructure (added U8b k2-client-contract spec + U11a/U11b fixture split represented in `active/verification/`); see Verification section line 755 for current canonical list**
- **28 of 29 6-lens findings accepted; 1 overridden with rationale**
- **Substrate model corrected**: K2 authz lives in `client_scope_assignments` substrate primitive, not on transcripts and not in lens
- **Counsel-signoff gate added**: U17 is the pre-merge blocker for Wave B
- **Operational machinery specified**: U18 closes single-operator-assumption gaps
- **Plan length**: ~700 lines

Plan is ready for ExitPlanMode subject to U17 counsel-signoff gate. Operator decision required: proceed with the canonical 16-PR Wave A (preservation specs) in parallel with counsel engagement, OR pause all plan work until counsel returns.

---

## Execution Strategy — Parallel Agents (Decided)

The 16 PRs + 1 closeout-action must execute via **dispatched parallel agents** (`/batch` Phase 2 pattern), NOT autonomous-loops. Decision rationale below; runbook for the operator follows.

### Decision: Parallel Agents Over Autonomous-Loops

| Criterion | Parallel Agents | Autonomous-Loop | Winner |
|---|---|---|---|
| Unit independence | 16 PRs + 1 closeout-action are git-worktree-isolatable + independently mergeable by design | Loop iterates sequentially over a single state | **Parallel** |
| Decision-boundary | Each unit has clear scope; no interior decisions a loop would surface | Loop requires "what's next" decisions a recommender can't fully make | **Parallel** |
| Counsel-signoff gate | U17 BLOCKS Wave B merge; non-blocking units (Wave A specs) can proceed simultaneously | Loop would stall the whole pipeline on U17 | **Parallel** |
| Wall-clock | ~15-30 min for all 16 PRs in parallel (assuming worker capacity available) | 16 PRs × ~5-10 min sequential = 1.5-3 hours | **Parallel** |
| Failure isolation | One worker fails → other 15 PRs unaffected; isolated worktree | One step fails → loop halts | **Parallel** |
| Coordination overhead | Coordinator renders status table + tracks PR URLs | Loop manages state but can drift | **Parallel** |
| Single-operator review burden | 16 PRs to review (can batch-review specs) | Operator-in-loop reviews each step | **Parallel** (with batched review) |
| Recovery | U18 coordinator runbook covers worker recovery | Loop has built-in retry but loses parallelism | **Parallel** |

**Decision**: Dispatch **16 parallel agents** (one per PR; UG governance bundle is 1 agent spawning 4 commits) via `Agent` tool with `isolation: "worktree"` + `run_in_background: true`. Per `/batch` Phase 2 spec: launch all 16 in a single message block. U13 (MEMORY closeout-action) fires separately as a non-PR operator action after PRs land.

### When Autonomous-Loop Would Have Been Better

For completeness — autonomous-loop would have been the right choice IF:
- The 16 PRs had sequential dependencies between PR merges (they don't — explicit design)
- Decisions during execution required cumulative context from prior steps (they don't — each unit has self-contained scope)
- The work was uncertain / exploratory rather than well-specified (it's well-specified per the plan)

None of these conditions hold. Parallel wins decisively.

### Operator Execution Runbook (post-ExitPlanMode approval)

Sequential operator steps after ExitPlanMode approval:

**Phase 1 — Engage counsel (parallel with Phase 2)**
- Send U17 counsel-signoff checklist to counsel (GDPR Art 5/6/13/14/17 + BIPA §15 + affirmative-US classification + Apr-2026 consent-decline propagation)
- Expected timeline: 1-2 weeks for counsel return
- Counsel response gates Wave B merge; does NOT gate Wave A spec authoring

**Phase 2 — Dispatch 16 parallel workers (immediate)**
The coordinator agent (this Claude session or successor) dispatches all 16 PR-workers in one message block. Each worker:
- Receives the verbatim Worker Instructions Template (per `/batch` Phase 2 spec)
- Receives unit-specific task description (file paths, change description) copied verbatim from this plan
- Runs in isolated git worktree via `isolation: "worktree"`
- Executes in background via `run_in_background: true`
- Returns final line `PR: <url>` or `PR: none — <reason>`

Dispatch order (single message, parallel — 16 PR-workers):
```
Governance bundle (1 PR, 4 commits): UG = U1 + U2 + U3 + U4
Wave A spec PRs: U7, U8a, U8b, U9, U10, U11a, U11b, U15, U16
Wave B governance-consuming PRs: U5, U6, U17
Other PRs: U12 (INDEX.md), U14 (Pinecone tier memo), U18 (ops runbook + ADR-0003 + CI workflow, 3 sibling commits)
Closeout-action (non-PR, post-merge operator action): U13 (MEMORY.md amendments)
```

Total: **16 GitHub PRs + 1 closeout-action (U13).** Matches canonical count at line 133.

**Phase 3 — Coordinator tracking**
As each worker returns with `PR: <url>` line, coordinator parses + renders status table:

```
| # | Unit | Status | PR |
|---|------|--------|-----|
| 1 | U1 ADR-0002 | done | github.com/.../pull/N |
| 2 | U2 Charter §10.2 | running | — |
| ... | ... | ... | ... |
```

When all 16 report, render final table + 1-line summary (e.g., "16/16 PRs landed; U13 closeout pending").

**Phase 4 — Wave B counsel gate**
When counsel returns sign-off PDF:
- Operator lands PDF in repo (e.g., `docs/counsel-signoff/2026-XX-XX-verbatim-substrate.pdf`)
- Amend ADR-0002 to reference PDF commit
- Mark SOP Deviation #11 status = "counsel-approved with conditions"
- Merge Wave B governance PRs to main
- Wave A spec PRs may merge anytime (do not gate on counsel)

**Phase 5 — Apply-units (post-plan, separate work)**
After all 16 PRs merged + U13 closeout complete + counsel sign-off landed + G-B Layer-2 v1 unblocked (✅ COMPLETE 2026-05-24) + U14 key rotation complete + U15 dry-run passed:
- Spawn apply-units in a separate plan brief (out of scope here)
- Apply-units consume the specs from U7/U8a/U8b/U9/U10/U15/U16/U17/U18 to actually build the WF-11 amendment, backfill workflow, schema migration, K2 contract enforcement, etc.

### Failure-Recovery Posture

Per U18 coordinator runbook:
- **Stalled worker** (no PR URL after 60 min) → coordinator captures logs, marks failed, retries in fresh worktree
- **Failed e2e** → worker reports `PR: none — e2e failed: <reason>`; coordinator triages
- **Merge conflict** → operator resolves before re-spawning worker
- **Counsel withholds sign-off on U17** → entire plan reverts via Reversal Path documented in SOP Deviation #11: backfill stops, BQ rows soft-deleted via tombstone, Pinecone records purged, v5 pivot restored

---

## Hermes AI Council Agent — Handoff Document

**Purpose**: This section is the alignment artifact for coding the Hermes AI Council Agent in the `E:\HITL OPS` repo. After this plan's 16 PRs merge + U13 closeout complete, the engineer/agent implementing Hermes uses this section to understand what Single Brain provides, what contracts Hermes must respect, and what specifically changed in Single Brain to enable Hermes.

**Author**: Claude Opus 4.7 under plan-mode `/batch` orchestration, 2026-05-23
**Consumer**: Engineer or agent coding Hermes in `E:\HITL OPS\PLAN.md` workflow
**Read after**: Reading `E:\HITL OPS\PLAN.md` (1855 lines) for Hermes spec; then read this handoff for Single-Brain-side context
**Read before**: Writing any code that calls Single Brain substrates

### Single Brain — What It Provides to Hermes Post-Plan-Merge

Hermes consumes Single Brain through these contracts (all available after this plan's 16 PRs land + U13 closeout complete + apply work completes):

**1. BigQuery — Canonical Verbatim Store**
- Dataset: `caio-engagements` (existing)
- Table: `conference_transcripts` (NEW, per U8a) — chunked verbatim text with speaker labels, timestamps, content_hash, retrievability, soft-delete tombstones
- Table: `client_scope_assignments` (NEW, per U16) — authoritative K2 authz lookup; `client_slug` lives here, NOT on `conference_transcripts`. Includes `residency_override_*` columns per U16 (absorbed from U17 per restructure)
- Table: `pinecone_query_audit` (NEW, per U8a) — log every Pinecone query from Hermes; satisfies R7 P13 at application tier
- Table: `conference_transcripts_quarantine` (NEW, per U9) — failed extractions; Hermes should NOT cite chunks from quarantined conferences
- Table: `hermes_authorization` (existing in HITL OPS plan; modified per U10) — per-conference grants. **K2 fix from this plan: `client_slug STRING NOT NULL` column added.**
- View: `vw_conference_ledger_hermes` (existing) — Hermes's read-surface; only returns rows where authorization is granted

**2. Pinecone — Semantic Index (NOT Canonical)**
- Index: `single-brain` (existing)
- Namespace: `caio-engagements-transcripts` (NEW, per U8a) — chunked verbatim with retrievable `metadata.text`
- Namespace: `caio-engagements` (existing) — summary recall (kept additive, not replaced)
- **Critical contract**: Pinecone is a **denormalized retrievable projection for search, not canonical transcript storage**. Hermes MUST treat Pinecone as cache; canonical text always lives in BQ. If Pinecone is rebuilt (per U15 DR runbook), Hermes's citation hashes must still verify against BQ.

**3. K2 Authorization Contract (CRITICAL — affects every Hermes call)**
- **Rule**: `client_slug` is the only valid authz fact (per memory `feedback_client_slug_explicit_authz_K2.md`)
- **Lookup**: Hermes MUST resolve `client_slug` via `client_scope_assignments` table (NEW per U16), NOT via `conference_transcripts.client_slug` bridge column or `domain_key`
- **Filter contract**: Every Pinecone `query`, `fetch`, AND `describe_index_stats` call MUST include `metadata.client_slug == <authorized_slug>` filter. Direct fetch-by-ID without filter is FORBIDDEN. Use helper module `pinecone_k2_client` (canonical spec per U8b; contract-test fixtures per U11b; CI gate per U18); bypass = security incident
- **Audit**: Every Pinecone call logs to `pinecone_query_audit` with requester_email, namespace, filter_client_slug, top_k, latency_ms

**4. Citation Resolver Contract (U10 — load-bearing for Hermes)**
- Hermes drops SA-JWT Drive `files.get(alt=media)` from citation-anchoring (per U10)
- Replaces with BQ `conference_transcripts` query + Pinecone semantic search
- Citation-validator: hash-check against BQ `content_hash`, not Drive bytes
- Citation-identity resolver layer: legacy Drive citation IDs → canonical chunk_id OR tombstone
- Resolver storage: BQ table `hermes_citation_resolver_map` — maintained by U9 backfill workflow
- α/β/γ migration phases:
  - Phase α: Resolver returns BOTH old + new IDs (dual-write); new Hermes proposals cite Drive URL with chunk_id as audit trail
  - Phase β: chunk_id primary, Drive URL secondary
  - Phase γ: chunk_id only; Drive URLs deprecated (existing audit records still readable via resolver)
- **Phase α→β cutover gate (per `/grill-with-docs` Q13 resolution — Drive-coverage-weighted metric + operator attestation)**:
  - **Metric definition**:
    ```sql
    SELECT
      (SELECT COUNT(DISTINCT conference_id)
        FROM `high-bee-492616-f4.single_brain_audit.conference_transcripts`
        WHERE deleted_at IS NULL) AS numerator,
      (SELECT COUNT(DISTINCT conference_id)
        FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
        WHERE recording_file_id IS NOT NULL
          AND meeting_date > DATE_SUB(CURRENT_DATE(), INTERVAL 180 DAY)) AS denominator,
      SAFE_DIVIDE(numerator, denominator) AS drive_coverage_ratio
    ```
    Numerator = conferences with at least one verbatim chunk in substrate (non-tombstoned). Denominator = conferences whose Drive Doc was still extant when backfill started (`meeting_date` within Drive-TTL window = 180 days). Ratio ≥ 0.80 = cutover-eligible.
  - **Eligibility flag**: when ratio crosses 0.80, dashboard surfaces `cutover_eligible: true` indicator + Slack notification to `#single-brain-ops`. **Cutover does NOT auto-fire** — operator reviews dashboard + attests via slash command `/sb-cutover-attest alpha-to-beta <ratio> <attestation_note>`.
  - **Attestation evidence stored**: `hermes_citation_resolver_map_cutover_log` BQ table — phase_transition (`alpha_to_beta` | `beta_to_gamma`), ratio_at_attestation, attested_by, attested_at, attestation_note.
  - **Oscillation handling**: if ratio temporarily dips below 0.80 after attestation (e.g., new meetings arrive faster than backfill processes them), Phase β stays in effect (cutover is monotonic). Only a counsel-rejection or operator-revert can return to Phase α.
- **Phase β→γ cutover gate**: same metric structure, threshold = 1.00 OR explicit operator attestation that residual gap is acceptable (e.g., specific conferences known-irrecoverable due to Drive TTL fire during counsel wait). Same `/sb-cutover-attest beta-to-gamma <ratio> <attestation_note>` slash command.

**5. R7 Privacy Compliance Rules (P9-P13 — Hermes must satisfy at runtime)**
- **P9**: `participant_consent_map` must be present and non-empty on every consumed transcript; Apr-2026 in-meeting-decline propagation honored (Hermes treats decliners' utterances as redacted)
- **P10**: DSAR procedure documented; soft-delete tombstone + content-hash legal hold + 30-day completion SLO; Hermes consumers must check `deleted_at IS NULL` on every read
- **P11**: Verbatim retention parity — if parent conference is tombstoned, all chunks tombstone simultaneously
- **P12**: `vw_conference_ledger_hermes` filter integrity — Hermes MUST query through view, never raw `conference_ledger`
- **P13**: Analyzer-read audit log — every Hermes Pinecone/BQ read logs to `pinecone_query_audit` or equivalent

**6. Operational Posture (U18)**
- Single-operator on-call model: Hermes failures route to Slack `#single-brain-ops` (urgent during business hours, not 24/7 pages)
- Degraded mode: if Pinecone is rebuilding (U15 fired), Hermes operates in **BQ-read-only mode** — simple full-text search against `conference_transcripts.text`, no semantic
- Worker recovery: per U18 coordinator runbook
- **DPP (Default-to-Progress, P0-Preempt) scheduling discipline**: Hermes must respect the DPP pattern (per U18 §8) when scheduling its own retrieval load against substrate. Specifically: Hermes citation-anchor queries run at default priority; if substrate emits a P0-preempt event (DSAR-emergency / re-embed-emergency / Wave-3-migration-emergency / counsel-reversal / backfill-emergency / WF-11-emergency), Hermes queues citation work and resumes after P0 clears. Hermes-side implementation: subscribe to `pinecone_query_audit.event_type` for any `*_p0_preempt` event and back off citation queries by 30s default + exponential to 5min max.

### What Hermes Must Implement (HITL OPS Repo Side)

Diff-spec consumed by HITL OPS repo from this plan (per U10):

1. **Drop**: SA-JWT Drive `files.get(alt=media)` from PLAN.md:259 (citation-anchoring)
2. **Add**: BQ `conference_transcripts` query for citation anchoring via `pinecone_k2_client` helper
3. **Add**: Citation-identity resolver layer reading from `hermes_citation_resolver_map`
4. **Modify**: `hermes_authorization` DDL — add `client_slug STRING NOT NULL` column
5. **Modify**: Hermes auth chain — `client_scope_assignments` lookup replaces `domain_key`-based resolution
6. **Add**: R7 P9-P13 runtime checks before any verbatim retrieval
7. **Add**: Citation validator hash-check against BQ `content_hash`
8. **Add**: Slack-card `evidence_quote` ≤200-char enforcement via U10 resolver (central truncation, not presentation-only)

### What Hermes Must NOT Do

- ❌ Read `conference_transcripts.text` without resolving `client_slug` from `client_scope_assignments` first
- ❌ Treat Pinecone as canonical (Pinecone can be rebuilt; BQ is source of truth)
- ❌ Fetch Pinecone by chunk_id without metadata filter (K2 bypass = security incident)
- ❌ Cite chunks from quarantined conferences (`conference_transcripts_quarantine` table)
- ❌ Ignore `deleted_at` tombstones (DSAR-honoring)
- ❌ Cite chunks from non-counsel-signed-off conferences (per U17 — until counsel sign-off lands)

### Key File References for Hermes Engineer

| Purpose | File path |
|---|---|
| Hermes spec (read first) | `E:\HITL OPS\PLAN.md` |
| This handoff (read second) | `E:\The Single Brain\reports\we-want-to-plan-modular-lollipop.md` § Hermes Handoff |
| Substrate Charter | `E:\The Single Brain\docs\SingleBrain_Substrate_Charter_v0.md` (especially §1, §9.2, §10.2 + §10.2.1 amendment) |
| ADR-0002 substrate-owns-verbatim | `E:\The Single Brain\docs\adr\0002-substrate-owns-verbatim-drive-ephemeral.md` (created by U1) |
| K2 rule canonical | MEMORY entry `feedback_client_slug_explicit_authz_K2.md` |
| BQ schema specs | `E:\The Single Brain\reports\conference-transcripts-bq-pinecone-schema.md` (U8a) + `pinecone-k2-client-contract.md` (U8b) + `client-scope-assignments-substrate-primitive.md` (U16) |
| R7 P9-P13 rules | `E:\The Single Brain\.claude\agents\privacy-compliance-checker.md` |
| Citation resolver spec | `E:\The Single Brain\reports\hermes-citation-surface-migration-spec.md` (U10) |
| Re-embed DR runbook | `E:\The Single Brain\reports\pinecone-re-embed-from-bq-runbook.md` (U15) |
| Counsel-signoff gate | `E:\The Single Brain\reports\affirmative-us-classification-counsel-gate.md` (U17) |
| Ops runbook | `E:\The Single Brain\reports\operator-on-call-degraded-mode-recovery-runbook.md` (U18) |
| CLAUDE.md project ops | `E:\The Single Brain\CLAUDE.md` § Single Brain Operations + § Vocabulary (Pre-build Gate) |

### Pre-Build Gate Verdict for Hermes (re-run under new substrate direction)

Original (2026-05-23 Hermes assessment turn) said Hermes Q2 = NO → DEFER (workshop-topic suggestion is lens, not substrate). Under the new substrate direction (verbatim canonical in BQ, Pinecone retrievable), Q2 flips to YES because verbatim substrate ownership is business-stable and Hermes operates over substrate-canonical content, not lens interpretations.

**Net**: Hermes now passes Pre-build Gate (3 YES). Original DEFER recommendation is superseded by this plan's reversal of v5 pivot.

### Sequencing for Hermes Implementation

1. **Wait for**: this plan's 16 PRs merged + U13 closeout complete + counsel sign-off PDF landed (U17) + G-B Layer-2 v1 unblocked (✅ COMPLETE 2026-05-24) + U14 key rotation complete + U15 dry-run passed + apply-units fired
2. **Then**: implement Hermes per `E:\HITL OPS\PLAN.md` + this handoff section
3. **Verify**: Run R7 against Hermes implementation (P9-P13 checks); run security audit on K2 metadata-filter contract
4. **Ship**: Phase-1 against Krez (4 records under conf 53dd312108056fb1) as lowest-blast-radius pilot

### Hermes Engineer FAQ

**Q: Should Hermes ever WRITE to substrate (BQ or Pinecone)?**
A: No. Hermes is read-only against substrate. The only Hermes-side writes are to `hermes_jobs`, `hermes_audit`, `hermes_authorization` (own-tables in HITL OPS scope) plus `hermes_citation_resolver_map` (shared with U10 backfill workflow).

**Q: What if a Hermes query returns 0 results because backfill hasn't covered that conference?**
A: Treat as soft-fail: render Slack card with `[citation unavailable: migration_pending]` tombstone (per U10 resolver). Do NOT silently drop. Operator escalation queue.

**Q: How does Hermes know if a conference is counsel-signed-off?**
A: `client_scope_assignments.assignment_basis` field includes counsel-signoff status. Hermes filters out conferences without sign-off (per U17 gate).

**Q: What if Pinecone is mid-rebuild (U15 fired)?**
A: Operate in BQ-read-only mode (per U18 degraded-mode contract). Citation validator still works (BQ content_hash). Semantic search degraded to full-text search until rebuild completes (4-6h RTO).

**Q: Does Hermes care about Drive at all post-plan?**
A: No. After U10 cutover Phase γ, Hermes has zero Drive dependency. Drive becomes purely an upstream Workspace artifact; Single Brain owns everything Hermes needs.

---

This handoff section is the alignment baseline. Any drift between this handoff and runtime behavior should escalate to operator before Hermes ships.

---

## 5-Lens Codex Execution-Tree Review (2026-05-24)

Operator requested Codex agent teams to review the working/execution tree through different lenses. Five lenses dispatched: Execution-Order, Worker-Spawn-Mechanics, Unit-Atomicity, Dependency-Graph, Apply-Plan-Handoff. Net: 3 BLOCKERS + 1 CRITICAL + 16 HIGH + 14 MEDIUM + 1 LOW = 35 findings.

### BLOCKERS (all 3 integrated above as restructure)

| # | Lens | Finding | Resolution |
|---|---|---|---|
| 1 | Atomicity | U8 carries 3 atomic surfaces | Split U8 → U8a (core schema) + U8b (k2-client-contract) + reachability audit moved to U9 |
| 2 | Atomicity | U11 fixtures serve different consumers | Split U11 → U11a (verbatim-pivot-seed) + U11b (k2-client-fixtures) |
| 3 | Atomicity | U17 introduces schema field on U16's primitive | Move `residency_override_*` columns to U16; U17 owns semantics only |

### CRITICAL (Lens 1 Execution-Order)

**U8-apply → U9-apply ordering missing** (finding text uses pre-restructure `U8-apply` naming; post-restructure equivalent is `U8a-apply`): Q10 only gates U8a-apply on G-B; doesn't enforce U8a-apply→U9-apply order. **Resolution**: apply plan's dispatch enforces `U8a-apply complete` as prerequisite for `U9-apply` regardless of G-B status. Added to apply-plan handoff section below.

### HIGH severity (16 findings) — full text in lens output files; key resolutions:

**Lens 1 Execution-Order**:
- Wave A can reference governance before it exists → Resolution: governance UG bundle merges BEFORE Wave A dispatch (per topological order below)
- Counsel gate blocks Wave B but not apply dispatch → Resolution: apply plan dispatch rule = "merged governance OR explicit governance-not-required classification per unit"
- P-Probe-A/B timing unpinned → Resolution: hard gate immediately before U9-apply readiness; results committed to repo as `active/verification/probes/p-probe-{a,b}-<date>.json`
- P0 preemption during /batch spawn underspecified → Resolution: U18 coordinator runbook adds pause/resume ledger for in-flight workers

**Lens 2 Worker-Spawn**:
- Unit-count drift (19 vs 18) → Resolution: canonical count is now **16 PRs + 1 closeout-action** per restructure
- Skill availability assumed → Resolution: worker template adds explicit fallback procedures if `simplify`/`co-validate` unavailable
- gh failure under-specified → Resolution: worker template requires final payload = branch name + commit SHAs + push status + exact gh failure (not just `PR: none`)
- Failure taxonomy incomplete → Resolution: U18 §6 adds 5 new failure states: `spawn_failed`, `blocked_preflight`, `pushed_no_pr`, `pr_conflicted`, `needs_respawn`

**Lens 3 Unit-Atomicity** (3 HIGH beyond BLOCKERS):
- U5 → U11 hidden dependency (finding text uses pre-restructure `U11`; post-restructure equivalent is `U11a` since R7 testing consumes the verbatim-pivot-seed fixture) → Resolution: U5 e2e explicitly skippable if U11a fixture absent (graceful degradation)
- U7 → U10 + U18 → U19 dangling spec-references → Resolution: U18+U19 merged (per restructure); U7 references to U10 marked "downstream-non-gated"
- U1-U4 should bundle → Resolution: UG bundle per restructure

**Lens 4 Dependency-Graph**:
- U14 ↔ U18 cycle risk → Resolution: U18 audit config is referenced by U14 as "future config consumer," not blocking dependency. U18 splits its audit-config spec into a documentation-only sub-section that U14 references.
- 5 external blockers, not 3 → Resolution: External Blockers table below now enumerates all 5: G-B Layer-2 v1 unblock, counsel sign-off PDF, P-Probe-A, P-Probe-B, U14 admin-console action receipt

**Lens 5 Apply-Plan-Handoff**:
- No formal apply-plan contract → Resolution: Apply-Plan Contract section added below
- Apply-unit naming not enforceable → Resolution: contract requires verbatim unit IDs `U7-apply`, `U8a-apply`, etc.
- Hermes wait condition lacks apply-plan identifier → Resolution: placeholder binding `APPLY_PLAN_SLUG=<to-be-bound-on-creation>` added; Hermes handoff updated

### MEDIUM severity (14 findings) — defer to apply-plan grilling unless surface change required.

### Topological Merge Order (per Lens 4)

Adopted as canonical merge sequence:

```
Tier 1: UG (governance bundle: ADR-0002 + Charter §10.2 + SOP Deviation #11 + Pre-build Gate Tracker)
Tier 2: U11a (verbatim-pivot-seed.json), U16 (client_scope_assignments substrate), U18 (ops runbook + ADR-0003 DPP)
Tier 3: U6 (Admin Data Handling Guide amends), U8a (core schema), U8b (k2-client-contract), U11b (k2-client-fixtures), U10 (Hermes resolver spec)
Tier 4: U5 (R7 P9-P13), U7 (WF-11 X1-X7 spec), U15 (re-embed runbook), U17 (affirmative-US classification + state machine)
Tier 5: U9 (backfill + historical reclaim spec)
Tier 6: U14 (Pinecone tier memo) — moved later because Tier-2 U18 audit config is required for U14 config to make sense
Tier 7: U12 (reports/INDEX.md registration)
Closeout: U13 (MEMORY.md post-merge action — NOT a PR)
```

Tiers can land in parallel within a tier; cross-tier ordering must be respected.

### External Blockers Table (per Lens 4 Finding 4)

5 distinct external blockers explicitly named:

| # | Blocker | Gates | Owner | Status |
|---|---|---|---|---|
| 1 | G-B Layer-2 v1 unblock (5 preflight receipts → 8 DDL ops applied) | U8a-apply + U16-apply (per Q10 paired-gate rule) | Operator + external G-B workstream | **COMPLETE 2026-05-24** — receipts: `preflight-receipts-G-B-Layer-2-v1-Apply-2026-05-24.json` (PASS) + `g-b-layer-2-v1-apply-result-2026-05-24.json` (8/8 ops) |
| 2 | Counsel sign-off PDF | Wave B / deferred-set release (per Q3 HYBRID) | Counsel | Package authored 2026-05-24 (`reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`); pending operator dispatch |
| 3 | P-Probe-A (population query) | U9-apply | Apply-plan author | **COMPLETE 2026-05-24** — `active/verification/probes/p-probe-a-2026-05-24.json` (35 promoted records empirically confirmed) |
| 4 | P-Probe-B (namespace query) | U9-apply | Apply-plan author | **COMPLETE 2026-05-24** — `active/verification/probes/p-probe-b-2026-05-24.json` (35:35:1 ratio, all in caio-engagements) |
| 5 | U14 admin-console action receipt (Builder tier + key rotation) | U8a-apply Pinecone namespace creation | Operator | Tier upgrade complete 2026-05-23; key-rotation procedure authored 2026-05-24 (`reports/u14-pinecone-key-rotation-procedure-2026-05-24.md`); operator execution pending |

### Apply-Plan Contract (per Lens 5)

**Binding contract for the future apply plan that inherits this spec plan**:

1. **Apply-plan slug placeholder**: `APPLY_PLAN_SLUG=<to-be-bound-on-creation>` — the spec plan's Hermes handoff section, U13 closeout, and any external Hermes-engineer reference cite this token until the apply plan slug is generated.

2. **Required apply-unit IDs (verbatim, no aliases)** — partitioned by surface class:

   **(2a) Production-state-mutating apply units (10 total, per preview at lines 728-737)** — these gate operator authorization:
   `U7-apply`, `U8a-apply`, `U8b-apply`, `U9-apply`, `U10-apply`, `U14-apply`, `U15-apply`, `U16-apply`, `U17-apply`, `U18-apply`. These touch BQ DDL, Pinecone, n8n workflows, Slack channels, or CI workflows.

   **(2b) Spec-propagation apply units (4 total)** — these update consumer surfaces but do not mutate substrate state:
   `U5-apply` (R7 runtime invocation against actual privacy-compliance-checker agent), `U6-apply` (Admin Data Handling Guide consumer-doc propagation to operator-facing surfaces), `U11a-apply` (fixture-deployment validation against live sb-preflight-receipts skill), `U11b-apply` (contract-test fixture validation against live CI workflow). These may run in parallel with (2a) and have no G-B dependency.

   **(2c) No apply unit**: `UG-apply` (UG bundle is doc-only governance — ADR-0002 + Charter + SOP Deviation + Tracker — no production-state to apply), `U12-apply` (INDEX.md append is part of U12 PR itself, no separate apply), `U13-apply` (closeout-action MEMORY edit IS the apply work).

   **Total apply-unit dispatch count: 14 apply units** (10 in 2a + 4 in 2b). Apply-plan dispatch table MUST use these exact IDs.

3. **Forbidden re-litigation list**: K2 contract, Builder tier choice, HYBRID counsel-review mode, affirmative-US classification, chunking algorithm + parent_utterance_id semantics, citation-resolver α/β/γ phases, DPP scheduling discipline, terminology (summary_chunk vs verbatim_chunk), Drive TTL = 180 days.

4. **Apply-plan dependency edges (inherited verbatim)**:
   - `U8a-apply → U9-apply` (per Lens 1 CRITICAL — explicit ordering)
   - `U16-apply → U17-apply → U9-apply` (residency_override_* schema → classification → backfill filter)
   - `U10-apply → U9-apply` (resolver-map writes are part of reclaim flow)
   - `U14 admin actions → U8a-apply` (Pinecone namespace creation needs Builder API keys)

5. **Almost-landed decisions**: counsel-state-machine outcomes E (time-bounded) and F (escape hatch) — apply plan executes documented amendment paths if triggered; does NOT reopen state-machine design.

6. **Reversal-path inheritance**: SOP Deviation #11 reversal (under counsel state B). Apply-plan coordinator MUST: pause unfinished apply units, mark started units for compensating cleanup (soft-delete tombstone + Pinecone purge), block further dispatch until counsel state resolves. Apply-plan author writes the reversal runbook as `apply-reversal-runbook.md` referencing this section.

7. **Post-apply MEMORY closeout**: U13 fires post-spec-merge. Apply plan MUST emit its own MEMORY closeout (analogous to U13 for apply units).

### Operator Decision Required Before Apply Plan Spawns

Per Lens 5: APPLY_PLAN_SLUG must be bound when operator authorizes apply-plan creation. Recommend slug `apply-verbatim-substrate-pivot-<random-adj>-<random-noun>` per repo convention (e.g., `apply-verbatim-substrate-pivot-curious-otter`). The slug binding happens at apply-plan authoring time, not now.

### Post-Merge Operator Actions (was U13)

These are NOT repo PR units; operator executes after all 16 PRs land:

- **MEMORY closeout** (was U13): append entries to `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\MEMORY.md` per the spec in the original U13 description.
- **CONTEXT.md ratification**: confirm the CONTEXT.md created during Q1 grill remains canonical; remove any stale entries.
- **Apply plan creation**: operator generates random-word slug + authorizes apply-plan spawn.
- **Counsel package**: operator collates U17 counsel-signoff checklist + UG ADR-0002 + SOP Deviation #11 + Charter §10.2.1 + sends to counsel.
