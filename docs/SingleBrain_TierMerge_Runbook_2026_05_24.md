# Deliverable-Merge Runbook — Verbatim Substrate Pivot, 4 PRs + Final Integration Review + Closeout

**Authored**: 2026-05-24
**Author**: Claude (Opus 4.7) session under operator-gated orchestration discipline
**Context**: Final runbook shape after two architectural re-assessments:
1. Pivot from prior `/batch` Phase 2 design (51-agent multi-lens dispatch) to per-PR Codex review, after multi-lens dispatch was deemed over-engineered for spec-authoring work
2. Pivot from 16-PR-per-tier sequence to 4-PR-per-deliverable sequence + final integration review, after Codex `/co-validate` flagged PR-count as downstream of dispatch shape (operator-approved 2026-05-24)
**Supersedes**: prior `/batch` Phase 2 worker-spawn approach documented in [reports/we-want-to-plan-modular-lollipop.md:934-973](../reports/we-want-to-plan-modular-lollipop.md#L934-L973)
**Aligns with**: plan §"Section 0 — The Plan in 4 Deliverables" at [reports/we-want-to-plan-modular-lollipop.md:20-25](../reports/we-want-to-plan-modular-lollipop.md#L20-L25) — Codex's "Better Shape" reframe accepted at plan time, now propagated into PR structure as well

---

## Configuration

- **Plan SHA pin** (read-only source truth): `5a09548` on `feature/wf-11-meet-recording-sync`
- **Base branch for PR-1**: `feature/wf-11-meet-recording-sync` at SHA `5a09548`
- **Base branch for PR-2/3/4**: latest `feature/wf-11-meet-recording-sync` HEAD AFTER prior PRs merged (NOT the pinned SHA — Codex C3)
- **Final consolidation**: `feature/wf-11-meet-recording-sync` → `main` via **normal merge** (NOT squash — preserves per-PR + per-file commit audit trail per CLAUDE.md "one commit per file" discipline; Codex C5)
- **Counsel-deferred-release gate**: `feature → main` final merge requires counsel sign-off PDF landed in repo OR explicit "deferred-release" tag (Codex C4)
- **Plan reference**: [reports/we-want-to-plan-modular-lollipop.md:1170-1180](../reports/we-want-to-plan-modular-lollipop.md#L1170-L1180) (topological ordering preserved at commit-level within PRs)

---

## Operating Procedure (per PR)

1. Claude drafts ALL spec/doc files for the PR (multiple files per PR; one commit per file per CLAUDE.md rule)
2. Claude runs `simplify` on the staged diff
3. Operator invokes `/claudex:review` with the PR-specific primer (recipes below)
4. Codex grills the diff; operator reviews findings, accepts or overrides each
5. Operator opens PR via `gh pr create` targeting `feature/wf-11-meet-recording-sync`
6. Operator reviews + merges the PR (normal merge, not squash)
7. Move to next PR — branch from updated `feature/wf-11-meet-recording-sync` HEAD (which now includes prior merged PRs)

**Skill semantics note** (corrected from prior runbook draft): Use **`/claudex:review`** for per-PR diff review (`claudex:review` skill reviews existing work). **`/claudex:loop` is NOT a real command** — earlier conversational shorthand was for the adversarial-loop discipline, not a specific slash command. The `/claudex:plan` skill is reserved for the FINAL integration review (plan-mode adversarial loop over the full feature-branch diff).

---

## PR-1 — Governance (1 PR, 4 commits)

**Deliverable**: Section 0 §4 "MIGRATE CONSUMERS" precursor / governance ratification
**Plan units**: U1 + U2 + U3 + U4 (UG bundle)
**Plan refs**: L142-179

| Commit | File | Plan section |
|---|---|---|
| 1 | `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md` (new) | U1 / L142-148 |
| 2 | `docs/SingleBrain_Substrate_Charter_v0.md` (edit §3.1 lines 24+48 + add §10.2.1) | U2 / L150-167 |
| 3 | `docs/SingleBrain_SOP_Deviations.md` (append #11) | U3 / L168-172 |
| 4 | `docs/SingleBrain_DecisionActionTracker.md` (append Pre-build Gate entries) | U4 / L173-179 |

**`/claudex:review` primer**:
```
/claudex:review Review the PR-1 Governance bundle for the verbatim-substrate-pivot plan. The PR contains 4 commits (one per file per CLAUDE.md "one commit per file" rule):
1. ADR-0002 documenting v5-pivot reversal (substrate owns verbatim, Drive ephemeral)
2. Charter §10.2.1 amendment introducing summary_chunk vs verbatim_chunk substrate primitives + Wave 3 collision bridge-column documentation + retroactive EU consent callout
3. SOP Deviation #11 logging the architectural reversal with compensating controls + concrete reversal-path
4. Pre-build Gate Tracker entries (3 passing + 1 deferred per Q9 non-meet adapter)

Grill these specifically:
(a) Terminology consistency across all 4 docs — `summary_chunk`, `verbatim_chunk`, `parent_utterance_id`, `utterance_chunk_seq` must appear identically wherever referenced
(b) ADR-0002 ↔ Charter ↔ SOP ↔ Tracker cross-references are bidirectional and consistent
(c) Charter §10.2.1 retroactive EU consent callout matches U6 §7.2.1 (will land in PR-3)
(d) SOP Deviation #11 reversal-path is concrete (BQ tombstone + Pinecone purge + v5 restore steps named)
(e) Pre-build Gate Tracker entries follow canonical format from `docs/adr/0001-pre-build-gate-design.md`

Plan pinned at SHA 5a09548, file reports/we-want-to-plan-modular-lollipop.md. Read it freely as context.
```

**Merge-readiness**: All 4 commits land; Codex grilling converges; operator approves; merge into `feature/wf-11-meet-recording-sync`. **Blocks PR-2** (governance is bedrock — substrate-contract specs in PR-2 reference ADR-0002 + Charter §10.2.1).

---

## PR-2 — Substrate Contracts (1 PR, 6 commits)

**Deliverable**: Section 0 §1 "PRESERVE" + §2 "INDEX" — canonical BQ schema + Pinecone namespace + K2 contract + Hermes resolver
**Plan units**: U8a + U8b + U16 + U11a + U11b + U10
**Plan refs**: L196-248, L330-378, L552-580

| Commit | File | Plan section |
|---|---|---|
| 1 | `reports/conference-transcripts-bq-pinecone-schema.md` (new) | U8a / L196-220 |
| 2 | `reports/pinecone-k2-client-contract.md` (new) | U8b / L222-248 |
| 3 | `reports/client-scope-assignments-substrate-primitive.md` (new) | U16 / L552-580 |
| 4 | `active/verification/fixtures/verbatim-pivot-seed.json` (new) | U11a / L348-356 |
| 5 | `active/verification/contract-tests/pinecone-k2-client-fixtures.json` (new) | U11b / L358-378 |
| 6 | `reports/hermes-citation-surface-migration-spec.md` (new) | U10 / L330-346 |

**`/claudex:review` primer** (includes BQ Gotcha block + cross-PR-drift mitigation):
```
/claudex:review Review the PR-2 Substrate Contracts bundle for the verbatim-substrate-pivot plan. The PR contains 6 commits (one per file). This is the canonical-store + cache + authz-contract substrate that all downstream consumer specs (PR-3) will reference.

Grill these specifically:

(a) BQ Gotchas in U8a's DDL specification — these are empirically-confirmed BQ failure modes:
    1. ALTER TABLE ADD COLUMN must NOT include DEFAULT clause — `... ADD COLUMN bar TIMESTAMP DEFAULT NULL` returns HTTP 400. Use `... ADD COLUMN bar TIMESTAMP` (nullable implicit).
    2. tabledata.insertAll does NOT apply DEFAULT values — every NOT NULL field must be explicit in streaming-insert payload.
    3. Sandbox tier blocks streaming entirely — verify billing-linked.
    4. tables.patch is the bq-CLI-broken fallback for ADD COLUMN (no bigquery.jobs.create perm needed).
    Empirically confirmed during G-B Layer-2 v1 step7 remediation 2026-05-24.
    Verify zero `DEFAULT NULL` clauses in any ADD COLUMN; verify streaming-insert sections explicitly list NOT NULL fields.

(b) Cross-PR contract integrity (U8a ↔ U16 ↔ U8b triangle — pre-flight adversarial Finding 5):
    - U8a's `conference_transcripts.client_slug` is a BRIDGE column, NOT the authz fact
    - U16's `client_scope_assignments.client_slug` IS the canonical authz fact
    - U8b's `pinecone_k2_client` consumes BOTH via the resolution chain: assignments lookup → residency_override check → counsel-gate check
    All three files must use identical column names + types + nullability + the residency_override_* columns must live ONLY in U16 (BLOCKER #3 of plan restructure)

(c) U11a fixture matches U8a schema shape (consumed by sb-preflight-receipts skill)
(d) U11b fixture covers all 6 result_class outcomes from U8b spec
(e) U10 α/β/γ phase cutover gates have explicit metric definitions; `hermes_citation_resolver_map` BQ table schema named

Plan pinned at SHA 5a09548, file reports/we-want-to-plan-modular-lollipop.md. PR-1 already merged into feature/wf-11-meet-recording-sync — Charter §10.2.1 + ADR-0002 are now in scope as inherited context.
```

**Merge-readiness**: All 6 commits land; Codex grilling converges; operator approves; merge. **Blocks PR-3** (consumer specs in PR-3 consume substrate contracts).

---

## PR-3 — Consumer & Compliance Specs (1 PR, 8 commits)

**Deliverable**: Section 0 §3 "BACKFILL" + §4 "MIGRATE CONSUMERS" — privacy rules + admin guide + ingest workflow + backfill + DR runbook + counsel gate + ops runbook
**Plan units**: U5 + U6 + U7 + U9 + U15 + U17 + U18
**Plan refs**: L181-200, L250-328, L536-550, L582-756

| Commit | File | Plan section |
|---|---|---|
| 1 | `.claude/agents/privacy-compliance-checker.md` (edit, add P9-P13) | U5 / L181-184 |
| 2 | `docs/SingleBrain_Admin_Data_Handling_Guide.md` (edit §2/§7.1/§49/§204) | U6 / L186-194 |
| 3 | `reports/wf11-verbatim-ingest-amendment-spec.md` (new) | U7 / L194-200 |
| 4 | `reports/wf-verbatim-backfill-workflow-spec.md` (new) | U9 / L250-328 |
| 5 | `reports/pinecone-re-embed-from-bq-runbook.md` (new) | U15 / L536-550 |
| 6 | `reports/affirmative-us-classification-counsel-gate.md` (new) | U17 / L582-685 |
| 7 | `reports/operator-on-call-degraded-mode-recovery-runbook.md` (new) | U18 main file / L687-756 |
| 8 | `docs/adr/0003-default-to-progress-p0-preempt-scheduling-discipline.md` (new) | U18 ADR-0003 sibling commit |
| 9 | `.github/workflows/k2-contract-test.yml` (new) | U18 CI workflow sibling commit |

**`/claudex:review` primer**:
```
/claudex:review Review the PR-3 Consumer & Compliance Specs bundle for the verbatim-substrate-pivot plan. The PR contains 9 commits (one per file). PR-1 (Governance) and PR-2 (Substrate Contracts) are already merged — all their files are in scope as inherited context.

Grill these specifically:

(a) BQ Gotchas in U9's backfill spec (same block as U8a — U9 specifies streaming-insert into conference_transcripts + conference_transcripts_quarantine):
    1. ALTER TABLE ADD COLUMN must NOT include DEFAULT clause — HTTP 400
    2. tabledata.insertAll does NOT apply DEFAULT values
    3. Sandbox tier blocks streaming — verify billing-linked
    4. tables.patch fallback exists
    Verify zero `DEFAULT NULL` in any DDL examples; verify streaming-insert sections explicitly list NOT NULL fields.

(b) U17 counsel-state-machine consumption of U16's residency_override_* columns — U17 must reference U16's columns by name, NOT redeclare them (BLOCKER #3 of plan restructure)

(c) U5 R7 P9-P13 references must resolve: P13 → `pinecone_query_audit` (U8a from PR-2); P12 → `vw_conference_ledger_hermes` (U10 from PR-2); P9 participant_consent_map → U8a schema

(d) U18 ADR-0003 DPP pattern references the 6 surfaces correctly + telemetry contract uses `pinecone_query_audit.event_type` (U8a from PR-2)

(e) U18 CI workflow YAML parses + correctly references U11b fixture path (from PR-2)

(f) U6 §7.2.1 retroactive EU consent callout matches Charter §10.2.1 (from PR-1)

(g) U7 webhook-driven trigger framing + R1/R2/R3 verification protocol citation

(h) U9 P-Probe-A/B receipts cited from disk (active/verification/probes/p-probe-{a,b}-2026-05-24.json) + reclaim sub-mode 5-step mechanism + multi-factor priority formula + quarantine taxonomy + DPP P0-preempt integration

(i) U15 dry-run sub-procedure named + cost model sized + degraded-mode contract referenced

Plan pinned at SHA 5a09548. PR-1 + PR-2 merged context active.
```

**Merge-readiness**: All 9 commits land; Codex grilling converges; operator approves; merge. **Blocks PR-4** (memos + index reference all prior PRs).

---

## PR-4 — Memos & Index (1 PR, 2 commits)

**Deliverable**: Decision-rationale memos + slug registration
**Plan units**: U14 + U12
**Plan refs**: L380-435

| Commit | File | Plan section |
|---|---|---|
| 1 | `reports/pinecone-tier-upgrade-rationale-2026-05-23.md` (new) | U14 / L380-430 |
| 2 | `reports/INDEX.md` (append 11 new slug rows) | U12 / L432-435 |

**`/claudex:review` primer**:
```
/claudex:review Review PR-4 Memos & Index bundle for the verbatim-substrate-pivot plan. The PR contains 2 commits. PR-1/PR-2/PR-3 are all merged — all their files are inherited context.

Grill these specifically:

(a) U14 Pinecone tier memo: 4-lens synthesis verdict consistent with plan §"4-Lens Pinecone tier upgrade assessment" (L860-879); 6 upgrade triggers named; cost projection sized (~$20.05/mo all-in steady-state); Builder-tier-acceptable rationale

(b) U12 INDEX.md rows: each row has slug + purpose + type + workstream + status + supersession-of fields; covers the 11 new reports introduced by this plan (U7, U8a, U8b, U9, U10, U14, U15, U16, U17, U18 main, plus this plan itself = 11)

(c) Cross-reference integrity — every slug appended in U12 corresponds to a file that exists in the feature branch after PR-1+2+3 merged

Plan pinned at SHA 5a09548. All prior PRs merged.
```

**Merge-readiness**: All 2 commits land; Codex grilling converges; operator approves; merge. **Last PR before Final Integration Review**.

---

## Final Integration Review (Codex C2)

After PR-4 merges, run ONE adversarial integration pass over the FULL feature-branch diff (`feature/wf-11-meet-recording-sync` vs `main`).

**Skill**: `/claudex:plan` (per operator decision 2026-05-24 — plan-mode adversarial loop catches cross-PR drift that per-PR `/claudex:review` cannot)

**Invocation**:
```
/claudex:plan Review the entire verbatim-substrate-pivot feature branch as if it were a single plan. The branch contains 4 merged PRs (PR-1 Governance, PR-2 Substrate Contracts, PR-3 Consumer & Compliance Specs, PR-4 Memos & Index) spanning ~25 file changes implementing the v5-pivot reversal per the spec plan at `reports/we-want-to-plan-modular-lollipop.md` (pinned at SHA 5a09548).

Run adversarial-loop discipline (default 3 rounds, more if findings warrant). Specifically check:

(1) Cross-PR terminology drift — does `summary_chunk` / `verbatim_chunk` / `parent_utterance_id` / `client_scope_assignments` / `residency_override_*` / `result_class` / `chunk_id` / `content_hash` appear identically across all files?

(2) File-existence integrity — every cross-reference in every spec doc must point to a file that actually exists on the feature branch. Specifically:
    - ADR-0002 referenced from Charter, SOP, Tracker, R7
    - U8a `pinecone_query_audit` DDL referenced from R7 P13, U18 telemetry contract, U10 audit log
    - U16 `client_scope_assignments` columns referenced from U8a bridge contract, U8b helper resolution, U17 state machine
    - U11a fixture referenced from U5 e2e
    - U11b fixture referenced from U18 CI workflow

(3) Unit-count check — plan canonical count at L133 is 16 PRs + 1 closeout-action. Feature branch ships 4 PRs collapsing those 16 units into deliverable-shape. Verify every plan unit (UG/U5/U6/U7/U8a/U8b/U9/U10/U11a/U11b/U12/U14/U15/U16/U17/U18) appears as at least one commit on the feature branch. U13 (MEMORY closeout) is explicitly NOT a repo PR — operator-scope action.

(4) Counsel/apply-gate status — is U17 counsel-signoff PDF landed in repo OR is the feature branch tagged for deferred-release? Plan §"Activation Sequence" L1133 makes counsel sign-off a gate for `feature → main` final merge.

(5) Apply-Plan Contract handoff — does the feature branch include the Apply-Plan Contract section (L1227-1256) intact + the 14 apply-unit IDs verbatim (10 production-state + 4 spec-propagation)?

(6) Pre-build Gate ratification — U4's Tracker rows show PASSING for BQ `conference_transcripts`, Pinecone `caio-engagements-transcripts`, BQ `client_scope_assignments`. DEFERRED entry for non-Meet adapter has `unblock_trigger=first_non_meet_verbatim_use_case`.

(7) Plan-SHA pin integrity — `git log -1 reports/we-want-to-plan-modular-lollipop.md` returns SHA 5a09548 (the plan-file commit), proving the plan was never mutated across the 4 PRs.

Findings should be advisory; operator decides on remediation. If findings warrant a 5th PR before main merge, surface that.
```

**Outcome paths**:
- **Clean integration review** → proceed to Counsel-Deferred-Release Gate
- **Findings warrant a PR-5 remediation** → draft PR-5 with corrections, repeat `/claudex:review` on PR-5, then re-run final integration
- **Critical drift** → reverse-engineer which PR introduced it; operator decides on revert-and-redraft vs forward-fix

---

## Counsel-Deferred-Release Gate (Codex C4)

Before merging `feature/wf-11-meet-recording-sync` → `main`:

**Required**: ONE of the following.

| Path | Condition | Effect |
|---|---|---|
| **A** Counsel signed off | U17 counsel-signoff PDF landed in `docs/counsel-signoff/<date>-verbatim-substrate.pdf` AND ADR-0002 amended to cite it AND SOP Deviation #11 status = `counsel-approved with conditions` | Full merge to main; substrate-policy adopted |
| **B** Deferred-release tag | Operator pushes git tag `deferred-release/verbatim-substrate-pivot-<date>` on `feature/wf-11-meet-recording-sync` HEAD | Feature branch stays alive; main merge BLOCKED until path A satisfied |
| **C** Counsel-rejection reversal | Counsel returned State B "pure reject" per U17 state machine | Reverse-path fires: delete feature branch, restore v5 pivot, SOP Deviation #11 status = `counsel-rejected` |

**Why this exists**: Codex `/co-validate` Finding 4 — merging to `main` adopts the substrate-policy. Without counsel gate, doc-only PRs blur into compliance-posture adoption. The deferred-release path lets the feature branch persist with full review history while gating policy adoption on counsel.

---

## Final Consolidation (Path A or B above)

- **Path A**: `git merge feature/wf-11-meet-recording-sync` into `main` via **normal merge** (NOT squash — preserves the 4 PRs as separate merge commits and individual file commits as audit trail per CLAUDE.md "one commit per file"; Codex C5)
- **Path B**: feature branch stays open; main merge deferred; revisit on counsel response
- **Path C**: reverse-path fires; feature branch deleted

After Path A consolidation:
- Apply Plan workstream begins separately (per plan L1232-1258 Apply-Plan Contract)
- Operator executes U13 MEMORY closeout (operator-scope action, not a repo PR)

---

## Cross-Session Continuity

Multi-PR drafting may span multiple Claude sessions. Between sessions:

1. End-of-session: invoke `session-handoff` skill (`docs/SingleBrain_Handoff_YYYY_MM_DD.md`)
2. Handoff documents: current PR-in-flight, last completed PR, any open `/claudex:review` findings unaddressed, branching state
3. Next session: start by reading the latest handoff + this runbook; resume at the PR-in-flight
4. **Plan SHA `5a09548` stays pinned** across all sessions — any session that finds the plan modified should HALT and surface to operator

If operator wants to pause for >1 week (e.g., awaiting counsel response):
- Push current feature branch state to remote
- Tag `pause-checkpoint/<date>` for explicit resumption marker
- Session-handoff doc notes the pause-checkpoint tag

---

## Parallel Operator Actions (No PR Dependency)

These can fire any time after PR-1 (or even before), per the existing handoff:

1. **Send counsel package** — [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](../reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md) to counsel for U17 sign-off (gates Counsel-Deferred-Release Gate path A)
2. **Execute U14 key rotation** — per [reports/u14-pinecone-key-rotation-procedure-2026-05-24.md](../reports/u14-pinecone-key-rotation-procedure-2026-05-24.md) (7-step operator runbook; gates apply-plan U8a-apply Pinecone namespace creation)

---

## No-Findings Convergence Rule

If Codex `/claudex:review` returns no findings on a PR's diff (expected for converged spec content), proceed directly to merge — no minimum-findings threshold required. The pre-dispatch convergence work (12 Codex passes on the plan + 6-lens + 5-lens reviews) means doc-only PRs often have nothing left to flag at the diff-review stage. This is signal, not a problem.

---

## Within-PR Internal Tier Ordering (Plan L1170)

The plan's 7-tier topological merge order is preserved at COMMIT-level within the 4 PRs (not at PR-level). Specifically:

| PR | Internal commit ordering (load-bearing) |
|---|---|
| PR-1 | U1 ADR-0002 → U2 Charter → U3 SOP → U4 Tracker (each references prior; commit chronology preserves dependency) |
| PR-2 | U16 (substrate primitive) → U8a (schema referencing U16) → U8b (contract referencing U8a + U16) → U10 (resolver) → U11a → U11b (fixtures referencing U8b) |
| PR-3 | U18 (ops + ADR-0003 + CI) → U17 (consumes U16 columns) → U6 → U5 → U7 → U15 → U9 (consumes everything) |
| PR-4 | U14 → U12 (INDEX append covers all prior) |

This preserves the dependency-graph from plan L1170-1180 even though the wrapper PRs are flat.

---

## Pre-Flight Adversarial Findings Status

The pre-flight adversarial review (2026-05-24, before pivot to per-PR Codex review) returned 13 findings. Reconciliation against the 4-PR shape:

| # | Pre-flight finding | Status under 4-PR shape |
|---|---|---|
| 1 (CRITICAL) | Plan-file mutation race | RESOLVED — PLAN_PIN_SHA `5a09548` + read-only contract in every primer + verification in Final Integration Review item 7 |
| 2 (HIGH) | Adversarial reviewers indistinguishable | RESOLVED — `/claudex:review` plays adversarial role natively; no separate adversarial layer |
| 3 (HIGH) | U17 ops lens missing | MITIGATED — U17 + U18 (ops runbook) co-located in PR-3 with shared Codex review pass |
| 4 (HIGH) | BQ gotcha not in U8a/U9 prompts | RESOLVED — Gotcha block in PR-2 (U8a) + PR-3 (U9) primers |
| 5 (HIGH) | U8a ↔ U16 ↔ U8b cross-drift | RESOLVED — U8a + U16 + U8b co-located in PR-2 with shared Codex review pass on the triangle |
| 6-13 (MEDIUM/LOW) | Various | Mooted or absorbed by 4-PR collapse |

## Codex /co-validate Findings Integration (2026-05-24)

| # | Codex finding | Integration |
|---|---|---|
| C1 | 16-PR structure overbuilt for spec-only work | ACCEPTED — collapsed to 4 PRs per Section 0 "4 Deliverables" framing |
| C2 | No real integration gate | ACCEPTED — Final Integration Review section added |
| C3 | Branching from pinned SHA stale for cross-tier | ACCEPTED — PR-2/3/4 branch from latest merged feature HEAD |
| C4 | Counsel gating under-specified | ACCEPTED — Counsel-Deferred-Release Gate section added |
| C5 | Squash-merge loses audit trail | ACCEPTED — normal merge required for `feature → main` |
