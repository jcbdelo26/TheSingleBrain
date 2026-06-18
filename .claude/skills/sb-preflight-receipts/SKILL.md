---
name: sb-preflight-receipts
description: Run the Single Brain pre-flight live-surface receipts gate before any workflow change touching production state. Emits a 9-receipt JSON audit to active/verification/preflight-receipts-<workflow>-<YYYY-MM-DD>.json. Per Krez Phase 1 lesson: live-surface receipts > review rounds. Invoke before Wave 2 schema changes, n8n workflow patches, or any operator-visible state mutation.
argument-hint: "<workflow-id-or-symbolic-name> [target-change-ref]"
allowed-tools: Read, Glob, Grep, Bash, Write, mcp__n8n-direct__n8n_executions, mcp__n8n-direct__n8n_list_workflows, mcp__n8n-direct__validate_workflow
model: sonnet
effort: high
---

# Single Brain — Pre-Flight Live-Surface Receipts Gate

This skill is the runnable implementation of the pre-flight gate specified in `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` (Wave-1 deliverable W1.2). It exists because of Deviation #7 (Krez Phase 1, 2026-05-07): the R1+R2+R3+R7 review chain caught **zero of the five** Krez root causes — every one required reading actual live-production state (`$vars`, BQ schema fingerprints, Pinecone index shape, Slack callback paths, downstream consumer contracts). The lesson, captured in MEMORY entry `feedback_live_surface_receipts.md`: **live-surface receipts > review rounds**.

The skill emits a 9-receipt JSON audit (Receipt #0 through Receipt #8) before any change that touches production state. It implements the Guardrail substrate framing of `docs/SingleBrain_Substrate_Charter_v0.md` §5 — the gate is the substrate that prevents another Krez-class miss, and the JSON receipt is the artifact reviewers grep for in Phase 11 close-out.

The 9-receipt set (a 9-receipt amendment per Plan §11.3.2 Phase 11 Delta 2) is structured so each receipt probes a distinct live surface that one of the historical failure classes touched. A change cannot enter the apply phase until `overall_verdict = PASS`.

## When to invoke

Invoke this skill **before any of the following**:

- Wave 2 schema changes (BQ DDL: `CREATE TABLE`, `ALTER TABLE ... ADD COLUMN`, `ALTER TABLE ... DROP COLUMN`)
- Wave 2 ALTERs against `caio-engagements.conference_ledger` post-Layer-2 v1 soak (Receipt #0 mandatory)
- New n8n workflow deployment (any `n8n_create_workflow` MCP call against a production-tier workflow)
- Any n8n `update_full_workflow` or `update_partial_workflow` patch that mutates operator-visible surfaces (Slack DMs, Pinecone records, BQ rows visible to PM Review, Drive folder ACLs)
- Before claudex review (`/claudex:review` or `/claudex:plan`) on apply-class changes — the receipt JSON is an input to the reviewer
- Before a `/sb-closeout` invocation that promotes an `active/` plan to `archive/`

Do **not** invoke for: doc-only edits, plan-file edits in `reports/`, EOW/handoff regeneration, or skill/agent definition changes (those go through claudex review only).

## Inputs

| Input | Required | Description |
|---|---|---|
| `workflow_id_or_name` | Yes | n8n workflow ID (e.g., `IVkTrwmXcpuGDu6J`) or symbolic name (e.g., `WF-11`, `V-6`, `F-7`). Symbolic names are resolved against `mcp__n8n-direct__n8n_list_workflows` output via the workflow-name table maintained in the latest handoff. |
| `target_change_ref` | No | Free-form description of the target change (e.g., `"Wave 2.1 action_type ALTER"`, `"Node 14 short-circuit fix"`). If omitted, the skill infers from current git diff / branch name. |
| `fixture_overrides` | No | Comma-separated list of paths to fixture JSON files. If omitted, the skill picks the canonical fixture set per the **Fixture library** section. |

## Procedure

### Step 1 — Resolve `workflow_id`

If the input matches `/^[A-Za-z0-9]{16,}$/` treat as a literal n8n workflow ID and use as-is. Otherwise treat as symbolic:

- Look up the symbolic name in the workflow-name table in the latest `docs/SingleBrain_Handoff_*.md` (find via `Glob docs/SingleBrain_Handoff_*.md` → sort filename date descending → first match).
- If not present, fall back to `mcp__n8n-direct__n8n_list_workflows` and match by the `name` field (case-insensitive, fuzzy on the symbolic prefix — e.g., `WF-11` matches a workflow whose name starts with `WF-11`).
- If still unresolved, halt with `BLOCKED_UNRESOLVED_WORKFLOW` and surface candidates.

### Step 2 — Determine `target_change_ref`

If `target_change_ref` was provided, use it verbatim. Otherwise:

- Run `bash -c "git rev-parse --abbrev-ref HEAD"` to capture current branch.
- Run `bash -c "git diff --stat main...HEAD"` to capture the file-change surface.
- Synthesize `target_change_ref` as `"<branch> :: <top-3 changed files joined by ', '>"`.

This value is recorded verbatim in the receipt JSON `target_change_ref` field.

### Step 3 — Compute `input_fingerprint`

Compute `sha256(<workflow JSON>||<target BQ schema JSON>||<fixture set used>)`:

- Fetch the workflow JSON via `mcp__n8n-direct__n8n_get_workflow id=<workflow_id>` (use Bash `sha256sum` after writing the response to a temp file via the JS interop helper, or compute inline via PowerShell `Get-FileHash`).
- Fetch the target BQ schema via the SA-JWT helper workflow pattern documented in MEMORY `feedback_sa_jwt_oneshot_workflow_pattern.md` (clone Art. 17 JWT-mint scaffold, swap in `tables.get` against the target table).
- Concatenate the fixture-set JSON in lexicographic filename order.

Store the resulting hex digest as `input_fingerprint` in the receipt JSON. This is the V-6 / F-7 audit JSON shape convention.

### Step 4 — Receipt #0 (Layer-2 v1 soak verification)

**Fires only if** the target change touches `conference_ledger` post-Layer-2 v1 ALTERs (check via grepping `target_change_ref` for `conference_ledger` OR by inspecting the changed-file list from Step 2 for any SQL touching that table).

Per spec §0 in `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` and Plan §10.2:

- Probe the live `conference_ledger` table via the SA-JWT BQ helper for: (a) row count delta over the last 72h soak window, (b) NULL-violation count on Layer-2-added columns, (c) canary-row presence (the named Layer-2 v1 canary inserted at soak start), (d) rollback-snapshot presence in `caio-engagements.schema_snapshots`.
- Verdicts (one of): `PASS`, `FAIL_NULL_VIOLATIONS`, `FAIL_CANARY`, `BLOCKED_INSUFFICIENT_DATA` (soak window < 72h), `BLOCKED_ROLLBACK_DETECTED` (a rollback snapshot newer than Layer-2 v1 apply timestamp exists).

If Receipt #0 is skipped (target unrelated to `conference_ledger`), record `verdict: "SKIPPED"` with `reason: "target not conference_ledger touching"`.

### Step 5 — Receipt #1 (`$vars` actual read)

Per spec §1: read **every** `$vars.*` reference the target workflow consumes, against the live n8n environment. Do not infer from documentation — pull live values.

- Inspect the workflow JSON (from Step 3) for all `$vars.<key>` references via Grep on the workflow JSON dump.
- For each key, fetch the live value via `mcp__n8n-direct__n8n_executions action=get id=<recent_run_id> mode=filtered nodeNames=["__init__"]` — the init node typically logs the bound `$vars` snapshot. If no init-node snapshot exists, run the canonical `Round5-BQLookup-Probe` workflow which echoes all bound vars.
- Diff bound values against the values the target change assumes. Mismatches → `FAIL_VARS_DRIFT` with the keys listed.

Verdicts: `PASS`, `FAIL_VARS_DRIFT`, `BLOCKED_TOOL_UNAVAILABLE`.

### Step 6 — Receipt #2 (Credential smoke)

Per spec §2: prove each credential the target change touches actually authenticates against the upstream surface. Krez Phase 1 root cause #2 was a credential silently rotated; the workflow JSON looked fine, the credential failed at first fire.

- Enumerate all `credentials` references in the workflow JSON.
- For each credential, perform the minimal "is-alive" probe: GCP SA JWT → `tokens` endpoint exchange; Slack bot token → `auth.test`; OpenAI key → `models.list`; Pinecone key → `describe_index_stats` on the canonical CAIO index; GHL key → `/locations/<id>` GET; Drive OAuth → `about.get`.
- Each probe must return 2xx within 5s. Any 4xx/5xx → `FAIL_CRED_<name>`.

Verdicts: `PASS`, `FAIL_CRED_<name>`, `BLOCKED_TOOL_UNAVAILABLE`.

### Step 7 — Receipt #3 (BQ `tables.get` against target)

Per spec §3: confirm the target BQ table(s) exist with the expected schema fingerprint before any DDL or DML.

- For each BQ table the target change touches (extracted from the change diff or `target_change_ref`), run `tables.get` via the SA-JWT helper.
- Capture the returned schema as a normalized JSON (sorted fields by name + type).
- Compute `sha256(schema_json)` and compare against the expected fingerprint recorded in the change plan (or in the V-6 expected-fingerprint registry).
- Fingerprint mismatch → `FAIL_SCHEMA_DRIFT` with the diff (added/removed/changed fields listed).

Verdicts: `PASS`, `FAIL_SCHEMA_DRIFT`, `FAIL_TABLE_NOT_FOUND`, `BLOCKED_TOOL_UNAVAILABLE`.

### Step 8 — Receipt #4 (BQ `insertAll` dry-run + schema fingerprint match)

Per spec §4: run a streaming-insert dry-run with a synthetic row matching the post-change schema, into a scratch table that mirrors the target. This catches the "BigQuery streaming insert ignores column DEFAULT values" gotcha (CLAUDE.md n8n MCP Gotchas).

- Construct a synthetic row using the fixture from the **Fixture library** matched to this workflow (or the override).
- Insert into `caio-engagements.scratch_preflight_<YYYYMMDD>` (auto-created if absent, retention 7d).
- Verify the row count incremented by 1 within 5s. Verify every NOT-NULL field is present and typed correctly.
- Schema-fingerprint match: confirm the scratch table's schema fingerprint equals the target table's post-change fingerprint.

Verdicts: `PASS`, `FAIL_INSERT_REJECTED`, `FAIL_SCHEMA_FINGERPRINT_MISMATCH`, `BLOCKED_BILLING` (sandbox tier 403 → check billing-linkage per CLAUDE.md), `BLOCKED_TOOL_UNAVAILABLE`.

### Step 9 — Receipt #5 (Pinecone cycle)

Per spec §5: fetch → upsert → delete a synthetic record against the canonical CAIO Pinecone index. Krez Phase 1 root cause #4 was Pinecone index name drift; the workflow named an index that no longer existed.

- `fetch` a known-existing record (the canary record seeded at index-create time).
- `upsert` a synthetic record with the fixture vector + metadata shape the target change emits.
- `query` the index for the synthetic record; verify it returns.
- `delete` the synthetic record; verify it's gone.

Verdicts: `PASS`, `FAIL_FETCH`, `FAIL_UPSERT`, `FAIL_QUERY`, `FAIL_DELETE`, `BLOCKED_TOOL_UNAVAILABLE`.

### Step 10 — Receipt #6 (Slack button callback round-trip + 3 explicit checks)

Per spec §6: prove the Slack interactive-message callback path resolves end-to-end. Krez Phase 1 root cause #5 was a Slack signing-secret drift — buttons rendered, callbacks 401'd.

Three explicit checks:

1. **Signature check**: post a synthetic interactive payload to the receiving webhook with a valid signed header; expect 2xx.
2. **Routing check**: confirm the callback URL in the workflow JSON matches the live registered Slack app's interactivity endpoint.
3. **Action-handler check**: confirm the `action_id` strings in the workflow's Slack-message JSON match the action-handler switch statement in the receiving workflow's Code node.

Verdicts: `PASS`, `FAIL_SIG_INVALID`, `FAIL_ROUTING`, `FAIL_ACTION_ID_MISMATCH`, `BLOCKED_TOOL_UNAVAILABLE`.

### Step 11 — Receipt #7 (Downstream consumer dry-run — Krez camelCase contract test)

Per spec §7: prove downstream consumers receive the field shape the target change emits. Krez Phase 1 root cause #1 was a snake_case / camelCase contract drift between the producer node and the consumer node — both passed their own R3 schema checks; neither matched the other.

- Identify every downstream consumer node that reads output from the target change (via the workflow JSON's `connections` graph).
- For each consumer, run it against the synthetic Receipt #4 row (or a Pinecone Receipt #5 record where applicable) as input.
- Assert the consumer's `json` output contains every field the consumer's logic references (`item.json.<field>` Grep on the consumer's jsCode).
- Mismatch → `FAIL_CONTRACT_DRIFT` with the consumer node name and the field name.

Verdicts: `PASS`, `FAIL_CONTRACT_DRIFT`, `BLOCKED_TOOL_UNAVAILABLE`.

### Step 12 — Receipt #8 (RED-on-mutation 3-probe)

Per spec §8 and MEMORY entry `feedback_red_on_mutation_preflight.md`: only fires if the target change is **operator-visible state mutation** — Slack DMs to humans, Pinecone records visible to PM Review, BQ rows visible to PM Review dashboards, Drive folder ACL changes. (Pure internal-state mutations like audit-trail inserts or workflow-internal Pinecone scratch records do not require Receipt #8.)

Three probes, all expected RED (i.e., the mutation must NOT yet be visible until the apply phase):

1. **Slack DM probe**: query the recipient channel for any DM matching the target-change signature in the last 24h. RED = none found (correct; mutation hasn't applied). GREEN = found (a previous fire leaked through; halt with `FAIL_LEAKED_MUTATION`).
2. **Pinecone probe**: query the target index for any record with metadata matching the target-change signature. RED = none. GREEN = halt.
3. **BQ probe**: query the target table for any row with the target-change signature. RED = none. GREEN = halt.

The dual-probe pattern (MEMORY `feedback_dual_probe_structural_blocker.md`) is the empirical grounding for this 3-probe design.

Verdicts: `PASS` (all 3 RED), `FAIL_LEAKED_MUTATION` (any GREEN), `SKIPPED` (target not operator-visible), `BLOCKED_TOOL_UNAVAILABLE`.

### Step 13 — Aggregate verdicts

Compute `overall_verdict`:

- `PASS` — every fired receipt is `PASS` or `SKIPPED`.
- `FAIL` — any fired receipt has a `FAIL_*` verdict. Record `failed_receipts` array with `{receipt_id, verdict, detail}`.
- `BLOCKED` — any fired receipt has a `BLOCKED_*` verdict and no `FAIL_*`. Record `blocked_receipts` array.

A `FAIL` outranks `BLOCKED` (a failure is more informative than a tool-availability issue).

### Step 14 — Write receipt JSON

Per spec "Receipt JSON schema":

```jsonc
{
  "skill_version": "1.0",
  "workflow_id": "<id>",
  "workflow_symbolic_name": "<e.g., WF-11>",
  "target_change_ref": "<from Step 2>",
  "input_fingerprint": "<sha256 from Step 3>",
  "fired_at_utc": "<ISO 8601>",
  "fired_by": "<git config user.email or 'claude-skill'>",
  "receipts": [
    {"id": 0, "name": "layer2-v1-soak", "verdict": "...", "detail": {...}},
    {"id": 1, "name": "vars-actual-read", "verdict": "...", "detail": {...}},
    {"id": 2, "name": "credential-smoke", "verdict": "...", "detail": {...}},
    {"id": 3, "name": "bq-tables-get", "verdict": "...", "detail": {...}},
    {"id": 4, "name": "bq-insertall-dryrun", "verdict": "...", "detail": {...}},
    {"id": 5, "name": "pinecone-cycle", "verdict": "...", "detail": {...}},
    {"id": 6, "name": "slack-callback-rt", "verdict": "...", "detail": {...}},
    {"id": 7, "name": "downstream-consumer-dryrun", "verdict": "...", "detail": {...}},
    {"id": 8, "name": "red-on-mutation-3probe", "verdict": "...", "detail": {...}}
  ],
  "overall_verdict": "PASS|FAIL|BLOCKED",
  "failed_receipts": [...],
  "blocked_receipts": [...]
}
```

Write path: `active/verification/preflight-receipts-<workflow_symbolic_name>-<YYYY-MM-DD>.json`. Use the symbolic name when available (e.g., `WF-11`); fall back to the n8n ID. If a file at that path already exists for today, append a `-<HHMMSS>` suffix before `.json` (multiple fires/day are expected during iteration).

### Step 15 — Blocking message

If `overall_verdict ≠ PASS`, emit a blocking message to stdout:

```
PRE-FLIGHT GATE: <overall_verdict>
  Workflow: <workflow_symbolic_name> (<workflow_id>)
  Target: <target_change_ref>
  Receipt: <path written in Step 14>

  Failed receipts:
    - #<id> <name>: <verdict> — <detail.summary>
      Remediation: <pointer to spec section or MEMORY entry>

  Blocked receipts:
    - #<id> <name>: <verdict> — <blocker>

  DO NOT proceed to apply phase. Resolve receipts and re-run.
```

Additionally, if `bash claudex/scripts/doctor.sh` reports a Codex rate-limit active (per Phase 7 Round 3 LOW finding), emit `BLOCKED_CODEX_RATELIMITED` as a top-level annotation — the downstream claudex review cannot consume this receipt until the rate-limit clears, so the operator should either wait or escalate to a manual reviewer.

### Step 16 — Return summary

Return to caller (terminal stdout):

- Absolute receipt JSON path
- `overall_verdict` (one of `PASS`, `FAIL`, `BLOCKED`)
- One-line summary `"<n_pass>/<n_fired> receipts PASS, <n_skipped> skipped"`
- If `PASS`: explicit "Apply phase unblocked" line
- If `FAIL` or `BLOCKED`: explicit "Apply phase BLOCKED" line + receipt path for follow-up

## Degradation policy

The gate is opinionated: when a tool/MCP is unavailable, the affected receipt is **BLOCKED**, not skipped. A blocked receipt does not silently pass.

| Condition | Verdict | Behaviour |
|---|---|---|
| n8n MCP unavailable | `BLOCKED_TOOL_UNAVAILABLE` (tool=`n8n-direct`) | Halt; do not infer health from cached data. |
| BQ probe unavailable (SA JWT mint fails) | `BLOCKED_TOOL_UNAVAILABLE` → fallback to `Round5-BQLookup-Probe` n8n workflow (look up its ID in the latest handoff) per spec §"Degraded BQ probe path". If the fallback also fails, halt. | |
| Pinecone MCP unavailable | `BLOCKED_TOOL_UNAVAILABLE` (tool=`pinecone`) | Receipt #5 blocked. No Pinecone fallback. |
| Slack signing-secret unavailable | `BLOCKED_TOOL_UNAVAILABLE` (tool=`slack-sig`) | Receipt #6 blocked. Operator must resolve before apply. |
| Codex CLI rate-limited (per Phase 7 Round 3 LOW finding) | `BLOCKED_CODEX_RATELIMITED` top-level annotation | Receipt JSON still written; downstream claudex review is the consumer that's blocked, not this skill. Operator may either wait or escalate to a manual human review. |
| Synthetic fixture missing for the target workflow | `BLOCKED_FIXTURE_MISSING` | Per D7, each migration must add ≥1 fixture; halt and direct the operator to author one. |

The gate's design intent: **a BLOCKED receipt is louder than a passed one**. The operator's job is to resolve the blocker, not work around it.

## Fixture library

Canonical fixtures live in `active/verification/fixtures/`. The gate picks fixtures by matching the workflow symbolic name and the change class.

**Sub-fixture #1** — `active/verification/fixtures/krez-phase-1-seed.json`:
- The four LLM-summarized Krez records under conf `53dd312108056fb1`, captured 2026-05-07.
- Use class: any WF-11 / WF-13 change that processes non-Meet content (manual transcript ingest, Drive-folder watch surface, classification mutations).

**Sub-fixture #2** — the 10 `wf11-node14a-*` audit JSONs in `active/verification/`:
- Captured during the Node 14 short-circuit fix iteration; each one represents a distinct silent-drop-bug class.
- Use class: any WF-11 change touching Nodes 13/14/14a/14b or the action_type enum surface.

**Per Deviation #7**: each new migration **must** add its own fixture before the gate will permit `PASS` on that migration. The gate requires ≥1 fixture per migration but **does not** require it to be Krez-derived — a Wave-2.1 `action_type` ALTER must add a Wave-2.1 fixture; it cannot reuse the Krez fixture as proof.

Fixture file convention: `active/verification/fixtures/<migration-slug>-seed.json`, where `<migration-slug>` matches the `target_change_ref` slug (e.g., `wave2.1-action-type-alter-seed.json`).

## Examples

### Example 1 — Full 9-receipt gate (Wave 2.1 ALTER touching conference_ledger)

```
/sb-preflight-receipts WF-11 "Wave 2.1 action_type ALTER"
```

Behaviour: all 9 receipts fire (Receipt #0 fires because target touches `conference_ledger`). Skill resolves WF-11 → workflow ID via the handoff name table, computes input fingerprint over the WF-11 JSON + post-ALTER `conference_ledger` schema + `wave2.1-action-type-alter-seed.json`, then walks Steps 4-12 sequentially. Writes `active/verification/preflight-receipts-WF-11-2026-05-11.json` and prints the overall verdict.

### Example 2 — Auto-inferred target ref from current git diff

```
/sb-preflight-receipts IVkTrwmXcpuGDu6J
```

Behaviour: skill takes the n8n ID literal, captures current branch + top-3 changed files via Step 2's `git diff --stat main...HEAD`, and synthesizes the `target_change_ref` (e.g., `"feature/wf-11-meet-recording-sync :: workflows/wf-11.json, docs/Implementation_Plan.md, reports/i-ll-be-attaching-you-sequential-meerkat.md"`). Useful when iterating quickly on a branch and the operator hasn't named the change yet.

### Example 3 — Minimal probe for a non-ledger workflow

```
/sb-preflight-receipts V-6
```

Behaviour: V-6 doesn't touch `conference_ledger`, so Receipt #0 records `verdict: "SKIPPED"`. V-6 also doesn't mutate operator-visible state (it's a verification probe), so Receipt #8 records `verdict: "SKIPPED"`. Receipts #1–#7 fire normally. Receipt JSON shows `7/9 PASS, 2 skipped`.

## Output

The skill emits three things:

1. **Receipt JSON file** at `active/verification/preflight-receipts-<workflow>-<YYYY-MM-DD>.json` (absolute path printed to stdout). This is the artifact downstream consumers (claudex reviewers, `/sb-closeout`, the apply executor) grep for. The JSON shape matches the V-6 / F-7 audit JSON patterns documented in spec §"Receipt JSON schema".

2. **Console summary** — overall verdict + per-receipt one-liner table. The operator reads this synchronously to decide next action.

3. **Blocking error message** (only if `overall_verdict ≠ PASS`) — a multi-line block per Step 15 listing failed/blocked receipts with remediation pointers (spec section references and MEMORY entry references). The apply phase is contractually blocked until the receipt JSON shows `overall_verdict: "PASS"`.

---

## Cross-references

- **Spec**: `docs/SingleBrain_PreFlight_LiveSurface_Gate.md` — Wave-1 deliverable W1.2; this skill IMPLEMENTS that spec verbatim.
- **Charter**: `docs/SingleBrain_Substrate_Charter_v0.md` §5 Guardrail substrate — framing for why receipts are a substrate, not a checklist.
- **Plan**: `reports/i-ll-be-attaching-you-sequential-meerkat.md` §11.3.2 (Phase 11 Delta 2 — 9-receipt amendment).
- **MEMORY**: `feedback_live_surface_receipts.md` — the Krez Phase 1 lesson that motivates this skill.
- **MEMORY**: `feedback_red_on_mutation_preflight.md` — Receipt #8 design rationale.
- **MEMORY**: `feedback_dual_probe_structural_blocker.md` — empirical grounding for the 3-probe pattern in Receipt #8.
- **MEMORY**: `feedback_sa_jwt_oneshot_workflow_pattern.md` — BQ probe execution pattern used by Receipts #0, #3, #4.
- **MEMORY**: `feedback_validate_node_pre_apply.md` — why R3 doesn't catch runtime-mode bugs (this skill is the gate that does).
