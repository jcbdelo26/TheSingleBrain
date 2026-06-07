# CONTEXT — Single Brain Glossary

This is a glossary of canonical project terms. It is **not** a spec, scratch pad, or implementation-decision repository. When a term is resolved during a grill-with-docs session or normal development, the resolved definition lands here.

Created 2026-05-23 during `/grill-with-docs` session on `reports/we-want-to-plan-modular-lollipop.md`. Lazy-create policy: terms are added only when explicitly resolved, not pre-emptively.

---

## Substrate primitives

### `summary_chunk` (existing, since 2026-05-07 v5 pivot)
A Gemini-Notes-generated LLM summary (~500 tokens) of a Google Meet meeting, embedded via OpenAI `text-embedding-3-small` (1536-dim) and upserted to Pinecone namespace `caio-engagements`. Produced by WF-11 Node 16 (LLM summary) → Node 18 (Pinecone upsert). One summary record per meeting (or per Krez manual-ingest fixture for non-Meet content).

**NOT verbatim**: a summary_chunk paraphrases the meeting; it does not preserve every word.

**Why this term exists**: Charter §3 / §3.1 line 24 + line 48 originally called these "Fathom transcript chunks" — which is misleading on two axes (source is Google Meet via Gemini Notes, not Fathom; content is summary, not transcript). The `/grill-with-docs` session on 2026-05-23 surfaced the drift and resolved the canonical term to `summary_chunk`.

**Pending**: Charter lines 24, 48 should be amended to use `summary_chunk` terminology. Tracked as a sub-action of plan `we-want-to-plan-modular-lollipop` U2 (Charter §10.2 amendment).

### `verbatim_chunk` (NEW, planned per `we-want-to-plan-modular-lollipop`)
A word-for-word slice of a Google Meet meeting's verbatim transcript (the Google-Doc transcript produced by Workspace's Automatic Transcription feature). Chunked at ~800 tokens with 100 overlap, preserving speaker labels. Embedded via OpenAI `text-embedding-3-small` and upserted to Pinecone namespace `caio-engagements-transcripts` (NEW). Canonical store is BigQuery table `caio-engagements.conference_transcripts` (NEW); Pinecone is denormalized retrievable projection for search.

**NOT a summary**: every word the meeting attendees said is preserved (subject to Apr-2026 in-meeting-consent-decline redaction).

**Why this term exists**: Drive folders containing the Workspace-generated transcript Doc delete after ~8 months (per-meeting rolling TTL). Without substrate ownership, agents that depend on Drive-backed citation break per-meeting. Plan `we-want-to-plan-modular-lollipop` reverses the 2026-05-07 v5 pivot to put verbatim into substrate.

### `conference_id`
Stable per-meeting identifier. Used as the primary cross-reference between `conference_ledger` (existing), `conference_transcripts` (NEW), `client_scope_assignments` (NEW), `hermes_authorization` (HITL OPS scope), and Pinecone metadata.

### `client_slug`
The K2 authorization fact (per memory `feedback_client_slug_explicit_authz_K2`). Identifies which client a conference belongs to for per-tenant access control. Lives canonically in `client_scope_assignments` (NEW, per plan U16); previously co-located on `conference_ledger` as a lens-decision artifact (Wave 3 will lift to `lens_decisions`).

**NOT `domain_key`**: `domain_key` is identity-not-authz; many conferences from the same domain may belong to different clients.

### `domain_key`
Email-domain-derived factual identity (e.g., `gouldconstruction.com`). Used for routing and matching, not authorization. K2 rule: never use for authz decisions.

---

## Workflow primitives

### `WF-11`
The Google Meet → BigQuery → Pinecone pipeline. n8n workflow ID `IVkTrwmXcpuGDu6J`, 47 nodes. Currently produces `summary_chunk` records only; plan `we-want-to-plan-modular-lollipop` adds X1-X7 nodes (after Node 10, before Node 14) to also produce `verbatim_chunk` records.

### `WF-Verbatim-Backfill`
Continuous-mode workflow (planned per U9) that backfills historical meetings before their 8-month Drive TTL fires. Clones SA-JWT one-shot template `9HBb8qpLat1hdVnL`. Reads `recording_file_id` from `conference_ledger` instead of fresh Drive copy.

### `v5 pivot` (2026-05-07; reversed by plan `we-want-to-plan-modular-lollipop`)
Architectural decision to keep verbatim transcripts in Drive (ACL-protected) and embed only summary_chunks in Pinecone. Made correctly under the assumption that Drive was a durable archive. Empirically falsified when operator confirmed Drive folders delete after ~8 months. SOP Deviation #7 logs the reversal.

---

## Governance primitives

### Pre-build Gate
3-question discipline (CLAUDE.md § Vocabulary) gating whether a proposed new artifact should be built at all. Orthogonal to Karpathy (code-impl) and Charter §1 substrate-vs-lens (placement). Outcome: any NO → defer to Tracker; load-bearing NO → ADR.

### SOP Deviation
Logged override of a Single Brain SOP. Each entry: SOP being deviated from, prior recommendation, current state, override decision (who/when/why), compensating controls, reversal path, review cadence. Register: `docs/SingleBrain_SOP_Deviations.md`.

### `client_scope_assignments` (NEW substrate primitive, planned per U16)
Substrate identity/scope mapping table. Authoritative answer to "which client does conference X belong to." Separates K2 authz (here) from substrate content (`conference_transcripts`) and lens interpretation (`lens_decisions`). Added in response to Codex Architecture lens finding that `client_slug` should not live on transcripts OR lens.

---

## Operations projection terms

### `airweave_context_sidecar` (resolved 2026-06-02)
A self-hosted, non-canonical Airweave deployment used to evaluate unified LLM-friendly retrieval across approved Single Brain and Multica-adjacent context sources. It may ingest only explicitly approved non-sensitive fixtures and later gated controlled views. It exists to measure retrieval quality, source coverage, latency, freshness, authorization behavior, DSAR/delete propagation, audit completeness, and prompt-injection boundaries against the existing Single Brain retrieval path.

**NOT substrate**: it is not canonical memory, not K2 authority, not a source-of-truth surface, not a replacement for BigQuery, not a replacement for Pinecone, not a Multica execution surface, and not a production retrieval path until a later ADR supersedes ADR-0010.

Hermes adoption addendum (resolved 2026-06-07): Hermes may use this sidecar through Airweave connectors, hosted MCP/API, and collections only after Gateway Scope authorization, enterprise/DPA review, provider budget review, deletion semantics review, and exact upstream commit pinning. It must not become transcript authority, Client Assignment authority, or a K2/DSAR/consent/deleted-state bypass.

### `multica_operations_projection` (resolved 2026-06-01)
A derived operations/control-plane projection of Single Brain state into Multica for coordination. It is read-only against Single Brain source-of-truth files and explicitly approved substrate surfaces, and may write generated cards into Multica. It may expose gate states, report paths, receipt references, and redacted operational summaries.

**NOT substrate**: it is not canonical memory, not an authorization surface, not a retrieval backend, and not a replacement for Single Brain's handoff, Tracker, ADR, report, receipt, BigQuery, Pinecone, Drive, or n8n sources of truth.

### `K2-aware transcript inspection projection` (resolved 2026-06-01)
A gated sensitive mode of `multica_operations_projection` that may display client identifiers, sensitive identifiers, bounded transcript snippets, and source row references for internal AI Council Call review after Single Brain has authorized the requester and applied consent, DSAR/deleted-state, audit, and revocation controls. Full transcript text remains canonical in BigQuery; Multica is not a duplicate transcript warehouse.

**NOT raw access**: self-hosting alone does not authorize transcript display. The projection must remain a controlled consumer of Single Brain substrate, not a bypass around K2 or privacy rails.

### `airweave_context_sidecar` (resolved 2026-06-07)
An optional non-authoritative context retrieval sidecar that Hermes may use through Airweave connectors, hosted MCP/API, and collections after Gateway Scope authorization, enterprise/DPA review, provider budget review, deletion semantics review, and exact upstream commit pinning.

**NOT substrate**: it is not canonical memory, not transcript authority, not Client Assignment authority, not a K2/DSAR/consent/deleted-state bypass, and not a replacement for BigQuery, Pinecone, Drive backup paths, reports, Tracker, ADRs, receipts, or n8n source-of-truth flows.

---

## Hermes consumer terms

Resolved 2026-05-27 during `/grill-with-docs` on `E:\HITL OPS\reports\hermes-plan-v2-rebased.md` (Hermes is the substrate's first external consumer agent; its read model must use the two chunk primitives precisely).

### Launch Ledger (resolved 2026-06-04)
Machine-checkable activation-gate module for Hermes and adjacent infrastructure rollout decisions. Each gate row records owner, on-call contact, exact read-only verification command or query, evidence path, freshness, dependency order, rollback contact, rollback action, decision authority, and on-call action. A gate without fresh evidence remains not met.

**NOT `conference_ledger`**: Launch Ledger is not a meeting/content table, not a visibility grant, not a client authorization source, and not a runtime retrieval surface. It is the operator-facing gate record that prevents Phase 0 fixture work from silently becoming Hermes Phase 1, A4, grant seeding, Pinecone writes, BigQuery DML, transcript retrieval, or production workflow mutation.

### Hermes Orchestration Plane (resolved 2026-06-07)
The shared Hermes control surface, stateless worker pool, scoped queues, leases, context cache, provider circuit breakers, redacted memory-write queue, and observability plane used to serve multiple ChiefAIOfficer team members without standing per-employee Hermes runtimes by default.

**NOT authority**: it does not authorize clients, own transcripts, replace K2, replace BigQuery/Pinecone, or bypass Single Brain gates. It can only consume Single Brain through approved Gateway Scope and source-of-truth contracts.

### Gateway Scope Budget (resolved 2026-06-07)
Per-`gateway_scope_id` concurrency, queue-depth, memory-write, Airweave/Supermemory search, LLM spend, Slack/Gmail, and provider-call limits that create backpressure before one Hermes user, Slack thread, provider outage, or report-generation run can starve other scopes.

**NOT global quota**: it must be scoped to authorized workflows and paired with receipts, cache bounds, queue leases, and circuit breakers.

### Hermes recall surface vs. citation surface
Hermes reads the two chunk primitives for two DIFFERENT purposes — they are not interchangeable:
- **Recall / dedupe surface = `summary_chunk`** (Pinecone `caio-engagements`). Hermes semantic-searches summary_chunks to FIND candidate workshop topics and to dedupe against prior-workshop near-neighbors. Cheap, paraphrased, sufficient for "what was discussed."
- **Citation surface = `verbatim_chunk`** (Pinecone `caio-engagements-transcripts` → hydrated to `text` from BQ `conference_transcripts`, `content_hash`-validated). Hermes cites verbatim_chunks to ground each proposal in word-for-word evidence.

**Why the distinction is load-bearing for Hermes**: a meeting may have a `summary_chunk` but NO `verbatim_chunk` (e.g., Krez Phase 1 markdown ingest, conf `53dd312108056fb1`; or any meeting before A3 forward-ingest / not yet A4-reclaimed). Such a meeting is *findable* (Hermes can propose a topic from the summary) but *not citable* (no verbatim to anchor) → renders `[citation unavailable: source_pre_dates_verbatim_substrate]`. This is the precise glossary expression of the plan's "M-canary summary-only vs M-verbatim" milestone split.

### Hermes two-gate visibility invariant (resolved 2026-05-27)
A conference is Hermes-readable IFF BOTH hold: (1) `conference_ledger.processing_status='promoted'` (PM-Review content-disclosure gate) AND (2) a non-deleted `hermes_authorization` row exists for it (`hermes_visibility` = `allowed_at IS NOT NULL`, the agent-visibility grant). `vw_conference_ledger_hermes` MUST enforce BOTH at query time (belt-and-suspenders), plus `deleted_at IS NULL`. **Rationale (deciding scenario):** a conference granted Hermes-visibility then DEMOTED (quarantine/DSAR/status-revert) without its auth row revoked must not leak; the view's query-time `promoted` re-check blocks it. The two gates are independent — content-disclosure (PM) and agent-visibility (authorization) are separate authorities that may be granted/revoked independently. **Candidate for an SB-side ADR** (the view filter + the demotion-cascade contract are load-bearing security boundaries a future reader might "simplify" by collapsing to one gate).

### Hermes proposal / topic / citation
- **proposal** — one Hermes output per `conference_id`: 0–3 `topic`s, identified by deterministic `proposal_id = sha256(conference_id || agent_version || prompt_hash)`. Lives in `hermes_proposal_lifecycle` (HITL OPS scope).
- **topic** — a single suggested workshop subject within a proposal; each carries ≥1 `citation` and a per-topic approve/reject decision.
- **citation** — a `verbatim_chunk` reference (`chunk_id` + `content_hash` + ≤200-char `evidence_quote`) resolved through `hermes_citation_resolver_map`. A `citation` is NOT a `summary_chunk` reference (summaries are paraphrase, not quotable).

---

## Tier / Infrastructure

### Pinecone Builder tier ($20/mo flat)
Current Pinecone subscription as of 2026-05-23. Plan `we-want-to-plan-modular-lollipop` U14 locked this choice after 4-lens review converged 3:1 against upgrading to Standard. Six upgrade triggers documented in U14; revisit when any fires.

### Pinecone Standard tier ($50/mo min usage)
Not adopted (Builder locked instead). Would add backup/restore (non-functional at our FTS index shape per Codex F3), RBAC, region choice, DRN. Deferred to upgrade-trigger.

---

## Open items pending Charter amendment

When plan `we-want-to-plan-modular-lollipop` U2 lands, the following Charter line corrections must be made in the same PR:

- Line 24: `Fathom transcript chunks, conference_id linking` → `Google Meet summary_chunks (Gemini Notes via WF-11), conference_id linking`
- Line 48: `Fathom transcript chunks (Pinecone caio-engagements)` → `Google Meet summary_chunks (Pinecone caio-engagements)`
- Add (post-U2): `Google Meet verbatim_chunks (Pinecone caio-engagements-transcripts; canonical in BQ conference_transcripts)` as a NEW row distinct from summary_chunks

This correction is captured as a sub-bullet in U2's change description (see plan file).
