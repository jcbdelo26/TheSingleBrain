# Surface — IC / Channel Operator (v0)

**Status**: v0 brief per Wave 1 deliverable W1.5
**Date**: 2026-05-12
**Authoritative source**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` §10.10 (canonical structure)
**Implementation deferral**: tracker entry `y-wave-4-surfaces-implementation` in `docs/SingleBrain_DecisionActionTracker.md`
**Charter cross-ref**: `docs/SingleBrain_Substrate_Charter_v0.md` §3 (Interface philosophy) + §10 (Substrate scope boundary)

## Role

Serves channel operators — Ramona, fulfillment ICs, per-client account leads. Channel-scoped intelligence: "what did they say last call?", "what commitments did we make?", "where are we contradicting ourselves between sales and fulfillment?". Per Sentra W3 line 79, this surface "summarizes" and "connects two things nobody realized were related" — but scoped to the IC's channel-team membership, not org-wide.

Representative questions:
1. "What did Frazer say about us in the last 30 days?"
2. "What commitments did we make to baseplane in the last 2 weeks?"
3. "Surface contradictions between sales discovery and fulfillment kickoff for this client."

## Current-usable substrate (TODAY, pre-Wave-2)

- `query_audit` (read history — IC sees their own prior queries) ✓
- `conference_ledger` (per-conference details, scoped to channel-team rows) ✓
- Fathom transcript chunks via Pinecone `caio-engagements` namespace (filtered by `conference_id` ∈ channel-team's client set) ✓
- `client_folder_registry` (own-channel client metadata only) ✓

## Future-dependency substrate (post-Wave-2 only)

- `state_transitions` (per-client lineage — post W2.3)
- Pinecone `raw-events` namespace (post M4 — deferred per D2)
- Agent surface for natural-language query (post Wave 4 — gated on `Surface_Agent_v0`)
- `v_engagement_with_lens` (channel-filtered view — post W2.5)

## Sensitivity envelope (LOW-2 RBAC)

| Classification | Reads allowed | Reads forbidden | Writes allowed |
|---|---|---|---|
| public | yes | — | no |
| internal | yes (scoped to channel-team rows ONLY) | cross-channel `internal` | no |
| confidential | yes (scoped to channel-team rows ONLY) | cross-channel `confidential` | no |
| privileged | — | yes (CEO-only) | no |

- **Authentication required**: yes — Slack channel membership check + email-domain allowlist. The IC operating in the baseplane channel reads baseplane rows; the same IC opening the gould channel reads gould rows. Cross-client read is explicitly denied at query time, not at result-filter time (deny-at-source per Charter §3 RBAC enforcement).
- **Writes**: NONE. ICs consume — they do not Promote/Reject (that's the manager surface) and they do not produce substrate.

## Latency tolerance

- P95 latency₁ (utterance → channel-queryable) ≤ 30 min for routine queries. Source: M10 latency₁.
- Flexible if PM Review pending — IC queries on `pending_classification` rows return with a "pending PM Review" badge rather than the routed answer.
- Acceptable degradation: 45-min P95 during onboarding-week spikes.

## Query patterns (illustrative, not implementation)

1. "What did Frazer say about us in the last 30 days?" — Pinecone `caio-engagements` semantic search filtered on `client_domain='frazer'` × time-window 30d. Joined with `conference_ledger` for citation.
2. "What commitments did we make to baseplane in the last 2 weeks?" — `state_transitions` lineage filter on `event_type='commitment_made'` × `client_domain='baseplane'`. Pre-W2.3, falls back to Pinecone retrieval over conference transcripts with commitment-pattern lexicon.
3. "Surface contradictions between sales discovery and fulfillment kickoff for this client" — cross-conference Pinecone similarity ranked by semantic-divergence score; joins `conference_ledger.sb_category` IN ('sales_discovery','fulfillment_kickoff').
4. "Which client conversations referenced [topic X] this quarter?" — Pinecone semantic over channel-scoped rows.
5. "Show me the last 5 commitments I personally made in client calls" — `query_audit` + `state_transitions` joined on actor_email.

## Implementation deferral

- **Tracker entry ID**: `y-wave-4-surfaces-implementation`
- **Unblock-trigger**: this brief approved + Surface_Agent_v0 prototyped (the IC surface depends on agent-mediated natural-language query in production form). Direct BQ console access for ICs is NOT in scope — the IC surface is always agent-mediated or Slack-mediated, never raw BQ.
