# Round 5 `matched_direct` Organic/Induced-Test Spec — G-A Criterion 2 Closure

**Date authored**: 2026-05-15
**Branch**: `feature/wf-11-meet-recording-sync`
**Purpose**: verify WF-11 Node 13's `matched_direct` routing branch, preferably via organic production traffic, or by constructing a synthetic test meeting that satisfies all its preconditions. Closes G-A criterion 2 (per Phase 10 §10.6 + Phase 11 §11.3.4) — the last remaining gate blocking G-B Layer-2 v1 apply.

**Status**: COMPLETE — PASS + cleanup (2026-05-28). Organic Krez fast-path did **NOT** pass (`active/verification/round5-organic-krez-check-2026-05-27.json`; inspected through the 19:30Z tick, only real-processing exec was Gould `path_z_metadata_only`). The controlled repeat induced test using a temporary `humanintheloop.ph` registry row PASSED in WF-11 exec `71889` (`2026-05-27T20:30:05Z`): `Node 13 - Route to Client Folder` emitted `routingReason: "matched_direct"`, `routingMode: "drive-copy"`, `matchedEmail: "josh@humanintheloop.ph"`, `clientFolderId: "16Uac_fGZjnEu6GvdEhYwWusDmBy5z-CG"`, and `BQ: Build ghl_matched Row` wrote `processing_status: "ghl_matched"`. Registry cleanup is complete via guarded rollback workflow `JPUUDPUjw2uYILb1` (1 row deleted, post-verify 0 rows); Slack/Pinecone PM-review cleanup was operator-reported via Reject. Remaining manual cleanup is Drive trash for test folder/file if still visible.

**Primary evidence**:
- PASS receipt: `active/verification/round5-humanintheloop-induced-test-pass-2026-05-28.json`
- Temp-row insert receipt: `active/verification/round5-humanintheloop-registry-insert-2026-05-28.json`
- Cleanup receipt: `active/verification/round5-humanintheloop-cleanup-2026-05-28.json`
- Organic Krez NOT_PASS receipt: `active/verification/round5-organic-krez-check-2026-05-27.json`

---

## Why this spec exists

G-A criterion 2 requires ≥1 cumulative organic `matched_direct` fire to declare SATISFIED. Per EOW 2026-05-15 Step 2.10 probe, 3 long-duration WF-11 execs this week (`34418`/`34528`/`35454`) all routed `ghl_matched`, not `matched_direct`. CAIO's organic traffic pattern is predominantly client-organized recurring meetings (`tina@`, `ramona@` as organizers) — the `matched_direct` path requires `teams@chiefaiofficer.com` as organizer.

Waiting for organic traffic to produce a `matched_direct` fire is non-deterministic (could be 1 week, could be 1 month). The 2026-05-27 handoff identified one near-term exception: **Krez Group | Weekly AI Council Call (Wed 2026-05-27 11am PT / ~18:00Z)** is organically `matched_direct`-eligible if recorded, because WF-11 Node 8's group-calendar fallback can make `teams@chiefaiofficer.com` the effective organizer and `krezgroup.com` is already in `client_folder_registry`. Check that organic execution first. If it is absent or does not PASS, the induced-test remains the forcing function: ~30 min wall-clock to manufacture the conditions deterministically.

This induced-test was conceptually scheduled in [EOW 2026-05-01 §9b line 182](../docs/SingleBrain_EOW_2026_05_01.md#L182) (Mon May 4 Priority 1) but the spec was never authored. Authoring now, post-Deviation-#10, because G-A criterion 2 is the SINGLE remaining blocker for the downstream chain.

---

## Organic Krez fast-path (check before induced test)

This path mutates nothing. It only reads WF-11 executions after the Krez 11am-PT call window.

1. List recent successful WF-11 executions:

```
mcp__n8n-direct__n8n_executions(action: list, workflowId: 'IVkTrwmXcpuGDu6J', status: success, limit: 20)
```

2. Look for the first post-call real-processing tick after the recording could have landed. The handoff expected ~18:30Z or ~19:00Z on 2026-05-27. Ignore empty fast-exit ticks around ~1.3s duration; inspect any execution whose duration is >2s and whose `startedAt` is after the call/recording window.

3. Fetch only the discriminating nodes:

```
mcp__n8n-direct__n8n_executions(
  action: get,
  id: <exec_id>,
  mode: filtered,
  nodeNames: ['Node 13 - Route to Client Folder', 'BQ: Build ghl_matched Row'],
  itemsLimit: 2
)
```

**PASS condition**: `Node 13 - Route to Client Folder` output includes `routingReason: "matched_direct"`. `BQ: Build ghl_matched Row` is supporting evidence only; its `processing_status: "ghl_matched"` is shared by multiple matched routes and is not the discriminator.

If PASS:
- Update §12.4 G-A criterion 2 status row from `PENDING` to `SATISFIED` with exec ID, timestamp, organizer/effective-organizer basis, and matched domain `krezgroup.com` in [i-ll-be-attaching-you-sequential-meerkat.md](i-ll-be-attaching-you-sequential-meerkat.md).
- Update Tracker row(s) that still carry G-A criterion 2 / Round 5 as an open prerequisite.
- Do **not** run the induced test.

If NOT PASS:
- Keep G-A criterion 2 open.
- Record the inspected exec ID(s) and observed routing reason.
- Use the induced-test procedure below as the controlled fallback, with explicit Josh authorization.

---

## Preconditions Node 13 requires for `matched_direct`

Per [reports/phase1-cutover-spec-round5-amendment.md](../reports/phase1-cutover-spec-round5-amendment.md) (Round 5 Node 13 design):

1. **Organizer email == `teams@chiefaiofficer.com`** — the Meet API conference must report `teams@` as the meeting organizer (NOT a client-organized meeting).
2. **At least one participant from a domain registered in `client_folder_registry`** — the registry has 6 active rows as of 2026-05-07; operator must include at least one external participant whose email domain matches one of those `domain_key` values.
3. **Meeting must be recorded** — recording enabled in the Meet UI before/during the call; recording landed in Drive within ~15 min of meeting end.
4. **Drive `fileId` resolvable via Meet API `conferenceRecords.recordings`** — Meet's standard recording artifact pipeline (no special permissions beyond DWD `meetings.space.created` which is granted).
5. **WF-11 schedule trigger fires within recording's discovery window** — WF-11 polls every 30 min; recording must persist long enough to be picked up.

If all 5 hold, Node 13's `domain_key` lookup against `client_folder_registry` returns a hit, routing decision = `matched_direct`, recording is copied to the matched client's Drive folder, BQ ledger row written with `routingReason: matched_direct`.

---

## Pre-fire receipts (Josh executes; ~5 min)

Before scheduling the test meeting, verify the live state of preconditions:

| Receipt | Probe | PASS condition |
|---|---|---|
| **R1: registry has rows** | `SELECT domain_key, display_name, drive_folder_id FROM \`high-bee-492616-f4.single_brain_audit.client_folder_registry\` LIMIT 10` (note: the table has **no `active` column** — empirically confirmed 2026-05-27, schema is `domain_key, display_name, drive_folder_id, created_at, merged_from_legacy_folder_ids, bootstrap_source, last_routed_at, recovery_source, recovery_at, archive_enforcement`; do NOT add `WHERE active = true` — it errors) | ≥1 row returned with usable `domain_key` |
| **R2: identify test domain** | From R1 output, pick ONE `domain_key` Josh can plausibly invite a real person from — e.g., a friendly client whose Gmail / Workspace is on `<chosen>.com` | Josh confirms availability of test participant (5-min call OR async "join my meeting to test something") |
| **R3: WF-11 currently active** | Already verified by /sb-eow 2026-05-15 — `IVkTrwmXcpuGDu6J` active, 100% green sampled 100 execs; node names `Node 13 - Route to Client Folder` + `BQ: Build ghl_matched Row` re-confirmed present 2026-05-27 | ✅ verified |
| **R4: teams@ DWD scope** | Verified by Path D Stage 1a induced-test (2026-04-30 exec 24252) — DWD impersonating `teams@chiefaiofficer.com` works | ✅ verified |

**Live registry state (probed 2026-05-27, read-only)**: 6 rows, all with usable `domain_key`s — `outback-inc.com` (Outback Inc), `frazerbilt.com` (Frazerbilt), `gouldconstruction.com` (Gouldconstruction), `debconstruction.com` (Debconstruction), `baseplane.ai` (Baseplane), `krezgroup.com` (Krez Group). The 6-row count is unchanged from 2026-05-07. R1 verdict: PASS.

---

## Test procedure (Josh executes; ~30 min wall-clock)

### Step 1: Schedule the test meeting (~2 min)

- **Organizer**: `teams@chiefaiofficer.com` (Josh logs in OR uses Calendar API)
- **Title**: `[INDUCED-TEST] Round 5 matched_direct — DELETE-CANDIDATE 2026-05-15`
- **Duration**: 2-3 min minimum (long enough that Meet generates a recording artifact)
- **Participants**: `teams@chiefaiofficer.com` + 1 external participant from R2's chosen registered domain
- **Recording**: enable Meet recording when meeting starts (or auto-record if calendar event sets `recordingEnabled: true`)

### Step 2: Conduct the meeting (~3-5 min)

- Both participants join
- Recording starts and runs for ≥60 seconds (verify recording icon visible)
- Either participant explicitly ends the meeting (do not let auto-end stall the recording)

### Step 3: Wait for recording artifact (~5-15 min wall-clock)

- Meet recording → Drive copy is typically 5-15 min depending on meeting length
- Recording lands in `teams@chiefaiofficer.com`'s "Meet Recordings" folder OR the configured destination
- WF-11 schedule trigger fires every 30 min on the `:00` and `:30` minute marks — wait for the next tick after the recording lands

### Step 4: Verify Node 13 routing decision (~3 min)

```
mcp__n8n-direct__n8n_executions(action: list, workflowId: 'IVkTrwmXcpuGDu6J', status: success, limit: 5)
```

Look for the exec where `startedAt` is within ~30 min after the meeting ended. Then:

```
mcp__n8n-direct__n8n_executions(
  action: get,
  id: <exec_id>,
  mode: filtered,
  nodeNames: ['Node 13 - Route to Client Folder', 'BQ: Build ghl_matched Row'],
  itemsLimit: 2
)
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

### Step 5: Post-fire artifact handling (~5 min)

If PASS:
- (Sanity check) Re-run the Step 4 decision table against the captured exec output; confirm verdict cell = ✅ PASS before proceeding with §12.4 flip — protects against ambiguous-text-mis-reading at the operator stage
- Update §12.4 G-A criterion 2 status row from 🔒 PENDING → ✅ SATISFIED with exec ID + meeting timestamp + organizer + matched domain (`reports/i-ll-be-attaching-you-sequential-meerkat.md`)
- Tracker commit: `tracker: G-A criterion 2 SATISFIED via induced-test 2026-05-15 — exec <id> matched_direct organic fire`
- The recording artifact in Drive should be MARKED for cleanup: append `[DELETE-CANDIDATE 2026-05-15]` to the recording filename via Drive UI (manual ~30 sec)
- Slack DM in PM Review queue (if Patricia/Ramona triggered) — explicitly mark as test data: thread-reply "[INDUCED-TEST recording — disregard for review queue]" within 5 min of the DM landing
- Pinecone record (if upserted to `caio-pending-review`) — log the record ID for later targeted deletion via `delete-records` (Krez recovery pattern)

If FAIL:
- Do NOT flip G-A criterion 2 to SATISFIED
- Capture the exec ID + failure mode (registry lookup output, alternative routing reason)
- Open investigation per failure mode — likely additive: small Node 13 patch or registry data correction
- Re-fire after fix

---

## R1 review checklist (~10 min)

R1 = code-mechanics review. Run before authorizing fire.

- [ ] Pre-fire R1 receipt confirms registry has ≥1 active row with usable `domain_key` (Josh)
- [ ] R2 chosen domain is plausibly inviteable as test participant (Josh)
- [ ] `[INDUCED-TEST] Round 5 matched_direct — DELETE-CANDIDATE 2026-05-15` title contains the DELETE-CANDIDATE flag so the recording is grep-able for cleanup
- [ ] Step 4 verification probe is `mode: filtered` not `mode: full` (avoids pulling full exec payload into context)
- [ ] Step 5 post-fire artifact handling enumerates ALL operator-visible state mutations (Drive recording, Slack DM, BQ ledger, Pinecone record) — none should silently persist as production data

## R3 review checklist (~10 min)

R3 = pre-apply live-MCP-schema-vs-spec gate (per CLAUDE.md). Run before authorizing fire.

- [ ] `mcp__n8n-direct__n8n_executions(action: get, ...)` parameter shape valid per MCP schema (verified via `tools_documentation`)
- [ ] Node names `'Node 13 - Route to Client Folder'` and `'BQ: Build ghl_matched Row'` exist in WF-11 (`IVkTrwmXcpuGDu6J`) — verify via `mcp__n8n-direct__n8n_get_workflow` mode=structure if any name is uncertain. R3 pre-flight on 2026-05-19 empirically confirmed these are the canonical names; the prior stale list (`'Node 13 - Routing'`, `'Node 13'`, `'BQ: Build matched_direct Row'`) does not match production
- [ ] `matched_direct` is the canonical lowercase enum literal (verified against Round 5 spec) — typos (`Matched_Direct`, `MATCHED_DIRECT`) would silently fail the PASS condition check
- [ ] Drive recording auto-cleanup is feasible via filename `[DELETE-CANDIDATE 2026-05-15]` grep, OR if not, Drive UI manual deletion is on Josh's TODO list

## R7 review (privacy-compliance check) — N/A

This induced-test mutates production state minimally:
- 1 Drive recording (cleanup path: rename + manual delete)
- 1 BQ `conference_ledger` row (acceptable; matches normal recording-processing pattern)
- 0 PII exposure beyond what the chosen test participant already accepted by accepting the meeting invitation
- The Slack DM (if PM Review triggered) explicitly tagged as test data per Step 5

No CalECPA/BIPA/GDPR surface change vs normal recording processing. R7 not required.

---

## Out of scope

- Re-firing on Node 13 patch (this is a fire-once test; future patches get their own spec)
- Validation of all 6 active registry rows (this test fires only one domain — the others are validated by organic traffic over time)
- Branch merge `feature/wf-11-meet-recording-sync` → `main` (separate decision per EOW 2026-05-01 §9b line 176; gated on this test PASS but not part of this spec)
- Stage 1b WF-11 errorWorkflow (gated on this test PASS; separate spec)

---

## Acceptance criteria

The induced-test is considered COMPLETE when ALL of:

1. ✅ Step 4 verification confirms `"routingReason": "matched_direct"` in Node 13 output
2. ✅ BQ `conference_ledger` row written with `processing_status: "ghl_matched"` (the shared matched-row builder writes this for all matched routing reasons; the `matched_direct` discriminator lives in the corresponding WF-11 execution's Node 13 output, NOT on the BQ row — cross-reference via `execution_id` field on the row)
3. ✅ §12.4 G-A criterion 2 row flipped to SATISFIED with evidence link
4. ✅ Tracker/SoT sync landed for Round 5 and A3 blocker state
5. 🟡 Test Drive artifacts: temp registry row deleted; operator still needs to trash folder `16Uac_fGZjnEu6GvdEhYwWusDmBy5z-CG` and copied file `1OSMgeb6FNZDU6GEyGoBXFoJnqQbZNQL3` if still visible
6. ✅ PM Review DM/Pinecone record cleanup operator-reported via Slack Reject (`1JUyKbAibCuaweIGSB1BYDO-jZMofLKlA`)

Post-completion:
- G-A criterion 2 is empirically satisfied. G-A overall is now SATISFIED (3/3) in the live tracker.
- A3 no longer carries Round 5 as a blocker. Remaining A3 work is receipt/fire-prep: re-run `sb-preflight-receipts` after the A2 table ship + Pinecone-host correction and then proceed through R3/synthetic-test/per-apply go.

---

## Estimated end-to-end time

| Phase | Duration | Wall-clock vs work |
|---|---|---|
| Pre-fire receipts | 5 min | work |
| R1+R3 review | 20 min | work (parallel with receipts if Josh splits) |
| Meeting scheduling | 2 min | work |
| Meeting itself | 3-5 min | wall-clock (both participants on call) |
| Recording → Drive | 5-15 min | wall-clock (passive wait) |
| WF-11 next tick | 0-30 min | wall-clock (passive wait, average 15 min) |
| Verification probe | 3 min | work |
| Post-fire artifact handling | 5 min | work |
| Tracker + EOW update | 5 min | work |
| **TOTAL** | **48-78 min** | of which 25 min is work + 20-50 min is passive wait |

The passive wait can be parallelized with other operator work (e.g., shipping C3/C4/C5 architecture candidates).

---

## Failure-mode rollback

If induced-test FAILS:
- G-A criterion 2 stays 🔒 PENDING (no Tracker change)
- Test recording cleaned up regardless (no orphan production state)
- Investigation per failure mode (likely small Node 13 or registry patch)
- Re-fire after fix lands

If induced-test PASSES but Node 13 routing was unexpected (e.g., correct PASS but matched_direct flow has a downstream bug):
- G-A criterion 2 SATISFIED on the routing-decision evidence
- Open separate bug-fix workstream for the downstream issue
- G-B apply remains blocked only if downstream issue affects Layer-2 v1 column writes

---

## Related artifacts

- [docs/SingleBrain_SOP_Deviations.md Deviation #10](../docs/SingleBrain_SOP_Deviations.md) — Stage 2 ratification operator-authority override (unblocks criterion 3)
- [docs/SingleBrain_Handoff_2026_05_27_a1_fireprep_round5_organic_krez.md](../docs/SingleBrain_Handoff_2026_05_27_a1_fireprep_round5_organic_krez.md) — organic Krez candidate and exact next wake-up action
- [reports/phase1-cutover-spec-round5-amendment.md](../reports/phase1-cutover-spec-round5-amendment.md) — Round 5 Node 13 design (defines `matched_direct` preconditions)
- [reports/i-ll-be-attaching-you-sequential-meerkat.md §12.4](../reports/i-ll-be-attaching-you-sequential-meerkat.md) — G-A criteria live tracker
- [docs/SingleBrain_EOW_2026_05_15.md §8 Key Risk](../docs/SingleBrain_EOW_2026_05_15.md) — names this induced-test as the mitigation
- [docs/SingleBrain_EOW_2026_05_01.md §9b line 182](../docs/SingleBrain_EOW_2026_05_01.md) — original spec authorization (deferred Mon 2026-05-04)
- [reports/provide-clarity-and-explain-gleaming-bachman.md](../reports/provide-clarity-and-explain-gleaming-bachman.md) — gleaming-bachman induced-test pattern (Path D Stage 1a, structural template)
- [active/verification/path-d-stage-1a-pre-apply-snapshot.json](../active/verification/path-d-stage-1a-pre-apply-snapshot.json) — Path D Stage 1a induced-test exec 24252 as analog evidence
- [scripts/stage2-pre-ratification-gate.sh](../scripts/stage2-pre-ratification-gate.sh) — independent technical-correctness gate for G-B apply (orthogonal to this test)

---

## Authorization

**Required**: Josh explicit auth before Step 1 (scheduling the meeting).

**Sequence post-auth**:
1. Josh fires R1+R2 receipts (~5 min)
2. Claude runs R3 review against current WF-11 state (~5 min)
3. Josh schedules + conducts meeting (~5 min)
4. Passive wait (~20-45 min)
5. Claude runs Step 4 verification probe + reports verdict
6. If PASS: Claude updates §12.4 + drafts Tracker commit; Josh authorizes commit
7. Josh handles Drive recording cleanup + Slack DM tagging
8. Single-file commit for Tracker update
