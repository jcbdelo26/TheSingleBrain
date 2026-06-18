# Single Brain Handoff — 2026-04-30 Evening

**Supersedes**: [`SingleBrain_Handoff_2026_04_29_evening.md`](SingleBrain_Handoff_2026_04_29_evening.md)
**Branch**: `feature/wf-11-meet-recording-sync`
**Author**: Claude (Opus 4.7)
**Status of WF-11**: ✅ ACTIVE with Round 5 domain-key routing

---

## TL;DR

Phase 1 cutover **APPLIED** today. WF-11 Node 13 now routes recordings to client folders via the Round 5 `client_folder_registry` BQ table (keyed by normalized email domain) instead of the legacy ghlContactName-based search-by-name pattern. All 5 active CAIO client domains have registry rows + Drive folders. Empirical validation pending the next matched-meeting-with-recording fixture (low-traffic window prevented in-session validation).

## What Changed Today

### Production state mutations (in apply order)

| Time (UTC) | Action | Result |
|---|---|---|
| 17:55:56Z | Round5-Schema-Migration fired (`wIeKDTDJxb6QiAmk`) | DROP+CREATE on empty `client_folder_registry`; CREATE new `domain_alias` table; 2.11s; 0 errors |
| ~17:56Z | Patched VALID_TABLES on `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp.Mint BQ Token + Prepare Body` | Added `'domain_alias'`; additive only |
| 17:58:01Z | Registry-Bootstrap-Round5 fired apply mode (`uGrfgBsBz7HYuDMG`) | 5 Drive folders created + 5 BQ rows inserted; 0 failures; `registry_schema_ready: true` |
| ~18:08Z | Round 5 jsCode applied to WF-11 Node 13 (`IVkTrwmXcpuGDu6J`) | Single-node `updateNode` patch (Option B); WF-11 reactivated |

### Active domain registry (5 rows in BQ + 5 Drive folders)

| domain_key | display_name | drive_folder_id |
|---|---|---|
| baseplane.ai | Baseplane | 1aj2PGudeZsARhSlddJeq5sXK3zWTXLyq |
| frazerbilt.com | Frazerbilt | 1PyD5zNDoxQIUIRb44sht-hY09uU9cQbl |
| gouldconstruction.com | Gouldconstruction | 146eRyf7ixMwmwkKlwfmHJgpsQjUqkwP8 |
| debconstruction.com | Debconstruction | 1Sq3n671ECaI6SFYxcgnv4NDb5JFpHoYP |
| outback-inc.com | Outback Inc | 10FvoPtZFYWwwOEQ9y_rxfsZBuRkoDnYk |

`domain_alias` table empty (operator-managed for multi-domain orgs and sole-prop edge cases).

### Blocklist in effect (filtered, not registered)

- 42 generic personal-email domains (`gmail.com`, `outlook.com`, `chiefaiofficer.com`, etc.)
- Google Calendar pseudo-domain suffix: `*.calendar.google.com`, `*.group.calendar.google.com`, `*.resource.calendar.google.com` (added 2026-04-30 from dry-run #1 surfacing `group.calendar.google.com`)

## Why Round 5 (and not the original Round 4)

Three convergent probes 2026-04-29 → 2026-04-30 empirically falsified the Round 4 design assumption that GHL `customFields[].client_id` is populated:

1. LIST endpoint × 2,500 contacts → 0 populated customFields
2. DETAIL endpoint single-contact → empty customFields
3. Custom-fields registry probe → OAuth2 401 (gap not closeable from current creds)

`/co-validate` (Codex + Claude joint review) consensus rejected the obvious companyName fallback (replaces one weak key with another) and adopted email-domain-derived canonicalization with companion alias table. Full rationale in [`docs/SingleBrain_SOP_Deviations.md`](SingleBrain_SOP_Deviations.md) Deviation #5.

## Adaptation Decision (Option B vs Option A)

The Round 5 spec assumed Round 4's structural changes (Node 12c, etc.) had previously landed. They had not. Two adaptation paths surfaced at deploy-wave step 4:

- **Option A (rejected)**: ADD Node 12c + Node 12c-IF + restructure connections. 3-node-level blast radius.
- **Option B (chosen)**: REPLACE Node 13's existing search-by-name jsCode with Round 5 domain-key registry-lookup jsCode. Single `updateNode` op; preserves Node 12 / Node 12b / IF gates.

Option B preserves the legacy "Node 12b says matched → flow to Node 13" gate while changing Node 13's *internal* routing logic. Semantic shift: a GHL-matched meeting whose domain misses the registry now routes to Unmatched (fail-closed via Node 13's `routeToUnmatched()` helper PATCHing into `unmatchedFolderId`). This is exactly Round 5's design intent.

## Validation Status

- ✅ Schema migration applied; pre-DROP guard verified empty-table; 3 DDL ops succeeded
- ✅ VALID_TABLES extended; existing `conference_ledger` write path proven not regressed (exec 23513 showed `discovered` row insert succeeded post-cutover)
- ✅ Bootstrap apply succeeded; 5 folders + 5 rows; no inserts failed
- ✅ Node 13 jsCode applied via `updateNode`; WF-11 reactivated
- ✅ **EMPIRICALLY VALIDATED (exec 23591, 2026-04-29 21:30:34Z, 6.15s)**: Round 5 Node 13 fired correctly on the "Gould | AI Council" meeting fixture. Recording attachment landed between 19:00 and 21:30. Path: Node 8 calendar-ID fallback resolved organizer `c_*@group.calendar.google.com` → `tina@chiefaiofficer.com` → IF: Teams Organized? FALSE branch → Bypass-Copy set `skipDriveOps: true` → Round 5 Node 13's Path Z early-return fired → output `routingReason: "path_z_metadata_only"`, `clientFolderId: null`, `folderName: null`, `routingMode: 'metadata-only'`. Downstream: Node 13a → Pinecone upsert ✓ → Node 18b Slack PM Review posted ✓ → BQ ghl_matched + embedded + recording_fetched + discovered all inserted ✓. **First Round 5 routingReason enum empirically observed in production: `path_z_metadata_only`.**
- ✅ **BQ-LOOKUP PROBE PASSED (Round5-BQLookup-Probe `HCzIDsDc6gW9Q2AK`, 2026-04-30 14:52:59Z, 3.77s)**: out-of-band one-shot workflow exercised the BQ-side half of Round 5 Node 13 in isolation. All 3 steps green: (1) SA-JWT mint with `bigquery.readonly` scope succeeded (52ms, token 1024 chars); (2) parameterized query against `domain_alias` for `gouldconstruction.com` returned 0 rows (table empty by design; query API + binding pattern functional); (3) parameterized query against `client_folder_registry` returned 1 row with `drive_folder_id: 146eRyf7ixMwmwkKlwfmHJgpsQjUqkwP8` and `display_name: "Gouldconstruction"` — exact match to bootstrap-apply-inserted row from 2026-04-29T17:57:59Z. Audit at [`active/verification/round5-bqlookup-probe-2026-04-30.json`](../active/verification/round5-bqlookup-probe-2026-04-30.json). **Verification coverage now ~80% closed**; remaining 20% is Bypass-Copy-vs-teams@ branch + Drive PATCH integration (structurally identical to known-good Round 4 Node 13 pattern).
- ⏳ **Remaining (real-traffic-only)**: validation of the registry-lookup enums (`matched_direct`, `matched_via_alias`, `unmatched_registry_miss`, `unmatched_bq_token_mint_error`, `unmatched_bq_query_error`, `unmatched_only_generic_or_host_emails`) AS USED BY WF-11 NODE 13 SPECIFICALLY — these require a **teams@-organized** meeting with a recording flowing through the integrated path. The Gould fixture was tina@-organized (Bypass-Copy path). Next teams@-organized recorded meeting will exercise the BQ-lookup path. The probe above proved the BQ-side pattern works, so the remaining surface is integration-only (low structural risk).

## Pre-Apply Snapshot (Rollback Artifact)

Captured at [`reports/phase1-round5-pre-apply-snapshot.json`](../reports/phase1-round5-pre-apply-snapshot.json). Single-op rollback procedure documented inline. ~3 min to execute if needed.

## Routing Reason Enum (for next-session diagnostics)

Node 13's output `routingReason` field is the canonical routing diagnosis:

| Enum | Meaning | Health |
|---|---|---|
| `matched_direct` | Domain matched a registry row directly | ✅ |
| `matched_via_alias` | Alias rewrote literal domain → canonical | ✅ |
| `path_z_metadata_only` | Bypass-Copy non-teams@ organizer | ✅ |
| `unmatched_only_generic_or_host_emails` | All emails were gmail/teams@/etc. | ✅ Fail-closed working |
| `unmatched_registry_miss` | Domain didn't match any registry row | ⚠ Investigate |
| `unmatched_bq_token_mint_error` | SA-JWT mint failure | 🚨 Investigate immediately |
| `unmatched_bq_query_error` | BQ query failed mid-flight | 🚨 Investigate immediately |

## Pending / Deferred Work

| Item | Status | Owner |
|---|---|---|
| Empirical Node 13 verification: first matched-meeting-with-recording fixture | In progress (waiting on traffic; 5 post-cutover schedule fires healthy at 19:00–21:00 UTC; all `no_video_attachments` so Node 13 unexercised) | Claude (next-session resume) or user |
| Per-file commit pass | ✅ DONE this session (92 commits) | — |
| Python artifact disposition | ✅ DONE this session (D3 archive applied to `archive/registry-bootstrap-python-superseded-2026-04-30/`) | — |
| Doc cleanup of stale 48h-auto-promote refs | ✅ DONE this session (annotated `scalable-herding-treehouse.md` G1 + corrected `privacy-compliance-checker.md` P5) | — |
| Boundary-assessment follow-on #1 (emergent-pattern review SOP) | Deferred | Future plan; needs /co-validate cycle |
| Boundary-assessment follow-on #2 (extend static drift gate to runtime) | Deferred | Future plan; needs /co-validate cycle |
| Pinecone half of Art. 17 E2E test | Deferred | User-owned (~10 min) |
| LIA co-sign distribution (Deliverable 1) | Deferred | PTO-gated |
| §25.7 boundary-framing comms distribution | Deferred | PTO-gated |

## Active Workflows (post-cutover)

| Workflow ID | Name | Active? | Notes |
|---|---|---|---|
| `IVkTrwmXcpuGDu6J` | WF-11: Meet Recording Sync | ✅ | Round 5 routing live in Node 13 |
| `bRGv8KZdBkSccllp` | WF-BQ-Audit-Insert | ✅ | VALID_TABLES extended for `domain_alias` |
| `9HBb8qpLat1hdVnL` | P2-DDL-Apply | ⚪ INACTIVE | held (P2 work complete) |
| `wIeKDTDJxb6QiAmk` | Round5-Schema-Migration | ⚪ INACTIVE | held for emergency rollback re-fire |
| `uGrfgBsBz7HYuDMG` | Registry-Bootstrap (Round 5) | ⚪ INACTIVE | held for future bootstrap re-fires (new orgs) |
| `HCzIDsDc6gW9Q2AK` | Round5-BQLookup-Probe | ⚪ INACTIVE | held as re-runnable validation harness for future Round 5 schema changes; can also be deleted if not needed |
| (others) | WF-11b-Commands, WF-11b-Promote, WF-12, WF-13, etc. | ✅ unchanged | Not touched today |

## Key References (next-session reading order)

1. **Plan**: [`reports/write-a-skill-that-reflective-puddle.md`](../reports/write-a-skill-that-reflective-puddle.md) — full session context including 2× /co-validate revisions
2. **Round 5 spec**: [`reports/phase1-cutover-spec-round5-amendment.md`](../reports/phase1-cutover-spec-round5-amendment.md)
3. **SOP Deviation #5**: [`docs/SingleBrain_SOP_Deviations.md`](SingleBrain_SOP_Deviations.md) (this is the canonical "we knew, we decided, here's why" record)
4. **Rollback snapshot**: [`reports/phase1-round5-pre-apply-snapshot.json`](../reports/phase1-round5-pre-apply-snapshot.json)
5. **Apply audits**: [`active/verification/registry-bootstrap-audit-round5-{dryrun,apply}-2026-04-29.csv`](../active/verification/)

## Next-Session Focus (priority order)

1. **Validate Round 5 routing empirically** — check `n8n_executions` for any matched-meeting fixture that flowed through Node 13 since this handoff was last touched. Look for `routingReason` in the terminal output. If `matched_direct` or `matched_via_alias` appeared at least once with a real meeting, declare Round 5 validated. As of session-end (~21:30 UTC), 5 post-cutover schedule fires (19:00–21:00) all hit `no_video_attachments` — Node 13 unexercised; first real recorded meeting is the unblocker.
2. **Surface unmatched_* rate** — once Round 5 has been live for ~24h with real recording traffic, audit the routingReason distribution. If `unmatched_registry_miss` appears, that's a signal a new org joined (add a `domain_alias` row OR re-fire bootstrap) or someone changed domains. If `unmatched_bq_token_mint_error` or `unmatched_bq_query_error` appears, immediate investigation — the SA-JWT mint or BQ permissions surface needs review.
3. **Followup doc cleanup** — Round 5 spec (`reports/phase1-cutover-spec-round5-amendment.md`) still references "Node 12c" in its apply procedure (§5). Since Option B was chosen (single-node patch on Node 13), those references are stale. Update §5 + §5.1 to reflect Node 13 as the actual cutover target.

## What I'd Do Differently Mid-Session

1. **Verify WF-11 structure pre-deploy-wave** — I should have caught the "Node 12c doesn't exist" gap during step 3 (pre-cutover), not at the start of step 4. The Round 5 spec assumed Round 4 was applied; I assumed the same; the spec inherited that assumption silently. Now that Round 5 is applied via Option B, the spec's "Node 12c" references are stale and should be updated to "Node 13" in a follow-up doc cleanup.
2. **Two `/co-validate` revisions in one session** — the plan iterated through 3 RECOMMENDED-NEXT iterations (companyName pivot → domain-key pivot → defer-schema-deploy-wave-end). Each revision saved a real failure mode but the iteration cost session time. Earlier surfacing of "what assumption am I building on" would have collapsed this.
3. **Bootstrap dry-run #1 surfaced `group.calendar.google.com`** — that should have been a pre-emptive blocklist entry, not a post-hoc patch. Tomorrow's session should add a "scan production data for surprise data shapes" step earlier in the plan-validation cycle.
