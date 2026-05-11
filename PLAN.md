# Consolidated Plan — Drive Blueprint × SB Alignment + Layer-2 v1 (2026-05-07)

> **NOTE TO REVIEWER (Codex)**: This is a CONSOLIDATED MANIFEST pointing to multiple strategic + tactical plan documents. Do NOT redraft them. Your job is adversarial review of the bundled design across all artifacts. Read them in the order listed; flag any structural flaw, gap, or contradiction.

## The Matrix (Sentra-aligned canonical organizing axis)

Every Single Brain artifact lives in one cell of a **4×2 grid**:

| | Substrate (role-neutral, ontology-agnostic) | Lens (role-specific, hot-swappable) |
|---|---|---|
| **Factual** | client_folder_registry, domain_alias, conference_id, Drive folder IDs, raw-events Pinecone namespace (future M4) | caio-engagements (substrate-pretending — domain enums make it lens), sb_category |
| **Interaction** | Fathom transcript chunks, conference_id linking, Slack ts | PM Review thread → Promote-click correlation |
| **Action** | processing_status, exec_ids, action_type enum (post Wave 2.1), no-op rows | PM Review buttons, archive_enforcement intent |
| **Context graph + reasoning** | state_transitions (post Wave 2.3), lens_decisions (post Wave 2.5), exception_registry (post Wave 2.6) | role-specific traversal patterns (CEO / manager / IC / agent surfaces) |

The matrix is the canonical organizing axis. All Wave-2 substrate decisions land in specific cells. Future contributors place new artifacts in the appropriate cell BEFORE shipping.

**Authoritative source**: `docs/SingleBrain_Substrate_Charter_v0.md` §1 (The Matrix). See `reports/i-ll-be-attaching-you-sequential-meerkat.md` §10.7 + §11.3.3 for the full 13-section Charter.

## Review focus areas (per user directive)

1. **Bundled F-1 design** — does the F-1 archive_enforcement bundle into Layer-2 v1's apply window hold under all 3 Q3-grill outcomes (auto-skip / SOP-only / dropped)? Is the feature-flag default-OFF design genuinely safe given the Codex Round 1 coupling concern?
2. **Stage 2 PRE-RATIFICATION GATE handoff between File A (alignment doc) and File B (Layer-2 plan)** — is the gate sufficient? What happens if Patricia/Ramona ratify before File B amendment? After File B amendment lands (commit fb598bf), is there any way the gate can be bypassed?
3. **7-tier dependency graph** — are dependencies correctly ordered? Any hidden circular dependencies? Any tier where a gating relationship is implicit and could break execution under stress?
4. **Critical-path correctness** — `T1.1 (V-6 fire) → T1.3 (brief send) → T3.1 (huddle) → T3.5 (Stage 2 ratification) → T4.3 (Layer-2 v1 apply) → T4.5 (24h soak) → Tier 5–6` — is anything missing? Is `T1.2 (Round 5 induced-test)` correctly placed in parallel? Are the 5 Tier-7 items it unblocks correctly identified?

## Artifacts to review (in order)

### 1. Strategic plan — Alignment doc (~750 lines)
**Path**: `reports/head-of-operations-is-gleaming-globe.md`

Key sections (in order):
- TL;DR + Lens (ID-based decoupling architectural argument)
- Locked Decisions (Q1–Q4 from grill-me)
- Cross-Document Drift section (D-1 material, D-2/D-3 cosmetic, D-4 aligned-but-evolving)
- Alignment Matrix (12 rows × SB exposure × risk × what would break it)
- Hard Blockers HB-1, HB-2, HB-3 (gated to specific phases)
- Required Coordinations (Ramona MUST NOT / SB MUST DO with item 6 = File B amendment)
- Lifecycle Analysis (Model A + GHL notes guardrail per Pkg 1)
- Follow-on Work Items F-1 through F-9
- Open Questions for Ramona RQ-1 through RQ-6
- Verification Procedure V-1 through V-6
- Sign-off Checklist (5 stages, Stage 2 PRE-RATIFICATION GATE explicit)
- Execution State Snapshot (2026-05-06 post-Wave-1b) — recently tackled + 7-tier remaining inventory (42 items)
- Appendix: Pre-huddle Brief for Ramona

Provenance: 5-layer review chain (Plan agent → 8-round /grill-me → /co-validate Round 1 → verification-loop → code-reviewer → cross-document drift cross-check → /co-validate Round 2). 18 distinct review-driven improvements over Phase 4 draft.

### 2. Strategic plan — Layer-2 v1 (AMENDED 2026-05-06 via commit fb598bf)
**Path**: `reports/here-s-a-thread-that-streamed-wreath.md`

Key amendments per alignment doc SB-MUST-DO #6 (12 sub-edits a–l):
- Schema: 7 ALTERs (5 conference_ledger + 1 domain_alias + 1 client_folder_registry — added archive_enforcement)
- Apply procedure: Node 13 archived-row short-circuit branch (extends existing patch, not new)
- Verification: archive-row synthetic-test fixture + negative-case fixture + Pinecone-coupling pre-apply gate
- Manual Operator SOP: Archive-Set-Manual workflow (clones Alias-Add-Manual)
- Rollback: 7th column drop within existing 5-min window
- Boundary register: Row 5 refresh

Original status: DRAFT post-/co-validate Round 3 + code-reviewer topology audit (3 critical correctness fixes integrated).

### 3. Tactical execution plan
**Path**: `docs/superpowers/plans/2026-05-06-drive-blueprint-alignment-execution.md`

9 tasks with explicit dependencies, acceptance criteria, failure routing. Tasks 1–4 inline (Drift patch + Deviation #6 + commits + Round 5 status check); Tasks 5–8 subagent-driven (File B amendment + Pinecone trace + F-7 build + V-6 probe build); Task 9 awaits Josh.

### 4. Verification audits (recently landed)

- `active/verification/pinecone-coupling-trace-2026-05-06.md` — PASS verdict, Node 17/18 use pre-copy fileId, F-1 HB-2 design safe (commit 1b90392)
- `active/verification/f7-registry-mergerefresh-build-audit-2026-05-06.json` — F-7 INACTIVE workflow `5BC0wNfRc8E8aypm`, 9 nodes, R3 PASS, validate_workflow 0 errors (commit 418e5b1)
- `active/verification/v6-cross-tree-acl-probe-build-audit-2026-05-06.json` — V-6 INACTIVE workflow `UcNZzzo4hYuVUsEe`, 6 nodes, R3 PASS, validate_workflow 0 errors (commit 4b25050)

### 5. SoT sync state

- `docs/SingleBrain_Handoff_2026_05_06.md` — supersedes 2026-05-01 handoff; Current State Dashboard has 5 rows that became stale post-Wave-1b (V-6 BUILT, Pinecone PASS, F-7 BUILT, File B LANDED, Round 5 Path B); SoT delta sync queued as Tier 2 T2.2
- `docs/SingleBrain_EOW_2026_05_01.md` — patched in-place with 2026-05-06 closeout addendum; Friday regen target 2026-05-08
- `docs/SingleBrain_Implementation_Plan.md` — line 323 patched (commit 462254e)
- `docs/SingleBrain_SOP_Deviations.md` — Deviation #6 appended (commit d77747b)
- `MEMORY.md` index — `project_drive_blueprint_alignment.md` entry added

## Recently tackled (2026-05-06 session, 13 commits)

| Wave | Task | Result | Primary key |
|---|---|---|---|
| Wave 0 | SoT sync (handoff + EOW patch + Implementation Plan drift fix + Deviation #6 + plan ecosystem commits) | ✅ 9 commits | `e5d3427` → `1d739f6` |
| Wave 1 | Round 5 `matched_direct` status check | Path B (induced-test never fired May 4) | n8n_executions list 27250–28286 |
| Wave 1b | File B amendment (12 sub-edits) | ✅ Stage 2 UNBLOCKED | commit `fb598bf` |
| Wave 1b | Pinecone-coupling pre-apply trace | ✅ PASS — F-1 design safe | commit `1b90392` |
| Wave 1b | F-7 Registry-MergeRefresh build | ✅ INACTIVE | workflow `5BC0wNfRc8E8aypm`, commits `418e5b1` + `61bb67c` |
| Wave 1a | V-6 Cross-Tree ACL Probe build | ✅ INACTIVE | workflow `UcNZzzo4hYuVUsEe`, commits `4b25050` + `5d1df62` |

## Pending — 42 items across 7 tiers

(See alignment doc §Execution State Snapshot for full inventory.)

- **Tier 1 (this week, user-gated)**: 3 items — V-6 fire, Round 5 induced-test fixture, brief send
- **Tier 2 (this session post-exit)**: 2 actions — claudex:plan loop (THIS REVIEW), SoT delta sync
- **Tier 3 (next week)**: 7 items — Mon May 11 huddle, Wed May 13 Layer-2 v1 ratification with PRE-GATE
- **Tier 4 (Layer-2 v1 apply + soak)**: 5 items — Thu May 14 apply, synthetic tests, 24h soak
- **Tier 5 (post-apply, within 1 week)**: 3 items — F-4 Sales SOP, F-9 manual-merge runbook, F-8 defensive expansion
- **Tier 6 (future-gated milestones)**: 9 items — Phase 3 archive enforcement, teams@-tree migration, Notion handshake
- **Tier 7 (carried from prior handoffs)**: 13 items — LIA co-sign, §25.7 comms, Pinecone Art. 17 E2E, Path D Stage 1b/2, Freshness Dashboard, Phase 2

## Adversarial review questions (Codex, focus here)

1. **F-1 bundling under failure**: If Layer-2 v1's apply rolls back at T+5 (mid-apply), what's the state of `archive_enforcement` column? Is the rollback procedure (drop 7th column) safe to run mid-apply, or does it leave registry in inconsistent state?
2. **Stage 2 PRE-RATIFICATION GATE bypass surface**: Patricia/Ramona ratification is human-gated. What prevents an accidental verbal "yes" from triggering apply against an UNAMENDED File B? Is there a programmatic check, or just procedural discipline?
3. **7-tier dependencies**: Tier 4 T4.4 (synthetic test fixtures) lists "negative-case (NULL)". Is this fixture seeded BEFORE or AFTER alias-attribution fixture? If seed order matters, is it documented?
4. **Critical-path race condition**: If Josh fires V-6 (T1.1) and Round 5 induced-test (T1.2) simultaneously, do they interact? Both probe Drive APIs against teams@'s parent folder.
5. **Plan ecosystem coherence**: Three plan docs (alignment + Layer-2 + execution) reference each other. Is there a single source of truth for "F-1 column count"? If alignment doc says 1 column and Layer-2 plan says 2 columns AFTER an unrelated amendment, how is the drift detected?
6. **Tier 7 carry-forward risk**: 13 items have been carried from prior handoffs. How long can Path D Stage 1b/2 + Freshness Dashboard + Phase 2 be deferred before the Round 5 induced-test landing makes them stale (i.e., the empirical evidence shifts)?
7. **HB-2 contingency**: If Ramona reverses Q3 to "archive is aspirational" (Outcome C, low-likelihood per grill), is the unbundling cost minor (drop 1 column from amended File B) or substantial (untangle 12 sub-edits)?
8. **Pre-huddle brief drift**: Brief in alignment doc Appendix references "3 commitments" + "5 questions". Drift section added RQ-6 (cross-tree probe). Brief still says "5 questions" — should it be "6"? Or is RQ-6 implicitly handled by V-6 PASS before brief send?

## Acceptance for LGTM

Codex returns LGTM if:
- No critical structural flaws found
- No hidden circular dependencies in 7-tier graph
- No bypass surface for Stage 2 PRE-RATIFICATION GATE
- Critical path is correctly ordered
- Plan ecosystem coherence holds (no conflicting claims across files)

If Codex finds material issues: revise the alignment doc + this PLAN.md, re-submit until LGTM or round budget (3) exhausted.

---

## Round 1 Codex Findings — Acknowledgment & Fix Plan

Round 1 grilled by Codex 2026-05-07. Findings: **2 HIGH + 5 MEDIUM + 1 LOW**. All ACCEPTED as material. Fixes documented below by destination artifact; landing happens post-loop (LGTM or 3-round exhaustion) to keep this loop focused on PLAN.md as the design contract.

### HIGH 1 — F-1 Node 13 short-circuit is topologically too late (CRITICAL CORRECTNESS BUG)

**Codex finding**: WF-11 topology places Drive `files.copy` (Node 10 — Copy to Teams Drive) UPSTREAM of Node 13 (Route to Client Folder). Placing the archive-enforcement short-circuit as a Node 13 BRANCH means the copy ALREADY HAPPENED by the time the archive check fires. Synthetic test would pass on `routingReason: 'path_archived_skip'` while still creating Drive artifacts — the worst kind of "passes-but-broken."

**Empirical confirmation**: Pinecone-coupling trace (commit `1b90392`) established Node 10 → Node 12 → Node 12b → Node 13 sequence. The amended File B (commit `fb598bf`) placed archive short-circuit at Node 13, which is too late.

**Fix (ACCEPTED)**: Move the archive-enforcement lookup to Node 8 (or Node 8b) — colocate with the EXISTING Path Z `skipDriveOps` short-circuit. Specifically:
- Extend Node 8's logic (or insert a new sub-node before Node 8b) to query `client_folder_registry` for the meeting's `domain_key` AND check `archive_enforcement` value
- If `archive_enforcement IS NOT NULL`: set `skipDriveOps: true` AND set `routingReason: 'path_archived_skip'` — this mirrors the existing External Org Path Z behavior at the SAME pre-copy short-circuit point
- Node 10 (`files.copy`) is then bypassed entirely (existing Path Z behavior); no Drive artifact is created
- Node 13 still sees the meeting in the routing flow, but receives `skipDriveOps: true` upstream and emits `path_archived_skip` for downstream PM Review DM

**Artifact updates required (post-loop)**:
- `reports/here-s-a-thread-that-streamed-wreath.md` (File B) — re-amendment of sub-edit (d): Node 13 jsCode branch → Node 8 BQ-lookup extension; commit message: `docs(plan): Layer-2 v1 — archive short-circuit moved from Node 13 to Node 8 per Codex Round 1 HIGH 1 (topology fix)`
- `reports/head-of-operations-is-gleaming-globe.md` (alignment doc) — HB-2 §"Constraint" sentence updated: "Node 13 must short-circuit" → "Node 8 must short-circuit"; HB-2 §Verification synthetic test updated to assert pre-Node-10 path (zero `files.copy` calls) NOT just post-Node-13 metadata
- `active/verification/pinecone-coupling-trace-2026-05-06.md` — footnote: trace verdict (PASS) holds for Pinecone payload independence; archive-skip pre-Node-10 placement is the ADDITIONAL correctness gate Codex caught
- `docs/superpowers/plans/2026-05-06-drive-blueprint-alignment-execution.md` — Task 5 sub-edit (d) re-spec; add Task 5b "re-amend File B with topology fix"

### HIGH 2 — Stage 2 PRE-RATIFICATION GATE has no programmatic enforcement

**Codex finding**: The gate is currently a human checklist line ("Confirm File B has been amended per SB-MUST-DO #6 BEFORE Patricia/Ramona ratify"). An accidental verbal "yes" or apply run can still proceed against an UNAMENDED or PARTIALLY-AMENDED File B.

**Fix (ACCEPTED)**: Add a pre-ratification/pre-apply gate SCRIPT or CHECKLIST ARTIFACT that programmatically verifies:
1. File B's exact commit hash (post-amendment must be `fb598bf` or later commit that includes the 12 sub-edits)
2. Grep checks: `archive_enforcement` ≥ 8 occurrences, `Archive-Set-Manual` ≥ 3 occurrences, `7 ALTERs` ≥ 2 occurrences, `path_archived_skip` ≥ 2 occurrences in File B (matches verification thresholds from Task 5 audit)
3. R3 + R7 review acceptance markers: presence of explicit ack lines in the ratification meeting notes file
4. If ANY assertion fails: gate exits non-zero AND blocks the apply runbook

**Artifact updates required (post-loop)**:
- New file: `scripts/stage2-pre-ratification-gate.sh` (bash + jq + git rev-parse) — runs all 4 assertions, exits non-zero on any fail
- `reports/head-of-operations-is-gleaming-globe.md` (alignment doc) — Stage 2 checklist updated: replace "Confirm File B amended" line with "Run `bash scripts/stage2-pre-ratification-gate.sh` and confirm exit-zero" — gates Patricia + Ramona ratification on script PASS
- `docs/superpowers/plans/2026-05-06-drive-blueprint-alignment-execution.md` — add Task 5c "build pre-ratification gate script"

### MEDIUM 1 — Round 5 `matched_direct` belongs to Tier 3 (pre-Stage-2 gate), not Tier 1 (parallel)

**Codex finding**: T4.4 archive negative-case fixture (seed `archive_enforcement = NULL`, expect `matched_direct`) requires `matched_direct` to be a known-working enum. If Round 5 induced-test never validated `matched_direct`, the negative-case fixture could fail for unrelated reasons (registry lookup itself broken vs. archive logic broken) — ambiguous failure mode that contaminates the synthetic test signal.

**Fix (ACCEPTED)**: Promote T1.2 (Round 5 induced-test fixture) from Tier-1-parallel to Tier-3 pre-Stage-2 gate. T3.5 ratification cannot proceed until T1.2 has produced empirical `matched_direct` evidence (an actual exec body with `routingReason: 'matched_direct'`).

**Artifact updates required (post-loop)**:
- `reports/head-of-operations-is-gleaming-globe.md` — §Execution State Snapshot Tier-1 table: T1.2 status note updated; Tier-3 table: add new row T3.0 "Round 5 matched_direct empirical evidence captured" gating T3.5; critical-path sequence in §Sequence Diagram updated
- `docs/superpowers/plans/2026-05-06-drive-blueprint-alignment-execution.md` — Task 4 routing updated to make Path B → induced-test → wait for empirical evidence a HARD blocker on Stage 2

### MEDIUM 2 — V-6 cross-tree probe blindspot on inbound shortcuts

**Codex finding**: V-6 reads the 6 SB target folders' metadata (`owners[]`, `parents[]`, `permissions[]`, `sharingUser`). It cannot detect a SHORTCUT in doctordaigle@'s tree whose `shortcutDetails.targetId` points at one of the 6 SB folders. Such a shortcut would mean Phase 1 migration of doctordaigle@'s tree could affect SB by side-effect (shortcut deletion/move).

**Fix (ACCEPTED)** — pick option (a) or (b):
- (a) **Extend V-6 scope**: add a reverse search step. Use `drive.files.list(q: "mimeType='application/vnd.google-apps.shortcut' and 'me' in owners")` against doctordaigle@'s impersonation (NOT teams@), then filter for shortcuts whose `shortcutDetails.targetId` ∈ {6 SB folder IDs}.
  - **Caveat**: requires DWD impersonation of `doctordaigle@gmail.com` — but per CAIO DWD scope list, `doctordaigle@gmail.com` is NOT in the granted impersonation set (it's a personal Gmail, not a Workspace user). So option (a) is INFEASIBLE without expanding DWD scope (out-of-scope).
- (b) **Narrow the V-6 claim**: explicitly state V-6 verifies "no doctordaigle@ in OUR folders' ACL/ownership" but does NOT verify "no doctordaigle@ shortcuts pointing AT our folders." This narrows the brief's "Phase 1 doesn't touch SB at all" to "Phase 1 doesn't touch SB via outbound ACL — but inbound shortcuts from doctordaigle@'s tree are a residual risk that requires manual operator verification by Ramona before Phase 1 begins."

**Recommendation**: Option (b) — narrow the claim. Cheaper, doesn't require DWD scope expansion, transparent about the residual risk. Add as RQ-7 for Ramona ("Are there any shortcuts in your doctordaigle@ tree whose target is one of SB's 6 folder IDs? If unknown, please run `drive.files.list q='mimeType:shortcut'` from your doctordaigle@ Drive UI and grep target IDs.").

**Artifact updates required (post-loop)**:
- `reports/head-of-operations-is-gleaming-globe.md` — V-6 description updated with scope note + new RQ-7 added (~7th open question for Ramona); brief Appendix updated with "5 questions" → "6 questions" (resolves LOW 1 simultaneously)
- `active/verification/v6-cross-tree-acl-probe-build-audit-2026-05-06.json` — append note: "Scope narrowed per Codex Round 1 MEDIUM 2; inbound shortcut detection deferred to Ramona via RQ-7."

### MEDIUM 3 — F-7 is built-but-not-operational

**Codex finding**: F-7 audit confirms (a) no manual UI dry-run was performed (MCP `n8n_test_workflow` doesn't support Manual Trigger), and (b) UPDATE references `recovery_source` + `recovery_at` columns that don't exist in `client_folder_registry` (deferred to first F-7 fire per option-b decision). So F-7 is built but would FAIL on first attempted fire — defeating "pre-positioned during calm window" rationale.

**Fix (ACCEPTED)** — pick one:
- (a) **Add the missing columns now**: build `Registry-RecoveryColumns-Add` DDL workflow + fire it (~5 min) + then run F-7 dry-run via UI (Josh fires manually, ~30 sec)
- (b) **Mark F-7 as built-but-not-operational**: explicitly tag F-7's audit + handoff entry with `STATUS: HARNESS-INCOMPLETE — recovery columns deferred; first-fire requires DDL run first`. Remove `recovery_source` + `recovery_at` from F-7's UPDATE until DDL lands.

**Recommendation**: Option (a) — ship the DDL + dry-run F-7. Closes the gap empirically; preserves "pre-positioned during calm" rationale. ~10 min total work; can run in Tier 2 (post-claudex) alongside SoT delta sync.

**Artifact updates required (post-loop)**:
- New n8n workflow: `Registry-RecoveryColumns-Add` (clone of `Round5-Schema-Migration` pattern, INACTIVE on creation, fire once to add 2 columns, then deactivate)
- F-7 dry-run via Josh manual UI fire — produces real audit JSON with empirical SQL diff
- `active/verification/f7-registry-mergerefresh-build-audit-2026-05-06.json` — append "STATUS: OPERATIONAL POST-DRY-RUN" with dry-run exec ID

### MEDIUM 4 — Archive synthetic fixtures lack deterministic seed/order/cleanup contract

**Codex finding**: Synthetic tests (positive: `archive_enforcement = NOW()` → `path_archived_skip`; negative: `archive_enforcement = NULL` → `matched_direct`) don't specify (a) which test domain_key to use, (b) seed order, (c) cleanup, (d) how to assert affected-row count. Missing rows or leftover values can create false confidence or false failures.

**Fix (ACCEPTED)**: Add fixture lifecycle contract to File B's §Verification Cycle:
1. **Setup**: choose a synthetic `domain_key = 'sb-test-archive.example'` (NOT a real CAIO domain; no risk of collision); pre-insert one row with `archive_enforcement = NULL` AND `drive_folder_id = '<sandbox-folder-id>'`
2. **Negative-case run (FIRST)**: fire WF-11 with a synthetic Meet meeting whose organizer email domain matches the test domain; assert `routingReason: 'matched_direct'`; assert files.copy fired (1 invocation)
3. **Positive-case setup**: UPDATE the test row to `archive_enforcement = NOW()`; assert affected-row count = 1 (sanity check)
4. **Positive-case run**: fire WF-11 again; assert `routingReason: 'path_archived_skip'`; assert ZERO files.copy invocations; assert Pinecone upsert fires; assert Slack PM Review DM lands
5. **Cleanup**: DELETE the test row from `client_folder_registry`; DELETE the test rows from `conference_ledger` (synthetic meetings); DELETE the sandbox folder + any test recordings from Drive

**Artifact updates required (post-loop)**:
- `reports/here-s-a-thread-that-streamed-wreath.md` (File B) — §Verification Cycle synthetic fixture section: add the 5-step lifecycle contract verbatim
- `docs/superpowers/plans/2026-05-06-drive-blueprint-alignment-execution.md` — add Task 5d "specify synthetic fixture lifecycle contract in File B"

### MEDIUM 5 — Rollback drops `archive_enforcement` without checking non-NULL values

**Codex finding**: File B's amended rollback procedure includes "DROP COLUMN archive_enforcement" as a step. If real archive enforcement rows have been populated by operators (post-Phase-3 rollout), dropping the column destroys archive decisions + erases evidence. Even pre-Phase-3, leftover synthetic test rows could be lost.

**Fix (ACCEPTED)**: Add pre-rollback guard query:
1. Before column drop: `SELECT COUNT(*) FROM client_folder_registry WHERE archive_enforcement IS NOT NULL`
2. If count > 0: STOP rollback; export non-NULL rows to a JSON snapshot; manually triage (real operator decisions vs. leftover synthetic); only then proceed to drop OR roll back code-only (leaving column in place)
3. If count = 0: drop is safe; proceed

**Artifact updates required (post-loop)**:
- `reports/here-s-a-thread-that-streamed-wreath.md` (File B) — §Rollback procedure: add the pre-drop guard query + JSON snapshot step + decision branch (drop vs. code-only rollback)

### LOW 1 — Brief still says "5 questions" but doc has RQ-1 through RQ-6 (and now RQ-7 per MEDIUM 2 fix)

**Codex finding**: Brief in alignment doc Appendix references "5 questions for the huddle" but the Open Questions table has 6 (RQ-1 through RQ-6). After MEDIUM 2 fix adds RQ-7, drift compounds.

**Fix (ACCEPTED)**: Update brief to "6 questions" (or "7 questions" if MEDIUM 2 RQ-7 is added) AND mark RQ-6 (cross-tree ACL) explicitly as "answered by V-6 PASS before brief send" so Ramona knows it's not asking her to do work — it's a "we already checked" signal. RQ-7 (inbound shortcuts) IS asking her for work (run a Drive UI search).

**Artifact updates required (post-loop)**:
- `reports/head-of-operations-is-gleaming-globe.md` — §Appendix brief: update question count + annotate RQ-6 as V-6-owned + add RQ-7 as Ramona-owned

---

## Changelog

### Round 2 (2026-05-07) — Security & Data-Integrity persona

**Material findings: 5 HIGH + 3 MEDIUM (8 of 8 ACCEPTED)**:

- **HIGH 1: Stage 2 gate validates docs but not LIVE WF-11 topology** — Round 1's gate script greps File B for string counts, but never fetches the live workflow JSON to assert archive branch is positioned UPSTREAM of Node 10. Doc evidence ≠ runtime evidence. **Fix**: extend `scripts/stage2-pre-ratification-gate.sh` to (a) fetch WF-11 snapshot via `n8n_get_workflow IVkTrwmXcpuGDu6J mode:full`; (b) parse node connections; (c) assert that the archive-skip branch is reachable BEFORE Node 10 (`Files: Copy to Client Folder` or equivalent); (d) fire one synthetic archived fixture in a sandbox/dry-run mode and assert zero `files.copy` invocations in the resulting exec; (e) block on any mismatch. This shifts the gate from "documentation grep" to "runtime topology assertion."

- **HIGH 2: Archive-Set-Manual lacks identity auth + audit trail + break-glass** — Anyone with n8n workflow-fire access can suppress Drive copies for any domain via Archive-Set-Manual. No identity check, no input validation beyond domain_key/ts, no immutable audit. **Fix**:
  - Identity allowlist: enforce that operator's Slack ID OR n8n user ID is in a hard-coded allowlist (Patricia, Ramona, PTO; ~3 entries) — fail closed if not
  - Input validation: `domain_key` must match canonical-domain pattern + exist in `client_folder_registry`; `ts` must be ISO-8601 timestamp OR explicit `NULL` (un-archive)
  - Append-only audit row to a NEW BQ table `archive_action_audit`: `{action_id, domain_key, action_type, archive_enforcement_old, archive_enforcement_new, operator_email, slack_thread_url, reason, applied_at}` — written BEFORE the registry UPDATE; if audit insert fails, abort UPDATE
  - Affected-row count assertion: UPDATE must affect EXACTLY 1 row; abort + roll back if 0 or >1
  - Break-glass: un-archive (`ts=NULL`) requires second approval (Slack thread reaction from a second allowlisted operator) OR explicit `--break-glass` flag with reason

- **HIGH 3: BQ doesn't enforce uniqueness on `domain_key`; duplicate rows route nondeterministically** — `client_folder_registry` and `domain_alias` are treated as unique-key tables but BigQuery doesn't enforce uniqueness. Retry-induced duplicates, bootstrap drift, or concurrent manual writes can produce nondeterministic routing (`LIMIT 1` returns arbitrary row) AND nondeterministic archive (`UPDATE WHERE domain_key=@key` mutates all matches). **Fix**:
  - Pre-apply duplicate guard query (run as part of Stage 2 gate): `SELECT domain_key, COUNT(*) FROM client_folder_registry GROUP BY domain_key HAVING COUNT(*) > 1` — if any rows returned, BLOCK Stage 2 + emit deduplication runbook
  - Same query for `domain_alias`: `SELECT alias_key, COUNT(*) ...`
  - Node 13 lookup: change from `SELECT drive_folder_id FROM client_folder_registry WHERE domain_key = @key LIMIT 1` to `SELECT drive_folder_id FROM client_folder_registry WHERE domain_key = @key` — assert exactly 1 row returned in jsCode; route to Unmatched + alert if 0 OR >1
  - All manual registry writes (Alias-Add-Manual, Archive-Set-Manual, F-7) use `MERGE` or `INSERT ... WHERE NOT EXISTS` semantics with request-id idempotency
  - Pre-apply: run a one-shot deduplication script; export duplicates; manually triage; only proceed when each `domain_key` and `alias_key` is unique

- **HIGH 4: Layer-2 apply doesn't quiesce WF-11 — concurrent schedule fires hit partial state** — WF-11 fires every 30 minutes; the 13-min apply window has a ~43% chance of overlapping with a schedule fire. Apply procedure observes "no in-flight at T=0" but doesn't prevent NEW fires during the 13 min. Mid-apply, a fire could hit partially-applied schema (NULL constraints not yet added) or mixed-version code (Node 13 patched but Node 18a not yet). **Fix** — replace current apply procedure with quiesce-locked critical section:
  1. T-1 min: Deactivate WF-11 (`n8n_update_full_workflow` with `active: false` OR API-level deactivate)
  2. T-0.5 min: Drain — wait for any in-flight execution to complete (poll `n8n_executions list` until none with `finished: false`)
  3. T+0 → T+12: Apply schema migration + jsCode patches as documented
  4. T+12: Run synthetic canary fixture (1 archived + 1 negative-case); assert PASS
  5. T+13: Reactivate WF-11 (`active: true`)
  6. Same procedure mirrored for rollback (deactivate → revert schema/code → canary → reactivate)
  - Effective apply window: 13 min → ~14 min (quiesce overhead). Trade slight schedule disruption for elimination of mid-apply race.

- **HIGH 5: F-7 recovery lacks optimistic locking + folder-parent validation** — F-7's UPDATE checks only `mimeType` of new folder ID. Doesn't verify the folder belongs to teams@'s parent (`1wrrM3...`), or has correct ACL. Doesn't include `expected_old_drive_folder_id` in WHERE clause — concurrent writes can lose updates. **Fix**:
  - Pre-update validation per row:
    - `drive.files.get(new_drive_folder_id, fields='id,parents,owners,permissions,mimeType,driveId')`
    - Assert `mimeType === 'application/vnd.google-apps.folder'` (already in spec)
    - Assert `'1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD' in parents` (parent is teams@'s `1wrrM3...`) — if migration moved parent, accept the new parent ID via input parameter `expected_parent_id`
    - Assert teams@chiefaiofficer.com in `owners[].emailAddress` OR has Editor permission
    - Assert `display_name` (from registry) appears in folder.name OR matches via configurable check
  - Optimistic locking: input requires `expected_old_drive_folder_id` per row; UPDATE WHERE clause: `WHERE domain_key = @key AND drive_folder_id = @expected_old_id` — if affected_row_count != 1, abort + roll back
  - Pre-update snapshot: query the row BEFORE update; capture in audit JSON
  - Single transaction: wrap all rows in a single BQ MERGE statement OR fail-closed if any single row's WHERE matches 0 rows (don't half-apply)

**MEDIUM findings** (3, all ACCEPTED):

- **MEDIUM 1: F-7 still HARNESS-INCOMPLETE — DDL columns deferred + dry-run never run** — Round 1 MEDIUM 3 was acknowledged but the fix is "Tier 2 work post-claudex" which still defers operational status. F-7 is meant to be ready-at-emergency; if first-fire is the emergency, you don't have time to build DDL + dry-run. **Fix**: promote `Registry-RecoveryColumns-Add` DDL + F-7 dry-run to Tier 2a (BEFORE Stage 2 ratification, NOT just before first emergency). New Tier 2 sequence: T2.0 build + fire DDL → T2.0a F-7 dry-run via Josh manual UI → T2.1 claudex loop → T2.2 SoT delta sync. If user prefers to defer, mark F-7 explicitly as `HARNESS-INCOMPLETE` in handoff §What's LIVE + alignment doc §Execution State Snapshot AND remove F-7 from Tier 1 recovery assumptions until DDL + dry-run land.

- **MEDIUM 2: Bearer tokens leak into n8n execution history via item JSON** — V-6 and F-7 mint Google access tokens inside Code nodes; n8n persists each node's output in execution data, accessible via `n8n_executions get`. If a Code node returns `{access_token: "ya29..."}` in item JSON, that bearer token is durable in execution history. **Fix**:
  - Refactor JWT-mint Code nodes to NOT expose `access_token` in returned item JSON; instead, pass via `$workflow.staticData` or in-memory `$('NodeName').item.json` reference scoped to the next consuming node (consumer reads from upstream node, doesn't propagate forward)
  - Alternative: use n8n credentials (Generic OAuth2 / API Key cred) for the HTTP Request nodes — credential references don't leak into item JSON
  - Add to PEM/token rotation runbook: V-6 + F-7 + Round5-BQLookup-Probe + Layer-2 v1's `Archive-Set-Manual` are all token-handling workflows; add to the rotation checklist
  - Disable execution data persistence for these one-shots OR scrub token fields in a final node before workflow exit
  - Add audit JSON sanitization: any output written to `active/verification/*.json` must NOT contain `access_token`, `id_token`, or PEM material — assert via grep at audit-write time

- **MEDIUM 3: Synthetic fixtures lack crash-safe cleanup across all systems** — Round 1 MEDIUM 4 specified a 5-step lifecycle but doesn't handle partial failure. If apply crashes after Drive copy + Pinecone upsert but before BQ insert, residual artifacts persist; later tests treat them as production evidence. **Fix** — add to fixture contract:
  - Every fixture run gets a unique `run_id` (UUID v4) baked into ALL touched data: `domain_key = 'sb-test-archive-{run_id}.example'`, conference_id includes run_id, Drive folder name includes run_id, Pinecone namespace tag = `synthetic-test-{run_id}`, Slack thread tagged with run_id
  - Cleanup manifest written BEFORE fixture fires: JSON file at `active/verification/fixture-{run_id}-manifest.json` listing every artifact ID that WILL be created (BQ rows by table, Drive folder ID, Pinecone vector IDs, Slack message ts)
  - Cleanup is rerunnable after partial failure: cleanup script reads manifest, deletes each artifact, tolerates "already deleted" (404 / not-found) but fails on permission-denied
  - Post-cleanup verification: re-query each artifact ID, expect not-found across BQ/Drive/Pinecone/Slack; assert zero residuals
  - Manifest-first design lets partial-failure recovery be deterministic instead of forensic

**REJECTED (0)**: None.

**Net effect Round 2**: 5 production-grade defenses added (runtime topology gate + identity/audit/break-glass for archive ops + BQ uniqueness guards + apply quiescence lock + F-7 optimistic locking) + 3 operational hardening items (F-7 DDL promoted to Tier 2a + token leakage scrub + crash-safe fixture cleanup). All material; none cosmetic.

**Cascade impact** — these findings expand the post-loop artifact updates substantially:
- New BQ table: `archive_action_audit` (~5 columns; ALTER add to Layer-2 v1 amendment, making it 8 ALTERs not 7)
- New script: `scripts/stage2-pre-ratification-gate.sh` extended with runtime topology assertion (Round 1 HIGH 2 + Round 2 HIGH 1 merged)
- New script: `scripts/dedupe-registry.sh` (one-shot pre-apply duplicate guard for both `client_folder_registry` and `domain_alias`)
- File B re-amendment: HIGH 3 unique-key guards + HIGH 4 quiesce-locked apply procedure + HIGH 5 F-7 optimistic locking (MERGE-based; expected_old folder ID; parent validation)
- Alignment doc updates: HB-2 + Stage 2 sign-off + new Tier 2a sequence + token-rotation note in compensating controls
- All token-handling workflows audited + refactored: V-6, F-7, Round5-BQLookup-Probe, Archive-Set-Manual, Alias-Add-Manual

**Round 2 verdict**: PLAN.md acknowledges all 8 findings + documents fix plans + maps cascade impact. Plan is meaningfully harder against production-failure modes than at end of Round 1. Ready for Round 3 grilling — Codex should focus on operational stress (e.g., what if the Stage 2 gate script itself has a bug? What if cleanup manifest is corrupted? What if the audit table fills up and degrades performance?).

---

### Round 1 (2026-05-07)

**ACCEPTED (8 of 8 findings — all material)**:
- HIGH 1: Move archive-enforcement short-circuit from Node 13 → Node 8 (topology fix; File B re-amendment + alignment doc HB-2 update + Pinecone trace footnote + execution plan Task 5 redo)
- HIGH 2: Add programmatic Stage 2 pre-ratification gate script (`scripts/stage2-pre-ratification-gate.sh` + alignment doc Stage 2 checklist update)
- MEDIUM 1: Promote Round 5 induced-test from Tier-1-parallel to Tier-3 pre-Stage-2 gate (alignment doc snapshot + execution plan Task 4 routing)
- MEDIUM 2: Narrow V-6 claim to outbound ACL only; add RQ-7 for Ramona on inbound shortcuts (alignment doc + V-6 audit footnote)
- MEDIUM 3: Build `Registry-RecoveryColumns-Add` DDL workflow + dry-run F-7 to make F-7 operational (Tier 2 work post-claudex)
- MEDIUM 4: Add 5-step synthetic fixture lifecycle contract to File B §Verification Cycle (deterministic seed/order/cleanup)
- MEDIUM 5: Add pre-rollback guard query (count non-NULL `archive_enforcement` rows before drop) to File B §Rollback
- LOW 1: Update brief to "6 questions" (or 7 if RQ-7 added) + annotate RQ-6 as V-6-owned

**REJECTED (0 findings)**: None.

**Net effect**: 1 architectural correctness fix (HIGH 1) + 1 new automation artifact (HIGH 2 gate script) + 5 design/contract refinements (MEDIUMs) + 1 cosmetic update (LOW 1). All updates land in 4 artifacts post-loop: File B re-amendment, alignment doc revisions (4 sections), execution plan additions (4 sub-tasks), 1 new shell script, 1 new n8n DDL workflow, 1 audit footnote.

**Round 1 verdict**: PLAN.md acknowledges all findings + documents fix plans + sources updated post-loop. Ready for Round 2 grilling — Codex should focus on whether the proposed fixes themselves introduce new gaps, and whether any cascade effects across artifacts are missed.
