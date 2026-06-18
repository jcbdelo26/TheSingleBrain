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

### Illustrative SQL (post-Wave-2 schema — DRAFT, not implementation)

IC surface is **channel-scoped** — all SQL must include `WHERE cl.client_domain IN UNNEST(@allowed_client_domains)` (parameterized at session start by the agent-mediated layer per the brief's Sensitivity envelope). Pinecone queries are agent-translated and audited via `query_audit`. Direct BQ console access for ICs is OUT OF SCOPE.

**Q1 — "What did Frazer say about us in the last 30 days?"** `[I-Sub]` × Pinecone:

```sql
-- IC issues NL query; agent translates to:
-- Step 1: Pinecone semantic search (caio-engagements namespace) filtered on metadata.client_domain='frazer.com' AND metadata.meeting_date >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
-- Step 2: join hits with conference_ledger for citation:
SELECT
  cl.conference_id,
  cl.meeting_title,
  cl.meeting_date,
  cl.organizer_email,
  pc.pinecone_record_id,
  pc.score AS semantic_relevance
FROM UNNEST(@pinecone_hits) pc
JOIN `single_brain_audit.conference_ledger` cl
  ON cl.conference_id = pc.conference_id
WHERE cl.client_domain IN UNNEST(@allowed_client_domains)
  AND cl.client_domain = 'frazer.com'
ORDER BY cl.meeting_date DESC, pc.score DESC;
```

**Q2 — commitments to baseplane (2w)** `[A-Sub]` × W2.3 `state_transitions`:

```sql
SELECT
  st.transition_id AS commitment_id,
  st.entity_id AS conference_id,
  cl.meeting_title,
  cl.meeting_date,
  JSON_EXTRACT_SCALAR(st.transition_evidence_json, '$.commitment_text') AS commitment,
  JSON_EXTRACT_SCALAR(st.transition_evidence_json, '$.deadline') AS commitment_deadline
FROM `single_brain_audit.state_transitions` st
JOIN `single_brain_audit.conference_ledger` cl
  ON cl.conference_id = st.entity_id
WHERE st.to_state = 'commitment_made'
  AND st.transitioned_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 14 DAY)
  AND cl.client_domain = 'baseplane.ai'
  AND cl.client_domain IN UNNEST(@allowed_client_domains)
ORDER BY st.transitioned_at DESC;
```

**Q3 — discovery↔fulfillment contradiction surface** `[I-Sub]` × `[I-Lens]` × Pinecone:

```sql
-- Agent computes semantic divergence cross-conference (Pinecone-side).
-- This BQ join provides the citation set for the divergence result:
WITH client_pair AS (
  SELECT
    cl.conference_id,
    cl.sb_category,
    cl.meeting_date,
    cl.client_domain
  FROM `single_brain_audit.conference_ledger` cl
  WHERE cl.client_domain = @target_client_domain
    AND cl.client_domain IN UNNEST(@allowed_client_domains)
    AND cl.sb_category IN ('sales_discovery','fulfillment_kickoff')
    AND cl.created_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
)
SELECT
  discovery.conference_id AS discovery_conf,
  fulfillment.conference_id AS fulfillment_conf,
  TIMESTAMP_DIFF(fulfillment.meeting_date, discovery.meeting_date, DAY) AS days_between
FROM client_pair discovery
JOIN client_pair fulfillment
  ON fulfillment.sb_category = 'fulfillment_kickoff'
  AND discovery.sb_category = 'sales_discovery'
  AND fulfillment.meeting_date > discovery.meeting_date
ORDER BY days_between ASC;
-- Agent runs Pinecone similarity on the (discovery_conf, fulfillment_conf) pair vectors,
-- surfacing divergent statement clusters.
```

**Q4 — topic search (quarter, channel-scoped)** `[I-Sub]` × Pinecone:

```sql
-- Agent issues Pinecone query with metadata.client_domain IN @allowed_client_domains
-- AND metadata.meeting_date >= DATE_TRUNC(CURRENT_DATE(), QUARTER)
-- Returns: conference_id list ranked by topic-relevance score.
-- BQ-side citation join:
SELECT
  cl.conference_id,
  cl.meeting_title,
  cl.meeting_date,
  cl.sb_category,
  pc.score
FROM UNNEST(@pinecone_hits) pc
JOIN `single_brain_audit.conference_ledger` cl
  ON cl.conference_id = pc.conference_id
WHERE cl.client_domain IN UNNEST(@allowed_client_domains)
  AND cl.meeting_date >= DATE_TRUNC(CURRENT_DATE(), QUARTER)
ORDER BY pc.score DESC
LIMIT 10;
```

**Q5 — my last 5 personal commitments** `[A-Sub]` × `[I-Sub]` × `query_audit`:

```sql
SELECT
  st.transition_id AS commitment_id,
  st.entity_id AS conference_id,
  cl.meeting_title,
  cl.meeting_date,
  JSON_EXTRACT_SCALAR(st.transition_evidence_json, '$.commitment_text') AS commitment,
  JSON_EXTRACT_SCALAR(st.transition_evidence_json, '$.commitment_speaker_email') AS made_by
FROM `single_brain_audit.state_transitions` st
JOIN `single_brain_audit.conference_ledger` cl
  ON cl.conference_id = st.entity_id
WHERE st.to_state = 'commitment_made'
  AND JSON_EXTRACT_SCALAR(st.transition_evidence_json, '$.commitment_speaker_email') = @ic_email
  AND cl.client_domain IN UNNEST(@allowed_client_domains)
ORDER BY st.transitioned_at DESC
LIMIT 5;
```

## Implementation deferral

- **Tracker entry ID**: `y-wave-4-surfaces-implementation`
- **Unblock-trigger**: this brief approved + Surface_Agent_v0 prototyped (the IC surface depends on agent-mediated natural-language query in production form). Direct BQ console access for ICs is NOT in scope — the IC surface is always agent-mediated or Slack-mediated, never raw BQ.
