# Gate format — G1 / G2.5 / G4

Three gates. Two are mandatory operator pauses at irreversibility frontiers; one is conditional. Do not improvise.

History: prior versions specified four gates (G1, G2, G3, G4). G2 (lens-set announce) and G3 (mandatory design-select-even-on-convergence) were collapsed into a single conditional G2.5 per ADR `2026-05-22-autonomous-loop-karpathy-simplification`. The dry-run worktree + G4 cover the safety property G2/G3 were paying for.

## G1 — candidate-pick (AskUserQuestion, MANDATORY)

Use the `AskUserQuestion` tool. Format:

```
question: "Which loop candidate should we execute now?"
header: "Candidate" (≤12 chars)
multiSelect: false
options:
  - label: "<candidate target — ≤5 words>"
    description: "<acceptance-signal + which of the 4 criteria pass/fail in ≤80 chars>"
  - label: "<candidate 2>" ...
  - label: "None of these — exit"
    description: "Stop the skill; nothing written beyond 00-discovery.md."
  - label: "Re-scan with overrides"
    description: "Loop back to Step 1; operator will adjust scope inline."
```

Cap candidate options at 5 (skill's 7-cap minus the 2 fixed exit options). If discovery surfaced >5 viable candidates, the skill picks the 5 with the most ✅ criteria and lists the rest in `00-discovery.md` for future runs.

**A candidate that fails any of the 4 criteria appears in the AskUserQuestion list with a `❌` prefix on the description.** If operator picks such a candidate, the skill refuses inline and offers to remove the entry from `loop-candidates.md`.

## G2.5 — design-select-on-conflict (AskUserQuestion, CONDITIONAL)

Fires IFF either:
- (a) The merge table in `03-merge.md` produced ≥1 `⚠ conflict` row, OR
- (b) Operator passed `--gate-on-converge` as a skill arg at invocation.

If neither condition holds, the skill writes `04-selection.md` with a `consensus-auto-selected` note (no operator pause) and advances to the dry-run step.

When G2.5 fires, use the `AskUserQuestion` tool. Format:

```
question: "Merge surfaced conflict — which design should we dry-run?"
header: "Design" (≤12 chars)
multiSelect: false
options:
  - label: "<design A — ≤5 words>"
    description: "<RECOMMENDATION from N sub-agents; ⚠ conflict on K dimensions>"
  - label: "<design B>" ...
  - label: "Re-fan with more sub-agents"
    description: "Back to Step 3 with --fanout-n bumped by 2."
  - label: "Kill candidate"
    description: "Advance to G4 with status=rejected. Worktree never created."
```

**Why this gate is still cheap when it fires:** a real merge conflict means parallel sub-agents disagreed on BLAST RADIUS, ACCEPTANCE SIGNAL, or RECOMMENDATION. Picking the wrong design wastes worktree work + dry-run cycles. The 2-second ask earns its keep here. If you find yourself feeling G2.5 is redundant *even on the conflict path*, the fix is an ADR amending this gate spec — not a silent skip in the moment.

## G4 — rollout (inline, MANDATORY)

Plain-text inline output, no tool. Format:

```
Dry-run complete for candidate "{target}".
Worktree: {worktree_path}
Acceptance signals:
  - Generic structural assertions: {✅ / ❌ — details}
  - Candidate-declared signal: {✅ / ❌ / not-declared}
Diff summary: {git diff --stat output, max 20 lines}
ADR-worthy assessment: {draft title + 2-sentence rationale, OR "not ADR-worthy because..."}

Approve rollout? Reply: approve / reject / inspect-worktree
```

**Wait for an explicit inline reply. Do NOT proceed on timeout.** G4 is the irreversibility frontier — silence is not consent.
