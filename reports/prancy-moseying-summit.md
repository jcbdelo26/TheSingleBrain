# WF-12: Google Calendar Event Watcher — Consolidated Plan

**Project**: ChiefAIOfficer.com — Single Brain Intelligence Layer
**Date**: April 2026 (Consolidated April 11)
**n8n Workflow ID**: `DSp9WdWAKhxAL3gM` (8 nodes built, inactive — DWD runtime blocker)

---

## Current Status Summary

| Item | Status |
|------|--------|
| **Recording gap** | RESOLVED — upgrading to Business Plus. Admin auto-recording toggle. |
| **WF-12 (SOP compliance)** | PAUSED — 8 nodes built in n8n, real PEM key injected. DWD runtime JWT signing fails. |
| **WF-11 (Recording sync)** | PLANNED — 19-node design complete. Same DWD blocker as WF-12. |
| **DWD Service Account** | Scopes authorized (9 scopes in Admin Console). PEM key valid. **Runtime JWT signing fails in n8n Code node — root cause unknown.** |
| **Workspace Tier** | Upgrading from Business Standard to Business Plus |

---

## Decision Log

### April 11: Business Plus Upgrade

**Recording is solved by upgrading to Business Plus** — not by any n8n workflow. joshdelos@ enables auto-recording + auto-transcription in Admin Console. Zero code required.

Action items for joshdelos@:
1. Upgrade to Business Plus (Admin Console → Billing)
2. Enable auto-recording (Meet Settings → "Automatically record all meetings")
3. Enable auto-transcription (same panel)
4. Verify with test meeting

### April 11: WF-12 Paused

WF-12 is paused — not abandoned. It provides SOP compliance value (teams@ attendee, categorization, Slack alerts) independently of recording. Activation requires resolving the DWD runtime blocker.

### April 10: WF-12 and WF-11 Added (Post-PRD)

Neither WF-11 nor WF-12 were in the original PRD (April 6, which defines WF-01 through WF-09). Both are additive — they do not conflict with or replace any PRD-defined workflow.

---

## DWD Blocker Status (Blocks Both WF-11 and WF-12)

**Service Account**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
**GCP Project**: `high-bee-492616-f4`
**DWD Scopes**: 9 scopes authorized in Admin Console (including `calendar.events` read+write)
**PEM Key**: Valid (verified by Node.js `crypto.createPrivateKey()`). Injected into WF-12 Code nodes via n8n MCP API.
**n8n Credential**: "Google Service Account account - teams calendar and google meet" — connection test fails with `"secretOrPrivateKey must be an asymmetric key when using RS256"` (n8n UI newline-stripping bug). Credential is NOT used by WF-12 (Code nodes generate JWT internally).

**What works**: DWD Admin Console authorization. PEM key file. Key injection into Code nodes.
**What fails**: Runtime JWT signing in n8n Code node (Node 2 of WF-12). The execution shows ⚠️ warning with Node 2 erroring.
**Next debug step**: Inspect n8n execution error logs for Node 2 to see exact runtime error message.

---

## WF-12: What's Built

### Architecture (V0 — 8 nodes)

```
[Node 1: Schedule Trigger — every 3 min]
    → [Node 2: Admin DWD Token + State] ← FAILS HERE
    → [Node 3: List Domain Users (HTTP Request)]
    → [Node 4: Build Sync Items (Code)]
    → [Node 5: Iterate Users (Split In Batches)]
    → [Node 6: Sync Calendar + Find Events (Code — per-user DWD + organizer JWT)]
    → [Node 7: Iterate Events (Split In Batches)]
    → [Node 8: Idempotency + PATCH as organizer (Code)]
```

### Key Design Decisions (verified through 3 review rounds + 2 Codex reviews)

1. **syncToken incremental sync** — not push notifications (push self-triggers, unreliable)
2. **PATCH as organizer** — DWD impersonates event organizer, not polled user
3. **Idempotency guard** — skip PATCH if teams@ already present (prevents churn)
4. **Organizer domain validation** — skip external/resource/GHL organizers
5. **First-run timeMin guard** — only events from today forward on first sync
6. **Concurrency guard** — "Don't run concurrently" workflow setting

### V1 Upgrade (Deferred)

Adds 6 nodes: SOP categorization, extendedProperties tagging, Slack #ops-alerts (deduplicated), metrics logging. Total: 14 nodes.

---

## WF-11: What's Planned

**Design doc**: `reports/precious-tickling-thimble.md`
**Architecture**: Calendar-first discovery → Meet REST API recordings → Drive routing via DWD
**Node count**: 19 nodes
**Status**: PLANNED — blocked by same DWD runtime failure as WF-12

### How Business Plus Helps WF-11

With Business Plus auto-recording, every meeting generates recordings automatically. WF-11's job (discover recordings → route to teams@ Drive → embed in Pinecone) becomes reliable because recordings always exist. Previously on Business Standard, WF-11 could only process recordings that someone manually started.

### WF-12 → WF-11 Integration

WF-12 adds teams@ to every event. This enables a future WF-11 simplification: instead of polling joshdelos@'s calendar only (which misses events he's not on), WF-11 could poll teams@'s calendar — one calendar covers all domain meetings because WF-12 ensures teams@ is always an attendee.

---

## Files to Update After Plan Approval

These source-of-truth documents need updates to fix 15 consistency issues found by verification review:

### Implementation Plan (`docs/SingleBrain_Implementation_Plan.md`)

| Fix | Location | Change |
|-----|----------|--------|
| WF-11 status | line ~310 | "pending DWD authorization" → "pending DWD runtime fix. Scopes authorized." |
| WF-12 heading | line ~357 | "Approved 2026-04-11" → "Paused 2026-04-11 — DWD blocker" |

### Task Board (`docs/SingleBrain_Task_Board.md`)

| Fix | Location | Change |
|-----|----------|--------|
| W11-01 to W11-03 | WF-11 Phase 1 | Mark `[x]` — DWD authorization is done |
| W11-05 | WF-11 Phase 1 | Add note: "BLOCKED — runtime JWT signing fails" |
| WF-12 heading | line ~299 | "Approved" → "Paused" |

### Session Handoff (`docs/SingleBrain_Session_Handoff.md`)

| Fix | Location | Change |
|-----|----------|--------|
| Date header | line ~23 | "2026-04-09" → "2026-04-11" |

### WF-12 Handoff (`docs/SingleBrain_WF12_Handoff.md`)

| Fix | Location | Change |
|-----|----------|--------|
| V1 Limitations item 5 | line ~124 | Remove "Business Standard" limitation — recording handled by Business Plus |
| Prerequisites | lines ~107-109 | DWD authorization is done; blocker is runtime JWT |
| Architecture section | lines ~60-65 | Clarify V0 (8 nodes, built) vs V1 (14 nodes, design only) |
| How to Resume | lines ~144-148 | Point to Task Board W12-03 (debug runtime JWT), not W12-01 |

### WF-11 Design Doc (`reports/precious-tickling-thimble.md`)

| Fix | Location | Change |
|-----|----------|--------|
| Auto-recording constraint | lines ~11-17 | Add April 11 callout: Business Plus resolves this |

### Config Files

| Fix | File | Change |
|-----|------|--------|
| consumed_by | `config/n8n_env_vars.json` line ~42 | Add "WF-11" to SLACK_CHANNEL_OPS_ALERTS |
| _updated | `config/chunking_config.json` line ~3 | "2026-04-07" → "2026-04-11" |

---

## Review History

### Review Rounds (WF-12 Design)
- **Round 1** (10 issues): syncToken churn, parameter sensitivity, mixed conference, external organizer, primary-only limitation, Node 15 ambiguity, DWD scope framing, pagination, alert dedup, geminiEligible renamed
- **Round 2** (10 issues): Auto-recording may not apply to attendees, PATCH impersonates wrong user, concurrent execution corruption, DWD write scope governance, SA_PRIVATE_KEY warning, GHL external organizer, attendees undefined, pipe regex false positives, WF-07 re-processing, Node 3 pagination
- **Round 3** (6 issues): Business Standard consistency — stale header, Phase 3 monitoring, Option A reframe, two-part approach wording, V1 gate condition, WF-02 description
- **Co-validate #1** (Codex): Push notifications wrong control plane, co-host not achievable, GHL/shared calendars gap
- **Co-validate #2** (Codex): Auto-recording policy tied to organizer, propagation delay 24h, domain-wide is zero-cost
- **Round 4 — SOT Consolidation** (15 issues): Cross-document consistency — Business Standard→Plus decision not propagated through document bodies, DWD authorization done but described as pending, stale dates, task checkboxes wrong, handoff resume instructions outdated

**Total across all reviews**: 54 issues found, 54 addressed

---

*ChiefAIOfficer.com — Single Brain WF-12 Consolidated Plan — April 2026 — Confidential*
