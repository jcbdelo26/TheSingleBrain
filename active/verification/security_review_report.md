# Single Brain Security Review Report

**Date**: 2026-04-07
**Tool**: Anthropic claude-code-security-review (adapted for architecture documents)
**Reviewers**: 3 parallel Opus agents — PRD review, Implementation Plan review, Task Board gap analysis
**Documents Reviewed**:
- `docs/superpowers/specs/2026-04-06-single-brain-prd.md`
- `docs/SingleBrain_Implementation_Plan.md`
- `docs/SingleBrain_Task_Board.md`

**Custom scan instructions**: `.claude-code-security-review/single-brain-security-scan-instructions.txt`
**False positive filtering**: `.claude-code-security-review/single-brain-false-positive-filtering.txt`

---

## Findings Summary

| Severity | Count | Action Required |
|----------|-------|-----------------|
| Critical | 3 | Fix before Day 1 build starts |
| High | 10 | Fix during Week 1 infrastructure setup |
| Medium | 8 | Fix during respective build weeks |
| Low | 2 | Track for future phases |
| **Total** | **23** | |

---

## Critical Findings

### SEC-01: Self-Asserted Agent Clearance (Privilege Escalation)

- **Severity**: Critical
- **Location**: PRD §3 (Permission Model), PRD §4 (Query Interface)
- **Category**: `authorization_bypass`
- **Confidence**: 0.95

**Vulnerability**: The query interface accepts `agent_clearance` as a caller-supplied parameter. While the PRD states clearance is "never trusted from the calling agent," the actual enforcement is underspecified. Any n8n workflow can claim `world_agent` clearance and read all data across all sensitivity levels.

**Exploit scenario**: A misconfigured or malicious workflow calls the query subworkflow with `agent_clearance=world_agent`, bypassing the entire permission model. No mechanism validates the claim.

**Mitigation**: The query subworkflow MUST resolve clearance from a trusted lookup table (n8n env var or credential store mapping `agent_name` → `clearance_level`). Caller supplies `agent_name` only; the subworkflow resolves clearance. Mismatches logged to `#ops-alerts` and query rejected.

---

### SEC-02: No Authentication on Query Interface Subworkflow

- **Severity**: Critical
- **Location**: PRD §4 (Query Interface)
- **Category**: `authentication_bypass`
- **Confidence**: 0.92

**Vulnerability**: The query interface is a reusable n8n subworkflow with no caller identity verification. Any workflow on the n8n instance — including test, debug, or future integrations — can invoke it.

**Exploit scenario**: An operator creates a test workflow that calls the query subworkflow with `agent_clearance=world_agent` and any `client_id`. Full data access, no authentication.

**Mitigation**: Validate caller identity via n8n internal credential or workflow-ID allowlist. Only registered production agent workflows may invoke the subworkflow. Unregistered calls rejected and logged.

---

### SEC-03: Unauthenticated Webhook Endpoints

- **Severity**: Critical
- **Location**: Implementation Plan Week 1 (tasks 8-9), PRD §6 (Dependencies 8-9)
- **Category**: `input_validation`
- **Confidence**: 0.95

**Vulnerability**: Fathom and ClickUp webhooks POST to n8n URLs with no authentication. Anyone who discovers the URL can POST fabricated payloads — fake transcripts, spoofed tasks — directly into the Single Brain. Google Drive webhooks have the same exposure.

**Exploit scenario**: Attacker sends crafted Fathom-format JSON to the webhook URL containing adversarial transcript content. It gets embedded, upserted to Pinecone, and returned to agents as trusted context.

**Mitigation**: (1) ClickUp: validate `X-Signature` HMAC header. (2) Fathom: verify webhook signatures if supported; otherwise callback to source API to confirm record exists. (3) Drive: validate `X-Goog-Channel-Token`. (4) All webhooks: include random path component as defense-in-depth.

---

## High Findings

### SEC-04: Single Pinecone Index with Metadata-Only Client Isolation

- **Severity**: High
- **Location**: PRD §4 (Vector Store Configuration)
- **Category**: `data_exposure`
- **Confidence**: 0.90

**Vulnerability**: All client data in one index/namespace. Isolation depends entirely on `client_id` metadata filtering at query time. A query without `client_id` filter returns cross-client results.

**Mitigation**: `client_id` MUST be required on all queries unless caller has `executive` or `world_agent` clearance. Add integration tests verifying no cross-client leakage.

---

### SEC-05: Quarantine Namespace Lacks Access Controls

- **Severity**: High
- **Location**: PRD §4 (match_confidence), §6 (Risks)
- **Category**: `data_exposure`
- **Confidence**: 0.90

**Vulnerability**: Quarantine contains real PII/restricted data with potentially incomplete sensitivity classification. Any workflow targeting `caio-unmatched` bypasses the permission model.

**Mitigation**: Query interface MUST NOT query quarantine. Quarantine review is a separate admin-only workflow. Records in quarantine still get full sensitivity classification.

---

### SEC-06: Metadata Leaks Restricted Information

- **Severity**: High
- **Location**: PRD §4 (Metadata Schema)
- **Category**: `data_exposure`
- **Confidence**: 0.88

**Vulnerability**: Metadata fields (`pattern_category`, `author`, `caio_id`) returned on all results. A filtered text chunk still exposes metadata revealing existence/nature of restricted assessments.

**Mitigation**: When `sensitivity` exceeds caller clearance, exclude the record entirely — not just the text. No metadata from above-clearance records returned.

---

### SEC-07: Prompt Injection via Ingested Content

- **Severity**: High
- **Location**: PRD §4 (Data Sources, Query Interface)
- **Category**: `injection`
- **Confidence**: 0.85

**Vulnerability**: Raw text from Slack, Fathom, Drive, Gmail ingested and returned verbatim to agents. Adversarial content in these sources could alter agent reasoning.

**Mitigation**: (1) Wrap retrieved content with delimiters `[BEGIN RETRIEVED CONTEXT]...[END]`. (2) Agent prompts must treat retrieved content as untrusted data. (3) Flag records containing known injection patterns for review.

---

### SEC-08: Audit Logs in ClickUp (Tamperable)

- **Severity**: High
- **Location**: PRD §4 [A3] (Agent Security Protocol)
- **Category**: `audit_tampering`
- **Confidence**: 0.90

**Vulnerability**: Query audit logs and action logs stored in ClickUp tasks — editable, deletable, viewable by any workspace member.

**Mitigation**: Use append-only store as authoritative audit (Google Cloud Logging, dedicated log file). ClickUp can be a human-readable mirror. Hash chain or immutability guarantee required.

---

### SEC-09: Deterministic Record IDs Enable Targeted Overwrites

- **Severity**: High
- **Location**: Implementation Plan (all Record ID formats)
- **Category**: `data_integrity`
- **Confidence**: 0.88

**Vulnerability**: Record IDs follow predictable patterns (`fathom_[id]_chunk_[n]`). Combined with unauthenticated webhooks, an attacker can overwrite legitimate records.

**Mitigation**: Fix SEC-03 first. Add source-verification step: before upsert, verify existing record source matches incoming. Consider HMAC component in record IDs.

---

### SEC-10: Single Pinecone API Key for All Workflows

- **Severity**: High
- **Location**: Implementation Plan Week 1 (task 2)
- **Category**: `credential_management`
- **Confidence**: 0.88

**Vulnerability**: One API key gives full read/write to all namespaces. A compromised workflow gets unrestricted access to all sensitivity levels, bypassing the permission model entirely.

**Mitigation**: Separate keys for read-only (query interface) and read-write (ingestion). Rotate monthly. Network-level restrictions if supported.

---

### SEC-11: n8n Credential Export Leakage

- **Severity**: High
- **Location**: Implementation Plan (tasks 2-7, tooling notes)
- **Category**: `credential_exposure`
- **Confidence**: 0.85

**Vulnerability**: n8n workflow exports can include credential references. Execution logs persist full API responses. MCP tooling may transmit workflow definitions.

**Mitigation**: 7-day execution log retention. Never reference keys in Code nodes. Add `.n8n/` to `.gitignore`. Audit MCP server logs.

---

### SEC-12: Gmail OAuth Scope Over-Provisioning

- **Severity**: High
- **Location**: Implementation Plan (WF-09), PRD §6 (dependency 10)
- **Category**: `credential_management`
- **Confidence**: 0.90

**Vulnerability**: Gmail OAuth with `gmail.readonly` grants full mailbox access — not just client threads. Compromised token exposes all CAIO email.

**Mitigation**: Narrowest possible scope. If domain-wide delegation, restrict scopes in Google Admin. Document exact scopes granted. CEO sign-off given sensitivity.

---

### SEC-13: No Query Audit Log Implementation Task

- **Severity**: High
- **Location**: Task Board (missing entirely)
- **Category**: `audit_gap`
- **Confidence**: 0.95

**Vulnerability**: PRD §4 [A3] requires query audit logging. No Task Board item implements it. First agent goes live without any audit trail.

**Mitigation**: Add task W5-09a: implement query audit logging in query subworkflow before Phase 2.

---

## Medium Findings

### SEC-14: Cross-Workflow Trigger Lacks Deal Stage Validation

- **Severity**: Medium
- **Location**: Implementation Plan WF-02
- **Category**: `input_validation`
- **Confidence**: 0.82

**Vulnerability**: WF-02 triggers Intake Agent on "Close Pending" without verifying the stage change was legitimate or recent.

**Mitigation**: Validate deal stage change occurred within 24h. Deduplication mechanism. Slack notification on trigger.

---

### SEC-15: Webhook Burst Data Loss (Concurrency-of-1)

- **Severity**: Medium
- **Location**: Implementation Plan (concurrency settings)
- **Category**: `data_integrity`
- **Confidence**: 0.80

**Vulnerability**: Webhook-triggered workflows at max 1 concurrency. Bursts may silently drop events.

**Mitigation**: Configure n8n queue mode (Redis). Add periodic catch-up triggers for webhook workflows.

---

### SEC-16: OAuth Scope Minimization Never Reviewed

- **Severity**: Medium
- **Location**: Task Board W1-05 through W1-10
- **Category**: `credential_management`
- **Confidence**: 0.88

**Vulnerability**: Credentials configured without scope review. No task verifies minimum required permissions.

**Mitigation**: Add W1-10a: review and document minimum OAuth scopes per credential.

---

### SEC-17: Quarantine Promotion Has No Validation Gate

- **Severity**: Medium
- **Location**: Implementation Plan (quarantine routing)
- **Category**: `data_integrity`
- **Confidence**: 0.85

**Vulnerability**: No formal process for promoting quarantined records. Same API key accesses both namespaces.

**Mitigation**: Dedicated quarantine review workflow requiring individual review. `match_method=manual` on promoted records.

---

### SEC-18: No n8n Instance Security Baseline

- **Severity**: Medium
- **Location**: Task Board (missing)
- **Category**: `infrastructure_security`
- **Confidence**: 0.88

**Vulnerability**: 8 credential sets stored before verifying n8n instance security (admin auth, network exposure, backup).

**Mitigation**: Add W1-00: verify n8n admin auth, webhook-only public access, automated backups, current patches.

---

### SEC-19: Sensitivity Filter Is Application-Layer Only

- **Severity**: Medium
- **Location**: PRD §3, §4 (Permission Model, Query Interface)
- **Category**: `authorization_bypass`
- **Confidence**: 0.85

**Vulnerability**: Permission model is an n8n logic filter. Direct Pinecone API calls bypass it entirely. Audit logging only covers subworkflow calls.

**Mitigation**: All Pinecone access routed through middleware wrapper. Separate read-only key for query subworkflow. Integration tests for bypass attempts.

---

### SEC-20: No Data Security Classification Audit

- **Severity**: Medium
- **Location**: Task Board W1-26 through W1-31
- **Category**: `data_exposure`
- **Confidence**: 0.82

**Vulnerability**: Week 1 audit checks data completeness but not security classification. A restricted document (SOW, FORM-004) ingested with `sensitivity=internal` is exposed to all operational agents.

**Mitigation**: Add W1-31a: spot-check document-type-to-sensitivity mapping for 3 test clients. Verify FORM-004 and SOW would map to `restricted`.

---

### SEC-21: Quarantine Flooding Overwhelms Human Review

- **Severity**: Medium
- **Location**: PRD §4 (match_confidence), §6 (Risks)
- **Category**: `data_integrity`
- **Confidence**: 0.78

**Vulnerability**: No upper bound on quarantine volume. Flood of low-confidence records overwhelms daily review; bulk-approve risk.

**Mitigation**: Escalating thresholds: warning >5%, critical >15% or >50 records/day. No bulk approval. 14-day stale escalation.

---

## Low Findings

### SEC-22: No Encryption at Rest Specification

- **Severity**: Low
- **Location**: PRD §4 (Vector Store Configuration)
- **Category**: `data_exposure`
- **Confidence**: 0.75

**Vulnerability**: No encryption-at-rest requirement stated. Pinecone managed provides it, but Qdrant/Supabase self-hosted migration may not.

**Mitigation**: Add requirement: all data stores MUST use encryption at rest. Self-hosted requires full-disk encryption.

---

### SEC-23: Health Monitor Staleness Detection Gap

- **Severity**: Low
- **Location**: PRD §4 (Health Monitor)
- **Category**: `operational_risk`
- **Confidence**: 0.72

**Vulnerability**: No SLA for critical failure response. Weekend failures could leave data stale for 48+ hours. Agents query stale data unknowingly.

**Mitigation**: Query interface includes `data_staleness_warning` flag. Critical failures get `@channel` in `#ops-alerts`. 4-hour acknowledgment SLA.

---

## Missing Security Tasks (Task Board Additions Required)

| New Task ID | Description | Placement | Blocks |
|-------------|-------------|-----------|--------|
| W1-00 | n8n instance security baseline: admin auth, webhook-only public access, backups, patches | Before W1-01 | All credential storage |
| W1-08a | Webhook payload authentication: HMAC signature validation for Fathom, ClickUp, Drive endpoints | After W1-09 | WF-02, WF-03, WF-05 |
| W1-10a | OAuth scope minimization review: document minimum required scopes per credential | After W1-10 | - |
| W1-31a | Data security classification audit: spot-check sensitivity mappings for test clients | After W1-31 | WF-05 |
| W1-33a | Credential rotation procedure: document rotation steps, verify n8n exports exclude secrets | After W1-33 | - |
| W2-04a | Query interface: implement clearance lookup table + workflow allowlist (SEC-01, SEC-02) | Part of W2-04 | All agents |
| W4-07a | Adversarial permission isolation test: null clearance, invalid values, bypass attempts | Replace W4-07 | Phase 2 |
| W4-08a | Quarantine promotion controls: verify manual-only, individual review, audit trail | After W4-08 | Phase 2 |
| W5-09 | Pre-Phase 2 security gate: query audit log, action log, credential review, webhook auth | After W5-08 | P2-01 |

## Phase 2 Agent Validation Checklist Additions

Current checklist has 5 items. Add:

| # | Check | Why |
|---|-------|-----|
| 6 | Agent output content reviewed for sensitive data leakage — no restricted/executive content in Slack posts or ClickUp tasks | Prevents indirect data leakage via agent outputs |
| 7 | Action log verified — every external output has a corresponding audit log entry created BEFORE the action | PRD §4 [A3] compliance |
| 8 | Agent workflow uses minimum-required credential scopes — not master API keys | Blast radius reduction |

## Default Security Behavior: Fail-Secure

| Decision Point | Fail-Secure Default |
|----------------|---------------------|
| Unrecognized Drive document type | Default to `sensitivity=restricted` + alert `#ops-alerts` |
| Null or invalid `agent_clearance` | Default to `public` (lowest access) |
| Query without `client_id` from non-executive agent | Reject query |
| Quarantine record promotion | Require individual human review |
| Webhook without valid signature | Reject with 401 |
| n8n workflow not in allowlist | Reject query interface call |

---

## Priority Remediation Order

### Before Day 1 (blocking)
1. SEC-01: Clearance lookup table design (add to W2-04 query interface build)
2. SEC-02: Workflow allowlist for query interface (add to W2-04)
3. SEC-03: Webhook authentication (add W1-08a)
4. SEC-18: n8n instance security baseline (add W1-00)

### Week 1 (infrastructure)
5. SEC-10: Separate Pinecone API keys (modify W1-02)
6. SEC-11: n8n export/log hygiene (add W1-33a)
7. SEC-16: OAuth scope review (add W1-10a)
8. SEC-20: Data security audit (add W1-31a)

### Week 2-4 (during builds)
9. SEC-04: client_id mandatory filter (build into W2-04)
10. SEC-05: Quarantine isolation (build into W2-04)
11. SEC-06: Full-record exclusion on sensitivity mismatch (build into W2-04)
12. SEC-07: Content delimiters for agent context (build into query interface)
13. SEC-09: Record ID source verification (build into each WF)
14. SEC-15: Queue mode or catch-up mechanism (configure during WF builds)

### Week 5 (pre-Phase 2 gate)
15. SEC-08: Audit log design decision (append-only vs ClickUp)
16. SEC-13: Query audit log implementation
17. SEC-17: Quarantine promotion workflow
18. SEC-14: Cross-workflow trigger validation

### Week 6+ (Phase 2)
19. SEC-12: Gmail OAuth scope minimization
20. SEC-21: Quarantine flooding thresholds
21. SEC-22: Encryption at rest requirement
22. SEC-23: Staleness detection + SLA

---

*ChiefAIOfficer.com — Single Brain Security Review — 2026-04-07 — Confidential*
*Reviewed using Anthropic claude-code-security-review framework (adapted for architecture documents)*
*3 parallel Opus reviewers, 23 findings, 0 false positives after filtering*
