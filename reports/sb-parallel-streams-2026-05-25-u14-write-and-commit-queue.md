---
run_id: 20260525-1711-7a3c2b
generated_at: 2026-05-25T17:18:00+08:00
mode: generative
other_session_summary: "U14 Pinecone write-side credential swap (mint pinecone-n8n-rw → swap into WF-11 IVkTrwmXcpuGDu6J → retire legacy) PLUS commit queue (per-file commits across ~48 uncommitted artifacts)"
other_session_hot_files:
  - "CLAUDE.md (modified)"
  - "PLAN.md (modified)"
  - "reports/INDEX.md (modified)"
  - ".claude/skills/sb-assess/ (untracked)"
  - ".claude/skills/sb-autonomous-loop/ (untracked)"
  - ".claude/skills/sb-parallel-streams/ (untracked)"
  - "docs/SingleBrain_Handoff_2026_05_*.md (5 untracked variants)"
  - "docs/SingleBrain_TierMerge_Runbook_2026_05_24.md (untracked)"
  - "reports/*.md ~12 random-word-named plans (untracked)"
  - "active/verification/* fixtures + probes (untracked)"
  - "reviews/review-20260524-122732-34f992.md + reviews/proposed-fixes-20260524-122732-34f992.md (untracked)"
  - "CONTEXT.md (untracked)"
  - "_tmp_gemini_notes_extracted.txt (untracked)"
  - "n8n WF-11 IVkTrwmXcpuGDu6J credential record (via MCP, not filesystem)"
  - ".claude/settings.local.json (PINECONE_API_KEY env var)"
auto_detected_sister_worktrees:
  - "E:/The Single Brain/.worktrees/implement-business-plus-6-12 @ implement/business-plus-steps-6-12 @ 9880358 — QUIESCENT (zero uncommitted; 5 historical paths in HEAD~5..HEAD diff captured as defensive Excluded)"
auto_detected_recent_sessions:
  - "a4b19e0a-5e4c-4e29-a2ce-282e70730ce8 — mtime 17:10 — cwd=E:\\The Single Brain — confidence HIGH"
  - "34a33e6e-9a20-4aa5-a709-fb890e68422c — mtime 17:10 — cwd=E:\\The Single Brain — confidence HIGH (operator-confirmed U14 write-side focus)"
  - "70375557-4343-45dc-9c44-242ba7dbcc3b — mtime 17:09 — cwd=E:\\The Single Brain — confidence HIGH (largest active transcript at 1.76 MB)"
  - "(current session — this run — UUID not enumerated)"
sot_signals_fired:
  - "PLAN.md §1-3 + K2 rule (weight 9) — Bundle Specification authoring brief"
  - "PLAN.md 'Operational prerequisites' table (weight 9) — bundles-manifest.yaml + 3 runbook files block RFC activation"
  - "DecisionActionTracker.md #22 non-meet-verbatim-substrate-adapter-class-deferred (weight 6) — past-due"
  - "DecisionActionTracker.md #14 individual-outward-substrate-expansion (weight 6) — past-due"
  - "DecisionActionTracker.md #17 wf11-pathz-dsar-slack-audit-log-purge (weight 6) — past-due"
  - "DecisionActionTracker.md (collective: 9 rows past-due 2026-05-18 per in-flight-scanner)"
  - "SOP Deviations register (weight 4) — multiple active deviations awaiting compensating-controls audit"
  - "docs/adr/ follow-ups from 0001 + 0002 (weight 3)"
  - "Handoff EOD Next Steps #3 — first real /sb-parallel-streams v1.1 dispatch (this run satisfies it)"
streams_target: 5
streams_surfaced: 5
autonomy: L2-recommend-only
---

# Parallel-safe workstreams — 2026-05-25 (Generative mode)

**Context**: 3 concurrent Claude sessions on `e:\The Single Brain` main worktree at 17:09–17:10 mtimes. One owns the U14 Pinecone write-side credential swap + the per-file commit sequence over the ~48-file uncommitted working tree. Sister worktree `.worktrees/implement-business-plus-6-12` is quiescent. This skill recommends 5 SoT-priority-ranked isolated workstreams the current (or a new) session can pursue without colliding with the U14 + commit-queue session.

**Mode**: `generative` — fired because rank-1 stream scored SoT-weight=15 (≥6 threshold) and PLAN.md / Tracker / SOP / ADR signals all surfaced multiple matches.

---

## Stream 1 — adr-follow-ups-pre-build-substrate (rank: 1, SoT-score: 15)

- **Files (3):** `docs/adr/0003-non-meet-verbatim-substrate-adapter.md` (new), `docs/adr/0004-individual-outward-substrate-expansion.md` (new), `docs/adr/0005-pre-build-gate-deferral-rationale.md` (new)
- **Scope:** Author 3 ADRs documenting load-bearing rejection-and-deferral reasoning for the highest-stack of past-due Tracker rows. Each ADR codifies *why* a Pre-build Gate Q3 fail / past-due review is correct rather than just listing the deferral. Updates each Tracker row's `unblock_trigger` field to `"see ADR-NNNN"` per CLAUDE.md ## Vocabulary "Pre-build Gate vs other disciplines" rule.
- **Leverage rationale:** Tracker #22 `non-meet-verbatim-substrate-adapter-class-deferred` (past-due since 2026-05-18, weight 6) + Tracker #14 `individual-outward-substrate-expansion` (past-due, weight 6) + ADR follow-ups from 0001+0002 (weight 3). Compounding leverage — each ADR closes a Pre-build Gate fork that today is stored only in the Tracker `notes` field, vulnerable to drift.
- **SoT signals tied:**
  - Tracker #22 (weight 6) — directly named
  - Tracker #14 (weight 6) — directly named
  - ADR follow-ups in `docs/adr/` (weight 3) — 0001 + 0002 both have implicit follow-ups
- **Collision risk:** **LOW** — pure new-file authoring in `docs/adr/`, no spine writes, no shared substrate. Tracker rows are in spine (read-only-ok per gate C2).
- **5-criterion gate:** PASS — C1 (3 files ≤10), C2 (no hot-zone overlap; new ADR IDs verified non-existent per HR-008 spot-check), C3 (paths plausible), C4 (markdown-only authoring; no commits in stream scope — operator approves commit), C5 (no substrate contention).
- **Recommended isolation:** `read-only-main` — pure new-file authoring, no risk of conflicting with U14 commit queue (Tracker row edits would conflict — done in separate post-stream tracker patch).
- **Recommended sequencing:** **First** — highest SoT score; unblocks 2 past-due Tracker rows + closes ADR follow-up debt; smallest scope.
- **Hand-off to:** `/sb-autonomous-loop` with candidate-target=`adr-follow-ups-pre-build-substrate` (optional; could be authored directly in current session given small scope).

## Stream 2 — bundle-spec-v0-authoring (rank: 2, SoT-score: 9)

- **Files (1):** `docs/SingleBrain_Bundle_Specification.md` (new, ~150 lines per PLAN.md target)
- **Scope:** Author the Bundle Specification v0 per PLAN.md ratifying vocabulary for 2 consumer bundles (`engagement-bundle` labeled CURRENT-UNFORMALIZED, `council-calls-bundle` for Hermes), the K2 load-bearing rule (`client_slug` is explicit authz fact), substrate-vs-lens decomposition, 4 RFC stubs (BS-01 through BS-04) per template, and the RFC Authoring Template itself. Zero DDL changes.
- **Leverage rationale:** PLAN.md §1-3 + the K2 rule (weight 9) — PLAN.md is the current branch's authoritative bundle-spec authoring brief; section "What the Bundle Spec contains" explicitly defines the deliverable shape.
- **SoT signals tied:**
  - PLAN.md current bundle-spec scope (weight 9)
- **Collision risk:** **LOW** — single new file; PLAN.md itself is in hot-zone but stream only READS it.
- **5-criterion gate:** PASS — C1 (1 file), C2 (new file; PLAN.md is read-only), C3 (HR-008 verified non-existent), C4 (markdown only), C5 (no substrate contention).
- **Recommended isolation:** `read-only-main` — single new file, no risk to U14 session.
- **Recommended sequencing:** **Parallel to Stream 1** — different leverage axis (Bundle Spec authoring vs ADR follow-ups); zero file overlap; zero cognitive overlap. Worktree economy: both streams can land in main without isolated worktree given new-file-only scope.
- **Hand-off to:** `/sb-autonomous-loop` with candidate-target=`bundle-spec-v0-authoring` (recommended given ~150-line scope and 5-pass-review-rewrite risk on first draft).

## Stream 3 — bundle-operational-prerequisites (rank: 3, SoT-score: 9)

- **Files (6):** `docs/contracts/bundles-manifest.yaml` (new dir + new file), `docs/contracts/bundle-slo-metrics.yaml` (new), `docs/runbooks/bundle-publish-withdraw.md` (new dir + new file), `docs/runbooks/RFC-BS-01-rollback.md` (new), `docs/runbooks/RFC-BS-02-rollback.md` (new), `docs/runbooks/RFC-BS-04-rollback.md` (new; BS-03 conditional)
- **Scope:** Author the prerequisite artifacts that PLAN.md "Operational prerequisites" table explicitly lists as BLOCKERS to RFC activation (`bundles-manifest.yaml` prevents Hermes ↔ SB drift; SLO metrics file; rollback runbooks per RFC). These are real engineering artifacts not paperwork. Creates 2 new directories.
- **Leverage rationale:** PLAN.md "Operational prerequisites" table (weight 9) — quoted: "These files must exist before any RFC moves from candidate to active." Without these files, Stream 2's Bundle Spec authoring is academic — no RFC can activate.
- **SoT signals tied:**
  - PLAN.md operational prerequisites (weight 9)
  - Compounds with Stream 2 (Bundle Spec itself blocks on these per PLAN.md)
- **Collision risk:** **LOW** — entirely new directories + files; HR-008 verified `docs/contracts/` and `docs/runbooks/` do not exist.
- **5-criterion gate:** PASS — C1 (6 files ≤10), C2 (new dirs), C3 (verified), C4 (markdown/YAML only), C5 (no shared substrate).
- **Recommended isolation:** `isolated-worktree` — 6 files + 2 new directories is borderline; isolated-worktree is the safe default per gate spec ("Default if unclear: isolated-worktree"). Allows operator to dry-run rollback runbooks against synthetic data.
- **Recommended sequencing:** **Parallel to Stream 2 OR sequential after** — Stream 2 references Stream 3's `bundles-manifest.yaml` shape, so if BOTH run in parallel, they need to agree on YAML schema; sequencing Stream 3 first is safer. Decision: **parallel** if operator can coordinate; **after Stream 2** otherwise.
- **Hand-off to:** `/sb-autonomous-loop` with candidate-target=`bundle-operational-prerequisites`.

## Stream 4 — sop-deviation-compensating-controls-audit (rank: 4, SoT-score: 10)

- **Files (2):** `docs/sop-deviation-controls-audit-2026-05-25.md` (new), `scripts/sop-deviation-control-verify.sh` (new, optional RO audit script)
- **Scope:** Read-only audit of all active rows in `docs/SingleBrain_SOP_Deviations.md` — for each active deviation, document whether the named compensating control is still operating, whether the closeout-date trigger has fired, whether the deviation should remain active or be retired. Cite each finding by deviation # and section. Produces an audit report; recommends Tracker rows for any required follow-up. NO writes to SOP Deviations file itself (operator owns that closeout).
- **Leverage rationale:** SOP Deviations register (weight 4) + Tracker #17 `wf11-pathz-dsar-slack-audit-log-purge` (past-due, weight 6) which cites SOP Deviation §C5 for DSAR audit-log cleanup obligation. Compounds: closing #17 requires re-reading the deviation's compensating-control state.
- **SoT signals tied:**
  - SOP Deviations register (weight 4)
  - Tracker #17 past-due (weight 6)
- **Collision risk:** **LOW-MEDIUM** — reads `docs/SingleBrain_SOP_Deviations.md` (spine, READ-OK per gate C2). New audit report has no collision surface.
- **5-criterion gate:** PASS — C1 (1-2 files), C2 (read-only of spine), C3 (paths verified), C4 (markdown + optional shell script audit), C5 (no substrate contention).
- **Recommended isolation:** `read-only-main` — single new audit report; no spine writes.
- **Recommended sequencing:** **Last** — provides input data for future Tracker reviews / EOW skill; not blocking on other streams.
- **Hand-off to:** Direct authoring or `/sb-autonomous-loop` (small enough to do in-session).

## Stream 5 — adr-readme-extend-with-index (rank: 5, SoT-score: 3)

- **Files (1):** `docs/adr/README.md` (modify existing)
- **Scope:** Add an index table (status, decision summary, follow-up Tracker row links) to the ADR README. Currently lists 0001 + 0002 prose but no machine-readable index. Improves discoverability for future ADRs (will benefit Stream 1's 3 new ADRs immediately). ~20 lines added.
- **Leverage rationale:** ADR governance (weight 3); README is the only ADR file with no index, and Stream 1 would add 3 more ADRs that immediately need indexing.
- **SoT signals tied:**
  - ADR governance / follow-ups (weight 3)
- **Collision risk:** **LOW** — `docs/adr/README.md` is committed, not in hot-zone, not modified by other session. (Verified via recently-committed file scan: ADR README NOT in 21-path recent-commit list.)
- **5-criterion gate:** PASS — C1 (1 file), C2 (cold-zone), C3 (verified existing), C4 (markdown only), C5 (no contention).
- **Recommended isolation:** `read-only-main` — single-file edit.
- **Recommended sequencing:** **After Stream 1** — pairs naturally; Stream 1 creates 3 new ADRs, Stream 5 indexes all 5 (0001–0005) in one shot. If sequenced before Stream 1, index gets re-edited.
- **Hand-off to:** Direct authoring (trivial scope).

## Priorities-deferred (would-have-ranked but blocked)

- **scripts-health-and-documentation** — would-have-rank ~6, would-have-SoT-score 1 (generic, downgraded from purported Tracker-#4-tie). BLOCKED by **C2 caveat**: depends on reading `reviews/proposed-fixes-20260524-122732-34f992.md` which is hot-zone (untracked uncommitted; under U14 commit-queue ownership). If audited in current state, conclusions would drift when commit queue lands. **Unblock trigger**: U14 commit queue lands → `reviews/` is committed and stable → re-evaluate this stream.
- **WF-11 write-side / `/batch` Phase 2 worker spawn** (Handoff EOD Next Steps #5) — would-have-SoT-score 10. BLOCKED by gate C5: directly contested with the other session's U14 write-side work. Wait for U14 write-side to complete before considering.
- **register-artifacts-in-INDEX.md** (Handoff EOD Next Steps #4) — would-have-SoT-score 10. BLOCKED by gate C2: modifying `reports/INDEX.md` collides with other session's commit queue (INDEX.md is modified+uncommitted). Wait for commit queue.
- **commit-v1.1-skill-and-notes** — already explicitly assigned to the other session's commit queue. Not a candidate for this session.

## Excluded files (hot-zone ∪ in-flight ∪ sister-worktree)

(Abbreviated — see `01-recon/hot-zone-mapper.md` + `01-recon/in-flight-scanner.md` for full enumeration.)

- ~48 files in current `git status --short` (modified + untracked) — other session commit-queue scope
- 21 files committed in last 3 days (per `git log --since="3 days ago"`)
- Single Brain spine: `CLAUDE.md`, `PLAN.md`, `docs/SingleBrain_Handoff_2026_05_25_EOD_sb_parallel_streams_v1_1.md`, `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_SOP_Deviations.md`, `docs/SingleBrain_DecisionActionTracker.md`, `docs/SingleBrain_Substrate_Charter_v0.md`, `reports/INDEX.md`, MEMORY system path
- Sister-worktree historical (defensive precaution): `config/privilege_carve_out.json`, `docs/SingleBrain_BigQuery_Schema_Step17.md`, `docs/SingleBrain_DWD_Scope_Audit.md`, `docs/SingleBrain_Human_Prerequisites_Runbook.md`, `docs/SingleBrain_Session_Handoff.md`
- n8n WF-11 (`IVkTrwmXcpuGDu6J`) credential record + `.claude/settings.local.json` PINECONE_API_KEY (U14 write-side surface)

## Auto-detected concurrent sessions

- **Worktree**: `.worktrees/implement-business-plus-6-12` @ `implement/business-plus-steps-6-12` @ `9880358` — confidence: HIGH-DETECTED but QUIESCENT (zero uncommitted, zero recent commits)
- **Session UUID**: `a4b19e0a-5e4c-4e29-a2ce-282e70730ce8` — mtime 17:10 — sub-agent bursts: 0 — inferred cwd: `e:\The Single Brain` — confidence: HIGH (active concurrent session)
- **Session UUID**: `34a33e6e-9a20-4aa5-a709-fb890e68422c` — mtime 17:10 — sub-agent bursts: 0 — inferred cwd: `e:\The Single Brain` — confidence: HIGH (operator-confirmed: U14 write-side focus)
- **Session UUID**: `70375557-4343-45dc-9c44-242ba7dbcc3b` — mtime 17:09 — sub-agent bursts: 0 — inferred cwd: `e:\The Single Brain` — confidence: HIGH (1.76 MB transcript — heaviest concurrent session)
- **IDE process count**: 20+ Code.exe (single workspace-open batch 11:37-11:39) + 5 claude.exe (3 started 15:33-15:52) + 4 codex.exe (latest 17:10) — tie-breaker confirmation of multi-session concurrent state

## Recommended pipeline

Operator-decision pipeline per Generative-mode composition rule (`/sb-parallel-streams` § Generative posture):

1. Operator picks rank-1 (or pairs rank-1 + rank-2 for parallel) from this inventory
2. `/sb-autonomous-loop candidate=<slug>` per chosen stream → executes in isolated worktree (per ADR-1 + Single Brain Operations discipline)
3. Pre-fire safety: if rank-1 touches production state, `/sb-autonomous-loop` routes through `/sb-preflight-receipts` (none of the 5 streams touch production state in this inventory; all are markdown/YAML authoring)
4. Post-stream: `/sb-closeout` to sync `reports/INDEX.md` row + handoff diff

## Recon sub-agent outputs

- [01-recon/hot-zone-mapper.md](sb-parallel-streams-20260525-1711-7a3c2b/01-recon/hot-zone-mapper.md)
- [01-recon/cold-zone-inventory.md](sb-parallel-streams-20260525-1711-7a3c2b/01-recon/cold-zone-inventory.md)
- [01-recon/in-flight-scanner.md](sb-parallel-streams-20260525-1711-7a3c2b/01-recon/in-flight-scanner.md)
- [01-recon/concurrent-session-detector.md](sb-parallel-streams-20260525-1711-7a3c2b/01-recon/concurrent-session-detector.md)
