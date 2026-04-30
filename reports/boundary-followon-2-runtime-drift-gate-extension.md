# Boundary Follow-On #2 — Runtime Drift Gate Extension (DRAFT outline)

**Plan trail**: [`reports/single-brain-world-model-boundary-assessment.md`](single-brain-world-model-boundary-assessment.md) §"Two follow-ons named (emergent-pattern review SOP + runtime drift gate extension), flagged-but-deferred"
**Status**: ⏳ DRAFT — initial outline; needs `/co-validate` cycle before implementation
**Date drafted**: 2026-04-30
**Author**: Claude (Opus 4.7)
**Sibling plan**: Boundary Follow-On #1 (emergent-pattern review SOP) — separate plan, not yet drafted

---

## 1. Context

The 2026-04-28 boundary assessment shipped 3 artifacts that named TWO follow-ons:
- **#1**: Emergent-pattern review SOP — procedural artifact for surfacing patterns that don't fit existing register rows
- **#2**: Runtime drift gate extension (this plan) — extend the existing point-in-time `docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md` (point-in-time structural drift) to **behavioral runtime monitoring**

Two pressure sources have accumulated since the 2026-04-28 boundary assessment named this follow-on:

1. **Round 5 cutover (2026-04-29 → 2026-04-30) introduces new drift surfaces** that the existing pre-launch drift gate doesn't cover:
   - Domain registry growth: new domains appearing in `conference_ledger` that aren't in `client_folder_registry` (lazy-extension events)
   - Alias-table use: `domain_alias` rows added by operators over time (drift signal: "what's the half-life of an alias entry?")
   - `routingReason` distribution shifts: a sudden rise in `unmatched_registry_miss` rate signals new orgs joining; a rise in `unmatched_bq_query_error` signals infra issue
   - Generic-domain blocklist drift: GHL contact data may evolve such that previously-uncommon generic domains (e.g., a regional ISP) become common — blocklist needs revisit

2. **Confidence-schema fields named in 10-row register** (assessment §3): rows tagged 🟡 partially-validated have specific confidence fields that need to feed instrumentation. The drift gate is the natural consumer of those instruments.

The existing `docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md` is a structural point-in-time check (run pre-launch; pass/fail snapshot). It does NOT detect:
- Behavioral changes over time
- Signals that emerge only after sustained traffic
- Operator-introduced configuration drift

This follow-on extends it.

## 2. Scope (what this plan covers / does NOT cover)

### In scope

- **Runtime behavioral monitoring** of WF-11, WF-13, WF-12 + downstream consumers
- **Signal definitions** with thresholds (alert thresholds + SLO targets where known)
- **Instrumentation source-of-truth**: where each signal comes from (BQ table queries, n8n exec history, Pinecone metadata distribution, Slack thread responses)
- **Alert routing**: which signals page operator (high-severity), which inform a weekly digest (low-severity)
- **Dashboard surface**: what an operator sees at a glance (e.g., a daily auto-generated report, or a Slack-pinned message updated daily)

### Out of scope

- Replacing the pre-launch drift gate (this is additive, not a replacement)
- Production code changes to WF-11/12/13 themselves (instrumentation reads existing exec history + BQ; no Code-node edits)
- Pinecone schema changes (consumes existing metadata fields)
- Compliance/legal artifacts (those live in different deliverables)

## 3. Signals to monitor (initial cut; expect /co-validate to add/remove)

### A. Round-5-specific signals (NEW — direct consequence of cutover)

| Signal | Source | Alert threshold | SLO target |
|---|---|---|---|
| `unmatched_registry_miss` rate | WF-11 exec body Node 13 output `routingReason` field; aggregate over rolling 24h | >10% sustained 24h | <2% steady-state |
| `unmatched_bq_token_mint_error` count | Same source | Any single occurrence | 0 |
| `unmatched_bq_query_error` count | Same source | Any single occurrence | 0 |
| New domains appearing in `conference_ledger` not in `client_folder_registry` | BQ JOIN: `conference_ledger` UNNEST(participant_emails) → domain extract → LEFT JOIN `client_folder_registry` ON domain_key | Any new domain appears | Daily reconciliation report |
| `domain_alias` row growth rate | BQ COUNT(*) FROM `domain_alias` over time | >5 new aliases per week | Indicates either new orgs OR broken canonicalization design |
| Round 5 `path_z_metadata_only` rate | Same as routingReason source | Distribution shift >2σ from baseline (TBD baseline) | Steady distribution per traffic mix |

### B. Pre-Round-5 signals (carried forward from boundary assessment)

| Signal | Source | Alert threshold |
|---|---|---|
| Per-user query volume cliffs | Pinecone query API logs (or query_audit BQ table) | Any user with >2× their 7-day moving avg in single hour |
| PM approval-rate distribution | Slack interactivity logs from Node 18b (Promote/Reject button clicks); `caio-pending-review` namespace age distribution | Approval rate <50% sustained 7 days OR >95% sustained 7 days (suggests rubber-stamping vs over-rejection) |
| Embedding-score distribution | Pinecone score histograms on cascading-search returns | Mode shift >2σ from 30-day baseline |
| Promotion-latency P95 | Time between WF-11 ingest → PM Promote click | >7 days P95 → meeting backlog forming |

### C. Compliance-adjacent signals

| Signal | Source | Alert threshold |
|---|---|---|
| Art. 17 erasure-request response time | If/when an erasure request happens: time from request → completion across the 4-step BQ cascade | >72h P95 (GDPR baseline) |
| LIA-listed processing categories drift | Compare current production data shapes against LIA documented categories | Any new processing category appearing in production |
| §25.7 boundary statement accuracy | Compare current ~5% out-of-scope figure against rolling 30-day actual | Drift >2 percentage points |

## 4. Architecture sketch

```
[Source layer]
  - BQ tables: conference_ledger, client_folder_registry, domain_alias, query_audit, pending_classification, slack_notification_dedup, precopy_claim
  - n8n exec history: WF-11 / WF-12 / WF-13 routingReason + status enums
  - Pinecone: query logs + score distributions (via metric API or query_audit table)
  - Slack: Promote/Reject click events (interactive payload archive)

      ↓ (instrumentation queries — read-only)

[Aggregation layer]
  - Daily one-shot n8n workflow (cron: 09:00 UTC) that queries each source
  - Computes the signal set per Section 3 tables above
  - Writes daily snapshot to NEW BQ table: drift_gate_runtime_daily
    Schema: snapshot_date DATE, signal_id STRING, value FLOAT, status ENUM(green/yellow/red), notes STRING

      ↓ (alert routing)

[Alert layer]
  - RED signals (any single occurrence) → Slack #ops-alerts immediately (during workflow run)
  - YELLOW signals (sustained threshold breach) → daily digest in #operator-review channel (or pinned message)
  - GREEN signals → consumed by weekly EOW + monthly compliance review

[Dashboard layer]
  - Daily-regenerated docs/SingleBrain_DriftGate_Runtime_YYYY_MM_DD.md (mirrors EOW pattern)
  - Each section is a signal class (A/B/C above)
  - Operator can grep by status to see all RED+YELLOW signals in one view
```

## 5. Implementation phases (suggested staging)

### Phase R1 — Instrumentation skeleton (~2-3h)
- Build `WF-DriftGate-Runtime-Daily` n8n workflow
  - Cron trigger: daily 09:00 UTC
  - Code node: SA-JWT mint (BQ + Pinecone)
  - Series of signal-computation queries (start with Section 3.A — Round 5 signals only)
  - Write to new BQ table `drift_gate_runtime_daily`
  - Slack notification on RED only (Section A signals)
- Apply to production INACTIVE; smoke-test via webhook trigger; activate cron

### Phase R2 — Carry-forward signals (~2h)
- Extend the daily workflow with Section 3.B signals (per-user volume cliffs, PM approval distributions, etc.)
- Iterate alert thresholds based on first 7 days of baseline data

### Phase R3 — Compliance signals (~1-2h)
- Add Section 3.C signals
- Coordinate with PTO on alert routing (Art. 17 response time → who pages?)

### Phase R4 — Daily dashboard (~1h)
- Auto-regenerate `docs/SingleBrain_DriftGate_Runtime_YYYY_MM_DD.md` from the BQ table
- Mirrors EOW pattern (file naming, section structure)
- Operator can `grep "RED" docs/SingleBrain_DriftGate_Runtime_*.md` for fastest-look

## 6. Files affected (anticipated)

### Create
- New n8n workflow: `WF-DriftGate-Runtime-Daily`
- New BQ table: `drift_gate_runtime_daily` (schema above; partitioned by snapshot_date; 90-day retention)
- New skill (optional): `/sb-driftgate-runtime` for on-demand re-fire
- Daily-regenerated doc series: `docs/SingleBrain_DriftGate_Runtime_*.md`

### Modify
- `docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md` — add a §"Runtime Companion" section pointing to the new workflow + daily doc series
- `docs/SingleBrain_Implementation_Plan.md` — add §"Runtime Drift Gate" subsection
- VALID_TABLES on `WF-BQ-Audit-Insert` — extend for `drift_gate_runtime_daily`

## 7. Verification (per-phase exit criteria)

| Phase | Exit criterion |
|---|---|
| R1 | Daily workflow runs cron-fired for 7 consecutive days; daily BQ snapshot row count = 7; manually-triggered RED-injection (e.g., temporarily set threshold to 0) successfully fires Slack alert |
| R2 | Section B signals populated for 7 consecutive days; baseline distributions captured; alert thresholds tuned to fire ≤1 false positive per 30 days |
| R3 | Compliance signals firing; PTO alert-routing flow validated (someone is named to receive Art. 17 response-time alerts) |
| R4 | Daily doc series auto-generates; operator `grep` workflow validated; old docs auto-prune at 90 days |

## 8. Open questions (for /co-validate cycle)

1. **BQ table schema for daily snapshots**: should each signal be its own column (wide) or each signal-day be its own row (long)? Long is simpler to query but requires JOINs for "show me all signals for today"; wide is faster to read but adds schema-evolution cost when signals are added.
2. **Alert channel for RED signals**: `#ops-alerts` reuses the existing channel (operational simplicity per Deviation #1) but mixes drift alerts with WF-11 exception alerts (cognitive load on operator). Alternative: dedicated `#drift-alerts` channel.
3. **Should drift_gate_runtime_daily writes go through WF-BQ-Audit-Insert** (centralized write helper, easier to audit) or directly via inline SA-JWT (decentralized, fewer dependencies)? Per existing pattern, centralized is preferred — but adds VALID_TABLES dependency.
4. **Pinecone query log access**: does Pinecone's API expose query logs in a queryable form, or do we need to instrument WF-13 to write its own `query_audit` rows? If the latter, this plan inherits an instrumentation prerequisite from WF-13 work.
5. **Baseline data collection window**: how long do we collect baseline before tuning Section B thresholds? 7 days is the rough proposal; could be 14 days if traffic patterns are highly weekly-cyclic.
6. **Scope creep risk**: this plan is large (R1-R4 ≈ 6-8 hours). Should it be split into "R1-only ship-fast then iterate" vs the full 4-phase plan?

## 9. Dependencies + sequencing notes

- **Round 5 stable** (this plan's source of Section A signals) — currently APPLIED + 1/7 enums empirically validated; pending teams@-organized fixture for full validation. R1 implementation can proceed in parallel; R1's RED alerts will surface any Round 5 issue earlier than passive observation would.
- **Phase 2 calendarEventId propagation** — independent of this plan; Phase 2 introduces no new drift surface beyond what Round 5 already introduced.
- **Pinecone query log surface** — Section 3.B requires access to query logs; if that requires WF-13 instrumentation, this plan blocks on WF-13 work or we drop Section 3.B from R2 scope.

## 10. Risk + reversibility

- **Risk**: this is purely additive instrumentation. No production WF code touched. Failure mode = false positives or missed alerts (procedural inconvenience, not data loss).
- **Reversibility**: deactivate `WF-DriftGate-Runtime-Daily`; signals stop computing; existing pre-launch drift gate (`PreLaunch_DriftGate_2026_04_20.md`) remains unaffected.
- **Compensating control**: existing health-check signals (Slack PM Review timing, Node 18b posting rate, BQ insert success rate) remain operative; runtime drift gate is supplementary, not replacing existing checks.

## 11. Status

Draft outline ready for `/co-validate` cycle. Recommended Codex prompt focus areas:
- Sequencing: is R1-only-then-iterate better than R1-R4 as a single plan?
- Schema design: long vs wide for `drift_gate_runtime_daily`
- Alert channel separation: dedicated vs reuse
- Whether Section 3.C (compliance signals) belongs in this plan or its own
