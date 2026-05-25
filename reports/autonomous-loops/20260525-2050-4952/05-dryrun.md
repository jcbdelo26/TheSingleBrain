# 05-dryrun — Step 5 outcome

## Worktree

- **Path**: `.scratch/worktrees/sb-autonomous-loop-20260525-2050-4952/`
- **Created from**: HEAD `b7779fa` (detached) on `feature/wf-11-meet-recording-sync`
- **Git dir**: `E:/The Single Brain/.git/worktrees/sb-autonomous-loop-20260525-2050-4952` (shared `.git` dir, no separate clone)

## Substrate-correction surfaced during dry-run (load-bearing for G4 framing)

The 00-discovery.md and 01-candidate.md framing called the existing fixture an "untracked orphan." This was wrong. While staging Op1 (`git add`) inside the worktree, `git status` reported NO changes for the fixture file. Investigation found:

```
git log --all --oneline -- active/verification/fixtures/verbatim-pivot-seed.json
→ 9000c4b docs(fixture): U11a verbatim-pivot-seed.json (Path α metadata shape)
     2026-05-24T22:47:09+08:00
     refs containing: feature/wf-11-meet-recording-sync, worktree/autonomous-loop-20260525-1728-3168
git merge-base --is-ancestor 9000c4b b7779fa → YES (ancestor of HEAD)
```

The fixture has been committed on the current branch since 2026-05-24 22:47, almost a full day before this loop was invoked. The 2026-05-25 registry author wrote the C5 acceptance signal without reading the file that had already been committed to the branch they were writing about. The session-start `git status --short` correctly showed nothing under `active/verification/fixtures/` because the file IS tracked + unmodified.

**Why pre-run checklist did not surface this**: the registry's §Pre-Run Checklist step 1 (`git ls-files reports/*.md | sort`) globs only `reports/*.md` — C5's target lives under `active/`. The checklist needed `git log --all -- <C5 target>` to detect prior commits of any non-`reports/` candidate. This is a Pre-Run Checklist amendment to consider for a future loop run; out-of-scope for tonight's blast radius.

## Op accounting (post-correction)

| Operation | Intent | Actual effect in worktree |
|-----------|--------|---------------------------|
| Op1: `git add active/verification/fixtures/verbatim-pivot-seed.json` | "register the orphan" | **No-op**. File already byte-identical to HEAD commit `9000c4b`. `git diff HEAD -- <fixture>` is empty. |
| Op2: Edit `reports/loop-candidates.md` C5 signal block (replace wrong-shape signal with substrate-aware UTF-8 + Path α + R7-block signal) | "amend registry signal to match actual fixture shape" | **Effective**. Single Edit, 21 insertions / 5 deletions, single file in allowlist. |

**Net effective change**: `reports/loop-candidates.md` only. Fixture file unchanged.

## Acceptance signal results

### Candidate-declared signal (from 04-selection.md, run inside worktree)

```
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
```

Result: **PASS** (stdout `PASS`, exit code 0). All 6 assertions hold against the already-committed fixture.

### Generic structural assertions

| Check | Result | Details |
|-------|--------|---------|
| `git diff --stat --cached` files match allowlist | ✅ | Only `reports/loop-candidates.md` modified (fixture file is no-op since already tracked); both ARE in the allowlist |
| No untracked files outside allowlist | ✅ | `git status --porcelain` only shows the staged signal-amendment; no new files anywhere |
| Lint script | n/a | No project-wide lint script invoked for markdown registry edits |
| Test script | n/a | No project-wide test runner invoked for this change class |

## Diff capture (full diff was logged inline during dry-run)

```
diff --git a/reports/loop-candidates.md b/reports/loop-candidates.md
index 6dee7f1..445c5eb 100644
--- a/reports/loop-candidates.md
+++ b/reports/loop-candidates.md
@@ -97,15 +97,31 @@ target: active/verification/fixtures/verbatim-pivot-seed.json
 last-run:
 ```

-**Acceptance signal**: file exists AND `python -c "import json,sys; d=json.load(open(...)); assert len(d.get('records',[])) >= 3 and all('metadata' in r and 'text' in r['metadata'] for r in d['records'])"` exits 0
+**Acceptance signal** (corrected 2026-05-25 run `20260525-2050-4952` — substrate-aware per ADR-0002 Path α; supersedes prior records[]/metadata.text mental model):
+
+```
+file exists AND
+python -c "...substrate-aware UTF-8 signal with 6 assertions including Path α negative on `text` in metadata...
+exits 0 with stdout containing 'PASS'
+```
+
+(see 04-selection.md for the verbatim signal text)
```

(Plus the `**4-criterion eval**` block being updated to reference run `20260525-2050-4952` and re-state the C5-α framing.)

## ADR-worthiness assessment

**Not ADR-worthy** as a standalone substrate change. The C5 signal correction is a mechanical drift fix derived from ADR-0002 (already exists) + U8a schema spec (already exists). No new policy is being introduced.

**HOWEVER**, the META-finding (registry author wrote acceptance signal without reading the already-committed target file) IS pattern-worthy and should land as a Tracker entry, not an ADR. Pattern slug suggestion: `reference_registry_signal_audit_against_actual_target_before_authoring` or similar — to be confirmed at G4 by operator.

The Pre-Run Checklist scope-bug (glob too narrow) is a separate fix to `reports/loop-candidates.md` §Pre-Run Checklist that any future operator can apply directly without ADR overhead — surfacing as a carry-forward in the post-G4 closing actions.

## Ready for G4

- Worktree intact at `.scratch/worktrees/sb-autonomous-loop-20260525-2050-4952/`
- Diff captured above
- All acceptance signals PASS
- Substrate-correction (orphan → already-committed) surfaced honestly so G4 can be made on real semantics
