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

## Implementation deferral

- **Tracker entry ID**: `y-wave-4-surfaces-implementation`
- **Unblock-trigger**: this brief approved by main thread + first prototype (read-only BQ query layer + Slack-DM digest) scoped in Wave 4. No implementation commitment in Wave 1 — this is a constraints document only.
