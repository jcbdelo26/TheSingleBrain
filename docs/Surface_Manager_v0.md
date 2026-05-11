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

## Implementation deferral

- **Tracker entry ID**: `y-wave-4-surfaces-implementation`
- **Unblock-trigger**: this brief approved by main thread + first prototype (Slack slash-command for queue status + BQ-backed dashboard) scoped in Wave 4. The 2026-05-11 Promote validation is the empirical baseline for what this surface looks like today; prototype must preserve that flow.
