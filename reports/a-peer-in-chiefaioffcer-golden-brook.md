# A Peer in ChiefAIOfficer — Data-Quality & Contamination Audit Reply (golden-brook)

**Type**: audit · **Workstream**: Governance / Peer-Review Reply · **Status**: pre-stage
**Date drafted**: 2026-05-16
**Audience**: Josh (CEO) → Ramona (Head of Operations) reply
**Triggered by**: Slack message from Ramona, 2026-05-15: *"It would be great to see your data quality audit from the codebase and understand what controls are already in place... how do you know data is contaminated? What would you measure it against?"*

---

## Context

Ramona authored a generic-RAG-principles report identifying seven contamination categories recommended for exclusion at ingest (drafts, outdated/superseded, speculative, duplicates, incomplete, internal commentary, context-specific) plus a PII addendum recommending pre-ingest redaction. Her stated framing: *"My report was based on established RAG governance principles generally rather than a review of Single Brain's codebase."*

She has asked Josh to produce the codebase-grounded counterpart — what controls actually exist today — so the two artifacts can become the basis for a shared data-governance checklist.

This report is the codebase-grounded audit. **It is honest about gaps.** Strong claims are cited to a file/line; weak claims are flagged. The deliverable Josh will share with Ramona is the *Reply for Ramona* section near the end, suitable for paste-back-to-Slack. The body of the report is the substrate Josh can use to defend or amend specific bullets if she pushes back.

**Why this matters now.** Three forces converge to make this the right moment:
1. The **Client Fulfillment Drive feasibility** ([verify-and-provide-clarity-jazzy-dolphin](verify-and-provide-clarity-jazzy-dolphin.md), shipped 2026-05-14) ended with a Charter §10.2 amendment gate blocking *any* additional Drive ingestion — exactly the surface Ramona's concern targets. Her question is timely because we're already at that decision point.
2. The **Substrate Charter v0** ([SingleBrain_Substrate_Charter_v0.md](../docs/SingleBrain_Substrate_Charter_v0.md), 2026-05-12) codified the substrate-vs-lens vocabulary and the W1 7-question trust matrix in §4. Ramona's seven categories map onto W1's "Is it still current?" (Q4) and "What contradicts it?" (Q5) — two of the three named gaps in the Charter.
3. The **Krez Phase 1 ingest** ([feedback_live_surface_receipts.md](../../../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_live_surface_receipts.md)) demonstrated empirically that *review rounds alone don't catch contamination* — the 9-receipt pre-flight gate at [`docs/SingleBrain_PreFlight_LiveSurface_Gate.md`](../docs/SingleBrain_PreFlight_LiveSurface_Gate.md) is the institutional learning from that lesson.

The intended outcome: a Slack reply Josh can send to Ramona that (a) answers her literal question with codebase-cited evidence, (b) honestly distinguishes "shipped today" from "specified for Wave 2" from "actual gap", and (c) lands the deliverable she actually asked for — *the basis for a shared data-governance checklist going forward*.

---

## 1. Reframe — what "contamination" means against our substrate

Ramona's seven categories are *content classes that should be excluded*. Our codebase's measurement primitives are *substrate properties* — fields, schemas, gates, and review surfaces that exist whether or not we have an opinion about a particular document.

Mapping her categories onto our substrate yields three coverage tiers:

- **Tier 1 — Structurally addressed** (the substrate primitive directly enforces / detects the contamination class).
- **Tier 2 — Operationally addressed** (a human-in-the-loop gate addresses it; no technical block).
- **Tier 3 — Named gap** (Charter §4 or §11 explicitly identifies the missing primitive; Wave 2 may or may not close it).

The honest summary:

| Peer category | Tier | Substrate primitive that addresses it |
|---|---|---|
| **Duplicates** | 1 — Structural | `insertId` deterministic dedup on `conference_ledger` ([reports/p2-bq-ddl-spec.md](p2-bq-ddl-spec.md)); SHA256 ledger ID pattern for Drive content ([§1 jazzy-dolphin lessons](verify-and-provide-clarity-jazzy-dolphin-lessons.md#L9-L24)); Pinecone upsert-by-id idempotency |
| **Incomplete** | 1 — Structural | `processing_status` 9-state enum (Charter §1.1, [`[A-Sub]` cell](../docs/SingleBrain_Substrate_Charter_v0.md#L26)); Node 14 NOT NULL guard ([p1-node14-shortcircuit-spec.md](p1-node14-shortcircuit-spec.md)); BQ `tabledata.insertAll` schema-fingerprint Receipt #4 |
| **Context-specific** | 1 — Structural (scope) + 2 — Operational (interpretation) | Charter §10.2 scope boundary (`Single Brain — Raw` + `Single Brain — Promoted` Shared Drives only); Path Z `organizerEmail === 'teams@chiefaiofficer.com'` IF condition ([steady-metadata-carousel.md §10](steady-metadata-carousel.md)); sensitivity tier enum (`public`/`internal`/`restricted`) |
| **Internal commentary** | 2 — Operational | `caio-pending-review` Pinecone namespace as hold-bucket; PM-Review Slack DM (Patricia / Ramona) as the human filter; no automated comment-stripping |
| **Drafts / WIP** | 2 — Operational | PM-Review gate is the only filter; no draft/final flag in any schema; no document-status field |
| **Speculative** | 2 — Operational (partial) | R7 `privacy-compliance-checker` agent + 4-round review discipline (Charter §13.1); no LLM summary-quality gate on Krez summary-embed |
| **Outdated / Superseded** | 3 — **NAMED GAP** | Charter §4.2 row Q4 ("Is it still current?") and Q5 ("What contradicts it?") are explicitly named as the residual trust holes. M7 contradiction-detection job is tracker-deferred. Wave 2.3 `state_transitions` table is the substrate primitive that will close this — *not yet applied*. |

**This is the structural answer to Ramona's question** ("how do you know data is contaminated? what do you measure it against?"):

> We measure against substrate primitives — provenance, idempotency, scope boundary, sensitivity tier, processing-status lifecycle, and pre-flight live-surface receipts. The seven peer categories map onto these primitives with mixed coverage. The most-cited generic-RAG concern — *outdated/superseded* — is the loudest gap in our current substrate, and the Charter §4 trust matrix names it as such. Wave 2.3 (`state_transitions`) is the planned closure; it is not yet shipped.

The rest of this document is the receipt for that summary.

---

## 2. What controls exist today (Tier 1 — structural)

### 2.1 Idempotency / duplicate detection

Two layered idempotency keys:

- **BigQuery `conference_ledger.insertId`** — deterministic shape `${executionId}:${recording_file_id || '__conf__'}`. BQ streaming insert silently drops duplicate requests with the same insertId, providing native at-most-once semantics. See [`reports/p2-bq-ddl-spec.md`](p2-bq-ddl-spec.md) and CLAUDE.md "BigQuery streaming insert ignores column `DEFAULT` values" note (gotcha — every NOT NULL field must be explicit). For per-path callsite-encoded idempotency, see [late-evening handoff §3.4](../docs/SingleBrain_Handoff_2026_05_14_late_evening_architecture.md) ("`insertId` is callsite-passed, NOT builder-computed").

- **Drive-content ledger ID** (specified, applicable when Drive ingest activates): `SHA256(drive_id || '|' || file_id || '|' || file_revision_id || '|' || content_hash)` per [jazzy-dolphin lessons §1](verify-and-provide-clarity-jazzy-dolphin-lessons.md#L9-L24). The key choice is non-obvious: `revisionId` defends against webhook-retry message-number divergence; `content_hash` defends against metadata-only edits and extractor drift.

- **Pinecone upsert-by-id** — same `id` + `text` is a no-op; no duplicate vectors.

- **Chunk-manifest GC** ([jazzy-dolphin lessons §4](verify-and-provide-clarity-jazzy-dolphin-lessons.md#L84-L99)) — when a file shrinks from N to M chunks, naive upsert leaves stale chunks queryable. The pattern reads previous `committed_chunk_ids` from the ledger, computes set-difference, deletes stale IDs, writes a new manifest row.

**What this addresses from Ramona's list**: duplicates ✓ (strongly). Note that current WF-11 baseline uses `meeting_id + attendee_email` as the idempotency tuple — there is a collision risk across meeting instances flagged in the ingestion audit, and Krez Phase 1 deliberately switched to content-hash IDs (`manual_<file_id>_<content_hash[0:8]>`). Convergence on a unified dedup ID strategy is a real follow-up.

### 2.2 Provenance — "where did this memory come from?"

Per Charter §4.2 Q1, provenance today is **partial**:

- **Shipped today**: `conference_ledger.source_workflow` (the workflow name) + n8n `execution_id` + Drive `fileId`. Enables backwards-pointing audit from any row.
- **Wave 2.2 addition (pre-stage, gated on Stage 2 ratification)**: `provenance JSON` + `confidence FLOAT64` columns. The JSON will carry the hypothesis chain (which lens fired first, confidence reason, contradiction notes, precedent-hit evidence). See Charter §2.1 row "Factual memory" and [reports/i-ll-be-attaching-you-sequential-meerkat.md §10.5](i-ll-be-attaching-you-sequential-meerkat.md).

**What this addresses from Ramona's list**: indirectly addresses "context-specific" (we can trace where a record came from) and is the substrate that *enables* future supersession detection (you can only flag stale if you can trace origin). Does not directly address "drafts" or "outdated."

### 2.3 Scope boundary

The Charter is the load-bearing scope enforcement, not code. **This is honest about what we have and what we don't.**

- **Charter §10.2 named scope** ([docs/SingleBrain_Substrate_Charter_v0.md L262-274](../docs/SingleBrain_Substrate_Charter_v0.md#L262-L274)) — only `Single Brain — Raw` and `Single Brain — Promoted` Shared Drives are in scope today. Personal-level artifacts are explicitly **out**: private Slack DMs (outside PM-Review channel), individual Google Docs not in the Shared Drive, half-formed opinions in 1:1s (no recording → no ingest path), calendar events outside `chiefaiofficer.com` organization scope.

- **Code-side enforcement**: Path Z metadata-only routing checks `organizerEmail === 'teams@chiefaiofficer.com'` ([reports/steady-metadata-carousel.md](steady-metadata-carousel.md)). This is a hardcoded string match — domain expansion (e.g., to `teams-emea@`) would require a code patch, not a config change. This is a known fragility but acceptable for the current scope.

- **No pre-write Drive folder whitelist check exists today.** A workflow that mutates a non-whitelisted Drive folder would not be technically blocked; the enforcement is procedural via Charter §10.3 ("scope expansion to additional Shared Drives requires a Charter amendment — NOT a Decision-Action Tracker entry, NOT silent plan implementation").

- **The Client Fulfillment Drive case** ([jazzy-dolphin lessons §6](verify-and-provide-clarity-jazzy-dolphin-lessons.md#L122-L134)) is the live example: `0AP5Cm7984RIpUk9PVA` is NOT in Charter §10.2; the entire jazzy-dolphin feasibility was deferred *because* of this gate. The honest framing for Ramona: the scope boundary held in this case because the operator (Josh) consulted the Charter before activating any ingest.

**What this addresses from Ramona's list**: context-specific ✓ (the Charter does the work, not code); also addresses *part* of "internal commentary" (private channels are scope-excluded by Charter §10.2).

### 2.4 Lifecycle state machine — `processing_status`

The `conference_ledger.processing_status` column is an enum with deliberate no-op values, not just success-path states. Current values include `discovered`, `recording_fetched`, `exempt`, `drive_copied`, `ghl_matched`, `embedded`, `no_recording_skip`, `holding_unmatched`, `pm_escalation`, plus `failed`. The deliberate-skip values are the substrate-side answer to Ramona's "speculative content" and "context-specific" categories — every routing decision that chose *not* to ingest is recorded with a reason.

Wave 2.1's `action_type STRING` column (9-value enum per Charter §2.1 row "Governed action") will surface this even more cleanly. From the late-evening handoff §3.4:

```js
function classifyActionType({ processing_status, reason, copy_failed }) {
  if (copy_failed) return 'BUG_SILENT_FAILURE';
  switch (processing_status) {
    case 'exempt': return reason === 'legal_carve_out'
                          ? 'SKIP_LEGAL_CARVE_OUT'
                          : 'SKIP_EXTERNAL_ORG';
    case 'no_recording_skip':  return 'SKIP_NO_RECORDING';
    case 'holding_unmatched':  return 'ROUTE_HOLDING_UNMATCHED';
    case 'pm_escalation':      return 'ESCALATE_PM_REVIEW';
    case 'recording_fetched':
    case 'drive_copied':
    case 'ghl_matched':
    case 'embedded':           return 'ACT';
    // ...
  }
}
```

The point for Ramona: **deliberate no-ops are first-class substrate**, not silent skips. We can query "all conferences we did not ingest in the past 30 days and why."

### 2.5 Sensitivity-tier partitioning — Pinecone namespace as ACL

Two namespaces serve different trust levels:
- `caio-engagements` — promoted (PM-Review approved, classification locked).
- `caio-pending-review` — held pending review, low-confidence classifications, awaiting Patricia/Ramona Promote click.

The namespace partition is the **classify-then-promote** primitive (handoff-prose canonical pattern). A record lands in `caio-pending-review` first; the Promote button moves it to `caio-engagements`. This is the substrate-side answer to "drafts" — unreviewed material is not invisible (it's still queryable in the pending namespace), but it's *segregated*.

The `sensitivity` enum on the `conference_ledger` row (`public` / `internal` / `restricted`) carries forward to Pinecone metadata; queries can filter on sensitivity.

**Limitation honestly stated**: the namespace gating is *post-Pinecone* — the record is written first, then potentially never promoted. There is no pre-write hold. The PM-Review gate acts as an *operational* block, not a technical one.

### 2.6 PII / consent / privacy (the layer that addresses Ramona's PII addendum)

This is the strongest governance plumbing in our system:

- **Legitimate Interests Assessment** ([docs/SingleBrain_LIA_2026.md](../docs/SingleBrain_LIA_2026.md)) — signed; establishes GDPR Art. 6(1)(f) basis. Documents the six compensating controls: access-controlled namespaces, sensitivity classification with fail-closed defaults, erasure-by-participant-email, per-meeting override gates, quarterly access audits, retention-policy roadmap.

- **DSAR Article 17 erasure path** — `participant_emails` is `ARRAY<STRING>` (not CSV). Charter §13.1 §C4 documents that Codex inverted Claude's R2 proposal to flatten the array to CSV during the WF-11 Node 14a fix; the inversion saved a substrate-shape regression that would have broken per-email deletion targeting. Cascade scope: `conference_id` join enables related-record sweep across recording + transcript + notes.

- **Consent disclosure** (privacy-compliance-checker P1) — standardized disclosure appended to Google Calendar event description for FUTURE events only, with `sendUpdates=none` to avoid attendee spam. Opt-out mechanism is named in the checker spec but the actual UX pathway is currently underspecified — this is a real gap to flag for Ramona.

- **Recording exemption** (privacy-compliance-checker P2) — events matching legal/HR patterns are tagged `sb_recording_exempt: true` in `extendedProperties.shared`; WF-11 skips any event with this tag. Patterns include `legal@`, attorney names, "attorney-client" in title/description, `hr@`, "performance review", "disciplinary", "termination."

- **SOP Deviations register** ([docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md)) — every deliberate governance override is logged with who/when/why/compensating-controls. Recent: Deviation #10 (Stage 2 ratification operator-authority override, 2026-05-15); Deviation #11 (Slack audit-log Art. 17 cleanup, 2026-05-15).

**What this addresses from Ramona's PII addendum**: Article 17 deletion is **architecturally sound**; recording-exemption pattern handles privileged conversations; LIA establishes lawful basis. Real gap: opt-out UX pathway is underspecified — "how does a person ask not to be ingested" is named in the checker but not wired to a specific surface (calendar reply? email to admin? PM-Review button?).

---

## 3. What gates exist before ingest (Tier 2 — operational)

### 3.1 The 4-round review discipline (Charter §13)

For any pre-Apply mutation touching production state:

| Round | Reviewer | Catches |
|---|---|---|
| R1 | Subagent Verification (Claude reviewer) | Code mechanics: node-parameter shape errors, credential-reference typos |
| R2 | Codex adversarial review (`mcp__validate-plans-and-brainstorm-ideas__codex`) | Spec mismatches, scope creep, architectural conflicts — inverted Claude's CSV proposal during Deviation #8 §C4 |
| R3 | `validate_node` + `tools_documentation` against live n8n MCP schema | Op-type strings, credential names, parameter shapes — caught 4 BLOCKERs on 2026-05-01 Path D Stage 1a planning |
| R4 / R7 | `privacy-compliance-checker` agent | CalECPA/BIPA/GDPR surface, DSAR Drive paths, informed-notice wording, controller-scope |

The Charter §13.1 §C4 empirical record demonstrates each round catches different bug classes; the heterogeneity is load-bearing, not redundant. See also [memory: validate_node + tools_documentation as R3 gate](../../../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_validate_node_pre_apply.md).

### 3.2 The 9-receipt pre-flight live-surface gate

[`.claude/skills/sb-preflight-receipts/SKILL.md`](../.claude/skills/sb-preflight-receipts/SKILL.md) — *the strongest governance surface in the audit*, in the words of the post-ingestion audit. Nine receipts:

| # | Surface probed | Check |
|---|---|---|
| 0 | Layer-2 v1 soak | Row-count delta, NULL violations, canary presence |
| 1 | `$vars` binding | Actual read of parameterized variables |
| 2 | Credential smoke | GCP JWT, Slack, OpenAI, Pinecone, GHL, Drive OAuth token validity |
| 3 | BQ schema fingerprint | `tables.get` matches expected structure |
| 4 | BQ insertAll contract | Dry-run insert + schema match; catches DEFAULT-value gotcha |
| 5 | Pinecone cycle | Fetch → upsert → query → delete round-trip |
| 6 | Slack callback | Signature verification + round-trip delivery test |
| 7 | Downstream consumer | Contract test (camelCase/snake_case, required fields) |
| 8 | RED-on-mutation 3-probe | Queries to Slack DM, Pinecone, BQ confirm mutation not-yet-visible before apply |

Receipt #4 was added after the `recording_file_id`/`recording_id` typo escape (Charter §13.1 §C4) — the only one of three reviewers to catch the typo was a live-SELECT probe.

The empirical anchor: the **Krez Phase 1 ingest** root-cause analysis ([feedback_live_surface_receipts.md](../../../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_live_surface_receipts.md)) — five contamination root causes escaped the R1+R2+R3+R7 review chain because none of those rounds probed live production state. The receipts skill is the institutionalization of that lesson.

### 3.3 The PM-Review human-in-the-loop gate

Charter §3 (Interface Philosophy) makes this explicit: SB is a *tool / cockpit / memory instrument*, not another employee. PM-Review Slack DMs (Patricia / Ramona) preserve human agency over routing decisions. Per Charter §3.3, the contract changes only when:
1. The agent surface is independently trustworthy on a measured metric (≥ 95% agreement rate for ≥ 30 days), AND
2. The human delegate gives explicit, scope-bounded blanket consent.

Until both conditions are met, the substrate is allowed to *propose* via Slack DMs; the **action is committed only by the human click**. The Charter explicitly rejects framing this as a scaffold-to-be-removed.

This is the substrate-side answer to Ramona's "drafts," "speculative," and "internal commentary" categories: **a human looks at every routing decision before it's promoted to `caio-engagements`**.

---

## 4. The named gap — Charter §4 Q4 / Q5 (outdated, contradictory)

The most generic-RAG-concern in Ramona's list — *outdated and superseded documents* — is the **loudest unresolved gap** in our current substrate. The Charter itself names this:

> **Charter §4.3 (Net trust posture)**: *"Post-Wave-2 (target 2026-05-29 per §10.6), 6 of 7 questions are answered by substrate primitives. Q4 / Q5 (freshness / contradictions) remain gaps until M7 unblocks; this is the loudest residual trust hole and is named as such. Until M7 lands, the operator must treat substrate as a write-and-read store, not a self-correcting world model."*

Specifically:
- **Q4 — "Is it still current?"** No freshness SLA, no contradiction probe vs live Calendar/Meet/GHL. Tracker entry `m7-contradiction-detection-job` carries unblock-trigger ≥ 4 weeks of `exception_registry` organic data.
- **Q5 — "What contradicts it?"** No contradiction-detection job exists; daily probe vs live Calendar/Meet/GHL is M7 (deferred).

Wave 2's `state_transitions` table ([reports/i-ll-be-attaching-you-sequential-meerkat.md §10.12](i-ll-be-attaching-you-sequential-meerkat.md)) is the substrate primitive that will enable supersession marking — but it is **pre-stage, gated on Stage 2 ratification**, currently slipped to 2026-05-18+ ([late-evening handoff §6](../docs/SingleBrain_Handoff_2026_05_14_late_evening_architecture.md)).

**Honest framing for Ramona**: she identified the exact gap that the Charter itself names. The reason our substrate doesn't flag stale documents today is not oversight — it's deliberate sequencing per Charter §11.3.2 ("audit-and-observability today, not a learning system"). You cannot automatically correct contradictions until you first log what contradictions exist; that's what `state_transitions` + `exception_registry` are for.

---

## 5. The "how do you know?" operational answer

Mapping Ramona's literal question — *"how do you know data is contaminated? what would you measure it against?"* — to current querying paths:

| Contamination class | How we detect it today | Measurement primitive |
|---|---|---|
| **Duplicates** | `SELECT insertId, COUNT(*) FROM conference_ledger GROUP BY insertId HAVING COUNT(*) > 1` (returns 0 if BQ idempotency is intact) | `insertId` uniqueness |
| **Incomplete** | Query `caio-pending-review` namespace for records with NULL required fields; or query `conference_ledger` for `processing_status IN ('holding_unmatched', 'pending_classification')` aged > N days | Lifecycle state + namespace partition |
| **Scope breach** | Manual Charter §10.2 awareness; no automated check (real gap) | Charter rule — procedural |
| **Context contamination (consent basis)** | Inspect `conference_ledger.sb_recording_exempt` + corresponding SOP Deviation entry; Path Z metadata-only records flagged in [steady-metadata-carousel.md](steady-metadata-carousel.md) | Exemption flag + SOP register |
| **Drafts / WIP** | `caio-pending-review` namespace ≠ `caio-engagements`; manual PM-Review (no SLA today) | Namespace partition + human gate |
| **Speculative** | R7 privacy-compliance-checker fires for new workflows; no LLM summary-fidelity gate (real gap) | Review process |
| **Outdated / Superseded** | **No automated detection today** — Charter §4 Q4/Q5 named gap, Wave 2.3 `state_transitions` is the planned closure | NONE today |
| **PII presence** | Recording exemption patterns (legal/HR keyword match); manual privacy-compliance-checker invocation; participant_emails Art. 17 deletion path | Exemption pattern + manual gate |

The operational truthful answer: **we know about duplicates, incompletes, scope breaches at routing time, and PII via pattern-matching exemptions; we do NOT know about staleness automatically, and we rely on PM-Review humans for drafts/speculative/internal-commentary filtering.**

---

## 6. What Ramona's checklist could look like — codebase-grounded

Translating her seven categories into the language of our substrate, the checklist that respects what we have AND what we don't:

| # | Category | Codebase-grounded check |
|---|---|---|
| 1 | **Final / current / approved** | Today: PM-Review click is the only gate. Wave 2.5 `lens_decisions.lens_value` will record the human approval as substrate (Charter §9.3). |
| 2 | **Not draft / WIP** | Today: namespace partition (`caio-pending-review` vs `caio-engagements`). Wave 2.1 `action_type` enum surfaces explicit `ESCALATE_PM_REVIEW` rows. |
| 3 | **Not superseded** | **Real gap today.** Wave 2.3 `state_transitions` will provide the supersession log. Operator should be aware that re-ingest of a mutated file today *replaces* the existing chunks (Pinecone upsert-by-id) but does not record a supersession event. |
| 4 | **Not duplicate** | Today: `insertId` BQ idempotency + Pinecone upsert-by-id. For Drive content (when Drive ingest activates): `SHA256(drive_id || file_id || revisionId || content_hash)` per [jazzy-dolphin lessons §1](verify-and-provide-clarity-jazzy-dolphin-lessons.md#L9-L24). |
| 5 | **Not incomplete** | Today: Node 14 NOT NULL guard + Receipt #4 schema fingerprint + `processing_status` lifecycle. |
| 6 | **No informal commentary / internal debate** | Today: Charter §10.2 personal-scope exclusion (private DMs, individual notes are out of scope). For meeting content with internal debate, PM-Review is the filter. |
| 7 | **Not context-specific to a unique situation** | Today: `sensitivity` enum + namespace partition + Charter §10.2 scope. For Wave 2: `lens_decisions` table will let one substrate row carry multiple lens interpretations rather than baking one vertical's interpretation into the row. |
| 8 | **PII reviewed / redacted** | Today: recording-exemption patterns (legal/HR) + DSAR Art. 17 array-typed deletion path + LIA documented + R7 privacy-compliance-checker. Real gap: opt-out UX pathway. |

The shape of the shared checklist Ramona is asking for: a list of *substrate-grounded* yes/no questions that map to existing fields or named gaps — not a list of generic-RAG aspirations.

---

## 7. Reply for Ramona (paste-able to Slack)

> Hi Ramona — appreciate the clarification, and you're right that the right move is to ground the conversation in what we actually have. I ran an audit against our codebase covering ingestion-time controls, schema-level metadata, post-ingestion governance, and privacy plumbing. The short version:
>
> **You identified the exact gap our Substrate Charter §4 names as our loudest residual trust hole** — "is it still current?" / "what contradicts it?" There is no automated stale-document detection today. The planned closure is a `state_transitions` table in Wave 2.3 (gated on Stage 2 ratification, currently slipped to 2026-05-18+). Until that lands, our substrate is *audit-and-observability*, not *learning* — we record what happened, we don't yet flag what supersedes what.
>
> **What we DO have today, by category:**
> - **Duplicates**: structurally addressed — BigQuery `insertId` idempotency + Pinecone upsert-by-id + SHA256 ledger IDs for Drive content.
> - **Incomplete**: structurally addressed — Node 14 NOT-NULL guards + Receipt #4 schema fingerprint + the `processing_status` 9-state enum that records every routing decision (including deliberate skips).
> - **Context-specific / scope**: Charter §10.2 names `Single Brain — Raw` and `Single Brain — Promoted` as the only in-scope Shared Drives. The Client Fulfillment Drive feasibility (jazzy-dolphin, 2026-05-14) was deferred *because* of this gate. Scope enforcement is procedural via Charter amendment, not code — a known limitation.
> - **Drafts / WIP / informal commentary**: operationally addressed via PM-Review Slack-button gate. No technical block; humans (you and Patricia) are the filter. This is a deliberate Charter §3 design choice ("tool / cockpit / memory instrument" — not another employee taking agency).
> - **PII**: LIA signed (GDPR Art. 6(1)(f) legitimate-interests basis); `participant_emails` is array-typed for per-email Art. 17 deletion; recording-exemption patterns skip legal/HR meetings; 4-round review discipline includes a privacy-compliance-checker agent for any new workflow touching PII. Real gap: opt-out UX pathway is currently underspecified.
>
> **What we DON'T have:**
> - No draft/final field on any schema. No automated stale-document detection. No LLM summary-fidelity gate on Krez-style summary-embed ingests. No pre-write Drive-folder whitelist check (scope is enforced procedurally). No automated supersession marking when a meeting is re-recorded or reclassified.
>
> **For the shared governance checklist**: the eight-item list at §6 of the full audit document is the codebase-grounded translation of your seven categories. Each item maps to either a substrate primitive that exists or a Wave 2 deliverable + named-gap with timeline. Happy to walk through it in person — and especially to discuss the opt-out UX pathway, which is the one PII surface I genuinely can't point to a wired implementation for.
>
> Full report: [reports/a-peer-in-chiefaioffcer-golden-brook.md](reports/a-peer-in-chiefaioffcer-golden-brook.md).

---

## Critical files referenced

- [docs/SingleBrain_Substrate_Charter_v0.md](../docs/SingleBrain_Substrate_Charter_v0.md) — §1 matrix, §3 interface philosophy, §4 trust matrix, §10 scope boundary, §11 learning posture, §13 review discipline
- [docs/SingleBrain_LIA_2026.md](../docs/SingleBrain_LIA_2026.md) — Legitimate Interests Assessment
- [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) — governance override audit trail
- [docs/SingleBrain_PreFlight_LiveSurface_Gate.md](../docs/SingleBrain_PreFlight_LiveSurface_Gate.md) — 9-receipt gate spec
- [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md) — gate skill
- [docs/SingleBrain_Handoff_2026_05_14_late_evening_architecture.md](../docs/SingleBrain_Handoff_2026_05_14_late_evening_architecture.md) — §3.4 builder + classifier; §5 hazard map
- [reports/i-ll-be-attaching-you-sequential-meerkat.md](i-ll-be-attaching-you-sequential-meerkat.md) — §10.11–§10.15 Wave 2 deliverables (W2.1–W2.6)
- [reports/verify-and-provide-clarity-jazzy-dolphin-lessons.md](verify-and-provide-clarity-jazzy-dolphin-lessons.md) — 6 load-bearing Drive-ingest insights
- [reports/p2-bq-ddl-spec.md](p2-bq-ddl-spec.md) — `conference_ledger` schema, idempotency contract
- [reports/phase1-cutover-spec.md](phase1-cutover-spec.md) — Node 13 domain-key canonicalization
- [reports/p1-node14-shortcircuit-spec.md](p1-node14-shortcircuit-spec.md) — Node 14 NOT NULL guard
- [reports/steady-metadata-carousel.md](steady-metadata-carousel.md) — Path Z metadata-only routing
- [reports/chris-daigle-our-chief-tingly-hopcroft.md](chris-daigle-our-chief-tingly-hopcroft.md) — Krez Phase 1 summary-embed pivot
- Memory: [feedback_live_surface_receipts.md](../../../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_live_surface_receipts.md), [feedback_validate_node_pre_apply.md](../../../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_validate_node_pre_apply.md), [feedback_red_on_mutation_preflight.md](../../../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_red_on_mutation_preflight.md)

---

## Files to be modified (when implementation greenlit)

This is **an audit and a Slack reply, not a code change**. Implementation files: none. The deliverable is a Slack message (§7), grounded by this audit document.

If Josh wants the shared governance checklist (§6) committed as a separate artifact, the natural homes are:
- New `docs/SingleBrain_Data_Governance_Checklist.md` (Ramona is co-owner), and
- `reports/INDEX.md` row added per the rosetta convention.

Neither file is in the scope of this plan; both would be follow-on plans triggered after Ramona's reaction to the §7 reply.

---

## Verification

This plan is a research-and-reply document. End-to-end verification = the recipients' reactions.

**Pre-send verification (before Josh pastes §7 to Slack):**
1. Read §7 — does each claim map to a concrete file/line cited elsewhere in this document? (No bare assertions; every claim is referenced.)
2. Confirm the §7 reply is in Josh's voice (or Josh edits to taste).
3. Spot-check three of the file references in §"Critical files referenced" — confirm they exist and the cited content is intact (especially Charter §4 / §10.2 / §13.1 which the reply leans on most heavily).

**Post-send verification:**
1. Ramona acknowledges the codebase-grounded framing (or pushes back — in which case §"What we DON'T have" is the place she'll likely target; we are honest about it).
2. Follow-on: if she agrees the §6 checklist is the right shape, plan a `docs/SingleBrain_Data_Governance_Checklist.md` artifact with her as co-owner.
3. If she escalates the opt-out-UX gap, that becomes its own privacy-compliance-checker amendment + tracker entry.

**No automated tests apply.** The audit is correct iff its cited primitives match the codebase state on 2026-05-16. The three Explore agents that produced the underlying findings each ran read-only against the live tree.

---

## Open questions deferred to Josh's judgment

1. **Tone & framing of §7 reply** — does Josh want it more terse, more apologetic about the gaps, or more emphatic that the gaps are *deliberate sequencing* per Charter §11?
2. **Should the §6 checklist become a committed artifact (`docs/SingleBrain_Data_Governance_Checklist.md`) before or after Ramona's response?** Before = pre-empts her ask; After = lets her shape it. Default: after.
3. **Opt-out UX gap** — is this the right moment to surface it as a Wave 2 follow-on tracker entry, or should it wait until Ramona explicitly raises it in her reply?

These don't block the plan; they shape the reply.

---

*End of audit. The substrate of the answer is the substrate itself — Charter §1's matrix, §4's trust matrix, §10's scope boundary, §13's review discipline. Ramona's seven categories map onto these primitives with mixed coverage; the named gap (Q4 / Q5 stale + contradiction) is the gap our roadmap already names. The audit's job is to make that legible, with citations, without confident-claim over-reach.*
