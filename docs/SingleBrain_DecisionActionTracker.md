# Single Brain — Decision-Action Tracker

**Status**: v0 — initial tracker per Wave 1 deliverable W1.4
**Date**: 2026-05-12
**Authoritative source**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` §10.9 (schema) + §10.16 (initial 15 rows) + §12.5 (16th row)
**Owner convention**: every row REQUIRES a named owner (defaults to `josh` if not specified). No `TBD` permitted per Codex Round 1 MED-3 fix.
**Review cadence**: bi-weekly Monday via `/sb-eow` skill enforcement. Skill loads this tracker, lists rows where `next_review_date <= TODAY()`, demands operator action before EOW publication.
**Tracker purpose**: register deferred decisions and actions so deferral is *queryable* rather than *forgotten*. Answers W2 CEO question (line 47): "where is the company repeatedly failing to turn decisions into action?"

---

## Schema

Per `reports/i-ll-be-attaching-you-sequential-meerkat.md` §10.9 (Codex Round 1 MED-3 fix):

| Column | Type | Required | Note |
|--------|------|----------|------|
| `id` | STRING | Required | kebab-case unique identifier |
| `title` | STRING | Required | one-line summary |
| `originating_plan` | STRING | Required | file path + section |
| `deferral_reason` | STRING | Required | why not now |
| `unblock_gate` | STRING | Required | concrete condition |
| `owner` | STRING | Required | NAMED PERSON, not TBD — defaults to `josh` if no specific owner |
| `status` | ENUM | Required | `pending` / `unblock-triggered` / `in-progress` / `completed` / `abandoned` / `escalated` |
| `next_review_date` | DATE | Required | bi-weekly Monday default; bumped on each review |
| `escalation_rule` | STRING | Required | text describing what happens if `next_review_date` passes without progress (default: "auto-alert #single-brain-ops-alerts if pending > next_review_date") |
| `sentra_anchor` | STRING | optional | Sentra doc reference if applicable |
| `last_review_at` | TIMESTAMP | optional | populated on review |

---

## Enforcement mechanism

Bi-weekly review is enforced as part of the `/sb-eow` skill (already weekly cadence — see `.claude/skills/sb-eow/SKILL.md`). On every Friday-evening EOW run, the skill:

1. Loads this tracker file from `docs/SingleBrain_DecisionActionTracker.md`.
2. Filters rows where `status = 'pending'` AND `next_review_date <= TODAY()`.
3. Lists those rows in the EOW preflight, blocking EOW publication until the operator (default: `josh`) supplies one of: (a) status change (`unblock-triggered` / `in-progress` / `completed` / `abandoned` / `escalated`), (b) refreshed `next_review_date` with `last_review_at` timestamp, or (c) explicit deferral note appended to the row.
4. Emits the escalation per each row's `escalation_rule` if the review date passes silently between EOW runs — default rule auto-alerts `#single-brain-ops-alerts` so deferrals do not rot unnoticed.

This converts deferral from a write-once forget-forever footnote into a recurring forcing function. The tracker's value compounds only if the review loop runs — `/sb-eow` is the gate.

---

## Active entries (17)

### 1. `fix-b-wf11b-camelcase-fallback`

| Field | Value |
|-------|-------|
| **title** | WF-11b metadata-field fallback for camelCase contract violations |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 10 §10.8 Krez fixture / §11.1 handoff inventory |
| **deferral_reason** | touches shared infra (WF-11b core); awaits explicit user authorization + R3 review per Krez Phase 1 §C2 closeout |
| **unblock_gate** | explicit user OK + R3 review |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W2 line 41-42 (execution memory) |

### 2. `fix-c-bq-audit-error-normalization`

| Field | Value |
|-------|-------|
| **title** | WF-BQ-Audit-Insert error normalization (Krez recovery deferred Fix C) |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 11 §11.1 |
| **deferral_reason** | architectural fix touching shared infra; awaits explicit user OK |
| **unblock_gate** | explicit user OK |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W2 line 41-42 |

### 3. `m4-raw-events-pinecone-namespace`

| Field | Value |
|-------|-------|
| **title** | M4 Pinecone `raw-events` ontology-agnostic namespace (substrate decoupling) |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 7 / Wave 3 deferred items |
| **deferral_reason** | Pinecone dual-write costs over 4-5 weeks; second-vertical bet currently "plausible, not committed" (D2) |
| **unblock_gate** | second-vertical commitment within 6 months OR D2 re-grilled |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W1 line 14 + W1 line 18 (ontology as lens, not schema) |

### 4. `m6-changelog-mv-slack-callback`

| Field | Value |
|-------|-------|
| **title** | Change-log materialized view + Slack PM-Review-callback hook (M6 substrate) |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 10 deferred |
| **deferral_reason** | requires Slack audit scope upgrade + competes with Stage 2 attention |
| **unblock_gate** | Slack `audit` scope + WF-14 prep complete |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W1 line 21 (7 trust questions — who changed it) |

### 5. `m7-contradiction-detection-job`

| Field | Value |
|-------|-------|
| **title** | Daily contradiction-detection job (probe vs live Calendar/Meet/GHL) |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 10 deferred |
| **deferral_reason** | premature without ≥4 weeks of `exception_registry` organic data |
| **unblock_gate** | ≥4 weeks of `exception_registry` organic rows accumulated |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W1 line 21 (what contradicts it) |

### 6. `m13-emergent-pattern-sop`

| Field | Value |
|-------|-------|
| **title** | Emergent-pattern discovery SOP as Tier-3 ritual (Follow-on 1 from World Model Boundary Assessment) |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 10 deferred |
| **deferral_reason** | requires ~30 days of `exception_registry` data as input for pattern recognition |
| **unblock_gate** | ~30 days of `exception_registry` data accumulated |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W3 line 71 (RL inside the company) |

### 7. `m14-runtime-drift-gate`

| Field | Value |
|-------|-------|
| **title** | Runtime drift gate extension (Follow-on 2 from Boundary Register Row 6) |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 10 deferred |
| **deferral_reason** | Phase-2 launch criterion; not in current Wave scope |
| **unblock_gate** | Phase-2 launch decision |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W3 line 79 (memory should not show up everywhere the same way) |

### 8. `y-wave-3-lens-migration`

| Field | Value |
|-------|-------|
| **title** | Migrate `sb_category` / `routing_decision` / `pm_promote_decision` from `conference_ledger` to `lens_decisions` sibling table |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 7 deferred (D5) |
| **deferral_reason** | aggressive lens migration is Y-Wave-3 scope; current cycle only adds lens_decisions as additive sibling (G2), no deprecation |
| **unblock_gate** | second-vertical commitment OR D5 re-grilled |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W1 line 18 |

### 9. `y-wave-4-surfaces-implementation`

| Field | Value |
|-------|-------|
| **title** | Implement CEO / Manager / IC / Agent surfaces (briefs spec'd in W1.5, code deferred to Y-Wave-4) |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 7 deferred (D4) |
| **deferral_reason** | surface implementation requires Y-Wave-2/3 substrate primitives + agent surface trustworthiness |
| **unblock_gate** | surface brief approved + first prototype scoped (likely Manager/Patricia surface first since PM Review is half-built) |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W3 line 79 (surfaces ≠ memory) |

### 10. `drift-detection-runtime`

| Field | Value |
|-------|-------|
| **title** | Behavioral drift detection at runtime — PM Review approval-rate / embedding-score / routing-distribution / latency P95 drift |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 11 §11.3 T4 |
| **deferral_reason** | requires steady-state data; premature without Wave 2 substrate + 30 days production data + state_transitions ≥50 organic rows |
| **unblock_gate** | Wave 2 lands + 30 days production data + `state_transitions` has ≥50 organic rows |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W3 line 85 (pace changes; signals move faster) |

### 11. `event-driven-wake-up`

| Field | Value |
|-------|-------|
| **title** | Event-driven wake-up (Fathom webhook + GHL pipeline-stage webhook) — replaces 30-min polling |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 11 §11.3 T6 |
| **deferral_reason** | data-driven gate — only justified if M10 latency observation shows polling is the bottleneck |
| **unblock_gate** | M10 P95 latency₁ ≥ 25 min for 2 consecutive weeks OR operator-reported lag pain on specific signal class |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W2 line 46 (important work starts when condition changed) |

### 12. `strategic-decision-lineage`

| Field | Value |
|-------|-------|
| **title** | `strategic_decision_lineage` BQ substrate primitive — links high-level decisions (Drive Blueprint commitments, /sb-eow course-of-action, SOP Deviations as decisions, OKR-style commitments) to downstream artifacts |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 11 §11.3 GR3-1 |
| **deferral_reason** | very few strategic decisions exist in queryable form today; building the instrument before there's data risks polite-fiction |
| **unblock_gate** | first ≥3 strategic decisions traced manually + operator-felt need for query surface |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W2 line 47 (CEO question pointability) |

### 13. `learning-agent-row8`

| Field | Value |
|-------|-------|
| **title** | Learning Agent (Boundary Register Row 8) — closes the audit→learning loop per W3 line 71 |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 11 §11.3 GR3-2 + Phase 12 §12.1 Charter §11 Learning posture |
| **deferral_reason** | SB is intentionally audit-and-observability NOW; learning-from-outcomes requires substrate maturity + dedicated build window |
| **unblock_gate** | ≥6 months `state_transitions` + ≥6 months `exception_registry` + `Surface_Agent_v0.md` operational + Phase-3 build window committed with stakeholder buy-in |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W3 line 71 (beginning of reinforcement learning inside the company) |

### 14. `individual-outward-substrate-expansion`

| Field | Value |
|-------|-------|
| **title** | Extend SB substrate to optionally cover personal notes / drafts / private working memory per W4 "memory emerges from individual outward" |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 8 §N2 |
| **deferral_reason** | deliberate scope boundary — SB is team-and-above today; personal memory raises privacy + permission complexity disproportionate to current need |
| **unblock_gate** | operator-validated demand for personal-note substrate (specific use case where personal → team transition would prevent a known loss of context) |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W4 line 7 (a personal note may become a team doc may become a roadmap decision) |

### 15. `triggers-registry-unification`

| Field | Value |
|-------|-------|
| **title** | Unified `triggers_registry` BQ table — federation of schedule + webhook + manual-fire triggers (G7 deferred) |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 7 §G7 / Charter §6 "Trigger-substrate federation" |
| **deferral_reason** | only ~10 active triggers today; mostly documentation exercise at current scale. Becomes load-bearing in Phase 2 / WF-14. |
| **unblock_gate** | Phase 2 / WF-14 starts |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W2 line 46 |

### 17. `wf11-pathz-dsar-slack-audit-log-purge`

| Field | Value |
|-------|-------|
| **title** | WF-11 Path Z duplicate-DM cleanup 2026-05-12: residual Slack workspace audit-log content (DSAR Art. 17 follow-on) |
| **originating_plan** | `reports/glistening-snacking-finch.md` §Phase 6 + `docs/SingleBrain_SOP_Deviations.md` §C5 + R7 privacy-compliance review |
| **deferral_reason** | Operator chose Path 1 (chat.delete via Slack desktop UI) to clean up ~38-41 ricochet DMs containing attendee emails (anna@, daya@, ramona@, patricia@, tina@). chat.delete removed messages from member view + search + history API, but Slack workspace audit log retains pre-deletion content (admin-only access). If any of the 5 attendees files a DSAR Art. 17 erasure request, audit-log entries for the deleted DMs must also be purged (typically requires Slack support ticket on Business+ tier). |
| **unblock_gate** | DSAR Art. 17 erasure request filed by any of: anna@chiefaiofficer.com, daya@chiefaiofficer.com, ramona@chiefaiofficer.com, patricia@chiefaiofficer.com, tina@chiefaiofficer.com — OR — proactive operator decision to purge audit log after R7 Mod #3 retention-policy check |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **action_at_trigger** | (a) Open Slack support ticket requesting audit-log purge for `#single-brain-ops-alerts` channel messages from 2026-05-11T18:30Z through 2026-05-12T14:30Z that contained the 5 attendee email mailto: links. (b) Cross-reference: `record_id = 1yuaX_EIX69zJ9eVOFUlswEQV14ZNC3kl`, `meeting_title = 'CAIO Client Fulfillment | Team Mastermind 2026-05-11'`, `bot_id = B0AS1DPJG5C` (Single Brain bot). (c) Update this tracker entry to `completed` with Slack support ticket reference. |
| **sentra_anchor** | W1 line 21 (trust questions — what data is retained where, by whom, for how long) |

---

### 16. `gitlink-claude-code-security-review-resolve`

| Field | Value |
|-------|-------|
| **title** | Decide on `.claude-code-security-review` gitlink (mode 160000 without `.gitmodules` registration) — drop via `git rm --cached` OR formally register as submodule |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 12 §12.5 |
| **deferral_reason** | pre-existing gitlink without `.gitmodules` registration; not in scope of Phase 11 §What's Uncommitted triage |
| **unblock_gate** | operator decision (next dev session OR when submodule actually used) |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-18 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | (none — operational/repo-hygiene concern, not Sentra-anchored) |

---

### 18. `client-fulfillment-drive-ingest-deferred`

| Field | Value |
|-------|-------|
| **title** | Decide whether to ingest Client Fulfillment Shared Drive (`0AP5Cm7984RIpUk9PVA`) into Pinecone — and if so, amend Charter §10.2 to name it as a scope-included Drive |
| **originating_plan** | `reports/verify-and-provide-clarity-jazzy-dolphin.md` (Part 2 + gate C5) + lessons appendix `reports/verify-and-provide-clarity-jazzy-dolphin-lessons.md` (insight §6) |
| **deferral_reason** | Charter §10.2 names only `Single Brain — Raw` + `Single Brain — Promoted` as ingestion-scope Drives. Per §10.3, scope expansion requires Charter amendment, not silent extension. Operator has not yet named a business need for Drive ingest that warrants amendment overhead during the active G-A/G-B/G-C gating chain. |
| **unblock_gate** | EITHER (a) operator-validated business need surfaces (specific client engagement requires Drive-content semantic search), OR (b) G-A criteria 2+3 clear AND Stage 2 ratification lands AND operator picks up the engagement explicitly |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-05-26 |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W4 line 7 (memory emerges through transitions — Drive is the team-doc tier, would extend SB's team-level substrate beyond the two currently-named Drives) |

---

## Footer — enforcement cross-link

Bi-weekly review enforcement is implemented in the `/sb-eow` skill — specifically `.claude/skills/sb-eow/SKILL.md` Step 2.10 (Round 5 alert convention). The skill is the canonical surface for surfacing rows where `next_review_date <= TODAY()` and for emitting `#single-brain-ops-alerts` escalations when the date passes without a status change.

**Governance owner**: `josh` — owns tracker integrity, row additions/closures, schema evolution. Tracker mutations land via normal PR/commit flow; row closures (`status` → `completed` / `abandoned`) require a one-line `last_review_at` timestamp note in the row's footer when the operator updates it inside the EOW loop.

**Tracker lineage**: this is the v0 instance. Schema or process changes route through an SOP Deviation entry (`docs/SingleBrain_SOP_Deviations.md`) before edits to this file's Schema or Enforcement sections.
