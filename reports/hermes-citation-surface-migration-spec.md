# Hermes Citation Surface Migration — Specification

**Slug**: `hermes-citation-surface-migration-spec`
**Authored**: 2026-05-24
**Author**: Claude (Opus 4.7) under tier-merge runbook PR-2 dispatch
**Type**: cross-repo-contract-spec (consumed by `E:\HITL OPS`)
**Plan source**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) § U10 (canonical plan, SHA `5a09548`)
**Status**: draft — pending PR-2 review
**ADR linkage**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) Consequences §4 (Drive citation IDs migrate via resolver, not silent break)

---

## Purpose

This spec is the canonical contract for Hermes's transition from Drive-SA-JWT citation anchoring to BQ + Pinecone substrate-anchored citation. The spec lives in Single Brain (substrate authority) and is consumed by `E:\HITL OPS\PLAN.md:259` (Hermes implementation).

Drive's per-meeting 180-day TTL (per `docs/SingleBrain_Admin_Data_Handling_Guide.md:202`) makes Drive-as-citation-source fail silently per-meeting on the 180-day anniversary. Substrate-anchored citation eliminates the per-meeting silent failure mode.

---

## What Hermes drops

Per `E:\HITL OPS\PLAN.md:259` modification:

- **SA-JWT Drive `files.get(alt=media)` from citation anchoring**: deprecated.
- **Drive-URL-based citation IDs in new proposals**: deprecated for new proposals (Phase β onward). Existing audit records carrying Drive URLs remain readable via the resolver.
- **Drive bytes hash-check**: replaced by BQ `content_hash` comparison.

---

## What Hermes adds

- **U8b `pinecone_k2_client` helper invocation**: every Pinecone read goes through the helper (per Path α — Pinecone returns chunk_ids + minimal metadata; helper hydrates `text` from BQ post-K2-authz).
- **BQ `conference_transcripts.content_hash` hash-check**: citation validator hashes the BQ-hydrated chunk text and compares against the substrate-stored `content_hash`. Mismatch → render `[citation hash mismatch: <chunk_id> — possible substrate corruption]` and escalate to operator queue.
- **`hermes_authorization.client_slug` column**: existing `hermes_authorization` table per HITL OPS planned DDL adds `client_slug STRING NOT NULL` column (per memory `feedback_client_slug_explicit_authz_K2.md`). Hermes auth chain resolves caller's `client_slug` from this column; passes to `pinecone_k2_client` invocation.
- **Citation-identity resolver layer**: `hermes_citation_resolver_map` BQ table (described below).
- **R7 P9-P13 runtime checks**: before any verbatim retrieval surface, Hermes verifies `participant_consent_map` presence, `deleted_at IS NULL`, `vw_conference_ledger_hermes` filter integrity. Per Unit U5.
- **Slack-card `evidence_quote` ≤200-char enforcement**: central truncation in the resolver layer, NOT in the Slack-card rendering tier. Prevents drift between truncation logic across consumer surfaces.

**BQ identifier discipline (2026-06-02 drift correction)**: `caio-engagements` is a Pinecone namespace, not a BigQuery project. Single Brain-owned base tables use `high-bee-492616-f4.single_brain_audit.<table>`. Hermes authorization and resolver-map tables are apply-owner/TBD for final dataset placement; `high-bee-492616-f4.single_brain_audit` is the candidate, but the apply-owner must confirm IAM, retention, and ownership before DDL fires.

---

## Citation-identity resolver layer (the load-bearing addition per Codex F7)

The breaking surface in Hermes migration is **citation identity**, not just surface. Pre-existing Hermes proposals, audit records, and Slack-card payloads carry Drive-backed citation IDs (Drive URLs, paragraph anchors, meeting folder IDs). When the surface migrates, those identities must continue to resolve OR be explicitly tombstoned.

### Resolver responsibilities

- **Input**: legacy Drive-backed citation ID (URL + paragraph anchor) OR new chunk_id format (`<conf_id>_<chunk_seq:04d>`)
- **Output**: canonical `chunk_id` if resolvable; explicit `tombstone:<reason>` if not
- **Tombstone reasons**:
  - `drive_doc_deleted` — Drive Doc has TTL'd (180-day rolling)
  - `migration_pending` — BQ row not yet backfilled by Unit U9 reclaim
  - `acl_denied` — K2 `client_slug` mismatch on resolution
  - `participant_declined_redaction` — Apr-2026 in-meeting consent decline propagated; R7 P9 redaction applies
  - `source_pre_dates_verbatim_substrate` — Krez Phase 1 records (4 records, conf `53dd312108056fb1`) per ADR-0002 Consequences §6
  - `reversal_in_progress` — SOP Deviation #11 reversal-path Phase 1 read-deny mode active

### Resolver storage: `hermes_citation_resolver_map` BQ table

```sql
CREATE TABLE `<RESOLVER_PROJECT>.<RESOLVER_DATASET>.hermes_citation_resolver_map` (
  -- Identity
  resolution_id         STRING    NOT NULL,            -- UUID
  legacy_drive_url      STRING,                        -- the Drive URL Hermes audit records cite
  legacy_paragraph_anchor STRING,                      -- the paragraph anchor (Drive Doc heading IDs)
  resolved_chunk_id     STRING,                        -- the post-migration chunk_id; NULL if tombstoned

  -- Tombstone
  tombstone_reason      STRING,                        -- enum per "Tombstone reasons" above; NULL if resolved
  tombstone_at          TIMESTAMP,                     -- when tombstone was written

  -- Provenance
  resolved_at           TIMESTAMP NOT NULL,            -- when the resolution was computed
  last_validated_at     TIMESTAMP,                     -- last time the resolution was confirmed against current substrate state
  source_workflow       STRING    NOT NULL,            -- which workflow wrote this row (e.g., 'WF-Verbatim-Reclaim-Historical-batch_2026_06_01')

  -- Migration metadata
  migration_phase       STRING    NOT NULL             -- enum: 'alpha' | 'beta' | 'gamma'
)
PARTITION BY DATE(resolved_at)
CLUSTER BY legacy_drive_url, resolved_chunk_id;
```

Maintained by U9 backfill workflow (per U9 §"Historical Reclaim sub-mode" S4): as each meeting ingests, the resolver-map gets populated with legacy_drive_url → resolved_chunk_id mappings.

### Migration cutover order (α → β → γ phases)

**Phase α (dual-write)**:
- Resolver returns BOTH old and new IDs
- New Hermes proposals cite Drive URL as primary; chunk_id as audit trail
- Existing audit records read both forms; rendering uses Drive URL (existing pattern)
- Cutover gate to β: backfill coverage ≥ 80% of historical meetings indexed per the Drive-coverage-weighted metric below

**Phase β (chunk_id primary)**:
- Resolver returns chunk_id primarily, Drive URL secondary
- New Hermes proposals use chunk_id as primary citation
- Existing audit records still readable via resolver
- Cutover gate to γ: backfill coverage = 100% OR explicit operator attestation that residual gap is acceptable

**Phase γ (chunk_id only)**:
- Resolver returns ONLY chunk_id or tombstone
- Drive URLs deprecated in new proposals
- Existing audit records readable via resolver (Drive URL → chunk_id translation)
- Drive SA-JWT integration fully retired from Hermes

### α→β cutover metric (Drive-coverage-weighted, materialized-denominator)

Per `/grill-with-docs` Q13 resolution + Codex /claudex:review PR-2 HIGH #5 fix (2026-05-24).

**Codex /claudex:review correction**: an earlier draft computed the denominator with moving `CURRENT_DATE() - 180 DAY`. This had three load-bearing flaws: (a) coverage could climb because the denominator shrinks (old Drive Docs TTL out), not because backfill succeeded; (b) denominator = 0 case undefined; (c) numerator > denominator case undefined (backfill ingested a conf whose Drive Doc TTL'd between backfill start and now). Corrected with materialized denominator cohort + clamped ratios + explicit edge-case behavior.

**Materialized denominator cohort**: at U9 backfill start, snapshot the eligible conferences into a stable BQ table:

```sql
CREATE TABLE `<RESOLVER_PROJECT>.<RESOLVER_DATASET>.hermes_citation_cutover_baseline` (
  baseline_id           STRING    NOT NULL,
  baseline_at           TIMESTAMP NOT NULL,        -- moment of snapshot
  conference_id         STRING    NOT NULL,
  meeting_date          DATE      NOT NULL,
  drive_extant_at_baseline BOOL   NOT NULL,        -- TRUE if Drive Doc was still reachable at baseline_at
  recording_file_id     STRING,
  cohort_membership     STRING    NOT NULL         -- enum: 'p1_drive_extant_at_baseline' | 'p2_drive_already_ttld_at_baseline' | 'p3_no_recording_file_id'
)
PARTITION BY DATE(baseline_at)
CLUSTER BY conference_id;
```

The baseline snapshot is written ONCE at U9 backfill start; it does NOT mutate as time progresses. Cohort membership semantics:
- **p1_drive_extant_at_baseline**: Drive Doc reachable at baseline_at; in-scope for α→β coverage metric
- **p2_drive_already_ttld_at_baseline**: Drive Doc already TTL'd at baseline_at; permanently unreclaimable; OUT OF SCOPE for coverage metric
- **p3_no_recording_file_id**: never had a Drive recording (e.g., Krez Phase 1 markdown ingest); OUT OF SCOPE

### Coverage metric (corrected, with edge-case behavior)

```sql
WITH cohort AS (
  SELECT conference_id
  FROM `<RESOLVER_PROJECT>.<RESOLVER_DATASET>.hermes_citation_cutover_baseline`
  WHERE cohort_membership = 'p1_drive_extant_at_baseline'
),
ingested AS (
  SELECT DISTINCT conference_id
  FROM `high-bee-492616-f4.single_brain_audit.conference_transcripts`
  WHERE deleted_at IS NULL
)
SELECT
  (SELECT COUNT(*) FROM cohort INNER JOIN ingested USING (conference_id)) AS numerator,
  (SELECT COUNT(*) FROM cohort) AS denominator,
  CASE
    WHEN (SELECT COUNT(*) FROM cohort) = 0 THEN 'cutover_ineligible_empty_cohort'
    WHEN (SELECT COUNT(*) FROM cohort INNER JOIN ingested USING (conference_id))
         > (SELECT COUNT(*) FROM cohort) THEN 'cutover_eligible_oversaturated'
    ELSE 'computable'
  END AS metric_state,
  SAFE_DIVIDE(
    LEAST(
      (SELECT COUNT(*) FROM cohort INNER JOIN ingested USING (conference_id)),
      (SELECT COUNT(*) FROM cohort)
    ),
    (SELECT COUNT(*) FROM cohort)
  ) AS drive_coverage_ratio_clamped
```

**Clamping**: ratio is `LEAST(numerator, denominator) / denominator` to clamp at 1.0. Oversaturated cases (numerator > denominator — backfill ingested a conf whose Drive Doc TTL'd between baseline_at and now) report `metric_state='cutover_eligible_oversaturated'` and dashboard shows the raw ratio separately for diagnostic purposes.

**Edge-case behavior**:
- **`metric_state='cutover_ineligible_empty_cohort'`** (denominator = 0): NO Drive-extant conferences existed at baseline. Cutover ineligible. Dashboard shows `cutover_eligible: false; reason: empty_cohort_at_baseline`. Operator may re-baseline via `/sb-rebaseline-cutover-cohort` slash command when ≥1 conference ingests; this writes a new `baseline_id` row.
- **`metric_state='cutover_eligible_oversaturated'`** (numerator > denominator): the clamped ratio is 1.0; cutover-eligible. Diagnostic: dashboard surfaces both raw + clamped ratios.
- **`metric_state='computable'`**: normal path; threshold 0.80 applies; eligibility surfaces normally.

**Threshold**: clamped ratio ≥ 0.80 = cutover-eligible (for `computable` and `oversaturated` states).

**Eligibility flag + attestation**: when `metric_state ≠ 'cutover_ineligible_empty_cohort'` AND clamped ratio ≥ 0.80, dashboard surfaces `cutover_eligible: true` indicator + Slack notification to `#single-brain-ops`. Cutover does NOT auto-fire — operator attests via slash command `/sb-cutover-attest alpha-to-beta <baseline_id> <ratio> <attestation_note>`.

**Attestation receipt**: writes to `hermes_citation_resolver_map_cutover_log` BQ table (existing DDL plus new fields):
```sql
CREATE TABLE `<RESOLVER_PROJECT>.<RESOLVER_DATASET>.hermes_citation_resolver_map_cutover_log` (
  attestation_id        STRING    NOT NULL,
  phase_transition      STRING    NOT NULL,    -- enum: 'alpha_to_beta' | 'beta_to_gamma' | 'beta_to_alpha_revert' | 'gamma_to_beta_revert'
  baseline_id           STRING    NOT NULL,    -- which cohort baseline this attestation references
  ratio_at_attestation_clamped  FLOAT64 NOT NULL,
  ratio_at_attestation_raw      FLOAT64 NOT NULL,
  metric_state_at_attestation   STRING  NOT NULL,
  attested_by           STRING    NOT NULL,
  attested_at           TIMESTAMP NOT NULL,
  attestation_note      STRING
)
PARTITION BY DATE(attested_at);
```

**Phase reverts**: monotonic cutover is NOT a hard invariant — counsel-rejection or operator-revert may require returning to a prior phase. The `beta_to_alpha_revert` + `gamma_to_beta_revert` enum values handle this case. Revert writes a row to the same log table; subsequent forward-cutover writes another row. Phase state is always the LATEST attestation row's `phase_transition` end-state.

**Oscillation handling within a phase**: if ratio dips below 0.80 after attestation (e.g., new meetings ingest faster than backfill), Phase β stays in effect by default. The ratio drop does NOT auto-revert; operator inspects the dashboard + decides if a re-baseline is warranted (an `oscillation_warning` event fires to Slack `#single-brain-ops` if ratio dips below 0.50 — clear signal that backfill is structurally falling behind).

### β→γ cutover gate

Same metric structure, threshold = 1.00 OR explicit operator attestation that residual gap is acceptable (e.g., specific conferences known-irrecoverable due to Drive TTL fire during counsel wait). Same `/sb-cutover-attest beta-to-gamma <ratio> <attestation_note>` slash command.

### Failed-resolution behavior

Tombstone IDs render in Slack cards as `[citation unavailable: <tombstone_reason>]` with link to operator escalation. Never silently drop a citation; tombstone is auditable.

---

## R7 P9-P13 runtime checks (Hermes side)

Per Unit U5 (PR-3 forward-ref):

- **P9 (`participant_consent_map` present + non-empty)**: Hermes verifies before any verbatim retrieval call. If `participant_consent_map` is NULL or empty → render `[citation unavailable: participant_consent_map missing]`; escalate to operator.
- **P10 (DSAR procedure documented)**: Hermes documents DSAR escalation path in operator runbook; soft-delete tombstone via U8b `delete` flow per U16 § DSAR contract.
- **P11 (verbatim retention parity)**: Hermes honors `deleted_at IS NOT NULL` on every read; tombstone IDs render per Failed-resolution behavior above.
- **P12 (`vw_conference_ledger_hermes` filter integrity)**: Hermes MUST query through this view, NOT raw `conference_ledger`. View definition enforces K2 authz at the BQ tier (separate from Pinecone-tier K2 via `pinecone_k2_client`).
- **P13 (analyzer-read audit log)**: every Pinecone + BQ read via Hermes writes to `pinecone_query_audit` (per U8a) with `caller_origin='hermes'`.

---

## Apr-2026 in-meeting consent-decline metadata propagation

When a meeting attendee declines in-meeting consent (post-Apr-2026 feature), the decline flag propagates from Workspace event metadata into `participant_consent_map` per attendee. Hermes-side rendering:
- Decliners' utterances render as redacted: `[redacted: participant declined consent]`
- Aggregate-level citation (e.g., "the meeting discussed topic X") may still cite if NON-decliners' utterances cover the topic
- Operator dashboard (Unit U18) surfaces `decline_count` per conference

Pre-Apr-2026 meetings backfilled by U9 do NOT have in-meeting decline flags (the feature didn't exist). Compensating control per Unit U17 affirmative-US classification: pre-Apr-2026 EU-domain attendee meetings defer pending counsel decision.

---

## K2 fix to `hermes_authorization` DDL

Per Codex Security lens finding (during 6-Lens review): `hermes_authorization` currently lacks `client_slug` column. Required modification (lands in HITL OPS repo):

```sql
ALTER TABLE `<AUTH_PROJECT>.<AUTH_DATASET>.hermes_authorization`
ADD COLUMN client_slug STRING NOT NULL;  -- no DEFAULT clause per CLAUDE.md L101
```

Wait — `ALTER TABLE ... ADD COLUMN ... NOT NULL` requires a default for existing rows OR the table must be empty. Apply-plan procedure:
1. Verify `hermes_authorization` is empty (it should be — Hermes hasn't shipped yet)
2. If empty: apply the DDL as written
3. If not empty: add as NULLABLE first, backfill all rows via JOIN against `client_scope_assignments` lookup, then ALTER to NOT NULL

The apply-plan author selects the variant based on empirical table state at apply time.

---

## Slack-card `evidence_quote` ≤200-char enforcement

Per Unit U10 spec: central truncation in the resolver layer, NOT in Slack-card rendering tier. Implementation:

```python
def truncate_for_slack_card(text: str, max_chars: int = 200) -> str:
    if len(text) <= max_chars:
        return text
    # Truncate at last word boundary before max_chars - 3 (for "...")
    truncated = text[:max_chars - 3]
    last_space = truncated.rfind(' ')
    if last_space > max_chars * 0.5:
        truncated = truncated[:last_space]
    return truncated + '...'
```

The resolver returns `{chunk_id, text_full, text_slack_card, ...}`. Slack-card rendering tier uses `text_slack_card`. Single canonical truncation prevents drift between Slack card / Slack thread / dashboard truncation logic.

---

## Substrate-trust verification (apply-side, post-merge)

After all PRs land + apply units fire + ≥1 synthetic meeting flows through, verify:
- Hermes citation contract end-to-end: synthetic test meeting → BQ row + Pinecone record → Hermes query → citation anchoring → Slack card with `evidence_quote` < 200 chars → operator click → resolver-map lookup → BQ content_hash verification → audit log row in `pinecone_query_audit`

Receipt: `active/verification/hermes-substrate-trust-e2e-<date>.json`

---

## Cross-references

- **Plan**: [reports/we-want-to-plan-modular-lollipop.md](we-want-to-plan-modular-lollipop.md) §U10 (SHA `5a09548`)
- **ADR**: [docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md](../docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md) Consequences §4
- **U16 client_scope_assignments**: [client-scope-assignments-substrate-primitive.md](client-scope-assignments-substrate-primitive.md) (PR-2 sibling 1/6)
- **U8a conference_transcripts schema**: [conference-transcripts-bq-pinecone-schema.md](conference-transcripts-bq-pinecone-schema.md) (PR-2 sibling 2/6) — content_hash + meeting_date + chunk_id format
- **U8b pinecone_k2_client contract**: [pinecone-k2-client-contract.md](pinecone-k2-client-contract.md) (PR-2 sibling 3/6) — the helper Hermes uses
- **U5 R7 P9-P13** (PR-3 forward-ref): `.claude/agents/privacy-compliance-checker.md`
- **U17 affirmative-US classification + counsel-state machine** (PR-3 forward-ref): `affirmative-us-classification-counsel-gate.md`
- **U18 ops runbook DPP** (PR-3 forward-ref): `operator-on-call-degraded-mode-recovery-runbook.md`
- **HITL OPS PLAN**: `E:\HITL OPS\PLAN.md:259` (the line being modified)
- **K2 rule memory**: `feedback_client_slug_explicit_authz_K2.md`
