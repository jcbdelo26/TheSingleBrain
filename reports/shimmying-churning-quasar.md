# Plan: Instantiate Karpathy Guidelines Skill

## Context

The [forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills) repo packages Andrej Karpathy's [observations on LLM coding pitfalls](https://x.com/karpathy/status/2015883857489522876) as a Claude Code skill. It has four behavioral principles:

1. **Think Before Coding** — surface assumptions, ask for clarity, push back
2. **Simplicity First** — minimum code, no speculation, no premature abstraction
3. **Surgical Changes** — touch only what the task requires, match existing style
4. **Goal-Driven Execution** — define verifiable success criteria, verify before claiming done

These are high-value behavioral guardrails that complement existing skills in this workspace. The user wants them instantiated locally and adapted to this workspace's conventions.

## Approach: Hybrid (CLAUDE.md principles + standalone skill)

**Why hybrid, not just a skill?**
- The principles are *behavioral constraints* that should be always-on, not opt-in
- But the full guidelines (~120 lines) are too long for CLAUDE.md (currently 125 lines, 200-line cap)
- Solution: short principle summary in CLAUDE.md (always loaded) + detailed skill for deep reference

**Why not a `.claude/rules/` file?**
- Rules require a glob pattern — they're scoped to file types, not behavior
- These guidelines are universal behavioral constraints, not file-type-specific

**Why not install as a plugin?**
- The source repo has `.claude-plugin/` config for marketplace distribution
- This workspace uses inline skills in `.claude/skills/`, not external plugins
- Bringing plugin config would be structurally inconsistent

## Overlap Analysis

| Karpathy Principle | Existing Overlap | Resolution |
|---|---|---|
| Think Before Coding | `reverse-prompting` skill (5-question protocol) | Complementary: Karpathy = mindset, Reverse Prompting = formal process. Cross-reference in skill. |
| Simplicity First | `code-simplifier` agent (post-hoc cleanup) | Complementary: Karpathy = proactive prevention, simplifier = reactive cleanup. No conflict. |
| Surgical Changes | None | New capability — no existing skill covers this. |
| Goal-Driven Execution | `prompt-contracts` skill (4-part contract), `superpowers:verification-before-completion` | Complementary: Karpathy = lightweight check, Prompt Contracts = heavy-duty spec. Cross-reference in skill. |

Note: The system prompt already contains related directives ("Don't add features beyond what was asked", "Don't add error handling for impossible scenarios"). The CLAUDE.md addition reinforces these at the project level with attribution to Karpathy's framework.

---

## Step 1: Create the skill file

**File:** `.claude/skills/karpathy-guidelines/SKILL.md` (NEW)

**Frontmatter:**
```yaml
name: karpathy-guidelines
description: >
  Behavioral guidelines to reduce common LLM coding mistakes. Invoke when
  writing, reviewing, or refactoring code to get the full checklist for avoiding
  overcomplication, making surgical changes, surfacing assumptions, and defining
  verifiable success criteria. Triggers on "karpathy", "coding guidelines",
  "simplicity check", "am I overcomplicating this".
user-invocable: true
allowed-tools: Read, Grep, Glob, Bash
```

**Body structure** (~120 lines):
1. Title + one-line purpose + source attribution (Karpathy tweet link)
2. "Tradeoff" note: biases toward caution; use judgment on trivial tasks
3. Four numbered sections matching the source, each with:
   - Principle statement
   - 4-5 actionable bullet points (adapted from source)
   - Anti-pattern callout ("Don't: ...")
4. Pre-completion self-check checklist (5 items)
5. Cross-references to related skills:
   - Think Before Coding -> see also `/reverse-prompting`
   - Simplicity First -> see also `/simplify`
   - Goal-Driven Execution -> see also `/prompt-contracts`, `superpowers:verification-before-completion`
6. When to use / When NOT to use

**Key adaptations from source:**
- Remove `license: MIT` frontmatter (not used in this workspace's conventions)
- Add `user-invocable: true` and `allowed-tools` (workspace standard)
- Add cross-references to existing workspace skills (not in source)
- Add anti-pattern callouts (matching the superpowers style)
- Tune description triggers to avoid firing on every coding task (prevent noise from superpowers auto-invocation)

---

## Step 2: Add principles to CLAUDE.md

**File:** `CLAUDE.md` (MODIFY)
**Location:** After line 100 (`- Break subtasks small enough...`), before line 102 (`### Debugging Tips`)

**Content to add** (8 lines including heading + blank lines):

```markdown

### Coding Behavior (Karpathy Principles)

- **Think before coding** — surface assumptions, ask when unclear, present options when multiple valid approaches exist
- **Simplicity first** — minimum code that solves the stated problem; no speculative features, no single-use abstractions, no impossible-scenario error handling
- **Surgical changes** — touch only what the task requires; match surrounding style; don't clean up or refactor outside your change scope
- **Goal-driven execution** — define what "done" looks like before starting; verify against those criteria before claiming completion
```

**Impact:** CLAUDE.md goes from 125 -> ~133 lines (well under 200 cap).

---

## Commit Sequence

Per workspace git rules (separate commits per file):

1. `git add .claude/skills/karpathy-guidelines/SKILL.md`
   - Message: `feat(skill): add karpathy-guidelines — behavioral guardrails for LLM coding`

2. `git add CLAUDE.md`
   - Message: `docs(claude-md): add Karpathy coding behavior principles`

---

## Verification

1. Run `claude` and type `/karpathy-guidelines` — confirm the skill appears in autocomplete and loads correctly
2. Verify CLAUDE.md line count stays under 200: `wc -l CLAUDE.md`
3. Confirm no frontmatter parse errors by checking skill loads without warnings
4. Test auto-discovery: ask Claude to "write a function" and check that the CLAUDE.md principles influence behavior (should see assumption-surfacing, minimal code, etc.) without the full skill auto-invoking on every task
