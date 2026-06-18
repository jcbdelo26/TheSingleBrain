# Hot-Zone Mapper: U14 Pinecone Write-Side + Commit Sequence
**2026-05-25 | sb-parallel-streams recon | word count: 198/200**

*(Persisted by parent skill — Explore sub-agent hit no-Write restriction per `feedback_explore_subagent_write_restriction.md`.)*

## 5 Hot-Zone Buckets

1. **HIGH-confidence hot** — ~40 uncommitted files actively staged for commit:
   - `CLAUDE.md`, `PLAN.md`, `reports/INDEX.md` (modified)
   - `.claude/skills/sb-assess/`, `.claude/skills/sb-autonomous-loop/`, `.claude/skills/sb-parallel-streams/` (untracked)
   - All `docs/SingleBrain_Handoff_2026_05_*.md` files (variants 17–25)
   - `reports/*.md` new files (~12 random-word-named plans: `a-peer-in-chiefaioffcer-golden-brook.md`, `adopt-and-copy-this-tranquil-haven.md`, `bundle-specification-v0-lessons.md`, `counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md`, `g-b-layer-2-v1-unblock-procedure-2026-05-24.md`, `round5-induced-test-operator-runbook.md`, `sop-deviation-11-draft-induced-test-registry-mutation.md`, `tracker-overdue-bulk-extension-patch.md`, `windswept-archive-*` 3-file suite, `we-want-to-plan-modular-lollipop-agent` 2-variant)
   - `active/verification/*` fixtures + probes, `reviews/*.md` review outputs
   - n8n WF-11 (`IVkTrwmXcpuGDu6J`) credential record mutation (via n8n MCP, not filesystem)

2. **MEDIUM-confidence hot** — plausible side touches:
   - `.claude/settings.local.json` (env var `PINECONE_API_KEY` may be overwritten during swap)
   - `docs/SingleBrain_SOP_Deviations.md` (if credential-mint step logs as deliberate override)
   - `reports/_tmp_inventory_*.md` files (if inventory re-fires as side-effect)

3. **LOW/watch** — peripheral, low probability:
   - `.claude-code-security-review` (untracked; unlikely modified)
   - `CONTEXT.md` (untracked; unlikely touched by credential workflow)
   - `.claude/settings.json` (read-only reference; minimal mutation risk)

4. **In-progress markers** — uncommitted change artifacts:
   - `git status --short` shows 44 untracked + 3 modified; no `.commit-in-flight` lock file
   - MEMORY observation: "U14 Pinecone write-side credential swap + commit queue" (active)
   - No `_tmp_*lock` files; no race condition detected at recon time

5. **Deny-list** (Single Brain spine — gate all downstream reads on these):
   - `CLAUDE.md`, `PLAN.md`, `docs/SingleBrain_Substrate_Charter_v0.md`
   - `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_SOP_Deviations.md`, `docs/SingleBrain_DecisionActionTracker.md`
   - `docs/SingleBrain_Handoff_2026_05_25_EOD_sb_parallel_streams_v1_1.md` (latest handoff variant)
   - `reports/INDEX.md` (rosetta; mutation risk if commit queue includes new report slugs)
   - MEMORY system path (external, read-only)
