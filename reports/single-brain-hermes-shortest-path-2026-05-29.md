# Single Brain + Hermes Shortest Path Plan - 2026-05-29

**Status:** Planning-only canonical prep. This does not authorize live n8n, BigQuery, Pinecone, Slack, or HITL Ops execution.

**Scope boundary:** Single Brain may update source-of-truth docs and prep buildable Phase 0 artifacts. HITL Ops Hermes AI Council Agent work is limited to canonical docs, handoffs, and scaffold planning unless separately authorized. No plans or tasks inside HITL Ops are executed by this report.

## Verdict

Development can continue today, but only on the prep/control-plane surfaces:

- Single Brain Wave A proof path: A1 resolved (SHIPPED 2026-05-29), A4 prep, and the historical `client_slug` populate-pass path.
- Hermes Phase 0: fixtures, helper contract prep, launch-ledger scaffolding, analyzer constraints, release/compatibility matrix planning.
- Hermes Phase 1 production: still NO-GO until A1, A4, live populate-pass, WF-02 producer or explicit verbatim-substrate replacement, K2 helper, consent, identity, allowlist, counsel, release, rollback, kill-switch, and launch-ledger gates are green with fresh evidence.

## Current State

| Surface | Current state | Planning implication |
|---|---|---|
| A2 `radiant-meadow-bison` | Shipped | No longer a blocker for Hermes planning. |
| A3 `lustrous-cascade-otter` | Structurally live in WF-11; targeted post-apply smoke green | Forward-ingest runtime blocker is cleared by authorized smoke; organic production-meeting observation should still be recorded when it happens. |
| A1 `brisk-clover-fjord` | SHIPPED 2026-05-29 (real apply; both BQ tables created, `numRows=0`; `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`) | A1 no longer blocks A4 readiness; A4 still needs its own fire-prep + populate-pass disposition before live fire. |
| A4 `velvet-harbor-falcon` | Prep-only / NO-GO for live fire | A4 clone/design prep can continue, but live fire waits for A1 proof and A4 fire-prep receipts. |
| Historical `client_slug` populate-pass | C11 spec + fixture landed; no live populate-pass receipt | Can drive Phase 0 helper/fixture work; cannot authorize historical K2 reads yet. |
| WF-02 / replacement producer | NO-GO unless WF-02 is freshly re-probed or explicitly superseded by the verbatim substrate producer | Phase 1 cannot assume embedded-row production from stale WF-02 state. |
| Hermes Phase 0 | GO for docs, fixtures, helper contract, launch-ledger scaffolding | Buildable today if kept out of production surfaces. |
| Hermes Phase 1 | NO-GO | Do not launch, smoke, promote, or mutate production Hermes flows. |

## Prior Autonomous-Loop Evidence To Carry Forward

These are established loop paths that should be referenced before spinning new long-running work:

| Path | Outcome | Use today |
|---|---|---|
| `reports/autonomous-loops/20260529-0142-296a7/00-discovery.md` through `06-rollout.md` | C11 approved rollout: `reports/client-slug-populate-pass-historical-k2-spec.md` + `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json` | Primary input for historical-summary `client_slug` populate-pass planning and Hermes Phase 0 K2 fixture alignment. |
| `reports/autonomous-loops/20260525-2050-4952/` | C5 U11a fixture signal audit + registry amendment; rollout left commit sequence follow-ups | Pattern for substrate-truth-aware fixture validation and acceptance-signal drift control. |
| `reports/autonomous-loops/20260525-1954-0e80/` | C4 U9 WF-Verbatim-Backfill spec approved and merged | Primary A4 design ancestor; use before creating new A4 backfill planning. |
| `reports/autonomous-loops/20260525-1944-c1ab/` | C1 privacy/compliance P9-P13 rules approved and merged | Privacy launch-gate context for Hermes consent, DSAR, counsel, and Pinecone audit behavior. |
| `reports/autonomous-loops/20260525-1829-717c/` | C3 U7 WF-11 verbatim ingest amendment spec approved and merged | A3 predecessor; use to avoid re-litigating X0-X7 design history. |
| `reports/autonomous-loops/20260525-1728-3168/` | Rejected because U8a was already authored; zero edits applied | Process guard: discovery must check tracked files before nominating a candidate. |
| `reports/autonomous-loops/20260525-1727-9b4f/` | Approved ADR follow-up rollout; surfaced parallel-loop collision checks | Process guard for future long-loop worktree collision and ADR-slot checks. |
| `E:\HITL Ops\.claude\claudex\20260528-a3-applied-alignment` | HITL Ops A3-applied freshness alignment loop | Evidence that HITL Ops plan text is rebased onto A3/C11 state; do not execute it from Single Brain. |
| `E:\HITL Ops\.claude\claudex\20260527-133934-ff784c` | HITL Ops ops/SRE follow-up review loop | Prior Hermes review evidence; doc-only reference. |
| `E:\HITL Ops\.claude\claudex\20260527-123926-ffbb8e` | HITL Ops initial Hermes review loop | Prior Hermes review evidence; doc-only reference. |

## What We Can Build Today

| Track | Can do now | Stop line |
|---|---|---|
| Source-of-truth cleanup | Register the C11 populate-pass spec and this shortest-path plan in `reports/INDEX.md`; keep current handoff/EOW framing intact | Do not rewrite older frozen baselines. |
| A1 proof prep | Prepare the decision gate and evidence checklist for a real A1 apply or equivalent live BigQuery proof | Do not run A1 apply without explicit live authorization. |
| A4 prep | Refine clone-only A4 fire-prep, Bucket-C receipts, resolver/reconciliation expectations, and LU3 Drive quota controls | Do not live-fire A4 until A1 proof exists. |
| Populate-pass prep | Use C11 spec + fixture to define owner, receipt path, skip buckets, and K2 verification criteria | Do not write Pinecone metadata or claim live populate-pass success. |
| Hermes Phase 0 | Align docs/scaffolds for read-only analyzer, managed `pinecone_k2_client`, U11b fixture matrix, launch ledger, release manifest, compatibility matrix, N/N-1 drain, code hash, tenant/stage kill switches | Do not execute HITL Ops tasks, instantiate production workflows, or run Phase 1 smoke. |
| Long-loop planning | Prepare a future `sb-autonomous-loop` candidate only if it has bounded files, a hard acceptance signal, decision-free interior, and operator gates | Do not start a new loop without G1/G4 approval. |

## Shortest Path

1. **Lock the planning SoT.** Register the C11 spec and this plan in `reports/INDEX.md`. This is safe today and keeps future sessions from missing the current blockers.
2. **Resolve A1.** Get explicit authorization for real A1 apply or an equivalent live BigQuery proof. Required evidence: preflight receipt, validateOnly/clone result if applicable, DDL apply receipt or table-shape proof for both A1 tables, and a handoff/INDEX update.
3. **Move A4 from prep-only to fire-ready.** After A1 proof, run A4 fire-prep receipts, R3/clone validation, resolver/reconciliation checks, quota controls, and KI-15/DPP-ADR disposition. Live fire remains a separate gate.
4. **Execute the historical `client_slug` populate-pass only after its owner/receipt/K2 criteria are explicit.** C11 gives the dry-run contract: ledger-promoted Meet summaries, `client_scope_assignments` as source of authorization truth, `hermes_authorization.client_slug` as Hermes grant surface, and explicit skip buckets. Runtime proof still needs live receipt and K2 verification.
5. **Resolve the producer surface.** Freshly re-probe WF-02 or explicitly designate the verbatim substrate as the replacement producer before any Hermes Phase 1 claim depends on embedded rows.
6. **Keep Hermes in Phase 0 until the launch ledger is machine-checkable.** The launch ledger must carry current owner, command/query, evidence path, freshness expiry, dependency order, rollback contact, and on-call action guide for every gate.
7. **Only then consider Hermes Phase 1.** M-canary can prove summary-path plumbing; M-verbatim is the product promise and waits for a post-A3 forward-ingested call or A4-reclaimed history with valid citations and K2 grants.

## Required Evidence To Move Gates

| Gate | Required evidence | Owner surface |
|---|---|---|
| A1 applied | Real A1 apply-result receipt or equivalent live BigQuery proof for `conference_transcripts_quarantine` and `conference_doc_reachability_audit` | Single Brain |
| A4 fire-ready | Bucket-C fire-prep receipts, clone/R3 validation, quota/reconciliation proof, and A1 proof | Single Brain |
| Populate-pass runtime | Live receipt proving populate/skip buckets, plus K2 verification against affected historical records | Single Brain + operator |
| WF-02 / producer replacement | Fresh WF-02 probe receipt or explicit source-of-truth decision that the verbatim substrate replaces WF-02 for Hermes Phase 1 production | Single Brain + HITL Ops |
| Hermes helper | `pinecone_k2_client` implementation passing U11b `query` / `fetch` / `describe_index_stats` fixtures, including denial and bypass cases | HITL Ops Phase 0 docs/scaffold first |
| Consent and identity | Tests proving server-side identity binding and consent-before-hydration | HITL Ops Phase 0 docs/scaffold first |
| Launch readiness | Machine-checkable launch ledger with fresh evidence and rollback/on-call metadata | HITL Ops Phase 0 docs/scaffold first |

## Ralphy / Loop Execution Note

`Ralphy` is available in the current Codex session as a user-level autonomous coding loop. The executable PRD for this plan is `reports/ralphy-single-brain-hermes-loop-tasks-2026-05-29.md`. The first Ralphy pass must be dry-run/no-commit only:

```powershell
ralphy --codex --dry-run --no-commit --prd reports/ralphy-single-brain-hermes-loop-tasks-2026-05-29.md --max-iterations 1
```

Do not run a committing or non-dry Ralphy pass until the operator reviews the dry-run output and explicitly authorizes follow-up execution. The Single Brain-native long-loop mechanism remains `sb-autonomous-loop`, and it remains gate-controlled: no new `sb-autonomous-loop` run should start until the candidate passes the four-criterion gate and the operator approves both G1 candidate-pick and G4 rollout. For today, Ralphy may consume the structured PRD task list for docs-only prep while the C11 rollout remains the source evidence for the A1 -> A4 -> populate-pass -> Hermes Phase 0 sequence.

## Do Not Cross

- Do not execute any HITL Ops plan or task from this Single Brain planning pass.
- Do not live-apply A1, A4, populate-pass, or Hermes without explicit authorization.
- Do not claim historical Hermes reads are ready until live populate-pass and K2 verification receipts exist.
- Do not let the analyzer access raw Pinecone, BigQuery base tables, Slack mutation, helper credentials, caller identity, or inferred `client_slug`.
- Do not treat A3 targeted-smoke green as Hermes production readiness.
