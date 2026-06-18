# 04-selection — G2.5 outcome

## Operator pick

**Design A** — zero-edit + positive-shape signal (sub-agent 1's recommendation).

## Selected design (operative text for Step 5 dry-run)

### Operation 1 — Add the existing fixture to the index (zero content change)

```
git add active/verification/fixtures/verbatim-pivot-seed.json
```

The file is committed as-authored on 2026-05-24. Bytes unchanged. The `_meta.authored` field, the 3 transcript chunks, the Path α metadata-shape block, and the `expected_r7_p9_p13_outcomes` block all ship verbatim.

### Operation 2 — Amend C5 acceptance signal in `reports/loop-candidates.md`

Locate the `### C5 — U11a: Verbatim Pivot Verification Fixture (NEW)` heading and replace its `**Acceptance signal**:` paragraph with the corrected substrate-aware signal:

```
**Acceptance signal**: file exists AND
```python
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
exits 0 with stdout containing `PASS`.
```

### Why Design A wins (operator rationale for record)

- 4-criterion gate PASS on all four under C5-α framing (already established in 01-candidate.md).
- Zero fixture-content edits ⇒ minimum blast radius ⇒ Karpathy "surgical changes" reading.
- Positive shape assertions are easier to audit visually than a denylist of forbidden keys, AND the critical Path α invariant (`'text' not in sample_metadata`) is captured as an explicit positive assertion ("must be absent") rather than a denylist that could miss future-renamed verbatim-text fields.
- Avoids the duplicate-authority anti-pattern Design C would introduce (ADR-0002 already declares Path α; a `_negative_invariants` block inside the fixture would be a second source of the same rule).

## Why this is NOT consensus-auto-selected

03-merge.md flagged one ⚠ conflict row (edit vs zero-edit). G2.5 fired per the conditional rule. Operator broke the tie toward zero-edit + positive-shape (sub-agent 1's specific design, not sub-agent 2's denylist variant).

Sub-agent 2's denylist framing is preserved as design-history; if Path α evolves later to require a positive denylist (e.g., for an audit-tooling pipeline), that design is ready to lift from `02-fanout/2.md`.

## Dry-run target

Apply Operation 1 + Operation 2 inside an isolated worktree at `.scratch/worktrees/sb-autonomous-loop-20260525-2050-4952/`, then run the corrected acceptance signal as the candidate-declared signal + generic structural assertions.
