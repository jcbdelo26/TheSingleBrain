# Single Brain — Session Handoff (2026-05-27, A4 Backfill Readiness + Workshop-History Gate)

**From**: Opus 4.7 session (2026-05-27 PM/evening — A4-readiness assessment + Hermes handoff patch, follow-on to the A2/Hermes session)
**To**: Next Single Brain session OR project lead / next Hermes build session
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (ahead of origin; this session adds working-tree docs only — no commits yet at write time)

---

## How to Use This Document

**Supersedes** [docs/SingleBrain_Handoff_2026_05_27_a2_fireprep_green_hermes_assessment.md](SingleBrain_Handoff_2026_05_27_a2_fireprep_green_hermes_assessment.md) — that handoff carries the A2 fire-prep GREEN result + Hermes 5-lens verdict; this one is a focused follow-on that answers "can Hermes pull *workshop history*?" and clarifies A4 as the binding gate. A2's apply-readiness state is UNCHANGED (still READY, NOT FIRED).

Read in this order:

1. `docs/SingleBrain_A4_Backfill_Readiness_2026_05_27.md` — THIS session's primary deliverable: why A4 (not A2/A3) is the workshop-history enabler; 26 prereqs in 4 buckets; the 7 Bucket-B read-only probes pre-closable NOW.
2. `reports/velvet-harbor-falcon.md` — A4 apply-plan (the `WF-Verbatim-Backfill` build; `?mode=reclaim_historical`); status `pre-stage v1`, structurally LAST in Wave A.
3. `docs/SingleBrain_Handoff_2026_05_27_a2_fireprep_green_hermes_assessment.md` — the superseded handoff; A2 fire-prep GREEN + next-wake-up = fire A2.
4. `E:\HITL OPS\agents-rnd\council-calls\HERMES_MERGE_READINESS_HANDOFF.md` — cross-repo Hermes verdict, NOW patched with §5.1 (A4 = workshop-history gate) + §5 GO/NO-GO row + §6 item 11.
5. `reports/we-want-to-plan-modular-lollipop.md` §U9 (lines 245–363) — the reclaim mechanism + P-Probe-A/B spec.
6. `reports/conference-transcripts-bq-pinecone-schema.md` § Krez Phase 1 disposition — the not-reclaimable permanent gap.

---

## One-Line Summary

**The mechanism that routes previously-promoted meeting artifacts into the verbatim substrate — so a future Hermes agent could pull workshop history from BQ + Pinecone — is U9 `?mode=reclaim_historical` = apply-plan A4 `velvet-harbor-falcon`, which is SPEC-ONLY/pre-stage and structurally LAST in Wave A (HARD on A1+A2+A3 applied + S1 + Round 5).** This session produced a read-only A4-readiness assessment establishing the load-bearing correction that **forward-ingest (A3) ≠ workshop history** (A3 = new meetings only; A4 = historical reclaim), named two permanent coverage gaps (Krez markdown + past-180d-TTL Docs), and identified 7 decoupled read-only probes pre-closable NOW. The Hermes cross-repo handoff was patched to elevate A4 to an explicit Phase-1 gate. Zero production mutation; SoT synced (EOW §13 + MEMORY); no commits yet.

---

## Session Work

### A4-readiness assessment authored — ✅ COMPLETE

- **Deliverable:** [docs/SingleBrain_A4_Backfill_Readiness_2026_05_27.md](SingleBrain_A4_Backfill_Readiness_2026_05_27.md) (~130 lines, untracked)
- Re-triaged A4's 26 prereqs into 4 buckets: **A** = 5 HARD blockers (S1, Round 5, A1/A2/A3 applied; all ⛔); **B** = 7 read-only probes pre-closable NOW (P-Probe-A population/past-TTL, P-Probe-B namespace, LU1/LU2/LU3 quotas, `client_slug`-on-historical, summary-chunk Pinecone ID format); **C** = fire-prep mechanics; **D** = graceful-degradable (U10 resolver, DPP-ADR).
- Named two permanent coverage gaps: Krez Phase 1 (`53dd312108056fb1`, markdown-sourced, not reclaimable) + Drive Docs past 180-day TTL (`unreclaimable`; corpus shrinks daily).
- Recommended lowest-regret sequencing: run Bucket-B probes now → fire A2 → Round5/A1/A3 → A4 → U10 retro-pass.
- **Evidence:** grounded in 2 parallel read-only ground-truth sub-agents (agent IDs `a53806a40444f10ab` applied-vs-spec + `adfbd662d6833cc98` orchestration-tree) + direct read of `velvet-harbor-falcon.md` + U8a schema + modular-lollipop §U9.

### Hermes merge-readiness handoff patched (cross-repo) — ✅ COMPLETE

- **Deliverable:** `E:\HITL OPS\agents-rnd\council-calls\HERMES_MERGE_READINESS_HANDOFF.md` (4 surgical edits)
- Added §5 GO/NO-GO row: "A4 historical backfill ran (workshop-history corpus exists)" = NO-GO; new §5.1 subsection (forward-ingest ≠ workshop history + 2 permanent gaps + Bucket-B de-risking); §6 checklist item 11; §8 cross-refs to the readiness doc + A4 plan.
- **Note:** cross-repo artifact in HITL OPS (operator keeps that repo untracked; not committed by this session). Does NOT appear in SB reports/ or INDEX.

### Sources of truth synced — ✅ COMPLETE

- **EOW §13:** delta appended (A4-readiness + Hermes patch) + patch-history footer updated (manual SoT sync 2026-05-27T~12:30Z). File: [docs/SingleBrain_EOW_2026_05_15.md](SingleBrain_EOW_2026_05_15.md) (modified, uncommitted).
- **MEMORY:** new entry `project_a4_backfill_workshop_history_gate.md` (user-scope) + index pointer in `MEMORY.md`.
- **Tracker:** deliberately NO row — assessment artifact, not a new primitive or deferral (A4's deferral is already governed by its apply-plan). Pre-build Gate N/A (reference-class, not a build).
- **INDEX.md:** no change — readiness doc lives in `docs/`, not `reports/`.

### Verification performed

- **Status:** read-only assessment COMPLETE; no apply fired.
- No BQ table created, no n8n workflow mutated, no Pinecone/Drive/Slack writes. 2 sub-agents were read-only (doc/state-bound).
- `git status`: working-tree docs only (`?? docs/SingleBrain_A4_Backfill_Readiness_2026_05_27.md`, `M docs/SingleBrain_EOW_2026_05_15.md`, plus the prior session's still-uncommitted `?? docs/SingleBrain_Handoff_2026_05_27_a2_fireprep_green_hermes_assessment.md` and `? .claude-code-security-review` gitlink).

---

## Current State Dashboard

| Item | Status | Detail |
|---|---|---|
| A2 fire-prep | ✅ GREEN | UNCHANGED from prior handoff; receipt `...-101000-fulldll-green.json` |
| A2 real apply | ⛔ READY, NOT FIRED | sibling-ack (row 15) + fire-time 404 re-probe + per-apply go. **Still next-wake-up.** |
| A4 (`velvet-harbor-falcon`) | ⛔ SPEC-ONLY / pre-stage | the workshop-history enabler; structurally LAST in Wave A; readiness doc shipped this session |
| A4 Bucket-B probes (population/quota/`client_slug`/ID-format) | ⏳ PRE-CLOSABLE NOW | read-only, decoupled from apply chain; highest-leverage move available without firing |
| A3 (`lustrous-cascade-otter`) | ⛔ BLOCKED | forward-ingest splice; on A2 + Round 5; captures NEW meetings only |
| Hermes (HITL OPS) | ⛔ Phase-1 NO-GO / Phase-0 GO | handoff patched: A4 now explicit Phase-1 gate for workshop history |
| Workshop-history coverage ceiling | ⚠ DEGRADES DAILY | = promoted-meetings − Krez − past-180d-TTL-Docs; third term grows each day A4 slips |
| A2 fire-prep GREEN result | ✅ | (carried) full canonical DDL all 3 tables parse+execute (US) |
| Working tree | UNCOMMITTED | 2 new docs + 1 modified EOW + prior handoff still untracked + gitlink |
| Hooks | DEFERRED | ADR-0008 |

---

## What's LIVE Right Now

No production surface created/mutated this session. State identical to prior handoff.

| Workflow / Service | ID | Status | Note |
|---|---|---|---|
| WF-11 Meet Recording Sync | `IVkTrwmXcpuGDu6J` | ✅ ACTIVE, 47 nodes | sole producer of conference_ledger rows + Pinecone summary chunks (`caio-engagements`); not modified |
| WF-11b-Promote / -Commands | `90AxnfJckVb1X2Z1` / `NfLSIdqasBabiPWx` | ✅ ACTIVE | Slack approve/reject rails |
| WF-02 Fathom Ingestion | `1wiNkDF4oqGdta1T` | ⚪ INACTIVE | Hermes Phase-1 producer question (open) |
| `conference_transcripts` + 2 sibling tables | — | NOT CREATED | A2 apply target; 404-confirmed absent |
| `caio-engagements-transcripts` Pinecone namespace | — | NOT CREATED | verbatim namespace; created at A2/U8a apply |
| A2 fire-prep probe clone | `6JFEXS2jotOnGXRj` | ⚪ INACTIVE | safe to delete via console |

---

## Next Session Should Focus On

### 2026-05-27+ (next session)

1. **Commit this session's SoT sync** (per-file per CLAUDE.md rule): `docs/SingleBrain_A4_Backfill_Readiness_2026_05_27.md`, `docs/SingleBrain_EOW_2026_05_15.md`, this handoff, and the still-uncommitted prior handoff `docs/SingleBrain_Handoff_2026_05_27_a2_fireprep_green_hermes_assessment.md` (4 separate commits). HITL OPS handoff edits stay uncommitted (operator repo discipline).
2. **FIRE A2** — unchanged primary lever (substrate-existence threshold, fire-prep GREEN). Pre-fire: confirm `brisk-clover-fjord` sibling state + re-run Step 1a `tables.get` 404-probe. Acceptance: 3 `CREATE TABLE IF NOT EXISTS` (full canonical DDL, US) + `tables.get` 200 + `numRows=0` on all 3 + apply-result JSON. Requires explicit per-apply operator go.
3. **OPTIONAL, decoupled, high-leverage:** run the **A4 Bucket-B read-only probes** (clone `HCzIDsDc6gW9Q2AK` or `?mode=probe-only`) to size the reclaimable workshop-history corpus + close `client_slug`/ID-format unknowns. Can run independent of the apply chain; needs operator go for live read surfaces. Acceptance: P-Probe-A/B counts + LU1/LU2/LU3 baselines + `client_slug`-presence verdict captured to `active/verification/`.

---

## Open Items Requiring Stakeholder Attention

- **Josh:** per-apply authorization to fire the real A2 apply (unchanged). Est ≤1h incl. pre-fire 404 re-probe.
- **Josh:** go/no-go on running the A4 Bucket-B read-only probes now (live BQ/Pinecone/Drive reads, no mutation). Est ~15-30 min if approved.
- **Josh / WF-02 owner:** Hermes Phase-1 producer question (reactivate WF-02 or designate verbatim substrate). Not urgent.
- **Counsel (latent):** Hermes = "2nd consumer agent" ADR-0002/0007 re-trigger (carried).

---

## Session-End State

- Engineering: A4-readiness assessment shipped (4-bucket triage); Hermes handoff patched (A4 = explicit workshop-history gate); zero production mutation.
- Empirical: load-bearing correction surfaced — forward-ingest (A3) ≠ workshop history; A4 is the historical-reclaim enabler; coverage ceiling degrades daily with Drive TTL.
- Sources of truth: EOW §13 + footer + MEMORY entry/index synced; no Tracker row (assessment, not primitive); INDEX unchanged.
- Readiness: A2 still one authorized apply away; A4 structurally last; 7 Bucket-B probes pre-closable now to de-risk it.
- Process: all changes uncommitted at write time — next session commits per-file before firing anything.

---

## Next Wake-Up Action

Next wake-up action: commit the 4 working-tree docs per-file (A4-readiness, EOW, this handoff, prior handoff), then fire the real A2 apply (pre-fire 404 re-probe + sibling-ack, per-apply go) — A4 Bucket-B read-only probes are an optional decoupled de-risking lever if operator approves.
