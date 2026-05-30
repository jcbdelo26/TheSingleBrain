[← Back to ADR index](README.md)

# ADR-0009: Control-Plane Validator Suite — Read-Only, Fail-Closed Python Primitives

**Date:** 2026-05-30
**Status:** Accepted
**Triggering decision:** Pre-build Gate retroactive disposition (all-YES → PASS) during the 2026-05-30 Codex-pickup SoT-alignment assessment; Tracker row #29 `sb-control-plane-validator-suite-prebuild-gate-passing`
**Supersedes:** —
**Superseded by:** —

## Context

Single Brain's control-plane facts — *which handoff is the live chain-tip, what gate states (A1/A2/A3/A4, Hermes Phase 0/1, the historical `client_slug` populate-pass) currently hold, and whether a given receipt JSON is actually a PASS* — lived only as prose inside skills (`/sb-context`, `/sb-assess`, `/sb-closeout`) and inside the operator's and Codex's heads. Each consumer re-derived the same resolution logic, and the most error-prone step (picking the latest non-superseded handoff when several share a date, and deciding whether a receipt's verdict is green) was repeated by hand every session.

Codex authored a 5-script cluster under `scripts/` on 2026-05-29 that concentrates this logic:

- `sb_sot_reader.py` — resolves the latest non-superseded handoff (supersedes-links outrank filename sorting) and reads local gate statuses (A1_APPLY_PROOF / A4_FIRE / CLIENT_SLUG_POPULATE_PASS / HERMES_PHASE_0 / HERMES_PHASE_1) from docs/reports.
- `sb_receipt_validator.py` — normalizes receipt-verdict JSON to a single computed status and flags declared-vs-computed mismatches.
- `sb_a4_gate_evaluator.py` — composes the prior two into a fail-closed A4 / Hermes-Phase-1 GO/NO-GO with explicit stop-lines.
- `sb_handoff_contract.py` — checks handoff-markdown shape against the canonical section contract.
- `sb_hook_posture_audit.py` — audits local hook posture against ADR-0008.

The cluster is a NEW named primitive. Per CLAUDE.md § Vocabulary § Pre-build Gate and MEMORY `feedback_pre_build_gate_applies_to_tooling` (the Gate is normative for tooling/infra, not just substrate), it owes a recorded disposition. It was built before that paper trail existed, and one of its scripts (`sb_a4_gate_evaluator`) is already load-bearing inside a live A4 fire-prep receipt — so the disposition is recorded retroactively rather than deferred.

## Decision

Centralize read-only Single Brain control-plane resolution (latest-handoff, gate status, receipt-verdict, handoff-shape, hook-posture) as a suite of **read-only, fail-closed** single-file Python validators under `scripts/`, governed by Tracker row #29, rather than leaving the logic embedded in skill prose.

## Reasoning (load-bearing)

The decision turns on three invariants that a future explorer must preserve, not on "we wanted a tidy folder":

1. **Read-only is a safety property, not a convenience.** These scripts are invoked by skills and by Codex on every session and during apply planning. If a "status reader" could mutate n8n / BigQuery / Pinecone / Drive / Slack — or even rewrite a local receipt — then merely *checking* state could change it, and a read during a half-applied Wave A slice could corrupt the very evidence the gate depends on. The production scripts therefore contain zero write/delete/mkdir/subprocess/network primitives (only `read_text`/`glob`/`stat` and an in-memory `sys.path.insert`). A future edit that adds a write or a network call breaks the contract and must be rejected or moved out of this suite.

2. **Fail-closed prevents false-green, which is the expensive failure mode.** Wave A's whole governance posture is "do not accelerate from `A3 smoke green` to `Hermes production`." A validator that resolved missing/ambiguous evidence optimistically would manufacture exactly that false acceleration. So: missing gate sources → `UNKNOWN`; no handoff → `NO_HANDOFF_FOUND`; `FAIL`/`NO-GO`/`BLOCKED` outrank `PASS`; `UNKNOWN` is itself a **blocking** status in the A4 evaluator; and `PASS` is returned only when every fact is in `{PASS, SKIPPED}` with at least one `PASS`. The cost of this is occasional false-`UNKNOWN` when document formatting drifts — an acceptable, fail-safe direction (it under-claims, never over-claims).

3. **Supersession must be explicit, or evidence-recovery noise becomes a permanent blocker.** A1 had a NO-GO *evidence-recovery* receipt and then a real *apply* receipt on the same day. The evaluator suppresses the recovery NO-GO once the real apply receipt passes — without that rule, the recovery receipt would block A4 forever even after A1 shipped. This mirrors the handoff layer's supersedes-link discipline.

Concentrating this in tested Python (15/15 unit tests pass, self-contained via tempfile fixtures) means the resolution logic is verifiable and shared, instead of being re-prose-d — and subtly varied — across `/sb-context`, `/sb-assess`, `/sb-closeout`, and Codex.

## Consequences

- **In-bounds:** these scripts may read any local SoT/receipt file and return structured fail-closed verdicts. Skills and Codex should prefer them over re-deriving gate logic. CLAUDE.md § Single Brain Operations may point to them.
- **Out-of-bounds:** no script in this suite may acquire a write, delete, subprocess, or network primitive; none may return a green verdict for missing/ambiguous evidence. Either change re-triggers this ADR (and the Tracker #29 escalation rule fires).
- **Known nits (non-blocking, tracked in Tracker #29):** `sb_receipt_validator._has_no_go_text` over-warns on narrative prose; `sb_a4_gate_evaluator._latest` is newest-by-mtime (latent ordering hazard once a glob matches >1 dated receipt); `sb_hook_posture_audit._load_json` does not catch `JSONDecodeError`. All LOW/INFO; dispositioned at the 2026-06-13 review.
- **Re-trigger / supersession:** if the suite is promoted into a package (so the `sys.path.insert` module-name imports become package-relative), or if a sixth validator is added with a materially different posture, supersede or amend this ADR.
- **Relationship to ADR-0008:** `sb_hook_posture_audit` flags the `.codex/` lifecycle hooks as DRIFT vs ADR-0008. ADR-0008 is textually scoped to the `.claude/` Claude Code hook surface; the `.codex/` surface is governed separately (see ADR-0008 § Scope note added 2026-05-30). The audit's finding is a governance-gap signal, not a literal ADR-0008 violation.

## Tracker linkage

`docs/SingleBrain_DecisionActionTracker.md` row #29 `sb-control-plane-validator-suite-prebuild-gate-passing` (`gate_verdict = PASS (all 3 YES)`, `adr_link` = this ADR). This ADR did **not** come from a Pre-build Gate failure — it records an all-YES (accepted) build decision whose read-only/fail-closed invariants are load-bearing, per the README's "ADRs MAY also be written outside the Pre-build Gate path" allowance (cf. ADR-0006, a discipline ADR).
