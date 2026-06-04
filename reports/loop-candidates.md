# sb-autonomous-loop Candidate Registry

**Source plan**: `reports/we-want-to-plan-modular-lollipop.md` (16-PR verbatim-substrate-pivot)  
**Last updated**: 2026-05-29
**Cross-checked**: `git ls-files reports/*.md` vs `reports/INDEX.md` — 4 already-authored units excluded (U8a, U8b, U10, U16)  
**Denylist exclusions**: UG (U1–U4), U12 — touch hardcoded denylist paths; operator must run manually  
**Candidate rows**: 11 (C1–C11). C10 is currently repair-required because ADR slot 0003 is occupied; C11 is the active A4/Hermes `client_slug` populate-pass design-gate candidate added after the 2026-05-29 A1/A4 handoff.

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
last-run: 2026-05-25 run 20260525-2050-4952 — approved; C5-α (audit + register + signal amendment); fixture pre-existed at commit 9000c4b (2026-05-24); only signal text changed this run
```

**Acceptance signal** (corrected 2026-05-25 run `20260525-2050-4952` — substrate-aware per ADR-0002 Path α; supersedes prior records[]/metadata.text mental model):

```
file exists AND
python -c "
import json
d = json.load(open('active/verification/fixtures/verbatim-pivot-seed.json', encoding='utf-8'))
assert 'conference_transcripts_chunks' in d, 'must have conference_transcripts_chunks key (per U8a schema)'
assert len(d['conference_transcripts_chunks']) >= 3, 'must have >=3 chunks for verification coverage'
assert all('text' in c and c['text'] for c in d['conference_transcripts_chunks']), 'all chunks must have non-empty text (verbatim lives in BQ per ADR-0002 Path alpha)'
assert 'pinecone_record_metadata_shape_path_alpha' in d, 'must document Path alpha Pinecone metadata shape'
assert 'text' not in d['pinecone_record_metadata_shape_path_alpha'].get('sample_metadata', {}), 'ADR-0002 Path alpha: NO verbatim text in Pinecone metadata'
assert d.get('expected_r7_p9_p13_outcomes'), 'must document R7 P9-P13 expected outcomes (supports U5 verification)'
print('PASS')
"
exits 0 with stdout containing 'PASS'
```

**File allowlist**:
- `active/verification/fixtures/verbatim-pivot-seed.json`

**4-criterion eval** (re-evaluated 2026-05-25 run `20260525-2050-4952` after substrate-truth audit):
1. ✅ Bounded blast radius — single fixture file; no denylist path
2. ✅ Acceptance signal exists — Python structural assertion above; UTF-8 explicit; ADR-0002 Path α negative-assertion encoded
3. ✅ Decision-free interior — fixture authored 2026-05-24 against ADR-0002 + U8a schema spec; C5-α framing = audit + register, no policy invention
4. ✅ Operator-gated only at boundaries

---

### C6 — U11b: Pinecone K2 Client Contract Fixtures (NEW)

```
target: active/verification/contract-tests/pinecone-k2-client-fixtures.json
last-run: 2026-05-24 commit f294162 (Codex /claudex:review PR-2-reviewed at commits 9bd07b3 + similar) — ALREADY-AUTHORED via PR-2 substrate-contracts workstream, NOT loop-fired. signal_audit: signal_passes (per ADR-0006 §Decision 1).
```

**Acceptance signal** (substrate-truth-aware, corrected 2026-05-26 per ADR-0006 §Decision 1 — 10th in-session asker; prior signal asserted wrong key `fixtures` when file uses `test_cases`):
```
python -c "import json; d=json.load(open('active/verification/contract-tests/pinecone-k2-client-fixtures.json')); tcs=d.get('test_cases',[]); rcs={tc.get('result_class') for tc in tcs}; assert len(tcs)>=7 and {'lookup_success','empty_no_records','denied_authz_mismatch','denied_residency_deferral','denied_counsel_pending','invalid_slug','bypass_attempt'}.issubset(rcs)"
```
exits 0 (empirically PASSES as of commit `f294162`: 13 test cases, all 7 `result_class` outcomes covered, plus 6 Codex-review-added edge cases per `_meta.audit_cardinality_contract`).

**File allowlist**:
- `active/verification/contract-tests/pinecone-k2-client-fixtures.json`

**4-criterion eval**:
1. ✅ Bounded blast radius — new fixture file; no denylist path
2. ✅ Acceptance signal exists — Python structural assertion verifiable
3. ✅ Decision-free interior — K2 contract fully specified by ADR-0002 + reports/pinecone-k2-client-contract.md (already on branch); no policy invention needed
4. ✅ Operator-gated only at boundaries

**Status**: ✅ already-authored (PR-2 workstream). NOT eligible for re-fire via `/sb-autonomous-loop` — file is substrate-complete. C6 row preserved here for audit-trail readability per ADR-0006 §"deferred-but-completed" pattern. Apply-plan Tier 1 H1 satisfied (see reports/apply-plan-verbatim-pivot-wave-a.md).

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
last-run: BLOCKED_REGISTRY_REPAIR_REQUIRED 2026-05-29 — ADR slot 0003 is occupied by docs/adr/0003-non-meet-verbatim-substrate-adapter-class-deferred.md; choose a free ADR slot before this candidate can run.
```

**Acceptance signal**: 
- `reports/operator-on-call-degraded-mode-recovery-runbook.md` exists AND `grep -c "degraded\|DPP\|P0\|on-call\|recovery" reports/operator-on-call-degraded-mode-recovery-runbook.md` returns ≥5
- `docs/adr/<FREE_SLOT>-default-to-progress-p0-preempt-scheduling-discipline.md` exists
- `.github/workflows/k2-contract-test.yml` exists AND `grep "k2\|client_slug\|contract" .github/workflows/k2-contract-test.yml` returns ≥1 match

**File allowlist**:
- `reports/operator-on-call-degraded-mode-recovery-runbook.md`
- `docs/adr/<FREE_SLOT>-default-to-progress-p0-preempt-scheduling-discipline.md`
- `.github/workflows/k2-contract-test.yml`

**4-criterion eval**:
1. ❌ Bounded blast radius currently fails by shape drift — 3-file pattern is bounded, but the declared ADR path is stale because ADR slot 0003 is occupied as of 2026-05-29
2. ✅ Acceptance signal exists — 3 structural assertions, all verifiable
3. ❌ Decision-free interior currently fails until a free ADR slot is selected and the row is amended; DPP discipline itself remains defined in we-want-to-plan-modular-lollipop.md §U18
4. ✅ Operator-gated only at boundaries

**Status**: ❌ not eligible for G1 until the ADR slot and acceptance signal are repaired.

---

### C11 — A4/Hermes Historical `client_slug` Populate-Pass Spec + Fixtures (NEW)

```
target: reports/client-slug-populate-pass-historical-k2-spec.md
last-run: 2026-05-29 run 20260529-0142-296a7 — approved dry-run rollout; candidate-declared signal PASS; worktree `E:\The Single Brain\.scratch\worktrees\20260529-0142-296a7`
```

**Acceptance signal** (fails hard; added after `/co-validate` review of discovery run `20260529-0142-296a7`):

```
python -c "import json, pathlib; spec=pathlib.Path('reports/client-slug-populate-pass-historical-k2-spec.md'); fixture=pathlib.Path('active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json'); assert spec.exists(), 'missing populate-pass spec'; assert fixture.exists(), 'missing populate-pass fixture'; text=spec.read_text(encoding='utf-8'); terms=['client_scope_assignments','hermes_authorization.client_slug','ledger-promoted','skip','no inferred','caio-engagements','client_slug']; missing=[t for t in terms if t not in text]; assert not missing, f'missing spec terms: {missing}'; data=json.loads(fixture.read_text(encoding='utf-8')); cases=data.get('test_cases', []); outcomes={c.get('outcome') for c in cases}; required={'populate_unique_assignment','skip_no_assignment','skip_multiple_active_assignments','populate_hermes_authorization_source','reject_inferred_slug_source'}; assert required.issubset(outcomes), f'missing outcomes: {sorted(required-outcomes)}'; print('PASS')"
```

**File allowlist**:
- `reports/client-slug-populate-pass-historical-k2-spec.md`
- `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json`

**4-criterion eval**:
1. ✅ Bounded blast radius — two new non-denylist files; `reports/INDEX.md` registration is explicitly out-of-loop because INDEX is denylisted
2. ✅ Acceptance signal exists — one Python assertion command verifies file existence, required spec terms, and fixture outcome coverage
3. ✅ Decision-free interior — latest handoff + Tracker row #28 fix the scope: standalone populate-pass; first-pass ledger-promoted Meet records; source only `client_scope_assignments` / `hermes_authorization.client_slug`; no inferred slug; skip bucket for ambiguous records
4. ✅ Operator-gated only at boundaries — G1 selects this candidate; G4 decides whether to roll out the dry-run diff

**Closeout follow-up**: because this candidate creates a new `reports/*.md`, run `/sb-closeout` or a manual SoT sync after G4 approval to register `reports/client-slug-populate-pass-historical-k2-spec.md` in `reports/INDEX.md`. Do not include `reports/INDEX.md` in this loop's file allowlist.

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

> **Discipline source**: [docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md](../docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md) §Decision component 1 (target-existence probe) + component 2 (schema-vs-instruction reconciliation). Steps 1 and 1a are the registry-layer enforcement clause for that ADR.

1. **Target-existence probe (per-candidate)** — for EACH C1–C11 candidate, run `git ls-files <target>` against the exact path in that candidate's `target:` field (NOT just `reports/*.md` — many targets live under `.claude/agents/`, `docs/`, `active/verification/fixtures/`, etc.). If the file already exists in HEAD, the candidate is either already-authored (exclude from this run) OR the acceptance signal must be re-audited against the *current* file shape before G1 (per ADR-0006 originating instance: C5/U11a signal asserted `records[]` shape but committed fixture had `conference_transcripts_chunks[]` shape).
1a. **Acceptance-signal self-test (per existing target)** — for each candidate whose target now exists, run that candidate's acceptance-signal `grep` command against the live file and record the count alongside the row's `last-run:` field. If the grep would FAIL against the current file shape, the signal needs amendment BEFORE the loop fires (substrate-truth-aware shape, not predicted-future shape).
2. `ls docs/adr/` — verify ADR slot 0003 still available before running C10
3. `ls active/verification/fixtures/ active/verification/contract-tests/` — verify C5/C6 target dirs exist (create with `mkdir -p` if absent)
4. `ls .github/workflows/` — verify `.github/workflows/` dir exists before running C10
