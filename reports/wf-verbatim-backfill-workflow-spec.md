# WF-Verbatim-Backfill Workflow Spec (U9)

**Status**: Spec-only (no n8n build, no schema apply). Apply happens in a separate post-merge unit gated by Round 5 induced-test validation.

**Source-of-truth pin**: synthesized from `reports/we-want-to-plan-modular-lollipop.md` §U9 (lines 245–363) at commit-SHA `5a09548f8197380562fe5d89e442aecb494f5b07`. If that file mutates after this SHA, re-validate this spec against the new line range before consuming.

**Sibling spec**: `reports/wf11-verbatim-ingest-amendment-spec.md` (commit `7fdcf52`, U7 forward-ingest counterpart). This spec mirrors U7's heading style for downstream-consumer grep-stability.

**ADR substrate**: `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md` (verbatim-pivot authority). [FLAG: DPP discipline citation pending ADR authoring — Default-to-Progress + P0-preempt scheduling is referenced 3× in this spec (§6, §10, §Provenance) as if ADR-backed. ADR slot 0003 is actually `non-meet-verbatim-substrate-adapter-class-deferred.md`. Either (a) author a future ADR-NNNN if a 2nd caller surfaces (Pre-build Gate Q3), OR (b) accept "DPP discipline" remains spec-local guidance not promoted to substrate. Apply-plan consuming this spec must resolve before fire.]

---

## §0 — Implementer Traps & Disambiguations

Five pre-empted misreads the implementer must not commit. Each cites the §U9 source line that disambiguates.

- **TRAP-1: HYBRID priority semantics.** P0-PREEMPT trigger is **NOT** "general TTL pressure" or "any quarantine row." It is **only** rows in `conference_transcripts_quarantine` where `days_until_ttl < 7` AND `error_class NOT IN ('counsel_review_pending', 'operator_flagged_non_us', 'drive_404')`. (§U9 lines 273–278.)
- **TRAP-2: Concurrency semantics.** `concurrency=1` is the n8n project convention (`docs/SingleBrain_Implementation_Plan.md:102` + PRD 2026-04-06:338,548). Parallelism is **NOT** worker-pool spawn; it is cron-frequency increase (hourly → 15-min under P0-PREEMPT). (§U9 lines 295, 347–348.)
- **TRAP-3: Reclaim sub-mode framing.** Reclaim S1-S5 is a sub-mode of `?mode=reclaim_historical`, **NOT** a 4th top-level mode. The 3 top-level modes are `single` / `batch` / `reclaim_historical`. S1-S5 are the 5 steps executed inside `reclaim_historical`. (§U9 lines 291, 300.)
- **TRAP-4: Empirical-uncertainty posture.** The 3 Lens-4 uncertainties (LU1/LU2/LU3 below) are **INHERITED** as annotations on this spec, **NOT** to be resolved before spec-acceptance. Resolution belongs to the apply-plan that consumes this spec. (§U9 lines 354–358.)
- **TRAP-5: Clone-source identity.** The workflow scaffold is `9HBb8qpLat1hdVnL` (P2-DDL-Apply, 3 nodes, INACTIVE — the SA-JWT mint pattern). It is **NOT** WF-11 — WF-11 X1-X7 is the *forward-ingest* sibling under U7. Backfill is a separate workflow cloning the SA-JWT scaffold, sharing only the X1-X7 substrate-ingest nodes. (§U9 line 247; cross-ref §U9-context line 63.)

---

## §1 — Downstream Consumer Contract

Three named consumers will grep this spec for cited anchors. Anchor names are stable load-bearing surface; renaming requires an amendment commit referenced from this section.

| Consumer | Grep anchors cited |
|---|---|
| **Apply-plan author** (n8n workflow build, separate post-merge unit) | `## §2 — Workflow Modes`, `## §3 — Multi-Factor Priority Score`, `## §4 — Quarantine Substrate`, `## §5 — OpenAI Rate-Limit Posture`, `## §6 — HYBRID Load-Balancing with WF-11`, `## §7 — Continuous Cron Schedule`, `### conference_doc_reachability_audit BQ DDL`, `### Reclaim Receipts JSON Schema` |
| **U10 Hermes citation-resolver author** | `## §8 — Reclaim Sub-Mode (S1–S5)`, `### S4 — Hermes citation resolver-map population`, `[empirical-uncertainty:LU2]` (Pinecone QPS bears on resolver-map write throughput) |
| **U18 Operator On-Call Degraded-Mode Runbook author** | `## §6 — HYBRID Load-Balancing with WF-11` (DPP P0-PREEMPT semantics), `## §9 — Reachability State Machine`, `## §4 — Quarantine Substrate` (Slack P1/P0 escalation gates) |

---

## §2 — Workflow Modes

Three execution modes, dispatched by webhook query parameter on the cloned workflow:

| Mode | Trigger | Inputs | Use case |
|---|---|---|---|
| `?mode=single` | Manual webhook fire | `conference_id` (required) | Operator-driven single-meeting backfill (post-Krez-style manual ingest) |
| `?mode=batch` | Cron-driven | Batch size N (default 10; 15 under P0-PREEMPT) | Continuous-mode steady-state operation |
| `?mode=reclaim_historical` | Operator-fired one-shot per batch (or cron during catch-up) | `batch_id` (UUID), batch size N | Reclaim verbatim chunks for already-promoted records without re-firing promote. See §8 for S1-S5 sub-mode steps. |

**Continuous-mode framing** (§U9 line 247): the rolling 180-day Drive TTL means meetings continuously enter the deletion window as time passes. `batch` mode is steady-state, not one-time.

---

## §3 — Multi-Factor Priority Score

Per Codex F6 (§U9 lines 249–258). NOT just closest-to-TTL — 5 weights:

```
priority_score =
    (1.0  × ttl_proximity_weight)        -- days_until_ttl: lower = higher priority
  + (0.8  × missing_from_durable_store)  -- conference_id NOT IN conference_transcripts → 1.0
  + (0.5  × client_legal_importance)     -- per client_folder_registry.priority_tier
  + (0.3  × transcript_availability)     -- Drive Doc reachable now: 1.0; 404: -∞ (skip)
  + (0.4  × retry_failure_age)           -- meetings failed N times, M days ago: backoff factor
```

**Ordering**: `ORDER BY priority_score DESC LIMIT N`.

**Reweight cadence**: quarterly, based on operator feedback. Weight changes require an amendment commit to this spec.

---

## §4 — Quarantine Substrate

New BQ table `conference_transcripts_quarantine` (§U9 lines 260–263):

- Columns: `conference_id`, `last_attempt_at`, `attempt_count`, `error_class`.
- `error_class` enum (6 values): `drive_404`, `gemini_parse_fail`, `chunking_oversized`, `embedding_rate_limit`, `bq_insert_dupe_violation`, `pinecone_upsert_fail`.

**Escalation gates**:

| Condition | Action |
|---|---|
| `attempt_count > 3` | Operator Slack P1 alert with `conference_id` + `error_class` + `remaining_ttl` |
| `days_until_ttl < 7 AND attempt_count > 0` | Operator P0 page (Drive may already be at-risk) |
| `error_class IN ('counsel_review_pending', 'operator_flagged_non_us', 'drive_404')` | EXCLUDED from P0-PREEMPT trigger; remains in quarantine for forensic record |

**Forensic-record rule** (§U9 line 289): meetings with deleted Drive Docs are **irrecoverable** — backfill must run before per-meeting TTL fires. Quarantine the IDs with `error_class=drive_404` for forensic record but never block P0-PREEMPT scheduling on them.

---

## §5 — OpenAI Rate-Limit Posture

Per my-review Issue 6 (§U9 lines 265–268) + Lens 4 jitter addition (§U9 line 351):

- **Batch size**: 100 chunks per embedding call (text-embedding-3-small per-request limit).
- **Exponential backoff on 429**: 1s → 2s → 4s → 8s with **jitter** (Lens 4 delta — prevents thundering-herd retry on tier-wide 429s).
- **Hard cap**: 1M tokens per backfill batch (safe under any tier rate limit).

`[empirical-uncertainty:LU1]` — OpenAI tier of the project's API key is undocumented in repo. Apply-plan must probe + document tier before tuning batch-size limits.

---

## §6 — HYBRID Load-Balancing with WF-11

Per `/grill-with-docs` Q6 resolution (§U9 lines 270–281). Default-to-progress + escalate-on-emergency (mirrors Q3 HYBRID counsel-review-wait operating mode; "DPP discipline" — see §Provenance ADR-substrate stub-flag for citation status).

**Default mode**: WF-11 X1-X7 forward-ingest has priority. n8n executor pool serves WF-11 first under contention; backfill jobs queue behind forward-ingest jobs.

**P0-PREEMPT mode**: U9 backfill cron checks at scheduling time:

```sql
SELECT COUNT(*) FROM conference_transcripts_quarantine
WHERE error_class NOT IN ('counsel_review_pending', 'operator_flagged_non_us', 'drive_404')
  AND days_until_ttl < 7
```

If `count > 0`: U9 elevates priority to **P0-PREEMPT**. P0-PREEMPT backfill jobs jump ahead of WF-11 forward-ingest in the executor pool until the P0 backlog clears. Forward-ingest queues normally during P0-PREEMPT.

**Rationale**: protects user-facing predictability 99% of the time (forward-ingest is the user contract) while preventing silent permanent loss of historical meetings whose TTL is about to fire.

**Telemetry**: log every preemption event to `pinecone_query_audit` with `event_type=p0_preempt_fire` so operator can see when/why preemptions happened. If preemptions become frequent (>1/day), operator escalates to investigate (cron not running, OpenAI rate-limit storm, quarantine error_class triage backlog).

---

## §7 — Continuous Cron Schedule

Per §U9 lines 283–287:

| Cadence trigger | Action |
|---|---|
| Hourly (default) | Priority-score recompute + enqueue next batch of size 10 |
| `days_until_ttl < 30` (per-meeting) | P1 alert to Slack `#single-brain-ops` |
| `days_until_ttl < 7` (per-meeting) | P0 alert + accelerate to 15-min batches (P0-PREEMPT mode active) |
| `days_until_ttl < 1` (per-meeting) | Page operator (manual recovery — Drive may already be unreachable) |

Acceleration mechanism is **cron-frequency increase**, NOT worker-pool spawn (§U9 line 348 + TRAP-2 above).

---

## §8 — Reclaim Sub-Mode (S1–S5)

Per Q17 4-lens synthesis 2026-05-24 (§U9 lines 291–316). U9 absorbs the historical-reclaim mechanism as `?mode=reclaim_historical` instead of spawning a new unit (Lens 3 recommendation; Pre-build Gate fails for separate primitive per CLAUDE.md ## Vocabulary).

**Posture**: thread verbatim chunks into already-promoted records WITHOUT touching summary chunks or re-firing promotion.

### S1 — Inventory promoted-without-verbatim

```sql
SELECT cl.conference_id, cl.recording_file_id, cl.meeting_date,
  DATE_DIFF(DATE_ADD(cl.meeting_date, INTERVAL 180 DAY), CURRENT_DATE(), DAY) AS days_until_ttl
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger` cl
LEFT JOIN (
  SELECT DISTINCT conference_id
  FROM `high-bee-492616-f4.single_brain_audit.conference_transcripts`
  WHERE deleted_at IS NULL
) ct
  ON cl.conference_id = ct.conference_id
WHERE cl.processing_status = 'promoted'
  AND cl.recording_file_id IS NOT NULL   -- P1 population only; P2 Krez records out-of-scope per U8a Krez Phase 1 disposition rule
  AND ct.conference_id IS NULL            -- no verbatim chunks yet
ORDER BY days_until_ttl ASC
```

### S2 — Drive reachability probe (Lens 2)

Bulk pre-flight sweep writes to NEW BQ table `conference_doc_reachability_audit` (DDL below). Dual-probe per conference:

1. First impersonate `teams@chiefaiofficer.com` (canonical post-copy owner)
2. If S3/S4 ambiguous, re-probe as super-admin `joshdelos@chiefaiofficer.com` for disambiguation

Reachability states S1-S5 enumerated in §9.

### S3 — Reclaim ingest in `?mode=reclaim_historical`

Fires the same X1-X7 nodes as the forward path (U7), but:

- (a) **SKIPS** Node-14-style promotion re-fire — `processing_status` stays `promoted`
- (b) Writes verbatim chunks **only** to NEW namespace `caio-engagements-transcripts`; does **NOT** touch existing summary chunk in `caio-engagements`
- (c) Populates `conference_transcripts.source_workflow='WF-Verbatim-Reclaim-Historical-<batch_id>'` (Lens 3 provenance pattern)
- (d) Does **NOT** overwrite `conference_ledger.source_workflow` (preserves original audit trail)

### S4 — Hermes citation resolver-map population

Reclaim MUST emit rows to `hermes_citation_resolver_map` (per U10 α/β/γ phase semantics) — old summary-only citations get mapped to new verbatim chunk_ids. Without this step, U10 α→β cutover gate stalls.

### S5 — Reconciliation receipts

Per-conference JSON written to `active/verification/reclaim-receipts/<conference_id>-<reclaim_date>.json`:

- `bq_chunk_count` (int)
- `pinecone_chunk_count` (int)
- `reachability_state` (S1-S5 enum from §9)
- `content_hash_drift_status` (`match` / `drift` / `unknown`)

---

## §9 — Reachability State Machine

Per Lens 2 enumeration (§U9 lines 337–344).

### conference_doc_reachability_audit BQ DDL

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
  disambiguated        BOOL     NOT NULL     -- default FALSE enforced application-side; BQ CREATE TABLE rejects DEFAULT clause (HTTP 400 "got keyword DEFAULT") — empirically confirmed 2026-05-27 brisk-clover-fjord fire-prep sandbox
)
PARTITION BY DATE(probed_at)
CLUSTER BY conference_id, reachability_state;
```

### Reachability state enum

| State | Probe signal | Recovery posture |
|---|---|---|
| **S1** extant + fetchable | HTTP 200, trashed=false, capabilities.canDownload=true | Reclaim S3 proceeds |
| **S2** extant but trashed | HTTP 200, trashed=true | Operator-gated untrash before reclaim |
| **S3** ACL blocks SA | HTTP 403 (or 404 if ACL hides existence) | Quarantine; needs dual-probe disambiguation |
| **S4** deleted | HTTP 404 after S3 disambiguation | Mark `unreclaimable`; operator-visible row |
| **S5** probe failed | 5xx, 429, network | Exponential backoff retry; `retry_after_at` populated |

---

## §10 — Efficiency Posture (Lens 4 corrections)

Per §U9 lines 346–353:

- **Concurrency = 1** (n8n project convention; NOT 4-8 worker pool — see TRAP-2). Reclaim runs serial-within-execution.
- **Acceleration under P0-preempt**: cron frequency increases (hourly → 15-min) per "DPP discipline" (citation pending — see §Provenance ADR-substrate stub-flag). NOT parallel worker spawn.
- **Batch sizing aligned with existing posture**: 100-chunk OpenAI batches + 100-record Pinecone upserts + MERGE-on-`chunk_id` BQ idempotency.
- **Cost ceiling for full historical reclaim**: 500-record × ~31K tokens = 15.5M tokens × $0.02/1M = **~$0.31 OpenAI one-time + ~$0 Pinecone/BQ**. Well under $1.
- **Exponential-backoff jitter**: see §5.
- **`?mode=probe-only` fast lane**: pre-flight Drive `files.get` for top-N by `days_until_ttl ASC` without firing embed/upsert. ~1s/conference × 500 = ~8-10 min wall-clock full inventory. Decouples sizing from cost.

`[empirical-uncertainty:LU2]` — Pinecone Builder per-tier QPS not pulled from pinecone.io. Apply-plan must measure/document before tuning Pinecone upsert batch sizes under reclaim-historical bulk load.

`[empirical-uncertainty:LU3]` — Drive API quota usage baseline not measured (interaction with WF-11 forward + reclaim concurrent load unknown). Apply-plan must probe + document baseline before activating reclaim sub-mode at scale.

---

## §11 — Pre-Apply Probes (P-Probe-A / P-Probe-B)

Per §U9 lines 296–298 — three load-bearing corrections from 4-lens synthesis. Apply-plan MUST run TWO empirical probes via cloned `HCzIDsDc6gW9Q2AK` scaffold **BEFORE** U9-apply fires.

### P-Probe-A — Population counts by processing_status × drive_doc presence

```sql
SELECT processing_status,
       recording_file_id IS NULL AS no_drive_doc,
       COUNT(*) c,
       MIN(meeting_date) AS earliest,
       MAX(meeting_date) AS latest
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
GROUP BY 1, 2
```

Closes P1/P2/P3 population counts. Apply plan halts if probe surfaces >10× expected population (operator review gate).

### P-Probe-B — Pinecone namespace state by ledger

```sql
SELECT pinecone_namespace,
       COUNT(*) c,
       SUM(ARRAY_LENGTH(pinecone_record_ids)) AS total_records
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE processing_status = 'promoted'
GROUP BY 1
```

Closes namespace state. Apply plan halts if namespace count > 2 (operator review gate — unexpected namespace drift).

---

## §12 — Lens-1 Flagged Gaps (Pre-Apply Empirical Closure Required)

### WF-11 forward-path Pinecone ID format

NOT empirically documented anywhere in repo. Plan U8a chunk_id format `<conf_id>_<chunk_seq:04d>` (per Q13 + Code-Quality lens) applies to **verbatim** chunks. For **summary** chunks the WF-11 format must be confirmed by apply-plan via direct Pinecone `describe_index_stats` + sample fetch BEFORE U10 resolver-map can correctly bridge old↔new IDs.

### `client_slug` presence on historical Krez records

NOT empirically confirmed. The Krez Fix E enrichment named 7 alias fields, none was `client_slug`. Apply plan MUST verify whether existing Krez records carry `client_slug` metadata; if not, a backfill-pass populates it before K2 enforcement gates fire.

---

## §13 — Out-of-Scope (Deferred to Apply-Plan Unit)

- n8n workflow build (clone of `9HBb8qpLat1hdVnL` + X1-X7 substrate-ingest nodes + mode-router branching)
- `conference_transcripts_quarantine` BQ table DDL apply (the spec defines the table; apply lands separately)
- `conference_doc_reachability_audit` BQ table DDL apply (same posture)
- E2E test (spec-only; workflow build happens in separate post-merge unit)

---

## §14 — Empirical Uncertainty Index

| Tag | Surface | What's unknown | Resolution path |
|---|---|---|---|
| `[empirical-uncertainty:LU1]` | §5 OpenAI rate-limit posture | OpenAI tier of project's API key | Apply-plan must probe + document tier |
| `[empirical-uncertainty:LU2]` | §10 Efficiency posture | Pinecone Builder per-tier QPS | Apply-plan must pull from pinecone.io + measure |
| `[empirical-uncertainty:LU3]` | §10 Efficiency posture | Drive API quota usage baseline | Apply-plan must measure baseline + interaction with WF-11 concurrent load |

All three uncertainties inherit from `we-want-to-plan-modular-lollipop.md` §U9 Lens-4 (line 354–358). They are NOT to be resolved before spec-acceptance — resolution belongs to the apply-plan consuming this spec (per TRAP-4 above).

---

## Provenance

- Author: `sb-autonomous-loop` skill run `20260525-1954-0e80` (Manila time 2026-05-25 19:54)
- Operator: askai@chiefaiofficer.com
- Branch: `sb-loop/u9-backfill-spec-1954` (worktree at `.scratch/worktrees/sb-autonomous-loop-20260525-1954-0e80/`)
- Source plan SHA: `5a09548f8197380562fe5d89e442aecb494f5b07`
- Sibling spec: `reports/wf11-verbatim-ingest-amendment-spec.md` commit `7fdcf52`
- ADR substrate: `0002-substrate-owns-verbatim-drive-ephemeral.md`. [FLAG: phantom citation to `0003-default-to-progress-p0-preempt-scheduling-discipline.md` removed at substrate-correction commit — actual ADR-0003 is `non-meet-verbatim-substrate-adapter-class-deferred.md`. DPP discipline ADR pending Pre-build Gate Q3 (2nd caller). See §1 ADR-substrate stub-flag.]
- Fan-out design composition: structural-isomorphism + implementer-trap audit + downstream-consumer contract (all three sub-agent angles absorbed; see `reports/autonomous-loops/20260525-1954-0e80/04-selection.md`)
