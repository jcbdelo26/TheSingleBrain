# C11 Candidate Selection

**Run ID:** `20260529-0142-296a7`
**Gate:** G1 candidate-pick
**Selected candidate:** C11 - A4/Hermes Historical `client_slug` Populate-Pass Spec + Fixtures
**Selection basis:** operator directed "Proceed with the best path"; corrected discovery identified C11 as the only current eligible registry-backed candidate.

## Registry Entry

```
target: reports/client-slug-populate-pass-historical-k2-spec.md
last-run:
```

## Acceptance Signal

```powershell
python -c "import json, pathlib; spec=pathlib.Path('reports/client-slug-populate-pass-historical-k2-spec.md'); fixture=pathlib.Path('active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json'); assert spec.exists(), 'missing populate-pass spec'; assert fixture.exists(), 'missing populate-pass fixture'; text=spec.read_text(encoding='utf-8'); terms=['client_scope_assignments','hermes_authorization.client_slug','ledger-promoted','skip','no inferred','caio-engagements','client_slug']; missing=[t for t in terms if t not in text]; assert not missing, f'missing spec terms: {missing}'; data=json.loads(fixture.read_text(encoding='utf-8')); cases=data.get('test_cases', []); outcomes={c.get('outcome') for c in cases}; required={'populate_unique_assignment','skip_no_assignment','skip_multiple_active_assignments','populate_hermes_authorization_source','reject_inferred_slug_source'}; assert required.issubset(outcomes), f'missing outcomes: {sorted(required-outcomes)}'; print('PASS')"
```

## File Allowlist

- `reports/client-slug-populate-pass-historical-k2-spec.md`
- `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json`

## Four-Criterion Gate

1. PASS - bounded blast radius: two new non-denylist files; `reports/INDEX.md` registration is out-of-loop because INDEX is denylisted.
2. PASS - acceptance signal exists: Python assertion verifies file existence, required spec terms, and fixture outcome coverage.
3. PASS - decision-free interior: latest handoff and Tracker row #28 fix the scope: standalone populate-pass, first-pass ledger-promoted Meet records, `client_scope_assignments` / `hermes_authorization.client_slug`, no inferred slug, skip bucket for ambiguous records.
4. PASS - operator-gated only at boundaries: G1 selected this candidate; G4 decides whether the dry-run diff rolls out.

## Out-Of-Loop Closeout

If G4 rollout is approved, register `reports/client-slug-populate-pass-historical-k2-spec.md` in `reports/INDEX.md` via `/sb-closeout` or manual SoT sync. Do not include `reports/INDEX.md` in this loop's allowlist.
