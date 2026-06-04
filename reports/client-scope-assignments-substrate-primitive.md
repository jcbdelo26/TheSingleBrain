# client_scope_assignments — Substrate Primitive Specification

**Slug**: `client-scope-assignments-substrate-primitive`
**Authored**: 2026-05-24
**Author**: Claude (Opus 4.7) under tier-merge runbook PR-2 dispatch
**Type**: substrate-primitive-spec
**Plan source**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) § U16 (canonical plan, SHA `5a09548`)
**Status**: draft — pending PR-2 review
**ADR linkage**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) Consequences §3 (bridge-column decommission gate) — this primitive is the authoritative source the bridge column will eventually decommission against

---

## Purpose

`high-bee-492616-f4.single_brain_audit.client_scope_assignments` is the canonical substrate table for the K2 authorization fact (`client_slug`). It separates **identity** (`conference_id` → `client_slug` resolution) from **content** (`conference_transcripts.text` chunks) from **interpretation** (`lens_decisions` future Wave-2.5 primitive).

**BQ identifier discipline (2026-06-02 drift correction)**: `caio-engagements` is a Pinecone namespace, not a GCP project or BigQuery dataset. U16's BigQuery substrate table lives in project `high-bee-492616-f4`, dataset `single_brain_audit`. Pinecone namespace references remain `caio-engagements` / `caio-engagements-transcripts` where explicitly identified as Pinecone.

Per memory `feedback_client_slug_explicit_authz_K2.md` (K2 rule): `client_slug` is the only valid authz fact. `domain_key` is identity-not-authz; participant email domains do not authorize. The K2 rule was repeatedly mis-applied in pre-2026-05 substrate work — placing `client_slug` directly on `conference_transcripts` (Codex Architecture lens BLOCKER #3 during the 5-Lens execution-tree review) conflates authorization identity with interpretive classification. The resolution: lift the K2 authz fact to a dedicated substrate primitive.

---

## Schema (BQ DDL)

```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.client_scope_assignments` (
  -- Identity
  assignment_id         STRING    NOT NULL,            -- UUID, primary key
  conference_id         STRING    NOT NULL,            -- FK-style reference to conference_ledger + conference_transcripts
  client_slug           STRING    NOT NULL,            -- the K2 authz fact

  -- Provenance
  assignment_source     STRING    NOT NULL,            -- enum: 'auto_organizer_domain' | 'manual_operator' | 'hermes_authorization'
  assignment_basis      STRING,                        -- legal/contractual citation; counsel-state-C `legal_basis_documented` requirement
  assigned_at           TIMESTAMP NOT NULL,
  assigned_by           STRING    NOT NULL,            -- operator email or 'system_auto'

  -- Lifecycle
  deleted_at            TIMESTAMP,                     -- DSAR tombstone; cascades to all conference_transcripts chunks per R7 P11
  supersedes_assignment_id STRING,                     -- audit chain for re-classifications

  -- Residency override columns (absorbed from U17 per 5-Lens BLOCKER #3 restructure)
  residency_override_status STRING,                    -- enum: NULL | 'operator_flagged_non_us' | 'operator_attested_all_us'
  residency_override_by     STRING,                    -- operator email who set the override
  residency_override_at     TIMESTAMP,                 -- when override was applied
  residency_override_reason STRING                     -- free-text rationale; surfaces in audit + Slack quarantine messages
)
PARTITION BY DATE(assigned_at)
CLUSTER BY client_slug, conference_id;
```

**Partitioning rationale**: `PARTITION BY DATE(assigned_at)` matches the U8a `conference_transcripts` partitioning idiom (event time, not ingest time would invert the relationship — `assigned_at` IS the event time for assignments). Callers query "what is the current K2 assignment for conference X" by `conference_id` + `client_slug` filter; partition pruning is secondary to clustering for this workload.

**Clustering rationale**: `CLUSTER BY client_slug, conference_id` mirrors U8a's `(client_slug, conference_id)` clustering. Callers most often arrive with a `client_slug` (via Hermes auth chain) and want all conferences for that slug; clustering by client first optimizes the dominant query pattern.

**No `DEFAULT NULL` clauses**: per CLAUDE.md L101 BQ ALTER ADD COLUMN gotcha — `DEFAULT NULL` returns HTTP 400 on ALTER. Nullable columns implicitly default to NULL; explicit `DEFAULT NULL` is forbidden in BQ DDL. This applies to both initial CREATE and any future ALTER ADD COLUMN.

---

## Field semantics

### Identity fields

- **`assignment_id`** (PK): UUID v4. Generated at insert time by the producing workflow (WF-11 X4-equivalent for auto-classified; operator slash command for manual-operator). Never modified after insert. Audit-stable across re-classifications via `supersedes_assignment_id` chain.

- **`conference_id`**: matches `conference_ledger.conference_id` (existing Layer-2 v1 primary key) AND `conference_transcripts.conference_id` (Unit U8a foreign-key-style reference). MULTIPLE assignments may exist per conference (re-classification, multi-client overlap), so this is NOT a unique key — combined with `deleted_at IS NULL` AND `supersedes_assignment_id IS NULL` to find the active assignment.

- **`client_slug`**: the K2 authz fact. Matches `client_folder_registry.client_slug` enum. Examples (anonymized): `acme_corp`, `globex_inc`, `wayne_enterprises`. Lowercase + underscore + alphanumeric only. Application tier validates against `client_folder_registry` membership before insert.

### Provenance fields

- **`assignment_source`** ∈ enum:
  - **`auto_organizer_domain`** — WF-11 inferred from meeting organizer's email domain matching a `client_folder_registry.domain_alias` entry. Lowest-trust source; counsel-state-C may require operator-attestation for high-stakes meetings.
  - **`manual_operator`** — operator set via Slack slash command (`/sb-assign-client <conference_id> <client_slug> <reason>`). Mid-trust; operator is named in `assigned_by`.
  - **`hermes_authorization`** — derived from explicit `hermes_authorization.client_slug` grant for the conference. Highest-trust; bypasses domain-inference logic.

- **`assignment_basis`**: NULLABLE in default operation. Populated when counsel-state-C (per Unit U17) requires per-assignment legal basis documentation. Example values:
  - `"MSA section 3.2 — client retention bucket: standard"`
  - `"NDA executed 2026-02-14; retention: counsel-approved indefinite for class B engagements"`
  - `"counsel-approved per Decision-Action Tracker entry #N"`

- **`assigned_at`**: insert-time timestamp. UTC. Used for `PARTITION BY DATE(assigned_at)`.

- **`assigned_by`**: operator email if `assignment_source` ∈ {`manual_operator`, `hermes_authorization`}; literal `system_auto` if `assignment_source = auto_organizer_domain`.

### Lifecycle fields

- **`deleted_at`**: NULLABLE; default NULL (active). Set via DSAR fulfillment per R7 P10 — soft-delete tombstone. When non-NULL, the assignment is INACTIVE and Hermes/U8b helper module MUST exclude rows where `deleted_at IS NOT NULL` from all reads. Cascades per R7 P11: tombstoning an assignment AT `conference_id=X` tombstones ALL `conference_transcripts.text` chunks for the same `conference_id` (DSAR utterance-scope retention parity).

- **`supersedes_assignment_id`**: NULLABLE. When a re-classification fires (e.g., operator overrides an `auto_organizer_domain` assignment with a `manual_operator` correction), the new row points to the prior `assignment_id`. Audit-trail readers reconstruct re-classification chains via this FK. The original row's `deleted_at` is NOT set on re-classification — both rows remain queryable; only the latest non-superseded non-deleted row is the active assignment.

### Residency-override fields (absorbed from Unit U17 per 5-Lens BLOCKER #3)

Per [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) §U16 Restructure note: original Unit U17 introduced these columns; 5-Lens BLOCKER #3 surfaced the hidden cross-PR dependency (U17 couldn't merge without U16, and U16 couldn't define a complete table without U17's columns). Resolution: U16 owns ALL columns including residency-override; U17 owns the *semantics* (classification + counsel-state-machine).

- **`residency_override_status`** ∈ enum:
  - **`NULL`** (default) — auto-classified by domain only (counsel-defensible "best-effort under available operator knowledge")
  - **`'operator_flagged_non_us'`** — forced into deferred-set quarantine. Affects U9 backfill workflow (gates backfill until counsel-state-A sign-off OR operator un-flag) + U8b `pinecone_k2_client` helper (returns `result_class=denied_residency_deferral`).
  - **`'operator_attested_all_us'`** — operator has attested all attendees are US-resident despite domain ambiguity. Conference is eligible for US-classified path; bypasses domain-inference deferral.

- **`residency_override_by`**: NULLABLE. Operator email who set the override. Populated only when `residency_override_status` is non-NULL.

- **`residency_override_at`**: NULLABLE. UTC timestamp of override application. Populated only when `residency_override_status` is non-NULL.

- **`residency_override_reason`**: NULLABLE. Free-text rationale (~280 char target for Slack-card surfacing). Populated only when `residency_override_status` is non-NULL.

---

## Consumer contracts

### Unit U8b `pinecone_k2_client` helper (canonical consumer)

Every Pinecone read goes through `pinecone_k2_client.query(caller_client_slug, pinecone_params)`. Internal flow:

1. **Resolve assignment**: `SELECT assignment_id, client_slug, deleted_at, residency_override_status, assignment_basis FROM client_scope_assignments WHERE conference_id IN (<pinecone-returned-conference-ids>) AND deleted_at IS NULL AND supersedes_assignment_id IS NULL` — fetches active assignments for the candidate result set.
2. **Filter by caller's `client_slug`**: keep only rows where `caller_client_slug == client_scope_assignments.client_slug`. Mismatches → `result_class=denied_authz_mismatch`.
3. **Residency check**: if `residency_override_status = 'operator_flagged_non_us'` AND no counsel-state-A sign-off on `assignment_basis` → `result_class=denied_residency_deferral`. Filter out.
4. **Counsel-state check**: if `assignment_basis` indicates counsel-state-C pending (e.g., regex matches `counsel-review-pending` substring) → `result_class=denied_counsel_pending`. Filter out.
5. **Return**: **denied paths** (`denied_authz_mismatch` / `denied_residency_deferral` / `denied_counsel_pending` / `invalid_slug` / `bypass_attempt`) return empty caller-result array (information-hiding per Unit U8b spec); **authorized paths** (`lookup_success`) return U8b-hydrated records per Path α BQ-hydration. In all cases, write full-fidelity audit row to `pinecone_query_audit` with `result_class` field set. (Codex /claudex:review PR-2 MEDIUM #7 fix — earlier draft incorrectly implied all returns are empty.)

### Hermes citation contract (Unit U10)

Hermes citation anchoring DOES NOT query `client_scope_assignments` directly. It calls `pinecone_k2_client` (Unit U8b) which performs the lookup. This preserves a single Seam — every authz resolution goes through one helper, drift-detectable via CI contract-test (Unit U18 `.github/workflows/k2-contract-test.yml`).

### Operator dashboard (Unit U18)

The operator dashboard surfaces `residency_override_status` events: `SELECT conference_id, residency_override_status, residency_override_by, residency_override_at, residency_override_reason FROM client_scope_assignments WHERE residency_override_status IS NOT NULL ORDER BY residency_override_at DESC LIMIT 100`. Anomaly threshold per Unit U18: > 5/day `operator_flagged_non_us` events → P1 Slack alert (operator may be over-flagging or external dispute pattern surfacing).

### `conference_transcripts.client_slug` bridge cache (denormalized)

The `client_slug` column on `conference_transcripts` (Unit U8a) is a bridge cache for query-time JOIN avoidance — high-traffic Pinecone-read paths benefit from inlined `client_slug` in Pinecone's `metadata` field (per Path α post-/claudex:review confidentiality framing, the only `client_slug`-shaped metadata Pinecone holds; verbatim text hydrates from BQ). The bridge is NOT authoritative; `client_scope_assignments` is. Decommission criteria (4 AND-ed conditions) per ADR-0002 Consequences §3.

---

## DSAR contract

When a DSAR fires for a participant:

1. **Identify affected conferences**: `SELECT DISTINCT conference_id FROM conference_ledger WHERE <participant_filter>` (joins on `participant_emails` ARRAY).
2. **Identify affected assignments**: `SELECT assignment_id FROM client_scope_assignments WHERE conference_id IN (<affected_conf_ids>) AND deleted_at IS NULL`.
3. **Soft-delete assignments**: `UPDATE client_scope_assignments SET deleted_at = CURRENT_TIMESTAMP() WHERE assignment_id IN (<assignment_ids>)` — 30-day SLO per Unit U5 R7 P10.
4. **Cascade to transcripts** (R7 P11): `UPDATE conference_transcripts SET deleted_at = CURRENT_TIMESTAMP() WHERE conference_id IN (<affected_conf_ids>) AND deleted_at IS NULL`. Atomic with step 3 via BQ MERGE statement.
5. **Cascade to Pinecone** (R7 P11): `pinecone_k2_client.delete(filter={"conference_id": {"$in": <affected_conf_ids>}})`. The helper module's delete-path verifies the affected rows in BQ have `deleted_at IS NOT NULL` before firing Pinecone delete — prevents accidental purge if step 3/4 failed.
6. **Audit receipt**: write to `pinecone_query_audit` with `event_type=dsar_cascade_fire`, `requester_email`, `affected_conf_count`, `latency_ms`.

**Content-hash legal hold**: even after soft-delete, `client_scope_assignments.deleted_at IS NOT NULL` rows are NOT physically purged until counsel-issued legal-hold release. Counsel's policy on `client_folder_registry.legal_hold_until DATE` field governs physical-purge timing (separate operator-action workflow outside this spec).

---

## K2 enforcement audit trail

Every read path that touches `client_scope_assignments` writes to `pinecone_query_audit` (per Unit U8a):

| Audit event | Fired by | Captures |
|---|---|---|
| `lookup_success` | `pinecone_k2_client` query path | requester, conference_ids, returned_assignment_ids, latency_ms |
| `denied_authz_mismatch` | helper | requester, caller_client_slug, resolved_client_slug, conference_id |
| `denied_residency_deferral` | helper | requester, conference_id, residency_override_status, override_reason |
| `denied_counsel_pending` | helper | requester, conference_id, assignment_basis substring |
| `bypass_attempt` | helper | requester, attempted_call_shape (no client_slug filter) |
| `residency_override_set` | operator slash command | operator_email, conference_id, status, reason |
| `dsar_cascade_fire` | DSAR processor | requester_email, affected_conf_count, latency_ms |

Operator dashboard (Unit U18) surfaces aggregate counts + per-event drill-down.

---

## Apply prerequisites

Before U16-apply fires:

1. **G-B Layer-2 v1 complete**: ✅ COMPLETE 2026-05-24 per `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` (8/8 PASS) — was the external blocker
2. **PR-2 specs merged**: this spec (U16) + Unit U8a + Unit U8b all landed on `feature/wf-11-meet-recording-sync`
3. **Counsel deferred-release gate state**: per Unit U17 state machine. Note: U16 DDL itself does NOT release deferred conferences; it only creates the substrate primitive. Release gate applies to data writes, not schema creation.
4. **Apply plan binds Path α confidentiality decision**: per ADR-0002 §"Why Pinecone metadata.text is a defense-in-depth gap" — apply plan must select α (BQ-hydration recommended), β (per-client encryption), or γ (status-quo + residual-risk doc). U16 schema does NOT change between α and β; γ is the only variant that affects U16 (status-quo means `client_slug` could remain in Pinecone metadata, no change).
5. **Sandbox dry-run**: U16-apply's BQ DDL applied to a sandbox dataset first via SA-JWT one-shot pattern (per `feedback_sa_jwt_oneshot_workflow_pattern.md`). Receipt: `active/verification/u16-apply-dryrun-<date>.json`.
6. **`sb-preflight-receipts`** with fixture `active/verification/fixtures/verbatim-pivot-seed.json` (Unit U11a) — PASS verdict.

---

## Current live apply path (2026-06-02 authz-table blocker)

Latest evidence: `active/verification/authz-table-presence-readonly-2026-06-02-222857.json` confirms live BigQuery still returns NOT_FOUND for `high-bee-492616-f4.single_brain_audit.client_scope_assignments` while `conference_ledger` is reachable in the same read-only shell. This confirms the handoff blocker remains live; it does not authorize DDL, DML, A4 fire, Hermes production retrieval, or a historical `client_slug` write proof.

### U16 apply sequence

1. Re-read `docs/SingleBrain_Handoff_2026_06_02_bq_auth_authz_table_alignment.md`, Tracker row #21, Tracker row #28, this spec, `reports/pinecone-k2-client-contract.md`, and `reports/hermes-citation-surface-migration-spec.md`.
2. Re-confirm live absence with read-only `bq show` for `client_scope_assignments` and a control `bq show` for `conference_ledger`; append a fresh receipt if the prior receipt is stale for the apply window.
3. Run the DDL against a sandbox dataset first. Acceptance: BigQuery accepts the exact schema, `PARTITION BY DATE(assigned_at)`, and `CLUSTER BY client_slug, conference_id`; no production table is created by this step.
4. Run the U16 production-mutation gate before apply: fresh `sb-preflight-receipts`, R1 code/schema mechanics review, R2 `co-validate` staff-engineer review, and an R3 concrete payload review for the SA-JWT/n8n one-shot apply payload. If any review or receipt blocks, stop.
5. Apply only the `client_scope_assignments` DDL to `high-bee-492616-f4.single_brain_audit`. Do not bundle `hermes_authorization`, resolver tables, populate-pass DML, Pinecone metadata writes, A4 workflow changes, or Hermes production reads.
6. Emit an apply-result receipt under `active/verification/u16-client-scope-assignments-apply-result-<date>.json` with operator authorization, workflow ID/execution ID if n8n was used, BigQuery job ID, final `bq show` schema, partition/clustering proof, row count, and explicit no-DML/no-Pinecone/no-Hermes statements.
7. Only after the apply-result receipt is PASS may the historical `client_slug` no-write preview be rerun to compute assignment-derived skip buckets.

### Stop lines

- `hermes_authorization` remains HITL OPS apply-owner/TBD for dataset placement, IAM boundary, retention, and ownership. `single_brain_audit` is a candidate, not a silent decision.
- A U16 DDL apply does not authorize historical `client_slug` population. The write-authorized proof still requires a separate operator authorization after a PASS no-write preview.
- A U16 DDL apply does not make A4 or Hermes Phase 1 green. The gate sequence remains: canonical authz tables exist -> no-write populate-pass PASS/disposition -> explicit write/fire authorization -> A4/Hermes gate re-evaluation.

---

## E2E test recipe

Per [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) §"End-to-End Test Recipe":

This unit is **spec-only** — apply is post-merge in a separate plan. The spec-side e2e is:

1. **Cross-reference lint** (mandatory): grep U8a + U8b + U10 + U17 specs to verify they cite `client_scope_assignments` with consistent column names + lookup semantics; grep ADR-0002 Consequences §3 to verify bridge-column decommission criteria reference this primitive.
2. **Markdown lint**: well-formed YAML frontmatter if present; no broken internal links.
3. **`co-validate` on the diff**: Codex staff-engineer review of the new spec content per `/co-validate` skill.
4. **DDL syntax validation**: run the `CREATE TABLE` statement against a BigQuery sandbox via SA-JWT helper workflow (clone of `9HBb8qpLat1hdVnL` per the canonical pattern); confirm BQ accepts the DDL without error. NOT a streaming-insert test; just DDL syntax. Receipt: `active/verification/u16-spec-ddl-syntax-validation-<date>.json`.

Skip *runtime* writes/reads — those happen post-apply.

---

## Wave 3 collision strategy

Per Charter §9.2, Wave 3 lens-lift plans to move `client_slug` OUT of `conference_transcripts` substrate into `lens_decisions` (lens). This primitive (`client_scope_assignments`) is the **substrate destination** for the K2 authz fact during Wave 3 — `client_scope_assignments.client_slug` is the canonical post-Wave-3 home. The `conference_transcripts.client_slug` bridge column decommissions per ADR-0002 Consequences §3 four-condition gate.

`lens_decisions` (Wave-2.5 Charter §10.14) will carry interpretive classification (e.g., `meeting_type`, `topical_classification`) NOT authorization. The K2 rule's distinction (authz vs identity vs interpretation) is preserved: identity in `conference_ledger.participant_emails`; authz in `client_scope_assignments.client_slug`; interpretation in `lens_decisions.lens_value`.

---

## Cross-references

- **Plan**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) §U16 (SHA `5a09548`)
- **ADR**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) Consequences §3 (bridge-column decommission gate)
- **K2 rule memory**: `feedback_client_slug_explicit_authz_K2.md`
- **U8a schema** (forward-ref, sibling PR-2 commit): `conference-transcripts-bq-pinecone-schema.md`
- **U8b helper contract** (forward-ref, sibling PR-2 commit): `pinecone-k2-client-contract.md`
- **U17 affirmative-US classification** (forward-ref, PR-3): `affirmative-us-classification-counsel-gate.md`
- **U18 ops runbook** (forward-ref, PR-3): `operator-on-call-degraded-mode-recovery-runbook.md`
- **CLAUDE.md L101**: BQ ALTER ADD COLUMN DEFAULT NULL gotcha (informs all DDL in this spec — no `DEFAULT NULL` clauses)
