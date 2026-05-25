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
