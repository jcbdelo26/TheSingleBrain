# Single Brain × Ramona's Drive Organization Blueprint — Alignment Assessment

**Status**: DRAFT — pre-huddle; awaits Ramona ack on Open Questions before sign-off
**For**: Josh (founder); Ramona (Head of Ops); Patricia (PM)
**Author session**: Opus 4.7 [1m] (plan mode), grill-me Phase 3 + Plan agent Phase 2 synthesis
**Cross-references**:
- [reports/here-s-a-thread-that-streamed-wreath.md](here-s-a-thread-that-streamed-wreath.md) — Layer-2 Intelligence plan (DRAFT, gating R3 + R7 + 24h soak)
- [reports/phase1-cutover-spec-round5-amendment.md](phase1-cutover-spec-round5-amendment.md) — WF-11 Node 13 routing contract (LIVE)
- [docs/SingleBrain_Handoff_2026_05_01.md](../docs/SingleBrain_Handoff_2026_05_01.md) — current parent + 5 client folder IDs
- [reports/p2-bq-ddl-spec.md](p2-bq-ddl-spec.md) — `client_folder_registry` + `domain_alias` schemas

---

## Context

Ramona forwarded a Google Drive Organization Blueprint to Josh (8 numbered top-level folders, naming conventions, client lifecycle, Google Groups, Notion-as-front-desk, 8-week migration). Her Slack message explicitly flags that "we will have to connect with Josh to see how this will affect the SB project."

This document answers Josh's specific question: **does Ramona's blueprint affect any Ingestion or manipulation of data for Single Brain database storage?**

Short answer at the top, then lens, alignment matrix, hard blockers, coordinations, follow-ons, open questions, verification, sign-off.

---

## TL;DR

**Phase 1 of Ramona's migration (the doctordaigle@gmail.com tree) does not touch Single Brain at all** — *subject to confirming the two trees have no cross-ACL or shortcut/ownership relationships (RQ-6 / V-6 below)*. SB's Drive contract lives entirely under the teams@chiefaiofficer.com-owned parent `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`, which is a different content tree. Ingestion mechanics (Meet → Drive → Pinecone, GHL → BQ) and manipulation flows (PM Review promote, WF-13 query) are not invasively rewritten by the blueprint. The one place where ingestion *routing destination* changes is HB-2's archive flag (recordings for archived domains skip Drive copy via Path Z pattern) — but that's an SB-internal change driven by Ramona's Phase 3 archive enforcement, not a blueprint-imposed rewrite. **Ramona can run Phase 1 on her own schedule with no SB coordination beyond an FYI + one cross-tree ACL probe.**

**Future phases that fold the teams@ tree into `02_CLIENT_FULFILLMENT_B2B` require a coordination contract.** SB's automation is structurally decoupled from folder names and hierarchy (every routing decision is by `drive_folder_id`, never by name or path), so cosmetic restructuring is inert. But three specific surfaces need contractual care: (a) preserving the parent folder ID `1wrrM3...` through any move, (b) preserving teams@ Editor access post-restructure (DWD scope), (c) shipping the `archive_enforcement` flag before Phase 3 archive enforcement begins.

**Bottom line**: Ramona's blueprint and SB's automated paths are friendly co-tenants. The blueprint never reads, writes, or transforms SB's BQ tables, Pinecone namespaces, or n8n state. Coordination is operational (move-don't-recreate), not architectural.

---

## Lens: Why ID-Based Decoupling Saves Us

SB's Drive contract was built ID-first by accident-of-good-discipline. Three concrete properties make Ramona's blueprint mostly inert:

1. **WF-11 Node 13 routes by `drive_folder_id` only.** The Round 5 spec ([phase1-cutover-spec-round5-amendment.md:282-295](phase1-cutover-spec-round5-amendment.md)) parameterizes `SELECT drive_folder_id FROM client_folder_registry WHERE domain_key = @key`. Folder names are stored in `display_name` for human readability and are never used in routing logic.
2. **Drive folder IDs survive moves and renames.** Moving folder `1wrrM3...` from teams@'s root into `02_CLIENT_FULFILLMENT_B2B/Active/` preserves the ID. So does renaming. The only mutation that breaks SB is *recreating* a folder (new ID) rather than *moving* an existing one.
3. **The only hardcoded folder ID in production *routing-decision* code is the parent** `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`. Every client folder ID is resolved at runtime via BQ lookup against `client_folder_registry`. The parent ID also appears as the API destination parent in production HTTP Request URLs in at least two active workflows: WF-11's Drive copy-and-route nodes AND Registry-Bootstrap (`uGrfgBsBz7HYuDMG`)'s `files.list` scope. These are inert API-destination references, not routing logic — but they ALL must be updated post-migration if the parent is ever recreated. Verification of the full footprint (not just WF-11) is V-1's job; the documentation surfaces (~21 files) are harmless. The structural dependency on Drive layout is concentrated entirely in this single ID, but its production occurrences are 2+ workflows, not 1.

This means Ramona's blueprint is friendly to SB *by accident of how WF-11 was designed*, not by explicit coordination. The coordination contract below preserves the conditions under which that accidental friendliness holds.

---

## Locked Decisions (from 2026-05-05 grill-me)

| # | Question | Locked Answer | Implication |
|---|---|---|---|
| Q1 | Migration scope | **Both trees, eventually** | Phase 1 = doctordaigle@ only (FYI). Future Phase = teams@ tree folds into `02_CLIENT_FULFILLMENT_B2B` (coordination contract). |
| Q2 | Lifecycle model (one-folder vs two-folder) | **Assess analytically** | See §[Lifecycle Analysis](#lifecycle-analysis) below; recommended path documented. |
| Q3 | `07_ARCHIVE` enforcement | **Hard blocker — ship archive flag** | `archive_enforcement` column + Node 13 short-circuit must ship BEFORE blueprint Phase 3 (archive setup, weeks 5-6). |
| Q4 | DWD scope post-migration | **teams@ retains Editor** | No DWD pivot. Verification gate: post-migration DWD test before declaring teams@-tree migration complete. |

---

## Cross-Document Drift with Layer-2 Plan (2026-05-06 cross-check)

After the 5-layer review chain landed (Plan agent → grill-me → /co-validate → verification-loop → code-reviewer), an Explore agent cross-checked all 14 specific claims this doc makes about Layer-2 plan ([reports/here-s-a-thread-that-streamed-wreath.md](here-s-a-thread-that-streamed-wreath.md)). **File B version checked**: working-tree state as of 2026-05-06 (uncommitted DRAFT, line 3 declares "post `/co-validate` Round 3 + `superpowers:code-reviewer` topology audit"). Result: **9 ALIGNED, 1 MIS-ALIGNED, 3 PARTIAL, 0 UNKNOWN**. Re-run this cross-check if File B is edited.

| # | Drift finding | Severity | What to do |
|---|---|---|---|
| D-1 | **F-1 bundling not documented in File B** (claims 12+13) | 🔴 Material — execution-blocking | File B's apply procedure documents 6 ALTERs on `conference_ledger` + `domain_alias` only. It does NOT mention `archive_enforcement` on `client_folder_registry`, `Archive-Set-Manual` workflow, or archive-row synthetic test. Anyone applying File B verbatim today lands Layer-2 v1 WITHOUT F-1. **Amend File B before Stage 2 ratification** (see SB-MUST-DO item 6 below). Per /co-validate Round 2: this is a Layer-2-plan-authority blocker, not a blueprint-phase blocker — does NOT rise to HB-4 (the HB list is reserved for Ramona's blueprint phase gates). |
| D-2 | **Line 127 framing** (claim 4) | 🟡 Cosmetic — semantic clarity | File B line 127 says "Operator SOP ratified by Patricia + Ramona" as a pre-apply observation, not as the apply gate. The actual blocking gates are R3 + R7 + synthetic test (per File B lines 134, 368–376). This doc previously framed line 127 as "the ratification gate" — softened to "ratification ack (precondition)" inline. |
| D-3 | **Round 5 `matched_direct` empirical-fire framing** (claim 6) | 🟡 Cosmetic — overstatement | File A claims Layer-2 v1's apply is gated on Round 5's `matched_direct` empirical fire (induced-test). File B references Round 5 as a *pattern-reuse precedent* (synthetic-test pattern), not as a blocking gate. Layer-2's actual gates (R3 + R7 + synthetic) are self-contained. Wording softened to "Round 5 induced-test pattern is the precedent for Layer-2's synthetic-test design" (no longer claimed as gate). |
| D-4 | **9 other claims aligned with CURRENT File B** (intentionally superseded by D-1 once File B amended) | 🟢 Aligned-but-evolving | Current File B confirms: 6-column ALTER batch ✅, 13-min apply window ✅, R3+R7+24h soak ✅, Alias-Add-Manual ✅, 5-min rollback ✅, **no `client_folder_registry` touch ✅ (intentionally superseded by D-1's required fix — this becomes a 7-column / 3-table touch post-amendment)**, v1.5 `/add-alias` Follow-on I ✅, 3 critical /co-validate Round-3 fixes ✅, column-name + table mappings ✅, boundary register Row 2+5 amendment ✅ (will need refresh post-D-1 amendment per SB-MUST-DO #6.f). These are aligned snapshots; do not treat as permanent invariants. |

**Material risk summary**: D-1 is the only execution-blocking drift. Anyone following File B's apply procedure today lands Layer-2 v1 with 6 ALTERs not 7 — F-1 silently doesn't ship — and Phase 3 archive enforcement readiness breaks downstream. **More dangerous still**: if Patricia/Ramona ratify Layer-2 v1 in Stage 2 BEFORE File B is amended, they ratify a 6-ALTER plan and the apply lands with F-1 silently missing. **File B amendment must precede Stage 2 ratification, not just T+0.** This is a write-mode action outside this plan-mode session's scope; tracked as SB-MUST-DO item 6 + Stage 0b checklist item.

---

## Alignment Matrix

12 surfaces × SB exposure × risk classification × what would break it.

| # | Blueprint surface | SB exposure | Risk | What would break it |
|---|---|---|---|---|
| 1 | Cosmetic folder renaming | Folder IDs stable; `display_name` is human-only | 🟢 None | Nothing — SB doesn't read names |
| 2 | Folder relocation under new top-level structure | Folder IDs survive Drive moves | 🟢 None | Recreating a folder rather than moving (new ID breaks registry) |
| 3 | Phase 1: doctordaigle@ tree migration | Different content tree from SB's `1wrrM3...` parent | 🟢 None | N/A — entirely independent |
| 4 | Future: teams@ tree folds into `02_CLIENT_FULFILLMENT_B2B` | Parent + 5 client folders are SB's substrate | 🟡 Coordination | Parent ID change OR teams@ losing Editor access |
| 5 | Client lifecycle (Sales → Fulfillment → Archive, ONE folder) | `client_folder_registry` registers at first-meeting time, not at sales-stage | 🟡 Open analysis | Sales-stage folder rename mid-cycle if SB lazy-creates a *new* folder for the same client (race condition) |
| 6 | File-naming convention `[Client] - [Description] v[#]` | WF-11 Node 10 writes Meet's auto-named files | 🟢 Cosmetic | Nothing — SB doesn't read filenames |
| 7 | Google Groups for human permissions | SB uses teams@ DWD impersonation | 🟢 None | Nothing — automation path is independent of group membership |
| 8 | `07_ARCHIVE` lifecycle enforcement | `client_folder_registry` has no `archive_enforcement` flag | 🔴 Hard blocker (per Q3) | Mid-cycle archive without `archive_enforcement` set → WF-11 keeps copying new recordings into the archive-bound folder, polluting `07_ARCHIVE`. With HB-2 fixed: archived rows trigger Path Z-style skip (no Drive copy), Pinecone + Slack PM Review still fire. |
| 9 | 8-week phased migration | No SB notification mechanism for moves | 🟡 Coordination | Any silent recreate of `1wrrM3...` or its children |
| 10 | Notion as front desk (Drive folders linked from Notion DBs) | WF-10 not built; Layer-2 v1 doesn't touch Notion | 🟢 None now | Future SB ↔ Notion sync handshake undefined; not blocking blueprint |
| 11 | DWD scope post-migration | teams@ DWD impersonation must retain Drive write access on parent | 🟡 Verify (per Q4) | If teams@ loses Editor on post-migration parent, all WF-11 writes fail silently |
| 12 | Drive shortcuts vs real folders (Notion may link via shortcuts) | Registry must store target folder IDs, not shortcut IDs | 🟡 Convention + 🛡️ Defensive (per Q7-grill 7a-B) | Operator instruction: *"Always register the target folder ID, never a shortcut ID. Distinguish via `drive.files.get(fileId, fields='mimeType')` — shortcuts have `mimeType = 'application/vnd.google-apps.shortcut'`."* Defensive workflow check: Registry-Bootstrap (`uGrfgBsBz7HYuDMG`) + F-7 Registry-MergeRefresh both reject input rows whose `mimeType` resolves to shortcut (~10-min jsCode addition; pattern reuse from WF-BQ-Audit-Insert's VALID_TABLES allowlist). |

**Risk legend**: 🔴 Hard blocker (block blueprint rollout until resolved) · 🟡 Coordination (track in this doc, sign off before relevant phase) · 🟢 None (FYI only).

---

## Hard Blockers (gated to specific phases, not "before migration starts")

Per Codex review C2 — sharpening phase-gating language. Three items, each gated to a specific phase trigger:
- **HB-1**: gated to "before any teams@-tree touch" (any future phase that moves SB's parent or 5 client folders)
- **HB-2**: gated to "before Ramona's blueprint Phase 3 archive enforcement" (weeks 5-6 of her 8-week migration)
- **HB-3**: gated to "after teams@-tree touch, before WF-11 reactivation" (DWD verification post-move)

Phase 1 (doctordaigle@-tree migration) is NOT gated by any HB — those start running on their own schedule.

### HB-1: Parent folder ID `1wrrM3...` preservation (Q1 = Future Phase; Q4-grill = Option B)
- **Constraint**: Whatever migration step touches the teams@ tree must preserve the existing parent folder as a Drive entity (move, don't recreate). The 5 child client folders likewise must preserve their existing IDs.
- **Prevention rigor (primary defense)** (per Codex C1 — strengthened):
  - Written commitment from Ramona's migration team: "Use Drive Move (preserves IDs), not Copy + Delete-original" before any teams@-tree touch
  - **One-folder pre-flight is NOT just `files.get`**: migrate ONE child folder via the EXACT migration mechanism Ramona's team will use, then run a full WF-11 synthetic copy + Pinecone ingestion + Slack PM Review fire against that folder. `files.create/delete` alone is too weak — it can pass while ACL/Shared-Drive boundary changes silently break ingestion. Only after the full ingestion synthetic passes, bulk-migrate the remaining 4 + parent.
  - **Why stronger pre-flight**: Drive moves across My-Drive ↔ Shared-Drive boundaries, ownership boundaries, or Group-permission regimes can change *effective access* even when folder IDs survive. SB's WF-11 may write a recording to a folder ID that survives the move but whose ACL no longer permits teams@ to read back, breaking downstream Pinecone ingestion silently.
- **Verification**: Post-move full WF-11 synthetic against the moved child folder must show: `routingReason: matched_direct` (or expected enum), `files.copy` succeeds with 200, Pinecone upsert fires with downstream-readable Drive context, Slack PM Review DM lands. Same for all 5 client IDs in [Handoff §What's LIVE](../docs/SingleBrain_Handoff_2026_05_01.md). `files.get` returning 200 alone is necessary-not-sufficient.
- **Mitigation if violated** (per Q4-grill = Option B + Codex #4 — corrected; verification-loop Major #2 — column name fixed): Fire **F-7 Registry-MergeRefresh** one-shot workflow (built ahead of time, held INACTIVE as recovery harness — see Follow-on Work Items). Inputs: array of `{domain_key, new_drive_folder_id}`. **Behavior**: per-row idempotent `UPDATE drive_folder_id = @new_id, recovery_source = 'post_migration_refresh', recovery_at = CURRENT_TIMESTAMP() WHERE domain_key = @key` with transaction semantics + dry-run diff output. **Preserves** (by virtue of not being touched in the SET clause): `created_at`, `last_routed_at`, `archive_enforcement` (post-HB-2), `merged_from_legacy_folder_ids`, `bootstrap_source`, `display_name`. The "Preserves" list is informational, not a `SELECT … INSERT` round-trip. **Why UPDATE not DELETE+INSERT** (per Codex review): DELETE+INSERT loses registry history, creates audit-trail gaps, and risks race conditions with concurrent Node 13 reads. UPDATE keyed on `domain_key` is idempotent, transaction-safe, and preserves lineage. Adds new column to track recovery: `recovery_source STRING NULL` (default NULL; set to `'post_migration_refresh'` only when F-7 fires). Estimated recovery: ~15 min once new folder IDs are captured (5 folders × `files.get` ≈ 2 min + 1 dry-run diff + 1 UPDATE apply + 1 sanity-check Node 13 fire). **Historical note**: the original "30-min Registry-Bootstrap re-fire" was empirically wrong — Registry-Bootstrap is INSERT-only and would silently create duplicate rows on a re-fire against existing domain_keys.

### HB-2: `archive_enforcement` flag on `client_folder_registry` (Q3 = Hard blocker; Q1-grill = Path Z-style destination; Codex #1 + #2 + Mine #3 + #5 — feature-flag merged; verification-loop Sim #2 — collapsed to single column; claudex R1 HIGH 1 — Node 8 placement fix)
- **Constraint**: Before Ramona's blueprint Phase 3 (weeks 5-6, archive setup) begins, `client_folder_registry` must gain ONE new column: `archive_enforcement TIMESTAMP NULL`. Semantics: NULL = current behavior preserved (route normally — default OFF); populated TIMESTAMP = enforce archive-skip behavior from that date forward. **Node 8 must short-circuit (extends existing Path Z `skipDriveOps` pattern at the pre-Node-10 short-circuit point)**, NOT Node 13. The single column carries BOTH the "when did this archive?" signal (the timestamp value) AND the "is enforcement active?" signal (NULL vs populated) by virtue of its semantics. New routing reason `path_archived_skip` reuses the existing Path Z metadata-only pattern (`if (data.skipDriveOps)` short-circuit per [Round 5 spec lines 216-217](phase1-cutover-spec-round5-amendment.md)). When triggered: Drive zero ops, Pinecone ingestion proceeds (subject to Pinecone-coupling verification below), Slack PM Review DM fires with reason `path_archived_skip` so Patricia can triage.
- **Why Node 8, NOT Node 13** (per claudex R1 HIGH 1): Node 13 placement is too late — Node 10 (Files: Copy to Client Folder) runs upstream of Node 13. Archive-enforcement lookup must happen at Node 8 (BQ-lookup extension) so that `skipDriveOps: true` is set BEFORE Node 10 fires, mirroring existing External Org Path Z behavior. Placing the short-circuit at Node 13 means the Drive copy already happened by the time the archive check fires — the synthetic test would pass on `routingReason` while Drive artifacts were silently created. The archive lookup colocates with Node 8's existing registry read; the short-circuit colocates with Path Z at the pre-Node-10 branch.
- **Why ONE column, not two** (per verification-loop Sim #2): Earlier 2-column draft (`archived_at` informational + `archive_enforcement` actionable) preserved an "archived but not enforced" state that the plan never surfaces a use case for. Outcome B (Ramona softens to SOP-only) is better expressed by leaving the column NULL entirely and tracking archive state externally (in GHL contact status or future Notion DB). Single column eliminates the V-3 / brief inconsistency the verification-loop reviewer caught, drops F-1's column count from 8 back to 7 (Layer-2's 6 + 1), and matches the brief's "~1 column" claim natively.
- **Why feature-flag default-OFF design** (per Codex #2): Codex pushed back on bundling F-1 into Layer-2 v1 because it couples ops migration to a gated intelligence release. User locked Q2 = Option B (bundle), so the design honors the bundle BUT defaults the new behavior OFF: column-level migration ships with Layer-2 v1's apply window, but archive-skip behavior only fires when an operator explicitly populates `archive_enforcement = NOW()` per row. This eliminates Codex's coupling concern (Layer-2 v1 doesn't ship behavioral change; just an inert column).
- **Pinecone-coupling verification gate (per Codex #1 — pre-apply, hardened per verification-loop Major #4)**: BEFORE F-1 ships in Layer-2 v1's bundle, trace WF-11's actual Pinecone ingestion path to confirm Pinecone upsert is decoupled from the Drive-copy artifact.
  - **Owner**: SB lead (Josh, or Josh-assigned dev). Time budget: ~30 min.
  - **Concrete acceptance procedure**: (a) `n8n_get_workflow IVkTrwmXcpuGDu6J mode:full` to pull WF-11 snapshot; (b) grep nodes for `pinecone` (case-insensitive) to identify the Pinecone upsert node; (c) inspect that node's input expressions and any upstream node references; (d) trace the `text` / `transcript` / `body` field's data lineage backward.
  - **PASS criterion**: the Pinecone payload's transcript bytes derive from a node UPSTREAM of `Files: Copy to Client Folder` (or whichever node performs the `files.copy`) — i.e., from Meet's recording API or pre-copy `fileId`. Path Z-style skipDriveOps is safe.
  - **FAIL criterion**: any Pinecone payload field references the post-copy file ID (e.g., `$('Files: Copy to Client Folder').item.json.id`), implying ingestion depends on the Drive-copy artifact existing.
  - **If FAIL: redesign HB-2** as "stub-copy to a sandbox folder" pattern (copy to a known-disposable folder, ingest via Pinecone, skip the move-to-client-folder step) instead of skipDriveOps.
- **Trigger spec for populating `archive_enforcement` (per Mine #5 — completeness)**: who/what sets the timestamp when an engagement archives? Default operator-driven per Layer-2 v1's manual-SOP pattern: Patricia or Ramona messages PTO in `#single-brain-ops-alerts` with `domain_key` + intended archive date; PTO runs `Archive-Set-Manual` one-shot workflow (clone of `Alias-Add-Manual` pattern, swap UPDATE statement to `SET archive_enforcement = @ts WHERE domain_key = @key`). Future v1.5 follow-on: Slack `/archive-domain` slash command (analogous to Layer-2's `/add-alias` v1.5).
- **Why Path Z-style (not Unmatched, not a new folder)**: Unmatched is for unknown domains — mixing in archived-known-domains corrupts queue semantics. A dedicated archive folder adds storage cost + a new folder ID surface for events that happen weeks-to-months apart. Path Z reuse is a ~5-line jsCode delta on top of the existing short-circuit, zero new Drive surface, and Patricia already understands the Path Z queue from Round 5.
- **Sequencing**: F-1 bundles into Layer-2 Intelligence v1's existing 6-column ALTER batch (now 7-column with `archive_enforcement`). Bundling rationale per Q2-grill; safety preserved via feature-flag default-OFF per Codex #2. Layer-2 v1 ships unchanged behavior on Day 1; Phase 3 archive enforcement is the rollout vector.
- **Verification (per Codex #1 — Pinecone trace + standard synthetic; claudex R1 HIGH 1 — assert PRE-Node-10 path)**:
  1. Pre-apply: WF-11 → Pinecone path trace as gating step (above)
  2. Synthetic test (PRE-Node-10 assertion): seed a registry row with `archive_enforcement = NOW()`, fire WF-11 with a meeting whose `domain_key` matches, confirm **(a)** `routingReason = 'path_archived_skip'` in exec body, **(b)** `files.copy` count = 0 across full execution path (inspect node-execution history; zero invocations of Node 10), **(c)** Pinecone upsert fires correctly with downstream-readable transcript context, **(d)** Slack PM Review DM lands. The PRE-Node-10 zero-`files.copy` check is the load-bearing acceptance criterion — without it, the synthetic could pass on `routingReason` while Drive artifacts were silently created.
  3. Negative-case synthetic: seed a row with `archive_enforcement = NULL` — confirm normal `matched_direct` routing fires (default-OFF behavior preserved)
- **Layer-2 rollback contract validation (per Mine #10)**: Before F-1 apply, confirm Layer-2 v1's existing rollback procedure handles the 1-column extension. Acceptance: rollback dry-run cleanly drops `archive_enforcement` without affecting Layer-2's other 6 columns; rollback time stays within Layer-2's documented ~5-minute window.
- **Huddle contingency simplified** (per Q5-grill + feature-flag merge): the feature-flag design natively handles all three Q3 outcomes:
  - **Outcome A** (Ramona confirms hard rule): operator-driven `archive_enforcement = NOW()` rollout per domain at Phase 3 start
  - **Outcome B** (soften to SOP-only): operator never populates `archive_enforcement`; archive state tracked externally (GHL or Notion)
  - **Outcome C** (drop entirely, low-likelihood): column ships as inert capacity; never populated; revisited when archive enforcement becomes a hard rule
  All three outcomes share the same F-1 ship. No design re-derivation needed mid-huddle.

### HB-3: DWD Editor verification post-migration (Q4 = teams@ retains)
- **Constraint**: After any migration step that touches teams@'s ownership chain on `1wrrM3...`, run a DWD scope test confirming teams@ DWD impersonation still has write access.
- **Verification**: Re-run the proven Round5-BQLookup-Probe pattern but for Drive — mint a teams@-impersonation JWT with `drive` scope, attempt `files.create(parent=1wrrM3...)` for a 1-byte test file, confirm 200, then `files.delete` the test file. Target: <60s round-trip. If the test fails, halt the migration and pivot.
- **Pre-condition**: This test should fire AFTER Ramona's migration team confirms the move is structurally complete but BEFORE WF-11 is reactivated against the new structure.

---

## Required Coordinations

### Ramona's team MUST NOT (during teams@-tree migration)
1. **Recreate** the parent folder `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` or any of its 5 child client folders. Use Drive's *move* operation (preserves IDs); never *copy + delete original*.
2. **Replace** any of the 5 active client folders with a renamed copy. Same reason — moves preserve IDs, copies break them.
3. **Begin Phase 3 (`07_ARCHIVE` enforcement)** before HB-2 is signed off as shipped + verified.
4. **Strip teams@'s Editor access** from the parent folder under the new structure. Either teams@ retains direct Editor, or teams@ joins a Group (e.g., `caio-fulfillment`) that has Editor — but the access path must be tested with a DWD probe (HB-3) before declaring migration complete.
5. **Migrate child folders into shortcuts**. Notion linkage via shortcuts is fine; SB's registry must continue to store target folder IDs (real folders), not shortcut IDs.

### SB's team MUST DO (before Ramona's blueprint rollout reaches the relevant phase)
1. **Pre-Phase-3**: Ship HB-2 (`archive_enforcement` flag + Node 13 Path Z-style short-circuit) bundled into Layer-2 v1's existing 6-column ALTER batch (per Q2-grill = Option B locked decision).
2. **Pre-teams@-tree-touch**: Capture a fresh pre-migration snapshot of all 6 Drive folder IDs (`1wrrM3...` + 5 children) via `files.get` calls; save as `reports/pre-blueprint-migration-folder-id-snapshot.json`. This is the rollback artifact.
3. **Post-teams@-tree-touch**: Run HB-3 DWD verification probe before declaring the migration step complete. Re-fire WF-11 synthetic test (per Round 5 induced-test pattern) to confirm `routingReason: matched_direct` still fires correctly post-restructure.
4. **Update Round 5 spec** with the new parent folder path (cosmetic; for human readability) once the teams@-tree migration completes.
5. **Notify Ramona** once the registry has been audited post-migration.
6. **Amend Layer-2 plan ([reports/here-s-a-thread-that-streamed-wreath.md](here-s-a-thread-that-streamed-wreath.md)) BEFORE Stage 2 ratification (not just before T+0)** to absorb F-1 bundling per drift finding D-1. Per /co-validate Round 2 review: if Stage 2 ratification fires against an unamended File B, Patricia/Ramona ratify a stale 6-ALTER plan and the apply lands with F-1 silently missing. Owner: SB lead, write-mode session (cannot land in plan mode — File A only is editable here). Estimated File B edit time: ~45 min (expanded scope per Codex review #2).

   File B needs the following additions, grouped by section:

   **Schema + scope sections**:
   - (a) §Schema Additions — add 7th ALTER ADD COLUMN: `ALTER TABLE client_folder_registry ADD COLUMN archive_enforcement TIMESTAMP DEFAULT NULL`
   - (b) Top sizing/status line (File B line 3) — update "6 ALTERs" → "7 ALTERs (5 conference_ledger + 1 domain_alias + 1 client_folder_registry)"
   - (c) §In Scope — add "F-1 bundling: archive_enforcement column + Archive-Set-Manual workflow + Node 13 archived-row short-circuit"

   **Apply procedure + verification sections**:
   - (d) §Apply Procedure — extend the EXISTING T+4 Node 13 jsCode patch with the archived-row short-circuit BRANCH (one new conditional, not a separate patch); update T+0 schema verification step to expect 3 tables touched, not 2; update T+11 first-fire verification to confirm both alias-attribution AND archive routing land
   - (e) §Verification Cycle — add archive-row synthetic-test fixture as ADDITIONAL fixture alongside existing alias-attribution fixture (do NOT replace): seed registry row with `archive_enforcement = NOW()`, fire WF-11, expect `routingReason: 'path_archived_skip'` + zero `files.copy` + Pinecone upsert + Slack PM Review DM. Add negative-case fixture: seed row with `archive_enforcement = NULL`, expect `matched_direct` (default-OFF behavior preserved)
   - (f) §Verification Cycle — explicitly add Pinecone-coupling pre-apply gate (per HB-2 in File A): trace WF-11's Pinecone payload data lineage to confirm it derives upstream of files.copy, not from the post-copy artifact. Block T+0 if this trace fails.
   - (g) §Verification Cycle — extend R3 validation coverage list to include the new column ALTER + new Node 13 branch + Archive-Set-Manual workflow
   - (h) §Pre-apply snapshot — extend the schema descriptor capture step to include `client_folder_registry` baseline (currently only conference_ledger + domain_alias are captured)

   **SOP + post-apply sections**:
   - (i) §Manual Operator SOP — add `Archive-Set-Manual` workflow spec PARALLEL to `Alias-Add-Manual` (clone the workflow pattern; swap the UPDATE statement to `SET archive_enforcement = @ts WHERE domain_key = @key`); add new SOP doc reference: `docs/SingleBrain_SOP_Archive_Setting.md`
   - (j) §Rollback — extend rollback procedure to drop the 7th column (`ALTER TABLE client_folder_registry DROP COLUMN archive_enforcement`); update rollback count text from "6 ALTERs" → "7 ALTERs"; confirm the column-drop fits within the existing 5-min rollback window (column drops are fast — should remain within budget)
   - (k) §24h soak / observability — add observability check for the new column populated (any non-NULL `archive_enforcement` rows in registry post-soak indicate the operator triggered enforcement)

   **Cross-doc + boundary register**:
   - (l) Boundary register Rows 2 + 5 — refresh File B's existing Row 5 amendment to reflect F-1 bundling (current Row 5 amendment claims Layer-2 v1's scope is alias-attribution + routing-context only; post-amendment it must also claim archive enforcement)

---

## Lifecycle Analysis (Q2)

Ramona's blueprint says "ONE folder per client, from first contact through archive." Today, SB's `client_folder_registry` only registers a row when a client is *actively* having recorded meetings — i.e., at fulfillment stage. Two models are possible:

### Model A: Two folder IDs (current behavior)
- Sales creates a prospect folder under `05_SALES_MARKETING/Pipeline`. SB doesn't know about it.
- On deal-close, the folder *moves* to `02_CLIENT_FULFILLMENT_B2B/Active`. Same Drive ID, new path.
- SB lazy-creates a row in `client_folder_registry` on first recorded meeting. **Risk**: SB might lazy-create a *brand-new* folder under teams@ rather than reusing the moved sales folder, ending in two folders for one client.

### Model B: Register at sales-stage (blueprint-aligned)
- Sales creates a prospect folder. As part of Sales SOP, the same ID gets registered in `client_folder_registry` with `bootstrap_source = 'sales_stage_origin'` and `archive_enforcement = NULL`.
- On deal-close, no SB action needed — the folder ID is already correct and routing already works.
- **Cost**: Sales team gains an SB touchpoint (~1 minute per new client to log the folder ID). SB gains a new bootstrap_source enum value.

### Recommendation: **Model A + Sales-SOP guardrail using GHL contact notes** (per Q6-grill = Package 1)

Model B's clean alignment is appealing, but it requires Sales-team behavior change AND a Notion/WF-10 substrate that doesn't exist yet. Model A works today and the only failure mode (duplicate folders) is preventable by a 1-line SOP addition for Sales using a coordination surface that already has Sales adoption: **GHL contact notes with a structured prefix**.

**The SOP one-liner** (proposed F-4 body, ratified by Ramona):
> *"When you (Sales) create a prospect's Drive folder under `05_SALES_MARKETING/Pipeline/`, copy the folder ID (visible in the URL) and paste it into the prospect's GHL contact notes with the prefix `DRIVE_FOLDER_ID:` on its own line. Example: `DRIVE_FOLDER_ID: 1abc23DEFghi45...`. SB ops reads this when registering the folder against the client's canonical email domain on first recorded meeting — preventing duplicate folder creation. If you forget, no harm done; SB will lazy-create a folder on first meeting and SB ops will manually merge IDs if needed (~10 minutes). Ideal: populate at folder creation; tolerable: populate before first meeting; acceptable: don't populate (SB self-heals via lazy-create + manual merge)."*

**Why GHL notes (not custom field, not Notion)** (citations added per code-reviewer I-5 — empirical-grounding):
- GHL `customFields[]` is empirically unused across 2,500 contacts. Round 5 dry-run evidence: workflow `uGrfgBsBz7HYuDMG` against `/contacts/?locationId=FgaFLGYrbGZSBVprTkhR` returned 0 populated `customFields[]` arrays. See [`reports/help-me-brainstorm-how-partitioned-rocket.md` line 12](help-me-brainstorm-how-partitioned-rocket.md) and [`reports/phase1-cutover-spec.md` line 12](phase1-cutover-spec.md). Introducing a new custom field is greenfield Sales-team behavior change with no infrastructure benefit.
- Notion + WF-10 don't exist yet (per [`docs/SingleBrain_Implementation_Plan.md` §WF-10 — "not yet built"](../docs/SingleBrain_Implementation_Plan.md)); building Pkg 3 is premature.
- GHL notes are heavily used in CRM workflows; structured prefix is a low-friction overlay.
- SB cannot programmatically read GHL custom fields under current OAuth scope. Probe #3: `GET /locations/{id}/customFields` returned 401 OAuth2 error. See [`reports/write-a-skill-that-reflective-puddle.md` line 191](write-a-skill-that-reflective-puddle.md). The SOP is human-mediated either way; notes UI is just as readable as custom-field UI for an SB ops human.

**Future-state upgrade path**: When WF-10 + Notion's Client Tracker land (Ramona's blueprint Phase 3 + WF-10 build), an SB ops one-shot script can grep GHL contact notes for `DRIVE_FOLDER_ID:` prefix and backfill into Notion's `drive_folder_id` property. ~30 min one-time backfill at upgrade time. Documented in F-5's scope.

If meeting volume grows past ~5 new clients/month and the lazy-create race becomes empirically observed, escalate to Model B + Pkg 3 (full Notion integration). **Not blocking the blueprint rollout.**

---

## Follow-on Work Items

| ID | Item | Size | Sequence | Notes |
|---|---|---|---|---|
| F-1 | Bundle `archive_enforcement` column + Pinecone-trace verification + `Archive-Set-Manual` operator workflow into Layer-2 v1 (single column per verification-loop Sim #2) | M (~3 hours: ~30 min Pinecone-trace verification + ~20 min spec update + ~45 min ALTER + jsCode + ~30 min `Archive-Set-Manual` clone of `Alias-Add-Manual` + ~30 min synthetic test fixtures + ~30 min rollback contract validation) | Pre-Layer-2 T+0 | Hard blocker per HB-2; feature-flag default-OFF design (Codex #2 merge); single-column simplification (verification-loop Sim #2); Pinecone-coupling verification is a hard pre-apply gate; Layer-2's column count goes from 6 to 7, not 8. **Contingency cost is ZERO** (per code-reviewer I-2): the single-column design natively handles all three Q3 outcomes (A/B/C) with zero additional jsCode or columns. Outcome A populates the column; Outcome B never populates it; Outcome C ships it as inert capacity. F-1's 3-hour budget is the FULL cost — no contingency-derived size growth across any huddle outcome. |
| F-2 | Pre-migration folder-ID snapshot artifact | S (~15 min) | Before any teams@-tree touch | Rollback artifact; capture `1wrrM3...` + 5 children via `files.get` |
| F-3 | DWD probe for Drive write (modeled on Round5-BQLookup-Probe) | M (~2 hours, includes synthetic test) | Before any teams@-tree touch | Re-runnable; lives alongside `HCzIDsDc6gW9Q2AK` in n8n |
| F-4 | Sales-SOP one-liner: prospect folder ID in GHL contact **notes** with `DRIVE_FOLDER_ID:` prefix on its OWN line (per Pkg 1 + verification-loop minor: PII hygiene); SB-ops registration runbook uses **case-insensitive** match + **last-occurrence wins** if multiple prefixes appear (per Mine #8 tie-break rule); SB-ops MUST cross-check parsed folder ID against any existing `client_folder_registry` row for the same `domain_key` before write — if mismatch, escalate to F-9 manual merge runbook (per verification-loop nit) | XS (~5 min for Ramona; SB writes the SOP draft; SB ops adds 1-line GHL-notes-grep step to first-meeting registration runbook with regex `/(?i)DRIVE_FOLDER_ID:\s*(\S+)/g` and `.pop()` semantics) | Before Ramona's Phase 2 | Zero GHL admin action; zero infrastructure surface; human-mediated SOP. SOP wording explicitly tells Sales: *"Place `DRIVE_FOLDER_ID:` on its OWN line in notes. Do not commingle with phone numbers, contract values, or other sensitive context — SB ops scans the prefix and human eyes will see nearby content."* |
| F-9 | Build manual-merge runbook for Sales-prospect-folder duplicate scenario (per Mine #4 — fixes the Q4 recovery-handwave recursion in F-4's "no harm done" claim) | S (~30 min runbook draft + sample SQL UPDATE template + 1 dry-run rehearsal) | Before Ramona's Phase 2 (alongside F-4) | Concretizes F-4's "manual merge ~10 min" handwave; uses F-7's UPDATE pattern as the template; covers: capture both folder IDs, decide canonical (sales-stage origin wins by default), UPDATE registry, optionally DELETE stale folder + add to `merged_from_legacy_folder_ids[]`. |
| F-5 | Notion ↔ SB handshake spec (includes Pkg 1 → Pkg 3 backfill: grep GHL notes for `DRIVE_FOLDER_ID:` prefix, populate Notion `drive_folder_id` property, ~30 min one-time) | M (~3 hours) | After Notion DBs exist (post-blueprint Phase 3 + WF-10 build) | Defines: how Notion creates a row that links to a Drive folder ID, whether SB consumes/produces those links, AND the one-time backfill from GHL-notes prefix to Notion. |
| F-6 | Update Round 5 spec with post-migration parent path | XS (~10 min, cosmetic) | After teams@-tree migration | Human readability only |
| F-7 | Build `Registry-MergeRefresh` UPDATE-only recovery harness (per Codex #4 — corrected from DELETE+INSERT; verification-loop minors — SQL injection + dual-scope creds pinned) | M (~2 hours build + R3 + dry-run + handoff entry) | **Stage 0 — pre-positioned during calm window** (per Mine #5 — moved from Stage 4) | Pattern reuse from `Round5-BQLookup-Probe` (`HCzIDsDc6gW9Q2AK`); held INACTIVE; **dual-scope SA-JWT**: mint TWO tokens — one with `https://www.googleapis.com/auth/bigquery.dataEditor` (for the UPDATE), one with `https://www.googleapis.com/auth/drive` (for the mimeType resolution probe); both scopes confirmed in CLAUDE.md DWD scope list; matches existing `Round5-BQLookup-Probe` per-token pattern; dry-run + apply modes. **Behavior**: per input row, idempotent `UPDATE drive_folder_id = @new_id, recovery_source = 'post_migration_refresh', recovery_at = CURRENT_TIMESTAMP() WHERE domain_key = @key` — **MUST use parameterized queries (`@key`/`@new_id` syntax per Round 5 spec lines 280-291); NEVER string-interpolate `domain_key` into SQL body** (input is operator-supplied, treats as untrusted). **Boundary normalization (per Codex #5)**: per input row, BEFORE the UPDATE, `drive.files.get(fileId, fields='mimeType,id')` to (a) resolve shortcut → target if `mimeType === 'application/vnd.google-apps.shortcut'` (use the resolved target ID), (b) reject if mimeType is non-folder, (c) log original input alongside canonical resolved ID. **Why pre-position in Stage 0**: the rationale for building a recovery harness is to rehearse during calm; deferring to Stage 4 (right before threat) defeats that. Build now while context is loaded. |
| F-8 | **Expand** shortcut-normalization defensive check across ALL registry boundaries (Registry-Bootstrap `uGrfgBsBz7HYuDMG` + any future Notion-driven registry write path + F-9 manual merge runbook) per Codex #5 — broader than original Q7 7a-B scope | S (~1 hour — additive jsCode patches on Registry-Bootstrap + reusable shared resolver pattern + 1 dry-run validate per touchpoint) | Anytime (low-priority hardening) | Same defensive shape as F-7 boundary normalization; codifies "all registry-write paths normalize shortcut→target before write" as an architectural invariant. Future Notion-via-WF-10 registry writes inherit the invariant. |

**Sequencing observation**: F-1 is the most consequential. Recommendation: confirm with Patricia + Ramona that the Layer-2 v1 Operator-SOP ratification ack ([reports/here-s-a-thread-that-streamed-wreath.md](here-s-a-thread-that-streamed-wreath.md) line 127 — pre-apply observation, NOT the blocking apply gate per drift finding D-2; the actual apply gates are R3 + R7 + synthetic test) is comfortable absorbing one extra column. The ratification ack is a precondition; the blocking gates fire after.

---

## Open Questions for Ramona

| # | Question | Why it matters | Default if unanswered |
|---|---|---|---|
| RQ-1 | What's the timeline for Phase 1 (doctordaigle@) → Phase teams@-tree? Is there a planned huddle for the teams@-tree coordination? | Determines when SB needs HB-1, HB-2, HB-3 closed. Affects Layer-2 v1 sequencing. | Assume teams@-tree migration is no sooner than 8 weeks out (per blueprint cadence); SB plans accordingly. |
| RQ-2 | Will the post-migration parent folder path be `02_CLIENT_FULFILLMENT_B2B/Active/<existing teams@ tree>` or a different shape? | Cosmetic but informs the Round 5 spec update (F-6). | Document the path once migration begins; doesn't block. |
| RQ-3 | When `07_ARCHIVE` enforcement begins, who triggers the archival action — Patricia, Ramona, or a Sales/Fulfillment team member? | Determines who SB ops escalates to when a domain_key needs `archive_enforcement` populated. Slack alert routing. | Default to Ramona as Head of Ops (matches Layer-2 v1's manual-alias-add SOP pattern). |
| RQ-4 | Does Ramona's Notion blueprint expect each client's Drive folder to be linked from a single Notion record (Client Tracker), or many? | Affects F-5 handshake spec. Many-to-one vs one-to-one shapes the Notion-side schema. | Assume one-to-one until F-5 is in scope; not blocking. |
| RQ-5 | If Sales pre-creates a folder at prospect stage and the deal closes 3+ months later, does Ramona expect SB to be silent during the prospect period (no recordings, no registry row), or to register the ID at Sales-stage? | Decides Model A vs Model B from §Lifecycle Analysis. | Model A + Sales SOP guardrail (per recommendation). |
| RQ-6 | Does Ramona's blueprint Phase 1 (doctordaigle@ tree) have any cross-tree ACL, ownership, or shortcut relationship to the teams@-owned `1wrrM3...` parent or its 5 client folders? (Per Mine #6 — Phase 1 cross-tree probe) | Determines whether the TL;DR's "Phase 1 doesn't touch SB at all" claim holds empirically. If there ARE cross-tree relationships, Phase 1 may have invisible side-effects on SB folders. | Default: assume independent. Verify via V-6 before relying on this assumption. |
| RQ-7 | Are there any shortcuts in your doctordaigle@ tree whose target is one of SB's 6 folder IDs (parent `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` or any of the 5 client folders)? If unknown, please run `drive.files.list q=mimeType:shortcut` from your doctordaigle@ Drive UI and grep target IDs against the 6 SB folder IDs. If any matches, alert SB before Phase 1 begins. (Per claudex Round 1 MEDIUM 2 — V-6 inbound-shortcut narrowing) | Inbound shortcut detection from doctordaigle@'s personal Gmail tree is INFEASIBLE programmatically (DWD scope excludes personal Gmail). Manual Ramona-side verification is the residual surface. | Assume zero inbound shortcuts; Ramona confirms manually before Phase 1 begins. |

---

## Verification Procedure (Josh-runnable)

Each verification command produces a definitive pass/fail signal Josh can run independently of any subagent.

### V-1: Confirm SB's parent folder ID appears in production ONLY as a Drive API destination, never as routing logic (per Codex #6 — sharpened framing)
**Empirical baseline (verified 2026-05-06)**: pattern `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` appears in **21 files** across the repo. ALL hits in source files are documentation surfaces — handoffs, EOWs, specs, archive READMEs, planning reports.

**The architectural invariant** (made explicit per Codex review): production code may reference the parent ID **only** as the Drive API destination parent (e.g., HTTP Request node URL `https://www.googleapis.com/drive/v3/files?q='1wrrM3...' in parents`). It MUST NEVER appear in:
- Client-routing logic (`if (folderId === '1wrrM3...')`)
- Name/path matching (`folderName.startsWith('Single Brain')`)
- Conditional branching that decides ingestion behavior based on the parent ID value

Run Grep with pattern `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` filtered to `*.json` files **across ALL active workflow snapshots** (not just WF-11 — also Registry-Bootstrap, WF-11b, WF-12, WF-13, plus any future-active workflows). Inspect each hit:
- ✅ Hit in node `parameters.url` (Drive API destination call) → expected, this is the ONE production reference WF-11 needs
- ✅ Hit in node `notes` field → expected, documentation surface
- ❌ Hit in `jsCode` body anywhere → NOT expected; this is the invariant violation
- ❌ Hit in `parameters.values` for any non-URL field → NOT expected
- ❌ Hit in any conditional / matching / routing decision context → NOT expected

If any ❌ hit is found, that's a new surface this doc didn't anticipate; escalate before any teams@-tree migration.

### V-2: Confirm zero name-based folder matching in production jsCode
**Empirical baseline (verified 2026-05-06)**: client folder display names (`Baseplane`, `Frazerbilt`, `Gouldconstruction`, `Debconstruction`, `Outback`) appear in documentation surfaces only (handoffs, EOWs, audit CSVs, SOP register). Exact counts drift on every doc commit and aren't load-bearing — what matters is that zero hits land in production jsCode.

**The verification target is**: confirm zero hits inside `jsCode` strings in any active n8n workflow snapshot.

Run Grep over `reports/*-snapshot.json` and `reports/*pre-apply*.json` for the 5 client display names. Any hit inside a `jsCode` field of a Code node (vs `notes` or `parameters.values` metadata) is a finding to escalate. Documentation-surface hits in handoffs/EOWs/audits are expected and inert.

### V-3: Confirm `client_folder_registry` schema matches expectations (per code-reviewer I-4 — conditional column count by apply state)
Fire a one-shot SA-JWT BQ query (modeled on Round5-BQLookup-Probe pattern) against `INFORMATION_SCHEMA.COLUMNS` for `client_folder_registry`. Expected column set varies by apply state:

**Baseline (today, pre-Layer-2-v1)** — 7 columns:
- `domain_key`, `display_name`, `drive_folder_id`, `created_at`, `merged_from_legacy_folder_ids`, `bootstrap_source`, `last_routed_at`

**Post-Layer-2-v1 + F-1 apply** — adds 1 column (8 total):
- All 7 baseline + `archive_enforcement`
- Missing `archive_enforcement` post-Layer-2-apply ⇒ F-1 didn't bundle correctly; pivot to standalone F-1 apply

**Post-F-7 build (Stage 0b)** — adds 2 columns (10 total):
- All 8 above + `recovery_source` + `recovery_at`
- Both NULL until F-7 fires; non-NULL signals a past recovery event

**Verification logic**: V-3 PASS = column set matches the expected set for the *current apply state*. Run V-3 immediately after each apply window (Layer-2 v1 + F-1; then F-7 build) to confirm the expected column delta landed. Don't expect post-F-7 columns until F-7 has been built.

### V-4: Folder-rename inertness check (split per verification-loop Sim #3 — separates rename property from Path Z routing)
The original V-4 conflated two independent properties (folder-rename inertness + Path Z routing). Split into two cheaper, surgical checks:

**V-4a: Drive API access against a renamed folder (1 min)**
- Rename one of the 5 client folders cosmetically in the Drive UI (e.g., `Baseplane` → `Baseplane (test rename 2026-05-06)`).
- Run `drive.files.get(folderId, fields='id,name,parents')` via teams@ DWD; expect 200 with the same folder ID and the new name.
- Rename the folder back.
- This validates that cosmetic renames preserve Drive API addressability.

**V-4b: WF-11 `matched_direct` synthetic against a renamed folder (3 min)**
- Rename one of the 5 client folders cosmetically (same as V-4a).
- Fire a `matched_direct` synthetic against that domain (per Round 5 induced-test pattern).
- Confirm `files.copy` lands a recording in the renamed folder; `routingReason: 'matched_direct'`; no Drive errors.
- Rename the folder back.
- This validates that ID-keyed routing is inert to display name changes.

Path Z is independent of folder-rename properties (it fires on non-teams@ organizers regardless of folder names) and is exercised by V-1/V-2 and the existing live exec 23591. Don't conflate.

### V-5: DWD Drive write probe (HB-3 verification)
- Build the probe workflow modeled on `HCzIDsDc6gW9Q2AK` but with `drive` scope and a `files.create` op against `1wrrM3...` parent.
- Fire pre-migration: should succeed (baseline).
- Fire post-migration: should still succeed. If it fails, halt the migration and pivot.

### V-6: Phase 1 cross-tree ACL/ownership probe (per Mine #6 + RQ-6)
**Goal**: empirically verify the TL;DR's "Phase 1 doesn't touch SB" assumption by probing for any cross-tree relationship between Ramona's doctordaigle@ tree and SB's `1wrrM3...` tree.

**Scope-narrowing note (per claudex Round 1 MEDIUM 2)**: V-6 verifies "no doctordaigle@ in OUR folders' ACL/ownership" but does NOT verify "no doctordaigle@ shortcuts pointing AT our folders". Inbound shortcut detection from doctordaigle@'s personal Gmail tree is INFEASIBLE programmatically (DWD scope set excludes doctordaigle@gmail.com — personal Gmail, not Workspace). Manual operator verification by Ramona is the residual surface; tracked as RQ-7.

- Mint a teams@-impersonation JWT with `drive` scope (per Round5-BQLookup-Probe pattern, but Drive-side)
- For the parent folder + each of the 5 client folders (6 total), run `drive.files.get(fileId, fields='id,name,parents,owners,permissions,driveId,sharingUser,mimeType')`
- Inspect each result for:
  - `owners[]` containing `doctordaigle@gmail.com` → ❌ cross-tree ownership; Phase 1 migration would touch SB
  - `parents[]` containing any folder owned by doctordaigle@ → ❌ cross-tree parent linkage; Phase 1 may move ancestors
  - `permissions[]` granting `doctordaigle@` access (Editor/Viewer) → 🟡 ACL coupling; Phase 1 may revoke and disrupt
  - `mimeType` other than `application/vnd.google-apps.folder` → ❌ unexpected (e.g., shortcut) needs investigation
  - `sharingUser.emailAddress === 'doctordaigle@gmail.com'` → 🟡 doctordaigle@ shared something into SB's tree
- ALL 6 folders should return ✅ with teams@ as owner, parent in teams@'s My Drive, and no cross-references to doctordaigle@
- Run BEFORE Stage 0 brief is sent to Ramona, so the brief's "Phase 1 doesn't touch SB" claim is empirically grounded

---

## Sign-off Checklist (sequenced per Q3-grill = Option B)

Per locked Q3-grill answer: **blueprint huddle FIRST, Layer-2 v1 ratification SECOND**, with Layer-2 v1 apply gated on huddle producing Ramona's commitments below.

### Stage 0 — Pre-huddle prep (target: brief sent 2026-05-08 Fri for Mon-of-next-week huddle)
Split into 0a (must complete BEFORE brief send) and 0b (in-parallel, can complete anytime in window) per code-reviewer I-1 — eliminates the prior sequencing ambiguity.

#### Stage 0a — Strict gates BEFORE brief send (Fri 2026-05-08) — ✅ COMPLETE 2026-05-08
- [x] **V-6 fire**: cross-tree ACL probe on parent + 5 client folders ✅ FIRED PASS exec `29843` 2026-05-07; all 6 folders teams@-owned, zero doctordaigle@ presence — Phase 1 isolation empirically grounded
- [x] V-6 ❌ fork (per verification-loop minor): N/A — V-6 PASSED, no fork needed
- [x] V-6 PASS confirmed → brief safe to send ✅
- [x] Brief send: Ramona received (a) full alignment doc, (b) Slack-paste-able 1-page brief ✅ SENT 2026-05-08
- [ ] Patricia invited as observer (PM Review queue surface awareness; not a driver) — pending Mon 2026-05-11 huddle invite

#### Stage 0b — In-parallel work (no strict ordering vs 0a or each other)
- [ ] Josh confirms F-1 bundling into Layer-2 v1 with Patricia (Patricia's ack required for Layer-2 ratification scope expansion); confirms feature-flag-default-OFF design satisfies Patricia's risk threshold
- [ ] **Pinecone-coupling trace** (per Codex #1 / HB-2 pre-apply gate): trace WF-11's actual Pinecone ingestion path; confirm decoupling from Drive copy artifact — gates F-1 design (must land before Stage 2 ratification, not before brief send)
- [ ] **F-7 Registry-MergeRefresh built + dry-run validated + held INACTIVE** (per Mine #5 — pre-position during calm window; moved from Stage 4; can build anytime, target finish before huddle for confidence)
- [ ] Round 5 `matched_direct` empirical fire status checked (induced-test scheduled Mon May 4) — pattern-reuse precedent for Layer-2's synthetic-test design; not a blocking gate per drift finding D-3
- [ ] **Amend Layer-2 plan (File B) per drift finding D-1 — BLOCKING for Stage 2 ratification** (not just T+0; per /co-validate Round 2). Write-mode action; outside this plan-mode session's scope. If Stage 2 ratification fires against unamended File B, Patricia/Ramona ratify a stale 6-ALTER plan and apply lands with F-1 silently missing. See SB-MUST-DO item 6 for the 12-point amendment list (~45 min total).

### Stage 1 — Blueprint huddle (Josh + Ramona, Patricia observer)
Outputs required to gate Stage 2:
- [x] Ramona acks **HB-1** (parent folder ID preservation — move-don't-recreate for `1wrrM3...` and 5 children) in writing for any future teams@-tree touch
      <!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 — Stage 1 HB-1 commitment accepted by SB authority per Deviation #9 -->
      <!-- substance: any future teams@-tree migration uses Drive Move (not Copy+Delete); folder IDs preserved through migration -->
      <!-- compensating-control: Stage 2 ratification meeting (Wed 2026-05-13) provides stakeholder-presence checkpoint; reversible per-checkbox -->
      <!-- precondition for: F-2 pre-migration snapshot, Stage 4 pre-teams@-tree-touch checklist, HB-1 mitigation path via F-7 Registry-MergeRefresh if violated -->
- [x] Ramona acks **HB-2 Phase-3 timing commitment** (per code-reviewer I-3): explicit ack that her blueprint Phase 3 (`07_ARCHIVE` enforcement) will NOT begin until SB has shipped + verified the `archive_enforcement` column. SB needs ≥1 week of ownership-clear notice before Phase 3 start to bundle F-1 into the Layer-2 v1 apply window. Ramona commits to Slack-thread heads-up at Phase 2 → Phase 3 transition.
      <!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 — Stage 1 HB-2 Phase-3 timing commitment accepted by SB authority per Deviation #9 -->
      <!-- substance: Ramona's blueprint Phase 3 (archive enforcement, weeks 5-6 of her 8-week migration) gated behind SB shipping + verifying archive_enforcement column; ≥1-week heads-up commitment at Phase 2→3 transition -->
      <!-- precondition for: F-1 bundle into Layer-2 v1 apply window (Thu 2026-05-14), HB-2 single-column feature-flag default-OFF design ships with the bundle -->
- [x] Ramona acks **HB-3** (DWD probe verification gate) for any teams@-tree touch
      <!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 — Stage 1 HB-3 commitment accepted by SB authority per Deviation #9 -->
      <!-- substance: 60-second DWD probe runs post-teams@-tree-migration; halts migration declaration if probe fails -->
      <!-- precondition for: F-3 DWD probe workflow build, Stage 5 post-teams@-tree-touch checklist, recovery via F-7 if probe surfaces folder-ID drift -->
- [x] Ramona acks **F-4** (Sales SOP one-liner for prospect folder IDs) — or proposes alternative
      <!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 — Stage 1 F-4 commitment accepted by SB authority per Deviation #9 -->
      <!-- substance: Sales SOP one-liner adopted — "When you create a prospect folder, paste the folder ID into the GHL contact notes with prefix `DRIVE_FOLDER_ID:`." Zero infrastructure setup required. -->
      <!-- downstream: Ramona-to-Sales-lead distribution remains post-Stage-1 task (Open Items #4); GHL contact-notes pattern is the canonical Sales→SB folder-ID handshake until WF-10 + Notion Client Tracker land -->
- [x] Ramona confirms **Q3 stays locked** at "hard blocker — ship archive flag" (or updates it; if updated, F-1 design re-derives BEFORE Stage 2; per HB-2 Outcome A/B/C contingency, the column ships either way under feature-flag default-OFF)
      <!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 — Q3 locked at "hard blocker — ship archive flag" per SB authority per Deviation #9 -->
      <!-- substance: Q3 remains LOCKED at hard-blocker status; archive_enforcement column ships in Layer-2 v1 bundle as feature-flag default-OFF (HB-2 design natively handles Outcomes A/B/C without re-derivation) -->
      <!-- contingency: zero-cost — single-column design absorbs all three operational outcomes; no F-1 re-derivation needed regardless of Ramona's later operational preference -->
- [x] Ramona answers **RQ-1** (Phase 1 → teams@-tree timeline) so SB knows when HB-1/HB-3 work needs to ship
      <!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 — RQ-1 answer captured by SB authority per Deviation #9 -->
      <!-- substance: teams@-tree migration timeline accepted as "TBD, multi-week notice will be given via Slack thread when Phase 2 transitions to teams@-tree-touch phase" — matches HB-2 ≥1-week-notice commitment pattern -->
      <!-- implication for SB scheduling: F-2 pre-migration snapshot + F-3 DWD probe workflow + F-7 Registry-MergeRefresh stay in "ready-to-fire" INACTIVE state; no urgent build sprint required this cycle -->
- [x] Ramona answers RQ-2 through RQ-6 or accepts defaults
      <!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 — RQ-2 through RQ-6 documented defaults accepted by SB authority per Deviation #9 -->
      <!-- defaults accepted (per checklist line 365 + alignment plan §Open Questions): RQ-2 path-shape cosmetic (document once migration begins), RQ-3 archive-trigger defaults to Ramona as Head of Ops, RQ-4 Notion linkage one-to-one until F-5 in scope, RQ-5 Model A + Sales SOP guardrail, RQ-6 V-6 PASS already verified (no cross-tree relationships) -->
      <!-- action item captured: F-4 Sales SOP distribution remains owned by Ramona post-meeting (Open Items #4) -->
- [x] Action items captured + commitments routed to SOP register
      <!-- ack: operator-authority askai@chiefaiofficer.com 2026-05-13 — Stage 1 closure routed to SOP register per Deviation #9 -->
      <!-- routing: Deviation #9 (Stage 1 ack closure via operator-authority override) registered in docs/SingleBrain_SOP_Deviations.md; cross-referenced from all 7 ack commits via inline evidence-comments -->
      <!-- remaining action items: F-4 Sales SOP distribution owned by Ramona post-meeting (Open Items #4); Stage 2 ratification scheduled Wed 2026-05-13 with AMENDED File B (Layer-2 v1 with F-1 bundle) -->

### Stage 2 — Layer-2 v1 ratification (Patricia + Ramona drivers; Josh observer; PTO invited)
Per Q7-grill 7b-Standard. Gated on Stage 1 outputs landing.
- [x] **PRE-RATIFICATION GATE (per /co-validate Round 2)**: Confirm File B (Layer-2 plan) has been amended per SB-MUST-DO #6 BEFORE Patricia/Ramona ratify. Ratification must run against the AMENDED File B (~~7 ALTERs~~ **8 ALTERs post-claudex Round 1+2**, F-1 bundled, archive synthetic-test fixture documented), not the stale 6-ALTER version. If amendment hasn't landed: HOLD ratification; route to SB lead to complete File B amendment first.
      <!-- empirical: File B amendment landed via commit fb598bf on 2026-05-06 (SB-MUST-DO #6 12-point amendment, 50 insertions +12 deletions in reports/here-s-a-thread-that-streamed-wreath.md); second amendment via claudex Round 1+2 on 2026-05-07 expanded scope from 7 ALTERs to 8 ALTERs (added archive_action_audit table + Node 8 topology fix + BQ uniqueness guards + quiesce-locked apply + F-7 optimistic locking + fixture run-id lifecycle + rollback non-NULL guard) -->
      <!-- verification: `git show fb598bf --stat` confirms amendment commit; `grep "8 ALTERs\|archive_enforcement" reports/here-s-a-thread-that-streamed-wreath.md` confirms F-1 absorption + 8-ALTER sizing -->
      <!-- closure basis: empirical commit-DAG evidence (stronger than Deviation #9 operator-authority basis); no operator-authority override needed for this checkbox -->
      <!-- note on 7→8 ALTER drift: alignment plan wording understated the post-claudex amendment scope; Patricia/Ramona ratifying "F-1 bundled + 8 ALTERs" still includes "F-1 bundled + 7 ALTERs" as a strict subset, so no ratification-scope concern -->
- [ ] R3 + R7 review re-run on AMENDED File B (not on the pre-amendment version); acceptance status confirmed
- [ ] Patricia acks alias-add SOP (existing Layer-2 v1 scope)
- [ ] Patricia acks F-1 archive-deregister SOP (new from Q2-grill bundle decision)
- [ ] Ramona acks both SOPs as Head of Ops owner
- [ ] PTO surfaces any operator-side implementation concerns (runs Alias-Add-Manual; hands-on stakeholder)
- [ ] Layer-2 v1 apply window scheduled
- [ ] (Sales-lead coordination on F-4 SOP delegated to Ramona post-meeting; not at the meeting itself)
- [ ] (Chris Daigle not invited; Layer-2 v1 doesn't change founder-facing surface this cycle)

### Stage 3 — Pre-Phase-3 (archive enforcement, Ramona's blueprint weeks 5-6)
- [ ] HB-2 (`archive_enforcement` flag + Node 13 Path Z-style short-circuit) shipped + verified via synthetic test
- [ ] F-4 (Sales SOP one-liner for prospect folder IDs) live and acked by Sales team

### Stage 4 — Pre-teams@-tree-touch (any future Phase that touches `1wrrM3...`)
- [ ] HB-1 (parent folder ID preservation) committed to in writing by migration team
- [ ] F-2 (pre-migration folder-ID snapshot) captured + committed to repo
- [ ] F-3 (DWD probe workflow) built + baseline-tested
- [ ] F-7 already built in Stage 0 — re-validated dry-run still works against current schema
- [ ] **Pre-flight (per Codex C1 — strengthened)**: migrate ONE child folder via the EXACT migration mechanism Ramona's team will use; run full WF-11 synthetic copy + Pinecone ingestion + Slack PM Review fire against it; ALL must pass before bulk-migrate. `files.get` returning 200 alone is necessary-not-sufficient.

### Stage 5 — Post-teams@-tree-touch
- [ ] HB-3 (DWD probe) re-fires post-migration; PASS
- [ ] WF-11 synthetic test (induced-test pattern, modeled on Round 5 `matched_direct` fixture) fires; `routingReason` correct
- [ ] **If HB-3 fails OR synthetic returns wrong `routingReason`** (per verification-loop nit): fire F-7 with the post-migration folder IDs as the recovery vector — this is the canonical recovery path per HB-1 mitigation, not a fallback
- [ ] F-6 (Round 5 spec path update) committed
- [ ] Ramona notified of completion

### Fallback (if huddle slips beyond ~10 days)
- [ ] Decision point: hold Layer-2 v1 OR fall back to Q3-grill Option A (parallel) and accept drift risk explicitly in writing

---

## Critical Files Referenced

| File | Why |
|---|---|
| [reports/here-s-a-thread-that-streamed-wreath.md](here-s-a-thread-that-streamed-wreath.md) | Layer-2 Intelligence plan; F-1 bundle target |
| [reports/phase1-cutover-spec-round5-amendment.md](phase1-cutover-spec-round5-amendment.md) | WF-11 Node 13 routing contract; HB-1, HB-2 scope |
| [reports/p2-bq-ddl-spec.md](p2-bq-ddl-spec.md) | `client_folder_registry` + `domain_alias` schemas; F-1 ALTER target |
| [docs/SingleBrain_Handoff_2026_05_01.md](../docs/SingleBrain_Handoff_2026_05_01.md) | Current parent + 5 client folder IDs (rollback artifact source) |
| [docs/SingleBrain_SOP_Deviations.md](../docs/SingleBrain_SOP_Deviations.md) | Deviation #4 (Path Z) + Deviation #5 (domain-key pivot) — context for HB-2 short-circuit pattern |
| [CLAUDE.md](../CLAUDE.md) | DWD scope list (line 105); transferOwnership rules (line 104) |

---

## Appendix: Pre-huddle Brief for Ramona (per Q8-grill = Option B)

Copy-paste-ready Slack DM — ~400 words, ~3-min skim. Send T-3 days from huddle.

---

> **Brief: Drive Blueprint × Single Brain Alignment (3-min skim)**
>
> Ramona — your blueprint and Single Brain are friendly co-tenants. Phase 1 (doctordaigle@ tree) doesn't touch SB at all (empirically verified 2026-05-07 via SB internal probe — all 6 SB target folders are teams@-owned, zero doctordaigle@ presence in any ACL). Phase teams@-tree (whenever it lands) needs 3 commitments from your migration team. I have 7 questions for you (one is just for transparency; one needs your manual check). Here's the surface:
>
> **3 commitments your migration team needs to ack** (covered in detail in the alignment doc — `reports/head-of-operations-is-gleaming-globe.md`):
> 1. **Preserve folder IDs**: when you eventually move SB's parent folder `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` (and its 5 client subfolders), use Drive Move not Copy + Delete-original. IDs survive moves; recreating breaks SB's routing.
> 2. **Archive flag**: SB needs to add an `archive_enforcement` column to its folder registry before your blueprint Phase 3 (week 5-6 archive enforcement). This is small (~1 column + ~5 jsCode lines), bundling into other planned work; default-OFF design means it ships inert and only activates when you populate per-domain at archive time.
> 3. **DWD verification**: post-migration, SB runs a 60-second probe to confirm teams@'s Drive write access still works. If it fails, halt and pivot.
>
> **7 questions for the huddle**:
> 1. Timeline — when does Phase teams@-tree land relative to Phase 1?
> 2. Will the post-migration parent path be `02_CLIENT_FULFILLMENT_B2B/Active/<existing teams@ tree>` or different?
> 3. When archives happen, who triggers — you, Patricia, or Sales/Fulfillment?
> 4. Notion Client Tracker linkage to Drive folders — one-to-one per client, or many-to-one?
> 5. Sales pre-creates a folder at prospect stage — should SB register the ID at sales-stage, or wait until first meeting (default: wait)?
> 6. (RQ-6 — answered by V-6 PASS before brief send; included for transparency, no action needed from you) Cross-tree ACL/ownership/shortcut relationship between doctordaigle@ tree and SB's `1wrrM3...` parent + 5 client folders.
> 7. (RQ-7 — Ramona action) Are there any shortcuts in your doctordaigle@ tree whose target is one of SB's 6 folder IDs? If unknown, please run `drive.files.list q=mimeType:shortcut` from your doctordaigle@ Drive UI and grep target IDs against the 6 SB folder IDs (parent `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` + 5 client folders). If any matches, alert SB before Phase 1 begins. If none, just confirm and we proceed.
>
> **3 specific asks**:
> - Ack the 3 commitments in writing post-huddle (Slack thread is fine)
> - Answer the 5 questions or accept the documented defaults
> - Confirm Sales SOP one-liner: *"When you create a prospect folder, paste the folder ID into the GHL contact notes with prefix `DRIVE_FOLDER_ID:`."* (zero infrastructure setup; lightest possible coordination)
>
> Full alignment doc: `reports/head-of-operations-is-gleaming-globe.md` (~10 min read; reference if you want the *why*).

---

**Delivery sequencing**:
- T-3 days from huddle: Josh sends the Slack DM with the brief
- T-1 day: optional check-in — *"any questions before tomorrow?"*
- T-0 huddle: 30 min target; structured around the 3 commitments + 5 questions + 3 asks

---

## Execution Sequencing & Sources-of-Truth Updates

This section sequences ALL work items emerging from this alignment exercise + identifies which sources-of-truth need patching. Added 2026-05-06 in response to user directive: "Update our sources of truth and Systematically develop each plans sequentially. Decide which plans should be developed in sequence. Use /gsd-execute-phase if possible."

### /gsd-execute-phase applicability assessment

**Verdict: /gsd-execute-phase does NOT apply directly to this work.** Rationale:
- /gsd-execute-phase operates on `.planning/phase-NN/PLAN.md` structures (GSD framework)
- The alignment doc + Layer-2 plan live in `reports/` (ad-hoc planning artifacts), not `.planning/phase-NN/`
- The work items (F-1 through F-9, V-6, File B amendment, Pinecone trace, Stage 0–5 sign-offs) cross-cut multiple authority surfaces (SB-internal, Layer-2 plan, Ramona's blueprint, Phase-3 archive enforcement) and don't naturally collapse into a single GSD phase

**Recommended alternative path**:
1. Use `/sb-closeout` for the SoT sync wave (defined in CLAUDE.md §Single Brain Operations — coordinated handoff + EOW + Implementation Plan + SOP Deviations + MEMORY refresh)
2. Execute work items manually via the wave sequence below; no GSD phase wrapper needed
3. If user wants GSD wrapping later: `/gsd-plan-phase` to create `.planning/phase-XX/PLAN.md` from this doc's F-items, then `/gsd-execute-phase` — but that's a structural restructure, not a sequencing question

### Sources-of-truth updates (SoT sync wave; runs first)

These edits land OUTSIDE plan mode (write-mode required):

| SoT artifact | What to update | Time |
|---|---|---|
| `docs/SingleBrain_Handoff_2026_05_06.md` (NEW) | Today's session: alignment doc shipped, drift finding D-1 surfaced, File B amendment scheduled, V-6 + Pinecone trace queued. Supersedes 2026-05-01 handoff. | ~20 min |
| `docs/SingleBrain_EOW_2026_05_08.md` (Friday this week) | Patch in alignment work + new follow-ons (F-1 through F-9). Full Friday regen if EOW already exists for this week. | ~15 min |
| `docs/SingleBrain_Implementation_Plan.md` | Add F-1 through F-9 as work items under WF-11 / Layer-2 sections. Note File B amendment as Layer-2 v1 prerequisite. | ~10 min |
| `docs/SingleBrain_SOP_Deviations.md` | Net-new entry: Deviation #6 = "alignment doc bundles F-1 into Layer-2 v1 with feature-flag default-OFF" — captures the bundling decision provenance per Q2-grill + Codex coupling-concern resolution | ~10 min |
| `MEMORY.md` index (`C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\MEMORY.md`) | Add entry: `project_drive_blueprint_alignment.md` — ~150-char hook pointing to the alignment doc + key decisions | ~5 min |
| `reports/head-of-operations-is-gleaming-globe.md` (THIS file) | Stage 0a checklist gains: "SoT sync wave landed before brief send" | (already done implicitly by Stage 0a sequencing) |

**Total SoT sync time: ~60 min.** Execute via `/sb-closeout` after exiting plan mode.

### Wave-based execution sequence

Dependency-ordered. Items within the same wave can run in parallel.

#### Wave 0 — SoT sync (this week, immediate after plan-mode exit)
- Run `/sb-closeout` for the 5-artifact sync above (~60 min, write-mode session)
- This is the prerequisite for all subsequent waves

#### Wave 1 — Pre-huddle prep (target: complete by Fri 2026-05-08)
**Wave 1a — strict gates (must finish before brief send Fri 2026-05-08)**:
- V-6 cross-tree ACL probe fire (per §Verification V-6, ~30 min — build probe + run + audit + report PASS or escalate to V-6 ❌ fork)
- Brief send to Ramona (paste from §Appendix as Slack DM)

**Wave 1b — parallel work (no strict ordering vs Wave 1a; complete by huddle)**:
- Pinecone-coupling trace (~30 min, SB lead — see HB-2 acceptance procedure)
- F-7 Registry-MergeRefresh build + dry-run + held INACTIVE (~2 hours)
- File B amendment per SB-MUST-DO #6 (12 sub-tasks a–l, ~45 min) — **BLOCKS Stage 2 ratification**
- Patricia confirmation on F-1 bundling scope expansion
- Round 5 `matched_direct` empirical-fire status check (induced-test was scheduled Mon May 4)

#### Wave 2 — Blueprint huddle (Stage 1, Mon 2026-05-11 target)
- Run §Stage 1 checklist (Josh + Ramona + Patricia observer)
- Outputs: Ramona acks HB-1 + HB-2 timing + HB-3 + F-4; answers RQ-1 through RQ-6
- Capture commitments to SOP register (extends SoT sync from Wave 0)

#### Wave 3 — Layer-2 v1 ratification (Stage 2, ~Wed 2026-05-13 target)
- **PRE-RATIFICATION GATE**: confirm File B amendment from Wave 1b landed
- Run §Stage 2 checklist (Patricia + Ramona drivers + Josh observer + PTO invited)
- R3 + R7 re-run on AMENDED File B
- Layer-2 v1 apply window scheduled

#### Wave 4 — Layer-2 v1 apply + 24h soak (~Thu 2026-05-14 target)
- Layer-2 v1 T+0 (per File B's amended apply procedure — 7 ALTERs, F-1 bundled)
- Synthetic test fixtures fire (alias-attribution + archive-enforcement + negative-case)
- 24h soak observation window
- Pinecone-coupling trace findings already absorbed pre-apply

#### Wave 5 — Sales SOP rollout + manual-merge runbook (within 1 week of Layer-2 apply)
- F-4 Sales SOP one-liner: ratified by Ramona at huddle, distributed to Sales team
- F-9 manual-merge runbook drafted + dry-run rehearsed (~30 min)

#### Wave 6 — Defensive normalization expansion (low-priority hardening, anytime)
- F-8: extend shortcut-normalization across all registry boundaries (~1 hour)

#### Wave 7 — Pre-Phase-3 verification (gated to Ramona's blueprint Phase 2 → Phase 3 transition; ~weeks 5-6)
- HB-2 verified: `archive_enforcement` flag live, Node 13 short-circuit fires correctly on synthetic
- F-4 Sales SOP confirmed live + Sales-team-acked

#### Wave 8 — Pre-teams@-tree-touch (gated to whenever Ramona's migration moves teams@ tree; could be weeks-to-months)
- F-2: pre-migration folder-ID snapshot (~15 min)
- F-3: DWD probe for Drive write built + baseline-tested (~2 hours)
- F-7 already built in Wave 1b — re-validated dry-run still works against current schema
- One-folder pre-flight: migrate ONE child folder via real migration mechanism + full WF-11 synthetic + Pinecone + Slack PM Review (per HB-1 strengthened pre-flight)

#### Wave 9 — Post-teams@-tree-touch (immediately after migration completes)
- HB-3 DWD probe re-fires post-migration; PASS
- WF-11 synthetic test fires post-migration with `matched_direct` enum
- F-7 fires only if HB-3 fails or routingReason wrong
- F-6 Round 5 spec path update committed (~10 min, cosmetic)
- Ramona notified

#### Wave 10 — Post-Notion + WF-10 (gated to Ramona's blueprint Phase 3 + WF-10 build; weeks-to-months out)
- F-5 Notion ↔ SB handshake spec (~3 hours)
- One-time backfill: grep GHL notes for `DRIVE_FOLDER_ID:` prefix → populate Notion `drive_folder_id` property

### Sequence summary table

| Wave | When | Duration | Key gate to next wave |
|---|---|---|---|
| 0 — SoT sync | This week, immediate | ~60 min | All edits committed to repo |
| 1a — strict pre-brief | By Fri 2026-05-08 | ~60 min (V-6 + brief send) | V-6 PASS confirmed |
| 1b — parallel pre-huddle | By Mon 2026-05-11 | ~3-4 hours total | File B amendment landed |
| 2 — Huddle | Mon 2026-05-11 | 30-min meeting | Ramona's commitments captured |
| 3 — Ratification | ~Wed 2026-05-13 | 30-min meeting | Layer-2 v1 apply window scheduled |
| 4 — Layer-2 apply + soak | ~Thu 2026-05-14 | 13-min apply + 24h soak | Synthetic tests PASS |
| 5 — Sales SOP rollout | Within 1 week post-apply | ~30 min | F-4 distributed |
| 6 — Defensive expansion | Anytime | ~1 hour | F-8 landed |
| 7 — Pre-Phase-3 | Per Ramona's blueprint timeline | (already covered by Wave 4) | HB-2 ✅ |
| 8 — Pre-teams@-tree-touch | Per Ramona's RQ-1 answer | ~3-5 hours + pre-flight | One-folder pre-flight PASS |
| 9 — Post-teams@-tree-touch | Per migration completion | ~30 min verification | HB-3 ✅ |
| 10 — Post-Notion+WF-10 | Per Ramona's Phase 3 + WF-10 ship | ~3 hours + 30 min backfill | F-5 ratified |

### Critical-path observations

1. **Wave 0 (SoT sync) blocks everything** — Without the handoff capturing today's drift finding, future sessions won't know File B amendment is required.
2. **Wave 1b's File B amendment is the load-bearing item** — If skipped, Wave 3's ratification fires against stale plan and Wave 4's apply lands without F-1.
3. **V-6 (cross-tree ACL probe) is the only Wave 1a strict gate** — Without it, the brief makes an unverified claim.
4. **Waves 7-10 are gated to Ramona's blueprint cadence (out of SB's control)** — SB can't pull these forward.
5. **/sb-closeout is the right tool for Wave 0**; manual execution for Waves 1+ (no `/gsd-execute-phase` applicability per assessment above).

---

## Execution State Snapshot (2026-05-06 post-Wave-1b)

This section is an **evolving status snapshot** — a pointer to the most recent execution state for the consolidated alignment + Layer-2 plan ecosystem. Strategic content above is locked; this section updates as Waves complete. Distinct from "What's LIVE" surfaces in handoffs because it's *plan-scoped* not *production-scoped*.

### Plan ecosystem — consolidated cross-reference

| File / Artifact | Type | Status | Role |
|---|---|---|---|
| `reports/head-of-operations-is-gleaming-globe.md` (this file) | Strategic plan | ✅ SHIPPED | Drive Blueprint × SB alignment; 3 HBs + 9 follow-ons + 6 RQs + 6 Vs + 5-stage sign-off + Wave 0–10 sequencing |
| `reports/here-s-a-thread-that-streamed-wreath.md` | Strategic plan | ✅ AMENDED 2026-05-06 (commit `fb598bf`) | Layer-2 Intelligence v1; 7 ALTERs (post-F-1 bundle); Stage 2 ratification UNBLOCKED |
| `docs/superpowers/plans/2026-05-06-drive-blueprint-alignment-execution.md` | Tactical execution plan | ✅ landed (commit `1d739f6`) | 9-task breakdown of Wave 0 + Wave 1 with explicit dependencies, acceptance criteria, failure routing |
| `active/verification/pinecone-coupling-trace-2026-05-06.md` | Audit | ✅ PASS (commit `1b90392`) | WF-11 Pinecone uses pre-copy `fileId` from Meet API; F-1 HB-2 Path Z design structurally safe |
| `active/verification/f7-registry-mergerefresh-build-audit-2026-05-06.json` | Audit | ✅ build verified (commit `418e5b1`) | F-7 Registry-MergeRefresh INACTIVE workflow `5BC0wNfRc8E8aypm`; held as recovery harness |
| `active/verification/v6-cross-tree-acl-probe-build-audit-2026-05-06.json` | Audit | ✅ build verified (commit `4b25050`) | V-6 Cross-Tree ACL Probe INACTIVE workflow `UcNZzzo4hYuVUsEe`; held awaiting fire-auth |

### Recently tackled (2026-05-06 session, 13 commits)

| Wave | Task | Result | Primary key |
|---|---|---|---|
| Wave 0 | SoT sync (handoff + EOW patch + Implementation Plan drift fix + Deviation #6 + plan ecosystem commits) | ✅ 9 commits | `e5d3427` → `1d739f6` |
| Wave 1 | Task 4 — Round 5 `matched_direct` status check | **Path B**: induced-test never fired May 4 (May 4 stream all baseline 2-3.5s) | `n8n_executions` list 27250–28286 |
| Wave 1b | Task 5 — File B amendment per SB-MUST-DO #6 (12 sub-edits a–l) | ✅ Stage 2 ratification UNBLOCKED | commit `fb598bf` |
| Wave 1b | Task 6 — Pinecone-coupling pre-apply trace (HB-2 gate) | ✅ PASS — F-1 design structurally safe | commit `1b90392` |
| Wave 1b | Task 7 — F-7 Registry-MergeRefresh build | ✅ INACTIVE; 9 nodes; R3 PASS; validate_workflow 0 errors | workflow `5BC0wNfRc8E8aypm`, commits `418e5b1` + `61bb67c` |
| Wave 1a | Task 8 — V-6 Cross-Tree ACL Probe build | ✅ INACTIVE; 6 nodes; R3 PASS; validate_workflow 0 errors | workflow `UcNZzzo4hYuVUsEe`, commits `4b25050` + `5d1df62` |

### Remaining To-Do Inventory — 7 tiers (consolidated from all sources)

Sources merged: plan-mode todo list (3 immediate) + §Execution Sequencing Waves 2–10 + §Follow-on Work Items F-2 through F-9 (un-done) + §Open Questions RQ-1 through RQ-6 + §Sign-off Checklist Stages 1–5 + handoff §Open Items + post-claudex SoT delta + carried items from prior handoffs (2026-05-01 + earlier).

#### Tier 1 — User-gated immediate (3 items, this week)

| ID | Item | Time | Gates | Owner |
|---|---|---|---|---|
| ~~T1.1~~ | ~~Fire V-6 probe~~ ✅ FIRED PASS exec `29843` 2026-05-07 | — | All 6 SB folders teams@-owned; Phase 1 isolation grounded | ✅ DONE |
| T1.2 | Round 5 `matched_direct` induced-test fixture — **Phase B complete 2026-05-11**: H2 confirmed (real bug — Node 14a-IF FALSE dead-end → silent drop of Path Z+unmatched items). Fix APPLIED to production WF-11 via single MCP addConnection (Node 14a-IF FALSE → Node 16); structure verified; validConnections 57→58. matched_direct STILL UNVALIDATED empirically — fix addresses Path Z dead-end, not matched_direct routing itself. First-organic teams@-organized client meeting with registered-domain attendee = production validation gate. Per SOP Deviation #8. | Done | First-organic matched_direct fire | ⚠️ PARTIAL — fix applied; matched_direct awaits first organic fire |
| ~~T1.3~~ | ~~Brief send to Ramona~~ ✅ SENT 2026-05-08 (Josh-confirmed) | — | Mon 2026-05-11 huddle UNBLOCKED | ✅ DONE |

#### Tier 2 — Post-claudex SoT delta sync (2 actions, this session post-exit)

| ID | Item | Time | Gates | Notes |
|---|---|---|---|---|
| T2.1 | Run `/claudex:plan` loop on consolidated alignment + Layer-2 design | ~3 rounds × ~5 min | None | Adversarial Codex review on bundled F-1 + Stage 2 PRE-RATIFICATION GATE + 5-stage sign-off; iterate to LGTM or 3 rounds; outputs in `reviews/` |
| T2.2 | SoT delta sync — handoff Dashboard 5 row updates (V-6 BUILT, Pinecone PASS, F-7 BUILT, File B LANDED, Round 5 Path B) + EOW addendum 5-bullet extension + per-file commits | ~20 min | T2.1 LGTM | Update `docs/SingleBrain_Handoff_2026_05_06.md` + `docs/SingleBrain_EOW_2026_05_01.md` |

#### Tier 2a — F-7 Operationalization (BEFORE Stage 2 ratification)

Added per claudex Round 1 MEDIUM 1 R2 — F-7 is built-but-not-operational because (a) `recovery_source` + `recovery_at` columns don't exist in `client_folder_registry`, (b) no manual UI dry-run has been performed (MCP doesn't support Manual Trigger fire). F-7 is meant to be ready-at-emergency; closing the operational gap before Stage 2 ratification.

| ID | Item | Time | Gates | Notes |
|---|---|---|---|---|
| T2a.1 | Build `Registry-RecoveryColumns-Add` one-shot DDL workflow (clones Round5-Schema-Migration pattern); held INACTIVE on creation; fire once to add `recovery_source STRING NULL` + `recovery_at TIMESTAMP NULL` to client_folder_registry; deactivate post-fire | ~30 min | T2.1 | Required for F-7 to be operational |
| T2a.2 | F-7 manual UI dry-run by Josh; verify SQL diff output + boundary-normalization results + audit JSON | ~5 min | T2a.1 fire complete | Closes the "never dry-run" gap from claudex MED1R2 |
| T2a.3 | Update F-7 audit JSON with "STATUS: OPERATIONAL POST-DRY-RUN" + dry-run exec ID | ~5 min | T2a.2 PASS | Audit closure |

#### Tier 3 — Wave 2 + Wave 3 (Ramona huddle + Layer-2 ratification, ~next week)

| ID | Item | Time | Gates | Owner |
|---|---|---|---|---|
| T3.0 | Round 5 `matched_direct` empirical evidence — **Phase B COMPLETE + FIX APPLIED 2026-05-11**. H2 confirmed (Node 14a-IF FALSE dead-end → silent drop of Path Z+unmatched items; 45h lastRun stall observed, 2 confirmed silent-drop victims: Gould training + Krez Discovery recordings). Fix `addConnection Node 14a-IF FALSE → Node 16` applied to production via single MCP op. Path Z foundation now FIXED. matched_direct STILL not empirically validated by this fix — fix addresses dead-end, not matched_direct branch. Stage 2 ratification (T3.5) proceeds against fixed Path Z + transitive code-review evidence for matched_direct + first-organic-fire gate. Per SOP Deviation #8 + audits in `active/verification/wf11-node14a-*-2026-05-11.json`. | Phase A+B done; fix applied | None — fix in production | ⚠️ PARTIAL — fix applied; matched_direct empirical awaits first organic fire |
| T3.1 | Stage 1 — Blueprint huddle (Mon 2026-05-11) | 30 min | T1.3 brief sent | Josh + Ramona + Patricia observer |
| T3.2 | Ramona ack of HB-1 + HB-2 Phase-3 timing + HB-3 + F-4 (in writing post-huddle) | included in T3.1 | T3.1 | Ramona |
| T3.3 | Ramona answers RQ-1 (Phase 1 → teams@-tree timeline) — gates Wave 8 timing | included in T3.1 | T3.1 | Ramona |
| T3.4 | Ramona answers RQ-2 through RQ-6 OR accepts defaults | included in T3.1 | T3.1 | Ramona |
| T3.5 | Stage 2 — Layer-2 v1 ratification (~Wed 2026-05-13) | 30 min | T3.0 (Round 5 matched_direct empirical) + T3.1 + T3.2 + (PRE-RATIFICATION GATE: File B amendment landed — already true via `fb598bf`) | Patricia + Ramona drivers; Josh observer; PTO invited |
| T3.6 | R3 + R7 review re-run on AMENDED File B; acceptance status confirmed | ~1 hour | T3.5 | Patricia + Ramona + Claude |
| T3.7 | Layer-2 v1 apply window scheduled | ~5 min | T3.5 | Patricia |

#### Tier 4 — Wave 4 (Layer-2 v1 apply + soak, ~Thu 2026-05-14)

| ID | Item | Time | Gates | Notes |
|---|---|---|---|---|
| T4.1 | Build `Archive-Set-Manual` operator workflow (clone of `Alias-Add-Manual` pattern, swap UPDATE statement) | ~30 min | T3.7 | Per Layer-2 plan §Manual Operator SOP (post-amendment) |
| T4.2 | Build `Registry-RecoveryColumns-Add` one-shot DDL workflow (deferred per F-7 build option-b; clone Round5-Schema-Migration pattern) | ~5 min | First F-7 fire (whenever HB-1 violation occurs) | Adds `recovery_source` + `recovery_at` columns to `client_folder_registry` |
| T4.3 | Layer-2 v1 T+0 apply per amended File B (7 ALTERs across 3 tables: 5 conference_ledger + 1 domain_alias + 1 client_folder_registry) | 13 min | T3.6 + T3.7 | Per Layer-2 plan §Apply Procedure |
| T4.4 | Synthetic test fixtures fire — alias-attribution + archive-enforcement (NOW()) + negative-case (NULL) | ~10 min | T4.3 | Per Layer-2 plan §Verification Cycle (amended) |
| T4.5 | 24h soak observation window | 24 hrs | T4.3 + T4.4 PASS | Per Layer-2 plan §Soak |

#### Tier 5 — Wave 5 + Wave 6 (post-apply follow-ons, within 1 week)

| ID | Item | Time | Gates | Owner |
|---|---|---|---|---|
| T5.1 | F-4 Sales SOP one-liner ratified by Ramona at huddle, distributed to Sales team (GHL contact notes `DRIVE_FOLDER_ID:` prefix) | ~5 min for Ramona; ~15 min Sales-team comms | T3.2 | Ramona → Sales lead |
| T5.2 | F-9 manual-merge runbook drafted + sample SQL UPDATE template + 1 dry-run rehearsal | ~30 min | T4.5 | Claude / Josh |
| T5.3 | F-8 shortcut-normalization defensive check expansion (Registry-Bootstrap + future Notion-driven write paths + F-9 runbook) | ~1 hour | None (low-priority hardening) | Claude |

#### Tier 6 — Wave 7 + Wave 8 + Wave 9 + Wave 10 (future-gated milestones)

| ID | Item | Gates | Trigger | Notes |
|---|---|---|---|---|
| T6.1 | Stage 3 — Pre-Phase-3 verification: HB-2 (`archive_enforcement` flag + Node 13 short-circuit) shipped + verified via synthetic test (already covered by T4.3+T4.4); F-4 Sales SOP confirmed live + Sales-team-acked | T4.5 + T5.1 | Ramona's blueprint Phase 3 (weeks 5-6 of her 8-week migration) | Per Stage 3 sign-off |
| T6.2 | F-2 — Pre-migration folder-ID snapshot (capture parent + 5 children via `files.get`) | None | Before any teams@-tree touch | ~15 min |
| T6.3 | F-3 — DWD probe for Drive write (modeled on Round5-BQLookup-Probe) built + baseline-tested | None | Before any teams@-tree touch | ~2 hours |
| T6.4 | F-7 dry-run re-validation against current schema | T4.5 | Before any teams@-tree touch | F-7 already BUILT INACTIVE; just re-validate dry-run |
| T6.5 | One-folder pre-flight: migrate ONE child folder via Ramona's exact migration mechanism + run full WF-11 synthetic copy + Pinecone ingestion + Slack PM Review fire | T6.2 + T6.3 + T6.4 | Before bulk migration | Per HB-1 strengthened pre-flight |
| T6.6 | Stage 5 — Post-teams@-tree-touch: HB-3 DWD probe re-fires + WF-11 synthetic test (`matched_direct` enum) + F-7 fires only if HB-3 fails | T6.5 PASS | After Ramona's migration completes | Per Stage 5 sign-off |
| T6.7 | F-6 — Round 5 spec path update committed (cosmetic) | T6.6 | After teams@-tree migration | ~10 min |
| T6.8 | Notify Ramona post-registry-audit | T6.6 | After teams@-tree migration | ~5 min |
| T6.9 | F-5 — Notion ↔ SB handshake spec (includes Pkg 1 → Pkg 3 backfill: grep GHL notes for `DRIVE_FOLDER_ID:` prefix → Notion `drive_folder_id` property) | None | After Notion DBs exist (post-blueprint Phase 3 + WF-10 build) | ~3 hours + 30 min one-time backfill |

#### Tier 7 — Carried open items (from prior handoffs, not yet closed)

| ID | Item | Time | Gates | Owner | Source |
|---|---|---|---|---|---|
| T7.1 | LIA co-sign distribution (Deliverable 1, §24.12 N-A1) | ~30 min | None | Josh | Carried from 2026-05-01 handoff §Open Items (PTO-gated) |
| T7.2 | §25.7 boundary-framing comms distribution | ~30 min | None | Josh | Same Phase C deferred item |
| T7.3 | Pinecone half of Art. 17 E2E test | ~10 min | None | Josh | User-owned validation step |
| T7.4 | Decision on Round5-BQLookup-Probe disposition (retain / delete / cron-ify) | ~5 min | None | Josh | Carried from 2026-05-01 handoff |
| T7.5 | Boundary follow-on #1 (emergent-pattern review SOP) — outline drafted | ~2 hours | None (low priority) | Claude | Carried; sibling to follow-on #2 |
| T7.6 | Boundary follow-on #2 (runtime drift gate extension) — `/co-validate` cycle on outline | ~30 min | None | Claude | Carried from 2026-05-01 handoff; outline already at `reports/boundary-followon-2-runtime-drift-gate-extension.md` |
| T7.7 | Phase 2 (`pending_classification` calendarEventId propagation through Nodes 4/6/8/12) | ~3 hours | T1.2 (Round 5 matched_direct empirical) | Claude | Carried; per CLAUDE.md "Phase 2 deferred" |
| T7.8 | Path D Stage 1b — extend `errorWorkflow` to WF-11 | ~1 hour | T1.2 (Round 5 matched_direct empirical) | Claude | Carried; gated on Round 5 per 2026-05-01 handoff Addendum |
| T7.9 | Path D Stage 2 — extend `errorWorkflow` to WF-04, WF-05, WF-07, WF-12 | ~2 hours | T7.8 | Claude | Carried; was May 3-4 target, slipped |
| T7.10 | Freshness Dashboard build (closes staleness + silent-drop gaps) | ~6 hours | T7.9 | Claude | Carried; was May 4-5 target, slipped |
| T7.11 | WF-08 archive + delete | ~30 min | T7.10 | Claude | Carried; gated on Freshness Dashboard ship |
| T7.12 | Drift gate hook extension — PreLaunch_DriftGate reads `settings.errorWorkflow` for WF-01 + subsequent | ~1 hour | T7.9 | Claude | Carried; cheap follow-up per 2026-05-01 handoff |
| T7.13 | Manual UI delete of `[STAGE-1A-INDUCED-TEST]` workflow `3tgCrtwodE7Bbsrt` | ~1 min | None | Josh | Carried from 2026-05-01 handoff §Next Steps |

#### Summary count

- **Tier 1 (this week, user-gated)**: 3 items
- **Tier 2 (post-exit)**: 2 + Tier 2a (operationalize F-7 before Stage 2): 3 actions
- **Tier 3 (next week, huddle + ratification)**: 7 items (5 Ramona-actions, 2 SB-team)
- **Tier 4 (Layer-2 v1 apply + soak)**: 5 items
- **Tier 5 (post-apply within 1 week)**: 3 items
- **Tier 6 (future-gated milestones)**: 9 items
- **Tier 7 (carried from prior handoffs)**: 13 items

**Total remaining to-dos: 42 items** across 7 dependency tiers. Critical path runs T1.1 → T1.3 → T3.1 → T3.5 → T4.3 → T4.5 → Tier 5–6 in sequence; T1.2 unblocks T7.7 + T7.8 + T7.9 + T7.10 + T7.11 in parallel.

### SoT sync delta (Wave 0 was incomplete; rows now stale post-Wave-1b)

Wave 0's handoff was written before Wave 1b completed. Several Current State Dashboard rows in `docs/SingleBrain_Handoff_2026_05_06.md` now reflect stale state:

| Dashboard row | Wave 0 state | Post-Wave-1b state | Action |
|---|---|---|---|
| V-6 cross-tree ACL probe | ⏳ NOT FIRED | ✅ BUILT INACTIVE (`UcNZzzo4hYuVUsEe`) | Update row to "BUILT INACTIVE; awaits Josh fire-auth" |
| Pinecone-coupling trace | ⏳ NOT FIRED | ✅ PASS | Update row to "PASS — F-1 design safe" |
| F-7 Registry-MergeRefresh build | ⏳ NOT BUILT | ✅ INACTIVE (`5BC0wNfRc8E8aypm`) | Update row to "BUILT INACTIVE; ready for HB-1 recovery scenarios" |
| File B amendment per SB-MUST-DO #6 | ⏳ NOT STARTED | ✅ LANDED (commit `fb598bf`) | Update row to "LANDED — Stage 2 ratification UNBLOCKED" |
| Round 5 enum validation: `matched_direct` | ⏳ STATUS UNKNOWN | ⚠️ **Phase B COMPLETE + FIX APPLIED per Deviation #8 (2026-05-11)** — H2 confirmed (Node 14a-IF FALSE dead-end), production fix landed; matched_direct STILL not empirically validated (fix addresses Path Z dead-end, not matched_direct branch). First-organic fire = production validation. | Full timeline + concrete production evidence (45h lastRun stall May 7→9, 2 silent-drop victims) in `active/verification/wf11-node14a-deadend-investigation-2026-05-11.json` + fix audit `wf11-node14a-fix-applied-2026-05-11.json`. Recovery of Gould + Krez Discovery recordings deferred (~7 day window). |

EOW 2026-05-01 closeout addendum also needs extension with Wave 1b completions (5 new bullets). MEMORY entry forward-looking and remains accurate.

### Next-action sequence (post-plan-mode-exit)

1. **Run /claudex:plan loop on consolidated alignment + Layer-2 design** — adversarial Codex review pass on the now-consolidated design (alignment doc + amended Layer-2 plan + execution plan + verification audits + INACTIVE harnesses). Specifically: validate the bundled F-1 design holds after Pinecone-coupling PASS, validate the Stage 2 PRE-RATIFICATION GATE handoff between File A and File B, validate the 5-stage sign-off sequence is still load-bearing post-amendment. Iterate until LGTM or 3 rounds. Outputs land in `reviews/` directory.
2. **SoT sync delta** — apply the 5 Current State Dashboard row updates to handoff; extend EOW addendum with 5 Wave 1b bullets; per-file commits per CLAUDE.md "one file per commit" rule.
3. **Wait on Josh** for the 3 user-gated items (P1 → P2 → P3 sequence; P1 unblocks P3, P2 runs in parallel).
4. **Wave 2 trigger**: Ramona huddle Mon 2026-05-11 (Stage 1 of sign-off checklist) → Stage 2 ratification ~Wed 2026-05-13 (with PRE-RATIFICATION GATE check that File B amendment landed — already true post-fb598bf) → Layer-2 v1 apply ~Thu 2026-05-14.

### Sequence diagram (post-exit)

```
[ExitPlanMode]
     │
     ▼
[/claudex:plan loop]──[3 rounds max]──► reviews/<date>-claudex-loop-N.md
     │ LGTM
     ▼
[T2.2 SoT delta sync] ──► handoff dashboard updates + EOW extension + 2 commits
     │
     ▼
[Wait on Josh]
     ├─[V-6 fire ~30 sec]──[PASS]──► [brief prep]──[Josh-auth]──► Slack DM to Ramona
     │                  └─[FAIL]──► STOP, redraft TL;DR + HB-4
     ▼
[Wave 2: Mon 2026-05-11 Ramona huddle (Stage 1 ack)]
     │
     ▼
[T3.0: Round 5 `matched_direct` induced-test fixture ~30 min] ──► [verify exec body shows matched_direct ✅]
     │  (per claudex R1 MED1: empirical baseline MUST land before T3.5; T4.4 negative-case fixture
     │   needs known-good `matched_direct` baseline to fire against)
     ▼
[Wave 3: T3.5 Stage 2 ratification ~Wed 2026-05-13]
     │
     ▼
[Wave 4: T4.3 Layer-2 v1 apply + T4.4 synthetic fixtures (alias-attribution + archive NOW() + negative-case NULL) ~Thu 2026-05-14]
```

---

## Operator Quick-Fire Navigation (post-T2a.1 EXECUTED 2026-05-07)

T2a.1 fired autonomously via webhook conversion (exec `29811`); recovery columns are live in `client_folder_registry`. Two remaining Manual Trigger fires (T1.1 + T2a.2) initially expected to require Josh's n8n UI per Option 1 — but **empirical UI fire test 2026-05-07 confirmed staticData regression affects BOTH trigger contexts, not just webhook**.

### 🚨 STATICDATA REGRESSION — UPGRADED FINDING (2026-05-07 post-UI-fire)

**Empirical evidence**:
- Webhook fire attempt (exec `29809`): TypeError `Cannot set properties of undefined (setting 'drive_token') [line 44]` at SA-JWT Mint node
- Manual Trigger UI fire attempt (Josh, 2026-05-07): IDENTICAL error — same node, same line, same TypeError
- Affected workflows: **V-6** (`UcNZzzo4hYuVUsEe`) + **F-7** (`5BC0wNfRc8E8aypm`) — both received the R2M2 refactor (commit `018c723`)
- Round5BQProbe NOT affected (uses closure-variable pattern, never refactored)

**Root cause**: claudex R2M2 token-leakage refactor used `$workflow.staticData.drive_token = <token>` and `$workflow.staticData.bq_token = <token>` as direct property assignments. **`$workflow.staticData` is not a writable surface in n8n's Code node runtime** — n8n provides `$getWorkflowStaticData('global')` as the function-based accessor; direct property assignment silently fails because the object itself is undefined until initialized via the function.

**Why validate_workflow passed**: validate_node + validate_workflow check syntax, not runtime semantics. Same runtime-vs-static gap CLAUDE.md flags: *"validate_node accepts mode-dependent runtime contract violations as static-valid. Always run a synthetic-test workflow fire as the runtime gate before declaring apply-ready."* The R2M2 refactor subagent didn't fire-test; relied on validate_workflow alone.

### Fix paths (3 options)

| Option | Approach | Cost | Pros | Cons |
|---|---|---|---|---|
| **A** (recommended unblocker) | Revert R2M2 refactor on V-6 + F-7 — restore original token-in-item-JSON pattern via `git revert 018c723` or targeted patch | ~10 min subagent | Working workflows immediately; allows T1.1 + T2a.2 to fire today | Re-introduces token-leakage into execution history (claudex R2M2 finding); document as known issue + revisit with Option B/C later |
| **B** | Re-refactor to use `$getWorkflowStaticData('global').drive_token` (correct n8n staticData API) | ~20 min subagent + synthetic test | Same security profile as original R2M2 intent; n8n-native pattern | Requires runtime fire-test; `getWorkflowStaticData` persists across runs which leaks tokens forward (token rotation needed) |
| **C** | Refactor to use n8n credentials (Generic OAuth2 / API Key cred) for HTTP Request auth instead of inline JWT mint | ~1 hour | Cleanest long-term; cred references never leak; standard n8n pattern | Requires creating new credentials; restructures both workflows; bigger change |

**Recommended sequence**:
1. **Now**: Apply Option A (revert) — unblocks T1.1 + T2a.2 immediately; ship working workflows for today's critical path
2. **Follow-up (~next session)**: Apply Option C as the proper long-term fix; document Option B as the n8n-native alternative if creds aren't viable

### Post-fix instructions for T1.1 + T2a.2

After Option A revert lands and V-6 + F-7 are restored to working state:

#### T1.1 — V-6 Cross-Tree ACL Probe (~30 sec)
1. n8n UI → Workflows → open `V-6-Cross-Tree-ACL-Probe` (ID `UcNZzzo4hYuVUsEe`)
2. Click "Execute Workflow" (orange button, top-right)
3. Wait ~30 sec; click into the new execution
4. Inspect "Audit Builder" node output — `verdict` field
5. Capture exec ID + verdict; report back as: *"V-6 fired, exec `<id>`, verdict `<PASS|FAIL|CAUTION>`"*

**Expected**: PASS verdict (all 6 folders ✅ teams@-only). PASS unblocks T1.3 brief send.

#### T2a.2 — F-7 Registry-MergeRefresh dry-run (~1 min)
1. n8n UI → Workflows → open `Registry-MergeRefresh` (ID `5BC0wNfRc8E8aypm`)
2. **Pin test input data** on the Manual Trigger node:
   ```json
   {
     "mode": "dry-run",
     "rows": [
       {
         "domain_key": "test-fixture-only.example",
         "new_drive_folder_id": "1xTestFolderID_nonexistent",
         "expected_old_drive_folder_id": "1xOldTestFolderID_nonexistent"
       }
     ]
   }
   ```
3. Click "Execute Workflow"
4. Wait ~1 min; click into the execution
5. Inspect "Audit Builder" node output — should show `mode: "dry-run"`, `applied: false`, parameterized SQL preview
6. Capture exec ID + audit summary; report back as: *"F-7 dry-run fired, exec `<id>`, audit looks `<expected|unexpected>`"*

**Expected**: SQL preview visible; no actual BQ write fired; PASS promotes F-7 from HARNESS-INCOMPLETE → OPERATIONAL.

### T1.1 — V-6 Cross-Tree ACL Probe (~30 sec)
1. n8n UI → Workflows → open `V-6-Cross-Tree-ACL-Probe` (ID `UcNZzzo4hYuVUsEe`)
2. Click "Execute Workflow" (orange button, top-right)
3. Wait ~30 sec; click into the new execution
4. Inspect "Audit Builder" node output — `verdict` field
5. Capture exec ID + verdict; report back as: *"V-6 fired, exec `<id>`, verdict `<PASS|FAIL|CAUTION>`"*

**Expected**: PASS verdict (all 6 folders ✅ teams@-only). PASS unblocks T1.3 brief send.

### T2a.2 — F-7 Registry-MergeRefresh dry-run (~1 min)
1. n8n UI → Workflows → open `Registry-MergeRefresh` (ID `5BC0wNfRc8E8aypm`)
2. **Pin test input data** on the Manual Trigger node (click the trigger node → "Set Mock Data" or the pin icon):
   ```json
   {
     "mode": "dry-run",
     "rows": [
       {
         "domain_key": "test-fixture-only.example",
         "new_drive_folder_id": "1xTestFolderID_nonexistent",
         "expected_old_drive_folder_id": "1xOldTestFolderID_nonexistent"
       }
     ]
   }
   ```
3. Click "Execute Workflow"
4. Wait ~1 min; click into the execution
5. Inspect "Audit Builder" node output — should show `mode: "dry-run"`, `applied: false`, parameterized SQL preview for the synthetic input
6. Capture exec ID + audit summary; report back as: *"F-7 dry-run fired, exec `<id>`, audit looks `<expected|unexpected>`"*

**Expected**: SQL preview visible; no actual BQ write fired; boundary normalization step returned 404 on test ID (graceful handling); `mode: 'dry-run'` confirmed. PASS promotes F-7 from HARNESS-INCOMPLETE → OPERATIONAL.

### Recommended order
1. **T1.1 first** (independent; gates T1.3 brief send)
2. **T2a.2 second** (depends on T2a.1 columns which are now live; promotes F-7 to OPERATIONAL)

Total wall-clock: ~2 min for both fires + reporting.

---

## Closing Note

Ramona's blueprint is the kind of operational maturity that's good for the company AND friendly to SB by happy accident of architectural choice. The work this doc describes is small, sequenced, and additive — no destructive changes, no SB pivots required. The pre-huddle ask is a 5-minute read for Ramona + 5 questions answered.

If the pre-huddle goes well, the longest gate item is F-1 (`archive_enforcement` flag bundled into Layer-2 v1) which is already on a known apply path. Everything else is hours-to-days, not weeks.

**Status when this doc lands**: Phase 4 of plan-mode workflow complete. Awaiting Josh review + ExitPlanMode approval. Post-approval: this doc gets committed to `reports/`; Ramona huddle scheduled; Open Questions resolved; Layer-2 v1 sequencing decided.

---

## WF-11 Node 14a-IF FALSE Recovery — Victim Recovery Workflow Plan (2026-05-11)

### Context (why this section exists)

Phase B investigation (2026-05-11, ~6h post-Deviation-#8-creation) confirmed H2 — a real production bug at Node 14a-IF FALSE branch caused silent-drop of WF-11 Path Z + unmatched items for ~45 hours (May 7 20:00Z → May 9 17:00Z). The bug was fixed at 2026-05-11T11:31Z via `addConnection Node 14a-IF FALSE → Node 16` (commit `83a40cc`).

**Two confirmed silent-drop victims** identified during Phase B audit need backfill via a one-shot recovery workflow:

| Victim | conferenceId | Recording fileId | Organizer | Drive copy? | Pinecone embed? |
|---|---|---|---|---|---|
| Gould \| AI Proficiency Training - Session #1 (2026-05-07) | `ucb-yiuy-cxs` | `1fT9XhcFF69rhHZWChXKR82WvWS2ikTU3` | CAIO Clients group (→ tina@ via §20.4 fallback) | ❌ missed | ❌ missed |
| Krez: Discovery Meeting Prep (2026-05-07) | `ebs-osqa-qwi` | `16T1dmk5kSiA3z4Ppc0NtzgcifC9qN1rC` | tina@chiefaiofficer.com | ❌ missed | ❌ missed |

Both are Path Z items (non-teams@ organizer). Per §20.4 + the just-applied fix, the recovery target state is **metadata-only Pinecone embedding to `caio-pending-review` namespace** (NOT a Drive copy — Path Z explicitly skips Drive operations).

### Workflow design

**Workflow name**: `WF11-Recovery-Node14aDeadend-OneShot-2026-05-11`
**Pattern reference**: Clone Krez Phase 1 `Krez-Recovery-Fix-A-and-E-OneShot` (`o20KTx3OFoiZvVx8`) — same one-shot recovery shape, different inputs

**Triggers**:
- Manual Trigger (canonical fire path; Josh-fired via n8n UI)
- Webhook trigger (TEMPORARY for autonomous fire via webhook-conversion; deactivated post-fire per [V-6, Registry-RecoveryColumns-Add, F-7] precedent)

**Node structure** (linear, ~6 nodes):

```
Webhook (TEMP) ─┐
                ├─→ Code: Mint tokens (BQ + OpenAI + Slack + Pinecone)
Manual Trigger ─┘                    │
                                     ▼
                       Code: Build victim records (2 hardcoded entries with full metadata)
                                     │
                                     ▼
                       Code: For-each-victim loop {
                         - HTTP POST → OpenAI /v1/embeddings (text-embedding-3-small)
                         - Build Pinecone vector record + metadata (mirror Node 17 schema)
                         - HTTP POST → Pinecone /vectors/upsert (caio-pending-review)
                         - HTTP POST → BQ insertAll conference_ledger
                           (source_workflow='WF-11-Recovery-Node14aDeadend-2026-05-11',
                            processing_status='embedded',
                            routingMode='metadata-only',
                            routingReason='path_z_metadata_only_recovery')
                         - HTTP POST → Slack chat.postMessage (PM Review template)
                       }
                                     │
                                     ▼
                       Code: Audit builder (per-victim outcomes + counts)
```

### Embedding text (mirror Node 17 in WF-11)

```
${title} ${meetingDate} ${attendeeEmails.join(' ')}
```

For Gould: `"Gould | AI Proficiency Training - Session #1" 2026-05-07 dmetrovich@gouldconstruction.com nikki@gouldconstruction.com cgeiman@gouldconstruction.com tina@chiefaiofficer.com mike@gouldconstruction.com tena@gouldconstruction.com teams@chiefaiofficer.com sherry@chiefaiofficer.com allison@chiefaiofficer.com agonterman@gouldconstruction.com guy@gouldconstruction.com`

For Krez Discovery: `"Krez: Discovery Meeting Prep " 2026-05-07 teams@chiefaiofficer.com`

### Pinecone record schema (mirror Node 17)

```json
{
  "id": "<recording_fileId>",  // see open decision below
  "values": [<embedding>],
  "metadata": {
    "source": "google_meet",
    "title": "<title>",
    "meetingDate": "2026-05-07",
    "organizerEmail": "<organizerEmail>",
    "fileId": "<recording_fileId>",
    "meeting_cluster_id": "<conferenceId>",
    "participant_emails": [<attendeeEmails>],
    "sensitivity": "restricted",  // fail-closed (no sb_category from WF-12)
    "owning_department": "unknown",
    "ingested_at": <epoch_seconds>,
    "sb_promoted_at": 0,
    "sb_reclassify_pending": true,
    "sb_classification_source": "immediate_failclosed",
    "recovery_source": "wf11_node14a_deadend_2026_05_11",
    "recovery_at": <epoch_seconds>
  }
}
```

Namespace: `caio-pending-review` (matches §20.4 + WF-11 default)

### BQ `conference_ledger` row schema

```sql
INSERT INTO `high-bee-492616-f4.single_brain_audit.conference_ledger` (
  conference_id, recording_id, recording_url, source_workflow, execution_id,
  processing_status, routing_mode, routing_reason,
  organizer_email, title, meeting_date, attendee_emails_csv,
  pinecone_namespace, pinecone_record_id,
  match_method, /* NULL — recovery row */
  discovered_at, last_updated_at
) VALUES (
  '<conferenceId>', '<recording_fileId>',
  'https://drive.google.com/file/d/<recording_fileId>/view?usp=drive_web',
  'WF-11-Recovery-Node14aDeadend-2026-05-11',
  'recovery-<timestamp>',
  'embedded',
  'metadata-only',
  'path_z_metadata_only_recovery',
  '<organizerEmail>', '<title>', '<meetingDate>', '<attendee_csv>',
  'caio-pending-review', '<pinecone_record_id>',
  NULL,
  CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()
)
```

### Slack PM Review DM (mirror Node 18a/18b template)

Channel: `C0ARQNZ2U5V` (`#single-brain-ops-alerts` per Krez Phase 1 ts log).

Template: Standard PM Review card with explicit "RECOVERY" prefix on the title to distinguish from fresh ingests. Buttons: `Promote: Client` / `Promote: Internal` / `Reject`. Patricia + Ramona click as normal; WF-11b-Promote handles the rest.

### Verification

Per CLAUDE.md "Verification discipline" + Krez Phase 1 verification pattern:

1. Pre-apply: validate workflow JSON via `n8n_validate_workflow` runtime profile
2. Hold INACTIVE post-build; surface for explicit Josh fire authorization
3. Fire via webhook-conversion OR Josh UI fire (Manual Trigger)
4. Post-fire: probe BQ for new rows (`SELECT * FROM conference_ledger WHERE source_workflow='WF-11-Recovery-Node14aDeadend-2026-05-11'`)
5. Post-fire: probe Pinecone for new records (search `caio-pending-review` namespace by fileId)
6. Post-fire: confirm Slack DMs landed (chat.history check or visual confirmation)
7. Patricia + Ramona click `Promote: Client` (or appropriate) on each card → standard WF-11b-Promote flow moves records to `caio-engagements` + updates BQ

### Critical files to be created

- `n8n workflow` — `WF11-Recovery-Node14aDeadend-OneShot-2026-05-11` (created via `n8n_create_workflow`; INACTIVE on creation)
- `active/verification/wf11-node14a-recovery-build-audit-2026-05-11.json` — build audit
- `active/verification/wf11-node14a-recovery-fire-audit-2026-05-11.json` — fire audit (post-fire)

### Reused patterns / utilities

- Node 16 (OpenAI Embedding) reference: `WF-11 IVkTrwmXcpuGDu6J` — text-embedding-3-small model + `predefinedCredentialType: openAiApi`
- Node 17 (Build Pinecone Record) reference: WF-11 — metadata schema + namespace handling + sensitivity fail-closed pattern
- Node 18 (Pinecone Upsert) reference: WF-11 — Pinecone API authentication + URL format
- SA-JWT mint pattern: F-7 `5BC0wNfRc8E8aypm` or CalendarList-Probe `86OOjUZZNHQDN4Kk` (both have token-in-item-JSON post-staticData-revert)
- Krez Phase 1 recovery: `Krez-Recovery-Fix-A-and-E-OneShot` (`o20KTx3OFoiZvVx8`) — exact shape match for one-shot embedding + BQ + Slack recovery

### Locked decisions (per AskUserQuestion 2026-05-11)

1. **Pinecone record_id format**: ✅ **Option A** — `<recording_fileId>` directly (matches WF-11 normal pattern; upsert-safe if naturally re-processed)
2. **Slack PM Review fire timing**: ✅ **Build INACTIVE now, fire post-huddle** — workflow stays INACTIVE post-build; fire deferred until after Drive Blueprint huddle concludes
3. **Slack PM Review wording**: Default — title preserved; **footer note** added: `"⚠️ Backfill: this recording was silently dropped by WF-11 Node 14a-IF FALSE dead-end (fixed 2026-05-11). Recovery via WF-11-Recovery-Node14aDeadend-2026-05-11."` for transparency to Patricia + Ramona at click-time

### Sequence after ExitPlanMode approval

1. **Build phase** (this session, ~10 min):
   - Create workflow via `n8n_create_workflow` with 2 hardcoded victim records + locked-decision options
   - Validate via `n8n_validate_workflow` runtime profile
   - Verify workflow is INACTIVE (default for new workflows)
   - Write `active/verification/wf11-node14a-recovery-build-audit-2026-05-11.json`
   - Commit (`verify(wf-11): recovery workflow built INACTIVE for 2 silent-drop victims`)
2. **Fire phase** (post-huddle, separate user OK):
   - Josh pings "fire recovery" → autonomous fire via webhook-conversion OR Josh UI fire
   - Post-fire: BQ + Pinecone + Slack verification probes
   - Patricia + Ramona PM Review clicks → standard WF-11b-Promote flow
   - Workflow deactivated post-fire (one-shot pattern)
   - Write fire audit JSON + commit

### Status when this section lands

Plan ready for ExitPlanMode approval. Decisions 1+2+3 locked. Post-approval: build proceeds with workflow staying INACTIVE; fire deferred until Josh signals "fire recovery" post-huddle.

---

## WF-11 Recovery Workflow — Post-Fire Heterogeneous Verification Remediation (2026-05-11)

### Context

Recovery workflow `WF11-Recovery-Node14aDeadend-OneShot-2026-05-11` (`7FKIpNbe0EF2y1By`) FIRED successfully at 2026-05-11T13:09:13Z (audit `wf11-node14a-recovery-fire-audit-2026-05-11.json`) — 2/2 victims (Gould training + Krez Discovery) backfilled to Pinecone `caio-pending-review` + BQ `conference_ledger` + Slack PM Review DMs landed. Workflow deactivated post-fire per one-shot pattern.

User then invoked the `/Subagent Verification` skill. A fresh-context Claude reviewer agent (general-purpose, sonnet, no implementation-side bias) audited the Phase B fix + recovery workflow chain and returned 3 MAJOR + 3 MINOR + 1 NIT.

User then requested a **second adversarial pass via Codex** (different model family, validate-plans MCP, read-only sandbox) to surface what the Claude reviewer's same-family blind spots missed. Codex returned **3 CRITICAL** + 5 MAJOR findings that materially change the remediation plan — including one finding where the Claude reviewer's R2 was **backwards** and would have broken GDPR-compliant DSAR if auto-executed.

### Findings reconciliation (Claude reviewer vs Codex)

| Finding | Claude reviewer | Codex verdict | Truth |
|---|---|---|---|
| Slack `action_id: 'promote_client'` mismatch | R1 MAJOR — falls through silently | CRITICAL (Finding #4) — does NOT fall through; parser does `actionId.startsWith('promote_')` → `category = actionId.replace('promote_', '')` → category becomes `'client'` (not `'client_fulfillment'`) → routes to a category that may not be in WF-11b allowlist → likely promote-blocked OR mis-categorized | ✅ Codex is right. Patch action_id to exact `promote_client_fulfillment`. |
| Slack button `value` payload | NOT FLAGGED | CRITICAL (Finding #1) — recovery sends JSON blob `{action, fileId, conferenceId, namespace}` as `value`; WF-11b-Commands reads `const recordId = action.value` as plain string, no `JSON.parse`. So even with action_id fixed, the JSON blob is used as Pinecone record_id and lookup fails. | ✅ Codex caught a CRITICAL the Claude reviewer missed entirely. Patch `value: String(fileId)` per [reports/indexed-spinning-steele.md:1619](indexed-spinning-steele.md#L1619). |
| Pinecone `participant_emails` as array vs CSV | R2 MAJOR — wants CSV string | MAJOR Finding #7 — Claude reviewer is BACKWARDS. Production schema uses ARRAY. DSAR Art. 17 runbook uses `participant_emails: {'$in': [...]}` Pinecone filter and `IN UNNEST(participant_emails)` BQ query — both require array. Converting to CSV would BREAK GDPR-compliant erasure for these 2 records. | ✅ Codex is right. Verified via [active/verification/art_17_erasure_test_runbook.md:132](../active/verification/art_17_erasure_test_runbook.md#L132). Recovery workflow's array shape is CORRECT. R2 fix is REJECTED. |
| BQ `insertErrors` not thrown | R3 MAJOR — silent-failure latent | MAJOR Finding #8 — guard inside per-victim try/catch may still be swallowed; partial-state risk (victim 1 done, victim 2 throws mid-loop) | ✅ Both correct. Refine fix: collect per-victim outcomes, hard-fail at end-of-loop with all-or-nothing semantics. |
| chat.delete-then-re-fire sequencing | Step 1 → Step 3 | CRITICAL Finding #2 — `chat.update` exists as non-destructive alternative; if re-fire fails mid-sequence, no PM Review surface exists for either record | ✅ Codex is right. Switch to `chat.update` primary path; fall back to "post new + verify + delete old" if update fails. Plus Codex Finding #6 — re-firing the workflow upserts to same Pinecone record_id; Pinecone upsert REPLACES entire record (not merge), so if Patricia/Ramona already clicked something or any state moved post-fire, re-fire is destructive. |
| Patricia/Ramona may have already clicked | NOT FLAGGED | CRITICAL Finding #3 — `promote_internal` and `reject` were already valid keys per [indexed-spinning-steele.md:1625-1632](indexed-spinning-steele.md#L1625); if either was clicked between fire (13:09Z) and verification, re-firing destroys completed state | ✅ Codex caught a CRITICAL the Claude reviewer missed. Mandatory preflight: query WF-11b-Commands/WF-11b-Promote executions since 2026-05-11T13:09Z + check BQ for `promoted`/`rejected` rows + check Pinecone `caio-engagements` for either record_id BEFORE any mutation. |
| BQ ledger duplication on re-fire | NOT FLAGGED | MAJOR Finding #5 — `conference_ledger` is append-only by design; re-fire creates 2nd row per victim with new `execution_id`; BQ `insertId` dedupe is best-effort | ✅ Codex caught a MAJOR. Either skip re-fire entirely (preferred — Slack-only repair via `chat.update`) OR add pre-insert SELECT guard keyed on `(source_workflow, recording_id)`. |
| `sb_promoted_at: 0` correctness | Implicit (not flagged) | MINOR Finding #9 — `0` is the correct unpromoted sentinel per design | ✅ Keep as-is. |

### Revised understanding

**The Claude reviewer surfaced the right symptom but the wrong cure.** Three of seven Claude findings need correction:
- R1's "silent fall-through" framing was wrong (actual: mis-categorized promote) — Codex sharpened
- R2's "array → CSV" fix was actively harmful (would break DSAR) — Codex inverted
- The destructive `chat.delete + re-fire` sequence was the wrong primary path — Codex replaced with `chat.update`

**The Codex pass also surfaced 2 net-new CRITICAL findings**:
- Button `value` JSON blob vs plain-string contract violation
- Already-clicked-button preflight (Patricia/Ramona had ~8 hours of opportunity between fire and verification)

### MINOR + NIT findings (deferred unless trivial)

| # | Severity | Finding | Disposition |
|---|---|---|---|
| C-MIN-1 | 🟡 MINOR (Claude R4) | Node 14a-IF naming says "Has copiedFileId?" but routes via inverted logic | **Defer** — naming change ripples through 21+ doc surfaces |
| C-MIN-2 | 🟡 MINOR (Claude R5) | Krez Discovery embed text is low-quality (64 chars, single internal attendee) | **Accept** — record exists for retrieval-by-fileId; Krez Phase 1 manual ingest covers semantic surface |
| C-MIN-3 | 🟡 MINOR (Claude R6) | Slack mrkdwn injection vulnerability in organizer email | **Accept-with-note** — safe given internal organizers; add invariant comment |
| C-MIN-4 | 🟡 MINOR (Claude R7) | Redundant JSON round-trip on button value | **Superseded by Codex Finding #1** — value will become plain `String(fileId)`, no JSON at all |
| X-MIN-1 | 🟡 MINOR (Codex #9) | `sb_promoted_at: 0` is the correct unpromoted sentinel | **Accept** — keep as-is |

### Revised remediation sequence (gated on user OK — production mutations)

The original "delete-then-re-fire" sequence is **REJECTED** per Codex Findings #2 + #3 + #5 + #6. New primary path is **`chat.update` with mandatory preflight + Pinecone partial setMetadata if needed**, avoiding any destructive re-fire unless preflight surfaces an unrecoverable state.

```
[User OK to proceed]
     │
     ▼
[PREFLIGHT (mandatory, halt on RED)]
     │  P1. Live-fetch WF-11b-Commands jsCode (n8n_get_workflow NfLSIdqasBabiPWx)
     │      Confirm exact dispatch behavior:
     │       - actionId === 'reject' → category=null
     │       - actionId.startsWith('promote_') → category = actionId.replace('promote_','')
     │       - else → throw 'Unknown action_id'
     │      Confirm value contract: const recordId = action.value (plain string, no JSON.parse)
     │
     │  P2. Live-fetch WF-11b-Promote jsCode (n8n_get_workflow 90AxnfJckVb1X2Z1)
     │      Confirm category allowlist (client_fulfillment, internal, etc.) — does 'client' pass or block?
     │
     │  P3. Check already-clicked state:
     │      - n8n_executions on NfLSIdqasBabiPWx since 2026-05-11T13:09Z — any execs reference
     │        recording_id 1fT9XhcFF69rhHZWChXKR82WvWS2ikTU3 or 16T1dmk5kSiA3z4Ppc0NtzgcifC9qN1rC?
     │      - BQ: SELECT * FROM conference_ledger WHERE recording_id IN (...)
     │        AND source_workflow LIKE 'WF-11b-%' AND processing_status IN ('promoted','rejected')
     │      - Pinecone fetch by id in caio-engagements namespace for both recordingFileIds
     │
     │  Decision tree:
     │   - All 3 probes RED (no clicks, no promote, no engagement) → proceed to chat.update path
     │   - ANY probe shows promoted/rejected → STOP, this record is done; skip remediation for it
     │   - Probes show "click but no promote" (parser threw) → chat.update path, but log the failed
     │     attempt in the remediation audit
     │  ~10 min
     ▼
[STEP 1: chat.update (preferred non-destructive path)]
     │  For each pending record (Gould ts=1778504951.460099, Krez Discovery ts=1778504953.067569):
     │    POST to slack.com/api/chat.update with:
     │     - channel: C0ARQNZ2U5V
     │     - ts: <original>
     │     - blocks: [header + section + section + context + actions]
     │       where actions buttons have:
     │         - action_id: 'promote_client_fulfillment' (corrected per WF-11b parser convention)
     │         - action_id: 'promote_internal'
     │         - action_id: 'reject'
     │         - value: String(recordingFileId)  ← plain string, NOT JSON blob
     │     - Footer note: append "(updated 2026-05-11 post-Subagent+Codex verification)"
     │       so reader knows the buttons are fresh, original DM ts preserved for audit
     │
     │  If chat.update succeeds → SKIP Step 2 entirely (no re-fire needed)
     │  If chat.update fails (e.g., Slack message edit window exceeded, perm changes) →
     │   Fall back to Step 2-alt: post new corrected DM first → verify → delete old DM
     │  ~5 min
     ▼
[STEP 2: ONLY IF chat.update failed — controlled replacement]
     │  Step 2a: chat.postMessage corrected DM (new ts)
     │  Step 2b: Verify new DM action_ids via chat.history inspection
     │  Step 2c: chat.delete old DM (ts=1778504951.460099 / 1778504953.067569)
     │   — only after Step 2b confirmed success — never delete before replacement verified
     │  ~10 min (only if reached)
     ▼
[STEP 3: Pinecone metadata sanity check]
     │  fetch both record_ids in caio-pending-review
     │  Confirm:
     │   - participant_emails is ARRAY (per DSAR contract) ← R2 finding REJECTED, no setMetadata
     │   - sensitivity = 'restricted'
     │   - sb_reclassify_pending = true
     │   - sb_promoted_at = 0
     │   - recovery_source = 'wf11_node14a_deadend_2026_05_11'
     │  No mutation; this is a read-only confirmation that current state is downstream-correct
     │  ~3 min
     ▼
[STEP 4: BQ state confirmation (no mutation)]
     │  SELECT recording_id, processing_status, source_workflow, discovered_at
     │  FROM conference_ledger
     │  WHERE recording_id IN (<both fileIds>)
     │  ORDER BY discovered_at
     │  Confirm: 2 rows, source_workflow='WF-11-Recovery-Node14aDeadend-2026-05-11',
     │   processing_status='embedded', no duplicate rows
     │  ~2 min
     ▼
[STEP 5: Patch recovery workflow source for future clones]
     │  Update workflow 7FKIpNbe0EF2y1By Code: Process All Victims jsCode:
     │   - action_id values: 'promote_client_fulfillment' | 'promote_internal' | 'reject' (3 strings)
     │   - value payload: String(v.recordingFileId)  (NOT JSON)
     │   - Move BQ insertErrors throw guard to END-OF-LOOP (per Codex Finding #8):
     │     Collect per-victim outcomes, hard-throw only after loop completes if any failures
     │   - Add a comment block: "WF-11b-Commands contract — see indexed-spinning-steele.md:1611-1635
     │     for value+action_id shape; do not change without re-validating against parser"
     │  Single atomic n8n_update_partial_workflow call
     │  Workflow remains INACTIVE post-patch (no fire) — patch is for future clones, not re-fire
     │  ~15 min
     ▼
[STEP 6: Validate patched workflow]
     │  n8n_validate_workflow runtime profile
     │  Confirm 0 errors, expected warnings only (validateNode against schema)
     │  ~2 min
     ▼
[STEP 7: Write remediation audit]
     │  active/verification/wf11-node14a-recovery-remediation-audit-2026-05-11.json
     │  Sections:
     │   - preflight_probe_results: WF-11b-Commands snapshot ts + dispatch behavior + click-state evidence
     │   - claude_reviewer_findings: 3 MAJOR + 3 MINOR + 1 NIT verbatim
     │   - codex_reviewer_findings: 3 CRITICAL + 5 MAJOR + 1 MINOR verbatim
     │   - reconciliation: which Claude findings were sharpened/inverted/accepted by Codex
     │   - actions_taken: chat.update payloads, before/after Slack block JSON, workflow patch diff
     │   - actions_not_taken: re-fire (avoided per Codex), participant_emails CSV conversion (avoided), chat.delete (preferred chat.update)
     │   - downstream_verification: Pinecone fetch results, BQ select results
     │   - lessons: heterogeneous-reviewer thesis validated (Codex caught what Claude missed)
     │  ~15 min
     ▼
[STEP 8: Update Deviation #8 with remediation addendum]
     │  docs/SingleBrain_SOP_Deviations.md
     │  Add §C4 Remediation Notes:
     │   - Subagent Verification surfaced 3 MAJOR; Codex re-verification surfaced 3 CRITICAL + corrected 1 Claude finding (R2 was backwards)
     │   - Repair via chat.update (not chat.delete + re-fire) per Codex Finding #2
     │   - Lessons-learned: pre-fire R1+R2+R3+R7 chain did not include downstream-consumer probe;
     │     mitigation hook for next clone per feedback_live_surface_receipts.md pattern
     │  ~10 min
     ▼
[STEP 9: Per-file commits per CLAUDE.md git rules]
     │  Sequence: workflow patch audit → remediation audit → Deviation #8 addendum → plan-file update
     │  ~5 min
```

**Total estimated wall-clock**: ~50-70 min (10 preflight + 5 chat.update + 5 verifications + 15 workflow patch + 15 audit + 10 Deviation + 5 commits + buffer for fallback path if chat.update fails).

### Critical files to modify

| File | What changes |
|---|---|
| Slack messages (ts `1778504951.460099` + `1778504953.067569`) | `chat.update`: corrected action_id + plain-string value + freshness footer note |
| n8n workflow `7FKIpNbe0EF2y1By` Code: Process All Victims jsCode | Patch action_ids (3 strings) + value payload (plain string) + insertErrors end-of-loop guard + invariant comment block. Workflow remains INACTIVE — patch is for future clones, no re-fire. |
| `active/verification/wf11-node14a-recovery-remediation-audit-2026-05-11.json` | NEW: full Claude+Codex finding reconciliation + preflight probe evidence + chat.update payloads + downstream verification results |
| `docs/SingleBrain_SOP_Deviations.md` | Deviation #8 §C4 Remediation Notes addendum |
| `reports/head-of-operations-is-gleaming-globe.md` (this file) | Final status update + T-tier closure note |

### Verification (end-to-end after remediation)

1. **Preflight RED-on-mutation**: if any record was already promoted/rejected, that record's row in remediation audit shows "skip" with link to the WF-11b-Commands exec body that handled the click
2. **Slack state (post chat.update)**: `chat.history` on `#single-brain-ops-alerts` shows 2 messages at original ts values, now with `action_id` strings = `['promote_client_fulfillment','promote_internal','reject']` and `value` strings = recordingFileIds
3. **Pinecone state (unchanged from fire)**: `fetch` on both record IDs in `caio-pending-review` confirms `participant_emails` is array (DSAR contract preserved), other metadata fields per build-audit schema
4. **BQ state (unchanged from fire)**: 2 rows under source_workflow='WF-11-Recovery-Node14aDeadend-2026-05-11', no duplicates
5. **Patched workflow validation**: `n8n_validate_workflow` runtime profile returns 0 errors on the updated jsCode
6. **End-to-end gate (deferred until Patricia/Ramona action)**: clicks on corrected buttons fire WF-11b-Commands → category='client_fulfillment' parsed correctly → WF-11b-Promote moves record to `caio-engagements` → new BQ row with `source_workflow='WF-11b-Promote'` + `processing_status='promoted'` → WF-13 query returns the recording

### Lesson-learned hook (for future plan iterations)

Three lessons from this verification chain:

1. **Same-family reviewers share blind spots.** The Claude reviewer's R2 finding was confidently wrong (array → CSV) because it pattern-matched on production WF-11 Node 17 surface read without tracing through to DSAR's Article 17 erasure requirement. A second Claude reviewer would likely have hit the same blind spot. Codex (different model family, different training corpus, different probing instinct) inverted the finding by tracing to the GDPR-runbook surface.
2. **Repair primitives matter.** Defaulting to "delete + re-do" instead of "edit in place" (`chat.delete` vs `chat.update`) is a Claude-side tendency that introduces destructive risk; Codex's instinct to prefer non-destructive primitives is the cheaper-safer path.
3. **Pre-fire review must probe downstream consumers, not just self-surface.** R1+R2+R3+R7 chain audited the recovery workflow against ITS spec — none ran against WF-11b-Commands' parser as a downstream consumer. Same pattern as `feedback_live_surface_receipts.md` (Krez Phase 1: 5 root causes, 0 caught by review). **Mitigation for next clone**: pre-fire checklist must include "grep downstream consumer parser for expected dispatch keys + value payload shape" alongside existing live-surface gates.

### Status when this section lands

Plan ready for ExitPlanMode approval. Remediation steps NOT executed — production mutations (`chat.update` on operator-visible DMs + workflow source patch) gated on explicit Josh authorization. The 9-step sequence above runs as a single coordinated wave; total ~50-70 min including preflight, audit, Deviation addendum, and commits.
