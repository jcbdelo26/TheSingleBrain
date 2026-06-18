# Services Inventory — Single Brain

_Generated: 2026-05-22 · bucket: services · scope: n8n + BQ + Pinecone + Drive + substrate docs_

## 1. Core paths

| Path | Purpose | Authority level |
|------|---------|-----------------|
| `docs/SingleBrain_Handoff_2026_05_19.md` | Latest session handoff — current-state reference | **truth-source** (live state) |
| `docs/SingleBrain_Handoff_2026_05_17.md` | Bundle Spec landing handoff (uncommitted in tree) | truth-source (superseded by 05-19 for live state) |
| `docs/SingleBrain_EOW_2026_05_15.md` | Week-ending 2026-05-15 EOW; next due 2026-05-22 | truth-source (weekly digest) |
| `docs/SingleBrain_Substrate_Charter_v0.md` | Canonical 4×2 substrate matrix; 13 sections | **truth-source** (Wave 1 W1.1; supersedes none) |
| `docs/SingleBrain_Implementation_Plan.md` | Implementation plan + Charter Appendix matrix cells | truth-source (project plan) |
| `docs/SingleBrain_DecisionActionTracker.md` | 17 active rows; deferral register; bi-weekly enforced via /sb-eow | **truth-source** (deferrals) |
| `docs/SingleBrain_SOP_Deviations.md` | 10 deviations on record (last #10 Stage-2 ratification 2026-05-15) | **truth-source** (compliance) |
| `docs/adr/` | ADR directory (lazy-created 2026-05-19); ADR-0001 = Pre-build Gate | truth-source (architectural decisions) |
| `reports/INDEX.md` | Rosetta — slug → purpose/type/status/supersession (92 indexed rows; 81 *.md on disk incl INDEX) | **truth-source** (reports inventory) |
| `reports/i-ll-be-attaching-you-sequential-meerkat.md` | Canonical Sentra Harmonization plan (§10/§12.4 G-A tracker) | truth-source (Wave plan) |
| `PLAN.md` (project root) | Bundle Specification v0 authoring brief (uncommitted; awaits Josh Decision Box) | derived (draft) |

## 2. n8n workflow surface

CRITICAL: doc-side only (no live MCP). IDs from handoff 2026-05-19 §"What's LIVE Right Now" + EOW 2026-05-15 §4.

| WF ID | Name | Status | Workflow ID | Last-known issue | Source doc |
|-------|------|--------|-------------|------------------|------------|
| WF-01 | GHL Ingestion | ✅ ACTIVE | `EZ9e4ZuLncqTLTu5` | None; 9 nodes; 30-min cadence | Handoff 2026-05-19 |
| WF-02 | Fathom Ingestion | ⚠️ INACTIVE | `1wiNkDF4oqGdta1T` | 17 nodes; DNS/webhook state unchanged; v5 summary-embed | EOW 2026-05-15 |
| WF-04 | Slack Ingestion | ✅ ACTIVE | `RaWkhRwhtTZMbXVq` | 11 nodes; sub-500ms fast-exit | EOW 2026-05-15 |
| WF-05 | Google Drive Ingestion | ✅ ACTIVE (skeleton) | `o9FijbLbVX6XhlOI` | 14 nodes; zero confirmed fires (Probe 6 ≥20d stale per EOW) | EOW 2026-05-15 |
| WF-05a | Drive Watch Renewal | ✅ ACTIVE | `GRix7k2qj14flbYq` | 5 nodes | EOW 2026-05-15 |
| WF-07 | Google Calendar Ingestion | ✅ ACTIVE | `gCsC7kluZeTg9bcL` | 13 nodes | EOW 2026-05-15 |
| WF-08 | Health Monitor (legacy) | ⛔ DEACTIVATED | `WduPGVEaqJrPr9ee` | Enumeration bug; deactivated 2026-04-30T18:24Z Path D Stage 1a | CLAUDE.md + EOW |
| WF-11 | Meet Recording Sync | ✅ ACTIVE | `IVkTrwmXcpuGDu6J` | 47 nodes; Round 5 + Path Z dedupe; G-A criterion 2 PENDING induced-test fire | Handoff 2026-05-19 |
| WF-11b-Promote | Per-client folder reads | ✅ ACTIVE | `90AxnfJckVb1X2Z1` | 18 nodes | EOW 2026-05-15 |
| WF-11b-Commands | Slack button → promote handler | ✅ ACTIVE | `NfLSIdqasBabiPWx` | 8 nodes; sig-verified | EOW 2026-05-15 |
| WF-12 | Calendar Event Watcher | ✅ ACTIVE | `DSp9WdWAKhxAL3gM` | 19 nodes; 3-min polling | Handoff 2026-05-19 |
| WF-BQ-Audit-Insert | BQ insert helper | ✅ ACTIVE | `bRGv8KZdBkSccllp` | 4 nodes; Fix C deferred (Tracker #2) | EOW 2026-05-15 |
| Error Receiver | Path D Stage 1a errorWorkflow target | ✅ ACTIVE | `2cAM8nV2jR2krrMN` | 3 nodes; 24h soak clean 2026-05-01 | CLAUDE.md |
| Round5-BQLookup-Probe | SA-JWT BQ-readonly registry probe | ✅ AVAILABLE | `HCzIDsDc6gW9Q2AK` | Last fire 2026-05-19T19:01Z exec 43985 PASS (stakeholder gate CLOSED) | Handoff 2026-05-19 |
| Krez-Registry-Insert-OneShot | Manual transcript ingest (Krez Phase 1) | ✅ SHIPPED 2026-05-07 | n/a (one-shot) | MEMORY: Krez Phase 1 complete; Fix B/C deferred | reports/krez-registry-insert-workflow-v5.md |
| Krez-Transcript-Summary-Ingest-OneShot | LLM-summary ingest path | ✅ SHIPPED 2026-05-07 | n/a (one-shot) | LIVE in caio-engagements (4 records under conf 53dd312108056fb1) | reports/krez-transcript-summary-ingest-workflow-v5.md |
| HumanInTheLoop registry insert | (Hermes-related; council-calls bundle) | ⛔ NOT YET BUILT | n/a | Blocks Hermes Phase-1 graduation per Handoff 2026-05-19 | PLAN.md (Bundle Spec) |

### Active-workflow short paragraphs

**WF-01 (GHL)** — Schedule trigger every 30 min; ingests GHL contacts → caio-engagements records keyed by contact. Path D Stage 1a errorWorkflow attached (`2cAM8nV2jR2krrMN`).

**WF-11 (Meet Recording Sync)** — 47-node workhorse. Schedule trigger every 30 min. Canonical Node 13 = `Node 13 - Route to Client Folder`; canonical row-builder = `BQ: Build ghl_matched Row`. Routing reasons enum (≥7 values) live in jsCode at Node 13: `path_z_metadata_only`, `matched_via_alias`, `matched_direct` (RARE; G-A criterion 2 hinges on first organic fire), `pending_classification`, `ghl_matched`, plus Round 5 additions. Downstream: BQ `conference_ledger` (one row per route), Pinecone `caio-engagements` (matched embeds) / `caio-pending-review` (unreviewed metadata), Slack `#ops-alerts` (PM-Review DM via Node 18b → Deviation #1), Drive teams@ root (Node 10) → per-client folder (Node 10b post-route). 100% green ticks across 5 consecutive 30-min windows 2026-05-18 14:00→16:00Z.

**WF-11b-Promote** — Per-client folder reads triggered by PM-Review Promote button click via WF-11b-Commands. Writes to `caio-engagements` namespace. 18 nodes.

**WF-12 (Calendar Event Watcher)** — 19 nodes, 3-min polling. Pre-WF-11 watcher; blocked early on the same DWD runtime failure pattern as WF-11.

**Error Receiver (Path D Stage 1a)** — `errorWorkflow` target for WF-01. NARROW coverage per CLAUDE.md: does NOT catch missed Schedule fires, self-handled `continueOnFail`, or staleness. Freshness Dashboard is separate workstream.

## 3. BigQuery substrate

Dataset: `single_brain_audit` (canonical per Charter §2.1).

| Table | Dataset | Purpose | Schema-stable? | Last schema change cited | Known constraints |
|-------|---------|---------|----------------|--------------------------|-------------------|
| `conference_ledger` | `single_brain_audit` | One row per meeting/route (precedent ledger; Charter §8) | Phase-1 baseline (20 cols) | Phase-1 + `recording_file_id` added; Layer-2 v1 (5 cols) NOT applied per probe 2026-05-14T10:52Z `xqBFGZMxfBkvh4M9` | Streaming inserts require explicit NOT NULL fields (CLAUDE.md gotcha); insertAll skips column DEFAULTs |
| `client_folder_registry` | `single_brain_audit` | Drive-folder routing key by domain_key (Round 5) | Stable since 2026-04-29 DROP+CREATE | Deviation #5 — schema migration 2026-04-29T17:55Z exec `wIeKDTDJxb6QiAmk`; keyed by `domain_key STRING NOT NULL` (was `client_id`) | 5 active CAIO domains; updated via Archive-Set-Manual workflow |
| `domain_alias` | `single_brain_audit` | Multi-domain → canonical domain_key lookup | Stable since 2026-04-29 | Deviation #5 introduced | Operator-managed |
| `state_transitions` | `single_brain_audit` | (W2.3) Entity-state evolution + parent_transition_id chain | NOT YET CREATED | Charter §4.2 gap; Wave 2.3 deferred | Primary Context-graph substrate primitive (missing) |
| `exception_registry` | `single_brain_audit` | (W2.6) FAILURE_FIRE / HUMAN_CORRECTION / WORKFLOW_CHANGE | NOT YET CREATED | Charter §8 + §2.1; Wave 2.6 deferred | Required for M7 contradiction-detection (≥4 wks data) |
| `lens_decisions` | `single_brain_audit` | (W2.5) Lift PM-Review / archive lens out of substrate | NOT YET CREATED | Charter §1.1 row "Action — Lens" | Wave 2.5 |
| `latency_observations` | `single_brain_audit` (view) | (W2.4) Time-from-utterance metrics | NOT YET CREATED | Charter §7.2 unblock-trigger | Data-driven event-driven-wakeup gate |
| `vw_conference_ledger_hermes` + `hermes_*` | `single_brain_audit` | Hermes (council-calls bundle) view + tables | NOT YET CREATED | Handoff 2026-05-19 dashboard row | Blocked on (a) fail-closed client_slug preflight (b) dedicated SA/DWD revocable from WF-11/WF-02 |
| `guardrail_receipts` | `single_brain_audit` (proposed) | BQ ingestion of receipt JSONs | DEFERRED | Charter §5.3 — wait for ~50+ organic rows | Receipts are filesystem artifacts today at `active/verification/preflight-receipts-*.json` |

## 4. Pinecone namespaces

Single index, multi-namespace pattern.

| Index | Namespace | Corpus type | Consumers |
|-------|-----------|-------------|-----------|
| (caio main index) | `caio-engagements` | Matched/promoted meeting content (transcripts, LLM summaries) | WF-11b-Promote (write), Surface_Agent/Manager/CEO/IC retrieval surfaces (read) |
| (caio main index) | `caio-pending-review` | Unreviewed metadata (pre-PM-Review approval) | WF-11 Node 18b (write), PM-Review reads via Slack-bridge |
| (caio main index) | `raw-events` (M4) | Ontology-agnostic substrate (decoupled from caio domain enums) | DEFERRED — Tracker #3 `m4-raw-events-pinecone-namespace`; unblock = second-vertical commitment |

Charter §1.1 finding: `caio-engagements` is **substrate-pretending** — its domain enums (`relationship/strategic/delivery/signal/build`) bake one vertical's lens into supposed-raw substrate. M4 namespace is the substrate-honest decoupling.

## 5. Drive governance

- **teams@ Drive role**: organizer-tier landing zone. Node 10 of WF-11 copies recording into teams@ root; downstream Node 10b moves into per-client folder. Path Z (Deviation #4) added IF-Teams-Organized short-circuit so non-teams@ organizers do not get Drive copies (metadata-only routing only).
- **Shared Drives in play**:
  - `0AP5Cm7984RIpUk9PVA` — Client Fulfillment Shared Drive. **OUTSIDE Charter §10.2 scope** per jazzy-dolphin feasibility (commit 21238b7). Ingest decision deferred via Tracker #18 `client-fulfillment-drive-ingest-deferred` (next review 2026-05-26).
  - "Single Brain — Raw" + "Single Brain — Promoted" — the only two Drives named as ingestion-scope per Charter §10.2.
- **Classify-then-promote pattern**: 2-namespace pattern (`caio-pending-review` → PM Promote click → `caio-engagements`). PM-Review-in-the-loop is a deliberate W3 design choice (Charter §3) — NOT a temporary scaffold. Default channel `#ops-alerts` (Deviation #1, 2026-04-16 override).
- **DWD scope list** (CLAUDE.md § Single Brain Operations, verified 2026-04-23): `admin.directory.user.readonly`, `calendar`, `calendar.events`, `calendar.events.readonly`, `meetings.space.created`, `meetings.space.readonly`, `meetings.space.settings`, `cloud-platform`, `openid`, `userinfo.email`, `drive` (full). NOT granted: `drive.readonly`, `drive.file`, `documents.readonly`, `docs`, `bigquery.readonly` (DWD — SA-IAM is different surface).
- **Folder-structure plan**: `reports/help-me-brainstorm-how-partitioned-rocket.md` — APPROVED 2026-04-27 post-/simplify cleanup; ships post-Phase-C; first action = P1 Node 14 short-circuit fix (`reports/p1-node14-shortcircuit-spec.md` SHIPPED 2026-04-28). Status: active.

## 6. Substrate docs inventory

| Filename | One-line purpose | Last-modified signal | Supersession |
|----------|------------------|---------------------|--------------|
| `SingleBrain_Substrate_Charter_v0.md` | 13-section 4×2 matrix; canonical axis | 2026-05-12 | v0 — none |
| `SingleBrain_Implementation_Plan.md` | Implementation plan + Charter Appendix | live | — |
| `SingleBrain_DecisionActionTracker.md` | 17 active deferral rows | 2026-05-15 (Tracker #18 added) | — |
| `SingleBrain_SOP_Deviations.md` | 10 deviations (#1 through #10) | 2026-05-15 (#10 Stage-2 ratification) | — |
| `SingleBrain_PreFlight_LiveSurface_Gate.md` | 9-receipt JSON audit spec | 2026-05-12 (W1.2) | — |
| `SingleBrain_Handoff_2026_05_19.md` | Current truth-source | 2026-05-19 | supersedes _05_17 |
| `SingleBrain_Handoff_2026_05_17.md` | Bundle Spec landing | 2026-05-17 (uncommitted) | superseded by _05_19 |
| `SingleBrain_Handoff_2026_05_14_*` (4 files) | jazzy-dolphin / architecture / overnight | 2026-05-14 | superseded by _05_17 then _05_19 |
| `SingleBrain_EOW_2026_05_15.md` | Week-ending digest | 2026-05-15 | next due 2026-05-22 |
| `SingleBrain_EOW_2026_05_01.md` / `_04_25.md` / `_04_18.md` / `Week1.md` | Prior EOW digests | various | additive (not superseded) |
| `SingleBrain_OperatorRunbook_2026-05-07.md` | Operator manual-fire runbook | 2026-05-07 | — |
| `SingleBrain_BigQuery_Schema_Step17.md` + `SingleBrain_BigQuery_Setup_Guide.md` | BQ schema setup | early | — |
| `SingleBrain_DWD_Scope_Audit.md` | DWD scope empirical audit | 2026-04-23 | — |
| `SingleBrain_WF07_Pivot_Step15.md` + `SingleBrain_WF12_*` (4 files) | WF-specific specs | various | — |
| `SingleBrain_WorkspaceEvents_Step18.md` | Workspace events spec | — | — |
| `SingleBrain_Phase0_Credential_Gate.md` | Phase 0 credential gate | early | — |
| `SingleBrain_PreLaunch_DriftGate_2026_04_20.md` | Pre-launch drift gate | 2026-04-20 | — |
| `SingleBrain_Production_Credential_Setup.md` + `SingleBrain_PEM_Rotation_Runbook.md` | Cred ops | — | — |
| `SingleBrain_Call_Storage_Access_Overview.md` + `SingleBrain_Admin_Data_Handling_Guide.md` | Stakeholder-facing | — | — |
| `Surface_CEO_v0.md` / `Surface_Manager_v0.md` / `Surface_IC_v0.md` / `Surface_Agent_v0.md` | 4 surface briefs (W1.5) | 2026-05-12 + 2026-05-14 SQL appendix | — |
| `SingleBrain_LIA_2026.md` | Legitimate-Interests Assessment | 2026 | — |
| `SingleBrain_Walkthrough.md` + `SingleBrain_NonTechnical_Setup_Guide.md` | Non-technical refs | — | — |
| `docs/adr/0001-pre-build-gate-design.md` | ADR-0001 Pre-build Gate 5-fork decision tree | 2026-05-19 | — |

## 7. reports/INDEX.md health

- **Total rows in INDEX.md table**: ~78 rows (per skim of "## Index" section; INDEX.md self-reports "69 rows" at line 99 but that comment is stale — pre-2026-05-19 additions).
- **Total `*.md` files on disk** (incl INDEX.md): 81 → 80 reports + INDEX itself.
- **Orphan files (on disk, not in INDEX)** per Handoff 2026-05-19 §8:
  - `proceed-with-ideal-decision-keen-plum.md` ← actually present in INDEX now? per Handoff 2026-05-19 it was flagged as needing addition; subsequent commit may have added. **Drift**.
  - `a-peer-in-chiefaioffcer-golden-brook.md` ← flagged orphan per Handoff 2026-05-19
  - `bundle-specification-v0-lessons.md` ← appears in INDEX line 19 (added); not orphan
  - `round5-induced-test-operator-runbook.md` ← present in `ls` (recent untracked per git status); NOT in INDEX → **orphan**
  - `_tmp_inventory_apps.md` + `_tmp_inventory_infrastructure.md` ← ignored prefix `_tmp_` (sibling inventories)
- **Stale rows (INDEX → no file on disk)**: per INDEX self-report `Stale rows = 0` (line 101). Not re-validated this run.
- **Status distribution** (sampled from Index table):
  - `active`: ~13 (incl. meerkat, jazzy-dolphin pair, golden-brook, gleaming-globe, memoized-herding-fern, wreath, metadata-only, round5-matched-direct, phase1-round5-amendment, marshmallow, concept-pack, concept-map, bundle-spec-lessons)
  - `shipped`: ~36 (the majority — completed plans + specs)
  - `superseded`: 3 (phase1-y-resolved-payload.STALE, clean-ownership-handoff-piano, track2-atomic-apply-spec, registry-bootstrap-outline)
  - `frozen`: ~6 (indexed-spinning-steele, cosmic-questing-sedgewick, quiet-ownership-lantern, splendid-journal pair, etc.)
  - `pre-stage`: ~6 (golden-brook, wave-2-w2-1-jscode-draft, wreath, metadata-only, boundary-followon-2, phase-2-atomic-prespec)
  - `abandoned`: 0

## 8. Dead code / dead plans

- **Superseded plans still on disk** (intentional per Convention "preserved for audit"):
  - `phase1-y-resolved-payload.STALE.json/.md` — explicit STALE infix; superseded by Path Z
  - `clean-ownership-handoff-piano.md` (Y-alt; superseded by steady-metadata-carousel Path Z)
  - `track2-atomic-apply-spec.md` (Y-strict; superseded — killed by V0-d probe)
  - `registry-bootstrap-outline.md` (superseded by write-a-skill-that-reflective-puddle pivot)
- **Frozen audit artifacts** (preserved for audit, no further work expected): `cosmic-questing-sedgewick`, `quiet-ownership-lantern`, `indexed-spinning-steele` (Phase 1 historical), 3 `-agent-*` round-output files
- **WF-08 references** — workflow deactivated 2026-04-30; archive pending Freshness Dashboard. References in older handoffs / Implementation Plan may still imply WF-08 as health-source — drift risk.
- **BQ tables in old reports never created**: `state_transitions`, `exception_registry`, `lens_decisions`, `latency_observations`, `vw_conference_ledger_hermes` + `hermes_*` — all referenced in plans/Charter but NOT yet created (Wave 2.x deferred).
- **PLAN.md (project root)** — Bundle Spec v0 authoring brief uncommitted in working tree per `git status` (2026-05-19 handoff §8 flags); also referenced as "still uncommitted" in handoff.

## 9. Known bugs / open incidents

Synthesized from CLAUDE.md § "n8n MCP Gotchas", SOP Deviations, Tracker, Handoff 2026-05-19:

1. **n8n executeWorkflow v1.2 auto-injection bug** (CLAUDE.md) — MCP creation injects `workflowInputs:{value:null}` silently breaking workflow lookup.
2. **n8n HTTP Request v4.4 JSON body serialization** (CLAUDE.md) — `body:{...}` shorthand with contentType json sends form-encoded; must use `specifyBody:"json"` + `jsonBody:"={\"k\":\"v\"}"`.
3. **BigQuery streaming insert ignores column DEFAULTs** (CLAUDE.md) — all NOT NULL fields must be explicit.
4. **R3 validate_node runtime-vs-static gap** (CLAUDE.md, empirically validated 2026-04-30) — `validate_node` accepts mode-dependent runtime contract violations as static-valid.
5. **WF-05 zero-fires** (EOW 2026-05-15 §4) — 14-node skeleton; "active" but zero confirmed fires per EOW 2026-04-25 baseline (now 20+ days stale).
6. **WF-02 INACTIVE** (EOW 2026-05-15 §4) — Fathom webhook DNS unresolved.
7. **G-A criterion 2 PENDING** (Handoff 2026-05-19) — `matched_direct` organic fire never observed; induced-test spec now production-state-accurate, awaiting operator fire.
8. **sb-eow Step 2.10 auto-detect probe broken for 7 days** (Handoff 2026-05-19) — stale node names + non-existent field/column since commit `4777632` 2026-05-12; **fixed in commit `fff1a27` 2026-05-19**. No false negatives suspected.
9. **Tracker open rows (status=pending)**: 17 rows; all `next_review_date = 2026-05-18` (overdue as of 2026-05-22) except #18 (2026-05-26).
10. **Fix B (WF-11b snake_case fallback)** + **Fix C (WF-BQ-Audit-Insert normalization)** — deferred, pending Josh authorization; Tracker #1 + #2.
11. **`.claude-code-security-review` gitlink** — mode 160000 without `.gitmodules` registration (Tracker #16).

## 10. Drift signals

Highest-value section. Each = 1 line + 2 citations.

1. **WF-11 node count drift** — Handoff 2026-05-19 §"What's LIVE" line 114 says `47 nodes` vs CLAUDE.md § "n8n MCP Gotchas" mentioning `Node 14a-IF FALSE dead-end bug FIXED` 2026-05-11 (recovery workflow `7FKIpNbe0EF2y1By`) — node count delta from prior 43→47 not re-stated in Implementation Plan.
2. **INDEX.md self-reports `69 rows` (line 99) but actual table has ~78 rows** — INDEX.md drift-detection self-report stale; per Handoff 2026-05-19 §8 orphan additions are pending. Citations: `reports/INDEX.md:99` vs `reports/INDEX.md` table rows 16–91.
3. **PLAN.md (Bundle Spec v0) status drift** — Handoff 2026-05-19 line 144 says "Josh Decision Box pending"; `git status` shows `M PLAN.md` (modified, not committed); MEMORY entry `Bundle Specification v0` (2026-05-17) says "operator-decision-ready". Citations: `git status` vs `MEMORY.md` entry.
4. **Charter §10.2 amendment status** — jazzy-dolphin lessons (Tracker #18) require Charter §10.2 amendment before any Client Fulfillment Drive ingest activates. Charter file unchanged. Citations: `reports/verify-and-provide-clarity-jazzy-dolphin-lessons.md` §6 vs `docs/SingleBrain_Substrate_Charter_v0.md` §10.2 (unmodified since 2026-05-12).
5. **Pre-build Gate substrate location** — MEMORY entry `Concept-Synthesis Chain Shipped + Pre-build Gate Live` (2026-05-19 PM) says Gate canonical in CLAUDE.md § Vocabulary; CLAUDE.md DOES contain the Vocabulary § Pre-build Gate block (verified in project instructions). `/sb-closeout` Phase 3 Priority-0 *should* read it at runtime — needs verification on next closeout run. Citations: `CLAUDE.md` § Vocabulary vs `.claude/skills/sb-closeout/SKILL.md` Phase 3.
6. **Round 5 induced-test spec drift CLOSED** — Handoff 2026-05-19 §"Session Work" commits `5f14f38`/`fff1a27`/`0a1e92c` reconciled spec ↔ production node names (`Node 13 - Route to Client Folder` + `BQ: Build ghl_matched Row`); prior drift was 7 days old. Citations: `reports/round5-matched-direct-induced-test.md` (post-amendment) vs `reports/phase1-cutover-spec-round5-amendment.md` (pre-amendment).
7. **G-A criterion 3 status conflict** — EOW 2026-05-15 §3 Scorecard initially reported "SLIPPED"; post-EOW addendum says "SATISFIED via Deviation #10 operator-authority 2026-05-15"; Handoff 2026-05-19 dashboard line 96 says "✅ SATISFIED". All three should be aligned now but Implementation Plan may not yet reflect §10 ratification. Citations: `docs/SingleBrain_EOW_2026_05_15.md:35` vs `docs/SingleBrain_Handoff_2026_05_19.md:96`.
8. **Registry probe staleness** — Handoff 2026-05-19 line 47 "last fire 2026-04-30T14:52Z (19d stale)" vs dashboard line 102 "Re-fired 2026-05-19T19:01Z exec 43985 ... STAKEHOLDER GATE CLOSED" — same handoff, two states; the later wins (gate closed). Confirms handoff was patched mid-document.
9. **Tracker rows all overdue** — 16 of 17 rows have `next_review_date: 2026-05-18`; today is 2026-05-22. Per Tracker §"Enforcement", `/sb-eow` should have blocked Friday 2026-05-22 EOW publication. EOW 2026-05-22 not yet generated. Citations: `docs/SingleBrain_DecisionActionTracker.md:57+` vs upcoming EOW expectation.
10. **WF-08 deactivation echo** — CLAUDE.md says WF-08 deactivated 2026-04-30, errorWorkflow is canonical surface; older reports (`indexed-spinning-steele`) still reference WF-08 health pattern. Citation: `CLAUDE.md` § "Health-monitoring ground truth" vs `reports/indexed-spinning-steele.md` (frozen).

## 11. Open questions for Stage 2 (meeting-recording mapping pipeline)

Codebase does NOT clarify these — PM Doc would close them:

1. **Which canonical organizer-email pattern triggers `matched_direct` vs `ghl_matched`?** Code shows Node 13 routes by `domain_key` derived from organizer + attendees, but the **deliberate intent** ("when should matched_direct fire?") vs the **mechanic** (routingReason enum) is not separated in any spec — only induced-test fires can map them empirically.
2. **What is the production contract between WF-11 and WF-11b-Promote when PM clicks Promote on a `caio-pending-review` record?** WF-11b-Promote has 18 nodes (per dashboard) but no spec doc — only handoff prose. What columns does it mutate in `conference_ledger`? Does it write a `state_transitions` row (which doesn't exist yet)?
3. **What is the recording-fileId reconciliation policy when Fathom returns a NEW fileId on a re-ingest?** `processedFiles` staticData dedup behavior is documented for the dedup *direction* but not the *forward direction* (what if Fathom legitimately replaces a recording?).
4. **Where does `client_slug` come from in non-Hermes routes?** Per MEMORY `client_slug is explicit authz fact (K2)`, production auth MUST come from explicit per-conference grant (`hermes_authorization.client_slug`). For WF-11 PM-Review routing TODAY (pre-Hermes), the implicit auth is via `domain_key` + `client_folder_registry` — what is the contract for the *transition window* until `hermes_authorization` table exists?
5. **What is the human-facing definition of "client meeting" that Patricia/Ramona use when deciding Promote vs Reject?** The Charter §3 says PM-Review is W3-aligned (human keeps agency), but the **PM's mental model** for the decision is not encoded — only the substrate that captures the click.
