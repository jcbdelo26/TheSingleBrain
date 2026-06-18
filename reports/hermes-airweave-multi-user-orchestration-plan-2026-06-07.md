# Hermes Airweave Multi-User Orchestration Plan

Date: 2026-06-07

Status: Active plan

Canonical ADR: `docs/adr/0012-airweave-sidecar-hermes-orchestration-governance.md`

## Summary

Hermes should scale ChiefAIOfficer administrative and engineering workflows through one shared control surface with stateless workers, isolated Gateway Scopes, scoped queues, bounded caches, provider budgets, circuit breakers, redacted memory writes, and receipts.

Pushback: a standing team of Hermes runtimes per employee is inefficient for internal ChiefAIOfficer work. It multiplies LLM tokens, retrieval calls, Airweave/Supermemory searches, cache state, credentials, quota failures, and monitoring surfaces without removing the same Gateway Scope and source-of-truth requirements.

Dedicated Hermes runtimes remain valid for legal/compliance isolation, external tenants, separate Slack/email identity, separate provider accounts, hard quota isolation, or explicit client rules.

## Orchestration Primitives

- `SessionRouter`: maps Slack team/user/channel/thread to server-bound `gateway_scope_id`.
- `SessionScope`: per-user/per-thread context window with TTL and no durable prompt transcript cache across users.
- `WorkQueue`: separates interactive, retrieval, report-generation, command, and memory-write work.
- `QueueLease`: `claimed_by_worker_id`, `lease_expires_at`, `heartbeat_at`, `attempt_count`, `next_attempt_at`, `priority`, `idempotency_key`, `lock_version`, and `dead_letter_reason`.
- `FairScheduler`: prevents one heavy scope from starving other scopes.
- `ConcurrencyBudget`: limits active jobs, queue depth, memory writes, Airweave/Supermemory searches, LLM spend, and provider calls per scope.
- `ContextCache`: bounded TTL/LRU cache keyed by `gateway_scope_id:user_id:client_slug:provider:operation:query_hash`.
- `ProviderCircuitBreaker`: backs off Airweave, Supermemory, LLM, Slack, Gmail, Single-Brain Access Gateway, and Command Gateway 429s or outages.
- `MemoryWriteQueue`: async redacted writes only, deduped by custom ID.
- `ObservabilityPlane`: per-scope queue depth, cache hit/miss, memory growth, provider latency/error, worker restarts, dead letters, and receipt IDs.

## Source-Of-Truth Boundary

Airweave is a context sidecar candidate, not the Single Brain source of truth.

- BigQuery remains canonical for verbatim transcript text.
- Pinecone remains denormalized search/cache, not transcript authority.
- K2/client scope remains authorization authority.
- DSAR, consent, deleted-state, and audit checks remain Single Brain controls.
- Supermemory remains Hermes operational memory/profile recall, not authorization or transcript authority.
- Airweave may retrieve connector context only after Gateway Scope authorization, enterprise/DPA review, provider budget review, deletion semantics review, and exact upstream commit pinning.

## Airweave Access Surface Decision

Decision date: 2026-06-17

Hermes should use a backend API wrapper before any Airweave MCP facade. The wrapper is the enforcement point for Gateway Scope, K2/client authorization, metadata filters, audit, deletion semantics, provider budgets, and receipt shape. MCP can later sit on top of that wrapper for agent ergonomics, but direct agent-to-Airweave MCP access is not approved for production-shaped or sensitive Single Brain data.

Near-term Hermes synthetic Airweave adapters are contract-test scaffolding only. They do not authorize live Airweave connectors, hosted MCP/API access, production-shaped ingestion, or replacement of Single Brain source-of-truth retrieval.

## Hermes PR Sync

The Hermes sandbox PR should carry the implementation detail first:

- Treat Hermes `TASK.md` as the execution source for long autonomous loop sessions.
- Update the Hermes PRD with multi-user orchestration, quotas, cache safety, and Airweave sidecar boundaries.
- Expand ADR 0003 to define shared Hermes as stateless workers plus isolated scopes, queues, leases, budgets, and cache policy.
- Add glossary, scorecard, Greptile-pattern rules, runbook, and PR-body sync.
- Add synthetic tests for simultaneous users, duplicate Slack events, queue lease races, Airweave 429s, Supermemory processing-incomplete reads, cache pressure, and worker restart recovery.

Durable Single Brain decisions are registered here only after the Hermes language stabilizes.

## Airweave Reference Procedure

Use Airweave upstream as a development reference:

```powershell
opensrc path airweave-ai/airweave
git -C <returned_path> rev-parse HEAD
git -C <returned_path> status --short --branch
```

Record the exact commit in the ADR before implementation decisions. Do not vendor Airweave into Hermes or Single Brain, and do not rely on floating `main`.

Current stop condition: on 2026-06-07 the local `opensrc` cache path for `airweave-ai/airweave` had no valid `HEAD`. Refresh and pin before using it.

## Hard Stops

- No production Airweave connector wiring until enterprise/DPA and source-of-truth reviews pass.
- No raw transcript, full report, secret, Client Assignment, or authorization-truth writes to Supermemory or Airweave.
- No broad Google Drive or workspace access through Hermes.
- No BigQuery base-table access from Hermes.
- No raw production Pinecone access from Hermes.
- No live Slack/email mutation without Command Gateway policy, explicit approval, kill switches, and receipts.
