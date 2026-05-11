# Surface — Manager (v0)

**Status**: v0 brief per Wave 1 deliverable W1.5
**Date**: 2026-05-12
**Authoritative source**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` §10.10 (canonical structure)
**Implementation deferral**: tracker entry `y-wave-4-surfaces-implementation` in `docs/SingleBrain_DecisionActionTracker.md`
**Charter cross-ref**: `docs/SingleBrain_Substrate_Charter_v0.md` §3 (Interface philosophy) + §10 (Substrate scope boundary)

## Role

Serves Patricia (PM) and the Ramona-pattern operations head. Manages PM Review velocity, decision queue throughput, carve-out distribution, and onboarding-blocker triage. Per Sentra W4 line 57: "What is actually blocking onboarding?" — the manager surface is where that question gets a queryable answer. Per W3 line 79, this surface "warns" and "connects" — it does not stay quiet.

Representative questions:
1. "What's in the PM Review queue right now?"
2. "Which conferences from this week got carve-outs (legal/external-org) and why?"
3. "How many `exception_registry` HUMAN_CORRECTION rows fired this week, and which clients are over-represented?"

## Current-usable substrate (TODAY, pre-Wave-2)

- `conference_ledger` (PM Review status per row, `sb_category`, `client_domain`) ✓
- Slack PM-Review DMs (manager's primary surface today — the **2026-05-11 end-to-end Promote validation** empirically confirms this flow: audit JSON `wf11-node14a-recovery-postpromote-verification-2026-05-11.json` shows jcbdelossantos.va Promote-button click → ledger row updated → downstream Drive promote within latency₂ envelope) ✓
- `client_folder_registry` (canonical client roster) ✓
- `domain_alias` (post-Layer-2 v1 — domain-key canonicalization for cross-spelling matching) ✓

## Future-dependency substrate (post-Wave-2 only)

- `lens_decisions` (Patricia's PM-Review-specific lens — post W2.5)
- `exception_registry` FAILURE_FIRE rows (recovery surface — post W2.6)
- `v_engagement_with_lens` view (joined view, lens-tagged not lens-coupled — post W2.5)
- `latency_observations` view (manager-facing PM-Review SLA dashboard — post W2.4)

## Sensitivity envelope (LOW-2 RBAC)

| Classification | Reads allowed | Reads forbidden | Writes allowed |
|---|---|---|---|
| public | yes | — | no |
| internal | yes | — | Promote/Reject button via WF-11b-Commands |
| confidential | yes | — | Promote/Reject button via WF-11b-Commands |
| privileged | — | yes (CEO-only) | no |

- **Authentication required**: yes — Slack OAuth + identity allowlist (jcbdelossantos.va validated 2026-05-11 against WF-11b-Commands signature verification). Writes are gated by Slack interactive-component signature (`X-Slack-Signature` HMAC).
- **Writes allowed**: Promote and Reject button clicks ONLY. Manager cannot directly mutate `conference_ledger` rows via BQ — all writes route through WF-11b-Commands with audit trail.

## Latency tolerance

- P95 latency₂ (utterance → PM-DM-landed) ≤ 30 min. Source: M10 latency₂ definition.
- P95 latency₁ irrelevant — manager does not query Pinecone directly today; queries route through structured `conference_ledger`.
- Acceptable degradation: 45-min P95 during Friday EOW windows.

## Query patterns (illustrative, not implementation)

1. "What's in the PM Review queue right now?" — `conference_ledger` filter on `pm_review_status='pending'` ordered by conference_start_time desc.
2. "Which conferences this week got carve-outs (legal/external-org) and why?" — join `conference_ledger` × `exception_registry` event_type IN ('LEGAL_CARVEOUT','EXTERNAL_ORG_CARVEOUT').
3. "How many `exception_registry` HUMAN_CORRECTION rows fired this week?" — `exception_registry` count by event_type, grouped by client_domain.
4. "Show me PM-Review velocity by client_domain for the last 30 days" — `latency_observations` × `conference_ledger` grouped by client_domain, P50/P95 over PM-Review lifecycle.
5. "Which clients have ≥3 unresolved Reject decisions in the trailing 14 days?" — onboarding-blocker signal.

### Illustrative SQL (post-Wave-2 schema — DRAFT, not implementation)

Manager surface reads PM-Review queue + carve-out registry + PM-velocity metrics. Sensitivity envelope = `internal` + `confidential`; `privileged` reads forbidden.

**Q1 — PM Review queue right now** `[F-Sub]` × `[A-Sub]`:

```sql
SELECT
  cl.conference_id,
  cl.meeting_title,
  cl.organizer_email,
  cl.meeting_date,
  cl.client_domain,
  TIMESTAMP_DIFF(CURRENT_TIMESTAMP(), cl.pm_dm_landed_at, MINUTE) AS minutes_waiting
FROM `single_brain_audit.conference_ledger` cl
WHERE cl.action_type = 'ESCALATE_PM_REVIEW'
  AND cl.processing_status = 'pm_escalation'
  AND NOT EXISTS (
    SELECT 1 FROM `single_brain_audit.lens_decisions` ld
    WHERE ld.entity_id = cl.conference_id
      AND ld.decision_type = 'pm_promote'
      AND ld.is_current = TRUE
  )
ORDER BY cl.pm_dm_landed_at ASC;
```

**Q2 — carve-outs this week** `[A-Sub]` × W2.1 `action_type` enum:

```sql
SELECT
  cl.client_domain,
  cl.action_type,
  cl.sb_exempt_reason,
  COUNT(*) AS fires_7d
FROM `single_brain_audit.conference_ledger` cl
WHERE cl.action_type IN ('SKIP_EXTERNAL_ORG','SKIP_LEGAL_CARVE_OUT')
  AND cl.created_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY cl.client_domain, cl.action_type, cl.sb_exempt_reason
ORDER BY fires_7d DESC;
```

**Q3 — HUMAN_CORRECTION fires by client_domain** `[A-Sub]` × `[I-Sub]`:

```sql
SELECT
  cl.client_domain,
  COUNT(DISTINCT er.exception_id) AS corrections_7d,
  STRING_AGG(DISTINCT er.category) AS categories
FROM `single_brain_audit.exception_registry` er
JOIN `single_brain_audit.conference_ledger` cl
  ON er.source_artifact_ref = CONCAT('bq://conference_ledger/', cl.conference_id)
WHERE er.event_type = 'HUMAN_CORRECTION'
  AND er.surfaced_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY cl.client_domain
ORDER BY corrections_7d DESC;
```

**Q4 — PM-Review velocity by client_domain (30d)** `[A-Sub]` × Charter §1 row 3 × W2.4 latency view:

```sql
SELECT
  cl.client_domain,
  COUNT(*) AS pm_reviews_30d,
  APPROX_QUANTILES(lo.latency2_seconds, 100)[OFFSET(50)] AS p50_human_aware_seconds,
  APPROX_QUANTILES(lo.latency2_seconds, 100)[OFFSET(95)] AS p95_human_aware_seconds
FROM `single_brain_audit.conference_ledger` cl
JOIN `single_brain_audit.latency_observations` lo
  ON lo.conference_id = cl.conference_id
WHERE cl.action_type = 'ESCALATE_PM_REVIEW'
  AND lo.awareness_path = 'pm_review'
  AND lo.latency2_seconds IS NOT NULL
  AND cl.created_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY cl.client_domain
ORDER BY pm_reviews_30d DESC;
```

**Q5 — clients with ≥3 unresolved Reject decisions (14d)** `[F-Lens]` × W2.5 `lens_decisions`:

```sql
SELECT
  cl.client_domain,
  COUNT(DISTINCT ld.entity_id) AS reject_count_14d
FROM `single_brain_audit.lens_decisions` ld
JOIN `single_brain_audit.conference_ledger` cl
  ON ld.entity_id = cl.conference_id
WHERE ld.decision_type = 'pm_promote'
  AND ld.lens_value = 'reject'
  AND ld.is_current = TRUE
  AND ld.decided_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 14 DAY)
GROUP BY cl.client_domain
HAVING reject_count_14d >= 3
ORDER BY reject_count_14d DESC;
```

## Implementation deferral

- **Tracker entry ID**: `y-wave-4-surfaces-implementation`
- **Unblock-trigger**: this brief approved by main thread + first prototype (Slack slash-command for queue status + BQ-backed dashboard) scoped in Wave 4. The 2026-05-11 Promote validation is the empirical baseline for what this surface looks like today; prototype must preserve that flow.
