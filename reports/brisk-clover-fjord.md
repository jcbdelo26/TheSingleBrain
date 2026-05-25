# Apply-Plan #1 — BQ DDL: `conference_transcripts_quarantine` + `conference_doc_reachability_audit`

**Slug**: `brisk-clover-fjord` (apply-plan series #1 of 3 for verbatim-substrate-pivot Wave A apply)
**Status**: pre-stage (drafted, claudex-loop pending)
**Branch**: `feature/wf-11-meet-recording-sync`
**Authorization**: SOP Deviation #11 (verbatim-pivot, 2026-05-24) + ADR-0002 (substrate owns verbatim, Drive ephemeral)
**Sibling apply-plans**: TBD slug — U7 X1-X7 splice into WF-11; TBD slug — U9 backfill workflow build

---

## §0 — One-line summary

Apply two additive BQ DDLs (`conference_transcripts_quarantine` + `conference_doc_reachability_audit`) into `caio-engagements` via SA-JWT one-shot workflow pattern. Lowest-blast-radius slice of the Wave A apply sequence. Both tables are **net-new + additive**; no schema mutations to existing tables; no row writes; no n8n workflow changes outside the one-shot SA-JWT apply workflow itself.

---

## §1 — Scope

### In-scope

- **DDL-1**: `caio-engagements.conference_transcripts_quarantine` — schema per [reports/wf-verbatim-backfill-workflow-spec.md §4](wf-verbatim-backfill-workflow-spec.md) (U9 spec)
- **DDL-2**: `caio-engagements.conference_doc_reachability_audit` — schema per [reports/wf-verbatim-backfill-workflow-spec.md §9 lines 199–218](wf-verbatim-backfill-workflow-spec.md) (U9 spec, "Reachability State Machine" section)
- Apply mechanism: SA-JWT one-shot workflow pattern, cloning scaffold `9HBb8qpLat1hdVnL` (P2-DDL-Apply, INACTIVE) per established pattern (MEMORY: `feedback_sa_jwt_oneshot_workflow_pattern.md` validated 2026-04-29 via 3 CREATE TABLE in 1.95s, exec 22714)
- Pre-apply receipts: `sb-preflight-receipts` skill fires against `verbatim-pivot-seed.json` fixture (path `active/verification/fixtures/verbatim-pivot-seed.json`, committed `9000c4b` 2026-05-24)
- Post-apply receipts: `tables.get` confirmation per BQ table, plus row-count == 0 assertion (tables should be created empty)

### Out-of-scope (deferred to apply-plans #2 and #3)

- U7 X1-X7 splice into WF-11 (apply-plan #2 — additive nodes; depends on `conference_transcripts` table + `client_scope_assignments` table already-applied 2026-05-24 per Tracker #21)
- U9 backfill workflow build (apply-plan #3 — clones SA-JWT scaffold + X1-X7 substrate nodes; depends on apply-plan #1 [tables exist] + apply-plan #2 [X1-X7 nodes exist])
- Cron-frequency adjustment for HYBRID load-balancing (out-of-scope per U9 spec §13 — "DPP discipline" stub-flagged pending substrate decision per commit `28bf627`)

---

## §2 — Apply prerequisites

Each row below MUST be satisfied at fire-time. Apply does NOT fire if any row is `⛔ BLOCKED`.

| # | Prerequisite | State at draft (2026-05-25 22:55 GMT+8) | Source-of-truth |
|---|---|---|---|
| 1 | U7 spec landed | ✅ commit `7fdcf52` | [reports/wf11-verbatim-ingest-amendment-spec.md](wf11-verbatim-ingest-amendment-spec.md) |
| 2 | U9 spec landed (substrate-corrected) | ✅ commit `28bf627` | [reports/wf-verbatim-backfill-workflow-spec.md](wf-verbatim-backfill-workflow-spec.md) |
| 3 | C5 verification fixture exists | ✅ commit `9000c4b` (2026-05-24) | `active/verification/fixtures/verbatim-pivot-seed.json` |
| 4 | ADR-0002 ratified | ✅ commit `0c46ece` (2026-05-24) | [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) |
| 5 | SOP Deviation #11 logged | ✅ commit `02bf671` (2026-05-24) | [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11 |
| 6 | Counsel deferred-release sign-off | ⛔ PENDING operator send | [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md) — carry-forward from Night 3 handoff Open Item 3 |
| 7 | `/batch` Phase 2 operator OK | ⛔ GATE OPEN | Carry-forward from Night 3 handoff Current State Dashboard |
| 8 | `sb-preflight-receipts` skill fires against fixture and returns 9/9 PASS | ⏳ TO RUN at fire-prep | [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md) |
| 9 | Apply scaffold workflow `9HBb8qpLat1hdVnL` exists + INACTIVE | ⏳ TO VERIFY at fire-prep via `n8n_get_workflow` | n8n MCP |
| 10 | Tracker row #18 (Drive ingest deferred, next-review 2026-05-26) reviewed | ⏳ TUESDAY AM | [docs/SingleBrain_DecisionActionTracker.md](../docs/SingleBrain_DecisionActionTracker.md) row #18 |

**Apply does NOT fire until rows 6 + 7 flip to ✅ AND rows 8 + 9 + 10 are verified.**

---

## §3 — Apply procedure (sequential; halt on any failure)

### Step 1 — Pre-flight receipts (skill: `sb-preflight-receipts`)

Run the 9-receipt JSON audit against `verbatim-pivot-seed.json` fixture. Emits `active/verification/preflight-receipts-brisk-clover-fjord-2026-MM-DD.json`. Halt if any receipt RED.

Per MEMORY `feedback_live_surface_receipts.md`: review chains catch ZERO of the root causes that live-surface receipts catch. Skill is mandatory not optional.

### Step 2 — Clone SA-JWT scaffold

Clone workflow `9HBb8qpLat1hdVnL` (P2-DDL-Apply, 3 nodes, INACTIVE) via n8n MCP. Rename clone: `brisk-clover-fjord-DDL-apply-YYYY-MM-DD`. Swap the DDL SQL in node 2 (SQL builder) for the 2 `CREATE TABLE` statements from U9 spec §4 + §9. Do NOT activate.

**Per ADR-0006 §Decision component 1**: `n8n_get_workflow` against the clone before any patch to verify node-count + node names match the scaffold's actual shape; do not write against a mental model of what node 2 contains.

### Step 3 — `validate_node` + `tools_documentation` R3 gate

Per MEMORY `feedback_validate_node_pre_apply.md`: live MCP schema verification against the patched SQL builder node + the SA-JWT mint node. Confirm credential name + return-array shape + op-type strings. Halt if any blocker.

### Step 4 — `validateOnly: true` dry-run

`n8n_update_partial_workflow` with `validateOnly: true` against the cloned + patched workflow. Confirm `valid: true, operationsToApply: <n>` returns. Halt if `valid: false`.

### Step 5 — Apply (activate + manual trigger + deactivate)

- Activate the clone
- Manual trigger via n8n UI or MCP `n8n_test_workflow`
- Read exec output: confirm 2 successful CREATE TABLE responses
- Deactivate immediately (clone is one-shot; never leave active)

### Step 6 — Post-apply receipts

For each of the 2 new tables:
- `bq tables.get caio-engagements.<table_name>` (via SA token) — confirm schema field count + field names + field types match U9 spec
- `bq SELECT COUNT(*) FROM caio-engagements.<table_name>` — confirm row count = 0 (tables created empty)

Halt if either confirmation fails.

### Step 7 — Working-tree audit + commit sequence (per ADR-0006-amended sb-closeout Phase 4)

Working-tree audit (run `git status --short` and fill brackets):
- `[?]` `active/verification/preflight-receipts-brisk-clover-fjord-YYYY-MM-DD.json` (from Step 1)
- `[?]` `active/verification/brisk-clover-fjord-apply-result-YYYY-MM-DD.json` (from Step 6 capture)

Per-file commit sequence (one commit per file per CLAUDE.md rule).

---

## §4 — Acceptance criteria (verifiable at exit)

This apply-plan is COMPLETE when ALL of the following are TRUE:

1. `bq SHOW TABLES caio-engagements` lists both new tables (confirmable via SA token `tables.list` HTTP call)
2. `tables.get` against each new table returns schema matching U9 spec §4 + §9 exactly (field-by-field)
3. Both new tables have `numRows: 0` (no streaming writes happened during apply)
4. Apply scaffold workflow clone is DEACTIVATED (verify via `n8n_get_workflow` `active: false`)
5. `active/verification/preflight-receipts-brisk-clover-fjord-*.json` exists and shows 9/9 PASS
6. `active/verification/brisk-clover-fjord-apply-result-*.json` exists and shows step 6 receipts JSON
7. `reports/INDEX.md` updated with row for this slug (status: `shipped`)

---

## §5 — Rollback procedure

Both tables are new + empty. Rollback = `DROP TABLE`:

```sql
DROP TABLE `caio-engagements.conference_transcripts_quarantine`;
DROP TABLE `caio-engagements.conference_doc_reachability_audit`;
```

Apply via same SA-JWT one-shot pattern (clone scaffold, swap SQL, activate + trigger + deactivate). Cost: ≤3 min from rollback-decision to tables-gone.

**Why rollback is trivially safe**: no streaming writes during apply (Step 6 receipt 3 confirms `numRows: 0`); no n8n workflows reference these tables yet (apply-plan #2 + #3 will reference them, but they haven't shipped yet); no consumer queries written. Rollback affects nothing downstream.

---

## §6 — Blast radius assessment

| Surface | Affected? | Detail |
|---|---|---|
| `caio-engagements` BQ dataset | ✅ Yes | 2 new tables created; no existing tables touched |
| WF-11 production workflow | ❌ No | This apply does not modify WF-11 |
| WF-11b-Promote | ❌ No | No modifications |
| WF-11b-Commands | ❌ No | No modifications |
| Pinecone namespaces | ❌ No | No Pinecone writes |
| Drive ACLs | ❌ No | No Drive operations |
| Slack channels | ❌ No | No Slack writes |
| Cost surface | ⚠ Minimal | 2 new empty BQ tables; storage cost ≈ $0; query cost = 0 until queried |

**Conclusion**: lowest possible blast radius for a "creates new substrate" apply. Strict superset of the Path D Stage 1a precedent (which modified a live workflow's errorWorkflow field).

---

## §7 — Known issues + risks

### KI-1: SOP-Deviation gating on `/batch` Phase 2

`/batch` Phase 2 authorization is GATE OPEN (carry-forward from Night 3 handoff). Operator must ack before fire. Phase 2 is about "apply units fire in coordinated batch" — even though this apply-plan stands alone, the gate applies because this is the first apply-unit in the verbatim-substrate-pivot Wave A sequence.

### KI-2: Counsel sign-off precedes apply

Counsel deferred-release package is PENDING send (carry-forward Open Item 3). The 2 tables this apply creates will eventually hold verbatim transcript content (via apply-plan #2 + #3 writes); counsel must sign off before the *first* substrate that will hold verbatim ships, not before each individual ship. Operator decision: is "tables created empty, no writes yet" within counsel's pre-sign-off boundary, or does even an empty-table create require sign-off first?

### KI-3: Schema-vs-spec drift surface

The U9 spec §4 schema is the source-of-truth for `conference_transcripts_quarantine` DDL. If U9 spec mutates between this apply-plan's draft and fire, the apply MUST re-read U9 spec §4 at Step 2 (substrate-truth-aware authoring, not predicted-shape per ADR-0006). Apply-plan SHA pin: U9 spec at commit `28bf627` (substrate-corrected version after tonight's phantom-ADR-0003 fix).

### KI-4: SA-JWT scaffold `9HBb8qpLat1hdVnL` mutation risk

The scaffold workflow has been INACTIVE since P2-DDL-Apply (2026-04-29, exec 22714). It is plausible the scaffold has been edited since for a different one-shot purpose. Step 2's `n8n_get_workflow` probe MUST confirm node count = 3 + node identity matches the SA-JWT mint pattern before clone proceeds.

---

## §8 — Adversarial-review queue (claudex loop)

Per operator directive "each plan should undergo into a claudex loop":

- **Round 1**: `claudex:plan` adversarial review by Codex against this PLAN.md
- **Convergence criterion**: Codex LGTM OR N round-limit hit OR explicit operator override
- **Findings disposition**: each finding gets accepted (apply to plan) / overridden-with-reason (preserve in §9 below) / deferred-to-apply-plan-#2-or-#3 (cross-reference)
- **Output destination**: review artifacts at `reviews/review-<run-id>.md` + `reviews/proposed-fixes-<run-id>.md` per claudex convention

**Pre-claudex-loop checklist** (per ADR-0006 §Decision component 1):
- ✅ U7 spec exists (commit `7fdcf52`, verified)
- ✅ U9 spec exists in substrate-corrected form (commit `28bf627`, verified)
- ✅ C5 fixture exists (commit `9000c4b`, verified)
- ✅ ADR-0002 + Deviation #11 substrate-grounded
- ⏳ ADR-0006 enforcement plumbing landed this session (commits `67439a6` / `32630ec` / `a907494`)
- ⏳ Operator acks `brisk-clover-fjord` slug + scope before claudex loop fires

---

## §9 — Codex findings disposition (populated post-claudex-loop)

[empty — to be filled per round of claudex loop]

---

## §10 — Cross-references

- **Source plan**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) (16-PR verbatim-substrate-pivot) §U9 lines 245–363
- **U7 spec**: [reports/wf11-verbatim-ingest-amendment-spec.md](wf11-verbatim-ingest-amendment-spec.md) (commit `7fdcf52`)
- **U9 spec**: [reports/wf-verbatim-backfill-workflow-spec.md](wf-verbatim-backfill-workflow-spec.md) (commit `28bf627`, substrate-corrected)
- **C5 fixture**: `active/verification/fixtures/verbatim-pivot-seed.json` (commit `9000c4b`)
- **ADR-0002 (verbatim-pivot authority)**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md)
- **ADR-0006 (registry-vs-target discipline)**: [docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md](../docs/adr/0006-loop-candidate-registry-signal-vs-target-discipline.md) — the discipline this apply-plan's §2 + §3 + §7 KI-3 self-apply
- **SOP Deviation #11**: [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) §11
- **Counsel package (pending)**: [reports/counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md](counsel-signoff-package-verbatim-substrate-pivot-2026-05-24.md)
- **SA-JWT one-shot pattern**: MEMORY `feedback_sa_jwt_oneshot_workflow_pattern.md`
- **Live-surface receipts discipline**: MEMORY `feedback_live_surface_receipts.md`
- **`validate_node` pre-apply discipline**: MEMORY `feedback_validate_node_pre_apply.md`
- **`sb-preflight-receipts` skill**: [.claude/skills/sb-preflight-receipts/SKILL.md](../.claude/skills/sb-preflight-receipts/SKILL.md)
- **Sibling apply-plans (TBD slugs)**:
  - Apply-plan #2 — U7 X1-X7 splice into WF-11 (forward-ingest)
  - Apply-plan #3 — U9 backfill workflow build (reclaim_historical mode)

---

## Provenance

- Author: Claude Opus 4.7 session, interactive (NOT `/sb-autonomous-loop` — per operator's 2026-05-25 Night G4 zoom-out directive "stop spawning loops tonight" preserved in Tracker #24 + MEMORY `feedback_g4_zoom_out_pattern.md`)
- Operator: askai@chiefaiofficer.com
- Drafted: 2026-05-25 22:55 GMT+8 (Manila)
- Branch: `feature/wf-11-meet-recording-sync` HEAD at draft = `28bf627`
- Pre-build Gate evaluation: this apply-plan does NOT propose a new primitive (apply-plans are work-orders, governed by Tracker #19/#20/#21 which already passed the Pre-build Gate for the underlying tables); thus Pre-build Gate Q1/Q2/Q3 do not gate this artifact (per CLAUDE.md ## Vocabulary "Pre-build Gate vs other disciplines" orthogonality)
- ADR-0006 self-application: every "Apply prerequisites" row + every "Cross-references" link has been existence-probed against the live tree before insertion (target-existence probe + acceptance-signal sanity-check)
