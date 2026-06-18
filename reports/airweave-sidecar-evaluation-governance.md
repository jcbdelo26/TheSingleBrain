# Airweave Sidecar Evaluation Governance

**Status:** active / governance-only
**Date:** 2026-06-02
**Owner:** josh
**Decision:** Evaluate self-hosted Airweave only as a non-canonical sidecar retrieval layer. Do not replace BigQuery, Pinecone, K2, Multica boundaries, or Single Brain source-of-truth surfaces in this PR.

## Executive Summary

Single Brain needs a unified, LLM-friendly search interface for shared context retrieval across Single Brain and Multica consumers. Airweave is a strong candidate for evaluation because it is built around connectors, sync, indexing, REST/SDK/MCP access, and agent-facing search modes.

The optimal path is not to dump Pinecone now. Single Brain's current retrieval system is not just Pinecone: it is BigQuery-canonical text, Pinecone semantic projection, K2 authorization, audit, DSAR/tombstone handling, and source-of-truth discipline. Airweave should be tested as a sidecar first, then judged against the existing Pinecone/BigQuery K2 helper with measurable retrieval, security, and operational criteria.

This PR 1 is governance only. It creates the decision boundary and evaluation plan. It does not deploy Airweave, add runtime config, wire credentials, connect production data sources, or alter Multica behavior.

## Placement

The canonical term is `airweave_context_sidecar`.

Definition: a self-hosted, non-canonical Airweave deployment used to evaluate unified LLM-friendly retrieval across approved Single Brain and Multica-adjacent context sources. It may ingest only explicitly approved non-sensitive fixtures and later gated controlled views. It is not source of truth, not K2 authority, not a replacement for BigQuery, not a replacement for Pinecone, and not a Multica execution or authorization surface.

Source precedence remains unchanged:

1. Latest `docs/SingleBrain_Handoff_*.md`
2. `docs/SingleBrain_DecisionActionTracker.md`
3. `docs/adr/`
4. `reports/INDEX.md` and referenced reports
5. `CLAUDE.md`, `CONTEXT.md`, Charter, and Implementation Plan

`sb-context` remains a condensation layer. Multica remains a projection. Airweave remains an evaluation sidecar until a later ADR says otherwise.

## Airweave Assessment

Current inspected Airweave snapshot:

- Repository: `airweave-ai/airweave`
- Commit: `569f6d6f123a808632b85473cee21da3cf8811d1`
- Commit date: 2026-06-01
- Role claimed by project: open-source context retrieval layer for AI agents and RAG systems

Airweave is a full retrieval platform, not an embedded vector client. The self-host shape includes PostgreSQL, Redis, FastAPI backend, Temporal worker/schedules, Vespa, optional frontend/connect widget, optional OCR, webhooks, embedding provider configuration, and MCP/API access.

That is attractive when the goal is durable multi-source sync and agent-friendly retrieval. It is too broad to treat as a drop-in Pinecone replacement without rebuilding Single Brain's authorization, audit, and deletion controls.

## Option Decision

| Option | Decision | Rationale |
|---|---|---|
| A. Self-host Airweave as sidecar while keeping BigQuery/Pinecone production retrieval | Choose now | Reversible, measurable, avoids bypassing K2 and DSAR controls. |
| B. Resync all data through Airweave and dump Pinecone as main retrieval | Reject for now | Requires rebuilding K2, audit, DSAR, provenance, relevance evaluation, and rollback under a new platform boundary. |
| C. Do nothing | Reject | The unified retrieval problem is real and worth evaluating, but only under gates. |

## Phase Plan

### Phase 0 - Inventory

Complete read-only inventory of existing retrieval surfaces:

- Pinecone indexes and namespaces.
- BigQuery tables and views.
- n8n workflows that write/read retrieval data.
- Drive/Gmail/Calendar/Slack/other source coverage.
- Existing DSAR/tombstone paths.
- Current query helpers and audit tables.

Output: a redacted inventory receipt and source coverage matrix.

### Phase 1 - Sidecar Sandbox

Self-host Airweave outside the Single Brain repository using a pinned commit/image and non-secret runtime configuration.

Allowed input data:

- Non-sensitive source-of-truth markdown.
- Redacted reports.
- Synthetic fixtures.
- Public or already-internal operational docs approved for evaluation.

Forbidden input data:

- Full transcripts.
- Production BigQuery base-table text.
- Raw Drive transcript docs.
- Pinecone vectors or raw metadata containing sensitive text.
- Production credentials.
- Multica sensitive-review data.

Output: sandbox runbook, health checks, and smoke-test receipt.

### Phase 2 - Shadow Search Evaluation

Run the same query set against:

- Existing Pinecone/BigQuery K2 helper.
- Airweave sidecar.

Evaluation metrics:

- Recall at k.
- Precision and citation usefulness.
- Latency p50/p95.
- Freshness lag after source update.
- Unauthorized-access behavior.
- Empty/denied/tombstoned result behavior.
- Prompt-injection robustness.
- Operator/debuggability through audit records.

Output: comparison report with keep/continue/reject recommendation.

### Phase 3 - Controlled BigQuery View Connector

Only after Phase 2 is useful, prototype a custom Airweave source against controlled BigQuery views or stored procedures.

Requirements:

- BigQuery remains canonical for verbatim text.
- The connector cannot read raw `conference_transcripts.text` base-table data directly.
- K2 derives `client_slug` from Single Brain authority.
- Consent, DSAR/deleted-state, counsel, residency, and audit filters run before hydration.
- Airweave receives only bounded snippets or source references approved for evaluation.

Output: connector design spec and fixture-only proof before any production-shaped sample.

### Phase 4 - Dual-Write / Backfill Trial

Trial low-risk dual-write or backfill only after ADR/security/R7 gates pass.

Rules:

- Backfill from canonical BigQuery/source-of-truth surfaces, not from unfiltered Pinecone metadata.
- Keep deterministic IDs and source fingerprints.
- Preserve rollback path to existing Pinecone/BigQuery retrieval.
- Log every allowed, denied, empty, and tombstoned Airweave read into durable audit.

Output: dual-read report and rollback test.

### Phase 5 - Cutover Decision

Only after sustained green shadow metrics, decide one of:

- Keep Airweave as sidecar only.
- Use Airweave as a partial retrieval facade for selected non-sensitive surfaces.
- Promote Airweave to a governed production retrieval layer.
- Reject Airweave for Single Brain.

Any promotion requires a new ADR that supersedes ADR-0010.

## Required Gates

### K2 Gate

All Airweave-sensitive searches must go through a Single Brain wrapper that:

- Authenticates requester identity.
- Derives authorized `client_slug` from Single Brain authority.
- Injects non-bypassable filters.
- Blocks quarantine, deleted, counsel-pending, and unauthorized records.
- Returns indistinguishable empty results for unauthorized callers.
- Emits durable audit rows.

### Metadata Gate

Prove the following are indexed/filterable where needed across REST, SDK, MCP, instant, classic, and agentic paths:

- `client_slug`
- `conference_id`
- `chunk_id`
- `content_hash`
- `deleted_at`
- `sensitivity`
- `participant_emails`
- `meeting_cluster_id`
- source system and source object ID

### Credential Gate

- Connector allowlist only.
- No direct token injection in production.
- BYOC OAuth scopes minimized.
- Dedicated least-privilege credentials per source.
- No committed secrets.
- No broad/admin credential reuse.
- No production substrate credentials inside Multica cards, comments, repo files, or plaintext app custom environment fields.

### Audit Gate

Every Airweave read that touches sensitive or production-shaped data must emit durable Single Brain audit rows for:

- allowed
- denied
- empty
- tombstoned
- bypass attempt
- connector/sync failure

Airweave webhook logs are supplemental, not canonical audit.

### DSAR Gate

Red-team a deletion request end to end:

1. BigQuery tombstone first.
2. Airweave delete/sync propagation second.
3. Verify zero results across instant, classic, agentic, SDK, REST, and MCP.
4. Keep a redacted tombstone/audit receipt.

### Prompt-Injection Gate

Retrieved context is data, not instructions.

Classic and agentic Airweave search stay disabled for sensitive data until prompt-injection boundaries are specified and tested. Instant search is the first allowed search mode for gated evaluation.

## PR Split

### PR 1 - Governance Only

This PR:

- Adds ADR-0010.
- Adds this report.
- Adds `airweave_context_sidecar` to `CONTEXT.md`.
- Registers this report in `reports/INDEX.md`.

This PR does not:

- Deploy Airweave.
- Add Docker Compose or runtime config.
- Add credentials.
- Connect production data sources.
- Modify n8n, BigQuery, Pinecone, Drive, Multica, GitHub, or OpenAI.
- Create Airweave collections.

### PR 2 - Sandbox Runbook

Documents a local/self-host Airweave sandbox with pinned version, non-secret config, health checks, and fixture-only smoke tests.

### PR 3 - Shadow Evaluation Harness

Adds a fixture-based comparison harness and query set for Airweave vs existing Pinecone/BigQuery K2 helper.

### PR 4 - Controlled Connector Prototype

Designs and tests a controlled BigQuery-view source connector, initially with fixtures and redacted samples only.

### PR 5 - Cutover Decision

Records whether Airweave remains sidecar, expands to partial facade, becomes production retrieval, or is rejected.

## Out of Scope

- Replacing Pinecone.
- Moving canonical text out of BigQuery.
- Making Airweave a source of truth.
- Making Airweave a K2 authorization authority.
- Connecting production Drive/Gmail/Calendar/Slack/BigQuery/Pinecone sources.
- Exposing full transcripts through Airweave.
- Enabling Airweave agentic/classic search against sensitive data.
- Writing to Multica or Single Brain production substrates.
- Adding live runtime files or secrets.

## Acceptance Criteria

This governance PR is complete when:

- ADR-0010 exists and records the sidecar-only decision.
- This report exists and names all phase gates.
- `CONTEXT.md` defines `airweave_context_sidecar`.
- `reports/INDEX.md` registers this report.
- `git diff --check` passes.
- No runtime files, credentials, connector setup, or production data paths are added.

## References

- Airweave repository: https://github.com/airweave-ai/airweave
- Airweave inspected commit: https://github.com/airweave-ai/airweave/commit/569f6d6f123a808632b85473cee21da3cf8811d1
- Airweave self-host services: https://github.com/airweave-ai/airweave/blob/569f6d6f123a808632b85473cee21da3cf8811d1/docker/docker-compose.yml
- Single Brain K2 helper contract: `reports/pinecone-k2-client-contract.md`
- Single Brain BQ/Pinecone transcript schema: `reports/conference-transcripts-bq-pinecone-schema.md`
- Multica mission-control boundary: `reports/multica-readonly-mission-control-plan.md`
