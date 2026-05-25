# Merge — fan-out solutions × dimensions

> Three sub-agents, each picked a distinct diverse angle. Cross-checked dimension-by-dimension. No synthesis attempted (per SKILL.md Step 3 step 6: "Do NOT synthesize").

## Solutions × dimensions

| Dimension | Sub-agent 1 (append-only-diff) | Sub-agent 2 (symmetry-preservation) | Sub-agent 3 (schema-conformance-first) | Conflict? |
|---|---|---|---|---|
| **SOLUTION** | Two atomic Edits — one for rule-body append, one for audit-table append; anchor on last P8 line | Single contiguous P9-P13 block matching P1-P8 organism-shape; two regions touched | Template extraction from live P1-P8 + P9-P13 emission matching extracted template; two regions touched | No conflict — all three converge on "two-region append matching existing shape" |
| **RISKS (R1)** | Anchor uniqueness — mitigate with surrounding-line context | Audit-table column drift if P1-P8 not byte-uniform | Audit-table column drift if P1-P8 not byte-uniform | Convergent — same risk class identified by 2/3 sub-agents (table drift) |
| **RISKS (R2)** | Table column count drift | Heading-level mismatch breaking downstream grep | Trailing-newline / heading-level mismatch breaking downstream parsers | Convergent — table + heading-shape risks fully covered |
| **BLAST RADIUS** | `.claude/agents/privacy-compliance-checker.md` only — matches allowlist | `.claude/agents/privacy-compliance-checker.md` only — single file, two regions | `.claude/agents/privacy-compliance-checker.md` only — matches allowlist | No conflict — unanimous allowlist match |
| **ACCEPTANCE SIGNAL** | grep ≥5 + content-grep (consent_map / DSAR+tombstone / pinecone_query_audit) + YAML frontmatter parse via `python-frontmatter` lib | grep `^### P(9\|1[0-3])\.` =5 + audit-row grep =5 + YAML parse via stdlib re+yaml + content-grep | grep `^### P(9\|10\|11\|12\|13)\.` =5 + audit-row grep =5 + content-grep + YAML parse via stdlib re+yaml | No conflict — same checks, different regex syntax; intersection is the strongest spec (use sub-agent 2/3's stricter `^### PN\.` anchor + audit-row anchor + content greps) |
| **RECOMMENDATION** | ship-it | ship-it | ship-it | **CONSENSUS** — all 3 recommend ship-it |
| **OVER-CAP FLAG** | ✅ 158 words | ✅ 165 words | ✅ 155 words | None over-cap |

## Conflict count: **0** (zero `⚠ conflict` rows)

## Consensus design

All three sub-agents converged on a **two-region append matching the existing P1-P8 shape**:
1. Append 5 new `### PN. <Name>` prose sections after the last existing P8 prose block (which is at line 88+, before the audit table)
2. Append 5 new audit-table rows after the last existing P8 audit row (line 117)
3. Each new rule body must contain the required keyword guards (P9⊃`participant_consent_map`, P10⊃`DSAR`+`tombstone`, P13⊃`pinecone_query_audit`)
4. Acceptance signal = union of all three sub-agents' checks (strictest intersection wins): grep `^### P(9|10|11|12|13)\.` =5 AND audit-row grep `^\| P(9|10|11|12|13) \|` =5 AND content-grep (consent_map / DSAR+tombstone / pinecone_query_audit / pinecone_query_audit) AND YAML frontmatter parses

## G2.5 disposition

**Skipped** — zero `⚠ conflict` rows AND `--gate-on-converge` not passed. Advancing to Step 4 with `consensus-auto-selected` note in `04-selection.md`.
