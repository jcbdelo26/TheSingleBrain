# Single Brain — Session Handoff (2026-05-24 PM)

**From**: Claude Opus 4.7 session (2026-05-24 evening — PR-1 + PR-2 tier-merge execution post-converged-plan)
**To**: Next Single Brain session OR project lead picking up PR-3 Consumer & Compliance Specs
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (ahead of `main` by 12 commits since plan-pin; ahead of morning-handoff state by 11 commits)

---

## How to Use This Document

**Supersedes** [docs/SingleBrain_Handoff_2026_05_24.md](SingleBrain_Handoff_2026_05_24.md) (morning handoff — G-B Layer-2 v1 apply complete + P-Probes empirical findings + tier-merge runbook adopted) as the current-state reference.

**Read order for resumption** (cap 6):

1. **[reports/we-want-to-plan-modular-lollipop.md](../reports/we-want-to-plan-modular-lollipop.md)** — the converged verbatim-substrate-pivot plan, SHA `5a09548` (immutable `PLAN_PIN_SHA` across all subsequent PRs)
2. **[docs/SingleBrain_TierMerge_Runbook_2026_05_24.md](SingleBrain_TierMerge_Runbook_2026_05_24.md)** — the 4-PR shape runbook adopted post-/co-validate, governs PR-1 through PR-4 + final integration review
3. **[docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](adr/0002-substrate-owns-verbatim-drive-ephemeral.md)** — load-bearing architectural ADR; Path α (BQ-hydration) Pinecone confidentiality framing in §"Why Pinecone metadata.text is a defense-in-depth gap"; 8 enumerated Consequences including bridge-column decommission gate (§3) + non-Meet adapter deferral (§8)
4. **[docs/SingleBrain_SOP_Deviations.md](SingleBrain_SOP_Deviations.md)** — Deviation #11 (v5 pivot reversal) with 4-phase reversal-path including operational quiescence (post-/claudex:review HIGH #4 fix); 6 compensating controls + 4 supporting evidence (post-MEDIUM #5 split)
5. **[reports/conference-transcripts-bq-pinecone-schema.md](../reports/conference-transcripts-bq-pinecone-schema.md)** — Unit U8a schema spec (largest PR-2 artifact, 435 lines); 4 BQ tables (`conference_transcripts` + `pinecone_query_audit` + `conference_transcripts_quarantine` + `dsar_outbox`) + Pinecone namespace with Path α metadata schema (NO text field) + Pinecone API key scope discipline in Apply prereqs
6. **CLAUDE.md L101** — BQ ALTER ADD COLUMN DEFAULT NULL gotcha (HTTP 400); informs all DDL in PR-1 + PR-2; empirically confirmed during G-B Layer-2 v1 apply 2026-05-24 (step7 remediation via `dbcEuCrAbDRU2LqN`)

---

## One-Line Summary

**PR-1 Governance Bundle (5 commits) + PR-2 Substrate Contracts (6 commits) are local-only on `feature/wf-11-meet-recording-sync`, post-/claudex:review with all 15 findings (1 CRIT + 7 HIGH + 7 MED across two review cycles) accepted and integrated.** No push, no GitHub PRs (operator decision: remote points at public best-practices fork, NOT correct private repo). Ready for PR-3 Consumer & Compliance Specs dispatch (9 commits estimated) OR PR-3 deferral pending operator triage of Tracker #23 cross-cutting findings.

---

## Session Work

### ✅ COMPLETE — PR-1 Governance Bundle (5 commits)

- **Deliverable**: 4 governance files + 1 supplementary Tracker entry on top of `PLAN_PIN_SHA=5a09548`
- Evidence: commit chain `f4212d2 → 63f7c96 → 02bf671 → 8586c16 → f73588c`
- Findings integrated (Codex /claudex:review + parallel self-review, 7 findings 100% overlap):
  - **CRITICAL #1**: Pinecone `metadata.text` confidentiality gap → ADR-0002 §"Why Pinecone metadata.text is a defense-in-depth gap" with α/β/γ confidentiality paths documented; Path α (BQ-hydration) is recommended default
  - **HIGH #2**: "Forever" retention overstated pre-counsel → ADR-0002 §"Why durable canonical storage (separated from retention policy)" + §"Why indefinite-capable storage (vs pre-decided retention)" — retention class is counsel-bound via Unit U17 state machine
  - **HIGH #3**: Bridge-column removal criteria too vague → ADR-0002 Consequences §3 with 4 AND-ed conditions (closed 13-consumer set; zero-mismatch reconciliation 30 days; operator attestation; sandbox rollback dry-run)
  - **HIGH #4**: Reversal-path missing operational quiescence → SOP Deviation #11 §Reversal path restructured into 4 phases (Freeze → Drain → Mutation → Document+Release)
  - **MEDIUM #5**: 10 "controls" included evidence/state → SOP §Compensating controls split into "Controls (6)" + "Supporting evidence/state (4)"
  - **MEDIUM #6**: Tracker #22 Q1 NO misapplied → Q1 corrected to YES (class abstraction is structurally reusable); real failure is Q3 NO (only 1 caller; Krez was one-shot)
  - **MEDIUM #7**: Tracker #22 ADR §5 back-ref broken → ADR-0002 Consequences §8 added (explicit non-Meet adapter deferral); Tracker back-ref now resolves

### ✅ COMPLETE — Tracker #23 Cross-Cutting Findings Escalation

- **Deliverable**: [docs/SingleBrain_DecisionActionTracker.md](SingleBrain_DecisionActionTracker.md) entry #23
- Evidence: commit `f73588c`
- Captures 8 cross-cutting findings from `/claudex:review` broad-scan run `20260524-122732-34f992` — escalated for operator-independent triage. Findings unrelated to PR-1 governance: F1 HIGH PEM leak in `reports/scalable-herding-treehouse-agent-*.md`, F2 HIGH `.claude/settings.json` broad allow-list, F3 HIGH stage2 gate bypasses (likely dead-code post-Layer-2 v1 completion), F4 HIGH hook logs sensitive inputs not gitignored, F5-F8 MEDIUM (dedupe runbook, BS-01 gating, json-validator, model_chat fan-out)

### ✅ COMPLETE — PR-2 Substrate Contracts (6 commits)

- **Deliverable**: 6 new spec/fixture files
- Evidence: commit chain `486ed94 → 80582b5 → 361cfc1 → 594c4c4 → 9000c4b → f294162`
- Files:
  - U16 [reports/client-scope-assignments-substrate-primitive.md](../reports/client-scope-assignments-substrate-primitive.md) — K2 authz substrate primitive DDL + consumer contracts + DSAR
  - U8a [reports/conference-transcripts-bq-pinecone-schema.md](../reports/conference-transcripts-bq-pinecone-schema.md) — 4 BQ tables + Pinecone namespace + Path α schema + key-scope discipline
  - U8b [reports/pinecone-k2-client-contract.md](../reports/pinecone-k2-client-contract.md) — K2 helper module with caller authority verification + 4 per-operation flows + DSAR outbox
  - U10 [reports/hermes-citation-surface-migration-spec.md](../reports/hermes-citation-surface-migration-spec.md) — Hermes Drive→BQ resolver + α/β/γ migration + materialized denominator cutover metric
  - U11a [active/verification/fixtures/verbatim-pivot-seed.json](../active/verification/fixtures/verbatim-pivot-seed.json) — sb-preflight-receipts fixture with Path α metadata sample
  - U11b [active/verification/contract-tests/pinecone-k2-client-fixtures.json](../active/verification/contract-tests/pinecone-k2-client-fixtures.json) — 13 contract-test cases covering 7 result_class outcomes + edge cases

- Findings integrated (Codex /claudex:review + parallel self-review, 1 CRIT + 5 HIGH + 2 MED):
  - **CRITICAL #1**: caller_identity → claimed-client_slug authorization gap → U8b §"Caller authority verification" subsection added; helper MUST verify caller authority via `hermes_authorization` JOIN (or per-origin equivalent table) BEFORE accepting claimed slug; 60s cache with eager invalidation
  - **HIGH #2**: fetch/describe_index_stats/delete operation flows underspecified → U8b §"Operation flow: query/fetch/describe_index_stats/delete" — 4 explicit per-operation specs replacing "same K2 enforcement applies"
  - **HIGH #3**: `dsar_processor` missing from canonical `caller_origin` enum → added to U8b canonical enum + U8a `requester_origin` mirror
  - **HIGH #4**: DSAR cascade non-atomic across BQ + Pinecone → `dsar_outbox` table DDL added to U8a; U8b §"Operation flow: delete" implements outbox state machine (pinecone_delete_pending → succeeded|failed); idempotent retry on stale rows >5min; DSAR fulfillment receipt blocks until succeeded
  - **HIGH #5**: α→β cutover metric used moving denominator → U10 restructured with `hermes_citation_cutover_baseline` materialized cohort + clamped ratio + 3 metric_state enum values + revert states (beta_to_alpha_revert, gamma_to_beta_revert)
  - **HIGH self-finding**: raw Pinecone API key usage not gated to U8b helper → U8a Apply prereqs require 3 distinct keys with non-overlapping scopes (pinecone-hermes-readonly / pinecone-n8n-rw / pinecone-dsar-delete); no human-accessible raw keys; 90-day Vault rotation; PR-merge gate for new consumers
  - **MEDIUM #6**: U11b fixture audit cardinality unclear → `_meta.audit_cardinality_contract` block + `expected_audit_rows` plural array shape + 3 new test cases (tc_011 mixed-batch + tc_012 race-condition + tc_013 caller-authority-verification-failure)
  - **MEDIUM #7**: U16 wording "every helper return is empty array" contradicted U8b success contract → corrected to "denied paths return empty; authorized paths return U8b-hydrated records"

### 🔬 INVESTIGATED — /claudex:review v1 scope behavior

- **Finding**: `/claudex:review` v1 (project skill) scans the broad working tree state including `main...HEAD` divergence, not the most recent diff-range
- **Consequence**: PR-1 broad-scan returned 8 cross-cutting findings, ZERO of which touched PR-1 governance content. Had to fire scoped review via `mcp__validate-plans-and-brainstorm-ideas__codex` direct invocation for focused PR-1 review (7 findings, all PR-1-specific)
- **PR-2 followed same pattern**: scoped Codex MCP invocation with focused grilling prompt; returned 7 actual PR-2 findings + 1 from parallel self-review
- **Pattern documented for next session**: prefer scoped MCP invocation over `/claudex:review` for per-PR adversarial review; reserve `/claudex:review` for end-of-feature integration gate (matches the tier-merge runbook's "Final Integration Review" section)

---

## Current State Dashboard

| Item | Status | Detail |
|---|---|---|
| `PLAN_PIN_SHA` | LOCKED | `5a09548` — `reports/we-want-to-plan-modular-lollipop.md` immutable across all PRs |
| Tier-merge runbook | ADOPTED | `docs/SingleBrain_TierMerge_Runbook_2026_05_24.md` 4-PR shape (Governance / Substrate Contracts / Consumer & Compliance / Memos & Index) |
| PR-1 Governance | ✅ LANDED (local) | 5 commits, HEAD `f73588c`, post-/claudex:review with 7 findings integrated |
| PR-2 Substrate Contracts | ✅ LANDED (local) | 6 commits, HEAD `f294162`, post-/claudex:review with 8 findings integrated |
| PR-3 Consumer & Compliance Specs | ⏳ PENDING DISPATCH | 9 commits estimated (U18 ops + ADR-0003 DPP + CI workflow YAML + U17 + U6 + U5 + U7 + U15 + U9) |
| PR-4 Memos & Index | ⏳ PENDING PR-3 | 2 commits (U14 Pinecone tier memo + U12 INDEX.md updates) |
| Final Integration Review (`/claudex:plan`) | ⏳ PENDING PR-4 | Adversarial loop on full feature-branch diff before merge to main |
| Counsel-Deferred-Release Gate | ⏳ PENDING SPEC-MERGE | Counsel package authored 2026-05-24 (`reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`); operator dispatch pending |
| U14 Pinecone key rotation | ⏳ PENDING OPERATOR | Tier upgrade complete 2026-05-23; rotation procedure authored 2026-05-24 (`reports/u14-pinecone-key-rotation-procedure-2026-05-24.md`); now extended scope per HIGH self-finding (3 keys, not 2) |
| G-B Layer-2 v1 external blocker | ✅ COMPLETE | 2026-05-24, 8/8 PASS, receipts in `active/verification/` |
| Tracker #23 cross-cutting findings | ⏳ OPERATOR TRIAGE | 8 findings escalated; 4 HIGH + 4 MED; per-finding triage table in Tracker entry; independent close cadence |
| Remote `origin` | NOT FOR PUSH | Points at `shanraisshan/claude-code-best-practice` (public); operator decision: local-only PR-1+PR-2 until private remote established |

---

## What's LIVE Right Now (deployed reality, NOT spec-only WIP)

| Workflow/Service | ID | Version | Status | Last Modified |
|---|---|---|---|---|
| WF-11 (Meet recording sync) | `IVkTrwmXcpuGDu6J` | Phase-1 cutover Round 5 active | LIVE | 2026-04-30 (Phase 1 cutover) |
| WF-Error-Receiver | `2cAM8nV2jR2krrMN` | v1 | LIVE | 2026-04-30 |
| BQ `caio-engagements.conference_ledger` | Layer-2 v1 schema (8/8 ALTERs applied) | LIVE | 2026-05-24 (G-B apply) |
| BQ `caio-engagements.client_folder_registry` | — | LIVE | (existing) |
| Pinecone namespace `caio-engagements` | — | LIVE (summary chunks; Krez Phase 1 records present) | 2026-05-07 |
| Pinecone namespace `caio-engagements-transcripts` | — | NOT YET CREATED | U8a apply-unit will create post-PR merge |
| `conference_transcripts` BQ table | — | NOT YET CREATED | U8a apply-unit will create post-PR merge |
| `client_scope_assignments` BQ table | — | NOT YET CREATED | U16 apply-unit will create post-PR merge |
| Hermes citation contract | — | LEGACY (Drive-SA-JWT) | Migration spec (U10) drafted; not yet applied in HITL OPS repo |

**Important disambiguation**: PR-1 + PR-2 are SPEC-MERGE PRs. They commit governance docs + substrate-contract specifications. They do NOT yet create production state (no BQ tables, no Pinecone namespaces, no n8n workflow nodes). Apply-units fire in a separate plan AFTER all 4 PRs land + counsel deferred-release gate state is resolved + U15 DR runbook dry-run passes.

---

## Next Session Should Focus On

### Primary Track — PR-3 Consumer & Compliance Specs (when operator authorizes)

1. **Draft 9 files in dependency order** (per tier-merge runbook):
   - U18 [reports/operator-on-call-degraded-mode-recovery-runbook.md](../reports/operator-on-call-degraded-mode-recovery-runbook.md) — ops runbook + on-call model + degraded-mode contract + priority telemetry + service-specific billing alerts + quarantine workflow + worker recovery + DPP (Default-to-Progress, P0-Preempt) discipline § 8 + K2 contract-test CI workflow authoring
   - U18 sibling commit: [docs/adr/0003-default-to-progress-p0-preempt-scheduling-discipline.md](adr/0003-default-to-progress-p0-preempt-scheduling-discipline.md)
   - U18 sibling commit: `.github/workflows/k2-contract-test.yml` (CI workflow YAML consuming U11b fixtures)
   - U17 [reports/affirmative-us-classification-counsel-gate.md](../reports/affirmative-us-classification-counsel-gate.md) — affirmative-US classification algorithm + counsel-state machine (5 states + escape hatch) + HYBRID operating mode
   - U6 [docs/SingleBrain_Admin_Data_Handling_Guide.md](SingleBrain_Admin_Data_Handling_Guide.md) amendments — §2/§7.1/§7.2.1/§49/§204
   - U5 [.claude/agents/privacy-compliance-checker.md](../.claude/agents/privacy-compliance-checker.md) extension — P9-P13 rules added to existing P1-P8 frontmatter
   - U7 [reports/wf11-verbatim-ingest-amendment-spec.md](../reports/wf11-verbatim-ingest-amendment-spec.md) — X1-X7 node spec splicing after WF-11 Node 10 / before Node 14
   - U15 [reports/pinecone-re-embed-from-bq-runbook.md](../reports/pinecone-re-embed-from-bq-runbook.md) — DR procedure with dry-run sub-procedure
   - U9 [reports/wf-verbatim-backfill-workflow-spec.md](../reports/wf-verbatim-backfill-workflow-spec.md) — continuous backfill + multi-factor priority + historical reclaim sub-mode + 5-state reachability machine
2. **Acceptance criterion**: 9 commits one-per-file per CLAUDE.md; scoped /claudex:review run via Codex MCP direct invocation (NOT `/claudex:review` skill — that scans broad scope); reconcile findings + amend via soft-reset pattern if needed.
3. **First file/command to touch**: `reports/operator-on-call-degraded-mode-recovery-runbook.md` (largest spec; contains DPP § 8 that other PR-3 specs reference)

### Secondary Track (parallel, operator-driven)

- Operator triage of Tracker #23 cross-cutting findings (4 HIGH + 4 MED). Each independent decision. F1 PEM leak + F2 settings.json hardening + F4 `.claude/hooks/logs/` gitignore are highest-value-per-effort.
- Operator dispatch of counsel package (`reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`). Gates Wave B / deferred-set release at apply-time.
- Operator execution of U14 Pinecone key rotation per now-extended scope (3 keys per HIGH self-finding integrated in U8a).

---

## Open Items Requiring Stakeholder Attention

| # | Stakeholder | Effort | Blocker description |
|---|---|---|---|
| 1 | Josh (operator) | ~30 min | Triage Tracker #23 entries F1-F8; close-by-close. F1 (PEM leak) is highest-urgency operator-only decision. |
| 2 | Josh + Counsel | 2-8 weeks | Dispatch counsel-signoff package; gates deferred-set release at apply-time. |
| 3 | Josh (operator) | ~2 hours | Execute U14 Pinecone key rotation per extended scope (3 keys, not 2 — per HIGH self-finding in U8a Apply prereqs). Gates U8a apply. |
| 4 | Josh | 1 decision | Determine correct private remote URL for the SB working repo; current `origin` points at public best-practices fork. Unblocks remote PR creation if desired (currently local-only). |

---

## Session-End State (dense roll-up)

- **Engineering**: PR-1 + PR-2 = 11 commits local on `feature/wf-11-meet-recording-sync` HEAD `f294162`; +1 supplementary Tracker entry; all post-/claudex:review with 15 findings integrated (1 CRIT + 7 HIGH + 7 MED).
- **Compliance**: counsel-deferred-release gate as designed; HYBRID operating mode preserves US-classified work progression while non-US/unknown defers; affirmative-US classification algorithm pre-spec'd in plan §U17 (will land in PR-3).
- **Empirical findings**: `/claudex:review` v1 scans broad working tree, not most-recent diff-range. Workaround: invoke `mcp__validate-plans-and-brainstorm-ideas__codex` MCP directly with focused grilling prompt for per-PR scoped review.
- **Sources of truth**: PLAN_PIN_SHA `5a09548`; tier-merge runbook `docs/SingleBrain_TierMerge_Runbook_2026_05_24.md`; ADR-0002 (substrate-owns-verbatim); SOP Deviation #11 (v5 reversal); CLAUDE.md L101 (BQ DEFAULT NULL gotcha); memory `feedback_client_slug_explicit_authz_K2.md` (K2 rule).
- **Readiness**: PR-3 dispatch-ready when operator authorizes; PR-2 substrate contracts provide forward-references PR-3 specs cite (U18, U17, U6, U5, U7, U15, U9).
- **Security**: Path α (BQ-hydration) Pinecone confidentiality posture; K2 enforcement at two tiers (application via U8b helper + credential via 3-key scope discipline); DSAR cascade outbox pattern for BQ ↔ Pinecone consistency; caller authority verification before accepting claimed slug.

---

## Next Wake-Up Action

**Read `docs/SingleBrain_TierMerge_Runbook_2026_05_24.md` § "PR-3 Consumer & Compliance Specs" then ask operator whether to proceed with U18 ops runbook drafting OR pause for Tracker #23 cross-cutting triage first.**
