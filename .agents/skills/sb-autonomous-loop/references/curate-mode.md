# Curate mode — `sb-autonomous-loop curate`

Invoked when the operator wants to fold accumulated taste back into the skill's defaults. Manual trigger only.

## When to invoke

- Friday rotation candidate (alongside other analyst skills).
- When the operator notices a pattern across runs (same candidates rejected, same designs picked, same merge-conflict shape, same diverse-angle homogeneity complaint).
- Before promoting a stable refinement to a new version.
- When any of the ADR `2026-05-22-autonomous-loop-karpathy-simplification` re-evaluation triggers fire — specifically (i) <20% conflict rate over 10 runs, (ii) homogeneous outputs across 3+ runs, (iii) a real safety incident. (HITL provenance ADR; Single Brain equivalent would be authored under `docs/adr/NNNN-*.md` on first re-evaluation.)

## Runbook

### Step 1 — Read history
1. List all run directories under `reports/autonomous-loops/` (Single Brain substrate; HITL provenance was `projects/briefs/autonomous-loops/`). Sort by date descending.
2. Take the last 10 runs (or all if fewer).
3. For each run, parse:
   - Candidate target (from `01-candidate.md`)
   - Sub-agent count `--fanout-n` if non-default (from `01-candidate.md` or run header)
   - G2.5 outcome (from `04-selection.md`) — picked design / consensus-auto-selected / re-fan / kill
   - G4 outcome (from `06-rollout.md`) — approve / reject / inspect

### Step 2 — Surface patterns
Compute:
- **Merge-conflict rate:** how often did `03-merge.md` produce ≥1 `⚠ conflict` row? (Drives whether the conditional G2.5 fires enough to justify itself.)
- **G2.5 re-fan rate:** how often did the operator reject the merge output and ask for re-fan? (Signals diverse-angle dispatch produced bad angles.)
- **G4 reject rate per candidate:** which candidates always get rejected? (Probably bad fits — recommend registry removal.)
- **G4 approve-without-modification rate per candidate:** which candidates always get approved as-is? (Probably should gain a tighter acceptance signal.)
- **Diverse-angle homogeneity:** scan `02-fanout/*.md` SOLUTION lines across runs — are sub-agents converging on the same instinct? (Triggers ADR re-evaluation condition ii.)

Output as a 5-section markdown report to `reports/autonomous-loops/curate-<run-id>/patterns.md`. (HITL provenance: was `projects/briefs/autonomous-loops/curate-<run-id>/patterns.md`.)

### Step 3 — Read learnings
Read `.claude/skills/sb-autonomous-loop/learnings.md` (project shard) AND `~/.claude/skills/autonomous-loop/learnings.md` (user-level skill, cross-project taste corpus). Tag each line by which skill phase it touched (discovery / fan-out / design-select / dry-run / rollout). Surface clusters.

### Step 4 — Propose edits
Based on patterns + learnings clusters, propose specific edits to:
- `references/lens-prompts.md` (if the diverse-angle instruction needs sharpening)
- `references/gate-format.md` (if G1, G2.5, or G4 wording needs refinement)
- The 4-criterion gate wording in SKILL.md (rare, requires ADR — write to `docs/adr/NNNN-*.md`)
- The denylist (additive only via this path; subtractive requires separate ADR)
- The `--fanout-n` default (currently 3 — change requires ADR)
- Restoration of an archived lens DSL (not currently bundled in Single Brain port; HITL provenance ADR `2026-05-22-autonomous-loop-karpathy-simplification` named this path)

Each proposed edit gets:
- Current state (file path + line/block)
- Proposed new state
- Justification (cite the run-IDs that triggered this)
- Rollback procedure (how to revert if the edit was wrong)

Write proposals to `reports/autonomous-loops/curate-<run-id>/proposals.md`. (HITL provenance: was `projects/briefs/autonomous-loops/curate-<run-id>/proposals.md`.)

### Step 5 — G2.5-style operator gate
Use AskUserQuestion to present each proposal individually:

```
question: "Apply this curate-mode proposal?"
options:
  - label: "Apply"
  - label: "Skip — needs more data"
  - label: "Reject — wrong call"
  - label: "Defer — ADR-required first"
```

### Step 6 — Apply approved edits
For each approved proposal:
1. Apply the edit (Edit tool).
2. Append a one-line entry to the target file's footer noting the curate run-id + date.
3. Draft an ADR title + 2-sentence rationale for this curate run; surface inline at the end. Single Brain convention: operator creates the ADR via direct file write at `docs/adr/NNNN-<topic>.md`. (HITL provenance: was `/log-decision` slash-command.)

### Step 7 — Last action
Append a one-line `learnings.md` entry summarizing the curate run.

## Curate-mode does NOT

- Apply edits without operator approval.
- Auto-write to `docs/adr/` (operator creates ADR files by direct write if ADR-worthy).
- Remove entries from the denylist.
- Restore an archived lens DSL without an ADR.
- Reduce gate count or skip-eligibility for existing gates.
- Edit SKILL.md's "Red Flags — STOP" section (this is invariant; changes require ADR).
