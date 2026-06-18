# Round 5 `matched_direct` Induced-Test — Operator Runbook

**For**: Josh
**Date**: 2026-05-19
**Branch**: `feature/wf-11-meet-recording-sync`
**Status**: ready to fire
**Wall-clock budget**: ~35-50 min (5 min prep + 2 min schedule + 3-5 min meeting + 5-15 min recording-processing wait + 3 min verification + 5 min cleanup)
**Authority required**: operator-only (calendar + Meet recording + real test participant)
**Companion spec**: [`reports/round5-matched-direct-induced-test.md`](round5-matched-direct-induced-test.md) — the canonical spec (decision table, acceptance criteria). This runbook is the *executable* sibling.

---

## Why this matters (in one paragraph)

WF-11's `matched_direct` routing branch has never fired in production — 0 cumulative organic fires per all weekly probes. This is the **sole remaining G-A criterion 2 blocker**. Closing it unblocks G-B Layer-2 v1 apply → G-C 120h soak → Wave 2 W2.1 cascade. Wave 2 W2.1 was originally calendared Wed 2026-05-20 (tomorrow); every day not fired = one day of cascading downstream slip.

The induced-test deliberately constructs the conditions Node 13 requires for `matched_direct` to fire. ~30 min wall-clock with operator authorization.

---

## What you'll be doing (high-level)

1. **Pre-flight** — verify the registry has the test domain you'll use (~5 min)
2. **Schedule + run** — create a Calendar event organized by `teams@chiefaiofficer.com`, invite an external participant from a registered domain, conduct a ≥60-sec recorded Meet (~10 min)
3. **Wait** — let WF-11's next scheduled tick pick up the recording (~5-15 min passive)
4. **Hand back to me** — ping me with the meeting end timestamp; I verify Node 13's routing decision via MCP and flip the G-A tracker (~3 min)
5. **Cleanup** — delete the test recording from Drive, tag any auto-generated Slack/PM-Review noise as test data (~5 min)

---

## Stage 0 — Pre-flight: confirm test domain is in registry (~5 min)

### Stage 0A — Choose your test domain

**Path of least resistance**: use `gouldconstruction.com`. Here's why:

- The Round5-BQLookup-Probe last fired 2026-04-30T14:52Z and confirmed `gouldconstruction.com` is in `client_folder_registry` with folder ID `146eRyf7ixMwmwkKlwfmHJgpsQjUqkwP8`
- 19 days stale, but `client_folder_registry` rarely mutates; high probability Gould is still active
- If you have a friendly contact at Gould who can join a 2-min Meet, this is the lowest-friction path

**If you want a different domain**: you need a direct BQ probe (the Round5-BQLookup-Probe is hardcoded for Gould only — it's NOT a general listing tool, see "About the registry probe" below). Skip to Stage 0B-Alt.

### Stage 0B — Verify Gould is still in registry (~30 sec)

Open n8n UI in your browser, find workflow **Round5-BQLookup-Probe (one-shot, 2026-04-30)** (ID `HCzIDsDc6gW9Q2AK`).

1. Click into the workflow
2. Click the **"Execute Workflow"** button (top-right, even though workflow is inactive — UI manual trigger still works)
3. Inspect the output of the **"Code: BQ-Lookup Probe"** node

**PASS condition** (you proceed):
```
overall_pass: true
steps.step3_registry_lookup.rowsReturned: 1
steps.step3_registry_lookup.returnedFolderId: "146eRyf7ixMwmwkKlwfmHJgpsQjUqkwP8"
steps.step3_registry_lookup.folderIdMatchesExpected: true
```

**STOP conditions** (do NOT proceed; ping me with the output):
- `step1_mint.ok: false` → SA-JWT credential is broken; investigate before any further work
- `step3_registry_lookup.rowsReturned: 0` → Gould has been removed from registry; pick a different domain (Stage 0B-Alt) or investigate
- `overall_pass: false` for any other reason → ping me with the JSON output and I'll diagnose

### Stage 0B-Alt — If you want a non-Gould domain (~5-10 min)

The probe is single-domain-hardcoded; for any other domain you need a direct BQ query. Two options:

**Option 1 (faster)**: Tell me the candidate domain and I'll fire a BQ probe via MCP — `mcp__n8n-direct__n8n_executions` against a different one-shot workflow, OR direct BQ via SA-JWT clone scaffold. ~3 min round-trip.

**Option 2 (slower)**: Spin up your own BQ query via gcloud / BQ UI — `SELECT domain_key, drive_folder_id, active FROM single_brain_audit.client_folder_registry WHERE active = true LIMIT 20`. ~5 min depending on your auth state.

**Recommendation**: don't bother. Use Gould unless there's a specific reason not to. The whole point of this test is to fire `matched_direct` once — any registered domain produces the same `routingReason` enum value if all 5 preconditions hold.

### Stage 0C — Confirm test participant availability (~2 min)

Whichever domain you chose, confirm:

- You have a contact at that domain (e.g., a friendly person at Gould)
- They're willing to join a 2-3 min Meet in the next ~15 min
- Their email is a real Workspace/Gmail account on that domain (not a forwarding alias)

Async-friendly framing for the invite: *"Quick Meet to test something on our end — should take 3 min, you don't need to prep anything. Just join + chat for a minute."*

---

## Stage 1 — Schedule the test meeting (~2 min)

**Where**: Google Calendar, **logged in AS `teams@chiefaiofficer.com`**. This is non-negotiable — the organizer identity is the entire `matched_direct` precondition. If you're logged in as `josh@chiefaiofficer.com` and try to set `teams@` as the organizer via UI delegation, Meet may report the human-actor as organizer and the routing decision will fire `path_z_metadata_only` instead.

### Settings (copy-paste-ready)

| Calendar field | Value |
|---|---|
| **Title** | `[INDUCED-TEST] Round 5 matched_direct — DELETE-CANDIDATE 2026-05-19` |
| **Start time** | Now + ~5 min (or as soon as test participant is available) |
| **Duration** | 5-10 min (you'll end after ~3 min) |
| **Organizer** | `teams@chiefaiofficer.com` (logged-in account) |
| **Required attendees** | `teams@chiefaiofficer.com` + 1 external from Stage 0 chosen domain (e.g. `<contact>@gouldconstruction.com`) |
| **Google Meet** | ✅ Add Google Meet video conferencing |
| **Meet recording** | ✅ Enable in event details (gear icon → "Record the meeting") OR enable in-meeting (see Stage 2) |
| **Send invites** | ✅ Yes (real meeting invite to external participant) |

**The `DELETE-CANDIDATE 2026-05-19` tag in the title is grep-able for cleanup.** Don't change it.

### Pre-fire double-check (15 sec)

Before clicking Save/Send, eyeball:
- Organizer field shows `teams@chiefaiofficer.com` (not `josh@`)
- External attendee email domain matches Stage 0 chosen registered domain
- Meet recording toggle is ON (not just Meet, but *recording*)

---

## Stage 2 — Conduct the meeting (~3-5 min)

1. Join the meeting via the Meet link in the calendar event
2. Wait for external participant to join
3. **Verify recording is active**: top-left of the Meet window should show a red **"REC"** badge
   - If no REC badge: click the three-dot menu → Activities → Recording → Start
4. **Talk for ≥60 seconds**. Content doesn't matter — the test only requires that audio frames exist so Meet doesn't discard the recording artifact
   - Suggested script: *"Hey, thanks for hopping on. This is a test recording for our backend system — should be done in about a minute. How's your week going? ..."* (chat naturally for ~90 sec)
5. **Explicitly end the meeting**: click "End call" → "End for everyone". Don't let auto-end stall the recording
6. **Note the end timestamp in UTC**. This is the only thing I need from you to start verification. E.g., `meeting ended at 19:45Z` or `meeting ended at 12:45 PT` (I'll convert)

---

## Stage 3 — Passive wait (~5-15 min, walk away)

What's happening in the background:
- Meet finalizes the recording (~2-8 min)
- Meet copies the recording to Drive (`teams@`'s Drive, "Meet Recordings" folder) (~3-8 min)
- WF-11's schedule trigger fires next on the `:00` or `:30` minute mark
- WF-11 polls Drive, discovers the recording, runs through Node 13 routing

**Total expected lag**: meeting-end → Node 13 routing decision ~15-45 min depending on when the meeting ended relative to WF-11's `:00`/`:30` ticks.

**You can walk away** during this stage. When you're ready to hand back, go to Stage 4.

---

## Stage 4 — Hand back to me

Reply with **one line**:

```
induced-test fired, meeting ended at <HH:MM>Z (test domain: gouldconstruction.com)
```

Replace `<HH:MM>Z` with the UTC end timestamp from Stage 2 step 6 (or any time format — I'll convert).

I will then run:

1. `mcp__n8n-direct__n8n_executions(action: list, workflowId: 'IVkTrwmXcpuGDu6J', status: success, limit: 5)` — find the exec where `startedAt` is within ~30 min after your meeting end
2. `mcp__n8n-direct__n8n_executions(action: get, id: <exec_id>, mode: filtered, nodeNames: ['Node 13 - Route to Client Folder', 'BQ: Build ghl_matched Row'], itemsLimit: 2)` — pull Node 13's `routingReason` value
3. Cross-walk against [the decision table](round5-matched-direct-induced-test.md#step-4-verify-node-13-routing-decision-3-min) (rows 92-100 in the spec)
4. Render verdict: **PASS** (`routingReason: matched_direct`) or one of 6 NOT-PASS verdicts with specific remediation

If the recording hasn't been processed yet (most recent exec `startedAt` predates your meeting end), I'll wait one WF-11 tick (~30 min) and re-poll.

---

## Stage 5 — Post-fire artifact handling (~5 min, after I report verdict)

### If PASS

I'll surface this for your approval:
- Draft patch to `reports/i-ll-be-attaching-you-sequential-meerkat.md` §12.4: G-A criterion 2 row `🔒 PENDING` → `✅ SATISFIED` with exec ID + timestamp + domain
- Draft commit: `tracker: G-A criterion 2 SATISFIED via induced-test 2026-05-19 — exec <ID> matched_direct organic fire`

You execute (~5 min operator cleanup):
- [ ] **Drive**: Open `teams@`'s Drive → "Meet Recordings" folder → locate `[INDUCED-TEST]...DELETE-CANDIDATE 2026-05-19` file → delete (move to trash)
- [ ] **Slack PM-Review**: if a PM-Review DM landed for this test recording, thread-reply `[INDUCED-TEST recording — disregard for review queue]` within 5 min so Patricia/Ramona don't action it
- [ ] **Pinecone**: I'll capture the upserted record ID during Step 4 verification and queue a `delete-records` call for after cleanup confirmation (Krez recovery pattern — RED-on-mutation preflight first)
- [ ] **BQ `conference_ledger`**: leave the row in place. Matches normal processing pattern, acceptable per spec §R7. The `[INDUCED-TEST]` tag in the original Calendar event title is the audit-trail anchor.

### If NOT PASS

I'll surface the specific `routingReason` returned and map it to remediation per [the spec decision table](round5-matched-direct-induced-test.md#step-4-verify-node-13-routing-decision-3-min):

| Returned `routingReason` | What went wrong | What to do |
|---|---|---|
| `matched_via_alias` | Test domain resolved via `domain_alias` indirection, not the primary registry | Pick a domain that's directly in `client_folder_registry` (Gould is direct per 2026-04-30 probe) and re-fire |
| `path_z_metadata_only` | Calendar event organizer wasn't actually `teams@chiefaiofficer.com` (likely Workspace delegation gotcha) | Re-fire from a fresh `teams@`-logged-in browser session |
| `unmatched_registry_miss` | Chosen domain not in `client_folder_registry` at fire-time | Re-fire Stage 0B for fresher registry state |
| `unmatched_only_generic_or_host_emails` | Test participant's domain matched generic blocklist | Pick a non-generic registered domain |
| `unmatched_bq_token_mint_error` | SA-JWT mint failed inside Node 13 | Credential investigation — do NOT re-fire until credential health verified |
| `unmatched_bq_query_error` | BQ query against registry/domain_alias errored | Inspect Node 13 `_bqError` field for HTTP status — likely transient; retry once |

None of these require code changes to ship a re-fire — they're all input-correction loops.

---

## About the registry probe (background context)

The Round5-BQLookup-Probe (`HCzIDsDc6gW9Q2AK`) is a single-domain integration check, not a generic registry-listing tool. It was authored 2026-04-30 to validate the SA-JWT + BQ-readonly + `client_folder_registry` chain for one specific domain (`gouldconstruction.com`). It does 3 steps:

1. Mint SA-JWT with `bigquery.readonly` scope
2. Query `domain_alias` for `gouldconstruction.com` (expected: 0 rows — alias table is intentionally empty)
3. Query `client_folder_registry` for `gouldconstruction.com` (expected: 1 row matching folder `146eRyf7ixMwmwkKlwfmHJgpsQjUqkwP8`)

**Last fire (2026-04-30T14:52:58Z)**: all 3 steps PASS; Gould confirmed in registry with the expected folder.

**Limitation**: hard-coded for Gould. If you want to probe ANY other domain, ask me — I'll fire a parallel one-shot via MCP or BQ direct.

---

## Failure modes & escape hatches

### "I logged in as `teams@` but Meet still shows me as organizer"

This is the most common gotcha. Symptoms: Calendar event shows `teams@` as organizer, but Node 13 returns `path_z_metadata_only`. Cause: Workspace session sharing or Calendar delegation.

**Fix**: Log out of all Google accounts in your browser. Log in fresh, only as `teams@chiefaiofficer.com`. Re-fire from scratch.

### "I can't get a Gould contact in the next 15 min"

No problem — pick any colleague at a known registered domain. Ask me to probe their domain first via Stage 0B-Alt Option 1.

### "WF-11 fired but no Node 13 output in the exec I expected"

The recording landing in Drive can take up to ~15 min after meeting end. WF-11's `:00`/`:30` tick has to fire *after* the recording lands. Be patient — wait one more WF-11 tick (~30 min) and re-poll.

### "Node 13 returned `unmatched_bq_token_mint_error`"

This is a credential health issue, not a test logic issue. STOP and ping me — I'll diagnose the SA-JWT chain before any re-fire.

### "The whole thing is taking too long, can we just skip this?"

No. G-A criterion 2 is the *sole* remaining G-A blocker — every other criterion is satisfied. Until this fires, G-B Layer-2 v1 apply → G-C 120h soak → Wave 2 W2.1 cascade is fully blocked. There is no shortcut.

---

## Acceptance criteria (from spec §"Acceptance criteria")

The induced-test is COMPLETE when ALL of:

1. ✅ Step 4 verification confirms `"routingReason": "matched_direct"` in Node 13 output
2. ✅ BQ `conference_ledger` row written with `processing_status: "ghl_matched"` (shared row builder writes this for all matched routing reasons; the `matched_direct` discriminator lives in the WF-11 execution's Node 13 output, NOT on the BQ row — cross-reference via `execution_id` field)
3. ✅ §12.4 G-A criterion 2 row flipped to SATISFIED with evidence link
4. ✅ Tracker commit landed
5. ✅ Test recording cleaned up in Drive (renamed + deleted)
6. ✅ PM-Review DM (if any) tagged as test data via thread-reply

---

## Quick-reference card (print or pin)

```
┌─────────────────────────────────────────────────────────────────┐
│ Stage 0 (~5 min):  n8n UI → Run Round5-BQLookup-Probe          │
│                    → Verify Gould rowsReturned: 1               │
│                    → Confirm test participant available         │
│                                                                 │
│ Stage 1 (~2 min):  Google Calendar (logged in as teams@)        │
│                    → Title: [INDUCED-TEST] Round 5              │
│                       matched_direct — DELETE-CANDIDATE         │
│                       2026-05-19                                │
│                    → Invite: teams@ + 1 ext from Gould          │
│                    → Meet + Recording: ON                       │
│                                                                 │
│ Stage 2 (~5 min):  Join, verify REC badge, talk ≥60 sec,        │
│                    explicitly End for everyone                  │
│                    → NOTE end timestamp (UTC)                   │
│                                                                 │
│ Stage 3 (~15 min): Walk away                                    │
│                                                                 │
│ Stage 4 (handoff): Reply to Claude:                             │
│                    "induced-test fired, meeting ended at        │
│                     <HH:MM>Z (test domain:                      │
│                     gouldconstruction.com)"                     │
│                                                                 │
│ Stage 5 (~5 min):  Cleanup Drive + Slack (after PASS)           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Source-of-truth links

- Spec (decision table + acceptance criteria): [`reports/round5-matched-direct-induced-test.md`](round5-matched-direct-induced-test.md)
- G-A live tracker §12.4: [`reports/i-ll-be-attaching-you-sequential-meerkat.md`](i-ll-be-attaching-you-sequential-meerkat.md) §12.4
- Most recent EOW §8 Key Risk: [`docs/SingleBrain_EOW_2026_05_15.md`](../docs/SingleBrain_EOW_2026_05_15.md) §8
- Most recent handoff: [`docs/SingleBrain_Handoff_2026_05_19.md`](../docs/SingleBrain_Handoff_2026_05_19.md)
- sb-eow Step 2.10 (post-fix probe that will independently re-detect this fire on Fri 2026-05-22): [`.claude/skills/sb-eow/SKILL.md`](../.claude/skills/sb-eow/SKILL.md) §2.10
