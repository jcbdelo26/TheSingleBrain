# Single Brain Handoff - 2026-05-29 - A1 Evidence Recovery + A4 Prep Boundary

**Supersedes:** `docs/SingleBrain_Handoff_2026_05_29_a3_post_apply_smoke_green.md`

**Outcome:** A1 evidence recovery is complete and NO-GO: no real A1 apply-result receipt and no `brisk-clover-fjord-DDL-apply-*` n8n workflow were found. A4 may continue as design prep only. Historical `client_slug` population is now an active A4/Hermes design gate with a standalone populate-pass boundary.

---

## Current State

| Gate | State | Evidence |
|---|---|---|
| A2 `radiant-meadow-bison` | SHIPPED | `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json` |
| A3 `lustrous-cascade-otter` | LIVE + targeted-smoke GREEN | `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json` |
| A1 `brisk-clover-fjord` | NO-GO / apply evidence missing | `active/verification/brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json` |
| A4 `velvet-harbor-falcon` | PREP-ONLY / NO-GO for fire | `reports/velvet-harbor-falcon.md` |
| Historical `client_slug` populate-pass | ACTIVE DESIGN GATE | `docs/SingleBrain_DecisionActionTracker.md` row #28 |
| Hermes Phase 0 | GO for fixtures/helper/ledger only | HITL Ops handoff/PLAN |
| Hermes Phase 1 | NO-GO | A1/A4/populate-pass/helper/consent/identity/allowlist/counsel/release gates still open |

---

## A1 Evidence Recovery

New receipt:

- `active/verification/brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json`

Findings:

- Filesystem search found no `brisk-clover-fjord-apply-result-*.json`.
- n8n inventory search found only:
  - `A97K6DLoT0RN4LuW` - `brisk-clover-fjord-disambig-probe-2026-05-25`
  - `BggH7TUreYlC4FY9` - `brisk-clover-fjord-DDL-sandbox-2026-05-27 (validateOnly dryRun, one-shot)`
- n8n inventory did not find a `brisk-clover-fjord-DDL-apply-*` workflow.
- The prior dryRun blocker (`DEFAULT FALSE` on `conference_doc_reachability_audit.disambiguated`) is fixed in `reports/wf-verbatim-backfill-workflow-spec.md`, but that fix is not an apply result.

Disposition:

- A1 is not shipped.
- A4 must not fire from an unproven A1 premise.
- Next A1 action requires explicit authorization for a real apply or an equivalent live BigQuery proof for both A1 tables.

---

## A4 Prep Boundary

A4 is no longer blocked by S1, Round 5, A2, or A3. It is blocked by:

1. A1 real apply proof.
2. A4 Bucket-C fire-prep receipts.
3. R3 validate-node / clone validation from live WF-11 X0-X7 patterns.
4. Historical `client_slug` populate-pass disposition.
5. KI-15 DPP-ADR disposition.

The A4 plan has been patched to say this explicitly:

- `reports/velvet-harbor-falcon.md`
- `docs/SingleBrain_A4_Backfill_Readiness_2026_05_27.md`
- `reports/apply-plan-verbatim-pivot-wave-a.md`

---

## Populate-Pass Disposition

Decision boundary selected for prep:

- The populate-pass is standalone, not hidden inside `WF-Verbatim-Backfill`.
- First-pass corpus: ledger-promoted Meet records only (`processing_status='promoted' AND recording_file_id IS NOT NULL`), currently 35 ledger rows / fewer distinct conferences.
- Out of scope for first pass: blind mutation of the full 1235-vector `caio-engagements` namespace.
- Source of truth: `client_scope_assignments`.
- Hermes-originated grant surface: `hermes_authorization.client_slug`, feeding `client_scope_assignments.assignment_source='hermes_authorization'`.
- Forbidden sources: organizer domain, participant email, folder name, `owning_department`, or any inferred slug.
- Failure posture: records without exactly one active assignment are skipped into a receipt bucket for operator/counsel disposition.

Hermes Phase 1 remains NO-GO until the populate-pass has a receipt and U8b `pinecone_k2_client` fixtures prove allowed/denied historical K2 behavior.

---

## Files Patched In This Follow-Up

Single Brain:

- `active/verification/brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json`
- `reports/INDEX.md`
- `docs/SingleBrain_A4_Backfill_Readiness_2026_05_27.md`
- `reports/velvet-harbor-falcon.md`
- `docs/SingleBrain_DecisionActionTracker.md`
- `reports/brisk-clover-fjord.md`
- `reports/apply-plan-verbatim-pivot-wave-a.md`
- `docs/SingleBrain_Handoff_2026_05_29_a1_evidence_a4_prep.md`

HITL Ops:

- `E:\HITL Ops\agents-rnd\council-calls\HERMES_MERGE_READINESS_HANDOFF_2026_05_28_A3_APPLIED.md`
- `E:\HITL Ops\PLAN.md`
- `E:\HITL Ops\reports\hermes-plan-v2-rebased.md`
- `E:\HITL Ops\reports\whats-left-execution-plan.md`

---

## Next Wake-Up Action

Decide whether to authorize the real A1 apply.

If yes, run a fresh A1 apply sequence from `reports/brisk-clover-fjord.md`:

1. Re-run mandatory A1 preflight receipts.
2. Clone SA-JWT scaffold.
3. Validate patch payload with `validateOnly=true`.
4. Execute real DDL apply for both A1 tables.
5. Capture `active/verification/brisk-clover-fjord-apply-result-YYYY-MM-DD.json`.
6. Only then start A4 live fire-prep.

If no, continue only with A4 clone-only design prep or Hermes Phase 0 fixture/helper work.
