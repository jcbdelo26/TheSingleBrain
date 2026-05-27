# Plan: Sentra World Model → Single Brain Context Layer Instantiation

**Status**: Draft — Phase 1 (Initial Understanding) in progress
**Date**: 2026-05-08
**Author**: Claude (Opus 4.7) on behalf of Josh
**Plan file**: `reports/i-ll-be-attaching-you-sequential-meerkat.md`
**Trigger**: User-supplied Sentra "Company Brain" series (6 docs in `docs/Sentra World Model/`) → instantiate three-layer memory architecture into Single Brain harness.

---

## Context (why this plan exists)

The user dropped six Sentra "Company Brain" essays into `docs/Sentra World Model/`:

1. **W1 — `Memory Is State, Not a Service.docx`** *(Part 5 of series)* — argues for memory as **shared substrate state** rather than per-tool memory; introduces the **substrate ↔ lens (ontology)** distinction and "semantic memory filesystem" abstraction; primitives = entities, facts, state changes, relationships.
2. **W2 — `Company Brain, Part 4_ Action Memory.docx`** *(Part 4 of series)* — defines Action Memory as the third layer (after Factual + Interaction); decomposes into **Procedural / Trigger / Execution / Outcome**; declares "doing nothing is a first-class action"; closes the loop where actions become memory.
3. **W3 — `What Building a Company Brain over the last Year Taught Me.docx`** — narrative cross-cut: company memory must emerge from the work itself; meetings/messages/calls = "chain of thought of the organization"; ontology became central; latency-of-signal is the value proposition; **substrate first, surfaces second**.
4. **W4 — `Company Brain, Part 2_ Factual Memory.docx`** *(Part 2 of series)* — (content not yet read)
5. **W5 — `Company Brain, Part 3_ Interaction Memory.docx`** *(Part 3 of series)* — (content not yet read)
6. **W6 — `Company Brain_ Why Most Companies Have Data But No Memory.docx`** *(series intro)* — (content not yet read)

The user's ask:
> "Instantiate and embed these context layers seamlessly in order to improve single brain's structured data and its core ability for future use. Spawn sub-agents to research and identify areas in each document that we can improve the harness of single brain and its overall architecture. Have agents review our previous plan and coordinate each information... harmonizing these context into one system."

The intended outcome is **not** "build a new feature." It is:
- (a) **Audit** what Single Brain already does at each Sentra layer (Factual, Interaction, Action — and the Substrate↔Lens split)
- (b) **Identify drift** between current architecture and the Sentra framing
- (c) **Harmonize** — produce a roadmap where existing Single Brain primitives (BQ registry, Pinecone, n8n workflows, Drive blueprint, World Model Boundary Assessment) are aligned/promoted/refactored into explicit three-layer + lens structure
- (d) **Future-proof** — the "structured data and its core ability for future use" hint means the user wants this audit to compound, not be a one-shot doc

Final step (per user): **invoke `/grill-me`** before locking the plan, so we close gaps via interview.

---

## Phase 1: Initial Understanding (in progress)

### Sub-step 1a — Sentra source material extracted ✅
- W1 = 1,328 words / ~1,770 tokens
- W2 = 1,517 words / ~2,022 tokens
- W3 = 2,073 words / ~2,764 tokens
- Combined ~6,500 tokens — full text loaded into agent context for Phase 1 dispatch

### Sub-step 1b — Three Explore agents dispatched in parallel (this turn)
- **Agent A** *(W1 lens — Substrate / Memory-as-State)*: maps current SB factual + substrate primitives (BQ tables, Pinecone indexes, Drive registry, Layer-2 v1) against W1's ontology-as-lens framing. Identifies where SB has hidden ontology coupling that should be lifted.
- **Agent B** *(W2 lens — Action Memory)*: maps current SB workflows (WF-11, WF-08 deactivation, Error Receiver, Krez Phase 1, Round 5, V-6, F-7) against W2's Procedural/Trigger/Execution/Outcome decomposition. Identifies where "do nothing" is *not* a first-class action today.
- **Agent C** *(W3 lens — Year-of-Building cross-cut + previous plan review)*: critical-reads `PLAN.md` and the most recent active plans (`reports/head-of-operations-is-gleaming-globe.md`, Krez Phase 1 plans, Drive Blueprint Alignment) against W3's lessons (substrate-first, latency-of-signal, lens layer drives adoption). Audits SOP Deviations register and World Model Boundary Assessment for drift.

### Sub-step 1c — Phase 1 Synthesis (this section locks in what the 3 agents converged on)

#### Convergent findings across W1 + W2 + W3 lenses

The three agents independently reach the same conclusions on six core themes. Where they diverge, I note it.

**Theme 1: State changes are not first-class** *(W1: GAP, W2: GAP via "doing nothing" hole, W3: implied by audit-shallow vs causal traces)*
- Single Brain has artifacts (rows, vectors, Drive files) and outcomes (`promoted_at`, `archive_enforcement` timestamps) but **no `state_transitions` ledger**. The "memory of what changed" must be reconstructed by joining Slack timestamps + BQ field deltas + Pinecone namespace membership.
- Anti-pattern in W1's framing: "memory of a complaint is not the email/ticket — it's the state change."
- Krez Phase 1 recovery has an authoritative outcome (4 promoted-recovery rows) but **no row records the state change "Krez transitioned from no-record → manual-ingested → BQ-audit-failed → recovered via Fix A + Fix E"** — that lives only in handoff prose and `source_workflow='WF-11b-Promote-Recovery-Krez'` markers.

**Theme 2: Ontology is coupled BELOW the substrate (W1 anti-pattern), not lifted ABOVE as a lens** *(W1: DRIFT, W3: ABSENT)*
- `caio-engagements` Pinecone index bakes in domain enums (`relationship/strategic/delivery/signal/build`) and source enums (`ghl/fathom/gdrive/...`). A second vertical (e.g., contract intelligence) cannot use the substrate.
- `conference_ledger` columns include `sb_category`, `routing_decision`, `pm_promote_decision` — these are lens decisions written into substrate schema.
- Drive folder structure IS substrate-aligned (ID-first, name-agnostic). Layer-2 v1 `archive_enforcement` column is partial-aligned (substrate fact + implicit lens decision in jsCode).
- W3's word "ontology" never appears in PLAN.md. The lens-vs-schema distinction is implicit and conflated.

**Theme 3: Live-surface receipts > review rounds (Krez Phase 1 lesson must become canonical gate)** *(W2: polite fiction in plans, W3: explicit watershed lesson)*
- Krez Phase 1: 5 distinct root causes (env var format, JWT-vs-API-key swap, n8n 60s timeout, BQ schema gap, WF-11b camelCase contract violation) **escaped R1+R2+R3+R7 review** because no round probed live production state.
- This methodology lesson is captured in Deviation #7 prose + handoff narrative. **It is not yet a runnable pre-flight gate** before Phase 2 / Stage 2 ratification / future workflows.
- Forward-proofing is deferred (Fix B for WF-11b camelCase fallback). Every future manual-ingest source will re-run the recovery cycle until Fix B ships.

**Theme 4: "Doing nothing" is partially first-class** *(W2: 3/7 explicit + audited, 4/7 implicit/silent)*
- ✅ External-org skip, legal carve-out, PM-Review pending — first-class, audited
- ⚠️ Unmatched-domain route, no-recording skip — silent or under-audited
- ❌ Node 14 bug (Path Z PATCH skip not implemented) — silent failure with no audit row
- ❌ Round 5 induced-test never fired — `matched_direct` enum untested in production
- W2's claim: "doing nothing on purpose" is data, not silence. SB only treats half of its no-op decisions as data.

**Theme 5: Loop closure is fire-driven, not routine** *(W2: 2/7 fully closed, 3/7 partial, 2/7 open; W3: traces are audit-complete but causally shallow)*
- Routine workflows (WF-11 ingest, WF-11b-Promote) close their loops cleanly.
- Exceptional workflows (Krez recovery, Round 5 induced-test, Node 14 bug, deferred Fixes B+C) have open loops — failures don't auto-feed into reusable substrate. Engineers manually transcribe lessons into Deviation register prose.
- W3's "world model" framing demands traces with causal structure ("which signals precede risks, which commitments slip, which handoffs fail"). Current traces answer "what happened" but not "what pattern is this."

**Theme 6: Value proposition drift — completeness vs latency** *(W3: explicit gap)*
- W3's value prop = signals move faster (CTO learns of churn risk during the call, not at weekly review).
- SB's implicit value prop = completeness of audit trail + correctness of routing.
- No latency SLA exists in PLAN.md. PM Review gate has no throughput target. Time-from-utterance to relevant-stakeholder-aware is not measured.
- This means: **even if every other theme above is fixed, SB still wouldn't deliver W3's actual value** unless latency becomes a first-class metric.

**Theme 7 (W3-only): Surface differentiation not planned** *(GAP)*
- W3 says: same memory, different surfaces (CEO / manager / IC / agent).
- SB has one effective surface (Slack alerts to Josh + PM Review DMs to Patricia). CEO/manager/IC differentiation is deferred Phase 3+ Month 6+.
- Implication: even with a clean substrate + lens layer, SB has not yet designed how the same memory would render differently per role. This is a future-use blocker.

#### Where the agents diverged

- **Agent A (W1)** is most aggressive on substrate refactor (proposes raw-events Pinecone namespace + ontology-agnostic primitives). Highest reward, highest scope.
- **Agent B (W2)** is most operational (root-cause registry, action_type enum on `conference_ledger`, pre-flight validator skill). Smallest unit of work per move.
- **Agent C (W3)** is most planning-level (codify live-surface receipts as mandatory gate, latency SLA, separate-schema-from-lens framing in docs). Mostly process changes, not code.

These three diverge by **scope of intervention**, not by **direction**. The harmonization plan can pick a coherent subset across all three.

#### Top-level harmonization candidate moves (deduped across all 3 agents)

Numbered for reference in Phase 2 design + /grill-me alignment:

| # | Move | Layer | Source agents | Cost | Risk |
|---|------|-------|---------------|------|------|
| **M1** | Reify state changes as first-class data (`state_transitions` BQ table) | Substrate | A1, B (implicit) | ~9h | Layer-2 v1 apply must NOT include this; defer to Tier 5 |
| **M2** | Add `action_type` enum (`ACT/SKIP/ESCALATE/ROUTE_HOLDING/NO_OP`) to `conference_ledger` | Substrate + lens | B2 | ~4h | Touches WF-11 jsCode; needs synthetic fire |
| **M3** | Codify "live-surface receipts" as mandatory pre-flight gate (skill + reusable template) | Process | A (implicit), B3, C1 | ~1.5d | Slows Phase 2 by ~30 min/deploy — acceptable |
| **M4** | Lift Pinecone schema toward `raw-events` ontology-agnostic namespace + lens at query time | Substrate (major) | A2 | ~4h spec + Phase 2 implementation | Requires dual-write during transition |
| **M5** | Explicit provenance + confidence schema in `conference_ledger` | Substrate | A3 | ~2h | Backward-compat via NULL defaults |
| **M6** | Change-log materialized view + Slack PM-Review-callback hook | Substrate + integration | A4 | ~5h | Slack `audit` scope may need plan upgrade |
| **M7** | Contradiction-detection job (daily probe vs live Calendar/Meet/GHL) | Action memory | A5 | ~4h | Surfaces noise short-term; mitigate via "audit mode" |
| **M8** | Root-cause registry (BQ table, auto-populate on fire failure) | Action memory + world model | B1 | ~1d + R3 | Requires recovery-workflow instrumentation |
| **M9** | Decision-action tracker for deferred work (Fix B, Fix C, etc.) | Action memory | B5 | ~4h | Lightweight; mostly governance |
| **M10** | Latency SLA + measurement instrumentation (utterance → stakeholder-aware) | Surface (W3 value prop) | C3 | ~2d to define + 1d to instrument | Requires defining "utterance" and "relevant stakeholder" |
| **M11** | Separate "schema" from "lens" in PLAN.md + Implementation Plan + roadmap | Documentation | A (implicit), C2 | ~3h docs only | Pure framing; no code risk |
| **M12** | Layer-2 v1 fast-track (operationalize archive enforcement this week) | Substrate (in-flight) | B4 | already planned | Existing in-flight work; this just sequences earlier |
| **M13** | Instantiate Follow-on 1 (emergent-pattern discovery SOP) as Tier-3 ritual | Process | C4 | ~30min/month | Codifies discipline now vs deferring |
| **M14** | Extend static drift gate (Row 6 of Boundary Assessment) to runtime (Follow-on 2) | World model | C5 | scope TBD | Phase 2 launch criteria, not Phase 3 deferred |

#### Coherence groupings (for Phase 2 design)

- **Group α — "Substrate primitives"**: M1 (state_transitions) + M2 (action_type) + M5 (provenance/confidence). All three reify substrate facts that are currently implicit. Tightly coupled. Cost ~15h.
- **Group β — "Ontology lift"**: M4 (raw-events) + M11 (schema/lens framing) + partial M5. The big architectural reframe. Cost ~1d spec + Phase 2 implementation. Highest leverage if a second vertical is real.
- **Group γ — "Live-surface discipline"**: M3 (pre-flight gate) + M8 (root-cause registry) + M9 (decision-action tracker). Operationalizes the Krez lesson. Cost ~3d. Lowest risk, highest near-term ROI.
- **Group δ — "Loop closure + world model"**: M6 (change-log) + M7 (contradiction detection) + M14 (runtime drift). Closes the W3 world-model gap. Cost ~2d.
- **Group ε — "Value-prop alignment"**: M10 (latency SLA). Standalone but foundational. Cost ~3d.
- **Group ζ — "In-flight sequencing"**: M12 (Layer-2 v1 fast-track), M13 (emergent-pattern SOP). Already on roadmap; just earlier.

---

## Phase 2: Design (in progress)

Dispatching 2 Plan agents in parallel with deliberately different scopes:
- **Plan Agent X — Conservative / minimal**: smallest change-set that gets material W1+W2+W3 alignment without disturbing in-flight Layer-2 v1 / Krez / Stage 2 ratification work.
- **Plan Agent Y — Architectural reframe**: full adoption of Sentra's three-layer + lens framing as canonical organizing axis. Treats this as the inflection point that reorganizes PLAN.md structure itself.

After both return, Phase 3 uses `/grill-me` to resolve scope before locking the plan.

### Phase 2 results — both Plan-agent proposals (returned 2026-05-08)

#### Proposal X — Conservative Harmonization Path (Plan Agent X)

**TL;DR**: Smallest coherent subset; respects all in-flight work; ships in 2 waves over ~14 days.

- **In scope (Wave 1, this week)**: M3 (pre-flight live-surface gate, skill+receipt template), M9 (decision-action tracker doc), M10 (latency *definition* only, no instrumentation), M11 (schema/lens framing patches), M8 spec only (DDL deferred).
- **In scope (Wave 2, post-Stage-2-soak Mon 2026-05-18)**: M2 (`action_type` enum ALTER + WF-11 jsCode patch), M5 (`provenance` + `confidence` columns ALTER, NULL-default), M8 DDL + 5-row Krez backfill.
- **Deferred** (with explicit unblock-gate per item): M1, M4, M6, M7, M12, M13, M14.
- **Load-bearing claim**: the Krez Phase 1 lesson is already paid for in pain. M3 makes it a runnable gate. Everything else either rides on that gate or waits.
- **Sequencing**: hard-gates Wave 2 on Layer-2 v1 24h-soak PASS (Fri 2026-05-15). Wave 1 is documentation-only and runs in parallel with V-6 brief send + Mon huddle without contention.
- **Risk profile**: low. Worst case is a pre-flight skill that lands as a checkbox ritual instead of a real receipt-producer (mitigated by exercising it on V-6 fire first).
- **Cost**: ~3 person-days total over 14 days, mostly markdown.

#### Proposal Y — Architectural Reframe Path (Plan Agent Y)

**TL;DR**: Adopt Sentra's three-layer × substrate-lens framing as the canonical organizing axis; reorganize PLAN.md / Implementation Plan / Operator Runbook around a 3×2 matrix; ship in 4 waves over ~6 weeks.

- **The matrix**: every Single Brain artifact lives in one cell of `(Factual / Interaction / Action) × (Substrate / Lens)`. Workflows become operations on cells, not the spine.
  - Substrate-Factual ✅: Drive folder IDs, `client_folder_registry`, `domain_alias`, `conference_id`. Pinecone `caio-engagements` ❌ (substrate-pretending — its enums make it lens).
  - Substrate-Action ⚠️: `processing_status` ✅, exec_ids ✅, **no-op rows ❌ for 4/7 cases**.
  - Lens-Action ✅: PM Review buttons; archive_enforcement intent ⚠️ (currently substrate-coupled).
- **Wave 1 (week of 2026-05-08, docs only)**: matrix reframe of PLAN.md + Implementation Plan + Operator Runbook; generalize `stage2-pre-ratification-gate.sh` into `live-surface-receipts.sh` parametrized by workflow + fixture; author `docs/SingleBrain_Surface_Brief_v0.md` naming all 4 surfaces (CEO/manager/IC/agent).
- **Wave 2 (week of 2026-05-12, post-soak)**: M1 + M2 + M5 + M8 + M9 — substrate primitives + retro backfill of Krez 5 transitions + retro NO_OP rows for the 4 silent cases.
- **Wave 3 (week of 2026-05-19)**: M4 (`raw-events` Pinecone namespace, dual-write 4 weeks); migrate `sb_category, routing_decision, pm_promote_decision` from `conference_ledger` to a sibling `lens_decisions` table; M10 latency SLA + instrumentation (P95 = 15min Fathom / 30min GHL — proposed); publish `docs/SingleBrain_Substrate_Charter.md`.
- **Wave 4 (week of 2026-05-26 / 2026-06-02)**: M6 + M7 + M14 (loop closure + drift gate); first surface artifacts (Surface_CEO/Manager/IC/Agent_v0.md as briefs, no implementation yet).
- **Migration safety**: dual-write for raw-events (4 weeks); `v_engagement_with_lens` view for lens migration; ALTER ADD COLUMN with NULL-default for everything else; rollback paths named per move.
- **Second-vertical readiness check**: ~60-70% substrate reuse if Wave 3 ontology lift completes; ~25% if Wave 3 skipped. Wave 3 is the gate.
- **Risk profile**: medium-high. Top risks: polite-fiction risk (readers keep querying old namespace), ambition-outpacing-operator-bandwidth (Wave 3 is heavy), Pinecone dual-write cost spike for 4 weeks.
- **Cost**: ~12-15 person-days over 6 weeks; ~half is documentation.

#### Side-by-side decision matrix

| Dimension | Proposal X | Proposal Y |
|-----------|-----------|------------|
| **Horizon** | 14 days | 6 weeks |
| **Scope (of 14 moves)** | 6 moves (M2, M3, M5, M8, M9, M10-def) | 12 moves (everything except M12+M13 which are already on roadmap) |
| **Includes ontology lift (M4)?** | No | Yes (Wave 3) |
| **Includes latency instrumentation (M10)?** | Definition only | Definition + instrumentation + P95 SLA |
| **Reorganizes PLAN.md structure?** | No (additive sections) | Yes (matrix becomes the spine) |
| **Names CEO/manager/IC/agent surfaces?** | No | Yes (4 brief docs in Wave 4) |
| **Second-vertical posture** | Punt — defer until committed | Treat as architectural gate (Wave 3 mandatory if real) |
| **In-flight work disturbance** | Zero | Zero through Wave 1; Wave 2+ depends on Layer-2 v1 soak passing |
| **Risk profile** | Low | Medium-high |
| **What's load-bearing** | Krez-lesson canonization | The matrix as canonical axis |

### Consolidated decision tree for /grill-me

Both agents independently surfaced these decisions. Most are binary or trinary; one is a value-prop direction:

- **D1 — Path selection**: X (conservative) / Y (architectural reframe) / hybrid (X-now + Y-later as a separately-scoped second plan)?
- **D2 — Second-vertical bet**: real-and-committed within 6 months / plausible-but-not-committed / pure-future-framing? (Drives whether M4 ontology lift is mandatory.)
- **D3 — Latency SLA scope**: definition-only-this-cycle / define+instrument+publish-P95 / define+instrument+block-future-changes-on-regression?
- **D4 — Surface differentiation**: defer entirely / 1-page brief per surface (constraints) / full design doc per surface (commitment)?
- **D5 — Lens migration aggressiveness** (only if Y or hybrid): leave `sb_category/routing_decision/pm_promote_decision` in `conference_ledger` (additive) / dual-write to `lens_decisions` table + 4-week deprecation (clean) / deferred entirely?
- **D6 — Wave 2 trigger criterion**: 24h soak post-apply (faster) / soak + Round 5 induced-test fired with `matched_direct` evidence (safer) / soak + F-7 dry-run + Round 5 (safest, slowest)?
- **D7 — Krez as canonical regression fixture**: yes-every-future-migration / no-too-domain-specific / yes-but-as-an-optional-fixture-library?
- **D8 — M3 pre-flight gate scope**: docs+checklist only / docs+receipt JSON template / docs+receipt+Slack-post-on-PASS?
- **D9 — M10 latency definition** (only if D3 != defer): "utterance → Pinecone-queryable in `caio-engagements`" (uses existing `promoted_at`) / "utterance → Slack PM-Review DM landed" (uses Node 18b ts) / both as separate metrics?

These nine questions are the spine of the Phase 3 grill.

---

## Phase 3: Review with `/grill-me`

Per user instruction, the `/grill-me` skill must be invoked **after** the research/design phases and **before** the final plan is locked. The grill should resolve at minimum these branches:
- Scope: audit-only vs. audit + remediation roadmap vs. audit + first execution wave
- Layer priority: which of (Factual, Interaction, Action) is currently weakest vs. has the highest leverage to harden first
- Substrate vs. lens: how much ontology-lifting work is in scope (Layer-2 v1 may already be the lens layer; needs verification)
- Vendor coupling: is the bet "substrate generalizes, ontologies don't" already implicit in SB, or does SB have hard ontology coupling in the substrate layer that needs unwinding
- Closeout coordination: how this plan hands off to the Krez Phase 1 / Round 5 / Drive Blueprint Stage-2 ratification threads currently mid-flight

---

## Phase 3: /grill-me — decisions locked (2026-05-08)

| # | Decision | Locked answer |
|---|----------|---------------|
| **D2** | Second-vertical bet | Plausible, not committed |
| **D1** | Path selection | Hybrid+ (X now + matrix-as-axis + Y deferred to M9 tracker) |
| **D3** | Latency scope | Define + instrument, no SLA-block |
| **D6** | Wave 2 trigger | 24h soak post-Layer-2-v1 apply |
| **D9** | Latency definition | Both Pinecone-queryable AND PM-DM-landed |
| **D5** | Lens migration | Auto-deferred (follows D1+D2 to M9 tracker) |
| **D4** | Surface differentiation | 1-page brief per surface (CEO/manager/IC/agent) |
| **D8** | M3 gate scope | Docs + receipt JSON (no Slack integration) |
| **D7** | Krez fixture | Optional fixture-library; Krez = seed entry |

---

## Phase 4: Final Plan (recommended approach)

### Headline

**Hybrid+ Sentra harmonization**: execute Plan-Agent-X's conservative substrate work over 14 days **and** simultaneously adopt the (Factual / Interaction / Action) × (Substrate / Lens) matrix as the canonical organizing axis for `PLAN.md`, the Implementation Plan, and the Operator Runbook. Defer Plan-Agent-Y's ontology lift (M4) and lens migration off `conference_ledger` to the decision-action tracker with explicit unblock-trigger ("second-vertical commitment lands"). Latency becomes a measured metric alongside completeness; surface differentiation is named via 1-page briefs that constrain Wave 2 substrate decisions; Krez Phase 1 lessons become a runnable pre-flight gate.

### Why this exists

The user supplied three Sentra "Company Brain" essays into `docs/Sentra World Model/`. Three Explore agents audited Single Brain against the W1 (substrate-as-state) / W2 (action memory) / W3 (year-of-building cross-cut) lenses and converged on six themes + fourteen candidate moves. Two Plan agents produced opposed designs (X conservative / Y architectural reframe). `/grill-me` resolved nine decisions; the locked path is hybrid: take the conservative substrate work AND adopt the matrix as documentation spine, but defer the heavy ontology lift until a second vertical actually firms up.

### In-flight work this plan must not disturb

- **Mon 2026-05-11** — Ramona huddle (Drive Blueprint Stage 1)
- **Wed 2026-05-13** — Layer-2 v1 Stage 2 ratification
- **Thu 2026-05-14** — Layer-2 v1 apply (7 ALTERs + Node 8 short-circuit + audit table)
- **Fri 2026-05-15** — 24h soak verdict
- **V-6 brief send** to Ramona (V-6 already passed exec 29843; brief ready)
- **Round 5 induced-test** (status pending; gates Stage 1b which gates Stage 2 ratification)
- **Krez Phase 1 closeout** (Fix B / Fix C deferred awaiting explicit OK)

### Wave 1 — week of 2026-05-08 (documentation + spec + skill seed)

All Wave 1 work is documentation, spec, and one new skill. Zero schema changes. Runs parallel-safe with V-6 brief send, Mon huddle, and Stage 2 pre-ratification gate.

#### W1.1 — Adopt the matrix as canonical organizing axis (M11 elevated)

- **New file**: `docs/SingleBrain_Substrate_Charter_v0.md` — defines the 3×2 matrix with current placement audit. Anchors all subsequent work.
  - **Substrate-Factual ✅**: Drive folder IDs, `client_folder_registry`, `domain_alias`, `conference_id`. **❌**: Pinecone `caio-engagements` (substrate-pretending — domain enums make it lens).
  - **Lens-Factual**: implicit in WF-11 Node 13/18b jsCode (not yet a queryable artifact).
  - **Substrate-Interaction ✅**: Fathom transcript chunks, conference_id linking, Slack `ts`.
  - **Lens-Interaction ⚠️**: PM Review thread → Promote-click correlation (handoff-prose only).
  - **Substrate-Action ⚠️**: `processing_status` ✅, exec_ids ✅, no-op rows ❌ for 4/7 cases.
  - **Lens-Action ✅**: PM Review buttons. **⚠️**: archive_enforcement intent is substrate-coupled today.
- **Patch in named follow-up plan**:
  - `PLAN.md` — new top-level §"The Matrix" before §"Recently tackled"; one-paragraph framing.
  - `docs/SingleBrain_Implementation_Plan.md` — appendix tagging existing tasks with cell labels (`[F-Sub]`, `[F-Lens]`, `[I-Sub]`, `[I-Lens]`, `[A-Sub]`, `[A-Lens]`); ~3h.
  - `CLAUDE.md` Single Brain Operations — 6-line preamble pointing contributors at the charter.
- **Verification**: grep for `Substrate` and `Lens` keywords in PLAN.md / Implementation Plan returns presence after patch; no link-rot in Charter.

#### W1.2 — M3: Pre-flight live-surface gate (skill + receipt template)

- **New skill (out-of-plan-mode)**: `.claude/skills/sb-preflight-receipts/SKILL.md` — runnable checklist that emits `active/verification/preflight-receipts-<workflow>-<YYYY-MM-DD>.json`. Matches existing audit-JSON shape used by V-6 and F-7.
- **New doc**: `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` — codifies the seven receipts that would have caught all 5 Krez root causes (already enumerated in 2026-05-07 handoff "Methodology lesson" subsection of Deviation #7):
  1. `$vars` actual read
  2. Credential smoke (token-vs-key shape)
  3. BQ `tables.get` against target table
  4. BQ `insertAll` to scratch dataset (NOT-NULL violation surface)
  5. Pinecone fetch+upsert+delete cycle (host/index drift)
  6. Slack button callback round-trip (signature regression)
  7. Downstream consumer dry-run (catches camelCase contract violations like Krez Fire #5)
- **Fixture library**: `active/verification/fixtures/krez-phase-1-seed.json` — Krez metadata-contract regression case as the first canonical fixture. Future migrations append their own.
- **First exercise**: pre-flight gate runs against V-6 brief send before Ramona delivery (real artifact, not theoretical).
- **Reuse**: pattern from `active/verification/v6-cross-tree-acl-probe-build-audit-2026-05-06.json` and `active/verification/f7-registry-mergerefresh-build-audit-2026-05-06.json`.
- **Verification**: skill produces a non-empty receipts JSON for at least one workflow this week; JSON committed alongside the change being verified.

#### W1.3 — M9: Decision-action tracker

- **New doc**: `docs/SingleBrain_DecisionActionTracker.md` — flat markdown register. Schema (markdown table): `id | title | originating_plan | deferral_reason | unblock_gate | owner | review_date`.
- **Initial rows** (8 minimum):
  - `Fix B` (WF-11b camelCase metadata fallback) — unblock: explicit user OK + R3 review.
  - `Fix C` (WF-BQ-Audit-Insert error normalization) — unblock: explicit user OK.
  - `M1` (state_transitions table) — unblock: Wave 2 settles + at least one organic Krez-class fire surfaces.
  - `M4` (raw-events Pinecone namespace) — unblock: second-vertical commitment lands.
  - `M6` (change-log MV + Slack callback hook) — unblock: Slack `audit` scope confirmation + WF-14 prep.
  - `M7` (contradiction-detection daily job) — unblock: M8 root_cause_registry has ≥4 weeks of organic data.
  - `M13` (emergent-pattern SOP as Tier-3 ritual) — unblock: ~30 days of M8 data accumulated.
  - `M14` (runtime drift gate extension) — unblock: Phase 2 launch decision.
  - `Y-Wave-3-lens-migration` (sb_category / routing_decision / pm_promote_decision off `conference_ledger` to `lens_decisions`) — unblock: second-vertical commitment OR D5 re-grilled.
  - `Y-Wave-4-surfaces-implementation` (CEO/manager/IC/agent surface code) — unblock: surface brief approved + first prototype scoped.
- **Reuse**: column pattern from `docs/SingleBrain_SOP_Deviations.md` register (NOT same file — Deviations is for SOP overrides; Tracker is for deferred work).
- **Verification**: at least 10 rows committed Wave 1; tracker review cadence = bi-weekly (Mon).

#### W1.4 — M8: Root-cause registry (spec only; DDL deferred to W2)

- **Spec inline in this plan file** (already drafted in Phase 1c):
  - BQ table `single_brain_audit.root_cause_registry`
  - Columns: `rc_id` PK, `surfaced_at`, `workflow`, `fire_iteration`, `category` enum [`env_var` / `credential` / `timeout` / `schema_gap` / `contract_mismatch` / `other`], `narrative`, `linked_deviation`, `resolved_at`, `recovery_workflow_id`
- **Backfill corpus**: 5 Krez root causes already enumerated in Deviation #7.
- **Reuse**: schema pattern from `docs/SingleBrain_BigQuery_Schema_Step17.md`.
- **Verification (W2)**: row count = 5 after backfill INSERT; queries return Krez fire-iteration narratives.

#### W1.5 — M10: Latency definition (instrumentation deferred to W2)

- **Definition** (locked via D9 = both):
  - `signal_first_seen_at` = `MIN(meeting_end_time, first_transcript_chunk_at, calendar_event_created_at)` — earliest provenance signal.
  - `pinecone_queryable_at` = `promoted_at` from `conference_ledger` (record now in `caio-engagements` namespace).
  - `pm_dm_landed_at` = Slack `ts` from WF-11b Node 18b PM-Review DM.
  - **Latency₁** = `pinecone_queryable_at - signal_first_seen_at` (agent-consumption latency).
  - **Latency₂** = `pm_dm_landed_at - signal_first_seen_at` (human-awareness latency).
- **Spec lives in**: appendix of `docs/SingleBrain_Implementation_Plan.md` (patched in named follow-up).
- **Instrumentation**: deferred to W2.6.

#### W1.6 — D4: Surface differentiation briefs (4 × 1-page)

- **New files**:
  - `docs/Surface_CEO_v0.md` — Chris/Josh; same-day signal awareness, weekly portfolio risk; reads `raw-events` (future) + `state_transitions` (M1, deferred) + latency MV (W2.6).
  - `docs/Surface_Manager_v0.md` — Patricia; PM Review velocity, decision queue, carve-out distribution; reads `conference_ledger` + `lens_decisions` (M9-deferred) + `root_cause_registry` (W2.4).
  - `docs/Surface_IC_v0.md` — channel operators; per-client query, "what did they say last call"; reads `raw-events` + Fathom chunks.
  - `docs/Surface_Agent_v0.md` — LLM caller / future MCP; read-only structured query, lens-tagged but not -coupled; reads `raw-events` + `state_transitions` + `v_engagement_with_lens` (deferred).
- Each brief: role, expected query patterns, latency tolerance, sensitivity envelope, substrate dependencies. ~30 min each.
- **Critical Wave-2 implication**: M5's `provenance` column ships JSON-typed (not VARCHAR-enum) so the agent surface can read lens-tagged-but-not-coupled responses without re-migration.

### Wave 2 — week of 2026-05-18 (substrate primitives)

Triggered ONLY after: (a) Layer-2 v1 apply lands clean Thu 2026-05-14; (b) 24h soak passes Fri 2026-05-15; (c) no rollback fired. Pre-flight gate (W1.2) runs before each ALTER.

#### W2.1 — M2: `action_type` enum on `conference_ledger`

- **DDL**: `ALTER TABLE single_brain_audit.conference_ledger ADD COLUMN action_type STRING` (NULL default; enum enforced in jsCode, not DB constraint — matches existing pattern).
- **Enum values**: `ACT` / `SKIP_EXTERNAL_ORG` / `SKIP_NO_RECORDING` / `SKIP_LEGAL_CARVE_OUT` / `ESCALATE_PM_REVIEW` / `ROUTE_HOLDING_UNMATCHED` / `NO_OP_NODE14_BUG` / `DEFERRED`.
- **WF-11 jsCode patch**: Nodes 8b, 13, 14, 18b each set `action_type` before BQ insert. Node 14 bug becomes audit-visible (`NO_OP_NODE14_BUG` rows).
- **Pre-flight gate**: full W1.2 receipt JSON committed before ALTER applies.
- **Verification**: synthetic fire of each of 8 enum values; assert each lands in BQ; no schema-validation regressions in WF-11 / WF-11b.
- **Reuse**: ALTER pattern from Layer-2 v1's 7 ALTERs in `reports/here-s-a-thread-that-streamed-wreath.md`.

#### W2.2 — M5: `provenance` (JSON) + `confidence` (FLOAT64) on `conference_ledger`

- **DDL**: `ALTER TABLE ... ADD COLUMN provenance JSON, ADD COLUMN confidence FLOAT64` (both NULL default).
- **`provenance` shape** (per D4 agent-surface constraint): `{source_workflow, source_node, source_exec_id, ingest_validation_flags: [...], confidence_method, confidence_inputs}`.
- **No jsCode changes in Wave 2** — columns populated by future workflows (WF-14, M7); backward-compat via NULL.
- **Verification**: column exists post-ALTER; `bq show` snapshot before/after; one synthetic INSERT with populated `provenance` JSON validates the schema.
- **Reuse**: `archive_enforcement` precedent from Layer-2 v1.

#### W2.3 — M8 DDL execution: `root_cause_registry` table + Krez backfill

- **DDL**: CREATE TABLE per W1.4 spec.
- **Backfill**: 5 Krez rows from Deviation #7.
- **Hook (deferred to W3+)**: auto-population from Error Receiver workflow; lives in Wave-3-equivalent follow-up.

#### W2.4 — M10 instrumentation: latency columns + materialized view

- **DDL**: `ALTER TABLE ... ADD COLUMN signal_first_seen_at TIMESTAMP, ADD COLUMN pinecone_queryable_at TIMESTAMP, ADD COLUMN pm_dm_landed_at TIMESTAMP`.
- **WF-11 / WF-11b jsCode patches**: emit each timestamp at the appropriate node (signal-first-seen at Node 8 ingest, pinecone-queryable at WF-11b promotion, pm-dm-landed at Node 18b PM-Review DM emission).
- **New BQ view**: `latency_observations` — selects `conference_id`, `latency1_seconds = TIMESTAMP_DIFF(pinecone_queryable_at, signal_first_seen_at, SECOND)`, `latency2_seconds = TIMESTAMP_DIFF(pm_dm_landed_at, signal_first_seen_at, SECOND)`.
- **Weekly EOW emission**: P95 of both latencies surfaced in Friday EOW (no SLA-block, just visibility).
- **Verification**: view returns rows for at least 5 promoted records by W2 end-of-week.

### Y-deferred items (in `docs/SingleBrain_DecisionActionTracker.md`)

These do NOT execute in this plan. They are tracked with explicit unblock-triggers so the architectural intent is preserved and re-evaluable.

- **M1** state_transitions table — unblock: organic Krez-class fire after Wave 2 settles
- **M4** raw-events Pinecone namespace — unblock: second-vertical commitment
- **M6** change-log MV + Slack callback — unblock: Slack `audit` scope + WF-14 prep
- **M7** contradiction-detection job — unblock: ≥4 weeks of M8 data
- **M13** emergent-pattern SOP as Tier-3 ritual — unblock: ~30 days of M8 data
- **M14** runtime drift gate extension — unblock: Phase 2 launch decision
- **Y-Wave-3-lens-migration** (sb_category / routing_decision / pm_promote_decision off `conference_ledger`) — unblock: second-vertical commitment OR D5 re-grilled
- **Y-Wave-4-surfaces-implementation** — unblock: surface brief approved + first prototype scoped

### Critical files (created, modified, or referenced)

**Created in named follow-up plans**:
- `docs/SingleBrain_Substrate_Charter_v0.md` *(W1.1)*
- `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` *(W1.2)*
- `.claude/skills/sb-preflight-receipts/SKILL.md` *(W1.2)*
- `active/verification/fixtures/krez-phase-1-seed.json` *(W1.2)*
- `docs/SingleBrain_DecisionActionTracker.md` *(W1.3)*
- `docs/Surface_CEO_v0.md`, `Surface_Manager_v0.md`, `Surface_IC_v0.md`, `Surface_Agent_v0.md` *(W1.6)*

**Modified in named follow-up plans**:
- `PLAN.md` — new §"The Matrix" *(W1.1)*
- `docs/SingleBrain_Implementation_Plan.md` — appendix with cell-tags + latency definition appendix *(W1.1, W1.5)*
- `CLAUDE.md` — 6-line Charter preamble *(W1.1)*

**Schema changes in Wave 2** (each gated on W1.2 receipt JSON):
- `single_brain_audit.conference_ledger` — ADD COLUMN action_type STRING, provenance JSON, confidence FLOAT64, signal_first_seen_at TIMESTAMP, pinecone_queryable_at TIMESTAMP, pm_dm_landed_at TIMESTAMP
- `single_brain_audit.root_cause_registry` — CREATE TABLE
- `single_brain_audit.latency_observations` — CREATE VIEW

**Reused functions/utilities**:
- Audit-JSON pattern from `active/verification/v6-cross-tree-acl-probe-build-audit-2026-05-06.json` and `active/verification/f7-registry-mergerefresh-build-audit-2026-05-06.json`.
- ALTER pattern from `reports/here-s-a-thread-that-streamed-wreath.md` (Layer-2 v1's 7 ALTERs).
- Schema-doc pattern from `docs/SingleBrain_BigQuery_Schema_Step17.md`.
- Register pattern from `docs/SingleBrain_SOP_Deviations.md` (column shape; not the same file).
- WF-11b Node 18b Slack `ts` field already exposes the timestamp needed for `pm_dm_landed_at` (no new node).

### Verification (end-to-end)

- **Wave 1 done when**:
  - Charter v0, PreFlight Gate spec, Decision-Action Tracker, 4 Surface briefs all committed.
  - Pre-flight skill emits real receipt JSON for at least one workflow (V-6 brief send is the natural first exercise).
  - PLAN.md and Implementation Plan grep cleanly for `Substrate` and `Lens` keywords.
  - At least 10 rows in `SingleBrain_DecisionActionTracker.md`.
- **Wave 2 done when**:
  - All 6 columns present on `conference_ledger` post-ALTER; `bq show` snapshots committed before/after.
  - `root_cause_registry` table exists with 5 Krez backfill rows.
  - `latency_observations` view returns ≥5 rows.
  - WF-11 / WF-11b synthetic fires populate `action_type` correctly for at least 4 of 8 enum values.
  - First Friday EOW post-Wave-2 includes P95 latency₁ and P95 latency₂.
  - Zero regressions in V-6, F-7, WF-11, WF-11b, Layer-2 v1 archive flow.

### Risk register

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Pre-flight skill becomes a checkbox ritual rather than a real receipt-producer | Medium | First exercise on V-6 fire produces a real JSON artifact; if it does not, treat the skill as failed and rebuild |
| Matrix adoption stays narrative-only — never gets used in routine planning | Medium | Charter v0 cites every existing artifact with cell tags; PLAN.md §"The Matrix" is mandatory header for future plan files |
| Wave-2 ALTERs surface latent Layer-2 v1 bugs missed by 24h soak | Low-medium | Pre-flight gate runs before each ALTER; rollback path = DROP COLUMN inside Layer-2 v1's existing rollback window |
| Surface briefs drift from substrate decisions — Wave 2 columns shape doesn't match what surfaces will actually need | Medium | Brief authoring happens BEFORE Wave 2 ALTERs; provenance ships JSON-typed per D4 agent-surface constraint |
| Decision-Action Tracker becomes write-only — no one reviews the unblock-triggers | Medium | Bi-weekly Mon review explicit in tracker preamble; review cadence committed |
| Latency P95 observed as anomalously high or low without context — false signal | Medium-low | EOW emission for first 4 weeks marked "observation, not target" in EOW template |
| Krez seed fixture insufficient for non-Krez-class migrations | Low | Optional fixture-library design (D7) means any migration can supply alternative; gate requires fixture-at-all, not Krez-specifically |
| Plan-mode write of Charter v0 / Tracker / briefs blocks on user availability for review | Low-medium | Each artifact is independently committable; partial Wave-1 ship is acceptable if items lag |

### Sequencing diagram (next 14 days)

```
Day 0  Fri 2026-05-08  TODAY  →  ExitPlanMode → Wave 1 named follow-up plans queued
Day 1-3  Sat-Mon  →  W1.1 Charter v0 + W1.3 Tracker + W1.5 latency def + W1.6 briefs
                  →  Mon huddle (Drive Blueprint Stage 1)            [DO NOT DISTURB]
Day 2-4  Sun-Tue  →  W1.2 PreFlight Gate skill + first exercise on V-6
                  →  W1.4 root_cause_registry spec
Day 4-5  Tue-Wed  →  Stage 2 pre-ratification gate runs              [DO NOT DISTURB]
Day 5    Wed 2026-05-13  →  Stage 2 ratification                     [DO NOT DISTURB]
Day 6    Thu 2026-05-14  →  Layer-2 v1 apply (7 ALTERs)              [DO NOT DISTURB]
Day 7    Fri 2026-05-15  →  24h soak verdict
                              ├ PASS → Wave 2 unlocks Mon 2026-05-18
                              └ FAIL → Wave 2 deferred; W1.2 receipts feed post-mortem
Day 10-14  Mon-Fri 2026-05-18→22  →  W2.1 action_type + W2.2 provenance/confidence
                                  →  W2.3 root_cause_registry DDL + Krez backfill
                                  →  W2.4 latency columns + MV + first EOW emission
```

### Open questions

None — all 9 D-questions resolved via /grill-me. Items previously listed as open are now either in scope (W1/W2) or in `SingleBrain_DecisionActionTracker.md` with explicit unblock-trigger.

---

*This plan supersedes the Phase-1/2 sections above as the recommended approach. The earlier sections are preserved as the audit trail for /grill-me alignment.*

---

## Phase 4-bis: Doc-anchored grill deltas (2026-05-08, post `/grill-with-docs`)

After locking Phase 4, the user requested a deeper grill anchored in direct Sentra-doc passages (not synthesis). Seven additional decisions were resolved. Each cites the verbatim Sentra passage that motivated the change.

| # | Sentra anchor | Decision | Locked answer |
|---|---------------|----------|---------------|
| **G1** | W1 line 17 — *"State changes have to be first-class… the most useful question is often not 'what is this' but 'what changed and why'"* | M1 placement | **Promote M1 (`state_transitions`) into Wave 2** |
| **G2** | W1 line 14 — *"To sales, that email is renewal risk… To a CEO, it is strategic account risk… The data did not change. The lens did. The same artifact has to be readable through different ontologies depending on the role"* | Lens lift on role-grounds (D2 was vertical-grounds) | **Promote `lens_decisions` sibling into Wave 2** |
| **G3** | W2 line 31 — *"If a Company Brain cannot do nothing on purpose, it cannot be trusted to do anything on purpose"* | M2 enum conflation of bug vs deliberate inaction | **Split enum**: `NO_OP_DELIBERATE` + `BUG_SILENT_FAILURE` |
| **G4** | W2 line 48 — *"A successful action becomes precedent. A failed one becomes risk memory. A human correction becomes a signal"* | Loop-closure scope | **Rename `root_cause_registry` → `exception_registry`** + event_type enum (`FAILURE_FIRE` / `HUMAN_CORRECTION` / `WORKFLOW_CHANGE`); Charter notes `conference_ledger` IS the precedent ledger |
| **G5** | W1 line 21 — *"Without those answers, memory becomes another black box"* (7 trust questions) | Trust gaps | **Charter v0 includes 7-question coverage matrix** (1 answered + 4 partial + 3 gap, each with tracker entry) |
| **G6** | W2 line 45 — *"The system has to remember the difference between 'this is routine' and 'this only looks routine'"* | Guardrails-as-substrate | **Charter v0 §"Guardrail substrate"** frames `active/verification/preflight-receipts-*.json` as the queryable guardrail layer; constrains future receipt schema |
| **G7** | W2 line 46 — *"It starts because a condition changed… when this happens, here is who should care"* | Trigger memory | **Charter v0 §"Trigger-substrate federation"** names where each trigger kind lives (n8n / Operator Runbook / code); unified `triggers_registry` deferred to tracker (unblock = Phase 2 / WF-14 starts) |

### Wave 2 — REVISED scope (post-grill)

Wave 2 grows from ~3d to ~6d. Still ships in one calendar week (Mon-Fri 2026-05-18→22). Pre-flight gate (W1.2) runs before each schema change.

#### W2.1 — M2: `action_type` enum (REVISED per G3)

- **DDL**: `ALTER TABLE single_brain_audit.conference_ledger ADD COLUMN action_type STRING`.
- **Enum values (G3-revised)**: `ACT` / `SKIP_EXTERNAL_ORG` / `SKIP_NO_RECORDING` / `SKIP_LEGAL_CARVE_OUT` / `ESCALATE_PM_REVIEW` / `ROUTE_HOLDING_UNMATCHED` / `NO_OP_DELIBERATE` / `BUG_SILENT_FAILURE` / `DEFERRED`.
- **WF-11 jsCode patch**: Nodes 8b, 13, 14, 18b each emit `action_type`. Node 14 latent bug now surfaces as `BUG_SILENT_FAILURE` rows (visible, not silent).
- **Reason field**: `NO_OP_DELIBERATE` rows include rationale in `provenance` JSON (G3).

#### W2.2 — M5: `provenance` (JSON) + `confidence` (FLOAT64) — UNCHANGED

#### W2.3 — M1 (NEW per G1): `state_transitions` table

- **DDL**: `CREATE TABLE single_brain_audit.state_transitions (transition_id STRING NOT NULL, entity_type STRING, entity_id STRING, from_state STRING, to_state STRING, transitioned_at TIMESTAMP, transitioned_by_workflow STRING, transition_evidence_json JSON, parent_transition_id STRING)`.
- **Backfill seed corpus**:
  - 5 Krez Phase 1 transitions (per Deviation #7): `no-record → manual-ingested → BQ-audit-failed → recovered-via-Fix-A → recovered-via-Fix-E → caio-engagements-promoted`.
  - Layer-2 v1 archive transitions (post-apply): `client_folder_registry rows that gain archive_enforcement timestamp → state-transition row written`.
- **Cost**: ~9h (CREATE + backfill INSERT + Charter doc).
- **Verification**: row count ≥10 post-backfill; `state_transitions` queryable for "what changed and why" per W1 line 17.
- **Reuse**: schema-doc pattern from `docs/SingleBrain_BigQuery_Schema_Step17.md`.

#### W2.4 — `lens_decisions` sibling table (NEW per G2)

- **DDL**: `CREATE TABLE single_brain_audit.lens_decisions (lens_decision_id STRING NOT NULL, entity_type STRING, entity_id STRING, lens_name STRING, lens_value STRING, decided_at TIMESTAMP, decided_by STRING, evidence_json JSON)`.
- **WF-11 + WF-11b dual-write**: every PM-Review decision lands in BOTH `conference_ledger` (existing columns: `sb_category`, `routing_decision`, `pm_promote_decision` — backward compat) AND `lens_decisions` (forward path). No deprecation in this wave.
- **New view**: `v_engagement_with_lens` joins `conference_ledger` + `lens_decisions` on `conference_id`. Future readers consume the view; existing readers continue using direct columns.
- **Cost**: ~2 days (CREATE + dual-write jsCode patches + view + verification).
- **Verification**: dual-write writes both targets within 5s of each other for ≥5 PM-Review decisions; `v_engagement_with_lens` returns identical row counts and consistent values.

#### W2.5 — M8 → `exception_registry` (RENAMED per G4)

- **DDL**: `CREATE TABLE single_brain_audit.exception_registry (exception_id STRING NOT NULL, surfaced_at TIMESTAMP, workflow STRING, fire_iteration INTEGER, event_type STRING, category STRING, narrative STRING, linked_deviation STRING, resolved_at TIMESTAMP, recovery_workflow_id STRING)`.
- **`event_type` enum (G4)**: `FAILURE_FIRE` / `HUMAN_CORRECTION` / `WORKFLOW_CHANGE`.
- **`category` enum (unchanged)**: `env_var` / `credential` / `timeout` / `schema_gap` / `contract_mismatch` / `other`.
- **Backfill**: 5 Krez root causes (event_type=`FAILURE_FIRE`) per Deviation #7.
- **Charter note**: `conference_ledger` IS the precedent ledger for successful actions; `exception_registry` captures deviations only.

#### W2.6 — M10 instrumentation: latency columns + MV (UNCHANGED from D9 lock)

`signal_first_seen_at`, `pinecone_queryable_at`, `pm_dm_landed_at` columns + `latency_observations` MV + weekly EOW emission.

### Wave 1 — REVISED scope (post-grill)

Wave 1 effort grows by ~1h (Charter v0 grows by 3 sections per G5/G6/G7). Still ~2 person-days total.

#### W1.1 — Charter v0 — REVISED with three new sections

`docs/SingleBrain_Substrate_Charter_v0.md` now includes:
- **§"The Matrix"** — 3×2 placement audit (unchanged from original Wave 1).
- **§"7-question trust coverage matrix"** (NEW per G5) — ports Phase-1 Agent A audit Section D verbatim. Each gap (freshness / contradictions / action-taken-from) has a tracker entry.
- **§"Guardrail substrate"** (NEW per G6) — names `active/verification/preflight-receipts-*.json` as queryable guardrail layer; constrains receipt schema (input fingerprint, gate version, PASS/FAIL per receipt).
- **§"Trigger-substrate federation"** (NEW per G7) — names where each trigger kind lives (n8n / Operator Runbook / code); unified `triggers_registry` is a tracker entry with Phase-2-onset unblock.
- **§"Precedent ledger framing"** (NEW per G4) — frames `conference_ledger` as the precedent ledger; `exception_registry` captures deviations.

#### W1.2 through W1.6 — UNCHANGED

### Sequencing diagram — REVISED

```
Day 0  Fri 2026-05-08  TODAY  →  ExitPlanMode → Wave 1 named follow-up plans queued
Day 1-3  Sat-Mon  →  W1.1 Charter v0 (5 sections per grill) + W1.3 Tracker + W1.5 latency def + W1.6 surface briefs
                  →  Mon huddle (Drive Blueprint Stage 1)            [DO NOT DISTURB]
Day 2-4  Sun-Tue  →  W1.2 PreFlight Gate skill + first exercise on V-6
Day 4-5  Tue-Wed  →  Stage 2 pre-ratification gate runs              [DO NOT DISTURB]
Day 5    Wed 2026-05-13  →  Stage 2 ratification                     [DO NOT DISTURB]
Day 6    Thu 2026-05-14  →  Layer-2 v1 apply (7 ALTERs)              [DO NOT DISTURB]
Day 7    Fri 2026-05-15  →  24h soak verdict
                              ├ PASS → Wave 2 unlocks Mon 2026-05-18
                              └ FAIL → Wave 2 deferred; W1.2 receipts feed post-mortem
Day 10-14  Mon-Fri 2026-05-18→22  →  Wave 2 (REVISED, ~6 days):
                                    Mon  W2.1 action_type ALTER + jsCode (G3 split enum)
                                    Tue  W2.2 provenance/confidence ALTER
                                    Wed  W2.3 state_transitions CREATE + Krez backfill (NEW per G1)
                                    Thu  W2.4 lens_decisions CREATE + dual-write + view (NEW per G2)
                                    Fri  W2.5 exception_registry CREATE + Krez backfill (renamed per G4)
                                          + W2.6 latency columns + MV + first EOW emission
```

### Risk register — additional entries (post-grill)

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Wave 2 ~6d burn collides with V-6 brief send fallout or Stage 2 ratification slip | Medium | Wave 2 hard-gated on 24h soak PASS (D6); if ratification slips, Wave 2 slips too |
| `state_transitions` (M1) ships without enough seed corpus to validate query patterns | Low-medium | Backfill includes 5 Krez transitions + Layer-2 v1 archive transitions; ≥10 rows minimum before declaring W2.3 done |
| `lens_decisions` dual-write drifts from `conference_ledger` over time | Medium | Daily integrity check via `v_engagement_with_lens` row count + value diff; alert on divergence |
| Renaming `root_cause_registry` → `exception_registry` confuses readers of older drafts | Low | Charter v0 §"Precedent ledger framing" explains the rename; tracker entries cite both names |
| G3 enum split surfaces hidden Node 14 BUG_SILENT_FAILURE rows that operators don't have a fix for | Low-medium | Visibility is the goal; rows are auditable but no SLA on fix; Fix-Node-14 work is its own follow-up plan |
| Charter §"Trigger-substrate federation" treated as documentation-only when it actually constrains Phase 2 design | Medium | Charter explicitly says "trigger memory becomes load-bearing in Phase 2 / WF-14" |

### What did NOT change from original Phase 4

- D-question answers (D1-D9) all hold as locked.
- Wave 1 scope items (W1.1-W1.6) all hold; only W1.1 Charter v0 grew by 3 sections.
- M4 (raw-events Pinecone namespace) remains deferred to tracker — G2 promoted only the BQ-side lens_decisions sibling, not the Pinecone-namespace lift, which still depends on second-vertical commitment.
- M6 / M7 / M13 / M14 remain deferred to tracker.
- Surface implementation remains deferred to tracker (only briefs ship in Wave 1).
- 24h-soak gate (D6) unchanged.

---

*Phase 4-bis supersedes Phase 4 as the executable plan. Phase 4 is preserved as the pre-grill baseline for the audit trail.*

---

## Phase 5: Cross-Plan Alignment Audit (2026-05-08, post `/grill-with-docs`)

User extended scope: align three plans (meerkat + Layer-2 v1 in `reports/here-s-a-thread-that-streamed-wreath.md` + World Model Boundary Register at `reports/single-brain-world-model-boundary-register.md`) against Sentra Parts 3-5 before execution. Three new Explore agents dispatched:

- **Agent X (Cross-Plan Alignment)** — sequencing conflicts, schema collisions, naming consistency, in-flight risk
- **Agent Y (Codebase Reality)** — verify each plan's claims against live BQ schema, n8n workflow JSON, Pinecone state, Drive folders, Slack
- **Agent Z (Sentra Parts 3-5 Coverage)** — coverage matrix per Sentra claim across all three plans

### Phase 5 synthesis — convergent findings

#### TL;DR per plan pair

- **meerkat ↔ Layer-2 v1**: **PARTIAL PASS, HIGH-RISK** on `conference_ledger` DDL ordering. Layer-2 v1 adds 5 columns at apply T+0 (Thu 2026-05-14). Meerkat Wave 2 adds 6 more columns 4 days later. No column-name collisions, but the table is altered twice in 4 days. Pre-flight gate (M3) does NOT currently verify Layer-2 v1 soak PASS as a receipt before W2.1 fires.
- **meerkat ↔ Register**: **PASS**. Meerkat's Wave 1 (matrix, surface briefs, charter, gate) aligns with all 10 register rows. M4 ontology lift explicitly deferred matches Register Row 7 taxonomy trap.
- **Layer-2 v1 ↔ Register**: **PASS**. Layer-2 v1 closes Register Row 2 + Row 5 gaps (match_method / match_confidence surfaced). F-1 archive_enforcement bundling adds a new substrate row (Row 11) not in the original 10-row register.

#### Cross-plan tensions surfaced for /grill-me round 3

| # | Tension | Source agents | Stakes | Recommended resolution direction |
|---|---------|---------------|--------|----------------------------------|
| **T1** | `conference_ledger` altered twice in 4 days (Layer-2 v1 at T+0 = Thu 2026-05-14, meerkat W2 starting Mon 2026-05-18). DDL stability risk; jsCode in WF-11 / WF-11b sees a moving target. | Agent X §A, §C | HIGH | Either lengthen soak (Wave 2 starts Wed 2026-05-20 not Mon, ≥5 days post-apply) OR consolidate ALTERs (group all 11 columns into a single Wave-2 ALTER batch riding on Layer-2 v1's apply window — riskier) OR keep ordering with explicit Wave-2-preamble dependency check |
| **T2** | Pre-flight gate (M3 / W1.2) currently lists 7 receipts. None of them verify Layer-2 v1 soak PASS. Meerkat W2.1 ALTER could fire against an unstable conference_ledger if soak failed. | Agent Y §I.1 | HIGH | Add receipt #0: "Layer-2 v1 24h soak PASS verified (apply exec returns clean + no rollback fired + canary fixture PASS)" before W2.1 |
| **T3** | M1 scope change (G1 promotion) not reflected in Wave 2 sequencing diagram preamble + Krez fixture seed JSON schema undocumented + D6 (24h soak gate) not cross-linked in Wave 2 opening | Agent Y §I.2, §I.4, §I.5 | LOW | Plan-doc fix only; no decision needed. Will apply in Phase 8 final consolidation. |
| **T4** | Combined Sentra Parts 3-5 coverage = ~48% (55% W3 / 50% W2 / 40% W1). Largest remaining gap is **behavioral drift detection at runtime** (Sentra Top Gap #1 — would the company "still forget"? YES per Agent Z). Currently tracked as Follow-on 2 (deferred Phase 3). | Agent Z §D.1 | HIGH | Decide: elevate Follow-on 2 from "Phase 3 deferred" to "Wave 3+ tracker entry with explicit unblock-trigger" OR leave deferred OR promote to Wave 2 alongside M1 / lens_decisions |
| **T5** | PM Review gate remains load-bearing (human-in-loop). Agent Z flags this as W3 contradiction ("tool or cockpit, not another person") but the plan doesn't articulate whether keeping PM in the loop is a **deliberate design choice** or a **gap to close**. Strategic clarity needed. | Agent Z §E.1 | MEDIUM (strategic) | Decide: explicit Charter §"Interface philosophy" statement that human-in-loop at PM Review is a deliberate design choice (NOT a gap), OR keep it as a deferred gap with unblock-trigger "agent surface trustworthy enough to delegate" |
| **T6** | WF-11 fires on 30-min schedule (polling). Sentra W3 implies event-driven memory capture; W2 says "important work starts because a condition changed." G7 Charter §"Trigger-substrate federation" names this gap but doesn't commit to event-driven future. | Agent Z §E.2 | MEDIUM (strategic) | Decide: Charter §"Trigger philosophy" commits to Phase-2 event-driven wake-up (e.g., Fathom webhook, GHL pipeline-stage webhook), OR keep observation-only deferred, OR explicitly accept 30-min polling as a permanent architectural choice with rationale |
| **T7** | Register doesn't yet have a row for F-1 `archive_enforcement` (added post-2026-04-28 register snapshot via Layer-2 v1 / SOP_Archive_Setting). Should we add Row 11 to the register post-apply? | Agent X §D | LOW | Plan-doc fix: register update is a post-Layer-2-apply follow-up; will add to tracker as a Wave-1.5 chore (between Wave 1 and Wave 2) |

#### Plan-doc fixes (T3 + T7 — no grilling needed)

The following will apply in the Phase 8 final consolidation regardless of /grill-me outcomes on T1/T2/T4/T5/T6:

1. **Wave 2 preamble**: add explicit "D6-locked: Wave 2.1 fires only after Layer-2 v1 24h soak PASS verified" + cite G1 promotion of M1 + cite G2 promotion of lens_decisions as the two post-grill scope changes
2. **W1.2 fixture spec**: inline 7-field Krez seed JSON schema (meeting_cluster_id, conferenceId, organizerEmail, title, meetingDate, participant_emails, conference_id — per Handoff 2026-05-07 line 50)
3. **W1.2 skill frontmatter**: cite `.claude/skills/sb-clarity/SKILL.md` (or sb-closeout / sb-eow) as the frontmatter template
4. **Wave-1.5 chore (new)**: post-Layer-2-apply, add Row 11 to Boundary Register documenting F-1 archive_enforcement coverage (substrate-side fact + lens-side enforcement policy)

#### Operator-bandwidth realism check (Agent X §G)

Combined load over the 14-day window:
- Week 1 (Mon 2026-05-11 → Fri 2026-05-15): Ramona huddle + V-6 brief send + Stage 2 pre-ratification gate + Stage 2 ratification + Layer-2 v1 apply + 24h soak + ALL of Wave 1 (charter, 4 surface briefs, tracker, pre-flight gate skill+exercise)
- Week 2 (Mon 2026-05-18 → Fri 2026-05-22): Wave 2 = 4 ALTERs + 3 CREATE TABLEs + 2 views + WF-11/WF-11b dual-write + Krez backfill (~6 person-days)

Total Wave 1 + Wave 2 effort = ~8 person-days over 10 working days. **Realistic only if no fires** (Krez Phase 2 / WF-14 prep / unscheduled operator interrupts). Agent X recommends mitigation: Wave 2 can slip to week of 2026-05-25 if Wave 1 receipts surface latent issues.

---

## Phase 6: /grill-me round 3 — cross-plan tensions (in progress)

T1, T2, T4 = highest-stakes grills. T5, T6 = strategic-clarity grills. T3 + T7 are plan-doc fixes that don't need user input.

### Phase 6 — grill round 3 results (2026-05-08)

| # | Decision | Locked answer |
|---|----------|---------------|
| **T1** | DDL ordering across two waves | Lengthen soak to **≥5 days**; Wave 2 starts **Wed 2026-05-20** (not Mon 2026-05-18) |
| **T2** | Pre-flight gate Layer-2 receipt strictness | **Tighter** — receipt #0 checks: apply clean + 5d production reads + zero NULL violations in new NOT NULL fields + canary fixture PASS |
| **T4** | Behavioral drift detection (Sentra Top Gap #1) | **M9 tracker** with explicit unblock-trigger: "Wave 2 lands + 30 days of production data + state_transitions has ≥50 organic rows" |
| **T5** | PM Review philosophy | **Charter explicitly names PM-in-loop as deliberate W3-aligned design** (cites W3 line 84 "Company Brain should feel like a tool/cockpit, NOT another person; humans still own the decision") |
| **T6** | Polling vs event-driven | **Data-driven unblock via M10 latency** — Charter §"Trigger philosophy" + tracker entry with unblock-trigger "M10 P95 latency₁ ≥ 25 min for 2 consecutive weeks OR operator-reported lag pain" |
| **T3** | Plan-doc clarity fixes | Applied below (no grill) — Wave 2 preamble cites G1+G2 promotions; Krez fixture 7-field JSON schema inlined; skill frontmatter template named |
| **T7** | Boundary Register Row 11 (archive_enforcement) | Applied below (no grill) — added as Wave-1.5 chore between Wave 1 and Wave 2 |

---

## Phase 7: Consolidated final plan (Phase-6 deltas applied)

### What changes from Phase 4-bis

This Phase-7 plan is **additive over Phase 4-bis** — same scope as the post-grill plan, plus six cross-plan resolutions. Phase 4-bis is preserved as the pre-cross-plan baseline.

#### Delta 1 — Wave 2 calendar shift (T1)

**Was**: Wave 2 starts Mon 2026-05-18 (24h post-soak per D6).
**Now**: Wave 2 starts **Wed 2026-05-20** (≥5 business days post-Layer-2-v1-apply Thu 2026-05-14).
**Why**: gives `conference_ledger` five business days of soak after Layer-2 v1's 5 new columns before meerkat Wave 2 adds another 6 + 3 new tables. No name collisions, but DDL stability under production load is verified before the second wave.
**Wave 2 calendar**: Wed-Tue 2026-05-20 → 2026-05-26 (still ~6 person-days; spans a calendar week + Memorial-Day-equivalent buffer; not US-Memorial-Day-dependent — verify ops calendar).

#### Delta 2 — Pre-flight gate receipt #0 (T2)

**Was**: W1.2 pre-flight gate had 7 receipts (env vars, credentials, BQ tables.get, BQ insertAll, Pinecone cycle, Slack callback, downstream consumer dry-run).
**Now**: **Receipt #0 added** before the existing 7: "Layer-2 v1 24h soak PASS verified" with the four-part check:
   - (a) Layer-2 v1 apply exec returns clean (no error in exec_id history)
   - (b) No rollback fired during 5-day soak window
   - (c) ≥5 days of production WF-11 fires populated `match_method` + `match_confidence` columns (query: `SELECT COUNT(*) FROM conference_ledger WHERE match_method IS NOT NULL AND created_at > DATE_SUB(CURRENT_DATE(), INTERVAL 5 DAY)` ≥ daily ingest baseline × 5)
   - (d) Zero NULL-constraint violations in new NOT NULL fields (query: `SELECT COUNT(*) FROM conference_ledger WHERE created_at > Layer2v1_apply_at AND (match_method IS NULL OR match_confidence IS NULL)` = 0)
   - (e) Canary fixture (archive + alias) PASS — re-fire Stage 2 pre-ratification gate fixtures post-soak; expect identical outputs.
**Where**: extends the 7-receipt spec in `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` (created in W1.2).

#### Delta 3 — Behavioral drift detection → M9 tracker (T4)

**New tracker entry** added to W1.3:
- **`drift-detection-runtime`** — Behavioral drift detection (Follow-on 2 from Boundary Register). Tracks: PM-Review approval-rate distribution, embedding-score distribution, routing-decision ratios (matched_direct vs unmatched), latency P95 week-over-week drift, state-change pattern frequencies.
- **Unblock-trigger**: "Wave 2 lands + 30 days of production data + state_transitions has ≥50 organic rows."
- **Severity**: Sentra Top Gap #1 (Agent Z) — "would the company still forget? YES." Highest-leverage deferred item.
- **Owner**: TBD at unblock time.

#### Delta 4 — Charter v0 §"Interface philosophy" (T5)

**Charter v0 gains a new section** between §"The Matrix" and §"7-question trust coverage":
- §"Interface philosophy"
- Quotes W3 line 84 verbatim: *"I do not think Company Brain should feel like another person inside the company. If it behaves too much like a copilot or an employee, it can quietly take agency away from the humans who still own the decision. It should feel more like a tool, a cockpit, or a memory instrument."*
- States: **PM-Review gate is a deliberate W3-aligned preservation of Patricia's agency** over routing decisions. Single Brain is a memory instrument, not a delegate.
- Names future-change condition: "agent surface independently trustworthy + human delegate gives explicit blanket consent for that surface to act without review."
- Closes Agent Z's framing ambiguity.

#### Delta 5 — Charter v0 §"Trigger philosophy" (T6)

**Charter v0 gains a new section** appended after §"Trigger-substrate federation" (G7):
- §"Trigger philosophy"
- States: 30-min polling is current architecture. M10 latency instrumentation (W2.4 — `pinecone_queryable_at - signal_first_seen_at`) measures whether this is acceptable as a value-prop expression.
- **Tracker entry**: `event-driven-wake-up` — Fathom webhook + GHL pipeline-stage webhook integration. Unblock-trigger: "M10 P95 latency₁ ≥ 25 min for 2 consecutive weeks OR operator-reported lag pain on specific signal class."
- Aligns with W3 if data supports current cadence; commits to fix if not.

#### Delta 6 — Wave 2 sequencing diagram preamble (T3)

Wave 2 preamble (lines 336-340 in Phase 4-bis) gets these additions:
- "**Trigger gate**: Wave 2.1 fires only after pre-flight receipt #0 (Layer-2 v1 soak PASS) returns clean — see Delta 2."
- "**Post-grill scope changes**: G1 promoted M1 (`state_transitions`) into Wave 2.3. G2 promoted `lens_decisions` sibling into Wave 2.4. T1 shifted Wave 2 calendar start from Mon to Wed 2026-05-20."
- "**Decisions locked**: D1 (Hybrid+), D6 (≥5d soak per T1), D9 (both latency metrics), G1 (M1 in W2), G2 (lens_decisions in W2), G3 (enum split), G4 (exception_registry rename + event_type), T2 (receipt #0)."

#### Delta 7 — W1.2 Krez fixture 7-field JSON schema (T3)

**Inline in W1.2 plan**: the Krez seed fixture at `active/verification/fixtures/krez-phase-1-seed.json` has this shape:

```json
{
  "fixture_name": "krez-phase-1-metadata-contract",
  "fixture_version": "1.0",
  "fixture_date": "2026-05-08",
  "regression_class": "contract_mismatch",
  "source_handoff": "docs/SingleBrain_Handoff_2026_05_07.md line 50",
  "expected_metadata": {
    "meeting_cluster_id": "STRING (canonical)",
    "conferenceId": "STRING (camelCase — WF-11b-Promote reads this)",
    "organizerEmail": "STRING",
    "title": "STRING",
    "meetingDate": "ISO-8601 (camelCase)",
    "participant_emails": "STRING[] (snake_case — list)",
    "conference_id": "STRING (snake_case — alternate to conferenceId; WF-11b should fall back to this if conferenceId NULL)"
  },
  "regression_cases": [
    {
      "case_name": "all_snake_case",
      "input": "snake_case only (Krez fire #5 actual)",
      "expected": "Fix B (fallback) recovers; WF-11b promote succeeds"
    },
    {
      "case_name": "all_camel_case",
      "input": "camelCase only (canonical WF-11 path)",
      "expected": "WF-11b promote succeeds (baseline)"
    },
    {
      "case_name": "mixed_keys",
      "input": "conference_id=X AND conferenceId=Y (different values)",
      "expected": "fail-loud guard fires; route to exception_registry as contract_mismatch"
    }
  ]
}
```

#### Delta 8 — W1.2 skill frontmatter template (T3)

**Inline in W1.2 plan**: `.claude/skills/sb-preflight-receipts/SKILL.md` follows the existing `sb-clarity` / `sb-closeout` / `sb-eow` skill pattern. Frontmatter shape:

```yaml
---
name: sb-preflight-receipts
description: Run live-surface-receipts pre-flight gate before any Single Brain workflow change. Codifies the Krez Phase 1 lesson (live-surface receipts > review rounds) as a runnable JSON-emitting checklist.
argument-hint: <workflow-id-or-name>
allowed-tools: Bash, Read, Grep, Glob, Write
---
```
- `name` exactly matches the skill folder
- `description` cites the Krez lesson explicitly so future contributors know the provenance
- `argument-hint` accepts a workflow ID (e.g., `IVkTrwmXcpuGDu6J` for WF-11) or symbolic name (e.g., `WF-11`)
- `allowed-tools` restricted to read-only + Write (for emitting the receipt JSON)

#### Delta 9 — Wave-1.5 chore: Boundary Register Row 11 (T7)

**New Wave-1.5 chore** (between Wave 1 end and Wave 2 start, fires post-Layer-2-v1-soak):

- **W1.5.1 — Update `reports/single-brain-world-model-boundary-register.md`**: add Row 11 documenting F-1 archive_enforcement coverage.
  - **Row 11 content** (proposed):
    - **What is modeled**: Archive enforcement state (`client_folder_registry.archive_enforcement TIMESTAMP NULL`-able column, set by Archive-Set-Manual operator workflow).
    - **Lens vs substrate placement**: substrate-side fact (column-level) + lens-side enforcement policy (WF-11 Node 8 short-circuit).
    - **Status**: deployed via Layer-2 v1 apply Thu 2026-05-14.
    - **Sentra mapping**: addresses W2 line 31 (doing nothing as first-class action) + W1 line 17 (state changes as first-class).
- **Cost**: ~20 min.
- **Verification**: register has 11 rows (up from 10); diff visible in git.

### Operator-bandwidth realism check — REVISED

Combined load over the 18-day window (2026-05-08 → 2026-05-26):

- **Week 1 (Mon 2026-05-11 → Fri 2026-05-15)**: Ramona huddle + V-6 brief send + Stage 2 pre-ratification gate + Stage 2 ratification + Layer-2 v1 apply + soak start + Wave 1 work (charter v0 with 6 sections including 3 new from grill rounds, 4 surface briefs, decision-action tracker with 11+ entries, pre-flight gate skill + first exercise on V-6)
- **Week 2 (Mon 2026-05-18 → Fri 2026-05-22)**: continued soak + Wave-1.5 chore (Boundary Register Row 11) + soak verification + final pre-flight gate receipt #0 emission
- **Week 3 (Wed 2026-05-20 → Tue 2026-05-26)**: Wave 2 (4 ALTERs + 3 CREATE TABLEs + 2 views + WF-11/WF-11b dual-write + Krez backfill + first EOW emission of P95 latencies)

Total: ~8 person-days over 14 working days. **Realistic if no fires** (Krez Phase 2 / WF-14 prep / unscheduled operator interrupts).

**Slip plan**: if Wave 1 receipts surface latent issues OR Stage 2 ratification slips:
- Wave 2 slips to week of 2026-05-25 (start Mon 2026-05-25 if 5-day soak window achievable; otherwise Wed 2026-05-27)
- Charter v0 + tracker + surface briefs ship regardless (Wave 1 is documentation-heavy and resilient to operational fires)

### Critical files — UPDATED LIST (post Phase 6/7)

**Created in named follow-up plans** (read-only spec in plan mode):
- `docs/SingleBrain_Substrate_Charter_v0.md` — *now has 8 sections: §"The Matrix" / §"Interface philosophy" (T5) / §"7-question trust coverage matrix" / §"Guardrail substrate" / §"Trigger-substrate federation" / §"Trigger philosophy" (T6) / §"Precedent ledger framing" / §"Lens layer placement audit"*
- `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` — *now has 8 receipts (#0 Layer-2 soak + 7 original)*
- `.claude/skills/sb-preflight-receipts/SKILL.md` — *frontmatter template from sb-clarity*
- `active/verification/fixtures/krez-phase-1-seed.json` — *7-field schema inlined in Delta 7*
- `docs/SingleBrain_DecisionActionTracker.md` — *12+ rows: Fix B, Fix C, M4, M6, M7, M13, M14, Y-Wave-3-lens-migration, Y-Wave-4-surfaces-implementation, drift-detection-runtime (T4), event-driven-wake-up (T6), Charter-v0-revision-on-second-vertical-signal*
- `docs/Surface_CEO_v0.md`, `Surface_Manager_v0.md`, `Surface_IC_v0.md`, `Surface_Agent_v0.md`

**Modified in named follow-up plans**:
- `PLAN.md` — new §"The Matrix"
- `docs/SingleBrain_Implementation_Plan.md` — cell-tag appendix + latency-definition appendix
- `CLAUDE.md` Single Brain Operations — 6-line Charter preamble
- `reports/single-brain-world-model-boundary-register.md` — Row 11 added in Wave-1.5 (T7)

**Schema changes in Wave 2** (each gated on receipt #0 + the existing W1.2 receipts):
- `single_brain_audit.conference_ledger` — ADD COLUMN action_type STRING (per G3 enum), provenance JSON, confidence FLOAT64, signal_first_seen_at TIMESTAMP, pinecone_queryable_at TIMESTAMP, pm_dm_landed_at TIMESTAMP
- `single_brain_audit.state_transitions` — CREATE TABLE (per G1)
- `single_brain_audit.lens_decisions` — CREATE TABLE + WF-11/WF-11b dual-write + `v_engagement_with_lens` view (per G2)
- `single_brain_audit.exception_registry` — CREATE TABLE (renamed from root_cause_registry per G4; event_type enum: `FAILURE_FIRE` / `HUMAN_CORRECTION` / `WORKFLOW_CHANGE`)
- `single_brain_audit.latency_observations` — CREATE VIEW

### Sequencing diagram — REVISED (Phase 7)

```
Day 0   Fri 2026-05-08  TODAY      →  ExitPlanMode → Wave 1 named follow-up plans queued
Day 1-3 Sat-Mon                    →  Wave 1: charter v0 (8 sections) + tracker (12+ entries) + 4 surface briefs + latency definition
Day 2-4 Sun-Tue                    →  Wave 1: pre-flight gate skill (with receipt #0) + first exercise on V-6 brief send
                                   →  Mon 2026-05-11 → Ramona huddle (Drive Blueprint Stage 1)    [DO NOT DISTURB]
Day 4-5 Tue-Wed                    →  Stage 2 pre-ratification gate runs                          [DO NOT DISTURB]
Day 5   Wed 2026-05-13             →  Stage 2 ratification                                        [DO NOT DISTURB]
Day 6   Thu 2026-05-14             →  Layer-2 v1 apply (7 ALTERs + Node 8 short-circuit)         [DO NOT DISTURB]
Day 7-11 Fri-Tue 2026-05-15→19     →  5-day soak (T1) — production WF-11 fires populate new cols
                                   →  Daily watch: rollback monitor + NULL-constraint queries
Day 12  Wed 2026-05-20             →  Wave-1.5 chore: Boundary Register Row 11 added (T7)
                                   →  Pre-flight gate receipt #0 emitted for meerkat Wave 2.1
                                   →  Wave 2.1 (action_type ALTER + jsCode per G3 split enum)
Day 13  Thu 2026-05-21             →  Wave 2.2 (provenance/confidence ALTER, NULL-default)
Day 14  Fri 2026-05-22             →  Wave 2.3 (state_transitions CREATE + Krez backfill)        [per G1]
Day 17  Mon 2026-05-25             →  Wave 2.4 (lens_decisions CREATE + dual-write + view)       [per G2]
Day 18  Tue 2026-05-26             →  Wave 2.5 (exception_registry CREATE + Krez backfill)       [per G4]
                                   →  Wave 2.6 (latency columns + MV + first EOW P95 emission)
```

### Risk register — additions from Phase 6/7

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| 5-day soak surfaces a Layer-2 v1 latent bug requiring Wave 2 to slip further | Medium | Pre-flight receipt #0 catches it; slip plan above; Wave 1 documentation is resilient |
| Receipt #0 query for "≥5 days production data" fails because production volume is too low (e.g., <1 fire/day) | Low | Adjust query threshold to ≥10 fires absolute, not 5d × daily-baseline; document baseline empirically before W1.2 ships the gate |
| Drift-detection M9 tracker entry sits indefinitely without state_transitions reaching 50 organic rows | Medium | Unblock-trigger explicit + bi-weekly review; if 50 rows not reached in 90 days, re-evaluate (low ingest volume may mean drift detection is premature anyway) |
| Charter §"Interface philosophy" misread as "automation is bad" instead of "humans retain agency at decision points" | Low-medium | Quote W3 line 84 verbatim; cite specific decision points where PM-in-loop is preserved (routing) vs where automation is OK (ingest, indexing, audit) |
| Charter §"Trigger philosophy" treated as commitment to event-driven Phase 2 work, not as data-driven gate | Medium | Explicit unblock-trigger wording: "ONLY IF M10 P95 ≥ 25 min" |
| Boundary Register Row 11 (T7) added without updating the companion Boundary Assessment doc | Low | Wave-1.5 chore includes both updates; verify diff includes both files |
| Wave 2 spans Wed 2026-05-20 → Tue 2026-05-26 — bridges a weekend | Low | Schedule W2.4 lens_decisions for Mon 2026-05-25 not Sat; weekend is buffer |

### What did NOT change from Phase 4-bis (regression check)

- D1-D9 + G1-G7 decisions all hold
- Wave 1 scope items hold (Charter v0 just got bigger by 2 sections from T5+T6)
- M4 (Pinecone raw-events) still deferred (unblock = second-vertical commitment)
- M6, M7, M13, M14 still in tracker
- Surface implementation still deferred (only briefs ship in Wave 1)
- 24h-soak gate from D6 extended to 5-day gate per T1
- Krez fixture is still the seed entry per D7

---

*Phase 7 supersedes Phase 4-bis as the executable plan. Phase 4-bis is preserved as the pre-cross-plan baseline for the audit trail.*

---

## Phase 7-bis: Final doc-anchored grill round (2026-05-08)

Two final Sentra-doc tensions resolved before lock. Both add Charter / tracker entries, no Wave-1 or Wave-2 scope change.

| # | Sentra anchor | Decision | Locked answer |
|---|---------------|----------|---------------|
| **GR3-1** | W2 line 47 — *"where is the company repeatedly failing to turn decisions into action?... Most CEOs feel this and cannot point at it. Action memory is what makes it pointable."* | CEO question pointability instrument | **Add `strategic_decision_lineage` to M9 tracker** with unblock-trigger: "first ≥3 strategic decisions traced manually (Drive Blueprint commitments, weekly EOW course-of-action, /sb-eow recommendations, SOP Deviations as decisions) + operator-felt need for query surface" |
| **GR3-2** | W3 line 71 — *"this is the beginning of reinforcement learning inside the company: traces, actions, outcomes, and feedback loops."* | Learning posture | **Charter v0 gains §"Learning posture"** — SB is audit-and-observability NOW; learning-from-outcomes is Phase 3+ Learning Agent (Register Row 8) with prerequisites: ≥6 months state_transitions + exception_registry data + dedicated Phase 3 build window + Surface_Agent_v0.md operational |

### Phase 7-bis deltas applied to Phase 7

#### Delta 10 — `strategic_decision_lineage` tracker entry (GR3-1)

**New row in `SingleBrain_DecisionActionTracker.md`**:
- **id**: `strategic_decision_lineage`
- **title**: BQ substrate primitive linking high-level decisions (Drive Blueprint commitments, /sb-eow course-of-action, SOP Deviations as decisions, OKR-style commitments) to downstream artifacts (n8n exec_ids, conference_ledger rows, state_transitions, exception_registry rows)
- **originating_plan**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` Phase 7-bis (GR3-1)
- **deferral_reason**: very few strategic decisions exist in queryable form today; building the instrument before there's data risks polite-fiction
- **unblock_gate**: "first ≥3 strategic decisions traced manually (Drive Blueprint Stage 2 ratification + 2026-05-13 archive policy + first /sb-eow course-of-action recommendation acted on) + operator-felt need for query surface"
- **owner**: TBD at unblock time
- **sentra_anchor**: W2 line 47 — makes the CEO question pointable
- **review_date**: bi-weekly Mon (with other tracker entries)

Schema sketch (for spec only, not executed in plan mode):
```sql
CREATE TABLE single_brain_audit.strategic_decision_lineage (
  decision_id STRING NOT NULL,
  decision_title STRING,
  decided_at TIMESTAMP,
  decided_by STRING,              -- e.g., 'josh', 'ramona', 'patricia', 'cross-functional'
  decision_source STRING,         -- 'drive_blueprint', 'sb_eow', 'sop_deviation', 'huddle', 'okr'
  decision_source_ref STRING,     -- file path or row PK of source doc
  decision_evidence_json JSON,    -- arbitrary structured evidence (quotes, dates, attendees)
  target_action_date TIMESTAMP,   -- when was action expected?
  actual_action_started_at TIMESTAMP, -- when did downstream action first appear?
  linked_artifacts_json JSON,     -- array of {table, row_id, link_type} pointing at conference_ledger / state_transitions / exception_registry rows
  status STRING,                  -- 'pending', 'in_progress', 'completed', 'deferred', 'abandoned'
  deferral_reason STRING,
  cost_of_deferral_estimate STRING
)
```

#### Delta 11 — Charter v0 §"Learning posture" (GR3-2)

**Charter v0 gains a new section** appended after §"Lens layer placement audit":

> **§"Learning posture"**
>
> Single Brain is currently an **audit-and-observability system**, not a learning system. The substrate captures what happened (conference_ledger), what changed (state_transitions, post-Wave-2), what deviated (exception_registry, post-Wave-2), and how long it took (latency_observations, post-Wave-2). It does NOT today close a feedback loop where outcomes shape future routing/promotion behavior.
>
> W3 line 71 frames this as "the beginning of reinforcement learning inside the company: traces, actions, outcomes, and feedback loops." That is a Phase-3+ Learning Agent commitment (Boundary Register Row 8 — spec/proposed). The prerequisites for activating that commitment:
>
> 1. **≥6 months of state_transitions data** — meaningful feedback requires a real population of traces.
> 2. **≥6 months of exception_registry data** — outcome categories require a real corpus of `FAILURE_FIRE` / `HUMAN_CORRECTION` / `WORKFLOW_CHANGE` events.
> 3. **Surface_Agent_v0.md operational** — learning requires an agent surface to read/write the loop's intermediate state.
> 4. **Dedicated Phase 3 build window with stakeholder buy-in** — Learning Agent is not a side project; it requires committed operator/engineering time.
>
> Until those prerequisites land, Single Brain is *intentionally* observability-only. Future contributors should NOT interpret existing substrate as a learning loop. The tracker entry `learning-agent-row8` carries these unblock-triggers explicitly.
>
> The strategic_decision_lineage instrument (GR3-1) is the substrate prerequisite that lets the CEO question (W2 line 47) become pointable WITHOUT requiring learning-from-outcomes. The two concerns are separable: lineage answers "where did decisions fail to become action?" by tracing them; learning answers "given decisions that did become action, did the action work?" by closing the loop. Lineage is achievable in the audit posture; learning requires the Phase-3+ posture shift.

Charter v0 now has **9 sections** (Phase 7 had 8): §"The Matrix" / §"Interface philosophy" / §"7-question trust coverage matrix" / §"Guardrail substrate" / §"Trigger-substrate federation" / §"Trigger philosophy" / §"Precedent ledger framing" / §"Lens layer placement audit" / §"Learning posture".

#### Risk register additions (Phase 7-bis)

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Charter §"Learning posture" misread as "learning is forbidden" or "learning never" | Low-medium | Section explicitly names the unblock-triggers; "intentionally observability-only" wording is clear that this is a phase commitment, not a permanent stance |
| `strategic_decision_lineage` tracker entry decays without operator manually tracing ≥3 decisions | Medium | Bi-weekly tracker review; bundle the first manual trace with a /sb-eow course-of-action recommendation (operator already produces these weekly per `sb-eow` skill) |
| Decision-action-tracker (M9) now has 13 entries; bi-weekly review becomes overhead | Low-medium | Review cadence prioritizes status changes (unblock-triggered → review-now); stable entries get fast-pass |

### Final decision summary — all 4 grill rounds

| Round | Decisions | Count |
|-------|-----------|-------|
| 1 (D1-D9) | Path selection + scope shape | 9 |
| 2 (G1-G7) | Doc-anchored W1/W2 deltas | 7 |
| 3 (T1-T7) | Cross-plan tensions (T3+T7 = plan-doc fixes) | 7 (5 grilled + 2 auto) |
| 3-bis (GR3-1, GR3-2) | Final doc-anchored | 2 |
| **Total** | **18 grilled + 2 plan-doc-only = 20 resolutions** | |

The plan is locked. Phase 7 + Phase 7-bis together define the executable surface. Phase 4-bis and earlier preserved as audit trail.

---

*Phase 7-bis supersedes Phase 7 as the executable plan. All prior phases preserved as audit trail.*

---

## Phase 8: Full 6-doc Sentra canon integration (2026-05-08, post user-edit)

User added 3 more Sentra essays to `docs/Sentra World Model/`: **W4 (Part 2: Factual Memory)**, **W5 (Part 3: Interaction Memory)**, **W6 (Series Intro: Why Most Companies Have Data But No Memory)**. All extracted (~7k additional tokens). Most claims align/sharpen W1/W2/W3 already in the plan. Two are genuinely new architectural framings and trigger plan deltas.

### Genuinely new claims from W4/W5/W6

#### N1 — 4-pillar Company Brain definition (W6)

> *"factual memory + human communication + context graph and reasoning + governed action = company brain. If one of these is missing, you get something useful but incomplete. Facts without communication become a searchable archive. Communication without structure becomes transcripts and summaries. Reasoning without provenance becomes plausible guesses. Action without context becomes brittle automation."*

**Plan today**: uses 3-layer framing (Factual / Interaction / Action). W6 adds "context graph and reasoning" as a SEPARATE concern, plus frames "human communication" as substrate-equivalent.

**Delta**: Charter v0 §"The Matrix" expands from 3×2 to **4×2** axis. New row: "Context graph / Reasoning" with substrate-side = relationships between entities + facts + state-changes; lens-side = role-specific traversal patterns.

**Cost**: Charter section grows by one row + ~10 lines explaining the 4-pillar mapping to SB primitives. ~30 min.

#### N2 — Memory emerges from individual outward (W4)

> *"Company memory has to be built from the individual outward. A personal note may become a team doc. A team doc may become a roadmap decision. A roadmap decision may become a customer commitment. Over time, the memory of the company forms through these transitions."*

**Plan today**: SB ingests at meeting/team/company level only. Personal notes / drafts / private working memory are out of scope.

**Delta**: Charter v0 §"Substrate scope boundary" — articulates explicit boundary: SB substrate is **team-and-above memory by deliberate choice**. Personal working memory is out of scope. The transition pattern (personal → team → company) is acknowledged but the LOWER bound is "team artifact." Closes a substrate-scope ambiguity Sentra surfaces.

**Cost**: ~15 min Charter addition. Plus tracker entry `individual-outward-substrate-expansion` with unblock-trigger "operator-validated demand for personal-note substrate."

### Confirming/sharpening claims (W4/W5/W6) — no plan deltas needed

| # | Claim | Already covered by |
|---|-------|---------------------|
| C1 | "Semantic file system" — relationships matter as much as artifacts (W4) | G2 lens_decisions sibling + M4 raw-events deferred; Charter §"Lens layer placement audit" |
| C2 | "Memory participates" vs "Knowledge base waits" — proactive surfacing (W4) | T6 Charter §"Trigger philosophy" + D4 surface briefs; aligns with W3 line 81 TikTok analogy |
| C3 | Ontology explicit definition: "set of concepts and relationships a system uses to make sense of a domain" (W5) | Charter §"The Matrix" already cites "lens" framing; Phase 8 will quote W5 verbatim to make ontology language canonical |
| C4 | "The company has to be able to reread its own past" — state_transitions supports changing ontologies retroactively (W5) | G1 state_transitions schema includes `transition_evidence_json` which is ontology-tagged at write-time; **enhancement**: schema gets an optional `reinterpretation_log_json` column to allow retroactive re-tagging without rewriting history |
| C5 | "Memory should be different for IC/manager/CEO/agent — personalization is part of memory" (W4) | D4 four surface briefs |
| C6 | "Context graph should be UPDATED by interactions, not just store them" (W5) | N1 4-pillar expansion above explicitly adds context graph as a substrate axis; lens_decisions sibling already supports relationship-typing |
| C7 | Walsh/Ungson + transactive memory citations (W6) | External research backing; will cite in Charter §"References" |
| C8 | "System 3 thinking — cognition above individual reasoning" (W6) | Framing-level alignment with Charter; quoted in Charter §"Sentra mapping" |
| C9 | "Aggregation vs vertical integration" architecture choice (W6) | SB is the *vertical integration* path — already implicit; will articulate in Charter §"Build posture" |
| C10 | "Almost everything important in a company happens in meetings, messages, or emails" (W5) | WF-11 + WF-12 + Krez manual ingest already target this; no architectural delta |

### Phase 8 plan deltas — added to Wave 1 docs

#### Delta 12 — Charter v0 expands from 9 sections to **11 sections** (N1, N2)

New sections appended to Charter v0:

- **§"4-pillar mapping"** (after §"The Matrix"): articulates that SB substrate covers 4 pillars per W6: factual memory + human communication + context graph + governed action. Maps each pillar to current SB primitives + Wave 2 additions.
- **§"Substrate scope boundary"** (after §"Lens layer placement audit"): SB is **team-and-above memory by deliberate choice**. Personal notes are out of scope. Cites W4's "individual outward" transition framing as acknowledged but not in-scope.

#### Delta 13 — state_transitions schema gains optional `reinterpretation_log_json` (C4)

> W5: "The company has to be able to reread its own past."

`state_transitions` schema (Wave 2.3) adds one column:

```sql
reinterpretation_log_json JSON NULL  -- array of {reinterpreted_at, reinterpreted_by, prior_lens, new_lens, rationale_evidence_json}; allows retroactive re-tagging of a transition without rewriting history
```

Cost: trivial — one more column in the CREATE TABLE statement. Zero runtime impact (NULL default).

#### Delta 14 — Charter v0 §"References" (C7)

New section citing Walsh & Ungson (1991) "Organizational Memory" and the transactive memory research per W6's citations. Grounds the substrate-vs-service distinction in external research, not just Sentra's framing.

#### Delta 15 — Tracker entry `individual-outward-substrate-expansion` (N2 follow-on)

New row in `SingleBrain_DecisionActionTracker.md`:
- **id**: `individual-outward-substrate-expansion`
- **title**: extend SB substrate to optionally cover personal notes / drafts / private working memory per W4's "memory emerges from individual outward" framing
- **deferral_reason**: deliberate scope boundary — SB is team-and-above today; personal memory raises privacy + permission complexity disproportionate to current need
- **unblock_gate**: "operator-validated demand for personal-note substrate (e.g., specific use case where personal → team transition would prevent a known loss of context)"
- **sentra_anchor**: W4 line 7 ("A personal note may become a team doc. A team doc may become a roadmap decision...")

### Decision summary post-Phase-8

Charter v0 final shape (11 sections):
1. The Matrix (3×2 → 4×2 per N1)
2. 4-pillar mapping (NEW, N1)
3. Interface philosophy (T5)
4. 7-question trust coverage matrix (G5)
5. Guardrail substrate (G6)
6. Trigger-substrate federation (G7)
7. Trigger philosophy (T6)
8. Precedent ledger framing (G4)
9. Lens layer placement audit
10. Substrate scope boundary (NEW, N2)
11. Learning posture (GR3-2)
12. References (NEW, C7)

*(12 sections actually; the original count was off-by-one)*

Total scope additions from Phase 8: **~1 hour of Charter writing + 1 schema column + 1 tracker entry**. No Wave-2 schedule change.

---

## Phase 9: Execute claudex loop on consolidated plan (in flight, post-ExitPlanMode)

User direction (post-approval): undergo full plan into a `claudex:plan --from-draft` adversarial loop. Sequence:

1. Backup root `PLAN.md` (Layer-2 v1 in-flight content) → `PLAN.layer2v1.md`
2. Copy `reports/i-ll-be-attaching-you-sequential-meerkat.md` (Phase 8 final) → root `PLAN.md`
3. Invoke `/claudex:plan --from-draft` with the Sentra harmonization topic; Codex grills N rounds
4. Post-loop: copy grilled `PLAN.md` back to `reports/i-ll-be-attaching-you-sequential-meerkat.md`; restore `PLAN.layer2v1.md` → `PLAN.md` so Layer-2 v1's plan returns to canonical location before its Thu 2026-05-14 apply window

*Phase 8 + Phase 9 supersede Phase 7-bis as the final executable plan.*

---

## ⚠️ READER NOTICE (Codex Round 1 feedback)

**Phases 1 through 9 above are AUDIT TRAIL ONLY.** They preserve the decision history (3 Explore audits + 2 Plan-agent proposals + 4 grill rounds + cross-plan audit + Sentra 6-doc integration). They are valuable context but **MUST NOT be executed literally** — they contain partially superseded task lists, schema inventories, and section counts.

**The single source of truth for execution is §"Phase 10: Canonical Executable Plan" below.** Implementers should read Phase 10 only.

---

## Phase 10: Canonical Executable Plan (AUTHORITATIVE)

This section is the **only** part of this document executed verbatim. It consolidates all decisions from D1-D9, G1-G7, T1-T7, GR3-1/2, N1/N2, C1-C10, plus addresses all 11 Codex Round 1 findings.

### 10.1 — Pre-execution gates

| Gate | Trigger | Verifier | Block-state action |
|------|---------|----------|---------------------|
| **G-A** Stage 2 ratification clean | Wed 2026-05-13 Stage-2 ratification meeting concludes | Ramona huddle minutes + ratification artifact committed | If FAIL: halt; reassess Layer-2 v1 timing |
| **G-B** Layer-2 v1 apply clean | Thu 2026-05-14 apply exec returns 200 + no rollback | `bq show conference_ledger` confirms 5 new columns + `bq show client_folder_registry` confirms `archive_enforcement` | If FAIL: invoke Layer-2 v1 rollback procedure (separate plan); Wave 2 slips ≥1 week |
| **G-C** Receipt #0 satisfied (HIGH-2 fix) | After 120 business-hours post G-B completion | Pre-flight gate skill (§10.5) emits receipt JSON | If FAIL or insufficient-data: hard-block Wave-2.x; investigate; do not attempt workaround |

### 10.2 — Receipt #0 specification (HIGH-2 fix)

The Layer-2-v1-soak receipt has these **strict** definitions:

- **Soak window**: from `Layer2v1_apply_at` (recorded as ISO-8601 UTC at apply completion) to `apply_at + 120 business-hours` where business-hours = Mon-Fri 0900-1700 America/Los_Angeles. **NOT calendar 5 days.** Weekends and outside-business-hours do not count.
  - Earliest unlock: if apply lands Thu 2026-05-14T18:00Z (11:00 PT Thu), unlock = Mon 2026-05-19 close-of-business PT ⇒ Tue 2026-05-20 09:00 PT earliest gate emission.
  - Latest practical unlock: Wed 2026-05-21 if apply slips by a day.
- **Timezone**: All gate computations in **America/Los_Angeles** (matches operator working hours). All BQ queries explicit `TIMESTAMP_LITERAL(..., "America/Los_Angeles")`.
- **Minimum WF-11 production fires**: ≥10 successful WF-11 executions during the soak window with all 5 Layer-2 columns populated (`match_method`, `match_confidence`, `alias_age_days`, `routing_alternatives`, `matched_alias_key` all NOT NULL where business logic requires). Query:
  ```sql
  SELECT COUNT(*) FROM single_brain_audit.conference_ledger
  WHERE created_at BETWEEN @apply_at AND @apply_at + INTERVAL 120 BUSINESS_HOUR
    AND match_method IS NOT NULL
  ```
  Must return ≥ 10.
- **Insufficient-data state**: if `< 10` fires in the window, receipt #0 emits `verdict: BLOCKED_INSUFFICIENT_DATA` and lists specific extension required (e.g., extend window by 24h business-hours). **Do NOT lower the threshold.** Manual operator reading required before any override.
- **NULL-violation check**: zero rows in `conference_ledger` with `created_at > apply_at` where `match_method IS NULL` BUT business logic expected it set:
  ```sql
  SELECT COUNT(*) FROM single_brain_audit.conference_ledger
  WHERE created_at > @apply_at
    AND processing_status NOT IN ('exempt', 'skipped_external_org')
    AND match_method IS NULL
  ```
  Must return 0.
- **Canary fixtures**: re-fire Stage-2 pre-ratification gate fixtures post-soak via `scripts/stage2-pre-ratification-gate.sh --canary` (already specified in Layer-2 v1 plan Round 2 HIGH 2). Expect identical PASS verdict to pre-apply run.
- **Verdict**: receipt #0 emits one of `PASS` / `FAIL_NULL_VIOLATIONS` / `FAIL_CANARY` / `BLOCKED_INSUFFICIENT_DATA` / `BLOCKED_ROLLBACK_DETECTED`. **Only `PASS` unlocks Wave 2.**

### 10.3 — Wave-1 deliverables (week of 2026-05-08 → 2026-05-15)

**All Wave 1 is documentation. No code, no schema. Parallel-safe with all in-flight work.**

| # | Deliverable | File | Acceptance | Owner |
|---|-------------|------|------------|-------|
| **W1.1** | Charter v0 — 12 sections (final count per LOW-1 fix) | `docs/SingleBrain_Substrate_Charter_v0.md` | All 12 sections present (see §10.7); each section ≤ 1 page; references SB primitives by exact filename | **Josh** (author) |
| **W1.2** | Pre-flight gate spec + Krez seed fixture | `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` + `active/verification/fixtures/krez-phase-1-seed.json` | 8 receipts spec'd including Receipt #0 per §10.2; Krez seed has 7 fields per §10.8 | **Josh** (author) |
| **W1.3** | Pre-flight gate skill | `.claude/skills/sb-preflight-receipts/SKILL.md` | Frontmatter matches sb-clarity template; emits JSON to `active/verification/preflight-receipts-<workflow>-<YYYY-MM-DD>.json`; exercised against V-6 brief send | **Josh** (author) |
| **W1.4** | Decision-action tracker | `docs/SingleBrain_DecisionActionTracker.md` | Schema per §10.9 (MED-3 fix: owner + status enum + next_review_date + escalation_rule REQUIRED per row); ≥15 initial rows | **Josh** (process owner) |
| **W1.5** | 4 surface briefs | `docs/Surface_CEO_v0.md`, `Surface_Manager_v0.md`, `Surface_IC_v0.md`, `Surface_Agent_v0.md` | Each brief has §Current-usable-substrate + §Future-dependency (MED-2 fix); each brief has §Sensitivity-envelope (LOW-2 fix) per §10.10 | **Josh** (author) |
| **W1.6** | Doc patches to PLAN.md root + Implementation Plan + CLAUDE.md | PLAN.md (this file) + `docs/SingleBrain_Implementation_Plan.md` + `CLAUDE.md` | PLAN.md new §"The Matrix"; Implementation Plan cell-tag appendix; CLAUDE.md 6-line Charter preamble | **Josh** (editor) |

**Wave 1 GO/NO-GO**: NO-GO only if a deliverable surfaces a contradiction with an in-flight Layer-2 v1 / Stage 2 ratification action. Otherwise GO regardless of order; all 6 deliverables independent.

### 10.4 — Wave-1.5 chore (after G-B, before Wave 2)

| # | Deliverable | File | Acceptance |
|---|-------------|------|------------|
| **W1.5.1** | Boundary Register Row 11 (archive_enforcement) | `reports/single-brain-world-model-boundary-register.md` | Row 11 added: status 'deployed via Layer-2 v1'; substrate-side fact (column) + lens-side enforcement (Node 8); Sentra mapping (W2 line 31 + W1 line 17). Diff visible in git. ~20min. |

### 10.5 — Wave-2 deliverables (split into GO/NO-GO milestones per MED-1)

**Trigger**: G-C (receipt #0 PASS). Each milestone has explicit STOP conditions. Operator must confirm GO at each gate before proceeding.

| # | Milestone | DDL/Code | STOP if | Rollback procedure |
|---|-----------|----------|---------|--------------------|
| **W2.1** | M2 `action_type` ALTER + WF-11 jsCode | `ALTER TABLE conference_ledger ADD COLUMN action_type STRING`; WF-11 Nodes 8b/13/14/18b emit `action_type` per §10.11 enum | Any synthetic-test fire produces NULL `action_type` for a path that should set it; OR `BUG_SILENT_FAILURE` rate > 1/day baseline | **R-W2.1**: (1) revert WF-11 jsCode to commit-before-W2.1 via `n8n_update_full_workflow` restore from captured version ID; (2) verify 24h zero new `action_type` writes; (3) `ALTER TABLE ... DROP COLUMN action_type` |
| **W2.2** | M5 provenance + confidence ALTER | `ALTER TABLE conference_ledger ADD COLUMN provenance JSON NULL, ADD COLUMN confidence FLOAT64 NULL`; no jsCode | N/A (NULL-default; no consumers yet) | **R-W2.2**: `ALTER TABLE ... DROP COLUMN provenance, DROP COLUMN confidence` (safe — no consumers) |
| **W2.3** | M1 `state_transitions` CREATE TABLE + Krez backfill | per §10.12 schema (HIGH-4 fix: idempotency_key, source_ref, append-only, parent_transition_id) | Backfill INSERT exec returns < 5 rows; OR idempotency_key dedup finds duplicates | **R-W2.3**: archive Krez backfill data to `archived/state_transitions_krez_bootstrap.jsonl`; `DROP TABLE state_transitions` (no consumers in this wave) |
| **W2.4** | M10 latency columns + view (HIGH-3 fix: path-specific) | `ALTER TABLE conference_ledger ADD COLUMN signal_first_seen_at TIMESTAMP, ADD COLUMN pinecone_queryable_at TIMESTAMP, ADD COLUMN pm_dm_landed_at TIMESTAMP, ADD COLUMN awareness_path STRING`; WF-11/WF-11b emit per §10.13 path-specific semantics; CREATE VIEW `latency_observations` | View returns NULL latency₂ for ≥30% of rows where `awareness_path != 'pm_review'` (expected behavior; alarm only if computation errors); OR per-path P95 cannot be computed for ≥7 days post-W2.4 | **R-W2.4**: revert WF-11/WF-11b jsCode; `DROP VIEW latency_observations`; `DROP COLUMN signal_first_seen_at, pinecone_queryable_at, pm_dm_landed_at, awareness_path` |
| **W2.5** | `lens_decisions` CREATE TABLE + dual-write + view (HIGH-5 fix: decision_type + versioning) | per §10.14 schema; WF-11/WF-11b dual-write; CREATE VIEW `v_engagement_with_lens` per §10.14 reconciliation rules | Daily drift query returns row-count delta > 2 over 24h between `conference_ledger` and `lens_decisions`; OR `v_engagement_with_lens` returns duplicate rows for any conference_id | **R-W2.5**: stop dual-write in WF-11/WF-11b (revert jsCode via version ID); `DROP VIEW v_engagement_with_lens`; `DROP TABLE lens_decisions`; backward-compat columns on `conference_ledger` remain (no data loss) |
| **W2.6** | M8 `exception_registry` CREATE TABLE + Krez backfill | per §10.15 schema (event_type enum: FAILURE_FIRE / HUMAN_CORRECTION / WORKFLOW_CHANGE) | Backfill INSERT < 5 rows | **R-W2.6**: `DROP TABLE exception_registry` (no consumers in Wave 2) |
| **W2.7** | First EOW emission of P95 latency₁ + latency₂ | weekly `/sb-eow` cadence on Friday following W2.6 completion | EOW skill errors or P95 cannot be computed for ≥1 path | N/A (read-only emission) |

**Wave 2 cadence**: each milestone is a discrete checkpoint. Operator runs pre-flight gate (with Receipt #0 + applicable specific receipts) before each step. No two milestones fire on the same day except for W2.2 which is zero-risk additive ALTER.

### 10.6 — Sequencing (regenerated per LOW-1)

```
Day 0   Fri 2026-05-08  TODAY (post-claudex-loop-revisions)
Day 1-3 Sat-Mon 2026-05-09→11   Wave 1: W1.1 Charter + W1.2 gate spec + W1.3 skill + W1.4 tracker + W1.5 briefs + W1.6 doc patches
                                 Mon 2026-05-11 → Ramona huddle (Drive Blueprint Stage 1)        [DO NOT DISTURB]
Day 4-5 Tue-Wed 2026-05-12→13   Stage 2 pre-ratification gate + Stage 2 ratification             [DO NOT DISTURB]
Day 6   Thu 2026-05-14           Layer-2 v1 apply (gate G-B)                                     [DO NOT DISTURB]
Day 7-11 Fri-Tue 2026-05-15→19   Soak window (120 business-hours counter accumulates)
                                 Daily watch: rollback monitor + NULL-violation queries + WF-11-fire-count
Day 12 Wed 2026-05-20            Earliest possible G-C unlock (if apply was Thu 11:00 PT and soak clean)
                                 Emit Receipt #0; if PASS → W1.5.1 (Boundary Register Row 11)
                                                          + W2.1 (action_type) — STOP if any synthetic NULL
Day 13 Thu 2026-05-21            W2.2 (provenance/confidence ALTER) [zero-risk additive]
                                 W2.3 (state_transitions CREATE + Krez backfill) — STOP if dup keys
Day 14 Fri 2026-05-22            W2.4 (latency columns + view) — STOP if path-specific P95 fails
Day 17 Mon 2026-05-25            W2.5 (lens_decisions CREATE + dual-write) — STOP if drift > 2/24h
Day 18 Tue 2026-05-26            W2.6 (exception_registry CREATE + Krez backfill) — STOP if backfill < 5
Day 21 Fri 2026-05-29            W2.7 First EOW emission of P95 latency₁ + latency₂ + per-path denominators
```

### 10.7 — Charter v0 canonical 12-section list (LOW-1)

1. **The Matrix** — 4×2 grid: (Factual / Interaction / Action / Context-graph-and-reasoning) × (Substrate / Lens) per N1
2. **4-pillar mapping** — maps each W6 pillar (facts + communication + context graph + governed action) to current SB primitives + Wave 2 additions
3. **Interface philosophy** — quotes W3 line 84; PM-in-loop is deliberate W3-aligned design (T5)
4. **7-question trust coverage matrix** — ports Phase-1 Agent A audit Section D verbatim (G5)
5. **Guardrail substrate** — frames `active/verification/preflight-receipts-*.json` as queryable guardrail layer (G6)
6. **Trigger-substrate federation** — names where each trigger kind lives (G7)
7. **Trigger philosophy** — data-driven unblock via M10 latency; cites W2 line 46 (T6)
8. **Precedent ledger framing** — `conference_ledger` IS the precedent ledger; `exception_registry` captures deviations (G4)
9. **Lens layer placement audit** — single-vs-multi-vertical bet honest naming
10. **Substrate scope boundary** — team-and-above by deliberate choice; personal notes out of scope (N2)
11. **Learning posture** — audit-now, learning-Phase-3+ (GR3-2)
12. **References** — Walsh/Ungson + transactive memory research; SB-specific citations (C7)

### 10.8 — Krez seed fixture canonical schema (W1.2)

`active/verification/fixtures/krez-phase-1-seed.json`:

```json
{
  "fixture_name": "krez-phase-1-metadata-contract",
  "fixture_version": "1.0",
  "fixture_date": "2026-05-08",
  "regression_class": "contract_mismatch",
  "source_handoff": "docs/SingleBrain_Handoff_2026_05_07.md line 50",
  "expected_metadata_camelCase": {
    "meeting_cluster_id": "STRING (canonical)",
    "conferenceId": "STRING — primary read path in WF-11b",
    "organizerEmail": "STRING",
    "title": "STRING",
    "meetingDate": "ISO-8601",
    "participant_emails": "STRING[]",
    "conference_id": "STRING — alternate; WF-11b falls back if conferenceId NULL after Fix B ships"
  },
  "regression_cases": [
    { "case_name": "all_snake_case", "expected": "Fix B fallback recovers; WF-11b promote succeeds" },
    { "case_name": "all_camel_case", "expected": "baseline; WF-11b promote succeeds" },
    { "case_name": "mixed_conflicting", "expected": "fail-loud guard fires; row to exception_registry as contract_mismatch" }
  ]
}
```

### 10.9 — Decision-action tracker canonical schema (MED-3 fix)

| Column | Type | Required | Note |
|--------|------|----------|------|
| `id` | STRING | ✅ | kebab-case unique identifier |
| `title` | STRING | ✅ | one-line summary |
| `originating_plan` | STRING | ✅ | file path + section |
| `deferral_reason` | STRING | ✅ | why not now |
| `unblock_gate` | STRING | ✅ | concrete condition |
| **`owner`** | STRING | ✅ | **NAMED PERSON, not TBD** — defaults to `josh` if no specific owner |
| **`status`** | ENUM | ✅ | `pending` / `unblock-triggered` / `in-progress` / `completed` / `abandoned` / `escalated` |
| **`next_review_date`** | DATE | ✅ | bi-weekly Monday default; bumped on each review |
| **`escalation_rule`** | STRING | ✅ | text describing what happens if `next_review_date` passes without progress (default: "auto-alert #single-brain-ops-alerts if pending > next_review_date") |
| `sentra_anchor` | STRING | optional | Sentra doc reference if applicable |
| `last_review_at` | TIMESTAMP | optional | populated on review |

**Enforcement**: bi-weekly review runs as part of `/sb-eow` skill (already weekly). Skill loads tracker, lists rows where `next_review_date <= TODAY()`, demands operator action on each before EOW publication.

### 10.10 — Surface brief canonical structure (MED-2 + LOW-2 fix)

```
# Surface_<Role>_v0.md

## Role
Who this surface serves; representative use cases.

## Current-usable substrate (TODAY, pre-Wave-2)
- conference_ledger ✓
- client_folder_registry ✓
- domain_alias (post-Layer-2 v1) ✓
- query_audit ✓
- Slack PM-Review DMs (manager only) ✓

## Future-dependency substrate (post-Wave-2 only)
- state_transitions (post W2.3)
- lens_decisions + v_engagement_with_lens (post W2.5)
- exception_registry (post W2.6)
- latency_observations view (post W2.4)

## Sensitivity envelope (LOW-2 RBAC)
- **Reads allowed**: enumerate by classification (`public / internal / confidential / privileged`)
- **Reads forbidden**: explicit list (e.g., agent surface MUST NOT read `privileged` records; IC surface scoped to channel-team rows only)
- **Writes allowed**: explicit; default = NONE (read-only surface)
- **Authentication required**: yes/no + mechanism (Slack signature for managers; SA JWT for agents; etc.)

## Latency tolerance
- P95 target for this surface (referencing M10 latency₁ / latency₂)
- Acceptable degradation patterns

## Query patterns (illustrative, not implementation)

## Implementation deferral
- Tracker entry ID (e.g., Y-Wave-4-surfaces-implementation)
- Unblock-trigger
```

### 10.11 — `action_type` enum (W2.1)

Per G3 split:
- `ACT`
- `SKIP_EXTERNAL_ORG`
- `SKIP_NO_RECORDING`
- `SKIP_LEGAL_CARVE_OUT`
- `ESCALATE_PM_REVIEW`
- `ROUTE_HOLDING_UNMATCHED`
- `NO_OP_DELIBERATE` (reason in `provenance` JSON)
- `BUG_SILENT_FAILURE` (Node + symptom in `provenance` JSON)
- `DEFERRED`

Enforced in WF-11 jsCode (not DB constraint). Every WF-11 path must set exactly one value before BQ insert. Synthetic tests cover all 9 values pre-W2.1 sign-off.

### 10.12 — `state_transitions` canonical schema (HIGH-4 fix)

```sql
CREATE TABLE single_brain_audit.state_transitions (
  transition_id STRING NOT NULL,
  idempotency_key STRING NOT NULL,
  entity_type STRING NOT NULL,
  entity_id STRING NOT NULL,
  from_state STRING,
  to_state STRING NOT NULL,
  transitioned_at TIMESTAMP NOT NULL,
  transitioned_by_workflow STRING NOT NULL,
  transition_evidence_json JSON,
  source_artifact_ref STRING,
  parent_transition_id STRING,
  reinterpretation_log_json JSON,
  created_at TIMESTAMP NOT NULL,
  created_by STRING NOT NULL,
  is_backfill BOOLEAN DEFAULT FALSE
)
PARTITION BY DATE(transitioned_at)
CLUSTER BY entity_type, entity_id;
```

Field semantics:
- **`idempotency_key`** = SHA256 hex of `(entity_type, entity_id, from_state, to_state, transitioned_at_minute_truncated, transitioned_by_workflow)`. Re-runs of same logical transition share key; dedup view `v_state_transitions_canonical` selects MIN(transition_id) per key.
- **`source_artifact_ref`** = pointer to source row/event, e.g., `bq://conference_ledger/<conf_id>` or `slack://C123/p1715000000` or `n8n://exec/29843`.
- **`parent_transition_id`** = chain-of-causality link; NULL for root transitions.
- **`reinterpretation_log_json`** (C4 / "reread its own past"): array of `{reinterpreted_at, reinterpreted_by, prior_lens, new_lens, rationale_evidence_json}` appended (not overwriting) on each re-tag.

**Append-only enforcement**:
- No UPDATE / MERGE on this table. Workflows use INSERT only.
- Reinterpretation appends a NEW row with `parent_transition_id = original.transition_id`, `from_state = original.to_state`, and adds the reinterpretation record to the new row's `reinterpretation_log_json`.
- Audit query (daily): `SELECT COUNT(*) FROM state_transitions WHERE created_at - transitioned_at < INTERVAL -1 SECOND` must return 0 (no time-travel writes; created_at >= transitioned_at except for backfill rows which have `is_backfill = TRUE`).

**Krez backfill (Wave 2.3)**: 5 rows from Deviation #7 with chain: `no_record` → `manual_ingested` → `bq_audit_failed` → `recovered_fix_a` → `caio_engagements_promoted`. All `is_backfill = TRUE`, `created_by = 'manual:josh@krez-recovery'`.

### 10.13 — Latency semantics canonical (HIGH-3 fix)

**Path-specific timestamp definitions**:

| Path (action_type) | `signal_first_seen_at` source | `pinecone_queryable_at` source | `pm_dm_landed_at` source | `awareness_path` value |
|--------------------|-------------------------------|---------------------------------|--------------------------|------------------------|
| `ACT` (standard PM-Review) | `MIN(recording_uploaded_at, calendar_event_end_time)` — earliest provenance signal of recording availability, NOT Node 8 ingest | `promoted_at` from `conference_ledger` post-WF-11b-Promote | Node 18b Slack `ts` | `pm_review` |
| `ESCALATE_PM_REVIEW` | same | same | same | `pm_review` |
| `SKIP_EXTERNAL_ORG` | `calendar_event_end_time` (no recording uploaded) | NULL | NULL | `automated_skip_external` |
| `SKIP_NO_RECORDING` | `calendar_event_end_time` | NULL | NULL | `automated_skip_no_recording` |
| `SKIP_LEGAL_CARVE_OUT` | `MIN(recording_uploaded_at, calendar_event_end_time)` | NULL | NULL | `automated_skip_legal` |
| `ROUTE_HOLDING_UNMATCHED` | `MIN(recording_uploaded_at, calendar_event_end_time)` | NULL (held until matched) | NULL | `automated_route_holding` |
| `NO_OP_DELIBERATE` | depends on context (in `provenance` JSON) | NULL | NULL | `no_op_deliberate` |
| `BUG_SILENT_FAILURE` | best-effort timestamp | NULL | NULL | `bug` |

**Latency₁ (agent-consumption)**: computed only when `pinecone_queryable_at IS NOT NULL`. Reported as P50/P95 over `awareness_path = 'pm_review'` rows.

**Latency₂ (human-awareness)**: computed only when `pm_dm_landed_at IS NOT NULL`. Reported P50/P95 over `awareness_path = 'pm_review'` ONLY. For non-PM paths, latency₂ is NULL by design. EOW emission marks this with denominator: "Latency₂ tracked on PM-Review path only; X% of fires followed automated paths and are excluded."

**View `latency_observations`**:
```sql
CREATE VIEW single_brain_audit.latency_observations AS
SELECT
  conference_id,
  awareness_path,
  signal_first_seen_at,
  pinecone_queryable_at,
  pm_dm_landed_at,
  IF(pinecone_queryable_at IS NOT NULL, TIMESTAMP_DIFF(pinecone_queryable_at, signal_first_seen_at, SECOND), NULL) AS latency1_seconds,
  IF(pm_dm_landed_at IS NOT NULL, TIMESTAMP_DIFF(pm_dm_landed_at, signal_first_seen_at, SECOND), NULL) AS latency2_seconds
FROM single_brain_audit.conference_ledger
WHERE signal_first_seen_at IS NOT NULL;
```

### 10.14 — `lens_decisions` canonical schema + reconciliation (HIGH-5 fix)

```sql
CREATE TABLE single_brain_audit.lens_decisions (
  lens_decision_id STRING NOT NULL,
  decision_type STRING NOT NULL,
  entity_type STRING NOT NULL,
  entity_id STRING NOT NULL,
  entity_scope STRING,
  lens_name STRING NOT NULL,
  lens_value STRING NOT NULL,
  evidence_json JSON,
  effective_at TIMESTAMP NOT NULL,
  decided_at TIMESTAMP NOT NULL,
  decided_by STRING NOT NULL,
  supersedes_decision_id STRING,
  is_current BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL,
  created_by STRING NOT NULL
)
PARTITION BY DATE(decided_at)
CLUSTER BY entity_type, entity_id, decision_type;
```

**Reconciliation rules**:
- New decision supersedes prior: prior row UPDATED to `is_current = FALSE` (one allowed UPDATE per row; enforced in workflow code). Audit query: `SELECT lens_decision_id FROM lens_decisions WHERE is_current = FALSE AND supersedes_decision_id IS NULL` must return 0.
- `decision_type` discriminates: one row per (entity_id, decision_type) is `is_current = TRUE` at a time. Multiple decision_types can coexist current per entity (e.g., one `pm_promote` + one `sb_category` + one `routing_decision` all current for the same conference_id).
- Canonical view `v_engagement_with_lens` joins per-decision-type with `is_current = TRUE` filter:

```sql
CREATE VIEW single_brain_audit.v_engagement_with_lens AS
SELECT
  cl.conference_id,
  cl.processing_status,
  cl.sb_category,
  cl.routing_decision,
  cl.pm_promote_decision,
  pm_promote.lens_value AS pm_promote_lens,
  pm_promote.decided_at AS pm_promote_lens_decided_at,
  sb_category.lens_value AS sb_category_lens,
  routing.lens_value AS routing_lens
FROM single_brain_audit.conference_ledger cl
LEFT JOIN (
  SELECT entity_id, lens_value, decided_at
  FROM single_brain_audit.lens_decisions
  WHERE decision_type = 'pm_promote' AND is_current = TRUE AND entity_type = 'conference'
) pm_promote ON cl.conference_id = pm_promote.entity_id
LEFT JOIN (
  SELECT entity_id, lens_value
  FROM single_brain_audit.lens_decisions
  WHERE decision_type = 'sb_category' AND is_current = TRUE AND entity_type = 'conference'
) sb_category ON cl.conference_id = sb_category.entity_id
LEFT JOIN (
  SELECT entity_id, lens_value
  FROM single_brain_audit.lens_decisions
  WHERE decision_type = 'routing_decision' AND is_current = TRUE AND entity_type = 'conference'
) routing ON cl.conference_id = routing.entity_id;
```

**Drift check (daily cron during dual-write)**:
```sql
SELECT
  (SELECT COUNT(*) FROM conference_ledger WHERE pm_promote_decision IS NOT NULL) AS substrate_count,
  (SELECT COUNT(DISTINCT entity_id) FROM lens_decisions WHERE decision_type = 'pm_promote' AND is_current = TRUE) AS lens_count
```
Delta > 2 over 24h triggers W2.5 STOP + alert in `#single-brain-ops-alerts`.

### 10.15 — `exception_registry` canonical schema (W2.6)

```sql
CREATE TABLE single_brain_audit.exception_registry (
  exception_id STRING NOT NULL,
  surfaced_at TIMESTAMP NOT NULL,
  workflow STRING NOT NULL,
  fire_iteration INTEGER,
  event_type STRING NOT NULL,    -- 'FAILURE_FIRE' / 'HUMAN_CORRECTION' / 'WORKFLOW_CHANGE'
  category STRING NOT NULL,       -- 'env_var' / 'credential' / 'timeout' / 'schema_gap' / 'contract_mismatch' / 'other'
  narrative STRING NOT NULL,
  linked_deviation STRING,
  resolved_at TIMESTAMP,
  recovery_workflow_id STRING,
  source_artifact_ref STRING,
  idempotency_key STRING NOT NULL,
  created_at TIMESTAMP NOT NULL,
  created_by STRING NOT NULL
);
```

`idempotency_key` = SHA256 hex of `(workflow, fire_iteration, surfaced_at_minute_truncated, category)`. Krez backfill: 5 rows per Deviation #7 (Fire #1-5).

### 10.16 — Tracker initial entries (W1.4, MED-3 schema-compliant)

15 minimum initial rows (all `status = 'pending'`, `next_review_date = first Mon after Wave 1 ship`, `escalation_rule = "auto-alert #single-brain-ops-alerts if next_review_date passes without status change"`, `owner = josh` unless noted):

1. `fix-b-wf11b-camelcase-fallback` — unblock: explicit user OK + R3 review
2. `fix-c-bq-audit-error-normalization` — unblock: explicit user OK
3. `m4-raw-events-pinecone-namespace` — unblock: second-vertical commitment
4. `m6-changelog-mv-slack-callback` — unblock: Slack audit scope + WF-14 prep
5. `m7-contradiction-detection-job` — unblock: ≥4 weeks exception_registry organic data
6. `m13-emergent-pattern-sop` — unblock: ~30 days exception_registry data
7. `m14-runtime-drift-gate` — unblock: Phase-2 launch decision
8. `y-wave-3-lens-migration` — unblock: second-vertical commitment OR D5 re-grilled
9. `y-wave-4-surfaces-implementation` — unblock: surface brief approved + first prototype scoped
10. `drift-detection-runtime` — unblock: Wave 2 lands + 30 days production data + state_transitions ≥50 organic rows
11. `event-driven-wake-up` — unblock: M10 P95 latency₁ ≥ 25 min for 2 consecutive weeks OR operator lag pain
12. `strategic-decision-lineage` — unblock: ≥3 strategic decisions traced manually + operator-felt need
13. `learning-agent-row8` — unblock: ≥6 months state_transitions + ≥6 months exception_registry + Surface_Agent_v0 operational + Phase-3 build window committed
14. `individual-outward-substrate-expansion` — unblock: operator-validated demand for personal-note substrate
15. `triggers-registry-unification` — unblock: Phase 2 / WF-14 starts

### 10.17 — Acceptance tests (HIGH-1 fix: final verification)

The plan is "done" when:

- ✅ All 6 Wave-1 deliverables committed to git (with per-file commits per CLAUDE.md Git Commit Rules)
- ✅ W1.5.1 Boundary Register Row 11 committed
- ✅ Receipt #0 emitted PASS for the Layer-2 v1 soak window
- ✅ All 7 Wave-2 milestones (W2.1 through W2.7) committed with their respective post-DDL verifications (synthetic fires, drift checks, backfill row counts, EOW emission)
- ✅ Zero rollback events fired during Wave 2 execution
- ✅ Drift check (lens_decisions vs conference_ledger) returns ≤ 2/24h delta post-W2.5
- ✅ Tracker contains ≥15 schema-compliant rows; `/sb-eow` skill exercised against tracker once

If any of these fail, the corresponding Wave-2 milestone's rollback procedure (§10.5) executes; the failure becomes an `exception_registry` row with `event_type = 'WORKFLOW_CHANGE'` + recovery narrative.

---

## Changelog (Codex Round 1 response)

| Finding | Sev | Action | Where |
|---------|-----|--------|-------|
| #1 Plan ambiguous (Phases 4/4-bis/7/7-bis/8/9 partially superseded) | HIGH | **ACCEPTED** — §"READER NOTICE" marks earlier phases audit-only; §10 is sole executable section | top + §10 |
| #2 Receipt #0 not reliable gate (ambiguous 5-business-day, no timezone, no min fires, no insufficient-data state) | HIGH | **ACCEPTED** — Receipt #0 now: 120 business-hours America/Los_Angeles, min 10 successful fires, 5 named verdict states, hard-blocked behavior | §10.2 |
| #3 Latency does not measure value prop (Node 8 ingest, PM-only `pm_dm_landed_at`) | HIGH | **ACCEPTED** — `signal_first_seen_at` redefined as recording-available timestamp; `awareness_path` column added; per-path NULL by design with explicit EOW denominator | §10.13 |
| #4 `state_transitions` underspecified | HIGH | **ACCEPTED** — added idempotency_key, source_artifact_ref, created_at/created_by, append-only enforcement, reinterpretation via append + parent_transition_id | §10.12 |
| #5 `lens_decisions` dual-write can corrupt | HIGH | **ACCEPTED** — added decision_type, entity_scope, effective_at, is_current, supersedes_decision_id; canonical view filters on is_current; daily drift check with alert + STOP | §10.14 |
| #6 Wave 2 too much in one window | MED | **ACCEPTED** — split into 7 GO/NO-GO milestones with STOP conditions + named rollback procedures; spread across calendar days | §10.5 + §10.6 |
| #7 Surface briefs depend on deferred primitives | MED | **ACCEPTED** — each brief requires §Current-usable + §Future-dependency separation | §10.10 |
| #8 Tracker becomes backlog graveyard | MED | **ACCEPTED** — schema requires owner (named, not TBD), status enum, next_review_date, escalation_rule; review automated via /sb-eow | §10.9 |
| #9 Rollback hand-waved as DROP COLUMN | MED | **ACCEPTED** — per-milestone rollback procedures R-W2.1 through R-W2.6 with workflow revert via version ID + 24h verification + data-archive step | §10.5 |
| #10 Section counts / file inventories inconsistent | LOW | **ACCEPTED** — Charter 12 sections locked (§10.7); file inventory in §10.3; schema inventory in §10.5/§10.12-15 | §10.3, §10.5, §10.7 |
| #11 Access control implicit in surfaces | LOW | **ACCEPTED** — every surface brief requires §Sensitivity envelope with reads-allowed + reads-forbidden + writes-allowed + auth-required | §10.10 |

**Rejections**: None — all 11 findings sharp and accepted.

**Additional self-derived fixes** (not from Codex; surfaced while writing Phase 10):
- `exception_registry` schema gained `idempotency_key` for consistency with `state_transitions` (HIGH-4 pattern applied analogously).
- Tracker `escalation_rule` standardized as "auto-alert #single-brain-ops-alerts if next_review_date passes without status change" — gives operator a hard surface.
- W2.4 STOP condition rephrased: NULL latency₂ for ≥30% of rows is *expected* (automated paths); alarm only triggers on computation errors or per-path P95 unavailability ≥7 days.

End of Round 1 changelog.

---

## Changelog (Codex Rounds 2 + 3 — BLOCKED)

**Status**: Rounds 2 (Security & data-integrity) and 3 (Ops & SRE) both BLOCKED on Codex usage-rate-limit at SessionStart. Neither round executed substantive review. Codex limit resets 2026-05-12T20:26 UTC.

**What Round 2/3 emitted** (meta-findings only — not against PLAN.md):
- HIGH (both rounds): "Codex never executed; cannot honestly declare findings or absence."
- MED (both rounds): "Round 1 findings should be addressed in PLAN.md before re-running" — **already done in Round 1 changelog above (Phase 10 + 11 fixes accepted).**
- LOW (R3 only): "Pre-flight rate-limit check should be added to claudex runner so loop doesn't auto-advance through silent failures" — out of scope for this plan; surface as tracker entry.

**Loop terminal state**: `max-reached` (round 4 of max 3). Per the hook's hard-stop rule, the loop exits regardless of whether rounds executed.

**What this means for the Sentra plan**:
- Round 1 (Senior-engineer review) DID execute and produced 11 substantive findings — all addressed in Phase 10.
- Rounds 2 (Security/data-integrity) and 3 (Ops/SRE) did NOT execute against revised Phase 10. They are pending future re-run after rate-limit reset.
- Phase 10 stands as the canonical executable plan based on the one substantive round we got. Future Security/data-integrity and Ops/SRE reviews can be triggered manually (via `bash .claude/claudex/<review-id>-runner.sh` after copying PLAN.md → meerkat plan and re-invoking `/claudex:plan --from-draft` with fresh state) without blocking Wave 1 execution.

**Recommended next action** (deferred to tracker):
- New tracker entry: `claudex-rounds-2-3-rerun` — owner: josh; unblock: any natural pause in Codex usage (≥6h Codex idle); status: pending; escalation_rule: "auto-alert if Wave 1 ships before this fires." Wave 1 execution NOT blocked by this — Wave 1 is documentation-only with no schema risk.

**Additional self-derived fix** (from Round 3's LOW finding):
- Phase 10 already references receipt verdicts (PASS / FAIL_NULL_VIOLATIONS / FAIL_CANARY / BLOCKED_INSUFFICIENT_DATA / BLOCKED_ROLLBACK_DETECTED). For Wave-1 deliverable W1.2 (Pre-flight gate skill), add: skill MUST check Codex CLI rate-limit state (via `bash claudex/scripts/doctor.sh` or equivalent) before invoking any Codex-based receipt; if rate-limited, gate emits `BLOCKED_CODEX_RATELIMITED` instead of silently producing meta-findings.

End of Rounds 2-3 changelog.

---

## Phase 11: Drift alignment with 2026-05-12 handoff

The 2026-05-11→12 session ran a parallel thread (WF-11 Node 14a-IF FALSE dead-end bug closure + recovery + heterogeneous-reviewer remediation + end-to-end Promote validation) and produced `docs/SingleBrain_Handoff_2026_05_12.md` (170 lines). The session did not know about the meerkat plan — its §"What's Uncommitted" lists `reports/i-ll-be-attaching-you-sequential-meerkat.md`, `docs/Sentra World Model/`, and `PLAN.layer2v1.md` as "apparent prior-session drafts" needing triage.

This section aligns drift between Phase 10 (Sentra harmonization, Thread A) and the handoff (operational, Thread B). Threads are mostly independent but Thread B's session window overlaps Phase 10's Mon 2026-05-11 huddle slot.

### 11.1 — Handoff inventory (what's new in the codebase)

**Engineering** (Thread B):
- WF-11 Node 14a-IF FALSE dead-end bug **FIXED** in production (commit `83a40cc`, single `addConnection Node 14a-IF FALSE → Node 16` op; validConnections 57→58). 45-hour silent-drop window 2026-05-07T20:00Z → 2026-05-09T17:00Z closed.
- 2 silent-drop victims (Gould training + Krez Discovery) recovered via `WF11-Recovery-Node14aDeadend-OneShot-2026-05-11` (n8n id `7FKIpNbe0EF2y1By`, INACTIVE post-fire; future-clone template).
- Patricia/Ramona Promote clicks at 2026-05-11T15:43:08Z; both records moved cleanly to `caio-engagements` with `recovery_source='wf11_node14a_deadend_2026_05_11'` preserved and `participant_emails` ARRAY contract intact through promote.
- `recording_file_id` column-name typo in recovery workflow (`recording_id` written; `ignoreUnknownValues:true` silently dropped) — backfilled via parameterized BQ UPDATE (workflow `DwsKTUnyzuPqKRH9` exec 33270, 2 rows `numDmlAffectedRows=1`); recovery workflow source patched.

**Forensic chain** (10 audit JSONs): `wf11-node14a-deadend-investigation` / `fix-applied` / `recovery-build` / `recovery-fire` / `chatupdate` / `recovery-source-patch` / `recovery-readonly-probe` / `recovery-bq-backfill` / `recovery-remediation` / `recovery-postpromote-verification` — complete provenance from investigation through post-Promote validation.

**Process / discipline**:
- Heterogeneous-reviewer chain (Subagent Verification + Codex adversarial review via `mcp__validate-plans-and-brainstorm-ideas__codex`) codified in Deviation #8 §C4. Different bug-class coverage:
  - Claude reviewer: 3 MAJOR + 3 MINOR + 1 NIT
  - Codex adversarial: 3 CRITICAL + 5 MAJOR + 1 MINOR
  - **Codex inverted one Claude finding** (array→CSV "fix" was backwards; would have broken DSAR Art. 17 erasure for `participant_emails`)
  - Codex surfaced 3 net-new CRITICALs Claude missed
  - Task 3 read-only live-SELECT probe surfaced a 4th MAJOR (`recording_file_id` NULL) that ALL reviewers missed
- 9-step Subagent-Driven Development (SDD) sequence successfully closed 4 MAJOR/CRITICAL findings.
- **NEW canonical memory entry**: `feedback_red_on_mutation_preflight.md` — 3-probe gate (P1 downstream-consumer execs + P2 canonical store + P3 alternate-namespace state; ALL THREE RED → proceed, ANY shows completed action → STOP). Observed twice: Krez Phase 1 alert cleanup (2026-05-07) + WF-11 chat.update remediation (2026-05-11).

**SOP**:
- Deviation #8 §A→§D timeline complete: §A matched_direct partial-acceptance → §B Phase B addendum (H2 confirmed dead-end) → §C recovery → §C4 heterogeneous-reviewer remediation lessons.

**Pending / unchanged at Phase 11 publication time**:
- Round 5 `matched_direct` was still pending first organic fire at Phase 11 publication time. Supersession note 2026-05-28: criterion 2 is now satisfied via repeat induced-test PASS in WF-11 exec `71889`; see §12.4.
- Stage 1 Drive Blueprint huddle (Mon 2026-05-11) outcome **UNVERIFIED** — handoff line 100 says "verify if happened today".
- Layer-2 v1 Stage 2 ratification still pending; depends on Stage 1 commitments.

### 11.2 — Drift matrix (13 items, severity-ranked)

Each drift item is keyed to a specific Phase 10 section.

| # | Drift | Severity | Phase 10 sections affected | Resolution |
|---|-------|----------|----------------------------|------------|
| **D1** | `BUG_SILENT_FAILURE` enum value in §10.11 cites "Node 14 latent bug" — but the Node 14a-IF FALSE bug is now FIXED in production (commit `83a40cc`) | HIGH | §10.11 | Amend §10.11 to remove "latent" framing; keep enum class as forward-looking. Note Node 14a fix as a fixture/precedent. |
| **D2** | `WF11-Recovery-Node14aDeadend-OneShot-2026-05-11` (n8n `7FKIpNbe0EF2y1By`) is now a working "INACTIVE template + one-shot fire" exemplar; Phase 10 §10.5 rollback procedures don't reference this proven pattern | MEDIUM | §10.5 R-W2.x | Add cross-reference: rollback workflows for Wave 2 should follow the WF11-Recovery template pattern (INACTIVE template + parameterized fire). |
| **D3** | RED-on-mutation 3-probe preflight is now memory-canonical — must become a first-class receipt in W1.2 (currently 8 receipts; this becomes Receipt #8 or modifies an existing receipt) | HIGH | §10.2 + W1.2 spec | Add Receipt #8 (RED-on-mutation 3-probe): before any pre-flight gate emits PASS for a workflow change that touches operator-visible state, run P1 (downstream-consumer execs) + P2 (canonical store) + P3 (alternate-namespace). ALL THREE RED → PASS; any non-RED → emit `BLOCKED_OPERATOR_ACTION_DETECTED`. |
| **D4** | Heterogeneous-reviewer (Claude + Codex) discipline now empirically validated under load — should be in Charter v0 alongside §"Guardrail substrate" | HIGH | Charter v0 (§10.7) | Add Charter §13: "Review discipline" — quotes Deviation #8 §C4 evidence; states heterogeneous-reviewer chain (Subagent Verification + Codex adversarial) REQUIRED for any pre-Apply mutation touching production. Charter section count becomes **13** (was 12 per §10.7). |
| **D5** | `ignoreUnknownValues:true` silent-drop class — Krez metadata camelCase + recording_file_id typo are both instances. Pre-flight gate doesn't check for column-name-write vs schema-column-name mismatches | HIGH | §10.2 Receipt #4 (BQ insertAll dry-run) | Expand Receipt #4: BQ `insertAll` dry-run must verify NOT ONLY no NULL-constraint violations but ALSO that ALL written column names match destination schema EXACTLY (`bq show <table>` schema fingerprint matches workflow-written field name set). Surface false-success via `ignoreUnknownValues:true` is the silent-drop class. |
| **D6** | Slack callback contract (action_id `promote_client_fulfillment` NOT `promote_client`; value plain-string NOT JSON blob) is now empirically validated but not captured in Receipt #6 | HIGH | §10.2 Receipt #6 | Tighten Receipt #6 (Slack button callback): explicit checks on (a) action_id matches WF-11b-Commands allowlist exactly (no near-misses), (b) value field is plain-string format not JSON blob, (c) signature verification round-trips. |
| **D7** | Phase 10 G-A (Stage 2 ratification clean) implicitly assumes Stage 1 happened. Handoff confirms Stage 1 status UNVERIFIED. Round 5 matched_direct still pending — was a precondition for Stage 1b per CLAUDE.md line 138 | MEDIUM | §10.1 G-A trigger | Amend G-A criteria: add explicit precondition checks before G-A can be considered triggered: (1) Stage 1 huddle outcome documented in alignment plan §Stage 1 sign-off; (2) Round 5 `matched_direct` empirical fire observed in production (1 row with `routingReason='matched_direct'`); (3) HB-1/HB-2 Phase-3 timing/HB-3 acknowledgments from Ramona on record. |
| **D8** | Stage 1 huddle outcome NOT confirmed in handoff. Phase 10 sequencing in §10.6 has Mon 2026-05-11 marked [DO NOT DISTURB] but provides no confirmation step | MEDIUM | §10.6 sequencing | Add Day-1 verification step: "Verify Mon 2026-05-11 huddle outcome by reading Slack `#single-brain-ops-alerts` or alignment plan §Stage 1 for ack updates. If outcome unverified, slip Day-4/5 (Stage 2 pre-ratification gate) until Stage 1 ack lands." |
| **D9** | `reports/i-ll-be-attaching-you-sequential-meerkat.md`, `docs/Sentra World Model/`, `PLAN.layer2v1.md` are UNTRACKED per handoff §What's Uncommitted. Phase 10 assumes meerkat plan at canonical location | LOW (action item) | n/a | Operator action: commit meerkat plan + Sentra docs per CLAUDE.md per-file commit discipline before next session boundary. `PLAN.layer2v1.md` can be deleted after operator confirms Layer-2 v1 plan intact in `reports/here-s-a-thread-that-streamed-wreath.md`. |
| **D10** | Surface_Manager_v0.md brief (per §10.10) is forward-looking; PM-Review promote flow has now been production-validated end-to-end (Patricia/Ramona Promote 2026-05-11T15:43:08Z) | LOW (cosmetic) | §10.10 / W1.5 | Surface_Manager_v0 brief §Current-usable-substrate can now cite the 2026-05-11 end-to-end Promote validation as the canonical pattern reference (audit JSON: `wf11-node14a-recovery-postpromote-verification-2026-05-11.json`). |
| **D11** | Recovery-style `source_workflow` values are now a pattern (`WF-11-Recovery-Node14aDeadend-2026-05-11`, `WF-11b-Promote-Recovery-Krez`) but not captured in `exception_registry` schema or its event_type enum | MEDIUM | §10.15 exception_registry + §10.5 W2.6 | Amend §10.15: add convention note — recovery workflows write `source_workflow` in `conference_ledger` with `WF-XX-Recovery-<bug-id>-<YYYY-MM-DD>` format; `exception_registry` rows linked via `recovery_workflow_id` foreign key. Krez backfill (5 rows from Deviation #7) + Node 14a backfill (2 rows from Deviation #8) seed the registry with two distinct recovery-class fixtures. |
| **D12** | The 10 wf11-node14a-* audit JSONs are a complete silent-drop-bug forensic chain. Phase 10 §10.7 fixture library cites only V-6 + F-7 + Krez seed | MEDIUM | §10.8 + W1.2 fixture library | Expand fixture library to include `silent-drop-bug` class with the 10 Node 14a JSONs as canonical fixtures. Pattern: investigation → fix → recovery-build → recovery-fire → chat.update (operator-visible state mutation) → source-patch (template repair) → readonly-probe → BQ-backfill (column-name-typo remediation) → omnibus → post-Promote verification. |
| **D13** | 9-step SDD pattern (Subagent-Driven Development: implementer → spec reviewer → code quality reviewer → re-dispatch on findings → final review) successfully closed 4 MAJOR/CRITICAL findings; not in Phase 10 | LOW (process) | Charter v0 | Optional Charter §"Development discipline" — SDD as canonical multi-step review process for any mutation-class work. Not blocking Wave 1. |

### 11.3 — Phase 10 amendments (concrete diffs)

The following amendments resolve drift items D1, D3, D4, D5, D6, D7, D8, D11. D2 + D9 + D10 + D12 + D13 are documentation/operational follow-ups that don't require Phase 10 edits.

#### A11.3.1 — §10.11 `action_type` enum framing (D1)

> **Was**: `BUG_SILENT_FAILURE` (Node + symptom in `provenance` JSON) — implicitly framed around Node 14 latent bug.
>
> **Now**: `BUG_SILENT_FAILURE` (Node + symptom in `provenance` JSON) — forward-looking class for unaudited silent failures. **Historical exemplar**: Node 14a-IF FALSE dead-end bug (closed 2026-05-11 via commit `83a40cc`). The exemplar is preserved as a fixture in `active/verification/wf11-node14a-*.json` but the bug itself is no longer latent. Future use of this enum value cites the new Node + symptom that surfaces.

#### A11.3.2 — §10.2 Receipt list (D3, D5, D6)

The pre-flight gate now has **9 receipts** (was 8):

- **Receipt #0** (Layer-2 v1 soak) — unchanged per §10.2.
- **Receipt #1** ($vars actual read) — unchanged.
- **Receipt #2** (Credential smoke / token-vs-key shape) — unchanged.
- **Receipt #3** (BQ `tables.get` against target table) — unchanged.
- **Receipt #4** (BQ `insertAll` dry-run) — **AMENDED** per D5: must also verify schema-fingerprint match (every workflow-written field name appears in `bq show <table>` column list; `ignoreUnknownValues:true` silently-drops if a column name typo is present, so the gate must EXPLICITLY enumerate written columns and verify each exists).
- **Receipt #5** (Pinecone fetch+upsert+delete cycle) — unchanged.
- **Receipt #6** (Slack button callback round-trip) — **AMENDED** per D6: must explicitly verify (a) `action_id` matches WF-11b-Commands allowlist EXACTLY, (b) `value` field is plain-string format (not JSON blob), (c) Slack signature verification round-trips clean.
- **Receipt #7** (Downstream consumer dry-run) — unchanged (Krez camelCase contract).
- **Receipt #8** (RED-on-mutation 3-probe) — **NEW per D3**: before emitting PASS for a workflow change that touches operator-visible state (Slack DMs, Pinecone records, BQ rows), run P1 (downstream-consumer execution history filtered by affected record_ids, time range = `[fire_timestamp, now]`) + P2 (canonical promoted-state store query) + P3 (alternate-namespace state query). ALL THREE must be RED (no completed operator action). Any non-RED → emit `BLOCKED_OPERATOR_ACTION_DETECTED` instead of PASS. Cites `feedback_red_on_mutation_preflight.md` as canonical reference.

#### A11.3.3 — Charter v0 section count → 13 (D4)

§10.7 amended: Charter v0 has **13 sections** (was 12). New section 13:

13. **Review discipline** — heterogeneous-reviewer chain (Subagent Verification = Claude reviewer + Codex adversarial via `mcp__validate-plans-and-brainstorm-ideas__codex`) REQUIRED for any pre-Apply mutation touching production. Cites Deviation #8 §C4 evidence: Codex inverted Claude R2 (array→CSV) that would have broken DSAR Art. 17 erasure; Codex surfaced 3 net-new CRITICALs Claude missed; live-SELECT probe surfaced 4th MAJOR all reviewers missed. Different bug-class coverage. Cost ~10-30 min per mutation gate; ROI = at least one Deviation #8-class incident avoided.

#### A11.3.4 — §10.1 G-A trigger criteria (D7)

> **Was**: G-A triggered when "Wed 2026-05-13 Stage-2 ratification meeting concludes."
>
> **Now**: G-A triggered when ALL of:
> 1. Stage 1 huddle outcome documented in `reports/head-of-operations-is-gleaming-globe.md` §Stage 1 sign-off (HB-1, HB-2 Phase-3 timing, HB-3, F-4 Sales SOP acks from Ramona on record)
> 2. Round 5 `matched_direct` empirical fire observed in production (`SELECT COUNT(*) FROM conference_ledger WHERE routingReason = 'matched_direct' AND created_at > '2026-05-11T00:00Z'` ≥ 1)
> 3. Stage 2 ratification meeting concluded clean with Patricia + Ramona explicit ack
>
> Block-state if (1) or (2) missing: G-A blocked; investigate. Block-state if (3) missing: meeting not yet held.

#### A11.3.5 — §10.6 sequencing Day-1 verification step (D8)

> **Inserted between Day 0 and Day 1-3 of §10.6**:
>
> ```
> Day 0.5 (immediately after Phase 11 lands)
>   → Verify Stage 1 huddle outcome (Mon 2026-05-11) by:
>     - Reading Slack #single-brain-ops-alerts thread for ack updates
>     - Reading reports/head-of-operations-is-gleaming-globe.md §Stage 1 sign-off
>     - If outcome unverified by Tue 2026-05-12 EOD PT, slip Day-4/5 (Stage 2 pre-ratification gate) until ack lands
>   → Confirm Round 5 matched_direct status (per Deviation #8 §C2):
>     - n8n_executions on WF-11 (workflowId IVkTrwmXcpuGDu6J) filtered for routingReason='matched_direct'
>     - If 0 organic fires, Tier 3 gate (G-A criterion 2) remains open
> ```

#### A11.3.6 — §10.15 `exception_registry` convention (D11)

> Convention note added to §10.15: recovery workflows write `source_workflow` in `conference_ledger` with format `WF-XX-Recovery-<bug-id>-<YYYY-MM-DD>` (examples: `WF-11-Recovery-Node14aDeadend-2026-05-11`, `WF-11b-Promote-Recovery-Krez-2026-05-07`). `exception_registry` rows linked to recovery executions via `recovery_workflow_id` foreign key (n8n workflow ID + exec ID).
>
> Backfill scope expands: Wave 2.6 originally seeded 5 Krez rows (Deviation #7); now adds 2 Node 14a recovery rows (Deviation #8) for a total of **≥7 backfill rows** at W2.6 acceptance. Each row references its forensic audit JSON via `source_artifact_ref`.

### 11.4 — Updated state of Phase 10 gates (post-handoff reality)

| Gate | Phase 10 criterion | Current state (post-handoff) | Block? |
|------|--------------------|------------------------------|--------|
| **G-A** Stage 2 ratification clean | Wed 2026-05-13 meeting concludes clean | Unverified Stage 1 + pending Round 5 + meeting not scheduled in handoff | **BLOCKED** pending Stage 1 verification |
| **G-B** Layer-2 v1 apply clean | Thu 2026-05-14 apply exec returns 200 + no rollback | Depends on G-A which is blocked | Cascading block |
| **G-C** Receipt #0 satisfied | 120 business-hours post G-B + 10 fires + canary PASS | Depends on G-B | Cascading block |

**Net impact**: Wave 2 calendar in §10.6 is OPTIMISTIC. Realistic earliest Wave 2 start = Wed 2026-05-20 only IF Stage 1 verified + Round 5 fires + Stage 2 meeting held by Wed 2026-05-13. If any slip, Wave 2 slips proportionally. Wave 1 (documentation-only) UNAFFECTED — can proceed in parallel with Stage 1 verification.

### 11.5 — Action items surfaced by drift alignment

| # | Action | Owner | Effort | Blocking? |
|---|--------|-------|--------|-----------|
| 1 | Verify Mon 2026-05-11 Stage 1 huddle outcome (Ramona acks of HB-1/HB-2/HB-3/F-4 + RQ-1 answer) | Josh | ~10 min reading Slack + alignment plan §Stage 1 | Yes — gates G-A |
| 2 | Confirm Round 5 `matched_direct` empirical fire status (n8n_executions filter on WF-11 for routingReason='matched_direct') | Josh | ~5 min n8n MCP query | Yes — gates G-A criterion 2 |
| 3 | Triage untracked items per handoff §What's Uncommitted: commit `reports/i-ll-be-attaching-you-sequential-meerkat.md` + `docs/Sentra World Model/` per CLAUDE.md per-file commit discipline. Delete `PLAN.layer2v1.md` after operator confirms Layer-2 v1 plan intact in `reports/here-s-a-thread-that-streamed-wreath.md` | Josh | ~10 min | No — but unblocks "canonical plan" status for next session |
| 4 | Update tracker: add entries for the 13 drift items NOT requiring Phase 10 edits (D2, D9, D10, D12, D13) — each gets a tracker row with owner + status + next_review_date + escalation_rule per §10.9 schema | Josh | ~15 min when tracker (W1.4) is drafted | No |
| 5 | Update Surface_Manager_v0.md draft (when W1.5 ships) to cite 2026-05-11 end-to-end Promote validation as canonical pattern reference | Josh | included in W1.5 effort | No |
| 6 | Update `feedback_red_on_mutation_preflight.md` memory entry pointer in Phase 10 §10.2 Receipt #8 spec when W1.2 is drafted | Josh | included in W1.2 effort | No |

### 11.6 — What the handoff did NOT change in Phase 10

For audit trail clarity, the following Phase 10 elements are UNCHANGED post-handoff:

- D1-D9 path-selection decisions
- G1-G7 doc-anchored deltas (G1 state_transitions, G2 lens_decisions, G3 enum split, G4 exception_registry rename, G5 trust matrix, G6 guardrail substrate, G7 trigger federation)
- T1-T7 cross-plan tensions (T1 5-day soak, T2 Receipt #0, T4 drift detection deferred, T5 PM-in-loop W3-aligned, T6 data-driven trigger unblock)
- GR3-1 strategic_decision_lineage tracker entry, GR3-2 Learning posture Phase-3+
- N1 4-pillar mapping + N2 substrate scope boundary
- W2.1-W2.7 milestone STOP conditions + rollback procedures (R-W2.1 through R-W2.6)
- §10.12 state_transitions schema (HIGH-4 fix), §10.13 latency semantics (HIGH-3 fix), §10.14 lens_decisions schema + reconciliation (HIGH-5 fix), §10.15 exception_registry schema + idempotency_key (HIGH-4 pattern)
- 15 initial tracker entries per §10.16
- 17 acceptance tests per §10.17

The handoff added forward state (closed bug, new fixtures, canonicalized pattern, validated discipline) — it did not invalidate any locked architectural decision.

---

*Phase 11 supersedes Phase 10 ONLY where explicitly amended (§11.3.1 through §11.3.6). All other Phase 10 content stands. Phase 10 remains the canonical executable spine; Phase 11 is the drift-alignment overlay.*

End of Phase 11 drift alignment.

---

## Phase 12: Action item configuration (2026-05-12, post-handoff Phase 11 follow-up)

Following Phase 11's three immediate action items (Stage 1 huddle verification / Round 5 matched_direct status / untracked items triage), each was configured for programmatic verification so drift doesn't keep accumulating across sessions.

### 12.1 — Action #2 configuration: Round 5 matched_direct alert in /sb-eow (✅ DONE)

Commit [4777632] — [.claude/skills/sb-eow/SKILL.md](.claude/skills/sb-eow/SKILL.md) Step 2.10 + new Scorecard row. Probes WF-11 (`IVkTrwmXcpuGDu6J`) execs weekly for `routingReason: 'matched_direct'`; emits `🎉 First organic fire` callout on 0→≥1 transition; auto-flags Deviation #8 §C2 closure action + Phase 10 G-A criterion 2 SATISFIED. Next `/sb-eow` Friday emits first cumulative count.

### 12.2 — Action #3 configuration: untracked items via .gitignore (✅ DONE)

Commit [594ad9a] — added `.claude/claudex/` + `.vscode/extensions.json` to [.gitignore](.gitignore). `.claude-code-security-review` discovered to be a **gitlink (mode 160000) WITHOUT `.gitmodules` registration** — pre-existing operator artifact; not in scope of today's triage. Set local-only `git config submodule.claude-code-security-review.ignore=untracked` as soft suppression (works only for registered submodules; persists `?` indicator for this informal case).

**Carry-forward decision** for operator: `.claude-code-security-review` needs explicit handling in a future session — either `git rm --cached .claude-code-security-review` (drop the gitlink; .gitignore takes over) OR `git submodule add` formal registration. Surfaced as tracker entry below.

### 12.3 — Action #1 configuration: Slack-bridge fallback (paste-and-commit pattern)

**Why fallback was needed**: Slack MCP connector authenticated successfully at **claude.ai web app** surface, but the tools (Search public messages, Read channel messages, etc.) are NOT injected into this **Claude Code CLI** session's MCP runtime. The two surfaces are sibling environments, not the same environment. ToolSearch for `claude_ai_Slack` returned "No matching deferred tools" after the auth-flow tools dropped post-connection.

**Configuration locked**: operator-pastes-evidence + I-commit-diff. Per-checkbox ack provenance preserved via Slack-permalink + verbatim quote.

#### 12.3.1 — Paste-and-commit template

Operator pastes evidence in this format (one entry per Stage-1 checkbox that has an ack):

```
HB-1 (parent folder ID preservation):
- permalink: https://chiefaiofficer.slack.com/archives/C0XXXX/p1715XXXXXX
- author: ramona@chiefaiofficer.com
- timestamp: 2026-05-11T<HH:MM>Z
- quote: "<verbatim Slack message>"
- acks: HB-1 fully | partial (specify what's not covered) | counterproposal (specify)
```

Repeat for: HB-2 Phase-3 timing, HB-3 DWD probe, F-4 Sales SOP, Q3 lock-or-update, RQ-1 teams@-tree timeline, RQ-2 through RQ-6.

Items without ack evidence are marked `Stage 1 slipped — re-huddle needed for: <list>` in the alignment plan with date for re-huddle.

#### 12.3.2 — Commit shape (per checkbox)

For each ack received, I produce a separate commit per CLAUDE.md per-file commit discipline:

- **File modified**: `reports/head-of-operations-is-gleaming-globe.md`
- **Diff**: flip `- [ ]` → `- [x]` on the specific Stage-1 checkbox line, AND append an inline evidence-comment immediately under the checkbox:
  ```
  - [x] Ramona acks **HB-1** ...
        <!-- ack: ramona@ 2026-05-11T<HH:MM>Z — Slack permalink: https://... -->
        <!-- quote: "..." -->
  ```
- **Commit message**: `docs(alignment): Stage 1 ack — HB-1 confirmed by Ramona 2026-05-11`
- **Per-checkbox provenance**: each commit references one Slack permalink + one checkbox flip; no bundling

For slipped items, a separate commit per slipped checkbox:

- **Diff**: leave `- [ ]` unchecked, append inline `<!-- slipped: re-huddle scheduled YYYY-MM-DD -->`
- **Commit message**: `docs(alignment): Stage 1 slipped — HB-2 timing needs re-huddle 2026-05-XX`

#### 12.3.3 — Acceptance for Stage 1 closure (Phase 10 G-A criterion 1)

G-A criterion 1 (per Phase 11 §11.3.4) considered SATISFIED when:

- Alignment plan §Stage 1 sign-off has ≥5 of 7 checkboxes flipped to `- [x]` with inline evidence-comments
- The 2 remaining unchecked are either (a) explicitly acked as deferred via the slipped-commit pattern with re-huddle date, OR (b) operator confirms verbally they're acceptable to defer
- This file (`reports/i-ll-be-attaching-you-sequential-meerkat.md`) gets a §12.4 update noting G-A criterion 1 status flipped to SATISFIED

Until then, G-A blocks G-B (Layer-2 v1 apply Thu 2026-05-14) per Phase 11 §11.3.4.

### 12.4 — G-A status (live tracker)

| Criterion | Status | Evidence | Last update |
|-----------|--------|----------|-------------|
| (1) Stage 1 huddle outcome documented | ✅ **SATISFIED via operator-authority override** (Deviation #9) | 7/7 Stage-1 checkboxes flipped with inline operator-authority evidence-comments on 2026-05-13; commits `c5c56f4` (HB-1), `89ac391` (HB-2 timing), `0e4ea49` (HB-3), `2965aaf` (F-4), `aa0b222` (Q3), `8415f7d` (RQ-1), `9ac1431` (RQ-2-6), `a894ec7` (action-items routing); SOP Deviation #9 commit `4e19db5` | 2026-05-13 |
| (2) Round 5 matched_direct empirical fire | ✅ **SATISFIED via repeat induced-test PASS** | Organic Krez fast-path did NOT pass (`active/verification/round5-organic-krez-check-2026-05-27.json`). Controlled repeat induced test PASSED in WF-11 exec `71889` at `2026-05-27T20:30:05Z`: Node 13 emitted `routingReason: "matched_direct"` for `josh@humanintheloop.ph`; BQ row builder emitted `processing_status: "ghl_matched"`. Temp registry row cleanup complete via `active/verification/round5-humanintheloop-cleanup-2026-05-28.json`. | 2026-05-28 |
| (3) Stage 2 ratification meeting clean | ✅ **SATISFIED via operator-authority override** (Deviation #10) | Operator-authority closure 2026-05-15 ~02:30 PKT via verbatim attestation *"Consider Mon Stage 2 Approved. We have full authority for any approval ratification meeting."* PRE-RATIFICATION GATE empirically satisfied via commit `c371a0f` (cites `fb598bf` + 2026-05-07 claudex Round 1+2 amendments → File B = 8 ALTERs post-amendment); Stage 2 pre-ratification gate script `scripts/stage2-pre-ratification-gate.sh` available for pre-G-B technical-correctness re-verification; SOP Deviation #10 commit `248b00b` | 2026-05-15 |
| **G-B** Layer-2 v1 apply clean | ⏸ **SLIPPED — NOT_APPLIED on Thu 2026-05-14** — empirical BQ INFORMATION_SCHEMA probe at 2026-05-14T10:52:42Z confirms zero of the 5 Layer-2 v1 columns (`match_method`, `match_confidence`, `alias_age_days`, `routing_alternatives`, `matched_alias_key`) exist in `single_brain_audit.conference_ledger`. Table has 20 columns (Phase-1 baseline + Round-5 `recording_file_id` only). | One-shot probe workflow `xqBFGZMxfBkvh4M9` cloned from `HCzIDsDc6gW9Q2AK` (Round5-BQLookup-Probe SA-JWT scaffold); read-only `bigquery.readonly` scope; full audit JSON at `active/verification/gb-verify-layer2v1-columns-2026-05-14.json` | 2026-05-14 |

**G-A overall status**: ✅ **SATISFIED — 3/3 SATISFIED** — criterion (1) ✅ SATISFIED via Deviation #9; criterion (3) ✅ SATISFIED via Deviation #10 (operator-authority override 2026-05-15); criterion (2) ✅ SATISFIED via WF-11 exec `71889` repeat induced-test PASS (`routingReason: "matched_direct"`, `processing_status: "ghl_matched"`, evidence receipts under `active/verification/round5-humanintheloop-*.json`). Historical note: the G-B Layer-2 v1 apply is already ✅ COMPLETE 2026-05-24 per `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json`; the Round 5 closure now removes the stale G-A blocker from downstream A3/A4 planning surfaces.

**Next stakeholder slot**: per handoff §Next Session Should Focus On item 5 + alignment plan §Fallback line 398, reschedule Stage 2 to Mon 2026-05-18 (or earlier per stakeholder availability). G-B Layer-2 v1 apply target slips from Thu 2026-05-14 → Thu 2026-05-21 if Mon 2026-05-18 ratification holds (5-business-day buffer between ratification and apply).

**G-B cascading impact**: each business day of G-B slip pushes G-C (120-business-hour soak gate) end by one business day. Original Wave 2 W2.1 first-soak-clear target ≈ end of next business week; revised target ≥ Fri 2026-05-22 (or later) assuming Mon 2026-05-18 ratification + Thu 2026-05-21 apply + 5-day soak.

### 12.5 — New tracker entries (per §10.9 schema)

Adding to `docs/SingleBrain_DecisionActionTracker.md` (when W1.4 ships) OR to a Phase-12 standalone tracker section once that work begins:

- **id**: `gitlink-claude-code-security-review-resolve`
- **title**: Decide on `.claude-code-security-review` gitlink — drop via `git rm --cached` OR formally register as submodule
- **deferral_reason**: pre-existing gitlink without `.gitmodules` registration; not in scope of Phase 11 §What's Uncommitted triage
- **unblock_gate**: operator decision (next dev session OR when submodule actually used)
- **owner**: josh
- **status**: pending
- **next_review_date**: 2026-05-26 (bi-weekly Mon)
- **escalation_rule**: auto-alert #single-brain-ops-alerts if next_review_date passes without status change

### 12.6 — What this Phase enables

With Actions #2 and #3 configured + Action #1 fallback ready:

- ✅ Wave 1 documentation work (W1.1 Charter / W1.2 pre-flight gate / W1.3 skill / W1.4 tracker / W1.5 surface briefs / W1.6 doc patches) can proceed in parallel with operator's Slack ack paste
- ✅ Friday 2026-05-15 `/sb-eow` will emit first cumulative Round 5 count — if first organic fire happened this week, EOW callout auto-closes Deviation #8 §C2 + flips G-A criterion 2 to SATISFIED
- ✅ Future handoffs won't keep re-flagging `.claude/claudex/` + `.vscode/extensions.json` as untracked — drift loop closed at gitignore level

---

*Phase 12 configures Phase 11's action items for programmatic / paste-bridge verification. Phase 11 remains the drift-alignment overlay over Phase 10's canonical executable spine.*

End of Phase 12 action-item configuration.

---

## Phase 13: Wave 1 execution — W1.1 + W1.4 in parallel via encapsulated sub-agents (PLAN)

### Context

User-directed execution of two Wave-1 deliverables in parallel via sub-agent encapsulation, both fully spec'd in Phase 10 / 11 / 12:

- **W1.1 — Charter v0** at `docs/SingleBrain_Substrate_Charter_v0.md`. 13 sections per §10.7 (original 12) + §11.3.3 amendment (new §13 "Review discipline"). Most-foundational Wave-1 deliverable — every other artifact references it.
- **W1.4 — Decision-Action Tracker** at `docs/SingleBrain_DecisionActionTracker.md`. Schema per §10.9 (post-Codex Round 1 fix) + initial 16 rows per §10.16 (15 rows) + §12.5 (1 added: `gitlink-claude-code-security-review-resolve`).

These two have **no inter-dependency** — they can be drafted simultaneously. Parallelism cuts wall-clock ~50%.

### Why sub-agents (encapsulation rationale)

Context-budget protection: each deliverable references different Sentra-doc citations + different Phase-10/11/12 sections. Inlining both contexts into the main thread would burn ~30k tokens; encapsulating each in a sub-agent keeps main-thread context lean for the verification + commit-orchestration that follows.

Each sub-agent:
- Receives only the spec sections it needs (verbatim quotes)
- Gets explicit forbidden-actions list (no commits, no touching other deliverables, no modifying the plan file)
- Returns confirmation + acceptance-check evidence

Main thread (Claude Opus 4.7) verifies + orchestrates commits in series.

### 13.1 — Sub-agent A: Charter v0 author (general-purpose)

**Output file**: `docs/SingleBrain_Substrate_Charter_v0.md`

**Acceptance criteria**:
1. Exactly 13 numbered sections in the order specified in §10.7 + §11.3.3 (matrix / 4-pillar / interface philosophy / 7-question trust / guardrail substrate / trigger federation / trigger philosophy / precedent ledger framing / lens layer placement audit / substrate scope boundary / learning posture / references / review discipline)
2. Each section ≤ 1 page (~600 words max)
3. References SB primitives by exact filename and BQ table/column name (no hand-waving)
4. Quotes Sentra docs (W1-W6) verbatim where cited; cites passage-line locations from `docs/Sentra World Model/*.docx`
5. Header block with: file purpose, supersedes-relationship (none — this is v0), authoritative source (plan §10.7 + §11.3.3), date 2026-05-12
6. Inline references to Phase 10 / 11 amendments where each section is anchored
7. No new architectural decisions (the Charter codifies what's already locked; doesn't introduce new framing)

**Prompt context the sub-agent receives**:
- Full Phase 10 §10.7 (the 12-section canonical list) verbatim
- Full Phase 11 §11.3.3 (the §13 amendment) verbatim
- Pointer to the 6 committed Sentra-doc commits (c2debb5, bc75e39, 524ad4b, 80a1369, 547d4a9, 9cda94f) with the W-number → essay mapping
- Pointer to Phase 10 §10.11 (action_type enum), §10.12 (state_transitions), §10.13 (latency semantics), §10.14 (lens_decisions), §10.15 (exception_registry) for cross-references the Charter will make
- Forbidden actions list

**Tool surface**: Read, Glob, Grep, Write, Bash (for docx extraction if needed via python-docx — but Sentra-doc summaries are already in the plan file so probably unnecessary)

### 13.2 — Sub-agent B: Decision-Action Tracker author (general-purpose)

**Output file**: `docs/SingleBrain_DecisionActionTracker.md`

**Acceptance criteria**:
1. Header block with: file purpose, ownership convention, review-cadence rule (bi-weekly Mon via `/sb-eow`), schema definition table
2. Schema table reproducing §10.9 verbatim (11 columns: id, title, originating_plan, deferral_reason, unblock_gate, owner [REQUIRED named], status [ENUM], next_review_date [DATE], escalation_rule [STRING], sentra_anchor [optional], last_review_at [optional])
3. ≥16 initial rows per §10.16 (15 rows) + §12.5 (1 added):
   1. fix-b-wf11b-camelcase-fallback
   2. fix-c-bq-audit-error-normalization
   3. m4-raw-events-pinecone-namespace
   4. m6-changelog-mv-slack-callback
   5. m7-contradiction-detection-job
   6. m13-emergent-pattern-sop
   7. m14-runtime-drift-gate
   8. y-wave-3-lens-migration
   9. y-wave-4-surfaces-implementation
   10. drift-detection-runtime
   11. event-driven-wake-up
   12. strategic-decision-lineage
   13. learning-agent-row8
   14. individual-outward-substrate-expansion
   15. triggers-registry-unification
   16. gitlink-claude-code-security-review-resolve (per §12.5)
4. Every row has all 9 required columns populated; no `TBD` owners (defaults to `josh`)
5. `next_review_date` set to first Monday after 2026-05-12 → 2026-05-18 for initial rows
6. `escalation_rule` defaults to `"auto-alert #single-brain-ops-alerts if next_review_date passes without status change"`
7. Footer notes: enforcement mechanism cross-link to `/sb-eow` skill (the bi-weekly review automation), governance owner (josh)
8. No new tracker entries beyond the 16 listed (those are operator-decided, not Claude-derived)

**Prompt context the sub-agent receives**:
- Full Phase 10 §10.9 (schema) verbatim
- Full Phase 10 §10.16 (15 initial entries) verbatim
- Full Phase 12 §12.5 (16th entry) verbatim
- Phase 11 §11.3.6 (which references this tracker for exception_registry naming convention — informational only)
- Forbidden actions list

**Tool surface**: Read, Glob, Grep, Write

### 13.3 — Parallel dispatch pattern (main thread)

Single message, two `Agent` tool calls (`subagent_type: "general-purpose"`):

```
parallel:
  Agent A → drafts Charter v0
  Agent B → drafts Decision-Action Tracker
```

Both return ~5-10 minutes later. Main thread (Opus 4.7) then:

1. Reads `docs/SingleBrain_Substrate_Charter_v0.md` end-to-end; verifies 13 sections, each ≤1 page, citations grounded
2. Reads `docs/SingleBrain_DecisionActionTracker.md` end-to-end; verifies schema header + 16 rows + all 9 required columns populated
3. Cross-checks Charter §8 ("Precedent ledger framing") + §11 ("Learning posture") for consistency with Tracker entry `learning-agent-row8`
4. If any acceptance criterion fails: surface to operator with delta; offer revision OR re-dispatch sub-agent
5. If all pass: surface to operator with per-file commit messages drafted (CLAUDE.md per-file commit discipline = 2 commits, one per file)
6. Operator approves → main thread commits both files in series

### 13.4 — Forbidden actions (every sub-agent receives this list verbatim)

- **DO NOT** commit anything to git. Main thread orchestrates commits after verification.
- **DO NOT** modify the plan file (`reports/i-ll-be-attaching-you-sequential-meerkat.md`). It is the source-of-truth and must not be mutated by execution.
- **DO NOT** touch any other Wave-1 deliverable (W1.2 pre-flight gate spec / W1.3 skill / W1.5 surface briefs / W1.6 doc patches). Each is a separate scope.
- **DO NOT** introduce new architectural decisions, frameworks, or terminology beyond what's already locked in Phase 10 / 11 / 12 of the plan.
- **DO NOT** write code beyond pure Markdown + SQL/JSON snippets that are already specified in the plan.
- **DO NOT** invoke external services (n8n MCP, Slack MCP, BigQuery probes, etc.). All needed substance is in the plan file + 6 committed Sentra docs.

### 13.5 — Verification checklist (main thread runs after sub-agents return)

For Charter v0:
- [ ] File exists at `docs/SingleBrain_Substrate_Charter_v0.md`
- [ ] Exactly 13 numbered sections per §10.7 + §11.3.3 order
- [ ] Each section ≤ 1 page (~600 words)
- [ ] All Sentra-doc citations reference real passages from committed `docs/Sentra World Model/*.docx` files
- [ ] Cross-refs to Phase 10 §§10.11-10.15 schemas land on correct schema definitions
- [ ] Header block names supersedes (v0 = no predecessor) + authoritative-source (plan §10.7 + §11.3.3) + date

For Decision-Action Tracker:
- [ ] File exists at `docs/SingleBrain_DecisionActionTracker.md`
- [ ] Schema table matches §10.9 exactly (11 columns, types, REQUIRED flags)
- [ ] ≥16 rows; no row has `TBD` owner; all `next_review_date` ≤ 2026-05-18 for initial rows
- [ ] All 16 tracker ids match §10.16 + §12.5 exactly (no spelling drift)
- [ ] Footer cross-link to `/sb-eow` skill for enforcement
- [ ] No tracker entries beyond the 16 listed (sub-agent didn't invent new ones)

### 13.6 — What this Phase does NOT do

- Does not commit either file (operator confirmation required first; per CLAUDE.md "only commit when requested")
- Does not start W1.2 / W1.3 / W1.5 / W1.6 (separate scope, sequential or future parallel batch)
- Does not modify the plan file beyond Phase 13's own definition
- Does not invoke claudex / co-validate / heterogeneous-reviewer chain on the two output files (those are deferred to W1.2 pre-flight gate exercise on the first apply-class change)

### 13.7 — Expected execution flow (post-ExitPlanMode)

```
Day 0 (2026-05-12 ~01:20 PKT, current):
  main thread → ExitPlanMode (gives execution authority)
  main thread → spawns Agent A + Agent B in parallel single message
  ~5-10 min wall-clock → both agents return
  main thread → reads both output files
  main thread → runs §13.5 verification checklist
  if any fail: main thread → surface delta to operator; revision loop
  if all pass: main thread → surface verification report + propose 2 commits
  operator → approves commits OR requests edits
  main thread → executes 2 per-file commits (per CLAUDE.md discipline)
  Wave 1: 2 of 6 deliverables landed; next batch (W1.2 + W1.3 + W1.5 + W1.6) per-operator-direction
```

### 13.8 — Acceptance for Phase 13 closure

Phase 13 considered closed when:
- ✅ Both Charter v0 and Decision-Action Tracker exist at canonical paths
- ✅ §13.5 verification checklist passes for both files
- ✅ Two commits land per CLAUDE.md per-file discipline (separate commits for `docs/SingleBrain_Substrate_Charter_v0.md` + `docs/SingleBrain_DecisionActionTracker.md`)
- ✅ Plan file (this file) gets a §13.9 update noting Phase 13 status flipped to CLOSED with commit SHAs

### 13.9 — Phase 13 closure status

✅ **CLOSED** — Wave 1 W1.1 + W1.4 landed 2026-05-12.

| Deliverable | File | Commit | Lines | Words | Verification |
|-------------|------|--------|-------|-------|--------------|
| W1.1 Charter v0 | `docs/SingleBrain_Substrate_Charter_v0.md` | [af9132e](feature/wf-11-meet-recording-sync) | 385 | 4,989 | §13.5 ALL PASS ✅ |
| W1.4 Decision-Action Tracker | `docs/SingleBrain_DecisionActionTracker.md` | [0a38d1a](feature/wf-11-meet-recording-sync) | 279 | 2,260 | §13.5 ALL PASS ✅ |

**Cross-consistency confirmed**: Charter §11 (Learning posture) prerequisites match Tracker `learning-agent-row8` unblock_gate verbatim (4 items: ≥6mo state_transitions + ≥6mo exception_registry + Surface_Agent_v0 operational + dedicated Phase-3 build window). Charter §11 also references Tracker row 12 (`strategic_decision_lineage`) for the lineage-vs-learning distinction. No drift between Charter framing and Tracker entries.

**Sub-agent deviations accepted (documented in commit messages)**:
1. Charter §4 trust matrix synthesized from W1 line 17 + plan's gap distribution (Phase-1 Agent A Section D referenced but not fully reproduced in plan source); main thread verified synthesis aligns with §10.7 row 4 intent.
2. Tracker schema "Required" column rendered as word "Required" instead of ✅ checkmark per CLAUDE.md no-emoji norm. Semantic equivalent.

**Wave 1 progress**: 2 of 6 deliverables landed (W1.1, W1.4). Remaining: W1.2 pre-flight gate spec, W1.3 pre-flight skill, W1.5 4 surface briefs, W1.6 doc patches (PLAN.md + Implementation Plan + CLAUDE.md preamble).

**Wave 1 dependency for next batch**: surface briefs (W1.5) reference Charter §10 (Substrate scope boundary) + §11 (Learning posture) for role-specific framing — those are now landed. Pre-flight gate skill (W1.3) references Tracker entries for "deferred work surfacing" — also landed. W1.2 + W1.3 + W1.5 + W1.6 can fire in next parallel batch.

---

*Phase 13 closed 2026-05-12. Wave 1 progress: 2/6.*

---

## Phase 14: Wave 1 batch 2 closure (W1.2 + W1.3 + W1.5 + W1.6) — Wave 1 COMPLETE (6/6)

### 14.1 — Batch 2 dispatch (parallel sub-agents per Phase 13 pattern)

Four `general-purpose` sub-agents fired in single message:

| Agent | Scope | Tool surface | Wall-clock |
|-------|-------|--------------|------------|
| Agent C | W1.2 gate spec + Krez fixture | Read/Glob/Grep/Bash/Write | ~3.2 min |
| Agent D | W1.3 pre-flight skill | Read/Glob/Grep/Bash/Write | ~2.5 min |
| Agent E | W1.5 four surface briefs | Read/Glob/Grep/Bash/Write | ~1.7 min |
| Agent F | W1.6 three doc patches | Read/Glob/Grep/Edit | ~1.0 min |

Total wall-clock: ~3.2 min (longest-running agent). Sequential would have been ~8.4 min. Parallelism saved ~5 min.

### 14.2 — Files landed (10 commits)

| Commit | File | Purpose |
|--------|------|---------|
| [a215c34] | `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` | W1.2 — 9-receipt gate spec (603 lines) |
| [ca46db5] | `active/verification/fixtures/krez-phase-1-seed.json` | W1.2 — Krez seed fixture (valid JSON, 21 lines) |
| [2277b02] | `.claude/skills/sb-preflight-receipts/SKILL.md` | W1.3 — runnable gate skill (322 lines, 16-step procedure) |
| [fee464e] | `docs/Surface_CEO_v0.md` | W1.5 — CEO surface brief (62 lines, all-classifications read) |
| [7ed3b16] | `docs/Surface_Manager_v0.md` | W1.5 — Manager surface brief (61 lines, 2026-05-11 Promote validation cited) |
| [1fd1148] | `docs/Surface_IC_v0.md` | W1.5 — IC surface brief (61 lines, channel-scoped) |
| [1543d96] | `docs/Surface_Agent_v0.md` | W1.5 — Agent surface brief (61 lines, internal-only / writes-disallowed / G2 motivation cited) |
| [42a9b11] | `PLAN.md` (root) | W1.6.1 — §The Matrix additive (+15 lines, 0 removals) |
| [f39ac58] | `docs/SingleBrain_Implementation_Plan.md` | W1.6.2 — Matrix cell-tag taxonomy appendix (+20 lines) |
| [72c794a] | `CLAUDE.md` | W1.6.3 — Charter preamble in §Single Brain Operations (+2 lines) |

### 14.3 — Verification summary (all PASS)

- **W1.2 gate spec**: 9 receipts numbered #0 through #8 in correct order, each with 6-part section structure (Purpose / Trigger / Check procedure / Verdict states / Output JSON / Failure provenance). §Receipt JSON Schema + §Fixture Library + §Codex Rate-Limit Handling present.
- **W1.2 Krez fixture**: valid JSON (passes `python -m json.tool`); 7 expected metadata fields + 3 regression cases matching spec verbatim.
- **W1.3 skill**: frontmatter has all 6 required fields; body has 8 sections; procedure has exactly 16 numbered steps; cross-refs to Charter §5 + plan §11.3.2 + `feedback_red_on_mutation_preflight.md` memory entry present.
- **W1.5 briefs**: 4 files, each has 7 sections (Role / Current-usable / Future-dependency / Sensitivity envelope / Latency tolerance / Query patterns / Implementation deferral); sensitivity envelopes differentiated correctly (CEO all-classifications, Manager internal+confidential, IC channel-scoped, Agent internal-only); Surface_Manager_v0 cites 2026-05-11 Promote validation; Surface_Agent_v0 frames TOOL-not-delegate per W3 line 84.
- **W1.6 patches**: all 3 files modified additively (0 removals); existing content intact (Implementation Plan closing footer at line 449, CLAUDE.md §n8n MCP Gotchas, PLAN.md §Round 1 Codex Findings all unchanged); each patch references Charter v0 by exact filename.

### 14.4 — Wave 1 status: ✅ COMPLETE (6/6)

| Deliverable | File(s) | Commit | Status |
|-------------|---------|--------|--------|
| W1.1 Charter v0 | `docs/SingleBrain_Substrate_Charter_v0.md` | [af9132e] | ✅ |
| W1.2 Pre-flight gate spec + Krez fixture | `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` + `active/verification/fixtures/krez-phase-1-seed.json` | [a215c34] + [ca46db5] | ✅ |
| W1.3 Pre-flight gate skill | `.claude/skills/sb-preflight-receipts/SKILL.md` | [2277b02] | ✅ |
| W1.4 Decision-Action Tracker | `docs/SingleBrain_DecisionActionTracker.md` | [0a38d1a] | ✅ |
| W1.5 4 surface briefs | `docs/Surface_{CEO,Manager,IC,Agent}_v0.md` | [fee464e] + [7ed3b16] + [1fd1148] + [1543d96] | ✅ |
| W1.6 3 doc patches | `PLAN.md` + `docs/SingleBrain_Implementation_Plan.md` + `CLAUDE.md` | [42a9b11] + [f39ac58] + [72c794a] | ✅ |

**Wave-1.5 chore** (W1.5.1 Boundary Register Row 11) — still PENDING; fires post-Layer-2-v1 apply (Thu 2026-05-14).

**Wave 2** — gated on G-A (Stage 1 huddle verification + Round 5 matched_direct + Stage 2 ratification meeting) per Phase 11 §11.3.4. As of the 2026-05-28 SoT sync, §12.4 says G-A is ✅ SATISFIED 3/3; Round 5 criterion 2 closed via WF-11 exec `71889`.

### 14.5 — Next batch (post-Wave-1)

Per plan §10.5 sequencing, next gates:
- **G-A criterion 1**: ✅ SATISFIED via operator-authority override (Deviation #9)
- **G-A criterion 2**: ✅ SATISFIED via repeat induced-test PASS (WF-11 exec `71889`, 2026-05-27T20:30Z)
- **G-A criterion 3**: ✅ SATISFIED via operator-authority override (Deviation #10)
- **G-B**: ✅ COMPLETE 2026-05-24 per `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json`
- **W1.5.1**: Boundary Register Row 11 (post-G-B)
- **G-C**: Receipt #0 PASS (≥5 business days post-apply, ~Wed 2026-05-20)
- **Wave 2**: 7 milestones W2.1 → W2.7 over week of 2026-05-20

### 14.6 — Phase 14 closure status

✅ **CLOSED** 2026-05-12. Wave 1 documentation work complete. Substrate primitives now have programmatic verification machinery (W1.2 + W1.3 gate), decision provenance (W1.4 tracker), surface-design constraints (W1.5 4 briefs), and canonical organizing axis adopted into root PLAN.md + Implementation Plan + CLAUDE.md (W1.6).

---

*Phase 14 closes Wave 1. Wave 2 awaits G-A clearance.*

---

*Phase 13 plans the parallel execution of W1.1 (Charter v0) + W1.4 (Decision-Action Tracker) via encapsulated sub-agents. Phase 13 is itself execution-ready post-ExitPlanMode.*

End of Phase 13 execution plan.
