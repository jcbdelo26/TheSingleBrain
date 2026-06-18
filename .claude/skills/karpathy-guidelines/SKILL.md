---
name: karpathy-guidelines
description: >
  Behavioral guidelines to reduce common LLM coding mistakes. Invoke when
  writing, reviewing, or refactoring code to get the full checklist for avoiding
  overcomplication, making surgical changes, surfacing assumptions, and defining
  verifiable success criteria. Triggers on "karpathy", "karpathy guidelines",
  "simplicity check", "am I overcomplicating this", "think before coding".
---

# Karpathy Guidelines

Behavioral guidelines to reduce common LLM coding mistakes, derived from [Andrej Karpathy's observations](https://x.com/karpathy/status/2015883857489522876) on LLM coding pitfalls.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks (typo fixes, single-line changes), use judgment — not every change needs the full checklist.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them — don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

Don't: Start coding immediately with silent assumptions about scope, tech choices, or edge cases. Don't rationalize ambiguity away — surface it.

> See also: `/reverse-prompting` for a structured 5-question protocol that formalizes this principle.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

> See also: `/simplify` for post-hoc code simplification when complexity has already been introduced.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it — don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: every changed line should trace directly to the user's request.

Don't: Rename variables for "clarity", add type annotations to untouched code, reformat surrounding blocks, or "while I'm here" refactor adjacent functions.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" -> "Write tests for invalid inputs, then make them pass"
- "Fix the bug" -> "Write a test that reproduces it, then make it pass"
- "Refactor X" -> "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```text
1. [Step] -> verify: [check]
2. [Step] -> verify: [check]
3. [Step] -> verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

Don't: Claim "done" without running verification. Don't define success as "it compiles" when the real bar is "it handles edge cases correctly".

> See also: `/prompt-contracts` for a heavyweight 4-part contract (GOAL/CONSTRAINTS/FORMAT/FAILURE) and `superpowers:verification-before-completion` for the verification-before-claiming-done discipline.

## Pre-Completion Self-Check

Before delivering any implementation, run through this checklist:

- [ ] Did I surface all assumptions, or did I silently pick an interpretation?
- [ ] Is this the simplest solution, or did I add speculative complexity?
- [ ] Does every changed line trace to the user's request, or did I "improve" unrelated code?
- [ ] Did I define what "done" looks like, and have I verified against it?
- [ ] If I removed this code and rewrote it from scratch in 10 minutes, would it look the same?

## When to use

- Before starting any non-trivial implementation
- During code review (self or peer)
- When you catch yourself writing "while I'm here..." changes
- When a task feels like it's growing beyond the original scope
- When you're unsure whether you're overcomplicating something

## When NOT to use

- Trivial changes (typo, log line, config value)
- Exploratory prototypes where speed matters more than polish
- Tasks with exhaustive specs already provided (use `/prompt-contracts` instead)
