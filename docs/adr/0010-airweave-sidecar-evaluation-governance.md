# ADR-0010: Airweave Sidecar Evaluation Governance

**Date:** 2026-06-02
**Status:** Accepted
**Triggering decision:** Operator request to create PR 1 for Airweave sidecar evaluation governance after multi-lens assessment
**Supersedes:** —
**Superseded by:** —

## Context

Single Brain needs a unified, LLM-friendly search interface that can eventually serve Single Brain and Multica consumers without each agent inventing its own retrieval shape.

Airweave is a plausible candidate because it is an open-source context retrieval layer for AI agents and RAG systems, with connectors, sync, indexing, REST/SDK/MCP access, and multiple search modes. The inspected Airweave snapshot was commit `569f6d6f123a808632b85473cee21da3cf8811d1` from 2026-06-01.

The existing Single Brain retrieval posture is not a generic vector-database dependency. It is BigQuery-canonical text storage, Pinecone semantic cache/projection, K2 authorization, audit rows, DSAR/tombstone handling, and source-of-truth precedence across handoffs, Tracker, ADRs, reports, `CONTEXT.md`, and the Charter. Multica is currently a projection surface, not a memory layer, authorization layer, retrieval backend, or autonomous execution control.

## Decision

Airweave may be evaluated only as a non-canonical sidecar retrieval layer; it must not replace BigQuery, Pinecone, K2, Multica boundaries, or Single Brain source-of-truth surfaces without a later ADR-backed cutover decision.

## Reasoning (load-bearing)

Airweave is attractive as shared retrieval infrastructure, but a direct replacement would collapse several Single Brain controls into an unproven platform boundary:

- K2 authorization currently verifies caller authority, injects `client_slug`, blocks bypass attempts, and emits audit rows before sensitive retrieval.
- BigQuery remains the canonical store for verbatim transcript text; Pinecone is a semantic cache/projection and must not be treated as the source of truth.
- DSAR and deleted-state behavior require tombstones, outbox/retry semantics, and verifiable zero-result checks across every retrieval path.
- Airweave introduces additional credential surfaces through OAuth/API-key connectors, direct token patterns, sync jobs, MCP/API access, and agentic retrieval modes.
- Airweave's instant/classic/agentic search tiers are useful evaluation surfaces, but all sensitive modes must prove prompt-injection resistance and non-bypassable authorization before production use.

Self-hosting reduces external vendor exposure, but it does not by itself satisfy K2, consent, DSAR, counsel/residency, audit, or prompt-injection requirements. The safest path is to evaluate Airweave side-by-side with the existing Pinecone/BigQuery helper, using non-sensitive fixtures first and production-shaped data only after explicit gates pass.

## Consequences

PR 1 is governance only:

- Allowed: this ADR, an evaluation report, `CONTEXT.md` terminology, and `reports/INDEX.md` registration.
- Forbidden: Airweave deployment files, committed runtime config, production credentials, source connectors, BigQuery/Pinecone/Drive/n8n credential wiring, Multica sensitive-surface wiring, and live writes.

Future work must follow this phased path:

1. Inventory current Single Brain retrieval/source coverage.
2. Self-host Airweave as a sandbox sidecar with non-sensitive docs and fixtures.
3. Run shadow retrieval evaluation against the existing Pinecone/BigQuery K2 helper.
4. Prototype a controlled BigQuery-view connector only after K2/audit/DSAR gates are specified.
5. Trial dual-write/backfill only for selected low-risk sources.
6. Decide sidecar/partial-facade/primary-role/reject in a later ADR after sustained evidence.

Airweave cannot become a production retrieval path unless all of these gates pass:

- K2 requester identity and `client_slug` derivation from Single Brain authority.
- Non-bypassable metadata filters across REST, SDK, MCP, instant, classic, and agentic search.
- Durable BigQuery audit rows for allowed, denied, empty, tombstoned, and bypass-attempt reads.
- DSAR red-team proof showing zero results across all search tiers after tombstone/delete propagation.
- Prompt-injection boundary proving retrieved content is data, not instructions.
- Least-privilege connector credentials with no committed secrets and no broad/admin reuse.

## Tracker linkage

This ADR did not come from a Pre-build Gate failure. It records an accepted governance boundary for a new evaluation surface. If Airweave replacement, production connector wiring, or primary retrieval ownership is proposed later, that proposal must cite this ADR and either satisfy the gates above or explicitly supersede this decision.
