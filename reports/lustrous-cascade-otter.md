# Apply-Plan #3 — WF-11 Verbatim Ingest Amendment (X1–X7 splice into live WF-11)

**Slug**: `lustrous-cascade-otter` (apply-plan series #3 of 3 for verbatim-substrate-pivot Wave A apply chain)
**Status**: pre-stage v2 (splice-point drift amended; receipts rerun pending)
**Branch**: `feature/wf-11-meet-recording-sync`
**Authorization**: SOP Deviation #11 (verbatim-pivot, 2026-05-24) + ADR-0002 (substrate owns verbatim, Drive ephemeral) + ADR-0007 (counsel State A pure-approve, 2026-05-26)
**Sibling apply-plans**:
  - `brisk-clover-fjord` — apply #1, BQ DDL for `conference_transcripts_quarantine` + `conference_doc_reachability_audit` (v2 committed `a98b567`)
  - `radiant-meadow-bison` — apply #2, BQ DDL for `conference_transcripts` + `pinecone_query_audit` + `dsar_outbox` (shipped 2026-05-27)
  - `velvet-harbor-falcon` — apply #4, U9 backfill workflow build (parallel sibling, in-flight)
**Codex review provenance**: 2026-05-27 Codex local `/co-validate` equivalent against `reports/a3-splice-point-drift-codex-disambiguation-package.md`; selected C2 post-route convergence splice.

---

## §0 — One-line summary

Splice 7 net-new nodes (X1–X7) into the LIVE production workflow `WF-11` (workflow ID `IVkTrwmXcpuGDu6J`) as a parallel branch after route-context convergence, fanning out from `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)` while preserving both existing summary-path connections into `Node 16 - OpenAI Embedding`. This captures verbatim Meet transcripts into `high-bee-492616-f4.single_brain_audit.conference_transcripts` (BQ canonical) + `caio-engagements-transcripts` (Pinecone semantic cache) without altering the existing summary-ingest path. **Highest-blast-radius slice of Wave A** — first apply-unit that mutates a production workflow body. The two previously external blockers have now cleared: apply-plan #2 (`radiant-meadow-bison`) shipped 2026-05-27, and Round 5 `matched_direct` PASS landed in WF-11 exec `71889` on 2026-05-27T20:30Z. A3 remains blocked on a fresh `sb-preflight-receipts` rerun, R3 `validate_node`/`tools_documentation`, synthetic-test workflow fire, and explicit per-apply operator go.

---

## §1 — Scope

### In-scope

- **Node X1**: HTTP Request v4.4 — Drive `files.get(alt=media)` for `verbatim_doc_id` carried forward in the post-route WF-11 item context; DWD JWT scope `drive`. Includes X1 race-condition retry block (30s/60s/120s backoff per U7 §X1) + the `404`-after-3-retries write-pending-ledger-row exit.
- **Node X2**: Code (runOnceForAllItems) — parse Gemini two-zone Doc; extract content between `📖 Transcript` anchor and end-of-doc; absent-zone guard writes `reconciliation_state=skipped_no_verbatim_zone` and exits the verbatim branch cleanly.
- **Node X3**: Code (runOnceForAllItems) — tokenize + chunk verbatim text per U7 §X3 (target ~800 tokens, 100-token overlap, speaker-aligned splits, `parent_utterance_id` + `utterance_chunk_seq` for sub-chunked utterances). Output: array of chunk objects matching the U8a `conference_transcripts` row schema.
- **Node X4**: HTTP Request v4.4 — BQ `jobs.insert` (MERGE keyed on `chunk_id`) against `high-bee-492616-f4.single_brain_audit.conference_transcripts`. K2 enforcement at insert (per U7 §X4): `client_slug` MUST come from post-route `hermes_authorization.client_slug` populated by `Node 13 - Route to Client Folder`; `domain_key`-as-fallback FORBIDDEN; missing authz → quarantine row with `error_class=k2_authz_missing`.
- **Node X5**: HTTP Request v4.4 — OpenAI `/v1/embeddings` (`text-embedding-3-small`, 1536 dim) for each chunk; one retry at 10s backoff; on second failure mark chunks `reconciliation_state=embed_failed`.
- **Node X6**: HTTP Request v4.4 — Pinecone `/vectors/upsert` to namespace `caio-engagements-transcripts` using credential `pinecone-n8n-rw-2` (credential ID `dLsCvbOR6ZiiYtsR`, DataPlaneEditor); record schema per U7 §X6 (id=chunk_id, values=1536 floats, metadata includes `text` + `client_slug` + `content_hash` + `zone='verbatim_transcript'`).
- **Node X7**: Code + HTTP Request v4.4 — reconciliation. BQ COUNT vs Pinecone fetch by chunk_id list; mismatch handler with re-drive logic for missing chunks; sets `reconciliation_state=confirmed` on success; updates `conference_ledger.verbatim_ingest_status=SUCCESS` for the conference.
- **Connection splice**: X1 input wired as two parallel-branch fan-outs: `Node 13a - Mark Processed (matched)` → X1 and `Node 14b - Mark Processed (metadata-only)` → X1. Both existing source connections into `Node 16 - OpenAI Embedding` remain intact; X7 output is terminal (no downstream consumer wiring — the verbatim branch is fire-and-forget vs. the summary path).
- **Synthetic-test workflow fire** (per §3 Step 5): clone WF-11 to a test workflow, apply the X1–X7 patch to the clone, fire against the C5 verbatim-pivot-seed fixture, verify expected BQ row + Pinecone vector before touching production.

### Out-of-scope

- Re-architecting any existing WF-11 nodes (Nodes 1–10, 11–20, 18b, etc.). Touching anything outside the X1–X7 splice point is forbidden — any unexpected diff against the Step 1a last-known-good snapshot HALTS the apply.
- Modifying the summary-path Pinecone upsert (Node 18 → `caio-engagements` namespace). Summary path remains the exclusive owner of that namespace.
- Schedule-trigger modifications (cron frequency stays as today).
- Slack-notify path modifications (Node 18b remains as today).
- WF-11b-Promote / WF-11b-Commands modifications.
- U9 backfill workflow build — covered by parallel sibling `velvet-harbor-falcon`.
- Cron-frequency adjustment for HYBRID load-balancing (deferred per U9 §13).

---

## §2 — Apply prerequisites

Each row below MUST be satisfied at fire-time. Apply does NOT fire if any row is `⛔ BLOCKED`. **Per slice contract**: A3 row in parent apply-plan `apply-plan-verbatim-pivot-wave-a.md` requires R3 + synthetic-test + Round 5 `matched_direct` status; this section expands that contract into ~20 verifiable rows.

| # | Prerequisite | State at draft v1 (2026-05-26 GMT+8 PM) | Source-of-truth |
|---|---|---|---|
| 1 | U7 spec landed | ✅ commit `7fdcf52` (2026-05-24) | [reports/wf11-verbatim-ingest-amendment-spec.md](wf11-verbatim-ingest-amendment-spec.md) |
| 2 | U9 spec landed (informational; sibling apply `velvet-harbor-falcon`) | ✅ commit `28bf627` (substrate-corrected) | [reports/wf-verbatim-backfill-workflow-spec.md](wf-verbatim-backfill-workflow-spec.md) |
| 3 | ADR-0002 ratified | ✅ commit `0c46ece` (2026-05-24) | [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) |
| 4 | SOP Deviation #11 logged | ✅ commit `02bf671` (2026-05-24) | [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11 |
| 5 | Counsel State A archival (dual-surface SOP + ADR) | ✅ SATISFIED — SOP §11 § Counsel response sub-section commit `d640407` + ADR-0007 commit `2a463d4` | [docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md](../docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md) |
| 6 | Parent apply-plan Tier-1 H1 (C6/U11b fixtures) | ✅ SATISFIED | parent apply-plan `apply-plan-verbatim-pivot-wave-a.md` H1 row |
| 7 | Parent apply-plan Tier-1 H2 (counsel ack) | ✅ SATISFIED | parent apply-plan H2 row (flipped at commit `624168d`) |
| 8 | **Apply-plan #2 `radiant-meadow-bison` SHIPPED** (target tables exist) — HARD prerequisite, no override path | ✅ SATISFIED — A2 fired clean 2026-05-27; receipt `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json` | `tables.get` REST probe against `conference_transcripts` returns HTTP 200 in the next A3 receipt rerun |
| 9 | **Pinecone namespace `caio-engagements-transcripts` exists** (or provisioned by `radiant-meadow-bison`) | ⛔ TO VERIFY at fire-prep — flag if uncertain after #8 ships | Pinecone `describe_index_stats` returns namespace with `vectorCount >= 0` |
| 10 | **`/batch` Phase 2 operator OK** — HARD-gated for n8n slices per parent §"Tier 2"; **NO SOP-deviation override allowed for A3** (n8n runtime-coupling) | ⛔ GATE OPEN | parent apply-plan S1 row + Night3 handoff Open Item #2 |
| 11 | **Round 5 `matched_direct` induced-test EXECUTED + G-A criterion 2 SATISFIED** | ✅ SATISFIED — organic Krez NOT_PASS; repeat induced-test PASS in WF-11 exec `71889` at `2026-05-27T20:30:05Z`; Node 13 `routingReason="matched_direct"`, BQ row builder `processing_status="ghl_matched"`; temp registry rollback complete | [reports/round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md) + `active/verification/round5-humanintheloop-induced-test-pass-2026-05-28.json` |
| 12 | `sb-preflight-receipts` skill 9/9 PASS against `verbatim-pivot-seed.json` fixture | ⏳ TO RUN at fire-prep | [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md) |
| 13 | **WF-11 current production state probed** via `n8n_get_workflow IVkTrwmXcpuGDu6J` (last-known-good snapshot captured to `active/verification/wf11-pre-X1X7-snapshot-YYYY-MM-DD.json`) | ⏳ TO RUN at fire-prep | n8n MCP |
| 14 | **WF-11 splice points identified**: `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)` exist with current outbound connections to `Node 16 - OpenAI Embedding`; confirm names + IDs via Step 1a probe. This v2 row supersedes the failed v1 `Node 10 - Calendar Lookup` assertion caught by A3 Receipt #1. | ⏳ TO VERIFY at fire-prep | Last-known-good snapshot from row #13 |
| 15 | **DWD SA-JWT mint succeeds for `drive` scope** (X1 auth) — per CLAUDE.md CAIO DWD granted-scope list, `drive` (full) is granted, `drive.readonly` / `drive.file` / `documents.readonly` are NOT | ⏳ TO RUN at fire-prep via 1-node smoke test | CLAUDE.md ## Single Brain Operations DWD granted-scope list |
| 16 | **SA-JWT mint succeeds for `bigquery` scope** (X4 auth) — uses SA-IAM not DWD; SA `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com` | ⏳ TO RUN at fire-prep | Scaffold body precedent (P2-DDL-Apply) |
| 17 | **OpenAI API credential + rate-limit headroom verified** for `text-embedding-3-small` (X5) | ⏳ TO VERIFY at fire-prep via 1-chunk smoke embed | OpenAI usage console |
| 18 | **Pinecone credential `pinecone-n8n-rw-2` (ID `dLsCvbOR6ZiiYtsR`) live + DataPlaneEditor scope confirmed** for X6 | ⏳ TO VERIFY at fire-prep via `describe_index_stats` smoke | MEMORY `project_u14_pinecone_rotation_complete.md` |
| 19 | **`validate_node` + `tools_documentation` R3 gate** passes for all 7 new nodes (per MEMORY `feedback_validate_node_pre_apply.md`) | ⏳ TO RUN as §3 Step 3 | live MCP schema |
| 20 | **n8n HTTP Request v4.4 JSON-serialization-gotcha verified-against** for X1 + X4 + X5 + X6 (per CLAUDE.md): `specifyBody: "json"` + `jsonBody: "={\"key\":\"value\"}"` (expression-wrapped stringified JSON); NOT shorthand `body: {...}` | ⏳ TO VERIFY in §3 Step 2 patch-payload build | CLAUDE.md ## n8n MCP Gotchas |
| 21 | **Synthetic-test workflow fire PASSES** against C5 verbatim-pivot-seed fixture (per CLAUDE.md `validate_node` runtime-vs-static gap — synthetic-test is the only reliable runtime gate) | ⏳ TO RUN as §3 Step 5 | C5 fixture `active/verification/fixtures/verbatim-pivot-seed.json` |
| 22 | **WF-11 `errorWorkflow` coverage** — Stage 1b (per CLAUDE.md "Health-monitoring ground truth") extends errorWorkflow to WF-11; if not yet landed, X1–X7 errors will not route to Error Receiver `2cAM8nV2jR2krrMN`. Flag as INFORMATIONAL not BLOCKING (verbatim branch has its own ledger-write failure handling per U7) | ⏳ FLAG at fire-prep | CLAUDE.md Path D Stage 1b + WF-11 current config |
| 23 | **R7 P9–P13 privacy rules applied** to `.claude/agents/privacy-compliance-checker.md` per A5 apply (informational — A5 is a sibling slice; X1–X7 only enforces K2 + DSAR cascade requirements at runtime, not R7 advisory rules) | ⏳ INFORMATIONAL | parent apply-plan A5 row |

**Apply does NOT fire until rows 8 + 10 + 11 + 13 + 14 + 15 + 16 + 17 + 18 + 19 + 20 + 21 are all GREEN.** Rows 1–7 are pre-satisfied. Rows 22 + 23 are informational.

**Current blockers after 2026-05-28 Round 5 sync**:
1. Row 12 / Step 1 receipt rerun — prior A3 receipt is stale because it predated A2 ship and Round 5 closure, and it used a stale Pinecone host in the smoke. Re-fire `sb-preflight-receipts` against current v2; expected checks include `conference_transcripts` table existence, canonical Pinecone host `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`, namespace state, and clean RED-on-mutation.
2. Rows 13-21 — normal A3 fire-prep remains: live WF-11 snapshot, splice point existence, DWD/BQ/OpenAI/Pinecone credential smokes, R3 `validate_node`/`tools_documentation`, HTTP v4.4 JSON-body review, synthetic-test workflow fire.
3. Explicit per-apply operator go — still required before mutating live WF-11.

---

## §3 — Apply procedure (sequential; **fail closed**)

### Step 1 — Pre-flight receipts (skill: `sb-preflight-receipts`)

Run the 9-receipt JSON audit against `verbatim-pivot-seed.json` fixture. Emits `active/verification/preflight-receipts-lustrous-cascade-otter-YYYY-MM-DD.json`. Halt if any receipt RED.

Per MEMORY `feedback_live_surface_receipts.md`: review chains catch ZERO of the root causes that live-surface receipts catch. Skill is mandatory not optional. **In particular**, since this slice depends on apply-plan #2 having materialized the target tables, the receipts MUST include row-level probes that the tables exist with the expected schema — not stop at "tables.get returns 200".

### Step 1a — ADR-0006 self-apply: target-existence + last-known-good capture

Three independent probes; ALL three must GREEN before proceeding to Step 2.

1. **BQ target table probe**: `GET https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/datasets/single_brain_audit/tables/conference_transcripts` with SA token. Expected: HTTP 200 + `schema.fields` matches U8a canonical schema (verify field-by-field against [reports/conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) lines 42–85). Disposition:
   - **HTTP 200 + schema matches** → proceed.
   - **HTTP 404** → HALT (apply-plan #2 has not shipped; row #8 still BLOCKED).
   - **HTTP 200 + schema mismatch** → HALT and surface diff to operator (do NOT proceed to modify production WF-11 with a target whose contract is uncertain).
2. **Pinecone namespace probe**: Pinecone `describe_index_stats` for the index hosting `caio-engagements-transcripts`. **Canonical index host (do NOT drift): `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`** — this is the live host per MEMORY `project_u14_pinecone_rotation_complete.md` (U14 rotation, 2026-05-25); WF-11 Node 18 uses `https://single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io/vectors/upsert`. The stale `single-brain-index-dljyq9f` host (used in the 2026-05-27 preflight probe `YovMIAF4c5BSsNdO`) returns 401 and MUST NOT be used for X6. Expected: response includes the namespace with `vectorCount >= 0`. Disposition:
   - **Namespace present** → proceed.
   - **Namespace absent** → HALT (row #9 BLOCKED).
3. **WF-11 last-known-good snapshot**: `n8n_get_workflow IVkTrwmXcpuGDu6J` (full mode). Capture to `active/verification/wf11-pre-X1X7-snapshot-YYYY-MM-DD.json`. Confirm:
   - Workflow `active: true`
   - Node count == current production count (record exact number at fire-prep)
   - `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)` exist and each has the expected outbound connection to `Node 16 - OpenAI Embedding`
   - Both X1 source branches carry `verbatim_doc_id`; matched branch carries `hermes_authorization.client_slug`; unmatched branch may lack `client_slug` and must route to `error_class=k2_authz_missing` quarantine without Pinecone write
   - No nodes already named `X1`, `X2`, `X3`, `X4`, `X5`, `X6`, `X7` (preempts double-apply)

Capture all three probe results into `active/verification/preflight-probes-lustrous-cascade-otter-YYYY-MM-DD.json`.

### Step 2 — Build patch payload LOCALLY (NOT yet applied to live WF-11)

Per ADR-0006 self-apply: every node body is authored against the live snapshot from Step 1a row 3, not against a mental model.

For each of X1–X7:

1. **X1**: HTTP Request v4.4 node. `specifyBody: "json"` + `jsonBody` expression-wrapped (per CLAUDE.md JSON-serialization gotcha; row #20). `authentication: predefinedCredentialType` referencing the SA-JWT helper sub-workflow OR `genericCredentialType: httpHeaderAuth` with bearer pulled from the JWT-mint helper. Retry/backoff/error-output configuration per U7 §X1 (3 retries at 30/60/120s; on final 404, set `continueErrorOutput: true` and route to the pending-ledger-write code node).
2. **X2**: Code node (mode `runOnceForAllItems`). jsCode parses Doc bytes, locates `📖 Transcript` anchor (UTF-8 safe), returns verbatim zone text. Absent-zone guard: if anchor not present, write to `conference_ledger.verbatim_ingest_status` with `reconciliation_state=skipped_no_verbatim_zone` and return `[]` (empty array — downstream nodes skip). **Return-shape note** (per CLAUDE.md `validate_node` runtime-vs-static gap): in `runOnceForAllItems` mode the return is `[{json:{...}}, ...]`. Mode-mismatch is NOT caught by `validate_node`; Step 5 synthetic-test is the gate.
3. **X3**: Code node (mode `runOnceForAllItems`). jsCode tokenizes (use the n8n built-in or a small tiktoken-compatible token-count approximation), chunks at ~800 tokens with 100-token overlap, prefers speaker-boundary splits, populates `parent_utterance_id` (UUID v4) + `utterance_chunk_seq` for sub-chunked utterances. Outputs the chunk array shape matching U8a `conference_transcripts` row schema. Compute `content_hash` per U7 §X4 canonicalization (UTF-8 JSON `{"version":"v1","conference_id":...,"zone":"verbatim_transcript","speaker":...,"chunk_seq":N,"normalized_text":...}` → SHA-256 hex).
4. **X4**: HTTP Request v4.4 node. POST to `https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/jobs` with `jobs.insert` body containing a MERGE statement keyed on `chunk_id`. SA-JWT auth via the bearer-token helper. `specifyBody: "json"` + `jsonBody` (per row #20). K2 enforcement: `client_slug` MUST be sourced from post-route `hermes_authorization.client_slug` populated by `Node 13 - Route to Client Folder`; if missing, route to quarantine-write branch with `error_class=k2_authz_missing`.
5. **X5**: HTTP Request v4.4 node. POST `https://api.openai.com/v1/embeddings` with `model: text-embedding-3-small`, `input: [chunk_texts]`. `specifyBody: "json"` + `jsonBody` (per row #20). One retry at 10s backoff via `retryOnFail: true` + `maxTries: 2` + `waitBetweenTries: 10000`. On second failure, downstream Code-node marks chunks `reconciliation_state=embed_failed` and the verbatim branch exits (X6 skipped).
6. **X6**: HTTP Request v4.4 node. POST to Pinecone `/vectors/upsert` at canonical index host `https://single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io/vectors/upsert` (per Step 1a row 2; NOT the stale `single-brain-index-dljyq9f` host that 401s). Credential `pinecone-n8n-rw-2`. Body: `{"namespace":"caio-engagements-transcripts","vectors":[{"id":chunk_id,"values":[...],"metadata":{text,conference_id,client_slug,chunk_seq,content_hash,speaker,start_ts_ms,end_ts_ms,call_type,zone:"verbatim_transcript"}}]}`. `specifyBody: "json"` + `jsonBody`.
7. **X7**: Code node (mode `runOnceForAllItems`) followed by HTTP Request v4.4 node. Code computes BQ COUNT query; HTTP Request issues `bq.queries` + Pinecone `fetch`; Code does the reconciliation diff + re-drive logic. On success: PATCH `conference_ledger.verbatim_ingest_status=SUCCESS` for the conference.

**Connection splice**: Use `update_partial_workflow` with one atomic operation list:
- `addNode` X1, X2, X3, X4, X5, X6, X7 (7 nodes)
- `addConnection` `Node 13a - Mark Processed (matched)` → X1 (new fan-out; existing `Node 13a` → `Node 16` summary-path connection stays intact)
- `addConnection` `Node 14b - Mark Processed (metadata-only)` → X1 (new fan-out; existing `Node 14b - Mark Processed (metadata-only)` → `Node 16` summary-path connection stays intact)
- `addConnection` X1 → X2, X2 → X3, X3 → X4, X4 → X5, X5 → X6, X6 → X7 (6 connections)
- `addConnection` X1 error-output → pending-ledger-write Code node (per U7 §X1 failure handling)

Per CLAUDE.md "addNode requires connections" gotcha — all node+connection ops MUST be in the single atomic `update_partial_workflow` call. Disconnected nodes will be rejected by n8n validation.

### Step 3 — `validate_node` + `tools_documentation` R3 gate

For each of X1–X7, run:
1. `validate_node` against the constructed node body (verifies parameter shapes, credential references, op-type strings).
2. `tools_documentation` against the n8n-nodes-base type to confirm the version + parameter contract.

Halt if any node returns BLOCKER. Per MEMORY `feedback_validate_node_pre_apply.md`: this gate caught 4 BLOCKERs on Path D Stage 1a (wrong cred name, missing return-array shape, wrong op-type strings, non-existent MCP method) that R1+R2 missed.

**Known gap** (per CLAUDE.md "validate_node runtime-vs-static gap"): `validate_node` accepts mode-dependent runtime contract violations as static-valid. Code-node return shape mode-mismatch is NOT caught here. Step 5 synthetic-test fire is the runtime gate.

### Step 4 — `validateOnly: true` dry-run against a CLONE of WF-11 (NOT live WF-11)

1. Clone WF-11 (`IVkTrwmXcpuGDu6J`) via n8n MCP. Rename clone: `lustrous-cascade-otter-WF-11-clone-YYYY-MM-DD`. Do NOT activate.
2. `n8n_update_partial_workflow` with `validateOnly: true` against the clone, applying the patch payload from Step 2. Confirm `valid: true, operationsToApply: 15` (7 addNode + 8 addConnection — adjust count only if the actual operation list changes during payload construction). Halt if `valid: false`.
3. **Only after dry-run is GREEN**: drop `validateOnly`, fire `update_partial_workflow` for real against the clone. Then `n8n_get_workflow` the clone and diff against the Step 1a row 3 last-known-good snapshot. Expected mutation: 7 new nodes (X1–X7) + new fan-out connections from `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)` + 6 new chain connections + X1 error connection. Flag any other diff and HALT.

### Step 5 — **SYNTHETIC-TEST workflow fire** (the runtime gate; per CLAUDE.md)

This is the load-bearing gate that closes the `validate_node` runtime-vs-static gap.

1. Activate the clone (`lustrous-cascade-otter-WF-11-clone-YYYY-MM-DD`).
2. Construct a synthetic trigger payload from `active/verification/fixtures/verbatim-pivot-seed.json` (the C5 fixture; commit `9000c4b`). Inject the fixture's `conference_id` + `domain_key` + `verbatim_doc_id` shape into the trigger.
3. Manual trigger via n8n UI (preferred) or MCP `n8n_test_workflow`. Wait for execution to complete.
4. **Assertions** (ALL must PASS):
   - X1 produces non-empty Drive bytes (or, if test fixture intentionally fires the 404 path, the X1 error-branch writes the pending-ledger row correctly).
   - X2 extracts non-empty verbatim zone text (or, if fixture exercises the absent-zone path, X2 writes `skipped_no_verbatim_zone` correctly).
   - X3 produces ≥1 chunk with valid `chunk_id` format `{conference_id}_{chunk_seq:04d}` + valid `content_hash` SHA-256 hex.
   - X4 writes ≥1 row to BQ `conference_transcripts` with the fixture's `client_slug` (NOT `domain_key`).
   - X5 returns ≥1 1536-dim embedding vector.
   - X6 returns Pinecone upsert success for ≥1 vector in namespace `caio-engagements-transcripts`.
   - X7 reconciliation `bq_count == pinecone_count` and sets `reconciliation_state=confirmed`.
5. Deactivate the clone after assertion review.
6. **Synthetic-test artifacts cleanup**: BQ row written by X4 in the synthetic-test → DELETE via MERGE-tombstone (set `deleted_at`). Pinecone vector written by X6 → delete-by-id via Pinecone `/vectors/delete`. Record cleanup operations in `active/verification/lustrous-cascade-otter-synthetic-test-result-YYYY-MM-DD.json`.

**HALT** if any assertion fails. The clone stays as the diagnostic artifact for investigation; do NOT proceed to Step 6.

### Step 6 — Apply patch to LIVE WF-11

This is the moment the production workflow body mutates. Wrap in try/finally for safety.

```
try:
  - Confirm the LIVE WF-11 (`IVkTrwmXcpuGDu6J`) state is unchanged vs Step 1a row 3 last-known-good snapshot
    (re-`n8n_get_workflow` and diff; if any drift, HALT — someone else modified WF-11 between Step 1a and now)
  - `n8n_update_partial_workflow` against IVkTrwmXcpuGDu6J with the patch payload from Step 2
    (same operation list that Step 4 used against the clone)
  - Re-`n8n_get_workflow IVkTrwmXcpuGDu6J` and diff against Step 1a row 3 snapshot
  - Expected diff: 7 new nodes + new fan-out connection + 6 chain connections; NO other mutation
  - Flag any unexpected diff and immediately initiate §5 rollback Phase 1
finally:
  - Capture post-apply WF-11 state to active/verification/wf11-post-X1X7-snapshot-YYYY-MM-DD.json
  - Capture apply-result JSON (operator identity, n8n exec timestamps, validate_node results, snapshot diff)
```

### Step 7 — Post-apply organic verification

Fire ONE organic meeting through the now-patched WF-11 and verify:

1. **Verbatim branch produces expected row + vector**:
   - `conference_transcripts` row written with `source_workflow='WF-11-X1-X7'`
   - `client_slug` matches Node 10's `hermes_authorization` lookup (NOT `domain_key`)
   - Pinecone vector exists in `caio-engagements-transcripts` namespace with matching `chunk_id`
   - `conference_ledger.verbatim_ingest_status='SUCCESS'` for the conference
2. **Summary path non-regression**:
   - Existing Pinecone `caio-engagements` namespace upsert (Node 18) still fires correctly
   - Slack-notify Node 18b still posts to `#ops-alerts` with the expected payload
   - BQ `conference_ledger` row written via the existing summary-path columns AND the new verbatim-status column
3. **Error-routing posture**:
   - If errorWorkflow coverage (row #22) lands later via Stage 1b, X1–X7 errors will route correctly; baseline-state: X1–X7 errors are caught by the U7-defined ledger-write paths, not the workflow-level errorWorkflow

Capture results into `active/verification/lustrous-cascade-otter-apply-result-YYYY-MM-DD.json`.

### Step 8 — Working-tree audit + commit sequence

Per ADR-0006-amended sb-closeout Phase 4 + CLAUDE.md "separate commits per file":

Working-tree audit (run `git status --short`):
- `[?]` `active/verification/preflight-receipts-lustrous-cascade-otter-YYYY-MM-DD.json` (Step 1)
- `[?]` `active/verification/preflight-probes-lustrous-cascade-otter-YYYY-MM-DD.json` (Step 1a)
- `[?]` `active/verification/wf11-pre-X1X7-snapshot-YYYY-MM-DD.json` (Step 1a row 3)
- `[?]` `active/verification/lustrous-cascade-otter-synthetic-test-result-YYYY-MM-DD.json` (Step 5)
- `[?]` `active/verification/wf11-post-X1X7-snapshot-YYYY-MM-DD.json` (Step 6)
- `[?]` `active/verification/lustrous-cascade-otter-apply-result-YYYY-MM-DD.json` (Step 7)
- `[?]` `reports/lustrous-cascade-otter.md` (status update: `pre-stage v1` → `shipped`)
- `[?]` `reports/INDEX.md` (status column update for this row)

**Apply-result JSON MUST include**:
- operator identity (e.g., `askai@chiefaiofficer.com`)
- WF-11 workflow ID (`IVkTrwmXcpuGDu6J`)
- Synthetic-test clone workflow ID + execution ID
- Live WF-11 patch execution ID (the n8n internal version increment)
- SA email for X1 (`drive` scope) + SA email for X4 (`bigquery` scope) + OpenAI API key fingerprint + Pinecone credential ID
- UTC start + end timestamps
- git HEAD at fire time

Per-file commit sequence (one commit per file per CLAUDE.md rule).

---

## §4 — Acceptance criteria (verifiable at exit)

This apply-plan is COMPLETE when ALL of the following are TRUE:

1. `n8n_get_workflow IVkTrwmXcpuGDu6J` returns 7 new nodes named X1–X7 spliced after route-context convergence, with fan-outs from `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)`, plus the expected X1→X7 chain connections.
2. The post-apply snapshot diff against Step 1a row 3 baseline shows ONLY the X1–X7 splice (no other node body mutation, no other connection mutation, no schedule-trigger change).
3. Step 5 synthetic-test fire produced GREEN assertions on all 7 verification items, and synthetic-test artifacts were cleaned up (BQ tombstone + Pinecone delete-by-id).
4. Step 7 organic-fire verification confirms matched-route verbatim branch produces expected BQ row + Pinecone vector with K2-correct `client_slug` (sourced from post-route `hermes_authorization`, NOT `domain_key`) and confirms any unmatched-route missing-authz case quarantines without Pinecone write.
5. Step 7 organic-fire verification confirms summary path is non-regressed (Node 18 + Node 18b still fire as before).
6. `active/verification/preflight-receipts-lustrous-cascade-otter-*.json` exists and shows 9/9 PASS.
7. `active/verification/preflight-probes-lustrous-cascade-otter-*.json` exists with all three Step 1a probes GREEN.
8. `active/verification/lustrous-cascade-otter-synthetic-test-result-*.json` exists with synthetic-test GREEN.
9. `active/verification/lustrous-cascade-otter-apply-result-*.json` exists with Step 6 + Step 7 audit-actor evidence.
10. `reports/INDEX.md` row for this slug updated from `pre-stage` to `shipped`.
11. `reports/lustrous-cascade-otter.md` header `Status:` updated from `pre-stage v1` to `shipped`.
12. WF-11 remains `active: true` after apply (no accidental deactivation).
13. Synthetic-test clone workflow remains DEACTIVATED post-apply (do not leave the clone active).

---

## §5 — Rollback procedure

Live n8n workflow rollback is **substantially more delicate than BQ DROP TABLE** (apply-plan #1's rollback). The mutation surface is a production workflow body; the rollback substrate is the Step 1a row 3 last-known-good snapshot.

**Rollback is allowed at any time post-apply** if either of these conditions holds:
- Step 7 organic-fire verification FAILS (acceptance criterion #4 or #5 RED).
- An unexpected diff emerges between Step 6 post-apply snapshot and the expected splice-only diff.
- A subsequent organic fire produces operator-visible regression (Slack/Drive/BQ anomaly).

### Phase 1 — Soft-disable X1–X7 (atomic single patch)

Set `disabled: true` on each of X1–X7 via a single atomic `update_partial_workflow` call. WF-11 continues to fire the summary path; the verbatim branch is short-circuited. This is the **fastest possible rollback** — operator-visible state stops accreting verbatim rows immediately.

### Phase 2 — Drain in-flight WF-11 executions

Per SOP §11 Reversal-path Phase 2: monitor `n8n_executions` for WF-11 until any in-flight execution that touched X1–X7 has completed. Quiescence-before-mutation: do not proceed to Phase 3 until the in-flight queue is empty.

### Phase 3 — Remove X1–X7 nodes

Via atomic `update_partial_workflow`: `removeNode` X1, X2, X3, X4, X5, X6, X7 + `removeConnection` for both source fan-out connections (`Node 13a - Mark Processed (matched)` → X1 and `Node 14b - Mark Processed (metadata-only)` → X1) + the 6 chain connections + the X1 error-branch connection. Verify post-remove that WF-11 state matches the Step 1a row 3 last-known-good snapshot byte-for-byte (modulo n8n's internal version increment).

### Phase 4 — Tombstone post-apply data writes

Per SOP §11 Phase 3 step 7 reference: any `conference_transcripts` rows or `caio-engagements-transcripts` Pinecone vectors written by X1–X7 between Step 6 apply and rollback decision must be tombstoned (NOT hard-deleted — content-hash legal-hold per ADR-0002 retention reasoning).

```sql
UPDATE `high-bee-492616-f4.single_brain_audit.conference_transcripts`
SET deleted_at = CURRENT_TIMESTAMP()
WHERE source_workflow = 'WF-11-X1-X7'
  AND ingested_at >= '<Step 6 apply timestamp>'
  AND ingested_at <= '<rollback timestamp>';
```

Pinecone DSAR cascade per U7 §X4 DSAR-cascade rule: delete-by-metadata on `content_hash` for the same rows. Note: this is the *only* place in this apply-plan where post-apply data deletion is in-scope; the X7 reconciliation path does NOT delete on mismatch.

**Expected operator time**: Phase 1 ~2 min (single atomic patch); Phase 2 ~5–30 min depending on in-flight queue; Phase 3 ~5 min; Phase 4 ~10 min. **Total**: ~25–60 min including verification.

**Why this is more delicate than apply-plan #1's rollback**: WF-11 is the production canonical Meet→BQ ingest pipeline. Any rollback step that fails atomicity (e.g., partial node removal) leaves WF-11 in a broken state that affects EVERY meeting from rollback-time forward. The Phase 1 soft-disable pattern exists precisely to give operators a fast revert without touching the chain-connection topology.

---

## §6 — Blast radius assessment

**HIGHEST blast radius among Wave A slices.** Strict superset of apply-plans #1 and #2 (BQ DDL only) and parallel sibling `velvet-harbor-falcon` (net-new workflow, no live-WF-11 mutation).

| Surface | Affected? | Detail |
|---|---|---|
| WF-11 production workflow body | ✅ **YES — primary surface** | 7 new nodes spliced into the canonical Meet→BQ ingest pipeline; every subsequent fire of WF-11 runs the new verbatim branch |
| n8n control plane | ✅ Yes | WF-11 version increments; node count grows by 7; new connection edges in the graph |
| BQ runtime behavior — `conference_transcripts` | ✅ **YES** | Every meeting ingest from Step 6 forward writes ≥1 verbatim row (modulo absent-zone / X1-404 skip paths) |
| BQ runtime behavior — `conference_ledger` | ✅ Yes | `verbatim_ingest_status` column is now written per-conference; new enum values (`pending` / `confirmed` / `skipped_no_verbatim_zone` / `skipped_no_transcript` / `embed_failed`) start populating |
| Pinecone namespace `caio-engagements-transcripts` | ✅ **YES** | Every meeting ingest from Step 6 forward writes ≥1 vector |
| Pinecone namespace `caio-engagements` (summary path) | ❌ No | Summary path untouched; non-regression verified in Step 7 |
| Drive ACLs | ❌ No | X1 reads only (Drive `files.get`); no Drive writes, no ACL mutations |
| Slack channels | ❌ No | Slack-notify path (Node 18b) untouched |
| OpenAI usage / cost | ⚠ Yes | Per-meeting embedding spend grows (≈ `chunks × embedding-cost`); typical meeting produces 5–50 chunks → ≈ $0.0001–$0.001 per meeting; volume-projected ≤ $1/day at current traffic |
| Pinecone storage / cost | ⚠ Yes | Per-meeting ≈ 5–50 vectors × 1536-dim float ≈ negligible; long-tail growth pattern |
| BQ storage / cost | ⚠ Yes | Per-meeting ≈ 5–50 KB text + metadata; volume-projected ≤ $1/month for ~6 months until lens-lift Wave 3 |
| Counsel posture | ✅ Yes (State A applies) | Counsel State A approval (ADR-0007) authorizes indefinite-capable retention; runtime mechanism = per-row tombstone + content-hash legal hold |
| Operator-visible state | ✅ **YES** | Every Meet ingest from apply forward writes a verbatim row + Pinecone vector; visible to any downstream consumer that queries `conference_transcripts` or the Pinecone namespace |
| Reversal cost | ⚠ Moderate | §5 Phase 1 soft-disable ~2 min; full rollback ~25–60 min |

**Conclusion**: this is the apply that operator-visible state starts accreting verbatim rows. The Step 5 synthetic-test gate + Step 7 organic-fire non-regression are the load-bearing safety nets.

---

## §7 — Known issues + risks

### KI-1: `/batch` Phase 2 HARD-gating (no SOP-deviation override)

Per parent apply-plan `apply-plan-verbatim-pivot-wave-a.md` §Tier 2: BQ-DDL slices (apply-plans #1, #2) may override S1 with an SOP-deviation row; **n8n slices (A3 + A4) MAY NOT**. The runtime-coupling between WF-11 firing and `/batch` Phase 2 is real (Slack-notify Node 18b is part of the batch-review surface). Operator must provide written `/batch` Phase 2 OK before this apply fires.

### KI-2: Round 5 `matched_direct` induced-test BLOCKER — CLOSED 2026-05-28

Row #11 in §2 is no longer a blocker. The induced-test spec (`reports/round5-matched-direct-induced-test.md`) is COMPLETE: organic Krez candidate did NOT pass, then the repeat humanintheloop induced test passed in WF-11 exec `71889` with `routingReason="matched_direct"` and BQ `processing_status="ghl_matched"`. The temporary registry row was removed by guarded rollback (`active/verification/round5-humanintheloop-cleanup-2026-05-28.json`).

**Why this used to block A3**: parent apply-plan A3 row explicitly lists Round 5 status as a Tier-3 per-unit gate. The reasoning: WF-11 Node 13's `matched_direct` routing branch is a precondition for the X1–X7 splice firing usefully — if Node 13 misroutes the call, X1 won't even attempt the Drive `verbatim_doc_id` lookup against the right context. That risk is now empirically retired for a teams@-organized registered-domain meeting.

**Residual cleanup**: Drive test folder `16Uac_fGZjnEu6GvdEhYwWusDmBy5z-CG` and copied file `1OSMgeb6FNZDU6GEyGoBXFoJnqQbZNQL3` should be trashed if still visible; this is cleanup hygiene, not an A3 blocker.

### KI-3: X1 race condition — Drive file visibility 30–120s propagation delay

Per U7 §X1: Drive file visibility after Meet ends has a documented 30–120s propagation delay. X1 retries at 30s/60s/120s; after 3 failures writes `reconciliation_state=pending` to ledger and exits cleanly. U9 backfill workflow (sibling slice A4) picks up `pending` rows on its reclaim sub-mode.

**Risk**: if a meeting consistently times out X1 (e.g., very large recording with delayed transcript generation), the corpus accretes `pending` rows that depend on A4 having shipped. **Mitigation**: A4 (`velvet-harbor-falcon`) is parallel-sibling to A3; recommend A3 and A4 ship within the same operator-day to minimize `pending` row accretion before reclaim is available.

### KI-4: X2 absent-zone guard

Per U7 §X2: if `📖 Transcript` anchor is not present in the Doc, X2 writes `skipped_no_verbatim_zone` and exits cleanly. This is *expected behavior* for meetings where Workspace generated only the Notes section without a raw transcript. **Risk**: silent corpus-incompleteness if a meaningful fraction of meetings lack the transcript anchor. **Mitigation**: post-apply, monitor the rate of `skipped_no_verbatim_zone` rows in `conference_ledger.verbatim_ingest_status` during the first 7 days; if >10% of meetings skip, surface for operator review.

### KI-5: n8n HTTP Request v4.4 JSON serialization gotcha

Per CLAUDE.md ## n8n MCP Gotchas: `body: {...}` shorthand with `contentType: "json"` does NOT send JSON — it form-encodes. X1 (Drive), X4 (BQ), X5 (OpenAI), X6 (Pinecone) ALL use HTTP Request v4.4 and MUST use `specifyBody: "json"` + `jsonBody: "={\"key\":\"value\"}"`. Caught at Step 2 patch-build time (row #20); empirically the highest-frequency apply-time gotcha for n8n.

### KI-6: `validate_node` runtime-vs-static gap

Per CLAUDE.md: `validate_node` accepts mode-dependent runtime contract violations as static-valid. Code-node return shape mode-mismatch is NOT caught. Step 5 synthetic-test is the only reliable runtime gate. **Without Step 5 PASSING, do NOT proceed to Step 6.**

### KI-7: Summary-path non-regression discipline

X1–X7 must NOT alter existing summary-path nodes (Nodes 11–20, 18, 18b, etc.). The Step 1a row 3 snapshot is the contract; the Step 6 post-apply diff is the verification. Any unexpected diff HALTS the apply.

**Risk**: a poorly-constructed `update_partial_workflow` payload could accidentally modify an existing node (e.g., if the operation list includes an `updateNode` that drift'd into the payload during Step 2). Mitigation: the Step 2 patch payload is `addNode` + `addConnection` only — NO `updateNode` operations.

### KI-8: Subworkflow return-value mode-dependency

Per CLAUDE.md: "Subworkflow return value = last terminal node's output". X7 is the terminal node of the verbatim branch; its output is what any downstream caller of WF-11 (if any) would see. **Verify**: WF-11 is NOT called as a subworkflow by any other workflow (it's a schedule-triggered top-level workflow); confirm via `n8n_list_workflows` + body grep for `executeWorkflow` references to `IVkTrwmXcpuGDu6J`. If a caller exists, the X7 terminal-output change is a contract change and requires its own apply-plan.

### KI-9: errorWorkflow coverage extension (Stage 1b dependency)

Per CLAUDE.md "Health-monitoring ground truth": WF-11 currently lacks errorWorkflow coverage. Stage 1b had been gated on Round 5 landing ≥1 `matched_direct` empirical fire; that gate is now satisfied by exec `71889`, so Stage 1b is eligible for a follow-up workstream. Until it lands, after A3 ships, X1–X7 uncaught errors will NOT route to Error Receiver `2cAM8nV2jR2krrMN`; they will be visible only via `n8n_executions` inspection. **Mitigation**: U7-defined per-node ledger-write error paths are the operator-visible failure surface; Stage 1b is a defense-in-depth follow-up.

### KI-10: Counsel State A applies bundle-wide

Per ADR-0007: State A is a pure-approve with no per-item conditions. R7 P9–P13 compensating controls (consent-map, DSAR cascade, retention parity, analyzer-read audit log) must be runtime-enforced — but A5 (the `.claude/agents/privacy-compliance-checker.md` update applying P9–P13) is a sibling slice and may not yet have shipped at A3 fire-time. **Disposition**: A3's K2 enforcement at X4/X6 + DSAR cascade documented in U7 §X4 are runtime-sufficient; R7 P9–P13 is an *advisory* rule layer that doesn't block A3 fire.

### KI-11: OpenAI rate-limit headroom for X5

Per U9 spec §5 (sibling): OpenAI rate-limit posture is shared between forward-ingest (X5 in this slice) and reclaim-backfill (U9 in sibling slice A4). If A3 and A4 both fire in the same operator-day, simultaneous embedding traffic could exceed account rate limits. **Mitigation**: A3's traffic is single-meeting-per-WF-11-fire (every 30 min); A4's reclaim is operator-paced. Surface rate-limit headroom probe at fire-prep (row #17) before approving same-day apply.

### KI-12: Splice-point fragility — v1 drift realized, v2 amended

The v1 X1–X7 splice point named `Node 10 - Calendar Lookup`, which does not exist in live WF-11. A3 Receipt #1 caught this as `FAIL_SPLICE_POINT_DRIFT`. v2 amends the splice to route-context convergence (`Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)`) because K2 authz context is unavailable at raw Node 10/10a. **Mitigation**: Step 1a row 3 captures the exact current names, outbound edges, and required item fields for both source branches; Step 2 builds the addConnection payload against that live snapshot, not a mental-model name.

---

## §8 — Adversarial-review queue (claudex loop)

Round 1 — PENDING. Author will fire `mcp__validate-plans-and-brainstorm-ideas__codex` against this plan with the focused prompt: *"Review apply-plan #3 (lustrous-cascade-otter) for the X1–X7 splice into live WF-11. Highest-blast-radius slice of Wave A. Focus on: (1) n8n atomic patch correctness, (2) synthetic-test as runtime gate, (3) rollback delicacy, (4) Round 5 induced-test blocker prominence."*

**Pre-claudex-loop checklist** (per ADR-0006 §Decision component 1):
- ✅ U7 spec exists (commit `7fdcf52`)
- ✅ Parent apply-plan exists (commit `7090047`)
- ✅ Sibling apply-plan #1 v2 exists (commit `a98b567`)
- ✅ Sibling apply-plan #2 (`radiant-meadow-bison`) — shipped 2026-05-27
- ⏳ Sibling apply-plan #4 (`velvet-harbor-falcon`) — in-flight parallel
- ✅ C5 fixture exists (commit `9000c4b`)
- ✅ Counsel State A archived (commits `d640407` + `2a463d4`)
- ✅ ADR-0002 + ADR-0006 + ADR-0007 substrate-grounded

**Round 1 candidate questions** (8 of 12):
1. Does the Step 2 atomic `update_partial_workflow` patch correctly preserve both existing outbound connections (`Node 13a - Mark Processed (matched)` → `Node 16`, `Node 14b - Mark Processed (metadata-only)` → `Node 16`) while ADDING fan-outs to X1, or is there a risk the addConnection silently replaces one of the existing summary-path connections?
2. Is the Step 5 synthetic-test workflow fire pattern truly equivalent to a live WF-11 fire? Specifically: does the C5 fixture exercise both the `📝 Notes`+`📖 Transcript` happy path AND the absent-zone guard AND the X1-404 retry path?
3. What's the failure mode if X4 BQ MERGE succeeds but X5 OpenAI embedding fails? Does X7 reconciliation correctly identify and re-drive ONLY the X5/X6 step, or does it re-fire X4 redundantly?
4. The K2 enforcement at X4 + X6 sources `client_slug` from post-route `hermes_authorization.client_slug`. If the matched branch lacks that field, or if the unmatched `Node 14b - Mark Processed (metadata-only)` branch reaches X4 without authz context, does X4 correctly quarantine vs silently writing a NULL `client_slug`?
5. §5 Phase 1 soft-disable sets `disabled: true` on X1–X7. Does n8n's `disabled` flag at the node level cleanly short-circuit the parallel branch, or does it cause WF-11 to error on the disabled node visit?
6. Is the §5 Phase 4 BQ tombstone UPDATE correctly scoped via `source_workflow = 'WF-11-X1-X7'`? Could other X1–X7-shaped writes (e.g., from the synthetic-test clone) accidentally fall under the same predicate?
7. Step 7 organic-fire verification depends on an actual meeting being ingested post-apply. What's the operator-time SLO between Step 6 and Step 7 GREEN? Is a 30-min schedule-trigger window acceptable, or should we manually trigger WF-11 to accelerate?
8. The errorWorkflow coverage gap (KI-9) means X1–X7 uncaught errors aren't routed to Error Receiver. If a meeting fires and X1 throws an uncaught exception (not the documented 404 retry path), does the entire WF-11 execution fail (including summary path), or does the parallel-branch nature isolate the failure?

Additional Round 1 questions to be enumerated by Codex.

---

## §9 — Codex findings disposition (populated post-Round-1)

Thread: TBD post-Round-1.

| # | Severity | Topic | Disposition | Where applied in v2 |
|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD |

Placeholder. Filled at v2 revision.

---

## §10 — Cross-references

- **U7 spec (this apply-plan's primary substrate source)**: [reports/wf11-verbatim-ingest-amendment-spec.md](wf11-verbatim-ingest-amendment-spec.md) (commit `7fdcf52`)
- **U9 spec (sibling slice A4)**: [reports/wf-verbatim-backfill-workflow-spec.md](wf-verbatim-backfill-workflow-spec.md) (commit `28bf627`)
- **Parent apply-plan**: [reports/apply-plan-verbatim-pivot-wave-a.md](apply-plan-verbatim-pivot-wave-a.md)
- **Sibling apply-plan #1 (BQ DDL apply #1)**: [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) (v2 at commit `a98b567`)
- **Sibling apply-plan #2 (BQ DDL apply #2 — `radiant-meadow-bison`)**: shipped 2026-05-27; receipt `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json`
- **Sibling apply-plan #4 (U9 backfill workflow build — `velvet-harbor-falcon`)**: in-flight parallel; reference path `reports/velvet-harbor-falcon.md` (TBD slug confirmation)
- **Canonical BQ schema for X4 target**: [reports/conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) lines 37–86 (`conference_transcripts` DDL)
- **Round 5 induced-test spec (KI-2 blocker)**: [reports/round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md)
- **SOP Deviation #11**: [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11
- **ADR-0002 (substrate owns verbatim)**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md)
- **ADR-0006 (registry-vs-target discipline)**: [docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md](../docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md) — self-applied across §2 row-state probing + §3 Step 1a target-existence probes
- **ADR-0007 (counsel State A approval)**: [docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md](../docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md)
- **Privacy-compliance agent (A5 sibling — R7 P9–P13)**: [.claude/agents/privacy-compliance-checker.md](../.claude/agents/privacy-compliance-checker.md)
- **C5 verification fixture**: `active/verification/fixtures/verbatim-pivot-seed.json` (commit `9000c4b`)
- **CLAUDE.md (project instructions — n8n gotchas + validate_node gap + DWD scope list + health-monitoring ground truth)**: [CLAUDE.md](../CLAUDE.md) ## Single Brain Operations + ## n8n MCP Gotchas
- **`sb-preflight-receipts` skill**: [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md)
- **`validate_node` pre-apply discipline**: MEMORY `feedback_validate_node_pre_apply.md`
- **Live-surface receipts discipline**: MEMORY `feedback_live_surface_receipts.md`
- **n8n HTTP Request v4.4 JSON-serialization gotcha**: CLAUDE.md ## n8n MCP Gotchas
- **Direct MCP scoped review pattern**: MEMORY `feedback_claudex_review_scope_v1.md`
- **WF-11 production workflow ID**: `IVkTrwmXcpuGDu6J` (verified via `n8n_get_workflow` 2026-05-15 EOW)
- **Pinecone credential**: `pinecone-n8n-rw-2` (credential ID `dLsCvbOR6ZiiYtsR`, DataPlaneEditor) per MEMORY `project_u14_pinecone_rotation_complete.md`

---

## Provenance

- Author: Claude Opus 4.7 sub-agent dispatch, parallel with siblings `radiant-meadow-bison` (apply-plan #2) and `velvet-harbor-falcon` (apply-plan #4)
- Operator: askai@chiefaiofficer.com (joshdelos@chiefaiofficer.com)
- Authoring date: 2026-05-26 PM GMT+8 (interactive sub-agent, NOT `/sb-autonomous-loop` — per Tracker #24 "stop spawning loops tonight" preserved guidance + parent apply-plan authoring discipline)
- v1 drafted: 2026-05-26 ~15:45 GMT+8
- Branch: `feature/wf-11-meet-recording-sync`
- Pre-build Gate evaluation: this apply-plan does NOT propose a new primitive (apply-plans are work-orders; the underlying primitives X1–X7 are governed by U7 spec which passed the Pre-build Gate at spec-authoring time); thus Pre-build Gate Q1/Q2/Q3 inherit-from-parent (per CLAUDE.md ## Vocabulary "Pre-build Gate vs other disciplines" orthogonality + parent apply-plan §Pre-build Gate row)
- ADR-0006 self-application: every "Apply prerequisites" row + every "Cross-references" link + every n8n / BQ / Pinecone identifier in this v1 was authored against the live substrate (Step 1a target-existence probes deferred to fire-prep; cross-references audited at authoring-time)
- Highest-blast-radius slice declaration: this plan is the canonical authority for "what happens when X1–X7 splice into WF-11" for Wave A; sibling apply-plans #2 and #4 inherit governance from this plan's §6 (blast radius) and §7 (known issues), not vice versa
