# Canary protocol — swap Step 4 sub-agent fan-out for Agent Team

> **Single Brain port note**: This file is HITL DEV provenance, copied verbatim from the operator-named source path `E:\HITL\HITL DEV\.claude\skills\autonomous-loop\canary-team-fanout.md`. The canary tested HITL DEV's `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` flag during the 2026-05-22 → 2026-05-29 window. **Status in Single Brain**: reference pattern only — not active. Pre-flight bullets reference HITL substrate (`.claude/.hooks-enabled`, `decisions/log.md ## 2026-05-22T13:50+08:00`, etc.) that does not exist in Single Brain. Operator can resurrect this canary if Single Brain enables the Agent-Teams flag in the future; HITL substrate references would need translation per `SINGLE_BRAIN_NOTES.md` at that time.

**Status:** canary, operator-driven, NOT in SKILL.md body. Active 2026-05-22 → 2026-05-29 per `decisions/log.md ## 2026-05-22T13:50+08:00 — Experimental Agent Teams enabled at project scope`.

**Scope:** Replaces autonomous-loop **Step 4 only** (parallel fan-out). G1, G2, G3, G4 contracts unchanged. Steps 1–3, 5–8 unchanged. Output layout (`02-fanout/<lens>.md`, `03-merge.md`) unchanged.

**Who invokes:** the operator, manually, between Step 3 (G2 announcement) and Step 5 (G3 design-select). The skill does not auto-detect this canary — operator pauses the loop after lens-set is announced, runs the team substitution, then resumes the loop at G3 by pasting the merge table back.

**Why not modify SKILL.md:** overrides-schema v1 does not support dispatch-substrate swaps. Editing user-level SKILL.md for a 1-week canary violates HR-007 200-line ceiling discipline (would require a `references/team-fanout.md` overflow + ADR). Operator-driven swap is reversible at zero cost on 2026-05-29.

---

## Pre-flight (before invoking the team)

- [ ] Current run-id exists. `01-candidate.md` is written. G2 lens-set is announced and not overridden (or override is settled).
- [ ] Lens count = 3, 4, or 5. Teams below 3 are not worth coordination overhead; above 5 wastes tokens.
- [ ] Candidate file allowlist is ≤ ~15 files. Wider allowlists make team coordination harder than sub-agent fan-out — fall back to default Step 4.
- [ ] Hook trinity is enabled (`cat .claude/.hooks-enabled` → `1`). Canary-day flag is OFF (`.claude/.hooks-canary` absent or `0`). The canary tests hook behavior under teams; disabled hooks invalidate the test.
- [ ] `claude --version` ≥ 2.1.32. `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` in `.claude/settings.json`.
- [ ] No other team is active (per doc: one team at a time per lead).
- [ ] Baseline: note `wc -l .claude/audit.jsonl` before spawning. Used post-run to verify JSONL line count matches expected writes and no lines are byte-garbled.

## Spawn — operator says to lead

Verbatim template. Substitute `{candidate-target}`, `{run-id}`, `{lens-list}`, `{candidate-paragraph}`.

```
Spawn a {N}-teammate team to fan out lens reviews for autonomous-loop candidate
"{candidate-target}", run-id {run-id}. One teammate per lens: {lens-list}.

Per-teammate spawn prompt — REPEAT VERBATIM for each lens, substituting {LENS}
and the matching one-line question from references/lens-prompts.md:

  You are the {LENS} lens reviewer for autonomous-loop run {run-id}.

  Candidate: {candidate-paragraph}

  Your single question: {one-line lens question from lens-prompts.md}

  Return EXACTLY this 5-bullet schema, ≤200 words total:
    SOLUTION: <≤40 words>
    RISKS: <≤40 words>
    BLAST RADIUS: <files touched + reversibility>
    ACCEPTANCE SIGNAL: <verifiable done check>
    RECOMMENDATION: <one of: PROCEED / MODIFY / KILL + ≤15-word rationale>

  4-criterion gate (verbatim, must hold for your RECOMMENDATION to be PROCEED):
    1. Bounded blast radius (pre-declared allowlist, no decisions/log.md /
       CLAUDE.md / MEMORY.md / voice.md / hard-rules.md / .secrets/ /
       *credentials* / *token*).
    2. Acceptance signal exists (verifiable done check).
    3. Decision-free interior (mechanical given prior ADRs).
    4. Operator-gated only at boundaries (G1 + G4 only).

  Output file: projects/briefs/autonomous-loops/{run-id}/02-fanout/{LENS}.md
  Write your 5-bullet response there. Do NOT synthesize across lenses. Do NOT
  message other teammates about content — only about coordination (e.g.,
  "starting", "done", "blocked on X"). Adversarial debate happens at merge
  time, not in your individual response.

After all teammates write their files, lead builds the merge table per
SKILL.md Step 4 item 5: solutions × dimensions, ⚠ conflict on row-level
disagreements, ⚠ over-cap on >200-word responses. Lead writes
03-merge.md. Lead does NOT synthesize a recommendation. Lead does NOT
proceed to G3 — that is the operator's job.

When the merge table is written, message me with: "merge table ready at
03-merge.md, awaiting G3 operator pick". Then shut down all teammates and
clean up the team.
```

## What the team adds over sub-agents (and what it doesn't)

Subagent fan-out (SKILL.md default) produces N independent responses synthesized into a merge table. Teammates can do exactly the same — same prompt, same schema, same file output. **The canary value is NOT in the parallel execution itself** (subagents already do that). It's in two specific behaviors:

1. **Coordination signal in real time.** Teammates send "starting" / "done" messages. If one stalls or hits an error, the lead sees it via `TeammateIdle` (or its absence) and can spawn a replacement or message the stuck teammate — subagents are fire-and-forget.
2. **Adversarial review at merge time.** After all 5-bullet responses land, the lead can optionally ask one teammate (the `adversarial` lens, if picked, or a freshly-spawned `red-team` teammate) to read all other lens responses and flag rows where the bullet schemas hide real disagreement that the merge table's row-level ⚠ conflict flagging would miss. This is the doc's "competing hypotheses" pattern applied to lens review.

**If lenses converge unanimously (no ⚠ conflict in the merge), the team adds nothing over sub-agents for this run.** That's a kill signal for the canary, not a problem with the run — note it in the post-run checklist below.

## Mid-run checks

- [ ] Each teammate stays in its lane (only writes to its own `02-fanout/{lens}.md`). File-conflict check: `git status --porcelain projects/briefs/autonomous-loops/{run-id}/02-fanout/` should never show two teammates touching the same file.
- [ ] No teammate spawns its own sub-agents or tries to read other teammates' fan-out files mid-run (doc forbids nested teams; lens responses must be independent for the merge table to mean anything).
- [ ] No teammate touches `decisions/log.md`, `CLAUDE.md`, `MEMORY.md`, or any path in the 4-criterion denylist. Lens response files only.
- [ ] If a teammate hits an error and stalls (per doc's known limitation: "teammates may stop after encountering errors"), operator either messages directly with new instructions or spawns a replacement. Do not let a stuck teammate block the merge.
- [ ] Lead does not start implementing tasks itself (per doc's known limitation). If observed: tell lead "wait for your teammates to complete their tasks before proceeding".

## Post-run (after lead writes 03-merge.md and shuts down team)

- [ ] All N lens files exist at `02-fanout/{lens}.md`. Each ≤200 words. Each conforms to the 5-bullet schema.
- [ ] `03-merge.md` is written by the lead. Rows mark ⚠ conflict where lenses disagree on the same dimension; rows mark ⚠ over-cap where any lens exceeded 200 words.
- [ ] Lead did NOT synthesize a recommendation in `03-merge.md`. (If it did, that's a Red Flag — agent quorum is not operator consent.)
- [ ] Lead messaged operator "merge table ready" and is in idle / shutdown state. No active teammates remain (`/teams` or doc-described mechanism).
- [ ] `.claude/audit.jsonl` line count grew by approximately N × (file-writes-per-teammate). Inspect the last ~20 lines: each is valid JSON, no byte-level interleaving. **If garbled lines found: kill trigger (iii) from the agent-teams ADR fires — disable the flag immediately.**
- [ ] Token spend for this fan-out is ≤ 3× a default sub-agent fan-out on a comparable run. **If higher: kill trigger (ii) fires.**

## Resume the loop at G3

Operator runs G3 manually per SKILL.md Step 5 — open `03-merge.md`, eyeball the designs + ⚠ conflict rows, invoke `AskUserQuestion` in the gate-format.md G3 shape with the distinct designs as options. Picks one, picks Re-fan, or picks Kill. From there the loop resumes per SKILL.md Steps 6–8 — worktree dry-run, G4 rollout, learnings prompt. **Nothing in Steps 5–8 changes for the canary.** The team is gone by the time G3 fires.

## Canary verdict (run after each invocation)

Score each invocation on a one-line note appended to this file's `## Canary log` section below:

```
YYYY-MM-DD run-id={id} lenses={N} converged={Y/N} hooks-clean={Y/N} tokens-vs-baseline={ratio} verdict={WIN/NEUTRAL/LOSS}
```

- **WIN** = ⚠ conflict surfaced + adversarial review caught something the subagent merge table would have missed + hooks clean + tokens ≤2× baseline.
- **NEUTRAL** = team produced same merge table the subagents would have, but hooks clean and tokens reasonable. The canary is informative, not load-bearing.
- **LOSS** = any hook damage, byte-garbled audit JSONL, token-runaway >3×, or operator confusion from team coordination overhead.

**Promotion gate** (per agent-teams ADR trigger v): one WIN within the 2026-05-29 window promotes the team-fanout swap to a follow-up ADR + SKILL.md Step 4 amendment + `references/team-fanout.md` overflow file. **Demotion gate**: any LOSS, or zero invocations by 2026-05-29, fires the agent-teams ADR kill trigger (i) or (ii)/(iii).

## Canary log

<!-- one line per invocation; append-only -->
2026-05-22 run-id=20260522-0600-69a6 lenses=5 converged=N hooks-clean=Y tokens-vs-baseline=1.0x verdict=BASELINE-NOT-CANARY substrate=sub-agent-fanout-default candidate=claudeclaw-codebase-inventory note=ran-before-canary-feedback-landed-serves-as-divergence-baseline
