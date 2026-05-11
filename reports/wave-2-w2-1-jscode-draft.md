# Wave 2 W2.1 — `action_type` enum emission jsCode draft

**Status**: DRAFT — no production write. Pre-stage artifact authored 2026-05-12 against Phase 10 §10.11 of [`reports/i-ll-be-attaching-you-sequential-meerkat.md`](i-ll-be-attaching-you-sequential-meerkat.md). Apply gated on G-A clearance (Stage 1 ack + Round 5 matched_direct + Stage 2 ratification) per Phase 11 §11.3.4.

**Plan refs**:
- §10.5 row W2.1 (DDL: `ALTER TABLE conference_ledger ADD COLUMN action_type STRING`; STOP if synthetic-test produces NULL on a path that should set it)
- §10.11 (9-value canonical enum)
- §10.5 R-W2.1 rollback (revert WF-11 jsCode to commit-before-W2.1 via captured n8n version ID; verify 24h zero new writes; DROP COLUMN)
- §10.6 sequencing (Day 12 Wed 2026-05-20 earliest; STOP-on-NULL conditions)

**Charter refs**:
- §1 The Matrix — `action_type` is `[A-Sub]` (substrate-side fact about which action category fired)
- §5 Guardrail substrate — synthetic-test receipts (W1.2 pre-flight gate Receipts #0/#4/#7) gate this apply
- §8 Precedent ledger framing — `conference_ledger` IS the precedent ledger; `action_type` makes the precedent self-describing without joining `exception_registry`

---

## 1. Topology refinement vs Phase 10 wording

Phase 10 §10.11 says "WF-11 jsCode patch: Nodes 8b, 13, 14, 18b each set `action_type` before BQ insert."

Inspection of live WF-11 (workflowId `IVkTrwmXcpuGDu6J`, structure pull 2026-05-12, 46 nodes / 45 connections) reveals: **those four nodes don't write to BQ directly.** They are branch points (IF nodes Node 8b / Node 12b / Node 14a-IF, plus the Slack HTTP Request Node 18b). BQ inserts happen in 6 separate `BQ: Build <state> Row` Code nodes (`discovered`, `recording_fetched`, `exempt`, `drive_copied`, `ghl_matched`, `embedded`), each fed from a different branch and each constructing a shared 16-field `row` payload before piping into the corresponding `BQ: Insert <state> (EW)` executeWorkflow.

**Refinement**: implement `action_type` in the **`BQ: Build *` nodes**, not the branch-point nodes. Each `BQ: Build *` node maps 1:1 to an `action_type` value. The branch-point nodes (Node 8b, Node 12b, Node 14a-IF) already encode the routing decision via their boolean output — we just attach the enum at the row-build step. This is one append per node, atomic and reviewable.

**Caveat — silent paths**: 3 of the 9 enum values have NO existing `BQ: Build *` node:
- `SKIP_NO_RECORDING` — Node 7 FALSE branch loops back to Node 5 with no BQ row
- `ROUTE_HOLDING_UNMATCHED` — Node 14 (Route to Unmatched) and Node 14a (Mark Processed unmatched) currently fire without any BQ Build row
- `BUG_SILENT_FAILURE` — by definition, current code can't emit this

These require **new** `BQ: Build *` nodes (3 net-new Code nodes + 3 net-new `BQ: Insert * (EW)` executeWorkflow nodes + 6 connections), not just jsCode edits. That makes W2.1 larger than the plan implied. **Recommended split** documented in §6 below.

---

## 2. Enum mapping (9 values → BQ Build nodes)

| `action_type` value | Per Phase 10 §10.11 | Existing BQ Build node | Path |
|---|---|---|---|
| `ACT` | Standard go-path | `BQ: Build ghl_matched Row` + `BQ: Build embedded Row` + `BQ: Build drive_copied Row` + `BQ: Build recording_fetched Row` | Node 12b TRUE → Node 13 → 13a → BQ ghl_matched; later Node 17 → BQ embedded |
| `SKIP_EXTERNAL_ORG` | external-org skip | `BQ: Build exempt Row` (existing) | Node 8b TRUE → BQ exempt |
| `SKIP_NO_RECORDING` | no recording skip | **NONE — needs new `BQ: Build no_recording_skip Row`** | Node 7 FALSE branch (currently silent) |
| `SKIP_LEGAL_CARVE_OUT` | legal carve-out | **NONE — not yet implemented; reserved enum value** | Future Phase-3 legal-domain skip; Plan §10.5 W2.1 doesn't require backfilling this in initial apply |
| `ESCALATE_PM_REVIEW` | PM Review path | enrich `BQ: Build embedded Row` with discriminator? OR new `BQ: Build pm_escalation Row` after Node 18b | Node 18a → 18b → Slack PM Review; currently no PM-specific BQ row |
| `ROUTE_HOLDING_UNMATCHED` | unmatched-domain route | **NONE — needs new `BQ: Build holding_unmatched Row`** | Node 12b FALSE → Node 14a-IF TRUE → Node 14 → Node 14a → Node 15 (currently silent on BQ side) |
| `NO_OP_DELIBERATE` | rationale in `provenance` JSON | requires W2.2 `provenance` to land first | populated post-W2.2; rationale captured at write site |
| `BUG_SILENT_FAILURE` | Node + symptom in `provenance` | requires W2.2 + active bug surfacing | populated when a recovery workflow detects a silent drop (per the 2026-05-11 Node 14a fix forensic pattern) |
| `DEFERRED` | catch-all for work-in-flight | populated by future plan touchpoints (e.g., Krez Phase 1 manual-ingest rows) | one-off backfill, not a routine WF-11 path |

**Plan §10.5 W2.1 acceptance threshold**: "synthetic fires of each of 8 enum values; assert each lands in BQ." Reading this literally requires all 8 paths instrumented + tested in W2.1. **Recommendation**: split W2.1 into W2.1a (instrument the 6 existing BQ Build nodes — `ACT` / `SKIP_EXTERNAL_ORG` + 4 ACT-state-detail variants) and W2.1b (add 3 new BQ Build nodes for `SKIP_NO_RECORDING` / `ROUTE_HOLDING_UNMATCHED` / `ESCALATE_PM_REVIEW`). Document split in §6 below.

---

## 3. Per-node before/after diffs (W2.1a — existing nodes)

All diffs follow the pattern: append one line `action_type: '<ENUM>',` to the `row` object literal, immediately after `processing_status:`. Position chosen for visual grouping with `processing_status` since both describe the same row's state.

### 3.1 — `BQ: Build discovered Row`

**Design choice**: `action_type = null`. The `discovered` row fires after Node 4 (every Meet-tagged calendar event) BEFORE any routing decision has been made — Node 7 hasn't yet evaluated whether the event has a recording. The action category is genuinely unknown at this write time. Setting `null` (rather than inventing a synthetic `DISCOVERED` value or pre-emptively claiming `ACT`) keeps the precedent ledger honest: the *first* row for a conference is "discovered, no decision yet." The decision lands in subsequent rows.

```diff
   row: {
     conference_id: src.conferenceId,
     recording_file_id: null,
     processing_status: 'discovered',
+    action_type: null,
     source_workflow: 'WF-11',
```

### 3.2 — `BQ: Build recording_fetched Row`

**action_type**: `ACT` — recording successfully fetched, ingest path proceeding normally.

```diff
   row: {
     conference_id: src.conferenceId,
     recording_file_id: null,
     processing_status: 'recording_fetched',
+    action_type: 'ACT',
     source_workflow: 'WF-11',
```

### 3.3 — `BQ: Build exempt Row`

**action_type**: `SKIP_EXTERNAL_ORG` (current sole emitter — `Node 8b - Skip External Org?` TRUE branch).

**Refinement note**: this node currently sets `sb_exempt_reason: src.reason || 'external_org'` — implying it could be reused for *other* exempt reasons in future. If W2.1 ever needs to distinguish "external org" from "legal carve-out" (`SKIP_LEGAL_CARVE_OUT`), the jsCode should read `src.reason` to choose the enum:

```diff
   row: {
     conference_id: src.conferenceId,
     recording_file_id: null,
     processing_status: 'exempt',
+    action_type: src.reason === 'legal_carve_out' ? 'SKIP_LEGAL_CARVE_OUT' : 'SKIP_EXTERNAL_ORG',
     source_workflow: 'WF-11',
     execution_id: $execution.id,
     organizer_email: src.organizerEmail,
     participant_emails: [],
     meeting_title: src.title,
     meeting_date: (src.meetingDate || '').split('T')[0] || null,
     pinecone_namespace: 'caio-pending-review',
     pinecone_record_ids: [],
     sb_category: null,
     sensitivity: null,
     sb_recording_exempt: true,
     sb_exempt_reason: src.reason || 'external_org',
```

(`SKIP_LEGAL_CARVE_OUT` will produce 0 rows until some upstream node sets `src.reason = 'legal_carve_out'` — reserved future use.)

### 3.4 — `BQ: Build drive_copied Row`

**action_type**: `ACT`. Note the existing `if (src.copyFailed) { return []; }` early-return — `copyFailed` cases skip BQ write today. Plan §10.11 calls this out as a candidate `BUG_SILENT_FAILURE`: the failure is silently dropped. **W2.1a leaves this behavior unchanged** (additive only). **W2.1c** (deferred follow-on) addresses the silent-drop by writing a `BUG_SILENT_FAILURE` row when `copyFailed === true`, gated on W2.2 `provenance` column landing first.

```diff
   row: {
     conference_id: src.conferenceId,
     recording_file_id: src.fileId,
     processing_status: 'drive_copied',
+    action_type: 'ACT',
     source_workflow: 'WF-11',
```

### 3.5 — `BQ: Build ghl_matched Row`

**action_type**: `ACT` — Node 12b TRUE → Node 13 (Route to Client Folder) → Node 13a. Standard match-and-route success.

```diff
   row: {
     conference_id: src.conferenceId,
     recording_file_id: src.fileId,
     processing_status: 'ghl_matched',
+    action_type: 'ACT',
     source_workflow: 'WF-11',
```

### 3.6 — `BQ: Build embedded Row`

**action_type**: `ACT` — Pinecone-queryable, ingest complete. Note this node already throws on `!src` (`_original missing from Node 17 output`) — pre-existing fail-loud pattern. action_type is set unconditionally; the throw protects against a missing `_original`, not against missing action_type.

```diff
   row: {
     conference_id: src.conferenceId,
     recording_file_id: src.fileId,
     processing_status: 'embedded',
+    action_type: 'ACT',
     source_workflow: 'WF-11',
```

---

## 4. New BQ Build nodes (W2.1b — silent paths surfaced)

W2.1b creates 3 net-new `BQ: Build *` Code nodes + 3 net-new `BQ: Insert * (EW)` executeWorkflow nodes + the connections wiring them up. Each follows the existing shared 16-field row schema.

### 4.1 — `BQ: Build no_recording_skip Row` (NEW)

**Trigger**: Node 7 FALSE branch (currently loops back to Node 5 with no BQ write).
**action_type**: `SKIP_NO_RECORDING`.

```js
const src = $input.item.json;
const now = new Date().toISOString();
return [{ json: {
  tableName: 'conference_ledger',
  insertId: `${src.conferenceId}:conf:no_recording_skip:${$execution.id}`,
  row: {
    conference_id: src.conferenceId,
    recording_file_id: null,
    processing_status: 'no_recording_skip',
    action_type: 'SKIP_NO_RECORDING',
    source_workflow: 'WF-11',
    execution_id: $execution.id,
    organizer_email: src.organizerEmail,
    participant_emails: src.attendeeEmails || [],
    meeting_title: src.title,
    meeting_date: (src.meetingDate || '').split('T')[0] || null,
    pinecone_namespace: 'caio-pending-review',
    pinecone_record_ids: [],
    sb_category: src.sbCategory || null,
    sensitivity: null,
    sb_recording_exempt: false,
    sb_exempt_reason: null,
    discovered_at: now,
    last_updated_at: now
  }
} }];
```

**Connection patch**: `Node 7 - Has Recordings` `main[1]` (FALSE branch) currently routes solely to `Node 5 - Split Conferences`. Add a parallel route to `BQ: Build no_recording_skip Row` (fan-out from Node 7 FALSE — Node 5 keeps its place).

### 4.2 — `BQ: Build holding_unmatched Row` (NEW)

**Trigger**: `Node 14a - Mark Processed (unmatched)` succeeds. Captures the unmatched-domain routing decision as a positive precedent.
**action_type**: `ROUTE_HOLDING_UNMATCHED`.

```js
const src = $input.item.json;
const now = new Date().toISOString();
return [{ json: {
  tableName: 'conference_ledger',
  insertId: `${src.conferenceId}:${src.fileId}:holding_unmatched:${$execution.id}`,
  row: {
    conference_id: src.conferenceId,
    recording_file_id: src.fileId,
    processing_status: 'holding_unmatched',
    action_type: 'ROUTE_HOLDING_UNMATCHED',
    source_workflow: 'WF-11',
    execution_id: $execution.id,
    organizer_email: src.organizerEmail,
    participant_emails: src.attendeeEmails || [],
    meeting_title: src.title,
    meeting_date: (src.meetingDate || '').split('T')[0] || null,
    pinecone_namespace: 'caio-pending-review',
    pinecone_record_ids: [],
    sb_category: src.sbCategory || null,
    sensitivity: null,
    sb_recording_exempt: false,
    sb_exempt_reason: null,
    discovered_at: now,
    last_updated_at: now
  }
} }];
```

**Connection patch**: `Node 14a - Mark Processed (unmatched)` `main[0]` currently routes to `Node 15 - Slack Unmatched Alert`. Add a parallel route to `BQ: Build holding_unmatched Row` (fan-out — Slack alert keeps its place; BQ insert downstream).

### 4.3 — `BQ: Build pm_escalation Row` (NEW)

**Trigger**: `Node 18b - Slack PM Review` succeeds — PM Review DM landed. Captures the escalation as a precedent (the `ESCALATE_PM_REVIEW` enum value).
**action_type**: `ESCALATE_PM_REVIEW`.

```js
const node18bOut = $input.item.json;
const src = node18bOut._original || node18bOut;
const now = new Date().toISOString();
return [{ json: {
  tableName: 'conference_ledger',
  insertId: `${src.conferenceId}:${src.fileId}:pm_escalation:${$execution.id}`,
  row: {
    conference_id: src.conferenceId,
    recording_file_id: src.fileId,
    processing_status: 'pm_escalation',
    action_type: 'ESCALATE_PM_REVIEW',
    source_workflow: 'WF-11',
    execution_id: $execution.id,
    organizer_email: src.organizerEmail,
    participant_emails: src.attendeeEmails || [],
    meeting_title: src.title,
    meeting_date: (src.meetingDate || '').split('T')[0] || null,
    pinecone_namespace: 'caio-pending-review',
    pinecone_record_ids: [],
    sb_category: src.sbCategory || null,
    sensitivity: null,
    sb_recording_exempt: false,
    sb_exempt_reason: null,
    discovered_at: now,
    last_updated_at: now
  }
} }];
```

**Connection patch**: `Node 18b - Slack PM Review` `main[0]` currently routes to `Node 19 - Final LastRun Write`. Add a parallel route to `BQ: Build pm_escalation Row` (fan-out — Node 19 keeps its place; BQ insert downstream).

---

## 5. Synthetic-test fixtures (covers all 9 enum values per Plan §10.5 W2.1 acceptance)

Each fixture is a one-shot scratch workflow that injects a single conference into WF-11's pipeline at the entry point (Node 4 or later), then asserts the corresponding BQ row landed with the expected `action_type`. Pattern reuses the SA-JWT one-shot scaffold (per `feedback_sa_jwt_oneshot_workflow_pattern.md`).

| Fixture name | Injection point | Expected action_type | Expected processing_status | Verifies |
|---|---|---|---|---|
| `fx-w2-1-discovered-null` | Node 4 with Meet-tagged event | `null` | `discovered` | §3.1 design choice |
| `fx-w2-1-recording-fetched-act` | Node 7 TRUE with mock recordings array | `ACT` | `recording_fetched` | §3.2 |
| `fx-w2-1-skip-external-org` | Node 8b TRUE with non-CAIO organizer | `SKIP_EXTERNAL_ORG` | `exempt` | §3.3 |
| `fx-w2-1-skip-legal-carve-out` | Node 8b TRUE with `reason='legal_carve_out'` | `SKIP_LEGAL_CARVE_OUT` | `exempt` | §3.3 conditional |
| `fx-w2-1-skip-no-recording` | Node 7 FALSE | `SKIP_NO_RECORDING` | `no_recording_skip` | §4.1 |
| `fx-w2-1-drive-copied-act` | Node 10a after successful copy | `ACT` | `drive_copied` | §3.4 |
| `fx-w2-1-ghl-matched-act` | Node 13a after match | `ACT` | `ghl_matched` | §3.5 |
| `fx-w2-1-route-holding-unmatched` | Node 14a after unmatched routing | `ROUTE_HOLDING_UNMATCHED` | `holding_unmatched` | §4.2 |
| `fx-w2-1-pm-escalation` | Node 18b after Slack DM success | `ESCALATE_PM_REVIEW` | `pm_escalation` | §4.3 |
| `fx-w2-1-embedded-act` | Node 17 with valid `_original` | `ACT` | `embedded` | §3.6 |

**Acceptance per Plan §10.5 W2.1**: each fixture lands exactly 1 row in `conference_ledger` with the expected `action_type` value; query `SELECT action_type, COUNT(*) FROM conference_ledger WHERE source_workflow='WF-11' AND insertId LIKE 'fx-w2-1-%' GROUP BY action_type` returns 10 distinct entries (`null`, `ACT`, `SKIP_EXTERNAL_ORG`, `SKIP_LEGAL_CARVE_OUT`, `SKIP_NO_RECORDING`, `ROUTE_HOLDING_UNMATCHED`, `ESCALATE_PM_REVIEW`).

**Deferred to W2.1c**: `NO_OP_DELIBERATE` + `BUG_SILENT_FAILURE` + `DEFERRED` — these depend on W2.2 (`provenance` JSON column) for the `reason` capture, so they cannot be synthetically tested before W2.2 lands.

---

## 6. Recommended W2.1 split (deviation from Plan §10.5)

Plan §10.5 lists W2.1 as a single milestone ("action_type ALTER + WF-11 jsCode"). Discovery in this draft suggests **3 sub-milestones**:

| Sub-milestone | Scope | Risk | Apply order |
|---|---|---|---|
| **W2.1a** | `ALTER TABLE` ADD COLUMN + 6 existing BQ Build node edits + 6 fixtures (existing-node enums) | Lowest — additive jsCode changes, NULL-default DDL, all existing paths unchanged. Run [`/sb-preflight-receipts WF-11`](.claude/skills/sb-preflight-receipts/SKILL.md) including Receipt #0 (Layer-2 v1 soak) + Receipt #4 (BQ insertAll schema-fingerprint match for the new column) + Receipt #7 (downstream consumer dry-run — verifies WF-11b promote, WF-13 substrate query don't choke on the new field). | Day 12 (Wed 2026-05-20), gated on G-C PASS |
| **W2.1b** | 3 new BQ Build nodes + 3 new BQ Insert (EW) nodes + 6 connection patches + 3 fixtures (silent-path enums) | Medium — adds 6 nodes (50 total post-W2.1b) + changes Node 7 FALSE / Node 14a / Node 18b fan-out topology. Existing happy path unchanged but the structural change widens the validate_node surface. Run Receipt #8 (RED-on-mutation 3-probe) before activation. | Day 13 (Thu 2026-05-21), gated on W2.1a 24h-soak clean |
| **W2.1c** | `NO_OP_DELIBERATE` + `BUG_SILENT_FAILURE` + `DEFERRED` row writes; instrumenting `copyFailed` and other silent drops | Highest — requires W2.2 `provenance` column to capture reason; touches Node 14a / Node 10a / future bug surfaces | DEFERRED to post-W2.2 (after Day 13 W2.2 lands) |

**Rationale for split**: keeps each milestone's STOP condition crisp. W2.1a STOP = synthetic NULL on any existing path; W2.1b STOP = new BQ insert fails OR Node 7/14a/18b fan-out validate_node regression; W2.1c STOP gated on W2.2 readiness.

**If Plan §10.5 cadence holds** (W2.1 on Day 12 = Wed 2026-05-20): W2.1a fires Day 12, W2.1b fires Day 13 (replacing the original W2.2 slot), W2.2 (provenance/confidence) slips by one day to Day 14 (Fri 2026-05-22). Net plan slip = 1 day. **Or**: bundle W2.1a + W2.1b on Day 12 (riskier — more changes in one apply window) and keep W2.2 on Day 13 as planned.

**Operator-recommended option**: W2.1a Day 12 / W2.1b Day 13 / W2.2 Day 14 / W2.3 Day 15 / W2.4 Day 16 / W2.5 Day 19 / W2.6 Day 20 / W2.7 Day 22. Adds ~1 day of soak slack between milestones, keeps each STOP condition independent.

---

## 7. Rollback (R-W2.1a / R-W2.1b — extending Plan §10.5 R-W2.1)

**R-W2.1a — rollback existing-node edits**:
1. Capture pre-apply n8n workflow version ID via `n8n_workflow_versions` GET (before applying any changes — write to `active/verification/wf11-pre-w2-1a-version.txt`).
2. On STOP: invoke `n8n_update_full_workflow` with the captured pre-W2.1a version. Verify all 6 BQ Build nodes revert to pre-action_type jsCode.
3. Wait 24h, run query `SELECT COUNT(*) FROM conference_ledger WHERE created_at > <rollback_at> AND action_type IS NOT NULL` — must return 0.
4. `ALTER TABLE conference_ledger DROP COLUMN action_type` (safe — no consumers).

**R-W2.1b — rollback silent-path additions**:
1. Capture pre-W2.1b version ID after W2.1a-soak clean (separate from R-W2.1a's version).
2. On STOP: revert workflow to pre-W2.1b version. Verify Node 7 FALSE / Node 14a / Node 18b fan-out routes are restored (only the original downstream connections remain).
3. The 3 new BQ Build nodes + 3 new BQ Insert (EW) nodes vanish with the version revert (they exist only in the W2.1b version).
4. Existing rows in conference_ledger with the new `processing_status` values (`no_recording_skip`, `holding_unmatched`, `pm_escalation`) remain in BQ as historical evidence of the W2.1b apply window — they don't need deletion (precedent ledger preserves what happened).

**Why captured version ID matters**: `n8n_update_full_workflow` is the only restore mechanism for full-graph rollback. Without the version ID, the revert requires manual node-by-node DELETE + edit, which is 60+ minutes vs ~30s with version ID.

---

## 8. Pre-apply pre-flight gate receipts required

Per Plan §10.1 G-C + the 9-receipt pre-flight gate in [`docs/SingleBrain_PreFlight_LiveSurface_Gate.md`](../docs/SingleBrain_PreFlight_LiveSurface_Gate.md):

- **Receipt #0** — Layer-2 v1 24h-soak PASS (verifies the prior wave's apply is stable before stacking another schema change)
- **Receipt #1** — `$vars` actual read (no Layer-2-specific vars expected to be read by W2.1a, but verify nothing regressed)
- **Receipt #3** — `bq tables.get` against `single_brain_audit.conference_ledger` (verifies the target table exists + schema reads cleanly post-Layer-2-v1)
- **Receipt #4** — `bq insertAll` to scratch dataset with the new `action_type` column (verifies the ALTER took effect + the new field name appears in the schema-fingerprint set; `ignoreUnknownValues:true` silent-drop class is the bug surface this receipt prevents)
- **Receipt #7** — downstream consumer dry-run: WF-11b-Promote + WF-13 substrate query both read `conference_ledger` and must tolerate the new column without choking. Synthetic-fire one row each.
- **Receipt #8** — RED-on-mutation 3-probe before activating W2.1b: P1 (n8n_executions for WF-11) + P2 (BQ `caio-engagements` table state) + P3 (Pinecone `caio-engagements` namespace state). ALL RED → activate; ANY non-RED → STOP and re-investigate.

The pre-flight skill emits `active/verification/preflight-receipts-WF-11-w2-1a-<YYYY-MM-DD>.json` recording each receipt's verdict. Apply only proceeds on `verdict: PASS` for all receipts.

---

## 9. Open questions deferred to apply window

These are surface-only here (not blockers for the draft); operator should resolve before the apply fires:

1. **W2.1a vs W2.1b sequencing** — split (recommended) vs bundled? Tradeoff: split = 1-day slip + cleaner STOP conditions; bundled = on-cadence + riskier validate_node surface.
2. **Fixture-injection mechanism** — clone the SA-JWT one-shot scaffold, OR write the 10 fixtures as a single synthetic-test workflow with a Switch node? Tradeoff: separate fixtures = clearer per-test attribution; switch-bundle = ~70% less workflow-author overhead.
3. **W2.1a apply via `n8n_update_partial_workflow` (per-node atomic)** vs **`n8n_update_full_workflow` (full graph)**? Tradeoff: partial = smaller per-op blast radius but 6 ops × 6 nodes; full = 1 op but the entire 46-node graph is the change surface. Recommend partial for W2.1a (safer); full for W2.1b (necessary — 6 new nodes + 6 new connections won't fit cleanly in partial-update semantics).

---

## 10. What this draft does NOT do

- Does not apply any change to live WF-11. Pure documentation artifact.
- Does not modify the meerkat plan. Phase 10 §10.11 stands as written; this draft proposes a refinement (W2.1a/b/c split) that operator can adopt or reject at apply time.
- Does not address W2.2 (`provenance` JSON + `confidence` FLOAT64 columns) — that's a separate milestone. This draft notes W2.2 dependencies for W2.1c only.
- Does not write the 10 synthetic-test fixtures as runnable n8n workflows — those are W2.1a/b/c-time deliverables; this draft just specifies their contracts.
- Does not commit the pre-apply version ID — that capture happens at apply time, not draft time.

---

## 11. Charter cell-tag attribution

- **`action_type` column itself**: `[A-Sub]` (substrate-side fact about which action category fired). Charter §1 row 3 (Action × Substrate).
- **The 9 enum values**: `[A-Sub]` for the categorical taxonomy; `[A-Lens]` would be the operator-facing query lens that aggregates by `action_type` for a per-role surface (deferred to Y-Wave-4 per tracker entry `y-wave-4-surfaces-implementation`).
- **Synthetic-test fixtures**: `[A-Sub]` × Charter §5 (Guardrail substrate) — the fixture set IS the queryable guardrail for action_type's behavior. Future contributors querying "did W2.1 ship cleanly?" read the fixture audit JSONs as the answer.

---

*End of W2.1 jsCode draft. Apply gated on G-A clearance.*
