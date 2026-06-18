# Drive Blueprint × SB Alignment + Layer-2 v1 Execution Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Execute Wave 0 SoT sync (Drift patch + Deviation #6 + per-file commits) and Wave 1 forward motion (Round 5 status verification + File B amendment + Pinecone trace + F-7 build + V-6 probe + brief send) sequentially, surfacing dependency forks and acceptance criteria at every step so the next session can resume cold.

**Architecture:** Two strategic plans (alignment doc + Layer-2 v1 plan) are ratified contracts in `reports/`. This execution plan sits on top as tactical orchestration. Per /sb-closeout's Phase 4 Report, RECOMMENDED NEXT is Round 5 `matched_direct` status verification (Priority 1, 0 prereqs, ~5 min, highest information value). Subsequent waves branch on the Round 5 result.

**Tech Stack:** n8n MCP (`mcp__n8n-direct__*`), BigQuery via SA-JWT, Drive API via DWD impersonation, Slack DM, git, /sb-closeout/sb-eow skills.

**Source-of-truth references:**
- Alignment doc: `reports/head-of-operations-is-gleaming-globe.md` — 3 HBs + 9 follow-ons + 6 RQs + 6 Vs + 5-stage sign-off + Wave 0–10 sequencing
- Layer-2 plan: `reports/here-s-a-thread-that-streamed-wreath.md` — DRAFT, 6-column ALTER batch (becomes 7 post-amendment), 13-min apply window
- Handoff: `docs/SingleBrain_Handoff_2026_05_06.md` — current state baseline
- /sb-closeout Phase 4 Report (this session) — drift confirmations + Deviation #6 draft + per-file commit sequence

---

## Task 1: Apply Drift Patch to Implementation Plan (line 323)

**Files:**
- Modify: `docs/SingleBrain_Implementation_Plan.md:323`

- [ ] **Step 1: Apply the patch via Edit tool**

Replace the line-323 sentence with the corrected text from /sb-closeout Phase 4 Report:

```diff
- Pre-Round-5 baseline first-poll empirically verified 2026-04-29 (5 execs: 22471 / 22487 / 22502 / 22518 / 22535); 2 post-cutover schedule fires healthy (23513, 23530); empirical Node 13 routing validation pending next matched-meeting-with-recording fixture.
+ Pre-Round-5 baseline first-poll empirically verified 2026-04-29 (5 execs: 22471 / 22487 / 22502 / 22518 / 22535); 38+ post-cutover schedule fires healthy through exec 24190 (2026-04-30T16:30:34Z, last visible per handoff 2026-05-01); empirical Node 13 routing validation: `path_z_metadata_only` ✅ (exec 23591 Gould fixture) + BQ-side ✅ (probe `HCzIDsDc6gW9Q2AK` 2026-04-30); `matched_direct` enum pending induced-test (was scheduled Mon May 4; status check open per handoff 2026-05-06).
```

- [ ] **Step 2: Verify edit landed**

Run: `Grep "38+ post-cutover schedule fires" docs/SingleBrain_Implementation_Plan.md`
Expected: 1 match at line 323.

**Acceptance**: line 323 now reflects current reality (38+ fires through exec 24190); user-confirmed via "Drift Patch Confirmed" earlier.

**Failure routing**: if Edit fails due to whitespace mismatch, Read the file first to capture exact text, then retry.

---

## Task 2: Append SOP Deviation #6

**Files:**
- Modify: `docs/SingleBrain_SOP_Deviations.md` (append)

- [ ] **Step 1: Append the Deviation #6 block from /sb-closeout Phase 4 Report**

Use Write or Edit tool to append the full Deviation #6 markdown block (5 sections: SOP section being deviated from + Trigger + Override decision + Compensating controls (10 items) + Audit references). Source text in /sb-closeout Phase 4 output.

- [ ] **Step 2: Verify append landed**

Run: `Grep "^## Deviation #6" docs/SingleBrain_SOP_Deviations.md`
Expected: 1 match.

**Acceptance**: Deviation #6 appended with all 5 sections + 10 compensating controls + audit references; Deviation #5 untouched.

**Failure routing**: if user edits the draft text, re-read latest text from /sb-closeout Phase 4 before append.

---

## Task 3: Per-File Commit Sequence (Wave 0 SoT Sync Lock-In)

**Files:** All Wave 0 SoT artifacts.

Per CLAUDE.md "one file per commit" rule. Run sequentially.

- [ ] **Step 1: Commit handoff**

```bash
git add docs/SingleBrain_Handoff_2026_05_06.md
git commit -m "$(cat <<'EOF'
docs(handoff): 2026-05-06 — alignment doc shipped + drift D-1 surfaced + Wave-based sequencing

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

Expected: 1 file changed; commit SHA returned.

- [ ] **Step 2: Commit EOW patch**

```bash
git add docs/SingleBrain_EOW_2026_05_01.md
git commit -m "$(cat <<'EOF'
docs(eow): patch in-place 2026-05-06 closeout addendum (Wed; Friday regen target 2026-05-08)

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

- [ ] **Step 3: Commit Implementation Plan drift patch**

```bash
git add docs/SingleBrain_Implementation_Plan.md
git commit -m "$(cat <<'EOF'
docs(impl-plan): patch WF-11 line 323 status — 2 fires → 38+ fires (current through exec 24190)

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

- [ ] **Step 4: Commit Deviation #6**

```bash
git add docs/SingleBrain_SOP_Deviations.md
git commit -m "$(cat <<'EOF'
docs(sop-deviations): Deviation #6 — Layer-2 v1 scope expansion for F-1 archive_enforcement bundle

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

- [ ] **Step 5: Commit MEMORY updates (2 files)**

```bash
git add C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/project_drive_blueprint_alignment.md
git commit -m "$(cat <<'EOF'
memory(project): drive blueprint × SB alignment + F-1 bundling

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

NOTE: MEMORY files live OUTSIDE the repo (`C:/Users/ADMIN/.claude/...`), not under `e:/The Single Brain/`. They cannot be committed to this repo. Skip git add; the auto-memory system handles its own persistence. Note this fact and move on.

- [ ] **Step 6: Commit alignment doc**

```bash
git add reports/head-of-operations-is-gleaming-globe.md
git commit -m "$(cat <<'EOF'
docs(plan): drive blueprint × SB alignment doc — closed out via 5-layer review chain + cross-doc drift D-1

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

- [ ] **Step 7: Commit Layer-2 plan (DRAFT marker stays)**

```bash
git add reports/here-s-a-thread-that-streamed-wreath.md
git commit -m "$(cat <<'EOF'
docs(plan): Layer-2 Intelligence v1 plan — DRAFT (awaits File B amendment per drift D-1 before Stage 2 ratification)

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

- [ ] **Step 8: Commit boundary register update**

```bash
git add reports/single-brain-world-model-boundary-register.md
git commit -m "$(cat <<'EOF'
docs(plan): boundary register update — Row 2 + Row 5 cross-link to Layer-2 v1

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

- [ ] **Step 9: Commit two reports (Skills install + GPT-5.5 troubleshooting)**

```bash
git add reports/install-this-skills-and-stateless-cerf.md
git commit -m "$(cat <<'EOF'
docs(plan): install skills exploration

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"

git add reports/troubleshoot-my-gpt-5-5-codex-majestic-allen.md
git commit -m "$(cat <<'EOF'
docs(plan): GPT-5.5 codex troubleshooting

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

- [ ] **Step 10: Commit this execution plan**

```bash
git add docs/superpowers/plans/2026-05-06-drive-blueprint-alignment-execution.md
git commit -m "$(cat <<'EOF'
docs(plan): execution plan for Drive Blueprint alignment + Layer-2 v1 (Wave 0 SoT sync + Wave 1 forward motion)

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

- [ ] **Step 11: Verify commits + tree clean**

Run: `git log --oneline -12 && git status --short`
Expected: 9 new commits since `6851273`; only `.claude-code-security-review`, `.claude/claudex/`, `.vscode/extensions.json` remain in working tree (gitignored or local IDE config).

**Acceptance**: All Wave 0 SoT artifacts committed; per-file (not bundled); MEMORY files note explicitly skipped (out-of-repo path).

**Failure routing**: if a commit fails (pre-commit hook / signing), STOP and report the actual error to user before retrying. Do NOT use `--no-verify`.

---

## Task 4: Round 5 `matched_direct` Induced-Test Status Check (RECOMMENDED NEXT per /sb-closeout)

**Files:** none (read-only n8n MCP query)

This is the Priority 1 verification probe per /sb-closeout. Highest information value: result determines whether Layer-2 v1 apply path (Wave 4 ~Thu May 14) is unblocked or still gated.

- [ ] **Step 1: Query WF-11 executions since exec 24190**

Use `mcp__n8n-direct__n8n_executions` with:
- `action`: `list`
- `workflowId`: `IVkTrwmXcpuGDu6J`
- `limit`: 20

Expected: list of execs newer than 24190 (which was 2026-04-30T16:30:34Z); 6 days have passed; should be 200+ scheduled fires.

- [ ] **Step 2: Filter for matched_direct routing**

For each exec in the response, check the duration + nodeCount fingerprint of a Round 5 routing path (>4s duration AND 33+ executedNodes per handoff §Locked Decisions exec 23591 reference).

If candidate fires found, fetch each exec body and inspect Node 13's `routingReason` output field.

- [ ] **Step 3: Branch on result**

**Path A — `matched_direct` empirically observed in production:**
- Update handoff Current State Dashboard row "Round 5 enum validation: matched_direct" from ⏳ to ✅ with the observed exec ID + timestamp
- Layer-2 v1 apply path is UNBLOCKED
- Proceed to Task 5 (File B amendment) with confidence the apply window is viable

**Path B — `matched_direct` NOT observed (induced-test never fired or didn't produce the enum):**
- Route to a NEW task: design + execute the induced-test per handoff 2026-05-01 §Locked Decisions (~30 min)
- Mirror gleaming-bachman induced-test pattern (Stage 1a's `[STAGE-1A-INDUCED-TEST]` parked workflow)
- Acceptance: Node 13 exec body shows `routingReason: "matched_direct"` + `clientFolderId` matches expected registry value
- Post-test cleanup: delete the synthetic fixture from `conference_ledger` + Drive
- THEN proceed to Task 5

**Path C — observation surfaces UNEXPECTED state (e.g., production errors, scheduler down, exec history doesn't load):**
- STOP this plan
- Surface to user with concrete evidence (exec ID, error message, timestamps)
- Do NOT proceed to subsequent tasks until production state is understood

**Acceptance**: definitive answer to "Has Round 5 matched_direct landed in production yet?" with primary-key evidence (exec ID).

**Failure routing**: if n8n MCP returns auth error / timeout, retry once; if still failing, route to Path C.

---

## Task 5: File B Amendment per SB-MUST-DO #6 (Wave 1b — BLOCKS Stage 2 Ratification)

**Files:**
- Modify: `reports/here-s-a-thread-that-streamed-wreath.md` (Layer-2 plan)

This is the load-bearing prerequisite for Stage 2 ratification per /co-validate Round 2. ~45 min write-mode action. 12 sub-edits per alignment doc SB-MUST-DO #6 (a)–(l).

**Dependency**: Task 4 must produce a non-Path-C result (Round 5 status known and viable).

- [ ] **Step 1: Read Layer-2 plan in full** to anchor edit context

Read `reports/here-s-a-thread-that-streamed-wreath.md` end-to-end. Map the 5 sections to amend: Schema Additions (line 88+), top sizing/status line (line 3), In Scope, Apply Procedure (line 125+), Verification Cycle (line 368+), Manual Operator SOP (line 348+), Rollback (line 378+), 24h soak observability, Boundary register Row 5 (line 515+).

- [ ] **Step 2: Apply edit (a) — add 7th ALTER ADD COLUMN**

In §Schema Additions: add `ALTER TABLE client_folder_registry ADD COLUMN archive_enforcement TIMESTAMP DEFAULT NULL` as the 7th ALTER. Add semantics paragraph: "NULL = current behavior preserved (default OFF); populated TIMESTAMP = enforce archive-skip behavior from that date forward (Node 13 short-circuits via Path Z pattern)."

- [ ] **Step 3: Apply edit (b) — top sizing/status line**

Update File B line 3 from "post `/co-validate` Round 3 + `superpowers:code-reviewer` topology audit (3 critical correctness fixes folded in)" → append: "+ 2026-05-06 amendment per alignment-doc SB-MUST-DO #6 (F-1 archive_enforcement bundle; 7 ALTERs total — 5 conference_ledger + 1 domain_alias + 1 client_folder_registry)"

- [ ] **Step 4: Apply edit (c) — §In Scope**

Add bullet: "F-1 bundling: `archive_enforcement` column on `client_folder_registry` + Node 13 archived-row short-circuit branch + `Archive-Set-Manual` operator workflow (cloned from `Alias-Add-Manual` pattern)."

- [ ] **Step 5: Apply edits (d)–(g) — §Apply Procedure + §Verification Cycle**

In §Apply Procedure:
- T+0 schema verification: confirm 3 tables touched (was 2: `conference_ledger` + `domain_alias`; now also `client_folder_registry`)
- T+4 Node 13 jsCode patch: extend EXISTING patch with archived-row short-circuit BRANCH (one new conditional, not a separate patch)
- T+11 first-fire verification: confirm both alias-attribution AND archive routing land

In §Verification Cycle:
- Add archive-row synthetic-test fixture (ADDITIONAL alongside alias-attribution; NOT replacing): seed registry row with `archive_enforcement = NOW()`, fire WF-11, expect `routingReason: 'path_archived_skip'` + zero `files.copy` calls + Pinecone upsert + Slack PM Review DM
- Add negative-case fixture: seed row with `archive_enforcement = NULL`, expect `matched_direct` (default-OFF preserved)
- Add Pinecone-coupling pre-apply gate (per HB-2 alignment doc): trace WF-11 Pinecone payload data lineage to confirm decoupling from Drive copy artifact; block T+0 if trace fails
- Extend R3 validation coverage list: include the new column ALTER + new Node 13 branch + Archive-Set-Manual workflow

- [ ] **Step 6: Apply edit (h) — §Pre-apply snapshot**

Extend snapshot capture step to include `client_folder_registry` schema baseline (currently only `conference_ledger` + `domain_alias` are captured).

- [ ] **Step 7: Apply edit (i) — §Manual Operator SOP**

Add new subsection: `Archive-Set-Manual` workflow spec PARALLEL to `Alias-Add-Manual`. Clone the workflow pattern; swap UPDATE statement to `SET archive_enforcement = @ts WHERE domain_key = @key`. Add new SOP doc reference: `docs/SingleBrain_SOP_Archive_Setting.md` (to be created post-ratification).

- [ ] **Step 8: Apply edit (j) — §Rollback**

Extend rollback procedure to drop the 7th column: `ALTER TABLE client_folder_registry DROP COLUMN archive_enforcement`. Update rollback count text from "6 ALTERs" → "7 ALTERs". Confirm column-drop fits within the existing 5-min rollback window.

- [ ] **Step 9: Apply edit (k) — §24h soak / observability**

Add observability check: any non-NULL `archive_enforcement` rows in registry post-soak indicate operator triggered enforcement. Expected count = 0 for v1 launch (operator-driven rollout post-Phase-3).

- [ ] **Step 10: Apply edit (l) — Boundary register Row 5 refresh**

Update Row 5 amendment to reflect F-1 bundling: current Row 5 claims Layer-2 v1's scope is alias-attribution + routing-context; post-amendment also claim archive enforcement.

- [ ] **Step 11: Verify all 12 sub-edits landed**

Run greps to confirm:
- `Grep "archive_enforcement" reports/here-s-a-thread-that-streamed-wreath.md` → expect 8+ matches
- `Grep "Archive-Set-Manual" reports/here-s-a-thread-that-streamed-wreath.md` → expect 3+ matches
- `Grep "7 ALTERs\|7-column" reports/here-s-a-thread-that-streamed-wreath.md` → expect 2+ matches

- [ ] **Step 12: Commit**

```bash
git add reports/here-s-a-thread-that-streamed-wreath.md
git commit -m "$(cat <<'EOF'
docs(plan): Layer-2 v1 — F-1 archive_enforcement bundle absorbed (per alignment-doc SB-MUST-DO #6, 12-point amendment) — UNBLOCKS Stage 2 ratification

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

**Acceptance**: File B (Layer-2 plan) now describes 7-ALTER apply, 3-table scope, archive-row synthetic test fixture, Archive-Set-Manual SOP, rollback covering 7th column. Stage 2 ratification can proceed against this amended File B without ratifying a stale plan.

**Failure routing**: if any sub-edit conflicts with existing File B structure (e.g., line numbers shifted), Read the section first, adjust strings, retry. Do not silently skip a sub-task.

---

## Task 6: Pinecone-Coupling Pre-Apply Trace (Wave 1b)

**Files:** none (read-only n8n MCP query + analysis)

Per HB-2 alignment doc + drift D-1 verification gate. ~30 min. Owner: SB lead (Josh) or Claude.

**Dependency**: Task 5 step 5 (Pinecone-coupling gate added to File B's verification cycle).

- [ ] **Step 1: Pull WF-11 full snapshot**

Run `mcp__n8n-direct__n8n_get_workflow` with:
- `id`: `IVkTrwmXcpuGDu6J`
- `mode`: `full`

Capture jsCode + parameters of all 46 nodes.

- [ ] **Step 2: Identify Pinecone upsert node**

Grep the snapshot for `pinecone` (case-insensitive). Locate the node that performs the Pinecone vector upsert.

Expected: 1 Pinecone-related node (likely a Pinecone integration node or HTTP Request to Pinecone API).

- [ ] **Step 3: Trace transcript-bytes data lineage**

Inspect the Pinecone upsert node's input expressions. Specifically inspect the `text` / `transcript` / `body` field for upstream node references.

Trace backward: which upstream node produces this field's data? Is it derived from Meet's recording API (e.g., `$('Meet API: List Recordings').item.json.transcript_url`) or from a post-copy Drive artifact (e.g., `$('Files: Copy to Client Folder').item.json.id` followed by a Drive download)?

- [ ] **Step 4: PASS/FAIL classification**

**PASS criterion**: Pinecone payload's transcript bytes derive from a node UPSTREAM of `Files: Copy to Client Folder` (or whichever node performs the `files.copy`). Path Z-style skipDriveOps is safe.

**FAIL criterion**: any Pinecone payload field references the post-copy file ID, implying ingestion depends on the Drive-copy artifact existing. F-1's HB-2 design must redesign as "stub-copy to a sandbox folder" pattern instead of skipDriveOps.

- [ ] **Step 5: Document result**

If PASS: write a 1-paragraph note in `active/verification/pinecone-coupling-trace-2026-05-06.md` capturing the upstream node name + the data-lineage chain. Reference this artifact from File B's verification cycle.

If FAIL: STOP. Surface to user. Layer-2 v1's HB-2 design must be redesigned before File B amendment can proceed (re-do Task 5 with stub-copy pattern instead of Path Z reuse).

**Acceptance**: definitive PASS/FAIL determination on whether Pinecone is decoupled from Drive copy artifact, with primary-key evidence (node name + data-lineage chain).

**Failure routing**: if WF-11 snapshot fails to load, retry once; if still failing, escalate to user (could indicate n8n MCP auth issue).

---

## Task 7: F-7 Registry-MergeRefresh Build (Wave 1b — Pre-Position During Calm Window)

**Files:**
- Create: `Registry-MergeRefresh` n8n workflow (held INACTIVE)
- Create: `active/verification/f7-registry-mergerefresh-build-audit-2026-05-06.json`

Per Q4-grill = Option B + Codex #4 + verification-loop minors. Pattern reuse from `Round5-BQLookup-Probe` (`HCzIDsDc6gW9Q2AK`). ~2 hours total.

**Dependency**: none (independent of Tasks 4–6); can run in parallel.

- [ ] **Step 1: Read pattern reference**

Read `Round5-BQLookup-Probe` workflow snapshot to anchor structure. Run `mcp__n8n-direct__n8n_get_workflow` with `id: HCzIDsDc6gW9Q2AK, mode: full`.

Capture: SA-JWT mint pattern, parameterized BQ query node shape, INACTIVE state on creation.

- [ ] **Step 2: R3 pre-build validate using `validate_node` + `tools_documentation`**

Per CLAUDE.md verification discipline: validate node types and credential names against live MCP schema BEFORE building.

Use `mcp__n8n-direct__validate_node` for each node type (`n8n-nodes-base.code`, `n8n-nodes-base.httpRequest`, etc.) to confirm parameter shapes. Use `mcp__n8n-direct__tools_documentation` to confirm credential names.

- [ ] **Step 3: Build the workflow via `mcp__n8n-direct__n8n_create_workflow`**

Workflow name: `Registry-MergeRefresh`
Active: false (held INACTIVE)
Nodes:
- Manual Trigger
- SA-JWT Mint (dual-scope: `https://www.googleapis.com/auth/bigquery.dataEditor` + `https://www.googleapis.com/auth/drive`) — mint TWO tokens per Round5-BQLookup-Probe pattern
- Drive `files.get(fileId, fields='mimeType,id')` for shortcut detection — boundary normalization per Codex #5: resolve shortcut → target if `mimeType === 'application/vnd.google-apps.shortcut'`; reject if non-folder
- BQ parameterized UPDATE: `UPDATE drive_folder_id = @new_id, recovery_source = 'post_migration_refresh', recovery_at = CURRENT_TIMESTAMP() WHERE domain_key = @key` (parameterized; NEVER string-interpolate)
- Sanity check Code node returning audit JSON

Inputs schema: array of `{domain_key: string, new_drive_folder_id: string}` objects.
Modes: dry-run (returns SQL diff without executing) and apply (executes UPDATE).

- [ ] **Step 4: Dry-run validate against test fixture**

Fire workflow in dry-run mode with a test input: `[{"domain_key": "test-fixture-only.example", "new_drive_folder_id": "1xTestFolderID"}]`.

Expected output: SQL diff showing the UPDATE statement with parameterized values; no actual BQ write; no Drive `files.get` against the test ID (or graceful error since the test ID doesn't exist).

- [ ] **Step 5: Add new schema columns to `client_folder_registry` (recovery_source, recovery_at)**

These columns are referenced by F-7's UPDATE but don't yet exist on `client_folder_registry`. Two options:
- (a) Bundle into Layer-2 v1's apply window (extend File B amendment Task 5 to include 9 ALTERs not 7 — `recovery_source` + `recovery_at`)
- (b) Ship as a separate one-shot DDL workflow before F-7 fires

**Recommended**: option (b) — F-7 is recovery-only (fires rarely); decoupling its schema additions from Layer-2 v1's apply window keeps Layer-2's scope focused. F-7's columns can ship as needed.

If choosing (a): re-run Task 5 with extended ALTER count.

If choosing (b): create one-shot DDL workflow `Registry-RecoveryColumns-Add` (clone Round5-Schema-Migration pattern) — held INACTIVE until F-7's first fire.

- [ ] **Step 6: Document build audit**

Write `active/verification/f7-registry-mergerefresh-build-audit-2026-05-06.json` with: workflow ID, node count, R3 validation results, dry-run test result, schema-column decision (option a vs b).

- [ ] **Step 7: Commit handoff entry update**

Update `docs/SingleBrain_Handoff_2026_05_06.md` §What's LIVE table: add `Registry-MergeRefresh` row with workflow ID + INACTIVE status + recovery-harness purpose.

- [ ] **Step 8: Verify INACTIVE state**

Run `mcp__n8n-direct__n8n_get_workflow` with `id: <new-workflow-id>, mode: minimal`. Expected: `active: false`.

**Acceptance**: F-7 workflow exists in n8n cloud, INACTIVE, R3-validated, dry-run-tested, audit JSON written; handoff updated.

**Failure routing**: if `n8n_create_workflow` fails due to parameter shape, re-run `validate_node` and `tools_documentation` to refine; do NOT bypass R3.

---

## Task 8: V-6 Cross-Tree ACL Probe (Wave 1a Strict Gate)

**Files:**
- Create: `active/verification/v6-cross-tree-acl-probe-2026-05-06.json`

Per Mine #6 + RQ-6 alignment doc. Empirically grounds the brief's "Phase 1 doesn't touch SB" claim. ~30 min. MUST complete before Task 9 (brief send).

**Dependency**: none (can run in parallel with Tasks 5–7).

- [ ] **Step 1: Mint teams@-impersonation JWT with `drive` scope**

Reuse Round5-BQLookup-Probe pattern but with `drive` scope. Per CAIO DWD scope list (CLAUDE.md), `drive` is granted.

- [ ] **Step 2: Build probe workflow OR reuse existing harness**

Option (a): Clone Round5-BQLookup-Probe; replace BQ nodes with Drive `files.get` nodes; iterate over the 6 folder IDs.
Option (b): Use existing DWD probe pattern from F-3 (if F-3 was built — it wasn't yet).

Recommended: option (a) — quick build (~15 min); F-3 build is a separate Stage 4 prep task.

- [ ] **Step 3: Probe each of 6 folders**

For parent + each of 5 client folders, run:
`drive.files.get(fileId, fields='id,name,parents,owners,permissions,driveId,sharingUser,mimeType')`

Folder IDs (from handoff 2026-05-01 §What's LIVE):
- Parent: `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`
- Baseplane: `1aj2PGudeZsARhSlddJeq5sXK3zWTXLyq`
- Frazerbilt: `1PyD5zNDoxQIUIRb44sht-hY09uU9cQbl`
- Gould: `146eRyf7ixMwmwkKlwfmHJgpsQjUqkwP8`
- Deb: `1Sq3n671ECaI6SFYxcgnv4NDb5JFpHoYP`
- Outback: `10FvoPtZFYWwwOEQ9y_rxfsZBuRkoDnYk`

- [ ] **Step 4: Inspect each result for cross-tree linkage**

Per folder, check for ❌ flags:
- `owners[]` containing `doctordaigle@gmail.com` → ❌ cross-tree ownership
- `parents[]` containing any folder owned by doctordaigle@ → ❌ cross-tree parent linkage
- `permissions[]` granting doctordaigle@ access (Editor/Viewer) → 🟡 ACL coupling
- `mimeType` other than `application/vnd.google-apps.folder` → ❌ unexpected (e.g., shortcut)
- `sharingUser.emailAddress === 'doctordaigle@gmail.com'` → 🟡 cross-tree share

- [ ] **Step 5: Branch on result**

**Path A (PASS, expected) — all 6 folders return ✅ teams@-only**:
- Write audit JSON: `active/verification/v6-cross-tree-acl-probe-2026-05-06.json`
- Update alignment doc Stage 0a checklist: V-6 PASS confirmed
- Proceed to Task 9 (brief send)

**Path B (FAIL) — any folder returns ❌**:
- STOP brief send
- Redraft alignment doc TL;DR to remove "Phase 1 doesn't touch SB at all" claim
- Add new HB-4 covering the cross-tree linkage with explicit gating
- Re-run /co-validate before huddle
- Surface to user with concrete evidence (folder ID + cross-tree relationship found)

- [ ] **Step 6: Document result**

Audit JSON contains: per-folder probe result, owners list, permissions list, parents list, classification (✅ / 🟡 / ❌), overall verdict.

**Acceptance**: definitive answer to "Are SB's 6 folders cross-linked to doctordaigle@'s tree?" with primary-key evidence (Drive API response per folder).

**Failure routing**: if `drive.files.get` returns 401, the DWD impersonation isn't working — investigate SA cred state; do NOT proceed.

---

## Task 9: Brief Send to Ramona (Wave 1a — Target Fri 2026-05-08)

**Files:** none (Slack DM)

Per Q8-grill = Option B (Slack DM, ~400 words, 3-min skim). **Strict gate**: Task 8 V-6 PASS.

**Dependency**: Task 8 step 5 Path A (V-6 PASS).

- [ ] **Step 1: Confirm Stage 0a strict gates landed**

- V-6 PASS: ✅ (Task 8 audit)
- Tasks 1–3 (SoT sync) committed: ✅
- Task 5 (File B amendment) optional pre-huddle but not strictly required for brief send

- [ ] **Step 2: Copy brief from alignment doc Appendix**

Source: `reports/head-of-operations-is-gleaming-globe.md` §Appendix: Pre-huddle Brief for Ramona

The brief is Slack-DM-ready with `>` quote markers preserved.

- [ ] **Step 3: Send via Slack**

User (Josh) sends from his Slack account to Ramona, DM channel. Claude does NOT auto-send (per auto-mode rule: "Post even routine messages to chat platforms or work tickets only if the user has directed you to").

If user is willing to delegate: invoke Slack MCP `mcp__claude_ai_Slack__*` tools — but require explicit user authorization first.

- [ ] **Step 4: Confirm send + log**

Update `docs/SingleBrain_Handoff_2026_05_06.md` Open Items table: change "Ramona pre-huddle prep" status from pending to "brief sent <timestamp>".

**Acceptance**: brief landed in Ramona's Slack DM; handoff updated; huddle (Mon 2026-05-11) is now stakeholder-prepped.

**Failure routing**: if user wants to edit the brief before send, route back to Task 9 step 2 with edited copy; do not auto-send.

---

## Wave 2+ Tasks (deferred to subsequent sessions)

Tasks 10+ are gated to specific stakeholder events (huddle Mon May 11, Layer-2 v1 ratification ~Wed May 13, Layer-2 v1 apply ~Thu May 14, Phase 3 archive enforcement weeks-out, teams@-tree migration months-out, post-Notion+WF-10 weeks-out). Each gets its own execution plan when its trigger fires. Refer to alignment doc §Execution Sequencing Wave 2–10 + handoff §Next Session Should Focus On for the mapping.

---

## Plan Status

**Coverage**: Tasks 1–9 cover Wave 0 (SoT sync) + Wave 1a (V-6 + brief send) + Wave 1b (File B amendment + Pinecone trace + F-7 build) per the alignment doc's §Execution Sequencing.

**Dependencies graph**:
```
Task 1 (Drift patch) ──┬─► Task 3 (commits) ─► Task 5 (File B amendment) ──┐
Task 2 (Deviation #6)──┘                                                    │
                                                                            ▼
Task 4 (Round 5 status) ──[Path A]─► Task 5 confidence ──────────► [READY for Wave 2-3]
                       ──[Path B]─► [induced-test ~30 min] ─► Task 5
                       ──[Path C]─► STOP, surface to user
                                                                            ▲
Task 6 (Pinecone trace) ──[PASS]─► Task 5 verification cycle gate ──────────┘
                       ──[FAIL]─► STOP, redesign HB-2 stub-copy
                                                                            ▲
Task 7 (F-7 build) ───────────────────────────────────────► [READY for Stage 4]
                                                                            ▲
Task 8 (V-6 probe) ──[PASS]─► Task 9 (brief send Fri May 8) ────────────────┘
                  ──[FAIL]─► STOP, redraft TL;DR + HB-4
```

**Critical path**: Task 1 → Task 3 commit sequence → Task 4 Round 5 status → Task 5 File B amendment → Stage 2 ratification (Wed May 13) → Layer-2 v1 apply (Thu May 14).

**Parallel paths**: Tasks 6, 7, 8 can run independently in parallel with Tasks 4–5; Task 8 gates Task 9.

**Blockers visible to monitor**:
- Round 5 induced-test never fired (Task 4 Path B) — adds ~30 min
- Pinecone coupled to Drive copy (Task 6 FAIL) — adds redesign of HB-2 + Task 5 re-do
- Cross-tree ACL discovered (Task 8 Path B) — adds redraft of alignment doc TL;DR + new HB-4
