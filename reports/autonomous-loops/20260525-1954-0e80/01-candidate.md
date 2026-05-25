# 01-candidate — chosen candidate

**G1 outcome**: operator-confirmed C4 via AskUserQuestion (run dispatched explicitly on C4; G1 confirm gate honored).

## C4 — U9: Verbatim Backfill Workflow Spec

Verbatim from `reports/loop-candidates.md` lines 73–89:

```
target: reports/wf-verbatim-backfill-workflow-spec.md
last-run:
```

**Acceptance signal**: file exists AND `grep -c "backfill\|conference_ledger\|backfill_state\|content_hash" reports/wf-verbatim-backfill-workflow-spec.md` returns ≥4

**File allowlist**:
- `reports/wf-verbatim-backfill-workflow-spec.md`

**4-criterion eval** (all ✅, see 00-discovery.md for detail):
1. ✅ Bounded blast radius — new doc-only file in reports/; no denylist path
2. ✅ Acceptance signal exists — grep count verifiable
3. ✅ Decision-free interior — backfill design flows from G-B Layer-2 v1 applied schema (2026-05-24) + we-want-to-plan-modular-lollipop.md §U9; no undecided architectural choices
4. ✅ Operator-gated only at boundaries

## Substrate facts (passed verbatim into each fan-out prompt)

See 00-discovery.md §"Substrate facts feeding the spec" — 11 facts already-decided that the spec consolidates. None require mid-flight policy invention.

## Provenance

- Dispatched by: operator (askai@chiefaiofficer.com)
- Time: 2026-05-25 19:54 Manila
- Workspace: `e:\The Single Brain` (feature/wf-11-meet-recording-sync branch)
- Substrate confidence: HIGH — sibling spec U7 (commit `7fdcf52`) demonstrates the consolidation pattern is achievable inside the gate constraints
