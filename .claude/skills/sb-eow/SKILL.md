---
name: sb-eow
description: Generate a Single Brain Estimate of Work (EOW) for a week-ending Friday — what was developed during the week, current trajectory, and recommended course of action for the coming week. Invoke with /sb-eow for the most recent Friday, or /sb-eow YYYY-MM-DD for a specific date. Writes docs/SingleBrain_EOW_YYYY_MM_DD.md AND displays the full content in chat for review.
argument-hint: "[YYYY-MM-DD optional; defaults to most recent Friday]"
allowed-tools: mcp__n8n-direct__n8n_list_workflows, mcp__n8n-direct__n8n_health_check, mcp__n8n-direct__n8n_executions, Read, Glob, Grep, Bash, Write
model: sonnet
effort: high
---

# Single Brain — Estimate of Work Generator

Generate a structured weekly EOW for the Single Brain project covering (a) what was developed during the week and (b) current trajectory + best course of action for the coming week. Designed for engineering audience (contrast with `/sb-clarity` which targets non-technical PTO alignment).

The skill reads authoritative project sources (handoffs, prior EOWs, Implementation Plan, Task Board, active reports/plans), cross-references with git log + live n8n state, and produces a canonical 12-section EOW doc written to `docs/SingleBrain_EOW_YYYY_MM_DD.md` with a chat preview.

## Procedure

### Step 1: Resolve week-ending date

Parse the optional argument:

- **No argument**: compute most-recent-Friday relative to today.
  - If today is Friday → use today.
  - If today is Sat/Sun → use this week's Friday (today − 1 or 2 days).
  - If today is Mon–Thu → use prior Friday (today − 3/4/5/6 days).
- **Argument provided** (e.g., `2026-05-02`): validate `YYYY-MM-DD` format. Reject future dates more than 7 days ahead (safeguard against typos). Accept any historical or current-week date.

Set `weekEnding = <resolved date>` and `weekStart = weekEnding - 7 days` (inclusive start; exclusive end at `weekEnding 23:59Z`).

### Step 2: Resolve authoritative sources (priority-ranked)

Read these in order. Later sources never override earlier ones on conflicts (surface conflicts explicitly per Degradation Policy below).

1. **Handoffs in week window**: `Glob docs/SingleBrain_Handoff_*.md` → filter to files whose date suffix falls in `(weekStart, weekEnding]`. These are the authoritative "what was developed this week" source per CLAUDE.md convention.
   - **Blocker**: if zero handoffs in window → emit blocker per Degradation Policy; do NOT synthesize from git alone.
2. **Previous EOW**: `Glob docs/SingleBrain_EOW_*.md` → pick the most recent one dated BEFORE `weekEnding`. Reads its scorecard + platform status tables for **carry-forward baseline** — this week's EOW updates Actual + Status columns; targets carry unchanged unless a milestone shifted.
   - If no prior EOW exists → mark this as "baseline — first EOW" and generate scorecard/platform-status fresh.
3. **Implementation Plan**: `Read docs/SingleBrain_Implementation_Plan.md`. Multi-week trajectory source. **May be stale** (e.g., old status flags); cross-check against handoff.
4. **Task Board**: `Read docs/SingleBrain_Task_Board.md`. Open-items source for "Next Week" numbered sequence + "Key Risk" narrative (YELLOW / RED signals).
5. **Active reports/ plan**: `Glob reports/*.md` → sort by mtime desc → pick the one modified most-recently within the week window AND not marked superseded (grep for `SUPERSEDED BY` or `DEAD since` supersession headers).
6. **Git log for week window**: `git -C "e:/The Single Brain" log --since="<weekStart ISO>" --until="<weekEnding 23:59Z>" --oneline` — commit history. Cross-reference with handoff narratives to catch shipping events not surfaced in docs.
   - If git unavailable → skip with note `(git history unavailable or no commits — narrative sourced from handoffs only)`.
7. **Live n8n state**: `mcp__n8n-direct__n8n_list_workflows` → active/inactive/archived counts + SB workflow node counts. Authoritative for Platform Status Dashboard.
8. **n8n health**: `mcp__n8n-direct__n8n_health_check` → n8n instance health (version, db reachable).
9. **Weekly execution volumetrics**: for each of WF-01 / WF-04 / WF-05 / WF-11 / WF-12 (skip inactive), call `mcp__n8n-direct__n8n_executions` filtered to `startedAfter=weekStart, startedBefore=weekEnding+1d`. Report total run count + error count per workflow in the Scorecard.

10. **Round 5 `matched_direct` empirical fire probe** (gates Deviation #8 §C2 closure + Phase 10 G-A criterion 2 per `reports/i-ll-be-attaching-you-sequential-meerkat.md`):
    - **Read prior EOW count baseline**: from previous EOW's Scorecard row "Round 5 matched_direct organic fires (cumulative)" — record `priorCount` (default 0 if no prior EOW or row not present).
    - **Probe WF-11 execs this week** for matched_direct firings:
      ```
      call mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J status=success
      filtered to startedAt within [weekStart, weekEnding+1d], limit=100, paginate via cursor if hasMore
      ```
      For each exec, fetch `mcp__n8n-direct__n8n_executions action=get id=<execId> mode=filtered nodeNames=["Node 13 - Route to Client Folder","BQ: Build ghl_matched Row"] itemsLimit=2` — search Node 13's output JSON for `"routingReason": "matched_direct"`. Count rows where the match is found. `matchMethod` is NOT a Node 13 emit field; only `routingReason` carries the canonical enum.
      - Performance guard: cap at 50 execs per weekly probe; if more, sample uniformly and extrapolate count with explicit note.
      - Fallback (n8n probe slow / unavailable): probe BQ instead via a dedicated `Round5-BQLookup-Probe` workflow (n8n id `HCzIDsDc6gW9Q2AK` per registry; verify via `mcp__n8n-direct__n8n_list_workflows`) — but note: `conference_ledger` has NO `routing_decision` column. The BQ row carries `processing_status='ghl_matched'` for ALL matched fires (the shared row-builder doesn't disambiguate). To count `matched_direct` fires via BQ, the workflow must JOIN against the WF-11 execution log OR Single Brain must add an explicit `routing_reason` column (deferred to Wave 2 W2.1's `action_type` enum work, which DOES persist the per-row routing reason). Until W2.1, BQ-only counting of `matched_direct` is NOT reliable — fall back to n8n probe only; if n8n probe unavailable, mark `PROBE_UNAVAILABLE` with note.
    - **Determine transition state**: `thisWeekCount` = matches found this week. `newCumulative` = priorCount + thisWeekCount. If `priorCount == 0 AND thisWeekCount >= 1` → **FIRST ORGANIC FIRE OBSERVED THIS WEEK** (special callout).
    - **Pre-fire spec sanity check** (15s, runs before Step 2.10 fires the probe): grep this skill's own probe definition for `Node 13 - Route to Client Folder` AND `BQ: Build ghl_matched Row` AND `routingReason`. If any of those strings are absent OR if the alternate-string `Node 13 - Routing` re-emerges (via a future revert), abort Step 2.10 with `PROBE_DRIFT` and require operator re-verification of WF-11 topology before next /sb-eow firing. Prevents the 2026-05-15→19 drift class (induced-test spec + sb-eow probe both stale on canonical Node 13 name) from recurring silently.
    - **Auto-close on first organic fire**: if transition observed, the EOW MUST:
      (a) emit a §"🎉 Round 5 matched_direct empirical fire — first organic" callout in §5 (What Was Built) with: exec ID, timestamp, conference_id, organizer email, attendee domain that matched, recovery_source if any
      (b) flag in §11 (Next Week) that `docs/SingleBrain_SOP_Deviations.md` Deviation #8 §C2 closure note should be appended (manual operator action — EOW doesn't write the SOP file)
      (c) flag in §11 that Phase 10 G-A criterion 2 in `reports/i-ll-be-attaching-you-sequential-meerkat.md` §11.3.4 is now SATISFIED — Stage 2 ratification gate advances
      (d) post a one-line note in the EOW header: `**ALERT**: Round 5 matched_direct first organic fire observed this week — exec {id}. Update SOP Deviations + alignment plan.`
    - **Report in Scorecard**: row "Round 5 matched_direct organic fires (cumulative)" — Actual = `newCumulative`, Status = `🔒 PENDING` if 0 / `✅ OBSERVED` if ≥1 / `🎉 FIRST FIRE` if transitioned this week. Target = "≥1 (organic)".

### Step 3: Check for source-of-truth conflicts

Compare handoff narrative claims against live n8n state. Surface conflicts in a dedicated `### Source-of-truth conflicts` section BEFORE the main content — do not silently resolve. Examples:

- Handoff says "WF-X paused" but `n8n_list_workflows` shows `active: true` for that ID.
- Implementation Plan references workflow ID that no longer exists in the live list.
- Handoff cites exec count that diverges >20% from live `n8n_executions` volumetrics.

For each conflict: show both values + timestamps + suggest which to trust. Let PTO decide canonical.

### Step 4: Generate the EOW content

Output the following 12 sections in order. Use Markdown. Be specific with dates, workflow IDs, exec counts, commit SHAs where available — this is the engineering EOW, not a press release.

#### 1. Header

```
# Single Brain — Estimate of Work (Week Ending {YYYY-MM-DD})

**Week**: {Week N of Phase X} (derive Phase from Implementation Plan; Week N from sequential count since Week 1)
**Generated**: {ISO timestamp}
**Source handoffs**: {list of handoff filenames from Step 2.1}
```

#### 2. Executive Summary

2–4 sentence narrative. Answer two questions: (a) what was the biggest shipping event this week? (b) where are we headed next week?

#### 3. Scorecard

Table carried forward from previous EOW. Update Actual + Status columns; Targets carry unless a milestone moved.

```
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Coverage (canonical %) | ≥90% | 92.6% | ✅ |
| WF-11 uptime (% polls green) | ≥95% | {measured} | ✅/⚠️ |
| Deviation #4 residual risk v (impact) | non-fatal | non-fatal confirmed | ✅ |
| Phase C milestone progress | Apr 27 GO | {N/M items landed} | ✅/⚠️/❌ |
| Review rounds completed this week | N/A | {count} | informational |
| Active incidents | 0 | {count} | ✅/⚠️ |
| Round 5 matched_direct organic fires (cumulative) | ≥1 (organic) | {newCumulative from Step 2.10} | 🔒 PENDING / ✅ OBSERVED / 🎉 FIRST FIRE |
```

Adapt rows based on the previous EOW — do not invent new metrics without basis. Fill from Step 2 volumetrics + Task Board + handoff.

**Round 5 row is REQUIRED** until Deviation #8 §C2 closes (cumulative ≥1 organic fire). Per Phase 10 §10.6 G-A criterion 2 + Phase 11 §11.3.4 in `reports/i-ll-be-attaching-you-sequential-meerkat.md`. Row may be retired after closure.

#### 4. Platform Status Dashboard

Per-workflow status table:

```
| Platform | Status | Note |
|----------|--------|------|
| WF-01 GHL Ingestion | ✅ active | {last exec time from volumetrics} |
| WF-02 Fathom Ingestion | ⚠️ inactive | {DNS/webhook state per §30 or current handoff} |
| WF-04 Slack Ingestion | ✅ active | {last exec} |
| WF-05 Drive Ingestion | ✅ active | {last exec} |
| WF-07 Calendar Ingestion | ✅ active | {last exec} |
| WF-08 Health Monitor | ⚠️ pending-deletion | Path D replacing; see this week's trajectory |
| WF-11 Meet Recording Sync | ✅ active | {node count} |
| WF-12 Calendar Event Watcher | ✅ active | {node count} |
```

Include ONLY Single Brain workflows (WF-01/02/04/05/07/08/11/12 + WF-BQ-Audit-Insert + subworkflows if relevant). Ignore non-SB workflows in the n8n list (podcast automation, Outback WECC, etc.).

#### 5. What Was Built and Improved This Week

Narrative + subsections. Extract from handoffs in the week window. Typical subsections (adapt based on what actually happened):

- **Production shipping events** — n8n MCP applies, deployment events, PR merges. Reference commit SHAs + exec IDs.
- **Architecture + design decisions** — reports/ plans landed, co-validate rounds, reviews completed.
- **Compliance + operational work** — LIA updates, Art. 17 erasure tests, deviation register changes, admin console audits.
- **Verification + testing** — review rounds run, bugs found, empirical probes (e.g., "Path W probe RED", "Meet API entitlement matrix").

Each bullet should cite the source doc (handoff section reference or reports/ plan §N.N).

#### 6. Evaluations & Tests

Table of tests executed this week:

```
| Test | Date | Result | Notes |
|------|------|--------|-------|
| {e.g., Art. 17 E2E erasure} | 2026-04-24 | ✅ | 3 stages green; 20-min execution |
| {e.g., Gate 1 pre-verification for Path D} | 2026-04-25 | CONDITIONAL PASS | live-write deferred to Stage 1 per gate |
```

Include: R1/R2/R3 review rounds, probe workflows (Path W/M), Art. 17 erasure tests, BQ sizing probes, Gate probes, any manual verification.

#### 7. Action Items

Numbered list. For each item: **Completed** (✅) vs **Deferred** (⏳). Include time estimate for deferred items + target completion date.

```
1. ✅ §20.4 Option B applied (Node 8 regex fallback for calendar-ID organizers)
2. ✅ Path Z + Option B combined atomic apply (9 ops)
3. ⏳ Node 14 IF-before-short-circuit (Phase B follow-up) — 15 min; target: post-Phase-B
4. ⏳ §25.7-draft CAIO-team comms distribution — 15 min PTO review; target: Apr 26 weekend
```

#### 8. Key Risk

Single paragraph naming the ONE biggest risk to next week's trajectory. Source from Task Board YELLOW/RED signals + handoff narrative. Avoid padding — if no material risk, say so.

Example: "**Phase C Apr 27 milestone slippage risk**: 3 hard-gate items (A4/A6/N-A2) not yet started as of Friday; requires ~35 min Claude work + PTO co-sign across next 2 weekdays. If PTO unavailable Monday AM for N-A2 authorization, milestone slips to Apr 28."

#### 9. Current Trajectory + Next Week

Two subsections — this is the most important output section per user's core ask.

##### 9a. Current Trajectory

Multi-week directional arrow sourced from Implementation Plan + active reports/ plans. Format:

- **Phase progress**: "{N}% through Phase {X}; next milestone {M} due by {D}"
- **Multi-week arrow**: "{Apr 20-27 Phase C milestone} → {Apr 28-May 3 Path D pilot stabilization} → {May 4-8 WF-13 spec week} → {May 11+ WF-13 build}"
- **Course-correction callouts**: if trajectory deviates from prior EOW's "Next Week" promise, name the delta explicitly with reason.

##### 9b. Next Week (specific daily sequence)

Numbered sequence of 5–10 concrete actions for the coming week. Each item: action + day + owner + time estimate.

```
| Day | Action | Owner | Est |
|-----|--------|-------|-----|
| Mon Apr 28 | Path D Stage 1 apply (WF-01 + WF-11 errorWorkflow) | Claude + PTO | 30 min |
| Mon Apr 28 | Phase C N-A2 Art. 17 E2E test execution | Claude | 20 min |
| Tue Apr 29 | Induced-test fires on Path D pilot (2 tests) | Claude | 30 min |
| Wed Apr 30 | Phase C A4 + A6 terminology/disclosure landing | Claude | 15 min |
| Fri May 2 | Next EOW generation | Claude | (auto via /sb-eow) |
```

#### 10. Timeline Check

Target-vs-actual for active milestones:

```
| Milestone | Target Date | Status |
|-----------|-------------|--------|
| Phase C ship | Apr 27 | ON TRACK / AT RISK / SLIPPED ({reason}) |
| WF-13 spec week | May 4–8 | ON TRACK |
| Path D pilot → Stage 2 | May 3–4 | GATED on Stage 1 |
```

#### 11. Plain-English Bottom Line

ONE paragraph, 3–5 sentences, that PTO can paste into Slack or email verbatim. Focus on user-visible impact, not engineering details. Example:

> "This week we shipped Path Z (metadata-only routing for non-teams@ meetings) and Option B (calendar-ID fallback) — Single Brain now covers 92.6% of meetings canonically. We also approved Path D (replacing the noisy WF-08 monitoring with n8n's native errorWorkflow + a Freshness Dashboard). Next week is Phase C milestone closeout (Apr 27) and Path D pilot on WF-01 + WF-11. Risk: a small amount of PTO attention needed Mon AM for Art. 17 test authorization + LIA co-sign."

#### 12. Footer

```
---
**Next EOW**: {weekEnding + 7 days}
**Generated by**: /sb-eow skill | {generation timestamp} | v1
**Primary sources**: {list the filenames read in Step 2}
```

### Step 5: Chat preview, then write file

1. Display the complete generated EOW in chat FIRST (full content, not a summary).
2. After displaying, announce: `Writing to docs/SingleBrain_EOW_{weekEnding}.md...` and use Write tool to save.
3. If the target file already exists, the Write tool will confirm overwrite — allow standard n8n/Write behavior.
4. After save, emit a one-line success message with the absolute path.

## Plain-Engineering Rules (strict)

Unlike sb-clarity, this EOW is written FOR engineers. The rules are:

1. **Be specific with IDs + dates + counts**: commit SHAs, exec IDs, workflow IDs, ISO timestamps, op counts. Avoid "several" or "many" when a number is known.
2. **Cite sources inline**: every "what was built" bullet references its source (handoff §N or reports/filename.md §N.N).
3. **No marketing language**: avoid "successfully", "seamlessly", "robust". State facts.
4. **Do NOT use "cabinet/filing/breadcrumb" analogies** — those are sb-clarity vocabulary for non-technical audiences. Here, use "workflow", "ingestion", "routing", "metadata", etc.
5. **Separate "done" from "deferred"** in Action Items — never blur the status.
6. **Name risk owners + mitigations** in Key Risk — passive voice hides accountability.
7. **Trajectory must project multi-week** — a single-week view is sb-clarity's "Where We Stand"; EOW's differentiator is the forward horizon.

## Degradation Policy (failure modes)

- **No handoff files in week window**: emit first-line blocker. Output: `Cannot generate EOW — no Handoff docs found for week ending {weekEnding}. Please create a handoff first or target a different date.` Do NOT synthesize from git log alone; handoffs are authoritative.
- **No previous EOW found** (first-ever for this phase): mark header with `(baseline — first EOW for this phase)`. Generate Scorecard + Platform Status fresh; leave Target column as `TBD — set in baseline` if no prior commitments exist.
- **n8n MCP unreachable**: do not hang. Prefix the header with `[n8n MCP unreachable — live workflow state unconfirmed; showing handoff-based expectations only]`. In Scorecard + Platform Status, use `[live state unknown]` placeholder instead of ✅/❌.
- **Git log unavailable or no commits in window**: skip the commit cross-reference in Step 2.6; in Section 5 add note `(no commits in week window — narrative sourced from handoffs only)`.
- **Handoff vs Implementation Plan conflict** (stale plan): surface in `### Source-of-truth conflicts` section BEFORE the main content. Show both with timestamps. Do NOT silently resolve.
- **Target file already exists**: standard Write-tool confirm prompt — allow; user decides overwrite vs abort.
- **Future date beyond next Friday** in arg: reject with `Cannot generate EOW for future date {arg}; target the most recent Friday with /sb-eow` (no args).

## Example Invocation Outcomes (for self-check)

1. `/sb-eow` on Fri 2026-04-25 →
   - Writes `docs/SingleBrain_EOW_2026_04_25.md`
   - "What Was Built" references Path Z ship (Apr 23), §25.9.8 coverage sizing, §31 Path D plan approval, Gate 1 pre-verification
   - "Next Week" includes Phase C Apr 27 closeout + Path D Stage 1 apply + N-A2 Art. 17 E2E test

2. `/sb-eow 2026-04-18` (regenerate prior EOW) →
   - Writes `docs/SingleBrain_EOW_2026_04_18.md` (prompts overwrite since file exists)
   - Content structurally matches the existing 2026-04-18 EOW (may differ in phrasing)
   - Confirms skill can backfill/regenerate historical EOWs

3. `/sb-eow` on Tue 2026-04-28 (non-Friday invocation) →
   - Resolves weekEnding = prior Friday 2026-04-25
   - If `docs/SingleBrain_EOW_2026_04_25.md` exists, prompts overwrite — user can abort with Ctrl+C or answer No

## Fail Conditions (self-review before emitting)

Abort + revise if ANY of these are true in the generated output:

- Uses "cabinet" / "filing" / "breadcrumb" analogies (those belong in sb-clarity, not sb-eow) → rewrite in engineering vocabulary
- Missing Scorecard OR Platform Status Dashboard → add; these are canonical EOW sections
- Action Items don't distinguish ✅ completed vs ⏳ deferred → restructure
- Current Trajectory section has only one-week view (same as Next Week) → expand to multi-week arrow
- Next Week has <5 items or >10 items → revise to specific actionable range
- No source citations in "What Was Built" bullets → add inline citations
- Plain-English Bottom Line exceeds 5 sentences or uses jargon → compress + translate
- Footer missing next-EOW target date → add
- File write announced but not actually executed via Write tool → run Write now
- Chat preview skipped (only file written) → ALWAYS display content in chat first

## Out of Scope (v1 intentional omissions)

- Auto-commit of the generated EOW file (user-gated; skill writes, does not `git add/commit`)
- Slack distribution (no auto-post; PTO copies bottom-line paragraph manually)
- Multi-week rollup / monthly summary (separate skill if ever needed)
- Historical bulk backfill (skill regenerates ONE EOW per invocation via date arg)
- Edit/diff mode (if target file exists, standard Write overwrite prompt — no merge/edit logic)
- Auto-invocation on a Friday cron (user-triggered only; not a scheduled job)
