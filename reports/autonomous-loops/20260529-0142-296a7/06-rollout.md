# C11 Rollout

**Run ID:** `20260529-0142-296a7`
**Candidate:** C11 - A4/Hermes Historical `client_slug` Populate-Pass Spec + Fixtures
**G4 reply:** `approve`
**Status:** approved and rolled into the main worktree.

## Rolled-Out Files

- `reports/client-slug-populate-pass-historical-k2-spec.md`
- `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json`

## Registry Update

`reports/loop-candidates.md` C11 `last-run:` was updated with the 2026-05-29 run id and PASS disposition. No C11 status, allowlist, or acceptance-signal semantics were changed at rollout.

## Verification

The dry-run PASS evidence is recorded in `reports/autonomous-loops/20260529-0142-296a7/05-dryrun.md`.

Post-rollout checks from the main worktree:

- C11 candidate-declared Python assertion: `PASS`.
- `git diff --check` over the C11 rollout paths: `PASS` with LF-to-CRLF warnings only.
- Worktree removal check for `E:\The Single Brain\.scratch\worktrees\20260529-0142-296a7`: `WORKTREE_REMOVED=True`.

## ADR Draft

ADR-worthy assessment: not yet ADR-worthy. This rollout encodes Tracker #28's already-selected A4/Hermes populate-pass boundary as a spec+fixture pair; promote to ADR only if the `client_slug` populate-pass contract becomes a reusable substrate rule beyond this A4/Hermes gate.
