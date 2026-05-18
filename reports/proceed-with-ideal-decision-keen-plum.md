# Proceed with Ideal Decision — Spec Amendments Pre-Induced-Test (keen-plum)

**Status**: PLAN v2 — post `/co-validate` (Codex + self-review reconciled)
**Branch**: `feature/wf-11-meet-recording-sync`
**Date**: 2026-05-19
**Sizing**: small (4 amendments to induced-test spec + 3 amendments to sb-eow skill = 2 files, ~5 min apply, fully reversible via `git revert`)
**Review chain**: R1 self-audit (2026-05-19) + R2 Codex co-validate (2026-05-19) — 5 findings landed, 1 finding overridden under a Codex-recommended simplification

---

## Context

### Why this change is being made

The Round 5 `matched_direct` induced-test is the **single forcing function** that closes G-A criterion 2 — the lone remaining hard-block on G-B Layer-2 v1 apply → G-C 120h soak → Wave 2 W2.1 cascade. Per the EOW 2026-05-15 §8 Key Risk: G-A clearance remains blocked until a `matched_direct` fire is observed; today is 2026-05-19 and the original Wave 2 W2.1 apply target (Wed 2026-05-20) is one business day away. Each additional day of slip cascades downstream.

Two surfaces depend on Node 13's routing-output node names being correctly identified:

1. The **manual induced-test verification probe** in [reports/round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md) Step 4 — the operator-fired test that proves G-A criterion 2 is closeable
2. The **automatic weekly probe** in [.claude/skills/sb-eow/SKILL.md](../.claude/skills/sb-eow/SKILL.md) Step 2.10 — the `/sb-eow` Friday-cadence probe that counts cumulative organic `matched_direct` fires and auto-flips the §12.4 G-A tracker on first observation

R3 pre-flight probes fired against `IVkTrwmXcpuGDu6J` on 2026-05-19 empirically revealed that **both surfaces share the same drift class**:

| Stale text | Production reality (R3 verified 2026-05-19 via `n8n_get_workflow mode=structure` + exec `35454` filtered output) |
|---|---|
| Node names `'Node 13 - Routing'`, `'Node 13'`, `'BQ: Build matched_direct Row'` | Only `Node 13 - Route to Client Folder` exists; row builder is `BQ: Build ghl_matched Row` (shared across all matched routing reasons; no `matched_direct`-suffixed builder exists) |
| BQ field `routing_reason` referenced in induced-test Acceptance Criteria (line 158) | No such column on `conference_ledger`; the actual field is `processing_status` with value `ghl_matched` for any matched fire (NOT `matched_direct`) |
| sb-eow line 54 Node 13 field `matchMethod` searched as alternative key | Node 13 emits `routingReason`, no `matchMethod` field exists |
| sb-eow line 56 BQ fallback query `WHERE routing_decision = 'matched_direct'` | Column doesn't exist; would error or return 0 every Friday |

If Josh fires the test against the unamended induced-test spec: his Step 4 verification probe targets non-existent nodes → returns empty → 30-min wall-clock test ends in false-FAIL. **Worse**: even if the manual fire passes via correct probe usage, sb-eow's *automatic* weekly probe (Friday 2026-05-22 next firing) will still miss the fire because of the same stale node names + the wrong column + the wrong field. The §12.4 G-A tracker auto-flip-to-SATISFIED never triggers; PENDING persists indefinitely.

### Intended outcome

Both surfaces accurately reflect live WF-11 topology (verified 2026-05-19). Josh-authorized induced-test fire produces a deterministic, correctly-targeted PASS condition AND the next `/sb-eow` Friday probe correctly detects organic `matched_direct` fires for tracker auto-flip. G-A criterion 2 closure path is unblocked from spec-drift risk on both manual and automatic verification surfaces.

---

## Change set — 7 amendments across 2 files

### File 1: [reports/round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md) — 4 amendments

Target file is 229 lines (uncommitted at HEAD per `git status`; line numbers below match current working-tree state).

#### A1.1 — Step 4 verification probe node names (current line 80-87)

**Before**:
```
mcp__n8n-direct__n8n_executions(
  action: get,
  id: <exec_id>,
  mode: filtered,
  nodeNames: ['Node 13 - Routing', 'Node 13', 'BQ: Build matched_direct Row']
)
```

**After**:
```
mcp__n8n-direct__n8n_executions(
  action: get,
  id: <exec_id>,
  mode: filtered,
  nodeNames: ['Node 13 - Route to Client Folder', 'BQ: Build ghl_matched Row'],
  itemsLimit: 2
)
```

**Rationale**: R3 probe verified canonical names. `itemsLimit: 2` added to match the spec's intent of "filter to specific nodes" without pulling full execution payload.

#### A1.2 — Step 4 PASS/NOT-PASS decision table (current line 89-94 — replaces "PASS condition" prose + "Alternative PASS" prose with a Codex-recommended decision table)

**Before**: 6 lines of prose mixing PASS condition with "Alternative PASS" framing and 3 root-cause descriptions.

**After**:
```
**Decision table** (operator parses in <30s):

| Node 13 `routingReason` value | BQ `processing_status` | Verdict |
|---|---|---|
| `matched_direct` | `ghl_matched` | ✅ **PASS** — close G-A criterion 2 |
| `matched_via_alias` | `ghl_matched` | ❌ NOT PASS (wrong route — registry resolved via `domain_alias` indirection; chosen test domain not in primary registry; pick a primary-registry domain for re-fire) |
| `path_z_metadata_only` | `ghl_matched` | ❌ NOT PASS (organizer wasn't `teams@chiefaiofficer.com` — verify Calendar event organizer field) |
| `unmatched_registry_miss` | `ghl_matched` | ❌ NOT PASS (chosen domain not in `client_folder_registry` — re-run pre-fire R1 receipt) |
| `unmatched_only_generic_or_host_emails` | `ghl_matched` | ❌ NOT PASS (test participant's domain matched the generic-domain blocklist — pick a non-generic registered domain) |
| `unmatched_bq_token_mint_error` | `ghl_matched` | ❌ NOT PASS (SA-JWT mint failed inside Node 13 — investigate credential `n8n-google-meet-and-gemini@...` health before re-fire) |
| `unmatched_bq_query_error` | `ghl_matched` | ❌ NOT PASS (BQ query against `client_folder_registry` or `domain_alias` errored — inspect Node 13 `_bqError` field for HTTP status / SQL error) |

**Note**: `BQ: Build ghl_matched Row` is a shared row builder for all matched routing reasons. `processing_status` will always read `ghl_matched` for any test fire where Node 13 resolves matched-with-recording. It is NOT a discriminator — Node 13's `routingReason` is the sole authoritative differentiator.

**Empirical reference**: exec `35454` (2026-05-13T20:30Z, organizer `tina@chiefaiofficer.com`) is the canonical Path-Z analog. Node 13 emitted `routingReason: "path_z_metadata_only"` and `BQ: Build ghl_matched Row` wrote `processing_status: "ghl_matched"` — confirming the row-builder doesn't disambiguate routing reason.
```

**Rationale**: Adopts Codex simplification — decision table > prose. All 6 non-PASS enum values from Node 13's jsCode ([reports/phase1-cutover-spec-round5-amendment.md](phase1-cutover-spec-round5-amendment.md) §3) named explicitly. `matched_via_alias` framed as "wrong route" (legitimate Node 13 path that isn't fail) per Codex's distinction. Removes the misleading "Alternative PASS" framing.

#### A1.3 — Acceptance Criteria line 158 contradiction fix (Codex Finding 2)

**Before** (line 158):
```
2. ✅ BQ `conference_ledger` row written with `routing_reason` / `processing_status` reflecting `matched_direct` enum
```

**After**:
```
2. ✅ BQ `conference_ledger` row written with `processing_status: "ghl_matched"` (the shared matched-row builder writes this for all matched routing reasons; the `matched_direct` discriminator lives in the corresponding WF-11 execution's Node 13 output, NOT on the BQ row — cross-reference via `execution_id` field on the row)
```

**Rationale**: Resolves the spec-internal contradiction Codex caught. Also corrects a *separate* drift my self-audit caught: the criterion referenced `routing_reason` as a column name, but no such column exists on `conference_ledger` (verified via exec `35454` filtered output — the row has `processing_status` only).

#### A1.4 — Step 5 / Acceptance Criteria cross-reference to decision table

Add one line under the Step 5 "If PASS:" block (current line 98):

**Insert after current line 98** (between "Update §12.4..." and "Tracker commit..."):
```
- (Sanity check) Re-run the Step 4 decision table against the captured exec output; confirm verdict cell = ✅ PASS before proceeding with §12.4 flip — protects against ambiguous-text-mis-reading at the operator stage
```

**Rationale**: Closes a feedback loop — Step 5 currently moves straight to flipping the tracker without re-confirming the decision table. Adds one sanity check before mutation. Defensive but cheap.

---

### File 2: [.claude/skills/sb-eow/SKILL.md](../.claude/skills/sb-eow/SKILL.md) — 3 amendments

Target file (sb-eow skill); the affected probe lives at lines ~50-56 (Step 2.10 Round 5 probe).

#### A2.1 — Stale node names + non-existent field name (line 54)

**Before**:
```
For each exec, fetch `mcp__n8n-direct__n8n_executions action=get id=<execId> mode=filtered nodeNames=["BQ: Build ghl_matched Row","Node 13 - Routing","Node 13"]` — search the node output JSON for `"routingReason": "matched_direct"` or `"matchMethod": "matched_direct"`. Count rows where present.
```

**After**:
```
For each exec, fetch `mcp__n8n-direct__n8n_executions action=get id=<execId> mode=filtered nodeNames=["Node 13 - Route to Client Folder","BQ: Build ghl_matched Row"] itemsLimit=2` — search Node 13's output JSON for `"routingReason": "matched_direct"`. Count rows where the match is found. `matchMethod` is NOT a Node 13 emit field; only `routingReason` carries the canonical enum.
```

**Rationale**: Same node-name correction as A1.1 (drift-class-coherent fix across both surfaces); removes the non-existent `matchMethod` search key (Node 13 jsCode at [reports/phase1-cutover-spec-round5-amendment.md](../../reports/phase1-cutover-spec-round5-amendment.md) §3 emits `routingReason` only — no `matchMethod` field).

#### A2.2 — BQ fallback query column-name drift (line 56)

**Before**:
```
Fallback (n8n probe slow / unavailable): probe BQ instead via a dedicated `Round5-BQLookup-Probe` workflow (n8n id per registry; check `mcp__n8n-direct__n8n_list_workflows`) firing SQL `SELECT COUNT(*) FROM single_brain_audit.conference_ledger WHERE routing_decision = 'matched_direct' AND created_at BETWEEN @weekStart AND @weekEnding`.
```

**After**:
```
Fallback (n8n probe slow / unavailable): probe BQ instead via a dedicated `Round5-BQLookup-Probe` workflow (n8n id `HCzIDsDc6gW9Q2AK` per registry; verify via `mcp__n8n-direct__n8n_list_workflows`) firing SQL — but note: `conference_ledger` has NO `routing_decision` column. The BQ row carries `processing_status='ghl_matched'` for ALL matched fires (the shared row-builder doesn't disambiguate). To count `matched_direct` fires via BQ, the workflow must JOIN against the WF-11 execution log OR Single Brain must add an explicit `routing_reason` column (deferred to Wave 2 W2.1's `action_type` enum work, which DOES persist the per-row routing reason). Until W2.1, BQ-only counting of `matched_direct` is NOT reliable — fall back to n8n probe only; if n8n probe unavailable, mark `PROBE_UNAVAILABLE` with note.
```

**Rationale**: Corrects the false-column claim. Names the architectural reason BQ-only fallback can't work today (no routing_reason persistence) AND ties it to the W2.1 work that IS planned to fix this. Honest deferral instead of stale promise. Also pins the `HCzIDsDc6gW9Q2AK` workflow ID empirically (was "n8n id per registry" — vague).

#### A2.3 — Step 2.10 self-test reference (defensive add, ~5 lines under the existing transition-state bullet)

**Insert after the existing "Determine transition state" bullet** (around line 57):
```
- **Pre-fire spec sanity check** (15s, runs before Step 2.10 fires the probe): grep this skill's own probe for `Node 13 - Route to Client Folder` AND `BQ: Build ghl_matched Row` AND `routingReason`. If any of those strings are absent OR if the alternate-string `Node 13 - Routing` re-emerges (via a future revert), abort Step 2.10 with PROBE_DRIFT and require operator re-verification of WF-11 topology before next /sb-eow firing. Prevents the 2026-05-15→19 drift class (induced-test spec + sb-eow probe both stale on canonical Node 13 name) from recurring silently.
```

**Rationale**: Adds a self-test that catches the same drift class for *future* node renames. The sb-closeout skill already has a similar drift-detection pattern (orphan + stale-row scan against INDEX.md); this mirrors that discipline at the probe-spec layer.

---

## Critical files

**To modify** (the 2 files edited in this plan):
- [reports/round5-matched-direct-induced-test.md](round5-matched-direct-induced-test.md) — 4 surgical text amendments (A1.1 - A1.4); ~+15 line delta from the decision-table expansion + acceptance-criterion clarification + sanity-check add
- [.claude/skills/sb-eow/SKILL.md](../.claude/skills/sb-eow/SKILL.md) — 3 surgical text amendments (A2.1 - A2.3); ~+10 line delta from the BQ-fallback honesty rewrite + self-test add

**Referenced for empirical evidence (READ-ONLY, not modified)**:
- WF-11 (`IVkTrwmXcpuGDu6J`) live structure — confirmed 47 nodes via R3 probe 2026-05-19
- WF-11 exec `35454` filtered output — canonical Path-Z analog; empirical source-of-truth for both Node 13 output shape AND BQ row column names
- [reports/phase1-cutover-spec-round5-amendment.md](phase1-cutover-spec-round5-amendment.md) §3 — Node 13 jsCode source-of-truth (7-value routingReason enum, no matchMethod field)
- [.claude/skills/sb-eow/SKILL.md](../.claude/skills/sb-eow/SKILL.md) line 47-65 — Step 2.10 Round 5 probe spec

**Existing patterns reused** (no new utilities introduced):
- The `n8n_executions action=get mode=filtered nodeNames=[...] itemsLimit=N` probe shape — already used in this session for R3 verification
- The decision-table style — matches the spec's existing "Pre-fire receipts" table at line 35-46
- The "drift-detection self-test" pattern — mirrors [.claude/skills/sb-closeout/SKILL.md](../.claude/skills/sb-closeout/SKILL.md) Phase 2 step 7 (INDEX orphan/stale scan)
- The `routingReason` enum literal lowercase convention — empirically confirmed
- The "5 ack acceptable / 2 deferred OK" pattern from Sentra §12.3.3 — not directly reused here but is the model for honest partial-acceptance under empirical falsification

---

## Out of scope (deliberately deferred)

These items are explicitly NOT in this plan's scope; they remain operator-owned or queued for future plans:

1. **Registry probe (R3.5)**: triggering `HCzIDsDc6gW9Q2AK` (Round5-BQLookup-Probe) OR running a direct BQ SELECT against `client_folder_registry`. Reasoning: it's an n8n workflow trigger that writes to execution history. Josh has a 30-second n8n-UI "Execute Workflow" path that bypasses the source-of-truth-verification concern. Required before Josh fires the induced-test.
2. **Per-file commits**: per CLAUDE.md "NEVER commit changes unless the user explicitly asks you to" + the "one file per commit" rule. Suggested commits:
   - `git add reports/round5-matched-direct-induced-test.md && git commit -m "docs(spec): round5-induced-test — R3 pre-flight node-name corrections + Codex co-validate fixes"`
   - `git add .claude/skills/sb-eow/SKILL.md && git commit -m "fix(sb-eow): correct Node 13 + BQ column drift in Step 2.10 Round 5 probe"`
   - `git add reports/proceed-with-ideal-decision-keen-plum.md && git commit -m "docs(plan): keen-plum — spec amendments pre-induced-test"`
3. **Firing the induced-test itself**: requires Josh to (a) confirm registry state, (b) schedule a Calendar meeting with `teams@chiefaiofficer.com` as organizer, (c) invite an external participant from a registered domain, (d) conduct ≥60s recorded call.
4. **Bundle Spec authoring** (PLAN.md Josh Decision Box), `.claude-code-security-review` gitlink resolution (Tracker Entry 16), C3/C4/C5 deepening candidates — orthogonal workstreams, deferred per `/sb-closeout` priority algorithm.
5. **Wave 2 W2.1 `routing_reason` column persistence**: the BQ-fallback honesty fix in A2.2 names W2.1 as the architectural unblock for BQ-only `matched_direct` counting. That's a downstream plan, not this plan.

---

## Verification

After applying the 7 amendments, verify with these read-only checks (none require production state mutation):

### V1 — Drift strings absent (grep)

```
Grep pattern: "Node 13 - Routing" in reports/round5-matched-direct-induced-test.md → expect 0 matches
Grep pattern: "Node 13 - Routing" in .claude/skills/sb-eow/SKILL.md → expect 0 matches
Grep pattern: "BQ: Build matched_direct Row" in reports/round5-matched-direct-induced-test.md → expect 0 matches
Grep pattern: "matchMethod" in .claude/skills/sb-eow/SKILL.md → expect 0 matches
Grep pattern: "routing_decision = 'matched_direct'" in .claude/skills/sb-eow/SKILL.md → expect 0 matches
Grep pattern: "routing_reason / processing_status" in reports/round5-matched-direct-induced-test.md → expect 0 matches
```

### V2 — Correct strings present (grep)

```
Grep pattern: "Node 13 - Route to Client Folder" in reports/round5-matched-direct-induced-test.md → expect ≥2 matches (Step 4 probe + decision table)
Grep pattern: "Node 13 - Route to Client Folder" in .claude/skills/sb-eow/SKILL.md → expect ≥1 match (Step 2.10 probe)
Grep pattern: "BQ: Build ghl_matched Row" in reports/round5-matched-direct-induced-test.md → expect ≥2 matches
Grep pattern: "BQ: Build ghl_matched Row" in .claude/skills/sb-eow/SKILL.md → expect ≥1 match
Grep pattern: "Decision table" in reports/round5-matched-direct-induced-test.md → expect 1 match
Grep pattern: "PROBE_DRIFT" in .claude/skills/sb-eow/SKILL.md → expect 1 match
```

### V3 — Enum completeness (grep for all 7 routingReason values in induced-test)

```
Grep for each: "matched_direct", "matched_via_alias", "path_z_metadata_only", "unmatched_registry_miss",
"unmatched_only_generic_or_host_emails", "unmatched_bq_token_mint_error", "unmatched_bq_query_error"
in reports/round5-matched-direct-induced-test.md → all 7 should appear ≥1 time
```

### V4 — Line-count sanity

```
wc -l reports/round5-matched-direct-induced-test.md → was 229; expect ~244 (±5) post-amendments
wc -l .claude/skills/sb-eow/SKILL.md → was 295 (current state); expect ~305 (±5) post-amendments
```

### V5 — Spec-internal consistency check

Read the amended induced-test §"Acceptance criteria" (line ~155-163) and confirm criterion 2 no longer says `routing_reason / processing_status reflecting matched_direct enum`. The post-amendment criterion should read `processing_status: "ghl_matched"` and reference Node 13 output via `execution_id`.

### V6 — Operator-readability spot-check

Read the amended Step 4 decision table aloud. An operator unfamiliar with the spec should:
- Identify the single PASS row in <10s
- Identify which `routingReason` value matches their actual exec output in <30s
- Land on the correct "what to do next" remediation in <60s

If the table fails any of these, re-check Codex's simplification intent — the table was supposed to be the primary improvement.

### V7 — End-to-end (deferred, gated on Josh fire)

After registry probe confirms ≥1 active domain AND Josh schedules + conducts the induced meeting AND the recording lands AND WF-11 fires its next tick — run the amended Step 4 decision-table probe. PASS condition is now empirically derivable. If `routingReason: matched_direct` appears in Node 13's output: G-A criterion 2 SATISFIED → §12.4 tracker flip → G-B Layer-2 v1 apply unblocked. Friday 2026-05-22 `/sb-eow` runs the amended Step 2.10 probe — should auto-detect the same fire as the cumulative count flips 0 → 1.

---

## Rollback

Trivial. If the amendments are wrong:

```
git checkout -- reports/round5-matched-direct-induced-test.md .claude/skills/sb-eow/SKILL.md
```

Or if already committed:

```
git revert <commit-sha-1>
git revert <commit-sha-2>
```

No production state was touched; only spec + skill files affected.

---

## Review-chain summary

| Round | Source | Findings | Disposition |
|---|---|---|---|
| **R1** (self-audit, 2026-05-19) | Empirical grep + line-count + cross-file scan against my own draft plan | F1 HIGH sb-eow cross-file drift / F2 MEDIUM line-count wrong / F3 MEDIUM verification §4 unenforceable / F4 LOW forward-compat note / F5 LOW out-of-scope inverted | F1, F2, F3, F5 accepted; F4 overridden under Codex simplification |
| **R2** (Codex co-validate, 2026-05-19) | Staff-engineer adversarial review of the v1 plan | C1 HIGH acceptance-criteria drift / C2 enum incomplete (2 BQ-error values missed) / C3 simplification: convert prose to decision table | All 3 accepted; C3 supersedes F4 |

**Convergence**: R1 + R2 each found 1 finding the other missed (R1: sb-eow cross-file drift; R2: acceptance-criteria contradiction). Both reviews converged on enum-completeness (R1 vague, R2 sharp). R2's decision-table simplification is materially better than R1's prose Amendment 2.

**Net delta vs v1**: 1 file → 2 files; 3 amendments → 7 amendments; +1 verification dimension (V5 spec-internal consistency); 1 out-of-scope item removed (the inverted #4). Still trivial-to-small sizing, still single-commit-per-file, still fully reversible.
