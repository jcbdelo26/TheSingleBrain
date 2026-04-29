# R3 Live-API Verification — registry_bootstrap.py

Verdict: **BLOCK** — one CRITICAL, one ADJUST, one PASS.

---

## #1. `conference_ledger.metadata.client_id` JSONPath — **CRITICAL**

The script's `bq_active_client_ids` (line 287) queries
`JSON_VALUE(metadata, '$.client_id')`. This will return **zero rows**.

Evidence (live, WF-11 `IVkTrwmXcpuGDu6J`, node `BQ: Build ghl_matched Row`):
```js
return [{ json: {
  tableName: 'conference_ledger',
  insertId: `${src.conferenceId}:${src.fileId}:ghl_matched:${$execution.id}`,
  row: {
    conference_id, recording_file_id, processing_status: 'ghl_matched',
    source_workflow, execution_id, organizer_email, participant_emails,
    meeting_title, meeting_date, pinecone_namespace, pinecone_record_ids,
    sb_category, sensitivity, sb_recording_exempt, sb_exempt_reason,
    discovered_at, last_updated_at
  }
}}];
```
There is **no `metadata` column** and **no `client_id` column** — neither in
`ghl_matched` rows, nor in `discovered` / `drive_copied` row builders (all
three confirmed identical column set). The conference_ledger schema is flat;
GHL match data lives in `ghl_contact_id` / `ghl_company_name` only via
upstream `Node 12 - Aggregate GHL Match` — but those are not even written to
BQ today (Phase 2 deferred per handoff line 78+, CLAUDE.md Phase-2 deferred).

Required change: `client_id` is not derivable from conference_ledger today.
Two options:

- **Option A (preferred, no schema change)**: drop the `bq_active_client_ids`
  pre-filter entirely. Treat ALL GHL clients with a populated `client_id`
  custom field as bootstrap candidates. Spec C2-M6 ("only-with-historical-
  activity") becomes "all GHL clients with client_id." This widens the
  registry by some unknown N (likely small for CAIO ops sub-account) and is
  inert until WF-11 actually routes to those folders post-cutover.

- **Option B (schema-touching)**: add `ghl_contact_id` to the SELECT, dedupe
  by that, then map `ghl_contact_id → client_id` via GHL contact lookup.
  Requires changing the WF-11 row builders to write `ghl_contact_id` (already
  resolved upstream in Node 12) — a Phase-2-flavored edit. NOT recommended
  for a pre-cutover bootstrap.

Recommend Option A. Update outline + script `bq_active_client_ids` to be a
no-op (or removed) and rely on GHL-side `client_id` extraction as the truth.

---

## #2. GHL `customFields[]` shape + loose-match — **PASS**

Evidence (resolved Phase 1 payload, Node 12c jsCode):
```js
const cf = contact.customFields || [];
const f = cf.find(x => {
  const k = (x.key || x.fieldKey || x.name || '').toLowerCase();
  return k === 'client_id' || k.endsWith('.client_id');
});
return f && f.value ? f.value : null;
```

Script `_extract_client_id` (line 207–213) is byte-equivalent. Loose-match
on `key | fieldKey | name` — no fourth field needed. Live WF-11 Node 11b
(`/contacts/search/duplicate`) returns the standard `contact` object with
`customFields[]` of shape `{id, key/fieldKey, value}` — confirmed by Node
11c which reads `ghlResponse.contact` directly.

Caveat (informational, not a defect): Node 12 also reads `companyName` /
`firstName` / `lastName` for the GHL match name (not customFields). Script's
`_resolve_org_display_name` (line 222) already prefers `organizationName` /
`companyName` first, then customFields, then person-name fallback — matches
Node 12 logic.

---

## #3. GHL contacts endpoint + pagination — **ADJUST**

Live WF-11 Node 11b uses **`GET /contacts/search/duplicate`** with
`?locationId=...&email=...` and header `Version: 2021-07-28`. This is
single-contact-by-email lookup, NOT a paginated list endpoint, so it does not
directly answer "what does the list pagination shape look like."

Script uses `GET /contacts/?locationId=...&limit=100&startAfterId=<id>`.
Per current LeadConnector v2 docs (2021-07-28 Version header), the
paginated list endpoint is:

- `GET /contacts/` — supports `locationId`, `limit`, `startAfterId`,
  `startAfter` (ms timestamp), and `query` (substring search). Response:
  `{ contacts: [...], meta: { total, currentPage, nextPageUrl, ... } }`.

The script's params are correct, BUT:
- The `Version: 2021-07-28` header is required (script sets it — good).
- `Authorization: Bearer <api_key>` is the LeadConnector API-key pattern
  (script sets it — good). Note WF-11 uses an OAuth2 credential
  (`highLevelOAuth2Api`), not a static bearer; the script's Bearer-token
  pattern is acceptable for the agency private-integration token but the
  user must confirm `GHL_API_KEY` is the static private-integration token,
  NOT an OAuth access token (which would expire).
- Pagination cursor: `startAfterId` is the LAST contact's `id` from the
  previous page — script does this correctly (line 190).

Tweak: use `params["startAfter"]` (ms timestamp of last contact's
`dateAdded`) **alongside** `startAfterId` per LeadConnector docs — the API
requires both for stable pagination on large result sets. With only
`startAfterId`, pagination can stall on contacts created in the same
millisecond. For CAIO's expected contact count (low hundreds) this is
unlikely to bite, but it's a known footgun. **Optional hardening**, not a
blocker.

Also: confirm `body.contacts` is the response key. Script falls back to
`body.data` defensively — fine.

---

## Top-line: **BLOCK**

#1 is a silent-empty-result bug — dry-run would print
`[bq] Active client_ids in conference_ledger: 0`, the bulk-create loop
would skip every client (line 421 continue), and the script would emit
an audit CSV containing only the legacy-rename rows. That looks like
"successful no-op" and would be missed without staring at the log line
above.

Fix #1 (drop the BQ pre-filter, let GHL `client_id` presence be the
filter) before running `--dry-run`. #2 PASS, #3 minor optional tightening.

### Recommended minimal patch

In `bootstrap()` (line 414):
```python
# active_ids = bq_active_client_ids(bq)  # REMOVED — conference_ledger has no client_id col
existing_registry_ids = bq_existing_registry_client_ids(bq)
```
And in the loop (line 421):
```python
# if cid not in active_ids: continue  # REMOVED
```
Keep `bq_active_client_ids` defined but unused, OR delete it. Update
outline §C2-M6 to reflect "all GHL clients with `client_id` custom field"
as the bootstrap scope.
