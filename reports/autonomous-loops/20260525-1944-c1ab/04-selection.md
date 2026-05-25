# Selection — consensus-auto-selected

> No G2.5 ceremony fired. Zero `⚠ conflict` rows in `03-merge.md`. `--gate-on-converge` arg not passed by operator. Skill advances to dry-run with the consensus design.

## Consensus design (verbatim from `03-merge.md`)

**Two-region append matching the existing P1-P8 shape:**

1. **Rule-body region**: append 5 new `### PN. <Name>` prose sections after the last existing P8 prose block. P8 audit table starts at line 110, so rule prose ends before that (line 109 boundary). Insertion happens between the last P8 prose line and the audit table heading.

2. **Audit-table region**: append 5 new audit-table rows after the last existing P8 audit row (currently line 117).

3. **Each new rule body must contain the required keyword guards**:
   - P9 ⊃ `participant_consent_map` + Apr-2026 in-meeting-consent-decline metadata propagation
   - P10 ⊃ `DSAR` + `tombstone` + 30-day SLO + content-hash legal hold
   - P11 ⊃ `parent_utterance_id` (utterance-scope retention parity)
   - P12 ⊃ `vw_conference_ledger_hermes` (filter integrity)
   - P13 ⊃ `pinecone_query_audit` (analyzer-read audit log)

4. **Acceptance signal = strictest intersection of sub-agent signals**:
   - `grep -cE "^### P(9|10|11|12|13)\." .claude/agents/privacy-compliance-checker.md` returns **5**
   - `grep -cE "^\| P(9|10|11|12|13) \|" .claude/agents/privacy-compliance-checker.md` returns **5**
   - `grep -c "participant_consent_map" .claude/agents/privacy-compliance-checker.md` returns **≥1**
   - `grep -c "DSAR" .claude/agents/privacy-compliance-checker.md` returns **≥1**
   - `grep -c "tombstone" .claude/agents/privacy-compliance-checker.md` returns **≥1**
   - `grep -c "pinecone_query_audit" .claude/agents/privacy-compliance-checker.md` returns **≥1**
   - YAML frontmatter parses cleanly (Python `yaml.safe_load` on extracted frontmatter block)
   - Registry-declared signal: `grep -c "P9\|P10\|P11\|P12\|P13"` returns ≥5 (✅ — implied by stronger heading + row checks above)

## Rationale for consensus-auto-select (audit trail)

All 3 sub-agents recommended `ship-it`. The diverse angles (append-only-diff vs symmetry-preservation vs schema-conformance-first) converged on the same two-region append shape because the candidate has dense prior-art-in-file constraint (existing P1-P8 with rigid `### PN.` heading + 5-column audit-table row pattern). When prior-art constraint is high, diverse angles compress toward the same answer — which is the consensus-auto-select pattern that ADR 2026-05-22-autonomous-loop-karpathy-simplification was designed to capture.

This contrasts with today's earlier loop run `20260525-1727-9b4f` (Pre-build Gate ADR substrate authoring), where 2/3 sub-agents recommended `refuse-fails-criterion-3` and 1/3 recommended `ship-with-caveat` — that run fired G2.5 because prior-art constraint was looser (no template ADR existed). The same skill correctly distinguished both cases.

## Disposition

Advance to Step 5 (dry-run in worktree).
