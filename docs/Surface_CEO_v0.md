# Surface — CEO (v0)

**Status**: v0 brief per Wave 1 deliverable W1.5
**Date**: 2026-05-12
**Authoritative source**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` §10.10 (canonical structure)
**Implementation deferral**: tracker entry `y-wave-4-surfaces-implementation` in `docs/SingleBrain_DecisionActionTracker.md`
**Charter cross-ref**: `docs/SingleBrain_Substrate_Charter_v0.md` §3 (Interface philosophy) + §10 (Substrate scope boundary)

## Role

Serves Chris Daigle and Josh — founder-level visibility into operational reality. Same-day signal awareness; weekly portfolio risk surfacing; the "what's drifting in the company that I haven't been told?" framing per Sentra W3 line 77 ("what is actually happening inside the company?"). The CEO does not run PM Review and does not produce substrate — they consume aggregated signals and lineage.

Representative questions:
1. "Which client has the highest churn risk this week?"
2. "Where did decisions fail to become action since last Friday?"
3. "What's drifting in the operations layer I should know about?"

## Current-usable substrate (TODAY, pre-Wave-2)

- `conference_ledger` (high-level routing decisions visible) ✓
- `client_folder_registry` (active client roster) ✓
- Slack PM-Review summaries (read-only aggregation) ✓
- `query_audit` (for forensic "what was queried" trace) ✓

## Future-dependency substrate (post-Wave-2 only)

- `state_transitions` (causal lineage — post W2.3)
- `strategic_decision_lineage` (CEO question per W2 line 47 — post tracker unblock)
- `exception_registry` (failure-mode aggregation — post W2.6)
- `latency_observations` view (signal-latency dashboard — post W2.4)
- `v_engagement_with_lens` (joined view — post W2.5)

## Sensitivity envelope (LOW-2 RBAC)

| Classification | Reads allowed | Reads forbidden | Writes allowed |
|---|---|---|---|
| public | yes | — | no |
| internal | yes | — | no |
| confidential | yes | — | no |
| privileged | yes | — | no |

- **Authentication required**: yes — identity-verified founder access (Slack SSO + name allowlist check). CEO has full visibility across all classifications including `privileged` (legal carve-outs, M&A signal, executive comp deltas).
- **Writes**: NONE. CEO consumes; does not produce substrate. Per Charter §3, the CEO surface is strictly read-only — strategic decisions enter the substrate via `strategic_decision_lineage` writes by upstream workflows, not by CEO direct mutation.

## Latency tolerance

- P95 latency₁ (utterance → ledger-row-promoted) ≤ 25 min for client-fulfillment signal class. Source: M10 latency₁ definition in plan §M-metrics.
- P95 latency₂ (utterance → PM-DM-landed) irrelevant — CEO does not operate the PM Review queue.
- Acceptable degradation: 60-min P95 during weekend / holiday windows; signal staleness >24h must trigger Freshness Dashboard surface alert.

## Query patterns (illustrative, not implementation)

1. "Which client has the highest churn risk this week?" — joins `conference_ledger` × `exception_registry` HUMAN_CORRECTION fire-rate × Pinecone sentiment over caio-engagements namespace.
2. "Where did decisions fail to become action since last Friday?" — `state_transitions` lineage from `decision_recorded` → terminal state without `action_taken` child.
3. "What's drifting in the operations layer I should know about?" — aggregate `exception_registry` event_type counts × `latency_observations` P95 trend × Freshness Dashboard staleness.
4. "Show me strategic-decision-lineage rows from Drive Blueprint Stage 2 ratification → downstream artifacts" — `strategic_decision_lineage` filter on decision_id with downstream-artifact join.
5. "Top 3 unresolved exception_registry FAILURE_FIRE rows this week, ranked by client revenue exposure."

### Illustrative SQL (post-Wave-2 schema — DRAFT, not implementation)

These translations target the **post-W2.6 schema**: `state_transitions` (W2.3), `lens_decisions` + `v_engagement_with_lens` (W2.5), `exception_registry` (W2.6), `latency_observations` (W2.4). All read-only; CEO surface has zero write paths.

**Q1 — churn-risk this week** `[F-Sub]` × `[A-Sub]` × `[I-Sub]`:

```sql
SELECT
  cl.client_domain,
  COUNT(DISTINCT er.exception_id) AS human_correction_fires,
  AVG(cl.sentiment_score) AS avg_sentiment_7d
FROM `single_brain_audit.conference_ledger` cl
LEFT JOIN `single_brain_audit.exception_registry` er
  ON er.source_artifact_ref = CONCAT('bq://conference_ledger/', cl.conference_id)
  AND er.event_type = 'HUMAN_CORRECTION'
  AND er.surfaced_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
WHERE cl.created_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY cl.client_domain
HAVING human_correction_fires > 0 OR avg_sentiment_7d < -0.3
ORDER BY human_correction_fires DESC, avg_sentiment_7d ASC
LIMIT 10;
```

**Q2 — decisions that failed to become action** `[A-Sub]` × `[CG-Sub]`:

```sql
SELECT
  st.transition_id AS decision_id,
  st.entity_id AS conference_id,
  st.to_state AS decision_state,
  st.transitioned_at AS decided_at,
  TIMESTAMP_DIFF(CURRENT_TIMESTAMP(), st.transitioned_at, HOUR) AS hours_since_decision
FROM `single_brain_audit.state_transitions` st
LEFT JOIN `single_brain_audit.state_transitions` child
  ON child.parent_transition_id = st.transition_id
  AND child.to_state LIKE 'action_%'
WHERE st.to_state = 'decision_recorded'
  AND st.transitioned_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
  AND child.transition_id IS NULL
ORDER BY hours_since_decision DESC;
```

**Q3 — drift across operations layer** `[A-Sub]` × `[I-Sub]` × Charter §5 Guardrail substrate:

```sql
WITH er_counts AS (
  SELECT event_type, COUNT(*) AS fires_7d
  FROM `single_brain_audit.exception_registry`
  WHERE surfaced_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
  GROUP BY event_type
),
latency_p95 AS (
  SELECT
    awareness_path,
    APPROX_QUANTILES(latency1_seconds, 100)[OFFSET(95)] AS p95_seconds
  FROM `single_brain_audit.latency_observations`
  WHERE signal_first_seen_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
    AND latency1_seconds IS NOT NULL
  GROUP BY awareness_path
)
SELECT 'exception_fires' AS category, event_type AS metric, fires_7d AS value FROM er_counts
UNION ALL
SELECT 'latency_p95_seconds', awareness_path, p95_seconds FROM latency_p95;
```

**Q4 — strategic-decision-lineage** (tracker entry `strategic-decision-lineage`, deferred to post-W2.6):

> SQL deferred until `strategic_decision_lineage` table exists (currently a tracker entry, unblock-trigger = "≥3 strategic decisions traced manually + operator-felt need"). Schema sketch in meerkat plan §Delta 10 (Phase 7-bis). When materialized, query joins `strategic_decision_lineage` × `state_transitions` × `conference_ledger` on `linked_artifacts_json` array.

**Q5 — Top 3 unresolved FAILURE_FIRE rows ranked by exposure** `[A-Sub]`:

```sql
SELECT
  er.exception_id,
  er.workflow,
  er.category,
  er.narrative,
  er.surfaced_at,
  cl.client_domain,
  cl.contract_value_annual_usd  -- field exists post-Wave-3-CRM-integration; NULL pre-Wave-3
FROM `single_brain_audit.exception_registry` er
LEFT JOIN `single_brain_audit.conference_ledger` cl
  ON er.source_artifact_ref = CONCAT('bq://conference_ledger/', cl.conference_id)
WHERE er.event_type = 'FAILURE_FIRE'
  AND er.resolved_at IS NULL
  AND er.surfaced_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
ORDER BY COALESCE(cl.contract_value_annual_usd, 0) DESC, er.surfaced_at ASC
LIMIT 3;
```

## Implementation deferral

- **Tracker entry ID**: `y-wave-4-surfaces-implementation`
- **Unblock-trigger**: this brief approved by main thread + first prototype (read-only BQ query layer + Slack-DM digest) scoped in Wave 4. No implementation commitment in Wave 1 — this is a constraints document only.
