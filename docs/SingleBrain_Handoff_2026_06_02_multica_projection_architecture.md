# SingleBrain Handoff 2026-06-02 - Multica Projection Architecture

**Supersedes:** [docs/SingleBrain_Handoff_2026_06_02_multica_private_pr_greploop.md](SingleBrain_Handoff_2026_06_02_multica_private_pr_greploop.md)
**Session window:** 2026-06-02 13:25 -> 13:42 Asia/Shanghai
**Branch:** `feature/wf-11-meet-recording-sync` locally; clean PR worktree remains `codex/hitl-multica-readonly-mission-control-plan`
**Operator:** josh
**Outcome:** The Multica follow-up architecture was clarified: PR 2b should explore candidates #1 and #3 together by building `multica_operations_projection` as one deep dry-run module with card planning separated from Multica writing, and the first adapter pass should use a fake/in-memory Adapter only.

## Read First

1. `reports/multica-readonly-mission-control-plan.md` - canonical plan; especially Implementation Boundary and PR split sections for PR 2a/2b/3.
2. `CONTEXT.md` - canonical terms `multica_operations_projection` and `K2-aware transcript inspection projection`.
3. `docs/SingleBrain_Handoff_2026_06_02_multica_private_pr_greploop.md` - private repo seed, PR #1, and Greploop state.
4. `scripts/sb_sot_reader.py` and `scripts/sb_a4_gate_evaluator.py` - existing read-only/fail-closed SoT seams to reuse rather than reimplement.
5. `docs/adr/0009-control-plane-validator-suite-read-only-fail-closed.md` - forbids turning control-plane readers into write/network modules.
6. `https://github.com/Humanintheloop-ph/Single-Brain/pull/1` - docs-only Multica plan PR; Greptile final confidence remains `5/5` per latest comment check.

## One-Line Summary

The next Multica implementation work should not begin with a live Multica writer. The first architecture target is a dry-run `multica_operations_projection` module that derives intended cards, enforces policy, emits receipts, and tests a fake/in-memory Multica Adapter. Real Multica writes, production substrate reads, credentials, deployment state, and agent objects remain blocked behind later gates. The next session should merge or hold PR #1, then create a clean PR 2b branch only if implementation is explicitly approved.

## Session Work

### Architecture Candidate Selection

- **Status:** INVESTIGATED.
- **Artifact path:** this handoff; prior architecture response in current session.
- **Evidence:** operator selected "explore candidate #1 + #3 together first"; Codex response recommended one deep `multica_operations_projection` module with dry-run and live-write sharing the same card plan path.
- **Notes:**
  - Candidate #1 was the `multica_operations_projection` module shape.
  - Candidate #3 was the internal separation between card planning and Multica writing.
  - The combined design makes dry-run proof meaningful because live-write would consume the same card plan.

### PR 2b Adapter Scope Decision

- **Status:** COMPLETE.
- **Artifact path:** this handoff; future files are `scripts/sb_multica_projection.py`, `config/multica_projection.yaml`, and `tests/test_sb_multica_projection.py`.
- **Evidence:** operator explicitly chose "dry-run + fake Adapter first".
- **Notes:**
  - PR 2b should include no real Multica credentials and no real Multica API calls.
  - `--mode dry-run` should work without credentials.
  - `--mode live-write` should fail closed unless a later gate enables a real write Adapter.
  - Tests should use an in-memory fake Adapter to verify planned write behavior without touching Multica.

### Source-of-Truth and Safety Seams

- **Status:** INVESTIGATED.
- **Artifact path:** `scripts/sb_sot_reader.py`, `scripts/sb_a4_gate_evaluator.py`, `scripts/sb_receipt_validator.py`, `docs/adr/0009-control-plane-validator-suite-read-only-fail-closed.md`.
- **Evidence:** local file review confirmed existing SoT reader/gate evaluator modules are read-only/fail-closed and already concentrate latest handoff, gate, and receipt logic.
- **Notes:**
  - Do not duplicate handoff/gate parsing in Multica-specific code unless existing readers cannot express the needed facts.
  - `multica_operations_projection` may compose the existing readers but must not mutate their read-only contract.
  - Receipt tests should cover deterministic keys, projection-owned fields, redaction, no hard delete, and fail-closed policy scans.

## Current State Dashboard

| Surface | Status | Evidence / detail |
|---|---|---|
| Private Multica docs PR | OPEN / READY FOR OPERATOR REVIEW | Prior verified PR #1 head `d978dda4580f17ab904a29928b86891e0d6c1aa1`; Greptile comment still reports `5/5` |
| Greptile / Greploop | PASS | Latest Greptile comment check returned `confidence="5/5"` updated 2026-06-01T16:43:07Z |
| PR 2b architecture | DECIDED / NOT IMPLEMENTED | Start with dry-run plus fake Adapter only |
| PR 2b target module | PLANNED | `scripts/sb_multica_projection.py` with small CLI interface and internal card-plan seam |
| PR 2b target config | PLANNED | `config/multica_projection.yaml`, non-secret template only |
| PR 2b tests | PLANNED | `tests/test_sb_multica_projection.py` or local scripts test pattern if repo test layout remains script-local |
| Main local workspace | DIRTY / DO NOT USE AS PR SOURCE | `git status --short --branch` still shows unrelated WF-11/A4/doc/receipt changes |
| Multica deployment | NOT STARTED | No runbook, no instance, no workspace IDs, no credentials |
| A4 fire | NO-GO | unchanged from prior handoff |
| Historical `client_slug` populate-pass | NO-GO / BLOCKED | unchanged from prior handoff |
| Hermes Phase 1 | NO-GO | unchanged from prior handoff; no Multica agent execution authorized |

## Live / Production State

| Workflow / Service | ID | Status | Last verified |
|---|---|---|---|
| GitHub private repo | `Humanintheloop-ph/Single-Brain` | PR #1 previously verified open; current detailed PR query hit transient TLS timeout | 2026-06-02 13:40 Asia/Shanghai |
| Greptile comment surface | `Humanintheloop-ph/Single-Brain#1` | Latest bot comment still shows `5/5` | 2026-06-02 13:40 Asia/Shanghai |
| n8n production workflows | WF-01..WF-13 | Not touched | This session |
| BigQuery substrate | `high-bee-492616-f4.single_brain_audit` | Not touched | This session |
| Pinecone indexes | `single-brain`, `caio-engagements`, etc. | Not touched | This session |
| Multica deployment | N/A | Not installed or configured | This session |

No runtime, production data, credentials, substrate tables, Pinecone vectors, Drive files, n8n workflows, Multica instance settings, or GitHub refs were changed during this architecture handoff session.

## Next Session Should Focus On

1. Operator-review and decide PR #1 in `Humanintheloop-ph/Single-Brain`. Acceptance: PR is merged by Josh or left open with explicit requested changes.
2. If PR #1 is merged and implementation is approved, create a clean PR 2b branch from private `main`; do not branch from `E:\The Single Brain` dirty worktree. Acceptance: `git status --short --branch` shows only intended PR 2b files.
3. Implement dry-run-only `multica_operations_projection`. Acceptance: CLI derives card plans and receipts without Multica credentials or real API calls.
4. Add fake Adapter tests before any real Multica write Adapter. Acceptance: tests prove deterministic keys, field ownership, redaction, no hard deletes, fail-closed policy scan, and receipt schema.
5. Keep real Multica writes out of PR 2b unless a later gate explicitly expands scope. Acceptance: no production Multica token, no real API call, and `--mode live-write` fails closed.

## Human Attention

- Josh: decide whether PR #1 can merge before PR 2b starts; estimated 10-20 minutes.
- Josh: explicitly authorize or hold PR 2b implementation; estimated 5 minutes.
- Josh: decide whether PR 2a deployment runbook should precede PR 2b dry-run module, or whether PR 2b may proceed as code-only dry-run without deployment state; estimated 5-10 minutes.

## Session-End State

Engineering: architecture target selected; no code implemented.
Governance: Multica remains gated; PR 2b scope is dry-run plus fake Adapter only.
Compliance: no sensitive substrate access occurred.
Security: no credentials or live write targets were introduced.
Readiness: next implementation can start only from clean private `main` after operator approval.

## Next Wake-Up Action

Open `https://github.com/Humanintheloop-ph/Single-Brain/pull/1`, decide PR #1, then if approved create a clean PR 2b branch for dry-run-only `multica_operations_projection`.
