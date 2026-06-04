# SingleBrain Task - Hermes Agent Pilot VPS/Tailscale Alignment - 2026-06-04

**Status:** session alignment task artifact; not a source of truth.
**Local date:** 2026-06-04 Asia/Shanghai.
**Primary repo:** `E:\The Single Brain`.
**Referenced consumer repo:** `E:\HITL OPS`.
**Intent:** keep this session aligned before executing any Hermes Agent Pilot work involving Hostinger VPS, Tailscale, Pinecone, and BigQuery.

## Source Of Truth Precedence

If this task file conflicts with any source below, the source wins.

1. Latest non-superseded `docs/SingleBrain_Handoff_*.md`.
2. `docs/SingleBrain_DecisionActionTracker.md`.
3. `docs/adr/*.md`.
4. `reports/INDEX.md`.
5. Canonical packets and receipts under `reports/` and `active/verification/`.
6. `CLAUDE.md`, `CONTEXT.md`, `docs/SingleBrain_Substrate_Charter_v0.md`, and implementation-plan material.
7. HITL OPS consumer plan files, especially `E:\HITL OPS\PLAN.md` and `E:\HITL OPS\CONTEXT.md`, for analyzer-side behavior only.

## Sources Read This Session

- `AGENTS.override.md`
- `CLAUDE.md`
- `CONTEXT.md`
- `PLAN.md`
- `docs/SingleBrain_Handoff_2026_06_03_u16_applied_hermes_decision_confirmed.md`
- `docs/SingleBrain_DecisionActionTracker.md`
- `docs/SingleBrain_SOP_Deviations.md`
- `docs/adr/0001-pre-build-gate-design.md`
- `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md`
- `docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md`
- `docs/adr/0009-control-plane-validator-suite-read-only-fail-closed.md`
- `docs/adr/0010-default-to-progress-p0-preempt-discipline.md`
- `docs/adr/0011-hermes-ledger-visibility-tombstone-predicate.md`
- `reports/INDEX.md`
- `reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md`
- `reports/hermes-authorization-placement-schema-review-packet-2026-06-03.md`
- `reports/hermes-authorization-ddl-apply-packet-2026-06-03.md`
- `reports/hermes-conference-ledger-view-migration-packet-2026-06-03.md`
- `reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md`
- `reports/velvet-harbor-falcon.md`
- `active/verification/u16-client-scope-assignments-apply-result-2026-06-03.json`
- `active/verification/hermes-authorization-ddl-apply-result-2026-06-03.json`
- `active/verification/hermes-conference-ledger-view-apply-result-2026-06-04.json`
- `scripts/sb_sot_reader.py`
- `scripts/sb_a4_gate_evaluator.py`
- `scripts/sb_receipt_validator.py`
- `E:\HITL OPS\PLAN.md`
- `E:\HITL OPS\CONTEXT.md`
- `E:\HITL OPS\docs\hermes-agent-plan-prompt.md`
- `E:\HITL OPS\reports\hermes-five-pillars-architecture-synthesis.md`

## Current Verified State

- The repo is docs/receipts-heavy: 689 files, mostly markdown and JSON receipts.
- Branch is `feature/wf-11-meet-recording-sync`.
- Worktree is dirty with many pre-existing modified and untracked docs, receipts, scripts, and local config files. Do not assume a clean base.
- Latest handoff selected by `scripts/sb_sot_reader.py` is `docs/SingleBrain_Handoff_2026_06_03_u16_applied_hermes_decision_confirmed.md`.
- That handoff is stale relative to newer Tracker/INDEX/receipt evidence: Hermes split DDL and view DDL were applied after the handoff.
- `client_scope_assignments` exists in `high-bee-492616-f4.single_brain_audit`, matches U16 schema, and is empty.
- `hermes_authorization` exists, is caller-to-client only, matches schema, and is empty.
- `hermes_conference_visibility` exists, owns conference visibility grants, matches schema, and is empty.
- `vw_conference_ledger_hermes` exists with 13 fields and currently returns `row_count="0"` because no visibility grants are seeded.
- A4 `velvet-harbor-falcon` remains NO-GO.
- Historical `client_slug` populate-pass remains NO-GO; no live runtime PASS receipt exists.
- Hermes Phase 0 is GO only for docs, fixtures, helper contract, and launch-ledger scaffold.
- Hermes Phase 1 remains NO-GO. Do not launch, smoke, promote, retrieve production data, seed grants, fire A4, or write Pinecone metadata from the current state.

## VPS / Hostinger / Tailscale Source Gap

No current Single Brain source contains `Hostinger`, `Tailscale`, or `VPS`.

`E:\HITL OPS\reports\hermes-five-pillars-architecture-synthesis.md` explicitly treats the consumer-video VPS/Hostinger/Docker pattern as not transferable to the Council-Calls Hermes substrate. The current Hermes plan remains n8n + BigQuery + Pinecone + K2, with the analyzer as read-only and n8n as the sole mutator.

Therefore, any Hostinger VPS + Tailscale pilot must be treated as a new deployment-surface decision, not as already-authorized Hermes Phase 1 execution.

## Non-Negotiable Boundaries

- Do not trust caller-supplied `client_slug`. Identity and slug must be derived server-side from signed job context and re-verified against BigQuery.
- Do not use raw Pinecone from the analyzer. All Pinecone access routes through `pinecone_k2_client`.
- Do not hydrate transcript text until K2, DSAR/deleted-state, residency/counsel, and consent-before-hydration gates pass.
- Do not use `hermes_authorization` as conference visibility. Conference visibility is `hermes_conference_visibility`.
- Do not use `vw_conference_ledger_hermes` as per-caller authorization. It is a coarse system visibility view only.
- Analyzer is read-only and emits JSON payloads only. Slack posting, lifecycle writes, promotion, reconcile, and mutation belong to n8n or separately authorized managed tools.
- No BigQuery DML, grant seeding, resolver-table DDL, Pinecone write, Drive mutation, Slack mutation, A4 fire, Hermes retrieval, or populate-pass write without explicit bounded authorization and fresh receipts.
- Hostinger/Tailscale must not become a credential bypass around the existing n8n/BQ/Pinecone K2 rails.

## Pre-Build Gate For VPS/Tailscale Pilot Surface

Question 1: Is this worth answering more than once?

YES. Host identity, tailnet access, service status, secrets, kill switches, and recovery steps will be re-read by the operator, on-call, Hermes reviewers, and future agents.

Question 2: Does the answer change as the business changes?

YES. Network ACLs, Tailscale device keys, Hostinger instance state, service versions, agent version, credential scope, and incident response steps are operationally mutable.

Question 3: Will more than one person or agent want to ask it on a recurring basis?

YES. Josh, HITL OPS, Hermes reviewers, future fleet/agent operators, and on-call monitors need the same facts.

Verdict: PASS for drafting a deployment-surface packet or launch-ledger section. This does not authorize provisioning, secrets placement, production retrieval, or substrate mutation.

## Working Execution Plan

1. Reconcile source drift before execution.
   - Confirm whether a newer handoff or closeout should record the 2026-06-03 Hermes DDL PASS and 2026-06-04 view DDL PASS.
   - Until that exists, treat this task file plus receipts as a drift note, not a replacement handoff.

2. Draft the VPS/Tailscale deployment-surface packet.
   - Define whether the VPS hosts only an R&D harness, a managed helper runtime, or an operator-control shell.
   - Define Tailscale ACLs, device identity, SSH policy, update policy, logging, backup, and kill switch.
   - Define secrets policy. Prefer no raw exportable BigQuery/Pinecone keys on the VPS unless a separate security review accepts the residual risk.
   - Define how repo state, agent version, helper version, and prompt hash are pinned.

3. Update or create a machine-checkable launch ledger row set.
   - Include gates for host provisioned, tailnet joined, no raw broad creds, helper fixture pass, view row count checked, grants seeded only if authorized, populate-pass receipt, canaries, and rollback contacts.
   - Expired or missing evidence is NOT MET.

4. Keep Hermes Phase 0 only until gates close.
   - Allowed: docs, fixtures, helper contract, launch ledger scaffold, synthetic harness planning.
   - Not allowed: production Hermes retrieval, Slack production cards, grant seeding, A4 fire, Pinecone metadata write, or historical populate-pass write.

5. Before any production-affecting action, run fresh gates.
   - `python scripts\sb_sot_reader.py --root . --json`
   - `python scripts\sb_a4_gate_evaluator.py --root . --json`
   - Validate the specific receipt(s) that the action depends on with `scripts/sb_receipt_validator.py`.

## Immediate Safe Next Step

Draft a dedicated deployment packet for the Hostinger VPS + Tailscale pilot, scoped as Phase 0 infrastructure only, and explicitly state that it does not authorize Hermes Phase 1, A4, grant seeding, Pinecone writes, BigQuery DML, or transcript retrieval.

## Open Risks

- Source drift: latest handoff is stale relative to post-handoff Hermes DDL/view receipts.
- HITL OPS `CONTEXT.md` still says Hermes-visible uses `hermes_authorization`; Single Brain now split visibility into `hermes_conference_visibility`.
- HITL OPS plan sections that mention `hermes_authorization` for conference visibility need review against the Single Brain split/view apply.
- The Hostinger/Tailscale plan is not checked in under current Single Brain sources.
- A VPS can weaken least privilege if it stores broad credentials or becomes a raw Pinecone/BQ path.
- `client_scope_assignments`, `hermes_authorization`, and `hermes_conference_visibility` are live but empty; the Hermes view returning zero rows is expected, not a launch green light.

## Done Criteria For Session Prep

- This task file exists and points to the current source stack.
- The current state distinguishes applied DDL/view infrastructure from still-red launch gates.
- Hostinger/Tailscale is treated as a new deployment-surface packet, not as pre-authorized production execution.
- No live infrastructure mutation was performed by creating this task file.
