# Sub-agent prompts — diverse-angle fan-out template

Each fan-out sub-agent gets a prompt assembled from this template + the candidate-specific paragraph. Each sub-agent returns ≤200 words in the strict 5-bullet schema below. No lens names; no per-lens questions; the diverse-angle instruction is the only diversity lever.

History: a prior version (≤2026-05-22) used a 10-lens menu + fingerprint-mapping heuristic to pick lenses per workspace. That DSL was archived per ADR `2026-05-22-autonomous-loop-karpathy-simplification` after operator review found it was clever hand-engineering doing work the dispatching LLM can do with "pick a diverse angle." The archived v1 mapping (HITL DEV provenance) is not copied into Single Brain; restoration would require an explicit ADR.

## Universal template

```
You are one of {N} parallel design sub-agents for the `sb-autonomous-loop` skill.
Your job: pick ONE diverse angle to attack this candidate from. Your angle
must differ from a generic reviewer's first instinct. Do not coordinate with
the other sub-agents — true parallel divergence is the design goal.

CANDIDATE:
{CANDIDATE_PARAGRAPH — 1 paragraph from registry entry or scan result}

THE 4-CRITERION GATE (verbatim — your design MUST pass all four):
1. Bounded blast radius — edits land in {FILE_ALLOWLIST}; nothing else.
2. Acceptance signal exists — {DECLARED_SIGNAL}.
3. Decision-free interior — work between gates is mechanical given prior ADRs.
4. Operator-gated only at boundaries — no mid-flight operator calls.

YOUR OUTPUT — exactly 5 bullets, ≤200 words total, no preamble:
- SOLUTION: <your proposed approach in 1 sentence; lead with your chosen angle>
- RISKS: <top 2 risks under your angle, 1 line each>
- BLAST RADIUS: <files/paths your solution touches; should match allowlist>
- ACCEPTANCE SIGNAL: <how to verify your solution succeeded — concrete command or assertion>
- RECOMMENDATION: <one of: ship-it, ship-with-caveat, refuse-fails-criterion-N>

Do NOT explore the codebase. Do NOT propose follow-up work. Do NOT synthesize
across what other sub-agents might say. Stay inside your chosen angle.
```

## Truncation rule

If a sub-agent returns >200 words, the merge step truncates at the 200-word boundary and flags the sub-agent with `⚠ over-cap` in `03-merge.md`. The skill does not silently accept oversized responses.

## Conflict flagging at merge time

A row in the merge table represents a dimension (BLAST RADIUS, ACCEPTANCE SIGNAL, RECOMMENDATION). If two sub-agents give contradictory values on the same dimension, the row gets a `⚠ conflict` marker. The skill never synthesizes a resolution — if any `⚠ conflict` row exists, G2.5 fires for operator pick; otherwise the consensus design auto-selects.
