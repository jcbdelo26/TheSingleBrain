# ADR-0008: Hook Re-enablement on The Single Brain — Deferred per Pre-build Gate

**Date:** 2026-05-27
**Status:** Accepted
**Triggering decision:** `/grill-with-docs` session 2026-05-27 on [`reports/plan-how-we-can-flickering-scone.md`](../../reports/plan-how-we-can-flickering-scone.md) — Pre-build Gate applied to operator request "re-enable hooks in Single Brain Workspace."
**Supersedes:** —
**Superseded by:** —

*Authored per the [ADR-0005](0005-pre-build-gate-deferral-rationale-pattern.md) Pre-build Gate Deferral-Rationale Pattern.*

---

## Scope note (added 2026-05-30)

**This ADR governs the `.claude/` Claude Code hook surface only.** Every scope sentence below anchors to `.claude/settings.json`, `.claude/hooks/`, or `.claude/audit.jsonl`; "Codex" appears only as a reviewer of the deferred plan. It does **not** directly govern the `.codex/` Codex CLI hook surface.

The 2026-05-30 SoT-alignment assessment ran `scripts/sb_hook_posture_audit.py`, which flagged the five **enabled** `.codex/` lifecycle hooks (`SessionStart`/`PreToolUse`/`PostToolUse`/`Stop`/`UserPromptSubmit`, all `disable*Hook=false`) as DRIFT versus this ADR's Accepted status. That is a **governance-gap signal, not a literal violation** — the `.codex/` surface was never inside this ADR's scope.

Disposition (operator decision, 2026-05-30): the `.codex/` hooks are the same *consumer-absent* posture this ADR's reasoning generalizes against (Slot 5 reason 3: "no hooks without consumers" — the lesson is scale-independent), but they are an **actively-managed Codex-side surface** (e.g. `.codex/config.toml` disabled the project-local `notify` hook for Ralphy-subprocess compatibility and added an `n8n_update_partial_workflow` approval gate on 2026-05-30). Pending a per-event Pre-build Gate run on the `.codex/` soundboard, the surface is **kept as a deliberate, logged exception** rather than disabled unilaterally — recorded in `docs/SingleBrain_SOP_Deviations.md` (Deviation entry "Codex-side lifecycle hooks kept enabled — ADR-0008 scope gap"). A future per-event gate run, or a 2nd asker, re-opens the decision; if no real audible/observability consumer is identified, the same defer/disable verdict as the `.claude/` surface should apply.

---

## Context

On 2026-05-26 a broken 27-event Python-soundboard Claude Code hook template (Shayan's `claude-code-best-practice` creator-template, accidentally imported via an early fork-to-wrong-remote mistake) was deleted from The Single Brain. The deletion removed `.claude/settings.json` and the entire `.claude/hooks/` tree; the workspace has run on `~/.claude/settings.json` user-level fallback since.

On 2026-05-27 Joshua asked: "Plan how we can re-enable Hooks in Single Brain Workspace." Three plan drafts followed in sequence:

1. **7-hook governance trinity** (audit + session-banner + session-gate + precompact + INDEX-drift + SOP-anchor + tier-gate). Rejected by independent review for: creating a fourth parallel governance register (`decisions/log.md`) that competes with Tracker + ADR + SOP-Deviations; duplicating `/sb-closeout` Phase 3 INDEX-drift detection; zero hook-failure observability; bundling 605-commit `git filter-repo` rewrite into hook install; violating CLAUDE.md "MVP first" discipline.
2. **2-hook MVP** (audit + precompact). Rejected by both independent review and Codex `gpt-5.2` — both reviewers independently converged that PreCompact's value isn't proven on Single Brain (no documented Claude-Code mechanism that auto-reads `_context.md` post-compact; no `context/identity.md` substrate to roll up).
3. **1-hook MVP** (`posttooluse-audit.sh` only, with strict logging contract + comprehensive redaction + day-one rotation + Claude-triggered smoke test). Passed Codex review. Then submitted to `/grill-with-docs`.

`/grill-with-docs` 2026-05-27 read `CONTEXT.md` + ADR-0001 (Pre-build Gate Design) + ADR-0005 (Deferral-Rationale Pattern) and surfaced that all three drafts had **skipped Single Brain's own Pre-build Gate discipline**. Pre-build Gate is defined in `CLAUDE.md ## Vocabulary` as the 3-question discipline governing whether a proposed new artifact should be built at all. Applied to `posttooluse-audit.sh`:

| Q | Question | Verdict |
|---|---|---|
| Q1 | Load-bearing for an existing decision or commitment? | **NO** — no existing Tracker row, ADR, or skill currently consumes `.claude/audit.jsonl`. |
| Q2 | Enables an existing artifact to do its job? | **WEAK YES, hypothetical** — could *eventually* enable `/sb-closeout` enrichment, but that consumer is itself deferred. |
| Q3 | Absence actively blocking work right now? | **NO** — hookless operation empirically validated 2026-05-26 → 2026-05-27 (WF-11 work + apply-plan-verbatim-pivot-wave-a + 3 Codex reviews all completed without hooks). |

**Two NOs (one of them Q3 — actively blocking) plus a hypothetical Q2 YES.** Per ADR-0001 Fork 3 D2 + Fork 5 A2: route to Tracker with `unblock_trigger`; promote to ADR because the rejection reasoning is load-bearing across three plan drafts.

Joshua confirmed the Pre-build Gate FAIL verdict when surfaced. This ADR codifies the deferral so future operators do not author a fourth draft from scratch.

---

## Decision

Defer hook re-enablement on The Single Brain pending Pre-build Gate pass. Register the deferral in `docs/SingleBrain_DecisionActionTracker.md` row #27 with explicit `unblock_gate`. Preserve the 1-hook MVP implementation specification in the originating plan file §7 as ready-to-execute substrate. Add a one-line discoverability bridge to `CLAUDE.md § Cadence` (or equivalent operational section) pointing at this ADR. Do not install any `.claude/settings.json`, hook scripts, or substrate files today.

---

## Slot 1 — Tracker row id

Tracker row **#27** — `hook-reenablement-deferred-pre-build-gate-fail` — `docs/SingleBrain_DecisionActionTracker.md`. Used by `/sb-closeout` Phase 3 grep to detect future 2nd-asker collisions per ADR-0001 Fork 3 D2 mechanism.

## Slot 2 — Gate verdict

**DEFER on Q1+Q3** — Q1 NO (no existing decision consumes `audit.jsonl`), Q3 NO (no work blocked), Q2 WEAK YES (hypothetical future consumer only).

## Slot 3 — Deferral trigger (unblock_gate)

The deferral unblocks when **ANY ONE** of the following state-changes fires:

- **Trigger A — Downstream consumer ships.** A skill or workflow ships that materially needs edit-history data. Examples: `/sb-closeout` session-end-summary enrichment (the most plausible near-term consumer per the originating plan's §7 cross-references); an `audit.jsonl`-reading analyst skill; a regression-detection workflow that depends on a tamper-evident edit log.
- **Trigger B — Incident demands forensic record.** A SOP-deviation event, data-quality issue, or substrate-corruption incident occurs where an edit-level audit log would have helped diagnose. The post-mortem itself becomes the load-bearing reason — i.e., Q1 becomes YES because the incident is the existing decision the artifact serves.
- **Trigger C — 2nd asker via slug-based grep.** A second operator request (separate session, separate operator, or Joshua revisiting after `next_review_date`) asks for hooks with a different justification than today's "I want to look at edit patterns next week." Detection mechanism per ADR-0001 Fork 3 D2: `/sb-closeout` Phase 3 greps `docs/adr/` + `docs/SingleBrain_DecisionActionTracker.md` for slug clusters matching `hook|audit|.claude/settings`.

## Slot 4 — 5-Fork reasoning skeleton

Five forks were walked during `/grill-with-docs` 2026-05-27. Each rejection matters because a future operator considering "why not just install the 1-hook MVP?" needs the explicit trade-off.

### Fork 1: Install-now vs defer-with-Tracker-row vs do-nothing (Chose: defer-with-Tracker-row)

- **Install now (three prior plan drafts' path).** Rejected because Pre-build Gate Q1 + Q3 both NO; installing an `audit.jsonl` writer with no current consumer violates ADR-0001 Fork 5 A2's "load-bearing reasoning required" bar. The reasoning "I want to look at edit patterns next week" is operator-curiosity, not decision-load-bearing. CLAUDE.md "MVP first" rule is sometimes mis-read as "build a small thing now and iterate" — but the rule actually says "ship something a known consumer needs, in MVP form." No consumer = no MVP, just a sketch.
- **Do nothing (no Tracker row, no ADR).** Rejected because the operator request itself is now a substrate event. Without registration, a future session re-asks "should we install hooks?" with no record of why we didn't install today. ADR-0001 Fork 3 D2 explicitly rejects this path: the Tracker becomes the substrate-honest answer to "why isn't X here?" Skipping registration loses the reasoning the same way the original Shayan-template import lost the reasoning.
- **Defer with Tracker row + ADR (CHOSEN).** Tracker registers the deferral with explicit `unblock_gate`; ADR preserves the load-bearing reasoning. Future operators asking "why no hooks?" get a 5-minute read instead of a 5-day re-derivation. `/sb-closeout` Phase 3 slug-grep detects the 2nd asker automatically. The 1-hook MVP spec is preserved as deferred substrate (Fork 3 below), so the work invested across three plan drafts is not lost.

**Why future operators should not "simplify by installing the 1-hook MVP anyway":** Installing without an `unblock_gate` that points at a real consumer recreates the soundboard antipattern at smaller scale. The 27-event soundboard was wrong not because 27 was too many but because **zero** of the events served any decision. A 1-hook MVP with no consumer is the same antipattern with N=1. Defer until N≥1 consumer exists. The scale is irrelevant; the structural defect is consumer-absence.

### Fork 2: Tracker-only vs Tracker+ADR (Chose: Tracker+ADR)

- **Tracker-only.** Rejected because the reasoning IS load-bearing — three plan drafts were authored before Pre-build Gate caught the issue. A future operator authoring a fourth draft needs the reasoning preserved at the ADR substrate level, not buried in a Tracker row's `deferral_reason` cell. Per ADR-0001 Fork 5 A1's rejection: "conflates 'considered + rejected forever' with 'considered + revisit later.'" The Tracker is the registration substrate; the ADR is the reasoning substrate. Both are needed when the reasoning generalizes beyond the one decision.
- **Tracker+ADR (CHOSEN).** Tracker carries the registration with `unblock_gate` + `next_review_date` + `escalation_rule`; ADR carries the 5-Fork reasoning per ADR-0005 pattern. Cost: ~2 hours one-time authoring. Value: every future hook-related question routes here first. ADR-0005 makes the structural authoring mechanical (slot-filling), so the cost is dominated by content not boilerplate.

**Why future operators should not "simplify by demoting this to a Tracker comment":** Single Brain has already lost reasoning twice — once when Shayan's soundboard template was imported without a decision record, once when three plan drafts were authored without checking Pre-build Gate. Ad-hoc tracking does not survive operator-turnover or session-context-loss. ADR substrate does because it has a documented lifecycle (Accepted/Superseded/Deprecated) that prose docs lack.

### Fork 3: Preserve the 1-hook design vs discard (Chose: preserve as plan-file §7 implementation-ready spec)

- **Discard the 1-hook design.** Rejected because the design IS valuable; the issue was Pre-build Gate timing, not design quality. The third draft incorporated 7 Codex findings (PreCompact unproven, HITL DEV verbatim untrusting, strict logging contract, expanded redaction, surgical rollback, day-one rotation, Claude-triggered smoke test) plus 2 of my Single-Brain-specific findings (TASKS.md doesn't exist, `.gitignore` leak risk). Discarding throws away ~6 hours of review work. Future re-authoring would have to re-derive all of it.
- **Promote 1-hook design to a separate plan file.** Rejected because the design has no current trigger to execute. A separate plan file invites the same "install now" mistake from a different surface — a future operator finding `C:\Users\ADMIN\.claude\plans\install-1-hook-mvp.md` sitting standalone is more likely to execute it without re-running the Pre-build Gate than one finding it as §7 of a clearly-marked deferral plan.
- **Preserve as §7 of this plan, gated by unblock_trigger (CHOSEN).** When Trigger A/B/C fires, §7 is the ready-to-execute specification. No re-derivation. No Codex re-review needed. The work invested in the three drafts is preserved, not discarded. Section header explicitly says "Do not execute today" — the gating is in the surface, not just the ADR.

**Why future operators should not "simplify by deleting §7":** §7 is the deferred substrate. Deleting it forces re-derivation when the unblock fires. The 1-hour cost of keeping §7 in the plan file is dwarfed by the 8-hour cost of re-deriving it from scratch. Per ADR-0005's stub-flag convention applied to deferred-but-designed work: preserving the design with an explicit gate is more truthful than discarding it.

### Fork 4: Next-review timing (Chose: 2026-08-27 or sooner-on-trigger)

- **No review date (event-driven only).** Rejected because event-driven alone risks the deferral becoming write-only (ADR-0001 Fork 3 D2 critique). If no `unblock_trigger` fires for 2 years, the deferral compounds into a stale infrastructure assumption that future operators forget to re-examine.
- **Aggressive review (1 month).** Rejected because nothing material changes in a month. The `unblock_triggers` are downstream-artifact-shaped; downstream artifacts have their own multi-week-to-multi-month discovery loops (per the 2026-05-26 Bulk-bump §Footer note that "the bi-weekly cadence may be over-tight for rows whose unblock-gates depend on multi-week-to-multi-month organic data accumulation").
- **3-month review + event-driven (CHOSEN).** 3 months matches Single Brain's existing apply-plan slice cadence and the Bulk-bump footer's "long-horizon deferrals" candidate cadence. `/sb-closeout` Phase 3 slug-grep will detect 2nd-asker before then anyway. Calendar review is a backstop dead-letter handler, not the primary mechanism. `next_review_date: 2026-08-27`.

**Why future operators should not "simplify by removing the calendar review date":** ADR-0001 Fork 3 D2 explicitly rejected the no-calendar-review path. The slug-grep mechanism is the primary detector; the calendar review is the dead-letter handler for triggers that fire silently (e.g., an incident that didn't get logged as an SOP deviation correctly, or a skill update that quietly references `audit.jsonl` without an Tracker row).

### Fork 5: Hook substrate posture during deferral (Chose: explicit hookless-by-design)

- **Implicit hookless (just don't install anything; let it appear like neglect).** Rejected because future operators reading the workspace will see the absent `.claude/settings.json` + the deleted hooks git history and may infer "this is broken, let me re-install." The 2026-05-26 deletion needs to be visibly intentional. Implicit-state is the same failure mode that allowed Shayan's template to be imported without a decision record.
- **Install a no-op `settings.json` as a placeholder.** Rejected because empty config files are themselves noise. They invite editing-by-someone-who-doesn't-read-ADRs. The Test-Path emptiness IS the desired state; advertising it as "intentionally empty" via a placeholder file undercuts the discipline.
- **Explicit hookless-by-design (CHOSEN).** This ADR + Tracker row #27 are the explicit record. `CLAUDE.md` gets a one-line addition under § Cadence (or equivalent operational section) pointing at this ADR: *"Hooks deliberately not installed pending Pre-build Gate pass — see ADR-0008."* Future operator reading CLAUDE.md sees the intentionality without having to grep `docs/adr/`.

**Why future operators should not "simplify by removing the CLAUDE.md one-liner":** The one-liner is the discoverability bridge. Without it, the only way to learn about ADR-0008 is to grep `docs/adr/` — which only happens when an operator already knows to look. The CLAUDE.md line is read-by-default at session start; it's the difference between visible-deferral and silent-deferral. Per ADR-0005 Fork 4 reference-by-id reasoning applied to operational state: explicit pointer pays 1 line of cost for infinite-future discoverability.

## Slot 5 — Why future operators should not "simplify away" this deferral

A simplification candidate: *"just install the 1-hook MVP; it's small, low-risk, and gives you data to inform the next iteration."*

This is wrong for four reasons:

1. **Single Brain doesn't run on operator curiosity.** Per ADR-0001 Fork 5 A2, artifacts must answer a current decision-load-bearing need, not a future hypothetical one. "Data for the next iteration's design" is exactly the load-bearing-reason-is-hypothetical pattern Pre-build Gate Q1 + Q3 are meant to catch. The reasoning is symmetric across N: 1-hook with no consumer fails the gate for the same reason 27 hooks with no consumer failed it.

2. **`audit.jsonl` with no consumer becomes ambient noise.** When `/sb-closeout` or a future analyst skill ships, it can decide what its audit shape needs to be — strict-contract fields, normalized paths, redaction list, rotation policy. Designing the audit log AHEAD of the consumer over-constrains the consumer. The third plan draft's strict logging contract is a guess at what the future consumer needs; the future consumer's actual needs may differ in ways that invalidate the guess (e.g., consumer needs raw payload for replay debugging, not the strict 5-field redacted shape).

3. **The soundboard lesson is not "fewer hooks" — it's "no hooks without consumers."** N=27 was wrong because zero events served a decision. N=1 with the same defect is the same wrongness at smaller scale. The lesson generalizes: every artifact must answer a current consumer's question, not a hypothetical future one. This generalization is exactly what Pre-build Gate codifies.

4. **Compounding decision integrity.** Single Brain has a documented discipline (Pre-build Gate, ADR-0001) that should apply to every artifact decision uniformly. Installing this hook would be a visible carve-out from that discipline ("we have a gate but we install things that fail it anyway"). The carve-out itself becomes a future operator's confusion: "is the gate normative or descriptive?" Codifying the deferral cleanly preserves the gate's normative status.

---

## Consequences

- `.claude/settings.json` stays deleted on The Single Brain. Workspace runs on `~/.claude/settings.json` user-level fallback indefinitely until an `unblock_gate` trigger fires.
- `.claude/hooks/` stays empty (modulo the `__pycache__` Python bytecode leftover from 2026-05-26 cleanup; harmless dead weight, operator may remove via File Explorer).
- Tracker row #27 exists with `unblock_gate` set and `next_review_date: 2026-08-27`.
- `CLAUDE.md` gets a 1-line addition pointing at this ADR — discoverability bridge for future operators.
- The 1-hook MVP design ([`reports/plan-how-we-can-flickering-scone.md`](../../reports/plan-how-we-can-flickering-scone.md) §7) is preserved as ready-to-execute substrate. Codex findings + my findings + strict logging contract + redaction list + rotation logic + Claude-triggered smoke test all preserved.
- `/sb-closeout` Phase 3 slug-grep will detect a 2nd hook-asker without requiring operator memory.
- `/sb-eow` enforcement will surface row #27 on 2026-08-27 if no `unblock_gate` trigger has fired by then.
- This ADR joins the ADR-0005 pattern cluster (alongside ADR-0003 + ADR-0004) — `grep -l "Pre-build Gate Deferral-Rationale Pattern" docs/adr/` enumerates all three.

---

## Related

- [ADR-0001 Pre-build Gate Design](0001-pre-build-gate-design.md) — Q1 + Q3 NO verdict source
- [ADR-0005 Pre-build Gate Deferral-Rationale Pattern](0005-pre-build-gate-deferral-rationale-pattern.md) — this ADR's structural template
- [docs/SingleBrain_DecisionActionTracker.md](../SingleBrain_DecisionActionTracker.md) — row #27 `hook-reenablement-deferred-pre-build-gate-fail`
- [CLAUDE.md § Cadence](../../CLAUDE.md) — operational state one-liner pointing here
- Originating plan: [`reports/plan-how-we-can-flickering-scone.md`](../../reports/plan-how-we-can-flickering-scone.md) — §7 preserves the 1-hook MVP spec as ready-to-execute substrate (relocated from `C:\Users\ADMIN\.claude\plans\` into substrate 2026-05-27 post-handoff for co-location with ADR-0008 + Tracker row #27)
- The 2026-05-26 hook deletion lives in `git log .claude/` on `feature/wf-11-meet-recording-sync` (`.claude/settings.json` + `.claude/hooks/` D entries)
