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
- [ ] **D-02**: CEO review and approval of PRD

---

## Week 1: Decisions + Infrastructure

### Days 1-2: Hard Gates

| ID | Task | Owner | Status |
|----|------|-------|--------|
| W1-01 | Create Pinecone index (`single-brain`, 1536, cosine) + primary namespace `caio-engagements` + quarantine namespace `caio-unmatched` | Dev | [ ] |
| W1-02 | Store Pinecone credential in n8n + test connection | Dev | [ ] |
| W1-03 | Store OpenAI embedding credential in n8n + set `EMBEDDING_ENDPOINT` env var | Dev | [ ] |
| W1-04 | Store Claude API credential in n8n + set `INFERENCE_ENDPOINT` env var | Dev | [ ] |
| W1-05 | Configure GHL API credential in n8n + test | Dev | [ ] |
| W1-06 | Configure Slack Bot Token credential in n8n + test | Dev | [ ] |
| W1-07 | Configure ClickUp API credential in n8n + test | Dev | [ ] |
| W1-08 | Register Fathom webhook → n8n URL + test | Dev | [ ] |
| W1-09 | Register ClickUp webhook → n8n URL + test | Dev | [ ] |
| W1-10 | Configure Google OAuth (Drive + Calendar) + test | Dev | [ ] |
| W1-11 | Apply Drive folder convention for 3 test clients | Team | [ ] |
| W1-12 | Add `client_id` custom field to ClickUp templates + backfill | Team | [ ] |
| W1-13 | Create Slack `#client-[id]` channels for 3 test clients | Team | [ ] |
| W1-14 | Create Slack agent channels (#ops-alerts, #new-client-handover, #caio-updates, #escalations, #portfolio-digest) + store in env vars | Dev | [ ] |
| W1-15 | Define and document all 5 sensitivity levels + inform team | Dev + Team | [ ] |
| W1-16 | Identify and document 3 test clients (GHL IDs) | Team | [ ] |

### Days 1-2: Time-Boxed Decisions (15 min each)

> **PRD cross-reference**: Task Board W1-17 through W1-25 map to PRD §6 time-boxed items #16 through #24 respectively (PRD numbering continues from the hard gate list at #16).

| ID | Decision | Default | Status |
|----|----------|---------|--------|
| W1-17 | Finalize pattern taxonomy (15 categories) | Use PRD list | [ ] |
| W1-18 | ClickUp list → domain mapping | Delivery→delivery, Escalation→signal, Strategy→scope | [ ] |
| W1-19 | HUB API availability | Assume unavailable | [ ] |
| W1-20 | engagement_config_id field design | Add to schema, defer config to Week 13 | [ ] |
| W1-21 | CALL_TYPE tagging convention | Add incrementally per workflow | [ ] |
| W1-22 | Create `/System/Prompts/` in Drive | Create folder | [ ] |
| W1-23 | Create Agent Validation ClickUp template | 5-point checklist | [ ] |
| W1-24 | Document Learning Agent output tagging | author=learning_agent, domain=signal, record_type=pattern | [ ] |
| W1-25 | Document chunking boundary rules | Fathom: speaker turns, Drive: headings | [ ] |

### Days 1-3: Data Quality Audit

| ID | Check | Threshold | Status |
|----|-------|-----------|--------|
| W1-26 | GHL field completeness (3 test clients) | Flag fields < 80% | [ ] |
| W1-27 | Fathom transcript coverage | List all gaps | [ ] |
| W1-28 | ClickUp client_id field population | Must be 100% for test clients | [ ] |
| W1-29 | Drive folder structure verification | All 3 clients match convention | [ ] |
| W1-30 | CAIO session notes location audit | Document where notes actually live | [ ] |
| W1-31 | Fix all data quality gaps found | All gaps resolved before Week 2 | [ ] |

### Days 3-5: Infrastructure Setup

| ID | Task | Status |
|----|------|--------|
| ~~W1-32~~ | ~~Create Pinecone index (if not done in W1-01)~~ — *Duplicate of W1-01, removed* | — |
| W1-33 | Test all n8n credentials (round-trip verification) | [ ] |
| W1-34 | Set all n8n environment variables (channels, endpoints, taxonomy) | [ ] |
| W1-35 | Create Agent Validation ClickUp template | [ ] |

---

## Week 2: Core Ingestion + Query Interface

| ID | Task | Day | Verification | Status |
|----|------|-----|-------------|--------|
| W2-01 | **WF-01: GHL Ingestion** — build workflow | Day 1 | Records in Pinecone for 3 test clients | [ ] |
| W2-02 | GHL: verify metadata (source, domain, sensitivity, match_confidence=high) | Day 1 | Spot-check 5 records | [ ] |
| W2-03 | GHL: set n8n concurrency to 1 | Day 1 | Verified in workflow settings | [ ] |
| W2-04 | **Query Interface Subworkflow** — build | Day 2 | 5+ test queries return relevant results | [ ] |
| W2-05 | Query Interface: verify permission isolation | Day 2 | public query cannot see restricted | [ ] |
| W2-06 | Query Interface: verify world_agent exclusion from executive | Day 2 | executive query excludes world_agent records | [ ] |
| W2-07 | **WF-02: Fathom Ingestion** — build workflow | Day 3 | Transcript chunks in Pinecone | [ ] |
| W2-08 | Fathom: implement speaker-turn chunking | Day 3 | Chunks respect speaker boundaries | [ ] |
| W2-09 | Fathom: implement email-based client matching (match_confidence=medium) | Day 3 | Matched records have correct client_id | [ ] |
| W2-10 | Fathom: unmatched records → quarantine namespace | Day 3 | Unmatched records in caio-unmatched | [ ] |
| W2-11 | Fathom: validate via query interface | Day 3 | "What fears did [client] express?" returns content | [ ] |
| W2-12 | **WF-03: ClickUp Ingestion** — build workflow | Days 4-5 | Task records in Pinecone | [ ] |
| W2-13 | ClickUp: verify client_id custom field match (match_confidence=high) | Days 4-5 | All records matched | [ ] |
| W2-14 | ClickUp: verify domain mapping by task list | Days 4-5 | Domains correctly assigned | [ ] |
| W2-15 | ClickUp: validate via query interface | Days 4-5 | Task queries return relevant results | [ ] |

---

## Week 3: Remaining Ingestion Streams

| ID | Task | Day | Verification | Status |
|----|------|-----|-------------|--------|
| W3-01 | **WF-05: Google Drive Ingestion** — build workflow | Day 1 | Document chunks in Pinecone | [ ] |
| W3-02 | Drive: implement heading-based chunking | Day 1 | Chunks respect section boundaries | [ ] |
| W3-03 | Drive: verify client_id from folder path (match_confidence=high) | Day 1 | Correct client matching | [ ] |
| W3-04 | Drive: verify document type → record_type/sensitivity mapping | Day 1 | SOW/FORM-004 → restricted | [ ] |
| W3-05 | Drive: validate via query interface | Day 1 | Document queries return relevant results | [ ] |
| W3-06 | **WF-04: Slack Ingestion** — build workflow | Day 2 | Message records in Pinecone | [ ] |
| W3-07 | Slack: implement thread grouping | Day 2 | Threads combined into single records | [ ] |
| W3-08 | Slack: client channel match (high) vs shared channel (low → quarantine) | Day 2 | Low-confidence records quarantined | [ ] |
| W3-09 | Slack: all channel refs via env vars (no hardcoded names) | Day 2 | Verified in workflow | [ ] |
| W3-10 | Slack: validate via query interface | Day 2 | Message queries return relevant results | [ ] |
| W3-11 | **WF-07: Google Calendar Ingestion** — build workflow | Day 3 | Event records in Pinecone | [ ] |
| W3-12 | Calendar: OAuth/service account setup | Day 3 | Can pull events from CAIO calendars | [ ] |
| W3-13 | Calendar: attendance tracking for past events | Day 3 | responseStatus captured | [ ] |
| W3-14 | Calendar: validate via query interface | Day 3 | Attendance queries return results | [ ] |
| W3-15 | **WF-06: HUB Ingestion** — investigate API (4h max) | Day 4 AM | API status documented | [ ] |
| W3-16 | HUB: build ingestion OR CSV fallback (4h max) | Day 4 PM | Records in Pinecone or fallback documented | [ ] |
| W3-17 | Day 5: buffer / catch-up on slipped workflows | Day 5 | All 7 workflows operational | [ ] |

---

## Week 4: Health Monitor + End-to-End Validation

| ID | Task | Day | Verification | Status |
|----|------|-----|-------------|--------|
| W4-01 | **WF-08: Health Monitor** — build workflow | Day 1 | Posts to #ops-alerts | [ ] |
| W4-02 | Health Monitor: check all 7 sources (last_run, record count, errors) | Day 1 | All sources reporting | [ ] |
| W4-03 | Health Monitor: match failure rate tracking (warn > 5%) | Day 2 | Failure rates calculated per source | [ ] |
| W4-04 | Health Monitor: DM Chris on critical failures | Day 2 | DM sent on test critical | [ ] |
| W4-05 | Verify all 7 sources populating Pinecone | Day 3 | Records from each source visible | [ ] |
| W4-06 | Run 20 test queries across 3 client IDs | Day 3 | 18/20 return relevant results | [ ] |
| W4-07 | Confirm permission isolation (all 5 sensitivity levels) | Day 4 | No cross-level leakage | [ ] |
| W4-08 | Review quarantine namespace — resolve unmatched records | Day 4 | All quarantine records reviewed | [ ] |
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

---

## Phase 2: Agent Ecosystem (Weeks 6+)

*Each agent must pass the 5-point validation checklist before next build begins.*

### Agent Validation Checklist (per agent)

- [ ] Processed 10+ real records without errors
- [ ] Output quality reviewed by AIS Director or CS Director
- [ ] Records return correct results in query interface
- [ ] No records accessed above clearance level
- [ ] Conflict test passed (concurrent write scenario)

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
| P2-12 | Notion Integration | Future | Notion as PM platform + Single Brain ingestion stream (`source=notion`) | [ ] |

---

## Summary Metrics

| Metric | Target |
|--------|--------|
| Total hard gate tasks | 16 |
| Total time-boxed decisions | 9 |
| Total data quality checks | 6 |
| Total ingestion workflows | 7 + 1 health monitor |
| Total validation queries | 4 |
| Operational metric checks | 4 |
| Phase 2 agent builds | 12 milestones |
| Monthly infrastructure cost | ~$75-125 |
| Build timeline (Phase 1) | 5 weeks |

---

*ChiefAIOfficer.com -- Single Brain Task Board -- April 2026 -- Confidential*
*Transfer to Notion when platform is configured.*
