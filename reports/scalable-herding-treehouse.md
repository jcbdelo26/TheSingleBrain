# Plan: Business Plus Ingestion Simplification + WF-12/WF-11 Refactor

## Context (Updated 2026-04-13)

ChiefAIOfficer.com Google Workspace was upgraded from Business Standard to **Business Plus**. This is the single biggest architectural inflection point since the Single Brain build started. Several workflow assumptions are now obsolete, several polling cycles are now redundant, and at least one entirely new ingestion stream (Gemini Notes) is now possible.

This plan covers TWO related work streams that should happen together:

1. **Cron + ingestion simplification** (Phase A) — retune all schedule-triggered workflows to take advantage of Business Plus features and eliminate polling where push notifications now work
2. **WF-12 + WF-11 DWD refactor** (Phase B) — unblock the two Calendar/Meet workflows that were blocked by HTTP-from-Code-node sandbox restrictions

These are interleaved because Business Plus changes WHAT WF-11 should do (it can now subscribe to Workspace Events API Pub/Sub instead of polling) and WHEN WF-12 should fire (its 3-min cadence is still right, but its `teams@` injection becomes more valuable now that auto-recording exists).

---

## Why This Matters: What Business Plus Unlocks

| Capability | Before (Standard) | Now (Plus) | Single Brain Impact |
|-----------|-------------------|-----------|---------------------|
| **Auto-recording** | Manual click only | Domain-wide Admin policy | WF-11 recording discovery becomes deterministic — every meeting has a recording |
| **Auto-transcripts** | Manual setup | Domain-wide policy | New ingestion stream — every meeting has a transcript Doc |
| **Gemini Notes** | Not available | Auto-generated per meeting | New high-signal data: Summary, Action Items, Key Topics — already pre-planned in `config/chunking_config.json` lines 62-71 as future WF-13 |
| **Workspace Events API** | Limited support | Full Pub/Sub for Meet (recordings, transcripts, smart notes) | Replaces WF-11's 30-min polling with event-driven trigger |
| **Drive storage per user** | 2TB | 5TB | 5-10x recording volume now sustainable |
| **Meet attendee cap** | 150 | 500 | More attendee emails to match against GHL contacts |

The most actionable: **Workspace Events API Pub/Sub for Meet recordings/transcripts**. This converts WF-11 from a polling workflow to an event-driven one — eliminates the schedule trigger entirely and reduces latency from 0-30 min to seconds.

---

## Missed-Area Additions (Chatroom Round 2, 2026-04-13)

A 3-agent chatroom (Systems Architect, SRE, Security/Compliance) debated the plan over 2 rounds hunting specifically for gaps NOT covered by the prior credential-focused chatroom. Full report: `active/chatroom/chatroom_report.md`. These additions are now part of the plan.

### Consensus additions (all 3 agents converged)

| # | Addition | Why it's required | Affects |
|---|----------|-------------------|---------|
| M1 | **`meeting_cluster_id` = conferenceId** as mandatory Pinecone metadata on every meeting-derived record (google_meet, transcript, gemini_notes) | Single key enables cross-source joins, reconciliation completeness checks, AND DSAR cascade deletion. Without it, transcript + recording + notes land as 3 orphan records. | `config/chunking_config.json`, WF-11, WF-13, transcript branch |
| M2 | **`participant_emails[]`** as Pinecone metadata array on every meeting record | DSAR delete-by-email via Pinecone `$in` filter. Without it, per-person purge = full-index scan. | WF-11, WF-13 |
| M3 | **Workspace Events subscription renewal workflow** (mirror WF-05a pattern, 7d TTL, renew at <24h remaining) | Subscriptions silently expire; WF-08 "last_run" check cannot distinguish silence from failure in event-driven workflows. | New workflow (WF-11c or equivalent) |
| M4 | **Dual trigger for WF-11/WF-13**: Pub/Sub primary + periodic polling reconciliation sweep | n8n 200 + mid-execution crash = ACKed-and-gone event. Pub/Sub alone loses meetings permanently. Idempotency via deterministic `record_id` upsert. | WF-11, WF-13 |
| M5 | **Sensitivity derivation from `sb_category`** (fail-closed to `restricted` if tag missing) — **reclassification path required**: meetings tagged `restricted` due to missing category need either (a) human review queue or (b) time-boxed auto-promotion rule, or quarantine becomes a permanent sink | Hardcoded `sensitivity=internal` leaks prospect pricing / HR content to `internal`-tier agents. WF-12 already computes category but WF-11/13 don't read it. Fail-closed without reclassification path means `caio-pending-review` grows unbounded. | WF-11, WF-13, `chunking_config.json` |
| M6 | **PM-review SOP reconciliation** — **RESOLVED 2026-04-13: Option B chosen.** Add `caio-pending-review` quarantine namespace; artifacts land there first, promotion to `caio-engagements` requires explicit PM approval. Existing SOP is unchanged. | Auto-ingestion contradicts the existing written SOP. Option B preserves the SOP gate while making the technical mechanism explicit. | WF-11 design, `reports/precious-tickling-thimble.md` |

### New gaps (tracked as plan line items)

| # | Severity | Gap | Owner | Action |
|---|----------|-----|-------|--------|
| N1 | major | DWD user collision on Calendar API — WF-07, WF-11, WF-12 all impersonate `joshdelos@` against shared 60 req/min per-user limit | Claude | Pivot WF-11 to impersonate `teams@` (possible post-WF-12 since teams@ is attendee of every event) |
| N2 | major | `extendedProperties.shared` 300-char-per-key limit — overloading with consent + sb_category + cluster_id + teams_added will truncate silently | Claude | Empirical test first; if total payload risks truncation, move consent disclosure to `event.description` (preferred — removes consent from `extendedProperties` entirely rather than splitting it across more keys); **PATCH must use `sendUpdates=none` per N3** regardless of which approach is chosen |
| N3 | major | WF-12 description edit defaults `sendUpdates=all` — would spam 25+ attendees per modified event | Claude | Explicit `sendUpdates=none`; only inject disclosure on FUTURE events, never retroactively edit past events |
| N4 | minor | Silence detector false alarms on holidays/company-wide offsites | Claude (WF-08) | Add holiday calendar exclusion list; suppress silence alerts when Google "Holidays in US" event is active |
| N5 | major | Admin SDK Directory API shared quota (2,400 qpd project-wide); WF-12 alone = 480 qpd × 3 users × more workflows | joshdelos@ + Claude | Audit aggregate daily calls across `high-bee-492616-f4`; document headroom |
| N6 | **critical** | Privilege carve-outs missing — legal@/hr@ 1-on-1s auto-record; waives attorney-client privilege; creates HR discovery exposure | joshdelos@ (policy) + Claude (filter) | WF-12 Node 7 adds `sb_recording_exempt: true` for events matching legal/HR patterns; WF-11 skips any event with this tag |
| N7 | **critical** | External-attendee consent framework missing — CalECPA/BIPA/GDPR require disclosure; privacy policy needs AI-processing clause + DSAR intake endpoint | joshdelos@ (legal review) + Claude (injection) | Standardized consent disclosure appended to FUTURE event descriptions via WF-12; ~~privacy policy update as hard prerequisite to WF-11 go-live~~ — **DECOUPLED 2026-04-14**: legal insurance only, not a technical gate. See Step 3 Deferral Assessment. |
| N8 | minor | Reconciliation cron scanning `/Meet Recordings/ClientName/` paths becomes a queryable relationship map of executive meetings | Claude | Cron output classified `restricted`; dedicated read-only service account; no ad-hoc manual trigger without audit log entry |
| N9 | major | Query audit log storage — n8n Data Tables creates new PII store subject to GDPR Art. 30 | Claude | Route audit logs to BigQuery with 90d TTL + column-level access; SQL-based DSAR queries |
| N10 | minor | Pinecone retroactive metadata update = upsert (delete + reinsert) on serverless | Claude | Backfill `meeting_cluster_id` + `participant_emails[]` via dry-run-first migration script; current ~2k vectors = ~20 min one-time job |

### User-judgment decisions (flagged for explicit resolution)

**D1. Pre-upgrade meeting backfill — RESOLVED 2026-04-13: OUT OF SCOPE.**
- **Decision**: Single Brain ingests only meetings from 2026-04-20 onward (announce date + 7 calendar days). All earlier meetings are permanently excluded from embedding.
- **Rationale**: Pre-upgrade meetings were held under implicit "not AI-queryable" expectation. Retroactive embedding = new processing purpose requiring fresh CCPA/GDPR legal basis. Security position adopted.
- ~~SRE one-time sweep proposal~~ — declined.

**D2. Cron hosting — RESOLVED 2026-04-13: CLOUD SCHEDULER + CLOUD FUNCTION.**
- **Decision**: Workspace Events subscription renewal + reconciliation sweep both hosted outside n8n on Cloud Scheduler + Cloud Function in project `high-bee-492616-f4`.
- **Constraints**: Dedicated service account (not the DWD SA), audit logging enabled, cron output classified `restricted`. GCP billing surface accepted.
- ~~n8n-hosted cron option~~ — declined (originally due to HTTP-from-Code-node sandbox concern; **2026-04-14 update**: `helpers.httpRequest` works in n8n Cloud Code nodes, so the original blocker is resolved. D2 decision retained for separation-of-concerns: keeping renewal/reconciliation on Cloud Scheduler gives independent failure domains from n8n).

### Unresolved / monitor

- Workspace Events API is Developer Preview (no production SLA). Cannot engineer away — only mitigate with M4 dual-trigger.
- `extendedProperties` 300-char limit needs empirical test before relying on it for multi-field packing (see N2 action).

### Design Gap Resolutions (2026-04-13)

#### G1. M6 Promotion Mechanism — RESOLVED

> ⚠️ **2026-04-15 design change**: the 48h auto-promote fallback was removed. Current production design is **strict PM-gated** — meetings remain in `caio-pending-review` indefinitely until Patricia clicks Promote/Reject in Slack (Node 18b → WF-11b-Promote). The text below is preserved as the original Apr 13 plan-of-record for audit trail; the auto-promote sweep was never built. See [`SingleBrain_Handoff_2026_04_15.md`](../docs/SingleBrain_Handoff_2026_04_15.md) for the design-change rationale and Drive Governance memory entry for stakeholder context.

**Mechanism**: Slack-driven + 48h auto-promote fallback.

1. WF-11 ingests a meeting → writes vectors to `caio-pending-review` → posts Slack DM to PM: `"New meeting ingested for review: [title] | [attendees] | [sensitivity]. Use /promote-meeting <record_id> or /reject-meeting <record_id> within 48h. Will auto-promote if no action."`
2. PM reviews transcript/notes (direct Drive link in Slack message) and responds:
   - `/promote-meeting <record_id>` → n8n webhook (WF-11b Pending Review Manager) executes promotion sequence
   - `/reject-meeting <record_id>` → n8n webhook marks record for deletion
3. **Auto-promote rule**: WF-11b runs every 30 min; any record in `caio-pending-review` older than 48h with no rejection flag is auto-promoted.

**Pinecone cross-namespace move sequence** (N10-pattern, must be safe on partial failure):
1. Add `sb_promoted_at: <timestamp>` metadata to the `caio-pending-review` record (tombstone marker)
2. Upsert vector + full metadata to `caio-engagements`
3. Delete from `caio-pending-review`
4. If Step 3 fails: `caio-pending-review` cleanup cron sweeps records with `sb_promoted_at` set → deletes. Duplicate window is bounded to next sweep cycle.

**WF-11b** is a new lightweight workflow: Slack Webhook Trigger → Pinecone fetch → upsert to engagements → delete from pending-review → confirm Slack DM. Hosted in n8n (no HTTP-from-Code-node issue — all HTTP is in HTTP Request nodes). Also runs the 30-min auto-promote sweep.

#### G2. `caio-pending-review` Access Control — RESOLVED

**Rule**: `caio-pending-review` is a **workflow-only namespace**. No agent clearance tier — including `world_agent` — may query it.

**Implementation**: The query interface workflow (not `agent_clearance_lookup.json`, which maps agents to tiers, not tiers to namespaces) must implement an explicit namespace blocklist checked before routing any query to Pinecone:

```
BLOCKED_NAMESPACES = ["caio-pending-review"]
if target_namespace in BLOCKED_NAMESPACES:
    return { error: "namespace not queryable", status: 403 }
```

This blocklist fires regardless of clearance tier — `world_agent` gets the same 403. The Pinecone API key used by n8n workflows still has full access (needed for promotion/deletion), but the query interface's routing layer never passes through to `caio-pending-review`.

**Document in `config/agent_clearance_lookup.json`**: Add `"blocked_namespaces": ["caio-pending-review"]` as an explicit config field so the exclusion is visible alongside the clearance hierarchy.

#### G3. M5 Reclassification Path — RESOLVED

**Root cause**: WF-11 fires on Pub/Sub within seconds of meeting end; WF-12's 3-min cron may not have tagged `sb_category` yet.

**Design**: Pre-check with retry queue — avoid ever writing wrong sensitivity to Pinecone.

1. **WF-11 pre-check**: before ingesting, read `sb_category` from `extendedProperties.shared` on the Calendar event via DWD.
2. **If category present** → derive sensitivity per M5, ingest immediately, done.
3. **If category missing** → write to BigQuery `pending_classification` table: `{conferenceId, calendar_event_id, organizer_email, ingestion_queued_at, retry_count: 0, retry_at: now+15min}`. Do NOT write to Pinecone yet.
4. **Reconciliation sweep** (Cloud Function, M4, runs every 15 min) checks `pending_classification` table:
   - Re-fetch Calendar event via DWD, check `sb_category`
   - If present → derive sensitivity, ingest to Pinecone (correct sensitivity from first write), delete from `pending_classification`, done.
   - If missing and `retry_count < 3` (< 45 min elapsed) → increment `retry_count`, update `retry_at`, continue.
   - If missing and `retry_count >= 3` → ingest as `restricted` with `sb_reclassify_pending: true` metadata flag + `sb_classification_source: timeout_failclosed`; send Slack alert to PM; delete from `pending_classification`.
5. **Ongoing sweep pass**: for any Pinecone record in `caio-pending-review` or `caio-engagements` with `sb_reclassify_pending: true`, re-check Calendar event. Once `sb_category` appears, upsert with correct sensitivity and clear the flag.

**Net effect**: the common case (WF-12 tags within 15 min) writes the correct sensitivity on first Pinecone write. The tail case (WF-12 misses or event is genuinely untagged) gets human escalation after 45 min. The `sb_reclassify_pending` flag makes all timeout-failclosed records findable and reclassifiable.

---

## Prioritized Execution Sequence (Phase A + B Interleaved)

This is the recommended order of operations. It front-loads zero-risk human actions and low-risk cron changes, then tackles the harder DWD refactor once Business Plus is propagating.

| # | Action | Owner | Risk | Blocks |
|---|--------|-------|------|--------|
| 1 | Enable Business Plus policies in Admin Console (A1) | ~~joshdelos@~~ ✅ Done 2026-04-14 | None | — |
| 2 | Verify test meeting produces video + transcript + smart notes Doc | joshdelos@ | None | Confirms Step 1 propagated |
| 3 | ~~**Privacy policy + consent framework (N7)**~~ — **DECOUPLED**: send counsel email when convenient; no code depends on it. Legal insurance only. | joshdelos@ (parallel) | None | ~~WF-11 activation~~ None — decoupled |
| 4 | **Privilege carve-out policy (N6)** — populate `config/privilege_carve_out.json` via Google Doc template | joshdelos@ (parallel) | None | WF-12 already reads the skeleton defaults; populate when ready |
| 5 | ~~**User decisions D1 + D2 + M6**~~ — **RESOLVED 2026-04-13**: D1=backfill out-of-scope (cutoff 2026-04-20), D2=Cloud Scheduler + Cloud Function, M6=Option B quarantine namespace | ~~User~~ ✓ Done | None | — |
| 6 | Retune WF-01 GHL cron `*/15` → `*/30` (A2) | Claude via MCP | Low | — |
| 7 | Retune WF-04 Slack cron `*/15` → `*/30` (A2) | Claude via MCP | Low | — |
| 8 | Remove "Pre-Meeting Slack Reminder" from WF-11 design doc (A5) | Claude | None | — |
| 9 | Scope reduction audit — minimum-viable DWD scopes | Claude + joshdelos@ | Medium | WF-12 activation, WF-11 build |
| 10 | Aggregate GCP API quota audit across `high-bee-492616-f4` (N5) | Claude + joshdelos@ | None | WF-12 activation at scale |
| 11 | **Phase 0 credential gate** — 30-min binary test: Test 1 (JSON key paste) → Test 2 (escaped-newline PEM) → Test 3 (generic OAuth2 JWT-bearer); PASS any = Approach A (native n8n credential), FAIL all = Approach B (auth subworkflow). Full protocol in Phase B section below. | Claude via MCP | None (test only) | WF-12 refactor direction |
| 12 | **Update `config/chunking_config.json`** — add `meeting_cluster_id` + `participant_emails[]` contract to google_meet, gemini_notes, transcript sources (M1, M2) | Claude | Low | WF-12 refactor, WF-11 build |
| 13 | WF-12 refactor (Approach A if PASS, else B) + `sb_recording_exempt` filter (N6) + consent injection on FUTURE events only with `sendUpdates=none` (N3) | Claude via MCP | Medium | WF-07 pivot, WF-11 build |
| 14 | Activate WF-12 schedule trigger, monitor 3 cycles | Claude via MCP | Low | WF-07 pivot |
| 15 | Pivot WF-07 Calendar Ingestion target `joshdelos@` → `teams@`; handle syncToken 410 Gone | Claude via MCP | Low | — |
| 16 | ~~Pivot WF-11 DWD impersonation~~ — **FOLDED INTO STEP 19 item 10** (2026-04-14). WF-11 needs comprehensive auth refactor; doing just the `sub` claim is a half-measure. | ~~Claude~~ | — | — |
| 17 | **Build BigQuery logging infrastructure (N9 + M4 + G3)** — DDL designed (`docs/SingleBrain_BigQuery_Schema_Step17.md`); setup guide at `docs/SingleBrain_BigQuery_Setup_Guide.md`. joshdelos@ creates 3 tables in GCP Console + adds `bigquery.insertdata` DWD scope. | joshdelos@ via GCP Console | Medium | Step 19 build |
| 18 | **Provision initial Workspace Events API subscription** — design at `docs/SingleBrain_WorkspaceEvents_Step18.md`. joshdelos@ creates Pub/Sub topic + push subscription + Workspace Events subscription in GCP Console. | joshdelos@ via GCP Console | Low | Step 19 activation |
| 19 | **Harden existing 27-node WF-11** (NOT rebuild from scratch): (1) PEM out of jsCode → staticData, (2) sb_recording_exempt check, (3) meeting_cluster_id + participant_emails metadata (M1/M2), (4) sensitivity from sb_category fail-closed (M5/G3), (5) route to caio-pending-review (M6/G1), (6) BigQuery conference_ledger writes, (7) BigQuery pending_classification queue (G3), (8) D1 cutoff 2026-04-20, (9) Webhook Trigger for Pub/Sub + Schedule as M4 fallback, (10) DWD pivot joshdelos@ → teams@ (Step 16/N1). **Depends on Steps 17+18 only. Step 3 decoupled.** | Claude via MCP | High | WF-13 build |
| 20 | Build Workspace Events subscription renewal + reconciliation sweep on **Cloud Scheduler + Cloud Function** (D2 resolved) | Claude via GCP | Medium | Steady-state WF-11/WF-13 |
| 21 | Build WF-13 Gemini Notes Ingestion (A3) with same cluster_id + sensitivity + dual-trigger pattern | Claude via MCP | Medium | — |
| 22 | WF-08 enhancements: silence detector + holiday exclusion (N4) + Workspace Events subscription health check | Claude via MCP | Low | — |
| 23 | Drive retention policy — archive >90d to Coldline, delete at 180d | joshdelos@ (Admin) | None | Steady-state |
| 24 | Migrate WF-05 Drive watch → Workspace Events API (A6) | Claude via MCP | Low | — (Phase 2) |

**Critical dependency chain** (updated 2026-04-14 — counsel email decoupled from build):
- Step 1 must complete 24h before Step 2 (Google policy propagation). ✅ Done 2026-04-14.
- ~~Steps 3, 4 are hard prerequisites for WF-11 activation.~~ **REVISED**: Step 3 (counsel email) is **legal insurance, not a technical dependency**. No automation or code depends on it. Send when convenient; it runs in parallel with everything. Step 4 (privilege carve-out) populates `config/privilege_carve_out.json` which WF-12 already reads — send the Google Doc list when ready.
- Steps 6-10: ✅ All complete (cron retune, scope audit, quota audit, Phase 0 credential gate).
- Steps 11-14: ✅ All complete (credential fix, WF-12 refactor + features + hardening, activation verified).
- Step 15: ✅ Complete (WF-07 pivoted to teams@ calendar, verified).
- Step 17 (BigQuery infrastructure) **must** land before Step 19 Wave 2 — delivers the audit table + idempotency ledger + pending_classification queue. DDL designed; joshdelos@ creates in GCP Console. **NOTE (2026-04-14)**: `bigquery.insertdata` DWD scope is NOT needed — BigQuery uses service account IAM directly, no user impersonation required. Skip Step 7 of the BigQuery Setup Guide.
- Step 18 (Workspace Events subscription) **must** be provisioned before Step 19 Wave 2 activation — WF-11's Pub/Sub trigger needs a target. Design doc ready; joshdelos@ provisions in GCP Console.
- **Step 19 Wave 1 COMPLETE (2026-04-14)**: Items 1, 2, 3, 4, 5, 8 implemented + Item 10 confirmed already done. PEM bootstrapped to staticData and cleaned. Pre-flight fixes P2 (label rename), P3 (timezone fix), P7 (dedup metadata) applied. Wave 2 (items 6, 7, 9) blocked on Steps 17 + 18.
- **WF-11 Activation Gate**: ALL 6 GATES PASS (2026-04-15). G1 (recording mimeType verified), G2 (BigQuery done, Pub/Sub deferred), G3 (WF-11b built + Slack configured), G4 (PEM in $vars), G5 (GCP provisioned, joshdelos@ Owner), G6 (all pre-flight fixes applied). SOP alignment: WF-11b-Sweep deactivated (no auto-promote), owning_department metadata added. See `reports/shimmying-churning-quasar.md` for full gate detail + `docs/SingleBrain_Call_Storage_Access_Overview.md` for stakeholder overview.

---

## Next Phase: Step 19 Split Execution (2026-04-14)

### Context

Steps 6-18 are complete (design or execution). Step 19 (WF-11 hardening) has 10 items, but only 3 depend on joshdelos@'s GCP provisioning (BigQuery tables + Workspace Events subscription). The other 7 are independent and can proceed immediately.

### Approach: Split Step 19 into Two Waves

**Wave 1 (start now — no GCP dependency):**

| # | Item | What changes in WF-11 |
|---|------|----------------------|
| 1 | PEM out of jsCode → staticData | Node 2 + Node 8: extract PEM, store in `$getWorkflowStaticData('global').pem`, replace inline references |
| 10 | DWD pivot joshdelos@ → teams@ | Node 2: change JWT `sub` claim from `joshdelos@` to `teams@chiefaiofficer.com` |
| 2 | sb_recording_exempt check | New check before ingestion: read `extendedProperties.shared.sb_recording_exempt` from calendar event, skip if `true` |
| 3 | meeting_cluster_id + participant_emails | Add to Pinecone metadata in Node 17 (Build Pinecone Record) per M1/M2 contract in `config/chunking_config.json` |
| 4 | Sensitivity derivation | Read `extendedProperties.shared.sb_category` → derive sensitivity; fail-closed to `restricted` if missing; add `sb_reclassify_pending: true` flag |
| 5 | Route to caio-pending-review | Change namespace in Node 17 from `caio-engagements`/`caio-unmatched` → `caio-pending-review` (all records go to quarantine first) |
| 8 | D1 cutoff 2026-04-20 | Add date check: skip any meeting with `start.dateTime` before `2026-04-20T00:00:00Z` |

**Wave 2 (after joshdelos@ completes Steps 17 + 18):**

| # | Item | What changes in WF-11 |
|---|------|----------------------|
| 6 | BigQuery conference_ledger writes | Add HTTP Request nodes to write processing status per step to `single_brain_audit.conference_ledger` |
| 7 | BigQuery pending_classification queue | Add write to `pending_classification` table when sb_category missing (G3 retry queue) |
| 9 | Webhook Trigger for Pub/Sub | Add Webhook Trigger node (path: `/webhook/wf-11-meet-event`); keep Schedule Trigger as M4 dual-trigger fallback |

### Execution Method

Use `/subagent-driven-development` per the established pattern:
- Wave 1: 7 items as 2-3 implementer tasks + spec review per task
- Wave 2: 3 items as 1-2 implementer tasks + spec review
- Final code review after both waves

### Verification

After Wave 1: manual test execution of WF-11 (deactivated; fire via manual trigger). Verify:
- PEM not in any jsCode (grep for `BEGIN PRIVATE KEY`)
- Events before 2026-04-20 are skipped
- sb_recording_exempt events are skipped
- Pinecone record metadata includes meeting_cluster_id + participant_emails
- Namespace is `caio-pending-review` (not `caio-engagements`)
- DWD impersonates teams@ (check Calendar API response `summary` field)

After Wave 2: verify BigQuery writes + Webhook Trigger responds to test POST.

After both: activate WF-11 schedule trigger, monitor 3 cycles (same as Step 14 for WF-12).

### Outstanding Deliverable

The executive architecture overview MD file (requested earlier, deferred during Step 3 discussion) should be produced as part of this phase. One-page visual showing how WF-12 → WF-07 → WF-11 pipeline works with current status badges.

---

## Step 3 (Legal Review) — DECOUPLED FROM BUILD (2026-04-14)

### Decision

**Step 3 is decoupled from all technical development. No code, automation, or build step depends on it.** Send the counsel email when convenient as a parallel business hygiene task. The only thing counsel sign-off strengthens is the legal defense if an external attendee later challenges their meeting being AI-processed — it does not gate any Step 19 code change.

### Original Question

Was Step 3 (counsel email + privacy policy + DSAR intake) a hard blocker on technical development?

### Pre-Decision Analysis (verified via codebase exploration)

No n8n node, no Code-node function, no HTTP Request parameter, and no Pinecone metadata field depends on counsel approval. The Explore agent confirmed:
- WF-11 has NO internal-only meeting filter (Node 11 filters attendee emails for GHL matching, not ingestion eligibility)
- WF-12's consent injection uses draft text that counsel would refine but not structurally change
- Every technical step (6–18) is orthogonal to consent/privacy work

### Decision Taken: Fully Decoupled (2026-04-14)

Step 3 removed from all technical dependency chains. All steps proceed without it.

| Step | Status (2026-04-14) |
|------|---------------------|
| Steps 6–15 | ✅ Complete |
| Step 16 (WF-11 DWD pivot) | Folded into Step 19 |
| Step 17 (BigQuery infra) | ✅ Design complete — joshdelos@ creates tables |
| Step 18 (Workspace Events sub) | ✅ Design complete — joshdelos@ provisions |
| **Step 19 (WF-11 hardening)** | Depends on Steps 17 + 18 only. **Step 3 is not a gate.** |
| Step 20 (Renewal cron) | Concurrent with Step 19 |

**Net effect**: Step 19 build starts as soon as joshdelos@ creates BigQuery tables + provisions Workspace Events subscription. Counsel email is a parallel hygiene task with zero impact on any build step.

### What's Genuinely Compromised If Step 3 Is Permanently Skipped

These are real consequences, not theoretical:

| Risk | Magnitude | Trigger |
|------|-----------|---------|
| **CalECPA violation** (CA Penal Code §632) | Misdemeanor + civil liability ($5,000+ per violation) | Any CA-resident attendee recorded without all-party consent |
| **BIPA violation** (740 ILCS 14) | $1,000–$5,000 per violation × per attendee × per recording | Any IL-resident attendee whose voice is captured (potentially biometric) |
| **GDPR violation** (Art. 6 + 7) | Up to €20M or 4% global revenue, whichever higher | Any EU/UK-resident attendee processed without lawful basis |
| **DSAR exposure** (GDPR Art. 12, CCPA) | Automatic violation if covered subjects exist + no intake | Any external attendee from covered jurisdiction; 30-day SLA penalties accrue |
| **Vendor security review failure** | Lost B2B sales opportunities | Enterprise prospect asks "what's your DSAR process?" — no answer = fail |
| **Insurance/SOC2 finding** | Premium increases, audit failures | D&O, cyber insurance, SOC2 audit asks for privacy policy + sign-off |
| **Client trust erosion** | Churn risk | Existing client discovers their meetings were AI-processed without disclosure |

The risk grows monotonically with usage — every external-attendee meeting ingested into Pinecone before Step 3 is complete is a future liability if challenged.

### Rejected Alternatives (for the record)

- **Path B (self-publish without counsel)**: weaker legal defense; D&O/cyber insurance and SOC2 audits would flag it. Rejected.
- **Path C (internal-only meetings filter)**: major functional reduction — misses prospect/client calls. Rejected.

Both remain available if circumstances change. Neither affects any technical decision.

---

## Human Prerequisites Runbook (Steps 1-4) — joshdelos@ Execution Guide

**Purpose**: Guide for joshdelos@ to complete the remaining GCP provisioning and optional compliance tasks. **Step 19 technical build depends ONLY on Steps 17 + 18.** Step 3 (counsel email) is decoupled — send when convenient, does not gate any code change.

**Deliverable**: A dedicated runbook file will be created at `docs/SingleBrain_Human_Prerequisites_Runbook.md` with the content outlined below. This section in the plan serves as the design spec for that runbook.

### Parallelization Gantt

| Day | Prereq 1 (Admin) | Prereq 2 (Test) | Prereq 3 (Legal) | Prereq 4 (Carve-Out) |
|-----|------------------|-----------------|------------------|----------------------|
| 1   | Enable policies (30 min) | — | Email counsel + draft consent (30 min) | Enumerate privileged accounts (30 min) |
| 2   | 24h propagation wait | Run test meeting (15 min) | Counsel review in progress | Draft policy memo (2-3 hrs) |
| 3-6 | — | — | Counsel review | Policy memo sign-off |
| 7-14| — | — | Counsel sign-off + publish | Done (waits for Step 13 integration) |

**Note**: Prereq 3 (legal review) is decoupled from the technical build (see Step 3 Deferral Assessment above). Send when convenient — it does not hold any technical step. Starting early is still recommended for legal hygiene but is not on the critical path.

### Prereq 1: Enable Business Plus Policies in Admin Console (30 min + 24h wait)

**1a. Meet auto-recording**
- URL: `admin.google.com` → Apps → Google Workspace → Google Meet → "Meet video settings"
- Setting: "Recording" → toggle "Let people record their meetings" to ON; set "Recording options" → "Record meetings automatically" ON (if available at Business Plus tier)
- Scope: applied to all OUs (or a test OU first if phased rollout preferred)
- Save

**1b. Meet auto-transcription**
- Same screen: "Meet transcripts" → toggle "Let people transcribe their meetings" ON; set "Transcribe meetings automatically" ON
- Save

**1c. Gemini smart notes (auto-generation)**
- URL: `admin.google.com` → Apps → Google Workspace → Gemini for Google Workspace → "Smart features"
- Setting: "Take notes for me in Meet" → ON domain-wide
- Save

**1d. Verify Gemini license assignment**
- URL: `admin.google.com` → Billing → Subscriptions → Gemini for Google Workspace → Licenses
- Verify: All 46 domain users (confirmed 2026-04-14) have a Gemini license assigned
- If missing: click "Assign licenses" → select users → assign
- Record: the total license count should equal domain user count

**1e. Propagation wait**
- Record the enable timestamp (wall-clock)
- Do NOT proceed to Prereq 2 for 24 hours
- Google documents policy propagation as up to 24-48 hours; 24h is the conservative wait

**Acceptance**: Admin Console screenshots of all 3 toggles ON + Gemini license assignment confirmed. Archive screenshots in secure location (Drive folder `/Admin Records/BusinessPlus-Enable-2026-04/`).

### Prereq 2: Verification Test Meeting (15 min active + 30 min wait)

**2a. Schedule test meeting**
- Calendar → Create event
- Title: `WF-11 Verification Test - YYYY-MM-DD`
- Duration: 5 minutes (enough for auto-record + transcript + notes to trigger)
- Attendees: just `joshdelos@` + 1 other domain user (e.g., co-founder or teams@)
- Ensure "Add Google Meet video conferencing" is enabled on the event

**2b. Run the meeting**
- Both attendees join
- Speak 3-5 sentences of varied content (triggers transcript + notes generation)
- End the meeting cleanly (do not crash/abandon — artifacts may be incomplete)

**2c. Verify Drive artifacts (wait ~15-30 min post-meeting)**
- Open `joshdelos@`'s Drive (as organizer)
- Navigate: My Drive → `Meet Recordings` (or similar folder name — may vary)
- Expect THREE artifacts for the test conference:
  - [ ] Video MP4 file (~5-50 MB for 5 min depending on resolution)
  - [ ] Transcript Google Doc (text of what was said)
  - [ ] Smart Notes Google Doc (Gemini-generated summary)

**2d. Verify API visibility (optional but recommended)**
- In n8n, open a test workflow or HTTP Request Tool
- GET `https://meet.googleapis.com/v2/conferenceRecords` (requires `meetings.space.readonly` scope — available via existing DWD credential)
- Confirm the test conference appears in the list

**Acceptance**: All 3 Drive artifacts present; API returns the conference record. If any artifact is missing, roll back to Prereq 1 and verify the specific setting didn't propagate.

### Prereq 3: Legal Review — Consent Framework + Privacy Policy + DSAR Intake (1-2 weeks)

**Start on Day 1 in parallel with Prereqs 1 and 4.** This is the longest-pole item.

**3a. Draft consent disclosure language** (template — counsel will refine)

The following text will be injected by WF-12 into the `event.description` of FUTURE events (never retroactive) that have external attendees:

> "This meeting may be recorded, transcribed, and summarized using AI-assisted systems (Google Meet auto-recording, Google Gemini for Workspace). Recordings and AI-generated summaries may be processed by ChiefAIOfficer.com's internal AI intelligence system for business operations (customer success monitoring, deal progression, meeting summaries). Content is not shared externally. External participants who do not consent may opt out by notifying privacy@chiefaiofficer.com before the meeting; upon opt-out, the meeting's artifacts will be excluded or deleted from AI processing. For data subject requests (access, rectification, deletion), contact privacy@chiefaiofficer.com. Last updated: [date]."

**Placement strategy** (per N3 gap resolution in this plan):
- **Primary**: Injected into `event.description` by WF-12 on FUTURE events only; PATCH uses `sendUpdates=none` (per N3) so attendees are not re-emailed
- **Secondary**: Add a standing clause to GHL scheduling form footer (booking-time disclosure)
- **Tertiary**: Link to full privacy policy from the invite footer

**3b. Privacy policy updates** — additions to the public privacy policy at `chiefaiofficer.com/privacy`:

1. **AI processing disclosure** (new clause):
   > "We use AI-assisted tools (Google Gemini for Workspace, OpenAI) to summarize, index, and query meeting content, Slack messages, CRM records, and internal documents. These tools process data for internal business operations only. No AI-processed content is shared with third parties or used to train external models."

2. **Retention terms** (new clause):
   > "Meeting recordings are retained for 180 days (archived to cold storage after 90 days). AI-generated embeddings in our internal intelligence system are retained for the duration of the business relationship with the client. Query audit logs are retained for 90 days in BigQuery. Upon account closure or data subject erasure request, all artifacts are deleted within 30 days."

3. **Data subject rights** (expanded clause): explicitly enumerate right to access, rectify, erase, restrict processing, data portability. Reference DSAR intake (3c).

4. **Legal basis (GDPR Art. 6)**:
   - For current clients: Art. 6(1)(b) — contract performance
   - For external attendees on prospect calls: Art. 6(1)(a) — explicit consent via disclosure (3a)
   - For internal employee meetings: Art. 6(1)(f) — legitimate interests (with carve-out per Prereq 4)

5. **Cross-border transfer**: If processing occurs in the US but data subjects are in the EU/UK, document the transfer mechanism (SCCs, adequacy decision, or similar). Counsel to confirm.

**3c. DSAR intake endpoint** — recommended: Option A (simplest for 25-person company)

- **Option A (recommended)**: Dedicated email `privacy@chiefaiofficer.com` with documented SLA of 30 days (per GDPR). Human-driven process:
  1. Requester emails `privacy@chiefaiofficer.com` with subject "DSAR Request - [type]"
  2. joshdelos@ (or designated privacy lead) acknowledges within 3 business days
  3. Lead runs SQL query against BigQuery `query_audit` + Pinecone `participant_emails[]` `$in` filter (per M2) to locate records
  4. For erasure: lead deletes from Pinecone using `participant_emails` filter, deletes from BigQuery audit tables, marks in `caio-pending-review` if present
  5. Lead replies with confirmation + evidence of deletion within 30 days

- **Option B**: Web form at `chiefaiofficer.com/privacy/dsar` routing to a Notion inbox or Linear project with SLA automation. Premature for current scale but worth revisiting at 100+ external contacts.

- **Option C**: Automated API endpoint. Premature. Revisit at 500+ external contacts.

**3d. Outside counsel sign-off**
- Identify engagement counsel (use existing CAIO business counsel)
- Send: 3a (consent text), 3b (policy additions), 3c (DSAR process) for review
- Budget: 1-2 billable hours for review + 1 round of edits
- Capture sign-off via signed email, counsel memo, or engagement letter addendum
- Archive: `docs/legal/privacy-policy-v2-counsel-signoff-YYYY-MM-DD.pdf` (off-repo, secure Drive)
- Publish updated privacy policy at `chiefaiofficer.com/privacy` with new version date

**Acceptance**: Privacy policy live at public URL with new version date; DSAR email is monitored and responsive; counsel sign-off archived.

### Prereq 4: Privilege Carve-Out Policy (1 week)

**Start on Day 1 in parallel.** Does not require counsel sign-off (internal policy only), but the exempt-account list feeds directly into Step 13 WF-12 refactor.

**4a. Enumerate privileged accounts/groups**

Meetings involving these accounts must be exempt from auto-recording (fail-closed by default):

| Category | Account Patterns | Rationale |
|---|---|---|
| Legal | `legal@chiefaiofficer.com`, `*@counsel-firm-name.com`, any named attorney emails | Attorney-client privilege waiver if recorded |
| HR | `hr@chiefaiofficer.com`, `people@`, named HR rep emails | HR discovery exposure, employee privacy |
| Compliance | `compliance@` (if exists) | Regulatory privilege |
| Executive 1-on-1s (optional) | CEO-direct-report pairs identified by calendar title | Sensitive personnel context |

**joshdelos@ action**: list every such account/group in `config/privilege_carve_out.json` (structure defined in 4d below). If no such accounts exist yet, document that explicitly — it means the current rule-set is title-pattern-only.

**4b. Define pattern-matching rules**

WF-12 Node 8 (to be built in Step 13) will evaluate each event against these conditions. An event is PRIVILEGED (set `sb_recording_exempt: true`) if ANY of:

1. Any attendee email matches the allowlist from 4a (exact match or wildcard domain)
2. Event title matches regex: `/1:?1|1on1|performance review|attorney.client|privileged|confidential (HR|legal)|exit interview|disciplinary/i`
3. Event is on a calendar marked privileged in config (e.g., `hr-calendar@chiefaiofficer.com`)
4. Any attendee's email domain is in the external-counsel allowlist

WF-11 checks `sb_recording_exempt` before ingestion and SKIPS any event with this tag — no recording is discovered, no Pinecone write attempted.

**4c. Policy memo**

Create an internal memo (NOT in repo — store in Drive `/Policies/Privilege Carve-Out/`) containing:
- Scope: what the policy covers (auto-recording + AI processing of meeting artifacts)
- Exempted account list (cite 4a location in config)
- Event-matching rules (cite 4b)
- Enforcement mechanism (WF-12 tags + WF-11 skips)
- Audit trail: BigQuery logs exempted events (event ID, timestamp, reason triggered) for compliance review
- Override procedure: if a non-privileged meeting gets miscategorized, joshdelos@ manually removes `sb_recording_exempt` in Calendar `extendedProperties` via script
- Review cadence: quarterly re-review of allowlists + regex patterns
- Sign-off: joshdelos@ + any HR/legal counterpart

**4d. Config file: `config/privilege_carve_out.json`**

Create the file with this structure (to be consumed by WF-12 Node 8 in Step 13):

```json
{
  "_description": "Privilege carve-out rules for auto-recording. WF-12 evaluates events against these and sets sb_recording_exempt=true. WF-11 skips any event with that tag.",
  "_updated": "YYYY-MM-DD",
  "_policy_memo": "See /Policies/Privilege Carve-Out/ in company Drive for full policy",
  "exempt_attendees": [
    "legal@chiefaiofficer.com",
    "hr@chiefaiofficer.com"
  ],
  "exempt_attendee_domains": [
    "counsel-firm-name.com"
  ],
  "exempt_title_regex": "/1:?1|1on1|performance review|attorney.client|privileged|confidential (HR|legal)|exit interview|disciplinary/i",
  "exempt_calendars": [],
  "fail_closed": true,
  "fail_closed_description": "If WF-12 cannot evaluate an event for any reason (network error, config parse failure, etc.), default to exempt=true to avoid accidental recording."
}
```

**Acceptance**: `config/privilege_carve_out.json` committed to the repo; policy memo signed and archived in Drive; allowlists reviewed by any HR/legal counterpart if applicable.

### Completion Checklist

**Tier 1 — Unblocks Step 19 BUILD** (Claude can start hardening WF-11):
- [x] **Prereq 1**: Admin Console toggles ON + Gemini licenses (46 users) ✅ Done 2026-04-14
- [ ] **Step 17**: BigQuery tables created in GCP Console (`docs/SingleBrain_BigQuery_Setup_Guide.md`)
- [ ] **Step 18**: Workspace Events subscription provisioned in GCP Console (`docs/SingleBrain_WorkspaceEvents_Step18.md`)

**Tier 2 — Unblocks Step 19 GO LIVE** (WF-11 activated for production ingestion):
- [ ] **Prereq 2**: Test meeting verified (MP4 + transcript Doc + smart notes Doc in Drive)
- [ ] **Prereq 4**: `config/privilege_carve_out.json` populated with real exempt emails/domains

**Tier 3 — Legal insurance (decoupled, no code dependency)**:
- [ ] **Prereq 3**: Counsel email sent + sign-off received + privacy policy published. Optional for build; strengthens legal defense.

### Runbook File Creation (on ExitPlanMode)

On approval, I'll create the standalone runbook file at `docs/SingleBrain_Human_Prerequisites_Runbook.md` containing the content above plus:
- Expanded troubleshooting sections (e.g., "What to do if Gemini Notes don't appear after 24h")
- Specific Drive folder paths observed during Prereq 2
- Links to Google's own docs for each Admin Console setting
- A fillable completion checklist joshdelos@ can check off as each prereq completes

The existing plan file is not modified further after this point — the runbook is the standalone operational doc.

---

## Executive Architecture Overview (2026-04-14)

**Deliverable**: Create `docs/SingleBrain_Architecture_Overview.md` — a one-page visual overview of how WF-11 and WF-12 work together with Business Plus. Audience: executives and non-technical stakeholders. No jargon.

**Content**: The ASCII flow diagram showing Business Plus → WF-12 (live) → WF-07 (live) → WF-11 (pending) pipeline with current status badges (live/pending), plain-English descriptions of what each component does, what's working today vs what's gated on human actions, and a glossary-free explanation of the full meeting → recording → AI intelligence flow. Includes the Drive folder structure and the relationship Gabriel described in Slack.

**Format**: Large status-badged flow diagram at top, followed by a "What's Live Today" section and a "What's Coming Next" section. Maximum one scroll on a laptop screen.

---

## Phase A: Cron + Ingestion Simplification (Aligned to Business Plus)

### A1. Activate Business Plus Features in Admin Console (PREREQUISITE — joshdelos@ action)

Before any workflow refactor, the Business Plus features must be enabled in Google Admin Console. This is a human action, not Claude/MCP work.

1. Apps → Google Workspace → **Google Meet** → Video settings → enable "Automatically record meetings"
2. Apps → Google Workspace → **Google Meet** → Video settings → enable "Automatically transcribe meetings"
3. Apps → Google Workspace → **Gemini for Workspace** → enable smart notes domain-wide
4. Verify Gemini license is assigned to all 46 domain users (confirmed 2026-04-14) (or at minimum to all CAIOs)
5. Wait 24h for policy propagation before testing (Google's documented delay)

**Verification**: schedule a test 1-min Meet meeting, check organizer's Drive `/Meet Recordings/` folder for: video MP4, transcript Doc, smart notes Doc.

### A2. Cron Schedule Changes (No Code, Just Reschedule)

| Workflow | Current Cron | New Cron | Why |
|----------|--------------|----------|-----|
| WF-01 GHL Ingestion | `*/15 * * * *` | `*/30 * * * *` | GHL data is low-velocity; 30 min sufficient for intelligence retrieval; halves API call volume |
| WF-04 Slack Ingestion | `*/15 * * * *` | `*/30 * * * *` (interim) → Events API webhook (long-term) | Same rationale as WF-01; Slack Events API eliminates polling entirely once new app is built |
| WF-05a Drive Watch Renewal | `0 */23 * * *` | KEEP (24h channel TTL is hard limit) | Cannot reduce until Workspace Events API migration extends TTL to 7 days |
| WF-07 Calendar Ingestion | `*/30 * * * *` | KEEP frequency, but PIVOT target from `joshdelos@` → `teams@` after WF-12 activates; must handle syncToken `410 Gone` when switching target calendar | `teams@` becomes single-calendar view of all domain meetings via WF-12's attendee injection |
| WF-08 Health Monitor | `0 7 * * *` | KEEP | Daily digest is appropriate |
| WF-06 HUB Ingestion | `0 6 * * *` | KEEP | Daily activity data is inherently daily |
| WF-12 Calendar Event Watcher | `*/3 * * * *` | KEEP when unblocked | SOP compliance needs low latency; syncToken is cheap |
| WF-11 Meet Recording Sync | `*/30 * * * *` (stub) | **Replace with Workspace Events API Pub/Sub trigger** — no cron at all | Recording events fire in seconds, not 0-30 min latency |

**Estimated impact**: 50% reduction in scheduled background API calls per day. WF-01 + WF-04 alone go from 192 daily executions to 96.

### A3. New Workflow: WF-13 Gemini Notes Ingestion

Business Plus enables this — config is already pre-defined in `config/chunking_config.json` lines 62-71.

| Field | Value |
|-------|-------|
| Trigger | Workspace Events API → Pub/Sub → n8n Webhook on `google.workspace.meet.conferenceRecord.v1.smartNotesCompleted` (Developer Preview) |
| Fallback trigger | If Events API unstable: Drive `changes.watch` on each organizer's `/Meet Recordings/` folder, filter MIME `application/vnd.google-apps.document` |
| Discovery | DWD impersonate organizer → list new Docs in `/Meet Recordings/` → filter to smart notes by name pattern + creation timestamp |
| Content extraction | Drive `files.export` as `text/plain` |
| Chunking | Per `config/chunking_config.json`: split on headings (Summary, Action Items, Key Topics), max 500 tokens, 50-token overlap |
| Pinecone metadata | `source=gemini_notes`, `record_type=meeting_notes`, `domain=strategic`, `sensitivity=<derived from WF-12 sb_category per M5; fail-closed to restricted if tag missing>`, `meeting_cluster_id=<conferenceId>` (per M1), `participant_emails=[...]` (per M2) |
| License gate | Check organizer's Gemini license before ingestion attempt |
| Build sequence | After WF-11 V0 is validated (uses same DWD pattern + same Drive routing) |

### A4. New Workflow Branch: Transcript Ingestion

Auto-transcription generates a Google Doc per meeting (separate from Gemini Notes). Two options:
- **Option 1**: Add as a parallel branch in WF-11 (after recording routing, fetch transcript Doc, embed)
- **Option 2**: Build as WF-14 Transcript Ingestion (separate workflow, same DWD pattern)

**Recommendation**: Option 1 (branch in WF-11) — same conferenceId scope, same Drive routing, same auth. No need for separate workflow.

### A5. Eliminate Pre-Meeting Slack Reminder Feature

The "Pre-meeting Slack reminder" feature in WF-11 design (`reports/precious-tickling-thimble.md` lines 44-46) was a Business Standard workaround for "remind the host to click Record." With auto-recording, this feature is **obsolete**. Remove from the WF-11 design before building.

### A6. Migrate WF-05 Drive Watch to Workspace Events API (Long-term)

When `/Clients/` folder migrates to a Shared Drive (already done — confirmed Content Manager access for `teams@`):
- Replace Drive `changes.watch` (24h max TTL) with Workspace Events API subscription (7-day TTL)
- Reduces WF-05a renewal frequency from `0 */23 * * *` to `0 0 */6 * *`
- Lower failure surface (one less expiring channel to renew)

This is a Phase 2 enhancement — defer until WF-12/WF-11 are stable.

---

## Phase B: WF-12 + WF-11 DWD Refactor (Updated for Business Plus)

### Blockers Context

Two Calendar/Meet workflows are blocked on the same root cause and a related secondary issue:

**WF-12** (Calendar Event Watcher) — 8 nodes built (`DSp9WdWAKhxAL3gM`), inactive. Enforces SOP by adding `teams@chiefaiofficer.com` as attendee on all domain Meet events via Calendar API PATCH.

**WF-11** (Meet Recording Sync) — 19-node design complete (`reports/precious-tickling-thimble.md`), only 5 nodes built in n8n (`IVkTrwmXcpuGDu6J`). Discovers Google Meet recordings via Calendar API, routes Drive files to teams@ folder + per-client subfolders, embeds metadata to Pinecone.

### The Two Blockers (Both Discovered Same Day)

**~~Blocker 1: HTTP-from-Code-node sandbox restriction~~** — **RESOLVED 2026-04-14**: `helpers.httpRequest(...)` (bare name, no `$` prefix) works in n8n Cloud Code nodes. The original investigation (April 10) tested `fetch`, `$helpers.httpRequest`, `this.helpers.httpRequest`, and `require('https')` — all blocked — but never tried the bare `helpers` binding. WF-11's existing 27-node build uses `helpers.httpRequest` successfully for JWT token exchange. Blocker 1 was a naming misunderstanding, not a real sandbox restriction. n8n's HTTP Request nodes with native `googleApi` credentials (Approach A) remain the preferred pattern for new work, but Code-node HTTP is available as a fallback.

**Blocker 2: n8n credential newline-stripping bug** — The n8n UI strips newlines from PEM private keys when saving the "Google Service Account" credential type, producing an invalid key. Connection test fails with `"secretOrPrivateKey must be an asymmetric key when using RS256"`. This is *why* the current code embeds the PEM inline in Code nodes via MCP injection — it's a workaround for the credential UI bug, not a design preference.

### What Changed: Google Workspace Business Plus Upgrade

The workspace was recently upgraded from Business Standard to Business Plus. This means:
- **Auto-recording is now enabled domain-wide** via Admin Console policy
- WF-11's role shifts from "opportunistic discovery" (Fathom fallback when someone manually clicked Record) to "authoritative ingestion of every meeting"
- Gemini Notes auto-generation is now available (relevant to future WF-13)
- Pinecone storage planning needs revision — recording volume will be ~5-10x higher than designed for

### The Architectural Win

If we resolve Blocker 2 (n8n credential), Blocker 1 disappears entirely. n8n's HTTP Request nodes have built-in "Google Service Account" auth — they handle JWT signing AND token exchange internally. Result: ~50% fewer nodes, no manual JWT code, no token exchange code, no PEM embedding in Code nodes.

If Blocker 2 is unresolvable, we keep the manual JWT pattern but split each Code node into Code(build JWT) → HTTP Request(token exchange) → Code(continue). More nodes per workflow but works around both blockers.

## Approach: Refined via 3-Agent Chatroom Debate

User decision: **Approach C** — try Approach A first (30-min time-box), fall back to refined Approach B if needed.
User decision: **WF-12 first**, then decide WF-11 V0-vs-full scope based on what we learn from WF-12.

### What the Chatroom Changed

A 3-agent debate (Architect, Pragmatist, Critic — 2 rounds, all converged at confidence 7-8/10) sharpened the plan in three material ways:

1. **PEM-in-code is unacceptable, period.** All 3 agents agreed (Pragmatist conceded in Round 2). Workflow JSON exports leak the full private key with domain-wide Calendar + Drive write access. Falling back to "inline PEM with `.replace(/\\n/g, '\n')`" is no longer acceptable even in the time-pressed Approach B. **Approach B must store the PEM in a credential, not in Static Data and not in Code node code.**

2. **Approach A's "30-min time-box" needs a binary gate, not a clock.** The Critic and Architect both pushed back on a vague time-box. The new gate: a single HTTP Request node, using the credential under test, makes a successful call to `admin/directory/v1/users` impersonating `joshdelos@`. PASS = swap → done. FAIL = move to Approach B. No flailing.

3. **Centralized auth subworkflow is the fallback architecture, not scattered Code-node JWT signing.** Even if the native credential fails, the PEM lives in exactly ONE place (a single subworkflow that signs JWT + exchanges token + returns access_token). All consuming workflows call this subworkflow via Execute Subworkflow. Key rotation = single edit. Audit = single point.

4. **Scope reduction is a parallel must-do.** Currently the SA has `calendar.events` (write), `drive` (full), and 7 other scopes. WF-12 only needs `calendar.events` (it does PATCH writes). WF-11 needs `drive` (it does PATCH for addParents). But neither needs the full power of all 9 scopes today. Reduce to minimum viable BEFORE activating either workflow.

---

## Phase 0: Credential Gate (max 30 min, binary outcome)

**Goal**: Decide between Approach A (native credential) and Approach B (subworkflow + credential-stored PEM) using a single binary test, not exploratory diagnosis.

### Concrete Tests (in priority order)

**Test 1 — JSON key file paste** (~5 min, highest probability):
1. Use MCP `n8n_manage_credentials` with `action: getSchema, type: googleApi` to confirm field structure
2. Create test credential `Google SA — Single Brain (test)` of type `googleApi`
3. Paste the FULL service account JSON key file content (not just the PEM) into the credential
4. Validation node: HTTP Request → `GET https://admin.googleapis.com/admin/directory/v1/users?domain=chiefaiofficer.com&maxResults=1` with credential auth + `Delegated User` field set to `joshdelos@chiefaiofficer.com`
5. **Binary gate**: HTTP 200 + valid user JSON = PASS. Any error = move to Test 2.

**Test 2 — Escaped-newline PEM** (~5 min):
- Same setup, but paste PEM with `\n` escape sequences (text literal, not actual newlines) into the private key field
- Same validation request
- **Binary gate**: 200 = PASS, error = move to Test 3.

**Test 3 — Generic OAuth2 with JWT-bearer grant** (~10 min, Architect's proposal):
- Create credential of type `oAuth2Api` (generic)
- Token URL: `https://oauth2.googleapis.com/token`
- Grant type: `Custom` with body `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion={signed_jwt}`
- This may or may not be supported in n8n's credential UI — if the UI rejects custom grant types, immediately move to Approach B
- **Binary gate**: token returned = PASS, UI rejects custom grant = move to Approach B.

**Decision (hard stop at 30 min)**:
- ANY of Test 1/2/3 returns 200 → **Approach A**
- All 3 fail → **Approach B (refined)**

---

## Approach A: Native Credential — n8n handles auth (preferred)

### WF-12 Refactor (~6 nodes total — 60-90 min)

| New Node | Type | Purpose |
|----------|------|---------|
| 1 | Schedule Trigger | Every 3 min (unchanged) |
| 2 | Code | Read syncToken state from `$getWorkflowStaticData('global')` — pure data, no HTTP |
| 3 | HTTP Request | `GET admin/directory/v1/users?domain=chiefaiofficer.com` — credential: Google SA, impersonate `joshdelos@`. Auth handled by n8n. |
| 4 | Code | Build per-user sync items (pure data) |
| 5 | Split In Batches | Iterate users |
| 6 | HTTP Request | `GET calendar/v3/calendars/primary/events?syncToken=...` — credential: Google SA, impersonate per-user. Use n8n native pagination if API supports `nextPageToken`. |
| 7 | Code | Filter Meet events, idempotency check, build PATCH payload (pure data) |
| 8 | HTTP Request | `PATCH calendar/v3/.../events/{eventId}` — credential: Google SA, impersonate organizer |
| 9 | Code | Persist new syncToken (pure data) |

**Critical**: Verify in Phase 0 that the HTTP Request node's "Delegated User" field accepts per-request expressions (so we can vary the impersonation target between joshdelos@ for admin calls and per-user for calendar calls).

---

## Approach B (REFINED): Subworkflow Auth + Credential-Stored PEM (fallback)

**Key change from original Approach B**: PEM is NEVER inline in workflow Code nodes. It lives in n8n's encrypted credential store, accessed via `$credentials` from a single dedicated subworkflow.

### Step 1: Create the Auth Subworkflow

**New workflow**: `Single Brain — DWD Token Exchange (subworkflow)`

| Node | Type | Purpose |
|------|------|---------|
| 1 | Execute Workflow Trigger | Inputs: `{ scope, impersonateEmail }` |
| 2 | Code | Build JWT — reads PEM from `$credentials.privateKey`, signs RS256 JWT with provided scope + sub claim |
| 3 | HTTP Request | POST `oauth2.googleapis.com/token` with `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion={{$json.jwt}}` |
| 4 | Code | Parse response, return `{ access_token, expires_at }` |

**PEM storage**: Use n8n credential type `httpHeaderAuth` (or `googleApi` if it accepts the JSON file even though the connection test fails — we don't need the connection test to pass, we just need to read the field). Fall back to a custom credential type if available. **Never** Static Data, **never** inline in Code node code.

### Step 2: WF-12 Refactor (~10-12 nodes total)

| New Node | Type | Purpose |
|----------|------|---------|
| 1 | Schedule Trigger | Every 3 min |
| 2 | Execute Subworkflow | Call DWD Token Exchange with `{scope: "admin.directory.user.readonly", impersonateEmail: "joshdelos@"}` |
| 3 | Code | Read syncToken state, prepare admin token |
| 4 | HTTP Request | `GET admin/directory/v1/users` with bearer token |
| 5 | Code | Build per-user sync items |
| 6 | Split In Batches | Iterate users |
| 7 | Execute Subworkflow | Get per-user calendar token |
| 8 | HTTP Request | `GET calendar/v3/.../events?syncToken=...` (with n8n native pagination) |
| 9 | Code | Filter Meet events, prepare per-organizer impersonation list |
| 10 | Split In Batches | Iterate events needing PATCH |
| 11 | Execute Subworkflow | Get organizer-impersonating calendar token |
| 12 | HTTP Request | `PATCH calendar/v3/.../events/{eventId}` |
| 13 | Code | Persist new syncToken |

### Build Order (Approach B)
1. **Build the auth subworkflow first** + manual test that it returns a valid token (~30 min)
2. **WF-12 Node 8 PATCH replacement** — easiest, validates the pattern (~10 min)
3. **WF-12 Node 2 → Execute Subworkflow + Code** (~15 min)
4. **WF-12 Node 6 split** — hardest, has the per-user + per-organizer token loops (~45 min)
5. **Manual webhook test** — verify all nodes execute end-to-end
6. **Activate schedule trigger** — monitor next 3 cycles for clean execution

---

## Phase 1 (Parallel, Both Approaches): Scope Reduction

**Issue surfaced by Critic in chatroom**: The SA has 9 DWD scopes including `drive` (full) and `calendar.events` (write). WF-12 needs `calendar.events` (write). WF-11 needs `drive` (write). But the over-broad scopes increase blast radius if the credential leaks.

### Action (Day 1, parallel with Phase 0)
1. Audit which scopes each workflow actually needs:
   - WF-12: `admin.directory.user.readonly`, `calendar.events` (read+write)
   - WF-11: `calendar.events.readonly`, `calendar.readonly`, `meetings.space.readonly`, `drive`
2. Remove unused scopes from the Admin Console DWD authorization
3. Verify WF-12 + WF-11 still function with reduced scopes
4. Document the minimum scope list in `config/n8n_env_vars.json`

---

## WF-11 Refactor Path (Decided After WF-12 Completes)

After WF-12 validates the chosen approach, three options for WF-11:

**Option 1 — V0 minimum** (Calendar discovery + Meet recording fetch + Drive routing only): 8-10 nodes, ~2 hours. Defers GHL matching, Pinecone embedding, Slack alerts.

**Option 2 — Full 19-node design**: As specified in `reports/precious-tickling-thimble.md`, refactored using whichever approach (A or B) succeeded for WF-12. ~4-6 hours.

**Option 3 — Use teams@ calendar simplification**: Now that WF-12 ensures `teams@` is on every Meet event, WF-11 can poll teams@'s calendar instead of joshdelos@'s. One calendar = all domain meetings. Eliminates the Super Admin assumption. Worth 30 min of design revision.

**Recommended**: Build V0 first (Option 1), then layer on enrichment (toward full design) once recording flow is proven. Use Option 3's simplification regardless.

---

## Critical Files

| File | Purpose |
|------|---------|
| `reports/precious-tickling-thimble.md` | WF-11 19-node design, Calendar-first architecture |
| `reports/prancy-moseying-summit.md` | WF-12 V0/V1 consolidated plan |
| `docs/SingleBrain_WF12_Handoff.md` | WF-12 brainstorm + 2026-04-13 root cause update + refactor strategy |
| `config/n8n_env_vars.json` | DWD scope list, Slack channel mapping |
| `config/chunking_config.json` | google_meet entry (line 62-72) for WF-11 metadata embedding |
| n8n workflow `DSp9WdWAKhxAL3gM` | WF-12 V0, 8 nodes, INACTIVE, ready for refactor |
| n8n workflow `IVkTrwmXcpuGDu6J` | WF-11, 5 of 19 nodes, INACTIVE, awaiting full build |
| n8n credential `dl5FSMoE2LKSAdMG` | Existing Google Service Account credential (currently broken — newline bug) |

## Post-Upgrade Considerations (Business Plus)

These are NOT in scope for this refactor but should be tracked separately:

1. **Update WF-11 design doc** to remove Business Standard workarounds (Fathom fallback, manual recording references) — `reports/precious-tickling-thimble.md` lines 44-48
2. **Update Pinecone capacity planning** — recording volume now ~5-10x higher with auto-recording enabled domain-wide
3. **Plan WF-13** (Gemini Notes ingestion) — now unblocked by Business Plus
4. **WF-12 tag consumption in WF-11**: WF-11 should read WF-12's `extendedProperties.shared.sb_category` to enrich Pinecone metadata. Add to WF-11 design before build.

## Verification

### Phase 0 verification
- Test workflow: HTTP Request node → admin/directory/v1/users → returns user list (not 401)
- If PASS: credential schema field used + format documented for reuse

### WF-12 refactor verification
- Manual webhook fire of WF-12 → returns 200, all nodes execute green
- Inspect execution: confirm at least 1 Meet event was found and PATCH succeeded (or correctly skipped if teams@ already attendee)
- Verify `extendedProperties.shared.sb_*` tags appear on the patched event (open in Google Calendar)
- Activate schedule trigger; verify 3 consecutive cycles complete without error
- Check `caio-engagements` namespace in Pinecone for new records (if WF-12 V1 elements added)

### WF-11 refactor verification (when reached)
- Recording appears in `teams@/Meet Recordings/` folder within 30 min of meeting end
- Per-client routing: recording also appears in `teams@/Meet Recordings/{ClientName}/`
- If unmatched: lands in `teams@/Meet Recordings/Unmatched/`
- Pinecone record visible with `source=google_meet`, correct metadata
- Slack `#single-brain-ops-alerts` posts on PATCH failures or unmatched recordings

## Out of Scope (Defer to Next Sessions)

- WF-11 full 19-node build (decide scope after WF-12 validates)
- WF-13 Gemini Notes ingestion (new workflow design)
- Notion ingestion (WF-10) — blocked on Ops Manager
- Fathom WF-02 domain rebrand fix
- 48-hour historical backfill across all sources

---

## Appendix: Chatroom Debate Synthesis

Three Opus agents (Architect, Pragmatist, Critic) debated the refactor across 2 rounds. All converged at confidence 7-8/10. Full positions inline below for audit trail.

### Convergence Points (all 3 agents agreed)

| # | Conclusion | Round it converged |
|---|-----------|-------------------|
| 1 | PEM-in-code is unacceptable (workflow JSON exports leak the key) | Round 2 (Pragmatist conceded) |
| 2 | Try Approach A first with binary HTTP-200 gate, not vague time-box | Round 2 (Critic conceded the time-box is reasonable) |
| 3 | If Approach A fails: subworkflow auth, NOT scattered Code-node JWT | Round 2 (Pragmatist accepted subworkflow scoping) |
| 4 | Reduce SA scopes to minimum-viable as parallel must-do | Round 1 (raised by Critic, endorsed by all) |
| 5 | WF-12 first; WF-11 inherits the auth pattern | Round 1 (no disagreement) |

### Open Disagreements (user judgment if reached)

| Topic | Architect | Pragmatist | Critic |
|-------|-----------|-----------|--------|
| Best Approach A test | Generic OAuth2 with custom JWT-bearer grant | JSON key file paste into native Google SA credential | Either, with explicit binary gate |
| Token lifetime in subworkflow | Default 1h | Default 1h with mid-execution refresh check | Reduce to 30 min |
| WF-11 sequencing | Defer all decisions until WF-12 done | Defer all decisions until WF-12 done | Defer all decisions until WF-12 done (consensus) |

### Round 1 Positions (one-liner each)

- **Architect (Round 1, conf 7/10)**: Approach C in sequence but the 30-min time-box must be a permanent architectural gate — credential fix determines shape of every future workflow.
- **Pragmatist (Round 1, conf 7/10)**: Ship Approach B for WF-12 NOW. Skip Approach A. WF-12 is 80% done; theorizing about A keeps the workflow inactive.
- **Critic (Round 1, conf 7/10)**: Approach C is dangerously underspecified. PEM-in-code is a live credential leak. The real architecture problem is "why HTTP from Code nodes at all?"

### Round 2 Final Positions (one-liner each)

- **Architect (conf 7/10)**: 10-min binary test of HTTP Request + Generic OAuth2 with JWT-bearer grant. Pass = native cred. Fail = subworkflow with PEM in n8n credential (NOT static data).
- **Pragmatist (conf 8/10)**: 15-min diagnostic with JSON key file paste. Pass = native cred + replace Code HTTP with native Google nodes. Fail = subworkflow pattern (the Architect's idea, scoped down).
- **Critic (conf 8/10)**: 30-min sequence: try 3 fixes from Architect's R1 list. If pass = native + scope reduction. If fail = subworkflow + PEM in credential + scope reduction (non-negotiable).

### Key Mind-Changes

1. **Pragmatist (Round 1 → Round 2)**: Accepted that PEM-in-code is unacceptable even as temporary measure. Was strongest on "ship now"; conceded security takes precedence over speed when blast radius is domain-admin-equivalent.
2. **Architect (Round 1 → Round 2)**: Accepted that vague time-boxes invite sunk-cost drift. Refined the 30-min box into 3 sequential binary tests.
3. **Critic (Round 1 → Round 2)**: Withdrew objection to trying Approach A. Conceded a binary 30-min gate is "cheap insurance against building the wrong abstraction layer."

### Concerns Raised But Not Fully Resolved

1. **Subworkflow Execute behavior on n8n Cloud**: Both Architect and Critic flagged this as needing a 5-min verification before committing to Approach B. Status: unverified.
2. **Custom credential type for multi-line PEM**: Critic noted that if n8n's custom credential type also mangles newlines, we're back to base64-encoding the PEM in the credential. Status: unverified.
3. **Token expiry mid-execution**: Architect raised this for long-running WF-12 backfills. Mitigation: short-circuit refresh check or reduce token TTL to 30 min (Critic). Status: deferred to implementation time.

---

---

## Original Session Plan (for reference)

## Context

Two Claude Code sessions have been working on the Single Brain. **Session A** (this one) designed the architecture: PRD, Implementation Plan, Task Board, Chatroom debate, Co-Validate, Verification Loops, Walkthroughs. **Session B** (the other) executed Weeks 1-4 of the actual build, discovering real-world constraints and making pivots.

A handoff document (`docs/SingleBrain_Session_Handoff.md`) was created by Session B to enable continuation. This plan aligns both sessions and identifies the best next actions.

## Current System State (from Handoff + Exploration)

### What's Built (10 workflows, 94 n8n nodes)

| Workflow | Status | Blocker |
|----------|--------|---------|
| WF-01: GHL Ingestion | **ACTIVE** (11+ vectors in Pinecone) | None |
| Query Interface | **Ready** (6 nodes, SEC-01 through SEC-07) | Needs E2E test |
| WF-02: Fathom | **Ready** (17 nodes) | Webhook not registered; `api.fathom.video` DNS fails |
| WF-03: ClickUp | **DEFERRED** (built but inactive) | No historical data; Notion is primary PM |
| WF-04: Slack | **ACTIVE but broken** | Missing Slack app scopes (6 required) |
| WF-05: Google Drive | **Ready** | Credential expired — needs reconnect |
| WF-06: HUB (CSV) | **Held** | Test data only |
| WF-07: Calendar | **ACTIVE** | None |
| WF-08: Health Monitor | **Held** | Needs `#ops-alerts` Slack channel |
| WF-10: Notion | **Spec ready** | Not yet built; integration not created |

### What's Complete (34/103 tasks = 33%)
- All Week 1 infrastructure decisions
- GHL ingestion active in production
- Query Interface built with security hardening
- All Week 3 workflow *builds* done (Fathom, Drive, Slack, Calendar, HUB)
- Health Monitor built
- 4 config files created (agent clearance, chunking, env vars, sensitivity levels)
- 23 security findings identified and tracked

### What's Broken / Blocked
1. **Slack (WF-04)**: Active but missing scopes — needs new Slack app with 6 scopes
2. **Google Drive (WF-05)**: Token expired — needs `doc@chiefaiofficer.com` reconnect
3. **Fathom (WF-02)**: DNS failure on `api.fathom.video` — webhook can't register
4. **`#ops-alerts` channel**: Does not exist yet — blocks Health Monitor activation
5. **Notion (WF-10)**: Spec ready, not built — integration not created yet

### Key Architectural Pivots (from Session B)
- **ClickUp DEFERRED** → Notion is primary PM platform (WF-10 pulled forward to Week 2)
- **n8n Cloud blocks `$env`** → All URLs hardcoded in workflow nodes (not env vars)
- **GHL API v2** quirks discovered: mandatory `Version` header, limited query params
- **23 security findings** merged into PRD (SEC-01 through SEC-23)
- **5 CLI infrastructure security findings** (S2-S4, S7, S9) added

## Drift Analysis: Our Docs vs. Ground Truth

| Document | Our Version | Ground Truth | Drift |
|----------|------------|-------------|-------|
| **PRD** | Has Chatroom consensus, dual-plane deferral, Gmail WF-09 | Session B added 23 security findings, Notion source, ClickUp deferral, n8n constraints, design invariants | **Synced** — Session B updated the PRD directly |
| **Implementation Plan** | Our original Week 1-5 sequence | Session B annotated with ✅ BUILT markers, n8n IDs, learned constraints, credential details | **Synced** — Session B updated inline |
| **Task Board** | Our original checkbox structure | Session B updated with 34 completions, 5 skips, credential tasks, security tasks, Notion tasks | **Synced** — Session B updated inline |
| **Ingestion Deep Dive** | Created in our session | Not referenced by Session B | **Uncommitted** — needs commit |
| **Walkthrough** | Created in our session | Not referenced by Session B | **Uncommitted** — needs commit |
| **Chatroom Report** | Created in our session | Not referenced by Session B | **Uncommitted** — needs commit |

## Best Next Course of Action

### Priority 1: Unblock Broken Credentials (Blocking for Data Backfill)

These 3 credential issues block 3 of the 7 data sources from actually flowing data:

1. **Slack: ~~Create new app~~** ✅ DONE — Credential `Slack — Single Brain Bot` updated with 6 scopes. WF-04 execution 10822 confirmed `ok: true`, 32 channels returned, 2 monitored channels matched.

2. **Google Drive: Reconnect + Fix Shared Drive Params** — Client documents live on a **Google Shared Drive**.
   - **Step A (human)**: Reconnect `Google Drive account 6` (ID: `DbtUZ12Rtg7mM1jJ`) in n8n UI. Sign in as `doc@chiefaiofficer.com` (must have Shared Drive access to `/Clients/` folders). If `doc@` doesn't have access, use any account that does.
   - **Step B (Claude via MCP)**: Fix 2 nodes missing `supportsAllDrives=true`:
     - "Resolve Parent Folder Name" — append `&supportsAllDrives=true` to URL
     - "Export File Content" — append `&supportsAllDrives=true` to URL
     - "Fetch File Metadata" already has the param ✅
   - **Step C (Claude via MCP)**: Register `changes.watch` on the Shared Drive with `supportsAllDrives=true` + `includeItemsFromAllDrives=true` to activate the webhook trigger

3. **Fathom: Domain rebranded** — `fathom.video` → `fathom.ai`. Developer docs now at `developers.fathom.ai`. API base URL needs confirmation from the developer portal. WF-02 hardcoded URLs must be updated.

Items 2 and 3 require human action (OAuth flows, URL verification). Claude Code can update n8n workflows via MCP once credentials are refreshed.

### Priority 2: Create `#ops-alerts` Channel + Activate Health Monitor

The Health Monitor (WF-08) is built but held because `#ops-alerts` doesn't exist. Creating the channel and activating the workflow enables monitoring for all sources.

### Priority 3: Build WF-10 (Notion Ingestion)

Spec is ready in the Implementation Plan. Notion is the replacement for ClickUp. Requires:
- Create Notion internal integration at `notion.so/my-integrations`
- Share target databases with the integration
- Build the n8n workflow using n8n MCP

This is the one remaining workflow that needs to be *built* (not just fixed).

### Priority 4: 48-Hour Backfill Run

Once credentials are fixed and all sources are flowing:
- Widen time filters on all scheduled workflows (e.g., `updatedAt >= 30 days ago` instead of 15 min)
- Manual execute each workflow once
- Revert filters to normal 15-min windows
- This populates the Single Brain with historical data for validation

### Priority 5: Query Interface E2E Test + Week 5 Validation Gate

With data flowing from all sources:
- Run 5+ queries through the Query Interface
- Test permission isolation (all 5 sensitivity levels)
- Run the 4 validation queries from the PRD
- Score results for relevance (18/20 threshold)

### Priority 6: Commit Uncommitted Work from This Session

Our session created 3 files that aren't committed:
- `docs/SingleBrain_Ingestion_Deep_Dive.md`
- `docs/SingleBrain_Walkthrough.md`
- `active/chatroom/` (chat.json + chatroom_report.md)

Plus 10 skill directories in `.claude/skills/` that the user added.

## Critical Files

| File | Purpose |
|------|---------|
| `docs/SingleBrain_Session_Handoff.md` | Ground truth for system state |
| `docs/SingleBrain_Implementation_Plan.md` | Annotated build guide (updated by Session B) |
| `docs/SingleBrain_Task_Board.md` | Checkbox-level tracking (updated by Session B) |
| `reports/cosmic-questing-sedgewick.md` | Week 1-2 detailed build plan + lessons learned |
| `config/agent_clearance_lookup.json` | Security-critical agent permissions |
| `config/chunking_config.json` | Per-source text splitting rules |

## Verification

After executing priorities 1-5:
- All 7 active data sources have records in Pinecone (`caio-engagements` namespace)
- Health Monitor reports "ok" for all sources
- Query Interface returns relevant, permission-isolated results
- 4 validation queries pass per PRD Section 5
- Task Board shows Week 5 complete
