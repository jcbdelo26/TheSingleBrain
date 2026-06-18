# Candidate — C1: U5 Privacy-Compliance Agent P9–P13 Rules

**Source registry**: `reports/loop-candidates.md` C1 entry (lines 13–31)
**Source plan unit**: `reports/we-want-to-plan-modular-lollipop.md` U5 (lines 175–182)
**Pre-pick by operator** at invocation: `candidate=C1`

---

## Registry entry (verbatim)

```
target: .claude/agents/privacy-compliance-checker.md
last-run:
```

**Acceptance signal**: `grep -c "P9\|P10\|P11\|P12\|P13" .claude/agents/privacy-compliance-checker.md` returns ≥5

**File allowlist**:
- `.claude/agents/privacy-compliance-checker.md`

**4-criterion eval**:
1. ✅ Bounded blast radius — single agent definition file; no denylist path
2. ✅ Acceptance signal exists — grep count for P9–P13 rules is verifiable
3. ✅ Decision-free interior — rules derived from SOP Deviation #11 + ADR-0002; no new policy invention needed
4. ✅ Operator-gated only at boundaries — G1 + G4 are the only pauses

---

## U5 spec (canonical, from `reports/we-want-to-plan-modular-lollipop.md` lines 177–182)

**Rules to append** (P9–P13):

- **P9** — `participant_consent_map` present + non-empty. Apr-2026 in-meeting-consent-decline metadata propagation required. Keyword guard: must contain `participant_consent_map`.
- **P10** — BQ JSON-column DSAR procedure documented. Keyword guard: must contain `DSAR` + `tombstone`. Indefinite-retention DSAR rails: soft-delete tombstone + content-hash legal hold + 30-day DSAR completion SLO.
- **P11** — Verbatim retention parity with parent record. Tombstoning a `parent_utterance_id` cascades tombstones to all child chunks simultaneously (utterance-scope retention parity).
- **P12** — `vw_conference_ledger_hermes` filter integrity. Keyword guard: must reference the view name.
- **P13** — Analyzer-read audit log present. Points to `pinecone_query_audit` BQ table per U8a. Keyword guard: must contain `pinecone_query_audit`.

**Acceptance signal sub-steps** (from plan lines 179–182):
1. YAML frontmatter parse — validate well-formed; rules array contains P1–P13
2. Rule-text grep — for each rule P9–P13, verify required keywords present (above)
3. Cross-reference validate — P13 references `pinecone_query_audit` table; P12 references `vw_conference_ledger_hermes` view
4. Sanity dry-run via fixture (OPTIONAL, not gated) — skip if fixture not yet present (it isn't — U11a is rank-3 in upstream `/sb-parallel-streams` inventory, not yet authored)

## Pre-state of target file

- 136 lines total
- Contains P1–P8 at lines 43, 52, 61, 67, 73, 82, 88, 94 (per probe at 19:43)
- Contains P1–P8 audit-table rows at lines 110–117
- Grep count for `P9\|P10\|P11\|P12\|P13` = **0** (confirmed live)
- Target post-state grep count: **≥5** (one match per rule heading is sufficient; the audit-table extension provides additional matches)

## Why dry-run-then-G4 is the right safety shape

- File is read by R7-as-an-agent at workflow-runtime; if rule text is malformed, R7 invocation could throw OR silently miss compliance checks. The dry-run worktree catches malformed YAML/markdown structure before merge.
- File is referenced by 4 downstream specs (U7 X1-X7 nodes, U8a `pinecone_query_audit` DDL, U10 Hermes citation resolver, U11a verification fixture). G4 ensures operator confirms the rule shape matches downstream consumer expectations before merge.
