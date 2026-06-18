# 01-candidate — sb-autonomous-loop run 20260525-2050-4952

## G1 outcome

**Operator pick**: C5-α (audit + register orphan + amend registry signal to match actual shape).

## Chosen candidate (with C5-α framing applied)

### C5/U11a — Verbatim Pivot Verification Fixture (audit + register existing orphan, amend signal)

```
target: active/verification/fixtures/verbatim-pivot-seed.json
already-authored: 2026-05-24 (per _meta.authored inside file)
last-run: (this run is the first registered run; file pre-existed the registry)
```

### Re-stated acceptance signal (corrected to match actual file shape under ADR-0002 Path α)

```
file exists AND
python -c "import json,sys; \
d=json.load(open('active/verification/fixtures/verbatim-pivot-seed.json', encoding='utf-8')); \
chunks=d.get('conference_transcripts_chunks',[]); \
assert len(chunks) >= 3, f'expected >=3 chunks, got {len(chunks)}'; \
assert all('text' in c and c['text'] for c in chunks), 'all chunks must have non-empty text'; \
pa=d.get('pinecone_record_metadata_shape_path_alpha',{}); \
assert pa, 'pinecone_record_metadata_shape_path_alpha block required'; \
assert 'text' not in pa.get('sample_metadata',{}), 'ADR-0002 Path α requires NO text in Pinecone metadata'; \
assert d.get('expected_r7_p9_p13_outcomes'), 'R7 P9-P13 expectations block required (supports U5 verification)'; \
print('PASS')"
exits 0 with stdout containing 'PASS'
```

The corrected signal encodes the **substrate truth** rather than the prior mental model:
1. `conference_transcripts_chunks` (not `records`) is the canonical array — matches the schema in `reports/conference-transcripts-bq-pinecone-schema.md`.
2. `text` is inline on each chunk (not nested under `metadata`) — matches BQ schema authoritative shape.
3. Pinecone metadata sample MUST NOT have a `text` field — enforces ADR-0002 Path α.
4. `expected_r7_p9_p13_outcomes` block must exist — pins the fixture as a usable input for U5 verification.
5. Uses `encoding='utf-8'` open to be Windows-runner-safe (the existing file has UTF-8 chars).

### File allowlist (unchanged)

- `active/verification/fixtures/verbatim-pivot-seed.json`

Note: registry amendment (updating C5's `last-run` field + acceptance-signal text in `reports/loop-candidates.md`) is the canonical G4-approve closing action per SKILL.md Step 6 ("update `reports/loop-candidates.md` `last-run:` timestamp **only**"). However, the original SKILL.md text says "no status changes" — amending the acceptance signal itself is technically a status change to the candidate definition. **This is a load-bearing question for G4**: should the registry signal-text amendment be done as part of G4 approve (preserving the loop's "one place" closure), or as a separate operator-driven edit?

**Skill's recommendation**: amend signal-text inline as part of the G4-approve closure for this run only, AND log this in the Decision-Action Tracker as a Pre-build-Gate-adjacent pattern ("registry signal-text drift detected at G1; correction applied as part of G4-approve") so future runs can grep for it. The amendment is a substrate-correction, not a status-flip — defensible on Karpathy "surgical changes, fix root cause" grounds.

### 4-criterion gate — re-evaluated under C5-α framing

| # | Criterion | Verdict | Why |
|---|-----------|---------|-----|
| 1 | Bounded blast radius | ✅ | Single fixture file in allowlist; registry amendment limited to one row + one signal block |
| 2 | Acceptance signal exists | ✅ | Corrected signal above is concrete + structural + Windows-safe + ADR-0002-aware |
| 3 | Decision-free interior | ✅ | Under C5-α framing, the work IS mechanical: audit the existing file against ADR-0002 + U8a schema + U5 P9-P13 expectations, surface any structural gaps, commit + amend signal. No policy invention |
| 4 | Operator-gated only at boundaries | ✅ | G1 closed (operator picked C5-α); G2.5 conditional; G4 mandatory before commit |

**Net**: 4/4 ✅ under the C5-α framing. Gate PASS. Proceeding to fan-out.

---

## Fan-out plan

- N = 3 (skill default; `--fanout-n` not overridden)
- Dispatch route: `general-purpose` (per `feedback_explore_subagent_write_restriction.md` — Explore lacks Write/Edit, would break inline fan-out outputs; sub-agents return text only, so general-purpose is the safer route)
- Diverse-angle instruction: each sub-agent must pick ONE non-obvious angle from which to attack the audit-and-register design and propose how to verify the corrected acceptance signal against the existing file

Three orthogonal candidate angles the fan-out is likely to surface (skill does NOT pre-pick these — sub-agents choose independently):
- **Path α cross-reference angle** — check whether the fixture's Pinecone metadata block matches the canonical schema in `reports/conference-transcripts-bq-pinecone-schema.md` and ADR-0002 directly
- **R7 P9–P13 expectations consistency angle** — the `expected_r7_p9_p13_outcomes` block claims PASS on 5 rules; verify the chunk data actually supports each claim
- **DSAR/tombstone-completeness angle** — verify the fixture's `deleted_at` field semantics (presence per chunk) and `client_scope_assignments_row.deleted_at` align with the U16 + U10 specs the fixture references

If sub-agents converge on a single design (consensus), G2.5 skips. If any `⚠ conflict` row appears in the merge table, G2.5 fires.
