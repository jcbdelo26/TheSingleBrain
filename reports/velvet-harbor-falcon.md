# Apply-Plan #3 — Build NEW workflow: `WF-Verbatim-Backfill`

**Slug**: `velvet-harbor-falcon` (apply-plan series #3 of 3 for verbatim-substrate-pivot Wave A apply)
**Status**: pre-stage v1 (authored 2026-05-26 ~15:43 GMT+8 in parallel with sibling apply-plans #2 [`radiant-meadow-bison`] and #3 WF-11 splice [`lustrous-cascade-otter`])
**Branch**: `feature/wf-11-meet-recording-sync`
**Authorization**: SOP Deviation #11 (verbatim-pivot, 2026-05-24) + ADR-0002 (substrate owns verbatim, Drive ephemeral) + ADR-0007 (counsel sign-off State A)
**Parent apply-plan**: [reports/apply-plan-verbatim-pivot-wave-a.md](apply-plan-verbatim-pivot-wave-a.md) (Wave A apply governance; this plan is slice **A4**)
**Sibling apply-plans (same Wave A parent)**:
- Apply-plan #1 — [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) — BQ DDL (`conference_transcripts_quarantine` + `conference_doc_reachability_audit`) [shipped v2; awaits S1 + Round 5]
- Apply-plan #2 — [reports/radiant-meadow-bison.md](radiant-meadow-bison.md) — BQ DDL (`conference_transcripts` + audit tables per U8a) [parallel author]
- Apply-plan #3 — [reports/lustrous-cascade-otter.md](lustrous-cascade-otter.md) — WF-11 X1-X7 splice (this plan's HARD upstream)
**Codex review provenance**: TBD (Round 1 deferred to post-author; sibling brisk-clover-fjord precedent: 18/18 accept-rate at thread `019e5fb3-7dc9-7d43-8153-749dd5ded7b1`)

---

## §0 — One-line summary

Build a **net-new n8n workflow** (`wf-verbatim-backfill-YYYY-MM-DD`) by cloning the SA-JWT scaffold `9HBb8qpLat1hdVnL` (same scaffold brisk-clover-fjord uses) and patching in: (a) the X1-X7 substrate-ingest node pattern that apply-plan #3 (`lustrous-cascade-otter`) production-validates against WF-11 forward-ingest; (b) a 3-mode dispatcher (`single` / `batch` / `reclaim_historical`) keyed off webhook query param; (c) the S1-S5 reclaim sub-mode logic; (d) a HYBRID-load-balancing priority node; (e) cron + webhook triggers. **LARGEST scope of the 3 Wave A apply-plans** at the n8n-artifact layer (entire workflow is net-new) and at the chained-dependency layer (HARD dependency on A1 + A2 + A3 having all applied first). U9 spec is the authoritative source; this plan does NOT re-decide spec semantics, only the apply-sequence + receipts + rollback for the build.

---

## §1 — Scope

### In-scope

- **Workflow build**: clone `9HBb8qpLat1hdVnL`, rename to `wf-verbatim-backfill-YYYY-MM-DD`, do NOT activate until §3 Step 8.
- **Substrate-ingest nodes (X1-X7)**: cloned from the patterns that apply-plan #3 lands on WF-11. Authoritative shape source: [reports/wf11-verbatim-ingest-amendment-spec.md](wf11-verbatim-ingest-amendment-spec.md) (commit `7fdcf52`). The backfill workflow's X1-X7 nodes are functionally identical at the chunking + embedding + upsert layer, with three behavioral deltas per [reports/wf-verbatim-backfill-workflow-spec.md §8 S3](wf-verbatim-backfill-workflow-spec.md): (a) SKIPS Node-14-style promotion re-fire (`processing_status` stays `promoted`); (b) writes verbatim chunks ONLY to `caio-engagements-transcripts` namespace; (c) populates `conference_transcripts.source_workflow='WF-Verbatim-Reclaim-Historical-<batch_id>'`.
- **Mode dispatch node** (webhook query param routing): branches on `?mode=single` / `?mode=batch` / `?mode=reclaim_historical` per U9 §2.
- **S1-S5 reclaim sub-mode logic**: fires only under `reclaim_historical`. Per U9 §8:
  - S1: inventory promoted-without-verbatim via BQ JOIN of `conference_ledger` LEFT JOIN `conference_transcripts`
  - S2: Drive reachability dual-probe (impersonate `teams@chiefaiofficer.com` first; if S3/S4 ambiguous, re-probe as super-admin `joshdelos@chiefaiofficer.com`); writes to `conference_doc_reachability_audit`
  - S3: reclaim ingest via X1-X7 with the three behavioral deltas above
  - S4: Hermes citation resolver-map population (U10 dependency — see KI-5)
  - S5: reconciliation receipts written to `active/verification/reclaim-receipts/<conference_id>-<reclaim_date>.json`
- **HYBRID priority node**: implements the 5-factor priority score per U9 §3 + the P0-PREEMPT cron-frequency-increase semantics per U9 §6 + §7 (TRAP-1 + TRAP-2).
- **Cron trigger node** (default cadence: hourly per U9 §7; switches to 15-min under P0-PREEMPT).
- **Webhook trigger node** (manual fire for `?mode=single` + `?mode=reclaim_historical`).
- **Quarantine substrate writes**: `conference_transcripts_quarantine` rows when X4-style insert/upsert paths fail; escalation gates per U9 §4.
- **Telemetry**: log P0-PREEMPT firings to `pinecone_query_audit` with `event_type=p0_preempt_fire` per U9 §6.
- **Pre-apply receipts**: `sb-preflight-receipts` skill fires against `verbatim-pivot-seed.json` fixture; 9/9 must PASS.
- **Post-apply receipts**: 3 synthetic-test fires (one per mode) + 1 real-fire fire against a single already-promoted conference_id (per §3 Step 9).

### Out-of-scope (deferred)

- ANY modification to WF-11 itself (apply-plan #3 — `lustrous-cascade-otter` — handles all WF-11 mutation; this plan only clones the pattern)
- ANY BQ schema mutation (apply-plans #1 + #2 — `brisk-clover-fjord` + `radiant-meadow-bison` — handle DDLs)
- ANY Pinecone schema or namespace mutation (namespace `caio-engagements-transcripts` is assumed already existing per U8a apply 2026-05-24)
- U10 Hermes citation-resolver (separate workstream; informational dependency for S4 — see KI-5)
- DPP discipline ADR authoring (U9 §Provenance flag carry-forward — see KI-15)
- Pinecone tier upgrade per U14 (informational; LU2 empirical uncertainty per U9 §10)
- OpenAI tier-probe per LU1 (handled at Step 1 fire-prep; not workflow-build scope)
- Drive API quota baseline per LU3 (probe-only at Step 1 fire-prep)

---

## §2 — Apply prerequisites (longest in Wave A — ~24 rows; chained on A1+A2+A3)

Each row MUST be satisfied at fire-time. Apply does NOT fire if any HARD row is `⛔ BLOCKED`.

| # | Prerequisite | State at draft v1 (2026-05-26 15:43 GMT+8) | Source-of-truth |
|---|---|---|---|
| 1 | U9 spec landed (substrate-corrected) | ✅ commit `28bf627` | [reports/wf-verbatim-backfill-workflow-spec.md](wf-verbatim-backfill-workflow-spec.md) |
| 2 | U7 spec landed (informational — source of X1-X7 pattern this clone reproduces) | ✅ commit `7fdcf52` | [reports/wf11-verbatim-ingest-amendment-spec.md](wf11-verbatim-ingest-amendment-spec.md) |
| 3 | C5 fixture exists (`verbatim-pivot-seed.json`) | ✅ commit `9000c4b` (2026-05-24) | `active/verification/fixtures/verbatim-pivot-seed.json` |
| 4 | ADR-0002 ratified (verbatim-pivot authority) | ✅ commit `0c46ece` (2026-05-24) | [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) |
| 5 | SOP Deviation #11 logged | ✅ commit `02bf671` (2026-05-24) | [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11 |
| 6 | Counsel deferred-release sign-off (State A pure approve) | ✅ SATISFIED 2026-05-26 — dual-surface archival at SOP Deviations §11 + ADR-0007 | [docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md](../docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md) |
| 7 | Parent apply-plan Tier-1 H1 (C6/U11b spec landed) | ✅ SATISFIED at parent commit `15397b7` | [reports/apply-plan-verbatim-pivot-wave-a.md](apply-plan-verbatim-pivot-wave-a.md) §"Tier 1" |
| 8 | Parent apply-plan Tier-1 H2 (counsel ack) | ✅ SATISFIED (mirrors row 6) | parent §"Tier 1" |
| 9 | Parent apply-plan Tier-2 S1 (`/batch` Phase 2 OK) | ⛔ GATE OPEN — **HARD-gated for A4** (no override for n8n slices per parent §"Why soft") | parent §"Tier 2" |
| 10 | Round 5 `matched_direct` induced-test executed + G-A criterion 2 SATISFIED | ⛔ BLOCKED — spec is DRAFT pending R1+R3 review + Josh authorization | [reports/round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md) |
| 11 | **HARD: Apply-plan #1 (`brisk-clover-fjord`) applied** — `conference_transcripts_quarantine` + `conference_doc_reachability_audit` tables exist | ⛔ BLOCKED — sibling plan is `pre-stage v2`; not yet fired (awaits S1 + Round 5) | [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) §4 acceptance criteria |
| 12 | **HARD: Apply-plan #2 (`radiant-meadow-bison`) applied** — `conference_transcripts` table exists | ⛔ BLOCKED — sibling plan parallel-authored this session; not yet fired | [reports/radiant-meadow-bison.md](radiant-meadow-bison.md) |
| 13 | **HARD: Apply-plan #3 (`lustrous-cascade-otter`) applied** — WF-11 X1-X7 production-validated | ⛔ BLOCKED — sibling plan parallel-authored this session; not yet fired. A4 clones the X1-X7 patterns this plan establishes. | [reports/lustrous-cascade-otter.md](lustrous-cascade-otter.md) |
| 14 | Tracker row #18 review (Drive ingest deferred, next-review 2026-05-26) | ⏳ TUESDAY AM — operator-action gated | [docs/SingleBrain_DecisionActionTracker.md](../docs/SingleBrain_DecisionActionTracker.md) row #18 |
| 15 | `sb-preflight-receipts` skill fires 9/9 PASS against fixture | ⏳ TO RUN at fire-prep | [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md) |
| 16 | SA-JWT scaffold `9HBb8qpLat1hdVnL` exists + INACTIVE + last-known-good body unchanged | ✅ probed 2026-05-25 23:18 GMT+8 (brisk-clover-fjord §2 row 9); **re-probe required at fire-prep** | n8n MCP `n8n_get_workflow` |
| 17 | SA-JWT mint succeeds for BigQuery + Drive scopes (X1 needs `drive`; X4 needs `bigquery`) | ⏳ TO RUN at fire-prep via 1-node smoke test | Scaffold body invariants + CAIO DWD granted-scope list (CLAUDE.md) |
| 18 | SA IAM supports `bigquery.tables.get` + `bigquery.jobs.create` + `bigquery.dataEditor` on `high-bee-492616-f4.single_brain_audit` (for quarantine + reachability_audit writes) | ⏳ TO VERIFY at fire-prep via `iam.testIamPermissions` REST call | SA IAM doc; brisk-clover-fjord §2 rows 11-13 |
| 19 | Pinecone index `caio-engagements-transcripts` namespace exists + DataPlaneEditor cred `pinecone-n8n-rw-2` (`dLsCvbOR6ZiiYtsR`) usable | ⏳ TO VERIFY at fire-prep via `pinecone:describe-index-stats` + 1-record fetch smoke | U7 spec §X6; MEMORY `project_u14_pinecone_rotation_complete.md` |
| 20 | Pinecone QPS headroom measured + documented (LU2 closure) | ⏳ TO VERIFY at fire-prep — backfill bulk-load risk under HYBRID load-balancing | U9 §10 `[empirical-uncertainty:LU2]` |
| 21 | OpenAI rate-limit tier probed + documented (LU1 closure); X5 + S2 embedding writes within ceiling | ⏳ TO VERIFY at fire-prep | U9 §5 `[empirical-uncertainty:LU1]` |
| 22 | Drive API quota baseline measured + documented (LU3 closure) — backfill bulk-probe interaction with WF-11 concurrent forward-ingest load | ⏳ TO VERIFY at fire-prep | U9 §10 `[empirical-uncertainty:LU3]` |
| 23 | `validate_node` R3 gate against every new node (≥12 nodes expected) returns no BLOCKER | ⏳ TO RUN at fire-prep per Step 5 | MEMORY `feedback_validate_node_pre_apply.md` |
| 24 | `n8n_list_workflows` confirms NO existing workflow has name matching `wf-verbatim-backfill*` (target-existence-probe per ADR-0006 §Decision 1) | ⏳ TO RUN at Step 1a | ADR-0006 |
| 25 | errorWorkflow coverage extended to the new workflow ID (Stage 1b dependency per Path D context) | ⏳ TO APPLY post-Step-8 (set `errorWorkflow` field on activate) | CLAUDE.md `## Single Brain Operations` §"Health-monitoring ground truth" |
| 26 | U10 Hermes citation-resolver — INFORMATIONAL dependency (S4 reclaim sub-mode writes to resolver-map; if U10 not yet applied, S4 lands as no-op with `hermes_resolver_status=deferred` flag) | ⏳ deferred — S4 graceful-degradation path coded per Step 4 Bundle 3 | [reports/hermes-citation-surface-migration-spec.md](hermes-citation-surface-migration-spec.md) (per parent apply-plan §"Pre-Wave-A already-authored") |

**Apply does NOT fire until rows 9, 10, 11, 12, 13, 14 ALL flip ✅** AND rows 15–24 are verified at fire-prep. Row 25 is post-activation. Row 26 is graceful-degradable (S4 no-ops if U10 absent).

**Chained-dependency note**: A4 has the longest dependency chain in Wave A. Even if S1 (row 9) and Round 5 (row 10) close tomorrow, A4 still cannot fire until A1 + A2 + A3 each complete their own apply-plan acceptance criteria. The minimum critical path is **A1 → A3 → A4** (A2 may parallelize with A1 per parent §"Sequencing"). Operator must understand: this plan's fire-day is the LAST in the Wave A apply-sequence by construction.

---

## §3 — Apply procedure (sequential; **fail closed**; mirror brisk-clover-fjord try/finally pattern)

### Step 1 — Pre-flight receipts (skill: `sb-preflight-receipts`)

Run the 9-receipt JSON audit against `verbatim-pivot-seed.json` fixture. Emits `active/verification/preflight-receipts-velvet-harbor-falcon-YYYY-MM-DD.json`. Halt if any receipt RED.

Receipts MUST cover the substrate surfaces this workflow will write to:

- BQ `conference_transcripts` (insert smoke)
- BQ `conference_transcripts_quarantine` (insert smoke)
- BQ `conference_doc_reachability_audit` (insert smoke)
- BQ `pinecone_query_audit` (insert smoke — P0-PREEMPT telemetry target)
- BQ `conference_ledger` (READ smoke — S1 inventory JOIN source)
- Pinecone `caio-engagements-transcripts` namespace (fetch/upsert/delete smoke)
- Drive `files.get` impersonating `teams@chiefaiofficer.com` (S2 probe smoke)
- Drive `files.get` impersonating `joshdelos@chiefaiofficer.com` (S2 disambiguation smoke)
- OpenAI `/v1/embeddings` (1-token smoke — confirm tier headroom)

Per MEMORY `feedback_live_surface_receipts.md`: review chains catch ZERO of the root causes that live-surface receipts catch. Skill is mandatory not optional.

### Step 1a — Target-existence-probe (per ADR-0006 §Decision 1 self-apply)

| Target | Probe | Expected disposition |
|---|---|---|
| BQ `high-bee-492616-f4.single_brain_audit.conference_transcripts` | `tables.get` REST | **200 with matching schema** (A2 applied first) — else HALT |
| BQ `high-bee-492616-f4.single_brain_audit.conference_transcripts_quarantine` | `tables.get` REST | **200 with matching schema** (A1 applied first) — else HALT |
| BQ `high-bee-492616-f4.single_brain_audit.conference_doc_reachability_audit` | `tables.get` REST | **200 with matching schema** (A1 applied first) — else HALT |
| BQ `high-bee-492616-f4.single_brain_audit.conference_ledger` | `tables.get` REST | **200** (live since 2026-04-16 Phase 1) — else HALT |
| BQ `high-bee-492616-f4.single_brain_audit.pinecone_query_audit` | `tables.get` REST | **200** (U8a applied 2026-05-24) — else HALT |
| Pinecone `caio-engagements-transcripts` namespace | `describe_index_stats` | namespace present in `namespaces` map — else HALT |
| n8n workflow `WF-11` (`IVkTrwmXcpuGDu6J`) shows X1-X7 active | `n8n_get_workflow` | X1-X7 node-name grep returns 7 — confirms A3 applied — else HALT |
| n8n workflows named `wf-verbatim-backfill*` | `n8n_list_workflows` + grep | **zero matches** — workflow MUST NOT yet exist — else HALT |
| n8n scaffold `9HBb8qpLat1hdVnL` | `n8n_get_workflow` | INACTIVE + 3 nodes + last-known-good body (KI-12 invariants) — else HALT |

Capture probe results into `active/verification/preflight-targets-velvet-harbor-falcon-YYYY-MM-DD.json`.

### Step 2 — Clone SA-JWT scaffold (build-pattern; do NOT activate)

1. `n8n_get_workflow 9HBb8qpLat1hdVnL` (full mode) — capture last-known-good snapshot.
2. KI-12 invariants check (per brisk-clover-fjord KI-4 pattern):
   - SA PEM vars: `$vars.SA_PEM_B64_1`, `$vars.SA_PEM_B64_2`, `$vars.SA_PEM_B64_3`
   - BigQuery scope: `https://www.googleapis.com/auth/bigquery`
   - Drive scope addition (NEW for this workflow): `https://www.googleapis.com/auth/drive` (per CAIO DWD granted-scope list)
   - Token endpoint: `https://oauth2.googleapis.com/token`
   - SA email: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
   - PROJECT_ID: `high-bee-492616-f4`, DATASET_ID: `single_brain_audit`
   - HALT if any invariant fails.
3. Clone via n8n MCP. Rename clone: `wf-verbatim-backfill-YYYY-MM-DD`. Do NOT activate.
4. `n8n_get_workflow` clone (full mode) — confirm 3 nodes + connections-graph identical + jsCode body byte-for-byte equal to scaffold. This is the **clone-baseline snapshot**.

### Step 3 — KI-12 invariants re-confirmation on clone

Same invariant set as Step 2.2, applied to the clone. Diff against scaffold body — expected diff = **name only** at this stage. Any other diff → HALT.

### Step 4 — Build patch payload locally (4 logical bundles; do NOT yet apply to clone)

Build the patch payload in this session's working memory or a scratch file (NOT against the clone yet). Four bundles:

**Bundle 1 — Triggers + mode dispatch**:
- Webhook trigger node (replaces the scaffold's existing webhook; same webhook path slug)
- Cron trigger node (default cadence: hourly cron expression `0 * * * *`; disabled at activation per Step 8)
- Mode dispatch Code node — branches on `$json.query.mode`:
  - `single` → Bundle 2 X1-X7 with `conference_id` from query
  - `batch` → HYBRID priority node → Bundle 2 X1-X7 with N=10 (default) or N=15 (P0-PREEMPT)
  - `reclaim_historical` → Bundle 3 S1-S5

**Bundle 2 — Substrate-ingest nodes (X1-X7 clones)** sourced from U7 spec X1-X7 patterns (and from the actual production nodes that A3 lands on WF-11):
- X1: HTTP Request v4.4 — Drive `files.get(alt=media)` with DWD JWT scope `drive`. **Per CLAUDE.md n8n HTTP Request v4.4 JSON serialization gotcha**: any HTTP node that sends JSON body MUST use `specifyBody: "json"` + `jsonBody: "={\"key\":\"value\"}"`, NOT shorthand `body: {...}`. X1 is GET so no body — gotcha N/A; flagged for X4, X5, X6 below.
- X2: Code (runOnceForAllItems) — parse `📖 Transcript` zone
- X3: Code (runOnceForAllItems) — chunk verbatim (~800 tokens, 100-token overlap; speaker boundary splits)
- X4: HTTP Request v4.4 — BQ MERGE into `conference_transcripts`; **MUST use `specifyBody: "json"` + expression-wrapped stringified JSON** (gotcha M6 cross-check)
- X5: HTTP Request v4.4 — OpenAI `/v1/embeddings`; same JSON body gotcha
- X6: HTTP Request v4.4 — Pinecone `/vectors/upsert` to `caio-engagements-transcripts` namespace via cred `pinecone-n8n-rw-2` (`dLsCvbOR6ZiiYtsR`); same JSON body gotcha
- X7: Code + HTTP Request v4.4 — reconciliation (BQ count vs Pinecone fetch)

**Bundle 2 deltas vs WF-11 (per U9 §8 S3)**:
- (a) No Node-14-style promotion re-fire branch
- (b) Namespace HARDCODED to `caio-engagements-transcripts` (no summary-namespace write)
- (c) `conference_transcripts.source_workflow` value: `WF-Verbatim-Reclaim-Historical-<batch_id>` for reclaim mode; `WF-Verbatim-Backfill-Single-<conference_id>` for single mode; `WF-Verbatim-Backfill-Batch-<batch_id>` for batch mode
- (d) Does NOT touch `conference_ledger.source_workflow` (preserve original audit trail)

**Bundle 3 — Reclaim S1-S5 sub-mode logic** (fires only under `reclaim_historical`):
- S1 node: Code + HTTP Request v4.4 — BQ JOIN query per U9 §8 S1 (returns up to N rows ordered by `days_until_ttl ASC`)
- S2 node: HTTP Request v4.4 — Drive `files.get` dual-probe; writes to `conference_doc_reachability_audit`. Per U9 §9: ALL 5 reachability_state enum values (S1 extant + fetchable / S2 trashed / S3 ACL blocks / S4 deleted / S5 probe failed) must route correctly.
- S3 wiring: only reachability_state == "S1" routes into Bundle 2 X1-X7; S2/S3/S4/S5 route to quarantine + receipt write
- S4 node: HTTP Request v4.4 — BQ INSERT into `hermes_citation_resolver_map` IF table exists (probe via `tables.get`); else write `hermes_resolver_status=deferred` flag to reachability_audit row (graceful-degradation path; U10 not yet applied per row 26)
- S5 node: Code — write reconciliation receipt to `active/verification/reclaim-receipts/<conference_id>-<reclaim_date>.json` with `bq_chunk_count`, `pinecone_chunk_count`, `reachability_state`, `content_hash_drift_status` per U9 §8 S5

**Bundle 4 — HYBRID priority + P0-PREEMPT telemetry**:
- HYBRID priority Code node: implements 5-factor weighted priority score per U9 §3:
  ```
  priority_score = 1.0*ttl_proximity + 0.8*missing_from_durable + 0.5*client_legal_importance + 0.3*transcript_availability + 0.4*retry_failure_age
  ```
- P0-PREEMPT detector Code node: runs at cron-tick; queries `conference_transcripts_quarantine WHERE error_class NOT IN ('counsel_review_pending','operator_flagged_non_us','drive_404') AND days_until_ttl < 7`; if `count > 0` switches cron-frequency to 15-min (per TRAP-1 + TRAP-2: cron-frequency increase, NOT worker-pool spawn)
- P0-PREEMPT telemetry node: writes `event_type=p0_preempt_fire` row to `pinecone_query_audit` for every preemption (per U9 §6)

**Patch payload** combines all 4 bundles into a single `n8n_update_partial_workflow` operation list (use `addNode` + `addConnection` paired calls per CLAUDE.md n8n MCP gotcha: "addNode requires connections"). Estimated node count: ~14-16 (3 triggers + 1 dispatch + 7 X-nodes + 5 S-nodes + 2 priority/telemetry; with some shared infrastructure nodes).

### Step 5 — `validate_node` + `tools_documentation` R3 gate (per MEMORY `feedback_validate_node_pre_apply.md`)

For EVERY new node in the patch payload (≥12 nodes):
- `validate_node` against live MCP schema — confirm node-type strings, credential references, parameter shapes
- `tools_documentation` for any node-type Claude hasn't recently used (especially Cron Trigger, Webhook, complex HTTP Request configurations)

**Per CLAUDE.md "R3's `validate_node` has a runtime-vs-static gap"**: validate_node accepts mode-dependent runtime contract violations as static-valid. SPECIFICALLY:
- Every Code node MUST have explicit `mode` field (`runOnceForAllItems` vs `runOnceForEachItem`)
- Return shape MUST match the mode (`[{json:{...}}, ...]` vs `{json:{...}}`)
- Runtime gate is Step 7 synthetic-test fire — not Step 5

HALT on any BLOCKER. Capture R3 receipts into `active/verification/r3-validate-node-velvet-harbor-falcon-YYYY-MM-DD.json`.

### Step 6 — `validateOnly: true` dry-run (per brisk-clover-fjord C4 pattern: payload built BEFORE validation)

`n8n_update_partial_workflow` with `validateOnly: true` against the cloned workflow, applying the patch payload from Step 4. Confirm `valid: true` + `operationsToApply: <n>` returns. Halt if `valid: false`.

**Only after dry-run GREEN**: apply the patch to the clone (drop `validateOnly`, fire `update_partial_workflow` for real). Then `n8n_get_workflow` the clone and diff against the Step 2.4 clone-baseline snapshot — expected mutations = name + new nodes + new connections; flag any other diff.

### Step 7 — Synthetic-test workflow fire (runtime gate; LARGEST in Wave A — 3 fires)

Per CLAUDE.md: "Always run a synthetic-test workflow fire (Step 6/7 of canonical apply procedure) as the runtime gate before declaring apply-ready — it's the only reliable check for mode-dependent surfaces and credential/channel resolution."

**Three separate synthetic fires** (against fixture data — NOT live conference_ids):

1. **Fire 1: `?mode=single`** — fire webhook with synthetic `conference_id=SYNTHETIC_VHF_TEST_001`. Expected: X1 stubs Drive fetch (synthetic content); X2-X7 produce chunks + embeddings + Pinecone upsert + reconciliation; receipt JSON shows `bq_count == pinecone_count` for the synthetic chunks; `conference_transcripts.source_workflow = WF-Verbatim-Backfill-Single-SYNTHETIC_VHF_TEST_001`.
2. **Fire 2: `?mode=batch`** — fire webhook with `batch_id=SYNTHETIC_VHF_BATCH_001`, N=3. HYBRID priority node selects 3 highest-priority rows from a synthetic-seeded `conference_transcripts_quarantine` slice. Expected: 3 X1-X7 runs; 3 receipts written.
3. **Fire 3: `?mode=reclaim_historical`** — fire webhook with `batch_id=SYNTHETIC_VHF_RECLAIM_001`, N=2. S1 inventory query returns synthetic rows; S2 dual-probe routes 1 row to S1-extant (continues to X1-X7) + 1 row to S3-ACL-blocked (routes to quarantine); S4 graceful-degrades if U10 not applied; S5 writes 2 receipts.

After each fire: capture `n8n_executions` payload + verify substrate writes via `tables.get` + Pinecone `fetch`. Halt if ANY fire reports execution error OR substrate-write divergence.

Capture all 3 fires into `active/verification/synthetic-fires-velvet-harbor-falcon-YYYY-MM-DD.json` (one consolidated file with per-fire breakdown).

### Step 8 — Activate workflow (cron disabled; manual-trigger-only)

1. Set `errorWorkflow` field on the new workflow to point at Error Receiver workflow `2cAM8nV2jR2krrMN` (per CLAUDE.md Stage 1b dependency — Path D context).
2. Set Cron Trigger node to `disabled: true` (workflow active but cron silent).
3. `n8n_update_workflow active=true`.
4. `n8n_get_workflow` post-activate — confirm `active: true` + cron disabled + errorWorkflow set.

### Step 9 — Post-activation verification fire (real `conference_id`; single mode only)

Pick ONE already-promoted real conference_id from `conference_ledger WHERE processing_status='promoted' AND recording_file_id IS NOT NULL` with no row in `conference_transcripts` (use S1 query, LIMIT 1).

Fire `?mode=single&conference_id=<id>`. Watch:
- X1 returns real Drive bytes (not 404)
- X2-X7 produce real chunks + embeddings + Pinecone records
- BQ row count for `conference_id` in `conference_transcripts` matches Pinecone fetch count
- `conference_ledger.source_workflow` for that conference_id is UNCHANGED (audit trail preserved per Bundle 2 delta d)
- New row in `conference_transcripts.source_workflow = WF-Verbatim-Backfill-Single-<id>`

Capture into `active/verification/post-activation-fire-velvet-harbor-falcon-YYYY-MM-DD.json`.

Halt + rollback (§5) if any check fails.

### Step 10 — Enable cron trigger (transitions to continuous mode)

Only after Step 9 GREEN. Patch the Cron Trigger node `disabled: false`. Workflow is now production-active in continuous mode.

Capture exec ID of first cron-fired execution into `active/verification/cron-enable-velvet-harbor-falcon-YYYY-MM-DD.json`.

### Step 11 — Working-tree audit + commit sequence (per ADR-0006-amended sb-closeout Phase 4)

Working-tree audit (`git status --short`; list ALL):
- `[?]` `active/verification/preflight-receipts-velvet-harbor-falcon-YYYY-MM-DD.json` (Step 1)
- `[?]` `active/verification/preflight-targets-velvet-harbor-falcon-YYYY-MM-DD.json` (Step 1a)
- `[?]` `active/verification/r3-validate-node-velvet-harbor-falcon-YYYY-MM-DD.json` (Step 5)
- `[?]` `active/verification/synthetic-fires-velvet-harbor-falcon-YYYY-MM-DD.json` (Step 7)
- `[?]` `active/verification/post-activation-fire-velvet-harbor-falcon-YYYY-MM-DD.json` (Step 9)
- `[?]` `active/verification/cron-enable-velvet-harbor-falcon-YYYY-MM-DD.json` (Step 10)
- `[?]` `active/verification/reclaim-receipts/<conference_id>-<reclaim_date>.json` (per-conference; reclaim-mode fires only)
- `[?]` `reports/velvet-harbor-falcon.md` (status update: `pre-stage v1` → `shipped`)
- `[?]` `reports/INDEX.md` (status column update for this row + sibling rows if registered)

**Apply-result JSON MUST include** (per brisk-clover-fjord M2 pattern):
- operator identity (e.g., `askai@chiefaiofficer.com`)
- n8n workflow ID (new workflow ID)
- n8n execution IDs for all 3 synthetic fires + post-activation fire + first cron fire
- SA email
- UTC start + end timestamps (per-step granularity)
- git HEAD at fire time
- Pinecone cred ID used (`dLsCvbOR6ZiiYtsR`)
- OpenAI tier observed at row 21 probe
- LU1/LU2/LU3 closure evidence (probe outputs)

Per-file commit sequence (one commit per file per CLAUDE.md rule).

---

## §4 — Acceptance criteria (verifiable at exit)

This apply-plan is COMPLETE when ALL of the following are TRUE:

1. New workflow `wf-verbatim-backfill-YYYY-MM-DD` exists with `active: true` per `n8n_get_workflow`
2. errorWorkflow field references `2cAM8nV2jR2krrMN` (Error Receiver)
3. Step 7 synthetic fires (3 of 3) emitted GREEN execution records + matching substrate writes
4. Step 9 post-activation fire produced a real `conference_transcripts` row with `source_workflow = WF-Verbatim-Backfill-Single-<id>` + matching Pinecone records
5. Step 10 cron fire produced ≥1 cron-triggered execution within 1 hour
6. `active/verification/preflight-receipts-velvet-harbor-falcon-*.json` exists and shows 9/9 PASS
7. `active/verification/preflight-targets-velvet-harbor-falcon-*.json` exists and shows all Step 1a probes GREEN
8. `active/verification/r3-validate-node-velvet-harbor-falcon-*.json` exists with zero BLOCKER findings
9. `active/verification/synthetic-fires-velvet-harbor-falcon-*.json` exists with per-mode breakdown
10. `active/verification/post-activation-fire-velvet-harbor-falcon-*.json` exists with substrate-write evidence
11. `active/verification/cron-enable-velvet-harbor-falcon-*.json` exists with first-cron-fire exec ID
12. Audit-actor evidence (operator + workflow ID + exec IDs + SA email + UTC timestamps + git HEAD + Pinecone cred ID + OpenAI tier + LU closures)
13. `reports/INDEX.md` row for this slug updated from `pre-stage` to `shipped`
14. `reports/velvet-harbor-falcon.md` header `Status:` updated from `pre-stage v1` to `shipped`
15. No new `n8n_executions` failure entries in the 60 minutes following Step 10
16. Error Receiver workflow inbox shows zero entries naming the new workflow ID in the 60 minutes following Step 10

---

## §5 — Rollback procedure (multi-phase; mirror SOP §11 Phases 1-4 + extension)

New-workflow rollback is structurally simpler than WF-11-modification rollback (entire workflow IS the rollback unit) BUT requires careful drain handling because the workflow may have written rows between fire and rollback decision.

### Phase 1 — Disable cron trigger

Patch Cron Trigger node `disabled: true` via `n8n_update_partial_workflow`. Workflow stays active for in-flight executions but no new cron fires.

### Phase 2 — Deactivate workflow

`n8n_update_workflow active=false`. Halts webhook-fired and cron-fired new executions.

### Phase 3 — Drain in-flight executions (per SOP §11 Phase 2 step 4)

Poll `n8n_executions` for the workflow until `count==0` for 5 consecutive minutes. In-flight reclaims are mostly idempotent (BQ MERGE on chunk_id; Pinecone upsert by ID) so completion is safe.

### Phase 4 — Reconcile rows written between fire and rollback

Query `conference_transcripts WHERE source_workflow LIKE 'WF-Verbatim-Backfill%' OR source_workflow LIKE 'WF-Verbatim-Reclaim-Historical%'` to enumerate the impact. For each row:
- If chunk_id is unique (no prior version exists) → row is a new addition; rollback choice:
  - **Tombstone path** (preferred): set `deleted_at = CURRENT_TIMESTAMP()`; DSAR cascade delete corresponding Pinecone records per U7 spec §"DSAR cascade rule"
  - **Hard-delete path** (only if rollback is for an apply-defect, not a data-integrity event): DELETE BQ row + Pinecone delete by chunk_id; record the operation in `pinecone_query_audit` with `event_type=rollback_hard_delete`
- If chunk_id matches a row from prior content (e.g., re-fire of an already-reclaimed conference) → already idempotent by content_hash; rollback no-op for that chunk

### Phase 5 — Full rollback (only if Phase 4 reconciliation passes; irreversible)

If operator decides to permanently remove the workflow:
1. Export workflow JSON: `n8n_get_workflow <id>` full mode → save to `active/verification/wf-verbatim-backfill-rollback-export-YYYY-MM-DD.json`
2. `n8n_delete_workflow <id>` — per MEMORY `feedback_validate_node_pre_apply.md`, this MCP tool DOES exist (the Path D Stage 1a planning incorrectly listed it as non-existent; recheck `tools_documentation` at rollback time)
3. Verify deletion: `n8n_list_workflows` + grep — zero matches for slug

**Expected operator time**: 10-30 min for Phases 1-3; Phase 4 reconciliation scales with rows written (likely 0-50 rows in a fresh-apply scenario); Phase 5 ~5 min.

**Cross-reference to ADR-0007 re-trigger conditions**: if rollback is invoked because operator-facing verbatim retrieval surfaces are producing UI/UX issues that warrant counsel re-engagement (rather than apply-mechanical defects), ADR-0007's re-trigger criteria apply — escalate to counsel re-engagement before Phase 5.

---

## §6 — Blast radius assessment

| Surface | Affected? | Detail |
|---|---|---|
| n8n control plane | ✅ Yes | 1 new workflow created with ≥12 new nodes; counts against workflow inventory |
| n8n runtime — pre-activation (Steps 2-7) | ❌ No | All operations on clone with `active: false`; synthetic-fires only against fixture data |
| n8n runtime — post-activation (Steps 8-10) | ✅ Yes | Live workflow firing on cron + webhook |
| WF-11 production workflow | ❌ No | This apply does not modify WF-11; A3 (`lustrous-cascade-otter`) does |
| WF-11b-Promote / WF-11b-Commands | ❌ No | No modifications |
| WF-11 concurrent execution slots | ⚠ Yes | HYBRID load-balancing: under P0-PREEMPT, backfill jumps queue ahead of forward-ingest per U9 §6. Under default, backfill queues behind. Slot pressure increases under P0-PREEMPT (cron-frequency 4× hourly→15-min per TRAP-2) |
| BQ `conference_transcripts` | ✅ Yes (writes) | Backfill INSERTs verbatim chunk rows; MERGE-keyed by chunk_id (idempotent) |
| BQ `conference_transcripts_quarantine` | ✅ Yes (writes) | Failure routes (S2/S3/S4/S5 + X-node failures) |
| BQ `conference_doc_reachability_audit` | ✅ Yes (writes) | S2 dual-probe results, every reclaim batch |
| BQ `conference_ledger` | ❌ No (read-only) | S1 SELECT only; `source_workflow` field preserved (delta d per Bundle 2) |
| BQ `pinecone_query_audit` | ✅ Yes (writes) | P0-PREEMPT telemetry events |
| BQ `hermes_citation_resolver_map` | ⚠ Conditional | S4 writes IF U10 applied; else no-op flag (graceful-degradation) |
| Pinecone `caio-engagements-transcripts` namespace | ✅ Yes (writes) | X6 upserts; namespace assumed pre-existing |
| Pinecone `caio-engagements` (summary namespace) | ❌ No | Bundle 2 delta b: backfill does NOT touch summary namespace |
| Drive `files.get` quota | ✅ Yes (reads only) | X1 + S2 probes; LU3 baseline established at row 22 |
| OpenAI embeddings quota | ✅ Yes | X5 + S2 embedding writes; LU1 ceiling established at row 21 |
| Slack channels | ⚠ Conditional | Operator P0/P1 alerts fire per U9 §4 escalation gates; otherwise silent |
| Drive ACLs | ❌ No | No mutations; dual-probe is read-only |
| Cost surface | ⚠ Moderate | Per U9 §10: ~$0.31 OpenAI for one-time full historical reclaim; ongoing cost scales with TTL window backlog |
| User-facing retrieval | ⚠ Yes (eventually) | Hermes consumes `conference_transcripts` + `caio-engagements-transcripts`; backfill expands the retrieval corpus over time |

**Conclusion**: **HIGH but bounded blast radius**. Strictly larger runtime blast than A1/A2 (BQ-only) because the new workflow runs continuously. Comparable to A3 (WF-11 modification) at the write-surface layer but with a smaller production-incumbency risk because rollback can delete the entire workflow without touching WF-11. Net assessment: A3 > A4 > A1 ≈ A2 in production-impact-severity.

---

## §7 — Known issues + risks (LARGEST in Wave A — 16 items)

### KI-1: SOP-Deviation gating on `/batch` Phase 2 (HARD; no override for n8n slices)

Per parent §"Tier 2": S1 is HARD-gated for n8n apply slices (A3, A4). Operator may NOT override S1 for A4 via SOP-deviation row; only A1/A2 (BQ-only) are deviation-overridable. A4 fire-day MUST come after S1 closes.

### KI-2: Round 5 `matched_direct` induced-test BLOCKER (inherited from A3)

A4 inherits A3's full blocker chain. Round 5 spec is DRAFT pending R1+R3 review per [reports/round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md). Until G-A criterion 2 SATISFIED, A3 cannot fire; until A3 fires, A4 cannot fire.

### KI-3: Chained dependency on A1 + A2 + A3 (longest critical path in Wave A)

Minimum critical path: `S1 close + Round 5 close → A1 fire → A3 fire → A4 fire` (A2 may parallelize with A1). If A1 or A2 produces a non-spec'd table state (per brisk-clover-fjord Step 1a 200-with-non-matching-schema disposition), A4 halts. If A3 produces an X1-X7 pattern that mutates between A3-fire and A4-fire (e.g., post-fire patches to fix runtime issues), the X1-X7 patterns Bundle 2 clones MUST be re-sourced from the live WF-11 state (not from the U7 spec) at A4 Step 4.

### KI-4: HYBRID load-balancing competes with WF-11 concurrent slots (TRAP-1 + TRAP-2)

Per U9 §6 + §10: under P0-PREEMPT (quarantine has rows with `days_until_ttl < 7` and non-excluded `error_class`), backfill cron switches to 15-min and jumps queue ahead of WF-11 forward-ingest in the executor pool. Forward-ingest queues normally during P0-PREEMPT. **Telemetry surveillance** at Step 10+1h: if P0-PREEMPT fires immediately on cron-enable (because production quarantine already has rows), operator must validate this is intended behavior, not a misconfiguration. Falsifying anchor: TRAP-1 is "only quarantine rows with `days_until_ttl < 7` AND `error_class NOT IN ('counsel_review_pending','operator_flagged_non_us','drive_404')`" — NOT general TTL pressure.

### KI-5: Reclaim S4 Hermes resolver-map dependency on U10 (forward-dependency)

U10 (`reports/hermes-citation-surface-migration-spec.md`) is per parent apply-plan §"Pre-Wave-A already-authored" — spec exists but NOT yet applied. If U10's `hermes_citation_resolver_map` BQ table does NOT exist at A4 fire-time, S4 graceful-degrades to write `hermes_resolver_status=deferred` flag onto the reachability_audit row (Step 4 Bundle 3 S4 logic). Operator must run a U10 retro-pass to populate the resolver-map after U10 ships. Stalling U10 α→β cutover gate is the consequence; this is NOT a blocker for A4 fire but IS a forward-flag for U10 ordering.

### KI-6: 3-mode dispatch complexity — synthetic-test MUST cover all 3 modes

Per Step 7: 3 separate synthetic fires required (single + batch + reclaim_historical). Cutting corners (e.g., firing only single + batch and inferring reclaim) leaves the S1-S5 sub-mode runtime-untested. Reclaim is the highest-risk mode because S2 dual-probe + S4 conditional Hermes write + S5 file-write all have failure surfaces not exercised by single/batch.

### KI-7: OpenAI rate-limit ceiling (X5 + S2 embedding writes)

Per U9 §5 + `[empirical-uncertainty:LU1]`: OpenAI tier of project API key is undocumented. Row 21 must close this BEFORE Step 1. If tier is `Tier 1`, batch-size 100 chunks × concurrent backfill + WF-11 forward-ingest may breach 500K TPM ceiling. Hard cap per U9 §5: 1M tokens per backfill batch.

### KI-8: Pinecone QPS headroom (`[empirical-uncertainty:LU2]`)

Per U9 §10: Pinecone Builder per-tier QPS not documented in repo. Row 20 must close this. Under reclaim_historical bulk load, X6 upsert batches may exceed namespace QPS. MEMORY `project_u14_pinecone_rotation_complete.md` notes the cred rotation is complete; but tier headroom under bulk-load not measured.

### KI-9: Continuous cron schedule semantics (TRAP-2)

`concurrency=1` (n8n project convention per Implementation Plan:102 + PRD 2026-04-06:338,548) means cron-frequency increase under P0-PREEMPT, NOT worker-pool spawn. Implementer must wire the P0-PREEMPT detector node to UPDATE the cron expression (or toggle a 15-min cron node's `disabled` field) — NOT spawn additional worker nodes. Violating TRAP-2 risks oversubscription of the n8n executor pool.

### KI-10: Reachability state machine completeness (per U9 §9)

All 5 reachability_state enum values (S1-S5) MUST route to their declared dispositions per U9 §9. Step 7 Fire 3 reclaim synthetic MUST cover at least 2 distinct enum values to validate state-machine branching. Missing an enum value silently routes to default fallthrough, producing data integrity issues.

### KI-11: P0-PREEMPT trigger semantics (TRAP-1)

Per U9 §6: P0-PREEMPT trigger is ONLY rows where `days_until_ttl < 7 AND error_class NOT IN ('counsel_review_pending','operator_flagged_non_us','drive_404')`. NOT general TTL pressure, NOT any quarantine row. The 3 excluded error_classes are forensic-record-only per U9 §4 forensic-record rule. Bundle 4 P0-PREEMPT detector node MUST filter exactly this set; including the excluded classes triggers preemptions on irrecoverable Drive_404 records, wasting executor slots and triggering Slack escalation noise.

### KI-12: SA-JWT scaffold mutation risk (inherits from brisk-clover-fjord KI-4)

Scaffold `9HBb8qpLat1hdVnL` may have mutated between sibling apply-plan fires. Step 2.2 KI-12 invariants check is the gate. Additionally: A4 needs BOTH BigQuery AND Drive scopes (X1 needs `drive`). If A1/A2 modified the scaffold body to add Drive scope (unlikely but possible), the clone-baseline diff at Step 3 reveals the mutation.

### KI-13: `validate_node` runtime-vs-static gap (per CLAUDE.md)

Step 5 R3 gate is necessary but NOT sufficient. Mode-dependent Code-node return shapes (`runOnceForAllItems` returns `[{json:{...}}, ...]`; `runOnceForEachItem` returns `{json:{...}}`) MUST be runtime-verified at Step 7. ≥4 Code nodes in this workflow (mode dispatch, S1 query result mapping, X2 zone parser, X3 chunker, X7 reconciliation, HYBRID priority, P0-PREEMPT detector, S5 receipt writer) all have mode-dependent return contracts.

### KI-14: Subworkflow return-value mode-dependency (if A4 becomes subworkflow target)

Per CLAUDE.md: "Subworkflow return value = last terminal node's output. Adding nodes after a terminal node changes what the caller receives." If U10's Hermes citation-resolver eventually calls this workflow as a subworkflow (executeWorkflow node), the terminal-node contract MUST be stable. Step 4 Bundle 1 mode dispatch's terminal nodes per mode are: single → X7 reconciliation; batch → final X7 of the last iteration; reclaim_historical → S5 receipt write. Document this contract explicitly in the workflow's first Code node `description` field so future modifications don't silently break U10's caller expectation.

### KI-15: DPP discipline ADR pending (U9 §Provenance flag)

U9 spec carries a [FLAG: DPP discipline citation pending ADR authoring — Default-to-Progress + P0-preempt scheduling is referenced 3× in §6, §10, §Provenance as if ADR-backed; ADR slot 0003 is actually about Non-Meet Verbatim Substrate Adapter Class Deferred]. Per CLAUDE.md ## Vocabulary Pre-build Gate Q3: if a 2nd caller surfaces for "DPP discipline" beyond U9 spec, author ADR-NNNN before A4 fire. Until then, "DPP discipline" remains spec-local guidance not promoted to substrate. **A4 author check**: A4 is the FIRST consumer of DPP discipline (it implements P0-PREEMPT in Bundle 4). Whether A4 itself counts as the 2nd asker depends on whether U9 spec is "1st caller" or "0th caller" (the originator). Operator decision required at fire-prep — surface as pre-flight question.

### KI-16: `client_slug` ABSENT on promoted records — populate-pass required for Hermes K2 (empirical, Bucket-B 2026-05-27)

A4 Bucket-B read-only probes (receipt `active/verification/a4-bucketb-probes-2026-05-27.json`) confirmed via live Pinecone `vectors/fetch` that promoted `caio-engagements` records carry NO `client_slug` metadata (WF-11 Node 17 forward-ingest emits `sb_category`/`sensitivity`/`meeting_cluster_id`/`owning_department` but never `client_slug`). Since K2 authz keys exclusively on `client_slug` (MEMORY `feedback_client_slug_explicit_authz_K2.md`), **Hermes cannot authorize reads of reclaimed workshop history until a populate-pass writes `client_slug` (sourced from `client_scope_assignments`) onto those records** — A4 reclaim's NEW verbatim chunks can carry it, but the EXISTING summary chunks stay `client_slug`-less unless separately backfilled. **A4 design decision**: specify whether the populate-pass is an A4 S3-adjacent step or a standalone unit, and define corpus scope (the 35 ledger-promoted Meet records vs the broader 1235-vector namespace). Tracked as DecisionActionTracker #28 (`client-slug-populate-pass-for-hermes-k2-historical`); also closes the `we-want-to-plan-modular-lollipop.md` §U9 line 362 Lens-1 flag. Empirical sizing: reclaim corpus is 35 ledger rows (fewer distinct conferences) with ZERO past-TTL erosion as of 2026-05-27 (first TTL fire ≈ 2026-10-13).

---

## §8 — Adversarial-review queue (claudex loop)

**Round 1 — TBD post-author**. Per MEMORY `feedback_claudex_review_scope_v1.md`: direct MCP `mcp__validate-plans-and-brainstorm-ideas__codex` invocation for scoped per-plan review; NOT `/claudex:plan` (would overwrite project-root PLAN.md = Bundle Spec v0).

Adversarial-review prompts (targeted at A4's unique surfaces):

1. **Chained-dependency adequacy**: §2 lists A1+A2+A3 as HARD prerequisites. Does §2 row 11/12/13's "applied" criterion fully capture what A4 needs from each sibling? (E.g., does A3-applied mean "WF-11 active with X1-X7" or "WF-11 active with X1-X7 + ≥N successful forward-ingest fires logged"?)
2. **3-mode dispatch routing**: in §3 Step 4 Bundle 1, the mode dispatch Code node branches on `$json.query.mode`. What is the default disposition if `mode` is absent or unrecognized? Should it 4xx via Respond-to-Webhook or silently default to one mode?
3. **HYBRID priority node decoupling**: Bundle 4 implements priority score AND P0-PREEMPT detection in two adjacent Code nodes. Are these correctly decoupled? Should P0-PREEMPT detection be a cron-tick prequel (run once per cron-tick to decide cron-frequency) versus a per-batch step?
4. **Cron-frequency switching mechanism**: TRAP-2 mandates frequency-increase NOT worker-pool spawn. Step 4 Bundle 4 says "toggle a 15-min cron node's `disabled` field". Is having TWO cron-trigger nodes (1 hourly + 1 15-min, mutually exclusive via `disabled`) the canonical n8n pattern? Or is dynamic cron-expression update preferred?
5. **S4 graceful-degradation path verification**: Step 4 Bundle 3 S4 probes `hermes_citation_resolver_map` existence and writes `hermes_resolver_status=deferred` flag if absent. Where exactly does the flag get written? Is it a column on `conference_doc_reachability_audit`? If yes, does §1 in-scope reflect that this plan adds NO schema mutation? (The flag column must already exist on the table created by A1.)
6. **Synthetic-fire fixture coverage**: Step 7 Fire 3 reclaim covers ≥2 reachability_state enums. Is that sufficient? Should all 5 enum values be exercised to validate state-machine completeness?
7. **errorWorkflow coverage scope**: Step 8.1 sets errorWorkflow to `2cAM8nV2jR2krrMN`. Per CLAUDE.md, errorWorkflow coverage is "explicitly NARROW: does NOT catch missed Schedule Trigger fires, self-handled `continueOnFail`, or staleness". Should A4 also configure Freshness Dashboard coverage (separate workstream May 4-5 target)?
8. **DPP-ADR 2nd-asker disposition**: KI-15 surfaces the Pre-build Gate Q3 question. Should A4 fire-prep MANDATE Tracker row append (deferral) OR ADR-NNNN authoring (substrate promotion) before fire?
9. **Rollback Phase 4 hard-delete authorization**: Phase 4 lists tombstone OR hard-delete. Hard-delete is irreversible. Should hard-delete require explicit operator written-OK (separate from rollback decision itself)?
10. **Subworkflow contract documentation**: KI-14 surfaces terminal-node-stability concern. Should the workflow include a dedicated "contract" Code node at the END that always emits a stable schema regardless of mode, so subworkflow callers get predictable returns?
11. **OpenAI tier discovery cost**: Row 21 says "OpenAI rate-limit tier probed". What's the probe mechanism? OpenAI API `/v1/usage` endpoint? Manual operator-side check? If manual, document the screenshot/receipt expectation.
12. **Pinecone QPS measurement cost**: Row 20 says "Pinecone QPS headroom measured". Method? Load-test against fixture data? Or static documentation from pinecone.io tier-info?
13. **Drive baseline measurement window**: Row 22 says "Drive API quota baseline measured". Over what window? 1 hour of WF-11 organic traffic? 24 hours?
14. **S3-state ACL-blocked routing**: U9 §9 says S3 routes to "Quarantine; needs dual-probe disambiguation". Bundle 3 S2 already does dual-probe. Is there a 3rd probe scenario (e.g., re-probe after operator ACL grant)? Or does S3 simply mean "stays in audit table with `disambiguated=true`"?
15. **Batch-mode N selection**: U9 §2 says "Batch size N (default 10; 15 under P0-PREEMPT)". Is N a query parameter operator can override, or is it hardcoded in Bundle 4 HYBRID priority node? If query-overridable, what's the max safe N?

- **Convergence criterion**: Codex LGTM OR N round-limit hit OR explicit operator override
- **Round 2 status**: TBD post-Round-1 disposition

**Pre-claudex-loop checklist** (per ADR-0006 §Decision component 1):
- ✅ U9 spec exists (commit `28bf627`, substrate-corrected, verified)
- ✅ U7 spec exists (commit `7fdcf52`, verified — source of X1-X7 pattern)
- ✅ C5 fixture exists (commit `9000c4b`, verified)
- ✅ ADR-0002 + ADR-0007 + Deviation #11 substrate-grounded
- ✅ ADR-0006 enforcement plumbing landed (commits `67439a6` / `32630ec` / `a907494`)
- ✅ Parent apply-plan Tier-1 H1+H2 SATISFIED (commits `7b3372e` + Amendment 2)
- ⛔ Sibling apply-plans #1, #2, #3 NOT YET FIRED — A4 acceptance signal at "applied" status is FALSIFIED at draft time; this is a known forward-flag

---

## §9 — Codex findings disposition (populated post-Round-1)

Thread: TBD — fire after sibling apply-plans #1, #2, #3 reach v2 to enable cross-plan-consistency review.

| # | Severity | Topic | Disposition | Where applied |
|---|---|---|---|---|
| — | — | — | — | — |

---

## §10 — Cross-references

- **Source plan**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) (16-PR verbatim-substrate-pivot) §U9 lines 245–363
- **U9 spec (authoritative for this plan)**: [reports/wf-verbatim-backfill-workflow-spec.md](wf-verbatim-backfill-workflow-spec.md) (commit `28bf627`, substrate-corrected)
- **U7 spec (X1-X7 source pattern)**: [reports/wf11-verbatim-ingest-amendment-spec.md](wf11-verbatim-ingest-amendment-spec.md) (commit `7fdcf52`)
- **U8a spec (BQ DDL + Pinecone namespace + audit table)**: [reports/conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md)
- **U10 spec (Hermes citation resolver-map — S4 dependency)**: [reports/hermes-citation-surface-migration-spec.md](hermes-citation-surface-migration-spec.md)
- **Parent apply-plan (Wave A governance)**: [reports/apply-plan-verbatim-pivot-wave-a.md](apply-plan-verbatim-pivot-wave-a.md)
- **Sibling apply-plan #1 (BQ DDL — quarantine + reachability_audit)**: [reports/brisk-clover-fjord.md](brisk-clover-fjord.md)
- **Sibling apply-plan #2 (BQ DDL — conference_transcripts)**: [reports/radiant-meadow-bison.md](radiant-meadow-bison.md)
- **Sibling apply-plan #3 (WF-11 X1-X7 splice)**: [reports/lustrous-cascade-otter.md](lustrous-cascade-otter.md)
- **C5 fixture**: `active/verification/fixtures/verbatim-pivot-seed.json` (commit `9000c4b`)
- **SA-JWT scaffold**: workflow `9HBb8qpLat1hdVnL` (P2-DDL-Apply, INACTIVE)
- **G-B Layer-2 v1 apply result (backfill source-of-truth per parent A4 row)**: `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json`
- **ADR-0002 (verbatim-pivot authority)**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md)
- **ADR-0006 (registry-vs-target discipline)**: [docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md](../docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md) — self-applied at §2 + §3 Step 1a + §7 KI-3 + §7 KI-12
- **ADR-0007 (counsel sign-off State A)**: [docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md](../docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md)
- **SOP Deviation #11**: [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11
- **Round 5 induced-test spec (KI-2 source)**: [reports/round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md)
- **CLAUDE.md n8n MCP gotchas**: [CLAUDE.md](../CLAUDE.md) §"n8n MCP Gotchas" — JSON-body serialization (X4/X5/X6), validate_node runtime gap (KI-13), subworkflow return-value mode-dependency (KI-14), addNode-requires-connection (Step 4), SA-JWT one-shot pattern (Step 2), CAIO DWD granted-scope list (Step 2.2)
- **SA-JWT one-shot pattern**: MEMORY `feedback_sa_jwt_oneshot_workflow_pattern.md`
- **Live-surface receipts discipline**: MEMORY `feedback_live_surface_receipts.md`
- **`validate_node` pre-apply discipline**: MEMORY `feedback_validate_node_pre_apply.md`
- **Direct MCP scoped review pattern**: MEMORY `feedback_claudex_review_scope_v1.md`
- **`sb-preflight-receipts` skill**: [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md)
- **Stage 1b errorWorkflow context (Step 8)**: Error Receiver workflow `2cAM8nV2jR2krrMN`; CLAUDE.md §"Health-monitoring ground truth"

---

## Provenance

- Author: Claude Opus 4.7 sub-agent dispatch (parallel-sibling authoring with `radiant-meadow-bison` + `lustrous-cascade-otter` — 3 apply-plans authored in parallel from a single operator dispatch 2026-05-26 ~15:43 GMT+8)
- Operator: askai@chiefaiofficer.com
- Parent dispatch context: per operator authorization "author all 3 Wave A apply-plans in parallel"; interactive root-session synthesis vs. independent /sb-autonomous-loop runs (per Tracker #24 "stop spawning loops tonight" + MEMORY `feedback_g4_zoom_out_pattern.md`)
- v1 drafted: 2026-05-26 15:43 GMT+8
- Branch: `feature/wf-11-meet-recording-sync`
- Pre-build Gate evaluation: this apply-plan is a work-order governed by parent apply-plan's Pre-build Gate pass (parent `reports/apply-plan-verbatim-pivot-wave-a.md` header marks "✅ PASSED Q1+Q2+Q3"). A4 inherits parent's evaluation; does NOT itself introduce a new primitive — the underlying primitive is the workflow `WF-Verbatim-Backfill`, whose Pre-build Gate evaluation belongs to the U9 spec authoring decision (commit `28bf627` substrate-correction; see U9 spec §Provenance). Per CLAUDE.md ## Vocabulary "Pre-build Gate vs other disciplines" orthogonality, this apply-plan does not re-fire the Gate.
- ADR-0006 self-application: every "Apply prerequisites" row + every "Cross-references" link + every BQ identifier in this v1 has been existence-probed against the live tree (or against the scaffold body + sibling apply-plan §4 acceptance criteria for forward-state truth) before insertion (target-existence probe per ADR-0006 §Decision 1). Note: rows 11-13 (sibling apply-plan applied status) are FALSIFIED at draft time — sibling plans not yet fired. This is a known forward-flag per §8 pre-claudex-checklist last bullet, NOT a registry drift.
- DPP discipline disposition (KI-15): A4 surfaces the Pre-build Gate Q3 2nd-asker question for "DPP discipline" ADR authoring. Disposition deferred to operator at fire-prep; this plan does not pre-decide.
