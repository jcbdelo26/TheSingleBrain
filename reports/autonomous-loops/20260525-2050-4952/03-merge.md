# 03-merge — sub-agent design comparison

## Word-count + cap audit

| Sub-agent | Words | Cap | Flag |
|-----------|-------|-----|------|
| 1 | 155 | 200 | ✅ |
| 2 | 165 | 200 | ✅ |
| 3 | 155 | 200 | ✅ |

No `⚠ over-cap` flags.

## Dimension × sub-agent table

| Dimension | Sub-agent 1 (zero-edit + signal-only) | Sub-agent 2 (denylist signal, zero-edit) | Sub-agent 3 (_negative_invariants block, EDIT fixture) | Conflict? |
|-----------|---------------------------------------|-------------------------------------------|---------------------------------------------------------|-----------|
| Approach core | Treat fixture as already-correct after 4-invariant pre-check; amend only the registry signal | Same as #1 but framed via what Path α FORBIDS (negative space, denylist) — signal becomes forbidden-key assertion | Add a new `_negative_invariants` block INSIDE the fixture, then signal asserts against it | ⚠ conflict — edit-the-fixture (3) vs zero-edit (1+2) |
| Edits to the fixture file | None (commit as-authored) | None (commit as-authored) | Add `_negative_invariants` top-level key with ADR-0002/R7/U16 explicit booleans | ⚠ conflict (mirrors above) |
| Edits to registry signal | Positive shape assertion + Path α negative on `text` in metadata + R7 expectations block present | Forbidden-key set on metadata (`text`,`text_verbatim`,`raw_text`,`transcript`,`verbatim`) + chunks present + R7 expectations block | Path α negative on `text` + chunks `text` present + `_negative_invariants` boolean check | partial conflict (signal SHAPE differs but all are within allowlist scope) |
| Encoding handling | `encoding='utf-8'` | `encoding='utf-8-sig'` (BOM-tolerant variant) | `encoding='utf-8'` | partial conflict (BOM tolerance scope; consensus is utf-8) |
| BLAST RADIUS | `verbatim-pivot-seed.json` (add only) + `reports/loop-candidates.md` (signal block) | Same files as #1 | `verbatim-pivot-seed.json` (add `_negative_invariants`) + `reports/loop-candidates.md` (signal block) | ✅ no conflict — same allowlist on all three; only fixture-edit-volume differs |
| RECOMMENDATION | ship-it (caveat if invariants fail first read) | ship-it | ship-it | ✅ no conflict — 3/3 ship-it |

## Conflict summary

- **One ⚠ conflict row at the design level**: edit-the-fixture (sub-agent 3) vs zero-edit (sub-agents 1 + 2). The downstream signal-shape difference flows from this choice. This single conflict triggers **G2.5**.
- 2-of-3 sub-agents converge on zero-edit-of-fixture (Karpathy "surgical changes" reading — minimum work that achieves the gate). Sub-agent 3 argues for adding an explicit `_negative_invariants` block to make the negative assertions self-documenting on the fixture itself rather than only in the signal.

## Substrate cross-check (passive — not a sub-agent synthesis)

Per skill discipline, the merge step does NOT pick. But the merge step does report substrate-relevant facts that an operator at G2.5 will need:

- ADR-0002 Path α already declares "no verbatim text in Pinecone metadata"; Path α is the authority. A `_negative_invariants` block inside the fixture would be a SECOND declaration of the same rule on a different surface, which is the duplication anti-pattern flagged by the K2 client_slug memory (`feedback_client_slug_explicit_authz_K2.md`).
- Sub-agent 1 and sub-agent 2 differ only on FRAMING (positive shape vs forbidden-key denylist). Both leave the fixture untouched. The underlying execution would be near-identical.
- Sub-agent 3's `_negative_invariants` block is an extra-load-bearing surface that future fixture-edits would have to maintain in lock-step with ADR-0002. Drift risk noted by sub-agent 3 itself (RISK #1).

G2.5 fires next.
