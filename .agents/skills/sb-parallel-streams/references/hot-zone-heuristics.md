# Hot-zone heuristics — `/sb-parallel-streams`

Loaded on demand from `.claude/skills/sb-parallel-streams/SKILL.md` First actions. Treat the table as a **scoring rubric** — higher weight = stronger hot-zone signal feeding the Excluded-set and gate-criterion 5 evaluation. The `block` weight halts the skill until operator clarifies.

## Weighted signals

| Signal | Weight | Notes |
|---|---|---|
| `git status --short` paths | 10 | Modified-uncommitted = definitely hot |
| `git log --since="3 days ago" --name-only` paths | 8 | Recent commit targets (in-flight signal, not a candidate file) |
| MEMORY tail (last 50 observations, via `mem-search` skill) — files referenced | 6 | Substrate-level signal; MEMORY observations name files touched in recent sessions |
| `reports/_tmp_*` files mtime <72h | 5 | Scratchpad / in-flight backlog (per Single Brain workspace-cleanup convention) |
| Recent ADR additions in `docs/adr/` (last 5) — files cited | 3 | Recent decision context |
| `docs/SingleBrain_DecisionActionTracker.md` open rows — files cited | 4 | Active decision-in-flight signal |
| n8n workflow state mutations (per `active/verification/` recent fires) | 6 | Streams that touch live n8n workflows — high collision risk |
| Pinecone index rebuild / migration | 6 | Shared cross-session memory substrate; concurrent rebuilds race |
| BigQuery schema changes (`bq` / DDL operations) | 6 | Shared production substrate; concurrent migrations conflict |
| MCP server credential rotations (per recent handoff entries) | 4 | Local state; check per-server |
| Generated artifact dirs (`reports/sb-parallel-streams-*/`, `reports/autonomous-loops/*/`, `active/verification/`) | 3 | Output substrate; collision risk only if two streams target the same slug |

## How this feeds the gate

- Sum each candidate stream's signal weights across the files in its scope.
- A `block` signal halts the skill immediately.
- Any stream summing ≥10 should be reviewed against gate criterion 5 ("No shared substrate contention"). Most markdown-only streams will sum to 0–3 and pass trivially.
- Use the table as a **deny-list seed**, not a rank input. Ranking still happens in Step 5 by leverage tie.

## Substrate not covered today

These would warrant new rows when Single Brain grows the substrate. None apply as of 2026-05-24:

- `.env` / credentials — Single Brain credentials live in n8n credential store + GCP SA JWT pattern; not on local filesystem (per `reference_dwd_scope_list.md` and CLAUDE.md `## n8n MCP Gotchas`).
- Per-worktree DB credentials — no local DB.
- `node_modules` / build caches — no compiled toolchain in this repo (best-practices documentation repo).
- Port binding for dev servers — no long-running local services.
- `.claude/.locks/` — Single Brain has no lock substrate today; forward-compat row.

When any of the above appears, extend this table AND consider whether a worktree-include manifest (Damian Galarza pattern, distilled in HITL DEV 2026-05-23) becomes load-bearing.

## Cross-references

- `.claude/skills/sb-parallel-streams/SKILL.md ## Step 4` — 5-criterion isolation gate (this table feeds criterion 5)
- `CLAUDE.md ## Single Brain Operations` — n8n MCP gotchas, BigQuery streaming substrate, Pinecone index conventions
- `CLAUDE.md ## n8n MCP Gotchas` — live workflow state collision risk patterns
- `SINGLE_BRAIN_NOTES.md` (this folder) — HITL DEV substrate row translations
