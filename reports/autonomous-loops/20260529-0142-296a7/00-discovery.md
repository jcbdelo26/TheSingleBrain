# sb-autonomous-loop Discovery - 20260529-0142-296a7

**Mode:** discovery / G1 candidate gate prep
**Workspace:** `E:\The Single Brain`
**Source stack read:** latest handoff, 2026-05-29 EOW, DecisionActionTracker, SOP Deviations, reports index, Wave A apply plan, A1/A4 apply plans, loop registry.
**Dirty tree note:** workspace is already dirty; this discovery artifact is additive and does not stage or revert existing work.
**Co-validation correction:** 2026-05-29 review found F1 could not be activated while out-of-registry. `reports/loop-candidates.md` now carries this as C11 with a hard-failing acceptance signal.

---

## Remaining Development Phases

| Phase | Current state | Autonomous-loop eligibility |
|---|---|---|
| A1 `brisk-clover-fjord` real apply proof | NO-GO; recovery found no apply-result receipt and no `brisk-clover-fjord-DDL-apply-*` workflow | Not eligible: live BigQuery/n8n apply requires explicit production authorization and receipts |
| A2 `radiant-meadow-bison` | Shipped | No work needed |
| A3 `lustrous-cascade-otter` | Live + targeted-smoke green; organic production meeting still observational | Not eligible: traffic-dependent monitoring has no deterministic loop signal |
| A4 `velvet-harbor-falcon` | Prep-only; fire blocked by A1 proof, fire-prep receipts, R3/clone validation, historical `client_slug` populate-pass, KI-15 DPP disposition | Clone/design docs may qualify; live fire does not |
| Historical `client_slug` populate-pass | Active A4/Hermes design gate; standalone boundary selected | Eligible as doc/fixture prep because Tracker #28 already fixes scope and source rules |
| Hermes Phase 0 | GO for fixtures/helper/ledger only | Eligible only for fixture/helper docs; no production reads |
| Hermes Phase 1 | NO-GO | Not eligible |
| Wave A remaining doc units | U14/U15/U17/U18 still partially un-fired by registry | U14/U15/U17 can qualify; U18 registry row needs repair because ADR slot `0003` is occupied |
| A4/Hermes populate-pass candidate | C11 now registered | Eligible for G1 after this corrected discovery |

---

## Registry Signal Audit

| Candidate | Target | Signal audit | Disposition |
|---|---|---|---|
| C1 / U5 | `.claude/agents/privacy-compliance-checker.md` | `signal_passes` (`P9..P13` count 10) | Exclude: already authored |
| C2 / U6 | `docs/SingleBrain_Admin_Data_Handling_Guide.md` | `signal_passes` (count 10) | Exclude from this run; semantic completeness still needs a separate audit because the registry signal is weak |
| C3 / U7 | `reports/wf11-verbatim-ingest-amendment-spec.md` | `signal_passes` (count 68) | Exclude: A3 applied and smoke green |
| C4 / U9 | `reports/wf-verbatim-backfill-workflow-spec.md` | `signal_passes` (count 15) | Exclude: already authored; A4 apply remains separate |
| C5 / U11a | `active/verification/fixtures/verbatim-pivot-seed.json` | registry says already audited | Exclude |
| C6 / U11b | `active/verification/contract-tests/pinecone-k2-client-fixtures.json` | registry says already-authored and signal-passing | Exclude |
| C7 / U14 | `reports/pinecone-tier-upgrade-rationale-2026-05-23.md` | `target_absent` | Eligible, lower leverage |
| C8 / U15 | `reports/pinecone-re-embed-from-bq-runbook.md` | `target_absent` | Eligible, good safety-net work |
| C9 / U17 | `reports/affirmative-us-classification-counsel-gate.md` | `target_absent` | Eligible with caution; reconcile against ADR-0007/SOP Deviation #11 |
| C10 / U18 | `reports/operator-on-call-degraded-mode-recovery-runbook.md` + DPP ADR + CI workflow | `target_absent`, but ADR slot `0003` is already occupied by `0003-non-meet-verbatim-substrate-adapter-class-deferred.md`; `.github/workflows` absent | Not eligible until registry row is amended to a free ADR slot and CI path policy is rechecked |
| C11 / A4-Hermes populate-pass | `reports/client-slug-populate-pass-historical-k2-spec.md` + `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json` | `target_absent` for both new files | Eligible; added to registry 2026-05-29 |

---

## Surfaced Candidates

### C11 - Historical `client_slug` Populate-Pass Spec + Fixture

**Target:** `reports/client-slug-populate-pass-historical-k2-spec.md` plus `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json`

**Why surfaced:** latest handoff + Tracker row #28 make this the active A4/Hermes design gate. The decision boundary is already selected: standalone populate-pass, first-pass corpus ledger-promoted Meet records, source only `client_scope_assignments` / `hermes_authorization.client_slug`, no inferred slug, skip bucket for ambiguous records. This was promoted from discovery-only F1 to registry candidate C11 after co-validation.

**Acceptance signal:**

```powershell
python -c "import json, pathlib; spec=pathlib.Path('reports/client-slug-populate-pass-historical-k2-spec.md'); fixture=pathlib.Path('active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json'); assert spec.exists(), 'missing populate-pass spec'; assert fixture.exists(), 'missing populate-pass fixture'; text=spec.read_text(encoding='utf-8'); terms=['client_scope_assignments','hermes_authorization.client_slug','ledger-promoted','skip','no inferred','caio-engagements','client_slug']; missing=[t for t in terms if t not in text]; assert not missing, f'missing spec terms: {missing}'; data=json.loads(fixture.read_text(encoding='utf-8')); cases=data.get('test_cases', []); outcomes={c.get('outcome') for c in cases}; required={'populate_unique_assignment','skip_no_assignment','skip_multiple_active_assignments','populate_hermes_authorization_source','reject_inferred_slug_source'}; assert required.issubset(outcomes), f'missing outcomes: {sorted(required-outcomes)}'; print('PASS')"
```

**File allowlist:**

- `reports/client-slug-populate-pass-historical-k2-spec.md`
- `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json`

**4-criterion eval:**

1. PASS - bounded blast radius: two new non-denylist files.
2. PASS - acceptance signal exists: one Python assertion command enforces file existence, keyword coverage, and JSON fixture structure.
3. PASS - decision-free interior: scope/source/failure posture already fixed by latest handoff + Tracker #28.
4. PASS - operator-gated only at boundaries: G1 before work, G4 before rollout.

**Out-of-loop closeout:** if G4 rollout is later approved, register `reports/client-slug-populate-pass-historical-k2-spec.md` in `reports/INDEX.md` via `/sb-closeout` or manual SoT sync. Do not add `reports/INDEX.md` to this loop's allowlist.

**Recommendation:** highest leverage first loop.

### C8 - U15 Pinecone Re-Embed from BQ Runbook

**Target:** `reports/pinecone-re-embed-from-bq-runbook.md`

**Acceptance signal:** file exists and grep for `re-embed|backfill|conference_ledger|embedding_model|content_hash` returns at least 5.

**File allowlist:**

- `reports/pinecone-re-embed-from-bq-runbook.md`

**4-criterion eval:**

1. PASS - bounded blast radius: one new report.
2. PASS - acceptance signal exists.
3. PASS - decision-free interior: BQ canonical text + Pinecone cache posture is fixed by ADR-0002 and U15.
4. PASS - operator-gated only at boundaries.

**Recommendation:** strong second loop after F1.

### C7 - U14 Pinecone Tier Upgrade Rationale Memo

**Target:** `reports/pinecone-tier-upgrade-rationale-2026-05-23.md`

**Acceptance signal:** file exists and grep for `serverless|Standard|pod|capacity|cost` returns at least 4.

**4-criterion eval:** PASS / PASS / PASS / PASS.

**Recommendation:** safe but lower leverage; mostly retrospective.

### C9 - U17 Affirmative-US Classification Counsel Gate Spec

**Target:** `reports/affirmative-us-classification-counsel-gate.md`

**Acceptance signal:** file exists and grep for `counsel|US person|classification|gate|authorization` returns at least 5.

**4-criterion eval:** PASS / PASS / CAUTION / PASS.

**Recommendation:** defer behind F1/C8 unless the operator wants governance-spec work; reconcile carefully with ADR-0007 and SOP Deviation #11.

---

## G1 Recommendation

Pick **C11 - Historical `client_slug` Populate-Pass Spec + Fixture**.

Rationale: it directly advances the current A4/Hermes blocker without touching live n8n, BigQuery, Pinecone, Slack, credentials, or the denied SoT spine. It gives the later A4 fire-prep and Hermes Phase 0 helper work a concrete contract and fixture surface.
