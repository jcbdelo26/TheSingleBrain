# Cross-Session Handoff — Single Brain / Path D Stage 1a

**Captured at**: 2026-04-30 18:30 UTC (after Path D Stage 1a apply, during 24h soak)
**For**: a fresh Claude Code session being onboarded to continue this work
**Author of this handoff**: previous Claude Opus 4.7 session
**How to use**: paste this whole file into the new session's first message, OR start the new session in the same repo and ask it to read this file. It's self-contained — no prior conversation context required.

---

## Your Role

You are continuing work on **The Single Brain** — a CAIO (Chief AI Officer) operations project that uses n8n workflows + BigQuery + Pinecone + Google Workspace + GoHighLevel CRM to ingest, audit, and serve client meeting data through a permission-aware agent ecosystem. You are not the original architect — you're picking up an active engineering branch.

**The repo doubles as a Claude Code best-practices reference + a live production n8n project**. Be careful: changes you make to `n8n-direct` MCP touch a real production instance at `https://chiefaiofficer.app.n8n.cloud`. The CLAUDE.md commit rule is one-file-per-commit.

---

## Repository

- **Path**: `e:\The Single Brain` (Windows; the user runs Bash in the Claude Code shell, so use Unix-style paths in commands and forward slashes in absolute paths from the shell)
- **Branch**: `feature/wf-11-meet-recording-sync` (98+ commits ahead of `main`)
- **Working tree state** (as of 2026-04-30 18:30 UTC, post-apply):
  - Modified: `reports/write-a-skill-that-reflective-puddle.md` (Round 5 session log; pre-existing modification)
  - Modified: `reports/provide-clarity-and-explain-gleaming-bachman.md` (just-applied plan, status: APPLIED)
  - Modified: `docs/SingleBrain_Handoff_2026_05_01.md` (Path D Stage 1a addendum appended)
  - Modified: `docs/SingleBrain_Implementation_Plan.md` (Week 4 health monitor section deprecated/replaced)
  - Modified: `CLAUDE.md` (Verification discipline + Path D ground truth addenda)
  - New: `reports/path-d-stage-1a-pre-apply-snapshot.json` (rollback artifact)
  - Untracked: `.claude-code-security-review` (an embedded repo, gitignored — leave alone)
- **Per-file commit policy**: when committing, do ONE file per commit (CLAUDE.md rule). Never bundle.

---

## What Just Happened (Path D Stage 1a Apply, 2026-04-30 18:19–18:25 UTC)

**Founder context**: Chris Daigle (the project owner) saw 2 days of `🔴 WF-01: GHL: critical` daily false-positive Slack alerts in `#single-brain-ops-alerts` and asked the team lead "anything we need to work on?" The previous session investigated, planned a fix across 4 verification rounds (R1 self / R2 Codex co-validate / R3 concrete-payload subagent / R3-light re-check), and applied it in 6 minutes of production touch.

**Net production change** (in 1 deploy wave):
1. **Created Error Receiver workflow** `2cAM8nV2jR2krrMN` (3 nodes: Error Trigger → Build Slack Alert → Post to Slack). Active. Fires on `errorWorkflow` link from any source.
2. **Set `settings.errorWorkflow` on WF-01** (`EZ9e4ZuLncqTLTu5`) to point at Error Receiver. All 6 original settings keys preserved (no clobber).
3. **Deactivated WF-08** (`WduPGVEaqJrPr9ee` — Health Monitor). This is the change Chris will feel: stops the daily 11:00 UTC false-positive Slack post + DM-to-Chris.
4. **Synthetic-test fire** validated end-to-end: Slack ts `1777573453.402779` posted to channel `C0ARQNZ2U5V` (`#single-brain-ops-alerts`).
5. **TEST workflow parked**: `3tgCrtwodE7Bbsrt` renamed `[DELETE-CANDIDATE 2026-05-01] [STAGE-1A-INDUCED-TEST] Path D Validation`, inactive. Awaits manual UI delete next session (`n8n_delete_workflow` is NOT in the MCP toolset — confirmed empirically).

**One mid-apply correction worth knowing about**:
- R3-light's `validate_node` returned PASS for an n8n Code-node jsCode that returned `[{json:{...}}]` (array-wrapped) in `mode: runOnceForEachItem`.
- At synthetic-test runtime, n8n's Code-node engine rejected: "A 'json' property isn't an object [item 0]".
- The runtime contract is mode-dependent: `runOnceForEachItem` requires a single object `{json:{...}}`, NOT an array. `runOnceForAllItems` requires the array.
- `validate_node` doesn't encode the mode-dependent runtime contract — false-positive PASS is possible.
- Fixed mid-apply via `n8n_update_partial_workflow` `updateNode` op. ~60 seconds.
- **Memory + CLAUDE.md updated**: validate_node is necessary-but-not-sufficient. The synthetic-test fire (Step 6/7 of canonical apply procedure) is the actual runtime gate. Treat similar mode-dependent surfaces (Code, Function, AI nodes) with the same suspicion.

---

## 24h Soak (Currently In Progress)

You are inheriting a 24h passive observation window. **Do not touch any of the modified workflows during the soak unless something fires unexpectedly.**

**First milestone (next morning UTC)**: 2026-05-01 ~11:10 UTC — when WF-08's daily fire window passes silently. To check:
```
mcp__n8n-direct__n8n_executions list workflowId=WduPGVEaqJrPr9ee limit=5
```
Expected: most recent exec is still 24017 (2026-04-30T11:00:33Z) — i.e., no new fire. If a new exec appears post-deactivation, something is wrong.

**Second milestone**: 2026-05-01 ~18:25 UTC — 24h post-apply. To verify:
```
mcp__n8n-direct__n8n_executions list workflowId=2cAM8nV2jR2krrMN limit=20
```
Expected: only the synthetic-test exec 24252 (2026-04-30T18:24:13Z) in the window. Any false-positive Error Receiver fires would indicate a problem with WF-01's settings or the synthetic test bleeding through somehow.

**If soak passes cleanly**: post the founder-facing summary (one line in `#single-brain-ops-alerts` per the plan's Founder Communication section), then move to Stage 1b prep.

**If soak fails**: do NOT improvise rollback. Read [reports/path-d-stage-1a-pre-apply-snapshot.json](path-d-stage-1a-pre-apply-snapshot.json) — it has the canonical rollback ops with full settings objects. Total rollback time ~5 min.

---

## Critical Files to Read First (in priority order)

1. **[CLAUDE.md](../CLAUDE.md)** — project conventions, n8n MCP gotchas (BQ streaming, DWD scopes, n8n op patterns), verification discipline. This is the rulebook.
2. **[docs/SingleBrain_Handoff_2026_05_01.md](../docs/SingleBrain_Handoff_2026_05_01.md)** — current state of truth (covers BOTH Round 5 cutover closeout AND Path D Stage 1a apply addendum at the bottom). Always the latest dated handoff is canonical.
3. **[reports/provide-clarity-and-explain-gleaming-bachman.md](provide-clarity-and-explain-gleaming-bachman.md)** — the just-applied Path D Stage 1a plan, v1→v5 evolution + apply outcome
4. **[reports/path-d-stage-1a-pre-apply-snapshot.json](path-d-stage-1a-pre-apply-snapshot.json)** — rollback artifact for Stage 1a
5. **[reports/gate-1-prep-verification.md](gate-1-prep-verification.md)** — authoritative pre-flight Q1-Q4 catalog of n8n errorWorkflow / continueOnFail / onError patterns across the workflow fleet. Will be referenced by Stage 1b + Stage 2 + Freshness Dashboard plans.
6. **[docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md)** — formal log of every deliberate SOP override with compensating controls; Deviation #5 is the Round 5 canonicalization pivot (still active)

---

## Active Production Workflows (n8n IDs, post-Stage-1a)

| Workflow | n8n ID | Status | Notes |
|---|---|---|---|
| **Error Receiver (Path D Stage 1a)** | `2cAM8nV2jR2krrMN` | ✅ NEW, active | 3 nodes; do not modify during soak |
| WF-01: GHL Ingestion | `EZ9e4ZuLncqTLTu5` | ✅ active | settings.errorWorkflow → Error Receiver; do not modify settings during soak |
| WF-08: Health Monitor | `WduPGVEaqJrPr9ee` | ⚪ INACTIVE (just-deactivated) | Archive ~May 5–6 gated on Stage 2 + Dashboard |
| WF-11: Meet Recording Sync | `IVkTrwmXcpuGDu6J` | ✅ active | Round 5 routing in Node 13; STILL pending `matched_direct` enum empirical validation |
| WF-BQ-Audit-Insert | `bRGv8KZdBkSccllp` | ✅ active | Round 5 added `domain_alias` to VALID_TABLES |
| WF-12 Calendar Sync | (existing) | ✅ active | Not session-touched |
| WF-13 Query | (existing) | ✅ active | Not session-touched |
| `[DELETE-CANDIDATE 2026-05-01]` test | `3tgCrtwodE7Bbsrt` | ⚪ INACTIVE | Manual UI delete next session — `n8n_delete_workflow` is NOT in MCP toolset |
| Round5-Schema-Migration | `wIeKDTDJxb6QiAmk` | ⚪ INACTIVE | Held for emergency rollback re-fire |
| Registry-Bootstrap (Round 5) | `uGrfgBsBz7HYuDMG` | ⚪ INACTIVE | Held for future bootstrap re-fires |
| Round5-BQLookup-Probe | `HCzIDsDc6gW9Q2AK` | ⚪ INACTIVE | Held as re-runnable validation harness |
| P2-DDL-Apply | `9HBb8qpLat1hdVnL` | ⚪ INACTIVE | Held for future schema work |

---

## Production Touch Cautions

**Do NOT do during soak**:
- Touch WF-01 settings, Error Receiver, or WF-08
- Force WF-08 reactivation (would re-enable the daily false-positive)
- Delete the `[DELETE-CANDIDATE 2026-05-01]` test workflow via any API call (it's MCP-undeletable; manual UI only)
- Run `/sb-closeout` until soak completes (handoff is already current)

**Always do for any new production n8n change**:
- Run all 3 verification rounds (R1 self / R2 Codex `/co-validate` / R3 concrete-payload subagent). 4 rounds for PII/compliance surfaces (add R7 = `privacy-compliance-checker` agent).
- Use `mcp__n8n-direct__validate_node` + `mcp__n8n-direct__tools_documentation` in R3 to verify op-type strings, credential names, and node parameter shapes against the live MCP schema.
- **Do a synthetic-test fire as the runtime gate** — `validate_node` has a runtime-vs-static gap on mode-dependent surfaces (Code, Function, AI nodes). The 2026-04-30 lesson: validate_node accepted an array-wrapped Code-node return that runtime rejected. Synthetic test caught it.
- Capture a pre-apply snapshot JSON to `reports/<workstream>-pre-apply-snapshot.json` before any production write. Single-op rollback ops should be written into that file at snapshot time.

**Always log every deliberate SOP override** in [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) with who/when/why/compensating-controls.

---

## What's Next After Soak

Priority order (per the May 1 handoff and Stage 1a plan):

1. **Soak verification** (the only thing actively in flight) — see "24h Soak" section above
2. **Manual UI delete** of `[DELETE-CANDIDATE 2026-05-01] [STAGE-1A-INDUCED-TEST] Path D Validation` (`3tgCrtwodE7Bbsrt`) — once-off cleanup
3. **WF-11 Round 5 enum validation** — passive observation continues. Look for execs with `routingReason: matched_direct` or `matched_via_alias` in Node 13 output. Acceptance criterion: at least one of these enums empirically observed in production. Currently 1/7 enums validated (`path_z_metadata_only` exec 23591). The other 6 require a teams@-organized recorded meeting fixture.
4. **Stage 1b** — add `errorWorkflow` to WF-11 (gated on #3 above landing ≥1 `matched_direct`)
5. **Stage 2** — extend `errorWorkflow` to WF-04, WF-05, WF-07, WF-12 (May 3–4 target)
6. **Freshness Dashboard build** — May 4–5 target. Closes the staleness + silent-drop gaps Stage 1a explicitly defers (continueOnFail-suppressed Pinecone failures in WF-04/WF-05/WF-11; missed Schedule Trigger fires).
7. **WF-08 archive + delete** — May 5–6 gated on Dashboard ship
8. **Drift gate hook** — extend the existing PreLaunch_DriftGate pattern to read `settings.errorWorkflow` for WF-01 + Stage 1b/Stage 2 workflows. Cheap follow-up.

Out-of-scope (separate workstreams to pick up later): Boundary follow-on #1 (emergent-pattern review SOP) and #2 (runtime drift gate extension); LIA co-sign distribution; Phase 2 calendarEventId propagation.

---

## Operational Patterns You'll Reuse

- **`/sb-closeout` skill**: when a plan or branch finishes, this skill syncs handoff + EOW + Implementation Plan + SOP Deviations + MEMORY index in one wave with a per-file commit sequence (never auto-commits). Use after Stage 1b ships, NOT during the current soak.
- **`/co-validate` skill**: dispatches Codex (via MCP path, not local CLI) for a staff-engineer review of a plan file. Pass the path: `/co-validate reports/<plan-file>.md`. Treat Codex output as junior peer review, not authoritative.
- **`session-handoff` skill**: writes the standard `docs/SingleBrain_Handoff_YYYY_MM_DD.md` artifact. The current May 1 handoff already exists and was appended-to for Path D Stage 1a; do not overwrite.
- **n8n MCP gotchas (from CLAUDE.md)**: BigQuery streaming insert ignores `DEFAULT CURRENT_TIMESTAMP()` (every NOT NULL field must be in the row payload); n8n HTTP Request v4.4 JSON body needs `specifyBody: "json"` + `jsonBody: "={...}"` not the shorthand; Drive API `transferOwnership` is valid only on `files.update` + `permissions.create`; DWD scopes are narrower than intuition (canonical 11-scope list in CLAUDE.md).
- **Verification rounds discipline**: R1/R2/R3 minimum for production n8n; +R7 for PII. Documented in CLAUDE.md.
- **Diagnostic order**: when a Slack alert suggests a node failure, inspect THAT node's last execution via `n8n_executions` FIRST before inferring causation from aggregate health metrics. Live per-node response body is authoritative.

---

## Memory System (Cross-Session Knowledge)

The previous session writes to a persistent memory at `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\`. The index is `MEMORY.md` and contains entries like:
- [Phase 1 Cutover Round 5 Live](../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/project_phase1_round5_cutover_live.md) — Round 5 design + apply
- [validate_node + tools_documentation as R3 gate](../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_validate_node_pre_apply.md) — **just-updated with the runtime-vs-static gap correction; READ THIS before any future production n8n apply**
- [Verification Loops Pay Off](../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_verification_loops.md)
- [Dual-probe pattern for structural-blocker decisions](../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_dual_probe_structural_blocker.md)
- [CAIO DWD granted-scope list](../../../C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/reference_dwd_scope_list.md)
- ... and ~7 more project/feedback/reference entries

The auto-memory system is active in the previous Claude Code instance. If you're a fresh session, your memory loader should pick up MEMORY.md at session start; if it doesn't, manually read the index first.

---

## If You're Asked to Apply Something Right Now

**Default answer**: do not apply during the 24h soak unless the user explicitly authorizes a separate workstream. Soak is observational; concurrent production touches contaminate the validation surface.

**If asked for a separate workstream** (e.g., Stage 1b prep, Stage 2 spec drafting, Freshness Dashboard outline): proceed in plan mode. Run R1 self → R2 `/co-validate` → R3 concrete-payload subagent before any apply. Do not skip rounds — the just-completed Stage 1a caught 4 BLOCKERs at R3 alone that R1+R2 missed.

**If asked to commit the 5 modified files** from this session: do per-file commits per CLAUDE.md rule. Suggested order:
1. `reports/path-d-stage-1a-pre-apply-snapshot.json` (rollback artifact, lowest dependency)
2. `reports/provide-clarity-and-explain-gleaming-bachman.md` (the plan with applied status)
3. `docs/SingleBrain_Implementation_Plan.md` (Week 4 health monitor deprecation)
4. `CLAUDE.md` (verification discipline + ground-truth addenda)
5. `docs/SingleBrain_Handoff_2026_05_01.md` (handoff addendum — top of the dependency chain)

The previous session did not auto-commit. The user reviews per-file commits.

---

## Tone & Style Notes (calibrated to this user)

- The user values **terse, direct communication** with **specific evidence**. Vague status answers are not helpful.
- The user uses the **Explanatory output style** — surface 2-3 educational insights about implementation choices via the `✶ Insight ─────────` block format. Don't skip these but keep them substantive (not generic programming concepts).
- The user expects **proactive verification gating**: don't skip R3 to save time, don't trust validate_node alone for runtime contracts, don't apply in 10:55-11:10 UTC race windows.
- The user appreciates **/schedule offers** for natural follow-ups (e.g., "schedule a background agent to verify soak passed in 24h"), but only when there's a clear cadence and 85%+ odds of yes. Skip the offer for routine work.
- The user is in **PKT (UTC+5)** — local clock often rolls past midnight before UTC does. Date stamps in plan files often anchor to local "tomorrow" while production timestamps anchor to UTC; reconcile carefully.
- **Auto mode may be active** in the new session — if so, execute reasonable low-risk work without asking. Production n8n changes are NEVER low-risk; always confirm before applying.

---

## Immediate Quick-Start Commands

If the new session needs to verify state:

```bash
# Branch + working tree
git status --short --untracked-files=all
git log --oneline -10

# n8n production state (read-only)
mcp__n8n-direct__n8n_health_check
mcp__n8n-direct__n8n_get_workflow id=EZ9e4ZuLncqTLTu5 mode=minimal  # WF-01: should be active
mcp__n8n-direct__n8n_get_workflow id=2cAM8nV2jR2krrMN mode=minimal  # Error Receiver: should be active
mcp__n8n-direct__n8n_get_workflow id=WduPGVEaqJrPr9ee mode=minimal  # WF-08: should be INACTIVE
mcp__n8n-direct__n8n_executions list workflowId=2cAM8nV2jR2krrMN limit=5  # Should show only the synthetic test 24252
mcp__n8n-direct__n8n_executions list workflowId=WduPGVEaqJrPr9ee limit=5  # Most recent should be 24017 (no new fires)
```

If everything matches expected state, the soak is healthy and you can pick up any of the priority items above.

---

## End of Handoff

If something doesn't match what's described here, do NOT improvise — ask the user. State drift between this snapshot and live n8n is a signal that something happened in between sessions that needs reconciliation, not papering over.
