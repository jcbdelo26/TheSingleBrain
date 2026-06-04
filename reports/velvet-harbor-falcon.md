# Apply-Plan #3 — Build NEW workflow: `WF-Verbatim-Backfill`

**Slug**: `velvet-harbor-falcon` (apply-plan series #3 of 3 for verbatim-substrate-pivot Wave A apply)
**Status**: A4-L1 final inactive build PASS / A4-L2 BLOCKED_PRE_FIRE / A4-L3+ NO-GO (2026-05-29 A1 real apply shipped; 2026-05-30 A4 temporary preflight probe ran; 2026-05-31 targeted Pinecone query-reconciliation reproof passed; 2026-06-01 KI-15 DPP/P0-preempt disposition resolved by ADR-0010; 2026-06-04 Path A populate-pass runtime evidence PASS as zero-write no-op; 2026-06-04 bounded A4 fire-prep validation PASS; 2026-06-04 A4-L1 final workflow build/inactive validation PASS; 2026-06-04 A4-L2 authorization stopped pre-fire at synthetic harness/cleanup blocker; synthetic runtime, real fire, and cron remain gated by separate explicit authorization)
**Branch**: `feature/wf-11-meet-recording-sync`
**Authorization**: SOP Deviation #11 (verbatim-pivot, 2026-05-24) + ADR-0002 (substrate owns verbatim, Drive ephemeral) + ADR-0007 (counsel sign-off State A)
**Parent apply-plan**: [reports/apply-plan-verbatim-pivot-wave-a.md](apply-plan-verbatim-pivot-wave-a.md) (Wave A apply governance; this plan is slice **A4**)
**Sibling apply-plans (same Wave A parent)**:
- Apply-plan #1 — [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) — BQ DDL (`conference_transcripts_quarantine` + `conference_doc_reachability_audit`) [SHIPPED 2026-05-29; see `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`]
- Apply-plan #2 — [reports/radiant-meadow-bison.md](radiant-meadow-bison.md) — BQ DDL (`conference_transcripts` + audit tables per U8a) [shipped 2026-05-27]
- Apply-plan #3 — [reports/lustrous-cascade-otter.md](lustrous-cascade-otter.md) — WF-11 X0-X7 splice (this plan's HARD upstream) [live apply + targeted post-apply smoke green 2026-05-28]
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
- ANY Pinecone schema or namespace mutation (namespace `caio-engagements-transcripts` exists per A3 namespace-init receipt `active/verification/a3-pinecone-namespace-init-2026-05-28-160543.json`)
- U10 Hermes citation-resolver (separate workstream; informational dependency for S4 — see KI-5)
- DPP/P0-preempt discipline ADR authoring (resolved 2026-06-01 by ADR-0010; see KI-15)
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
| 9 | Parent apply-plan Tier-2 S1 (`/batch` Phase 2 OK) | ✅ SATISFIED 2026-05-27 — operator written OK for Wave A A1-A6; still hard-gates A4 but no longer open | parent §"Tier 2" + SOP Deviations `/batch Phase 2 authorization` |
| 10 | Round 5 `matched_direct` induced-test executed + G-A criterion 2 SATISFIED | ✅ SATISFIED — induced test WF-11 exec `71889` PASS; cleanup receipt captured | `active/verification/round5-humanintheloop-cleanup-2026-05-28.json` |
| 11 | **HARD: Apply-plan #1 (`brisk-clover-fjord`) applied** — `conference_transcripts_quarantine` + `conference_doc_reachability_audit` tables exist | ✅ SATISFIED 2026-05-29 — real A1 apply PASS; both tables HTTP 200, schema match, partition/cluster match, `numRows=0` | `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`; [reports/brisk-clover-fjord.md](brisk-clover-fjord.md) §2b |
| 12 | **HARD: Apply-plan #2 (`radiant-meadow-bison`) applied** — `conference_transcripts` table exists | ✅ SHIPPED 2026-05-27 — BQ apply-result receipt captured | `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json` |
| 13 | **HARD: Apply-plan #3 (`lustrous-cascade-otter`) applied** — WF-11 X0-X7 production-validated | ✅ LIVE / TARGETED-SMOKE GREEN 2026-05-28 — A4 must re-source clone patterns from live WF-11, not stale U7 prose | `active/verification/lustrous-cascade-otter-live-apply-2026-05-28-210136.json`; `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json` |
| 14 | Tracker row #18 review (Drive ingest deferred, next-review 2026-05-26) | ⏳ TUESDAY AM — operator-action gated | [docs/SingleBrain_DecisionActionTracker.md](../docs/SingleBrain_DecisionActionTracker.md) row #18 |
| 15 | `sb-preflight-receipts` skill fires 9/9 PASS against fixture | FIRE-PREP VALIDATION PASS — 2026-05-30 A4-specific temporary preflight produced 5 PASS, 3 SKIPPED, 1 FAIL on Pinecone immediate query; 2026-05-31 targeted reproof then passed upsert/fetch/immediate-query/delayed-query/delete/post-delete through the n8n-managed Pinecone credential. Path A populate-pass runtime evidence closed as a zero-write no-op on 2026-06-04. The 2026-06-04 bounded A4 fire-prep validation receipt then passed the fresh helper lifecycle and live-surface matrix: n8n collision/source checks, BigQuery tables/get + scratch create/insert/count/drop cleanup, Drive DWD read-smokes, OpenAI embedding, Pinecone synthetic vector lifecycle, and ADR-0010 predicate check. KI-15 is resolved by ADR-0010. Live A4 fire remains separately unauthorized. | `active/verification/preflight-receipts-A4-velvet-harbor-falcon-2026-05-30-064651.json`; `active/verification/a4-pinecone-query-reconciliation-reproof-2026-05-31-20260531070828.json`; `active/verification/client-slug-populate-pass-runtime-2026-06-04.json`; `active/verification/a4-fire-prep-validation-2026-06-04.json`; [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md) |
| 16 | SA-JWT scaffold `9HBb8qpLat1hdVnL` exists + INACTIVE + last-known-good body unchanged | ✅ re-probed 2026-06-04 at A4-L1; cloned to final inactive workflow `PUwt5g6Vu1O1lWKS` after zero-collision target probe | `active/verification/a4-l1-final-workflow-build-2026-06-04.json` |
| 17 | SA-JWT mint succeeds for BigQuery + Drive scopes (X1 needs `drive`; X4 needs `bigquery`) | ✅ fire-prep validation PASS 2026-06-04; A4-L1 patch adds Drive scope in `A4-00`, while the P2 scaffold remains BigQuery-only by design | `active/verification/a4-fire-prep-validation-2026-06-04.json`; `active/verification/a4-l1-final-workflow-build-2026-06-04.json` |
| 18 | SA IAM supports `bigquery.tables.get` + `bigquery.jobs.create` + `bigquery.dataEditor` on `high-bee-492616-f4.single_brain_audit` (for quarantine + reachability_audit writes) | ✅ fire-prep validation PASS 2026-06-04 for target tables/get and explicitly named scratch lifecycle; no A4-L1 BigQuery DML ran | `active/verification/a4-fire-prep-validation-2026-06-04.json`; `active/verification/a4-l1-final-workflow-build-2026-06-04.json` |
| 19 | Pinecone index `caio-engagements-transcripts` namespace exists + DataPlaneEditor cred `pinecone-n8n-rw-2` (`dLsCvbOR6ZiiYtsR`) usable | ✅ RE-PROVEN 2026-05-31 — namespace exists and n8n-managed credential can upsert/fetch/immediate-query/delayed-query/delete/post-delete a synthetic vector. Metadata filter by unindexed synthetic `probe_id` is invalid and must not be used as A4 fire-readiness evidence. | `active/verification/a3-pinecone-namespace-init-2026-05-28-160543.json`; `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`; `active/verification/preflight-receipts-A4-velvet-harbor-falcon-2026-05-30-064651.json`; `active/verification/a4-pinecone-query-reconciliation-reproof-2026-05-31-20260531070828.json` |
| 20 | Pinecone QPS headroom measured + documented (LU2 closure) | ✅ MOOT-BY-SIZING for current reclaim corpus; keep lightweight smoke at fire-prep | `active/verification/a4-bucketb-probes-2026-05-27.json` |
| 21 | OpenAI rate-limit tier probed + documented (LU1 closure); X5 + S2 embedding writes within ceiling | ✅ MOOT-BY-SIZING for current reclaim corpus; keep one-token embedding smoke at fire-prep | `active/verification/a4-bucketb-probes-2026-05-27.json` |
| 22 | Drive API quota baseline measured + documented (LU3 closure) — backfill bulk-probe interaction with WF-11 concurrent forward-ingest load | ⏳ DEFERRED low-risk fire-time check; 35-row corpus implies ~35s files.get sweep | `active/verification/a4-bucketb-probes-2026-05-27.json` |
| 23 | `validate_node` R3 gate against every new node (>=12 nodes expected) returns no BLOCKER | ✅ A4-L1 R3 PASS_WITH_WARNINGS 2026-06-04; validate_node/tools_documentation passed representative final node patterns, `validateOnly` returned `valid=true`, and post-apply workflow validation returned `valid=true` / `errorCount=0`. 2026-06-04 A4-L2 then stopped pre-fire: the final workflow lacks the clone no-write synthetic harness and no auxiliary cleanup helper was authorized. Runtime mode routing through the final workflow, token mint viability on the final workflow, real Drive transcript hydration, BQ/Pinecone writes, and real X7 count reconciliation remain unproven. | `active/verification/r3-validate-node-velvet-harbor-falcon-2026-06-04.json`; `active/verification/a4-l1-final-workflow-build-2026-06-04.json`; `active/verification/synthetic-fires-velvet-harbor-falcon-2026-06-04.json`; prior clone receipts listed below |
| 24 | `n8n_list_workflows` confirms NO existing workflow has name matching `wf-verbatim-backfill*` (target-existence-probe per ADR-0006 §Decision 1) | ✅ PASS before A4-L1 create: 132 workflows / zero matches; after A4-L1 create: exactly one final inactive workflow, `PUwt5g6Vu1O1lWKS` / `wf-verbatim-backfill-2026-06-04` | `active/verification/a4-l1-final-workflow-build-2026-06-04.json` |
| 25 | errorWorkflow coverage extended to the new workflow ID (Stage 1b dependency per Path D context) | ⏳ TO APPLY post-Step-8 (set `errorWorkflow` field on activate) | CLAUDE.md `## Single Brain Operations` §"Health-monitoring ground truth" |
| 26 | U10 Hermes citation-resolver — INFORMATIONAL dependency (S4 reclaim sub-mode writes to resolver-map; if U10 not yet applied, S4 lands as no-op with `hermes_resolver_status=deferred` flag) | ⏳ deferred — S4 graceful-degradation path coded per Step 4 Bundle 3 | [reports/hermes-citation-surface-migration-spec.md](hermes-citation-surface-migration-spec.md) (per parent apply-plan §"Pre-Wave-A already-authored") |

**Apply does NOT fire until row 14 flips ✅** AND explicit live A4 fire/apply authorization exists. Rows 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 23, and 24 now have current satisfaction evidence above, KI-15 DPP/P0-preempt disposition is resolved by ADR-0010, and historical `client_slug` populate-pass runtime evidence is closed as a Path A zero-write no-op. A4-L1 final inactive build is PASS, but A4 remains NO-GO for runtime/live fire because A4-L2 was blocked pre-fire and A4-L3/L4 are not authorized or proven. Row 25 is post-activation. Row 26 is graceful-degradable (S4 no-ops if U10 absent).

**Chained-dependency note**: A4 has the longest dependency chain in Wave A. As of 2026-06-04, S1, Round 5, A1, A2, A3, targeted Pinecone query reconciliation, KI-15 DPP/P0-preempt disposition, BigQuery auth/count probing, canonical authz table placement/existence, Path A historical `client_slug` no-op runtime evidence, bounded A4 fire-prep validation, and A4-L1 final inactive workflow build no longer block the next synthetic gate. A4-L2 authorization was granted but blocked pre-fire by the final-workflow synthetic harness/cleanup gap. The minimum critical path is now `reports/a4-live-fire-apply-decision-packet-2026-06-04.md` A4-L2a inactive final harness hardening authorization, then a separate retry of A4-L2 synthetic runtime validation, then later A4-L3/L4 loopbacks as evidence lands. Operator must understand: A4-L1 built the inactive workflow, but fire-day is still blocked.

### 2026-05-29 A4 prep disposition: historical `client_slug` populate-pass

A4 Bucket-B probes proved that existing promoted summary vectors in `caio-engagements` lack `client_slug`. A4 reclaim can write `client_slug` on NEW verbatim chunks, but it does not repair EXISTING summary vectors. Treat that repair as a **standalone populate-pass**, not hidden inside `WF-Verbatim-Backfill`.

Boundary for the populate-pass:

- **Scope first pass:** ledger-promoted Meet records only (`processing_status='promoted' AND recording_file_id IS NOT NULL`), confirmed 2026-06-02 as 35 ledger rows / 18 distinct conferences / 35 ledger Pinecone refs by `active/verification/client-slug-populate-pass-no-write-preview-2026-06-02-20260602190500.json`.
- **Not in first pass:** blind mutation of the full 1235-vector `caio-engagements` namespace; non-ledger/non-Meet records need a separate source-of-truth decision.
- **Source of truth:** resolve `conference_id` to `client_slug` through `client_scope_assignments`; if the grant came from Hermes, it must be represented as `hermes_authorization.client_slug` feeding `client_scope_assignments.assignment_source='hermes_authorization'`.
- **No inferred slug:** organizer domain, participant email, folder name, or `owning_department` are not valid K2 authz facts.
- **Failure posture:** records without exactly one active `client_scope_assignments` row are skipped into a receipt bucket for operator/counsel disposition; do not synthesize metadata.
- **Hermes gate:** Hermes Phase 1 stays NO-GO until the populate-pass has its own receipt and U8b `pinecone_k2_client` fixtures prove denied/allowed behavior for historical records.

2026-06-02 read-only preview update:

- Interactive BigQuery auth and the bounded pre-existing SA-JWT read-only helper smoke are healthy (`active/verification/bq-readonly-sa-jwt-helper-smoke-2026-06-02-184428.json`; workflow `HCzIDsDc6gW9Q2AK`, execution `95061`, fixed Gould lookup only).
- Bounded Pinecone fetch returned 32 unique target vectors; all 32 lack `client_slug`; 3 ledger refs point to one missing duplicated target ID and are excluded until reconciled.
- The preview remains `BLOCKED`, not green: `high-bee-492616-f4.single_brain_audit.client_scope_assignments` and `high-bee-492616-f4.single_brain_audit.hermes_authorization` are missing, so canonical skip buckets and Hermes-origin normalization cannot be computed. No write-authorized proof is authorized.

2026-06-04 no-write refresh update:

- Receipt `active/verification/client-slug-populate-pass-no-write-refresh-2026-06-04-20260604024940.json` is `overall_verdict="PASS"` for the no-write preview prerequisite only.
- Candidate corpus is now 36 ledger refs / 18 distinct conferences; bounded Pinecone fetch requested 34 unique vector IDs, returned 33, and all 33 still lack `client_slug`.
- `client_scope_assignments`, `hermes_authorization`, and `hermes_conference_visibility` now exist but have zero rows. All 33 returned in-scope vectors classify as `skip_no_assignment`; zero vectors would populate if a write proof ran against this state.
- K2 fixture replay passed, including `skip_ambiguous_assignment` and raw-Hermes-without-CSA denial.
- No write-authorized populate-pass, A4 fire, Hermes Phase 1 retrieval, BigQuery DDL/DML, or Pinecone metadata write is authorized by this preview.

2026-06-04 Path A no-op runtime proof:

- Receipt `active/verification/client-slug-populate-pass-runtime-2026-06-04.json` returned `overall_verdict="PASS"` for the no-assignment/no-op disposition.
- Helper `aSJq7jqX4iEUOKI8` was reused, validateOnly activation passed, one guarded HTTP 200 webhook fire ran, and the final workflow state was inactive with zero saved executions.
- Runtime counts matched the no-write preview: 36 ledger refs, 34 unique vector IDs requested, 33 returned, all 33 missing `client_slug`, 33 `skip_no_assignment`, and zero would-populate vectors.
- `pinecone_metadata_write_count=0`; no BigQuery DDL/DML, A4 fire, Hermes production retrieval, Drive mutation, or Slack mutation occurred.
- This closes the populate-pass runtime evidence/disposition as Path A. It does not repair historical summary vectors or authorize live A4 apply.

2026-06-04 A4 fire-prep validation packet:

- `reports/a4-fire-prep-validation-boundary-2026-06-04.md` defined the next safe A4 boundary after Path A and now records the completed PASS receipt.
- The packet was later exactly authorized and executed as a bounded helper lifecycle.
- Receipt `active/verification/a4-fire-prep-validation-2026-06-04.json` returned `overall_verdict="PASS"`: temporary helper `g3v4h5DYPkal86K6` ended inactive with zero saved execution records; the validation clone `QL6Ey3GVzywrpwCO` stayed inactive; zero final `wf-verbatim-backfill*` workflows existed across the workflow listing; BigQuery scratch tables were created/insert-counted/dropped and cleanup-confirmed; Drive/OpenAI/Pinecone smokes passed; ADR-0010 predicate matched.
- It does not authorize live A4 apply, final `wf-verbatim-backfill*` workflow creation or activation, cron enablement, real conference ingest, Hermes production retrieval, or historical `client_slug` populate-pass writes.

2026-06-04 A4-L1 final inactive workflow build:

- The operator explicitly authorized A4-L1 only: final workflow build/inactive validation under `reports/a4-live-fire-apply-decision-packet-2026-06-04.md` A4-L1 and this plan's Steps 1a through 6.
- Receipt `active/verification/a4-l1-final-workflow-build-2026-06-04.json` returned `overall_verdict="PASS_WITH_WARNINGS"` and created final workflow `PUwt5g6Vu1O1lWKS` named `wf-verbatim-backfill-2026-06-04`.
- The pre-create n8n collision check covered 132 workflows over 2 pages and found zero `wf-verbatim-backfill*` matches. The post-create check covered 133 workflows and found exactly one final match: the inactive final workflow.
- The final workflow was cloned from scaffold `9HBb8qpLat1hdVnL`, restored to a true scaffold-body baseline, patched with the A4 graph after green `validateOnly`, and left inactive with success/error/manual execution saving disabled.
- R3 receipt `active/verification/r3-validate-node-velvet-harbor-falcon-2026-06-04.json` passed for the validated node patterns. Post-apply workflow validation returned `valid=true`, `errorCount=0`, `warningCount=22`, `nodeCount=20`, `triggerNodes=3`, and `invalidConnections=0`.
- The final workflow has zero execution records. No workflow activation, webhook fire, cron enablement, real conference ingest, BigQuery DML, Pinecone write/delete, Drive content read or mutation, Slack mutation, Hermes retrieval, or populate-pass write occurred.
- This does not prove runtime behavior. A4-L2 must be separately authorized for synthetic `single`, `batch`, and `reclaim_historical` fires before any real A4 fire can be considered.

2026-06-04 A4-L2 pre-fire block:

- The operator explicitly authorized A4-L2 synthetic runtime validation for final workflow `PUwt5g6Vu1O1lWKS`.
- Receipt `active/verification/synthetic-fires-velvet-harbor-falcon-2026-06-04.json` returned `overall_verdict="BLOCKED_PRE_FIRE"`.
- The fail-closed blocker: the final workflow does not contain the previously proven validation-clone no-write harness. `X1 - Fetch Verbatim Transcript Doc` remains a Drive HTTP Request node; X4/X5/X6 remain true BigQuery/OpenAI/Pinecone runtime calls; and no final-workflow cleanup branch or authorized auxiliary cleanup helper exists for true substrate-write synthetic artifacts.
- No workflow activation, webhook fire, cron enablement, BigQuery DML, Pinecone write/delete, Drive content read/mutation, Slack mutation, Hermes retrieval, or populate-pass write occurred.
- Next minimum boundary is A4-L2a inactive final harness hardening (validateOnly, apply only if green, final inactive), then a separately authorized A4-L2 synthetic runtime retry.

### 2026-05-29 A4 clone-baseline validation

Clone-only prep has started, but this is **not** A4 fire-readiness. Receipt: `active/verification/velvet-harbor-falcon-clone-validation-2026-05-29-171543.json`.

- Final production workflow name probe remains clean: zero `wf-verbatim-backfill*` workflows existed after the validation pass.
- Inactive validation clone `QL6Ey3GVzywrpwCO` (`velvet-harbor-falcon-A4-clone-validation-20260529-091226`) was created from scaffold `9HBb8qpLat1hdVnL`, kept inactive, and never executed.
- Static validation of the exact scaffold clone first failed on the Webhook `responseNode` / `onError=continueRegularOutput` requirement. The fix was applied to the inactive validation clone only; validation then returned `valid=true`, `errorCount=0`, `warningCount=6`.
- Live WF-11 A3 source pattern probe found X0-X7 present and active, with X0 still carrying the source-context contract (`verbatim_doc_id`, `client_scope_assignments`, `hermes_authorization`, `client_slug`) and X4-X6 still using the HTTP Request v4.4 JSON-body pattern.
- Superseded baseline blocker: production-code parity for the R3 manifest and fresh A4 fire-prep receipts were still open at this 2026-05-29 point. The 2026-06-04 A4 fire-prep validation receipt is now PASS; historical `client_slug` populate-pass disposition is closed as Path A zero-write no-op; KI-15 DPP/P0-preempt disposition is closed by ADR-0010. Live A4 fire still requires separate explicit authorization.

### 2026-05-29 A4 R3 clone-only validateOnly pass

Receipt: `active/verification/velvet-harbor-falcon-r3-validateonly-2026-05-29-175022.json`.

- `tools_documentation` was checked for `n8n_update_partial_workflow` and `validate_node`.
- `validate_node` returned no blocker errors for the planned Code, HTTP Request, Switch, Schedule Trigger, and Respond-to-Webhook node shapes. The OpenAI HTTP pattern carried one expected static warning about authentication; the manifest supplies the Authorization header through n8n vars at runtime.
- The operation manifest was dry-run only against inactive clone `QL6Ey3GVzywrpwCO`; result: `valid=true`, `operationsToApply=42`.
- Manifest shape: 1 connection removal, 3 existing scaffold-node updates, 17 added nodes, and 21 added connections. It covers disabled hourly/P0 schedules, explicit `single` / `batch` / `reclaim_historical` mode dispatch, U9 S1-S5, and X0-X7.
- Guardrails held after dry-run: clone remained inactive, clone execution count remained zero, and no final workflow name matching `wf-verbatim-backfill*` existed across 124 workflows.
- This is still not runtime evidence. No clone activation, no clone execution, no BQ/Pinecone/Drive/OpenAI write, no A4 `sb-preflight-receipts`, no live A4 apply, and no historical `client_slug` populate-pass write occurred.

### 2026-05-29 A4 inactive clone patch

Receipt: `active/verification/velvet-harbor-falcon-inactive-clone-patch-2026-05-29-180714.json`.

- The previously validated 42-operation manifest was applied to inactive clone `QL6Ey3GVzywrpwCO`; result: saved, `operationsApplied=42`, `nodeCount=20`, `active=false`.
- A 7-operation warning-fix patch then removed unsupported optional chaining from n8n expressions, upgraded Webhook/Respond node type versions, set Switch error handling metadata, and set `alwaysOutputData` on X1/X5.
- Post-patch workflow validation returned `valid=true`, `errorCount=0`, `warningCount=14`, `invalidConnections=0`, `expressionsValidated=15`.
- Guardrails held: clone remained inactive, execution count remained zero, and final workflow name probe still found zero `wf-verbatim-backfill*` workflows across 124 workflows.
- Synthetic fires did not run. `tools_documentation("n8n_test_workflow")` states all trigger types require the workflow to be ACTIVE, and the current A4 stop line still forbids clone activation without separate authorization.
- Next authorization, if desired: temporary activation of clone `QL6Ey3GVzywrpwCO` solely for bounded synthetic fires of `single`, `batch`, and `reclaim_historical` against scrubbed fixtures, with immediate deactivation and receipt capture. This still would not authorize live A4 apply or the historical `client_slug` populate-pass write.

### 2026-05-29 A4 bounded clone synthetic fires

Receipt: `active/verification/velvet-harbor-falcon-synthetic-fires-2026-05-29-190553.json`.

- The operator authorized temporary activation of validation clone `QL6Ey3GVzywrpwCO`; the clone was activated, fired through `single`, `batch`, and `reclaim_historical`, then deactivated. Final state: `active=false`, workflow validation `valid=true`, `errorCount=0`, `warningCount=14`.
- Final execution IDs: `78405` (`single`, 14 nodes), `78408` (`batch`, 18 nodes), `78412` (`reclaim_historical`, 17 nodes). All returned HTTP 200 and n8n execution status `success`.
- Runtime findings: `$helpers.httpRequest` failed in the first probe fire (`78404`); `helpers.httpRequest` is the empirically valid Code-node binding in this n8n environment. Webhook payload mode fields arrive under `body`, so A4-00 must read body/query/top-level fields.
- What is proven: temporary activation/deactivation, webhook reachability, body-mode parsing, SA-JWT token mint, three-mode dispatch, explicit `client_scope_assignments` / `hermes_authorization.client_slug` source-context propagation, X0-X7 continuation, S4/S5 terminal continuation, and scrubbed webhook responses.
- What is not proven: real Drive transcript hydration, non-empty chunk production, BigQuery `conference_transcripts` merge writes, Pinecone vector upserts, or X7 BQ/Pinecone count reconciliation. Responses were `ok=false`, `reconciliation_state=pending_validateOnly`, and `chunk_ids=[]`.
- Security finding: the clone had been saving successful execution data and the token-mint node output includes downstream OAuth access tokens. The receipt is scrubbed and the inactive clone is now patched with `saveDataSuccessExecution=none` for future fires. At the time, existing n8n execution records `78405`, `78408`, and `78412` awaited separate cleanup authorization; they were later deleted under the 2026-05-30 cleanup/fire-prep gate receipt.
- Guardrails held: no live A4 apply, no final `wf-verbatim-backfill*` workflow, no cron enablement, no historical `client_slug` populate-pass write, and no Hermes production work.

### 2026-05-30 A4 inactive clone harness hardening

Receipt: `active/verification/velvet-harbor-falcon-clone-harness-hardening-2026-05-30-003315.json`.

- The inactive validation clone `QL6Ey3GVzywrpwCO` was patched for a future no-write fixture-text runtime proof. The clone remained inactive, no execution ran, and no BigQuery/Pinecone/Drive/OpenAI/Slack runtime call occurred.
- Workflow settings now disable success/error/manual execution-data saving for the clone. A4-00 defaults `synthetic_fixture=true` runs to `no_write=true`, can skip token minting, and stores optional minted tokens behind a short `token_ref` instead of normal item JSON fields.
- X0-X2 now accept fixture-text synthetic transcript input; X4, X5, and X6 skip BQ/OpenAI/Pinecone calls in no-write mode while carrying deterministic counts; X7 can return `green_no_write_fixture` when non-empty chunks and no-write counts align.
- A4-S5 deletes any token cache entry after terminal receipt construction, and A4-99 returns only scrubbed status/count fields. It does not return raw tokens or transcript text.
- Post-hardening workflow validation returned `valid=true`, `errorCount=0`, `warningCount=20`, `invalidConnections=0`. The remaining warnings are static Code-node/helper warnings, not a fire-readiness claim.
- Existing prior execution records `78405`, `78408`, and `78412` were later deleted under separate cleanup authorization; see the 2026-05-30 cleanup/fire-prep gate receipt below.
- This is still not A4 fire-readiness. No post-hardening clone fire has proven non-empty chunk IDs, no real Drive transcript hydration occurred, no BQ/Pinecone write occurred, and no final `wf-verbatim-backfill*` workflow exists.

The separately authorized no-write synthetic-fire gate is now complete; see the 2026-05-30 receipt below. This still does not authorize live A4 apply or the historical `client_slug` populate-pass write.

### 2026-05-30 A4 no-write synthetic green

Receipt: `active/verification/velvet-harbor-falcon-no-write-synthetic-fires-2026-05-30-004726.json`.

- The operator separately authorized temporary activation of validation clone `QL6Ey3GVzywrpwCO` for no-write synthetic fires only. Before activation, A4-S1 was patched from a BigQuery HTTP node to a Code-node no-write inventory shim so `batch` and `reclaim_historical` would not make a BigQuery inventory read in the no-write harness.
- The clone was activated, fired via webhook for `single`, `batch`, and `reclaim_historical`, then deactivated. Final state: `active=false`, workflow validation `valid=true`, `errorCount=0`, `warningCount=21`.
- All three fires returned HTTP 200, `ok=true`, `no_write=true`, `synthetic_fixture=true`, `reconciliation_state=green_no_write_fixture`, non-empty `chunk_ids`, `token_fields_in_response=false`, and `bq_count == pinecone_count == chunk_count == 1`.
- The 2026-05-30 no-write fires did not persist new n8n execution records because success execution-data saving is disabled. The post-fire execution list still showed only the older saved records `78404`, `78405`, `78408`, and `78412`.
- What is now proven: no-write non-empty chunk production, scrubbed webhook response shape, explicit `client_scope_assignments` / `hermes_authorization.client_slug` propagation through the clone harness, and green fixture count reconciliation across all three modes.
- What is still not proven: real Drive transcript hydration, BQ reads/writes for A4 fire-prep, OpenAI embedding calls, Pinecone vector upserts, real BQ/Pinecone count reconciliation, A4 `sb-preflight-receipts`, final workflow creation, live A4 apply, historical `client_slug` populate-pass, or Hermes Phase 1 production readiness.
- Existing prior execution records `78405`, `78408`, and `78412` were later deleted under separate cleanup authorization; see the 2026-05-30 cleanup/fire-prep gate receipt below.

### 2026-05-30 A4 cleanup and fire-prep gate

Receipt: `active/verification/velvet-harbor-falcon-cleanup-and-fire-prep-gate-2026-05-30-062517.json`.

- The operator separately authorized sequential cleanup deletion for prior saved execution records `78405`, `78408`, and `78412`. Each belonged to validation clone `QL6Ey3GVzywrpwCO`, was deleted via the n8n direct API, and returned HTTP 404 after deletion.
- The same receipt starts A4 fire-prep/design-gate evidence without crossing into live apply: clone `QL6Ey3GVzywrpwCO` remains inactive with `saveDataSuccessExecution=none`, `saveDataErrorExecution=none`, and `saveManualExecutions=false`; WF-11 still has all X1-X7 nodes; no final `wf-verbatim-backfill*` workflow exists; Pinecone namespace `caio-engagements-transcripts` is reachable.
- Remaining fire-prep blockers: fresh BQ tables.get through the SA-JWT helper path, n8n-managed Pinecone write-smoke, Drive `files.get` smoke for `teams@chiefaiofficer.com` and `joshdelos@chiefaiofficer.com`, OpenAI embedding smoke, full A4 `sb-preflight-receipts`, and explicit operator acceptance that A4 can proceed with the Path A no-op populate-pass disposition. KI-15 is closed by ADR-0010.

Superseded next move: the 2026-06-04 bounded A4 fire-prep validation receipt passed at `active/verification/a4-fire-prep-validation-2026-06-04.json`. A4 remains NO-GO for live fire until a separate explicit A4 fire/apply authorization exists; KI-15 is already closed by ADR-0010.

### 2026-05-30 A4 temporary preflight probe

Receipt: `active/verification/preflight-receipts-A4-velvet-harbor-falcon-2026-05-30-064651.json`.

- A temporary n8n workflow `YXkeyATMOklPcRvw` (`A4-Preflight-Completion-Probe (20260530064626, temporary one-shot)`) was created, activated, fired once, deactivated, and deleted. It used `saveDataSuccessExecution=none`, `saveDataErrorExecution=none`, and `saveManualExecutions=false`; no saved execution cleanup was needed.
- Green surfaces: SA-JWT BigQuery token mint, Drive DWD `files.get` under both `teams@chiefaiofficer.com` and `joshdelos@chiefaiofficer.com`, OpenAI `text-embedding-3-small` embedding, BQ `tables.get` for A1/A2/A4 surfaces, and scratch create/insert/count/drop for `conference_transcripts`, `conference_transcripts_quarantine`, `conference_doc_reachability_audit`, and `pinecone_query_audit`.
- Pinecone result: target namespace `caio-engagements-transcripts` exists and the n8n-managed credential successfully upserted, fetched, deleted, and confirmed post-delete absence of the synthetic vector. The immediate query leg returned false, so the receipt verdict was FAIL and A4 fire-prep was blocked at this point.
- Guardrails held: no live A4 apply, no final `wf-verbatim-backfill*` workflow, no cron enablement, no historical `client_slug` populate-pass write, no Slack mutation, and no Hermes production work.

Superseded next move: this 2026-05-30 section was followed by the targeted Pinecone query-reconciliation reproof below. Do not proceed to live A4 apply until the standalone populate-pass disposition is closed and explicit fire authorization is given. KI-15 is resolved by ADR-0010.

### 2026-05-31 A4 Pinecone query-reconciliation reproof

Receipt: `active/verification/a4-pinecone-query-reconciliation-reproof-2026-05-31-20260531070828.json`.

- A temporary n8n workflow `9oJ4DEoZuzz6sghQ` (`A4-Pinecone-Query-Reproof (20260531070828, temporary one-shot)`) was created, activated, fired once, deactivated, and deleted. It used execution-data saving disabled; no saved execution cleanup was needed.
- Pinecone namespace `caio-engagements-transcripts` was tested through host `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io` and n8n credential `dLsCvbOR6ZiiYtsR`.
- Green surfaces: synthetic upsert, fetch, immediate unfiltered exact-vector query, 5s delayed query, delete request, and post-delete fetch/query cleanup. Receipt validator returned `PASS`.
- Diagnostic: filtering by synthetic `probe_id` returned Pinecone 400 because arbitrary probe metadata is not indexed; A4 should not treat unindexed metadata filters as required evidence.
- Guardrails held: no live A4 apply, no final `wf-verbatim-backfill*` workflow, no cron enablement, no historical `client_slug` populate-pass write, no Slack mutation, no transcript hydration, and no Hermes production work.

Superseded next move: the bounded A4 fire-prep validation authorization was granted and the PASS receipt is `active/verification/a4-fire-prep-validation-2026-06-04.json`. KI-15 DPP/P0-preempt disposition is green via ADR-0010. Do not proceed to live A4 apply until a new authorization explicitly names the live A4 fire/apply boundary and exclusions.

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

Minimum critical path as of 2026-06-01: `populate-pass disposition/runtime receipt → A4 fire-prep/apply decision`. A1 and A2 table states are now proven by receipts, Pinecone query reconciliation is re-proven, and KI-15 DPP/P0-preempt disposition is resolved by ADR-0010. If a later probe finds either table has drifted from the recorded schema, A4 halts. If A3 produces an X1-X7 pattern that mutates between A3-fire and A4-fire (e.g., post-fire patches to fix runtime issues), the X1-X7 patterns Bundle 2 clones MUST be re-sourced from the live WF-11 state (not from the U7 spec) at A4 Step 4.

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

### KI-15: DPP/P0-preempt discipline ADR disposition (U9 §Provenance flag)

Resolved 2026-06-01 by [ADR-0010](../docs/adr/0010-default-to-progress-p0-preempt-discipline.md). Disposition: U9 is the first concrete caller and A4 is the second concrete caller because A4 implements `reclaim_historical`, HYBRID priority, and P0-PREEMPT detector behavior. The Pre-build Gate Q3 2nd-asker threshold is satisfied; DPP/P0-preempt is now ADR-backed instead of spec-local.

A4 fire-prep must validate ADR-0010's narrow trigger exactly: `days_until_ttl < 7 AND error_class NOT IN ('counsel_review_pending','operator_flagged_non_us','drive_404')`. P0-PREEMPT changes cadence/priority only; it does not spawn additional n8n worker lanes.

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
8. **DPP/P0-preempt disposition**: KI-15 resolved by ADR-0010. Does Bundle 4 implement the narrow ADR trigger exactly, and does it avoid worker-pool expansion?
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
- DPP/P0-preempt discipline disposition (KI-15): resolved 2026-06-01 by ADR-0010. U9 is treated as the first concrete caller; A4 is the second concrete caller and must cite ADR-0010 at fire-prep.
