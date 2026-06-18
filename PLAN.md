# Bundle Specification v0 — Authoring Brief

> **Josh Decision Box**
>
> - **Decide now**: approve authoring the Bundle Spec (no schema changes; ratifies vocabulary only).
> - **Recommended first RFC**: **BS-01 (provenance)**. Memory poisoning was flagged CRITICAL in security review; closing it has the highest defensive value.
> - **Next RFC after that**: **BS-04 (engagement-bundle formalization)** — before any second CAIO agent or named CAIO agent ships.
> - **Why this matters**: agents should only see the client memory they're authorized to use, in a shape matched to their job. Without the Bundle Spec, each new agent silently picks its own retrieval shape, and cross-client isolation depends on convention rather than contract.

---

**Target output**: `docs/SingleBrain_Bundle_Specification.md` (new file, ~150 lines).
**Source plan history**: 5 review passes, 43 findings, all accepted, plus 1 K2 simplification and 1 Karpathy structural cut — preserved in [`reports/bundle-specification-v0-lessons.md`](reports/bundle-specification-v0-lessons.md).
**Why now**: Single Brain picked Pinecone + BigQuery + Drive primitives before naming what *bundles* each agent needs from them — Nate's "database-first" mistake. Hermes is the first concrete second consumer (`E:\HITL OPS\PLAN.md`).
**Charter anchor**: §1 (4×2 matrix) — bundles are role-defined retrieval contracts spanning Factual/Context substrate and Human-comm/Governed-action lenses.

**B5 enforcement (non-negotiable)**: *Hermes is an example consumer, not the reference architecture. Every bundle rule must apply equally to CAIO consulting and at least one future non-Hermes agent.* This sentence is the test of every later decision: if a rule wouldn't generalize to a hypothetical second non-CAIO agent (auditor, librarian, ops), the rule is Hermes-shaped and needs rewriting.

---

## What the Bundle Spec contains

A **bundle** is the approved packet of client memory an agent is allowed to use for one job: what it can read, why it's allowed, and how we prove it stayed inside the client boundary.

1. **The two real consumer bundles (and only two).** Speculative bundles (ops, governance, librarian, provenance) are not in v0 — they reappear when concrete consumers exist.
   - **`engagement-bundle`** — labeled `CURRENT-UNFORMALIZED`. CAIO consulting today reads `caio-engagements` + Drive directly. Real, in production, working. Doesn't yet have a scoped view, dedicated SA, or audit log — those land via RFC-BS-04. **The Bundle Spec MUST NOT ratify this as a production contract until RFC-BS-04 is greenlit; it documents current behavior honestly.**
   - **`council-calls-bundle`** — Hermes analyzer, reads `vw_conference_ledger_hermes` view (a JOIN of `conference_ledger × hermes_authorization × client_folder_registry`). `call_type` + `hermes_visibility` are DERIVED in the view, not new substrate columns. Pinned to Hermes plan §19.2/§19.3/§3.1/§4.1.
2. **Substrate vs lens decomposition** with the K2 load-bearing rule (below).
3. **Three substrate gaps**, each becoming a candidate RFC. The Bundle Spec ratifies *vocabulary*, not *schema*. Zero DDL changes.

---

## The K2 load-bearing rule (this is the architectural primitive)

**`client_slug` is an explicit authorization fact in all production paths.** Production consumers (Hermes today; future RFC-BS-NN agents) resolve `client_slug` from explicit authorization tables (e.g., `hermes_authorization.client_slug`) — **never** from email-domain inference against `client_folder_registry`. `domain_key` remains factual identity (substrate, used for routing-discovery, audit, DSAR) but **MUST NOT participate in production authorization resolution.** Registry-JOIN fallback is permitted only in shadow/preflight paths that do not query Pinecone or Drive.

This single rule subsumes the IDN/Unicode/Gmail-tag/registry-mid-flight edge cases for production and converts the fail-closed invariant from a negative guard into a positive contract.

---

## Four candidate RFCs (in security-led priority order)

| ID | Surface | Trigger | Effort | Reversibility | Why this order |
|---|---|---|---|---|---|
| **RFC-BS-01** | Per-claim `inference_status` provenance | Hermes Phase-1 ships AND librarian/audit named OR memory-poisoning incident detected | M (~10-12h) | Reversible (feature-flag default-OFF; legacy records default to `unknown`) | **Highest defensive value** — security review flagged memory poisoning CRITICAL |
| **RFC-BS-04** | `engagement-bundle` formalization — scoped view, dedicated CAIO SA, audit log, fail-closed `client_slug` | Any of: 2nd CAIO agent ships; security review demands audit parity; CAIO workflow gets named agent | M (~12-18h) | Reversible (legacy path untouched during shadow + dual-read) | Highest reversibility, but ships before any second-CAIO agent — prevents the "we'll formalize later" trap |
| **RFC-BS-02** | CAIO category-label decoupling — strip `sb_category`/domain-enum from `caio-engagements`; keep `domain_key` | 2nd CAIO-style agent OR `caio-engagements` latency degrades | M (~14-18h) | Reversible (dual-WRITE during transition; backfill from overlay table) | Long cutover (≥51 days) — start only when a concrete second consumer needs it |
| **RFC-BS-03** | `call_type` registry (only if needed) | 3rd consumer needs call-type filter OUTSIDE Hermes's `hermes_authorization` table | S (~2-4h) | Trivial (additive table; drop on rollback) | Conditional — likely never needed |

**Full RFC template** (rollout mode, canary cohort, rollback procedure, success metrics, alert thresholds, runbook URL, max blast radius, named contact, signed-commit gate) lives **in the Bundle Spec itself** under "RFC Authoring Template." Every RFC fills the template before operator approval. Approval is BLOCKED until all fields are non-empty.

---

## Operational prerequisites (what blocks RFC activation)

These files must exist before any RFC moves from candidate to active. They are real engineering work, not paperwork.

| File | Why Josh cares | Blocks | Owner | Effort |
|---|---|---|---|---|
| `docs/contracts/bundles-manifest.yaml` | Prevents Hermes + SB drifting silently into incompatible versions | All RFCs (every RFC change updates the manifest) | TBD | S (~2-4h) initial; ~30min per RFC |
| `docs/contracts/bundle-slo-metrics.yaml` | Defines what "the bundle is healthy" means in measurable terms; alerts fire from this | RFC-BS-01, RFC-BS-04 (anything with health metrics) | TBD | M (~6-8h) — per-bundle metric contracts + synthetic canaries |
| `docs/runbooks/bundle-publish-withdraw.md` | Tells operator how to roll back if a published Bundle Spec needs to be withdrawn | All RFCs (rollback path required for activation) | TBD | M (~4-6h) — two-phase transaction + hash-checked artifact manifest |
| `docs/runbooks/bundle-oncall.md` | What on-call does when an alert fires; includes integrity guard (out-of-band P1 channel) | All RFCs (named-contact requirement is mandatory) | TBD | S (~3-4h) — alert routing + integrity canaries |
| `docs/runbooks/RFC-BS-{01,02,03,04}-rollback.md` | Per-RFC rollback runbook; first-diagnostic-command + escalation-contact + one-line rollback | Each RFC blocks on its own runbook | TBD per RFC | S (~2-3h) per RFC |

**Pre-Hermes-graduation gates** (live in the Hermes plan, not the Bundle Spec — but RFC-BS-01 graduation is contingent on them):
- Fail-closed `client_slug` resolution + preflight metric = 0 for 7d
- Dedicated Hermes SA / DWD subject revocable without touching WF-11/WF-02; revoke <30s, restore <2min
- `hermes_authorization` append-only with immutable audit-log streaming
- Hard-stop replay authorization contract (per-incident entitlement, fresh authz check, two-party approval for security kills)

---

## Jobs Served (workload fit, plain language)

What this work actually does for Single Brain's day-to-day:

- **CAIO consulting**: retrieve client engagement memory (decisions made, commitments, prior workshop topics, contract terms) so a PM or agent can continue client work — preparing for a call, drafting a follow-up, answering "what did we agree to last quarter?" — **without crossing client boundaries** (never accidentally surfacing Client A's data while working on Client B).
- **Hermes (Council Calls)**: retrieve authorized Council Call history for a specific client so it can suggest workshop topics — **without seeing unauthorized client material** (only call records that operator explicitly tagged as Hermes-visible).

Zero immediate client-visible effect from Bundle Spec v0 — this is plumbing. The value is preventing future cross-client leakage, memory poisoning, and substrate ossification as Single Brain adds agents. Chris's daily Krez Group workflow doesn't change. Patricia's PM-Review queue doesn't change. The architecture becomes load-bearing the moment the 2nd or 3rd agent ships.

---

## Verification (5 checks before Bundle Spec ships)

1. **Hermes-conformance**: council-calls-bundle row exactly matches `E:\HITL OPS\PLAN.md` §19.2/§19.3/§3.1/§4.1. Diff manually.
2. **Charter + K2 conformance**: `domain_key` stays factual identity; `client_slug` is explicit-authorization-only in all production paths.
3. **Reversibility honesty**: zero DDL claims; doc states it commits to vocabulary, not schema.
4. **Operator-readability**: paraphrase the "What the Bundle Spec contains" intro aloud to Patricia or Ramona — they can explain back what a bundle is and why it matters.
5. **`engagement-bundle` publishing constraint**: doc does NOT normalize direct Pinecone/Drive reads as acceptable production behavior; labels `engagement-bundle` `CURRENT-UNFORMALIZED` and points at RFC-BS-04 for formalization.

---

## Open questions to resolve before authoring begins

- **OQ-1**: Hermes-as-named-row vs Hermes-as-placeholder-row? Default: named.
- **OQ-2**: Stand-alone doc vs Charter §-section addition? Default: stand-alone.
- **OQ-3**: Pre-author the 4 RFC stubs immediately, or wait? Default: wait (preserve discard option).

## Post-authoring action

Write `project_bundle_specification_v0.md` to `~/.claude/projects/e--The-Single-Brain/memory/` + add MEMORY.md index line, so future sessions discover the bundle vocabulary without re-reading the doc.
