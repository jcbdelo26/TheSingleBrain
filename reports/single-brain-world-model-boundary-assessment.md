# Single Brain × World Models — A Calibration Memo

**Date**: 2026-04-28 · **Audience**: PTO; future Claude sessions · **Purpose**: a 5-minute read that recalibrates where Single Brain genuinely helps vs where it is or risks being overconfident
**Companion**: [`single-brain-world-model-boundary-register.md`](single-brain-world-model-boundary-register.md) (10-row evidence register, anchored to [`_transcript_summary_block_world_model.md`](_transcript_summary_block_world_model.md))

---

## § 1 — The lens

The talk *"Block Laid Off Half Its Company for AI. AI Can't Do the Job."* diagnoses Jack Dorsey's Block "world model" pitch as a class of organizational-design failure. Central concept (transcript §4.1): the **Interpretive Boundary** — the line between *information flow* (which a world model handles well) and *judgment* (which it does not). Core warning (§3.7): *"The line between information flow, which the system handles well, and judgment, which it does not handle at all, that's not really defined."* Single Brain's verified architecture is **Structured Ontology PRIMARY + Vector DB BOUNDED** today, with signal-fidelity exposure **EMERGING in Phase 2 agents and concentrating on Side 2 portfolio synthesis (Phase 3+)**. Single Brain already has a *static* drift gate ([`SingleBrain_PreLaunch_DriftGate_2026_04_20.md`](../docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md)) — the talk's drift-detection prescription is an extension of existing scaffolding, not a foreign import.

## § 2 — Where Single Brain helps

1. **Meeting discovery + ingestion** (WF-11 Calendar API poll, `deployed`) — deterministic, faithful surfacing of meeting facts. The system records meetings happened; humans don't need to remember.
2. **Drive folder routing for teams@-organized recordings** (Path Z teams@-branch, `deployed`) — a deterministic boolean ("organizer is teams@?"). Mechanical, explicit, no interpretation.
3. **Audit ledger as forensic ground truth** (`conference_ledger` append-only + `query_audit` tracking every read, `deployed`) — the system records, doesn't editorialize. Compliance + DSAR cascade depend on this being immutable observation.
4. **PM Review Promote Gate as skill-atrophy preventer** (`deployed`, binding per [`SingleBrain_Handoff_2026_04_15.md:80`](../docs/SingleBrain_Handoff_2026_04_15.md#L80) — auto-promote was permanently deleted as an SOP violation). This is the load-bearing reframe. The talk worries that humans lose the muscle to judge when systems automate the editorial function (§3.3 / §10.2). The PM Review Gate forces Patricia to exercise classification judgment on every promotion decision, every day. The gate isn't compliance overhead — it's the active mechanism by which the human editorial muscle stays exercised.
5. **Coverage-tier labeling in consumption UX** (CANONICAL / METADATA-ONLY / OUT-OF-SCOPE per [`metadata-only-consumption-ux.md`](metadata-only-consumption-ux.md) §4.1, `spec`) — a partial implementation of the talk's *"label the boundary"* prescription (§9.2). Designed; ships post-Phase-C.

## § 3 — Where Single Brain is or risks being overconfident

**Workflow-side (`deployed`)**:

1. **WF-12 SOP-pattern classification** — hardcoded title-regex + organizer-domain checks tag `sb_category` as authoritative. Empirically blind: the AI Council recurring meeting required reactive discovery via 4 duplicate Slack alerts in one morning before the topic-based rule was hand-fixed (SOP Deviation #2). The talk's structured-ontology trap (§6.4), in production. → Register Row 1.

2. **GHL client matching presented without confidence** — `match_method` and `match_confidence` are stored but never surfaced to the PM Review DM or Query Interface response. PM treats every match as a director's analysis (§10.5) when many are heuristic chains. → Row 2.

3. **Audit-row `participant_emails` implicit completeness claim** — DSAR cascade-delete treats the list as authoritative; if Calendar API returned a partial list at ingest, the cascade silently misses records. The talk's silent-signal-dropout failure mode (§6.3), with compliance blast radius. R7 privacy review is the venue to refine the schema. → Row 3.

**Portfolio-side (`spec` / `proposed`)**:

4. **Learning Agent `pattern_category` taxonomy** — pre-defined 10–15 categories defined as n8n env constant. The taxonomy is *imposed structure*, not *earned* (§4.4.2). New patterns would be silently miscategorized into the closest existing label. Side 2 analog of WF-12, at portfolio scale, before any consumer activates. → Row 7.

5. **Customer-of-Client Intelligence (Phase 3+, Month 6+)** — planned ingestion of NPS trends, win/loss data, market signals to inform engagement-pattern recognition. The talk's strongest concrete failure mode lands here directly: *"a system flagging a revenue dip is significant when in fact it was seasonal"* (§6.1). **Verified 2026-04-28: zero matches for "seasonal" anywhere in `docs/` or `reports/` outside the transcript summary itself; "delta scoring" matches refer to prompt-accuracy measurement, not behavioral-trend monitoring.** Schema decisions are happening NOW; the time-series mechanism that would distinguish cyclical from structural patterns does not exist. → Row 10.

**Cross-cutting**:

6. **Phase 2 agent inheritance + doc inconsistency** — privacy-compliance-checker still references an obsolete 48h auto-promote ([`privacy-compliance-checker.md:75`](../.claude/agents/privacy-compliance-checker.md#L75)) despite the deletion. Future agents reading it inherit the wrong mental model. The meta-discipline that should govern Intake / Monitor / Learning agent shipping (approval-rate SLA, pre-vs-post-hoc review semantics, threshold sign-off path) is not yet documented. The Block-trap is forward, not present, but activates by default unless every agent's spec writes the discipline before shipping.

## § 4 — Two follow-on commitments

**Follow-on 1 — Emergent-pattern discovery process.** Monthly review SOP: PTO + PM scan past month's `caio-pending-review` rejections, manual reclassifications, and `#ops-alerts` Slack alerts. Surface patterns the structured ontology missed; new patterns added to a "WF-12 pattern registry" + memory file. Closes Row 1's gap on Side 1 AND informs the Learning Agent's `pattern_category` taxonomy on Side 2 (Row 7's gap) — the taxonomy becomes earned, not imposed.

**Follow-on 2 — Extend the existing static drift gate to runtime.** [`SingleBrain_PreLaunch_DriftGate_2026_04_20.md`](../docs/SingleBrain_PreLaunch_DriftGate_2026_04_20.md) is structural and point-in-time. Extend to behavioral and continuous: per-user query-volume cliffs, per-meeting promotion-latency P95, PM approval-rate distributions, embedding-score distributions over time. The confidence-schema fields needed by Rows 2 / 3 / 5 / 9 (`score`, `match_method`, `match_confidence`, `participant_emails_completeness`, etc.) become instrumentation feeding this runtime gate, not parallel initiatives. Closes Row 6's gap and addresses the talk's silent-signal-dropout failure mode (§6.3) using existing scaffolding.

## § 5 — Reconciliation note

The PM Review Gate is binding today (no auto-promote per [`SingleBrain_Handoff_2026_04_15.md:80`](../docs/SingleBrain_Handoff_2026_04_15.md#L80)). But [`scalable-herding-treehouse.md:82`](../reports/scalable-herding-treehouse.md#L82) and [`privacy-compliance-checker.md:75`](../.claude/agents/privacy-compliance-checker.md#L75) still describe a 48h auto-promote that was deleted Apr 15. **Surfaced for awareness only — no file modifications in this assessment; user authorizes any update via a separate commit.**
