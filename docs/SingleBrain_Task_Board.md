# Single Brain Task Board

**Project**: ChiefAIOfficer.com -- Single Brain Intelligence Layer
**Source**: Implementation Plan (`docs/SingleBrain_Implementation_Plan.md`)
**PRD**: `docs/superpowers/specs/2026-04-06-single-brain-prd.md`
**Tracking**: Transfer to Notion when platform is configured
**Date**: April 2026

---

## Status Key

- `[ ]` — Not started
- `[~]` — In progress
- `[x]` — Complete
- `[!]` — Blocked
- `[S]` — Skipped (documented reason)

---

## Pre-Build: Day 0

### Resolved Decisions

- [x] **D-01**: Embedding model — OpenAI text-embedding-3-small (1536 dim)
- [x] **D-02**: CEO review and approval of PRD

---

## Week 1: Decisions + Infrastructure

### Pre-Build: Security Baseline

| ID | Task | Owner | Status |
|----|------|-------|--------|
| W1-00 | **n8n instance security baseline**: (1) Admin authentication enabled and enforced. (2) Webhook endpoints are the only publicly reachable paths — admin UI behind VPN/IP allowlist. (3) Automated backups configured. (4) n8n version current with security patches. Must complete before storing any credentials. | Dev | [ ] |

### Days 1-2: Hard Gates

| ID | Task | Owner | Status |
|----|------|-------|--------|
| W1-01 | Create Pinecone index (`single-brain`, 1536, cosine) + primary namespace `caio-engagements` + quarantine namespace `caio-unmatched` | Dev | [x] |
| W1-02 | Store Pinecone credential in n8n + test connection. **Security**: create separate read-only key for query interface and read-write key for ingestion workflows if Pinecone plan supports it. | Dev | [x] |
| W1-03 | Store OpenAI embedding credential in n8n + set `EMBEDDING_ENDPOINT` env var | Dev | [x] |
| W1-04 | Store Claude API credential in n8n + set `INFERENCE_ENDPOINT` env var | Dev | [ ] |
| W1-05 | Configure GHL API credential in n8n + test | Dev | [x] |
| W1-06 | Configure Slack Bot Token credential in n8n + test | Dev | [ ] |
| W1-07 | ~~Configure ClickUp API credential in n8n + test~~ **DEFERRED** — ClickUp has no historical data. Notion is primary PM platform. | Dev | [S] |
| W1-08 | Register Fathom webhook → n8n URL + test | Dev | [ ] |
| W1-09 | ~~Register ClickUp webhook → n8n URL + test~~ **DEFERRED** — ClickUp deferred | Dev | [S] |
| W1-08a | **Webhook authentication**: Implement HMAC signature validation for ClickUp (`X-Signature` header). Verify Fathom webhook signature support — if unavailable, implement callback verification. Add random path component to all webhook URLs. Test: forged payload MUST be rejected with 401. | Dev | [ ] |
| W1-10 | Configure Google OAuth (Drive + Calendar) + test | Dev | [ ] |
| W1-10a | **OAuth scope minimization review**: Document minimum required scopes per credential (Google: `drive.readonly` scoped to `/Clients/`, `calendar.events.readonly`; Slack: minimum channel read scopes; GHL/ClickUp: read-only where workflow only reads). Record scope audit in W5-08 config doc. | Dev | [ ] |
| W1-11 | Apply Drive folder convention for 3 test clients | Team | [ ] |
| W1-12 | ~~Add `client_id` custom field to ClickUp templates + backfill~~ **DEFERRED** — replaced by Notion `client_id` property | Team | [S] |
| W1-12N | Add `client_id` property to Notion databases + share databases with Single Brain integration | Team | [ ] |
| W1-13 | Create Slack `#client-[id]` channels for 3 test clients | Team | [ ] |
| W1-14 | Create Slack agent channels (#ops-alerts, #new-client-handover, #caio-updates, #escalations, #portfolio-digest) + store in env vars | Dev | [ ] |
| W1-15 | Define and document all 5 sensitivity levels + inform team | Dev + Team | [x] |
| W1-16 | Identify and document 3 test clients (GHL IDs) | Team | [ ] |

### Days 1-2: Time-Boxed Decisions (15 min each)

> **PRD cross-reference**: Task Board W1-17 through W1-25 map to PRD §6 time-boxed items #16 through #24 respectively (PRD numbering continues from the hard gate list at #16).

| ID | Decision | Default | Status |
|----|----------|---------|--------|
| W1-17 | Finalize pattern taxonomy (15 categories) | Use PRD list | [x] |
| W1-18 | ClickUp list → domain mapping | Delivery→delivery, Escalation→signal, Strategy→scope | [x] |
| W1-19 | HUB API availability | Assume unavailable | [ ] |
| W1-20 | engagement_config_id field design | Add to schema, defer config to Week 13 | [ ] |
| W1-21 | CALL_TYPE tagging convention | Add incrementally per workflow | [ ] |
| W1-22 | Create `/System/Prompts/` in Drive | Create folder | [ ] |
| W1-23 | Create Agent Validation ClickUp template | 5-point checklist | [ ] |
| W1-24 | Document Learning Agent output tagging | author=learning_agent, domain=signal, record_type=pattern | [ ] |
| W1-25 | Document chunking boundary rules | Fathom: speaker turns, Drive: headings | [x] |

### Days 1-3: Data Quality Audit

| ID | Check | Threshold | Status |
|----|-------|-----------|--------|
| W1-26 | GHL field completeness (3 test clients) | Flag fields < 80% | [ ] |
| W1-27 | Fathom transcript coverage | List all gaps | [ ] |
| W1-28 | ClickUp client_id field population | Must be 100% for test clients | [ ] |
| W1-29 | Drive folder structure verification | All 3 clients match convention | [ ] |
| W1-30 | CAIO session notes location audit | Document where notes actually live | [ ] |
| W1-31 | Fix all data quality gaps found | All gaps resolved before Week 2 | [ ] |
| W1-31a | **Data security classification audit**: Spot-check 5 documents per test client — verify document type is correctly identifiable for sensitivity mapping. Confirm FORM-004 and SOW map to `restricted`, not `internal`. Identify any documents in client folders that should be excluded from ingestion. | [ ] |

### Days 3-5: Infrastructure Setup

| ID | Task | Status |
|----|------|--------|
| ~~W1-32~~ | ~~Create Pinecone index (if not done in W1-01)~~ — *Duplicate of W1-01, removed* | — |
| W1-33 | Test all n8n credentials (round-trip verification) | [ ] |
| W1-34 | Set all n8n environment variables (channels, endpoints, taxonomy) | [x] |
| W1-33a | **Credential security**: Document credential rotation procedure for all 8 credential sets. Verify n8n workflow exports (JSON) do not include credential values. Set 90-day key rotation reminders. Configure n8n execution log retention to 7 days max. | [ ] |
| W1-34a | **Config files created**: `config/agent_clearance_lookup.json`, `config/n8n_env_vars.json`, `config/sensitivity_levels.md`, `config/chunking_config.json` | [x] |
| W1-34b | **Credential verification gate**: Verify all credentials connect to correct production accounts (not test/sandbox). GHL location ✅, Slack workspace ✅, OpenAI ✅, Pinecone ✅, Fathom ❌ (DNS failure), Drive ❌ (token expired), Calendar ⚠️ (needs delegation) | [~] |
| W1-34c | **Slack: Create Single Brain Bot app** with scopes: `channels:read`, `groups:read`, `channels:history`, `groups:history`, `chat:write`, `users:read`. Replace `Slack account 11` (podcast bot) | [ ] |
| W1-34d | **Google Drive: Reconnect** with `doc@chiefaiofficer.com` OAuth2. Verify access to `/Clients/` folders. | [ ] |
| W1-34e | **Google Calendar: Enable domain-wide delegation** for `teams@chiefaiofficer.com` service account. Scopes: `calendar.events.readonly`, `calendar.readonly`. | [ ] |
| W1-34f | **Notion: Create internal integration** at notion.so/my-integrations. Name: `Single Brain Ingestion`. Read content only. Share target databases with integration. Create n8n Header Auth credential. | [ ] |
| W1-35 | Create Agent Validation ClickUp template | [ ] |

---

## Week 2: Core Ingestion + Query Interface

| ID | Task | Day | Verification | Status |
|----|------|-----|-------------|--------|
| W2-01 | **WF-01: GHL Ingestion** — build workflow | Day 1 | Records in Pinecone for 3 test clients | [x] |
| W2-02 | GHL: verify metadata (source, domain, sensitivity, match_confidence=high) | Day 1 | Spot-check 5 records | [x] |
| W2-03 | GHL: set n8n concurrency to 1 | Day 1 | Verified in workflow settings | [x] |
| W2-04 | **Query Interface Subworkflow** — build. **Security (SEC-01, SEC-02)**: Implement agent clearance lookup table (n8n env var mapping `agent_name` → `clearance_level`). Caller supplies `agent_name` only; subworkflow resolves clearance. Implement workflow-ID allowlist — reject calls from unregistered workflows. `client_id` MUST be required on all queries unless resolved clearance is `executive` or `world_agent`. Quarantine namespace (`caio-unmatched`) MUST NOT be queryable via this subworkflow. When `sensitivity` exceeds caller clearance, exclude record entirely (no metadata returned). Wrap returned content with `[BEGIN RETRIEVED CONTEXT]...[END]` delimiters. | Day 2 | 5+ test queries return relevant results + permission isolation verified | [x] |
| W2-05 | Query Interface: verify permission isolation — public cannot see restricted, executive cannot see world_agent | Day 2 | All 5 levels tested | [ ] |
| W2-06 | Query Interface: verify world_agent exclusion from executive | Day 2 | executive query excludes world_agent records | [ ] |
| W2-07 | **WF-02: Fathom Ingestion** — build workflow | Day 3 | Transcript chunks in Pinecone | [x] |
| W2-08 | Fathom: implement speaker-turn chunking | Day 3 | Chunks respect speaker boundaries | [x] |
| W2-09 | Fathom: implement email-based client matching (match_confidence=medium) | Day 3 | Matched records have correct client_id | [x] |
| W2-10 | Fathom: unmatched records → quarantine namespace | Day 3 | Unmatched records in caio-unmatched | [x] |
| W2-11 | Fathom: validate via query interface | Day 3 | "What fears did [client] express?" returns content | [ ] |
| W2-12 | ~~**WF-03: ClickUp Ingestion** — build workflow~~ **DEFERRED** (built but inactive, n8n ID: `XfpI2hOXouZVqvsp`) | Days 4-5 | — | [S] |
| W2-13 | ~~ClickUp: verify client_id custom field match~~ **DEFERRED** | Days 4-5 | — | [S] |
| W2-14 | ~~ClickUp: verify domain mapping by task list~~ **DEFERRED** | Days 4-5 | — | [S] |
| W2-15 | ~~ClickUp: validate via query interface~~ **DEFERRED** | Days 4-5 | — | [S] |
| W2-16 | **WF-10: Notion Ingestion** — build workflow | Days 4-5 | Notion project/page records in Pinecone | [ ] |
| W2-17 | Notion: verify `client_id` property match (match_confidence=high) | Days 4-5 | All records with client_id matched | [ ] |
| W2-18 | Notion: verify wiki pages ingested without client_id (domain=build) | Days 4-5 | Wiki records have null client_id, domain=build | [ ] |
| W2-19 | Notion: validate via query interface | Days 4-5 | "What is the project status for [client]?" returns Notion data | [ ] |

---

## Week 3: Remaining Ingestion Streams

| ID | Task | Day | Verification | Status |
|----|------|-----|-------------|--------|
| W3-01 | **WF-05: Google Drive Ingestion** — build workflow | Day 1 | Document chunks in Pinecone | [x] |
| W3-02 | Drive: implement heading-based chunking | Day 1 | Chunks respect section boundaries | [x] |
| W3-03 | Drive: verify client_id from folder path (match_confidence=high) | Day 1 | Correct client matching | [x] |
| W3-04 | Drive: verify document type → record_type/sensitivity mapping | Day 1 | SOW/FORM-004 → restricted | [x] |
| W3-05 | Drive: validate via query interface | Day 1 | Document queries return relevant results | [ ] |
| W3-06 | **WF-04: Slack Ingestion** — build workflow | Day 2 | Message records in Pinecone | [x] |
| W3-07 | Slack: implement thread grouping | Day 2 | Threads combined into single records | [x] |
| W3-08 | Slack: client channel match (high) vs shared channel (low → quarantine) | Day 2 | Low-confidence records quarantined | [x] |
| W3-09 | Slack: all channel refs via env vars (no hardcoded names) | Day 2 | Verified in workflow | [x] |
| W3-10 | Slack: validate via query interface | Day 2 | Message queries return relevant results | [ ] |
| W3-11 | **WF-07: Google Calendar Ingestion** — build workflow | Day 3 | Event records in Pinecone | [x] |
| W3-12 | Calendar: OAuth/service account setup | Day 3 | Can pull events from CAIO calendars | [x] |
| W3-13 | Calendar: attendance tracking for past events | Day 3 | responseStatus captured | [x] |
| W3-14 | Calendar: validate via query interface | Day 3 | Attendance queries return results | [ ] |
| W3-15 | **WF-06: HUB Ingestion** — investigate API (4h max) | Day 4 AM | API status documented | [x] |
| W3-16 | HUB: build ingestion OR CSV fallback (4h max) | Day 4 PM | Records in Pinecone or fallback documented | [x] |
| W3-17 | Day 5: buffer / catch-up on slipped workflows | Day 5 | All 7 workflows operational | [ ] |

---

## Week 4: Health Monitor + End-to-End Validation

| ID | Task | Day | Verification | Status |
|----|------|-----|-------------|--------|
| W4-01 | **WF-08: Health Monitor** — build workflow | Day 1 | Posts to #ops-alerts | [x] |
| W4-02 | Health Monitor: check all 7 sources (last_run, record count, errors) | Day 1 | All sources reporting | [x] |
| W4-03 | Health Monitor: match failure rate tracking (warn > 5%) | Day 2 | Failure rates calculated per source | [ ] |
| W4-04 | Health Monitor: DM Chris on critical failures | Day 2 | DM sent on test critical | [ ] |
| W4-05 | Verify all 7 sources populating Pinecone | Day 3 | Records from each source visible | [ ] |
| W4-06 | Run 20 test queries across 3 client IDs | Day 3 | 18/20 return relevant results | [ ] |
| W4-07 | **Adversarial permission isolation test**: (1) Query with null/empty `agent_name` — verify rejection or safe default (public only). (2) Query with invalid/unknown `agent_name` — verify rejection. (3) Query with `internal` clearance — manually verify NO restricted/executive/world_agent records or metadata in results. (4) Query with `executive` clearance — verify world_agent records excluded. (5) Attempt raw Pinecone filter override via query_text. | Day 4 | All 5 adversarial tests pass | [ ] |
| W4-08 | Review quarantine namespace — resolve unmatched records | Day 4 | All quarantine records reviewed | [ ] |
| W4-08a | **Quarantine promotion controls**: Verify quarantine-to-production promotion requires explicit human action (not automated). Each record requires individual review. Promoted records get `match_method=manual` + `match_confidence=high` + reviewer identity in metadata. Test: verify a quarantine record cannot be moved to `caio-engagements` without manual review step. | Day 4 | Promotion requires manual action | [ ] |
| W4-09 | Buffer day — rework any issues found | Day 5 | All issues resolved | [ ] |

---

## Week 5: Validation Gate

| ID | Task | Pass Criteria | Status |
|----|------|--------------|--------|
| W5-01 | Validation Query 1: "Expressed fears and anxieties for [client]" | Specific Fathom + FORM-003 content, not generic | [ ] |
| W5-02 | Validation Query 2: "Current engagement health for [client]" | ClickUp + HUB + Calendar data, current state | [ ] |
| W5-03 | Validation Query 3: "Stakeholder dynamics flagged for [client]" | Fathom + Slack + CAIO notes, named individuals | [ ] |
| W5-04 | Validation Query 4: "Patterns across clients with first-30-day friction" | Cross-client signal records (defer to Week 6-7 if < 2 clients with 30+ days) | [ ] |
| W5-05 | All 4 validation queries passing; engagement legibility score computed per client (>70% gate); email gap documented in W5-08 config document | No noise, coherent results; legibility score ≥70% for all test clients; email gap estimate recorded | [ ] |
| W5-06 | Operational metrics green | (1) All ingestion sources updated within 2× trigger interval; (2) 18/20 spot-check queries return relevant results; (3) Permission isolation confirmed — public cannot see restricted/executive/world_agent; (4) All 7 sources reporting status daily in health monitor | [ ] |
| W5-07 | Query interface documented for agent team | Documentation complete | [ ] |
| W5-08 | Final configuration documented | Chunking strategy, metadata mappings, embedding model confirmed | [ ] |
| W5-09 | **Pre-Phase 2 security gate**: (1) Query audit logging implemented and tested — every query logs agent_name, clearance, client_id, timestamp. (2) Action logging infrastructure built — log-first-act-second pattern as reusable subworkflow. (3) All credential scopes reviewed and documented. (4) Webhook authentication confirmed on all endpoints. (5) Adversarial permission test passed (W4-07). (6) Quarantine promotion controls verified (W4-08a). (7) Fail-secure defaults documented. | All 7 security checks pass | [ ] |

---

## Phase 2: Agent Ecosystem (Weeks 6+)

*Each agent must pass the 5-point validation checklist before next build begins.*

### Agent Validation Checklist (per agent)

- [ ] Processed 10+ real records without errors
- [ ] Output quality reviewed by AIS Director or CS Director
- [ ] Records return correct results in query interface
- [ ] No records accessed above clearance level
- [ ] Conflict test passed (concurrent write scenario)
- [ ] **Output content reviewed for sensitive data leakage** — no restricted/executive content appears in Slack posts or ClickUp tasks created by the agent
- [ ] **Action log verified** — every external output (Slack message, ClickUp task, email) has a corresponding audit log entry created BEFORE the action
- [ ] **Agent workflow uses minimum-required credential scopes** — not master API keys

### Agent Build Sequence

| ID | Agent / Task | Weeks | Key Deliverables | Status |
|----|-------------|-------|-----------------|--------|
| W6-00 | **WF-09: Gmail Ingestion** *(2-day time-box, prerequisite to Intake Agent)* | Week 6 Days 1-2 | Gmail OAuth, thread grouping, `source=gmail`, `record_type=email_message`, `domain=relationship`, `sensitivity=internal`, `match_confidence=medium`. Verify via query interface. Hard slip rule: Intake Agent starts Day 3 regardless of WF-09 status. | [ ] |

> **WF-09 Atomic Update Checklist** — when W6-00 is marked complete, update ALL of the following from "7" to "8" in a single pass:
> 1. PRD §1 framework table: "7 operational sources" → "8 operational sources"
> 2. PRD §4 system diagram: `[7 Data Sources]` → `[8 Data Sources]`
> 3. PRD §4 Health Monitor section: "checks all 7 sources" → "checks all 8 sources"
> 4. PRD §5 Definition of Done: "all 7 sources reporting" → "all 8 sources reporting"
> 5. Implementation Plan Week 4 section: "all 7 sources" → "all 8 sources"
> 6. Implementation Plan Week 5 additional checks: "All 7 sources report 'ok'" → "All 8 sources report 'ok'"
> 7. Task Board W4-02: "all 7 sources" → "all 8 sources"

| P2-01 | Intake Agent | 6-8 | Security protocol, prompt versioning, prediction logging, query audit logging | [ ] |
| P2-02 | Handoff Agent | 9-10 | Conflict testing (two agents writing) | [ ] |
| P2-03 | Assignment Agent | 11-12 | Capacity-based CAIO matching (internal only) | [ ] |
| P2-04 | Preparation Agent | 13-15 | DRI engagement config, engagement_config_id, ClickUp Active/Closed | [ ] |
| P2-05 | Monitor Agent Phase A | 16-18 | Health scoring, Monday digest, data quality scores | [ ] |
| P2-06 | Learning Agent | 18-20 | Delta scoring, prompt improvement signal | [ ] |
| P2-07 | Local Inference Evaluation | Month 4-5 | Migrate high_volume_routine if 15+ engagements | [ ] |
| P2-08 | Monitor Agent Phase B | Month 6+ | Enhanced with Learning Agent patterns, integration test suite | [ ] |
| P2-09 | World Agent | Month 6+ | Conflict arbitration, portfolio synthesis, predictive matching | [ ] |
| P2-10 | Portfolio Dashboard Phase A | Month 7+ | Slack-native digest → visual dashboard after 6 weeks | [ ] |
| P2-11 | **Dual-Plane Architecture Evaluation** | Month 4+ | Evaluate semantic + structured plane (Supabase). Gate: v1 validated, workarounds caused friction, Qdrant migration window. PRD Section 9. | [ ] |
| P2-12 | ~~Notion Integration~~ **PULLED FORWARD to Week 2** as WF-10 (see W2-16 through W2-19) | ~~Future~~ Week 2 | ✅ Moved to Phase 1 | [~] |

---

## Summary Metrics

| Metric | Target |
|--------|--------|
| Total hard gate tasks | 16 |
| Total time-boxed decisions | 9 |
| Total data quality checks | 6 |
| Total ingestion workflows | 9 + 1 health monitor + 1 event watcher (ClickUp deferred, Notion added, Meet Recording Sync added, Calendar Event Watcher added) |
| Total validation queries | 4 |
| Operational metric checks | 4 |
| Phase 2 agent builds | 12 milestones |
| Monthly infrastructure cost | ~$75-125 |
| Build timeline (Phase 1) | 5 weeks |

---

## WF-11: Google Meet Recording Sync (Added 2026-04-10)

**Design doc**: `reports/precious-tickling-thimble.md`
**Architecture**: Calendar-first → Meet REST API → Drive routing via DWD

### Phase 1: DWD Authorization (Day 1)

- [ ] W11-01: joshdelos@ gets service account Client ID from GCP Console (`high-bee-492616-f4`)
- [ ] W11-02: joshdelos@ enables DWD checkbox on service account in GCP
- [ ] W11-03: joshdelos@ authorizes DWD in Admin Console with 6 scopes (drive, meetings.space.readonly, calendar.events.readonly, calendar.readonly, admin.directory.user.readonly, calendar.events — 6th scope added for WF-12)
- [ ] W11-04: Update n8n credential impersonation from `teams@` to `joshdelos@chiefaiofficer.com`
- [ ] W11-05: Test connection in n8n — verify 401 error resolved
- [ ] W11-06: Share `teams@` Drive folders with service account as Editor
- [ ] W11-07: Create `/Meet Recordings/` and `/Meet Recordings/Unmatched/` folders in `teams@` Drive

### Phase 2: Build WF-11 Core (Day 1-2)

- [ ] W11-08: Create WF-11 workflow in n8n with Schedule Trigger (30 min)
- [ ] W11-09: Build Node 2 — JWT generation + timestamp management
- [ ] W11-10: Build Node 3 — Calendar API event listing (joshdelos@ DWD)
- [ ] W11-11: Build Node 4 — Pagination + Meet event filtering + deduplication
- [ ] W11-12: Build Nodes 5-7 — Conference loop → Meet recordings → FILE_GENERATED filter
- [ ] W11-13: Build Node 8 — Per-recording items + DWD Drive token (organizer impersonation)
- [ ] W11-14: Test: verify real attendee emails extracted, recordings found

### Phase 3: File Routing + Client Matching (Day 2-3)

- [ ] W11-15: Build Nodes 9-10 — Recording loop → route to teams@ Drive (addParents or download+upload fallback)
- [ ] W11-16: Build Node 11 — GHL contact lookup (all external attendee emails)
- [ ] W11-17: Build Nodes 12-14 — Matched/unmatched branching → folder routing
- [ ] W11-18: Build Node 15 — Slack `#ops-alerts` for unmatched recordings
- [ ] W11-19: Test: verify files appear in teams@ Drive, client folders populated

### Phase 4: Pinecone Integration + Finalization (Day 3-4)

- [ ] W11-20: Build Node 16 — OpenAI embedding (text-embedding-3-small, 1536-dim)
- [ ] W11-21: Build Node 17 — Pinecone record build (caio-engagements / caio-unmatched)
- [ ] W11-22: Build Nodes 18-19 — Pinecone upsert + final lastRun persistence
- [ ] W11-23: Add `google_meet` entry to `config/chunking_config.json`
- [ ] W11-24: End-to-end test: GHL booking → meeting → recording → WF-11 → Pinecone

### Phase 5: Slack Reminders (Day 4, optional)

- [ ] W11-25: Build pre-meeting Slack reminder (extend WF-07 or new WF-11a)

---

## WF-12: Google Calendar Event Watcher (Added 2026-04-10, Approved 2026-04-11)

**Design doc**: `reports/prancy-moseying-summit.md`
**Architecture**: V0 (8 nodes) — syncToken → PATCH attendees. V1 adds SOP tagging + alerts.
**Tier**: Upgrading to Business Plus — auto-recording via Admin Console. WF-12 is SOP compliance only.
**Dependency**: DWD runtime token fix (PEM key valid but JWT signing fails in n8n Code node)
**Status**: PAUSED — all 8 nodes built, real key injected, blocked by DWD runtime failure

### Phase 0: Business Plus Upgrade + DWD Debug — BLOCKING

- [ ] W12-00a: joshdelos@ upgrades to Google Workspace Business Plus (Admin Console → Billing)
- [ ] W12-00b: joshdelos@ enables auto-recording + auto-transcription (Admin Console → Meet Settings)
- [ ] W12-00c: Test: create meeting → verify auto-recording starts
- [x] W12-01: ~~Fix DWD private key~~ — PEM key is valid, injected into Code nodes via MCP API. Runtime JWT signing still fails.
- [x] W12-02: ~~Add calendar.events scope~~ — Already authorized (9 scopes in n8n credential)
- [ ] W12-03: Debug DWD runtime token failure — inspect n8n execution error logs for Node 2

### Phase 1: Build V0 Core Sync (45 min)

- [x] W12-04: Create WF-12 workflow in n8n with Schedule Trigger (3 min) — ID: `DSp9WdWAKhxAL3gM`
- [x] W12-05: Build Node 2 — Admin DWD token (joshdelos@ impersonation) + read staticData.syncTokens
- [x] W12-06: Build Node 3 — HTTP Request: list domain users (maxResults=500)
- [x] W12-07: Build Node 4 — Code: pair users with syncTokens
- [x] W12-08: Build Nodes 5-6 — Split In Batches + per-user DWD sync (syncToken, timeMin guard, organizer JWT generation)
- [ ] W12-09: Test: verify incremental sync returns recently created Meet events (blocked: DWD key)

### Phase 2: PATCH + Activate (30-45 min)

- [x] W12-10: Build Nodes 7-8 — Split events + idempotency check + PATCH as organizer
- [ ] W12-11: Test: create Meet event → verify teams@ added, sendUpdates=none (blocked: DWD key)
- [ ] W12-12: Test: WF-12 twice on same event → no re-PATCH (idempotency) (blocked: DWD key)
- [ ] W12-13: Test: external organizer → PATCH skipped (blocked: DWD key)
- [ ] W12-14: Test: event with no attendees → no crash (blocked: DWD key)
- [ ] W12-15: Verify WF-07 upsert idempotency before activating
- [ ] W12-16: **Activate workflow** (blocked: DWD key + 6th scope)

### Phase 3: V0 Monitoring (30 min after activation)

- [ ] W12-17: Watch execution logs for errors, verify runtime ~25s
- [ ] W12-18: Create live Meet event → confirm teams@ appears within 3 min

### V1 Upgrade (Deferred)

- [ ] W12-V1-01: Add SOP categorization node (client_fulfillment / sales_call / internal / exception)
- [ ] W12-V1-02: Add extendedProperties.shared tagging
- [ ] W12-V1-03: Add Slack #ops-alerts (deduplicated per eventId per 24h)
- [ ] W12-V1-04: Add metrics logging node
- [ ] W12-V1-05: Move user listing to Code node for nextPageToken pagination

---

## Phase 2 Atomic Change Readiness (Added 2026-04-18)

**Phase 2 ships as ONE atomic change or not at all — no 2a/2b split.** The previously-considered partial implementation (pending_classification writes without calendarEventId propagation) was ruled out during co-validate review: (1) NOT NULL constraint on `pending_classification.calendar_event_id` blocks partial writes, (2) the design requires the `Has sb_category?` IF to branch PRE-embedding (not at the Node 17 → Node 18 edge originally proposed). See `reports/indexed-spinning-steele.md` v1.5.3 appendix + 2026-04-18 co-validate revision for full reasoning.

### Gate before Phase 2 begins

- [ ] P2-GATE-01: Post-Monitoring Sign-Off completed per `docs/SingleBrain_FirstData_Validation_Runbook.md` — all 8 explicit questions answered, Q1-Q4 all YES
- [ ] P2-GATE-02: Phase C decision criterion applied — outcome is "Full Phase 2" (not "P6 WF-Error-Handler")
- [ ] P2-GATE-03: At least 1 real meeting observed where `sb_category` was null post-WF-12-run (proves the retry queue has actual use)

### calendarEventId propagation (4 existing-node edits)

Each edit must preserve the node's current behavior and add eventId carry-through. All 4 edits ship in one atomic `n8n_update_partial_workflow` call.

- [ ] P2-PROP-01: WF-11 Node 4 (Filter Meet Events) — emit `calendarEventId` in each output item (currently dropped)
- [ ] P2-PROP-02: WF-11 Node 6 (Get Recordings) — preserve `calendarEventId` through the Code transformation
- [ ] P2-PROP-03: WF-11 Node 8 (Build Items + Drive Token) — pass `calendarEventId` into each per-recording item
- [ ] P2-PROP-04: WF-11 Node 12 (Aggregate GHL Match) — preserve `calendarEventId` through aggregation

### pending_classification branch (3 new nodes + 1 IF + rewire)

Pre-embedding branch point per the original design (NOT post-embedding). Inserted between (Node 13a matched + Node 15 unmatched) and Node 16 (OpenAI Embedding).

- [ ] P2-PEND-01: Add `BQ: Has sb_category?` IF node — expression `$('Node 12b - Matched?').item.json.sbCategory` truthy?
- [ ] P2-PEND-02: Rewire: Node 13a → IF (currently goes to Node 16 directly); Node 15 → IF (currently goes to Node 16 directly)
- [ ] P2-PEND-03: IF TRUE branch → Node 16 (unchanged embedding path)
- [ ] P2-PEND-04: IF FALSE branch → add `BQ: Build Pending Row` Code node (row per `pending_classification` schema; includes calendarEventId from P2-PROP edits)
- [ ] P2-PEND-05: Add `BQ: Insert Pending (EW)` Execute Workflow node → `WF-BQ-Audit-Insert` with `tableName: "pending_classification"`
- [ ] P2-PEND-06: Terminate FALSE branch after Insert EW (no Node 16 call for quarantined meetings)
- [ ] P2-PEND-07: Wire EW error output to shared `BQ: Audit Write Failure Alert` node (existing)

### Also required in the same atomic change

- [ ] P2-LEDGER-01: Update `BQ: Build discovered Row` to set `sb_category: null` explicitly for quarantined meetings (instead of undefined)
- [ ] P2-LEDGER-02: No change to the other 5 ledger builders — they all fire post-classification so `sb_category` is available

### Verification (R1/R2/R3 gauntlet)

- [ ] P2-VER-R1: Subagent verification on the 4 existing-node edits (pre-apply) — catches expression corruption from partial refactoring
- [ ] P2-VER-R2: Codex co-validate on the atomic plan — catches architectural conflicts with Phase 1's invariants
- [ ] P2-VER-R3: Subagent verification on the concrete MCP modification operations list (pre-apply) — catches per-operation details (fieldPath, patches, sourceIndex)
- [ ] P2-VER-SMOKE: Synthetic meeting with `sb_category: null` → expect 1 `pending_classification` row + 0 `embedded` row for that meeting
- [ ] P2-VER-GOLDEN: Existing happy-path meeting (with `sb_category`) still produces 5 rows (discovered → embedded) unchanged

### References

- Full spec: `reports/indexed-spinning-steele.md` § v1.5.3 Phase 2 appendix (payload shapes, insertId pattern, D8 cache behavior)
- Co-validate review: `reports/indexed-spinning-steele.md` § "Parallel Development Plan — Co-Validate Revision (2026-04-18)" (critical findings C1-C7)
- Schema: `docs/SingleBrain_BigQuery_Schema_Step17.md` § pending_classification table (line ~135)
- Node 17 sensitivity lookup (classification categories): WF-11 Node 17 code — 4 valid categories (client_fulfillment, sales_call, internal, exception)
- Monitoring gate: `docs/SingleBrain_FirstData_Validation_Runbook.md` § Post-Monitoring Sign-Off

---

## Post-Monitoring Decision Point (Added 2026-04-18)

After Phase B monitoring completes (April 20+ window), the PTO chooses ONE atomic change based on observed failure modes:

| If Phase B shows... | Ship as Phase C | Task Board section |
|---------------------|-----------------|-------------------|
| Zero failures, `pending_classification` retry is the visible gap | **Full Phase 2** | § Phase 2 Atomic Change Readiness above |
| Execution-level failures the ledger can't diagnose | **P6: WF-Error-Handler** | (separate plan, to be created when needed) |
| Both observed, tied for urgency | P6 first (smaller blast radius), then Phase 2 | sequential |

Do NOT ship both in parallel. Each is its own atomic change with its own R1/R2/R3 verification.

---

*ChiefAIOfficer.com -- Single Brain Task Board -- April 2026 -- Confidential*
*Transfer to Notion when platform is configured.*
