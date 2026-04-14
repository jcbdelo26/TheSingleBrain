# Subagent Verification Report

**Artifact**: Karpathy Guidelines skill (`.claude/skills/karpathy-guidelines/SKILL.md`) + CLAUDE.md coding behavior section
**Date**: 2026-04-14
**Rounds**: 1

## Review Verdict: FIXED

## Issues Found
| # | Severity | Location | Problem | Status |
|---|----------|----------|---------|--------|
| 1 | major | SKILL.md frontmatter | `allowed-tools: Read, Grep, Glob, Bash` grants permissions the behavioral skill never exercises; Bash is unjustified surface expansion | Fixed — removed `allowed-tools` entirely |
| 2 | major | SKILL.md description | `"coding guidelines"` trigger too generic — collides with unrelated requests about team coding standards | Fixed — replaced with `"karpathy guidelines"` and `"think before coding"` |
| 3 | minor | SKILL.md line 77 | Inner code block missing language tag | Fixed — added `text` language tag |
| 4 | minor | CLAUDE.md line 102 | Section placed as `###` under Workflow Best Practices; behavioral section should be its own `##` | Fixed — promoted to `## Coding Behavior (Karpathy Principles)` |
| 5 | nit | SKILL.md lines 71-74 | Arrow syntax `->` used for both prose and structural notation | Declined — internally consistent, Unicode arrows cause terminal rendering issues |
| 6 | nit | SKILL.md frontmatter | `user-invocable: true` is redundant (true is the default) | Fixed — removed line |

## Simplifications Applied
- Removed redundant `Don't:` callout from Simplicity First section (bullet list above already covered the same anti-patterns)

## Changes Made
- Frontmatter: removed `allowed-tools`, removed `user-invocable: true`, scoped description triggers
- Body: removed redundant Don't callout in section 2, added `text` language tag to code block
- CLAUDE.md: promoted section heading from `###` to `##`

## Reviewer's Summary
The core four guidelines are accurately represented, cross-references to sibling skills are correct and add genuine value, and the CLAUDE.md summary is concise. Two real issues needed fixing: the `allowed-tools` line granted permissions the skill never exercises, and the trigger phrase `"coding guidelines"` was broad enough to cause false-positive auto-invocations.

## Resolver's Notes
- Issue 5 DECLINED: `->` arrow syntax is internally consistent. Unicode `→` causes rendering issues in some terminal environments where Claude Code runs. The tradeoff favors compatibility.
