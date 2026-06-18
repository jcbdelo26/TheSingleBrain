# Verify + Feasibility — Client Fulfillment Shared Drive ↔ Pinecone

**Date**: 2026-05-14
**Branch**: `feature/wf-11-meet-recording-sync`
**Asked by**: operator (Josh)
**Drive in question**: Client Fulfillment Shared Drive — folder ID `0AP5Cm7984RIpUk9PVA`
([drive.google.com/drive/u/1/folders/0AP5Cm7984RIpUk9PVA](https://drive.google.com/drive/u/1/folders/0AP5Cm7984RIpUk9PVA))

**Question 1 (verification)**: *Are we ingesting files from this Drive into Pinecone?* → **NO, bounded** (see Part 1).
**Question 2 (feasibility)**: *Is it possible?* → **YES, with a Phase 0 inventory probe gating Path A/B/C** (see Part 2).

This plan is the lean operator-decision surface. Load-bearing engineering insights from 7 review passes are preserved in [verify-and-provide-clarity-jazzy-dolphin-lessons.md](verify-and-provide-clarity-jazzy-dolphin-lessons.md). Path B Stage D deep architecture is intentionally NOT specced — it gets re-derived post-Phase-0 with concrete data, because much of it depends on Q4 modification velocity we don't have yet.

---

# Decision State (as of 2026-05-15)

> **Clarity refresh — for the question "are there current steps or plans for ingesting the Client Fulfillment Shared Drive (`0AP5Cm7984RIpUk9PVA`)?"**

### TL;DR

- **Ingesting now?** No. No live workflow reads this Drive. Confirmed by repo-state probes (Part 1); 6 live-surface probes (§"Verify Yourself") drafted but **NOT YET executed** — the bounded-NO has not been upgraded to high-confidence-NO.
- **Planned steps actively in flight?** No. Engagement was **explicitly deferred** by operator decision on 2026-05-15 (Path c), recorded as [Tracker Entry 18](../docs/SingleBrain_DecisionActionTracker.md#18-client-fulfillment-drive-ingest-deferred).
- **Why deferred?** Drive is OUTSIDE Charter §10.2 named ingestion scope (`Single Brain — Raw` + `Single Brain — Promoted` only). Per Charter §10.3, scope expansion requires Charter amendment, not silent extension. Operator has not yet named a business need that warrants amendment overhead during the active G-A/G-B/G-C gating chain.

### Governance posture

| Field | Value |
|---|---|
| Tracker entry | [#18 `client-fulfillment-drive-ingest-deferred`](../docs/SingleBrain_DecisionActionTracker.md#18-client-fulfillment-drive-ingest-deferred) |
| Status | `pending` (i.e. waiting for an unblock-trigger) |
| Owner | josh |
| Next bi-weekly review | **2026-05-26** (enforced via `/sb-eow` Step 2.10) |
| Escalation | auto-alert `#single-brain-ops-alerts` if `next_review_date` passes without status change |
| Originating plan | this file + [lessons appendix](verify-and-provide-clarity-jazzy-dolphin-lessons.md) |
| Charter invariant | [§10.2 named scope](../docs/SingleBrain_Substrate_Charter_v0.md) + §10.3 amendment rule (gate C5 below) |

### Unblock-trigger (either condition is sufficient)

The Tracker entry's `unblock_gate` is **disjunctive** — *either* clause flips status from `pending`:

1. **Business-need surfaces**: a specific client engagement requires Drive-content semantic search (e.g., a CAIO consulting deliverable that depends on querying historical Client Fulfillment SOPs, contracts, or reference material from Pinecone). The need must name the use case + the operator-validated value vs. cost.
2. **Gating-chain clears AND operator picks up explicitly**: G-A criteria 2+3 clear AND Stage 2 ratification lands AND operator explicitly authorizes the engagement (not auto-triggered by gate clearance — operator initiation required).

Today (2026-05-15 ~03:30 PKT) state vs. unblock-trigger #2:
- G-A criterion 1 ✅ SATISFIED (Deviation #9, 2026-05-13)
- G-A criterion 2 🔒 PENDING (induced-test spec ready: [round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md); Josh-authorized fire pending Friday daytime)
- G-A criterion 3 ✅ SATISFIED (Deviation #10, 2026-05-15)
- Stage 2 ratification ✅ SATISFIED (operator-authority closure via Deviation #10)
- **Net**: clause-2 partial (3/4 sub-conditions met); G-A criterion 2 induced-test PASS is the remaining gate. **But clause-2 alone is not the trigger — explicit operator initiation is also required.** Auto-resumption is intentionally NOT wired.

### What activation would look like (when/if unblock-trigger fires)

The plan's Recommended Sequence (Part 2 below) is the authoritative re-entry surface. Stages in order:

1. **Clear Charter gate C5** — operator amends Charter §10.2 to name the Drive OR justifies it as falling under existing scope. (Per Charter §10.3, amendment requires sentra-anchor + concrete business need + sign-off; not a tracker entry.)
2. **Phase 0 Inventory Probe** (~15 min, read-only) — clone Krez `s5EK6KbuTbh0zk5k`, strip side-effect nodes, fire against the Drive. Produces 4-question receipt: file count + bytes by MIME-tier, tier distribution, top-20 folder paths, modification velocity.
3. **Operator path selection** — Path A (one-shot backfill, ~3-6h), Path B (continuous ingest, reconciler-default ~20-30h or webhook-variant ~45-70h), Path C (hybrid). Default-recommended Alt-A + Alt-B + Alt-C variant combo drops Path B build to ~17-22h.
4. **Stage B/C/D execution** — per chosen path.

### Residual uncertainty (the 6 live-surface probes are still drafted but unrun)

Part 1's verdict is **bounded NO**, not **high-confidence NO**, because the 6 live-surface probes in §"Verify Yourself" below have NOT been executed (deferred by Path c — no urgency to upgrade certainty until an unblock-trigger fires). If a future session wants high-confidence-NO, the probe checklist is ready:

1. n8n active+inactive workflow inventory grep for `pinecone`/`drive`/`upsert`/`embed`/`caio-`/`0AP5Cm7984RIpUk9PVA`
2. n8n execution-log sweep 90d on every Pinecone-writer
3. Pinecone multi-key fetch across 3 namespaces with post-filter on `drive_id`/`file_id`/`parent_folder_id`/`source_url`/`source_workflow`/embedded-text
4. BigQuery `conference_ledger` sweep on `pinecone_record_ids LIKE 'gdrive_%'` OR `manual_%` OR regex on Drive ID
5. WF-11b-Promote (`90AxnfJckVb1X2Z1`) source-read inspection — confirm it reads only the 6 per-client recording destinations
6. WF-05 (`o9FijbLbVX6XhlOI`) fire-count sweep last 20 days — closes stale "zero fires per EOW 2026-04-25" claim

All 6 zero → bounded-NO upgrades to high-confidence-NO. Any hit → Part 1 invalidated; re-scope.

### Source-of-truth pointers (for future readers)

| What | Where |
|---|---|
| Operator decision history | [Tracker Entry 18](../docs/SingleBrain_DecisionActionTracker.md#18-client-fulfillment-drive-ingest-deferred) — primary governance record |
| EOW snapshot reflecting decision | [EOW 2026-05-15 §6 + §10](../docs/SingleBrain_EOW_2026_05_15.md) — Wave 1 closure + multi-week roadmap |
| Cross-handoff narrative | [Handoff 2026-05-14 overnight jazzy-dolphin simplified](../docs/SingleBrain_Handoff_2026_05_14_overnight_jazzy_dolphin_simplified.md) — supersedes the 3 prior 2026-05-14 handoffs |
| Engineering insights surviving any path | [lessons appendix](verify-and-provide-clarity-jazzy-dolphin-lessons.md) — 6 load-bearing patterns (idempotency keying, DWD/SA-IAM split, manifest, GC, dual-probe, Charter amendment rule) |
| Charter invariant | [Charter v0 §10.2 + §10.3](../docs/SingleBrain_Substrate_Charter_v0.md) — substrate scope + amendment rule |

### What is NOT happening

Explicit non-actions, listed so a future reader doesn't assume by absence:

- ❌ No live workflow is currently reading this Drive
- ❌ No scheduled job is queued to start reading it
- ❌ No claudex / co-validate / verification loop is currently in flight on the engagement
- ❌ The 6 live-surface probes have NOT been executed
- ❌ Phase 0 Inventory Probe has NOT been fired
- ❌ Charter §10.2 has NOT been amended
- ❌ The plan file (this document) is NOT scheduled for re-execution unless an unblock-trigger fires

---

# Part 1 — Verification

**Answer**: **NO EVIDENCE FOUND** in the repo-state probes below — bounded "no," not definitive. Run the 5 live-surface probes in §"Verify Yourself" to close to high-confidence-NO.

| Signal | Finding | Evidence |
|---|---|---|
| **Full-repo string search** | `0AP5Cm7984RIpUk9PVA` appears **zero times** in any file | `grep -rn` returns empty |
| **Live Pinecone writers (per handoff)** | WF-11 (Meet metadata) + WF-01 (GHL) + Krez one-shot (4 files, Krez folder only) — none crawl this Drive | [SingleBrain_Handoff_2026_05_14.md §"What's LIVE"](../docs/SingleBrain_Handoff_2026_05_14.md) |
| **WF-05 status** (`o9FijbLbVX6XhlOI`) | 14-node webhook-ready skeleton, activated but **zero fires** in EOW 2026-04-25 window; Drive credential `account 6` OAuth-expired; needs live re-verification (Probe 6 below) since EOW is 20 days stale | [SingleBrain_EOW_2026_04_25.md](../docs/SingleBrain_EOW_2026_04_25.md) + [Implementation_Plan §Week 3 + line 226](../docs/SingleBrain_Implementation_Plan.md#L173-L226) |

**Residual uncertainty** the repo-state probes don't close:
- A workflow could read this Drive via credential-scoped path (no hardcoded ID).
- A historical ingest could have been deactivated; Pinecone records may persist.
- WF-11b-Promote (active Pinecone writer per handoff line 93) — read-source not yet inspected.
- Ad-hoc MCP-based upserts leave no workflow trace.

The 6 live-surface probes in §"Verify Yourself" close all four.

---

# Part 2 — Feasibility

**Short answer**: YES via 3 architectural paths. Operator picks after Phase 0 inventory.

## Pre-conditions

| # | Pre-condition | How to verify | Failure mode |
|---|---|---|---|
| 1 | **`0AP5Cm7984RIpUk9PVA` is a Drive root vs folder ID** (`0A` prefix is ambiguous) | `drives.get` first; on 404, `files.get(supportsAllDrives=true)` | Wrong API surface used — folder requires parent-bounded `q="'<id>' in parents"` recursion, not `files.list(driveId=...)` |
| 2 | **`teams@chiefaiofficer.com` membership + capabilities** | `capabilities.canDownload=true`, `canListChildren=true`, `canReadDrive=true` (root) | Operator adds `teams@` as Content Manager — Drive owner only |
| 3 | **Admin DLP doesn't block API export** | Try `files.export` against one sample Google Doc — 403 `domainPolicy` = blocked | Workspace admin must allow API export for SA `teams@` |
| 4 | **Drive credential for Path B** | IP line 226: `account 6` OAuth expired | Reconnect OAuth OR use SA-JWT + HTTP Request `changes.watch` instead of n8n's GoogleDriveTrigger |
| 5 | **MIME-tier mix matches cost model** | Phase 0 Q2 (tier-1 Google native / tier-2 PDF Word text / tier-3 image audio video) | >30% tier-3 → transcription pre-stage needed; cost model invalid by >2x; re-scope |

## Auth Path Model (load-bearing — see lessons file §2)

Two distinct token paths in this stack — mixing them into one JWT mint causes 401 at token exchange:

- **Drive API**: DWD impersonating `teams@chiefaiofficer.com`, scope `drive` (full). NOT `drive.readonly` (not granted per CLAUDE.md).
- **BigQuery**: SA-IAM (no subject), scope `cloud-platform` or `bigquery.readonly`.
- **Pinecone / OpenAI**: n8n credentials, not JWT.

The recommended Phase 0 scaffold (Krez `s5EK6KbuTbh0zk5k`) already has both JWT-mint nodes pre-wired. The alternative scaffold `HCzIDsDc6gW9Q2AK` is SA-IAM only and requires auth-model swap for Drive use.

## Phase 0 — Drive Inventory Probe (~15 min, read-only)

**Output**: `active/verification/client-fulfillment-drive-inventory-<YYYY-MM-DD>.json` (sensitivity=restricted; 30-day retention; gitignored). Post-C4 ship, auto-indexed by `scripts/build-receipts-index.{ps1,sh}` into `active/verification/INDEX.tsv`.

**Procedure** (clone Krez `s5EK6KbuTbh0zk5k`, strip ALL side-effect nodes — keep only JWT-mint + Drive HTTP Request + JSON aggregator + file-write):

1. **Resolve scope_type**: `drives.get(0AP5Cm7984RIpUk9PVA)` → 200 means Drive root; 404 means folder, then `files.get(0A...)` returns its containing `driveId`. **Carry `scope_type = drive_root | folder_subtree` through every step.** When `scope_type=folder_subtree`, ingest MUST be bounded by `q="'<folderId>' in parents"` recursion — NEVER `files.list(driveId=...)` which would over-read the whole Drive.

2. **Inventory**: paginated `files.list` (must inspect both `nextPageToken` AND `incompleteSearch`); aggregate all pages; for folder_subtree, BFS recurse from `resolved_root_folder_id`.

3. **Folder graph reconstruction**: from aggregated list, filter `mimeType=folder`, build parent→child map, recurse from root to attach files to folder paths.

4. **Capability probe**: per-MIME-tier (up to 3 samples per tier) + per-folder-class (top-level + restricted-pattern), try `files.export` (Google native) or `files.get?alt=media` (binary) — record `http_status` + `error_reason` + `body_length` only (never retain body content).

**4 questions Phase 0 must answer**:
| Q | Output | Used for |
|---|---|---|
| Q1 | File count + total bytes by MIME-tier | Cost estimate |
| Q2 | MIME-tier distribution (tier-1/2/3) | Extraction routing |
| Q3 | Top-20 folder paths by file count | Matching architecture |
| Q4 | Modification velocity (90d + 7d) | Path A vs Path B choice |

**STOP conditions**:
- `drives.get` AND `files.get` both return 403/404 → operator adds `teams@` as Content Manager.
- `files.export` returns 403 `domainPolicy` for ≥20% of MIME × folder-class samples → operator engages Workspace admin.
- File count >50,000 → escalate to architecture review (bulk patterns differ).
- >30% tier-3 (video/audio) → transcription pre-stage needed; re-scope plan.
- Pre-existing records found for `drive_id=0AP5Cm7984RIpUk9PVA` (Receipt #8 RED-on-mutation 3-probe) → Part 1 verification missed a writer surface; re-run with broader probes.

**Pre-flight receipts** (Phase 0 = read-only, NOT subject to Stage-D production ceremony): Receipt #1 (cred smoke for BOTH JWTs) + Receipt #3 (`drives.get` 200) + Receipt #5 (clone validates with zero side-effect nodes).

## Path A — One-Shot Backfill (Krez-clone)

**Mechanics**: clone `s5EK6KbuTbh0zk5k`; iterate Phase 0 inventory; extract per MIME tier → LLM summarize OR direct embed → upsert to `caio-pending-review` namespace; PM review gate before promote to `caio-engagements` (or `caio-drive-content` per Alt-C below).

**Cost**: ~3-6h operator + `pm_review_hours(Q1)` at 7.5 min/file. Cloud cost dominated by embed ($0.10 per 1K files) + summarize ($0.30 per 1K) + transcription if tier-3 present.

**Gating**: Stage A (Phase 0 GREEN), Stage B (write to pending-review — Pinecone namespace exists; `account 6` not needed since SA-JWT path; RED-on-mutation 3-probe per H5; `errorWorkflow=2cAM8nV2jR2krrMN` per H9), Stage C (PM review per record; promotion).

**When right**: Q4 shows low modification velocity (Drive is mostly stable) OR you want to test the water before continuous ingest.

**Rollback**: batch-delete by `ingest_run_id` metadata filter.

## Path B — Continuous Ingest

**Default architecture**: scheduled reconciler (NOT webhook-driven) — periodic scan-and-diff of the Drive subtree against a `file_scope_state` manifest table. Simpler, more reliable, no channel renewal / webhook validation / cursor leases. Trade: loses sub-hour freshness (cadence = scheduled interval, typically 1h-24h).

**Webhook-driven alternative** (`changes.watch` + `WF-05a` integration for channel renewal): only worth the complexity if Phase 0 Q4 shows ≥50 changes/hour AND sub-hour freshness has business value. The full webhook architecture (cursor commit, lease + CAS, gap-backfill, deletion propagation) is re-derived post-Phase-0 IF this path is chosen — see lessons file §1-§4 for the load-bearing patterns.

### When Does The Discarded Architecture Resurface?

The deep Path B Stage D architecture (feature flags / lease lifecycle / observability contract / 6-phase canary / runbook / 5 BQ table DDLs) was discarded as speculation conditional on data we don't have. It resurfaces only when three independent conditions all hold:

| Layer | Trigger | Resurfaces |
|---|---|---|
| 1 | Path B chosen (vs Path A or Alt-C) | Q4 ≥ ~5 changes/week + freshness has business value |
| 2 | Webhook variant chosen (vs Alt-A reconciler) | Q4 ≥ ~50 changes/hour + sub-hour freshness needed |
| 3 | Full Round-3 SRE discipline warranted | Multi-tenant customer-visible query OR 24/7 paging posture OR regulated-data compliance |

**Quick decision matrix** (apply after Phase 0):
```
Q4 < 5 changes/week         → Path A; architecture never resurfaces
Q4 5-50 changes/hour        → Path B + Alt-A reconciler; ~30% resurfaces (manifest + GC + idempotency — all already in lessons file)
Q4 ≥ 50 changes/hour        → Path B + webhooks; consider regenerating ~50% of architecture
+ multi-tenant query + 24/7 → Full Round-3 discipline; full ~80 KB resurfaces
```

**Honest forecast for the Client Fulfillment Drive**: presumably stable client-docs surface (SOPs, contracts, reference) → low expected Q4 → Path A is the probable pick → **the discarded architecture probably never resurfaces for this Drive.** Future resurfacing is conditional on Single Brain acquiring a different target (high-velocity active working surface, external-API feed, regulated-data audit surface) — none of which are on the 2026-05-14 roadmap.

**Upstream blocker**: gate C5 (Charter §10.2 amendment) prevents Path B from firing for this Drive regardless of Q4 until the Charter amendment lands. So the resurfacing question is moot for this Drive until C5 resolves.

**Cost**: reconciler ~20-30h operator + ongoing PM review; webhook ~45-70h operator + ongoing PM review. Both add `pm_review_hours(Q1)` per cadence cycle.

**Gating**: Stage A + B + C (same as Path A) + Stage D (continuous-watch activation: `WF-05a` integration if webhook, manifest table apply if reconciler, 6-phase canary D.1 shadow → D.6 promote regardless of architecture).

**When right**: Q4 shows modification velocity (>5 changes/week) AND continuous freshness has business value.

## Path C — Hybrid (A now, B later)

Fire Path A this week for backfill, layer Path B on top after gating clears. Canonical record-ID `gdrive_<file_id>_chunk_<index>` is shared (no re-key needed at handoff seam). Cost: Path A + Path B summed. Worth it if Q4 shows "lots now AND growing."

## Architectural Alternatives (Codex Round-4 recommendations)

These are independent — pick any combination at Stage A→B decision:

- **Alt-A — Reconciler (replaces webhook-driven Path B)**: simpler, drops ~50% of ops surface. Loses sub-hour freshness. **Codex's recommended default for Path B.**
- **Alt-B — Sampled / rule-based PM review** (replaces per-file review): folder-level approve + 5% sample review. At 1000 files: 7h vs 125h per-file. Default per-file remains for restricted-sensitivity or low-confidence subsets.
- **Alt-C — Separate `caio-drive-content` namespace** (replaces shared `caio-engagements`): isolates Drive records; federation becomes a later workstream. Lower retrieval-regression risk; saves ~3-4h backwards-compat work.

**Simpler defaults stance**: Alt-A + Alt-B + Alt-C combined → Path B build drops to ~17-22h; PM review scales sub-linearly; no `caio-engagements` shape risk. **Calibrated to actual Single Brain operating style.** The webhook-driven + per-file + shared-namespace defaults are the staff-engineer-hardened option; both are valid.

## Operator Gates (Cross-Workstream, NOT Auto-Resolved)

| # | Gate | Source | Status |
|---|---|---|---|
| C1 | `client_folder_registry` + `domain_alias` consume-only (handoff H10) | [Evening handoff §6.5](../docs/SingleBrain_Handoff_2026_05_14_evening.md#L131) | Plan is consume-only; any addition requires Decision-Action Tracker entry first |
| C2 | Stage 2 ratification reschedule (default Mon 2026-05-18) | [Evening handoff §8](../docs/SingleBrain_Handoff_2026_05_14_evening.md#L194) | Pending operator |
| C3 | Wave 2 W2.1 calendar conflict (Path B D.4 phase overlaps W2.1 apply window) | [Evening handoff §6.4](../docs/SingleBrain_Handoff_2026_05_14_evening.md) | Sequencing decision at Stage A→B |
| C4 | Receiving-session pre-merge checklist (handoff §7.4) | [Evening handoff §7.4](../docs/SingleBrain_Handoff_2026_05_14_evening.md#L180) | Apply at execution time, layered atop plan's pre-flight receipts |
| **C5** | **Charter §10.2 scope amendment** — Client Fulfillment Drive is OUTSIDE the Charter's named ingestion scope (`Single Brain — Raw` + `Single Brain — Promoted`). Per Charter §10.3, scope expansion requires amendment, not tracker entry. | [Substrate Charter v0 §10.2](../docs/SingleBrain_Substrate_Charter_v0.md) | **Highest-priority gate — blocks ALL paths (A, B, C, and any Alt) until Charter is amended OR scope is justified.** |

## Recommended Sequence

```
STAGE A: Phase 0 Inventory Probe (read-only, operator-approved, ~15 min)
   │     Produces 4-question receipt + capability proof + scope_type
   ▼
OPERATOR DECISION: Path A / B / C  (informed by Q1 size, Q2 tier-mix, Q3 folder convention, Q4 velocity)
                   PLUS Alt-A/B/C selection (default: simpler stance = Alt-A + Alt-B + Alt-C)
   │
   ├── PATH A (one-shot backfill, ~3-6h + PM review) ──── STAGE B → STAGE C
   ├── PATH B (continuous, default reconciler) ─────────── STAGE B → STAGE C → STAGE D
   └── PATH C (hybrid) ────────────────────────────────── A first, B layered later
```

Gate clearance order: C5 (Charter amendment) before Stage A; C2 (Stage 2 reschedule) doesn't block ingest decision but affects operator bandwidth; C3 (W2.1 conflict) only matters for Path B D.4 sequencing.

---

# Verify Yourself — 6 Live-Surface Probes

Run before trusting the bounded-NO in Part 1. ~30 min total.

**Probe 1 — n8n active+inactive workflow inventory**:
```
mcp__n8n-direct__n8n_list_workflows()    # NO active filter
```
Grep results for `pinecone`, `drive`, `upsert`, `embed`, `caio-`, and `0AP5Cm7984RIpUk9PVA`. Inspect any match's jsCode. Pay specific attention to WF-11b-Promote (`90AxnfJckVb1X2Z1`).

**Probe 2 — n8n execution log sweep (90 days)**:
```
mcp__n8n-direct__n8n_executions(workflowId=<each Pinecone-writer>, lastDays=90)
```
Inspect inputs/outputs for `fileId` or `driveId` matching the Drive ID.

**Probe 3 — Pinecone multi-key fetch** across `caio-engagements` + `caio-pending-review` + `caio-unmatched` namespaces, top_k=1000, no filter, then post-filter client-side on `drive_id` / `file_id` / `parent_folder_id` / `source_url` / `source_workflow` / embedded-text full-text match.

**Probe 4 — BigQuery `conference_ledger` sweep**:
```sql
SELECT conference_id, pinecone_record_ids, pinecone_namespace, source_workflow
FROM `single_brain_audit.conference_ledger`
WHERE EXISTS (
  SELECT 1 FROM UNNEST(pinecone_record_ids) AS id
  WHERE id LIKE 'gdrive_%' OR id LIKE 'manual_%' OR REGEXP_CONTAINS(id, '0AP5Cm7984RIpUk9PVA')
)
LIMIT 100;
```
The LIVE 20-column `conference_ledger` does NOT have `drive_folder_id` / `routing_alternatives_json` / `matched_alias_key` (per evening handoff §6.2 + G-B NOT_APPLIED) — Pinecone record-ID format is the only available cross-reference. Zero rows strengthens the NO verdict.

**Probe 5 — WF-11b-Promote source-read inspection**:
```
mcp__n8n-direct__n8n_get_workflow(id=90AxnfJckVb1X2Z1)
```
Confirm Drive reads target ONLY per-client recording destinations (the 6 client folder IDs in [Drive Blueprint plan](../docs/superpowers/plans/2026-05-06-drive-blueprint-alignment-execution.md#L486-L491)).

**Probe 6 — WF-05 fire count since EOW** (backstops Part 1's "zero fires per EOW 2026-04-25" claim which is 20 days stale):
```
mcp__n8n-direct__n8n_executions(workflowId=o9FijbLbVX6XhlOI, lastDays=20)
```
If ≥1 successful fire, inspect output payload for Drive-content writes.

**Verdict matrix**:
- All 6 zero → bounded-NO upgrades to high-confidence-NO.
- Any hit → Part 1 invalidated; identify the writer surface; re-scope.

---

# Critical Files

- [docs/SingleBrain_Handoff_2026_05_14.md](../docs/SingleBrain_Handoff_2026_05_14.md) — Wave 1 + WF-11 Path Z dedupe + live workflow inventory
- [docs/SingleBrain_Handoff_2026_05_14_evening.md](../docs/SingleBrain_Handoff_2026_05_14_evening.md) — gating chain (G-A/G-B/G-C) + §6.5 hazard map H1-H12
- [docs/SingleBrain_Handoff_2026_05_14_late_evening_architecture.md](../docs/SingleBrain_Handoff_2026_05_14_late_evening_architecture.md) — C1+C2 BuildConferenceLedgerRow + C3/C4/C5 architecture candidates
- [docs/SingleBrain_Substrate_Charter_v0.md](../docs/SingleBrain_Substrate_Charter_v0.md) — §10.2 ingestion scope (Client Fulfillment is OUTSIDE — see gate C5)
- [docs/SingleBrain_Implementation_Plan.md](../docs/SingleBrain_Implementation_Plan.md) — §Week 3 Day 1 (WF-05 spec) + §Credential Verification Gate
- [reports/krez-transcript-summary-ingest-workflow-v5.md](krez-transcript-summary-ingest-workflow-v5.md) — Path A template (scaffold `s5EK6KbuTbh0zk5k`)
- [reports/verify-and-provide-clarity-jazzy-dolphin-lessons.md](verify-and-provide-clarity-jazzy-dolphin-lessons.md) — 6 engineering insights from 7 review passes (load-bearing for any path)
- [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md) — 9-receipt pre-flight gate

---

# Decision Point

Four explicit forks:

1. **Run the 6 live-surface probes?** (~30 min, read-only, closes bounded-NO to high-confidence-NO).
2. **Run Phase 0?** (~15 min, read-only, produces the 4-question receipt for path selection). Operator approval required pre-fire.
3. **Resolve gate C5** (Charter §10.2 amendment) before Stage B — gates ALL paths.
4. **Pick Path A/B/C + Alt-A/B/C combination** post-Phase-0. Default recommendation: simpler stance (Alt-A reconciler + Alt-B sampled review + Alt-C separate namespace).

Nothing in this plan touches production. The deep architecture for the chosen path is re-derived post-Phase-0 with concrete data — speculative design pre-data is documented-as-discarded per the Karpathy simplification pass (2026-05-14).

---

# Review History (Compact)

7 review passes shaped this plan: 3 claudex adversarial rounds (senior-engineer / security / ops-SRE) → 1 Codex co-validate single pass → 2 handoff alignment passes (evening + late-evening) → 1 subagent verification loop → 1 Karpathy simplicity audit. Plan compressed from 138 KB scaffold-with-speculation to ~30 KB operator-decision surface; load-bearing patterns preserved in lessons file. Full review history available in git log via the file's commit ancestry.
