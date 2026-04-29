# Agent Chatroom Report — Plan Gap-Hunt

**Problem**: Improve the Business Plus Ingestion Simplification + WF-12/WF-11 Refactor plan by identifying MISSED AREAS (prior chatroom already synthesized Approach A/B, PEM, scope reduction).
**Agents**: 3 | **Rounds**: 2
**Date**: 2026-04-13

## Participants

| Agent | Role | Final Confidence |
|-------|------|-----------------|
| A | Systems Architect | 8/10 |
| B | SRE / Operator | 7/10 |
| C | Security / Compliance Engineer | 7/10 |

## Consensus (unanimous by Round 2)

1. **`meeting_cluster_id` (= conferenceId) is mandatory**, not optional. Shared prerequisite for (a) Architect's cross-source joins, (b) SRE's reconciliation cron completeness checks, and (c) Security's DSAR deletion.
2. **`participant_emails[]` as a Pinecone metadata array** enables DSAR delete-by-email via `$in` filter — no full-index scan.
3. **Workspace Events API subscriptions need a renewal workflow** mirroring WF-05a (7d TTL, renew at <24h).
4. **Pub/Sub alone is insufficient.** Dual-trigger: Pub/Sub primary + periodic polling reconciliation sweep. Idempotent via deterministic `record_id` upsert.
5. **Auto-ingestion conflicts with "internal until PM review" SOP.** Either update the SOP, or introduce a quarantine namespace (`caio-pending-review`) gated by sensitivity promotion.
6. **Sensitivity must be DERIVED from WF-12's `sb_category` tag**, not hardcoded `internal`. Fail-closed to `restricted` if tag missing.

## Key Disagreements (user decision needed)

| Topic | Architect | SRE | Security | Recommended resolution |
|-------|-----------|-----|----------|-----------------------|
| **Pre-upgrade meeting backfill** | — | Do one-time sweep for completeness | **HARD OUT OF SCOPE** — cutoff = announce date + 7d | Adopt Security's position; defer to user |
| **Cron hosting** | — | Move renewal + reconciliation to Cloud Scheduler + Cloud Function (escape n8n HTTP sandbox) | Dedicated audited SA, `restricted` output | Both positions are complementary — adopt both |

## New Gaps Surfaced via Cross-Examination

| # | Gap | Raised by | Impact |
|---|-----|-----------|--------|
| N1 | DWD user collision: WF-11 + WF-07 + WF-12 all impersonate `joshdelos@` against Calendar API; share the 60 req/min per-user rate limit | Architect R2 | Hidden 429 bottleneck |
| N2 | `extendedProperties.shared` has 300-char-per-key limit; packing consent + sb_category + cluster_id + teams_added may truncate silently | Architect R2 | Data loss without error |
| N3 | WF-12 appending text to `event.description` defaults to `sendUpdates=all` — would spam 25+ attendees per modified event | Security R2 | UX + CAN-SPAM exposure |
| N4 | Silence-detector false alarms on holidays/shutdowns (Christmas, offsites) | SRE R2 | Oncall alert fatigue |
| N5 | Admin SDK Directory API quota (2,400 qpd) shared across workflows; WF-12 alone = 480 qpd | SRE R1→R2 | Quota exhaustion |
| N6 | Privilege carve-outs missing: legal@, hr@, 1-on-1 HR/legal calls will auto-record — waives attorney-client privilege | Security R2 | Legal exposure |
| N7 | External attendee DSAR blind spot — privacy policy needs AI-processing disclosure + intake endpoint | Security R2 | Regulatory exposure |
| N8 | Reconciliation cron scanning Drive paths becomes a queryable relationship map of exec meetings | Security R2 | New sensitive surface |
| N9 | Query audit log storage paradox — n8n Data Tables creates a new PII store itself subject to GDPR Art. 30; move to BigQuery 90d TTL | SRE R2 | Compounding debt |
| N10 | Pinecone retroactive metadata update = upsert (delete + reinsert); backfill needs dry-run migration script | SRE R2 | Operational cost |

## Unresolved Risks

1. Workspace Events API is Developer Preview — no production SLA. Mitigation: polling fallback. Cannot eliminate.
2. `extendedProperties` 300-char limit needs empirical test before overloading.
3. PM review workflow for quarantined artifacts has no design yet — namespace concept exists, promotion mechanism doesn't.

## Mind-Changes

- **SRE R1 → R2**: Shifted cron hosting from "inside n8n" to "Cloud Scheduler + Cloud Function" — same HTTP sandbox blocker would break reconciliation cron inside n8n.
- **Architect R1 → R2**: Elevated `meeting_cluster_id` from "nice-to-have" to "prerequisite for two other agents' proposals."
- **Security R1 → R2**: Hardened from "backfill raises consent questions" to "backfill is indefensible; explicit out of scope."

## Recommended Action

Add a new section **"Missed-Area Additions (Chatroom Round 2)"** to `reports/scalable-herding-treehouse.md` with:
- 6 consensus items (above) as mandatory plan additions
- 10 newly-surfaced gaps as tracked line items with severity + owner
- 2 user-judgment decisions explicitly flagged (backfill scope, cron hosting)
