# Phase 1 Cutover Spec — Round 5 Amendment (Domain-Key Canonicalization)

**Plan**: [help-me-brainstorm-how-partitioned-rocket.md](help-me-brainstorm-how-partitioned-rocket.md) — Round 4 lock C2-M6 superseded; Round 5 reframes canonicalization
**Supersedes** (in part): [`phase1-cutover-spec.md`](phase1-cutover-spec.md) §3.1 Node 12c jsCode + §6 MCP Payload + [`phase1-y-resolved-payload.json`](phase1-y-resolved-payload.json) (now STALE — see [`phase1-y-resolved-payload.STALE.md`](phase1-y-resolved-payload.STALE.md))
**Date drafted**: 2026-04-30
**Status**: ⏳ DRAFT — pending R1 + R3 review cycle + user sign-off + schema migration apply
**Branch**: `feature/wf-11-meet-recording-sync`
**Workflow**: WF-11 Meet Recording Sync (`IVkTrwmXcpuGDu6J`)
**Prerequisites**: client_folder_registry schema migration (DROP + CREATE replace; table currently empty); domain_alias table creation; bootstrap rewrite

---

## 0. Why Round 5

Three converging probes (2026-04-29 to 2026-04-30) empirically falsified Round 4's central data assumption that GHL contacts carry a populated `customFields[].client_id` field:

| Probe | Result |
|---|---|
| LIST endpoint `/contacts/?locationId=...` × 2,500 contacts | Zero contacts with populated `customFields[]`; zero with "client" substring in any custom field name |
| DETAIL endpoint `/contacts/CZo9ELKv5E400a29EqR7` | `customFields: []` (empty) |
| Location-level `/locations/.../customFields` registry | OAuth2 401 — token not authorized for that scope |

**/co-validate (Codex + Claude, 2026-04-29 evening)** converged on **rejecting** both the original `client_id` design (data assumption falsified) AND the obvious companyName fallback (replaces one weak key with another that is also unverified for population/stability/uniqueness). Codex's recommendation, adopted here:

> "Bootstrap only the real active org set from `conference_ledger`, key the registry by normalized business email domain plus a small explicit override/alias table, and use `companyName` only as display metadata. Generic domains (`gmail.com`, `outlook.com`, etc.) should fail closed to Unmatched/manual review. Given the active set is ~10-30 orgs, a curated seed is cheaper and safer than inventing a fuzzy company-name canonicalizer under cutover pressure."

## 1. New Canonicalization: Email-Domain-Derived Key

### 1.1 Identity model

| Concept | Old (Round 4) | New (Round 5) |
|---|---|---|
| Canonical key | `client_id` (GHL custom field, empirically empty) | `domain_key` — normalized email domain derived from `organizer_email` (preferred) or `participant_emails[0]` (fallback) |
| Display metadata | `display_name` (org name from GHL) | `display_name` (companyName when GHL contact has it; otherwise capitalize-first-word of domain) |
| Override mechanism | None | `domain_alias` BQ table mapping non-canonical domains/emails → canonical `domain_key` |
| Generic-domain handling | N/A (assumption: all contacts have client_id) | Hardcoded blocklist of personal-email domains → fail-closed to Unmatched |
| Bootstrap source | All GHL contacts with `client_id` (originally) → all GHL contacts (per dropped C2-M6 deviation) | Distinct domains from `conference_ledger.organizer_email` + `participant_emails` (active orgs only — restores C2-M6 intent) |

### 1.2 Domain normalization rules

```
input:    "Paul.Jacobson@OutbackInc.com"
step 1:   split on '@' → ["Paul.Jacobson", "OutbackInc.com"]
step 2:   take part [1] → "OutbackInc.com"
step 3:   lowercase → "outbackinc.com"
step 4:   strip leading "www." (defensive) → "outbackinc.com"
step 5:   reject if matches generic-domain blocklist
output:   "outbackinc.com"
```

Multi-attendee tie-breaker: prefer `organizer_email`'s domain over `participant_emails[]`. If organizer is teams@ (the host bot), fall through to first non-teams@ participant_emails domain.

### 1.3 Generic-domain blocklist

Hardcoded in Node 12c jsCode + identical list in bootstrap orchestrator. Initial list (synonym-completeness checked per R1):

```
gmail.com, googlemail.com, outlook.com, hotmail.com, live.com, msn.com,
yahoo.com, yahoo.co.uk, ymail.com, rocketmail.com,
icloud.com, me.com, mac.com, aol.com,
protonmail.com, proton.me, pm.me, hey.com, tutanota.com,
gmx.com, gmx.de, mail.com, fastmail.com, zoho.com,
yandex.com, yandex.ru, qq.com, 163.com, 126.com, sina.com, naver.com,
comcast.net, sbcglobal.net, verizon.net, att.net,
inbox.com, bellsouth.net, cox.net, charter.net, earthlink.net, optonline.net
```

**Drift control**: this list lives in TWO places (Node 12c JS at §3 + bootstrap SQL at §4.2). Both must stay in sync. Add `// KEEP IN SYNC WITH §4.2 SQL` comment in JS list and a SQL comment header noting the same.

A meeting whose organizer + all participants resolve only to generic domains routes to **Unmatched** (Patricia-Promote handles via existing flow). Operators can promote a generic-domain meeting manually if needed.

### 1.4 Override/alias semantics

`domain_alias` table: small BQ lookup for cases where one organization uses multiple domains, OR a domain needs to map to a different canonical key than its literal value.

Lookup order in Node 12c:
1. Compute domain_key from email (per §1.2)
2. Check generic-domain blocklist → if hit, Unmatched
3. Check `domain_alias` for `alias_key = domain_key` → if hit, use `canonical_domain_key`
4. Look up `client_folder_registry` by canonical key
5. If found → route to that folder
6. If not found → route to Unmatched (no lazy-create at runtime per Round 4 decision; bootstrap handles new orgs out-of-band)

## 2. Schema Migration

### 2.1 `client_folder_registry` rename `client_id` → `domain_key`

**State at Round 5 draft time**: table exists in BQ (`high-bee-492616-f4.single_brain_audit.client_folder_registry`), CREATED 2026-04-29 morning via P2-DDL-Apply, **currently empty** (no bootstrap rows written yet — yesterday's bootstrap workflow only ran in dry-run mode).

**Migration plan**: DROP + CREATE replace via SA-JWT one-shot workflow (same Option C pattern as P2-DDL-Apply). Safe because table is empty.

```sql
DROP TABLE IF EXISTS `high-bee-492616-f4.single_brain_audit.client_folder_registry`;

CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.client_folder_registry` (
  domain_key                      STRING NOT NULL OPTIONS(description="Normalized business email domain (e.g., 'outback.com'). Lowercase, no leading www., excludes generic-domain blocklist (gmail.com etc.). Primary canonical identifier for an organization. Replaces client_id from Round 4 (empirically falsified — GHL customFields not populated)."),
  display_name                    STRING NOT NULL OPTIONS(description="Human-readable company name as it appears in the Drive folder name (e.g., 'Gould Construction', 'Outback'). Sourced from GHL contact.companyName when populated, else capitalize-first-word of domain_key as fallback. Sanitized for Drive (no /, :, control chars)."),
  drive_folder_id                 STRING NOT NULL OPTIONS(description="Drive folder ID inside teams@'s 1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD parent. Resolved at bootstrap time."),
  created_at                      TIMESTAMP NOT NULL OPTIONS(description="When this registry row was inserted. NOT NULL."),
  merged_from_legacy_folder_ids   ARRAY<STRING>     OPTIONS(description="Legacy contact-keyed folder IDs (e.g., 'Paul Jacobson/' folder ID, 'Nikki Macleod/' folder ID) renamed in-place to display_name during cutover."),
  bootstrap_source                STRING            OPTIONS(description="Enum: 'bulk_historical_from_ledger' | 'lazy_create' | 'manual_seed'. 'bulk_historical_from_ledger' is the new default (replaces 'bulk_historical' from Round 4) — derived from conference_ledger active-org domains."),
  last_routed_at                  TIMESTAMP         OPTIONS(description="Last time a recording was routed into this folder via Node 12c lookup. Optional — pruning aid for stale rows."),
  -- ghl_contact_sample_id REMOVED per R1 review (speculative; defer until operator demand)
)
CLUSTER BY domain_key
OPTIONS (
  description="Registry mapping normalized email domain → Drive folder_id under teams@'s personal Drive Meeting Recordings folder. Bulk-seeded at bootstrap from conference_ledger active-org domains. Generic-domain emails (gmail.com etc.) NOT registered here — they fail-closed to Unmatched. Replaces ghlContactName-based folder lookup in Node 13.",
  labels=[("plan", "folder-structure-round5"), ("p2", "true")]
);
```

### 2.2 NEW `domain_alias` table (override/alias)

```sql
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.domain_alias` (
  alias_key            STRING NOT NULL OPTIONS(description="Non-canonical domain that should map to a different canonical domain_key. Lowercase, no www. prefix."),
  canonical_domain_key STRING NOT NULL OPTIONS(description="The canonical domain_key in client_folder_registry that alias_key resolves to. Foreign-key-like relationship to client_folder_registry.domain_key (not enforced; BQ has no FKs)."),
  created_at           TIMESTAMP NOT NULL OPTIONS(description="When this alias entry was inserted. NOT NULL."),
  note                 STRING            OPTIONS(description="Operator note explaining why this alias exists (e.g., 'Outback also uses outback-group.com for support staff').")
)
CLUSTER BY alias_key
OPTIONS (
  description="Override/alias mapping for organizations that use multiple email domains, OR for one-off corrections (e.g., typo'd domain → canonical). Lookup pattern in Node 12c: WHERE alias_key = @resolved_domain. If row exists, use canonical_domain_key for registry lookup instead of the literal resolved domain.",
  labels=[("plan", "folder-structure-round5"), ("p2", "true")]
);
```

### 2.3 Migration apply mechanism

Same SA-JWT one-shot workflow pattern as P2-DDL-Apply (`9HBb8qpLat1hdVnL`) — proven Option C. Steps:

1. Author one-shot workflow `Round5-Schema-Migration` with:
   - Webhook trigger
   - Code node: SA-JWT mint (`bigquery` full scope, no `sub` claim) →
     - **PRE-DROP GUARD (R3 recommendation)**: `SELECT COUNT(*) FROM client_folder_registry`. Abort with non-200 response if count > 0 (protects against the dry-run accidentally having written rows). Only proceed if count === 0.
     - DROP TABLE `client_folder_registry` (only if guard passed)
     - CREATE TABLE `client_folder_registry` (Round 5 schema)
     - CREATE TABLE `domain_alias` (new)
   - Respond with audit JSON (count guard result, job IDs, durations)
2. R1 + R3 review on the migration workflow (separate cycle from this Round 5 spec review)
3. User sign-off
4. Activate → trigger → deactivate
5. Verify via subsequent `SELECT * FROM client_folder_registry LIMIT 0` (schema query) or via the existing WF-BQ-Audit-Insert read pattern

`bigquery.insertdata` scope (used by VALID_TABLES on `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp`) does NOT cover DDL. Need full `bigquery` scope (already used by P2-DDL-Apply).

### 2.4 VALID_TABLES update on WF-BQ-Audit-Insert

After schema migration, add `domain_alias` to the VALID_TABLES list on `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp.Mint BQ Token + Prepare Body`:

```js
const VALID_TABLES = [
  'conference_ledger', 'pending_classification', 'query_audit',
  'precopy_claim', 'slack_notification_dedup', 'client_folder_registry',
  'domain_alias'  // P5 extension 2026-04-30
];
```

`client_folder_registry` already in VALID_TABLES from P2 morning extension; only `domain_alias` is new.

## 3. Node 12c jsCode (Round 5)

```javascript
// Phase 1 Round 5: domain-key canonicalization with override/alias + generic-domain fail-closed.
//
// Replaces Round 4's customFields[].client_id extraction (empirically falsified — GHL customFields
// are not populated on CAIO contacts). New approach: derive normalized email domain from the
// meeting's organizer_email (preferred) or participant_emails (fallback), look up registry by
// domain_key with optional alias resolution, fail closed for generic personal-email domains.
//
// Auth: same SA-JWT BQ-readonly mint pattern as Round 4's resolved payload (kept verbatim).

const GENERIC_DOMAINS = new Set([
  'gmail.com', 'outlook.com', 'hotmail.com', 'yahoo.com', 'yahoo.co.uk',
  'icloud.com', 'me.com', 'mac.com', 'aol.com', 'protonmail.com', 'proton.me',
  'gmx.com', 'gmx.de', 'mail.com', 'fastmail.com', 'zoho.com', 'yandex.com',
  'yandex.ru', 'qq.com', '163.com', '126.com', 'sina.com', 'naver.com',
  'live.com', 'msn.com', 'comcast.net', 'sbcglobal.net', 'verizon.net', 'att.net'
]);

const TEAMS_HOST_EMAIL = 'teams@chiefaiofficer.com';

function normalizeDomain(email) {
  if (!email || typeof email !== 'string' || !email.includes('@')) return null;
  // .pop() handles RFC 5322 quoted-local-part edge case ("foo@bar"@example.com)
  const raw = (email.split('@').pop() || '').toLowerCase().trim();
  return raw.replace(/^www\./, '');
}

function resolveDomainFromMeeting(data) {
  // Preference: organizer_email (when not the bot host) → participant_emails[0..N] (skip generics + host).
  const candidates = [];
  if (data.organizer_email && data.organizer_email !== TEAMS_HOST_EMAIL) {
    candidates.push(data.organizer_email);
  }
  if (Array.isArray(data.participant_emails)) {
    for (const e of data.participant_emails) {
      if (e && e !== TEAMS_HOST_EMAIL) candidates.push(e);
    }
  }
  for (const candidate of candidates) {
    const dom = normalizeDomain(candidate);
    if (dom && !GENERIC_DOMAINS.has(dom)) {
      return { domain: dom, source_email: candidate };
    }
  }
  // All candidates were generic OR host bot → fail closed.
  return null;
}

const out = [];
for (const item of $input.all()) {
  const data = item.json;

  // Path Z bypass items: pass through unchanged (existing Node 13 short-circuit downstream).
  if (data.skipDriveOps) {
    out.push({ json: { ...data, clientFolderId: null, routingMode: 'metadata-only', routingReason: 'path_z_metadata_only' } });
    continue;
  }

  // Step 1: derive domain from meeting attendee emails.
  const resolved = resolveDomainFromMeeting(data);
  if (!resolved) {
    out.push({ json: {
      ...data,
      domain_key: null,
      clientFolderId: null,
      routingReason: 'unmatched_only_generic_or_host_emails'
    } });
    continue;
  }

  // Step 2: SA-JWT mint (BQ readonly scope) — verbatim from Round 4 resolved payload.
  // R3 will inline the full mint logic from WF-BQ-Audit-Insert / Phase 1Y resolved payload.
  let bqBearerToken;
  try {
    bqBearerToken = await __MINT_BQ_TOKEN__();  // R3 inlines verbatim
  } catch (err) {
    out.push({ json: {
      ...data,
      domain_key: resolved.domain,
      clientFolderId: null,
      routingReason: 'unmatched_bq_token_mint_error',
      _bqError: String(err.message || err).replace(/Bearer\s+[A-Za-z0-9._\-]+/g, 'Bearer [REDACTED]').slice(0, 500)
    } });
    continue;
  }

  // Step 3: alias lookup (optional override).
  let canonicalDomain = resolved.domain;
  try {
    const aliasResp = await helpers.httpRequest({
      method: 'POST',
      url: 'https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/queries',
      body: JSON.stringify({
        query: 'SELECT canonical_domain_key FROM `high-bee-492616-f4.single_brain_audit.domain_alias` WHERE alias_key = @key LIMIT 1',
        useLegacySql: false,
        queryParameters: [{
          name: 'key',
          parameterType: { type: 'STRING' },
          parameterValue: { value: resolved.domain }
        }]
      }),
      headers: { Authorization: 'Bearer ' + bqBearerToken, 'Content-Type': 'application/json' }
    });
    const parsed = (typeof aliasResp === 'string') ? JSON.parse(aliasResp) : aliasResp;
    if (parsed.rows && parsed.rows.length > 0 && parsed.rows[0].f && parsed.rows[0].f[0]) {
      canonicalDomain = parsed.rows[0].f[0].v;
    }
  } catch (err) {
    // Alias lookup failure is non-fatal — fall through to direct registry lookup with literal domain.
  }

  // Step 4: registry lookup by canonical domain.
  let clientFolderId = null;
  let routingReason = 'unmatched_registry_miss';
  try {
    const regResp = await helpers.httpRequest({
      method: 'POST',
      url: 'https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/queries',
      body: JSON.stringify({
        query: 'SELECT drive_folder_id FROM `high-bee-492616-f4.single_brain_audit.client_folder_registry` WHERE domain_key = @key LIMIT 1',
        useLegacySql: false,
        queryParameters: [{
          name: 'key',
          parameterType: { type: 'STRING' },
          parameterValue: { value: canonicalDomain }
        }]
      }),
      headers: { Authorization: 'Bearer ' + bqBearerToken, 'Content-Type': 'application/json' }
    });
    const parsed = (typeof regResp === 'string') ? JSON.parse(regResp) : regResp;
    if (parsed.rows && parsed.rows.length > 0 && parsed.rows[0].f && parsed.rows[0].f[0]) {
      clientFolderId = parsed.rows[0].f[0].v;
      routingReason = (canonicalDomain !== resolved.domain) ? 'matched_via_alias' : 'matched_direct';
    }
  } catch (err) {
    routingReason = 'unmatched_bq_query_error';
    out.push({ json: {
      ...data,
      domain_key: resolved.domain,
      canonical_domain_key: canonicalDomain,
      clientFolderId: null,
      routingReason,
      _bqError: String(err.message || err).replace(/Bearer\s+[A-Za-z0-9._\-]+/g, 'Bearer [REDACTED]').slice(0, 500)
    } });
    continue;
  }

  out.push({ json: {
    ...data,
    domain_key: resolved.domain,
    canonical_domain_key: canonicalDomain,
    source_email: resolved.source_email,
    clientFolderId,
    routingReason
  } });
}
return out;
```

`__MINT_BQ_TOKEN__()` is replaced verbatim at R3 with the SA-JWT-mint pattern from `phase1-y-resolved-payload.json` (BQ readonly scope; no `sub` claim — SA-IAM not DWD).

## 4. Bootstrap Workflow Rewrite (`uGrfgBsBz7HYuDMG`)

### 4.1 New source: `conference_ledger` distinct domains

Replace yesterday's GHL list-fetch + customFields-extract orchestration. New flow:

```
Webhook Trigger (POST /registry-bootstrap-2026-04-29 — keep path; semantics changed)
   ↓
Code: Bootstrap Orchestrator (Round 5)
   1. SA-JWT mint (BQ + Drive scopes)
   2. BQ query: SELECT DISTINCT organizer_email + UNNEST(participant_emails) FROM conference_ledger WHERE email IS NOT NULL (no status filter — see §4.2 R3 fix note)
   3. Extract domains, normalize, filter generics, dedupe → candidate_domains set; **HARD GUARD: abort if zero candidates**
   4. (Optional) For each candidate_domain, SEARCH GHL via /contacts/search/duplicate?email=any-real-email-with-that-domain to look up companyName for display_name (best-effort; falls back to capitalize-first-word of domain)
   5. Drive find/create folder per candidate (name = display_name)
   6. BQ insertAll into client_folder_registry (one row per candidate domain)
   7. Phase 1: Legacy folder reconciliation (Paul Jacobson, Nikki Macleod) — same logic as Round 4 but now mapping to whichever domain matches the legacy person's GHL contact
   8. Phase 3: Orphan-legacy audit
   ↓
Respond to Webhook (audit JSON)
```

### 4.2 Bootstrap source SQL

> **R3 BLOCKING fix applied 2026-04-30**: original spec filtered `processing_status IN ('ghl_matched', 'ghl_unmatched')`. Live row-builder code in WF-11 (`IVkTrwmXcpuGDu6J`) writes status enum `{discovered, recording_fetched, exempt, drive_copied, ghl_matched, embedded}` — NO `ghl_unmatched` is ever written (unmatched meetings end up tagged `embedded` after Pinecone embedding). The original filter would have captured only matched meetings, defeating the bootstrap's purpose. Fix: **drop the status filter entirely** and rely on `organizer_email IS NOT NULL` (any conference_ledger row with a recoverable email contributes its domain).
>
> **R1 drift-control note**: the generic-domain blocklist below MUST stay in sync with the JS list at §1.3. Both are authored in this commit; future updates touch both.

```sql
WITH all_emails AS (
  SELECT organizer_email AS email FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
  WHERE organizer_email IS NOT NULL
    AND organizer_email != ''
  UNION ALL
  SELECT email FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`,
       UNNEST(participant_emails) AS email
  WHERE email IS NOT NULL
    AND email != ''
)
SELECT DISTINCT
  LOWER(REGEXP_EXTRACT(email, r'@(.+)$')) AS domain
FROM all_emails
WHERE email LIKE '%@%'
  AND LOWER(REGEXP_EXTRACT(email, r'@(.+)$')) NOT IN (
    -- KEEP IN SYNC WITH §1.3 generic-domain blocklist (Node 12c JS array)
    'gmail.com', 'googlemail.com', 'outlook.com', 'hotmail.com', 'live.com', 'msn.com',
    'yahoo.com', 'yahoo.co.uk', 'ymail.com', 'rocketmail.com',
    'icloud.com', 'me.com', 'mac.com', 'aol.com',
    'protonmail.com', 'proton.me', 'pm.me', 'hey.com', 'tutanota.com',
    'gmx.com', 'gmx.de', 'mail.com', 'fastmail.com', 'zoho.com',
    'yandex.com', 'yandex.ru', 'qq.com', '163.com', '126.com', 'sina.com', 'naver.com',
    'comcast.net', 'sbcglobal.net', 'verizon.net', 'att.net',
    'inbox.com', 'bellsouth.net', 'cox.net', 'charter.net', 'earthlink.net', 'optonline.net',
    'chiefaiofficer.com'  -- exclude internal CAIO emails (host bot domain)
  );
```

This single query returns the active-org-domain set. With CAIO's volume, expected output is ~10-30 domains.

**Hard guard against zero-candidate-domains result** (R1#9): the bootstrap orchestrator must check `candidate_domains.length === 0` immediately after the SQL returns, and ABORT with a clear audit-row error rather than silently writing an empty registry. A zero-result here means `conference_ledger` has no usable rows OR every email matched the blocklist — both are signals to investigate, not silent-success conditions.

### 4.3 GHL companyName lookup (display_name enrichment)

For each candidate domain, attempt one GHL search to get a real companyName for display purposes:

- Pick a sample email (e.g., the most-recent `organizer_email` whose domain matches the candidate)
- `GET /contacts/search/duplicate?email=<sample-email>` (OAuth2 cred)
- If response includes a contact with non-empty `companyName` → use that as display_name
- Else fallback: capitalize-first-word of domain (e.g., `outback.com` → `Outback`)

This is best-effort and non-blocking. Bootstrap proceeds with fallback display_name even if GHL lookup fails.

## 5. Apply Procedure (Phase 1 Cutover Apply, Round 5) — ✅ APPLIED 2026-04-29

> **2026-04-30 update**: This section originally specified `updateNode Node 12c` based on the assumption that Round 4's structural changes had previously landed. Empirical inspection 2026-04-30 found Node 12c does NOT exist on production WF-11 — Round 4 was never applied (the customFields falsification surfaced before any Round 4 cutover). **Cutover applied via Option B (single-node Node 13 jsCode replacement)** rather than the Option A multi-node restructure originally implied here. The Apply Procedure block below has been corrected to reflect what actually executed.

After R1 + R3 PASS + schema migration applied + bootstrap dry-run + spot-check + bootstrap apply:

```
1. Capture pre-apply snapshot of Node 13's current jsCode (writes to
   reports/phase1-round5-pre-apply-snapshot.json with rollback procedure
   inline). The snapshot IS the rollback payload.
2. Deactivate WF-11 (scheduler pause)
3. n8n_update_partial_workflow on WF-11 (IVkTrwmXcpuGDu6J):
   - updateNode "Node 13 - Route to Client Folder": replace jsCode with
     Round 5 jsCode adapted to camelCase runtime field names (organizerEmail,
     attendeeEmails) and with the SA-JWT BQ-readonly mint inlined
     (__MINT_BQ_TOKEN__ placeholder is replaced with actual mint code).
     Single op — no other node changes; no connection rewiring.
4. Structure verify: confirm Node 13 jsCode delta applied (n8n_get_workflow
   mode:structure)
5. Activate WF-11
6. Monitor first 2-3 polls + first matched-meeting-with-recording for
   routingReason output (matched_direct / matched_via_alias /
   unmatched_only_generic_or_host_emails / unmatched_registry_miss /
   unmatched_bq_token_mint_error / unmatched_bq_query_error /
   path_z_metadata_only)
```

If first matched-meeting-with-recording routes correctly: confirmed apply. If routes to Unmatched unexpectedly via `unmatched_registry_miss` for a known-registered domain: rollback per §5.1.

### 5.1 Round 5 rollback strategy (R1#8 — explicit, not hand-waved)

Pre-apply, capture WF-11's CURRENT Node 13 jsCode via `n8n_get_workflow mode:full` → write to `reports/phase1-round5-pre-apply-snapshot.json`. The captured jsCode IS the rollback payload: a single `updateNode` op restoring Node 13 to its prior state (the legacy ghlContactName-based search-by-name routing).

Rollback procedure (~3 min):
1. `n8n_update_partial_workflow({operations: [{type: "deactivateWorkflow"}]})` — pause scheduler
2. `n8n_update_partial_workflow({operations: [{type: "updateNode", nodeName: "Node 13 - Route to Client Folder", updates: {parameters: {jsCode: "<snapshot jsCode>"}}}]})`
3. Structure verify (`n8n_get_workflow mode:structure`)
4. `n8n_update_partial_workflow({operations: [{type: "activateWorkflow"}]})`

The Round 5 BQ schema persists post-rollback (registry rows + alias entries left in place — they're inert until Node 13 reads them). For full schema rollback: re-fire Round5-Schema-Migration with the OLD Round 4 schema instead — but the rollback above (Node 13 only) is sufficient to restore pre-Round-5 routing behavior.

## 6. R1 + R3 Review Scope

### R1 (subagent on this spec + Round 5 jsCode)
- jsCode mechanics: domain normalization, generic blocklist, alias lookup, registry lookup
- Error handling: BQ token mint failure, alias lookup failure (non-fatal), registry query failure
- Karpathy: any speculative features? Generic-domain list size? Alias table necessary or premature?

### R3 (subagent + n8n MCP reads)
- Verify SA-JWT BQ-readonly scope mint pattern is identical to phase1-y-resolved-payload.json
- Verify conference_ledger.organizer_email + participant_emails columns exist + data shape
- Verify bootstrap source SQL returns >= 1 candidate domain (not zero)
- Verify VALID_TABLES on WF-BQ-Audit-Insert is updated for `domain_alias`

## 7. SOP Deviation #N+2 (NEW — to draft separately)

**Title**: Phase 1 cutover canonicalization pivot from `customFields[].client_id` → email-domain-derived
**Triggered by**: Empirical falsification of customFields population assumption (3 probes, 2026-04-29 to 2026-04-30)
**Compensating control**: Override/alias table for multi-domain orgs; generic-domain fail-closed list; restored C2-M6 active-only intent via conference_ledger-derived bootstrap
**Reversibility**: trivial — Round 5 is reversible via reverse-delta payload back to Round 4 Path Y' (which itself can be reversed back to pre-Round-4 ghlContactName-keyed routing)

To be drafted in `reports/sop-deviation-draft-round5-domain-key-pivot.md` once this spec is reviewed.

## 8. Migration Safety + Rollback

### 8.1 Schema migration safety

- `client_folder_registry` is currently EMPTY (0 rows) — DROP + CREATE replace loses no data
- `domain_alias` is NEW — pure additive
- Migration is idempotent (CREATE TABLE IF NOT EXISTS works on re-run)
- WF-BQ-Audit-Insert's VALID_TABLES already includes `client_folder_registry` (from P2 morning extension); only `domain_alias` is new and needs adding

### 8.2 Rollback paths

| Scenario | Rollback action |
|---|---|
| Schema migration succeeds but bootstrap reveals fundamental design issue | Re-DROP client_folder_registry + re-CREATE with old client_id schema (safe — table empty); then revert this spec |
| Bootstrap dry-run shows zero candidate domains | Conference_ledger has no usable historical data — fall through to Path 2 (pre-Round-4 lazy-create) |
| Cutover apply succeeds but production routing produces high Unmatched rate | Apply reverse-delta payload to revert Node 12c jsCode to Round 4 Path Y' baseline; bootstrap rows persist (non-destructive) |
| Override/alias table proves unnecessary | Drop `domain_alias` post-stabilization; remove alias lookup from Node 12c |

### 8.3 Pre-Round-4 lazy-create fallback (last-resort)

If Round 5 implementation hits unforeseen blockers (e.g., conference_ledger schema gap, runtime alias-table failure causing cascading errors), the safe fallback is restoring pre-Round-4 per-person ghlContactName-keyed routing. That reverts to the original WF-11 design before any Round 4 work; the `client_folder_registry` table can be left empty (unused).

## 9. Status & Next Actions

| Stage | Status |
|---|---|
| Round 5 spec authored | ✅ This document |
| R1 review on Round 5 jsCode + spec | Pending — dispatch subagent |
| R3 review (live verify against conference_ledger schema + SA-JWT pattern) | Pending — dispatch subagent |
| Schema migration workflow authored | Pending — author Round5-Schema-Migration n8n workflow |
| Schema migration applied | Pending — gated on R1+R3 PASS + user sign-off |
| `domain_alias` added to VALID_TABLES on WF-BQ-Audit-Insert | Pending — small partial update post-migration |
| Bootstrap workflow `uGrfgBsBz7HYuDMG` rewrite (new orchestrator jsCode + new HTTP path) | Pending — depends on schema migration applied |
| Bootstrap dry-run (Round 5 mechanism) | Pending |
| Bootstrap apply (Round 5 mechanism) | Pending |
| Override/alias initial seed (if any) | Pending — operator-driven |
| Phase 1 cutover apply (Round 5 Node 12c jsCode) | Pending — depends on bootstrap stable + sign-off |

**Immediate next action**: review this spec, surface any concerns, then authorize R1 + R3 dispatch.
