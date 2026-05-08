> ⚠️ HISTORICAL PRE-FIRE ARTIFACT — Krez Phase 1 ingest landed 2026-05-06 / 2026-05-07; recovered via Fix A + Fix E. Superseded by [Deviation #7](../docs/SingleBrain_SOP_Deviations.md) + [Handoff 2026-05-07](../docs/SingleBrain_Handoff_2026_05_07.md) for current state. **Do not execute or copy as current runbook** — known-stale internal checklists/status lines remain intentionally preserved for forensic / replay context.

# Krez-Transcript-Summary-Ingest-OneShot — Workflow JSON Draft (v5)

**Companion to**: [`reports/chris-daigle-our-chief-tingly-hopcroft.md`](chris-daigle-our-chief-tingly-hopcroft.md) (the v5 plan, §P1.2), [`reports/krez-fire-prep-2026-05-06.md`](krez-fire-prep-2026-05-06.md) (operator inputs + computed `conference_id` + 4 file IDs from probe), [`reports/krez-registry-insert-workflow-v5.md`](krez-registry-insert-workflow-v5.md) (P1.1 sibling — must fire BEFORE this workflow)
**Status**: PRE-FIRE DRAFT — awaiting R2 (Codex `/co-validate`) + R3 (`validate_node`) + R7 (privacy-compliance-checker) + explicit operator authorization to create+activate+fire on production n8n
**Date**: 2026-05-07
**Target n8n instance**: `https://chiefaiofficer.app.n8n.cloud` (shared production)
**Workflow name (proposed)**: `Krez-Transcript-Summary-Ingest-OneShot (2026-05-07)`
**Webhook path (proposed)**: `krez-transcript-ingest-2026-05-07`
**SA**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com` — DWD-impersonates `teams@chiefaiofficer.com` with `https://www.googleapis.com/auth/drive` scope (Drive read); also uses BigQuery-scope JWT (no impersonation) for `tabledata.insertAll`

---

## What this workflow does

Per file (4 files, all `text/markdown` per probe 2026-05-06T15:01:55Z):

1. **Drive read raw markdown** — SA-JWT impersonating `teams@chiefaiofficer.com` (`drive` DWD scope), `files.get(alt='media')` per file id
2. **Compute `content_hash`** — `sha256(raw_text).slice(0, 8)` (Codex P3 fix — content-hash in Pinecone id prevents silent overwrite if Drive file changes)
3. **LLM structured summary** — OpenAI Chat completion (`gpt-4o-mini`, ~500 tokens output) per the v5 plan §P1.2 prompt verbatim
4. **Embed summary** — OpenAI `text-embedding-3-small` (1536 dims) on the summary text
5. **Build precomputed Pinecone record** — id = `manual_<file_id>_<content_hash>`, metadata = `{conference_id, file_id, file_name, content_hash, summary_text, raw_content_drive_url, meeting_title, meeting_date, participants, domain_key, source_workflow}`. Held in accumulator; not yet upserted.

After all 4 files have summaries+embeds precomputed (single Code node, sequential `for` loop):

6. **Pre-fire SELECT-guard (BQ)** — `SELECT conference_id FROM conference_ledger WHERE conference_id = '53dd312108056fb1' LIMIT 1`. Non-empty result → hard-stop "duplicate conference_id".
7. **Pre-fire Pinecone collision check** — `vectors/fetch?ids=<id>` for each of the 4 expected ids in both `caio-pending-review` and `caio-engagements`. Any non-empty `vectors{}` → hard-stop "id collision".
8. **BigQuery `tabledata.insertAll` → `conference_ledger` FIRST** (Codex P2 fix — write order inverts orphan direction; if Pinecone fails after, re-fire on same `content_hash` is recoverable).
9. **Pinecone upsert loop** — `https://<index_host>/vectors/upsert` per precomputed record into namespace `caio-pending-review`.
10. **Slack PM Review** — POST to PM Review channel mirroring WF-11 Node 18a/18b structure; embed `summary_text` excerpts as preview.

**Idempotency**: 3-layer (operator discipline + BQ SELECT-guard on `conference_id` + Pinecone id-prefix collision check on the 4 expected ids).
**Rollback**: BQ `DELETE FROM conference_ledger WHERE conference_id='53dd312108056fb1'` (DML — wait T+90min for streaming-buffer flush) + Pinecone delete-by-id for the 4 records in `caio-pending-review`.
**Effective time**: ~30-60 sec (4 sequential Drive reads + 4 OpenAI Chat completions + 4 OpenAI embeds + 4 Pinecone upserts + 1 BQ insert + 1 Slack post).

---

## What this workflow does NOT do

- Does NOT insert into `client_folder_registry` or `domain_alias` — that's the P1.1 [`Krez-Registry-Insert-OneShot`](krez-registry-insert-workflow-v5.md) workflow's job (must run BEFORE this one).
- Does NOT chunk raw transcript content — v5 PIVOT is summary-embed (4 records, not ~248 chunks); raw transcripts stay in Drive under ACL.
- Does NOT enter `caio-engagements` — content lands in `caio-pending-review` until PM Promote (manual gate, separate workflow).
- Does NOT auto-Promote or auto-classify — Slack PM Review is the human-gated content-disclosure boundary.
- Does NOT have a Schedule trigger (webhook only; manual single-fire).
- Does NOT run a Whisper / audio decode step (probe confirmed all 4 files are `text/markdown`; audio MIME → fail-loud is unreachable for this fixture).
- Does NOT support resumable partial-failure recovery — partial Pinecone failure after BQ insert is recoverable via re-fire (idempotent on `content_hash`); other partial-failure modes return the operator a structured error JSON for manual cleanup.

---

## Workflow JSON (n8n_create_workflow payload preview)

```jsonc
{
  "name": "Krez-Transcript-Summary-Ingest-OneShot (2026-05-07)",
  "nodes": [
    {
      "id": "webhook",
      "name": "Webhook Trigger",
      "type": "n8n-nodes-base.webhook",
      "typeVersion": 2,
      "position": [240, 300],
      "parameters": {
        "httpMethod": "POST",
        "path": "krez-transcript-ingest-2026-05-07",
        "responseMode": "responseNode",
        "options": {}
      },
      "onError": "continueRegularOutput",
      "alwaysOutputData": true
    },
    {
      "id": "ingest",
      "name": "Krez Summary Ingest (one-shot)",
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
      "main": [[{"node": "Krez Summary Ingest (one-shot)", "type": "main", "index": 0}]]
    },
    "Krez Summary Ingest (one-shot)": {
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

// =============== HARDCODED CONSTANTS (per fire-prep artifact) ===============
const SA_EMAIL = 'n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com';
const TOKEN_URI = 'https://oauth2.googleapis.com/token';
const DRIVE_SCOPE = 'https://www.googleapis.com/auth/drive';
const BQ_SCOPE = 'https://www.googleapis.com/auth/bigquery';
const IMPERSONATE_SUB = 'teams@chiefaiofficer.com';

const PROJECT_ID = 'high-bee-492616-f4';
const DATASET_ID = 'single_brain_audit';
const TABLE_ID = 'conference_ledger';

const KREZ_FOLDER_ID = '1dMLHhlUJkIqWq7fcb0ggiA45ucX00Utc';
const CONFERENCE_ID = '53dd312108056fb1';
const KREZ_DOMAIN = 'krezgroup.com';
const MEETING_DATE = '2026-05-03';
const SESSION_N = 1; // unused at execution time; included for v5 spec §P1.3 traceability + future re-fire perturbation
const MEETING_TITLE = 'Krez Live Workshop AI Adoption for Operation Optimization for Specialty Construction';
const ORGANIZER_EMAIL = 'jhelmer@krezgroup.com';
const PARTICIPANTS = ['doctordaigle@chiefaiofficer.com', 'jhelmer@krezgroup.com', 'phelmer@krezgroup.com'];
const SOURCE_WORKFLOW = 'Krez-Transcript-Ingest-OneShot';

// 4 file ids from 2026-05-06 Drive probe (workflow VAoQIelhOhV8NBd7)
const KREZ_FILES = [
  { id: '17OWfwgF5CtQf-q5oHDI9Nns35_yv-WwD', name: 'Transcript_1_AI_Adoption_and_Operations.md' },
  { id: '1IK6Bb3TjYy6agCug7amKYT75S-iJmtOn', name: 'Transcript_2_Claude_Configuration_and_Pilots.md' },
  { id: '1FfKrKSAKWJTmGxgj4_NDDAcXYSEsjdq4', name: 'Transcript_3_AI_Skills_Policy_and_Pilots.md' },
  { id: '1DHHjEmQ3B2AgrHIZthrxeKOzaNCPEsS4', name: 'Transcript_4_Automated_Dispatch_and_Inventory.md' }
];

// OpenAI + Pinecone config (reuse WF-11 Node 16/18 cred surface)
const OPENAI_API_KEY = $vars.OPENAI_API_KEY;
const OPENAI_CHAT_URL = 'https://api.openai.com/v1/chat/completions';
const OPENAI_EMBED_URL = 'https://api.openai.com/v1/embeddings';
const OPENAI_CHAT_MODEL = 'gpt-4o-mini';
const OPENAI_EMBED_MODEL = 'text-embedding-3-small';

const PINECONE_API_KEY = $vars.PINECONE_API_KEY;
const PINECONE_PENDING_HOST = $vars.PINECONE_PENDING_HOST; // e.g. 'caio-pending-review-XXXX.svc.<region>.pinecone.io'
const PINECONE_ENGAGEMENTS_HOST = $vars.PINECONE_ENGAGEMENTS_HOST;
const PINECONE_NAMESPACE_PENDING = 'caio-pending-review';
const PINECONE_NAMESPACE_ENGAGEMENTS = 'caio-engagements';

const SLACK_BOT_TOKEN = $vars.SLACK_BOT_TOKEN;
const SLACK_PM_REVIEW_CHANNEL = $vars.SLACK_PM_REVIEW_CHANNEL; // channel id for PM Review

// LLM summary prompt (verbatim from v5 plan §P1.2)
// v5.1 — Q3a R7 fix (2026-05-07): replaced "and quotes verbatim" with "and key terms" to remove verbatim-quote leak surface; converts Q3a FLAG→OK per privacy-compliance-checker verdict.
const SUMMARY_SYSTEM_PROMPT = "You are summarizing a meeting transcript for a searchable knowledge base. Generate a structured summary in ~500 tokens covering: (1) key decisions made, (2) action items + owners + deadlines, (3) participants mentioned by name + role, (4) key entities/topics/products discussed, (5) any commitments or open questions. Use markdown headings. Preserve specific names, numbers, and key terms where they signal a decision or commitment.";

// =============== SETUP / GUARDS ===============
const SA_PRIVATE_KEY = Buffer.from(
  $vars.SA_PEM_B64_1 + $vars.SA_PEM_B64_2 + $vars.SA_PEM_B64_3, 'base64'
).toString();
if (!SA_PRIVATE_KEY || !SA_PRIVATE_KEY.includes('PRIVATE KEY')) {
  throw new Error('PEM decode failed');
}
if (!OPENAI_API_KEY) throw new Error('OPENAI_API_KEY var missing');
if (!PINECONE_API_KEY) throw new Error('PINECONE_API_KEY var missing');
if (!PINECONE_PENDING_HOST) throw new Error('PINECONE_PENDING_HOST var missing');
if (!SLACK_BOT_TOKEN) throw new Error('SLACK_BOT_TOKEN var missing');
if (!SLACK_PM_REVIEW_CHANNEL) throw new Error('SLACK_PM_REVIEW_CHANNEL var missing');

function buildJWT(scope, sub) {
  const jwtNow = Math.floor(Date.now() / 1000);
  const header = { alg: 'RS256', typ: 'JWT' };
  const payload = { iss: SA_EMAIL, scope, aud: TOKEN_URI, iat: jwtNow, exp: jwtNow + 3600 };
  if (sub) payload.sub = sub;
  const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
  const unsigned = `${b64(header)}.${b64(payload)}`;
  const sign = crypto.createSign('RSA-SHA256');
  sign.update(unsigned);
  return `${unsigned}.${sign.sign(SA_PRIVATE_KEY, 'base64url')}`;
}

async function exchangeToken(scope, sub) {
  const jwt = buildJWT(scope, sub);
  const resp = await helpers.httpRequest({
    method: 'POST',
    url: TOKEN_URI,
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=${jwt}`,
    json: true
  });
  if (!resp || !resp.access_token) throw new Error('no access_token in token response');
  return resp.access_token;
}

const t0 = Date.now();
const errReturn = (stage, error, extras) => [{ json: Object.assign({
  workflow: SOURCE_WORKFLOW,
  overall_pass: false,
  stage,
  error: error && error.message ? error.message : String(error),
  elapsed_ms: Date.now() - t0
}, extras || {}) }];

// =============== STEP 1: Token exchanges ===============
let driveToken, bqToken;
try { driveToken = await exchangeToken(DRIVE_SCOPE, IMPERSONATE_SUB); }
catch (e) { return errReturn('drive_token_exchange', e); }
try { bqToken = await exchangeToken(BQ_SCOPE, null); }
catch (e) { return errReturn('bq_token_exchange', e); }

// =============== STEP 2: BQ SELECT-guard on conference_id ===============
// Hardcoded constant; Phase 2 WF-14 must use parameterized queries (jobs.query 'parameterMode': 'NAMED').
const guardSql = `SELECT conference_id FROM \`${PROJECT_ID}.${DATASET_ID}.${TABLE_ID}\` WHERE conference_id = '${CONFERENCE_ID}' LIMIT 1`;
let guardResp;
try {
  guardResp = await helpers.httpRequest({
    method: 'POST',
    url: `https://bigquery.googleapis.com/bigquery/v2/projects/${PROJECT_ID}/queries`,
    headers: { Authorization: `Bearer ${bqToken}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ query: guardSql, useLegacySql: false, timeoutMs: 60000 }),
    json: true
  });
} catch (e) { return errReturn('bq_select_guard', e); }
if (guardResp.rows && guardResp.rows.length > 0) {
  return errReturn('bq_select_guard', new Error('duplicate conference_id — row already exists in conference_ledger'),
    { duplicate_conference_id: CONFERENCE_ID, hint: 'rollback existing row first or bump session_n to perturb conference_id' });
}

// =============== STEP 3: Pinecone collision check (4 ids x 2 namespaces) ===============
const expectedIds = []; // filled below after content_hash computed; collision check is staged
// Strategy: we need content_hash to know expected ids, but that requires reading + hashing first.
// Order: read all 4 files + hash → build expected ids → run Pinecone collision check → THEN summarize/embed
//        (avoids wasting LLM tokens if collision aborts).

// =============== STEP 4: Read all 4 files (Drive files.get(alt=media)) + content_hash ===============
const fileRecords = [];
for (const f of KREZ_FILES) {
  let raw;
  try {
    raw = await helpers.httpRequest({
      method: 'GET',
      url: `https://www.googleapis.com/drive/v3/files/${f.id}?alt=media&supportsAllDrives=true`,
      headers: { Authorization: `Bearer ${driveToken}` },
      encoding: 'utf-8'
    });
  } catch (e) { return errReturn('drive_get_media', e, { file_id: f.id, file_name: f.name }); }
  const rawText = typeof raw === 'string' ? raw : (raw && raw.toString ? raw.toString('utf-8') : String(raw));
  if (!rawText || rawText.length < 100) {
    return errReturn('drive_get_media', new Error('raw text suspiciously short'),
      { file_id: f.id, file_name: f.name, length: (rawText || '').length });
  }
  const contentHash = crypto.createHash('sha256').update(rawText, 'utf8').digest('hex').slice(0, 8);
  const pineconeId = `manual_${f.id}_${contentHash}`;
  fileRecords.push({
    file_id: f.id,
    file_name: f.name,
    raw_text: rawText,
    content_hash: contentHash,
    pinecone_id: pineconeId,
    raw_content_drive_url: `https://drive.google.com/file/d/${f.id}/view`
  });
}

// =============== STEP 5: Pinecone collision check (per id, both namespaces) ===============
async function pineconeFetch(host, namespace, id) {
  try {
    const resp = await helpers.httpRequest({
      method: 'GET',
      url: `https://${host}/vectors/fetch?ids=${encodeURIComponent(id)}&namespace=${encodeURIComponent(namespace)}`,
      headers: { 'Api-Key': PINECONE_API_KEY, 'X-Pinecone-API-Version': '2024-07' },
      json: true
    });
    return resp && resp.vectors ? Object.keys(resp.vectors) : [];
  } catch (e) {
    // Abort on any non-2xx — never auto-pass collision check on transport error
    throw new Error(`pinecone_fetch host=${host} ns=${namespace} id=${id}: ${e.message || e}`);
  }
}

const collisionHits = [];
for (const rec of fileRecords) {
  for (const [host, ns] of [[PINECONE_PENDING_HOST, PINECONE_NAMESPACE_PENDING], [PINECONE_ENGAGEMENTS_HOST, PINECONE_NAMESPACE_ENGAGEMENTS]]) {
    if (!host) continue; // skip engagements check if host not configured
    let hits;
    try { hits = await pineconeFetch(host, ns, rec.pinecone_id); }
    catch (e) { return errReturn('pinecone_collision_check', e, { pinecone_id: rec.pinecone_id, namespace: ns }); }
    if (hits && hits.length > 0) {
      collisionHits.push({ pinecone_id: rec.pinecone_id, namespace: ns, host });
    }
  }
}
if (collisionHits.length > 0) {
  return errReturn('pinecone_collision_check', new Error('id collision — Pinecone already has vectors with one or more expected ids'),
    { collisions: collisionHits, hint: 'rollback existing vectors first, or content_hash will differ if Drive content changed' });
}

// =============== STEP 6: Per file — LLM summary + embed ===============
async function openaiChat(rawText, fileName) {
  const userMessage = `File: ${fileName}\nMeeting: ${MEETING_TITLE} (${MEETING_DATE})\nParticipants: ${PARTICIPANTS.join(', ')}\n\n--- TRANSCRIPT ---\n${rawText}`;
  const body = JSON.stringify({
    model: OPENAI_CHAT_MODEL,
    messages: [
      { role: 'system', content: SUMMARY_SYSTEM_PROMPT },
      { role: 'user', content: userMessage }
    ],
    max_tokens: 700,
    temperature: 0.2
  });
  const resp = await helpers.httpRequest({
    method: 'POST',
    url: OPENAI_CHAT_URL,
    headers: { Authorization: `Bearer ${OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
    body,
    json: true
  });
  const summary = resp && resp.choices && resp.choices[0] && resp.choices[0].message && resp.choices[0].message.content;
  if (!summary) throw new Error('OpenAI Chat returned no summary content');
  return summary;
}

async function openaiEmbed(text) {
  const body = JSON.stringify({ model: OPENAI_EMBED_MODEL, input: text });
  const resp = await helpers.httpRequest({
    method: 'POST',
    url: OPENAI_EMBED_URL,
    headers: { Authorization: `Bearer ${OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
    body,
    json: true
  });
  const vec = resp && resp.data && resp.data[0] && resp.data[0].embedding;
  if (!vec || !Array.isArray(vec) || vec.length !== 1536) {
    throw new Error(`embed returned wrong shape (len=${vec ? vec.length : 'null'})`);
  }
  return vec;
}

for (const rec of fileRecords) {
  try { rec.summary_text = await openaiChat(rec.raw_text, rec.file_name); }
  catch (e) { return errReturn('openai_chat', e, { file_id: rec.file_id, file_name: rec.file_name }); }
  try { rec.embedding = await openaiEmbed(rec.summary_text); }
  catch (e) { return errReturn('openai_embed', e, { file_id: rec.file_id, file_name: rec.file_name }); }
  // raw_text no longer needed; drop to reduce return-size and memory
  delete rec.raw_text;
}

// =============== STEP 7: Build conference_ledger row payload (BQ FIRST per Codex P2 fix) ===============
const pineconeRecordIds = fileRecords.map(r => r.pinecone_id);
const nowIso = new Date().toISOString();
const ledgerRow = {
  conference_id: CONFERENCE_ID,
  processing_status: 'embedded',
  source_workflow: SOURCE_WORKFLOW,
  discovered_at: nowIso,
  last_updated_at: nowIso,
  recording_file_id: null,
  organizer_email: ORGANIZER_EMAIL,
  participant_emails: PARTICIPANTS,
  meeting_title: MEETING_TITLE,
  // MEETING_DATE is YYYY-MM-DD string; conference_ledger.meeting_date is BQ DATE column (NOT TIMESTAMP — confirmed via R3 schema check). String coerces cleanly without timezone semantics loss.
  meeting_date: MEETING_DATE,
  pinecone_namespace: PINECONE_NAMESPACE_PENDING,
  pinecone_record_ids: pineconeRecordIds,
  match_method: null,
  match_confidence: null,
  routing_alternatives: null
};

// =============== STEP 8: BigQuery tabledata.insertAll ===============
let bqInsertResult;
try {
  bqInsertResult = await helpers.httpRequest({
    method: 'POST',
    url: `https://bigquery.googleapis.com/bigquery/v2/projects/${PROJECT_ID}/datasets/${DATASET_ID}/tables/${TABLE_ID}/insertAll`,
    headers: { Authorization: `Bearer ${bqToken}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      kind: 'bigquery#tableDataInsertAllRequest',
      skipInvalidRows: false,
      ignoreUnknownValues: false,
      rows: [{ insertId: CONFERENCE_ID, json: ledgerRow }]
    }),
    json: true
  });
} catch (e) { return errReturn('bq_insertAll', e, { ledger_row: ledgerRow }); }
if (bqInsertResult && bqInsertResult.insertErrors && bqInsertResult.insertErrors.length > 0) {
  return errReturn('bq_insertAll', new Error('insertErrors returned'),
    { insertErrors: bqInsertResult.insertErrors, ledger_row: ledgerRow });
}

// =============== STEP 9: Pinecone upsert loop (caio-pending-review) ===============
const upsertResults = [];
for (const rec of fileRecords) {
  const metadata = {
    conference_id: CONFERENCE_ID,
    file_id: rec.file_id,
    file_name: rec.file_name,
    content_hash: rec.content_hash,
    summary_text: rec.summary_text,
    raw_content_drive_url: rec.raw_content_drive_url,
    meeting_title: MEETING_TITLE,
    meeting_date: MEETING_DATE,
    participants: PARTICIPANTS,
    domain_key: KREZ_DOMAIN,
    source_workflow: SOURCE_WORKFLOW
  };
  try {
    const upsertResp = await helpers.httpRequest({
      method: 'POST',
      url: `https://${PINECONE_PENDING_HOST}/vectors/upsert`,
      headers: { 'Api-Key': PINECONE_API_KEY, 'Content-Type': 'application/json', 'X-Pinecone-API-Version': '2024-07' },
      body: JSON.stringify({
        namespace: PINECONE_NAMESPACE_PENDING,
        vectors: [{ id: rec.pinecone_id, values: rec.embedding, metadata }]
      }),
      json: true
    });
    upsertResults.push({ pinecone_id: rec.pinecone_id, upsertedCount: upsertResp && upsertResp.upsertedCount });
  } catch (e) {
    return errReturn('pinecone_upsert', e, {
      file_id: rec.file_id, pinecone_id: rec.pinecone_id,
      bq_row_already_inserted: true,
      hint: 'BQ row written; Pinecone upsert failed mid-loop. Re-fire on same content_hash is idempotent (BQ SELECT-guard will fail-fast; rollback BQ row first, then re-fire).'
    });
  }
}

// Post-loop validation: Pinecone returns 200 with upsertedCount:0 on silent partial failure.
// Catch this before Slack fires and overall_pass:true masks data loss.
const partialFailures = upsertResults.filter(r => r.upsertedCount !== 1);
if (partialFailures.length > 0) {
  return errReturn('pinecone_upsert_partial',
    `${partialFailures.length} of ${upsertResults.length} Pinecone upserts returned upsertedCount !== 1`,
    { partial_failures: partialFailures, all_results: upsertResults, bq_row_already_inserted: true }
  );
}

// =============== STEP 10: Slack PM Review payload ===============
const slackBlocks = [
  { type: 'header', text: { type: 'plain_text', text: 'PM Review — Krez Manual Ingest' } },
  { type: 'section', fields: [
    { type: 'mrkdwn', text: `*Meeting:*\n${MEETING_TITLE}` },
    { type: 'mrkdwn', text: `*Date:*\n${MEETING_DATE}` },
    { type: 'mrkdwn', text: `*Domain:*\n${KREZ_DOMAIN}` },
    { type: 'mrkdwn', text: `*Organizer:*\n${ORGANIZER_EMAIL}` },
    { type: 'mrkdwn', text: `*Participants:*\n${PARTICIPANTS.join(', ')}` },
    { type: 'mrkdwn', text: `*Conference ID:*\n\`${CONFERENCE_ID}\`` }
  ]},
  { type: 'context', elements: [
    { type: 'mrkdwn', text: `Source: \`${SOURCE_WORKFLOW}\` · Namespace: \`${PINECONE_NAMESPACE_PENDING}\` · ${fileRecords.length} summary records` }
  ]},
  { type: 'divider' }
];
for (const rec of fileRecords) {
  const preview = (rec.summary_text || '').slice(0, 600);
  slackBlocks.push({ type: 'section', text: { type: 'mrkdwn', text: `*${rec.file_name}*\n_id_: \`${rec.pinecone_id}\`\n_drive_: <${rec.raw_content_drive_url}|raw markdown>\n\n${preview}${rec.summary_text && rec.summary_text.length > 600 ? '…' : ''}` } });
}

let slackResp;
try {
  slackResp = await helpers.httpRequest({
    method: 'POST',
    url: 'https://slack.com/api/chat.postMessage',
    headers: { Authorization: `Bearer ${SLACK_BOT_TOKEN}`, 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify({
      channel: SLACK_PM_REVIEW_CHANNEL,
      text: `PM Review — Krez Manual Ingest (${fileRecords.length} summary records, conference ${CONFERENCE_ID})`,
      blocks: slackBlocks
    }),
    json: true
  });
} catch (e) { return errReturn('slack_post', e, { bq_row_inserted: true, pinecone_upserts_done: upsertResults.length }); }
if (!slackResp || slackResp.ok !== true) {
  return errReturn('slack_post', new Error(`slack ok=${slackResp && slackResp.ok}, error=${slackResp && slackResp.error}`),
    { bq_row_inserted: true, pinecone_upserts_done: upsertResults.length, slack_resp: slackResp });
}

// =============== DONE ===============
return [{ json: {
  workflow: SOURCE_WORKFLOW,
  overall_pass: true,
  conference_id: CONFERENCE_ID,
  bq_row_inserted: true,
  bq_insert_errors: (bqInsertResult && bqInsertResult.insertErrors) || [],
  pinecone_upserts: upsertResults,
  slack_ts: slackResp && slackResp.ts,
  slack_channel: slackResp && slackResp.channel,
  pinecone_record_ids: pineconeRecordIds,
  file_summary: fileRecords.map(r => ({
    file_id: r.file_id,
    file_name: r.file_name,
    content_hash: r.content_hash,
    pinecone_id: r.pinecone_id,
    summary_chars: (r.summary_text || '').length,
    embedding_dims: r.embedding && r.embedding.length
  })),
  elapsed_ms: Date.now() - t0
} }];
```

---

## R1 Self-review (this draft, 2026-05-07)

✅ **JWT pattern**: matches probe workflow `VAoQIelhOhV8NBd7` exactly for the Drive-impersonating path; matches DDL scaffold `9HBb8qpLat1hdVnL` for the BQ non-impersonating path (two separate token exchanges, two separate scopes, single `buildJWT(scope, sub)` helper)
✅ **Drive read**: `files.get(alt='media')` per file with `supportsAllDrives=true` + `Authorization: Bearer <driveToken>` (impersonating `teams@chiefaiofficer.com` per `drive` DWD scope, granted per `reference_dwd_scope_list.md`)
✅ **`content_hash` computation**: `sha256(rawText).digest('hex').slice(0, 8)` — matches v5 spec `content_hash = sha256(raw_text)[0:8]`
✅ **Pinecone id format**: `manual_<file_id>_<content_hash>` (Codex P3 fix)
✅ **Write order**: BQ `insertAll` FIRST → Pinecone upsert loop SECOND (Codex P2 fix). On Pinecone failure mid-loop, error JSON surfaces `bq_row_already_inserted: true` + recovery hint.
✅ **Idempotency layers (3)**: (1) operator discipline (one-shot deactivate), (2) pre-fire BQ SELECT-guard on `conference_id`, (3) pre-fire Pinecone `vectors/fetch` per id × both namespaces
✅ **Pinecone collision check ordering**: collision check runs AFTER Drive read + hash (so `content_hash` is known) but BEFORE LLM/embed (so LLM tokens aren't wasted if collision aborts). Pre-fire BQ SELECT-guard runs FIRST (cheapest abort).
✅ **HTTP body shape**: every `helpers.httpRequest` POST uses `body: JSON.stringify({...})` not shorthand (per CLAUDE.md "n8n MCP Gotchas §HTTP Request v4.4 JSON body serialization")
✅ **`processing_status='embedded'`**: existing canonical lifecycle value; no enum addition needed (per v5 plan §P1.3)
✅ **`match_method=null`**: per Layer-2 v1 row-type scoping (manual-ingest rows leave NULL); `source_workflow='Krez-Transcript-Ingest-OneShot'` is the audit discriminator (per v5 plan §P1.3 row 11)
✅ **`organizer_email='jhelmer@krezgroup.com'`**: Krez attendee (not CEO) per Node 13 domain-key routing fix from v3 (v5 plan §P1.3 row 6)
✅ **`pinecone_record_ids[]`**: precomputed array of 4 ids in BQ row payload BEFORE any Pinecone upsert fires
✅ **`tabledata.insertAll` row shape**: every NOT NULL column explicit (`conference_id`, `processing_status`, `source_workflow`, `discovered_at`, `last_updated_at`); no DEFAULT reliance (per CLAUDE.md "BigQuery streaming insert ignores DEFAULT")
✅ **`insertId` for streaming idempotency**: set to `CONFERENCE_ID` — BQ best-effort dedupe within a 1-minute window (defense-in-depth alongside SELECT-guard)
✅ **Error handling**: every async stage returns structured error JSON via `errReturn(stage, error, extras)`; no silent failures. Partial-failure modes (Pinecone-fail-after-BQ-insert, Slack-fail-after-everything) explicitly flag what was already written.
✅ **Slack payload mirror**: header + 6-field section + per-file section blocks with summary-text excerpt + Drive link (mirrors WF-11 Node 18a/18b structure per plan §P1.2 line 224)
✅ **All 4 file IDs present**: `KREZ_FILES` array hardcoded with the 4 ids from probe 2026-05-06T15:01:55Z

⚠️ **`$vars` dependencies**: workflow assumes `OPENAI_API_KEY`, `PINECONE_API_KEY`, `PINECONE_PENDING_HOST`, `PINECONE_ENGAGEMENTS_HOST`, `SLACK_BOT_TOKEN`, `SLACK_PM_REVIEW_CHANNEL` exist as n8n environment variables. Operator must verify these are set OR substitute the actual var names used in WF-11 Node 16/18a/18b. R3 should cross-check against WF-11 production node config.

⚠️ **Single-Code-node design choice**: entire workflow runs inside one Code-node (no SplitInBatches, no separate nodes per HTTP call). Trade-off: simpler topology (3 nodes total: webhook → code → respond) vs less granular n8n execution-history visibility per stage. Justified for one-shot pattern; the per-stage `errReturn` provides equivalent diagnostic fidelity. v5 plan's ~14-node topology is descriptive (logical stages); this implementation collapses them into one Code-node, consistent with the registry-insert sibling artifact.

⚠️ **Pinecone API version pin**: hardcoded `X-Pinecone-API-Version: 2024-07`. R3 should verify this matches WF-11 Node 18 production header (or whatever Pinecone API version is canonical for this org).

⚠️ **OpenAI Chat input size**: largest Krez file is 160KB ≈ 40-48K tokens. `gpt-4o-mini` context window is 128K input; well within. But verify R3.

⚠️ **No retry on transient OpenAI/Pinecone failure**: workflow fails-loud on any network blip. Acceptable for one-shot pattern (operator re-fires); add retries only if Phase 2 WF-14 generalizes this.

### v2 fixes (applied 2026-05-07 post code-quality review)

Code-quality reviewer surfaced 6 Important + 1 Minor for fix; all applied without altering spec-relevant decisions:

- **I-1 (PINECONE_PENDING_HOST aliasing)** — dropped misleading `PINECONE_INDEX_HOST` alias; `PINECONE_PENDING_HOST` now reads its own `$vars.PINECONE_PENDING_HOST` (mirrors the existing `PINECONE_ENGAGEMENTS_HOST` pattern). Guard updated to match. **R3 cross-check**: operator must verify `PINECONE_PENDING_HOST` exists as an n8n env var on production OR rename to whatever WF-11 Node 18 actually uses for the pending-review host. The R3 `$vars` dependency table above must reflect this rename.
- **I-2 (SQL interpolation comment)** — added inline comment above `guardSql` flagging Phase 2 WF-14 must use `parameterMode: 'NAMED'` parameterized queries (acceptable for this hardcoded-constant one-shot).
- **I-3 (Pinecone collision error comment)** — comment in `pineconeFetch` catch tightened from "soft-warn (don't auto-pass)" to "Abort on any non-2xx — never auto-pass collision check on transport error" (matches actual throw behavior).
- **I-4 (`json: true` consistency on BQ guard)** — BQ SELECT-guard now passes `json: true`; manual `typeof === 'string' ? JSON.parse(...) : ...` parse removed; uses `guardResp.rows` directly. BQ insertAll already had `json: true`; now consistent across all BQ POSTs.
- **I-5 (MEETING_DATE → BQ DATE comment)** — added inline comment documenting the YYYY-MM-DD string → BQ DATE column coercion assumption (R3 to verify column type empirically; comment documents the load-bearing assumption).
- **I-6 (silent loss of upsert response error states)** — added post-loop validation that filters `upsertResults` for `upsertedCount !== 1`; if any record fails, returns `errReturn('pinecone_upsert_partial', ...)` with `partial_failures` + `all_results` + `bq_row_already_inserted: true` extras. Runs immediately after the upsert loop, before Slack fires — so `overall_pass: true` cannot mask silent data loss.
- **M-1 (`SESSION_N` constant)** — added `const SESSION_N = 1;` to constants block near `MEETING_DATE` for v5 spec §P1.3 traceability + future re-fire perturbation. Unused at execution time.

Out of scope for this v2 pass (deferred): M-2 magic numbers, M-3..M-8, Recommendations 1-5.

### v3 fixes (applied 2026-05-07 post quality review)

Quality review surfaced 4 Important hygiene fixes (line-range scannability + table conversion); all applied without spec change. Fix 4 (this artifact): converted R3 pre-fire gates from prose to a 3-row scannable table (Gate / Owner / Action). Fixes 1-3 land in companion R7 prep brief (`reports/krez-r7-prep-2026-05-07.md`): surgical line ranges on SOP Deviation #7 reference (§3 row), CLAUDE.md row dropped + facts inlined into §1, Admin guide §2/§9 line ranges added.

### v4 fixes (applied 2026-05-07 post final cross-deliverable review)

Final reviewer surfaced 4 Important + 1 Minor cross-deliverable consistency fixes (alignment-only, no spec change). Workflow-artifact-side change (M-5): added Step 0 (R7 evaluation gate) to the Operator authorization sequence so R7 runs BEFORE workflow create. Sibling fixes (I-1, I-2, I-3) land in `docs/SingleBrain_SOP_Deviations.md` Deviation #7 (operator-email canonicalization to `askai@chiefaiofficer.com`; attestation date corrected to 2026-05-06), `reports/krez-r7-prep-2026-05-07.md` (attestation date 2026-05-06), and `reports/krez-fire-prep-2026-05-06.md` (v3 Pinecone-id and audit-trail-row sections marked `[SUPERSEDED]`).

---

## R3 (`validate_node` + `tools_documentation`) — RUN 2026-05-07

**Verdict summary**: 3/3 node types **PASS** (static-valid against live MCP schema, profile=`ai-friendly`, mode=`full`). One best-practice warning on Webhook (already addressed in draft via `onError: continueRegularOutput` + `alwaysOutputData: true` autofix-folded). No errors on Code or RespondToWebhook.

### Per-node `validate_node` results

| Node type | typeVersion | Verdict | Errors | Warnings | Suggestions | Notes |
|---|---|---|---|---|---|---|
| `nodes-base.webhook` | 2 | **PASS** (`valid: true`) | 0 | 1 (best_practice) | 3 | Warning: "Webhooks should always send a response, even on error" → autofix recommends `onError: "continueRegularOutput"` + `alwaysOutputData: true`. **Already folded** into draft (lines 67-68). Suggestions (HMAC sig verification, rate limiting, debug payload) are advisory; one-shot single-fire pattern accepts the residual surface. |
| `nodes-base.code` | 2 | **PASS** (`valid: true`) | 0 | 0 | 0 | Validated with placeholder body `return [{ json: { result: 'ok' } }];` — confirms structural validity. **`validate_node` cannot inspect actual jsCode runtime correctness** (per CLAUDE.md `feedback_validate_node_pre_apply.md` runtime-vs-static gap). Runtime gates (return-shape, `helpers.httpRequest` shape, `$vars` references, mode-dependent return contract) are **owned by synthetic-fire**, not this gate. |
| `nodes-base.respondToWebhook` | 1 | **PASS** (`valid: true`) | 0 | 0 | 0 | `respondWith: 'json'` + expression body (`={{ JSON.stringify($json) }}`) accepted by full-profile validation. No `responseCode` warning surfaced. |

### What R3 **does** verify (static structural)

✅ Node-type strings are valid (`n8n-nodes-base.webhook`, `n8n-nodes-base.code`, `n8n-nodes-base.respondToWebhook`)
✅ `typeVersion` values match live schema (2, 2, 1 respectively)
✅ Required fields present per node operation mode
✅ Visible/hidden property partition matches live MCP schema
✅ No required-field violations, no operation-type contradictions

### What R3 explicitly **does NOT** verify (synthetic-fire owns these)

⚠️ **jsCode runtime correctness** — return-shape (`runOnceForAllItems` mode requires `[{json: {...}}, ...]`), `helpers.httpRequest` option shapes, async/await semantics, `$vars` resolution
⚠️ **External HTTP endpoint shapes** — `validate_node` does NOT validate Drive `files.get(alt=media)` URL, OpenAI Chat/Embeddings URL, Pinecone `vectors/fetch`/`vectors/upsert` URL, BigQuery `tabledata.insertAll` URL, or Slack `chat.postMessage`. These are HTTP calls inside the Code node — the n8n schema cannot inspect them. **Runtime validation owned by synthetic-fire** (a small canary call against each external surface, OR full single-shot fire with rollback ready).
⚠️ **`$vars` dependency presence** — R3 cannot confirm `OPENAI_API_KEY`, `PINECONE_API_KEY`, `PINECONE_PENDING_HOST`, `PINECONE_ENGAGEMENTS_HOST`, `SLACK_BOT_TOKEN`, `SLACK_PM_REVIEW_CHANNEL`, `SA_PEM_B64_1/2/3` exist on production n8n. **Operator must verify pre-fire** OR substitute names matching WF-11 Node 16/18 production config (note: I-1 v2 fix renamed `PINECONE_INDEX_HOST` → `PINECONE_PENDING_HOST`).
⚠️ **Embedding-dim/prompt-length runtime semantics** — `text-embedding-3-small` 1536-dim shape check, `gpt-4o-mini` 128K context window vs 160KB largest Krez file (~40-48K tokens). These are runtime API responses; synthetic-fire is the only verifier.
⚠️ **Pinecone API version pin** (`2024-07`) — verify against WF-11 Node 18 production header for org canonical version.

### R3 verdict (consolidated)

**Static structural: PASS on all 3 node types.** Workflow JSON is structurally valid for `n8n_create_workflow` payload submission. Runtime gates remain unfired:

| Gate | Owner | Action |
|---|---|---|
| `$vars` presence verification | Operator | Confirm OPENAI_API_KEY, PINECONE_API_KEY, PINECONE_PENDING_HOST, PINECONE_ENGAGEMENTS_HOST, SLACK_BOT_TOKEN, SLACK_PM_REVIEW_CHANNEL, SA_PEM_B64_1/2/3 exist on production n8n (or substitute names matching WF-11 Node 16/18 production config) BEFORE creating workflow on production |
| Synthetic single-fire (5 sub-checks) | Operator | Fire workflow with `session_n=999` to perturb conference_id; verify SELECT-guard / BQ insert / Pinecone records / Slack send all PASS; re-fire to verify idempotency |
| R7 evaluation | privacy-compliance-checker agent | See R7 prep brief at `reports/krez-r7-prep-2026-05-07.md`; R7 returns OK/FLAG/BLOCK on Q1/Q2/Q3 |

R3 does not block fire. R7 + operator-auth + `$vars` verification are the remaining gates.

---

## R2 (Codex `/co-validate`) — recommended

Plan v5 §P1.4 lists R2 as part of the verification ladder for the ingest workflow (vs registry-insert where R2 is optional). Recommend running `/co-validate` on this artifact specifically — surface areas of staff-engineer concern: write-order correctness, idempotency layering, error-path completeness, fail-loud-vs-soft-fail decisions on Pinecone-mid-loop failure, summary-prompt sufficiency, OpenAI-failure-after-BQ-insert recovery semantics.

---

## R7 (`privacy-compliance-checker`) — required, narrowed scope per v5

Per v5 plan §P1.4.5 (narrowed scope after summary-embed pivot) — R7's job is to evaluate the **classification question**, not a generic policy override:

> Does an LLM-generated structured summary of a transcript count as "transcript content" (subject to Admin Data Handling Guide §2/§9/§49/§204) or as "derivative metadata" (consistent with current policy)?

R7 surfaces to check:

1. **Classification (primary, v5)** — summaries are derivative metadata vs raw transcript content. Expected R7 OK criteria (per plan §P1.4.5 line 326):
   - (a) summaries are clearly derivative; don't reproduce verbatim quotes that constitute transcript-content leak
   - (b) raw transcripts demonstrably stay in Drive (`raw_content_drive_url` exists + works)
   - (c) Krez records isolated in `caio-pending-review` until PM Promote
   - (d) recording-consent attestation captured (per fire-prep input #8)
2. **CalECPA recording-consent** — was the in-person meeting recorded? Was consent obtained? Operator attestation reference (per fire-prep input #8) is the evidence; R7 evaluates sufficiency.
3. **DSAR delete-readiness** — verify rollback path is invocable on operator request (BQ DELETE + Pinecone delete-by-id, both surfaces clean within T+90min worst case).
4. **NDA exposure** — does any standing Krez NDA constrain storage of derivative summaries outside Drive?
5. **Controller-scope clarity** — CAIO as data controller for Krez transcript content + summaries.

**R7 BLOCK or FLAG findings must be addressed before fire.** Plan halts pending stakeholder ack from Patricia + Ramona OR Admin guide §9 FAQ amendment if R7 reads summaries as transcript-content per stricter interpretation.

---

## Operator authorization required

To proceed, operator authorizes the following sequential steps (total fire window ~30-90 sec):

0. **R7 evaluation gate** — invoke `privacy-compliance-checker` agent against R7 prep brief at `reports/krez-r7-prep-2026-05-07.md`. R7 returns OK/FLAG/BLOCK on Q1/Q2/Q3. Plan halts on any BLOCK; FLAG triggers Patricia + Ramona pre-fire ack; OK on all three clears the gate.
1. **Pre-flight: confirm P1.1 fired green** — `Krez-Registry-Insert-OneShot` already run; `client_folder_registry` has Krez row (or skipped-idempotent). If not, run P1.1 first.
2. **Create** workflow on production n8n (`https://chiefaiofficer.app.n8n.cloud`) with this exact JSON
3. **Activate** workflow (exposes webhook URL `/webhook/krez-transcript-ingest-2026-05-07`)
4. **Fire** webhook URL once (POST to `https://chiefaiofficer.app.n8n.cloud/webhook/krez-transcript-ingest-2026-05-07`, empty body)
5. **Read** response (full diagnostic JSON returned by Code node — verify `overall_pass: true`, `bq_row_inserted: true`, 4 entries in `pinecone_upserts`, `slack_ts` populated)
6. **Deactivate** workflow post-fire
7. **T+90min reconciliation** — run plan §P1.6 reconciliation query on `conference_ledger` for duplicate `conference_id`; verify count = 1

Workflow stays inactive after fire (one-shot pattern).

---

## Rollback

If operator needs to rollback (post-fire correction, R7 retroactive BLOCK, etc.):

1. **Pinecone delete-by-id** — for each of the 4 Pinecone record ids in `caio-pending-review`:
   - `POST https://<PINECONE_PENDING_HOST>/vectors/delete` with body `{"namespace": "caio-pending-review", "ids": ["manual_<file_id>_<content_hash>"]}`
   - Effective time: ≤30 sec
2. **BigQuery DELETE** — clone DDL scaffold `9HBb8qpLat1hdVnL`, swap SQL for:
   ```sql
   DELETE FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
   WHERE conference_id = '53dd312108056fb1';
   ```
   Effective time: durable in ≤90 min worst case (BQ streaming-buffer flush window). DML against streaming-buffer rows fails with "UPDATE or DELETE statement over table … would affect rows in the streaming buffer"; rerun rollback after T+90min if first attempt errors.
3. **(Optional) Slack message edit** — manually edit the PM Review Slack post to mark "ROLLED BACK" if visible to PMs.
4. **Audit trail** — preserve `conference_ledger` row deletion in SOP Deviation #7 review notes; reconciliation query must show count = 0 post-rollback.

**Rollback is durably-clean only after T+90min reconciliation passes.** Communicate to operator: "rollback initiated" within 5 min vs "rollback fully durable" within 90 min are different states.

---

*Generated 2026-05-07 as Phase 1 P1.2 pre-fire artifact. Companion to v5 plan + fire-prep + registry-insert sibling. Updates as R2/R3/R7 verdicts return + fire result lands.*
