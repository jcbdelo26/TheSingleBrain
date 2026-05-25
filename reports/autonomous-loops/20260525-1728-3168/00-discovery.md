# 00-discovery — Run `20260525-1728-3168`

**Generated**: 2026-05-25 17:28 GMT+8  
**Trigger**: Operator "spawn workers" → `sb-autonomous-loop` invoked  
**Registry**: `reports/loop-candidates.md` — NOT FOUND (first invocation, lazy-create pending)  
**Fallback**: Bounded scan of verbatim-substrate-pivot plan units (`reports/we-want-to-plan-modular-lollipop.md`)

---

## Scan scope

Source: `reports/we-want-to-plan-modular-lollipop.md` — approved 2026-05-24, 16 PR units (U1–U18 minus U13/U15 which are closeout/runbook-only). Latest handoff (`docs/SingleBrain_Handoff_2026_05_25_EOD_U14_Credential_Swap.md`) confirms `/batch` Phase 2 gate is OPEN.

Denylist applied: `PLAN.md`, `CLAUDE.md`, `docs/SingleBrain_Handoff_*.md`, `docs/SingleBrain_Implementation_Plan.md`, `docs/SingleBrain_SOP_Deviations.md`, `docs/SingleBrain_DecisionActionTracker.md`, `docs/SingleBrain_Substrate_Charter_v0.md`, `reports/INDEX.md`, MEMORY path, `.secrets/`, `*credentials*`, `*token*`.

---

## Candidates evaluated (7 surfaced)

### C1 — U14: `reports/pinecone-tier-upgrade-rationale-2026-05-23.md`

**Target**: Author the Pinecone tier decision memo (Builder lock + 6 upgrade triggers + 4-lens synthesis)  
**File allowlist**: `reports/pinecone-tier-upgrade-rationale-2026-05-23.md` (new file)  
**Declared signal**: File exists, contains all 6 upgrade triggers, passes `grep -c "upgrade trigger" file ≥ 6`

| Criterion | Result | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | Single new file in `reports/`; no existing files modified |
| 2. Acceptance signal exists | ✅ | `grep -c "upgrade trigger"` + structural assertion (file exists, non-empty) |
| 3. Decision-free interior | ✅ | Decision locked: STAY-ON-BUILDER with 6 triggers already established in 4-lens synthesis (Lens A content fully exists in `we-want-to-plan-modular-lollipop-agent-a4273be3e794056f1.md`) |
| 4. Operator-gated at boundaries only | ✅ | No mid-flight policy calls needed |

**Verdict**: ✅✅✅✅ — Strong candidate. Content already derived from Lens A; authoring is mechanical assembly.

---

### C2 — U8a: `reports/conference-transcripts-bq-pinecone-schema.md`

**Target**: Author DDL spec + Pinecone namespace + `pinecone_query_audit` table spec  
**File allowlist**: `reports/conference-transcripts-bq-pinecone-schema.md` (new file)  
**Declared signal**: File exists, contains `conference_transcripts` DDL, `caio-engagements-transcripts` namespace spec, `pinecone_query_audit` table spec; `grep -c "CREATE TABLE\|CREATE INDEX\|namespace" file ≥ 3`

| Criterion | Result | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | Single new file in `reports/`; no production state touched |
| 2. Acceptance signal exists | ✅ | Structural grep on DDL presence |
| 3. Decision-free interior | ✅ | Schema columns + partitioning strategy specified in plan §Critical Files; K2 rule locks `client_slug` behavior |
| 4. Operator-gated at boundaries only | ✅ | No mid-flight decisions; schema is prescribed |

**Verdict**: ✅✅✅✅ — Strong candidate. Spec authoring from locked constraints.

---

### C3 — U8b: `reports/pinecone-k2-client-contract.md`

**Target**: Author canonical K2 enforcement helper spec (per plan Q14+Q16)  
**File allowlist**: `reports/pinecone-k2-client-contract.md` (new file)  
**Declared signal**: File exists, contains K2 rule verbatim (`client_slug` is explicit authz), 6 `result_class` outcomes, contract-test fixture reference

| Criterion | Result | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | Single new file in `reports/` |
| 2. Acceptance signal exists | ✅ | `grep "result_class" file` returns ≥6 matches |
| 3. Decision-free interior | ✅ | K2 is a locked rule (CLAUDE.md + ADR-0002); 6 result classes prescribed in plan |
| 4. Operator-gated at boundaries only | ✅ | No mid-flight policy calls |

**Verdict**: ✅✅✅✅ — Strong candidate.

---

### C4 — U7: `reports/wf11-verbatim-ingest-amendment-spec.md`

**Target**: Author WF-11 amendment spec — nodes X1-X7 inject after Node 10, before Node 14  
**File allowlist**: `reports/wf11-verbatim-ingest-amendment-spec.md` (new file)  
**Declared signal**: File exists, contains all 7 amendment nodes (X1-X7), splice points documented, SA-JWT clone-template reference included

| Criterion | Result | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | Single new spec file; does NOT touch live WF-11 — only authors the spec |
| 2. Acceptance signal exists | ✅ | `grep -c "X[1-7]" file ≥ 7` |
| 3. Decision-free interior | ✅ | Splice points locked (after Node 10, before Node 14); two-zone Gemini parser pattern specified |
| 4. Operator-gated at boundaries only | ✅ | Spec authoring only; live apply is a separate gate |

**Verdict**: ✅✅✅✅ — Strong candidate.

---

### C5 — U1: `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md`

**Target**: Author ADR formalizing architectural reversal (Drive is cache, BQ owns verbatim)  
**File allowlist**: `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md` (new file)  
**Declared signal**: File exists, contains ADR template fields (Status/Context/Decision/Consequences), references 180-day TTL

| Criterion | Result | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | Single new file in `docs/adr/` |
| 2. Acceptance signal exists | ✅ | Structural: all 4 required ADR sections present |
| 3. Decision-free interior | ✅ | Decision is locked (approved plan + Codex F5 acceptance); authoring is documentation of a settled decision |
| 4. Operator-gated at boundaries only | ✅ | No policy invention needed |

**Verdict**: ✅✅✅✅ — Strong candidate.

---

### C6 — U3: `docs/SingleBrain_SOP_Deviations.md` (append Deviation #11)

**Target**: Append SOP Deviation #11 — verbatim-substrate reversal of v5 pivot  
**File allowlist**: `docs/SingleBrain_SOP_Deviations.md` (existing file, append only)  
**Declared signal**: `grep "Deviation #11" docs/SingleBrain_SOP_Deviations.md` returns a match

| Criterion | Result | Rationale |
|---|---|---|
| 1. Bounded blast radius | ❌ | `docs/SingleBrain_SOP_Deviations.md` is in the **denylist** (Single Brain spine document) |
| 2. Acceptance signal exists | ✅ | grep match |
| 3. Decision-free interior | ✅ | Format prescribed; content locked |
| 4. Operator-gated at boundaries only | ✅ | No mid-flight decisions |

**Verdict**: ❌ on criterion 1 — DENYLIST HIT. Cannot run via autonomous loop. Requires direct operator/manual session edit.

---

### C7 — U9: `reports/wf-verbatim-backfill-workflow-spec.md`

**Target**: Author continuous backfill workflow spec (clone of `9HBb8qpLat1hdVnL`, TTL-aware, reclaim sub-mode)  
**File allowlist**: `reports/wf-verbatim-backfill-workflow-spec.md` (new file)  
**Declared signal**: File exists, contains reclaim sub-mode design, per-conference `active/verification/reclaim-receipts/` schema reference, failed-extraction quarantine spec

| Criterion | Result | Rationale |
|---|---|---|
| 1. Bounded blast radius | ✅ | Single new file in `reports/`; no production state touched |
| 2. Acceptance signal exists | ✅ | `grep "reclaim\|quarantine\|TTL" file` returns ≥3 matches |
| 3. Decision-free interior | ⚠️ | Multi-factor priority ordering (which meetings backfill first) may require a judgment call not fully resolved in the plan |
| 4. Operator-gated at boundaries only | ✅ | Spec only; no live system touches |

**Verdict**: ⚠️ on criterion 3 — partial. Viable if sub-agents confirm priority ordering is derivable from plan constraints; flagged for G1 review.

---

## Top 5 for G1 (sorted by criterion score + unblock radius)

1. **C2 — U8a** (conference-transcripts schema): Unblocks U9 + U7 apply; foundational substrate spec
2. **C3 — U8b** (K2 contract): Unblocks U11b CI fixture; security-critical
3. **C1 — U14** (Pinecone tier memo): Self-contained; content 90% exists in Lens A
4. **C4 — U7** (WF-11 amendment spec): Unblocks WF-11 live apply
5. **C5 — U1** (ADR-0002): Governance anchor; unblocks U2/U3 ratification chain

**C6** (U3): ❌ denylist — excluded from G1.  
**C7** (U9): ⚠️ criterion 3 partial — listed in discovery but not surfaced in top 5.
