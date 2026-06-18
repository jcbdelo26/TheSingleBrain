# Bundle Specification v0 — Review Lessons (jazzy-dolphin-pattern sibling file)

**Date**: 2026-05-17
**Parent plan**: `e:\The Single Brain\PLAN.md` (post-Karpathy 80-line authoring brief)
**Workstream**: knowledge-layer / Bundle Specification
**Purpose**: Preserve the full Changelog provenance from the Bundle Spec v0 review chain (5 review passes total, 42 material findings, 0 rejected, 1 architectural simplification adopted). The parent plan was cut from ~900 lines to ~80 lines per Codex's Karpathy verdict ("for a 150-line Bundle Spec, this should be a 50-80 line authoring brief"); this file holds the review-archaeology so the cut doesn't lose audit trail.

Matches the precedent of `verify-and-provide-clarity-jazzy-dolphin-lessons.md` (lessons from the jazzy-dolphin 7-review-pass engagement).

---

## Review chain summary

| Round | Persona | Findings | All accepted? |
|---|---|---|---|
| **R1** | Senior-engineer | 3 High / 4 Medium / 2 Low | ✅ All 9 |
| **R2** | Security/data-integrity (SKIPPED, Codex usage limit) | — | — |
| **R3** | Ops/SRE | 2 High / 4 Medium / 1 Low | ✅ All 7 |
| **R4** | Ops/SRE deepening | 2 High / 4 Medium / 1 Low | ✅ All 7 |
| **R5** | Ops/SRE final | 2 High / 5 Medium / 1 Low | ✅ All 8 |
| **R2-postloop** | /co-validate security make-up | 2 Critical / 5 High / 2 Medium + 1 simplification | ✅ All 10 |
| **Karpathy-postloop** | /co-validate simplicity audit | 0 numbered findings; structural verdict: cut ~91% (~900 → ~80 lines) | ✅ Applied |

**Total**: 42 material findings + 1 architectural simplification (K2) + 1 structural verdict (Karpathy cut). 0 rejected across all passes.

---

## Sharpest catches (the load-bearing 5)

These are the corrections that meaningfully changed the architectural shape of the Bundle Spec — preserved here because they're load-bearing for any future session that picks up this work.

1. **R1-H2 — Stale Hermes data model**: The v0 appendix treated `call_type` + `hermes_visibility` as new substrate columns on `conference_ledger`. They are DERIVED columns in `vw_conference_ledger_hermes` (a JOIN of `conference_ledger` × `hermes_authorization` × `client_folder_registry`). The Hermes plan §19.2 Q-F resolution defines this. Misreading the source artifact would have produced a Bundle Spec that asked SB to make schema changes Hermes doesn't actually need.

2. **R1-H3 — `domain_key` is factual identity, not CAIO lens**: The v0 appendix conflated "`domain_key` = CAIO category label (lens, strippable)" with "`domain_key` = factual routing identity (substrate, load-bearing)." These are different things. Stripping `domain_key` from Pinecone records would have broken per-client retrieval, DSAR targeting, and access isolation across BOTH real bundles. The lens leak is `sb_category` / domain-enum *categorization labels*, NOT the routing identity itself.

3. **R4-H1 — Dual-WRITE, not just dual-read**: R3's dual-read pattern for RFC-BS-02 (CAIO category-label decoupling) had a silent-leak gap: new records written lens-overlay-only would silently miss legacy CAIO query filters. Required dual-WRITE during transition: new records carry BOTH legacy metadata AND lens-overlay entries; overlay-only writes only begin after named consumer parity ≥99.9% for 14 days. Five-phase cutover window (30d shadow → 14d dual-W+R → 7d deprecation → overlay-only → +90d before legacy reads removed).

4. **R5-H1 — Fail-closed `client_slug` resolution + K2 simplification**: The `organizer_email LIKE CONCAT('%@', domain_key)` JOIN is fragile under shared domains, internal organizer addresses, ambiguous registry entries, and `domain_key` mid-flight updates. Production paths MUST resolve `client_slug` from `hermes_authorization.client_slug` ONLY (the explicit per-conference authorization grant). `client_folder_registry` JOIN fallback is permitted only in shadow/preflight paths that do not query Pinecone or Drive. The K2 simplification (post-loop security) generalizes this: **`client_slug` is an explicit authorization fact everywhere; `domain_key` is factual identity but MUST NOT participate in production authorization resolution.** This subsumes IDN / case-folding / subdomain / Gmail-tag edge cases for production paths.

5. **R5-H2 — Hermes credential isolation from DWD blast radius**: The hard-stop kill switch revokes Drive scope at the SA-IAM layer. SB's current DWD uses `teams@chiefaiofficer.com` with broad `drive` scope shared by WF-11/WF-02 ingestion — revoking that scope would either fail to stop Hermes fast enough OR break production ingestion. Pre-Hermes-graduation gate: Hermes MUST get either (a) dedicated SA with narrowly-scoped `drive.readonly` + restricted DWD subject, OR (b) separate DWD subject revocable without touching WF-11/WF-02. Tested revoke/restore RTO: revoke <30s, restore <2min.

---

## The K2 architectural simplification

The single load-bearing principle that emerged from the post-loop security review:

> **`client_slug` is an explicit authorization fact in all production paths. `domain_key` remains factual identity (used for routing-discovery, audit, DSAR targeting) but MUST NOT participate in production authorization resolution.** Production consumers (Hermes, future RFC-BS-NN agents) resolve `client_slug` from explicit authorization tables (e.g., `hermes_authorization.client_slug`); `client_folder_registry` JOIN fallback is permitted only in shadow/preflight paths that do not query Pinecone or Drive.

This subsumes multiple individual findings (IDN/Unicode/Gmail-tag edge cases, registry mid-flight updates, JOIN ambiguity) by establishing a single architectural rule that makes the fail-closed invariant a *positive contract* rather than a *negative guard*.

---

## Pre-Hermes-graduation gates documented by the Bundle Spec

The Bundle Spec is read-only architecture — it commits to zero schema changes. But the review chain surfaced several gates that live in the Hermes plan (not the Bundle Spec) and MUST be resolved before Hermes Phase-1 graduation:

1. **Hermes plan amendment for fail-closed `client_slug` resolution** + preflight metric `hermes_client_slug_resolution_failures_total` must be 0 for 7 days
2. **Hermes plan amendment for dedicated SA / DWD subject** separately revocable from WF-11/WF-02; tested revoke/restore RTO
3. **Hermes plan amendment for `hermes_authorization` audit-trail integrity**: append-only table, BQ audit-log streaming to immutable storage, daily reconciliation, P1 alert on any direct UPDATE/DELETE
4. **Hermes plan amendment for hard-stop replay authorization contract**: explicit replay entitlement, immutable reason code, per-job fresh authz check, Drive hash recheck, two-party approval for security-driven kills, 24h cool-down

---

## Full Changelog (~400 lines, preserved verbatim from PLAN.md pre-Karpathy)

### Round 1 — Senior-engineer review (`findings-round-1.md`, 3 High / 4 Medium / 2 Low)

**All 9 findings accepted, in whole or in part. None rejected.**

**H1 — Speculative bundles excluded from substrate/lens calculus (ACCEPTED)**:
Section 2 table — speculative rows (ops, governance, raw-substrate, provenance) now have all 6 detail columns set to `(claims deferred)`. Section 3 explicitly restricts the decomposition to real consumers (engagement + council-calls only). New text: "Per R1-H1 fix: speculative rows are placeholders for triggering future spec versions; their substrate-field claims are deferred until a concrete consumer is named." This kills the "3+ bundles" promotion of speculative fields.

**H2 — Hermes row rewritten against §19.2/§19.3 (ACCEPTED, with cascade)**:
Council-calls-bundle row now models Hermes correctly: reads via `vw_conference_ledger_hermes` (not raw `conference_ledger`); `call_type` is DERIVED from `hermes_authorization.allowed_call_type` (not a new column); `hermes_visibility` is DERIVED from `hermes_authorization.allowed_at IS NOT NULL`; `hermes_approvers` is a separate TABLE (not a `client_folder_registry` column); `client_slug` + `domain_key` + `drive_folder_id` are JOINed from `client_folder_registry` (not new columns). The "Lens overlay" column now correctly tags these as **authorization/access-control primitives**, not lens overlays. Cascading fix: Section 4 RFC list dropped the "add `call_type` to `conference_ledger`" follow-up — that's not what Hermes needs. RFC-BS-03 redefined to fire only if a 3rd consumer needs call-type filtering OUTSIDE the Hermes authorization model.

**H3 — `domain_key` correctly classified as factual identity, not CAIO lens (ACCEPTED)**:
Section 3 rewritten to distinguish three categories: (1) factual identity keys (substrate, immutable, `domain_key` BELONGS HERE), (2) factual content (substrate, mutable per-record), (3) per-consumer authorization + categorization primitives (NOT lens overlays — separate Hermes-owned tables or CAIO-owned views). Explicit correction text: "Do not strip `domain_key` from Pinecone — strip CAIO-specific category enums that don't serve any other consumer." Section 4 RFC-BS-02 retitled "CAIO category-label decoupling" with the clarification "strip `sb_category`/domain-enum from `caio-engagements` records; NOT `domain_key`."

**M1 — Canonical bundle payload schemas added for both real consumers (ACCEPTED)**:
New Section 2.5 "Canonical bundle payload schemas (for the 2 real bundles only)". Includes JSON5 payload examples for engagement-bundle/v0 and council-calls/v0, each with `authority_source` (which source wins on conflict) and `entitlement_check` (enforcement gate). Section 8 verification step 3 references these schemas as the persistence point for access-boundary enforceability.

**M2 — Access boundaries reframed as enforceable contracts (ACCEPTED)**:
Section 8 step 3 (was step 4) now requires each real bundle row to name: (a) scoped BQ view, (b) mandatory `client_slug` filter, (c) Drive folder allowlist source, (d) SA IAM role, (e) approver-table source, (f) audit log. Prose labels like "Per-CAIO + per-client" rejected as insufficient. The 2.5 payload schemas encode this via `entitlement_check`.

**M3 — Zero-schema-change claim made honest (ACCEPTED)**:
Section 4 retitled "Candidate follow-up RFCs (NOT pre-approved actions)" with explicit RFC-ID + Surface + Owner + Trigger + Effort + Reversibility + Operator approval columns. Each RFC is a candidate, not a commitment. New text in Section 4: "Bundle Spec commits to zero DDL changes but DOES commit to vocabulary (substrate/lens distinction, 12-factual-identity-keys list). Operators ratifying the Bundle Spec are ratifying the **vocabulary**, not the **schema**. Schema follow-ups are separate review chains." Section 8 step 4 echoes this for verification.

**M4 — Inference-status remodeled as per-claim provenance (ACCEPTED)**:
RFC-BS-01 retitled "Per-claim `inference_status` provenance (NOT a single Pinecone flag)" with explicit text "legacy records default to `unknown`, not `confirmed`, until audited." The original v0 framing of a single `inferred_vs_confirmed` Pinecone metadata flag is rejected as too coarse — the RFC will spec a per-claim/source provenance model with query-policy controls (closes the `include_inferred=true` bypass concern).

**L1 — Freshness SLAs tagged as assumptions or tied to cadence (ACCEPTED)**:
Section 8 step 8 (new) requires each SLA in Section 2 to be tagged either (a) tied to existing workflow cadence (WF-11, WF-Hermes-Poll) or (b) marked as assumption. v0 ships with assumptions tagged honestly. Table cells will be annotated when Bundle Spec is authored.

**L2 — Success criterion replaced (ACCEPTED)**:
Section 8 step 7 (replaces stale "≥2 bundles survive unchanged"): "the engagement-bundle and council-calls-bundle rows are **corrected to match their source contracts**. Speculative rows are demoted to `claims deferred` placeholders. If review finds the real-bundle rows are STILL mismatched after correction, the Bundle Spec has failed and needs re-grounding from primary sources." This removes the perverse incentive to preserve weak rows.

**Rejected: NONE.** All 9 findings were material; none was a style nit or a misread. The Round-1 review produced exactly the kind of substantive correction the loop was designed to extract.

### Round 2 — Security/data-integrity review SKIPPED

Codex hit usage limit (resets at 11:14 PM PKT); the loop's round counter auto-advanced to R3 (ops-SRE) without R2 producing findings. **Operator decision (2026-05-16 ~10:58 PM PKT)**: continue R3-R5 in the loop; run R2 (security) as a separate `/co-validate` pass against the final post-R5 PLAN.md. Security gap noted but deferred — recovered post-loop as Round 2 of `/co-validate` (see below).

### Round 3 — Ops/SRE review (`findings-round-3.md`, 2 High / 4 Medium / 1 Low)

**All 7 findings accepted. None rejected.**

**H1 — RFC operational-readiness fields mandatory before approval (ACCEPTED)**:
Section 4 restructured. Each RFC now has 12 mandatory ops fields: Surface, Owner, Trigger, Effort, Reversibility, **Rollout mode** (feature-flag default-OFF / canary / shadow / big-bang LAST RESORT), **Canary cohort**, **Rollback procedure** (precomputed payload + commands in runbook BEFORE first apply), **Success metrics**, **Alert thresholds**, **Runbook URL**, **Max blast radius**. Each RFC (BS-01/02/03) now has all fields filled. Operator approval is BLOCKED until all fields are non-empty for that specific RFC.

**H2 — Bundle schema pinned to immutable source revision + versioned (ACCEPTED)**:
Section 2.5 amended. Each payload schema now carries: `bundle_schema` (semver), `source_revision` (immutable git SHA + line range for external spec deps — e.g., Hermes plan §19.2 at commit SHA), `producer_min_version` + `consumer_max_version` (drift protection), `compatibility_check_required_before` (Hermes Phase-1 graduation, etc.), `v0_deprecation_window` (30 days after v1). New text: "Contract-test obligation: before Hermes Phase-1 graduation, contract-test MUST diff live Hermes plan §19.2 §19.3 §3.1 §4.1 against this v0 schema. Drift → bump to v0.1 OR refuse graduation." Contract-test lives in `docs/runbooks/bundle-spec-contract-test.md` and runs in WF-Hermes-Poll pre-flight.

**M1 — Per-bundle SLO metrics + alert thresholds (ACCEPTED)**:
New Section 5.1 with a 7-row metrics table (source lag, bundle assembly success, missing fields, authz deny rate, Drive hash mismatch, Pinecone/BQ JOIN mismatch, silent-skip rate). Each metric has a threshold and a named runbook. Metrics emit to Prometheus/GCP Cloud Monitoring.

**M2 — RFC-BS-02 dual-read backwards-compat (ACCEPTED)**:
RFC-BS-02 rewritten with explicit rollout mode = `dual-read`. Now requires: legacy CAIO queries filtering by `sb_category` continue working against legacy records during transition; new records get lens-overlay-only; shadow-mode comparison runs for 30 days before dual-read; 14-day dual-read window; 7-day deprecation-warning before legacy reads removed. Batch limits: ≤50 records per cycle, ≤1 client at a time. Rollback procedure: backfill stripped metadata from overlay table back into Pinecone records (idempotent by record_id).

**M3 — Capacity envelope + kill switch (ACCEPTED)**:
New Section 5.2 with per-client concurrency, global concurrency, retry budget, Drive API query/min cap, Pinecone query/min cap, transcript-read content_hash cache, and kill-switch isolation (`hermes_kill_switch.enabled=true` skips Hermes claim loop WITHOUT touching WF-11/WF-02). Caps grounded in Drive Cloud quota + Pinecone tier + Hermes plan §16 control plane.

**M4 — Atomic artifact-rollback checklist (ACCEPTED)**:
New Section 5.3 — 10-step checklist covering `docs/SingleBrain_Bundle_Specification.md`, lessons, `reports/INDEX.md`, Tracker entries, memory files, `MEMORY.md`, Charter cross-refs, Hermes plan cross-refs, RFC runbooks, contract-test. Includes verification commands (`git log --since=<publish-date> --oneline | grep` + `grep -ri "Bundle Specification"`) to confirm rollback completeness.

**L1 — On-call ergonomics table (ACCEPTED)**:
New Section 5.4 — 6-row alert table with severity (P1/P2), owner, first diagnostic command, expected response time, and escalation path. P1+P2 → `#single-brain-ops-alerts`; P3 informational → `#ops-bundle-info` (no paging).

**Rejected: NONE.** All 7 findings were material. R3 deepened the plan's operational discipline meaningfully.

### Round 4 — Ops/SRE deepening review (`findings-round-4.md`, 2 High / 4 Medium / 1 Low)

**All 7 findings accepted. None rejected.** Note: claudex's skill rotates personas R1=senior-engineer / R2=security / R3-R5=ops-SRE-deepening. Karpathy + product-architect dimensions named in original topic ran as post-loop `/co-validate` passes.

**H1 — RFC-BS-02 dual-WRITE not just dual-read (ACCEPTED)**:
The R3 dual-read pattern had a hole: new records written lens-overlay-only would silently miss legacy CAIO query filters. Now corrected to require dual-WRITE during transition (new records get BOTH legacy `sb_category` metadata AND lens-overlay entries). Overlay-only writes only begin after every named CAIO consumer passes shadow-read parity ≥99.9% over 14 days. Cutover window expanded to 5 phases (30d shadow → 14d dual-write+read → 7d deprecation-warning → overlay-only writes → +90d before legacy reads removed). Approval gate now requires **explicit named list of all CAIO consumers** — cannot transition consumers we don't know about. New P1 alert: `new-record-missing-from-legacy-query != 0` during dual-write phase.

**H2 — Hard-stop kill switch added (ACCEPTED)**:
R3 soft kill switch left in-flight jobs running, which is unsafe for authz bugs / exfiltration / quota storms. Added separate hard-stop mode: marks active `hermes_jobs` as `state='aborted_by_hard_stop'`, revokes claim leases immediately, blocks transcript reads at SA-IAM layer (temporary Drive scope revoke), records aborted job IDs to `hermes_kill_audit` for replay. Soft kill = routine ops, planned downtime. Hard kill = adversarial / contract drift / bleeding-fast scenarios.

**M1 — Contract manifest + CI matrix tests (ACCEPTED)**:
Prose payload-schema is insufficient to prevent producer/consumer skew. Added: machine-readable manifest at `docs/contracts/bundles-manifest.yaml` listing every active `(producer_id, producer_version) × (consumer_id, consumer_version)` pair. CI matrix tests run on every PLAN/Hermes-plan/RFC-implementation change. New schema versions land behind feature flag with explicit min/max version negotiation at handshake.

**M2 — Per-client SLO metrics + alerts (ACCEPTED)**:
Aggregate p95 over 24h hid single-client outages. Added per-client metric labels (`client_slug`) and 4 short-window per-client alerts.

**M3 — Workspace-wide shared quota budget (ACCEPTED)**:
Per-Hermes + per-client caps don't prevent concurrent RFC rollouts from starving production ingestion. Added priority-tiered shared budget table: Drive API / Pinecone / BQ slots all have Priority-1 (WF-11+WF-02 ingestion, inviolable), Priority-2 (CAIO reads), Priority-3 (Hermes, RFC consumers). Each new RFC declares pool + tier + backpressure on 429/5xx + quota-headroom rollout gate.

**M4 — Publish/Withdraw two-phase transaction (ACCEPTED)**:
Section 5.3 rewritten from flat checklist to ordered transaction: single-owner, publish lock, 24h freeze window post-publish, pre/post grep manifests for validation, 4-phase ordered rollback (Phase 1 disables consumers FIRST → Phase 2 reverts canonical docs → Phase 3 removes discovery surfaces → Phase 4 verifies + releases lock).

**L1 — Runbook stubs required at operator-approval gate (ACCEPTED)**:
RFC table's "Runbook URL" field now requires existing file OR explicit stub with: (a) first-diagnostic-command, (b) escalation-contact, (c) one-line rollback command. Placeholder URLs not acceptable for operator approval.

**Rejected: NONE.** R4 sharpened R3's operational discipline rather than introducing new dimensions.

### Round 5 — Final ops/SRE deepening review (`findings-round-5.md`, 2 High / 5 Medium / 1 Low)

**All 8 findings accepted. None rejected.**

**H1 — Fail-closed `client_slug` resolution (ACCEPTED)**:
The `organizer_email LIKE CONCAT('%@', domain_key)` JOIN inherited from Hermes plan §19.2 is fragile under shared domains, internal organizer addresses, ambiguous registry entries, `domain_key` updates mid-flight. Council-calls payload schema now includes fail-closed resolution invariant: prefer explicit `hermes_authorization.client_slug`, fail-closed on zero/multiple matches with bundle assembly abort + P1 alert. New preflight metric `hermes_client_slug_resolution_failures_total` must be 0 for 7d before Hermes Phase-1 graduation.

**H2 — Hermes credential isolation from DWD blast radius (ACCEPTED)**:
The R4 hard-stop kill switch revoked Drive scope at the SA-IAM layer — but Hermes today would share DWD credentials with WF-11/WF-02 (`teams@chiefaiofficer.com` with broad `drive` scope). Pre-graduation prerequisite: Hermes MUST get either dedicated SA with narrowly-scoped `drive.readonly` + restricted DWD subject, OR separate DWD subject revocable without touching WF-11/WF-02. Tested revoke/restore RTO: revoke <30s, restore <2min.

**M1 — Engagement-bundle reality-check correction (ACCEPTED)**:
The engagement-bundle row claimed "REAL" parity with council-calls-bundle, but actually has no scoped read surface, no dedicated SA, no query audit log. Now relabeled `REAL-LEGACY` (implicit legacy workflow, not a production-grade contract). Added RFC-BS-04 — Engagement-bundle formalization.

**M2 — Cross-repo CI for contract manifest (ACCEPTED)**:
Hermes lives in `E:\HITL OPS`, not SB. Cross-repo CI integration: (a) SB-side CI detecting Hermes SHA drift via health endpoint, (b) HITL-OPS-side CI failing if shipped Hermes SHA absent from SB manifest, (c) Hermes Phase-1 graduation BLOCKED when checked-out Hermes SHA absent from `docs/contracts/bundles-manifest.yaml`.

**M3 — Consumer-discovery mechanism for RFC-BS-02 (ACCEPTED)**:
"Named list of CAIO consumers" cannot be vibes-based. Pre-requisite to RFC-BS-02 activation: build a consumer registry from Pinecone + BQ query/audit logs over ≥30-day window. Every credential/workflow/manual path that queried `caio-engagements` with a `sb_category` or domain-enum filter in that window MUST register in `docs/contracts/caio-consumers-registry.yaml`.

**M4 — Metric contract + synthetic canaries (ACCEPTED)**:
Each SLO metric now requires a published contract at `docs/contracts/bundle-slo-metrics.yaml` with: canonical metric name, source query, emitter, cardinality budget, dashboard URL, and **one synthetic canary per real bundle**.

**M5 — Artifact manifest replaces grep-only rollback validation (ACCEPTED)**:
Grep can miss references under alternate names. Section 5.3 amended: pre/post grep manifests replaced with `docs/contracts/bundle-spec-artifact-manifest.yaml` listing exact file paths, SHA-256 hashes at publish time, all reference-pattern aliases to grep for, restore actions, delete actions.

**L1 — Named on-call contacts required at approval gate (ACCEPTED)**:
Role placeholders unreachable in single-operator environment. Before ANY RFC moves from candidate to active: named primary contact, named backup OR explicit operator escalation, contact acknowledgment of responsibility.

**Rejected: NONE.** R5 closed the loop's most surgical gaps.

### Round 2 (post-loop /co-validate) — Security/data-integrity make-up review (2026-05-17)

**All 10 findings accepted. None rejected.** Codex + independent Claude review converged on 7 findings; Codex caught 1 I missed; I caught 3 Codex didn't. The most consequential output is **K2 load-bearing simplification**.

**K2 (LOAD-BEARING simplification) — `client_slug` as explicit authorization fact (ACCEPTED)**:
Section 3 amended with principle block: `client_slug` is an explicit authorization fact in all production paths; `domain_key` remains factual identity (substrate, used for routing-discovery, audit, DSAR) but **MUST NOT participate in production authorization resolution.** Production Hermes resolves `client_slug` from `hermes_authorization.client_slug` ONLY. `client_folder_registry` JOIN fallback is permitted only in shadow/preflight paths that do not query Pinecone or Drive.

**C1 — Replay-path authorization contract (CRITICAL)**: §5.2 hard-kill row amended with explicit replay authz contract (explicit replay entitlement, immutable reason code, per-job fresh authz check, Drive hash recheck, two-party approval for security-driven kills + 24h cool-down, scope-bounded).

**C2 — Supply-chain integrity for cross-repo CI (CRITICAL)**: §2.5 cross-repo CI block amended to require: signed commits/tags via GPG with operator + Hermes-team key allowlist; SLSA-style build provenance attestations; protected branches + CODEOWNERS on `bundles-manifest.yaml`; CI from a trusted ref; cryptographic hash of specific Hermes plan sections embedded in manifest entries; signed deploy metadata.

**C3 — Fail-closed `client_slug` for production-only**: Covered by K2 simplification — production paths resolve from `hermes_authorization.client_slug` only; registry fallback exists only in shadow/preflight paths.

**C4 — `claim_provenance` side-channel defense (HIGH)**: RFC-BS-01 amended: ACL parity-or-stricter with `caio-engagements`; `include_inferred` MUST NOT be caller-controlled; periodic audit fires P2 on "provenance-only reconnaissance" pattern.

**C5 — Dual-write both-paths-equal-ACL (HIGH)**: RFC-BS-02 amended: overlay table MUST have ACL parity (or stricter) with legacy Pinecone metadata; both paths queried through wrappers that inject `client_slug` filter server-side; raw category-only reads against EITHER surface fire P1 alert; security review gate at end of shadow phase.

**C6 — Multi-party / hardware-backed reauth for high-stakes lock release (MEDIUM)**: §5.3 amended: routine ops keep single-owner property; high-stakes paths require EITHER 24h cool-down OR second factor (GPG-signed commit / hardware-backed reauth).

**C7 — Alerting integrity (MEDIUM)**: §5.4 amended: P1 security events emit via SECONDARY out-of-band channel (SMS/email distinct from Slack); P1 alert payloads carry signatures from alerting-workflow deploy-time key; periodic daily delivery+acknowledgement canary.

**K1 — Engagement-bundle NOT published as ratified contract pre-RFC-BS-04 (HIGH)**: Verification item: Bundle Spec MUST NOT publish engagement-bundle as a ratified production contract until RFC-BS-04 is greenlit and active.

**M1 — Pinecone server-side filter enforcement (HIGH)**: Verification item: Pinecone metadata filter is client-side trust; Bundle Spec MUST require either namespace-per-client OR Pinecone query proxy that injects `client_slug` server-side.

**M2 — `hermes_authorization` audit-trail integrity (HIGH)**: Hermes plan amendment (pre-graduation) MUST require: append-only table; BQ audit-log streaming to immutable storage; daily reconciliation; direct UPDATE/DELETE fires P1.

**M3 — `include_inferred` NOT caller-controlled (MEDIUM)**: Production retrieval APIs MUST NOT expose `include_inferred=true` as callable parameter — provenance-inclusion is deployment-time configuration with operator sign-off.

**Rejected: NONE.** The post-loop security review filled the most consequential gap left by the skipped R2: 4 of the 10 findings (C1, C2, K1, M2) would have been hard to derive from ops-SRE-lens reviews alone, and K2 produced a load-bearing architectural simplification.

### Karpathy review (post-loop /co-validate simplicity audit, 2026-05-17)

Codex verdict: *"PLAN.md is no longer a plan. It is the planned doc, four RFC sketches, three runbooks, a security architecture appendix, and a review transcript glued together. For a 150-line Bundle Spec, this should be a 50-80 line authoring brief."*

Structural cuts applied:
- Speculative bundle rows (4) → 2-line footnote
- JSON5 payload schemas → moved into the Bundle Spec doc itself (not the plan to author it)
- Cross-repo CI + supply-chain integrity → moved into Bundle Spec / dedicated contracts doc
- Operational machinery (§5 SLO tables, capacity envelope, kill switches, publish/withdraw, on-call) → 4 named runbook files; plan only lists their existence
- 4 RFCs with 12-field templates → 4-row table; template moved to Bundle Spec
- §3-6 template scaffolding → 5 bullets folded into §1
- §8 13-item verification → 5 items
- §9 5-item miscellany → 1 line (post-authoring memory hygiene)
- This entire Changelog → moved here (lessons file)

**Net cut**: ~900 lines → ~80 lines (~91% reduction). Comparable to the jazzy-dolphin 138 KB → 31 KB (~78%) Karpathy precedent.

**Rejected: NONE.** Operator authorized Codex's depth ("Codex's depth: ~80-line brief — Recommended"). The lessons + cuts both land.

---

## Loop final tally

5 review passes total (4 in-loop + 1 post-loop security make-up + 1 post-loop Karpathy simplicity audit).

- **In-loop (R1+R3+R4+R5)**: 9 High + 17 Medium + 5 Low = 31 findings
- **Post-loop security (R2 make-up)**: 4 Critical + 5 High + 2 Medium + 1 simplification = 12 findings
- **Post-loop Karpathy**: structural cut (~91%)

**Total: 43 material findings + 1 architectural simplification (K2) + 1 structural cut (Karpathy). 0 rejected across all passes.**
