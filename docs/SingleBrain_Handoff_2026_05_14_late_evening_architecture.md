# Single Brain — Session Handoff (2026-05-14 late evening, architecture-deepening)

**From**: Claude Opus 4.7 session (2026-05-14 late evening, ~14:54 UTC / ~22:54 PKT — `improve-codebase-architecture` skill run + calibrated deepening candidates)
**To**: Separate Claude Code session executing the calibrated deepening candidates
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (HEAD `80fb019` at handoff origin time, +402 commits ahead of `origin/main`)
**Purpose**: Hand off five calibrated architectural-deepening candidates (interface designs, ordering, gates, side-effects) so the receiving session can pick up cold and execute without re-litigating decisions made during the calibration loop

---

## 1. How to Use This Document

**Supersedes nothing** — this is an *additive* handoff alongside [SingleBrain_Handoff_2026_05_14_evening.md](SingleBrain_Handoff_2026_05_14_evening.md). The evening handoff's hazard map (§6.5 H1–H12) remains authoritative for ingestion-layer mutation safety. This handoff adds architecture-deepening work that runs **in parallel** with the gating chain in the evening handoff.

### Required reads, in order

1. **THIS DOCUMENT** — full read before any candidate execution.
2. [SingleBrain_Handoff_2026_05_14_evening.md](SingleBrain_Handoff_2026_05_14_evening.md) — gating chain (G-A / G-B / G-C), claudex-loop state on `PLAN.md`, ingestion-layer hazard map.
3. [SingleBrain_Substrate_Charter_v0.md](SingleBrain_Substrate_Charter_v0.md) — domain vocabulary (`[F-Sub]`/`[A-Sub]`/`[CG-Lens]` etc.), §1, §5, §8, §9, §13 are load-bearing for the candidates here.
4. [../reports/wave-2-w2-1-jscode-draft.md](../reports/wave-2-w2-1-jscode-draft.md) — the W2.1 jsCode draft that Candidate 1+2 reframes (especially §3, §4, §5, §6 split).
5. [CLAUDE.md](../CLAUDE.md) §"Single Brain Operations" + §"n8n MCP Gotchas" + §"Coding Behavior (Karpathy Principles)".

If the receiving session has read more than 5 docs to orient, **STOP and ask** — the architecture-deepening candidates have been pre-calibrated and the design tree is already pruned.

---

## 2. One-Line Summary

Five deepening candidates were calibrated against the Charter substrate vocabulary; **C3 `reports/INDEX.md` + C5 `docs/CONTEXT.md` + C4 receipts-INDEX.tsv ship this week independently**; **C1+C2 (extracted `BuildConferenceLedgerRow` module) folds INTO Wave 2 W2.1a as a two-receipt apply (Option C)** and is hard-gated on the same G-A/G-B clearance as the original W2.1 apply, with Receipt #A (builder-extracted, no `action_type` yet) decoupled from Receipt #B (`action_type` ALTER + classifier).

---

## 3. The Five Calibrated Candidates

### 3.1 — Candidate 3: `reports/INDEX.md` (SHIP FIRST)

**Type**: doc-only. **Risk**: zero. **Production touch**: none. **Effort**: ~60–90 min.

**Problem**: ~70 `reports/*.md` files with random-word filenames (memorable + collision-free for operators, but opaque for any reader — including Claude — without opening each one). Today no central index exists; cross-references in handoffs/CLAUDE.md/MEMORY.md name 5–10 by hand; the rest are findable only by grep. Violates AI-navigability directly. Each cold-start Claude session burns 20–50k tokens orienting in `reports/`.

**Interface (v0)** — one markdown table at `reports/INDEX.md`:

```md
# reports/ — Index

Random-word-named plans + specs + audits. This index is the rosetta — slug → purpose, type, status, supersession.

Maintained by `/sb-closeout`; drift surfaced when a `reports/*.md` exists without an INDEX row.

| slug | type | workstream | status | one-line purpose | superseded_by |
|------|------|------------|--------|------------------|---------------|
| i-ll-be-attaching-you-sequential-meerkat | plan | Sentra Harmonization Wave 1+2 | active | Canonical executable plan; §10 Wave 1/2 deliverables; §12.4 G-A live tracker | — |
| verify-and-provide-clarity-jazzy-dolphin | feasibility | Drive Ingestion (Client Fulfillment) | in-flight (claudex) | Client Fulfillment Shared Drive → Pinecone feasibility (3 paths) | — |
| wave-2-w2-1-jscode-draft | spec | Wave 2 W2.1 | pre-stage | action_type enum jsCode draft; 9-value enum, W2.1a/b/c split | — |
| glistening-snacking-finch | spec | WF-11 Path Z dedupe | shipped (commit 64ae3b2) | Path Z atomic-payload + Option B Node-8 patch | — |
| head-of-operations-is-gleaming-globe | handoff-source | Drive blueprint alignment | active | Layer-2 v1 alignment + pre-ratification gate | — |
| ... ~65 more rows ... |
```

**Enums**:
- `type`: `plan | spec | audit | handoff-source | feasibility | post-mortem`
- `status`: `pre-stage | active | in-flight | shipped | superseded | abandoned`

**Execution steps**:
1. Run `ls reports/*.md` and produce the file list.
2. For each file: read its first 30 lines (title + status header is usually there); classify into the enums; one-line summary.
3. Write `reports/INDEX.md`.
4. Patch `/sb-closeout` skill (`.claude/skills/sb-closeout/SKILL.md`) to: (a) scan `reports/*.md`, (b) diff against `INDEX.md` rows, (c) surface orphans in the next-best-action emission.
5. Patch CLAUDE.md §"Single Brain Operations" → "Handoff chain" bullet: add *"plans live in `reports/` — see [reports/INDEX.md](reports/INDEX.md) for the rosetta."*
6. Add `reference` memory pointer at `~/.claude/projects/e--The-Single-Brain/memory/reference_reports_index.md`.
7. Per-file commits per CLAUDE.md "Git Commit Rules" — one commit each for: `reports/INDEX.md`, `.claude/skills/sb-closeout/SKILL.md`, `CLAUDE.md`.

**STOP condition**: if any `reports/*.md` cannot be classified into the existing enums, add the enum value (don't force-fit). Note the new value at the top of the INDEX file.

**Acceptance**: `INDEX.md` row count equals `ls reports/*.md | wc -l` minus the INDEX file itself; `/sb-closeout` skill returns zero drift on a clean fresh run.

---

### 3.2 — Candidate 5: `docs/CONTEXT.md` redirect (SHIP SECOND)

**Type**: doc-only. **Risk**: zero. **Production touch**: none. **Effort**: ~30 min.

**Problem**: Generic architecture tooling (`improve-codebase-architecture`, `grill-with-docs`, future skill runs) expects a `CONTEXT.md` + `docs/adr/` shape. The Single Brain's analogues — Charter v0 + `SingleBrain_DecisionActionTracker.md` + `SingleBrain_SOP_Deviations.md` — cover the territory under different names. A redirect surfaces the named affordance without duplicating content.

**Interface (v0)** — single file at `docs/CONTEXT.md`, ~50 lines, no new vocabulary:

```md
# CONTEXT — Single Brain Domain & Decision Substrate

This file is a *redirect*, not a substitute. The canonical artifacts are:

- **Domain vocabulary**:   [SingleBrain_Substrate_Charter_v0.md](SingleBrain_Substrate_Charter_v0.md) §1, §8, §9
- **Decision history**:    [SingleBrain_DecisionActionTracker.md](SingleBrain_DecisionActionTracker.md)
- **SOP overrides**:       [SingleBrain_SOP_Deviations.md](SingleBrain_SOP_Deviations.md)
- **Workflow inventory**:  Latest [SingleBrain_Handoff_YYYY_MM_DD.md](.) §6

## Term → canonical section

| Term | Definition | Notes |
|------|------------|-------|
| **Substrate** | Charter §1 | role-neutral, ontology-agnostic state |
| **Lens** | Charter §1, §9 | role-specific interpretation; lift OUT of substrate |
| **Cell** (matrix) | Charter §1 | `(F / I / A / CG) × (Sub / Lens)` 4×2 grid |
| **Precedent ledger** | Charter §8 | `single_brain_audit.conference_ledger` |
| **Exception registry** | Charter §8 | Wave 2.6 — `event_type ∈ {FAILURE_FIRE, HUMAN_CORRECTION, WORKFLOW_CHANGE}` |
| **State transitions** | Charter §4, Wave 2.3 | entity-state evolution table |
| **Guardrail substrate** | Charter §5 | `active/verification/preflight-receipts-*.json` |
| **Action type** (`action_type`) | Charter §2.1, §8.2 | 9-value enum, W2.1 |
| **Provenance** | Charter §2.1, §4 | `conference_ledger.provenance JSON`, Wave 2.2 |
| **Lens decisions** | Charter §9.3 | `lens_decisions` sibling table, Wave 2.5 |
| **Trust posture (Q1–Q7)** | Charter §4 | W1's 7 trust questions |
| **Federation map** | Charter §6 | trigger memory across n8n / md / code |
| **Pre-flight gate** | Charter §5, §13.2 step 4 | `.claude/skills/sb-preflight-receipts/SKILL.md` |
| **Receipt** | Charter §5 | one JSON file per mutation gate run |
| **Charter sections** | Charter §§1–13 | 13-section organizing axis |
| **Wave 1 / Wave 2** | Charter §10.6, plan §10 | deliverable batches |
| **G-A / G-B / G-C** | meerkat §12.4 | gating criteria chain |
| **Single-vertical / multi-vertical** | Charter §9 | `caio-engagements` is single-vertical today |

## Why a redirect rather than its own glossary

See [SingleBrain_DecisionActionTracker.md](SingleBrain_DecisionActionTracker.md) entry **D-CONTEXT-001** (added 2026-05-14): the Charter is the single-axis source for substrate vocabulary; a parallel CONTEXT.md would invite drift. This file MUST stay a redirect.
```

**Execution steps**:
1. Write `docs/CONTEXT.md` per the template above (~50 lines, no new content).
2. Append Tracker entry `D-CONTEXT-001` to `docs/SingleBrain_DecisionActionTracker.md` recording the choice and the unblock-trigger (`"another architecture skill resurfaces the CONTEXT.md ask after 2026-08-01 — re-evaluate"`).
3. One-line CLAUDE.md update under §"Single Brain Operations": after the Charter-pointer paragraph add *"Vocabulary redirect for generic architecture tooling: [docs/CONTEXT.md](docs/CONTEXT.md)."*
4. Per-file commits.

**STOP condition**: if vocabulary lookup reveals a term in the Charter NOT covered by the table, add it. Do NOT invent vocabulary not in the Charter; if a tool needs a term the Charter doesn't define, that's a Charter-amendment question, not a CONTEXT.md question.

**Acceptance**: a fresh Claude session running `improve-codebase-architecture` finds `docs/CONTEXT.md` on its first glob and uses Charter vocabulary without re-deriving it.

---

### 3.3 — Candidate 4: `scripts/build-receipts-index.{ps1,sh}` + `active/verification/INDEX.tsv` (SHIP THIRD)

**Type**: tooling + auto-generated TSV. **Risk**: low. **Production touch**: none. **Effort**: ~90 min.

**Problem**: ~30 receipt JSON files at `active/verification/*.json` are the empirical record of pre-flight live-surface gate runs (Charter §5 — guardrail substrate). Charter §5.3 explicitly defers BQ ingestion ("until corpus reaches ~50+ rows"); meanwhile cross-receipt queries are `grep -r '"input_fingerprint":"…"' active/verification/`. Shallow query interface.

**Interface (v0)** — TSV at `active/verification/INDEX.tsv`, regenerated by `scripts/build-receipts-index.ps1` (Windows-primary) + `scripts/build-receipts-index.sh` (WSL fallback):

```tsv
emitted_at	gate_version	overall_verdict	target_change_ref	receipt_path	notes
2026-05-14T10:52:42Z	v0	PASS	G-B Layer-2 v1 verification probe	active/verification/gb-verify-layer2v1-columns-2026-05-14.json	0/5 Layer-2 v1 columns; baseline 20 cols
2026-05-12T...	v0	PASS	WF-11 Path Z dedupe fix	active/verification/wf11-pathz-dedupe-fix-2026-05-12.json	Node 14b metadata-only Mark-Processed write
...
```

Column choices map to the Charter §5.2 receipt schema (`input_fingerprint`, `gate_version`, `overall_verdict`, `emitted_at`, `target_change_ref`). For receipts that predate the §5.2 schema (most current ones), missing fields write empty cells; the `notes` column captures the receipt's purpose from its filename + first-paragraph summary.

**Two real callsites (= real seam per LANGUAGE.md)**:
1. `.claude/skills/sb-preflight-receipts/SKILL.md` — optional step "rebuild INDEX.tsv" after receipt emission (idempotent: full scan).
2. `.claude/skills/sb-closeout/SKILL.md` — surfaces receipts emitted since last close-out that are absent from INDEX.tsv.

**Execution steps**:
1. Write `scripts/build-receipts-index.ps1` (PowerShell; primary per CLAUDE.md environment). Read all `active/verification/*.json`; for each, try to extract Charter §5.2 fields; fall back to filename-derived `target_change_ref` + first-paragraph notes for older receipts.
2. Write `scripts/build-receipts-index.sh` (bash) — same logic, for WSL/CI use.
3. Run the script; commit the generated `active/verification/INDEX.tsv`.
4. Patch `.claude/skills/sb-preflight-receipts/SKILL.md` and `.claude/skills/sb-closeout/SKILL.md` per above.
5. Update Charter §5.3 with a one-liner: *"Until BQ load lands, `active/verification/INDEX.tsv` (regenerated by `scripts/build-receipts-index.*`) is the queryable substrate."*

**STOP condition**: if a receipt JSON is unparseable (malformed JSON), do NOT silently skip — emit an `unparseable_receipts.log` and add an `INVALID` row to INDEX.tsv with `notes` = the parse error. Visibility over silence.

**Acceptance**: `wc -l active/verification/INDEX.tsv` matches `ls active/verification/*.json | wc -l` plus 1 (header). Rebuild on a no-change repo is idempotent (no diff).

---

### 3.4 — Candidates 1+2 (COLLAPSED): Extract `BuildConferenceLedgerRow` module — FOLD INTO Wave 2 W2.1a (HARD-GATED)

**Type**: n8n workflow refactor + W2.1 reframing. **Risk**: medium. **Production touch**: yes — `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`) + WF-11 (`IVkTrwmXcpuGDu6J`). **Effort**: ~4–8h spread across two apply windows. **HARD GATES**: G-A criteria 1/2/3 + G-B Layer-2 v1 apply window + claudex loop completion on `PLAN.md`.

**Decision (from calibration)**: Candidate 1 (`ClassifyAction` node) and Candidate 2 (`BuildConferenceLedgerRow` adapter) are *one module*, not two. Treating them separately produces a hollow switch-table classifier (pass-through; fails the deletion test). Combined, the module owns both "what `action_type` fires here" AND "what shape does the row have."

**Problem**: W2.1 as drafted (`reports/wave-2-w2-1-jscode-draft.md`) edits 6 existing `BQ: Build *` Code nodes inside WF-11 AND adds 3 new BQ Build + 3 new BQ Insert (EW) nodes (W2.1b). The 9 build nodes each independently enumerate a ~17-field `conference_ledger` row literal. Each Layer-2 v1 column add (handoff §6.2: `match_method`, `match_confidence`, `alias_age_days`, `routing_alternatives`, `matched_alias_key`), W2.2 provenance, and W2.5 lens_decisions becomes a 9-place jsCode edit. CLAUDE.md "BigQuery streaming insert ignores DEFAULT" gotcha means EVERY NOT NULL field must be explicit in EVERY payload — multiplying the per-callsite review surface. The interface (the column contract) is one concept; the implementation is 9× the concept.

**Refined interface (v0)** — extracted Code node `BQ: Build ConferenceLedger Row` INSIDE `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`), upstream of its existing BQ insert node. **Not** a new sub-workflow (avoids the CLAUDE.md "executeWorkflow v1.2 API creation bug" gotcha):

```ts
// INPUT (callsite-provided via executeWorkflow input mapping)
{
  // identity
  conference_id:       string
  recording_file_id:   string | null
  processing_status:
    'discovered' | 'recording_fetched' | 'exempt' | 'drive_copied' |
    'ghl_matched' | 'embedded' | 'no_recording_skip' |
    'holding_unmatched' | 'pm_escalation'
  insert_id:           string  // callsite-computed; encodes path-specific idempotency

  // classification context (consumed by classifier)
  reason?:             string | null   // 'external_org' | 'legal_carve_out' | null
  copy_failed?:        boolean         // gated on W2.2 provenance; W2.1a passes false

  // substrate fields carried verbatim
  organizer_email:     string
  participant_emails:  string[]
  meeting_title:       string
  meeting_date:        string | null   // 'YYYY-MM-DD'
  sb_category?:        string | null
  pinecone_namespace?: 'caio-pending-review' | 'caio-engagements'
  pinecone_record_ids?: string[]
}

// OUTPUT (passed into WF-BQ-Audit-Insert's existing BQ insertAll node)
{
  tableName: 'conference_ledger',
  insertId:  string,    // pass-through from input.insert_id
  row:       { /* 17 fields W2.1a; 18 with action_type post-Receipt #B */ }
}
```

**Internal classifier** (single source of truth — replaces the 9 inlined `action_type` literals):

```js
function classifyActionType({ processing_status, reason, copy_failed }) {
  if (copy_failed) return 'BUG_SILENT_FAILURE';  // gated on W2.2 provenance
  switch (processing_status) {
    case 'discovered':         return null;
    case 'exempt':             return reason === 'legal_carve_out'
                                      ? 'SKIP_LEGAL_CARVE_OUT'
                                      : 'SKIP_EXTERNAL_ORG';
    case 'no_recording_skip':  return 'SKIP_NO_RECORDING';
    case 'holding_unmatched':  return 'ROUTE_HOLDING_UNMATCHED';
    case 'pm_escalation':      return 'ESCALATE_PM_REVIEW';
    case 'recording_fetched':
    case 'drive_copied':
    case 'ghl_matched':
    case 'embedded':           return 'ACT';
    default:
      throw new Error(`BuildConferenceLedgerRow: unknown processing_status: ${processing_status}`);
  }
}
```

The `throw` is deliberate — matches the W2.1 draft's existing fail-loud pattern (Node 17 `_original` throw, draft §3.6) and the Charter §13 review discipline (surface unknown states as RED in synthetic-fire, never silently emit NULL).

**`insertId` is callsite-passed, NOT builder-computed** — each path's `insertId` shape encodes meaningful idempotency. The discovered-row idempotency key is `${conferenceId}:conf:discovered:${execId}`; ghl_matched is `${conferenceId}:${fileId}:ghl_matched:${execId}`. Centralizing in the builder would force the builder to know upstream path topology (a leak). Locality wins: the callsite knows what makes its row unique.

**Topology** (refined from the original Candidate 2 proposal):

- ✅ `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`) gains ONE new `Build ConferenceLedger Row` Code node upstream of its existing BQ insert node.
- ✅ Each WF-11 `BQ: Build *` Code node shrinks from a 17-field row literal to a ~10-field structured input + executeWorkflow call. (The existing executeWorkflow seam is preserved — no new nodes in WF-11.)
- ✅ Mode-pick on the new Code node MUST be `runOnceForEachItem` (matches the existing insert node mode; CLAUDE.md "validate_node runtime-vs-static gap" — synthetic-fire is the gate).

**Two-receipt apply (Option C from calibration)** — the load-bearing reframing:

| Apply step | Scope | STOP condition | Receipts |
|-----------|-------|----------------|----------|
| **Receipt #A — builder-extracted** | Add `Build ConferenceLedger Row` Code node to `WF-BQ-Audit-Insert`; rewrite 6 existing WF-11 `BQ: Build *` nodes to pass structured input to the existing executeWorkflow seam. NO `action_type` column ADD yet. NO new W2.1b silent-path nodes yet. | Any of 7 existing processing_status synthetic-fires fails to produce a row with identical column-shape to the pre-refactor baseline (captured pre-apply via INFORMATION_SCHEMA + sample row diff). | Receipt #0 (Layer-2 v1 soak — unchanged), #4 (BQ insertAll schema-fingerprint), #7 (downstream consumer dry-run — WF-11b promote + WF-13 substrate query). |
| **Receipt #B — action_type added** | `ALTER TABLE conference_ledger ADD COLUMN action_type STRING`; classifier emits enums (no callsite change beyond W2.1a — the classifier already runs and currently returns `undefined`, the row builder adds `action_type: classifyActionType(...)` after Receipt #A is GREEN). | Synthetic-fire of 7 enum-bearing fixtures fails to land the expected enum; OR any 24h-soak row writes `NULL` to a path that should set it. | Receipt #4 re-fingerprint with the new column; Receipt #7 re-dry-run (WF-11b + WF-13 must tolerate the new column gracefully). |

STOP signals are *decoupled* — if Receipt #A fails, Receipt #B never runs. The original W2.1 draft's STOP condition (synthetic NULL on any existing path) is preserved as Receipt #B's STOP.

**Then W2.1b (3 new silent-path BQ Build nodes) is unchanged from `reports/wave-2-w2-1-jscode-draft.md` §4**, except: each new node passes structured input to `WF-BQ-Audit-Insert.BuildConferenceLedgerRow` (now the canonical row contract), instead of inlining its own 17-field row literal.

**Hard gates (CANNOT proceed without)**:

1. G-A criterion 1 (Stage 1 huddle ack): ✅ SATISFIED via Deviation #9 (handoff §5).
2. G-A criterion 2 (Round 5 `matched_direct` empirical fire): ⏸ PENDING — first cumulative count probe fires Fri 2026-05-15 via `/sb-eow` Step 2.10.
3. G-A criterion 3 (Stage 2 ratification meeting): ⏸ SLIPPED — operator decision on Mon 2026-05-18 reschedule.
4. G-B Layer-2 v1 apply: ⛔ EMPIRICALLY NOT_APPLIED on `conference_ledger` (handoff §5). The builder's column list MUST be reconciled against the Layer-2 v1 apply window — if Layer-2 v1 columns (`match_method`, `match_confidence`, `alias_age_days`, `routing_alternatives`, `matched_alias_key`) are scheduled to land in the same week as Receipt #A, the builder ships with those columns *included as NULL passthroughs* to avoid a same-week two-ALTER schedule (handoff §6.5 hazard T1 — "Two ALTER waves in 4 days = DDL stability hazard").
5. Claudex loop on `PLAN.md`: ⏳ IN FLIGHT — Receipt #A cannot fire while `PLAN.md` is held hostage (any error path would compete with the loop's restore-instructions choreography).

**Execution steps (when gates pass)**:

1. **Pre-apply snapshot**: `n8n_workflow_versions` GET for both `bRGv8KZdBkSccllp` and `IVkTrwmXcpuGDu6J`; write IDs to `active/verification/wf11-wfBQAudit-pre-receiptA-versions.txt`.
2. **Pre-apply BQ shape probe**: clone `xqBFGZMxfBkvh4M9` SA-JWT scaffold (see memory `feedback_sa_jwt_oneshot_workflow_pattern.md`), run `SELECT * FROM single_brain_audit.conference_ledger ORDER BY discovered_at DESC LIMIT 1` to capture pre-refactor canonical row shape. Store at `active/verification/conference-ledger-prerefactor-row-shape-<date>.json`.
3. **R1 Subagent Verification** of the classifier dispatch-table + the 9 callsite simplifications (separate Claude reviewer).
4. **R2 Codex adversarial** via `mcp__validate-plans-and-brainstorm-ideas__codex`. Expect grilling on the `throw` choice and the `runOnceForEachItem` mode pick.
5. **R3 validate_node + tools_documentation** on the new Code node — but synthetic-fire (Step 7) is the runtime gate per CLAUDE.md.
6. **R4 live-surface receipts** — fire the 9-fixture suite from `reports/wave-2-w2-1-jscode-draft.md` §5; first 7 fixtures are Receipt #A; all 9 are Receipt #B (after action_type lands).
7. **Synthetic-fire Receipt #A**: 7 fixtures, assert column-shape match against pre-refactor baseline. PASS → proceed to Receipt #B. FAIL → execute R-Receipt-#A (workflow version revert via captured version IDs).
8. **Apply Receipt #B**: `ALTER TABLE conference_ledger ADD COLUMN action_type STRING` via SA-JWT one-shot pattern; classifier `action_type:` field activates; re-fire 7 fixtures + 2 new (`fx-w2-1-skip-legal-carve-out` requires `reason='legal_carve_out'`, `fx-w2-1-skip-no-recording` waits for W2.1b).
9. **Then W2.1b** (3 new silent-path nodes, draft §4 unchanged except routing through the new builder seam).
10. **W2.1c** (BUG_SILENT_FAILURE) remains DEFERRED to post-W2.2 (provenance landing).

**Side-effects**:

- Charter §1.1 `[A-Sub]` row gains footnote *"module authored at `WF-BQ-Audit-Insert.BuildConferenceLedgerRow` (added 2026-05-XX)"*.
- `docs/SingleBrain_Implementation_Plan.md` WF-11 section: add a paragraph noting `BQ: Build *` nodes are thin wrappers over the canonical builder.
- Tracker entry `action-type-bug-silent-failure` — unblock = W2.2 provenance lands. Records that the classifier already has the `copy_failed` branch but no callsite passes it yet.
- Memory: add `feedback` memory `feedback_build_row_seam_for_bq_audit.md` recording the design choice (callsite passes `insert_id`, builder owns row + classifier).

---

## 4. Cross-Candidate Ordering

| # | Candidate | Order | When |
|---|-----------|-------|------|
| 1 | C3 `reports/INDEX.md` | First | Immediately — no gates |
| 2 | C5 `docs/CONTEXT.md` redirect | Second | Immediately after C3 — no gates |
| 3 | C4 receipts-INDEX script + TSV | Third | This week — no gates |
| 4 | **C1+C2** Build-Row module → W2.1a Receipt #A/#B | Fourth | HARD-GATED on G-A + G-B + claudex-loop completion. Earliest Mon 2026-05-19 if Stage 2 ratification holds Mon 2026-05-18 |

C1+C2's calendar slip does NOT block C3/C4/C5. Ship C3/C5/C4 this week independently.

---

## 5. Inherited Hazard Map (from 2026-05-14 evening handoff §6.5)

All H1–H12 hazards remain authoritative. C1+C2 specifically touches **H1** (ALTERing `conference_ledger`), **H2** (Adding INSERT writers — though structurally we ADD a builder, callsites stay the same), **H3** (Mutating WF-11 Path Z flow — Receipt #A's callsite simplifications touch the 6 existing BQ Build nodes; Nodes 14b / 16 stay untouched), and **H4** (Code-node return-shape mode dependence — explicit `runOnceForEachItem` requirement).

C3/C4/C5 touch zero hazards.

---

## 6. Receiving Session: Pre-Flight Checklist

Before starting ANY candidate:

- [ ] Read [SingleBrain_Handoff_2026_05_14_evening.md](SingleBrain_Handoff_2026_05_14_evening.md) §6.5 hazard map in full.
- [ ] Confirm `/claudex:status` shows claudex loop on `PLAN.md` (in-flight) — if `done`, run restore-instructions BEFORE doing anything else.
- [ ] Confirm git working tree clean except for the receiving session's own untracked notes.
- [ ] Confirm branch is `feature/wf-11-meet-recording-sync` (HEAD `80fb019` or descendant).

Before starting C1+C2 specifically:

- [ ] G-A criterion 2 has empirically fired (≥1 `matched_direct` count probe GREEN via `/sb-eow` Step 2.10).
- [ ] G-A criterion 3 has resolved (Stage 2 ratification meeting completed OR operator-authority deviation logged in `SOP_Deviations.md`).
- [ ] G-B Layer-2 v1 apply scheduled OR explicitly carried forward via Layer-2-columns-as-NULL-passthrough in the builder's first ship.
- [ ] Claudex loop `done` and restore-instructions executed (PLAN.md is the real Drive Blueprint manifest again).

Per-candidate STOP conditions are listed in §3 above.

---

## 7. What NOT to Do

- ❌ Do NOT touch `PLAN.md` or `PLAN.md.preclaudex-bak` until claudex loop completes (handoff §6.4 H7/H8).
- ❌ Do NOT create C1+C2's builder as a new sub-workflow — extend `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`) per CLAUDE.md executeWorkflow v1.2 gotcha.
- ❌ Do NOT compute `insertId` inside the builder — callsite passes it (each path encodes its own idempotency key).
- ❌ Do NOT ship Receipt #B (action_type) before Receipt #A (extraction) is GREEN — STOP signals must stay decoupled.
- ❌ Do NOT bypass the Charter §13 four-round review chain on C1+C2.
- ❌ Do NOT silently skip unparseable JSON receipts in C4 — emit INVALID rows with parse error in notes.
- ❌ Do NOT add new vocabulary to `docs/CONTEXT.md` (C5) — if the table needs a term the Charter doesn't define, that's a Charter amendment.

---

## 8. Acceptance per Candidate

| Candidate | Acceptance signal |
|-----------|-------------------|
| C3 `reports/INDEX.md` | INDEX row count = `ls reports/*.md` minus 1; `/sb-closeout` reports zero orphans on dry-run |
| C5 `docs/CONTEXT.md` | A fresh Claude session running `improve-codebase-architecture` finds the file and uses Charter vocabulary from it without re-deriving |
| C4 INDEX.tsv | `wc -l` matches `ls active/verification/*.json` count + 1; rebuild on no-change is idempotent (no diff) |
| C1+C2 Receipt #A | 7 existing-path synthetic fires land rows with column shape identical to pre-refactor baseline (BQ INFORMATION_SCHEMA + sample row diff) |
| C1+C2 Receipt #B | `SELECT action_type, COUNT(*) FROM conference_ledger WHERE source_workflow='WF-11' AND insertId LIKE 'fx-w2-1-%' GROUP BY action_type` returns the expected enum distribution |

---

## 9. Memory Pointers to Surface

After execution, the receiving session SHOULD write:

- `reference_reports_index.md` — pointer to `reports/INDEX.md` and its `/sb-closeout` integration
- `feedback_build_row_seam_for_bq_audit.md` — the design choice (`insert_id` callsite-owned; builder owns row + classifier; Code node lives inside existing `WF-BQ-Audit-Insert`)
- `project_charter_section_one_one_footnote_added.md` — Charter §1.1 `[A-Sub]` footnote
- `feedback_two_receipt_apply_for_refactor_plus_alter.md` — the Option C decoupling pattern (Receipt #A extraction-only, Receipt #B ALTER+activate)

---

## 10. Open Items Requiring Operator Attention

| Item | Owner | Effort | Blocker |
|------|-------|--------|---------|
| G-A criterion 3 (Stage 2 ratification) reschedule | askai@chiefaiofficer.com | 60 min | Calendar; Mon 2026-05-18 default |
| Decision: does C1+C2 Receipt #A ship with Layer-2 v1 columns as NULL passthroughs (single ALTER wave) or wait for Layer-2 v1 to land first (clean baseline)? | askai@chiefaiofficer.com | Decision only | Two-ALTER hazard window (T1) |
| Claudex loop completion check | askai@chiefaiofficer.com | 5 min | `/claudex:status`; if `done`, run restore-instructions |

---

## 11. Session-End Roll-Up

- **Calibration work**: 5 deepening candidates surfaced via `improve-codebase-architecture` skill; calibrated against Charter substrate vocabulary; C1 + C2 collapsed into one extracted module (deletion test failed for separating them); C1+C2 folded into W2.1a as Option C two-receipt apply.
- **Engineering output**: this handoff (`docs/SingleBrain_Handoff_2026_05_14_late_evening_architecture.md`). Zero production state touched. Zero workflow mutations.
- **Sources of truth**: this handoff is the canonical execution surface for the architecture candidates; the 2026-05-14 evening handoff remains canonical for gating-chain + ingestion-layer mutation hazard.
- **Compliance**: read-only inspection of WF-11 / `WF-BQ-Audit-Insert` topology via prior session knowledge + W2.1 draft; no PII surfaced; no operator-visible state mutation.
- **Readiness**: C3 / C4 / C5 ready to ship immediately. C1+C2 ready to ship pending gate clearance.

---

## 12. Next Wake-Up Action

**Receiving session executes in this order**:
1. Read §1 required-reads list (this handoff + evening handoff + Charter + W2.1 draft + CLAUDE.md).
2. Run §6 pre-flight checklist.
3. Execute C3 (`reports/INDEX.md`) — first commit batch.
4. Execute C5 (`docs/CONTEXT.md`) — second commit batch.
5. Execute C4 (receipts-INDEX) — third commit batch.
6. Wait on G-A/G-B gates for C1+C2.
7. When gates pass: execute C1+C2 Receipt #A apply choreography per §3.4.

---

*This handoff exists to let a separate Claude session pick up the architecture-deepening calibration cold without re-litigating the design tree. C3/C4/C5 are independent ships; C1+C2 is folded into W2.1a as a two-receipt apply with decoupled STOP signals. The hazard map and gating chain from the 2026-05-14 evening handoff remain authoritative.*
