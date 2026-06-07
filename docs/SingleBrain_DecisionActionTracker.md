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

## Active entries (31)

### 1. `fix-b-wf11b-camelcase-fallback`

| Field | Value |
|-------|-------|
| **title** | WF-11b metadata-field fallback for camelCase contract violations |
| **originating_plan** | `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 10 §10.8 Krez fixture / §11.1 handoff inventory |
| **deferral_reason** | touches shared infra (WF-11b core); awaits explicit user authorization + R3 review per Krez Phase 1 §C2 closeout |
| **unblock_gate** | explicit user OK + R3 review |
| **owner** | josh |
| **status** | pending |
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 |
| **last_review_at** | 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26") |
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
| **next_review_date** | 2026-06-08 (bumped from 2026-05-26 per bulk-bump 2026-05-26; gate (a) still no business need named; gate (b) has partial progress because G-A criterion 2 closed 2026-05-28 via WF-11 exec `71889`, but this row still needs operator-validated Drive-ingest business need or explicit pickup after the active apply chain stabilizes) |
| **last_review_at** | 2026-05-28 (Round 5 status refreshed: G-A criterion 2 SATISFIED via repeat induced-test PASS, but no new client-fulfillment Drive business need named; status remains pending) |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if next_review_date passes without status change |
| **sentra_anchor** | W4 line 7 (memory emerges through transitions — Drive is the team-doc tier, would extend SB's team-level substrate beyond the two currently-named Drives) |

---

### 19. `conference-transcripts-bq-table-prebuild-gate-passing`

| Field | Value |
|-------|-------|
| **title** | BQ table `conference_transcripts` — Pre-build Gate outcome PASSING (all 3 questions YES); **APPLIED 2026-05-27 via A2 `radiant-meadow-bison`** (dataset reconciliation below) |
| **originating_plan** | `reports/we-want-to-plan-modular-lollipop.md` Unit U8a (verbatim-substrate-pivot, SHA `5a09548`) |
| **prebuild_gate_q1** | YES — Will be re-queried on every Hermes citation anchor, every R7 audit pass, every DSAR fulfillment, every backfill priority recompute. High-frequency reuse. |
| **prebuild_gate_q2** | YES — As K2 multi-consumer RBAC fires (Manager-surface, IC-surface agents), the table's authz JOIN with `client_scope_assignments` evolves; as Wave 3 lens-lift fires, the bridge column lifecycle changes. |
| **prebuild_gate_q3** | YES — Hermes today; future retrieval agents; post-call analytics; DSAR processor; counsel audit workflows. ≥4 concrete future callers. |
| **gate_verdict** | PASS (all 3 YES) |
| **adr_link** | [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](adr/0002-substrate-owns-verbatim-drive-ephemeral.md) |
| **unblock_trigger** | N/A (passing). Apply gated on (a) counsel deferred-release gate per Unit U17, (b) spec-merge PR-2 Substrate Contracts landing. **Both satisfied before A2 fire** (counsel State A archived; `/batch` Phase 2 OK recorded). |
| **owner** | josh |
| **status** | completed |
| **applied_evidence** | **APPLIED 2026-05-27** via A2 `radiant-meadow-bison` (`active/verification/radiant-meadow-bison-apply-result-2026-05-27.json`), location US, `numRows=0`, 24-field schema. **Dataset reconciliation:** the row title originally named `caio-engagements.conference_transcripts`; the table was actually created in dataset **`high-bee-492616-f4.single_brain_audit`** (the canonical audit dataset, not a `caio-engagements` dataset). Title corrected above. A3 `lustrous-cascade-otter` then live-wired the writer node (X4 MERGE) into WF-11 and the targeted smoke proved a write+tombstone round-trip 2026-05-28. |
| **next_review_date** | CLOSED 2026-05-27 (applied). |
| **last_review_at** | 2026-05-30 (SoT-alignment reconciliation: substrate APPLIED by A2, live-wired by A3; status `pending_apply` → `completed`). |
| **escalation_rule** | closed; no auto-alert. Schema evolution (Wave 3 lens-lift bridge-column lifecycle) tracked separately if/when it fires. |
| **sentra_anchor** | W6 line 22 (factual memory requires durable source-pointing provenance — `content_hash` + `source_drive_id` columns satisfy this) |

---

### 20. `pinecone-caio-engagements-transcripts-namespace-prebuild-gate-passing`

| Field | Value |
|-------|-------|
| **title** | Pinecone namespace `caio-engagements-transcripts` — Pre-build Gate outcome PASSING (all 3 questions YES); **APPLIED/INITIALIZED 2026-05-28 via A3 namespace-init** |
| **originating_plan** | `reports/we-want-to-plan-modular-lollipop.md` Unit U8a (Pinecone half) + Unit U14 (Builder tier lock) |
| **prebuild_gate_q1** | YES — Every Hermes semantic-search call, every multi-factor backfill query, every re-embed dry-run hits this namespace. High-frequency reuse. |
| **prebuild_gate_q2** | YES — Charter §9.2 Wave 3 lens-lift will require re-index; K2 contract evolution (per Unit U8b) may require metadata schema additions; new consumer agents may demand namespace partitioning. |
| **prebuild_gate_q3** | YES — Hermes today; future retrieval agents; DR dry-run runners; CI contract-test runners. ≥4 concrete future callers. |
| **gate_verdict** | PASS (all 3 YES) |
| **adr_link** | [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](adr/0002-substrate-owns-verbatim-drive-ephemeral.md) |
| **unblock_trigger** | N/A (passing). Apply was gated on (a) U14 Pinecone key rotation — **COMPLETE 2026-05-25** (WF-11 Node 18 swapped to `pinecone-n8n-rw-2`; MEMORY `project_u14_pinecone_rotation_complete`), (b) U15 DR runbook dry-run, (c) counsel deferred-release gate per Unit U17 — counsel State A archived before A3. |
| **owner** | josh |
| **status** | completed |
| **applied_evidence** | **INITIALIZED 2026-05-28** via A3 namespace-init (`active/verification/a3-pinecone-namespace-init-2026-05-28-160543.json`); canonical host `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`. A3 live-wired the X5/X6 upsert path into WF-11; targeted smoke 2026-05-28 proved an upsert+delete round-trip with `metadata.text` correctly forbidden. |
| **next_review_date** | CLOSED 2026-05-28 (initialized). |
| **last_review_at** | 2026-05-30 (SoT-alignment reconciliation: namespace initialized + live-wired by A3; status `pending_apply` → `completed`). |
| **escalation_rule** | closed; no auto-alert. Wave 3 re-index / metadata-schema additions tracked separately if/when they fire. |
| **sentra_anchor** | W2 line 14 (interaction-as-substrate becomes a measured quantity — semantic-search latency + retrieval-quality metrics flow through this namespace) |

---

### 21. `client-scope-assignments-bq-table-prebuild-gate-passing`

| Field | Value |
|-------|-------|
| **title** | BQ table `high-bee-492616-f4.single_brain_audit.client_scope_assignments` — Pre-build Gate outcome PASSING (all 3 questions YES); APPLIED 2026-06-03 via U16 production DDL receipt |
| **dataset_placement_note** | 2026-06-02 drift correction: `caio-engagements` is a Pinecone namespace, not a BQ project/dataset. U16's canonical table is in `high-bee-492616-f4.single_brain_audit`; Hermes-owned authorization tables remain apply-owner/TBD until HITL OPS DDL placement is confirmed. |
| **originating_plan** | `reports/we-want-to-plan-modular-lollipop.md` Unit U16 (K2 authz-as-substrate-primitive, separating authz fact from transcripts + lens) |
| **prebuild_gate_q1** | YES — Every Pinecone read via U8b `pinecone_k2_client` helper, every Hermes auth-chain resolution, every operator residency-override fire, every counsel-state machine evaluation queries this table. Highest-frequency reuse of any substrate-pivot primitive. |
| **prebuild_gate_q2** | YES — Wave 3 lens-lift removes `client_slug` from `conference_transcripts` bridge column; counsel-state-machine outcomes C/D/E may introduce new columns (`legal_basis_documented`, `counsel_review_due_at`); future multi-residency overrides may extend the override-status enum. |
| **prebuild_gate_q3** | YES — Hermes today; U8b K2 helper module; U18 operator dashboard surfaces residency-override events; counsel-audit workflows. ≥4 concrete future callers. |
| **gate_verdict** | PASS (all 3 YES) |
| **adr_link** | [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](adr/0002-substrate-owns-verbatim-drive-ephemeral.md) |
| **unblock_trigger** | N/A (passing). G-B Layer-2 v1 external blocker satisfied 2026-05-24 (receipts: `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` 8/8 PASS). U16 production DDL applied 2026-06-03 under explicit operator authorization; receipt `active/verification/u16-client-scope-assignments-apply-result-2026-06-03.json`. |
| **owner** | josh |
| **status** | completed |
| **applied_evidence** | `active/verification/u16-client-scope-assignments-apply-result-2026-06-03.json`; helper workflow `exZzbIkLGuYLh6Yl` deactivated after bounded preflight/apply; apply execution `98422`; BigQuery job `job_8WL4a2tmlJTX_zQMD5eUuI0H-WJs`; final table `high-bee-492616-f4:single_brain_audit.client_scope_assignments`, 13 fields, `assigned_at` day partitioning, `client_slug, conference_id` clustering, `numRows="0"`. |
| **next_review_date** | CLOSED 2026-06-03 (applied). |
| **last_review_at** | 2026-06-03 (U16 production apply PASS; downstream A4/Hermes gates remain NO-GO until `hermes_authorization` placement/schema and populate-pass receipts close). |
| **escalation_rule** | NO auto-alert (status: completed; row preserved per ADR-substrate convention "never delete, supersede") |
| **sentra_anchor** | K2 rule (memory `feedback_client_slug_explicit_authz_K2.md`) — `client_slug` is the only valid authz fact; this table is its canonical home |

---

### 22. `non-meet-verbatim-substrate-adapter-class-deferred`

| Field | Value |
|-------|-------|
| **title** | Pluggable source-of-text adapter class for non-Meet verbatim sources (PDFs, Slack threads, email chains, manual call transcripts, non-Meet recordings) — DEFERRED per Pre-build Gate (Q3 fails: insufficient concrete callers; Q1 + Q2 pass as a class abstraction) |
| **originating_plan** | `reports/we-want-to-plan-modular-lollipop.md` Unit U4 + Unit U8a "Krez Phase 1 disposition" section (per `/grill-with-docs` Q9 resolution) |
| **prebuild_gate_q1** | YES — The artifact gated is an **adapter class** (abstraction), not a single adapter instance. As a class, the answer to "is this worth answering more than once?" is structurally YES because a class is by definition reusable. (Codex /claudex:review 2026-05-24 MEDIUM finding correction: earlier draft framed Q1 as NO; that framing was about a single adapter instance, not the class abstraction.) |
| **prebuild_gate_q2** | YES — As the operator's content-substrate scope expands (non-Meet ingest, new client engagement types, future regulatory regimes), the adapter class's interface and dispatch semantics evolve. Business change drives re-evaluation. |
| **prebuild_gate_q3** | **NO** — Only one concrete caller exists today (Meet via Gemini Doc parser). Krez Phase 1 (markdown ingest) was a one-shot, not a recurring caller; it did not establish a second source-of-text class with ≥1 future caller of its own. "More than one person or agent will want to ask this on a recurring basis" requires a second concrete non-Meet use case with named recurring caller(s), which has not surfaced. |
| **gate_verdict** | DEFER on Q3 (insufficient concrete callers for the adapter class to be a justified abstraction now) |
| **adr_link** | [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](adr/0002-substrate-owns-verbatim-drive-ephemeral.md) Consequences §8 (non-Meet verbatim substrate explicitly deferred; verbatim primitive is Meet-only at this ADR's scope) |
| **deferral_reason** | "One adapter = hypothetical seam; two adapters = real seam." A single adapter instance (Meet via Gemini Doc parser) does not justify abstracting an adapter class. Premature abstraction would create a Locality-cost surface (the adapter interface itself becomes a contract that must evolve) without compensating reuse benefit. The Krez Phase 1 summary-only pattern remains available for one-shot non-Meet content via cloned v5 workflows until a recurring non-Meet caller surfaces. |
| **unblock_trigger** | `second_concrete_non_meet_caller` — a second non-Meet content class commits to ingesting verbatim on a recurring basis (e.g., "PDF contracts ingest for Hermes citation anchoring with ≥1 expected per week" OR "manual call transcripts from non-Meet platform X with ≥1 expected per month"). The trigger requires a *recurring* caller, not a one-shot. When the second caller surfaces, re-apply Q1/Q2/Q3 against the adapter class with both callers' shapes inspected to confirm the abstraction actually reduces friction (not just adds an indirection layer). |
| **owner** | josh |
| **status** | deferred |
| **next_review_date** | 2026-08-24 (3-month review — adapter-class need surfaces operationally, not on a fixed cadence; this date is a reminder to check, not a forced re-evaluation) |
| **escalation_rule** | NO auto-alert (deferred-with-trigger; surfaces only via `/sb-closeout` Phase 3 grep when a new candidate resembles "non-Meet verbatim adapter") |
| **sentra_anchor** | W4 line 7 (memory emerges through transitions — when non-Meet substrate becomes a real transition path with ≥2 recurring callers, this entry unblocks) |

---

### 23. `claudex-review-2026-05-24-cross-cutting-findings-escalation`

| Field | Value |
|-------|-------|
| **title** | 8 cross-cutting workspace findings surfaced during /claudex:review 2026-05-24 (run during PR-1 Governance review) — escalated for operator triage, NOT PR-1 blockers |
| **originating_event** | `/claudex:review` run with ID `20260524-122732-34f992` on `feature/wf-11-meet-recording-sync` (intended scope: PR-1 Governance bundle 4-commit diff; actual scope: full working tree + `main...HEAD`) |
| **review_artifacts** | `reviews/review-20260524-122732-34f992.md` (8 findings, 4 HIGH + 4 MEDIUM) + `reviews/proposed-fixes-20260524-122732-34f992.md` (unified-diff patches for each finding) |
| **scope_clarification** | The Codex /claudex:review v1 skill does not accept diff-range scoping arguments; it scans the broad working state. None of the 8 findings touch PR-1 governance content (ADR-0002, Charter §10.2.1, SOP Deviation #11, Tracker #19–#22). All 8 are pre-existing workspace concerns surfaced opportunistically. PR-1's actual content received a separate scoped review via `mcp__validate-plans-and-brainstorm-ideas__codex` direct invocation — that scoped review returned 7 findings (1 CRITICAL + 3 HIGH + 3 MEDIUM), all accepted and applied as Codex-fix amendments to the 4 PR-1 commits. |
| **findings_inventory** | Findings #1-#4 = HIGH; Findings #5-#8 = MEDIUM. Each is a distinct operator-decision (different blast radius, different owner, different urgency). See "Per-finding triage" below. |
| **operator_decision_required_for_each** | Yes — each finding is its own decision; bulk-handling would lose signal. Operator may close subsets independently. |

#### Per-finding triage table

| # | Severity | File / Locus | Topic | Operator-decision required | Notes |
|---|---|---|---|---|---|
| F1 | HIGH | `reports/scalable-herding-treehouse-agent-acde90a31fe5b3d1d.md:60-90` | Committed PEM-shaped private-key block | (a) determine if any part of the key was ever real, (b) rotate referenced SA key if yes, (c) redact PEM body in repo with placeholder, (d) consider adding secret-scanning gate | File is currently untracked. Redaction is low-risk; key rotation is operator-only decision since it touches GCP IAM. |
| F2 | HIGH | `.claude/settings.json:11-22, 39-58` | Broad `Bash`, `WebFetch(*)`, `mcp__*` allow-list | (a) decide hardening posture (operator policy), (b) audit which narrow allow-list patterns are actually used, (c) move destructive shell patterns to `deny` | Hardening defeats the later `ask` entries. Touching settings.json affects EVERY future session — operator-only policy decision. |
| F3 | HIGH | `scripts/stage2-pre-ratification-gate.sh:134-135, 185-192, 227-229` | Stage 2 gate bypasses: unset `WF11_ID` warns-not-fails; topology check uses x-position not graph reachability; canary fixture is manual-not-asserted | Verify whether Stage 2 work is still active (the gate references Layer-2 v1 which is now COMPLETE 2026-05-24 per `g-b-layer-2-v1-apply-result-2026-05-24.json` 8/8 PASS) — if Stage 2 is closed, this gate is dead code; if active, fix per Codex recommendation | Separate Stage 2 workstream — NOT verbatim-substrate-pivot. |
| F4 | HIGH | `.claude/hooks/scripts/hooks.py:312-347` + `.gitignore` | Hook logs sensitive tool inputs to `.claude/hooks/logs/hooks-log.jsonl`; log path not gitignored | (a) add `.claude/hooks/logs/` to `.gitignore` (low-risk; 1-line fix), (b) consider redaction of tool_input + headers + tokens before write, (c) consider disabling hook logging by default | Touches every tool call I make. Low-risk patch path: gitignore addition only. Redaction touches hooks.py runtime behavior. |
| F5 | MED | `scripts/dedupe-registry.sh:136-137, 212` | Dedupe-guard runbook references nonexistent `status` column for soft-delete | Decide whether to (a) add real `status` column + filter active rows, OR (b) change runbook to snapshot + hard-delete | Separate registry-dedup workstream. |
| F6 | MED | `PLAN.md:5-7, 45` | BS-01 memory-poisoning RFC gating ambiguity (RFC table gates BS-01 on "Hermes Phase-1 ships OR memory-poisoning incident detected" — wait-until-incident is wrong activation threshold for critical defensive control) | Separate "author spec now" from "schema activation later" in PLAN.md. Production trigger should be fail-closed. | Separate Hermes plan workstream — NOT verbatim-substrate-pivot. |
| F7 | MED | `.claude/hooks/scripts/json-validator.py:29-39` | Validator skips when `"/config/"` not in normalized path; relative `config/*.json` paths and `MultiEdit` variant tool names slip through | (a) match both `config/*.json` and `/config/`, (b) include `MultiEdit` + notebook-edit variants | Hook system maintenance — separate workstream. |
| F8 | MED | `.claude/skills/Model Chat Skill/model_chat.py:239-287, 347-378` | Unbounded `--agents` × `--rounds` parallel API fan-out; hardcoded macOS path `/Users/nicksaraev/Business/active/model-chat` | (a) enforce max bounds, (b) configurable output directory, (c) avoid symlinks on Windows by default | Model Chat skill — separate workstream from SB-core. |

| Field | Value |
|-------|-------|
| **owner** | josh |
| **status** | escalated_for_operator_triage |
| **suggested_workflow** | Close findings independently as operator decisions complete. For each finding, write a one-line `last_review_at` + decision (`fixed` / `wont-fix` / `deferred-to-<other-tracker-entry>`) directly in this row's "Per-finding triage" table. When all 8 close, set top-level `status` to `completed`. |
| **next_review_date** | 2026-05-31 (1-week — operator chooses which findings to action; status updates flow in as decisions land) |
| **escalation_rule** | NO auto-alert (operator-triage cadence; surfaces via `/sb-closeout` Phase 3 when any finding is referenced by a new candidate or when next_review_date passes without status mutation) |
| **sentra_anchor** | None — these are workspace hygiene concerns surfaced by adversarial review tooling, not substrate-architectural decisions. |

---

### 24. `adr-0004-sub-mode-absorption-over-new-primitive-spawn-deferral`

| Field | Value |
|-------|-------|
| **title** | ADR-0004 ("Sub-mode absorption over new-primitive spawn") deferred per Pre-build Gate Q3 — only 1 candidate future caller, not ≥2 recurring |
| **originating_event** | `sb-autonomous-loop` run `20260525-1954-0e80` G4 approve decision (2026-05-25 20:25 Manila). Operator declined ADR-0004 draft surfaced at G4 in favor of Tracker deferral. |
| **draft_rationale** | "U9 absorbs historical-reclaim as `?mode=reclaim_historical` sub-mode rather than spawning a new unit. A separate reclaim primitive would fail the Pre-build Gate (no 2nd asker, no substrate change). The sub-mode pattern is now the substrate convention for related operations that share scaffold but diverge on routing/promote-fire semantics. Codifies a pattern likely to recur (e.g., future `?mode=re-embed` for §C8 U15)." |
| **pre_build_gate_eval** | Q1 (worth answering >1×): **YES** — the pattern would govern future sub-mode-vs-new-primitive decisions. Q2 (changes as business changes): **YES** — substrate-level concern, durable. Q3 (≥1 future caller other than operator-of-the-moment): **PROVISIONAL NO** — only one named candidate (C8 U15 re-embed runbook) is hypothesized; one is not "recurring." Per Pre-build Gate rule (CLAUDE.md ## Vocabulary): "Any NO → defer. Write a row to docs/SingleBrain_DecisionActionTracker.md with `unblock_trigger` ∈ {`2nd_asker`, `business_change`, `manual_revisit_date`}". |
| **load_bearing_reasoning** | NO — the deferral reasoning is "wait for 2nd asker," which is the canonical Pre-build Gate Q3 deferral pattern. Does not require its own ADR to capture *why* deferred; CLAUDE.md ## Vocabulary already documents the gate. Future explorers grep this Tracker row + see the gate citation; that's sufficient. |
| **operator_decision** | DEFER — operator declined ADR-0004 at G4 approve; preferred Tracker row with `2nd_asker` trigger. |
| **unblock_trigger** | `2nd_asker` — when a 2nd candidate other than C8 U15 surfaces wanting to absorb a sub-mode instead of spawning a new primitive (e.g., a future unit U-NN considering whether `?mode=<new>` on an existing workflow is cleaner than cloning a fresh workflow), re-apply the Pre-build Gate's 3 questions; if Q3 now flips to YES (≥2 recurring askers), promote to ADR-0004. |
| **adr_promotion_path** | If unblocked: author `docs/adr/0004-sub-mode-absorption-over-new-primitive-spawn.md`. Verify ADR slot 0004 still available at that time (ADR slots are operator-allocated; check `ls docs/adr/` first). |
| **observable_2nd_asker_signals** | (1) A `reports/we-want-to-plan-modular-lollipop.md` line citing a unit that says "X absorbs Y as `?mode=Z`" — by-keyword; (2) A `/sb-closeout` Phase 3 candidate whose summary mentions "sub-mode" or "absorb…instead of new"; (3) An ADR slot allocation request to operator that would cluster with this rationale. |
| **load_bearing_anchor** | `reports/wf-verbatim-backfill-workflow-spec.md` §8 — references the Pre-build Gate per CLAUDE.md ## Vocabulary as the architectural justification. Future ADR-0004 authoring would cite this spec as the 1st-asker exemplar. |
| **owner** | josh |
| **status** | deferred |
| **next_review_date** | 2026-08-25 (3-month review — sub-mode-vs-new-primitive decisions surface operationally, not on a fixed cadence; this date is a reminder to check whether a 2nd asker emerged, not a forced re-evaluation) |
| **escalation_rule** | NO auto-alert (deferred-with-trigger; surfaces only via `/sb-closeout` Phase 3 grep when a new candidate's slug or rationale resembles "sub-mode absorption" or "absorb…instead of new primitive") |
| **sentra_anchor** | None — this is a meta-architectural pattern deferral, not a substrate-content decision. |

---

### 25. `loop-candidate-registry-signal-vs-target-audit-discipline`

| Field | Value |
|-------|-------|
| **title** | Loop-candidate registry signal authors must audit acceptance-signal text against the actual target file BEFORE the registry row is committed (esp. for already-committed candidates) |
| **originating_event** | `sb-autonomous-loop` run `20260525-2050-4952` G1 surfaced: C5 acceptance signal authored 2026-05-25 asserted `records[]` with `metadata.text` — actual fixture (committed 2026-05-24 at `9000c4b`) had `conference_transcripts_chunks[]` with `text` inline per ADR-0002 Path α. Signal would FAIL against the real file. Loop G1+G2.5+dry-run caught the drift; pre-run checklist did NOT (glob too narrow). |
| **finding_class** | Registry-vs-substrate drift. Pattern: registry-author writes acceptance signal against a mental model of what a future file will contain, without checking whether the file already exists OR re-reading its contents. Discovered when the loop's worktree-dry-run reported the file as already-tracked (not "orphan" as 00-discovery framed it). |
| **deferral_reason** | NO immediate enforcement plumbing added tonight. The fix surfaces 3 candidate disciplines, each with its own pre-build-gate question: (a) extend `reports/loop-candidates.md` §Pre-Run Checklist step 1 from `git ls-files reports/*.md` to `git log --all -- <C-target>` for non-`reports/` targets; (b) require an "actual-vs-asserted audit step" inside the registry-row authoring procedure; (c) add a self-test inside `sb-autonomous-loop` Step 1 to run the acceptance signal against the target file at registry-load time. Picking the right discipline needs a 2nd asker (another candidate exhibiting the same drift) to confirm whether this is one-off or recurring. |
| **unblock_trigger** | **see ADR-0006** (promoted 2026-05-25 night after 4 in-session observations: registry signal + handoff prose + closeout-artifact prediction + INDEX schema). Original trigger text preserved below for audit lineage. |
| **unblock_trigger_original** | `2nd_asker` — when the next sb-autonomous-loop run surfaces another C-candidate with signal-vs-target shape drift (signal asserts shape X, file has shape Y), promote one of the three disciplines above to a Pre-Run Checklist amendment. If a 3rd asker emerges, escalate to an ADR. |
| **observable_2nd_asker_signals** | (1) Future loop-run 00-discovery.md flagging "actual file shape mismatches signal assertion"; (2) sb-closeout Phase 3 candidate slug mentioning "registry drift" or "signal correction"; (3) loop-candidates.md commit messages containing "signal corrected" or "signal amended" beyond this run. **Empirically extended at promotion (2026-05-25)**: (4) handoff "Next Wake-Up Action" or "Phase 4 Report" prose directing writes already-landed; (5) closeout-artifact predictions enumerating working-tree files that conflate cross-tree path roots; (6) `reports/INDEX.md` row proposals for paths outside its `reports/*.md` schema. |
| **adr_promotion_path** | ✅ COMPLETED 2026-05-25 — authored as `docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md` (commit `8f4e305`). Promotion was triggered by 4 in-session askers exceeding the documented 3rd-asker threshold; case-specific adopt-the-discipline shape chosen (NOT ADR-0005 deferral template — see ADR-0006 Fork 4). |
| **load_bearing_anchor** | `reports/autonomous-loops/20260525-2050-4952/05-dryrun.md` §"Substrate-correction surfaced during dry-run" — this is the canonical reference for the pattern. |
| **owner** | josh |
| **status** | completed |
| **last_review_at** | 2026-05-25T22:37 GMT+8 (promoted to ADR-0006 via `/sb-assess` follow-up after operator delegated next-action choice) |
| **next_review_date** | N/A (status: completed; ADR-0006 governs further evolution) |
| **escalation_rule** | NO auto-alert (status: completed; row preserved per ADR-substrate convention "never delete, supersede") |
| **sentra_anchor** | None — meta-pattern about the loop-candidate registry's authoring discipline, not a substrate-content decision. |

---

### 26. `lustrous-cascade-otter-splice-point-drift-amendment`

| Field | Value |
|-------|-------|
| **title** | A3 apply-plan (lustrous-cascade-otter) splice-point drift — `Node 10 - Calendar Lookup` does not exist in live WF-11; actual is `Node 10 - Copy to Teams Drive` |
| **originating_plan** | `reports/lustrous-cascade-otter.md` §1 line 25/28/32 + §2 row 14 + §3 Step 1a row 3 + §3 line 376 (predicted-then-realized risk); base spec `reports/wf11-verbatim-ingest-amendment-spec.md` lines 14/26/71/101/188 carry same drift class |
| **deferral_reason** | Discovered by `sb-preflight-receipts` A3 fire 2026-05-26T09:24Z; receipt JSON at `active/verification/preflight-receipts-A3-lustrous-cascade-otter-2026-05-26.json` (overall_verdict=BLOCKED); snapshot at `active/verification/wf11-pre-X1X7-snapshot-2026-05-26.json`. Apply-plan + U7 base spec both asserted a non-existent node name. Codex disambiguation on 2026-05-27 selected C2 post-route convergence: fan-outs from `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)`, preserving both existing `Node 16 - OpenAI Embedding` edges. A3/U7/parent plan amendments were then extended to v3 with X0 source-context enrichment and closed by fresh receipts, clone validation, live apply, and targeted post-apply smoke on 2026-05-28. |
| **unblock_gate** | CLOSED for A3. (a) Operator + Codex /co-validate decision on interpretation — **DONE 2026-05-27, C2 selected**; (b) apply-plan §1 + §3 amended to name correct splice source nodes — **DONE in v2 amendment**; (c) U7 base spec amended for same drift class — **DONE in v2 amendment**; (d) re-fired `sb-preflight-receipts` A3 — **DONE 2026-05-28; PASS** (`active/verification/preflight-receipts-A3-lustrous-cascade-otter-2026-05-28-160750.json`); (e) Pinecone host/namespace drift resolved — **DONE** (`active/verification/a3-pinecone-namespace-init-2026-05-28-160543.json`); (f) A2 ship — **DONE 2026-05-27** (`active/verification/radiant-meadow-bison-apply-result-2026-05-27.json`); (g) Round 5 induced-test — **DONE 2026-05-28**, WF-11 exec `71889` PASS; (h) `/batch` Phase 2 OK — **DONE 2026-05-27**; (i) X0 source-context R3 + clone validation — **DONE** (`active/verification/lustrous-cascade-otter-full-real-drive-validation-2026-05-28-201800.json`); (j) live WF-11 apply — **DONE** (`active/verification/lustrous-cascade-otter-live-apply-2026-05-28-210136.json`); (k) targeted post-apply runtime smoke — **DONE/GREEN** (`active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`). Organic production-meeting proof is still unobserved but is no longer this row's blocker. |
| **owner** | josh |
| **pre_build_gate_eval** | Q1 (worth answering >1×): **YES** — splice-point disambiguation governs all 7 X-node connection-wiring decisions, not a one-shot. Q2 (changes as business changes): **N/A** — this is a remediation row, not a new primitive proposal; Pre-build Gate applies to existence-of-artifact decisions, this is a fix-existing-artifact decision. Q3 (≥1 future caller other than operator-of-the-moment): **NO** — single-target remediation. Gate verdict: **N/A as a primitive proposal**; row exists because the underlying drift is the 12th in-session ADR-0006 asker and needs Tracker visibility for downstream consumers (Codex /co-validate prompt-builder, future A3 v2 author). |
| **ADR_0006_asker_count** | **12th asker** (splice-point node-name drift, 2026-05-26) + **13th asker** (Pinecone index host drift in A3 plan §1 X6, 2026-05-27 receipt rerun) — registry-vs-target signal-vs-target drift discipline; pattern recurs at apply-plan-body-vs-live-workflow-node-name layer (12th) and apply-plan-body-vs-live-infrastructure-host layer (13th). Both surface documented in `preflight-receipts-WF-11-2026-05-27.json`. |
| **drift_class** | R3 pre-flight stale-node-name drift — same class as `project_keen_plum_spec_amendments` 2026-05-19 (Round 5 induced-test spec + sb-eow Step 2.10 probe; commits `5f14f38` + `fff1a27` + `0a1e92c`). Pattern: review chain catches static schema correctness; ONLY live-snapshot probe catches actual-node-name vs asserted-node-name drift. |
| **karpathy_self_predicted_risk** | Apply-plan §3 line 376 EXPLICITLY predicted this risk ("If Node 10's canonical name has drifted (the production WF-11 may have had Node 10 renamed; verify at Step 1a row 3), Step 2's addConnection from Node 10 → X1 will fail at validate-time. Mitigation: Step 1a row 3 captures the exact current name"). Author named the risk but did not fire the probe at authoring time. Receipt gate fired the probe at preflight time. **Learning**: when an apply-plan body names a risk class with an explicit mitigation step, the mitigation step should be a precondition for v1 publication, not deferred to fire-prep. Surface for ADR promotion if 2nd asker emerges. |
| **status** | completed (closed_a3_targeted_smoke_green) |
| **next_review_date** | CLOSED 2026-05-29 for A3 splice/source-context/live-apply/runtime-smoke gate. Follow-up organic production-meeting observation belongs to the A3 post-ship monitoring surface, not this blocker row. |
| **last_review_at** | 2026-05-29 (post-smoke SoT sync: A3 preflight PASS, namespace init PASS, clone runtime PASS, live apply PASS, targeted post-apply smoke GREEN; organic production-meeting proof remains unobserved). |
| **escalation_rule** | closed; no auto-alert for row #26 unless a new A3 regression receipt appears. Downstream A4/Hermes blockers are tracked separately in row #28 and HITL Ops launch gates. |
| **observable_unblock_signals** | (1) ✅ commit landing v2/v3 of `reports/lustrous-cascade-otter.md` with amended splice-point and X0 source-context references; (2) ✅ commit landing v2/v3 of `reports/wf11-verbatim-ingest-amendment-spec.md` with same amendments; (3) ✅ re-fired `sb-preflight-receipts-A3` JSON showing PASS — `active/verification/preflight-receipts-A3-lustrous-cascade-otter-2026-05-28-160750.json`; (4) ✅ Codex /co-validate session ID recorded in A3 v2 header; (5) ✅ A3 plan body names canonical Pinecone host `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`; (6) ✅ A2 (`radiant-meadow-bison`) shipped — `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json`; (7) ✅ Round 5 matched_direct induced-test executed — `active/verification/round5-humanintheloop-induced-test-pass-2026-05-28.json`; (8) ✅ `/batch` Phase 2 operator written OK; (9) ✅ A3 clone/full real-Drive validation PASS — `active/verification/lustrous-cascade-otter-full-real-drive-validation-2026-05-28-201800.json`; (10) ✅ A3 live apply PASS — `active/verification/lustrous-cascade-otter-live-apply-2026-05-28-210136.json`; (11) ✅ A3 targeted post-apply runtime smoke GREEN — `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json` |
| **sentra_anchor** | W2 line 41-42 (substrate-pivot-apply execution memory; A3 is the highest-blast-radius slice) |
| **cross_references** | ADR-0006 (governs drift class); memory `feedback_live_surface_receipts` (Krez lesson); memory `project_keen_plum_spec_amendments` (sibling drift instance, same class); original blocked receipt `active/verification/preflight-receipts-A3-lustrous-cascade-otter-2026-05-26.json`; PASS receipt `active/verification/preflight-receipts-A3-lustrous-cascade-otter-2026-05-28-160750.json`; clone validation `active/verification/lustrous-cascade-otter-full-real-drive-validation-2026-05-28-201800.json`; live apply `active/verification/lustrous-cascade-otter-live-apply-2026-05-28-210136.json`; targeted smoke `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`; original snapshot `wf11-pre-X1X7-snapshot-2026-05-26.json` |

---

### 27. `hook-reenablement-deferred-pre-build-gate-fail`

| Field | Value |
|-------|-------|
| **title** | Hook re-enablement on The Single Brain workspace — deferred per Pre-build Gate FAIL (Q1 NO + Q3 NO + Q2 weak/hypothetical YES) |
| **originating_plan** | `reports/plan-how-we-can-flickering-scone.md` §7 (1-hook MVP spec preserved as implementation-ready substrate; relocated 2026-05-27 from `C:\Users\ADMIN\.claude\plans\` for co-location with ADR-0008) |
| **deferral_reason** | Three plan drafts (7-hook governance trinity → 2-hook MVP → 1-hook MVP) all skipped Pre-build Gate. `/grill-with-docs` 2026-05-27 surfaced the gap via `CONTEXT.md` + ADR-0001 reading. Pre-build Gate applied to `posttooluse-audit.sh` returns Q1 NO (no existing decision consumes `.claude/audit.jsonl`), Q3 NO (Joshua has worked Single Brain hookless since 2026-05-26 nuke without blockage — WF-11 + apply-plan-verbatim-pivot-wave-a + Codex reviews all completed), Q2 WEAK-YES only on hypothetical future `/sb-closeout` enrichment that is itself deferred. Installing without a current consumer reproduces the 2026-05-26 Shayan-soundboard antipattern at N=1 scale: zero events served any decision. |
| **unblock_gate** | ANY ONE of three triggers: (A) downstream consumer ships — skill or workflow that materially needs edit-history data (e.g., `/sb-closeout` session-end-summary enrichment, an `audit.jsonl`-reading analyst skill, or regression-detection workflow); (B) incident demands forensic record — SOP-deviation, data-quality issue, or substrate-corruption event where edit-level audit log would have helped diagnose, post-mortem itself becomes the load-bearing reason; (C) 2nd asker — separate session/operator/Joshua-revisit after `next_review_date` requests hooks with different justification than today's. Per ADR-0001 Fork 3 D2 slug-based-grep mechanism. |
| **owner** | josh |
| **pre_build_gate_eval** | Q1 (load-bearing for existing decision): **NO** — Tracker + SOP_Deviations + ADRs cover Single Brain's governance; none consume `audit.jsonl`. Q2 (enables existing artifact): **WEAK YES, hypothetical only** — could *eventually* enable `/sb-closeout` enrichment, but that consumer is deferred. Q3 (absence blocking work): **NO** — hookless operation empirically validated 2026-05-26 → 2026-05-27. Gate verdict: **DEFER on Q1+Q3** with load-bearing reasoning → ADR promotion per ADR-0001 Fork 5 A2. |
| **ADR_promoted** | ADR-0008 (`docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md`) — authored per ADR-0005 Pre-build Gate Deferral-Rationale Pattern; 5 slots filled; 5 forks documented (install-now-vs-defer, Tracker-only-vs-Tracker+ADR, preserve-vs-discard-1-hook-design, next-review-timing, hook-substrate-posture-during-deferral). |
| **status** | pending |
| **next_review_date** | 2026-08-27 (3-month — matches Single Brain apply-plan slice cadence; `/sb-closeout` Phase 3 slug-grep will detect 2nd asker before then anyway, so calendar review is dead-letter backstop, not primary detector) |
| **last_review_at** | 2026-05-27 (row created by `/grill-with-docs` Pre-build Gate evaluation) |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if 2026-08-27 passes without status change OR if any of triggers A/B/C surfaces in `/sb-closeout` slug-grep before that date |
| **observable_unblock_signals** | (1) commit landing a `/sb-closeout` SKILL.md update referencing `.claude/audit.jsonl`; (2) commit landing a new skill or workflow that reads `.claude/audit.jsonl`; (3) a new entry in `docs/SingleBrain_SOP_Deviations.md` whose post-mortem identifies absent audit-log as a contributing factor; (4) a 2nd hook-related operator request landing in `/sb-closeout` Phase 3 slug-grep results |
| **sentra_anchor** | (none — this is meta/tooling discipline, not substrate-content-bearing) |
| **cross_references** | ADR-0001 (Pre-build Gate Design — Q1+Q3 NO verdict source); ADR-0005 (Deferral-Rationale Pattern — ADR-0008's structural template); ADR-0008 (this row's promoted reasoning ADR); the 2026-05-26 hook deletion git history in `.claude/`; user-level fallback `C:\Users\ADMIN\.claude\settings.json` (currently serving the hookless workspace); the 1-hook MVP spec at originating_plan §7 (preserved as ready-to-execute) |

---

### 28. `client-slug-populate-pass-for-hermes-k2-historical`

| Field | Value |
|-------|-------|
| **title** | Promoted Pinecone records lack `client_slug` — historical K2 reads require an explicit populate-pass disposition; A4 must carry that disposition forward |
| **originating_event** | A4 Bucket-B read-only probes 2026-05-27T12:57Z (receipt `active/verification/a4-bucketb-probes-2026-05-27.json`). Live Pinecone `vectors/fetch` on `caio-engagements` sample records returned `has_client_slug=false` on all sampled records; WF-11 Node 17 forward-ingest metadata schema carries `sb_category`/`sensitivity`/`meeting_cluster_id`/`owning_department` but NO `client_slug`. Confirms the `we-want-to-plan-modular-lollipop.md` §U9 line 362 Lens-1 flag empirically (previously "NOT empirically confirmed"). |
| **finding_class** | Substrate-authz gap. K2 enforcement keys on `client_slug` (MEMORY `feedback_client_slug_explicit_authz_K2.md`: `client_slug` is the only valid authz fact). Historical + current forward-ingest promoted records are `client_slug`-less. A4 reclaim writes NEW verbatim chunks (which CAN carry `client_slug`), but the EXISTING summary chunks in `caio-engagements` stay `client_slug`-less unless separately backfilled — so Hermes cannot K2-authorize reads of that history even after A4 completes. |
| **deferral_reason** | NOT a Pre-build Gate failure — the populate-pass itself passes the gate (Q1 re-invoked per reclaim batch + existing corpus = YES; Q2 substrate-authz durable = YES; Q3 Hermes + any future K2 consumer = YES). 2026-05-29 update: the original prerequisite block is now cleared for S1, Round 5, A1, A2, A3, and namespace init (`active/verification/brisk-clover-fjord-apply-result-2026-05-29.json` proves A1). This row is no longer speculative-discovery; it is an active A4 prep design/runtime gate that must be resolved before A4/Hermes Phase 1 fire. |
| **scope_note** | Empirically the affected corpus is SMALL: A4 reclaim scope = 36 ledger record refs / 18 distinct conferences in the 2026-06-04 no-write refresh preview. The summary-chunk corpus in `caio-engagements` is larger (1393 vectors as of the same preview) but includes non-Meet/non-ledger ingest; the populate-pass first pass stays bounded to ledger-promoted Meet records. |
| **unblock_gate** | TRIGGERED FOR DESIGN PREP 2026-05-29. Decision: make the populate-pass a **standalone unit** for existing `caio-engagements` summary vectors, while A4 itself writes `client_slug` on NEW `caio-engagements-transcripts` verbatim chunks. First-pass corpus is ledger-promoted Meet records only (36 ledger refs / 18 distinct conferences as of 2026-06-04); the full namespace is out-of-scope until a separate source-of-truth decision. Source `client_slug` only from `client_scope_assignments`; if the grant came from Hermes, it must be represented as `hermes_authorization.client_slug` feeding `client_scope_assignments.assignment_source='hermes_authorization'`. |
| **owner** | josh |
| **operator_disposition_2026_06_01** | josh owns execution/authorization and owns business/K2 scope confirmation. Runtime scope confirmed as first pass only over ledger-promoted Meet records (`processing_status='promoted' AND recording_file_id IS NOT NULL`) matching existing `caio-engagements` summary vectors missing `client_slug`. Write-authorized proof is NOT authorized now; it may be authorized only after a no-write preview/receipt proves candidate counts, skip buckets, and K2 fixture behavior. |
| **no_write_preview_attempt_2026_06_01** | `active/verification/client-slug-populate-pass-no-write-preview-2026-06-01-20260601214300.json` attempted the authorized read-only preview and failed closed with `overall_verdict="BLOCKED"` because live BigQuery candidate/assignment reads require interactive Workspace reauthentication in this Codex shell. Pinecone read-only stats/sample fetch and static C11 fixture replay passed, but candidate counts and skip buckets are NOT proven. Write-authorized proof remains NOT authorized. |
| **auth_refresh_2026_06_02** | Interactive operator-shell BigQuery auth is healthy and bounded read-only SA-JWT helper smoke passed: `active/verification/bq-readonly-sa-jwt-helper-smoke-2026-06-02-184428.json` (pre-existing workflow `HCzIDsDc6gW9Q2AK`, execution `95061`, BigQuery readonly scope, fixed Gould lookup only). This removed the non-interactive-auth blocker but did not authorize any write. |
| **no_write_preview_attempt_2026_06_02** | `active/verification/client-slug-populate-pass-no-write-preview-2026-06-02-20260602190500.json` produced live read-only counts and stayed `overall_verdict="BLOCKED"`. It proved 35 candidate ledger rows / 18 distinct conferences / 35 ledger Pinecone refs; bounded Pinecone fetch returned 32 unique vectors, all 32 missing `client_slug`, with 3 ledger refs excluded because they point to one missing duplicated target ID (`vct-yvvp-wos`). The remaining blocker is not auth: `high-bee-492616-f4.single_brain_audit.client_scope_assignments` and `high-bee-492616-f4.single_brain_audit.hermes_authorization` both returned NOT_FOUND, so canonical assignment-derived skip buckets and Hermes-origin normalization are not computable. |
| **authz_table_presence_check_2026_06_02** | `active/verification/authz-table-presence-readonly-2026-06-02-222857.json` reran read-only `bq show` checks after the BQ auth/authz handoff. `client_scope_assignments` and `hermes_authorization` still returned NOT_FOUND; `conference_ledger` returned successfully in the same shell as a control. No DDL/DML, Pinecone write, Drive mutation, Slack mutation, n8n mutation, Hermes retrieval, A4 fire, or populate-pass write authorization occurred. |
| **u16_table_apply_2026_06_03** | `active/verification/u16-client-scope-assignments-apply-result-2026-06-03.json` applied `high-bee-492616-f4.single_brain_audit.client_scope_assignments` under explicit operator authorization. The table now exists with the approved U16 schema, `assigned_at` day partitioning, `client_slug, conference_id` clustering, and `numRows="0"`. This clears the table-absence half of the 2026-06-02 blocker but does not prove corpus completeness or authorize any populate-pass write. |
| **hermes_authorization_schema_review_2026_06_03** | `reports/hermes-authorization-placement-schema-review-packet-2026-06-03.md` freezes the remaining blocker: current sources use `hermes_authorization` for both a conference-visibility gate (`conference_id`, `allowed_at`, `allowed_call_type`) and a caller-to-client authority gate (`user_email`, `client_slug`, `deleted_at`). No DDL is apply-ready until HITL OPS apply-owner confirms final dataset, owner, IAM, retention, and whether the two gates split into separate tables or an explicit one-table schema. |
| **hermes_authorization_decision_2026_06_03** | Operator confirmed final placement `high-bee-492616-f4.single_brain_audit`; `hermes_authorization` is caller-to-client only; conference visibility grants live in `hermes_conference_visibility`; schema/migration decisions are owned by Josh; analyzer is view-only; helper must not trust raw caller-supplied slug and must use a stored procedure/security view or explicitly documented base-table residual; raw denial events require audit-role access; both grant and visibility rows soft-delete via `deleted_at`, retain under the same audit retention policy as `pinecone_query_audit`, and physically purge only after legal-hold/DSAR review. This is a decision-only confirmation and does not authorize DDL, DML, grant seeding, Pinecone writes, A4 fire, Hermes production retrieval, or populate-pass writes. |
| **no_write_preview_refresh_2026_06_04** | `active/verification/client-slug-populate-pass-no-write-refresh-2026-06-04-20260604024940.json` passed. It proved the no-write prerequisite with live tables present: 36 ledger refs / 18 distinct conferences / 34 unique Pinecone IDs requested; 33 returned vectors all missing `client_slug`; 3 ledger refs still excluded because they point to one missing duplicated target ID; `client_scope_assignments`, `hermes_authorization`, and `hermes_conference_visibility` all exist but have zero rows; all 33 returned in-scope vectors classify as `skip_no_assignment`; K2 fixture replay passed including `skip_ambiguous_assignment` and raw-Hermes-without-CSA denial. No write was authorized or run; a write proof would currently write zero vectors. |
| **assignment_disposition_packet_2026_06_04** | `reports/client-scope-assignments-historical-disposition-packet-2026-06-04.md` records the next decision boundary after no-write preview PASS: Option A explicit no-assignment/no-op runtime proof, Option B seed authoritative `client_scope_assignments` rows from a manifest, or Option C defer. The packet is docs-only and does not authorize BigQuery DML, grant seeding, Pinecone writes, A4 fire, or Hermes production retrieval. |
| **remaining_boundaries_wrapup_2026_06_04** | `reports/remaining-boundaries-authorization-wrapup-2026-06-04.md` consolidates the remaining boundaries into one sequenced control goal while preserving separate authorizations for no-op runtime proof, seed DML, post-seed preview, Pinecone metadata write, A4 fire-prep, live A4 fire, and Hermes Phase 1. It is docs-only and does not authorize execution. |
| **operator_disposition_path_a_2026_06_04** | Josh selected Path A / no-assignment no-op disposition. This records the business disposition that the current first-pass corpus has no authoritative `client_scope_assignments` rows available for this boundary. It did not itself authorize n8n helper creation/activation, BigQuery DDL/DML, Pinecone metadata writes, A4 fire, Hermes production retrieval, Drive mutation, or Slack mutation; the separate no-op runtime proof authorization followed and is recorded below. |
| **path_a_runtime_proof_2026_06_04** | `active/verification/client-slug-populate-pass-runtime-2026-06-04.json` returned `overall_verdict="PASS"` for the no-assignment/no-op runtime proof. Helper `aSJq7jqX4iEUOKI8` was reused, validateOnly activation passed, one guarded HTTP 200 webhook fire ran, final state was inactive, and saved executions stayed at 0. Runtime counts: 36 ledger refs, 34 unique vector IDs requested, 33 returned, 33 `skip_no_assignment`, 0 would-populate vectors, and 0 Pinecone metadata writes. No BigQuery DDL/DML, A4 fire, Hermes production retrieval, Drive mutation, or Slack mutation occurred. |
| **a4_fireprep_validation_2026_06_04** | `reports/a4-fire-prep-validation-boundary-2026-06-04.md` was exactly authorized and executed as a bounded A4 fire-prep validation boundary. Receipt `active/verification/a4-fire-prep-validation-2026-06-04.json` returned `overall_verdict="PASS"`: temporary helper `g3v4h5DYPkal86K6` ended inactive with zero saved executions; the A4 validation clone stayed inactive; no final `wf-verbatim-backfill*` workflow existed; BigQuery tables/get + scratch lifecycle, Drive DWD files.get read-smokes, OpenAI embedding, Pinecone synthetic-vector lifecycle, and ADR-0010 predicate verification passed. It does not authorize live A4 fire, final workflow creation/activation, cron enablement, Hermes retrieval, populate-pass writes, or production Pinecone backfill. |
| **safe_remaining_boundaries_approval_2026_06_04** | `reports/safe-remaining-boundaries-standing-approval-2026-06-04.md` records Josh's standing approval for safe docs-only/read-only remaining-boundary work and instruction to loop back for any explicit operator authorization. `reports/a4-live-fire-apply-decision-packet-2026-06-04.md` is the first docs-only packet drafted under that approval. This does not authorize n8n mutation, final workflow creation/activation, A4-L1/L2/L3/L4 execution, BigQuery DDL/DML, Pinecone writes, Drive/Slack mutation, Hermes Phase 1, or populate-pass writes. |
| **a4_l1_authorization_readiness_2026_06_04** | `active/verification/a4-l1-authorization-readiness-2026-06-04.json` and `reports/a4-l1-authorization-readiness-2026-06-04.md` record the final docs/read-only gate pass for presenting A4-L1 authorization. Read-only n8n refresh saw 132 workflows over 2 pages with zero `wf-verbatim-backfill*` matches; scaffold `9HBb8qpLat1hdVnL`, validation clone `QL6Ey3GVzywrpwCO`, and fire-prep helper `g3v4h5DYPkal86K6` are inactive; WF-11 `IVkTrwmXcpuGDu6J` is active with X0-X7 present. This is authorization-ready evidence only and does not authorize execution. |
| **a4_l1_final_workflow_build_2026_06_04** | A4-L1 was explicitly authorized and completed as an inactive final workflow build/validation boundary. Receipt `active/verification/a4-l1-final-workflow-build-2026-06-04.json` records final workflow `PUwt5g6Vu1O1lWKS` / `wf-verbatim-backfill-2026-06-04`, cloned from scaffold `9HBb8qpLat1hdVnL`, patched after green `validateOnly` (`operationsToApply=22`), post-apply `n8n_validate_workflow valid=true` / `errorCount=0` / `warningCount=22`, zero execution records, and final `active=false`. R3 receipt `active/verification/r3-validate-node-velvet-harbor-falcon-2026-06-04.json` records static node validation PASS_WITH_WARNINGS. No activation, webhook fire, cron enablement, BigQuery DML, Pinecone production write/delete, Drive content read/mutation, Slack mutation, Hermes retrieval, or populate-pass write occurred. |
| **a4_l2_pre_fire_block_2026_06_04** | A4-L2 synthetic runtime validation was explicitly authorized, then stopped before activation/fire. Receipt `active/verification/synthetic-fires-velvet-harbor-falcon-2026-06-04.json` returned `overall_verdict="BLOCKED_PRE_FIRE"`: final workflow `PUwt5g6Vu1O1lWKS` remained inactive with zero execution records; `n8n_validate_workflow` stayed `valid=true` / `errorCount=0` / `warningCount=22`; the final graph lacks the clone no-write synthetic harness, X1 remains a Drive HTTP Request node, X4/X5/X6 remain true BigQuery/OpenAI/Pinecone runtime calls, and no final cleanup branch or separately authorized auxiliary cleanup helper exists. No workflow activation, webhook fire, cron enablement, BigQuery DML, Pinecone write/delete, Drive content read/mutation, Slack mutation, Hermes retrieval, or populate-pass write occurred. |
| **pre_build_gate_eval** | Q1 (worth answering >1×): **YES** — re-invoked per reclaim batch + the existing summary corpus. Q2 (changes as business changes): **YES** — substrate-level authz identity, durable. Q3 (≥1 future caller other than operator-of-the-moment): **YES** — Hermes is the named asker; any future K2 consumer is a 2nd. Gate verdict: **PASS** — this row is a prerequisite-blocked deferral, not a gate-fail deferral. |
| **status** | in-progress (a4_l1_pass_a4_l2_blocked_pre_fire_live_a4_not_authorized) |
| **next_review_date** | 2026-06-07 (near-term A4 prep checkpoint after no-write preview PASS; do not wait for the prior 3-month backstop) |
| **enforcement_note** | Status normalized to documented ENUM `in-progress` 2026-05-30 so the `/sb-eow` Step-2.10 filter (which matches `status='pending'` only) still surfaces this row at its 2026-06-02 checkpoint — the descriptive `active_design_gate` label is preserved in parentheses. (The filter does not match `in-progress` either; the near-term date + `/sb-closeout` Phase 3 `client_slug`/`populate`/`Hermes K2` grep are the active detectors. ENUM/filter widening to cover `in-progress` rows with near-term dates is a candidate SOP refactor — see Footer follow-on.) |
| **last_review_at** | 2026-06-04 (Path A runtime proof PASS as zero-write no-op; bounded A4 fire-prep validation PASS; safe docs-only/read-only remaining-boundary work approved; A4-L1 final inactive workflow build PASS; A4-L2 authorized but BLOCKED_PRE_FIRE; A4-L3/L4 remain unauthorized) |
| **escalation_rule** | A4 live fire/apply must halt unless the next authorization explicitly names the A4-L* boundary, the target workflow/build surface, and exclusions for Hermes retrieval, historical populate-pass writes, and unrelated production mutations. The safe standing approval does not waive this loopback. `/sb-closeout` Phase 3 grep on `client_slug` / `populate` / `Hermes K2` should keep this row surfaced until Hermes launch evidence closes. |
| **observable_unblock_signals** | (1) ✅ no-write preview/receipt proves candidate counts, skip buckets, and K2 fixture behavior for the confirmed first-pass corpus (`active/verification/client-slug-populate-pass-no-write-refresh-2026-06-04-20260604024940.json`); (2) ✅ Josh/HITL Ops selected Path A no-assignment/no-op disposition; (3) ✅ separate explicit operator authorization existed for the Path A no-op runtime proof; (4) ✅ `active/verification/client-slug-populate-pass-runtime-2026-06-04.json` proves zero-write no-op runtime behavior; (5) ✅ `reports/a4-fire-prep-validation-boundary-2026-06-04.md` defined the bounded A4 fire-prep validation packet; (6) ✅ `active/verification/a4-fire-prep-validation-2026-06-04.json` proves A4 fire-prep live surfaces green and helper inactive; (7) ✅ `reports/safe-remaining-boundaries-standing-approval-2026-06-04.md` approves docs-only/read-only boundary work; (8) ✅ `active/verification/a4-l1-authorization-readiness-2026-06-04.json` proves A4-L1 was ready to request operator authorization; (9) ✅ `active/verification/a4-l1-final-workflow-build-2026-06-04.json` proves final inactive workflow build/validation PASS_WITH_WARNINGS; (10) ⛔ `active/verification/synthetic-fires-velvet-harbor-falcon-2026-06-04.json` proves A4-L2 is BLOCKED_PRE_FIRE pending inactive final harness hardening or separately authorized cleanup helper; (11) Hermes Phase 1 launch ledger marks historical K2 retrieval green. |
| **load_bearing_anchor** | `active/verification/a4-bucketb-probes-2026-05-27.json` (LENS1_client_slug_presence verdict) + `docs/SingleBrain_A4_Backfill_Readiness_2026_05_27.md` §4a / 2026-05-29 freshness addendum + `reports/velvet-harbor-falcon.md` 2026-05-29 A4 prep disposition |
| **sentra_anchor** | K2 rule (MEMORY `feedback_client_slug_explicit_authz_K2.md`) — `client_slug` is the only valid authz fact; this row is the historical-corpus counterpart of the forward-ingest gap |
| **cross_references** | MEMORY `feedback_client_slug_explicit_authz_K2.md`; `reports/we-want-to-plan-modular-lollipop.md` §U9 line 362 (Lens-1 flag now closed); Tracker #19/#21 (forward-schema `client_slug` rows — distinct: those are Wave-3 lens-lift, this is historical-corpus populate); `reports/velvet-harbor-falcon.md` §8; `active/verification/client-slug-populate-pass-no-write-preview-2026-06-02-20260602190500.json`; `active/verification/authz-table-presence-readonly-2026-06-02-222857.json`; `active/verification/client-slug-populate-pass-no-write-refresh-2026-06-04-20260604024940.json`; `active/verification/client-slug-populate-pass-runtime-2026-06-04.json`; `active/verification/a4-fire-prep-validation-2026-06-04.json`; `active/verification/a4-l1-authorization-readiness-2026-06-04.json`; `active/verification/r3-validate-node-velvet-harbor-falcon-2026-06-04.json`; `active/verification/a4-l1-final-workflow-build-2026-06-04.json`; `active/verification/synthetic-fires-velvet-harbor-falcon-2026-06-04.json`; `reports/client-scope-assignments-historical-disposition-packet-2026-06-04.md`; `reports/remaining-boundaries-authorization-wrapup-2026-06-04.md`; `reports/a4-fire-prep-validation-boundary-2026-06-04.md`; `reports/safe-remaining-boundaries-standing-approval-2026-06-04.md`; `reports/a4-live-fire-apply-decision-packet-2026-06-04.md`; `reports/a4-l1-authorization-readiness-2026-06-04.md` |

---

### 29. `sb-control-plane-validator-suite-prebuild-gate-passing`

| Field | Value |
|-------|-------|
| **title** | `scripts/sb_*.py` read-only/fail-closed control-plane validator suite (5 scripts + 5 tests) — Pre-build Gate outcome PASSING (all 3 questions YES); retroactive disposition recorded |
| **originating_plan** | Codex-authored 2026-05-29 (uncommitted at authoring); no originating `reports/` plan slug — tooling primitive surfaced during the 2026-05-30 SoT-alignment assessment. Files: `scripts/sb_sot_reader.py`, `scripts/sb_receipt_validator.py`, `scripts/sb_a4_gate_evaluator.py`, `scripts/sb_handoff_contract.py`, `scripts/sb_hook_posture_audit.py` (+ matching `test_*.py`). |
| **deferral_reason** | NOT a deferral — this is a retroactive Pre-build Gate disposition for a cluster that was built before its Gate paper-trail existed. Per MEMORY `feedback_pre_build_gate_applies_to_tooling`, the Gate is normative for tooling/infra, so a new named-primitive cluster of control-plane validators must carry a recorded disposition. The 2026-05-30 assessment ran the 3 questions (below); all-YES → build architecturally justified; recorded here + ADR-0009. |
| **pre_build_gate_eval** | Q1 (worth answering >1×): **YES** — `/sb-context`, `/sb-assess`, `/sb-closeout`, and Codex re-resolve latest-handoff + gate status every session; receipt-verdict normalization recurs per apply. Q2 (changes as business changes): **YES** — gate verdicts (A1/A4/CLIENT_SLUG/Hermes) track live substrate state as Wave A advances; durable shape justified. Q3 (≥1 future caller other than operator-of-the-moment): **YES** — ≥4 callers (the three `/sb-*` skills + Codex), and `sb_a4_gate_evaluator` is **already load-bearing inside a live A4 fire-prep receipt** (`active/verification/preflight-receipts-A4-velvet-harbor-falcon-2026-05-30-064651.json` lineage). Gate verdict: **PASS** (all 3 YES); pass-through-and-promote. |
| **gate_verdict** | PASS (all 3 YES) |
| **adr_link** | [docs/adr/0009-control-plane-validator-suite-read-only-fail-closed.md](adr/0009-control-plane-validator-suite-read-only-fail-closed.md) |
| **invariants** | (1) **read-only** — zero write/delete/mkdir/subprocess/network primitives in the 5 production scripts (verified by grep + line-by-line read); (2) **fail-closed** — missing/ambiguous/empty evidence resolves to `UNKNOWN`/`NO-GO`, never GREEN; `FAIL`/`NO-GO`/`BLOCKED` outrank `PASS`; `UNKNOWN` is a blocking status in the A4 evaluator; (3) **supersession** — an A1 evidence-recovery NO-GO receipt is suppressed once a real apply receipt passes. 15/15 unit tests pass (`python -m pytest scripts/test_sb_*.py`). |
| **owner** | josh |
| **status** | in-progress |
| **known_nits** | (a) `sb_receipt_validator._has_no_go_text` scans all string values incl. narrative → emits a non-blocking `NO_GO_TEXT_PRESENT_BUT_NOT_CLASSIFIED` transparency warning on the canonical A1 PASS receipt (verdict still computes PASS correctly); scope to verdict-typed keys to silence. (b) `sb_a4_gate_evaluator._latest` selects newest-by-mtime per glob — latent ordering hazard once a pattern matches >1 dated receipt (today each matches ≤1). (c) `sb_hook_posture_audit._load_json` does not catch `JSONDecodeError` (other modules do). All LOW/INFO; tracked here, not blocking the commit. |
| **next_review_date** | 2026-06-13 (2-week — confirm nits dispositioned + no read-only/fail-closed regression). |
| **last_review_at** | 2026-05-30 (row created during SoT-alignment assessment; retroactive Gate disposition recorded). |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if a future edit introduces a write/network/subprocess primitive (breaks the read-only invariant) OR if a green verdict is ever returned for missing/ambiguous evidence (breaks fail-closed). |
| **sentra_anchor** | (none — meta/tooling control-plane discipline, not substrate-content-bearing) |
| **cross_references** | ADR-0009 (this row's load-bearing decision ADR); ADR-0001 (Pre-build Gate design); MEMORY `feedback_pre_build_gate_applies_to_tooling` (Gate normative for tooling); MEMORY `reference_pre_build_gate`; the live A4 fire-prep receipt consuming `sb_a4_gate_evaluator`. |

---

### 30. `hermes-conference-visibility-prebuild-gate-passing`

| Field | Value |
|-------|-------|
| **title** | BQ table `high-bee-492616-f4.single_brain_audit.hermes_conference_visibility` - Pre-build Gate outcome PASSING (all 3 questions YES); DDL APPLIED 2026-06-03 |
| **originating_packet** | `reports/hermes-authorization-placement-schema-review-packet-2026-06-03.md` decision confirmed that `hermes_authorization` is caller-to-client only and `hermes_conference_visibility` owns conference visibility. Follow-on DDL packet: `reports/hermes-authorization-ddl-apply-packet-2026-06-03.md`. |
| **deferral_reason** | NOT a Pre-build Gate failure. The table is architecturally justified. Production DDL was prerequisite-blocked until R1/R2/R3, fresh absence checks, explicit bounded operator authorization, and apply receipt; all were satisfied on 2026-06-03 by `active/verification/hermes-authorization-ddl-apply-result-2026-06-03.json`. |
| **pre_build_gate_eval** | Q1 (worth answering >1x): **YES** - every Hermes queue/view check re-asks whether a conference is visible to Hermes. Q2 (changes as business changes): **YES** - visibility grants, call-type allowlist, authorization source, revocation, retention, and DSAR/legal-hold posture evolve. Q3 (at least one future caller other than operator-of-the-moment): **YES** - Hermes analyzer, HITL OPS apply owner, A4/Hermes launch ledger, security/audit review, and future retrieval agents all need this answer. Gate verdict: **PASS** (all 3 YES); build is architecturally justified but still production-gated. |
| **gate_verdict** | PASS (all 3 YES) |
| **adr_link** | N/A for passing gate; no Pre-build Gate rejection ADR required. |
| **invariants** | `hermes_conference_visibility` stores only conference-level Hermes visibility grants. Caller-to-client authority remains in `hermes_authorization`; `client_scope_assignments` remains the conference-to-client K2 source. Rows soft-delete through `deleted_at`; no physical purge without legal-hold/DSAR review. |
| **owner** | josh |
| **status** | completed |
| **applied_evidence** | `active/verification/hermes-authorization-ddl-apply-result-2026-06-03.json`; helper workflow `gt6JsfTFrZIofn3s` deactivated after bounded apply; apply execution `99614`; BigQuery jobs `job_6TdD7Ltv36aOjr8ELqbsXJPpbRv7` (`hermes_authorization`) and `job_2FOmyizkgqcmIJKvube7lxmeD7Wx` (`hermes_conference_visibility`); both final tables exist, match schema/partition/clustering, and have `numRows="0"`. |
| **next_review_date** | CLOSED 2026-06-03 (applied). |
| **last_review_at** | 2026-06-03 (R1/R2/R3 PASS and bounded production DDL apply PASS; downstream view migration, grant seeding, A4, Hermes Phase 1, and historical `client_slug` populate-pass remain blocked). |
| **escalation_rule** | NO auto-alert for DDL status (completed). Halt any view migration, grant seeding, A4 fire, Hermes production retrieval, or historical `client_slug` populate-pass write unless a separate packet/receipt/authorization covers that downstream action. |
| **observable_unblock_signals** | COMPLETED for table DDL: R1/R2/R3 PASS; fresh preflight proved both Hermes tables absent; explicit operator authorization named both exact tables and excluded DML/grant seeding/Pinecone/A4/Hermes/populate-pass writes; apply-result receipt proves both tables live, empty, partitioned, clustered, and helper deactivated. Remaining downstream signals live in Tracker #28 and future view/helper packets. |
| **sentra_anchor** | K2 rule (MEMORY `feedback_client_slug_explicit_authz_K2.md`) - this row separates conference visibility from caller-to-client `client_slug` authority so `hermes_authorization` does not become a mixed-purpose table. |
| **cross_references** | `reports/hermes-authorization-placement-schema-review-packet-2026-06-03.md`; `reports/hermes-authorization-ddl-apply-packet-2026-06-03.md`; Tracker #28; `active/verification/u16-client-scope-assignments-apply-result-2026-06-03.json`; `reports/pinecone-k2-client-contract.md`; `reports/hermes-citation-surface-migration-spec.md`. |

---

### 31. `hermes-airweave-multi-user-orchestration-gates`

| Field | Value |
|-------|-------|
| **title** | Hermes + Airweave multi-user orchestration gates before shared ChiefAIOfficer agent access |
| **originating_plan** | `reports/hermes-airweave-multi-user-orchestration-plan-2026-06-07.md`; ADR `docs/adr/0012-airweave-sidecar-hermes-orchestration-governance.md`; Hermes PR #1 source docs in `E:\Agent Sandboxes\hermes-vps-sandbox` |
| **deferral_reason** | Airweave and shared Hermes orchestration are architecturally promising but not production-authorized. Hosted Airweave, multi-user Hermes, Slack/email mutation, and connector-backed retrieval require enterprise/DPA, source-of-truth, queue/cache, K2, DSAR, consent, and receipt gates before live use. |
| **unblock_gate** | Hermes PR tests and scorecard gates pass; Airweave `opensrc` reference returns a valid exact commit pin; enterprise/DPA and connector semantics are approved; Gateway Scope Budget, queue lease, cross-scope cache denial, redacted memory-write, provider circuit-breaker, K2, A4/Hermes, DSAR, consent, and audit gates are receipt-backed. |
| **owner** | josh |
| **status** | in-progress |
| **next_review_date** | 2026-06-15 |
| **last_review_at** | 2026-06-07 (row created from Hermes/Airweave orchestration source-of-truth consolidation; no production connector wiring authorized). |
| **escalation_rule** | auto-alert #single-brain-ops-alerts if Airweave or Hermes production retrieval is proposed without this row's gates being receipt-backed. |
| **sentra_anchor** | K2 rule and Hermes two-gate visibility invariant; Airweave must remain a non-authoritative context sidecar. |
| **cross_references** | `docs/adr/0012-airweave-sidecar-hermes-orchestration-governance.md`; `reports/hermes-airweave-multi-user-orchestration-plan-2026-06-07.md`; `CONTEXT.md` terms `airweave_context_sidecar`, `Hermes Orchestration Plane`, and `Gateway Scope Budget`; Tracker #28; Tracker #30. |

---
## Footer — enforcement cross-link

Bi-weekly review enforcement is implemented in the `/sb-eow` skill — specifically `.claude/skills/sb-eow/SKILL.md` Step 2.10 (Round 5 alert convention). The skill is the canonical surface for surfacing rows where `next_review_date <= TODAY()` and for emitting `#single-brain-ops-alerts` escalations when the date passes without a status change.

### Bulk-bump 2026-05-26

**Trigger:** 18 rows had `next_review_date <= 2026-05-26` and `status = pending` on 2026-05-26 (17 rows at 2026-05-18 had been silently overdue 8 days; row #18 was due today). The 2026-05-22 Friday `/sb-eow` was skipped (EOW 2026-05-15 §13 additive patch applied instead), so the bi-weekly enforcement gate did not fire on schedule.

**Operator decision (this session):** bulk-bump all 18 to `next_review_date = 2026-06-08` (next bi-weekly Monday, +21 days from review date). Audit basis: EOW 2026-05-15 §13 "Out-of-Window Weekly Delta" + Handoff 2026-05-26 Current State Dashboard confirm **no external preconditions fired for any of the 18 rows during the 2026-05-18 → 2026-05-26 window**. Specifically: rows #1–#15 + #17 have unblock_gates that depend on multi-week organic data accumulation, named operator decisions, or Phase 2 / WF-14 work that has not started; row #16's gitlink decision remains pending (`.claude-code-security-review` still untracked per `git status --short`); row #18's gates (a)+(b) both failed per D1 analysis at the time. 2026-05-28 note: G-A criterion 2 has since closed via exec `71889`, but row #18 still lacks a named client-fulfillment Drive business need, so its status remains pending.

**No individual status changes** — all 18 rows preserve `status = pending`. Each row received an inline `last_review_at = 2026-05-26 (bulk-bump per §Footer "Bulk-bump 2026-05-26")` annotation.

**Follow-on consideration:** the bi-weekly cadence may be over-tight for rows whose unblock-gates depend on multi-week-to-multi-month organic data accumulation (rows #5/#6/#10/#11/#13). A future SOP refactor might split the cadence into "active deferrals" (bi-weekly) vs "long-horizon deferrals" (quarterly). Surfaces as a candidate for the next `/sb-closeout` Phase 3 if a 2nd asker emerges; tracked here as informational only — no Tracker row spawned (per Pre-build Gate Q3: only 1 asker today).

**Audit lineage:** triggered by `/sb-assess` then drift-refactor sweep with 4-probe agent dispatch 2026-05-26 12:27–12:35 GMT+8 (this session, UUID TBD on handoff). Tracker-Auditor sub-agent's D1 report is the audit basis; full report visible in conversation history.

**Governance owner**: `josh` — owns tracker integrity, row additions/closures, schema evolution. Tracker mutations land via normal PR/commit flow; row closures (`status` → `completed` / `abandoned`) require a one-line `last_review_at` timestamp note in the row's footer when the operator updates it inside the EOW loop.

**Tracker lineage**: this is the v0 instance. Schema or process changes route through an SOP Deviation entry (`docs/SingleBrain_SOP_Deviations.md`) before edits to this file's Schema or Enforcement sections.
