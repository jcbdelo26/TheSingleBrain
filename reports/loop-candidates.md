# sb-autonomous-loop Candidate Registry

**Source plan**: `reports/we-want-to-plan-modular-lollipop.md` (16-PR verbatim-substrate-pivot)  
**Last updated**: 2026-05-25  
**Cross-checked**: `git ls-files reports/*.md` vs `reports/INDEX.md` — 4 already-authored units excluded (U8a, U8b, U10, U16)  
**Denylist exclusions**: UG (U1–U4), U12 — touch hardcoded denylist paths; operator must run manually  
**Eligible candidates**: 10 (C1–C10)

---

## Eligible Candidates

### C1 — U5: Privacy-Compliance Agent P9–P13 Rules

```
target: .claude/agents/privacy-compliance-checker.md
last-run: 2026-05-25 run 20260525-1944-c1ab — approved, commit ffd6d11
```

**Acceptance signal**: `grep -c "P9\|P10\|P11\|P12\|P13" .claude/agents/privacy-compliance-checker.md` returns ≥5

**File allowlist**:
- `.claude/agents/privacy-compliance-checker.md`

**4-criterion eval**:
1. ✅ Bounded blast radius — single agent definition file; no denylist path
2. ✅ Acceptance signal exists — grep count for P9–P13 rules is verifiable
3. ✅ Decision-free interior — rules derived from SOP Deviation #11 + ADR-0002; no new policy invention needed
4. ✅ Operator-gated only at boundaries — G1 + G4 are the only pauses

---

### C2 — U6: Admin Data Handling Guide §2/§9 Amendments

```
target: docs/SingleBrain_Admin_Data_Handling_Guide.md
last-run:
```

**Acceptance signal**: `grep -c "verbatim\|metadata\.text\|Pinecone" docs/SingleBrain_Admin_Data_Handling_Guide.md` returns ≥3 AND file exists

**File allowlist**:
- `docs/SingleBrain_Admin_Data_Handling_Guide.md`

**4-criterion eval**:
1. ✅ Bounded blast radius — single doc file; no denylist path
2. ✅ Acceptance signal exists — grep count verifiable
3. ✅ Decision-free interior — amendments flow directly from SOP Deviation #11 verbatim-pivot approval; no new policy calls
4. ✅ Operator-gated only at boundaries

---

### C3 — U7: WF-11 Verbatim Ingest Amendment Spec (NEW)

```
target: reports/wf11-verbatim-ingest-amendment-spec.md
last-run: 2026-05-25 run 20260525-1829-717c — approved, commit 7fdcf52
```

**Acceptance signal**: file exists AND `grep -c "metadata\.text\|chunk_seq\|content_hash\|K2\|client_slug" reports/wf11-verbatim-ingest-amendment-spec.md` returns ≥5

**File allowlist**:
- `reports/wf11-verbatim-ingest-amendment-spec.md`

**4-criterion eval**:
1. ✅ Bounded blast radius — new doc-only file in reports/; no denylist path
2. ✅ Acceptance signal exists — structural grep verifiable
3. ✅ Decision-free interior — spec content fully determined by SOP Deviation #11 + ADR-0002 + K2 rule + we-want-to-plan-modular-lollipop.md §U7; no undecided policy
4. ✅ Operator-gated only at boundaries

---

### C4 — U9: Verbatim Backfill Workflow Spec (NEW)

```
target: reports/wf-verbatim-backfill-workflow-spec.md
last-run: 2026-05-25 run 20260525-1954-0e80 — approved, commit adf8363
```

**Acceptance signal**: file exists AND `grep -c "backfill\|conference_ledger\|backfill_state\|content_hash" reports/wf-verbatim-backfill-workflow-spec.md` returns ≥4

**File allowlist**:
- `reports/wf-verbatim-backfill-workflow-spec.md`

**4-criterion eval**:
1. ✅ Bounded blast radius — new doc-only file in reports/; no denylist path
2. ✅ Acceptance signal exists — grep count verifiable
3. ✅ Decision-free interior — backfill design flows from G-B Layer-2 v1 applied schema (2026-05-24) + we-want-to-plan-modular-lollipop.md §U9; no undecided architectural choices
4. ✅ Operator-gated only at boundaries

---

### C5 — U11a: Verbatim Pivot Verification Fixture (NEW)

```
target: active/verification/fixtures/verbatim-pivot-seed.json
last-run:
```

**Acceptance signal**: file exists AND `python -c "import json,sys; d=json.load(open('active/verification/fixtures/verbatim-pivot-seed.json')); assert len(d.get('records',[])) >= 3 and all('metadata' in r and 'text' in r['metadata'] for r in d['records'])"` exits 0

**File allowlist**:
- `active/verification/fixtures/verbatim-pivot-seed.json`

**4-criterion eval**:
1. ✅ Bounded blast radius — new fixture file; no denylist path
2. ✅ Acceptance signal exists — Python structural assertion verifiable
3. ✅ Decision-free interior — fixture schema fully specified by ADR-0002 + conference-transcripts-bq-pinecone-schema.md; no undecided fields
4. ✅ Operator-gated only at boundaries

---

### C6 — U11b: Pinecone K2 Client Contract Fixtures (NEW)

```
target: active/verification/contract-tests/pinecone-k2-client-fixtures.json
last-run:
```

**Acceptance signal**: file exists AND `python -c "import json,sys; d=json.load(open('active/verification/contract-tests/pinecone-k2-client-fixtures.json')); assert len(d.get('fixtures',[])) >= 2 and all('client_slug' in f for f in d['fixtures'])"` exits 0

**File allowlist**:
- `active/verification/contract-tests/pinecone-k2-client-fixtures.json`

**4-criterion eval**:
1. ✅ Bounded blast radius — new fixture file; no denylist path
2. ✅ Acceptance signal exists — Python structural assertion verifiable
3. ✅ Decision-free interior — K2 contract fully specified by ADR-0002 + reports/pinecone-k2-client-contract.md (already on branch); no policy invention needed
4. ✅ Operator-gated only at boundaries

---

### C7 — U14: Pinecone Tier Upgrade Rationale Memo (NEW)

```
target: reports/pinecone-tier-upgrade-rationale-2026-05-23.md
last-run:
```

**Acceptance signal**: file exists AND `grep -c "serverless\|Standard\|pod\|capacity\|cost" reports/pinecone-tier-upgrade-rationale-2026-05-23.md` returns ≥4

**File allowlist**:
- `reports/pinecone-tier-upgrade-rationale-2026-05-23.md`

**4-criterion eval**:
1. ✅ Bounded blast radius — new doc-only file in reports/; no denylist path
2. ✅ Acceptance signal exists — grep count verifiable
3. ✅ Decision-free interior — rationale is retrospective documentation of an already-made decision (upgrade completed 2026-05-23); no new decisions needed
4. ✅ Operator-gated only at boundaries

---

### C8 — U15: Pinecone Re-Embed from BQ Runbook (NEW)

```
target: reports/pinecone-re-embed-from-bq-runbook.md
last-run:
```

**Acceptance signal**: file exists AND `grep -c "re-embed\|backfill\|conference_ledger\|embedding_model\|content_hash" reports/pinecone-re-embed-from-bq-runbook.md` returns ≥5

**File allowlist**:
- `reports/pinecone-re-embed-from-bq-runbook.md`

**4-criterion eval**:
1. ✅ Bounded blast radius — new doc-only file in reports/; no denylist path
2. ✅ Acceptance signal exists — grep count verifiable
3. ✅ Decision-free interior — runbook content determined by G-B Layer-2 v1 schema + verbatim-pivot plan; no undecided operational steps
4. ✅ Operator-gated only at boundaries

---

### C9 — U17: US Classification Counsel Gate Spec (NEW)

```
target: reports/affirmative-us-classification-counsel-gate.md
last-run:
```

**Acceptance signal**: file exists AND `grep -c "counsel\|US person\|classification\|gate\|authorization" reports/affirmative-us-classification-counsel-gate.md` returns ≥5

**File allowlist**:
- `reports/affirmative-us-classification-counsel-gate.md`

**4-criterion eval**:
1. ✅ Bounded blast radius — new doc-only file in reports/; no denylist path
2. ✅ Acceptance signal exists — grep count verifiable
3. ✅ Decision-free interior — spec scope defined in we-want-to-plan-modular-lollipop.md §U17; documents the gate structure, does not make the legal determination (which is counsel's role)
4. ✅ Operator-gated only at boundaries

---

### C10 — U18: Operator On-Call Degraded-Mode Recovery Runbook (NEW — 3 files)

```
target: reports/operator-on-call-degraded-mode-recovery-runbook.md
last-run:
```

**Acceptance signal**: 
- `reports/operator-on-call-degraded-mode-recovery-runbook.md` exists AND `grep -c "degraded\|DPP\|P0\|on-call\|recovery" reports/operator-on-call-degraded-mode-recovery-runbook.md` returns ≥5
- `docs/adr/0003-default-to-progress-p0-preempt-scheduling-discipline.md` exists
- `.github/workflows/k2-contract-test.yml` exists AND `grep "k2\|client_slug\|contract" .github/workflows/k2-contract-test.yml` returns ≥1 match

**File allowlist**:
- `reports/operator-on-call-degraded-mode-recovery-runbook.md`
- `docs/adr/0003-default-to-progress-p0-preempt-scheduling-discipline.md`
- `.github/workflows/k2-contract-test.yml`

**4-criterion eval**:
1. ✅ Bounded blast radius — 3 new files; no denylist path (ADR slot 0003 confirmed available on branch as of 2026-05-25 — verify with `ls docs/adr/` before run)
2. ✅ Acceptance signal exists — 3 structural assertions, all verifiable
3. ✅ Decision-free interior — DPP discipline defined in we-want-to-plan-modular-lollipop.md §U18; ADR 0003 documents an already-agreed design; no mid-flight policy calls
4. ✅ Operator-gated only at boundaries

---

## Denylist Exclusions (Operator Must Run Manually)

These units touch hardcoded denylist paths. The autonomous loop **cannot** execute them. Operator must author/apply directly.

| Unit | Denylist path(s) touched | Criterion 1 | Notes |
|------|--------------------------|-------------|-------|
| **UG (U1+U2+U3+U4)** — Governance Bundle | `docs/SingleBrain_Substrate_Charter_v0.md` (U2), `docs/SingleBrain_SOP_Deviations.md` (U3), `docs/SingleBrain_DecisionActionTracker.md` (U4) | ❌ | U1 (ADR-0002 amendment) is doc-only and could be loop-eligible if separated; UG as a bundle fails due to U2/U3/U4 |
| **U12** — INDEX Registration + Orphan Cleanup | `reports/INDEX.md` | ❌ | Must be run manually via `/sb-closeout` Phase 2 step 7; awaiting D3 operator confirmation (21 orphan rows) |

---

## Already Authored on Branch (Skip — Do Not Re-Nominate)

These files exist on `feature/wf-11-meet-recording-sync` and must NOT be re-nominated by the bounded scan. Cross-checked via `git ls-files reports/*.md` 2026-05-25.

| Unit | File | Status | Evidence |
|------|------|--------|----------|
| **U8a** | `reports/conference-transcripts-bq-pinecone-schema.md` | Committed | SHA `80582b5`, 2026-05-24, Opus 4.7 |
| **U8b** | `reports/pinecone-k2-client-contract.md` | Untracked orphan | Present on disk; not in INDEX |
| **U10** | `reports/hermes-citation-surface-migration-spec.md` | Untracked orphan | Present on disk; not in INDEX |
| **U16** | `reports/client-scope-assignments-substrate-primitive.md` | Untracked orphan | Present on disk; not in INDEX |

---

## Pre-Run Checklist (Run Before Each Loop Invocation)

1. `git ls-files reports/*.md | sort` — verify no new orphans match a C1–C10 target filename (would indicate prior session authored it without committing)
2. `ls docs/adr/` — verify ADR slot 0003 still available before running C10
3. `ls active/verification/fixtures/ active/verification/contract-tests/` — verify C5/C6 target dirs exist (create with `mkdir -p` if absent)
4. `ls .github/workflows/` — verify `.github/workflows/` dir exists before running C10
