# Ralphy Task List - Single Brain + Hermes Shortest Path - 2026-05-29

**Source plan:** `E:\The Single Brain\reports\single-brain-hermes-shortest-path-2026-05-29.md`

**Execution mode:** Ralphy PRD task file. First pass must run dry-run/no-commit only:

```powershell
ralphy --codex --dry-run --no-commit --prd reports/ralphy-single-brain-hermes-loop-tasks-2026-05-29.md --max-iterations 1
```

**Status:** Planning/control-plane only. This task list does not authorize live n8n, BigQuery, Pinecone, Drive, Slack, GitHub PR, HITL Ops workflow, or production Hermes execution.

## Global Guardrails

- Work from `E:\The Single Brain`.
- Do not execute plans or tasks inside `E:\HITL Ops`.
- Do not touch secrets, credentials, tokens, `.secrets/`, runtime config, provider state, or live workflow state.
- Do not run A1, A4, populate-pass, WF-02 probes, Pinecone writes, BigQuery DDL, Slack actions, or Hermes production smoke.
- Do not commit, branch, push, create PRs, or use browser automation.
- Treat `docs/SingleBrain_Handoff_2026_05_29_a1_evidence_a4_prep.md` as the current Single Brain handoff unless a newer handoff exists.
- Preserve the current production truth: A3 targeted-smoke green does not make Hermes production ready.

## Source-Of-Truth Inputs

Read these before editing:

- `reports/single-brain-hermes-shortest-path-2026-05-29.md`
- `docs/SingleBrain_Handoff_2026_05_29_a1_evidence_a4_prep.md`
- `docs/SingleBrain_EOW_2026_05_29.md`
- `reports/client-slug-populate-pass-historical-k2-spec.md`
- `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json`
- `active/verification/brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json`
- `reports/autonomous-loops/20260529-0142-296a7/06-rollout.md`

Read-only HITL Ops anchors are allowed for status verification only:

- `E:\HITL Ops\agents-rnd\council-calls\HERMES_MERGE_READINESS_HANDOFF_2026_05_28_A3_APPLIED.md`
- `E:\HITL Ops\PLAN.md`
- `E:\HITL Ops\reports\whats-left-execution-plan.md`

## Ralphy Executable Checklist

- [x] Refresh `reports/single-brain-hermes-shortest-path-2026-05-29.md` so its Ralphy section points to this PRD, requires dry-run/no-commit first, and keeps `sb-autonomous-loop` gated by G1/G4.
- [x] Create `reports/a1-apply-proof-decision-packet-2026-05-29.md` as a docs-only A1 decision packet with explicit authorization and evidence requirements.
- [x] Create `reports/a4-clone-only-prep-checklist-2026-05-29.md` as a docs-only A4 prep checklist that stops before live fire.
- [x] Create `reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md` as a docs-only runtime receipt criteria packet derived from the C11 dry-run contract.
- [x] Create `reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md` as a Single Brain-side HITL Ops consumption packet that does not execute HITL Ops tasks.
- [x] Run local validation only: `git diff --check` and `rg` assertions listed in Task 6.

## Task 0 - Preflight And Collision Check

**Goal:** Verify the workspace is safe for a docs-only Ralphy loop.

**Allowed writes:** none.

**Actions:**

1. Run `git status --short`.
2. Run `git worktree list`.
3. Check for any active `ralphy` process.
4. If another Ralphy/autonomous loop is active in this same workspace, stop and report overlap.

**Acceptance signal:**

```powershell
git status --short -- reports/single-brain-hermes-shortest-path-2026-05-29.md reports/ralphy-single-brain-hermes-loop-tasks-2026-05-29.md reports/INDEX.md
```

## Task 1 - Refresh The Source Plan's Ralphy Section

**Goal:** Keep the source plan current now that the Ralphy skill and CLI are available.

**Allowed writes:**

- `reports/single-brain-hermes-shortest-path-2026-05-29.md`

**Required edit:**

- Replace the stale "Ralphy not discoverable" language with a Ralphy execution note that points to this PRD, requires dry-run/no-commit first, and keeps `sb-autonomous-loop` as the gated Single Brain-native loop alternative.

**Acceptance signal:**

```powershell
rg -n "Ralphy.*available|dry-run|no-commit|ralphy-single-brain-hermes-loop-tasks-2026-05-29|sb-autonomous-loop" reports/single-brain-hermes-shortest-path-2026-05-29.md
```

## Task 2 - Create A1 Proof Decision Packet

**Goal:** Create a docs-only A1 decision packet that makes the next authorized A1 action unambiguous.

**Allowed writes:**

- `reports/a1-apply-proof-decision-packet-2026-05-29.md`

**Required content:**

- Current A1 state: NO-GO evidence recovery found no apply-result receipt and no `brisk-clover-fjord-DDL-apply-*` workflow.
- Two permitted paths: real A1 apply with explicit authorization, or equivalent live BigQuery proof for both A1 target tables.
- Required evidence fields for an apply receipt.
- Stop line: no A4 fire-prep from an unproven A1 premise.

**Acceptance signal:**

```powershell
rg -n "A1|NO-GO|brisk-clover-fjord|conference_transcripts_quarantine|conference_doc_reachability_audit|A4|explicit authorization" reports/a1-apply-proof-decision-packet-2026-05-29.md
```

## Task 3 - Create A4 Clone-Only Prep Checklist

**Goal:** Create a clone-only A4 prep checklist that Ralphy or a future agent can execute without live fire.

**Allowed writes:**

- `reports/a4-clone-only-prep-checklist-2026-05-29.md`

**Required content:**

- A4 is prep-only until A1 proof exists.
- Required Bucket-C fire-prep receipts.
- R3/clone validation checklist.
- Resolver/reconciliation expectations.
- LU3 Drive quota and shared quota-coordinator reminders.
- Stop line: no live A4 fire.

**Acceptance signal:**

```powershell
rg -n "A4|clone-only|Bucket-C|R3|resolver|reconciliation|LU3|quota|no live A4 fire" reports/a4-clone-only-prep-checklist-2026-05-29.md
```

## Task 4 - Create Populate-Pass Runtime Receipt Criteria

**Goal:** Convert the C11 dry-run contract into runtime receipt criteria without running the populate-pass.

**Allowed writes:**

- `reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md`

**Required content:**

- First-pass corpus: ledger-promoted Meet records only.
- Canonical source: `client_scope_assignments`.
- Hermes grant surface: `hermes_authorization.client_slug`.
- Required populate and skip buckets, including `skip_ambiguous_assignment`.
- K2 verification criteria against affected historical records.
- Stop line: no Pinecone metadata write and no historical read authorization from this document alone.

**Acceptance signal:**

```powershell
rg -n "ledger-promoted|client_scope_assignments|hermes_authorization.client_slug|skip_no_assignment|skip_multiple_active_assignments|skip_ambiguous_assignment|reject_inferred_slug_source|K2|no Pinecone metadata write" reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md
```

## Task 5 - Create Hermes Phase 0 Handoff Packet

**Goal:** Produce a Single Brain-side packet that HITL Ops can consume later without executing HITL Ops tasks now.

**Allowed writes:**

- `reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md`

**Required content:**

- Read-only analyzer constraints.
- `pinecone_k2_client` helper boundary.
- U11b fixture matrix requirements.
- Consent-before-hydration and server-side identity-binding requirements.
- Launch-ledger scaffold requirements.
- WF-02 or verbatim-substrate replacement producer gate.
- Phase 1 NO-GO statement.
- Stop line: do not execute tasks inside HITL Ops.

**Acceptance signal:**

```powershell
rg -n "read-only analyzer|pinecone_k2_client|U11b|consent-before-hydration|server-side identity|launch ledger|WF-02|Phase 1 NO-GO|do not execute" reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md
```

## Task 6 - Local Validation Only

**Goal:** Verify all docs created by this PRD are internally consistent.

**Allowed writes:** none.

**Validation commands:**

```powershell
git diff --check -- reports/single-brain-hermes-shortest-path-2026-05-29.md reports/a1-apply-proof-decision-packet-2026-05-29.md reports/a4-clone-only-prep-checklist-2026-05-29.md reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md
rg -n "NO-GO|explicit authorization|no live|do not execute|Phase 0|Phase 1" reports/single-brain-hermes-shortest-path-2026-05-29.md reports/a1-apply-proof-decision-packet-2026-05-29.md reports/a4-clone-only-prep-checklist-2026-05-29.md reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md
```

## Done Definition

The Ralphy loop is considered complete only when:

- All requested docs exist or the run explicitly stops at a guardrail.
- Every acceptance signal passes.
- No live runtime action was executed.
- No HITL Ops task was executed.
- No commit was made.
- The final report lists changed files and any unresolved gates.
