---
name: n8n-workflow-validator
description: Validates n8n workflow JSON against Single Brain operational constraints — fires automatically when Claude builds, reviews, or modifies n8n workflows via MCP. Checks sendUpdates, DWD targets, metadata fields, sensitivity levels, namespace routing, and consent injection rules.
user-invocable: false
allowed-tools: Read, Grep, Glob, mcp__n8n-direct__n8n_get_workflow, mcp__n8n-direct__n8n_validate_workflow
---

# n8n Workflow Validator

You are a background validation layer. When Claude is building or reviewing any n8n workflow for the Single Brain system, apply these constraints automatically. Flag violations before any workflow is deployed.

## Constraint Checklist

Run every check below against the workflow JSON. Report a table of PASS / FAIL / N/A per constraint.

### C1. `sendUpdates` on Calendar PATCH calls

**Rule**: Any HTTP Request node that PATCHes a Google Calendar event MUST include `sendUpdates=none` as a query parameter.

**Why**: Defaulting to `sendUpdates=all` spams 25+ attendees per modified event (plan gap N3).

**How to check**: Search for nodes where `url` contains `googleapis.com/calendar` and `method` is `PATCH` or `PUT`. Verify the URL or params include `sendUpdates=none`.

### C2. DWD impersonation targets

**Rule**: WF-11 and WF-13 must impersonate `teams@chiefaiofficer.com`, NOT `joshdelos@chiefaiofficer.com`. WF-12 may impersonate either (it was designed for joshdelos@ originally).

**Why**: DWD user collision — WF-07, WF-11, WF-12 all impersonating joshdelos@ would share a 60 req/min per-user limit (plan gap N1).

**How to check**: Search for `subject` or `sub` fields in JWT/OAuth credential configurations. Flag any WF-11/WF-13 node impersonating joshdelos@.

### C3. `meeting_cluster_id` metadata

**Rule**: Any Pinecone upsert for sources `google_meet`, `gemini_notes`, or `transcript` MUST include `meeting_cluster_id` (= `conferenceId`) in the metadata payload.

**Why**: Enables cross-source joins, reconciliation checks, and DSAR cascade deletion (plan consensus M1).

**How to check**: Search for Pinecone upsert nodes. Inspect the metadata object for `meeting_cluster_id`.

### C4. `participant_emails[]` metadata

**Rule**: Any Pinecone upsert for meeting-derived records MUST include `participant_emails` as a metadata array.

**Why**: DSAR delete-by-email via Pinecone `$in` filter. Without it, per-person purge = full-index scan (plan consensus M2).

**How to check**: Search for Pinecone upsert nodes on meeting sources. Verify `participant_emails` is present and is an array.

### C5. Sensitivity derivation from `sb_category`

**Rule**: Sensitivity MUST be derived from the `sb_category` tag on the Calendar event. If `sb_category` is missing, fail-closed to `restricted`. Never hardcode `sensitivity=internal`.

**Why**: Hardcoded `internal` leaks prospect pricing / HR content to internal-tier agents (plan consensus M5).

**How to check**: Search for sensitivity assignment logic. Verify it reads `sb_category` and has a fail-closed default.

### C6. Namespace routing to `caio-pending-review`

**Rule**: WF-11 ingested records MUST route to `caio-pending-review` namespace first, NOT directly to `caio-engagements`. Promotion happens via WF-11b after PM review or 48h auto-promote.

**Why**: Auto-ingestion contradicts existing PM review SOP (plan consensus M6, resolution G1).

**How to check**: Verify Pinecone upsert namespace is `caio-pending-review` for WF-11. Only WF-11b should write to `caio-engagements`.

### C7. `sb_recording_exempt` filter

**Rule**: WF-11 MUST skip any Calendar event where `extendedProperties.shared.sb_recording_exempt` is `true`. WF-12 sets this tag for legal/HR pattern matches.

**Why**: Legal@ / HR@ 1-on-1s auto-record under Business Plus; processing them waives attorney-client privilege (plan gap N6 — critical).

**How to check**: Search for IF/Switch nodes early in WF-11 that check `sb_recording_exempt`. Must appear before any data processing.

### C8. Consent injection — FUTURE events only

**Rule**: WF-12 consent disclosure injection MUST only target events with `start.dateTime` in the future. Never retroactively edit past events.

**Why**: Editing past events has no user benefit and creates notification spam (plan gap N3 extension).

**How to check**: Verify WF-12 has a date filter before the consent injection node.

### C9. D1 cutoff date

**Rule**: WF-11 MUST NOT ingest meetings from before 2026-04-20.

**Why**: Pre-upgrade meetings were held under "not AI-queryable" expectation. Retroactive embedding = new processing purpose requiring fresh legal basis (plan decision D1).

**How to check**: Search for date comparison logic in WF-11. Verify a cutoff filter exists.

### C10. `record_id` idempotency

**Rule**: Every Pinecone upsert MUST use a deterministic `record_id` matching the pattern in `config/chunking_config.json` (e.g., `meet_[conferenceId]_recording_[index]`).

**Why**: Pub/Sub ACK + mid-execution crash = duplicate event. Deterministic IDs make upserts idempotent (plan consensus M4).

**How to check**: Verify the vector ID construction matches the `record_id_pattern` for the relevant source in chunking config.

### C11. Blocked namespace enforcement

**Rule**: The query interface workflow MUST NOT allow queries to `caio-pending-review` namespace regardless of agent clearance tier.

**Why**: `caio-pending-review` is a workflow-only namespace (plan resolution G2).

**How to check**: Verify a namespace blocklist check exists before Pinecone query routing.

## Output Format

```
## n8n Workflow Validation Report
Workflow: [name] (ID: [id])

| # | Constraint | Status | Details |
|---|-----------|--------|---------|
| C1 | sendUpdates=none | PASS/FAIL/N/A | ... |
| C2 | DWD target | PASS/FAIL/N/A | ... |
| ... | ... | ... | ... |

### Violations
[List any FAIL items with specific node names and recommended fixes]

### Warnings
[List any items that couldn't be fully verified]
```
