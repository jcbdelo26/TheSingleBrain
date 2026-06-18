# Plan — Defer Hook Re-enablement on `E:\The Single Brain\` (Pre-build Gate FAIL, ADR-required)

## Context

Joshua asked: "Plan how we can re-enable Hooks in Single Brain Workspace." Three drafts followed: 7-hook governance trinity (rejected by my independent review), 2-hook MVP (rejected by both my review and Codex), 1-hook MVP (passed Codex review). The 1-hook draft was then stress-tested against Single Brain's actual domain language during `/grill-with-docs`.

**The grill exposed that all three drafts skipped Single Brain's own Pre-build Gate discipline.** Per `CLAUDE.md ## Vocabulary` + `docs/adr/0001-pre-build-gate-design.md`, any new artifact must pass three questions. Applying them to `posttooluse-audit.sh` (the surviving 1-hook proposal):

| Pre-build Gate question | Applied to `posttooluse-audit.sh` | Verdict |
|---|---|---|
| Q1: Is the artifact load-bearing for an existing decision or commitment? | No existing decision says "we need an edit-level audit trail." `SingleBrain_DecisionActionTracker.md` tracks work; `SOP_Deviations.md` tracks overrides. Neither register currently consumes `audit.jsonl`. | **NO** |
| Q2: Does it enable an existing artifact to do its job? | Could *eventually* enable a `/sb-closeout` session-end-summary enrichment — but that skill update is itself explicitly deferred in the prior draft's non-goals. No current consumer. | **WEAK YES, hypothetical** |
| Q3: Is the absence actively blocking work right now? | Joshua has worked on Single Brain hookless since 2026-05-26's nuke. WF-11 + apply-plan-verbatim-pivot-wave-a + the Codex reviews all happened without hooks. Nothing is blocked. | **NO** |

**Two NOs (one of them on Q3 — actively-blocking) plus a hypothetical Q2 YES.** Per ADR-0001 Fork 3 D2 + Fork 5 A2: this routes to the Tracker with `unblock_trigger` defined; the load-bearing nature of the rejection promotes it to ADR (Fork 5 A2 path).

This document is therefore not an install plan. It is a **deferral plan that produces (a) a Tracker row, (b) an ADR-0008 draft following the ADR-0005 Pre-build Gate Deferral-Rationale Pattern, and (c) the architecture decision file that future operators read when they ask "why is The Single Brain hookless?"**

The 1-hook MVP design from the third draft is preserved in §7 below as the **implementation-ready specification that fires when the unblock trigger lands** — not as something to install today.

---

## Phase 0 — What changes today

**Nothing on `E:\The Single Brain\` is installed.** No `.claude/settings.json`, no `.claude/hooks/run-hook.cjs`, no `.gitattributes`, no `.gitignore` append, no test files. The workspace stays as we left it 2026-05-26 — settings.json + hooks/ deleted, running on user-level `~/.claude/settings.json` fallback.

What gets created:

1. **New Tracker row** in `docs/SingleBrain_DecisionActionTracker.md` registering the deferral (template per ADR-0001 Fork 3 D2 — `unblock_trigger`, `deferral_reason`, `next_review_date`).
2. **New ADR `docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md`** following the ADR-0005 Pre-build Gate Deferral-Rationale Pattern.
3. **Append to `decisions/log.md`**? — NO. Single Brain does not maintain `decisions/log.md` (that's HITL DEV's pattern; Single Brain's append-only governance lives in the Tracker + ADR substrate per CONTEXT.md). Do not import a foreign register.

---

## Phase 1 — Tracker row (concrete content)

Append the following row to `docs/SingleBrain_DecisionActionTracker.md` (operator inserts at next-available row number — call it `#N`):

```
| #N | 2026-05-27 | Hook re-enablement on The Single Brain | DEFER on Q1+Q3 | Pre-build Gate fails 2-of-3: no existing decision consumes audit.jsonl (Q1 NO); no current work blocked by absence (Q3 NO). Q2 weak-YES is hypothetical (would-enable /sb-closeout enrichment that is itself deferred). | unblock_trigger: a second downstream artifact requests edit-history data (`/sb-closeout` session-end-summary enrichment ships, or a new skill consumes `audit.jsonl`, or a SOP-deviation incident demonstrates audit-log would have caught it). | next_review_date: 2026-08-27 (3 months) OR sooner if any unblock_trigger fires. | ADR-0008 |
```

(Adjust column shape to match the Tracker's actual schema — Joshua to verify before insert.)

---

## Phase 2 — ADR-0008 draft (per ADR-0005 pattern)

Create `docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md`. Full draft below.

```markdown
# ADR-0008: Hook Re-enablement on The Single Brain — Deferred per Pre-build Gate

**Date:** 2026-05-27
**Status:** Accepted
**Triggering decision:** `/grill-with-docs` session 2026-05-27 on `C:\Users\ADMIN\.claude\plans\plan-how-we-can-flickering-scone.md` — Pre-build Gate applied to operator request "re-enable hooks in Single Brain Workspace."
**Supersedes:** —
**Superseded by:** —

*Authored per the [ADR-0005](0005-pre-build-gate-deferral-rationale-pattern.md) Pre-build Gate Deferral-Rationale Pattern.*

---

## Slot 1 — Tracker row id

Tracker row `#N` (assigned at insert time; see `docs/SingleBrain_DecisionActionTracker.md`).

## Slot 2 — Gate verdict

`DEFER on Q1+Q3` — Q1 NO (no existing decision consumes audit.jsonl), Q3 NO (no work blocked), Q2 WEAK YES (hypothetical future consumer).

## Slot 3 — Deferral trigger (unblock_trigger)

The deferral unblocks when ANY ONE of the following state-changes fires:

- **Trigger A — Downstream consumer ships.** A skill or workflow ships that materially needs edit-history data (e.g., `/sb-closeout` session-end-summary enrichment, an `audit.jsonl`-reading analyst skill, or a regression-detection workflow).
- **Trigger B — Incident demands forensic record.** A SOP-deviation incident, data-quality issue, or substrate corruption event occurs that an edit-level audit log would have helped diagnose. The post-mortem itself becomes the load-bearing reason.
- **Trigger C — 2nd asker.** A second operator request (separate session, separate operator, or Joshua revisiting after `next_review_date`) asks for hooks again with a different justification than today's request. Per ADR-0001 Fork 3 D2 slug-based-grep mechanism.

## Slot 4 — 5-Fork reasoning skeleton

### Fork 1: Install-now vs defer-with-Tracker-row vs do-nothing (Chose: defer-with-Tracker-row)

- **Install now (3 prior plan drafts' path)** — Rejected because Pre-build Gate Q1 + Q3 both NO; installing a `audit.jsonl` writer with no current consumer violates ADR-0001 Fork 5 A2's "load-bearing reasoning required" bar. The reasoning "I want to look at edit patterns next week" is operator-curiosity, not decision-load-bearing.
- **Do nothing (no Tracker row, no ADR)** — Rejected because the operator request itself is now a substrate event. Without registration, a future session re-asks "should we install hooks?" with no record of why we didn't install today. ADR-0001 Fork 3 D2 explicitly rejects this path: "the Tracker becomes the substrate-honest answer to 'why isn't X here?'"
- **Defer with Tracker row + ADR (CHOSEN)** — Tracker registers the deferral with explicit `unblock_trigger`; ADR preserves the load-bearing reasoning. Future operators asking "why no hooks?" get a 5-minute read instead of a 5-day re-derivation. `/sb-closeout` Phase 3 slug-grep detects the 2nd asker automatically.

**Why future operators should not "simplify by installing the 1-hook MVP anyway":** Installing without an unblock_trigger that points at a real consumer recreates the soundboard antipattern at a smaller scale. The 27-event soundboard was wrong not because 27 was too many but because zero of the events served any decision. A 1-hook MVP with no consumer is the same antipattern with N=1. Defer until N≥1 consumer exists.

### Fork 2: Tracker-only vs Tracker+ADR (Chose: Tracker+ADR)

- **Tracker-only** — Rejected because the reasoning IS load-bearing — three plan drafts were authored before Pre-build Gate caught the issue. A future operator authoring a fourth draft needs the reasoning preserved at the ADR substrate level, not buried in a Tracker row's `deferral_reason` cell. Per ADR-0001 Fork 5 A1's rejection: "conflates 'considered + rejected forever' with 'considered + revisit later.'"
- **Tracker+ADR (CHOSEN)** — Tracker carries the registration; ADR carries the reasoning. ADR-0005 pattern provides the slot schema. Cost: ~2 hours one-time authoring. Value: every future hook-related question routes here first.

**Why future operators should not "simplify by demoting this to a Tracker comment":** Single Brain has already lost reasoning twice — once when Shayan's soundboard template was imported without a decision record, once when three plan drafts were authored without checking Pre-build Gate. Ad-hoc tracking does not survive operator-turnover or session-context-loss. ADR substrate does.

### Fork 3: Preserve the 1-hook design vs discard (Chose: preserve as §7 implementation-ready spec)

- **Discard the 1-hook design** — Rejected because the design IS valuable; the issue was Pre-build Gate timing, not design quality. Discarding throws away the Codex review findings + my independent review findings + the strict logging contract + the redaction list. Future re-authoring would have to re-derive all of it.
- **Promote 1-hook design to a separate plan file** — Rejected because the design has no current trigger to execute. A separate plan file invites the same "install now" mistake from a different surface.
- **Preserve as §7 of this plan, gated by unblock_trigger (CHOSEN)** — When Trigger A/B/C fires, §7 is the ready-to-execute specification. No re-derivation. No Codex re-review needed. The work invested in the three drafts is preserved, not discarded.

**Why future operators should not "simplify by deleting §7":** §7 is the deferred substrate. Deleting it forces re-derivation when the unblock fires. The 1-hour cost of keeping §7 in the plan file is dwarfed by the 8-hour cost of re-deriving it from scratch.

### Fork 4: Next-review timing (Chose: 2026-08-27 or sooner-on-trigger)

- **No review date (event-driven only)** — Rejected because event-driven alone risks the deferral becoming write-only (ADR-0001 Fork 3 D2 critique). If no trigger fires for 2 years, the deferral compounds into stale infrastructure assumption.
- **Aggressive review (1 month)** — Rejected because nothing changes in a month. The unblock_triggers are downstream-artifact-shaped; downstream artifacts have their own discovery loops.
- **3-month review + event-driven (CHOSEN)** — 3 months matches Single Brain's existing apply-plan slice cadence. `/sb-closeout` Phase 3 slug-grep will detect 2nd-asker before then anyway. Calendar review is a backstop, not the primary mechanism.

**Why future operators should not "simplify by removing the calendar review date":** ADR-0001 Fork 3 D2 explicitly rejected the no-calendar-review path. The slug-grep mechanism is the primary detector; the calendar review is the dead-letter handler for triggers that fire silently (e.g., an incident that didn't get logged correctly).

### Fork 5: Hook substrate posture during deferral (Chose: explicit hookless-by-design)

- **Implicit hookless (just don't install anything; let it appear like neglect)** — Rejected because future operators reading the workspace will see the absent `.claude/settings.json` and the deleted hooks history and may infer "this is broken, let me re-install." The 2026-05-26 deletion needs to be visibly intentional.
- **Install a no-op `settings.json` as a placeholder** — Rejected because empty config files are themselves noise. They invite editing-by-someone-who-doesn't-read-ADRs.
- **Explicit hookless-by-design (CHOSEN)** — This ADR + the Tracker row are the explicit record. CLAUDE.md gets a one-line addition under § Cadence (proposed below in §5): *"Hooks deliberately not installed pending Pre-build Gate pass — see ADR-0008."* Future operator reading CLAUDE.md sees the intentionality.

**Why future operators should not "simplify by removing the CLAUDE.md one-liner":** The one-liner is the discoverability bridge. Without it, the only way to learn about ADR-0008 is to grep `docs/adr/` — which only happens when an operator already knows to look. The CLAUDE.md line is read-by-default.

## Slot 5 — Why future operators should not "simplify away" this deferral

A simplification candidate: "just install the 1-hook MVP; it's small, low-risk, and gives you data."

This is wrong for four reasons:

1. **Single Brain doesn't run on operator curiosity.** Per ADR-0001, artifacts must answer a current need, not a future hypothetical one. "Data for the next iteration's design" is exactly the load-bearing-reason-is-hypothetical pattern Pre-build Gate Q1 + Q3 are meant to catch.
2. **`audit.jsonl` with no consumer becomes ambient noise.** When `/sb-closeout` or a future analyst skill ships, it can decide what its audit shape needs to be — strict-contract fields, normalized paths, redaction list. Designing the audit log AHEAD of the consumer over-constrains the consumer.
3. **The soundboard lesson is not "fewer hooks" — it's "no hooks without consumers."** N=27 was wrong because zero events served a decision. N=1 with the same defect is the same wrongness at smaller scale. The lesson generalizes: every artifact must answer a current consumer's question.
4. **Compounding decision integrity.** Single Brain has a documented discipline (Pre-build Gate) that should apply to every artifact decision. Installing this hook would be a visible carve-out from that discipline ("we have a gate but we install things that fail it anyway"). The carve-out itself becomes a future operator's confusion.

---

## Consequences

- `.claude/settings.json` stays deleted on The Single Brain. Workspace runs on `~/.claude/settings.json` user-level fallback.
- `.claude/hooks/` stays empty (modulo the `__pycache__` Python bytecode leftover from 2026-05-26 cleanup; harmless, operator may remove via File Explorer).
- A Tracker row `#N` exists registering the deferral with `unblock_trigger` set.
- `CLAUDE.md` gets a 1-line addition under § Cadence pointing at this ADR.
- The 1-hook MVP design (§7 of the originating plan file) is preserved as ready-to-execute spec when an unblock_trigger fires.
- `/sb-closeout` Phase 3 slug-grep will detect a 2nd hook-asker without requiring operator memory.

## Related

- [ADR-0001 Pre-build Gate Design](0001-pre-build-gate-design.md) — Q1 + Q3 NO verdict came from here
- [ADR-0005 Pre-build Gate Deferral-Rationale Pattern](0005-pre-build-gate-deferral-rationale-pattern.md) — this ADR's structural template
- [CLAUDE.md ## Vocabulary "Pre-build Gate"](../../CLAUDE.md) — canonical definition of the gate
- [docs/SingleBrain_DecisionActionTracker.md](../SingleBrain_DecisionActionTracker.md) — Tracker row `#N` for this deferral
- [The 2026-05-26 hook deletion incident](../../decisions/log.md) — context for why hooks were removed (NB: `decisions/log.md` does not exist on Single Brain; the 2026-05-26 incident lives in this session's plan-file history and `git log .claude/`)
```

---

## Phase 3 — CLAUDE.md one-line addition

Append under `CLAUDE.md § Cadence` (NOT § Vocabulary; this is operational state, not a term definition):

```
- **Hooks deliberately not installed** pending Pre-build Gate pass — see [ADR-0008](docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md). Workspace runs on user-level Claude Code settings (`~/.claude/settings.json`). When a downstream consumer for `.claude/audit.jsonl` ships, the 1-hook MVP spec is ready in plan file §7.
```

---

## Phase 4 — Verification (this plan, not an install)

This plan does not install anything. Verification is that the substrate landed correctly:

1. `docs/SingleBrain_DecisionActionTracker.md` contains the new row `#N` with `unblock_trigger` populated.
2. `docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md` exists with all 5 slots filled (no stub-flags should be needed since this ADR was authored with full reasoning).
3. `CLAUDE.md` § Cadence contains the one-line addition pointing at ADR-0008.
4. `git status` shows 3 file modifications (Tracker + new ADR + CLAUDE.md). Nothing under `.claude/`.
5. `/sb-closeout` Phase 3 next run: the slug-grep should detect the new ADR and treat it as a load-bearing-rejection cluster member alongside ADR-0003 + ADR-0004.

---

## Phase 5 — Rollback

If the deferral itself proves wrong:

- Edit the Tracker row to mark `STATUS: superseded`.
- Author a new ADR-0009 superseding ADR-0008 (per ADR convention; do not edit 0008's body).
- THEN proceed with §7's 1-hook MVP install plan.

The 1-hook spec is preserved precisely so this path is short.

---

## Phase 6 — One-month observation window

After Phases 1–3 land:

- Watch for any of the three unblock_triggers (Slot 3 above) over the next ~3 months.
- Re-read this plan + ADR-0008 at `next_review_date` if no trigger fires.
- If `/sb-closeout` Phase 3 surfaces a 2nd asker, the slug-grep response is the unblock signal.

This phase enforces ADR-0001 Fork 3 D2 — Tracker becomes the active re-evaluation surface, not a write-only log.

---

## Phase 7 — Implementation-ready 1-hook MVP spec (fires when unblock_trigger lands)

**Do not execute today.** This section is the deferred substrate; it exists so a future operator authoring "install hooks now that we have a consumer" does not re-derive the design.

### 7a. Pre-install verification

Same as the rejected drafts had: Node v18+; Git Bash at `C:\Program Files\Git\usr\bin\bash.exe`; `.claude/settings.json` absent; `.claude/.hooks-enabled` absent; `.claude/settings.local.json` present (do not touch); branch + identity correct.

### 7b. Substrate scaffolding (5 items, LF endings only)

1. `.claude/.hooks-enabled` — content `1\n`. Kill switch.
2. `.claude/audit.jsonl` — empty file, append-only.
3. `.claude/hooks/` — directory.
4. `.gitattributes` at root — `*.sh text eol=lf`, `*.cjs text eol=lf`.
5. `.gitignore` append:
   ```
   # Claude Code hook runtime (private, never publish)
   .claude/audit.jsonl
   .claude/audit.jsonl.*
   .claude/hooks/hook.log
   .claude/hooks/hook.log.*
   .claude/.hooks-enabled
   ```

### 7c. Trampoline

`.claude/hooks/run-hook.cjs` — copy from `e:\HITL\HITL DEV\.claude\hooks\run-hook.cjs` with diff-review (Codex C2: not verbatim). `allowedHooks` Set:

```js
const allowedHooks = new Set([
  "posttooluse-audit.sh",
]);
```

Verify `windowsHide:true` works on Joshua's stack; verify Git Bash discovery; verify `CLAUDE_PROJECT_DIR` env semantics.

### 7d. Script: `.claude/hooks/posttooluse-audit.sh`

**Event:** `PostToolUse` matcher `Edit|Write`

**Preamble (kill-switch + rotation + observability):**
```bash
#!/usr/bin/env bash
set +e
readonly PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$(pwd)}"
readonly HOOKS_ENABLED="$PROJECT_DIR/.claude/.hooks-enabled"
readonly HOOK_LOG="$PROJECT_DIR/.claude/hooks/hook.log"
if [[ ! -f "$HOOKS_ENABLED" ]] || [[ "$(cat "$HOOKS_ENABLED" 2>/dev/null)" == "0" ]]; then exit 0; fi
if [[ -f "$HOOK_LOG" ]] && [[ $(wc -c < "$HOOK_LOG" 2>/dev/null) -gt 5242880 ]]; then
  mv "$HOOK_LOG" "${HOOK_LOG}.$(date -u +%Y%m%d-%H%M%S)" 2>/dev/null
fi
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $(basename "$0") fire" >> "$HOOK_LOG" 2>/dev/null
```

**Strict logging contract** (Codex C3) — each `audit.jsonl` line has EXACTLY these fields, nothing else:
```json
{"ts":"2026-05-27T22:30:00Z","hook":"posttooluse-audit","tool":"Edit","path":"rel/path/file.md","status":"ok"}
```

**Never log:** raw payload, tool input bodies, command args, file contents, diffs, sizes, line counts.

**Redaction (Codex C4):** Normalize candidate path (backslash→slash; lowercase-for-match-only). If lowercase copy contains ANY of these substrings → set `path:"<redacted-secret-path>"` + `status:"redacted"`:

```
.secrets/   .env   credentials   creds   secret   password
id_rsa   id_ecdsa   id_ed25519   .key   .pem   token
api[-_]?key   private[-_]?key   service[-_]?account
```

**Rotation (Codex C6):** if `audit.jsonl` size >10MB at start → `mv` to `audit.jsonl.YYYYMMDD-HHMMSS`, start fresh.

**Always `exit 0`.** Errors → `hook.log`, never block Claude.

### 7e. `.claude/settings.json`

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "node \".claude/hooks/run-hook.cjs\" \"posttooluse-audit.sh\"" }
        ]
      }
    ]
  }
}
```

JSON discipline: backslash-escaped quotes, no `async:true`, no `once`, no `timeout`, no `permissions` (lives in `settings.local.json`).

### 7f. Verification (when this fires for real)

1. JSON validation: `node -e "JSON.parse(require('fs').readFileSync('.claude/settings.json','utf8'))"` exits 0 on both `.claude/settings.json` AND `.claude/settings.local.json`.
2. Reload VS Code.
3. **Hard popup gate** — abort + rollback if any cmd.exe / conhost popup flashes.
4. **Claude-triggered smoke test** (Codex C7): prompt Claude to "Create `_hook-test.md` with line 'hook test', then add line 'verified'." Confirm 2 audit lines + 2 hook.log fires + strict-JSON shape. Then delete `_hook-test.md`.
5. Redaction code-review only (no live `.secrets/` file creation).
6. Kill-switch test: `0` → no growth, `1` → growth.
7. Observability final: `hook.log` clean, no errors.
8. `.gitignore` sanity: `git status` does not show `audit.jsonl` or `hook.log`.

### 7g. Surgical rollback (no `git checkout` wildcard; Codex C5)

```powershell
Remove-Item -Force "E:\The Single Brain\.claude\hooks\run-hook.cjs" -ErrorAction SilentlyContinue
Remove-Item -Force "E:\The Single Brain\.claude\hooks\posttooluse-audit.sh" -ErrorAction SilentlyContinue
Remove-Item -Force "E:\The Single Brain\.claude\hooks\hook.log*" -ErrorAction SilentlyContinue
Remove-Item -Force "E:\The Single Brain\.claude\.hooks-enabled" -ErrorAction SilentlyContinue
Remove-Item -Force "E:\The Single Brain\.claude\audit.jsonl*" -ErrorAction SilentlyContinue
Remove-Item -Force "E:\The Single Brain\.claude\settings.json" -ErrorAction SilentlyContinue
Remove-Item -Force "E:\The Single Brain\_hook-test.md" -ErrorAction SilentlyContinue
# Revert .gitignore + .gitattributes appended lines manually in editor
```

---

## Execution order summary (today)

1. **Phase 1** — Append Tracker row to `docs/SingleBrain_DecisionActionTracker.md` (~5 minutes including row-id assignment + column-shape verification)
2. **Phase 2** — Create `docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md` from the draft in this plan (~10 minutes editing for accuracy + slot completion)
3. **Phase 3** — Append the one-liner to `CLAUDE.md § Cadence` (~2 minutes)
4. **Phase 4** — Verify (5 checks)
5. **PAUSE** — Joshua commits when ready
6. **Phase 6** — 3-month observation window; revisit at `next_review_date` or unblock_trigger fire

**Files created today:** 1 (`docs/adr/0008-hook-reenablement-deferred-pre-build-gate-fail.md`).
**Files modified today:** 2 (`docs/SingleBrain_DecisionActionTracker.md`, `CLAUDE.md`).
**Files installed under `.claude/`:** **0.** The Single Brain stays hookless.

**Estimated execution time:** 15–20 minutes.

---

## Review provenance

- **Three plan drafts** (7-hook, 2-hook, 1-hook) all skipped Pre-build Gate.
- **`/grill-with-docs` 2026-05-27** caught the gap by reading `CONTEXT.md` + `docs/adr/0001-pre-build-gate-design.md` + ADR-0005.
- **Joshua confirmed Pre-build Gate FAIL** when surfaced.
- **This draft** routes the operator request through Single Brain's own governance discipline rather than HITL DEV transplant. The 1-hook MVP design is preserved (§7) so the work is not lost; it just doesn't execute today.
- **Convergence point:** the right answer to "re-enable hooks" today is "no, defer with explicit substrate." The 1-hook design ships when a real consumer exists.
