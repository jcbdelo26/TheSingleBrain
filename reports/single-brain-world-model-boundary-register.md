# Single Brain × World Models — Boundary Register

**Created**: 2026-04-28 · **Companion artifact**: `single-brain-world-model-boundary-assessment.md` (memo built from this register)
**Source**: [`_transcript_summary_block_world_model.md`](_transcript_summary_block_world_model.md) (talk: "Block Laid Off Half Its Company for AI. AI Can't Do the Job.")
**Plan trail**: `ingest-the-transcript-from-fuzzy-boot.md` (v4 plan)

---

## How to read this register

Each row maps a specific claim from the talk to a specific Single Brain mechanism. **Maturity** matters: `deployed` rows can be verified against live workflow JSON / live BQ / live Pinecone today; `spec` rows reference an approved planning doc; `proposed` rows reference advisory text not yet in an approved spec. Per-row evidence weight varies accordingly — the memo's risk discussion respects this difference.

**Where automation is valid** = the column where the system can correctly automate per the talk's lens. **Where human interpretation is mandatory** = where judgment must stay human. **Current control** = the gate, label, or SOP that exists today (cited with file paths). **Gap** = what's missing per the talk's lens.

---

## Side 1 — Workflow Ingestion (today's primary surface)

### Row 1 — WF-12 SOP-Pattern Classification (`sb_category`)

| Column | Content |
|---|---|
| **Speaker's claim** | §6.4: *"Structured-ontology is blind to emergent relationships — the unnamed pattern that once someone sees it reframes how you understand the business"* |
| **SB mechanism** | WF-12 (`DSp9WdWAKhxAL3gM`), 3-min poll, hardcoded title-regex + organizer-domain checks → `conference_ledger.sb_category` ∈ {`exempt`, `fulfillment`, `operations`} |
| **Maturity** | `deployed` |
| **Where automation is valid** | SOP-explicit categories: legal/HR/exit-interview keywords → `exempt`; GHL-matched client meetings → `fulfillment` |
| **Where human interpretation is mandatory** | Novel topic types not in the pattern list; topic-based vs attendee-based classification (per memory entry: client/internal decided by *topic* not attendee composition) |
| **Current control** | PM Review Promote Gate catches mistags before promotion ([`SingleBrain_Handoff_2026_04_15.md:80`](../docs/SingleBrain_Handoff_2026_04_15.md#L80) confirms binding gate) |
| **Gap** | No proactive discovery process for emergent patterns. AI Council recurring meeting was discovered REACTIVELY after 4 duplicate Slack alerts in one morning ([`SingleBrain_SOP_Deviations.md`](../docs/SingleBrain_SOP_Deviations.md) Deviation #2). Closes only after a human notices and hand-fixes. |
| **Cross-link (utterance-scale extension, 2026-05-04)** | See **Follow-on J** in [`reports/here-s-a-thread-that-streamed-wreath.md`](here-s-a-thread-that-streamed-wreath.md) for utterance-scale extension of this trap (LLM extraction of decision/commitment/objection/dependency/assumption/open-question/hedge/disagreement/declined-commitment over Gemini Notes); soft-taxonomy + raw-utterance preservation + tagger_version per row + single-LLM-pass re-tagging discipline applies — encoded as binding constraints, not advisory. |

### Row 2 — GHL Client Matching (`client_id`)

| Column | Content |
|---|---|
| **Speaker's claim** | §3.1: *"Semantic retrieval has no structural mechanism to distinguish surfacing from interpreting"* + §10.5: *"the team treated the output the way they treat a director's analysis"* |
| **SB mechanism** | WF-11 Nodes 11/11b/11c — fallback chain `custom_field → email_lookup → folder_path → channel_name`; outputs `client_id`, `match_method`, `match_confidence` ∈ {`high`, `medium`, `low`} |
| **Maturity** | `deployed` |
| **Where automation is valid** | High-confidence exact email matches (`match_method = email_lookup`, `match_confidence = high`) |
| **Where human interpretation is mandatory** | Low/medium-confidence matches; multi-candidate ambiguity; recently-changed contact emails |
| **Current control** | PM Review Promote Gate downstream; `match_confidence` field stored in record metadata |
| **Gap** | `match_method` and `match_confidence` are stored but **not surfaced** to the PM Review DM or the Query Interface response contract. PM acts on matches without seeing the heuristic that produced them. |
| **Status (2026-05-04)** | Gap is being addressed by the v1 plan in [`reports/here-s-a-thread-that-streamed-wreath.md`](here-s-a-thread-that-streamed-wreath.md) — surfaces `match_method` + `match_confidence` + alias attribution + `routing_alternatives` at PM Review DM (Node 18a) AND extends WF-13 query response contract. Plan in flight (post-codex-review fixes folded in 2026-05-04); apply pending v1 schema migration + topology pin. Once applied, this row's **Gap** field becomes historical — leave as-is until apply lands, then update with deployed-state language. |

### Row 3 — Audit-Row `participant_emails`

| Column | Content |
|---|---|
| **Speaker's claim** | §6.3: *"The system stops sending information to certain people because it has drift. Nobody notices. The absence of information is kind of invisible in the noise of the company."* |
| **SB mechanism** | `conference_ledger.participant_emails[]` array; populated from Calendar API at ingest time |
| **Maturity** | `deployed` |
| **Where automation is valid** | Recording observed-attendees-at-time-of-ingest as an audit fact |
| **Where human interpretation is mandatory** | Completeness verification when the row is consumed for compliance (DSAR Art. 17 cascade-delete) |
| **Current control** | Append-only audit ledger; `query_audit` table tracks every read |
| **Gap** | Implicit completeness claim — DSAR cascade-delete treats the list as authoritative. No `participant_emails_source` (calendar_api_at_ingest / organizer_supplied / derived) or `participant_emails_completeness` (confirmed / at_least_n / unknown) field. R7 privacy review is mandatory venue to refine. |

### Row 4 — PM Review Promote Gate (the load-bearing reframe)

| Column | Content |
|---|---|
| **Speaker's claim** | §3.3 / §10.2: *"Managers don't just route information. They edit it. They decide what matters."* + §11 (drift detection unaddressed by speaker) |
| **SB mechanism** | WF-11b-Commands webhook (`NfLSIdqasBabiPWx`) + WF-11b-Promote (`90AxnfJckVb1X2Z1`); Slack DM to PM with `/promote-meeting` or `/reject-meeting` buttons; classify-then-promote pattern. Binding — auto-promote was permanently deleted ([`SingleBrain_Handoff_2026_04_15.md:80`](../docs/SingleBrain_Handoff_2026_04_15.md#L80): "DELETED: WF-11b-Sweep (auto-promote — SOP violation, permanently deleted)") |
| **Maturity** | `deployed` |
| **Where automation is valid** | Routing "needs review" candidates to a single human reviewer; idempotent promotion mechanics (Slack signature verified, 5-min replay guard, length-pre-guard before timingSafeEqual per [`PreLaunch_DriftGate_2026_04_20.md:42-48`](../docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md)) |
| **Where human interpretation is mandatory** | Every promotion decision; explicit topic categorization (`promote_internal` / `promote_client_fulfillment` / `promote_sales_call` / `promote_exception`); reject when in doubt |
| **Current control** | The gate itself — binding, no time-based fallback |
| **Gap** | Doc inconsistency: [`scalable-herding-treehouse.md:82`](../reports/scalable-herding-treehouse.md#L82) and [`.claude/agents/privacy-compliance-checker.md:75`](../.claude/agents/privacy-compliance-checker.md#L75) still describe an obsolete 48h auto-promote. Future agents/reviewers reading those docs will inherit the wrong mental model. **Surfaced for awareness; user authorizes update separately.** |

### Row 5 — Pinecone Top-K Query Response Contract

| Column | Content |
|---|---|
| **Speaker's claim** | §3.1: *"Ranking IS interpretation"* + §10.5: *"treated the output the way they treat a director's analysis"* |
| **SB mechanism** | Query Interface subworkflow returns top-K ∈ {5, 10} from `caio-engagements` namespace by cosine distance. Today bypassed by Slack-bot v1's BQ-deterministic commands (`meetings-with`, `meetings-during`, `last-meeting-with` — see [`metadata-only-consumption-ux.md`](metadata-only-consumption-ux.md) §5.1); only path for Surface C content queries (deferred Phase D+) |
| **Maturity** | `deployed` (Query Interface live since 2026-04-20 per [`PreLaunch_DriftGate_2026_04_20.md`](../docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md)) |
| **Where automation is valid** | Deterministic BQ metadata filters (date, attendee, organizer, category) — no ranking-as-interpretation |
| **Where human interpretation is mandatory** | Semantic search results when relevance is ambiguous; "is this top-K hit really what the user asked about?" |
| **Current control** | Tier labels (CANONICAL / METADATA-ONLY / OUT-OF-SCOPE) per [`metadata-only-consumption-ux.md`](metadata-only-consumption-ux.md) §4.1; Critical Design Rule §4.3 against returning canonical-only results to content-grounded queries that yielded only metadata-only matches |
| **Gap** | No `score`, `match_method`, or `match_confidence` in the response contract today. Phase 2+ agents (Intake, Monitor Phase A, Learning) will inherit unlabeled top-K unless the contract is fixed before they wire up. |
| **Status (2026-05-04)** | Gap is being addressed by the v1 plan in [`reports/here-s-a-thread-that-streamed-wreath.md`](here-s-a-thread-that-streamed-wreath.md) — extends WF-13 per-result-row response shape with `match_method`, `match_confidence`, `alias_age_days`, `matched_alias_key`, `routing_alternatives` (top-2 projection, Drive folder IDs stripped). Plan in flight (post-codex-review fixes folded in 2026-05-04); apply pending v1 schema migration + topology pin. **Personalization-by-role on query response (Chapter-3 form)** is owned by Follow-on J's WF-13 query extension (see plan §Forward Roadmap), NOT by Follow-on E (which substrates Chapter-2 form only). **Note on `score`**: the original Gap text above lists `score` as missing alongside `match_method`/`match_confidence` — but `score` is already present in the existing WF-13 response contract (confirmed by v1 plan response-shape patch which marks it `// existing semantic-search score`). Only `match_method`, `match_confidence`, `alias_age_days`, `matched_alias_key`, and `routing_alternatives` are net-new additions in v1. |

### Row 6 — Static Drift Gate (existing scaffolding the talk doesn't credit)

| Column | Content |
|---|---|
| **Speaker's claim** | §11 (drift detection NOT addressed by speaker, named as the killer) + §6.3 (silent dropout) |
| **SB mechanism** | [`SingleBrain_PreLaunch_DriftGate_2026_04_20.md`](../docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md) — 11 checks (S0-S7, H0-H1, T1a) before transitioning to live monitoring; per-check gate granularity (HALT vs LOG-and-narrow-sign-off) for load-bearing structural correctness |
| **Maturity** | `deployed` (executed 2026-04-20, all 11 GREEN) |
| **Where automation is valid** | Pre-launch + post-major-change structural correctness verification (workflow node counts, code intact, scheduler health, Slack-signature guard live-tested) |
| **Where human interpretation is mandatory** | Gate-granularity decisions (which checks HALT, which LOG); how to respond to FAIL findings; deciding when to re-run |
| **Current control** | Gate definition + evidence ledger; explicit HALT severity for load-bearing checks (S1/S4/S6/H0/H1/T1a) |
| **Gap** | **Only static / point-in-time.** NO runtime/behavioral drift detection: per-user query volume, per-meeting promotion latency P95, PM approval-rate distributions, embedding-score distributions over time. The talk's silent-signal-dropout failure mode requires behavioral monitoring that doesn't exist yet. |

---

## Side 2 — Portfolio / Customer-Behavior Intelligence (Phase 2+ / Phase 3+)

### Row 7 — Learning Agent `pattern_category` Taxonomy

| Column | Content |
|---|---|
| **Speaker's claim** | §4.4.2 *"Structure earned, not imposed"* + §6.4 (blind to emergent patterns) |
| **SB mechanism** | Pre-defined 10–15 categories per [`Supplemental_Technical_Advisory.txt:55`](../docs/SingleBrain_Supplemental_Technical_Advisory.txt) (e.g., `stakeholder_resistance`, `timeline_compression`, `council_abandonment`); used by Learning Agent to cluster signals across clients; defined as n8n env constant |
| **Maturity** | `proposed` (advisory text, not yet in approved spec) |
| **Where automation is valid** | Clustering retrospective signals INTO categories the taxonomy already names |
| **Where human interpretation is mandatory** | Identifying emergent categories not in the taxonomy; refactoring the taxonomy when reality outruns it |
| **Current control** | Taxonomy is intended to be human-maintained (advisory text says "Define the initial pattern taxonomy now") |
| **Gap** | No documented process for revising the taxonomy as new patterns emerge across clients. Side 1's WF-12 has the same shape and was empirically demonstrated to fail this way (AI Council case). Without a Side 2 analog to follow-on 1's emergent-pattern review, the taxonomy is *imposed structure*, not *earned*. |

### Row 8 — Learning Agent Delta Scoring (Prompt Accuracy)

| Column | Content |
|---|---|
| **Speaker's claim** | §3.6 *"Outcomes don't encode themselves"* + §4.4.3 (encode outcomes / closed feedback loop) |
| **SB mechanism** | Learning Agent compares prediction records against actual delivery domain records at 30-day marks; writes `delta_score` percentage of predictions that proved accurate (per [`single-brain-prd.md:377`](../docs/superpowers/specs/2026-04-06-single-brain-prd.md#L377)). Paired with Monthly Prompt Review Sessions starting Month 3 (PRD:379) — AIS Director + CS Director identify 1–3 lowest-accuracy fields, update extraction prompt, increment version |
| **Maturity** | `spec` ([`Implementation_Plan.md:296`](../docs/SingleBrain_Implementation_Plan.md#L296) Weeks 16–20; [`Task_Board.md:226`](../docs/SingleBrain_Task_Board.md#L226) P2-06) |
| **Where automation is valid** | Numeric prompt-accuracy measurement at 30-day marks; surfacing low-accuracy fields |
| **Where human interpretation is mandatory** | The Monthly Prompt Review Session itself; deciding which 1–3 fields to revise; deciding what counts as a meaningful drift in `delta_score` over time |
| **Current control** | Monthly review SOP defined; prompt versioning required from Month 1 |
| **Gap** | "Prompt Review Session" semantics underspecified — is it pre-deployment co-authoring or post-hoc review? Threshold for triggering a prompt update undefined. **This is one place SB IS following speaker's principle 4.4.3 (encode outcomes); the gap is in the discipline of execution, not the design intent.** |

### Row 9 — Assignment Agent Outcome-History-Based Matching

| Column | Content |
|---|---|
| **Speaker's claim** | §6.2 (correlation as causation) + §6.5 (false confidence from clean inputs) + §6.7 (inability to encode human judgment) |
| **SB mechanism** | Month 6+ extension uses Learning Agent delta scores to recommend CAIO matches based on outcome history (per [`single-brain-prd.md:721-727`](../docs/superpowers/specs/2026-04-06-single-brain-prd.md#L721)); proposed evolution of Assignment Agent (Phase 2 base build is capacity-only) |
| **Maturity** | `spec` (Month 6+ extension) |
| **Where automation is valid** | Surfacing outcome-history pattern-matches as candidates for CAIO consideration |
| **Where human interpretation is mandatory** | The actual assignment decision; weighing outcome-history against capacity, fit, current-state context, client preference |
| **Current control** | Human-in-loop approval (per Phase 2 Intake/Assignment design — discipline TBD per the meta-discipline corrective in plan v4) |
| **Gap** | Small-N risk: early predictions on few completed engagements presented with the same authority as later ones. Approval-rate SLA (≥ N seconds review per recommendation, alert if rate exceeds X/min) undefined. Speaker's explicit failure mode: *"a correlation in transaction data feels much more authoritative than a correlation in Slack messages, even when the causal reasoning behind both is equally thin"* (§3.2 / §10.4). |

### Row 10 — Customer-of-Client Intelligence (Phase 3+, Month 6+)

| Column | Content |
|---|---|
| **Speaker's claim** | §6.1 (revenue-dip-misread-as-seasonal — the speaker's strongest concrete example) + §6.5 (false confidence from clean inputs) |
| **SB mechanism** | Phase 3+ post-Phase-2 initiative per [`single-brain-prd.md:715-727`](../docs/superpowers/specs/2026-04-06-single-brain-prd.md#L715); structured intelligence about each client's customers, competitive environment, market signals (NPS trends, win/loss data, market intelligence reports). New domain `customer` + new source `client_provided` under existing ingestion architecture |
| **Maturity** | `proposed` (Month 6+ planning trigger; not yet in approved spec; prerequisite gate: Monitor Agent Phase B live + World Agent live + ≥3 engagements with active Learning Agent delta scores + explicit client consent) |
| **Where automation is valid** | Ingestion of structured client-provided customer data; schema-conformant queries against the new `customer` domain |
| **Where human interpretation is mandatory** | Causal interpretation of correlations ("is this customer-NPS dip seasonal or structural?"); strategic recommendations based on the patterns; cross-client pattern-portability assessment |
| **Current control** | Prerequisite gate (Phase 3+; explicit client consent and data-sharing agreement per client) |
| **Gap** | **No seasonal-baseline mechanism documented anywhere in `docs/` or `reports/` (verified 2026-04-28 via `Grep` for "seasonal" — zero matches outside the transcript summary itself; "delta scoring" matches exist but refer to prompt-accuracy measurement, not behavioral-trend monitoring).** The speaker's revenue-dip-misread-as-seasonal failure mode applies most directly here. Schema decisions about what counts as a "pattern_category" are happening NOW (per [`Supplemental_Technical_Advisory.txt:55`](../docs/SingleBrain_Supplemental_Technical_Advisory.txt#L55)) — before the time-series mechanism that would distinguish cyclical from structural patterns exists. |

---

## Summary

- **6 `deployed` rows** describe Single Brain's current automation surface. Each carries verifiable evidence today (live workflow JSON, live BQ tables, live Pinecone namespaces).
- **4 `spec` / `proposed` rows** describe Phase 2 + Phase 3+ surfaces where the talk's failure modes get most exposed. Per-row evidence weight is lower than `deployed` but the **schema decisions are being made today**, so the time to influence them is now.
- The talk's strongest concrete failure mode (§6.1 revenue-dip-misread-as-seasonal) lands most directly on Row 10 (Customer-of-Client Intelligence). The talk's structured-ontology trap (§6.4) lands most directly on Row 1 (WF-12) and Row 7 (`pattern_category` taxonomy), with empirical demonstration on the Side 1 case.
- The talk's silent-signal-dropout failure mode (§6.3) lands on Row 3 (audit-row completeness) AND Row 6 (only static drift gate exists; no runtime).
- The talk doesn't address: privacy/DSAR (SB has it), attribution (SB has it via `query_audit`), drift detection (SB has static via Row 6, lacks runtime — see Gap), skill atrophy (SB defends via Row 4 PM Review Gate by design).

Memo `single-brain-world-model-boundary-assessment.md` is the readable thinking layer over this register.
