# 00-discovery — Run `20260525-1829-717c`

**Registry**: `reports/loop-candidates.md` (committed `455180c`, 2026-05-25)  
**Scan type**: registry (not bounded scan — registry present and <14 days old)  
**Pre-run checklist**: passed (see below)  
**Candidates surfaced**: 10 from registry; 5 shown at G1 (top 5 by ✅ count)

---

## Pre-run checklist results

| Check | Result |
|---|---|
| `git ls-files reports/*.md` vs C1–C9 targets | ✅ None pre-exist — no false-nomination risk |
| ADR slot 0003 available (`ls docs/adr/`) | ✅ Only 0001 + 0002 present; slot 0003 free |
| `active/verification/fixtures/` exists | ✅ Directory present; C5 target dir ready |
| `active/verification/contract-tests/` exists | ✅ Directory present; C6 target dir ready |
| `.github/workflows/` exists | ⚠ ABSENT — `.github/workflows/k2-contract-test.yml` (C10 allowlist) has no parent dir. C10 dry-run will need to `mkdir -p .github/workflows/` before writing. Flag at G1. |

---

## Candidate evaluations (all 10)

> 5 candidates presented at G1 (per gate-format.md cap); remainder listed here for future runs.

### C1 — U5: Privacy-Compliance Agent P9–P13 Rules

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | `.claude/agents/privacy-compliance-checker.md` only; no denylist path |
| 2. Acceptance signal | ✅ | `grep -c "P9\|P10\|P11\|P12\|P13" .claude/agents/privacy-compliance-checker.md` ≥5 |
| 3. Decision-free interior | ✅ | Rules derived from SOP Deviation #11 + ADR-0002; no new policy |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Overall**: ✅✅✅✅ — eligible

---

### C2 — U6: Admin Data Handling Guide §2/§9 Amendments

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | `docs/SingleBrain_Admin_Data_Handling_Guide.md` only; no denylist path |
| 2. Acceptance signal | ✅ | `grep -c "verbatim\|metadata\.text\|Pinecone" ...` ≥3 |
| 3. Decision-free interior | ✅ | Amendments flow from SOP Deviation #11; no new policy calls |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Note**: `docs/SingleBrain_Admin_Data_Handling_Guide.md` does not currently exist on branch. Loop will CREATE the file (new doc). Verifiable via file-exists + grep.

**Overall**: ✅✅✅✅ — eligible

---

### C3 — U7: WF-11 Verbatim Ingest Amendment Spec (NEW)

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | `reports/wf11-verbatim-ingest-amendment-spec.md` only |
| 2. Acceptance signal | ✅ | grep for 5 structural terms |
| 3. Decision-free interior | ✅ | Spec determined by SOP Dev #11 + ADR-0002 + K2 rule + U7 section |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Overall**: ✅✅✅✅ — eligible

---

### C4 — U9: Verbatim Backfill Workflow Spec (NEW)

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | `reports/wf-verbatim-backfill-workflow-spec.md` only |
| 2. Acceptance signal | ✅ | grep for 4 structural terms |
| 3. Decision-free interior | ✅ | Flows from G-B Layer-2 v1 schema (applied 2026-05-24) + U9 section |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Overall**: ✅✅✅✅ — eligible

---

### C5 — U11a: Verbatim Pivot Verification Fixture (NEW)

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | `active/verification/fixtures/verbatim-pivot-seed.json` only |
| 2. Acceptance signal | ✅ | Python structural assertion (records ≥3, all have `metadata.text`) |
| 3. Decision-free interior | ✅ | Schema fully specified by ADR-0002 + conference-transcripts spec |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Overall**: ✅✅✅✅ — eligible

---

### C6 — U11b: Pinecone K2 Client Contract Fixtures (NEW)

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | `active/verification/contract-tests/pinecone-k2-client-fixtures.json` only |
| 2. Acceptance signal | ✅ | Python structural assertion (fixtures ≥2, all have `client_slug`) |
| 3. Decision-free interior | ✅ | K2 contract fully specified by ADR-0002 + pinecone-k2-client-contract.md |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Overall**: ✅✅✅✅ — eligible

---

### C7 — U14: Pinecone Tier Upgrade Rationale Memo (NEW)

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | `reports/pinecone-tier-upgrade-rationale-2026-05-23.md` only |
| 2. Acceptance signal | ✅ | grep for 4 terms (serverless, Standard, pod, capacity, cost) |
| 3. Decision-free interior | ✅ | Retrospective doc of already-made decision; no new architecture calls |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Overall**: ✅✅✅✅ — eligible

---

### C8 — U15: Pinecone Re-Embed from BQ Runbook (NEW)

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | `reports/pinecone-re-embed-from-bq-runbook.md` only |
| 2. Acceptance signal | ✅ | grep for 5 terms |
| 3. Decision-free interior | ✅ | Runbook follows G-B Layer-2 v1 schema; no undecided steps |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Overall**: ✅✅✅✅ — eligible

---

### C9 — U17: US Classification Counsel Gate Spec (NEW)

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | `reports/affirmative-us-classification-counsel-gate.md` only |
| 2. Acceptance signal | ✅ | grep for 5 terms |
| 3. Decision-free interior | ✅ | Documents gate structure; legal determination is counsel's role, not loop's |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Overall**: ✅✅✅✅ — eligible

---

### C10 — U18: Operator On-Call Degraded-Mode Recovery Runbook (3 files)

| Criterion | Eval | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | 3 new files; no denylist path — BUT `.github/workflows/` dir absent; loop must mkdir before write |
| 2. Acceptance signal | ✅ | 3 structural assertions (runbook grep + ADR exists + workflow grep) |
| 3. Decision-free interior | ✅ | DPP design in U18; ADR 0003 documents agreed design |
| 4. Operator-gated at boundaries | ✅ | G1 + G4 only |

**Note**: ⚠ `.github/workflows/` directory does not exist. Dry-run step must `mkdir -p .github/workflows/` before writing. Not a denylist issue — a directory-creation prerequisite.

**Overall**: ✅✅✅✅ — eligible (with caveat)

---

## G1 presentation (top 5 — per gate-format.md cap of 5 candidates)

Selected by composite value: spec-completeness (C3/C4 are highest-impact from plan wave A), fixture-readiness (C5/C6 unblock U11 contract tests), and simplest blast radius (C1 single-file). Remainder (C2, C7, C8, C9, C10) available in subsequent runs.

| Slot | Candidate | Rationale for inclusion |
|---|---|---|
| 1 | C3 — U7 WF-11 Verbatim Ingest Amendment Spec | Wave A preservation-first; highest downstream unblock value |
| 2 | C4 — U9 Verbatim Backfill Workflow Spec | Wave A; pairs with U7; decision-free given applied schema |
| 3 | C1 — U5 Privacy-Compliance Agent P9–P13 | Smallest blast radius; single-file; immediate governance value |
| 4 | C5 — U11a Verbatim Pivot Verification Fixture | Unblocks contract test suite; decision-free given ADR-0002 |
| 5 | C6 — U11b K2 Client Contract Fixtures | Pairs with U11a; decision-free given K2 contract on branch |

Deferred to future runs: C2 (U6), C7 (U14), C8 (U15), C9 (U17), C10 (U18 — .github/workflows caveat)
