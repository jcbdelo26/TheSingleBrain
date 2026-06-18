> ⚠️ HISTORICAL PRE-FIRE ARTIFACT — Krez Phase 1 ingest landed 2026-05-06 / 2026-05-07; recovered via Fix A + Fix E. Superseded by [Deviation #7](../docs/SingleBrain_SOP_Deviations.md) + [Handoff 2026-05-07](../docs/SingleBrain_Handoff_2026_05_07.md) for current state. **Do not execute or copy as current runbook** — known-stale internal checklists/status lines remain intentionally preserved for forensic / replay context.

# Krez-Registry-Insert-OneShot — Workflow JSON Draft (v5)

**Companion to**: [`reports/chris-daigle-our-chief-tingly-hopcroft.md`](chris-daigle-our-chief-tingly-hopcroft.md) (the v5 plan), [`reports/krez-fire-prep-2026-05-06.md`](krez-fire-prep-2026-05-06.md) (operator inputs + computed values)
**Status**: PRE-FIRE DRAFT — awaiting R3 (validate_node) + explicit operator authorization to create+activate+fire on production n8n
**Date**: 2026-05-07
**Target n8n instance**: `https://chiefaiofficer.app.n8n.cloud` (shared production)
**Workflow name (proposed)**: `Krez-Registry-Insert-OneShot (2026-05-07)`
**Webhook path (proposed)**: `krez-registry-insert-2026-05-07`
**SA**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com` (BigQuery scope, no DWD impersonation needed for BQ)

---

## What this workflow does

1. **Schema probe** — `INFORMATION_SCHEMA.COLUMNS` query to check whether `archive_enforcement` column exists on `client_folder_registry` (Layer-2 v1 T+0 verification). If yes → Branch A INSERT (4 columns). If no → Branch B INSERT (3 columns; default-NULL behavior preserved).
2. **SELECT-guard** — query for `domain_key='krezgroup.com'`. If row already exists → idempotent skip with `overall_pass: true, skipped: true`. (Defends against accidental re-fires.)
3. **DML INSERT** — `INSERT INTO client_folder_registry (...) VALUES ('krezgroup.com', '1dMLHhlUJkIqWq7fcb0ggiA45ucX00Utc', CURRENT_TIMESTAMP() [, NULL])` via `bigquery.googleapis.com/bigquery/v2/projects/.../queries` endpoint (DML, not streaming insertAll — atomic, no streaming buffer).
4. **Post-verify** — re-query for the inserted row; confirm `row_count=1`. Returns full diagnostic JSON.

**Idempotency**: SELECT-guard + DML-INSERT semantics. Re-fire is safe (skips on existing row).
**Rollback**: `DELETE FROM client_folder_registry WHERE domain_key='krezgroup.com' AND archive_enforcement IS NULL` via `9HBb8qpLat1hdVnL` clone (matches plan's I5 rollback guard).
**Effective time**: <2 sec; DML is atomic, no streaming buffer.

---

## What this workflow does NOT do

- Does NOT insert into `domain_alias` (operator confirmed no Krez alternate domains; skipped per fire-prep input #2)
- Does NOT touch `conference_ledger` or `Pinecone` (those are the ingest workflow's job)
- Does NOT activate any other workflow
- Does NOT have a Schedule trigger (webhook only; manual single-fire)

---

## Workflow JSON (n8n_create_workflow payload preview)

```jsonc
{
  "name": "Krez-Registry-Insert-OneShot (2026-05-07)",
  "nodes": [
    {
      "id": "webhook",
      "name": "Webhook Trigger",
      "type": "n8n-nodes-base.webhook",
      "typeVersion": 2,
      "position": [240, 300],
      "parameters": {
        "httpMethod": "POST",
        "path": "krez-registry-insert-2026-05-07",
        "responseMode": "responseNode",
        "options": {}
      },
      "onError": "continueRegularOutput",
      "alwaysOutputData": true
    },
    {
      "id": "register",
      "name": "Insert Krez Registry Row",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [460, 300],
      "parameters": {
        "jsCode": "<see jsCode block below>"
      }
    },
    {
      "id": "respond",
      "name": "Respond to Webhook",
      "type": "n8n-nodes-base.respondToWebhook",
      "typeVersion": 1,
      "position": [680, 300],
      "parameters": {
        "respondWith": "json",
        "responseBody": "={{ JSON.stringify($json) }}"
      }
    }
  ],
  "connections": {
    "Webhook Trigger": {
      "main": [[{"node": "Insert Krez Registry Row", "type": "main", "index": 0}]]
    },
    "Insert Krez Registry Row": {
      "main": [[{"node": "Respond to Webhook", "type": "main", "index": 0}]]
    }
  },
  "settings": {
    "executionOrder": "v1",
    "saveDataErrorExecution": "all",
    "saveDataSuccessExecution": "all",
    "saveManualExecutions": true
  }
}
```

## Code-node `jsCode` (full body)

```javascript
const crypto = require('crypto');

const SA_EMAIL = 'n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com';
const TOKEN_URI = 'https://oauth2.googleapis.com/token';
const BQ_SCOPE = 'https://www.googleapis.com/auth/bigquery';
const PROJECT_ID = 'high-bee-492616-f4';
const DATASET_ID = 'single_brain_audit';

const KREZ_DOMAIN = 'krezgroup.com';
const KREZ_FOLDER_ID = '1dMLHhlUJkIqWq7fcb0ggiA45ucX00Utc';

const SA_PRIVATE_KEY = Buffer.from(
  $vars.SA_PEM_B64_1 + $vars.SA_PEM_B64_2 + $vars.SA_PEM_B64_3, 'base64'
).toString();
if (!SA_PRIVATE_KEY || !SA_PRIVATE_KEY.includes('PRIVATE KEY')) {
  throw new Error('PEM decode failed');
}

function buildJWT() {
  const jwtNow = Math.floor(Date.now() / 1000);
  const header = { alg: 'RS256', typ: 'JWT' };
  const payload = { iss: SA_EMAIL, scope: BQ_SCOPE, aud: TOKEN_URI, iat: jwtNow, exp: jwtNow + 3600 };
  const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
  const unsigned = `${b64(header)}.${b64(payload)}`;
  const sign = crypto.createSign('RSA-SHA256');
  sign.update(unsigned);
  return `${unsigned}.${sign.sign(SA_PRIVATE_KEY, 'base64url')}`;
}

let bqToken;

async function runQuery(label, sql) {
  const t0 = Date.now();
  try {
    const resp = await helpers.httpRequest({
      method: 'POST',
      url: `https://bigquery.googleapis.com/bigquery/v2/projects/${PROJECT_ID}/queries`,
      headers: { Authorization: `Bearer ${bqToken}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: sql, useLegacySql: false, timeoutMs: 60000 })
    });
    const parsed = typeof resp === 'string' ? JSON.parse(resp) : resp;
    return {
      label, ok: true, durationMs: Date.now() - t0,
      jobComplete: parsed.jobComplete,
      jobId: parsed.jobReference && parsed.jobReference.jobId,
      statementType: parsed.statistics && parsed.statistics.query && parsed.statistics.query.statementType,
      dmlAffectedRowCount: parsed.numDmlAffectedRows,
      rows: parsed.rows || null,
      schema: parsed.schema || null
    };
  } catch (e) {
    return { label, ok: false, durationMs: Date.now() - t0, error: e.message || String(e), httpCode: e.httpCode || null };
  }
}

const t0 = Date.now();

// Token exchange
let jwt;
try { jwt = buildJWT(); } catch (e) {
  return [{ json: { workflow: 'Krez-Registry-Insert-OneShot', overall_pass: false, stage: 'jwt_build', error: e.message || String(e), elapsed_ms: Date.now() - t0 } }];
}

let tokenResp;
try {
  tokenResp = await helpers.httpRequest({
    method: 'POST',
    url: TOKEN_URI,
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=${jwt}`,
    json: true
  });
} catch (e) {
  return [{ json: { workflow: 'Krez-Registry-Insert-OneShot', overall_pass: false, stage: 'token_exchange', error: e.message || String(e), elapsed_ms: Date.now() - t0 } }];
}
if (!tokenResp || !tokenResp.access_token) {
  return [{ json: { workflow: 'Krez-Registry-Insert-OneShot', overall_pass: false, stage: 'token_exchange', error: 'no access_token in response', elapsed_ms: Date.now() - t0 } }];
}
bqToken = tokenResp.access_token;

// Step 1: Schema probe — confirm whether archive_enforcement column exists (Layer-2 v1 T+0 verification)
const schemaSql = `SELECT column_name FROM \`${PROJECT_ID}.${DATASET_ID}.INFORMATION_SCHEMA.COLUMNS\` WHERE table_name = 'client_folder_registry' ORDER BY ordinal_position`;
const schemaCheck = await runQuery('schema_probe', schemaSql);
if (!schemaCheck.ok) return [{ json: { workflow: 'Krez-Registry-Insert-OneShot', overall_pass: false, stage: 'schema_probe', schema_check: schemaCheck, elapsed_ms: Date.now() - t0 } }];
const columns = (schemaCheck.rows || []).map(r => r.f[0].v);
const hasArchiveEnforcement = columns.includes('archive_enforcement');

// Step 2: SELECT-guard — does Krez domain already exist?
const checkSql = `SELECT domain_key, drive_folder_id, created_at FROM \`${PROJECT_ID}.${DATASET_ID}.client_folder_registry\` WHERE domain_key = '${KREZ_DOMAIN}' LIMIT 1`;
const preCheck = await runQuery('pre_check', checkSql);
if (!preCheck.ok) return [{ json: { workflow: 'Krez-Registry-Insert-OneShot', overall_pass: false, stage: 'pre_check', pre_check: preCheck, elapsed_ms: Date.now() - t0 } }];

if (preCheck.rows && preCheck.rows.length > 0) {
  return [{ json: {
    workflow: 'Krez-Registry-Insert-OneShot',
    overall_pass: true,
    skipped: true,
    reason: 'Krez domain already exists in client_folder_registry — idempotent skip',
    existing_row: preCheck.rows[0],
    schema_columns: columns,
    has_archive_enforcement: hasArchiveEnforcement,
    elapsed_ms: Date.now() - t0
  } }];
}

// Step 3: INSERT (Branch B if archive_enforcement absent; Branch A if present)
let insertSql;
if (hasArchiveEnforcement) {
  insertSql = `INSERT INTO \`${PROJECT_ID}.${DATASET_ID}.client_folder_registry\` (domain_key, drive_folder_id, created_at, archive_enforcement) VALUES ('${KREZ_DOMAIN}', '${KREZ_FOLDER_ID}', CURRENT_TIMESTAMP(), NULL)`;
} else {
  insertSql = `INSERT INTO \`${PROJECT_ID}.${DATASET_ID}.client_folder_registry\` (domain_key, drive_folder_id, created_at) VALUES ('${KREZ_DOMAIN}', '${KREZ_FOLDER_ID}', CURRENT_TIMESTAMP())`;
}
const insertResult = await runQuery('insert', insertSql);
if (!insertResult.ok) return [{ json: { workflow: 'Krez-Registry-Insert-OneShot', overall_pass: false, stage: 'insert', insert_result: insertResult, branch: hasArchiveEnforcement ? 'A' : 'B', schema_columns: columns, elapsed_ms: Date.now() - t0 } }];

// Step 4: Post-verify
const postCheck = await runQuery('post_verify', checkSql);

return [{ json: {
  workflow: 'Krez-Registry-Insert-OneShot',
  overall_pass: !!(postCheck.ok && postCheck.rows && postCheck.rows.length === 1),
  branch: hasArchiveEnforcement ? 'A (archive_enforcement present)' : 'B (omitted; Layer-2 v1 not yet applied)',
  schema_columns: columns,
  insert_result: insertResult,
  post_verify: postCheck,
  elapsed_ms: Date.now() - t0,
  inserted: { domain_key: KREZ_DOMAIN, drive_folder_id: KREZ_FOLDER_ID }
} }];
```

---

## R1 Self-review (this draft, 2026-05-07)

✅ **JWT pattern**: matches scaffold `9HBb8qpLat1hdVnL` exactly (same SA, same TOKEN_URI, same b64url-encoded RS256 sign)
✅ **Scope**: `https://www.googleapis.com/auth/bigquery` — granted to SA via IAM (per CLAUDE.md SA capabilities; same scope used in P2 DDL scaffold)
✅ **DML INSERT via queries endpoint**: same endpoint pattern as scaffold's CREATE TABLE — `bigquery.jobs.create` permission confirmed via Round 5 P2 DDL exec 22714 (1.95s, 3 CREATE TABLE PASS)
✅ **httpRequest body shape**: `JSON.stringify({...})` not shorthand (per CLAUDE.md n8n gotcha §"HTTP Request v4.4 JSON body serialization")
✅ **SELECT-guard before INSERT**: prevents duplicate row on accidental re-fire
✅ **Schema probe before INSERT**: dynamically branches A/B based on Layer-2 v1 T+0 status — adapts safely without operator decision
✅ **Branch B path for current state**: Layer-2 v1 T+0 not yet applied (per memory); workflow auto-selects Branch B (3-column INSERT)
✅ **Error handling**: every stage returns structured error JSON with stage label + diagnostic; no silent failures
✅ **Idempotency**: SELECT-guard + DML-INSERT atomic; re-fire is safe
✅ **Single-letter-variable risk**: `bqToken` declared at function scope (let, then assigned after token exchange) so `runQuery` can use it without param drilling

⚠️ **String interpolation in SQL**: `KREZ_DOMAIN` and `KREZ_FOLDER_ID` are hardcoded constants (not user input), so SQL injection risk is nil. But pattern is fragile if extended — Phase 2 WF-14 should use parameterized queries.

---

## R3 (validate_node) — RAN 2026-05-07

| Node | Verdict | Notes |
|---|---|---|
| `nodes-base.webhook` v2 | ✅ VALID + 1 best-practice warning | Autofix recommended: `onError: "continueRegularOutput"` + `alwaysOutputData: true`. **Folded into workflow JSON above** (added to webhook node parameters). |
| `nodes-base.code` v2 | ✅ VALID with return-statement check | Static gate confirmed (workflow JS has multiple `return [{ json: {...} }]` statements). Runtime correctness is owned by synthetic-fire (CLAUDE.md `feedback_validate_node_pre_apply.md` — static gate has runtime gap). |
| `nodes-base.respondToWebhook` v1 | ✅ VALID, no warnings | `respondWith: 'json'` + `responseBody` expression valid. |

**R3 verdict: PASS** — all three node types pass static validation. Webhook autofix folded in. Code-node runtime correctness deferred to synthetic-fire gate.

---

## R2 (Codex `/co-validate`) — optional escalation

Plan v5 says R2 is part of the verification ladder for the ingest workflow. For the registry workflow (much simpler, single DML INSERT), R2 may be over-discipline. Operator can choose to skip R2 for registry-insert and reserve it for the ingest workflow. *Recommend: skip R2 for registry-insert; run R2 for ingest.*

---

## R7 (privacy-compliance-checker) — N/A

Registry insert is a 3-column metadata write (domain → folder mapping). No PII. R7 not needed for this workflow.

---

## Operator authorization required

To proceed, operator authorizes:

1. **Create** workflow on production n8n (`https://chiefaiofficer.app.n8n.cloud`) with this exact JSON
2. **Activate** workflow (exposes webhook URL)
3. **Fire** webhook URL once (POST to `https://chiefaiofficer.app.n8n.cloud/webhook/krez-registry-insert-2026-05-07`)
4. **Read** response (full diagnostic JSON returned by Code node)
5. **Deactivate** workflow post-fire

Steps 1-5 are sequential; total fire window <30 sec. Workflow stays inactive after fire (one-shot pattern).

**Rollback** (if needed): clone `9HBb8qpLat1hdVnL`, swap SQL for `DELETE FROM \`high-bee-492616-f4.single_brain_audit.client_folder_registry\` WHERE domain_key='krezgroup.com' AND archive_enforcement IS NULL`. Effective in <2 sec (DML is atomic, no streaming buffer).
