# Plan: Single Brain — WF-11 ACTIVATED (2026-04-15)

## Status: WF-11 ACTIVATED — 2026-04-15

WF-11 (Meet Recording Sync) is **LIVE** as of 2026-04-15. Polling every 30 minutes. All 6 activation gates PASS. All 4 security fixes applied. SOP-compliant (PM-only promotion, no auto-promote).

### What's Running

| Workflow | ID | Status | Cycle |
|----------|-----|--------|-------|
| WF-11 Meet Recording Sync | IVkTrwmXcpuGDu6J | **ACTIVE** | 30 min |
| WF-11b-Commands (PM Approve/Reject) | NfLSIdqasBabiPWx | **ACTIVE** | Webhook |
| WF-11b-Promote (Shared Subworkflow) | 90AxnfJckVb1X2Z1 | **ACTIVE** | Called by Commands |
| WF-11b-Sweep | — | **DELETED** | SOP compliance |

### Monitoring

- Watch **#ops-alerts** in Slack for PM review DMs
- Eligible meetings: post April 20, non-exempt, with video/mp4 attachments
- Each DM has **Promote** / **Reject** buttons
- All records quarantine in `caio-pending-review` until PM acts

### Cleanup Needed

- Delete temp workflow `rHlenEglDMPh1iz4` ("TEMP: Send PM Notification") — created but never fired

---

## Context (Session History)

The handoff document (`docs/SingleBrain_Handoff_2026_04_14.md`) captures the state after a major session that completed Steps 6-18 of the 24-step Business Plus Ingestion Simplification plan. This assessment verifies the handoff, identifies blockers, and determines the optimal next action.

### Verified State (2026-04-14)

| System | Claim | Verified |
|--------|-------|----------|
| WF-12 (Calendar Event Watcher) | Active, 19 nodes, 3-min cycle | Yes — 3/3 recent executions successful, ~2s each |
| WF-11 (Meet Recording Sync) | Inactive, 27 nodes | Yes — confirmed deactivated |
| WF-01 (GHL), WF-04 (Slack) | Active, retuned to 30-min | Yes — both active |
| WF-07 (Calendar Ingestion) | Active, pivoted to teams@ | Yes — 13 nodes, active |
| WF-08 (Health Monitor) | Active | Yes — 8 nodes |
| Worktree branch | Clean, unmerged | Yes — 10 commits, clean working tree |
| n8n instance | 64 workflows total | Yes — 17 active, 47 inactive |

---

## Critical Finding: Branch Divergence

The two active branches diverged and **neither contains the other's work**:

```
feature/wf-11-meet-recording-sync (HEAD)
  └── 5 commits: Karpathy guidelines, privacy compliance, handoff doc
  
implement/business-plus-steps-6-12 (worktree)
  └── 10 commits: Steps 6-18 docs, configs, implementation records
```

**Impact on Wave 1:** The worktree contains files that Wave 1 implementation depends on:
- `config/chunking_config.json` — updated with `mandatory_metadata_fields` (meeting_cluster_id, participant_emails) that Wave 1 items #3 and #4 reference
- `config/privilege_carve_out.json` — skeleton that Wave 1 item #2 (sb_recording_exempt) references
- 14 implementation docs (BigQuery schema, WF-12 refactor, Workspace Events design) needed for reference during Wave 1

**The feature branch also has work the worktree lacks:**
- `config/agent_clearance_lookup.json` — new `blocked_namespaces: ["caio-pending-review"]`
- `.claude/skills/karpathy-guidelines/SKILL.md` — new skill
- `CLAUDE.md` — Karpathy coding behavior section
- `active/verification/verification_report.md` — verification report

---

## Recommended Course of Action

### Step 0: Merge worktree branch into feature branch (PREREQUISITE)

Before any Wave 1 work, merge the worktree's Steps 6-18 artifacts into the feature branch. This is the single most important action — without it, Wave 1 has no access to the config contracts it depends on.

**Action:** From `feature/wf-11-meet-recording-sync`:
```bash
git merge implement/business-plus-steps-6-12
```

**Risk:** Low — the branches modified different files. Only potential conflict is `config/agent_clearance_lookup.json` (modified on both branches) and `reports/scalable-herding-treehouse.md` (modified on main, may differ in worktree). Both are resolvable.

**After merge:** Commit any uncommitted tracked files on the feature branch first (agent_clearance_lookup.json, scalable-herding-treehouse.md), then merge.

### Step 1: Commit uncommitted changes on feature branch

Before merging, commit the dirty tracked files:
- `config/agent_clearance_lookup.json` — blocked_namespaces addition
- `reports/scalable-herding-treehouse.md` — Step 19 split execution section

### Step 2: Verify merge result

After merge, confirm:
- `config/chunking_config.json` has `mandatory_metadata_fields` for google_meet, gemini_notes, transcript
- `config/privilege_carve_out.json` exists with skeleton defaults
- All 14 `docs/SingleBrain_*.md` implementation docs are present
- `config/agent_clearance_lookup.json` has `blocked_namespaces` from feature branch

### Step 3: Begin Wave 1 — WF-11 Hardening (7 items)

Wave 1 items are independent of joshdelos@'s GCP work. Execute via n8n MCP against WF-11 (`IVkTrwmXcpuGDu6J`):

| # | Item | WF-11 Nodes Affected | Config Reference |
|---|------|---------------------|------------------|
| 1 | PEM to staticData | Node 2 + Node 8 | — |
| 10 | DWD pivot to teams@ | Node 2 (JWT sub claim) | — |
| 2 | sb_recording_exempt check | New IF node before ingestion | `config/privilege_carve_out.json` |
| 3 | meeting_cluster_id + participant_emails | Node 17 (Build Pinecone Record) | `config/chunking_config.json` mandatory_metadata_fields |
| 4 | Sensitivity derivation | New logic before Pinecone write | `config/chunking_config.json` + M5/G3 plan sections |
| 5 | Route to caio-pending-review | Node 17 namespace field | `config/agent_clearance_lookup.json` blocked_namespaces |
| 8 | D1 cutoff 2026-04-20 | New IF node at entry | — |

**Execution pattern:** Use `/subagent-driven-development` to parallelize independent items. Items 1+10 (PEM + DWD pivot) are tightly coupled in Node 2 — do together. Items 2, 8 are new IF gates — can parallelize. Items 3, 4, 5 all touch Node 17 area — do sequentially.

**Suggested grouping:**
- Task A: Items 1 + 10 (Node 2 auth refactor)
- Task B: Items 2 + 8 (new guard IF nodes)
- Task C: Items 3 + 4 + 5 (Pinecone metadata + namespace changes)

### Wave 2 (blocked — awaiting joshdelos@ + pre-flight fixes)

Items 6, 7, 9 depend on BigQuery tables (Step 17) and Workspace Events subscription (Step 18).

**Pre-flight fixes (priority order — do top-down):**

| Priority | Fix | Severity | Source |
|----------|-----|----------|--------|
| **P0** | **Verify recording discovery**: ✅ LIKELY PASS (2026-04-14). Test meeting "P0 Recording Test" confirmed: recording + Gemini Notes both appear as calendar event attachments (visible in Calendar UI). Recording landed in `My Drive > Meet Recordings/` (3.1 MB). **Remaining**: verify exact `mimeType` via Calendar API — Node 6 filters `video/mp4`, need to confirm it's not `application/vnd.google-apps.video`. | **Likely PASS** | Verification M-3 + co-validate |
| P1 | ✅ n8n Variables confirmed available. UI has 482-char limit — creating `SA_PEM_B64` via REST API (`POST /api/v1/variables`) to bypass. Base64 encoding per Codex co-validate (prevents newline corruption). | **In Progress** | Chatroom merge gate + verification C-1 |
| P2 | Rename `sb_classification_source` from `timeout_failclosed` to `immediate_failclosed` | Major | Verification M-2 — G3 retry queue is Wave 2, label is inaccurate |
| P3 | Fix D1 cutoff timezone bug: `startTime < '2026-04-20T00:00:00Z'` uses string comparison — fails for offset timestamps like `+05:00`. Change to `new Date(startTime) < new Date(D1_CUTOFF)` | Major | Code review S-1 |
| P4 | Add max-iteration guard to Node 9 → Node 19 → Node 9 loop-back. SplitInBatches loop is intentional but has no guard against infinite loop on state corruption — would flood Google APIs with DWD token mints | Major | Code review C-2 |
| ~~P4-old~~ | ~~Reduce teamsdriveToken scope to drive.file~~ **DELETED** — DWD Scope Audit says full `drive` required. Regression, not hardening. | ~~Major~~ | Co-validate |
| P5 | Sanitize `folderName` in Node 13 (GHL contact name is external input) | Major | Verification M-1 |
| P6 | Add zero-event Slack alert to Node 4 | Minor | Verification M-4 |
| P7 | Drop duplicate `attendeeEmails` from Node 17 metadata (keep `participant_emails`) | Minor | Verification m-3 |
| P8 | Verify Node 13 token: should PATCH use `teamsdriveToken` not `driveAccessToken`? | Minor | Verification m-2 |
| P9 | Add PEM Secret Store migration as explicit Wave 2 task item | Process | Verification m-4 |

**Wave 2 items (after GCP provisioning):**

| # | Item | Depends on |
|---|------|-----------|
| 6 | BigQuery `conference_ledger` writes | Step 17 tables |
| 7 | BigQuery `pending_classification` queue (G3 retry) | Step 17 tables |
| 9 | Webhook Trigger for Pub/Sub + Schedule fallback (M4) | Step 18 subscription |

**WF-11 Activation Gate (ALL must be true before activating):**

| # | Gate | Status |
|---|------|--------|
| G1 | P0 verified — recording discovery confirmed working | ✅ Likely PASS — attachment visible on calendar event. Verify mimeType via API. |
| G2 | Wave 2 items 6, 7, 9 complete | Pending (GCP provisioning) |
| G3 | WF-11b promotion workflow built (Slack-driven + 48h auto-promote) | Not started — without this, caio-pending-review is a permanent sink |
| G4 | PEM migrated to n8n Variables ($vars.SA_PEM_B64_1/2/3) | ✅ PASS — smoke tested, staticData cleared |
| G5 | joshdelos@ confirms Steps 17 + 18 GCP provisioning complete | Pending — `gcloud auth login` needed |
| G6 | Pre-flight fixes P2-P9 applied | ✅ PASS — P2 (label), P3 (timezone), P4 (loop guard), P5 (sanitize), P6 (alert), P7 (dedup), P8 (token fix) all applied |

**Co-validate override:** Codex recommended hybrid auth (Path A). **Overridden** — the 3-agent chatroom unanimously chose Path C (all manual JWT) because Path A still requires PEM in staticData for Node 8's dynamic impersonation, adds mixed auth patterns, and propagates complexity to WF-13. Phase 0 proved Approach A works; it doesn't prove it's optimal for WF-11's multi-impersonation needs.

### Auth Architecture Decision (Chatroom Consensus)

**Path C (all manual JWT) confirmed** by 3-agent, 3-round chatroom debate.

Key findings:
- Google Workspace does NOT support redirecting auto-recordings to Shared Drive (hard platform limitation — verified by Google Platform Engineer, Security Architect retracted initial claim)
- DWD is unavoidable short-term for dynamic organizer impersonation
- PEM must move to n8n Secret Store before Wave 2 merges to main (merge gate)
- 2-stage Cloud Function (copy to Shared Drive) is over-engineering at 46-user scale
- DWD elimination investigation scheduled for first sprint after Wave 2 ships

Full debate transcript: chatroom was conducted inline (plan mode — no active/chatroom/ files written).

---

## Verification Report (Post-Wave-1 + Post-Chatroom)

**Reviewer verdict:** ISSUES_FOUND (1 critical, 4 major, 4 minor, 2 nits)

| # | Severity | Location | Problem | Status |
|---|----------|----------|---------|--------|
| C-1 | critical | staticData.global.pem | PEM visible via n8n API — merge gate not yet honoured | Deferred to P1 (Secret Store investigation) |
| M-1 | major | Node 2 teamsdriveToken | `drive` scope too broad; folderName unsanitized | Tracked as P4 + P5 |
| M-2 | major | Node 17 sb_classification_source | Label says "timeout_failclosed" but no timeout occurred | Tracked as P2 |
| M-3 | major | Node 6 recording discovery | `event.attachments` may not contain auto-recordings | Tracked as P3 (needs empirical test) |
| M-4 | major | Node 3→4 dependency | WF-11 silently depends on WF-12 having run first | Tracked as P6 (alert) |
| m-1 | minor | Node 8 | Duplicate organizer token mints per recording | Future optimization |
| m-2 | minor | Node 13 | Wrong token for PATCH (organizer vs teams@) | Tracked as P8 |
| m-3 | minor | Node 17 | Duplicate attendeeEmails / participant_emails | Tracked as P7 |
| m-4 | minor | Wave 2 plan | PEM migration not in task list | Tracked as P9 |
| n-1 | nit | Node 17 | sb_classification_source semantic (overlaps M-2) | Covered by P2 |
| n-2 | nit | Workflow settings | No concurrency limit — double-copy risk | Future hardening |

---

## WF-11b Build Plan: Pending Review Manager (Gate G3)

### Context

WF-11 routes ALL ingested recordings to `caio-pending-review` quarantine namespace. Without a promotion workflow, records enter quarantine and never leave — making the quarantine a permanent sink. WF-11b is the mechanism that moves approved records from `caio-pending-review` to `caio-engagements` (production), completing the M6 PM-review gate.

### Architecture (from 3-agent, 2-round chatroom debate)

**Two workflows** (2-1 consensus: error isolation + different execution profiles):

#### WF-11b-Commands (~8 nodes, webhook trigger)

Receives Slack interactive button clicks from PM. Concurrency limit: 1.

```
Slack Button Payload (Webhook Trigger)
  → Validate: record exists, not stale (>72h), sb_promoted_at is null
  → Filter: sb_reclassify_pending ≠ true (Critic non-negotiable)
  → Switch: promote / reject
  → [Promote]:
      HTTP Request: Pinecone fetch from caio-pending-review (GET /vectors/fetch?ids=record_id)
      HTTP Request: Pinecone upsert to caio-engagements (POST /vectors/upsert with sb_promoted_at timestamp)
      HTTP Request: Pinecone delete from caio-pending-review (POST /vectors/delete)
      HTTP Request: Slack update original DM → "Promoted ✓"
  → [Reject]:
      HTTP Request: Pinecone delete from caio-pending-review
      HTTP Request: Slack update original DM → "Rejected ✗"
```

**Pinecone credentials:** `httpHeaderAuth` id `dLsCvbOR6ZiiYtsR`
**Slack credentials:** `slackApi` id `NpdCtykdIkaO27xc`
**Pinecone host:** `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`

#### WF-11b-Sweep (~7 nodes, schedule trigger)

Runs every 30 min. Auto-promotes records >48h old that have no rejection and no reclassification flag. Concurrency limit: 1.

```
Schedule Trigger (every 30 min)
  → HTTP Request: Pinecone query caio-pending-review
      (filter: no sb_promoted_at, no sb_reclassify_pending, metadata timestamp >48h ago)
  → Filter: skip empty results
  → SplitInBatches: loop over records
      → HTTP Request: Pinecone upsert to caio-engagements (with sb_promoted_at + sb_auto_promoted: true)
      → HTTP Request: Pinecone delete from caio-pending-review
  → HTTP Request: Slack post to #ops-alerts → "Auto-promoted N records"
```

#### WF-11 Addition: Slack notification at ingest time

After Node 18 (Pinecone Upsert), add a new node:
```
Node 18b - Slack PM Notification:
  POST to Slack with interactive message containing:
  - Meeting title, date, attendees, sensitivity
  - Drive link to recording
  - "Promote" button (action_id: promote, value: record_id)
  - "Reject" button (action_id: reject, value: record_id)
```

### Chatroom Non-Negotiables (built into design)

| Requirement | Source | How it's handled |
|-------------|--------|-----------------|
| `sb_reclassify_pending` filter | Critic (refused to skip) | Both workflows filter out reclassify-pending records |
| Concurrency = 1 | Critic + Architect | n8n workflow settings `maxConcurrency: 1` on both workflows |
| Idempotent upsert | All three agents | Pinecone upsert by vector ID is naturally idempotent |
| `sb_promoted_at` null-check | Architect | Validate before processing to prevent double-promote |

### Co-Validate Fixes (applied to design)

| # | Fix | Source |
|---|-----|--------|
| F1 | Add `ingested_at` (Unix epoch) to WF-11 Node 17 metadata — required for sweep time filtering | Both reviews |
| F2 | Write `sb_promoted_at` to SOURCE record (caio-pending-review) FIRST, before upsert to destination — prevents race condition where source looks unpromoted after partial failure | Codex |
| F3 | Use `sb_promoted_at: 0` as sentinel (not null) — Pinecone doesn't support null in metadata filters. Check `sb_promoted_at == 0` for unpromoted records. | Codex |
| F4 | Sweep uses Pinecone `list` → `fetch` (batch) → Code node filter, not `query` (which requires embedding vector) | Both reviews |
| F5 | Factor promote/reject logic into a shared n8n subworkflow — both WF-11b-Commands and WF-11b-Sweep call the same idempotent routine | Codex |
| F6 | Investigate n8n `Send and Wait for Response` Slack pattern as potential simplification (could eliminate sweep entirely) — deferred to implementation phase, depends on n8n version support | Codex |

### Corrected Pinecone Move Sequence (with verification fixes V1-V5)

The 3-step cross-namespace move is not atomic. **Write-ahead pattern** (destination first):
1. **Upsert to DESTINATION first** (caio-engagements): full vector + metadata + `sb_promoted_at = {unix_epoch}`
2. **Re-upsert SOURCE** (caio-pending-review): full vector + updated metadata with `sb_promoted_at` set (tombstone via re-upsert, NOT metadata-only update — V4: serverless may not support update endpoint)
3. **Delete source** (caio-pending-review) — `continueOnFail: true` (V2: handles "already deleted" gracefully)
4. If crash after step 1: record in BOTH namespaces. Destination is authoritative. Sweep sees source has `sb_promoted_at == 0` still → re-promotes → idempotent upsert, harmless.
5. If crash after step 2: source tombstoned + destination exists → next sweep or cleanup deletes source.

### Verification Fixes (Subagent Review)

| # | Severity | Issue | Fix |
|---|----------|-------|-----|
| V1 | critical | Tombstone-first sequence causes silent orphaning on crash | **Inverted** — destination-first write-ahead pattern |
| V2 | critical | PM + Sweep can race on same record (cross-workflow) | Document as acceptable (idempotent upsert). Add `continueOnFail: true` on delete nodes. |
| V3 | critical | Pinecone `list` pagination (100 max per page) not handled | Sweep Code node loops with `pagination_token` until exhausted |
| V4 | high | Metadata-only update unreliable on serverless | Re-upsert full vector + updated metadata (fetch first) |
| V5 | high | Webhook has no Slack signature verification | Add HMAC-SHA256 verification Code node at start of WF-11b-Commands |
| V6 | moderate | `fetch` batch may hit URL limits | Chunk IDs into groups of 50 |
| V7 | moderate | Records deleted between `list` and `fetch` | Filter out empty/missing results in Code node |
| V8 | low | 48h auto-promote vs 72h stale-button asymmetry | Documented as intentional: sweep auto-promotes at 48h, stale buttons rejected at 72h |
| V9 | low | Sweep partial failure reporting not designed | Track success/fail counts in loop, report both in Slack summary |

### Slack Interactive Messages Setup

The Slack Bot (`NpdCtykdIkaO27xc`) needs:
1. **Interactivity** enabled in the Slack App settings
2. **Request URL** pointing to WF-11b-Commands webhook: `https://chiefaiofficer.app.n8n.cloud/webhook/wf-11b-commands`
3. The existing Single Brain Bot app likely already has interactivity — verify in Slack API settings

### Implementation Sequence

1. **Update WF-11 Node 17**: add `ingested_at: Math.floor(Date.now()/1000)` (Unix epoch) + `sb_promoted_at: 0` (sentinel) to Pinecone metadata (F1 + F3)
2. **Create shared subworkflow** WF-11b-Promote: idempotent promote/reject routine (F5) — called by both Commands and Sweep
3. **Create WF-11b-Commands** workflow: Webhook trigger → validate → call WF-11b-Promote subworkflow → Slack confirm
4. **Create WF-11b-Sweep** workflow: Schedule trigger → Pinecone `list` → `fetch` batch → Code node filter (`ingested_at < now-48h AND sb_promoted_at == 0 AND sb_reclassify_pending != true`) → call WF-11b-Promote for each → Slack summary (F4)
5. **Add Node 18b** (Slack PM notification with interactive buttons) to WF-11
6. **Configure Slack App** interactivity URL → WF-11b-Commands webhook
7. **Test**: create test vector in caio-pending-review → fire promote button → verify moves to caio-engagements
8. **Test**: create test vector with `ingested_at` >48h ago → wait for sweep → verify auto-promotion
9. **Test**: create test vector with `sb_reclassify_pending: true` → verify sweep SKIPS it

### Verification

1. `mcp__n8n-direct__n8n_list_workflows` → WF-11b-Commands + WF-11b-Sweep both present
2. Manually create a test vector in `caio-pending-review` with known ID
3. Fire WF-11b-Commands webhook with promote action → verify vector moves to `caio-engagements`
4. Create another test vector with timestamp >48h ago → wait for sweep → verify auto-promotion
5. Create a test vector with `sb_reclassify_pending: true` → verify sweep SKIPS it
6. Verify Slack messages update correctly after promote/reject

### Files Modified

| Target | Action |
|--------|--------|
| n8n WF-11b-Commands | NEW workflow via MCP |
| n8n WF-11b-Sweep | NEW workflow via MCP |
| n8n WF-11 Node 18b | ADD Slack notification node after Pinecone upsert |
| Slack App settings | Enable interactivity + set request URL |

---

---

## Pre-Activation Assessment (SOP Alignment)

**SOP**: "Scheduling Client Calls Using Google Meet and Gemini Notes" v1.0, Owner: Ramona Kokenberger

### Actions Required Before Activation

| # | Action | Why | Effort |
|---|--------|-----|--------|
| A1 | **Deactivate WF-11b-Sweep** — no auto-promote | SOP §4.5: PM MUST review. No timeout variant acceptable (co-validate unanimous). | 1 min |
| A2 | **Add `owning_department` to Node 17 metadata** | Enables department-level segregation (sales vs fulfillment). Derived from sb_category. | 1 min |
| A3 | **Verify teams@ Drive sharing restricted** to PM + leadership | Anyone with Drive access can browse all recordings regardless of Pinecone sensitivity. | Manual check |
| A4 | **Document: PM "Promote" = metadata query access only** | Promoting in Pinecone does NOT share the recording file or transcript. Drive sharing remains a separate manual PM action per SOP §9. | Documentation |

### What "Promote" Means (Clarification for Head of Ops)

When PM clicks "Promote" in Slack:
- AI agents CAN see: meeting title, date, participant emails, sensitivity level, organizer
- AI agents CANNOT see: recording content, transcript text, Gemini Notes content
- The recording FILE stays in teams@'s Drive — Drive sharing is a separate action
- Raw transcripts remain internal-only per SOP §9, regardless of Pinecone promotion status

### Co-Validate Consensus (Both reviews + Codex)

- **Auto-promote is a hard SOP violation** — kill it, don't just extend the timeout
- **`sensitivity` is the wrong lever for department segregation** — add `owning_department` as separate metadata field
- **End-to-end access control** — Pinecone, BigQuery, Slack DMs, Drive all need review, not just Drive folders
- **SOP compliance validation on ingest** (naming convention, co-host check) — deferred to future hardening
- **Quarantine IS the constrained pilot** — records in caio-pending-review are inaccessible to all agents; this is functionally equivalent to Codex's "locked quarantine" recommendation

---

---

## Security Review (Pre-Activation Audit — 2026-04-15)

**Scope**: WF-11 (28 nodes), WF-11b-Commands/Promote/Sweep, n8n instance audit (67 workflows)
**Findings**: 13 total (1 critical, 3 high, 5 medium, 2 low, 2 informational)

### P0 Blockers (Must Fix Before Activation)

| # | Finding | Status | Fix |
|---|---------|--------|-----|
| F1 | WF-11b-Commands webhook has no Slack signature verification — anyone who discovers URL can forge promote/reject | **TODO** | Add HMAC-SHA256 verification Code node using Slack Signing Secret (stored in `$vars.SLACK_SIGNING_SECRET`) |
| F11 | teams@ Drive sharing not verified — recordings may be browsable by entire domain | **TODO** | joshdelos@ confirms Drive restricted to PM + leadership |

### High Priority (Fix Immediately After Activation)

| # | Finding | Status | Fix |
|---|---------|--------|-----|
| F7 | WF-11b-Sweep exists as inactive workflow — accidental reactivation risk | **TODO** | Delete workflow entirely (code is version-controlled). Rebuild with SOP signoff if ever needed. |
| F9 | Slack mrkdwn injection — crafted meeting titles could inject links in PM DMs | **TODO** | Sanitize `<`, `>`, `&` in meeting title before Slack Block Kit message (Node 18b) |

### Accepted Risk (Documented)

| # | Finding | Rationale |
|---|---------|-----------|
| F2 | PEM in $vars accessible via n8n API | Known tradeoff from chatroom debate. $vars is better than staticData (not in workflow JSON). Key rotation every 90 days is mitigation. GCP Secret Manager is future target. |
| F3 | DWD `drive` full scope | Organizer email validation already exists in Node 8: `if (!organizerEmail.endsWith('@chiefaiofficer.com'))`. Scope cannot be narrowed per DWD Scope Audit. |
| F5 | Attendee emails sent to OpenAI embedding | OpenAI DPA covers API tier. ZDR + consent update tracked for next sprint. |

### Out of Scope (WF-12 / Future Items)

| # | Finding | Owner |
|---|---------|-------|
| F4 | Pub/Sub webhook OIDC | N/A — Pub/Sub deferred, WF-11 uses polling only |
| F6 | Privilege carve-out regex bug (`attorney.client` unescaped `.`) | WF-12 scope — fix in next WF-12 maintenance |
| F8 | continueOnFail may log tokens in WF-12 error path | WF-12 scope |
| F10 | D1 cutoff has no audit trail of skipped meetings | Future: BigQuery logging (Wave 2 Item 6) |
| F12 | No key rotation runbook documented | Next sprint |
| F13 | Pub/Sub subscription expiry alert | Add to WF-08 backlog when Pub/Sub is configured |

### n8n Instance-Wide Audit (Not WF-11 Specific)

| Category | Count | WF-11 Impact |
|----------|-------|-------------|
| Hardcoded secrets (Critical) | 4 | WF-11: 0 (migrated). WF-12: 1 (PEM). Others: 3 (unrelated). |
| Unauthenticated webhooks (High) | 15 | WF-11b-Commands: 1 (F1). Others: 14 (unrelated). |
| Error handling gaps (Medium) | 49 | WF-11b-Commands: 1. Others: 48 (instance-wide). |
| Unused credentials | 47-62 | Credential hygiene — not blocking. |
| Outdated n8n (v2.13.3) | 1 | 3 updates behind. Not blocking but should update. |

---

### Code Review (R3 — superpowers:code-reviewer)

**Verdict:** APPROVE WITH ISSUES. 3 critical (1 confirming), 3 important, 4 suggestions.

New findings incorporated into pre-flight:
- **C-2 → P4**: Node 19 → Node 9 loop-back needs max-iteration guard (infinite loop risk)
- **S-1 → P3**: D1 cutoff timezone bug — string comparison fails for offset timestamps
- **I-3**: Plan file `shimmying-churning-quasar.md` must be committed (was uncommitted)
- **S-3**: Wave 1 item 10 (DWD pivot) was already done — confirmed, plan text updated

**4 review passes completed:** Subagent Verification (R1) → Chatroom Debate → Co-Validate (R2, Codex + independent) → Code Review (R3). Total: 24+ issues found, all tracked or resolved.
