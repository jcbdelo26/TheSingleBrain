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

## Implementation deferral

- **Tracker entry ID**: `y-wave-4-surfaces-implementation`
- **Unblock-trigger**: this brief approved + MCP server scaffolding scoped + RBAC enforcement layer (deny-at-source for `confidential`/`privileged`) implemented as a Wave-4 prerequisite. The agent surface is the consumer that motivated the G2 lens_decisions sibling design — Wave-4 prototype must demonstrate `v_engagement_with_lens` reads working without coupling lens logic to ledger rows.
