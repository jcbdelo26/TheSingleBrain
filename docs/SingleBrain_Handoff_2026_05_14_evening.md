# Single Brain — Session Handoff (2026-05-14 evening, cross-session-coordination)

**From**: Claude Opus 4.7 session (2026-05-14 evening, ~10:53 UTC / ~18:53 PKT — G-B Layer-2 v1 empirical verification + Stage-2 slip diagnosis)
**To**: Parallel Claude Code session working on **Single Brain ingestion-layer improvements** (WF-01 / WF-02 / WF-04 / WF-05 / WF-07 / WF-11 / WF-12 ingest paths)
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (HEAD `80fb019`, +402 commits ahead of `origin/main`)
**Purpose**: Prevent schema / workflow / state-machine drift between **this session's gating-state findings** and **any ingestion-layer mutation the receiving session is about to land**

---

## 2. How to Use This Document

**Supersedes**: [docs/SingleBrain_Handoff_2026_05_14.md](SingleBrain_Handoff_2026_05_14.md) (morning snapshot, committed `5710381` at ~15:07 PKT — that handoff predates this session's G-B probe + claudex-loop choreography).

This handoff specifically targets a **concurrent parallel session** (not a future temporal session). The receiving session is working on the ingestion layers; the alignment goal is to keep their mutations from colliding with the in-flight state captured here.

### Required reads, in order

1. **THIS DOCUMENT** — read fully before any mutation.
2. [active/verification/claudex-loop-jazzy-dolphin-restore-instructions.md](../active/verification/claudex-loop-jazzy-dolphin-restore-instructions.md) — **CRITICAL**: explains why `PLAN.md` is currently NOT the Drive Blueprint manifest. Mid-flight claudex-loop state.
3. [active/verification/gb-verify-layer2v1-columns-2026-05-14.json](../active/verification/gb-verify-layer2v1-columns-2026-05-14.json) — empirical G-B verdict (commit `dac40fd`); receiving session must NOT assume Layer-2 v1 columns exist on `conference_ledger`.
4. [reports/i-ll-be-attaching-you-sequential-meerkat.md](../reports/i-ll-be-attaching-you-sequential-meerkat.md) §12.4 (lines 1759–1773) — G-A live tracker with G-B row added (commit `80fb019`).
5. [docs/SingleBrain_Handoff_2026_05_14.md](SingleBrain_Handoff_2026_05_14.md) — morning state (Wave 1 complete, Wave 2 W2.1 jsCode draft, surface-brief SQL append, WF-11 Path Z stable).
6. [CLAUDE.md](../CLAUDE.md) §"Single Brain Operations" + §"n8n MCP Gotchas" — operational invariants the receiving session must honor.

If the receiving session has read more than 6 docs to orient, **STOP and ask** — the cross-session drift surface is bigger than the doc graph admits.

---

## 3. One-Line Summary

**G-B (Layer-2 v1 apply) is empirically NOT_APPLIED on `conference_ledger` as of 2026-05-14T10:52:42Z**, Stage 2 ratification SLIPPED from Wed 2026-05-13, an active claudex loop holds `PLAN.md` hostage as scratch space (real Drive Blueprint manifest in `PLAN.md.preclaudex-bak`), and the WF-11 production schema is the **20-column Phase-1 baseline + `recording_file_id`** — any ingestion-layer change touching `conference_ledger` writes / Pinecone-namespace routing / WF-11 jsCode MUST coordinate against the gating chain in §6 below before landing.

---

## 4. Session Work

### ✅ G-B Layer-2 v1 column-presence probe — empirical verdict `NOT_APPLIED`

- **Deliverable**: [active/verification/gb-verify-layer2v1-columns-2026-05-14.json](../active/verification/gb-verify-layer2v1-columns-2026-05-14.json) (commit `dac40fd`)
- One-shot probe workflow `xqBFGZMxfBkvh4M9` cloned from `HCzIDsDc6gW9Q2AK` (Round5-BQLookup-Probe SA-JWT scaffold)
- Read-only `bigquery.readonly` scope; INFORMATION_SCHEMA.COLUMNS query against `single_brain_audit.conference_ledger` filtered on `table_name = 'conference_ledger'`
- Result: 20 columns present (Phase-1 baseline + Round-5 `recording_file_id`); **zero of 5** expected Layer-2 v1 columns (`match_method`, `match_confidence`, `alias_age_days`, `routing_alternatives`, `matched_alias_key`)
- Lifecycle: created → activated → fired via `n8n_test_workflow` MCP → deactivated. ~3.1s wall-clock total. Zero production state mutation.
- **Evidence**: exec returned 200; raw response captured in audit JSON; replay path documented (webhook `gb-verify-layer2v1-2026-05-14` on workflow `xqBFGZMxfBkvh4M9`)

### ✅ §12.4 G-A live tracker — G-B row added with cascading-impact paragraph

- **Deliverable**: [reports/i-ll-be-attaching-you-sequential-meerkat.md:1766](../reports/i-ll-be-attaching-you-sequential-meerkat.md) §12.4 (commit `80fb019`)
- Added explicit G-B status row beneath the G-A criterion (3) row; cites audit JSON
- Reframed "G-A overall status" line: criterion (1) ✅ SATISFIED / (2) on-track Fri 2026-05-15 / (3) ⏸ SLIPPED / G-B ⏸ EMPIRICALLY NOT_APPLIED
- Appended cascading-impact paragraph: G-C 120-business-hour soak gate cannot start clock; revised W2.1 first-soak-clear target ≥ Fri 2026-05-22 if Mon 2026-05-18 ratification + Thu 2026-05-21 apply path holds

### 🔬 Stage 2 ratification meeting status diagnosed (from morning session, pre-G-B-probe)

- **Deliverable**: [reports/i-ll-be-attaching-you-sequential-meerkat.md:1765](../reports/i-ll-be-attaching-you-sequential-meerkat.md) §12.4 row (3) (commit `58701a6`); [reports/head-of-operations-is-gleaming-globe.md](../reports/head-of-operations-is-gleaming-globe.md) PRE-RATIFICATION GATE row (commit `c371a0f`)
- Stage 2 ratification meeting did NOT happen Wed 2026-05-13 — zero ratification artifacts in repo as of 2026-05-14 15:03 PKT
- PRE-RATIFICATION GATE empirically closed via commit `fb598bf` + 2026-05-07 claudex Round 1+2 amendments (File B = 8 ALTERs post-amendment, strict superset of original 7)
- **Operator decision pending**: reschedule slot (Mon 2026-05-18 is alignment-plan default per §Fallback line 398)

### ⏳ Claudex loop on jazzy-dolphin feasibility plan — IN FLIGHT

- **Deliverable**: [reports/verify-and-provide-clarity-jazzy-dolphin.md](../reports/verify-and-provide-clarity-jazzy-dolphin.md) (unchanged, operator-approved input); refined output landing in `PLAN.md` mid-loop
- Restore-instructions: [active/verification/claudex-loop-jazzy-dolphin-restore-instructions.md](../active/verification/claudex-loop-jazzy-dolphin-restore-instructions.md)
- **State**: `PLAN.md.preclaudex-bak` (37,320 bytes — real Drive Blueprint manifest) preserved; `PLAN.md` (16,426 bytes pre-loop, currently ~648 ins / 261 del per `git diff --stat`) is feasibility-plan scratch space
- **CRITICAL constraint**: receiving session MUST NOT commit `PLAN.md` or delete `PLAN.md.preclaudex-bak` — that destroys the loop's state machine

---

## 5. Current State Dashboard

| Item | Status | Detail |
|------|--------|--------|
| **G-A criterion 1** (Stage 1 huddle ack) | ✅ SATISFIED | Via Deviation #9 operator-authority; 7/7 Stage-1 checkboxes flipped 2026-05-13 (commits `c5c56f4` → `a894ec7`) |
| **G-A criterion 2** (Round 5 `matched_direct` empirical fire) | ⏸ PENDING | First cumulative count probe fires Fri 2026-05-15 via `/sb-eow` Step 2.10 |
| **G-A criterion 3** (Stage 2 ratification meeting) | ⏸ SLIPPED | Meeting did not happen Wed 2026-05-13; reschedule pending operator |
| **G-B** (Layer-2 v1 apply on `conference_ledger`) | ⛔ EMPIRICALLY NOT_APPLIED | Verified 2026-05-14T10:52:42Z; 0/5 columns present; hard-gated on G-A (3) |
| **G-C** (120-business-hour soak gate) | ⏸ CANNOT START | Clock blocked on G-B; revised target ≥ Fri 2026-05-22 |
| **Wave 2 W2.1** (9-value `action_type` enum + 6 existing + 3 new BQ Build nodes) | ⏸ AT RISK | jsCode draft landed today commit `172aaa2`; calendar slips proportional to G-B slip |
| **WF-11 Path Z dedupe fix** (Node 14b) | ✅ LIVE + STABLE | Closed 2026-05-12; Deviation #8 §C5; commit `64ae3b2` |
| **`conference_ledger` schema** | ✅ LIVE — 20 cols | Phase-1 baseline + `recording_file_id` only; NO Layer-2 v1 columns yet |
| **Claudex loop (jazzy-dolphin)** | ⏳ IN FLIGHT | `PLAN.md` held as scratch; do not interfere |
| **`gitlink-claude-code-security-review-resolve`** | ⏸ DEFERRED | Tracker entry; next review 2026-05-26 |
| **Wave 1 (6/6 deliverables)** | ✅ SHIPPED | Charter v0, pre-flight gate spec/fixture/skill, Decision-Action Tracker, 4 surface briefs, 3 doc patches |

---

## 6. What's LIVE Right Now

### 6.1 — Production workflows touching ingestion layer

| Workflow | n8n ID | Active | Last touched | Notes for ingestion-layer session |
|----------|--------|--------|--------------|------------------------------------|
| WF-01 GHL Ingestion | `EZ9e4ZuLncqTLTu5` | ✅ | 2026-04-30 (errorWorkflow attach) | Stage 1b errorWorkflow pending (gated on Round 5 `matched_direct` empirical fire — see G-A criterion 2) |
| WF-02 Fathom Ingestion | `1wiNkDF4oqGdta1T` | ⛔ INACTIVE | 2026-04-08 | Not in scope; do not reactivate without alignment plan update |
| WF-04 Slack Ingestion | `RaWkhRwhtTZMbXVq` | ✅ | 2026-05-07 | Stage 2 errorWorkflow target |
| WF-05 Google Drive Ingestion | `o9FijbLbVX6XhlOI` | ✅ | 2026-04-10 | Stage 2 errorWorkflow target |
| WF-05a Drive Watch Renewal | `GRix7k2qj14flbYq` | ✅ | 2026-05-07 | — |
| WF-07 Google Calendar Ingestion | `gCsC7kluZeTg9bcL` | ✅ | 2026-04-13 | Stage 2 errorWorkflow target |
| WF-11 Meet Recording Sync | `IVkTrwmXcpuGDu6J` | ✅ | 2026-05-12 (Path Z dedupe) | **47 nodes**; Node 14b is the Path-Z metadata-only Mark-Processed write; do not remove without rollback plan |
| WF-11b Promotion Subworkflow | `90AxnfJckVb1X2Z1` | ✅ | 2026-05-08 | 18 nodes; promote/reject side of PM Review |
| WF-11b-Commands (PM Approve/Reject) | `NfLSIdqasBabiPWx` | ✅ | 2026-05-08 | Webhook receiver for Slack button-action |
| WF-12 Calendar Event Watcher | `DSp9WdWAKhxAL3gM` | ✅ | 2026-05-08 | Stage 2 errorWorkflow target; **inactive 2026-04-16 through 2026-05-08** historical — check before assuming consent injection works |
| WF-BQ-Audit-Insert | `bRGv8KZdBkSccllp` | ✅ | 2026-04-29 | BQ streaming-insert helper; receiving session MUST use this for any `conference_ledger` write per CLAUDE.md "BigQuery streaming insert ignores column DEFAULT values" |
| Error Receiver (Path D Stage 1a) | `2cAM8nV2jR2krrMN` | ✅ | 2026-04-30 | Catches uncaught throws from `errorWorkflow`-configured WFs |
| WF-08 Health Monitor | `WduPGVEaqJrPr9ee` | ⛔ INACTIVE | 2026-04-30 | DEACTIVATED on purpose — do NOT use for health inference per CLAUDE.md |

### 6.2 — Production BQ schema for `single_brain_audit.conference_ledger` (LIVE TODAY, EMPIRICAL)

20 columns, ordinal-position order (per [active/verification/gb-verify-layer2v1-columns-2026-05-14.json](../active/verification/gb-verify-layer2v1-columns-2026-05-14.json)):

`conference_id` / `processing_status` / `source_workflow` / `execution_id` / `organizer_email` / `participant_emails` / `meeting_title` / `meeting_date` / `pinecone_namespace` / `pinecone_record_ids` / `sb_category` / `sensitivity` / `sb_recording_exempt` / `sb_exempt_reason` / `discovered_at` / `last_updated_at` / `promoted_at` / `reconciliation_last_checked_at` / `reconciliation_status` / `recording_file_id`

**5 columns expected by Wave 2 W2.1 jsCode are ABSENT**: `match_method`, `match_confidence`, `alias_age_days`, `routing_alternatives`, `matched_alias_key`.

### 6.3 — Pinecone namespaces (LIVE)

- `caio-pending-review` — Path Z + matched-domain candidates awaiting promote/reject
- `caio-engagements` — promoted records (`sb_classification_source=pm_manual`)
- Both used by WF-11 Path Z + WF-11b promotion flow

### 6.4 — Active claudex loop state (DO NOT TOUCH)

- `PLAN.md` ⚠️ = feasibility-plan scratch space, NOT canonical project plan (~16 KB pre-loop, growing)
- `PLAN.md.preclaudex-bak` ⚠️ = REAL Drive Blueprint × SB Alignment manifest (37,320 bytes); restore target
- `reports/verify-and-provide-clarity-jazzy-dolphin.md` = operator-approved feasibility plan (unchanged input)
- `active/verification/claudex-loop-jazzy-dolphin-restore-instructions.md` = restore choreography (PowerShell)
- Status: `/claudex:status` will report phase; restore script runs post-`done`

### 6.5 — INGESTION-LAYER MUTATION HAZARD MAP (cross-session-specific)

Hazards where the receiving session COULD land changes that conflict with this session's state. **Each row is a "do not unilaterally do X" guard.**

| # | Hazard surface | Risk if violated | Coordination signal |
|---|----------------|------------------|---------------------|
| H1 | ALTERing `single_brain_audit.conference_ledger` | Collides with pending G-B Layer-2 v1 ALTER batch (5 columns) once G-A (3) reschedule lands. Two ALTER waves in 4 days = DDL stability hazard already flagged as T1 in meerkat §11.3. | Confirm Layer-2 v1 apply window with operator BEFORE ALTERing |
| H2 | Adding INSERT writers to `conference_ledger` | BQ streaming-insert ignores `DEFAULT` values (CLAUDE.md gotcha). Any new NOT NULL column added in Layer-2 v1 must be explicit in payload. Receiving session writing without knowing Layer-2 v1 columns are pending = silent NULL writes. | Use WF-BQ-Audit-Insert helper (`bRGv8KZdBkSccllp`) and verify column list in jsCode pre-merge |
| H3 | Mutating WF-11 Path Z flow (Nodes 14a-IF / 14b / 16) | Path Z is fragile — Node 14b is the *only* `Mark Processed` write on the metadata-only branch (Phase B fix `83a40cc` + Path Z dedupe `64ae3b2`). Adding nodes upstream / downstream can break dedupe semantics OR re-trigger 30-min cron ricochet. | Read [reports/glistening-snacking-finch.md](../reports/glistening-snacking-finch.md) before touching WF-11 nodes 14a-IF through 19 |
| H4 | Changing WF-11 Node 13a / 14a / 14b `parameters.mode` or jsCode return shape | n8n Code-node return shape is mode-dependent; `validate_node` does NOT catch mismatch (CLAUDE.md §"R3's `validate_node` has a runtime-vs-static gap"). Receiving session running R3 alone could pass a runtime-broken Code node. | Always require synthetic-fire runtime gate; Phase 0.5 live-mode probe pattern from Path Z plan is canonical |
| H5 | Touching Pinecone namespaces `caio-pending-review` / `caio-engagements` records | RED-on-mutation 3-probe gate (memory `feedback_red_on_mutation_preflight.md`) applies BEFORE any corrective writes. Receiving session running unrelated ingest could create new pending records that interfere with promoted-state inference. | Run 3-probe gate; ALL THREE RED → proceed; ANY shows completed action → STOP |
| H6 | Activating WF-08 Health Monitor | Has known enumeration bug; explicitly DEACTIVATED 2026-04-30. Re-activating breaks the "Error Receiver is canonical surface" invariant. | Do not reactivate WF-08 |
| H7 | Editing `PLAN.md` | Currently feasibility-plan scratch space for active claudex loop. Committing it = destroys loop state machine. | Read [active/verification/claudex-loop-jazzy-dolphin-restore-instructions.md](../active/verification/claudex-loop-jazzy-dolphin-restore-instructions.md); use `reports/verify-and-provide-clarity-jazzy-dolphin.md` as the operator-blessed feasibility-plan path |
| H8 | Deleting `PLAN.md.preclaudex-bak` | Loses the real Drive Blueprint × SB Alignment manifest (37,320 bytes). | Move-Item after `/claudex:status` shows `done`, never `Remove-Item` |
| H9 | Adding new BQ-write workflow without `errorWorkflow` configured | Health-monitoring ground truth = `errorWorkflow` + Error Receiver `2cAM8nV2jR2krrMN`. Workflow without errorWorkflow = silent failures. | Every new ingestion workflow gets `settings.errorWorkflow = "2cAM8nV2jR2krrMN"` |
| H10 | Modifying `domain_alias` or `client_folder_registry` rows | Round 5 domain-key canonicalization depends on these registries; matched_direct fires depend on registry state. | Coordinate via tracker; not changeable without G-A criterion 2 closure context |
| H11 | Granting new DWD scopes | CAIO DWD grant list is narrow (CLAUDE.md). Requesting unlisted scope returns 401 at token exchange. | Confirm scope is in granted list (`admin.directory.user.readonly` / `calendar*` / `meetings.space.*` / `cloud-platform` / `openid` / `userinfo.email` / `drive`); BQ uses SA-IAM not DWD |
| H12 | Changing the `recording_file_id` column semantics | Just added 2026-04-17 backfill; WF-11 Path Z dedupe relies on it. Any rename / re-typing breaks Path Z + Phase 2 propagation work. | Coordinate; existing column is `STRING NULLABLE` |

---

## 7. Receiving Session: What NOT to Do (and What's Safe)

This section replaces the canonical "next session focus" because the receiving session has their OWN focus (ingestion layers). The alignment goal is **safe parallel work**.

### 7.1 — Safe ingestion-layer work that does NOT conflict

These can land without coordinating with this session's gating chain:

1. **WF-04 Slack Ingestion** improvements (adding new channel allowlist, refining message-shape parsing) — provided no `conference_ledger` schema change
2. **WF-05 Google Drive Ingestion** improvements (new MIME type handling, recovery probes) — provided no DWD scope change
3. **WF-07 Google Calendar Ingestion** improvements (additional event-class filtering, new fields read from event object) — provided no `pinecone_namespace` route change
4. **Stage 2 errorWorkflow attach** for WF-04 / WF-05 / WF-07 / WF-12 — explicitly scheduled, see CLAUDE.md "Stage 2 (WF-04, WF-05, WF-07, WF-12) targets May 3–4." This is overdue + safe.
5. **WF-12 Calendar Event Watcher** reactivation work (was inactive 2026-04-16 → 2026-05-08; verify current state before assuming live) — separate from WF-11

### 7.2 — Work that MUST coordinate with this session FIRST (via operator or via tracker entry)

1. Any `conference_ledger` schema change (H1, H2)
2. Any WF-11 Node 13a / 14a / 14b / 14a-IF / 16 / 18b mutation (H3, H4)
3. Any Pinecone namespace corrective write (H5)
4. Any new ingestion path that writes to `conference_ledger` without going through `WF-BQ-Audit-Insert` (H2, H9)
5. Re-introducing Layer-2 v1 columns into jsCode read paths (H1) — Wave 2 W2.1 jsCode draft already does this; do not duplicate

### 7.3 — Verification commands the receiving session can run safely (read-only)

- `bq show single_brain_audit.conference_ledger` — but `bq` CLI is broken; use the probe pattern from this session (`xqBFGZMxfBkvh4M9` or clone the scaffold `HCzIDsDc6gW9Q2AK`)
- `mcp__n8n-direct__n8n_get_workflow id=IVkTrwmXcpuGDu6J mode=structure` — WF-11 topology snapshot
- `mcp__n8n-direct__n8n_executions workflowId=<id> limit=10` — recent execution status per workflow
- `mcp__plugin_pinecone_pinecone__describe-index-stats indexName=caio-pending-review` — current record count in PM-review queue

### 7.4 — Pre-merge checklist for any ingestion-layer PR

Before the receiving session merges to `feature/wf-11-meet-recording-sync` or rebases onto `main`:

- [ ] No file in §6.5 hazard map was touched without coordination
- [ ] No `PLAN.md` change committed (active claudex loop)
- [ ] If `conference_ledger` was written to, payload was inspected against the 20-column LIVE schema (§6.2)
- [ ] If WF-11 was edited, post-apply structural check matches expected `validConnections` count
- [ ] Per-file commit discipline followed (CLAUDE.md "Git Commit Rules")
- [ ] Updated `MEMORY.md` if a project / feedback / reference memory was created

---

## 8. Open Items Requiring Operator Attention

| Item | Owner | Effort | Blocker |
|------|-------|--------|---------|
| Stage 2 ratification meeting reschedule | askai@chiefaiofficer.com | 60 min meeting | Calendar slot; Mon 2026-05-18 default per alignment plan §Fallback line 398 |
| G-B Layer-2 v1 apply timing decision | askai@chiefaiofficer.com | Decision only | Whether to fire apply pre-ratification (override) or wait for G-A (3) closure |
| `gitlink-claude-code-security-review-resolve` decision | josh | Decision only | Pre-existing gitlink, formal submodule register vs `git rm --cached` |
| Claudex loop completion check | askai@chiefaiofficer.com | 5 min | Run `/claudex:status`; if `done`, execute restore-instructions PowerShell |

---

## 9. Session-End Roll-Up

- **Engineering**: G-B verification probe shipped, 2 commits (`dac40fd` audit JSON, `80fb019` tracker row). One-shot workflow `xqBFGZMxfBkvh4M9` created + activated + fired + deactivated in 3.1s wall-clock. Zero production state mutation.
- **Empirical findings**: 0/5 Layer-2 v1 columns on `conference_ledger`; table has exactly the 20-column Phase-1 baseline + `recording_file_id` schema.
- **Sources of truth**: §12.4 G-A live tracker now has explicit G-B row; audit JSON captures probe provenance + replay path. Morning handoff (`5710381`) superseded by this evening handoff.
- **Compliance**: probe was read-only; SA-JWT mint scope `bigquery.readonly` only; no PII surfaced in audit JSON; no operator-visible state mutation.
- **Readiness**: Wave 2 W2.1 calendar AT RISK (revised target ≥ Fri 2026-05-22 if Mon 2026-05-18 ratification + Thu 2026-05-21 apply path holds). Wave 1 remains complete and stable.

---

## 10. Next Wake-Up Action

**Next wake-up action**: Receiving ingestion-layer session reads §6.5 hazard map; if any work item touches an H1–H12 surface, posts a tracker entry to [docs/SingleBrain_DecisionActionTracker.md](SingleBrain_DecisionActionTracker.md) requesting coordination BEFORE editing — otherwise proceeds with §7.1 safe work.

---

*This handoff exists to make parallel-session work safe by surfacing this session's invisible state (G-B verdict, Stage-2 slip, claudex-loop choreography) in a single readable surface. Drift surface ≠ doc surface — every hazard in §6.5 is a place where "obviously fine" mutations would silently violate this session's invariants.*
