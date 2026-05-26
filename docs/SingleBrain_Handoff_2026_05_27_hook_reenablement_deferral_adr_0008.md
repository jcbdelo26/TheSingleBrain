# SingleBrain Handoff 2026-05-27 — Hook Re-enablement Deferral (ADR-0008)

**Session window:** 2026-05-26 23:00 → 2026-05-27 00:45 GMT+8 (HITL DEV workspace; The Single Brain operated on as external substrate via cross-workspace edits)
**Branch on E:\The Single Brain\:** `feature/wf-11-meet-recording-sync`
**Operator:** josh
**Outcome:** Hook re-enablement DEFERRED per Pre-build Gate FAIL. Substrate landed: Tracker row #27 + ADR-0008 + CLAUDE.md § Hooks System refresh. No `.claude/settings.json` install.

---

## TL;DR for next session opening The Single Brain workspace

1. The Single Brain runs **hookless by design** — see [ADR-0008](adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md). Do not install `.claude/settings.json` or `.claude/hooks/` until an `unblock_gate` trigger fires.
2. **3 files changed this session, uncommitted:** `CLAUDE.md` (M), `docs/SingleBrain_DecisionActionTracker.md` (M — row #27 added), `docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md` (??, new file).
3. **70+ pending D-entries from 2026-05-26 hook nuke** are still staged in `.claude/hooks/` + `.claude/settings.json`. Decide whether to bundle with this commit or separate.
4. **Implementation-ready 1-hook MVP spec** lives at [`reports/plan-how-we-can-flickering-scone.md`](../reports/plan-how-we-can-flickering-scone.md) §7 — ready to execute when (and only when) a real `audit.jsonl` consumer ships. (Relocated 2026-05-27 post-handoff from user-level `C:\Users\ADMIN\.claude\plans\` to repo substrate for co-location with ADR-0008 + Tracker row #27.)
5. **One pending recommendation:** save 2 memory entries for the patterns this session surfaced (see §6 below).

---

## What changed (precise file deltas)

### File 1 — `docs/SingleBrain_DecisionActionTracker.md` (modified)

Row #27 inserted between row #26 closer and the `---` separator preceding `## Footer — enforcement cross-link`. ID: `hook-reenablement-deferred-pre-build-gate-fail`. Status `pending`, owner `josh`, next_review_date `2026-08-27` (3-month, matches Single Brain apply-plan slice cadence). Full schema honored — `id / title / originating_plan / deferral_reason / unblock_gate / owner / pre_build_gate_eval / ADR_promoted / status / next_review_date / last_review_at / escalation_rule / observable_unblock_signals / sentra_anchor / cross_references`.

Unblock gate has 3 triggers (A/B/C):
- **A** — downstream consumer ships (e.g., `/sb-closeout` enrichment, analyst skill, regression workflow needing edit-history)
- **B** — SOP-deviation/data-quality/substrate-corruption incident where edit-level audit log would have helped diagnose; post-mortem becomes the load-bearing reason
- **C** — 2nd asker via `/sb-closeout` Phase 3 slug-based grep

### File 2 — `docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md` (new file, 138 lines)

Authored per ADR-0005 Pre-build Gate Deferral-Rationale Pattern. All 5 slots filled, zero `[FLAG:` stubs (full reasoning available at authoring time).

5-Fork reasoning skeleton:
- **Fork 1** Install-now vs defer-with-Tracker-row vs do-nothing → CHOSE defer-with-Tracker-row
- **Fork 2** Tracker-only vs Tracker+ADR → CHOSE Tracker+ADR
- **Fork 3** Preserve 1-hook design vs discard → CHOSE preserve as plan-file §7
- **Fork 4** Next-review timing → CHOSE 3-month (2026-08-27) + event-driven
- **Fork 5** Hook substrate posture during deferral → CHOSE explicit hookless-by-design

ADR-0008 joins the ADR-0005 pattern cluster: `grep -rl "Pre-build Gate Deferral-Rationale Pattern" docs/adr/` returns 5 files (0003, 0004, 0005, 0006, 0008).

### File 3 — `CLAUDE.md` (modified, 2 sections rewritten)

**§ Hooks System** (was: cross-platform sound notification system at lines 26–35 describing the deleted soundboard as if it still existed) → now: hookless-by-design status pointer to ADR-0008 + reference to §7 implementation spec.

**§ Disable Hooks** (was: instructions referencing the deleted `hooks-config.json` mechanism) → now: explanation that no project-level hooks are installed + retained instructions for disabling user-level hooks via `.claude/settings.local.json`.

---

## Why the deferral (one-paragraph summary)

Joshua asked "plan how we can re-enable hooks in Single Brain Workspace." Three drafts followed (7-hook trinity → 2-hook MVP → 1-hook MVP). All three skipped Pre-build Gate. `/grill-with-docs` 2026-05-27 caught the gap by reading `CONTEXT.md` + ADR-0001 + ADR-0005. Pre-build Gate applied to `posttooluse-audit.sh`: Q1 NO (no existing decision consumes `audit.jsonl`), Q3 NO (Joshua has worked hookless since 2026-05-26 nuke without blockage), Q2 WEAK-YES hypothetical only. Two NOs (one on Q3 — actively-blocking) plus a hypothetical Q2 → DEFER per ADR-0001 Fork 3 D2; load-bearing reasoning across three plan drafts → ADR promotion per ADR-0001 Fork 5 A2. The 1-hook MVP design is preserved as §7 of the plan file because the design quality is fine — only the timing failed the gate.

---

## Provenance chain (so the reasoning is auditable cold)

1. **2026-05-26** — broken 27-event Python soundboard template (Shayan's `claude-code-best-practice` repo, accidentally imported via early fork-to-wrong-remote) deleted. `.claude/settings.json` + `.claude/hooks/` removed. Workspace transitions to hookless on user-level `~/.claude/settings.json` fallback. Origin remote disabled push to `shanraisshan/claude-code-best-practice`, replaced with `https://github.com/jcbdelo26/TheSingleBrain.git` (new empty repo). Git identity set local to `jcbdelo26 / josh@humanintheloop.ph`.
2. **2026-05-27 ~22:30** — operator asks for hook re-enablement plan. Three exploratory agents fan out (workflow archaeology + Windows runtime survey + Claude Code hook contract audit).
3. **Draft 1 — 7 hooks + decisions/log.md + filter-repo author rewrite.** Rejected by independent review (5 issues: parallel governance register, `/sb-closeout` duplication, zero observability, filter-repo coupling, MVP-first violation).
4. **Draft 2 — 2-hook MVP (audit + precompact).** First Codex `/co-validate` call hit usage cap. After operator login to new Codex account, second `/co-validate` returned 7 findings + 1 recommendation. Independent review + Codex independently converged: drop PreCompact (its value isn't proven; no `_context.md` read-back path documented in Claude Code spec).
5. **Draft 3 — 1-hook MVP (audit only).** Incorporates 7 Codex findings + 2 independent findings (strict logging contract, expanded redaction, surgical rollback, day-one rotation, Claude-triggered smoke test, `.gitignore` leak prevention, TASKS.md-doesn't-exist fix).
6. **`/grill-with-docs` 2026-05-27 ~00:15** — reads `CONTEXT.md` + ADR-0001 + ADR-0005 + ADR-0001 5-Fork pattern. Asks Joshua: "Does `posttooluse-audit.sh` pass Pre-build Gate?" Joshua confirms FAIL.
7. **Plan rewritten as deferral plan + ADR draft.** 1-hook MVP design preserved as §7.
8. **Plan approved 2026-05-27 ~00:30. Execution complete by ~00:35.**

---

## What's still pending (the actively-recommended cleanup queue)

These are the items that survived this session as open work. Each item is shaped as a Tracker-row-style action so the next session can decide which to schedule.

### Pending #1 — Commit the 3 file changes (CHOOSE bundle vs separate)

**Diff is clean.** Two paths to choose between:

- **Path A — Single commit with all changes.** Includes the 70+ 2026-05-26 nuke deletions (`.claude/settings.json` + `.claude/hooks/` D-entries) plus today's 3 substrate files. Commit message captures both events. Cleaner git history.
- **Path B — Two commits.** First commit closes the 2026-05-26 nuke (just the D-entries); second commit lands the deferral substrate (Tracker + ADR-0008 + CLAUDE.md). Better archaeological clarity if a future operator does `git log --follow CLAUDE.md`.

**Recommendation:** Path B. The 2026-05-26 deletion was a tactical Windows-incompatibility fix; the 2026-05-27 ADR is a discipline-level decision. They have different reasons-for-existing; separate commits preserve that distinction.

**Suggested commit messages (Path B):**
- Commit 1: `chore(hooks): close 2026-05-26 deletion — remove Shayan soundboard template (70+ files)`
- Commit 2: `adr(0008): defer hook re-enablement per Pre-build Gate fail — Tracker #27 + CLAUDE.md hooks-section refresh`

### Pending #2 — Schedule cleanup of leftover `.claude/hooks/scripts/__pycache__/`

Two `.pyc` files survived the 2026-05-26 nuke as untracked Python bytecode. **Harmless** — never loaded, dead weight only. The auto-mode classifier blocked recursive deletion twice during the cleanup session. Three options:

- **Option A — Manual delete via File Explorer.** Easiest; no permission gate.
- **Option B — Add to `.gitignore` and forget.** Stays on disk but never tracked. Cost: a 1-line `.gitignore` append.
- **Option C — `cd "E:\The Single Brain"` then `git clean -dxn .claude/hooks/` for preview, then `git clean -dxf .claude/hooks/` to delete.** `git clean` is the canonical untracked-file remover.

**Recommendation:** Option A — open File Explorer, navigate to `E:\The Single Brain\.claude\hooks\scripts\__pycache__\`, delete the folder. 10-second task. Or Option C if you prefer the terminal.

### Pending #3 — Memory entries to save (2 patterns surfaced this session)

These are entries for `C:\Users\ADMIN\.claude\projects\e--HITL-HITL-DEV\memory\` (HITL DEV's auto-memory; reusable across both workspaces).

- **Memory A — `feedback_pre_build_gate_applies_to_tooling.md`:** Pre-build Gate (ADR-0001) applies to tooling/infrastructure decisions, not just substrate primitives. Three plan drafts skipped it before `/grill-with-docs` caught the gap. Lesson: every artifact decision routes through the Gate, including `.claude/` config changes, hook installs, skill scaffolding. The Gate is normative, not descriptive.
- **Memory B — `feedback_grill_with_docs_redirects_plans.md`:** When `/grill-with-docs` surfaces a discipline violation mid-plan, the right move is rewrite-as-deferral-plan, not fix-the-current-plan-piecemeal. The 1-hook MVP design was correctly preserved as §7 substrate when the plan flipped to a deferral; piecemeal-fixing a plan that fails a gate would have produced a "passes-the-gate-but-via-loophole" install, which is the same antipattern as installing without the gate.

**Recommendation:** Save both. They generalize beyond this session.

### Pending #4 — Single Brain workspace operational state

Next time you open `E:\The Single Brain\` in Claude Code:

- **Expected:** Workspace opens with no popups (proof the 2026-05-26 nuke + `.gitignore` of soundboard substrate held). Claude responds to prompts normally. No `.claude/settings.json` exists; Claude Code falls back to `~/.claude/settings.json`.
- **If popups reappear:** something has been re-installed since this handoff. Most likely cause is `.claude/settings.local.json` being edited or `git pull` from somewhere reintroducing hook config. Check `git status .claude/` first.
- **If Claude doesn't respond:** verify `Test-Path .claude/settings.json` returns `False`. If `True`, something re-created it — diagnose before continuing.

### Pending #5 — `feature/wf-11-meet-recording-sync` branch unrelated work

This session did NOT touch WF-11 work. The branch has 605 commits ahead of `origin/main` (all your work per the 2026-05-26 memory correction; "Shayan" git authorship is an early fork-misconfiguration artifact, not Shayan's actual work). WF-11 status frozen as of the prior 2026-05-26 PM handoff (`SingleBrain_Handoff_2026_05_26_PM_wave_a_tier1_closure_plus_3_apply_plans.md`) — refer there for WF-11 next steps.

The **`git filter-repo` author rewrite** (605 commits → `jcbdelo26 <josh@humanintheloop.ph>`) is still pending as a separate independent operation. It must happen BEFORE first push to `github.com/jcbdelo26/TheSingleBrain.git` if you want correct authorship in the published history. Plan for that rewrite was prepared in an earlier draft of `reports/plan-how-we-can-flickering-scone.md` (now superseded — see git history of the plan file) but was correctly split out as not-in-scope of this session.

---

## Critical files to read on cold-start of next session

In order:

1. **This handoff** (the file you're reading now) — full session context
2. **`docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md`** — the canonical reasoning
3. **`docs/SingleBrain_DecisionActionTracker.md`** row #27 — the active registration
4. **`CLAUDE.md` §§ Hooks System + Disable Hooks** — the operational discoverability pointers (lines 26–29 and ~50–51 after the rewrite)
5. **[`reports/plan-how-we-can-flickering-scone.md`](../reports/plan-how-we-can-flickering-scone.md) §7** — the preserved 1-hook MVP implementation spec (do NOT execute today; this is deferred substrate)
6. **`docs/adr/0001-pre-build-gate-design.md`** — Pre-build Gate definition (the discipline that produced this deferral)
7. **`docs/adr/0005-pre-build-gate-deferral-rationale-pattern.md`** — ADR-0008's structural template

---

## How to wake the unblock_gate

The deferral unblocks ONLY when one of these state changes is observable:

- **Trigger A** — `git log --follow .claude/audit.jsonl` would show a commit (none today; gate stays closed). Or a SKILL.md update referencing `audit.jsonl` lands.
- **Trigger B** — a new entry in `docs/SingleBrain_SOP_Deviations.md` includes an explicit "audit-log absence contributed to this incident" line in its post-mortem.
- **Trigger C** — `/sb-closeout` Phase 3 slug-grep run produces `hook|audit|.claude/settings` cluster matches indicating a 2nd asker (separate from Joshua's 2026-05-27 request).
- **Calendar backstop** — 2026-08-27 if no above trigger fires. `/sb-eow` enforcement will surface row #27 on that date.

When any trigger fires:
1. Update Tracker row #27 status → `unblock-triggered`. Append `last_review_at` timestamp.
2. Open [`reports/plan-how-we-can-flickering-scone.md`](../reports/plan-how-we-can-flickering-scone.md) §7.
3. Execute Phase 7a → 7g in order. Hard popup gate at 7f Step 3 is non-negotiable.
4. After verification passes, append the 7g `Remove-Item` block as rollback documentation (do NOT execute).
5. Update Tracker row #27 status → `completed` with new `last_review_at`.
6. Author ADR-0009 superseding ADR-0008 if the reasoning evolved meaningfully (optional — only if the reasoning is load-bearing for future operators).

---

## Schedule notes (Claude Code / VS Code extension)

This session left **no scheduled wakeups, cron jobs, or background tasks** on either The Single Brain or HITL DEV workspaces. The two `ScheduleWakeup` calls fired during the session were fallback heartbeats that auto-completed via `task-notification` events; both were dismissed as obsolete (their world model was two iterations behind the actual plan state).

If a future session wants to schedule something hook-adjacent, use:
- **`/loop`** for prompts that should run on an interval inside the open Claude Code session
- **`/schedule`** for cron-shaped remote agents that fire regardless of laptop state
- **`ScheduleWakeup`** for self-paced single-fire wakeups inside one session

None of these are currently needed; the unblock_gate triggers are observed-state-based, not time-based.

---

## Memory cross-references already saved (HITL DEV auto-memory)

The HITL DEV workspace's auto-memory index (`C:\Users\ADMIN\.claude\projects\e--HITL-HITL-DEV\memory\MEMORY.md`) contains the relevant memory pointer:

- `[The Single Brain is Joshua's chiefaiofficer work](single-brain-is-joshuas-work.md)` — confirms the 605-commit "Shayan" authorship is fork-misconfiguration, not actual Shayan work; canonical remote is `github.com/jcbdelo26/TheSingleBrain.git`.

The 2 pending memory entries listed in §3 Pending #3 above are NOT yet saved as of this handoff. Next session should save them if Joshua approves.

---

## One-line resume command for next session

> "Read `docs/SingleBrain_Handoff_2026_05_27_hook_reenablement_deferral_adr_0008.md`, decide commit strategy (recommend Path B), then resume normal Single Brain work."

That single instruction reconstructs full session context for cold-start.

---

**Handoff complete. Substrate landed. No execution remaining on this thread.**
