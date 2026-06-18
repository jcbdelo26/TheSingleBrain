# Overrides schema — `<project>/.claude/skills/sb-autonomous-loop/overrides.md`

A markdown file with named fenced YAML blocks. The skill reads only blocks whose names it recognizes; unknown blocks are ignored (forward-compat).

History: a prior version recognized `fingerprint-mapping` + `lenses-add` blocks. Both were dropped per ADR `2026-05-22-autonomous-loop-karpathy-simplification` along with the lens DSL itself (HITL DEV provenance). Project shards that still contain those blocks will have them ignored at read-time; they harm nothing.

## v2 recognized blocks (2)

### `registry-path`
```yaml
path: <project-relative path to loop-candidates.md>
```
Default (Single Brain): `reports/loop-candidates.md`. (HITL provenance default was `projects/briefs/autonomous-loops/loop-candidates.md`.) Project value wins.

### `denylist-add`
```yaml
paths:
  - <glob pattern, additive only>
```
Strict union with the user-level hardcoded denylist + the Single Brain spine list named in SKILL.md (`PLAN.md`, `CLAUDE.md`, `docs/SingleBrain_*`, `reports/INDEX.md`, MEMORY, `.secrets/`, etc.). **`denylist-remove` is explicitly NOT supported** — projects cannot subtract a denylist entry. If a project needs that, edit the SKILL.md and log an ADR (Single Brain: `docs/adr/NNNN-*.md`).

## Conflict resolution (mechanical)

| Source of conflict | Resolution |
|---|---|
| Denylist | User-level + project union, never subtract |
| Registry path | Project value wins |

## Future candidates (NOT in v2)

- `acceptance-signal-defaults` — declarative templates for common acceptance signal shapes.
- `denylist-remove` — only via ADR-gated escape hatch.
- `gate-format-overrides` — project-specific gate questions.
- `fanout-n-default` — project-specific override of the `--fanout-n` skill default (currently 3).
