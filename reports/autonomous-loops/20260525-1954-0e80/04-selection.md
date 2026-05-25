# 04-selection — consensus-auto-selected

**G2.5 status**: SKIPPED. Merge produced zero `⚠ conflict` rows AND operator did not pass `--gate-on-converge`. Per `references/gate-format.md` §G2.5 the gate does not fire under either condition.

**Past-learning applied**: `feedback_g25_complement_conflict.md` (auto-memory; treat as past taste preference) — G2.5 should NOT fire on complement conflicts where sub-agents diverge on supplementary layout content but converge on RECOMMENDATION + BLAST RADIUS. The three sub-agents here are exactly that pattern: complementary layout refinements, identical blast radius, identical ship-it recommendation.

## Selected design

**Combine all three complementary refinements** — they are orthogonal layout disciplines, not exclusive design commitments. The dry-run worktree will author a single spec file that absorbs all three:

### Selected design composition

1. **Header block** (pinned-SHA discipline from sub-agent 2 R2):
   - Title: `WF-Verbatim-Backfill Workflow Spec (U9)`
   - Source-SHA pin: line citing the exact `we-want-to-plan-modular-lollipop.md` commit-SHA the spec was authored against (avoids "spec drifted from plan" decoupling).
   - Sibling-spec cross-ref: link to U7 commit `7fdcf52`.

2. **§0 — Implementer Traps & Disambiguations** (from sub-agent 2):
   - 5 pre-empted misreads listed verbatim (HYBRID priority trigger, concurrency=1 semantics, reclaim S1-S5 sub-mode framing, `[empirical-uncertainty]` inheritance posture, clone-source identity).
   - Each trap = 1 line max. No editorializing beyond what §U9 already states.

3. **§1 — Downstream Consumer Contract** (from sub-agent 3):
   - Three named consumers (apply-plan author / U10 resolver-map author / U18 on-call runbook).
   - Per consumer, list the named grep anchors they will cite. Anchor names use U7-style heading conventions for sibling-isomorphism (from sub-agent 1).

4. **§2–§N — substrate consolidation** (skeleton mirroring U7 from sub-agent 1):
   - Sections walk §U9 lines 245-363 in source order (preserves cite-line stability).
   - Heading levels mirror U7: `## <Section>` for top-level pillars; `### <Sub-section>` for substrate primitives.
   - Reclaim sub-mode S1-S5 + reachability state machine S1-S5 + DDL + receipts schema each get their own `###` anchor (per sub-agent 3 contract).

5. **`[empirical-uncertainty:LUn]` indexed tags** (from sub-agent 3 R2 mitigation):
   - LU1 = OpenAI tier undocumented; LU2 = Pinecone Builder QPS not pulled; LU3 = Drive quota baseline unmeasured.
   - Each tag placed adjacent to the substrate surface it qualifies (inline, not buried in prose).

### Acceptance signal (composite — superset of the registry-declared signal)

**Floor** (registry, must pass):
```
test -f reports/wf-verbatim-backfill-workflow-spec.md && \
  [ $(grep -c "backfill\|conference_ledger\|backfill_state\|content_hash" \
        reports/wf-verbatim-backfill-workflow-spec.md) -ge 4 ]
```

**Additional structural assertions** (composite of sub-agents 1+2+3 bonus signals):
```
# Empirical uncertainty annotations grep-addressable + indexed
grep -c "\[empirical-uncertainty:LU[123]\]" reports/wf-verbatim-backfill-workflow-spec.md  # ≥ 3

# Named anchors present (contract for downstream consumers)
grep -c "^## \|^### " reports/wf-verbatim-backfill-workflow-spec.md  # ≥ 10

# Source-SHA pin present
grep -c "we-want-to-plan-modular-lollipop.md" reports/wf-verbatim-backfill-workflow-spec.md  # ≥ 1
```

### Blast radius (unchanged from all three sub-agents)

- `reports/wf-verbatim-backfill-workflow-spec.md` (NEW, single file)
- Allowlist-match: ✅

### Risks consolidated (from each sub-agent's R1/R2)

| Risk | Source | Mitigation in this design |
|---|---|---|
| U7 skeleton may not natively slot reclaim S1-S5 / state machine / quarantine | Sub-agent 1 R1 | Add §-level sections for backfill-only substrate; mirror U7 *style*, not slot-for-slot mapping |
| U7 phrasing inherited may misread in backfill context | Sub-agent 1 R2 | §0 trap audit pre-empts the 3 most likely backfill-vs-forward misreads |
| §0 trap list inflates into policy invention | Sub-agent 2 R1 | Each trap line is ≤1 line + must cite a §U9 source line; no editorializing |
| §U9 source lines drift between read/write | Sub-agent 2 R2 | Pin commit-SHA of source plan in spec header |
| Anchor names drift from U7 conventions | Sub-agent 3 R1 | U7-isomorphic heading style is sub-agent 1's primary mechanism — covered |
| Empirical-uncertainty annotations prose-buried | Sub-agent 3 R2 | Indexed `[empirical-uncertainty:LUn]` tags inline per surface |

### Recommendation

`ship-it` — unanimous across the three sub-agents.

---

## Worktree plan for Step 5

1. Create `.scratch/worktrees/20260525-1954-0e80/` from current branch (`feature/wf-11-meet-recording-sync`) via `git worktree add`.
2. Inside worktree, author `reports/wf-verbatim-backfill-workflow-spec.md` following the composition above.
3. Run acceptance signal commands (floor + composite).
4. Capture `git diff --stat` + full diff for Step 6 G4 report.
