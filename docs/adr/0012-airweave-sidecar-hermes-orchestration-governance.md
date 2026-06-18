# ADR-0012: Airweave Sidecar And Hermes Orchestration Governance

Date: 2026-06-07

Status: Accepted

## Context

Hermes is being planned as a ChiefAIOfficer administrative and engineering agent that can retrieve Single Brain context, prepare cited work, and invoke governed workflows. The current stack already has load-bearing boundaries:

- BigQuery is the canonical transcript substrate for verbatim text.
- Pinecone is a denormalized search/cache substrate, not transcript authority.
- K2/client scope controls decide authorization.
- DSAR, consent, deleted-state, and audit checks remain Single Brain responsibilities.
- Supermemory is planned for Hermes operational memory/profile recall, not authorization or transcript authority.

Airweave is being evaluated as a context-retrieval sidecar because it exposes source connectors, collections, and an MCP/API retrieval layer. The dirty branch `E:\TheSingleBrain-hitl-multica-pr` contains useful Airweave self-hosting and sidecar notes, but it is not canonical until promoted here.

Airweave upstream is `https://github.com/airweave-ai/airweave`. The branch notes pinned upstream commit `569f6d6f123a808632b85473cee21da3cf8811d1` on 2026-06-01. A current `opensrc path airweave-ai/airweave` cache check on 2026-06-07 returned a broken/empty local checkout with no valid `HEAD`; that cache must not be used for implementation decisions until refreshed and pinned.

## Decision

Airweave may be used as a non-authoritative context sidecar candidate for Hermes, but it does not replace Single Brain source-of-truth systems.

Allowed role:

- Retrieve context from approved connectors and collections after Gateway Scope authorization.
- Provide a hosted MCP/API retrieval layer if enterprise, DPA, connector, rate-limit, audit, and deletion semantics pass review.
- Complement Hermes retrieval alongside Supermemory, BigQuery, Pinecone, and Google Drive backup paths.

Access surface addendum, 2026-06-17:

- Hermes should use a backend API wrapper before exposing any Airweave MCP facade.
- The wrapper must enforce Gateway Scope, K2/client authorization, metadata filters, audit, deletion semantics, provider budgets, and receipt shape before Airweave sees production-shaped or sensitive queries.
- MCP may be added later as a facade over the wrapper for approved agent ergonomics.
- Direct agent-to-Airweave MCP access is not an approved path for production-shaped or sensitive Single Brain data.

Forbidden role:

- No replacement for BigQuery transcript authority.
- No replacement for Pinecone/K2 query controls.
- No replacement for DSAR, consent, deleted-state, or audit controls.
- No Client Assignment authority.
- No durable decision source from floating upstream `main`.
- No vendoring Airweave into Single Brain or Hermes.

Hermes defaults to a shared control surface with stateless workers, isolated Gateway Scopes, scoped queues, bounded caches, provider budgets, circuit breakers, redacted memory writes, and receipts. A standing team of Hermes runtimes per employee is rejected as the default because it increases LLM/provider spend, credentials, caches, quota failures, and monitoring surfaces without removing the need for the same authorization controls.

## Required Gates

- K2/client scope gate before Airweave or Hermes retrieval.
- Consent, DSAR, deleted-state, and audit checks before transcript hydration.
- Gateway Scope Budget for Airweave, Supermemory, LLM, Slack, Gmail, and gateway calls.
- Cross-scope cache denial and TTL/LRU cache bounds.
- Queue lease dedupe and worker restart recovery.
- Redacted memory-write queue only; no raw transcripts, full reports, secrets, Client Assignments, or authorization truth.
- Enterprise/DPA review before using hosted Airweave with ChiefAIOfficer data.
- Exact Airweave upstream commit pin before implementation decisions.
- Backend API wrapper enforcement before any MCP facade is exposed to Hermes agents.

## Consequences

Airweave can speed connector-backed retrieval experiments, but Single Brain remains the architecture truth. Production adoption is blocked until Hermes PR gates, Airweave enterprise/compliance gates, and Single Brain source-of-truth gates all pass.
