# Single Brain — Substrate Charter v0

**Status**: v0 — initial draft per Wave 1 deliverable W1.1
**Date**: 2026-05-12
**Authoritative source**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` §10.7 (canonical 12-section list) + §11.3.3 (G3 amendment adding §13 Review discipline)
**Supersedes**: none (this is v0)
**Charter purpose**: codify the Single Brain substrate architecture as the canonical organizing axis for all future planning. Every other Wave-1 deliverable references this file.
**Sentra source canon**: 6 essays in `docs/Sentra World Model/` (W1–W6 mapping in §12 References)

---

## Section 1. The Matrix

**Summary**: every Single Brain (SB) artifact lives in one cell of a 4×2 grid — `(Factual / Interaction / Action / Context-graph-and-reasoning) × (Substrate / Lens)`. The matrix is the canonical organizing axis for all SB planning post-Wave-1 (per plan §10.7 row 1; expanded from 3×2 to 4×2 by Delta 12 / N1).

Substrate = the role-neutral, ontology-agnostic fact about state (what exists / what happened / what changed / what connects). Lens = a role-specific or workflow-specific interpretation of substrate (e.g., "this conference is `client_fulfillment`" is a lens decision; the conference itself is substrate). The discipline is to **lift lens decisions OUT of substrate primitives** so a second vertical can reuse the substrate without re-migration.

### 1.1 Placement of current SB primitives (Phase-1 Agent A audit Section D)

| Cell | Current SB primitives | Status |
|------|----------------------|--------|
| **Factual — Substrate** | Drive folder IDs, `client_folder_registry`, `domain_alias`, `conference_id`, recording fileId, `participant_emails` ARRAY | OK |
| **Factual — Lens** | Implicit in WF-11 Node 13 / Node 18b jsCode (domain → client mapping rules); not yet a queryable artifact | partial (not surfaced) |
| **Interaction — Substrate** | Google Meet `summary_chunks` (Gemini Notes via WF-11), `conference_id` linking, Slack `ts` on PM-Review DMs; **`verbatim_chunks` declared in-scope per §10.2.1 (Wave-2 BQ `conference_transcripts` per [reports/we-want-to-plan-modular-lollipop.md](../reports/we-want-to-plan-modular-lollipop.md), gated on counsel-signoff per Unit U17)** | OK on summary; verbatim spec-merged 2026-05-24, apply pending |
| **Interaction — Lens** | PM Review thread → Promote-click correlation (handoff-prose only); transcript chunk role-coloring | partial (prose-only) |
| **Action — Substrate** | `processing_status`, n8n `exec_id`, `archive_enforcement` TIMESTAMP, `promoted_at` | OK on 3/7 paths, gap on 4/7 (no-op rows for `SKIP_NO_RECORDING`, `ROUTE_HOLDING_UNMATCHED`, Node 14 historical bug, Round-5 untested) — Wave 2.1 `action_type` enum (§10.11) lifts to 9-value coverage |
| **Action — Lens** | PM Review Slack buttons (`promote_client_fulfillment` etc.); `archive_enforcement` lens intent currently substrate-coupled | OK on PM; lens-substrate coupling pending Wave 2.5 `lens_decisions` (§10.14) |
| **Context-graph — Substrate** | `domain_alias` ↔ `client_folder_registry` join; `state_transitions` (DEFERRED to W2.3 per §10.12) is the missing primary substrate primitive here | gap — Wave 2.3 lands the primary primitive |
| **Context-graph — Lens** | Pinecone `caio-engagements` namespace embeds domain enums (`relationship/strategic/delivery/signal/build`); substrate-pretending — its enums make it lens. M4 raw-events namespace is deferred (tracker entry `m4-raw-events-pinecone-namespace`, unblock = second-vertical commitment) | partial — lens-coupled-into-substrate |

Bold finding: Pinecone `caio-engagements` is *substrate-pretending*. Its domain enums bake one vertical's lens into what is supposed to be raw substrate. Honest naming in §9.

---

## Section 2. 4-Pillar Mapping

**Summary**: W6 defines Company Brain as **four pillars**, not three. Section 2 maps each pillar to its current SB substrate primitive (today) and Wave-2 addition (post-2026-05-26), so the gap between "what SB models today" and "what a Company Brain requires" is legible.

W6 verbatim (W6 lines 19–24):

> *"Factual memory + human communication + context graph and reasoning + governed action = company brain. If one of these is missing, you get something useful but incomplete. Facts without communication become a searchable archive. Communication without structure becomes transcripts and summaries. Reasoning without provenance becomes plausible guesses. Action without context becomes brittle automation."*

### 2.1 Pillar-to-primitive table

| W6 pillar | Current SB substrate (BQ table.column / artifact) | Wave-2 addition |
|-----------|---------------------------------------------------|-----------------|
| **Factual memory** | `single_brain_audit.conference_ledger` (one row per meeting), `single_brain_audit.client_folder_registry`, `domain_alias`, Drive folder IDs, Fathom recording fileIds | `conference_ledger.provenance JSON` + `conference_ledger.confidence FLOAT64` (W2.2, §10.5) ground the factual layer in source-pointing provenance — answers W1 line 17 "Where did this memory come from?" |
| **Human communication** | Google Meet `summary_chunks` (Pinecone `caio-engagements`), Slack `ts` on PM-Review DMs, Slack permalinks on Promote clicks | Wave-2.4 `latency_observations` view exposes time-from-utterance metrics; **Wave-2 also adds `verbatim_chunks` to BQ `high-bee-492616-f4.single_brain_audit.conference_transcripts` + Pinecone `caio-engagements-transcripts` per §10.2.1 (substrate-owned verbatim, indefinite retention, per ADR-0002)** |
| **Context graph and reasoning** | Today: implicit via JOIN across `conference_ledger` + `client_folder_registry` + `domain_alias`. No explicit graph. | `single_brain_audit.state_transitions` (W2.3, §10.12) makes entity-state evolution queryable with `parent_transition_id` chain-of-causality + `reinterpretation_log_json` (C4 "reread its own past") |
| **Governed action** | `conference_ledger.processing_status` ✅, n8n `exec_id` ✅, but only 3/7 deliberate no-op paths are audited | `conference_ledger.action_type STRING` with 9-value enum (W2.1, §10.11) — every path emits a deliberate action_type; `single_brain_audit.exception_registry` (W2.6, §10.15) captures FAILURE_FIRE / HUMAN_CORRECTION / WORKFLOW_CHANGE events |

### 2.2 Why the 4-pillar framing matters

The original SB plan treated Interaction as the second layer and skipped "Context graph and reasoning" as a separable pillar. W6 makes it explicit that **reasoning without provenance becomes plausible guesses** (W6 line 24). Wave-2.2 `provenance JSON` is the bridge: it lets any reasoning layer (today's jsCode lens, tomorrow's Surface_Agent) point back at the source-of-truth artifact rather than relying on plausible inference.

---

## Section 3. Interface Philosophy

**Summary**: Single Brain is a tool / cockpit / memory instrument, not another person inside the company. PM-Review-in-the-loop is a *deliberate W3-aligned design choice* to preserve human agency over routing decisions — not a temporary scaffold to be automated away once an agent is "good enough" (anchored in T5 decision; per plan §10.7 row 3).

### 3.1 The W3 quote that locks this section

W3 verbatim (W3 line 84, contained in W3's penultimate paragraph on interface design):

> *"I do not think Company Brain should feel like another person inside the company. If it behaves too much like a copilot or an employee, it can quietly take agency away from the humans who still own the decision. It should feel more like a tool, a cockpit, or a memory instrument."*

### 3.2 Where SB applies this today

- **PM-Review gate (WF-11b Node 18b → Patricia/Ramona Slack DM → Promote click)**: routing decisions land in Patricia's Slack as a button-decision, not an automated promotion. Patricia's click writes the lens decision (`pm_promote_decision` / Wave-2.5 `lens_decisions.lens_value`). The substrate captures *what was decided by a human at what time*; it does not pre-decide.
- **Archive enforcement (Layer-2 v1, Node 8 short-circuit)**: a human operator sets `client_folder_registry.archive_enforcement` via the Archive-Set-Manual workflow; WF-11 Node 8 reads the substrate fact and short-circuits. The lens decision (when to archive) stays with the operator.
- **Manual ingest (Krez Phase 1 pattern)**: when Meet API entitlement structurally blocks automated ingest, a human-curated transcript flows through `WF-11b-Promote-Recovery-<source>` with the recovery provenance preserved in `source_workflow`.

### 3.3 Where the contract changes

Future-change condition for moving PM-Review-style gates toward agent-without-review (T5 decision):
1. The agent surface (Surface_Agent_v0 — `docs/Surface_Agent_v0.md`, W1.5) is independently trustworthy on a measured metric (e.g., agreement rate ≥ 95% on PM-Review decisions for ≥ 30 days).
2. The human delegate (Patricia for PM-Review; operator for archive) gives explicit, scope-bounded blanket consent for the surface to act without per-row review.

Until both conditions are met, the substrate is allowed to *propose* via Slack DMs; the action is committed only by the human click. The Charter explicitly rejects framing this as a "scaffold to be removed" — it is the intended steady state for decisions that own consequential routing (per W3 line 84).

---

## Section 4. 7-Question Trust Coverage Matrix

**Summary**: W1 line 17 names seven boring-but-not-boring questions every memory substrate must answer. SB today answers 1, partially answers 4, and has 3 outright gaps. Each gap is keyed to a tracker entry in `docs/SingleBrain_DecisionActionTracker.md` so the architectural intent is preserved and reviewable (per G5 decision; plan §10.7 row 4).

### 4.1 W1's seven trust questions (verbatim)

W1 line 17:

> *"Trust becomes the real test. The substrate has to answer boring questions that are not actually boring. Where did this memory come from? Who can see it? Who changed it? Is it still current? What contradicts it? What action was taken from it? Can a human correct it? Without those answers, memory becomes another black box."*

### 4.2 SB coverage matrix

| # | W1 trust question | SB primitive that answers it | Status | Gap tracker entry (`docs/SingleBrain_DecisionActionTracker.md`) |
|---|---|---|---|---|
| 1 | Where did this memory come from? (provenance) | `conference_ledger.source_workflow`, n8n `exec_id`, Drive fileId — partial today; `provenance JSON` (W2.2, §10.5) closes gap | **partial** → answered post-W2.2 | n/a — Wave 2.2 |
| 2 | Who can see it? (ACL) | Drive folder ACL + BigQuery dataset role + Pinecone namespace partition | **answered** | n/a |
| 3 | Who changed it? (audit) | n8n `exec_id` + workflow-version log; **no `state_transitions` table today** | **partial** → fully answered post-W2.3 `state_transitions` with `transitioned_by_workflow` + `created_by` (§10.12) | n/a — Wave 2.3 |
| 4 | Is it still current? (freshness) | `conference_ledger.created_at`, `processing_status`, `promoted_at`; no SLA, no freshness probe | **gap** — no freshness SLA, no contradiction probe vs live Calendar/Meet/GHL | `m7-contradiction-detection-job` (unblock: ≥4 weeks exception_registry organic data) |
| 5 | What contradicts it? | No contradiction-detection job exists. Daily probe vs live Calendar/Meet/GHL is M7 (deferred). | **gap** | `m7-contradiction-detection-job` |
| 6 | What action was taken from it? | `conference_ledger.processing_status` + `action_type` (W2.1) + n8n `exec_id` — partial today; full coverage of 9 paths post-W2.1 | **partial** → answered post-W2.1 | n/a — Wave 2.1 |
| 7 | Can a human correct it? | PM-Review Promote/Skip buttons via WF-11b-Commands; Slack-bridge fallback (paste-and-commit); `exception_registry.event_type='HUMAN_CORRECTION'` (W2.6) captures the correction record | **partial** → fully answered post-W2.6 | n/a — Wave 2.6 |

### 4.3 Net trust posture

Post-Wave-2 (target 2026-05-29 per §10.6), 6 of 7 questions are answered by substrate primitives. Q4 / Q5 (freshness / contradictions) remain gaps until M7 unblocks; this is the loudest residual trust hole and is named as such. **Until M7 lands, the operator must treat substrate as a write-and-read store, not a self-correcting world model.**

---

## Section 5. Guardrail Substrate

**Summary**: pre-flight live-surface receipts (the JSON artifacts at `active/verification/preflight-receipts-*.json`, spec'd in `docs/SingleBrain_PreFlight_LiveSurface_Gate.md`, W1.2) are the *queryable guardrail layer* — the substrate of "what gate did we run before this change, and what did it find?" Future receipt schemas are constrained per G6 decision (plan §10.7 row 5).

### 5.1 The W2 quote that frames this

W2 verbatim (W2 line 45, in the context of "doing nothing on purpose"):

> *"The system has to remember the difference between 'this is routine' and 'this only looks routine.'"*

The receipt JSON IS that memory. Every PASS / FAIL / BLOCKED verdict on a mutation gate is a substrate row about a guardrail evaluation. The Krez Phase 1 lesson — 5 root causes escaped R1+R2+R3+R7 review because no round probed live production state — is canonized as the pre-flight gate skill `.claude/skills/sb-preflight-receipts/SKILL.md` (W1.3). The skill emits the receipt; the receipt is the substrate.

### 5.2 Schema constraints on future receipts (G6 decision)

Every receipt JSON (whether emitted by the W1.2 gate skill or by a future workflow-specific gate) must include:

1. **`input_fingerprint`** — SHA256 over the canonical-JSON-serialized input set (`$vars` snapshot, target workflow ID, fixture path). Lets future queries answer "have we seen this exact pre-flight input before, and what was the verdict?"
2. **`gate_version`** — semver string identifying the gate logic that produced the verdict. Allows historical receipts to be re-evaluated when a gate spec evolves.
3. **`receipt_results` (array of {receipt_id, verdict, evidence})** — one entry per receipt (#0 through #8 per §10.2 + §11.3.2). Verdict in `{PASS, FAIL_*, BLOCKED_*}`; evidence is gate-specific structured data.
4. **`overall_verdict`** — derived: `PASS` iff every individual receipt is `PASS`; otherwise the lexicographically-first non-PASS receipt's verdict propagates.
5. **`emitted_at`**, **`emitted_by`** (workflow or skill name + version), **`target_change_ref`** (commit hash or workflow-modification descriptor).

Receipts are append-only files (one per mutation gate run); future tooling can stream them into a BQ external table for cross-receipt queries without re-architecting.

### 5.3 What this section deliberately defers

A queryable `guardrail_receipts` BQ table (importing receipt JSONs as rows) is *not* in Wave 1 or Wave 2. Receipts are filesystem artifacts today; BQ ingestion is deferred to a tracker entry to be opened when the receipt corpus reaches ~50+ rows organically (typically 1 quarter post-Wave-2 ship).

---

## Section 6. Trigger-Substrate Federation

**Summary**: trigger memory in SB is **federated** across n8n metadata, Markdown docs, and code — not unified in a single substrate primitive. Section 6 names where each trigger kind lives today and defers the `triggers_registry` unification to a tracker entry (per G7 decision; plan §10.7 row 6).

### 6.1 The W2 anchor

W2 verbatim (W2 line 46, on trigger memory):

> *"It starts because a condition changed... when this happens, here is who should care."*

W2 frames trigger memory as a first-class action-memory concern. SB models it today, but the model is fragmented.

### 6.2 Federation map (today)

| Trigger kind | Where it lives | Authority artifact |
|---|---|---|
| **Schedule triggers** (cron-style polling) | n8n workflow `nodes[].parameters` for Schedule Trigger node + `docs/SingleBrain_Implementation_Plan.md` §"Workflow Cadences" | n8n metadata (canonical) + Implementation Plan (human-readable) |
| **Webhook triggers** (inbound external calls) | n8n Webhook Trigger node settings + the latest `docs/SingleBrain_Handoff_YYYY_MM_DD.md` prose ("WF-XX listens at ...") | n8n metadata + handoff prose |
| **Manual fires** (one-shot operator workflows) | `docs/SingleBrain_OperatorRunbook_2026-05-07.md` (or later) describes when an operator fires `WF-XX-Recovery-...` workflows | Operator Runbook |
| **Internal sub-workflow triggers** (executeWorkflow) | n8n workflow nodes; cross-referenced from the calling workflow's Implementation Plan section | n8n metadata |

### 6.3 Why unification is deferred

A unified `single_brain_audit.triggers_registry` table (one row per (workflow, trigger_kind, schedule|webhook_route|manual_runbook_anchor)) was considered. Decision (G7): defer to tracker entry `triggers-registry-unification` with explicit unblock-trigger **"Phase 2 / WF-14 starts"**, since:

- The current 12-workflow scope (WF-01 through WF-12 + recovery clones) is small enough that grep+handoff covers operator needs.
- Building the registry before WF-14 (Slack callback hook) starts risks schema premature-lock — WF-14 will introduce a new trigger kind (Slack-event-callback) that the registry must accommodate.

The federation is honest; the unification waits for organic demand.

---

## Section 7. Trigger Philosophy

**Summary**: 30-min polling is SB's current trigger cadence by deliberate architectural choice; M10 latency instrumentation (Wave 2.4 — `latency_observations` view, §10.13) measures whether that cadence is acceptable as an expression of W3's value-prop ("signals move faster"). Event-driven wake-up is deferred to a tracker entry with a *data-driven* unblock-trigger, not a calendar-driven one (T6 decision; plan §10.7 row 7).

### 7.1 Current architecture

WF-11 polls Fathom + Calendar via Schedule Trigger nodes on a 30-minute cadence. This is sufficient when meeting-end-to-PM-Review-DM (latency₂ per §10.13) routinely lands under 30 minutes; it is unacceptable if latency₁ (signal_first_seen_at → pinecone_queryable_at) exceeds the agent-consumption window for downstream surfaces.

### 7.2 Unblock-trigger for event-driven wake-up (tracker entry `event-driven-wake-up`)

The condition for opening Phase-2 work on Fathom webhook + GHL pipeline-stage webhook integration:

> **"M10 P95 latency₁ ≥ 25 minutes for 2 consecutive weeks OR operator-reported lag pain on a specific signal class."**

(Tracker entry per W1.4 / §10.16 row 11.)

Two conditions, either-or. The P95 ≥ 25 min threshold leaves a 5-min margin under the 30-min polling baseline; if measurements show consistent breach, polling is no longer expressing the value prop and the event-driven architecture is justified by data. Operator-reported lag pain is the qualitative escape valve: if a specific signal class (e.g., churn-risk utterances) needs sub-5-min latency for a real downstream surface, the threshold is moot — operator-felt need overrides quantitative gates.

### 7.3 Why this is in the Charter and not the tracker alone

The principle "latency commitments are data-driven, not roadmap-driven" is architectural posture, not a deferred task. The Charter names the posture so future planners do not propose event-driven work before the data justifies it (avoiding the "ambition-outpacing-operator-bandwidth" risk surfaced in Plan-Agent-Y critique, Phase 4-bis risk register).

---

## Section 8. Precedent Ledger Framing

**Summary**: `single_brain_audit.conference_ledger` IS the precedent ledger for successful actions. `single_brain_audit.exception_registry` (Wave 2.6, §10.15) captures deviations only — via `event_type` enum `FAILURE_FIRE` / `HUMAN_CORRECTION` / `WORKFLOW_CHANGE`. The two tables together implement W2's three-category action memory (per G4 decision; plan §10.7 row 8).

### 8.1 The W2 anchor

W2 verbatim (W2 line 48, in the context of loop closure):

> *"A successful action becomes precedent. A failed one becomes risk memory. A human correction becomes a signal."*

### 8.2 Mapping to SB primitives

| W2 category | SB primitive | Notes |
|---|---|---|
| **Successful action → precedent** | `single_brain_audit.conference_ledger` rows where `processing_status='completed'` and `action_type` ∈ {`ACT`, `SKIP_EXTERNAL_ORG`, `SKIP_NO_RECORDING`, `SKIP_LEGAL_CARVE_OUT`} | Every deliberate completion (act or principled skip) is precedent. Future routing logic can query: "for clients with this domain + this attendee composition, what action did we take last 5 times?" |
| **Failed action → risk memory** | `single_brain_audit.exception_registry` rows with `event_type='FAILURE_FIRE'` | Krez Phase 1's 5 root causes (Deviation #7) seed this table at W2.6 acceptance. Future operators query: "before we ship a manual-ingest workflow, what root causes have surfaced before?" |
| **Human correction → signal** | `single_brain_audit.exception_registry` rows with `event_type='HUMAN_CORRECTION'` | Captures: Patricia's Promote-click overriding a default Skip; operator's Archive-Set-Manual fire flipping `archive_enforcement`; any reversed PM-Review decision. Signal density tells SB "these defaults need reconsideration." |
| (auxiliary) | `single_brain_audit.exception_registry` rows with `event_type='WORKFLOW_CHANGE'` | Captures: deliberate workflow mutations (Node 14a fix 2026-05-11, recovery-clone fires). Lets future contributors trace "what change preceded this failure pattern?" |

### 8.3 Why the rename (root_cause_registry → exception_registry, per G4)

The original name (`root_cause_registry`) framed the table as a failure-only catalog. W2 line 48 makes explicit that *human corrections are signals, not failures*. The renamed `exception_registry` with three-value `event_type` lets the table capture all three exception classes uniformly; failure-only views are achieved by `WHERE event_type='FAILURE_FIRE'`.

---

## Section 9. Lens Layer Placement Audit

**Summary**: SB's biggest unresolved architectural bet is whether the substrate generalizes across verticals (the W1 line 20 open question). Section 9 names which decisions assume single-vertical (`caio-engagements` Pinecone namespace, `sb_category` enum) vs which preserve multi-vertical optionality (`state_transitions`, `lens_decisions` sibling). G2's promotion of `lens_decisions` into Wave 2 is the lens-lift hedge.

### 9.1 W1's open question

W1 verbatim (W1 line 20):

> *"There is a real open question I do not yet know the answer to: does one substrate generalize across verticals, or does each vertical need its own? The bet I am making is that the substrate generalizes..."*

### 9.2 Where SB is single-vertical-coupled today

- **Pinecone `caio-engagements` namespace**: bakes in domain enums (`relationship/strategic/delivery/signal/build`) and source enums (`ghl/fathom/gdrive/...`). A second vertical (e.g., contract intelligence) cannot use this index without ontology migration.
- **`conference_ledger.sb_category`, `routing_decision`, `pm_promote_decision`**: lens decisions written into substrate columns. Wave 2.5 `lens_decisions` table (§10.14) sets up the migration path via dual-write + `v_engagement_with_lens` view; the actual lift of these columns OFF `conference_ledger` is deferred to the tracker entry `y-wave-3-lens-migration` (unblock = second-vertical commitment OR D5 re-grilled).

### 9.3 Where SB preserves multi-vertical optionality

- **`single_brain_audit.state_transitions`** (W2.3, §10.12) — entity_type / entity_id / from_state / to_state are ontology-agnostic. A contract-intelligence vertical can write `(entity_type='contract', entity_id='C-123', from_state='draft', to_state='signed')` rows alongside meeting transitions without schema change.
- **`single_brain_audit.lens_decisions`** (W2.5, §10.14) — `decision_type` discriminates per-vertical lens decisions. The sibling-table pattern means each vertical can introduce its own decision_type without touching the others.
- **`single_brain_audit.exception_registry`** (W2.6, §10.15) — `category` enum + `narrative STRING` is ontology-agnostic.

### 9.4 M4 raw-events deferred (D2)

M4 (raw-events Pinecone namespace ontology-lift) was promoted to a tracker entry rather than executed in Wave 2/3. Unblock-trigger: **"second-vertical commitment lands."** Rationale: building the ontology-agnostic namespace before a second vertical commits risks polite-fiction (we model for verticals that never arrive). G2's `lens_decisions` is the cheap hedge — it gives SB the *option* to do M4 later without rewriting Wave-2 substrate.

Honest framing: SB is **single-vertical today with a multi-vertical option preserved at substrate primitives.** If the bet that the substrate generalizes turns out to be wrong, the cost is one Pinecone namespace migration; the BQ substrate carries forward as-is.

---

## Section 10. Substrate Scope Boundary

**Summary**: Single Brain is **team-and-above memory by deliberate choice**. Personal notes, drafts, and private working memory are out of scope. W4's "individual outward" emergence framing is acknowledged but not in-scope for v0; expansion is gated on operator-validated demand (N2 decision; plan §10.7 row 10).

### 10.1 The W4 anchor

W4 verbatim (W4 lines 6–8):

> *"Company memory has to be built from the individual outward. There is an individual brain, and there is a company brain. They overlap, but they are not the same thing. An individual has drafts, private notes, half-formed opinions, local context, and working memory. A company has official documents... A personal note may become a team doc. A team doc may become a roadmap decision. A roadmap decision may become a customer commitment. Over time, the memory of the company forms through these transitions."*

### 10.2 SB's deliberate lower bound

SB ingests at meeting/team/company level only:

- **Meeting-level**: Fathom recordings + transcript chunks + Calendar events + Meet metadata.
- **Team-level**: Slack PM-Review threads, Drive Shared-Drive folders (`Single Brain — Raw` and `Single Brain — Promoted`).
- **Company-level**: SOP Deviations register, Implementation Plan, Boundary Register, EOW emissions.

Personal-level artifacts that SB does **not** ingest:
- Private Slack DMs (other than the PM-Review channel which is operator-consented)
- Individual notes / drafts (Google Docs not in the Shared Drive, Apple Notes, etc.)
- Half-formed opinions in 1:1s (no recording → no ingest path)
- Calendar events outside `chiefaiofficer.com` organization scope

### 10.2.1 Verbatim substrate — two distinct meeting-content primitives

**Status amendment (2026-05-24)**: §10.2 above declares Single Brain's lower bound as meeting/team/company level. This subsection refines what *meeting-level* substrate now contains by naming two distinct primitives where v0 implicitly carried only one.

Authoritative source: `reports/we-want-to-plan-modular-lollipop.md` (verbatim-substrate-pivot plan, converged 2026-05-24 at SHA `5a09548` after 12 Codex passes + 5-Lens execution-tree review). Architectural reasoning: [ADR-0002](adr/0002-substrate-owns-verbatim-drive-ephemeral.md).

**Two primitives**:

- **`summary_chunk`** (existing, source = Gemini Meet Notes via WF-11 Node 16). The post-v5-pivot baseline. One record per meeting in Pinecone `caio-engagements`, ~500 tokens. Generated by LLM summarization of the meeting Doc's `📝 Notes` zone. Used by Hermes today for summary-recall citations.
- **`verbatim_chunk`** (NEW Wave-2 primitive, post-spec-merge 2026-05-24; apply pending per Unit U17 counsel gate). Word-for-word slice of the Google Meet verbatim transcript Doc produced by Workspace Automatic Transcription. Canonical store: BQ `high-bee-492616-f4.single_brain_audit.conference_transcripts` (indefinite retention per ADR-0002 reasoning chain). Semantic cache: Pinecone `caio-engagements-transcripts` (1536-dim text-embedding-3-small, retrievable `metadata.text` per Codex F1 lock). ~800 tokens per chunk with 100-token overlap, preserving speaker labels + timestamps + `participant_consent_map` per R7 P9. ~40 chunks per typical meeting.

**Why two primitives, not one**: `summary_chunk` is interpretive (LLM-generated, lossy, evolves with model upgrades). `verbatim_chunk` is factual (word-for-word, stable). Conflating them would force every consumer to disambiguate at query time and would couple Pinecone schema evolution (Charter §9.2 Wave 3 lens-lift) to verbatim corpus durability. Keeping them separate lets summary recall and verbatim citation evolve independently.

**Why the verbatim primitive must be substrate-owned, not Drive-resident**: Drive enforces a hard 180-day per-meeting TTL (per `docs/SingleBrain_Admin_Data_Handling_Guide.md:202`). Drive is a cache, not an archive. Without substrate-side ownership, every verbatim consumer (Hermes citation anchoring, future retrieval agents) silently fails per-meeting on the 180-day anniversary. Full reasoning in [ADR-0002](adr/0002-substrate-owns-verbatim-drive-ephemeral.md).

**Wave 3 collision strategy**: `conference_transcripts.client_slug` is a bridge column. The canonical authz fact lives in the new `client_scope_assignments` substrate primitive (per Unit U16 of the verbatim-pivot plan + memory `feedback_client_slug_explicit_authz_K2.md` K2 rule). The bridge column is a load-bearing denormalized cache, NOT a temporary scaffold — it has a named decommission gate documented in [ADR-0002 Consequences §3](adr/0002-substrate-owns-verbatim-drive-ephemeral.md). The gate AND-s four conditions: (a) closed consumer set has migrated to JOIN through `client_scope_assignments` (enumerated 13-consumer set in ADR), (b) bridge-cache reconciliation runs zero-mismatch CLEAN for ≥30 consecutive days, (c) operator attestation against the consumer-migration Tracker entry with reconciliation evidence path, (d) rollback procedure tested in sandbox with receipt at `active/verification/bridge-column-decommission-dryrun-<date>.json`. All four AND-ed; until all four hold, the bridge column remains.

**Pinecone confidentiality framing (Codex /claudex:review 2026-05-24 CRITICAL finding correction)**: Pinecone `caio-engagements-transcripts` is a *durability* cache (re-indexable from BQ canonical per Unit U15) — it is NOT a *confidentiality* control. Pinecone `metadata.text` stores retrievable verbatim chunk text per Codex F1 retrievability lock (Unit U8a). K2 enforcement (Unit U8b `pinecone_k2_client` helper + Unit U18 CI gate) is application-tier discipline; if the helper is bypassed (raw API key compromise, alternative consumer surface that does not use the helper, mistake in n8n Code node calling Pinecone directly), `metadata.text` returns verbatim *without* BQ-side authorization gating. The apply plan selects between three confidentiality-hardening paths documented in [ADR-0002 §"Why Pinecone metadata.text is a defense-in-depth gap"](adr/0002-substrate-owns-verbatim-drive-ephemeral.md): (α) Pinecone stores IDs + vectors + minimal metadata only, verbatim hydrated from BQ post-K2 — **recommended default**; (β) per-`client_slug` envelope-key encryption of `metadata.text`; or (γ) status-quo retrievability with documented residual risk + helper-bypass anomaly detection per Unit U18. Until the apply plan binds a path, Charter §10.2.1's "Pinecone semantic cache" framing is durability-only and must not be cited as confidentiality protection.

**Retroactive EU-consent residual risk** (operator-acknowledged compensating control): Unit U9 backfill retroactively ingests pre-April-2026 meetings whose attendees never received the in-meeting consent prompt (the prompt did not exist when those meetings were recorded). Legal basis under GDPR Art. 6(1)(f) legitimate-interests is *weaker* for pre-Apr-2026 EU attendees than for forward-ingest. Compensating control: Unit U9 backfill workflow gates on `participant_emails` domain-whitelist; only affirmative-US-classified attendees auto-backfill pre-Apr-2026 (per Unit U17 affirmative-US classification algorithm). EU-domain attendees defer pending counsel decision (counsel-state machine per Unit U17). Counsel re-review trigger if any pre-Apr-2026 EU attendee is identified.

**Krez Phase 1 disposition**: the 4 existing v5 summary_chunk records in `caio-engagements` (conference_id `53dd312108056fb1`) stay as summary-only with no verbatim companion. Krez sourced markdown, not a Google Meet recording — there is no Drive Doc to backfill. Citation requests for Krez chunks render as `[citation unavailable: source_pre_dates_verbatim_substrate]` via the Unit U10 Hermes citation-identity resolver tombstone.

**Future non-Meet verbatim primitive (DEFERRED via Pre-build Gate)**: Pluggable source-of-text adapters (PDFs, Slack threads, email chains, manual call transcripts, non-Meet recordings) are explicitly deferred. Tracker entry `non_meet_verbatim_substrate_adapter_class` with `unblock_trigger=first_non_meet_verbatim_use_case` (per Unit U4). The Krez-Phase-1-style summary-only one-shot pattern remains available for non-Meet content via cloned v5 workflows; the verbatim substrate is Meet-only until the Tracker entry unblocks.

**Glossary cross-link**: `CONTEXT.md` (lazy-created 2026-05-23 during plan grilling Q1 resolution) canonicalizes `summary_chunk` vs `verbatim_chunk` terminology repo-wide. The Charter is the substrate-tier source of truth; `CONTEXT.md` is the grep-able cross-reference.

### 10.3 Why this is a Charter section, not a tracker entry

The scope boundary is a **load-bearing architectural commitment** — it shapes ACL design, privacy posture (CalECPA / BIPA / GDPR), and operator trust. Future contributors expanding scope must explicitly amend the Charter, not silently extend ingestion. Tracker entry `individual-outward-substrate-expansion` (per Delta 15 / N2 follow-on) carries the unblock-trigger:

> **"Operator-validated demand for personal-note substrate (e.g., specific use case where personal → team transition would prevent a known loss of context)."**

W4's emergence framing is preserved as an architectural acknowledgment, not a roadmap commitment.

---

## Section 11. Learning Posture

**Summary**: Single Brain is **audit-and-observability today, not a learning system**. W3 line 71's framing ("the beginning of reinforcement learning inside the company") is Phase-3+ Learning Agent territory. Section 11 names the prerequisites for that posture shift so contributors do not interpret existing substrate as a learning loop (per GR3-2 decision; plan §10.7 row 11).

### 11.1 The W3 anchor

W3 verbatim (W3 line 71, in the context of traces becoming useful):

> *"This is the beginning of reinforcement learning inside the company: traces, actions, outcomes, and feedback loops."*

### 11.2 SB's current posture

SB substrate captures:
- **What happened**: `conference_ledger` (one row per meeting)
- **What changed**: `state_transitions` (post-W2.3, §10.12)
- **What deviated**: `exception_registry` (post-W2.6, §10.15)
- **How long it took**: `latency_observations` view (post-W2.4, §10.13)

SB does **not** today close a feedback loop where outcomes shape future routing/promotion behavior. PM-Review decisions are captured; they do not auto-tune the upstream domain-key canonicalization or transcript-chunk scoring.

### 11.3 Prerequisites for Phase-3+ Learning Agent (tracker entry `learning-agent-row8`)

Activation of the learning posture requires ALL of:

1. **≥ 6 months of `state_transitions` data** — meaningful feedback requires a real population of traces (rule-of-thumb: ≥ 500 rows across ≥ 3 entity_types).
2. **≥ 6 months of `exception_registry` data** — outcome categories require a real corpus of `FAILURE_FIRE` / `HUMAN_CORRECTION` / `WORKFLOW_CHANGE` events (rule-of-thumb: ≥ 30 rows of each `event_type`).
3. **`docs/Surface_Agent_v0.md` operational** — learning requires an agent surface to read/write the loop's intermediate state. Surface_Agent_v0 is spec-only in Wave 1 (W1.5); implementation is the tracker entry `y-wave-4-surfaces-implementation`.
4. **Dedicated Phase-3 build window with stakeholder buy-in** — Learning Agent is not a side project. Operator/engineering time must be explicitly committed (estimate: ≥ 4 person-weeks).

Until those prerequisites land, Single Brain is *intentionally* observability-only. The `strategic_decision_lineage` instrument (tracker entry per GR3-1 / Delta 10) is the separable substrate that lets the CEO question — W2 line 47, *"where is the company repeatedly failing to turn decisions into action?"* — become pointable WITHOUT requiring the learning posture. Lineage answers "where did decisions fail to become action?" via trace; learning answers "given decisions that did become action, did the action work?" via outcome-feedback. The two concerns are separable. Lineage is achievable in v0's audit posture; learning is not.

---

## Section 12. References

**Summary**: the Charter draws on (a) six Sentra essays committed in `docs/Sentra World Model/`, (b) the canonical executable plan in `reports/i-ll-be-attaching-you-sequential-meerkat.md`, and (c) external organizational-memory research per W6's citations.

### 12.1 Sentra source canon

The 6 essays in `docs/Sentra World Model/` (mapped to W1–W6 throughout this Charter):

| Symbol | Essay title (filename) | Git commit SHA |
|---|---|---|
| **W1** | *Memory Is State, Not a Service* (`Memory Is State, Not a Service.docx`) | `547d4a9` |
| **W2** | *Company Brain, Part 4: Action Memory* (`Company Brain, Part 4_ Action Memory.docx`) | `80a1369` |
| **W3** | *What Building a Company Brain over the last Year Taught Me* (`What Building a Company Brain over the last Year Taught Me.docx`) | `9cda94f` |
| **W4** | *Company Brain, Part 2: Factual Memory* (`Company Brain, Part 2_ Factual Memory.docx`) | `bc75e39` |
| **W5** | *Company Brain, Part 3: Interaction Memory* (`Company Brain, Part 3_ Interaction Memory.docx`) | `524ad4b` |
| **W6** | *Company Brain: Why Most Companies Have Data But No Memory* (`Company Brain_ Why Most Companies Have Data But No Memory.docx`) | `c2debb5` |

Cited line numbers in this Charter refer to paragraph-indexed lines after `.docx`-to-text extraction (one paragraph per line, blank paragraphs stripped). The plan file `reports/i-ll-be-attaching-you-sequential-meerkat.md` already quotes the key passages verbatim in Phase-1c synthesis and the grill-decision tables — those quotes are reproduced verbatim in §§ 3.1, 4.1, 5.1, 6.1, 7 anchor, 8.1, 9.1, 10.1, 11.1.

### 12.2 External research (per W6's framing)

- **Walsh, J. P., & Ungson, G. R. (1991).** "Organizational Memory." *Academy of Management Review*, 16(1), 57–91. Defines organizational memory as stored information from an organization's history that can bear on present decisions. Cited by W6 line 6 to ground the substrate-vs-service distinction.
- **Transactive Memory Theory** (Wegner, 1985 et seq.). Explains why groups depend on "who knows what" rather than uniform recall — i.e., why memory has to be lens-tagged-per-role, not a single shared blob. W6 line 6 invokes this research to justify the multi-surface (CEO / Manager / IC / Agent) design split (D4 / W1.5).

### 12.3 Authoritative SB sources

- **`reports/i-ll-be-attaching-you-sequential-meerkat.md`** — Phase 10 (Canonical Executable Plan) is the source of truth for Wave-1 / Wave-2 deliverables. Phase 11 (Drift alignment) overlays Phase 10 with handoff-derived amendments. Phase 12 (Action item configuration) codifies the Slack-bridge fallback and tracker initialization. This Charter is the W1.1 deliverable specified in §10.3.
- **`docs/SingleBrain_SOP_Deviations.md`** — register of deliberate SOP overrides. Deviation #8 §C4 is the empirical backing for §13 Review discipline below.
- **`docs/SingleBrain_BigQuery_Schema_Step17.md`** — schema documentation for `single_brain_audit.*` tables. Wave-2 ALTERs amend this doc.
- **`docs/SingleBrain_Implementation_Plan.md`** — workflow cadences + node-level specifications. Future cell-tag appendix (per W1.6) maps existing tasks to (Factual / Interaction / Action / Context-graph) × (Substrate / Lens) cells.

---

## Section 13. Review Discipline

**Summary**: heterogeneous-reviewer chain — **Subagent Verification (Claude reviewer)** plus **Codex adversarial review via `mcp__validate-plans-and-brainstorm-ideas__codex`** — is REQUIRED for any pre-Apply mutation touching production. Different reviewer architectures surface different bug classes; the empirical evidence is in Deviation #8 §C4 (per D4 decision per Phase 11 §11.3.3; plan §10.7 row 13).

### 13.1 The empirical backing (Deviation #8 §C4, 2026-05-11)

During the WF-11 Node 14a-IF FALSE dead-end bug remediation chain:

- **Claude reviewer (Subagent Verification)** found 3 MAJOR + 3 MINOR + 1 NIT issues across the proposed fix + recovery workflow.
- **Codex adversarial reviewer** (via `mcp__validate-plans-and-brainstorm-ideas__codex` with adversarial-grilling system prompt) found 3 CRITICAL + 5 MAJOR + 1 MINOR.
- **Codex inverted one Claude finding**: Claude's R2 proposed an array→CSV transformation for `participant_emails`; Codex identified that this would have broken DSAR Article 17 erasure (the substrate-side requirement is array-typed for per-email deletion targeting). The Codex inversion saved a compliance regression that would not have been caught by either Claude alone or by a single-reviewer pre-Apply gate.
- **Live-SELECT probe** (Task 3 read-only BQ probe against `single_brain_audit.conference_ledger`) surfaced a 4th MAJOR — `recording_file_id` was being NULL-written into a column named `recording_id` (typo). All three reviewers missed this; only the live-surface probe caught it. This is the empirical anchor for Receipt #4 schema-fingerprint amendment (§11.3.2 / Drift D5).

### 13.2 What the discipline mandates

For any pre-Apply mutation touching production state (BigQuery DDL, n8n workflow `update_full_workflow` / `update_partial_workflow`, Pinecone namespace writes, Drive permission changes, Slack callback contract changes):

1. **Round 1 — Subagent Verification (Claude)**: a separate Claude reviewer agent receives the diff + the spec, returns findings classified BLOCKER / MAJOR / MINOR / NIT.
2. **Round 2 — Codex adversarial review**: invoke `mcp__validate-plans-and-brainstorm-ideas__codex` (or `claudex:plan --from-draft`) with the diff + reviewer instructions to grill the plan as a staff engineer would. Returns CRITICAL / MAJOR / MINOR.
3. **Round 3 — `validate_node` + `tools_documentation` static check** against live n8n MCP schema for workflow mutations (catches credential name / op-type / parameter shape regressions that R1/R2 miss).
4. **Round 4 — live-surface receipts** (W1.2 pre-flight gate skill — `.claude/skills/sb-preflight-receipts/SKILL.md`): 9 receipts including Receipt #0 (Layer-2 v1 soak), Receipt #4 (BQ schema-fingerprint), Receipt #8 (RED-on-mutation 3-probe). PASS required before Apply.

### 13.3 Cost / ROI calibration

- **Cost per mutation gate**: ~10–30 minutes (R1/R2 run in parallel; R3 is automated; R4 is the gate skill).
- **ROI break-even**: at least one Deviation #8-class incident avoided per quarter. Deviation #8 §C4's compliance regression (DSAR Art. 17 erasure broken) would have been an unrecoverable substrate-data-shape change requiring multi-week recovery — orders of magnitude more expensive than the review chain cost.

### 13.4 When the discipline can be skipped

**Never** for production mutations. Documentation-only changes (Wave 1 deliverables W1.1–W1.6, this Charter included) are exempt from R3 (n8n validate_node) and R4 (live-surface receipts), but R1/R2 remain encouraged for high-stakes architectural docs. The Charter v0 itself was authored under a single-agent encapsulated-subagent dispatch (per plan §13); R1/R2 are run by the main thread after delivery.

---

*End of Single Brain Substrate Charter v0.*
