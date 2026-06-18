# Lessons — Drive→Pinecone Feasibility (jazzy-dolphin Plan)

**Source**: 7 review passes on `verify-and-provide-clarity-jazzy-dolphin.md` (3 claudex rounds + 1 Codex co-validate + 2 handoff alignments + 1 verification loop + 1 Karpathy audit, 2026-05-14).

**Purpose**: load-bearing engineering insights that survive regardless of which path (A/B/C, Alt-A/B/C) the operator picks. Each insight is referenced from the lean main plan but spec'd here so it's preserved for future Drive-ingest work.

---

## 1. `revisionId + content_hash` is the right idempotency key for Drive-content workflows

**Source**: Round-4 Codex co-validate finding #2.

**What was wrong initially**: a draft keyed deterministic ledger IDs on `change_message_number` (the Drive webhook's `X-Goog-Message-Number`).

**Why it's wrong**: `X-Goog-Message-Number` is a per-notification number, not a per-change identity. Webhook retries produce different message numbers for the same change. Gap-backfill cron and scheduled reconciler cycles have no message number at all.

**Correct keying**:
```
ledger_id = SHA256(drive_id || '|' || file_id || '|' || file_revision_id || '|' || content_hash)
```
- `file_revision_id` = Drive's `revisionId` via `files.get(fields=headRevisionId)` (Google native MIMEs) or `revisions.list` (binary uploads). Drive guarantees a new revisionId per content modification regardless of trigger source.
- `content_hash` = `SHA256(extracted_text)` post-extraction. Defends against revisionId edge cases (metadata-only edits) and extractor-version drift.

**Applies to**: any Drive-content workflow that needs idempotent re-processing — webhook-driven, reconciler-driven, or one-shot backfill.

---

## 2. DWD vs SA-IAM auth-path split must be explicit

**Source**: Round-4 Codex co-validate finding #4 + CLAUDE.md "DWD granted-scope list."

**What goes wrong if conflated**: a single SA-JWT minted with mixed scopes returns 401 at token exchange before the target API ever sees the request. The failure mode is invisible until first fire.

**The two distinct paths**:

| Surface | Auth path | JWT subject | Scope |
|---|---|---|---|
| Drive API (`drives.get`, `files.list`, `files.get`, `files.export`, `changes.*`) | **DWD** impersonating `teams@chiefaiofficer.com` | `subject=teams@chiefaiofficer.com` | `drive` (full) — NOT `drive.readonly` (not granted) |
| BigQuery (probe reads, ledger writes) | **SA-IAM** (service account's own identity) | NO `subject` claim | `cloud-platform` OR `bigquery.readonly` |
| Pinecone / OpenAI | n8n credentials | n/a | n/a |

**Implication for scaffold choice**: Krez `s5EK6KbuTbh0zk5k` has BOTH JWT-mint nodes pre-wired (DWD-Drive + SA-IAM-BQ). Round5-BQLookup-Probe `HCzIDsDc6gW9Q2AK` is SA-IAM only — using it for Drive requires swapping the JWT-mint from SA-IAM to DWD AND adding a second JWT-mint node for BQ reads.

**Applies to**: every Drive-ingest workflow regardless of path. Cloned probes MUST use two separate JWT-mint nodes when both Drive and BQ surfaces are touched.

---

## 3. `file_scope_state` manifest pattern for transition-out detection

**Source**: Round-4 Codex co-validate finding #1.

**What goes wrong without it**: when ingest scope is bounded to a folder subtree (not a Drive root), a file that LEAVES the subtree has its change dropped by current-parent filtering — but its previously-ingested Pinecone chunks remain queryable as ghost records. This is silent data corruption.

**The pattern** — a durable manifest table keyed by `(drive_id, file_id)` tracking last-known scope state:

```sql
CREATE TABLE single_brain_audit.drive_file_scope_state (
  drive_id            STRING NOT NULL,
  file_id             STRING NOT NULL,
  last_known_in_scope BOOL NOT NULL,
  last_known_parents  ARRAY<STRING>,
  last_known_path     STRING,
  last_known_revision_id STRING,
  last_known_content_hash STRING,
  committed_chunk_ids ARRAY<STRING>,
  last_observed_at    TIMESTAMP NOT NULL,
  last_processed_at   TIMESTAMP
) PARTITION BY DATE(last_observed_at) CLUSTER BY drive_id, file_id;
```

**Processing rule per change**:
- **Previously in → currently in**: normal processing; update manifest.
- **Previously in → currently OUT (transition-out)**: read `committed_chunk_ids`, Pinecone `delete-records` all of them, write manifest row with `last_known_in_scope=false`.
- **Previously OUT → currently in (transition-in)**: treat as new file; normal processing.
- **Previously OUT → currently OUT**: no-op (don't write ledger row — would be over-disclosure).
- **Deleted upstream (`change.removed=true` OR `trashed=true`)**: propagate Pinecone delete if `last_known_in_scope=true`; persist manifest row for audit.

**Reconciliation rule**: every 24h, scan rows where `last_known_in_scope=true AND last_processed_at < NOW-7d`; re-resolve scope via `files.get` + parent walk. Catches files that left scope during unreliable-delivery windows.

**Applies to**: any folder-subtree-scoped ingest (not just continuous; one-shot backfill also benefits from manifest tracking for re-runs).

---

## 4. Chunk-manifest GC for file shrinkage

**Source**: Round-2 security finding H4.

**What goes wrong without it**: when a file shrinks from N chunks to M (M<N), naive `upsert(gdrive_<file>_chunk_<i>)` overwrites chunks 0..M-1 but leaves chunks M..N-1 in Pinecone — queryable, returning stale content.

**The pattern**:
1. Before re-ingest: read previous `committed_chunk_ids` from the ledger (or `drive_file_scope_state` manifest).
2. Re-extract + re-chunk → produce `new_chunk_ids`.
3. Compute `stale_chunk_ids = previous_chunk_ids - new_chunk_ids` (set difference).
4. Atomic sequence: upsert `new_chunk_ids` → delete `stale_chunk_ids` → write new manifest row with `committed_chunk_ids = new_chunk_ids`.
5. Crash-safety: both Pinecone operations are idempotent; gap-backfill or next-cycle re-run reconciles partial completion.

**Alternative**: delete-all-then-upsert (simpler but creates a brief query-window where the file is invisible). Trade-off operator picks at activation.

**Applies to**: any chunked re-ingest workflow, regardless of trigger mechanism (webhook, reconciler, one-shot, manual).

---

## 5. The 6 live-surface probes for closing bounded-NO verifications

**Source**: Round-1 senior-engineer finding (verification probes were not independent) + Round-4 verification-loop M5 (WF-05 stale-EOW backstop).

**The pattern** — for any "is X currently happening in production?" verification, repo-state grep is necessary but not sufficient. Six independent live-surface probes:

1. **n8n active+inactive workflow inventory** (`n8n_list_workflows()` no filter). Grep for relevant keywords + literal IDs.
2. **n8n execution log sweep** (`n8n_executions(workflowId=<each candidate>, lastDays=90)`). Inspect inputs/outputs for the target.
3. **Pinecone multi-key fetch** across all candidate namespaces, top_k=1000 no filter, post-filter client-side on multiple metadata keys + embedded-text full-text. Single-key filter (e.g., `drive_id`) misses writers whose metadata schema differs.
4. **BigQuery ledger sweep** using `UNNEST(array_field)` + `LIKE` / `REGEXP_CONTAINS` against actual live columns (verify column existence FIRST — invented columns return errors before executing).
5. **Specific known-active writer source-check** (e.g., WF-11b-Promote): `n8n_get_workflow` to read jsCode for read-source provenance.
6. **Recent fire-count check** for any "specification only" / "activated but not firing" claims, scoped to the time since the most recent corroborating evidence (avoid stale EOW citations).

**Verdict rule**: all 6 zero → high-confidence-NO. Any hit → original verification invalidated; identify the writer; re-scope.

**Applies to**: any repo-state verification of production state. The verification reviewer's finding M5 specifically warned that EOW-snapshot claims older than ~7 days need live backstopping.

---

## 6. Charter §10.2 scope-amendment requirement for new ingestion surfaces

**Source**: Round-4 verification-loop finding n1.

**The invariant**: [docs/SingleBrain_Substrate_Charter_v0.md](../docs/SingleBrain_Substrate_Charter_v0.md) §10.2 names the canonical ingestion-scope Shared Drives: **`Single Brain — Raw`** and **`Single Brain — Promoted`**. Per Charter §10.3, scope expansion to additional Shared Drives requires a Charter amendment — NOT a Decision-Action Tracker entry, NOT silent plan implementation.

**Why this matters**: the Charter is the substrate vocabulary's single-axis source. Silently extending ingestion to non-named Drives drifts the substrate definition. Future architecture tooling (`improve-codebase-architecture`, `grill-with-docs`) reads §10.2 as authoritative.

**Application to the Client Fulfillment Drive case**: `0AP5Cm7984RIpUk9PVA` is NOT in Charter §10.2. Before Stage B activates for ANY path (A/B/C/Alt-A/B/C), operator must either:
- (a) amend Charter §10.2 to include the Client Fulfillment Shared Drive (file the amendment in `docs/SingleBrain_DecisionActionTracker.md` AND edit the Charter), OR
- (b) justify why Client Fulfillment falls under existing scope (`Single Brain — Raw` or `Single Brain — Promoted`) — likely requires Drive-folder structural alignment.

**Applies to**: any future Drive-ingest decision for a Shared Drive not currently named in Charter §10.2.

---

## Quick-Reference Index

| # | Insight | Scope | When to consult |
|---|---|---|---|
| §1 | Idempotency key = `revisionId + content_hash` | Any Drive-content ingest | Before designing BQ ledger / dedupe |
| §2 | DWD vs SA-IAM auth split | Any Drive + BQ workflow | Before cloning probe scaffold |
| §3 | `file_scope_state` manifest | Folder-subtree ingest | Before designing scope-bounded sync |
| §4 | Chunk-manifest GC | Any chunked re-ingest | Before upsert design for re-ingestable files |
| §5 | 6 live-surface probes | "Is X currently happening?" verifications | Before claiming bounded-NO with confidence |
| §6 | Charter §10.2 amendment gate | New Drive ingest scope | Before any Stage B activation for a non-named Drive |

---

## Discarded by design — what's NOT in this file

The 7 review passes also produced ~80 KB of Path B Stage D operational discipline (feature flags, lease lifecycle, observability contract, 6-phase canary, runbook, 5 BQ tables specced). That work is **discarded** rather than preserved — it was speculation conditional on (a) the operator picking Path B + webhook architecture (Codex Round-4 recommends Alt-A reconciler as default), and (b) Phase 0 Q4 modification velocity data we don't have. Re-deriving the deep architecture post-Phase-0 with concrete data is faster and more accurate than evaluating the speculative version.

The 6 insights above are exactly the patterns that survive regardless of path choice or Phase 0 outcome — load-bearing engineering knowledge that any Drive-ingest decision benefits from.
