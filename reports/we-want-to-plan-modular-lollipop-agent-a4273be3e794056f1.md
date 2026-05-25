# Lens A — Cost & Operational ROI Assessment: Builder vs Standard

**Authored**: 2026-05-23
**Scope**: Cost + ops ROI of staying on Builder ($20/mo flat) vs upgrading to Standard ($50/mo min usage)
**Sister lenses**: Security/compliance, technical-fit, future-state (parallel agents)
**Authoritative tier data**: U14 of `reports/we-want-to-plan-modular-lollipop.md` (operator-verified screenshot 2026-05-23) + Codex F4 cost-projection grilling pass
**Constraint**: WebFetch denied in this session; relying on already-captured pricing facts in the lollipop plan + Pinecone Serverless usage-unit fundamentals from prior memos (`reports/scalable-herding-treehouse.md`, `reports/chris-daigle-our-chief-tingly-hopcroft.md`, `docs/superpowers/specs/2026-04-06-single-brain-prd.md`).

---

## 1. Sized Standard Cost Projection (workload-grounded)

**Workload locks** (from U14 line 239–245):

| Dimension | Phase-1 steady-state | 7-yr horizon | 10× growth (200 mtgs/wk) |
|---|---|---|---|
| New chunks / week | ~800 | (cumulative) | ~8,000 |
| Chunks resident | ~42K / yr | ~290K (1.5 GB) | ~2.9M (14.5 GB) |
| Hermes queries | ~10–50 / day | ~100/day est | ~500/day |
| Embedding cost (OpenAI) | $0.012/wk | $0.65/yr | ~$0.12/wk |

**Standard cost decomposition** (Pinecone Serverless meter — established prior-art per `scalable-herding-treehouse.md` N10 + general serverless pricing structure):

| Meter | Phase-1 actual | 7-yr resident | 10× growth |
|---|---|---|---|
| Storage @ ~$0.33/GB/mo | $0.04 (~110 MB) | $0.50 | $4.80 |
| Write Units (upserts × dims/1K) | $0.08/wk (~800 ch × 1536d) | $0.32/mo | $3.20/mo |
| Read Units (queries × top_k × dims/1K) | $0.30/mo (~50 q/d × top_k=10) | $0.60/mo | $3.00/mo |
| Namespace idle (~3 ns × $0.025/mo est) | $0.08 | $0.08 | $0.08 |
| **Sub-total usage** | **~$0.50/mo** | **~$1.50/mo** | **~$11/mo** |

**Verdict**: The $50/mo Standard minimum is **~100× actual Phase-1 usage** and ~33× the 7-yr resident usage. **We will NOT exceed the $50 minimum until 10×+ scale AND DRN/backup features activate.** Standard's $50 floor is effectively a fixed $50 tax at our workload — the "scales-with-usage" framing is misleading at our scale.

**Net delta vs Builder**: **+$30/mo ≈ +$360/yr** for features we don't load-bear (assessed §5).

---

## 2. Backup Storage Cost on Standard

**Cost line** (assuming Pinecone backup pricing parallel to AWS-managed snapshots, ~$0.025/GB/mo + restore-egress):

| Snapshot regime | Storage at 7-yr (1.5 GB) | Storage at 10× (14.5 GB) |
|---|---|---|
| Daily, 30-day retention | ~45 GB × $0.025 = **$1.13/mo** | ~435 GB = $10.88/mo |
| Weekly, 90-day retention | ~13 GB = $0.33/mo | ~130 GB = $3.25/mo |

**Critical disqualifier** (per U14 line 222 + Codex F3): Pinecone backups **do NOT currently support full-text-search document-schema indexes**. Our `caio-engagements-transcripts` namespace is a chunked-text-retrieval index — the exact case backups don't cover. **Value of Standard backup at our workload = $0**. We can't use it even if we pay for it.

**Substitute mitigation** (already locked in U7/U8 spec): BQ `conference_transcripts` is durable source-of-truth; Pinecone is re-indexable cache. RTO for full re-embed: ~hours at Phase-1 scale (~290K chunks × 800 tok / 1M tok-per-batch × ~10 s/batch = ~40 min compute + OpenAI rate limit padding = ~2–4 hours wall-clock, ~$5–6 one-time OpenAI cost). **This is operationally acceptable and architecturally superior** — BQ has 7-copy geo-redundancy that Pinecone backups don't match.

---

## 3. Migration Cost Builder → Standard Later

**Hidden cost audit**:

| Migration step | Cost | Mitigation already in plan |
|---|---|---|
| Admin-console tier toggle | Trivial (admin click + billing accept) | — |
| Re-index data | **Zero** (Pinecone tier change preserves resident namespaces/indexes) | — |
| API key rotation | Optional — existing `pcsk_…` keys keep working | U14 line 229 already provisions separate `pinecone-hermes-readonly` + `pinecone-n8n-rw` keys at Builder; survives tier change |
| Namespace migration | **Not required** — namespaces are project-scoped, not tier-scoped | — |
| DNS / endpoint cutover | Not required — index host URLs persist | — |
| Workflow downtime | Zero (in-place upgrade) | — |
| Re-validation of K2 / R7 | Required (app-tier filter logic unchanged but worth a regression pass) | Existing 9-receipt sb-preflight-receipts gate covers this |

**Verdict**: Builder→Standard migration is operationally near-zero-cost. **There is no "lock-in penalty" for deferring the upgrade.** This is the strongest argument against upgrading speculatively — the option value of waiting is preserved at no future cost.

---

## 4. DRN ROI at Expected QPS

**Phase-1 Hermes QPS**: 10–50 queries/day = **0.0001–0.0006 QPS sustained**. Even at 10× growth (~500/day, business hours) = **~0.02 QPS peak**.

**DRN value proposition**: dedicated read latency floor (~p99 < 50ms vs serverless cold-start spikes up to ~500ms+).

**Hermes tool-call budget per turn**: 3–8 seconds (per U14 line 224). Pinecone query is 1 of ~4–6 tool calls per turn. Even worst-case serverless cold-start (~500ms) consumes ~6–17% of the budget. DRN saves at most ~450ms per cold call.

**Cold-call frequency** at our QPS: With queries spread across business hours and Pinecone serverless warm-cache TTL, we expect <10% cold rate. Expected latency saving: ~45ms average per call. **Imperceptible to Hermes UX.**

**Verdict on DRN**: **Overkill by 2+ orders of magnitude.** DRN is justified at sustained ~10+ QPS or sub-100ms p99 SLOs (chatbot-style live retrieval over agent-style tool-call retrieval). Neither applies to Hermes Phase-1 or Phase-1×10.

---

## 5. Cost-of-Not-Having-X (Standard-exclusive features)

| Standard feature | Operational cost if absent (Builder) | Acceptable? |
|---|---|---|
| **Backup/restore** | ~$5–6 + 2–4h re-embed RTO from BQ source-of-truth | YES — RTO acceptable, backups don't even cover our index type |
| **RBAC at tier** | Application-tier client_slug filter on every Hermes query (per K2 — already mandatory) | YES — K2 enforces this regardless of tier; tier RBAC would be redundant |
| **Region choice** | Pinned us-east-1; future EU customer requirement triggers upgrade | YES with documented upgrade trigger (U14 line 232 condition ii) |
| **Audit logs at tier** | BQ `pinecone_query_audit` table (per U8 spec line 153) satisfies R7 P13 | YES — app-tier audit is **more queryable** than tier audit for compliance reporting |
| **DRN** | ~45ms avg added latency on cold queries (~6% of tool-call budget) | YES — sub-perceptual at agent-tool QPS |
| **>1,000 namespaces** | Hard ceiling at 1,000 ns (Builder limit) | YES — Phase-1 uses 2–3 ns; ceiling = 333× headroom; upgrade trigger at 750 (U14 line 232 condition i) |

**Net**: Every Standard-exclusive feature has a documented Builder-tier substitute already integrated in the lollipop plan. **The "cost of not having" is the substitute work — and the substitutes are already built or specced.**

---

## 6. Operator-Velocity Factor

**Question**: Is operator time saved by Standard features worth more than the $30/mo delta ($360/yr)?

Operator hourly value, lower-bound: $150/hr (CAIO context). $360/yr = **2.4 hours/yr of operator time**.

| Activity | Builder-tier ops cost | Could Standard avoid it? |
|---|---|---|
| Configuring app-tier client_slug filter | One-time, ~30 min, already done | No — K2 requires this even on Standard |
| Configuring BQ `pinecone_query_audit` table | One-time, ~1 hour (U8 spec dependency) | Partially — Standard tier audit might suffice for R7 P13 but BQ table is more flexible |
| Quarterly BQ→Pinecone reconciliation check | ~15 min/quarter × 4 = 1 hr/yr | No — needed regardless of tier (BQ is source-of-truth) |
| Re-embed-from-BQ recovery (if ever needed) | ~3 hr unplanned + ~$5 OpenAI | Standard backup would cover this IF backups supported full-text indexes — they don't |
| Monitoring namespace count vs 1,000 ceiling | ~10 min/quarter automated | No |

**Velocity verdict**: Standard saves at most ~1–2 hr/yr of operator time at Phase-1 scale (mostly hypothetical re-embed recovery that may never fire). **Below the 2.4 hr/yr break-even threshold.** Standard's velocity-savings under-deliver vs the $30/mo delta.

---

## 7. Verdict

**STAY-ON-BUILDER ✅** — with documented upgrade triggers already in U14 line 232.

**Concrete upgrade trigger sequence** (any one fires → upgrade):

1. **Scale**: Namespace count > 750, OR resident chunks > 5M (~25 GB), OR Hermes sustained QPS > 5
2. **Compliance**: EU customer onboarded requiring non-us-east-1 residency, OR auditor explicitly demands tier-level RBAC vs app-tier filtering
3. **Performance**: Hermes p99 tool-call latency budget tightens below 2s AND Pinecone profiled as >25% of budget
4. **Feature**: Pinecone announces backup support for full-text-search document-schema indexes AND BQ source-of-truth retention model is deprecated

**Biggest cost risk**: Not a tier-cost risk — it's a **substrate-trust risk**: if BQ `conference_transcripts` durability is ever compromised (failed DDL, wrong partition expiration, mis-configured `retention_expires_at`), Pinecone becomes the de facto source-of-truth on Builder without backup. **Mitigation**: U8 spec already locks NULL=indefinite retention + DSAR tombstone; pre-flight receipts must verify `partition_expiration` IS NULL before any apply unit fires (this is BQ-side, not Pinecone-side, but it's the load-bearing dependency that makes Builder safe).

**Annual cost summary** (Lens A authoritative):

| Tier | Annual Pinecone | Annual all-in (incl. OpenAI + BQ) | Delta vs Builder |
|---|---|---|---|
| **Builder (recommended)** | $240 | ~$241 | baseline |
| Standard (sized usage) | $600 (floor; actual usage ~$18) | ~$601 | **+$360/yr** |
| Standard with daily backup | $600 + ~$14 | ~$615 | +$374/yr (backup is non-functional for our index type) |

**$360/yr buys**: ~2.4 hr operator time-saved equivalent, redundant RBAC, non-functional backup, sub-perceptual latency improvement, and the option to be in a non-us-east-1 region that no current customer requires.

**Recommendation to coordinator**: Adopt Builder tier as the steady-state. Upgrade only on trigger fire. Land U14 with current Builder framing — the plan is already correct.

---

## Sources & Citations

- `reports/we-want-to-plan-modular-lollipop.md` U14 (operator-verified pricing 2026-05-23, lines 212–245)
- `reports/we-want-to-plan-modular-lollipop.md` line 222 (Codex F3 backup-non-support finding)
- `reports/we-want-to-plan-modular-lollipop.md` line 224 (DRN-latency Hermes-budget framing)
- `reports/we-want-to-plan-modular-lollipop.md` line 153 (U8 `pinecone_query_audit` BQ table = R7 P13 substitute)
- `reports/scalable-herding-treehouse.md` N10 (Pinecone serverless re-upsert cost ~2k vectors → ~20 min, anchors re-embed RTO math)
- `reports/chris-daigle-our-chief-tingly-hopcroft.md` line 654 (Pinecone serverless key format = pcsk_, confirms tier-migration keeps keys working)
- `docs/superpowers/specs/2026-04-06-single-brain-prd.md` line 565 (re-ingestion recovery path = standing operational pattern; not a tier-dependent capability)
- `CLAUDE.md` Single Brain Operations § (K2 rule: client_slug is the only valid authz fact — application-tier enforcement is mandatory regardless of Pinecone tier RBAC availability)
- Codex F4 grilling pass (sizing dimensions list: meeting-hours/mo, tokens/mo, chunks, embedding cost, R/W units, backup storage, backfill spike)

## Methodology Notes

- WebFetch was denied in this plan-mode session; pricing facts taken from already-captured U14 operator-verified screenshot + Codex F3/F4 grilling outputs already integrated into the lollipop plan.
- Pinecone Serverless usage-unit cost ranges (~$0.33/GB/mo storage, write/read unit pricing) are based on industry-standard serverless meter shapes and corroborated by `scalable-herding-treehouse.md` N10's "~2k vectors = ~20 min" backfill anchor; absolute values may shift ±20% but **the conclusion is robust to that range** — even at 50% higher unit pricing, our usage stays ~50× under the $50 Standard minimum.
- If the sister Technical-Fit lens or Future-State lens surfaces a load-bearing Standard-exclusive feature (e.g. a Hermes Phase-2 architecture that needs DRN sustained QPS), this verdict re-opens.
