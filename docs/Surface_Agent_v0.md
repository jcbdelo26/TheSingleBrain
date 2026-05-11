# Surface — Agent / LLM Caller (v0)

**Status**: v0 brief per Wave 1 deliverable W1.5
**Date**: 2026-05-12
**Authoritative source**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` §10.10 (canonical structure)
**Implementation deferral**: tracker entry `y-wave-4-surfaces-implementation` in `docs/SingleBrain_DecisionActionTracker.md`
**Charter cross-ref**: `docs/SingleBrain_Substrate_Charter_v0.md` §3 (Interface philosophy) + §10 (Substrate scope boundary)

## Role

Serves the LLM caller — future MCP integration, automation scripts, agent-mediated queries from upstream surfaces (CEO / Manager / IC). **Per Sentra W3 line 84 + Charter §3 (Interface philosophy): the agent is TOOL, not delegate. Humans retain decision authority. The agent surfaces structured reads; it never mutates a decision point.** Per Sentra W4 line 51 ("the same question should not produce the same answer for everyone") — the agent's answer is shaped by the calling surface's RBAC context, not by the agent's own identity.

Representative questions:
1. "Return last 10 `conference_ledger` rows where `match_method='matched_direct'`."
2. "Aggregate `exception_registry` counts by `event_type` for last 90 days."
3. "Resolve `client_domain='baseplane'` to canonical `domain_key` + all aliases."

## Current-usable substrate (TODAY, pre-Wave-2)

- `conference_ledger` (structured rows queryable via BQ MCP — read-only) ✓
- `query_audit` (read-trace ledger — every agent read leaves a row) ✓
- `domain_alias` (post-Layer-2 v1 — canonical resolution for the alias-lookup query pattern) ✓

## Future-dependency substrate (post-Wave-2 only)

- Pinecone `raw-events` namespace (post M4 — deferred per D2)
- `state_transitions` (post W2.3)
- `v_engagement_with_lens` view (post W2.5) — **CRITICAL**: agent reads this view, NOT `conference_ledger.sb_category` directly. This is the consumer that motivated G2 (lens_decisions sibling table). Lens decisions are queryable-but-not-coupled — the agent can answer "what lens was applied?" without the lens being baked into ledger rows.
- `strategic_decision_lineage` (post tracker unblock — read-only for agent)
- `exception_registry` (post W2.6 — read-only for agent)

## Sensitivity envelope (LOW-2 RBAC)

| Classification | Reads allowed | Reads forbidden | Writes allowed |
|---|---|---|---|
| public | yes | — | no |
| internal | yes | — | no |
| confidential | — | yes | no |
| privileged | — | yes | no |

- **Authentication required**: yes — SA JWT + agent-specific allowlist (no agent yet operational; this is forward-looking).
- **Reads allowed**: `internal` ONLY. NO `confidential`. NO `privileged`. The agent is the **least-trusted surface** in the LOW-2 RBAC model — confidential and privileged rows are reachable only via human-mediated surfaces (Manager, CEO).
- **Writes EXPLICITLY DISALLOWED**: read-only by design. Per Charter §3 Interface philosophy, the agent cannot mutate decision points. No Promote/Reject. No `conference_ledger` UPDATE/INSERT. No `state_transitions` writes. The agent reads the substrate; humans (or human-authored workflows) write it.

## Latency tolerance

- P95 latency₁ ≤ 15 min for agent-queryable surface. Tighter than human surfaces because **agents will act faster than humans** — stale data for an agent compounds across automated downstream actions in ways stale data for a human does not.
- Acceptable degradation: NONE during automation-active windows. If latency₁ exceeds 15 min, the agent surface should return a `staleness_warning` field rather than silently serve stale data.

## Query patterns (illustrative, not implementation)

1. "Return last 10 `conference_ledger` rows where `match_method='matched_direct'`" — structured BQ read, filter on enum value.
2. "Aggregate `exception_registry` counts by `event_type` for last 90 days" — GROUP BY query for failure-mode trend analysis.
3. "Resolve `client_domain='baseplane'` to canonical `domain_key` + all aliases" — `domain_alias` lookup; returns canonical + alias list.
4. "Return `v_engagement_with_lens` rows for client_domain X with applied_lens='manager_pm_review'" — lens-tagged view read; agent never sees the lens-decision logic itself.
5. "Has `conference_id` X been classified yet?" — boolean state probe for downstream automation.

### Illustrative SQL (post-Wave-2 schema — DRAFT, not implementation)

Agent surface is **deterministic, parameterized, read-only**. NO raw transcript reads. All queries deny-at-source for `confidential`/`privileged` rows via RBAC enforcement layer (Wave-4 prerequisite). Each query MUST return a `staleness_warning` discriminator when underlying `latency_observations.latency1_seconds` > 900 (15 min) for the underlying source rows.

**Q1 — last 10 `matched_direct` rows** `[F-Sub]`:

```sql
SELECT
  cl.conference_id,
  cl.meeting_title,
  cl.client_domain,
  cl.match_method,
  cl.match_confidence,
  cl.created_at,
  CASE
    WHEN lo.latency1_seconds > 900 THEN 'staleness_warning'
    ELSE NULL
  END AS staleness_warning
FROM `single_brain_audit.conference_ledger` cl
LEFT JOIN `single_brain_audit.latency_observations` lo USING (conference_id)
WHERE cl.match_method = 'matched_direct'
  AND cl.sensitivity NOT IN ('confidential','privileged')
ORDER BY cl.created_at DESC
LIMIT 10;
```

**Q2 — `exception_registry` event_type aggregation (90d)** `[A-Sub]`:

```sql
SELECT
  er.event_type,
  er.category,
  COUNT(*) AS fires_90d,
  COUNT(DISTINCT er.workflow) AS distinct_workflows,
  MIN(er.surfaced_at) AS first_seen,
  MAX(er.surfaced_at) AS last_seen
FROM `single_brain_audit.exception_registry` er
WHERE er.surfaced_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
GROUP BY er.event_type, er.category
ORDER BY fires_90d DESC;
```

**Q3 — canonical `domain_alias` resolution** `[F-Sub]`:

```sql
SELECT
  da_canonical.domain_key AS canonical_domain,
  ARRAY_AGG(DISTINCT da_aliases.alias_value ORDER BY da_aliases.alias_value) AS aliases,
  ARRAY_AGG(DISTINCT da_aliases.alias_source ORDER BY da_aliases.alias_source) AS alias_sources
FROM `single_brain_audit.domain_alias` da_canonical
LEFT JOIN `single_brain_audit.domain_alias` da_aliases
  ON da_aliases.domain_key = da_canonical.domain_key
  AND da_aliases.is_canonical = FALSE
WHERE da_canonical.is_canonical = TRUE
  AND (
    da_canonical.domain_key = @lookup_domain
    OR LOWER(da_canonical.alias_value) = LOWER(@lookup_domain)
    OR EXISTS (
      SELECT 1 FROM `single_brain_audit.domain_alias` da_match
      WHERE da_match.domain_key = da_canonical.domain_key
        AND LOWER(da_match.alias_value) = LOWER(@lookup_domain)
    )
  )
GROUP BY da_canonical.domain_key;
```

**Q4 — lens-tagged engagement read** `[F-Lens]` × Charter §1 row 1:

```sql
SELECT
  vel.conference_id,
  vel.client_domain,
  vel.action_type,
  vel.pm_promote_lens_value AS pm_promote_decision,
  vel.pm_promote_lens_decided_at,
  vel.sb_category_lens_value AS sb_category_decision,
  vel.routing_lens_value AS routing_decision
FROM `single_brain_audit.v_engagement_with_lens` vel
WHERE vel.client_domain = @target_client_domain
  AND vel.sensitivity NOT IN ('confidential','privileged')
  AND vel.pm_promote_lens_value IS NOT NULL  -- lens applied
ORDER BY vel.pm_promote_lens_decided_at DESC
LIMIT 50;
-- Agent receives lens values BUT not the lens-decision rationale (that lives in lens_decisions.evidence_json which agent surface does not query).
```

**Q5 — boolean classification probe** `[F-Sub]`:

```sql
SELECT
  cl.conference_id,
  cl.processing_status,
  cl.action_type,
  COALESCE(ld.is_current, FALSE) AS has_pm_decision,
  ld.lens_value AS pm_decision_value,
  CASE
    WHEN cl.action_type IS NULL THEN 'pending_classification'
    WHEN ld.is_current = TRUE THEN 'classified_with_decision'
    WHEN cl.action_type IS NOT NULL THEN 'classified_no_decision'
  END AS classification_state
FROM `single_brain_audit.conference_ledger` cl
LEFT JOIN `single_brain_audit.lens_decisions` ld
  ON ld.entity_id = cl.conference_id
  AND ld.decision_type = 'pm_promote'
  AND ld.is_current = TRUE
WHERE cl.conference_id = @conference_id
  AND cl.sensitivity NOT IN ('confidential','privileged');
```

## Implementation deferral

- **Tracker entry ID**: `y-wave-4-surfaces-implementation`
- **Unblock-trigger**: this brief approved + MCP server scaffolding scoped + RBAC enforcement layer (deny-at-source for `confidential`/`privileged`) implemented as a Wave-4 prerequisite. The agent surface is the consumer that motivated the G2 lens_decisions sibling design — Wave-4 prototype must demonstrate `v_engagement_with_lens` reads working without coupling lens logic to ledger rows.
