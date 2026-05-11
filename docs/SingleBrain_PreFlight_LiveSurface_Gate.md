# Single Brain — Pre-Flight Live-Surface Gate Specification

**Status**: v1.0 — initial spec per Wave 1 deliverable W1.2
**Date**: 2026-05-12
**Authoritative source**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` §11.3.2 (9-receipt list) + §10.2 (Receipt #0 strict definition)
**Supersedes**: none (this is v1.0)
**Skill implementation**: `.claude/skills/sb-preflight-receipts/SKILL.md` (Wave 1 deliverable W1.3)
**Methodology lesson**: codifies the Krez Phase 1 "live-surface receipts > review rounds" discipline (Deviation #7) into a runnable gate
**Cross-references**: Charter v0 §5 Guardrail substrate; Tracker entry routing for `BLOCKED_*` verdicts

---

## §1. Purpose and Scope

The pre-flight live-surface gate is a runnable contract that every workflow change touching Single Brain production surfaces (n8n workflows, BigQuery tables, Pinecone indexes, Slack channels) MUST pass before apply. It emits a JSON receipt bundle to `active/verification/preflight-receipts-<workflow>-<YYYY-MM-DD>.json` and a single `overall_verdict` that downstream tooling (Tracker, change-control) consumes.

The gate codifies a methodology lesson from Krez Phase 1 (2026-05-07): four prior review rounds (R1 mechanics / R2 Codex staff-engineer / R3 MCP pre-apply / R7 privacy-compliance) caught zero of the five live-surface root causes that surfaced during the manual transcript-ingest fire. Review rounds reason over plans; receipts probe live state. The gate replaces "we reviewed this" with "the live surface returned these bytes" (plan §10.1 / §11.3.1).

Receipt scope expanded from 8 receipts (initial Phase 7 outline) to 9 receipts (Phase 11 final lock) per the deltas summarised in plan §11.3.

---

## §2. Receipt Order and Quick Reference

| #  | Receipt | Primary surface | Failure provenance |
|----|---------|-----------------|--------------------|
| 0  | Layer-2 v1 soak verification | BigQuery `caio-engagements` schema + WF-11 production fires | Layer-2 v1 apply gate (plan §10.2) |
| 1  | `$vars` actual read | n8n staticData / environment | Krez Fire #1 (PINECONE_PENDING_HOST format) |
| 2  | Credential smoke (token-vs-key shape) | n8n credentials | Krez Fire #2 (OPENAI_API_KEY = JWT) |
| 3  | BQ `tables.get` schema fetch | BigQuery target table | Krez Fire #4 (`match_method` missing) |
| 4  | BQ `insertAll` dry-run + schema-fingerprint match | BigQuery target table | Krez `recording_file_id` typo class (D5) |
| 5  | Pinecone fetch+upsert+delete cycle | Pinecone index/host | Host/index drift (Krez Fire variant) |
| 6  | Slack button callback round-trip (3 explicit checks) | Slack interactivity + WF-11b-Commands | Node 14a near-miss action_id remediation (D6) |
| 7  | Downstream consumer dry-run | WF-11b camelCase contract | Krez Fire #5 (metadata-contract mismatch) |
| 8  | RED-on-mutation 3-probe | Downstream history + canonical state + alternate ns | `feedback_red_on_mutation_preflight.md` (D3) |

All 9 receipts run in numbered order. A `FAIL_*` or `BLOCKED_*` on any receipt fast-fails the overall verdict; later receipts may still run for diagnostic value but do not change the gate decision.

---

## §3. Receipt #0 — Layer-2 v1 Soak Verification

### Purpose
Confirm Layer-2 v1 (match_method / match_confidence / alias_age_days / routing_alternatives / matched_alias_key) is empirically soaked before any Wave-2.1 or later schema/contract change layers on top. Prevents stacking changes on an unverified substrate (plan §10.2).

### Trigger
Runs FIRST on every gate invocation when the target change touches `caio-engagements` schema, WF-11 routing logic, or any column added in Layer-2 v1. May be skipped only when the target change has zero overlap with Layer-2 v1 columns or routing surface (skill emits explicit `skip_reason` in receipt body).

### Check procedure
Four-part check executed sequentially:

1. **Apply-exec clean** — query `n8n_executions` for the Layer-2 v1 apply workflow ID; verify `status=success` and no error annotations in the apply audit JSON.
2. **No rollback fired during soak window** — soak window = 120 business-hours in America/Los_Angeles (Mon–Fri 0900–1700). Query `n8n_executions` for the rollback workflow ID; expect zero executions in the window.
3. **≥10 successful WF-11 production fires populated all 5 Layer-2 columns** — BQ query: `SELECT COUNT(*) FROM caio-engagements WHERE match_method IS NOT NULL AND match_confidence IS NOT NULL AND alias_age_days IS NOT NULL AND routing_alternatives IS NOT NULL AND matched_alias_key IS NOT NULL AND created_at >= <window_start>`. Result must be ≥10.
4. **Zero NULL-constraint violations in new NOT NULL fields** — BQ query: `SELECT COUNT(*) FROM caio-engagements WHERE (match_method IS NULL OR match_confidence IS NULL) AND created_at >= <window_start>`. Result must be 0.
5. **Canary fixture PASS** — re-run the Layer-2 v1 canary fixture (registered in §"Fixture library"); verify identical output to the pinned baseline.

### Verdict states

| Verdict | Meaning |
|---------|---------|
| `PASS` | All 5 checks green |
| `FAIL_NULL_VIOLATIONS` | Check 4 returned >0 NULL rows |
| `FAIL_CANARY` | Check 5 canary fixture diverged from baseline |
| `BLOCKED_INSUFFICIENT_DATA` | Check 3 returned <10 fires; soak window has not yet accumulated enough production traffic |
| `BLOCKED_ROLLBACK_DETECTED` | Check 2 detected a rollback execution in the window |

### Output JSON structure
```json
{
  "id": 0,
  "name": "Layer-2 v1 soak verification",
  "verdict": "PASS",
  "checks": [
    {"name": "apply_exec_clean", "passed": true, "exec_id": "..."},
    {"name": "no_rollback_fired", "passed": true, "window_start": "ISO-8601", "rollback_count": 0},
    {"name": "fires_populated_columns", "passed": true, "fire_count": 14},
    {"name": "no_null_violations", "passed": true, "null_count": 0},
    {"name": "canary_fixture_pass", "passed": true, "fixture_id": "layer2-v1-canary"}
  ],
  "evidence": {
    "soak_window_tz": "America/Los_Angeles",
    "soak_window_start": "2026-05-05T09:00:00-07:00",
    "soak_window_end": "2026-05-12T17:00:00-07:00",
    "bq_query_hashes": ["..."]
  }
}
```

### Failure provenance
Layer-2 v1 apply gate (plan §10.2). Stacking Wave-2.1 contract changes on an unsoaked Layer-2 v1 base risked silent NULL-write regression on the new NOT NULL columns and broke the gate-versus-canary invariant the rollout playbook depends on.

---

## §4. Receipt #1 — `$vars` Actual Read

### Purpose
Read every `$vars.*` reference the target workflow uses and confirm each resolves to a non-empty string with the correct shape. Catches the Krez Fire #1 class where `PINECONE_PENDING_HOST` was set in n8n staticData but in the wrong format (host-without-protocol vs full-URL), and downstream HTTP nodes silently swallowed the misconfiguration.

### Trigger
Runs on every gate invocation. No skip condition — `$vars` reads are cheap and the Krez failure mode is silent.

### Check procedure
1. Grep the target workflow JSON for every `$vars.<NAME>` reference.
2. For each unique `<NAME>`, fetch the actual value from n8n staticData via the Code-node introspection pattern (mint a one-shot exec that returns `Object.keys(this.getWorkflowStaticData('global'))` and the resolved values).
3. For each value, assert: (a) non-empty string, (b) shape matches the per-variable contract (e.g., `*_HOST` = bare hostname; `*_URL` = `https://...`; `*_INDEX` = lowercase-dash format).
4. Diff actual values against the per-workflow `$vars` contract registered alongside the workflow's apply spec.

### Verdict states

| Verdict | Meaning |
|---------|---------|
| `PASS` | All `$vars` references resolve and match contract |
| `FAIL_VAR_MISSING` | At least one `$vars.X` reference has no value in staticData |
| `FAIL_VAR_SHAPE` | A value exists but violates the shape contract |

### Output JSON structure
```json
{
  "id": 1,
  "name": "$vars actual read",
  "verdict": "PASS",
  "checks": [
    {"var_name": "PINECONE_PENDING_HOST", "resolved": true, "shape_ok": true, "shape_contract": "bare_hostname"},
    {"var_name": "OPENAI_API_KEY", "resolved": true, "shape_ok": true, "shape_contract": "sk-prefix"}
  ],
  "evidence": {
    "introspect_exec_id": "...",
    "var_references_found": ["PINECONE_PENDING_HOST", "OPENAI_API_KEY", "..."]
  }
}
```

### Failure provenance
Krez Fire #1 — handoff `docs/SingleBrain_Handoff_2026_05_07.md` documents the PINECONE_PENDING_HOST shape mismatch that R1/R2/R3/R7 missed and that only surfaced when the live Pinecone call returned a 4xx.

---

## §5. Receipt #2 — Credential Smoke (token-vs-key shape)

### Purpose
Probe every n8n credential the target workflow references with the smallest possible live API call, and assert the credential's secret value has the correct *shape* for its intended use (Krez Fire #2: an OPENAI_API_KEY field had a JWT pasted into it — the shape-vs-purpose mismatch was invisible to review).

### Trigger
Runs on every gate invocation. Always reads metadata via `n8n_manage_credentials get`; only fires the live probe when the credential's `type` is in the allowlist (`openAiApi`, `pineconeApi`, `slackApi`, `googleApi`, BQ-SA-JWT-mint scaffold).

### Check procedure
1. Enumerate every credential reference in the target workflow.
2. For each credential, call `n8n_manage_credentials get <id>` and capture `type` and creation metadata (the `data` field is redacted by design — see CLAUDE.md gotcha).
3. Fire the smallest billable-zero probe for that credential type:
   - `openAiApi` → `GET /v1/models` (list models)
   - `pineconeApi` → `GET /databases` against the configured host
   - `slackApi` → `auth.test`
   - BQ-SA-JWT-mint scaffold → mint a token with the configured scope; do not call any BQ endpoint
4. Verify the probe response shape (e.g., OpenAI returns `data[]` with `id` strings; a JWT-shaped key returns 401 with `invalid_api_key`).

### Verdict states

| Verdict | Meaning |
|---------|---------|
| `PASS` | Every credential's probe returned the expected response shape |
| `FAIL_CRED_AUTH` | A probe returned 401/403 |
| `FAIL_CRED_SHAPE` | A probe returned 200 but with a response shape that indicates the wrong API (e.g., probing OpenAI but getting a Pinecone-shaped response) |

### Output JSON structure
```json
{
  "id": 2,
  "name": "Credential smoke",
  "verdict": "PASS",
  "checks": [
    {"cred_id": "...", "type": "openAiApi", "probe": "GET /v1/models", "status": 200, "shape_ok": true},
    {"cred_id": "...", "type": "pineconeApi", "probe": "GET /databases", "status": 200, "shape_ok": true}
  ],
  "evidence": {
    "redaction_note": "credential data field is API-redacted; only metadata + live probe response captured"
  }
}
```

### Failure provenance
Krez Fire #2 — OPENAI_API_KEY field contained a JWT (paste error from BQ-SA scaffold). Review rounds reading the workflow JSON saw "OPENAI_API_KEY referenced" and approved; the live shape mismatch only surfaced on first fire when OpenAI returned 401.

---

## §6. Receipt #3 — BQ `tables.get` Against Target Table

### Purpose
Fetch the live schema of every BigQuery table the target workflow writes to (or reads NOT-NULL columns from), and assert every column the workflow expects exists with the expected mode/type. Catches Krez Fire #4 where `match_method` was added to the workflow's INSERT payload before the column landed in the table.

### Trigger
Runs whenever the target workflow has any BQ write or BQ NOT-NULL-column read.

### Check procedure
1. Enumerate every `(project, dataset, table)` triple the workflow touches.
2. For each, call BigQuery `tables.get` and capture the `schema.fields` array.
3. Compare the live schema against the workflow's declared column-write set:
   - Every workflow-written column must exist in live schema.
   - Type must match (`STRING`/`TIMESTAMP`/`INT64`/`ARRAY<STRING>`/etc.).
   - Mode must match (`NULLABLE` vs `REQUIRED`).
4. Capture schema fingerprint (sha256 over sorted `name:type:mode` rows) for cross-referencing with Receipt #4.

### Verdict states

| Verdict | Meaning |
|---------|---------|
| `PASS` | Live schema contains all expected columns with matching type+mode |
| `FAIL_COLUMN_MISSING` | A workflow-written column is absent from live schema |
| `FAIL_TYPE_MISMATCH` | Column exists but type/mode disagrees |

### Output JSON structure
```json
{
  "id": 3,
  "name": "BQ tables.get",
  "verdict": "PASS",
  "checks": [
    {"table": "project.caio_engagements", "columns_expected": 24, "columns_present": 24, "type_mismatches": 0, "schema_fingerprint": "sha256:..."}
  ],
  "evidence": {
    "tables_probed": ["project.caio_engagements"]
  }
}
```

### Failure provenance
Krez Fire #4 — `match_method` referenced by workflow but missing from `caio-engagements` schema; insert silently dropped the field (see Receipt #4 amendment) and surface diagnosis took 30+ minutes.

---

## §7. Receipt #4 — BQ `insertAll` Dry-Run + Schema-Fingerprint Match

### Purpose
Execute a real `tabledata.insertAll` against the target table with a fixture row, then *separately* verify that every column name the workflow writes appears in the destination schema with exact-string equality. `ignoreUnknownValues:true` is the n8n BQ-node default and silently drops typos (`recording_file_id` → `recording_fileId`); a green `insertAll` alone is insufficient. Per D5, Receipt #4 requires BOTH a successful insert AND a fingerprint match.

### Trigger
Runs whenever the target workflow has any BQ streaming insert.

### Check procedure
1. Construct a fixture row from the workflow's declared INSERT payload (use plausible test values; mark `_preflight_dryrun=true` so downstream consumers can ignore).
2. Call `tabledata.insertAll` with `ignoreUnknownValues:false` (override the workflow's default so typos surface).
3. Capture the response: any `insertErrors[]` indicates schema mismatch.
4. Independently compute the workflow's column-write set (from the BQ node parameters or the Code-node-produced row object keys).
5. Independently fetch the destination schema column-name set via `bq show <table>` (or `tables.get` result from Receipt #3).
6. Assert exact set membership: every workflow-written column ∈ destination schema column-name set.
7. Emit the diff if asymmetric.

### Verdict states

| Verdict | Meaning |
|---------|---------|
| `PASS` | `insertAll` returned no errors AND fingerprint set membership is exact |
| `FAIL_INSERT_ERROR` | `insertAll` returned `insertErrors[]` |
| `FAIL_FINGERPRINT_DRIFT` | A workflow-written column name is absent from destination schema (or vice-versa if strict) |

### Output JSON structure
```json
{
  "id": 4,
  "name": "BQ insertAll dry-run + fingerprint match",
  "verdict": "PASS",
  "checks": [
    {"name": "insert_all", "passed": true, "rows_inserted": 1, "insert_errors": []},
    {"name": "fingerprint_match", "passed": true, "workflow_columns": 24, "schema_columns": 24, "diff": []}
  ],
  "evidence": {
    "fixture_row_id": "preflight-dryrun-...",
    "ignoreUnknownValues_override": false
  }
}
```

### Failure provenance
Krez `recording_file_id`/`recording_fileId` silent-drop class. The original 8-receipt outline had a single `insertAll` dry-run; D5 split it into insert + fingerprint to catch the silent-drop case where `insertAll` returns 200 with the typo row inserted minus the dropped column.

---

## §8. Receipt #5 — Pinecone Fetch + Upsert + Delete Cycle

### Purpose
Round-trip a single fixture vector through the target Pinecone index/host to confirm host/index/namespace alignment and that the credential has write permission. Catches host/index drift (a Krez variant where staticData held a stale host).

### Trigger
Runs whenever the target workflow has any Pinecone write or read.

### Check procedure
1. Read the host/index/namespace the workflow targets.
2. Upsert a single fixture vector with a uniquely-namespaced ID (`preflight-dryrun-<gate_invocation_id>`).
3. Fetch the same vector ID; assert the returned record matches.
4. Delete the vector; assert delete confirms.
5. Capture latency and HTTP statuses for evidence.

### Verdict states

| Verdict | Meaning |
|---------|---------|
| `PASS` | All three operations returned expected responses |
| `FAIL_HOST_DRIFT` | A 4xx on connect (host not resolvable / wrong index) |
| `FAIL_AUTH` | A 401/403 |
| `FAIL_ROUNDTRIP` | Upsert succeeded but fetch returned a different shape or empty |

### Output JSON structure
```json
{
  "id": 5,
  "name": "Pinecone fetch+upsert+delete cycle",
  "verdict": "PASS",
  "checks": [
    {"op": "upsert", "status": 200, "vector_id": "preflight-dryrun-..."},
    {"op": "fetch", "status": 200, "match_ok": true},
    {"op": "delete", "status": 200}
  ],
  "evidence": {
    "host": "...", "index": "...", "namespace": "..."
  }
}
```

### Failure provenance
Krez Fire #1 variant + general host-drift class. Pinecone's per-environment hostnames are easy to mis-set in staticData and the n8n Pinecone node does not validate host shape before first call.

---

## §9. Receipt #6 — Slack Button Callback Round-Trip (3 Explicit Checks)

### Purpose
Verify that every Slack interactivity button the target workflow emits has an `action_id` registered in WF-11b-Commands, a `value` field shaped as plain string (not JSON blob), and a Slack signing-secret round-trip that verifies clean. Catches the Node 14a near-miss class where `promote_client` was emitted but WF-11b-Commands only knew `promote_client_fulfillment` — Slack delivered the callback to a workflow that silently dead-ended on the unknown action_id.

### Trigger
Runs whenever the target workflow emits Slack interactive blocks (Block Kit with `actions` containing `buttons`).

### Check procedure
Three named sub-checks per D6:

**Check (a) — `action_id` allowlist match**
1. Enumerate every `action_id` the workflow's Slack-emit nodes produce.
2. Fetch the WF-11b-Commands switch-node allowlist (parse the switch's expression list).
3. Assert every emitted `action_id` ∈ allowlist with EXACT string equality (no prefix matches, no near-misses).

**Check (b) — `value` field plain-string format**
1. For every interactive button, inspect the `value` field as emitted.
2. Assert it is a plain string (not a JSON-stringified object). JSON blobs in `value` exceed Slack's 2000-char limit and break the downstream parser.

**Check (c) — Slack signature round-trip**
1. Construct a fake Slack interactivity POST body using the workflow's emitted button payload.
2. Sign it with the configured signing secret (via `slack:signing-secret` credential).
3. POST to the WF-11b-Commands webhook URL.
4. Assert the workflow returns 200 and the signature verifies clean.

### Verdict states

| Verdict | Meaning |
|---------|---------|
| `PASS` | All three sub-checks pass |
| `FAIL_ACTION_ID_DRIFT` | An emitted `action_id` is not in the WF-11b-Commands allowlist |
| `FAIL_VALUE_JSON_BLOB` | A `value` field is a JSON-stringified object |
| `FAIL_SIGNATURE_VERIFY` | Round-trip signature verification fails |

### Output JSON structure
```json
{
  "id": 6,
  "name": "Slack button callback round-trip",
  "verdict": "PASS",
  "checks": [
    {"name": "action_id_allowlist", "passed": true, "emitted": ["promote_client_fulfillment", "reject_meeting"], "allowlist_misses": []},
    {"name": "value_plain_string", "passed": true, "buttons_inspected": 4, "json_blob_violations": []},
    {"name": "signature_round_trip", "passed": true, "round_trip_status": 200}
  ],
  "evidence": {
    "wf11b_commands_workflow_id": "...",
    "signing_secret_credential_id": "..."
  }
}
```

### Failure provenance
Node 14a remediation 2026-05-11 (audit JSONs `wf11-node14a-*-2026-05-11.json`). The emitted `action_id` near-miss was the proximate failure; the JSON-blob-in-`value` and signature-verify subchecks were added in D6 as preventive coverage against adjacent failure modes.

---

## §10. Receipt #7 — Downstream Consumer Dry-Run

### Purpose
Fire a fixture-driven dry-run through the target workflow's downstream consumer (WF-11b, exception-registry-router, etc.) and assert it processes the payload without contract violations. Catches Krez Fire #5: WF-11b expected camelCase keys (`conferenceId`) but received snake_case (`conference_id`), failing the read silently and surfacing only on operator-facing Slack DMs.

### Trigger
Runs whenever the target workflow emits to a downstream subworkflow or executes another workflow via `executeWorkflow`.

### Check procedure
1. Construct a fixture payload matching the target workflow's declared output contract for the downstream.
2. Fire the downstream workflow directly via `n8n_test_workflow` (does not depend on the upstream).
3. Capture the downstream's terminal-node output.
4. Assert: (a) no error annotation, (b) terminal output matches the downstream's declared contract for that payload class, (c) any state-mutating side effects (BQ writes, Slack DMs) are tagged `_preflight_dryrun=true` so they can be filtered out of operator surfaces.
5. For metadata-contract regressions specifically, validate against the Krez Phase 1 seed fixture (see §"Fixture library").

### Verdict states

| Verdict | Meaning |
|---------|---------|
| `PASS` | Downstream processed the fixture cleanly |
| `FAIL_CONTRACT_MISMATCH` | Downstream returned a contract violation (camelCase/snake_case drift, missing required key, etc.) |
| `FAIL_DOWNSTREAM_ERROR` | Downstream exec returned `status=error` |

### Output JSON structure
```json
{
  "id": 7,
  "name": "Downstream consumer dry-run",
  "verdict": "PASS",
  "checks": [
    {"downstream_workflow_id": "...", "fixture_class": "metadata_contract_camelCase", "exec_id": "...", "passed": true}
  ],
  "evidence": {
    "fixture_path": "active/verification/fixtures/krez-phase-1-seed.json",
    "preflight_dryrun_tag": true
  }
}
```

### Failure provenance
Krez Fire #5 (plan §10.8, handoff line 50). The Krez seed fixture (file 2 of this deliverable) is the canonical regression input for this receipt.

---

## §11. Receipt #8 — RED-on-Mutation 3-Probe

### Purpose
Before the pre-flight gate emits `PASS` for a workflow change that touches *operator-visible state* (Slack DMs already delivered, Pinecone records already upserted, BQ rows already written), confirm no operator-completed action exists in any of three independent state stores. Prevents the gate from green-lighting a re-fire that overwrites or contradicts an operator-completed mutation (per the `feedback_red_on_mutation_preflight.md` discipline added in D3).

### Trigger
Runs whenever the target workflow change touches an operator-mutable surface and the gate is being invoked for a retry or re-fire (not a first-time apply on a greenfield surface).

### Check procedure
Three independent state-store probes, ALL THREE must return RED (no completed operator action):

**P1 — Downstream-consumer execution history**
- Query `n8n_executions` for the downstream consumer workflow ID.
- Filter by record_ids affected by the target change.
- Time range = `[fire_timestamp, now]`.
- Expect zero successful executions matching those record_ids.

**P2 — Canonical promoted-state store**
- Query BigQuery for the canonical "promoted" state of each affected record_id (e.g., `caio-engagements.classification_status='promoted'`).
- Expect every affected record_id to be in pre-promote state.

**P3 — Alternate-namespace state**
- Query the alternate namespace (e.g., Pinecone `prod` namespace if mutation targets `pending` namespace, or vice-versa).
- Expect zero records in the alternate namespace whose ID overlaps with the affected record_id set.

### Verdict states

| Verdict | Meaning |
|---------|---------|
| `PASS` | All three probes RED |
| `BLOCKED_OPERATOR_ACTION_DETECTED` | Any of P1/P2/P3 returned non-RED — emit verdict instead of `PASS` and surface the specific probe + record_ids to the Tracker |

### Output JSON structure
```json
{
  "id": 8,
  "name": "RED-on-mutation 3-probe",
  "verdict": "PASS",
  "checks": [
    {"probe": "P1_downstream_exec_history", "result": "RED", "matched_record_ids": []},
    {"probe": "P2_canonical_promoted_state", "result": "RED", "promoted_record_ids": []},
    {"probe": "P3_alternate_namespace", "result": "RED", "overlapping_record_ids": []}
  ],
  "evidence": {
    "affected_record_ids_count": 7,
    "fire_timestamp": "ISO-8601",
    "memory_ref": "feedback_red_on_mutation_preflight.md"
  }
}
```

### Failure provenance
D3 / `feedback_red_on_mutation_preflight.md`. Originated from a near-miss where a re-fire would have re-upserted Pinecone records for a meeting an operator had already manually classified, undoing the human decision. The single-probe variant (P1 only) was insufficient because n8n execution history can be filtered/redacted by per-workflow retention policy; the 3-probe design is robust against any single store being incomplete.

---

## §12. Receipt JSON Schema

Every gate invocation emits a single JSON file to `active/verification/preflight-receipts-<workflow>-<YYYY-MM-DD>.json` with this shape:

```json
{
  "preflight_receipts_version": "1.0",
  "workflow_id": "IVkTrwmXcpuGDu6J",
  "workflow_symbolic_name": "WF-11",
  "target_change_ref": "Wave 2.1 action_type ALTER",
  "input_fingerprint": "sha256:...",
  "gate_version": "1.0",
  "emitted_at": "ISO-8601 UTC",
  "emitted_by": "skill:sb-preflight-receipts@v1.0",
  "receipts": [
    {
      "id": 0,
      "name": "Layer-2 v1 soak verification",
      "verdict": "PASS | FAIL_NULL_VIOLATIONS | FAIL_CANARY | BLOCKED_INSUFFICIENT_DATA | BLOCKED_ROLLBACK_DETECTED",
      "checks": [],
      "evidence": {}
    }
  ],
  "overall_verdict": "PASS | BLOCKED | FAIL"
}
```

Field semantics:

| Field | Type | Notes |
|-------|------|-------|
| `preflight_receipts_version` | string | Pinned to gate-spec version; bump on schema change |
| `workflow_id` | string | n8n workflow ID being changed |
| `workflow_symbolic_name` | string | Human-readable (e.g., `WF-11`) for cross-referencing handoffs |
| `target_change_ref` | string | Pointer to the change description (plan section / PR / commit ref) |
| `input_fingerprint` | string | sha256 over the workflow JSON pre-apply; used to detect drift between receipt emission and apply |
| `gate_version` | string | Pinned to this spec document version |
| `emitted_at` | string | ISO-8601 UTC timestamp |
| `emitted_by` | string | Skill identifier + version (matches Wave 1 deliverable W1.3) |
| `receipts[]` | array | Always 9 elements (one per Receipt #0–#8); `null` checks/evidence allowed for `skip`-ed receipts with `skip_reason` populated |
| `overall_verdict` | string | `PASS` only if every receipt is `PASS`; `BLOCKED` if any receipt is `BLOCKED_*`; `FAIL` if any receipt is `FAIL_*` |

Receipt envelope shape patterns derived from `active/verification/v6-cross-tree-acl-probe-build-audit-2026-05-06.json` and `active/verification/f7-registry-mergerefresh-build-audit-2026-05-06.json` — same top-level metadata + nested per-check evidence convention.

---

## §13. Fixture Library

Receipts that depend on regression fixtures pull from `active/verification/fixtures/`. The library is append-only: each new migration registers ≥1 fixture but the gate does not require Krez-Phase-1 specifically (D7 — Krez is the seed entry of an optional library, not a mandatory dependency).

| Sub-fixture | Path | Receipts that consume | Regression class |
|-------------|------|-----------------------|------------------|
| #1 — Krez Phase 1 metadata contract | `active/verification/fixtures/krez-phase-1-seed.json` | #7 (downstream consumer dry-run) | `contract_mismatch` (camelCase vs snake_case) |
| #2 — Node 14a silent-drop bug class | `active/verification/wf11-node14a-*-2026-05-11.json` (10 audit JSONs) | #6 (Slack button callback round-trip) | `action_id_drift` |

Operator workflow for adding a new fixture:
1. Drop the fixture JSON into `active/verification/fixtures/`.
2. Add a row to the table above (in this spec) referencing which receipt consumes it.
3. The gate's per-migration apply spec must reference ≥1 fixture by path.
4. The Krez seed fixture is mandatory only for changes that touch the WF-11 → WF-11b metadata-emit boundary.

---

## §14. Codex Rate-Limit Handling

Per Phase 7 Round 3 LOW finding (plan §11): the skill MUST check Codex CLI rate-limit state via `bash claudex/scripts/doctor.sh` before invoking any Codex-based receipt sub-step. If rate-limited, the gate MUST emit `BLOCKED_CODEX_RATELIMITED` for the affected receipt(s) instead of silently producing meta-findings that hallucinate Codex review output.

Check procedure:
1. The skill runs `bash claudex/scripts/doctor.sh` and parses the `codex_cli` health field.
2. If `codex_cli.status != "ok"` (rate-limited, auth-expired, or otherwise unhealthy), every receipt that would invoke Codex returns immediately with verdict `BLOCKED_CODEX_RATELIMITED` and `evidence.doctor_output` capturing the doctor JSON.
3. The `overall_verdict` becomes `BLOCKED` (not `FAIL`) — rate-limiting is transient, not a substrate problem; operator retries when the limit resets.
4. The Tracker entry for the change is moved to `awaiting_codex_capacity` (not `failed_gate`).

In v1.0, only receipt-level *substeps* that explicitly delegate to Codex are subject to this gate (currently: none of Receipts #0–#8 mandate Codex; this handler is provisioned for v1.x receipts that may add Codex-based checks per Phase 7 Round 3 forward guidance). The Codex-doctor check still runs unconditionally on every gate invocation as a forward-compatibility guard so receipts that gain Codex sub-steps in v1.x don't silently regress.

---

## §15. Overall Verdict Logic

Pseudo-code for the `overall_verdict` field:

```
if any receipt.verdict starts with "BLOCKED_": overall_verdict = "BLOCKED"
elif any receipt.verdict starts with "FAIL_":   overall_verdict = "FAIL"
elif every receipt.verdict == "PASS":           overall_verdict = "PASS"
else:                                           overall_verdict = "FAIL"  // defensive default
```

Tracker routing per `overall_verdict`:

| Verdict | Tracker disposition |
|---------|---------------------|
| `PASS` | Change cleared for apply; receipt JSON path attached to the apply audit |
| `BLOCKED_*` | Change held; operator action required (await soak window, rate-limit reset, or RED-on-mutation conflict resolution) |
| `FAIL_*` | Change rejected; remediation required before re-running gate |

---

## §16. Versioning

This spec is v1.0. Future changes follow semver:
- **Patch (v1.0.x)** — typo fixes, evidence-field additions that are backward-compatible
- **Minor (v1.x.0)** — new receipt added, new verdict state added, new fixture class registered
- **Major (v2.0)** — receipt ordering changed, existing receipt semantics changed, breaking JSON schema change

Skill `.claude/skills/sb-preflight-receipts/SKILL.md` (W1.3) pins to a specific spec version via `gate_version`. The skill's `validate` step asserts `gate_version` in the emitted receipt JSON matches the spec version the skill was built against; mismatches surface as a skill-level error before any receipt runs.

---

## §17. Cross-References

- **Plan**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` §10.1, §10.2, §10.8, §11.3.1–§11.3.8
- **Charter v0** (W1.1): §5 Guardrail substrate — gate is the primary guardrail enforcement point
- **Skill spec** (W1.3): `.claude/skills/sb-preflight-receipts/SKILL.md`
- **Tracker** (W1.4): receipt JSON path appears on every change entry; `BLOCKED_*` verdicts auto-route to the holding queue
- **Surface briefs** (W1.5): per-workflow surface briefs declare which receipts apply
- **Doc patches** (W1.6): handoff/EOW/SOP-Deviations templates updated to reference the gate
- **Memory entries**: `feedback_live_surface_receipts.md`, `feedback_red_on_mutation_preflight.md`, `feedback_validate_node_pre_apply.md`

---

*End of spec — v1.0.*
