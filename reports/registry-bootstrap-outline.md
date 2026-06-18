# Registry Bootstrap — Script Outline

**Plan**: [help-me-brainstorm-how-partitioned-rocket.md](help-me-brainstorm-how-partitioned-rocket.md) — Round 4 pre-cutover step 4
**Date drafted**: 2026-04-27
**Status**: ⛔ **SUPERSEDED 2026-04-29 EVENING** — see update block below
**Type**: One-shot script (Python local) → **PIVOTED to n8n one-shot workflow** (`uGrfgBsBz7HYuDMG`, currently DEACTIVATED)
**Prerequisites**: P2 BQ DDL ✅ applied (registry table exists) before this script runs.
**Project**: `high-bee-492616-f4` (R3-confirmed)
**Dataset**: `single_brain_audit`

> ⛔ **2026-04-29 EVENING UPDATE — DESIGN AT RISK**
>
> Three substantive shifts since this outline was drafted:
>
> 1. **Mechanism pivot (Python → n8n one-shot)**: Per user instruction "reuse the existing OAuth2 credential without needing any new token." Python script artifacts (`scripts/registry_bootstrap.py`, `requirements.txt`, `set-bootstrap-credentials.ps1`, `.venv/`) remain in working tree but are not the active mechanism. The n8n one-shot workflow `uGrfgBsBz7HYuDMG` was built, validated, and dry-run today.
>
> 2. **Pagination correction**: This outline (and several other reports) implied GHL `/contacts/` uses `limit+offset` pagination. **That is wrong.** GHL v2 returns 422 (`property offset should not exist`) on the offset param. Correct pagination is `startAfterId` cursor — empirically confirmed today via successful 25-page sweep (2500 contacts).
>
> 3. **EMPIRICAL DATA-SHAPE FALSIFICATION**: The dry-run found **zero of 2500 GHL contacts have populated `customFields[]`** at the `/contacts/` list endpoint. This invalidates Section 4's `bq_active_client_ids` filter design AND the entire `client_id`-keyed registry premise — there are no client_ids to seed with.
>
> **/co-validate** (Codex + Claude, 2026-04-29 evening) converged on a domain-key approach instead: registry primary key = normalized business email domain (derived from `conference_ledger.organizer_email` + `participant_emails`); companyName = display metadata only; curated override/alias table for multi-domain orgs; generic domains (gmail.com, etc.) fail-closed.
>
> **Pending probe**: `/contacts/search/duplicate?email=<known-CAIO-client>` (1 min, read-only) to verify whether customFields populate via the SEARCH endpoint (the path WF-11 Node 11b actually uses). Probe outcome determines whether we adopt domain-key approach OR can keep client_id-extraction with a different bootstrap source.
>
> Canonical truth: see [`write-a-skill-that-reflective-puddle.md`](write-a-skill-that-reflective-puddle.md) §"2026-04-29 Addendum" + §"Decision Pending — REVISED after /co-validate".

---

## 1. Purpose

Seed `high-bee-492616-f4.single_brain_audit.client_folder_registry` with rows for every GHL client that has ≥1 historical meeting in `conference_ledger`. For each registry row, ensure a corresponding folder exists inside teams@'s `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` Drive folder (bulk-create subfolders). Also: rename legacy per-person subfolders (`Paul Jacobson/`, `Nikki Macleod/`) in-place to their resolved company names while preserving the folder ID.

After this runs, Phase 1 cutover's Node 13 registry-lookup behavior has a populated registry to work against; lazy-create only fires for genuinely-new clients post-cutover.

## 2. Inputs / Outputs

**Inputs:**
- GHL contacts API (read-only paged scan)
- BQ `conference_ledger` (read — distinct organizer/attendee → client_id resolution)
- Existing teams@ Drive `Meet Recordings` folder (`1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`) including legacy subfolders

**Outputs:**
- N rows inserted into `client_folder_registry` (one per GHL client with historical activity)
- N folders created OR renamed under `1wrrM…06eD`
- Side-output CSV (`reports/registry-bootstrap-audit.csv`) showing every action taken — for Patricia/Ramona spot-check before commit

**Side-effects on production:**
- BQ writes (insertAll into registry table) — small volume, ~hundreds of rows max
- Drive folder creates / renames — bounded by GHL client count, ~tens to hundreds
- No data loss possible (renames preserve folder IDs; legacy folder contents stay where they are)

## 3. Execution Mechanism

Two viable options:

| Option | Mechanism | Pros | Cons |
|---|---|---|---|
| **A** (Recommended) | One-shot Python script run from a Workspace-admin shell with SA credentials | Clean audit trail (script + CSV); easily re-runnable; Python is the native lang for GHL+Drive+BQ tooling | Needs Python env + SA JSON key |
| **B** | One-shot n8n workflow (disposable) | Reuses existing n8n credentials; visible in n8n UI | Heavier to build; harder to dry-run; n8n's Code nodes have execution limits for paginated APIs |

**Recommended**: Option A. Python is the right tool for a one-shot bootstrap with API pagination + multi-system writes + CSV audit output.

## 4. Script Outline (Python pseudocode)

```python
"""
Registry bootstrap — one-shot.
Runs from Workspace-admin shell. Requires:
- GHL_API_KEY env var (existing CAIO ops key)
- GOOGLE_APPLICATION_CREDENTIALS pointing at SA JSON key for
  n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com
- Drive OAuth/SA scope: https://www.googleapis.com/auth/drive (full)
- BQ scope: https://www.googleapis.com/auth/bigquery.insertdata (and optionally bigquery for reads)

Usage:
    python registry_bootstrap.py --dry-run   # preview only, no writes
    python registry_bootstrap.py --apply     # actual execution
"""

import csv, datetime, sys
from google.cloud import bigquery
from googleapiclient.discovery import build as drive_build
import requests

# Constants (R3-verified)
PROJECT_ID = 'high-bee-492616-f4'
DATASET = 'single_brain_audit'
REGISTRY_TABLE = f'{PROJECT_ID}.{DATASET}.client_folder_registry'
LEDGER_TABLE = f'{PROJECT_ID}.{DATASET}.conference_ledger'
TEAMS_PARENT_FOLDER_ID = '1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD'
LEGACY_FOLDERS_TO_RENAME = {
    # name → resolved-via-GHL-on-the-fly
    'Paul Jacobson': None,    # populate from GHL: Paul Jacobson's organization
    'Nikki Macleod': None,    # populate from GHL: Nikki Macleod's organization
}
AUDIT_CSV = 'reports/registry-bootstrap-audit.csv'
DRY_RUN = '--dry-run' in sys.argv

def main():
    bq = bigquery.Client(project=PROJECT_ID)
    drive = drive_build('drive', 'v3', credentials=...)

    # Step 1: Pull all GHL clients with at least one contact
    ghl_clients = fetch_ghl_clients()  # {'client_id': 'gh_...', 'name': 'Outback', ...}

    # Step 2: Discover historical clients with ≥1 meeting in conference_ledger
    active_client_ids = bq_active_client_ids(bq)  # set of client_id strings

    # Step 3: For each GHL client with active history, create or fetch the Drive folder
    audit_rows = []
    for client in ghl_clients:
        if client['id'] not in active_client_ids:
            continue  # only bulk-create for clients with historical activity (per C2-M6)

        action, folder_id = ensure_client_folder(drive, client)
        registry_row = {
            'client_id': client['id'],
            'display_name': client['name'],
            'drive_folder_id': folder_id,
            'created_at': datetime.datetime.utcnow().isoformat() + 'Z',
            'merged_from_legacy_folder_ids': [],  # filled in step 4
            'bootstrap_source': 'bulk_historical',
            'last_routed_at': None,
        }
        audit_rows.append({**registry_row, '_action': action})
        if not DRY_RUN:
            bq_insert_registry_row(bq, registry_row)

    # Step 4: Rename legacy per-person subfolders to their company-resolved names
    for legacy_name in LEGACY_FOLDERS_TO_RENAME:
        legacy_folder_id = drive_find_subfolder(drive, TEAMS_PARENT_FOLDER_ID, legacy_name)
        if not legacy_folder_id:
            print(f'WARN: legacy folder {legacy_name!r} not found — skipping')
            continue

        # Resolve the contact's company via GHL contact lookup
        contact = ghl_lookup_contact_by_name(legacy_name)
        client_org_name = contact.get('organization_name') or contact.get('client_name')

        if not client_org_name:
            print(f'WARN: {legacy_name!r} has no resolvable organization in GHL — leaving as-is')
            continue

        # Check: does a `<client_org_name>/` folder already exist (bulk-create may have made it)?
        existing_company_folder_id = drive_find_subfolder(drive, TEAMS_PARENT_FOLDER_ID, client_org_name)
        if existing_company_folder_id and existing_company_folder_id != legacy_folder_id:
            # Conflict: company folder exists separately. Don't rename — instead, link the legacy folder
            # ID to the existing company registry row's merged_from_legacy_folder_ids.
            link_legacy_to_existing(bq, client_org_name, legacy_folder_id)
            audit_rows.append({'_action': 'linked_legacy_to_existing', 'legacy': legacy_name,
                              'company': client_org_name})
        else:
            # Rename in-place: preserves folder ID. Files inside don't move.
            if not DRY_RUN:
                drive.files().update(fileId=legacy_folder_id, body={'name': client_org_name}).execute()
                update_registry_legacy_link(bq, contact['client_id'], legacy_folder_id)
            audit_rows.append({'_action': 'renamed_in_place', 'legacy': legacy_name,
                              'new_name': client_org_name, 'folder_id': legacy_folder_id})

    # Step 5: Write audit CSV
    with open(AUDIT_CSV, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=audit_rows[0].keys())
        writer.writeheader()
        writer.writerows(audit_rows)

    print(f'Done. {len(audit_rows)} actions logged to {AUDIT_CSV}.')
    print(f'DRY-RUN MODE' if DRY_RUN else 'APPLIED')


def fetch_ghl_clients():
    """Page through GHL `/contacts` API. Group by organization-level identifier (client_id custom field).
    Returns: list of {'id': '...', 'name': '...'}"""
    # GHL pagination: typically `?limit=100&startAfterId=<last_id>`. R3 confirms exact endpoint pattern.
    pass  # implementation detail


def bq_active_client_ids(bq):
    """Return set of distinct client_id from conference_ledger having recordings.
    Source-of-truth: ghl_matched events with non-null client_id."""
    query = f"""
        SELECT DISTINCT JSON_VALUE(metadata, '$.client_id') AS client_id
        FROM `{LEDGER_TABLE}`
        WHERE processing_status = 'ghl_matched'
          AND JSON_VALUE(metadata, '$.client_id') IS NOT NULL
    """
    rows = bq.query(query).result()
    return {r.client_id for r in rows if r.client_id}


def ensure_client_folder(drive, client):
    """Find or create a subfolder under TEAMS_PARENT_FOLDER_ID with name client['name'].
    Returns (action, folder_id)."""
    existing = drive_find_subfolder(drive, TEAMS_PARENT_FOLDER_ID, client['name'])
    if existing:
        return ('found_existing', existing)

    if DRY_RUN:
        return ('would_create', f'<dry-run-{client["id"]}>')

    folder = drive.files().create(body={
        'name': client['name'],
        'mimeType': 'application/vnd.google-apps.folder',
        'parents': [TEAMS_PARENT_FOLDER_ID],
    }, fields='id').execute()
    return ('created', folder['id'])


def drive_find_subfolder(drive, parent_id, name):
    """Search for an exact-name subfolder under parent_id."""
    sanitized = name.replace("'", "\\'")
    q = (f"'{parent_id}' in parents and "
         f"mimeType='application/vnd.google-apps.folder' and "
         f"name='{sanitized}' and trashed=false")
    res = drive.files().list(q=q, fields='files(id,name)').execute()
    files = res.get('files', [])
    return files[0]['id'] if files else None


def bq_insert_registry_row(bq, row):
    """Streaming insertAll into client_folder_registry."""
    table = bq.get_table(REGISTRY_TABLE)
    errors = bq.insert_rows_json(table, [row], row_ids=[row['client_id']])
    if errors:
        raise RuntimeError(f'BQ insert errors: {errors}')


def link_legacy_to_existing(bq, client_org_name, legacy_folder_id):
    """Append legacy_folder_id to the existing registry row's merged_from_legacy_folder_ids."""
    if DRY_RUN: return
    query = f"""
        UPDATE `{REGISTRY_TABLE}`
        SET merged_from_legacy_folder_ids = ARRAY_CONCAT(merged_from_legacy_folder_ids, [@legacy_id])
        WHERE display_name = @name
    """
    job = bq.query(query, job_config=bigquery.QueryJobConfig(query_parameters=[
        bigquery.ScalarQueryParameter('legacy_id', 'STRING', legacy_folder_id),
        bigquery.ScalarQueryParameter('name', 'STRING', client_org_name),
    ]))
    job.result()


def update_registry_legacy_link(bq, client_id, legacy_folder_id):
    """Set merged_from_legacy_folder_ids on the registry row keyed by client_id."""
    if DRY_RUN: return
    # similar UPDATE, keyed on client_id
    pass


if __name__ == '__main__':
    main()
```

## 5. Execution Flow

```
1. (operator) python registry_bootstrap.py --dry-run
   Expected output: ~N=20-200 'would_create' actions in CSV; no writes.

2. (operator) Reviews registry-bootstrap-audit.csv with Patricia/Ramona.
   Specifically validates:
   - Every ghlContactName from `Paul Jacobson` and `Nikki Macleod` resolves to an expected company.
   - Every bulk-create folder name is what you'd expect to see (e.g., 'Outback', 'Gould Construction').
   - No surprise companies (suggests stale GHL data or attendee misclassification).

3. (operator) python registry_bootstrap.py --apply
   Expected output: N rows inserted into registry; N-2 folders created; 2 legacy folders renamed in-place.

4. (operator) Verify in Drive UI:
   - 1wrrM…06eD now contains the bulk-created subfolders + the renamed-from-legacy ones.
   - Files inside the renamed legacy folders (e.g., what was 'Paul Jacobson/foo.mp4') are still inside,
     just under the new folder name.

5. (operator) Verify BQ:
   SELECT COUNT(*) FROM `single_brain_audit.client_folder_registry`;
   -- expect ~N rows.

6. Cutover apply (Phase 1) is now safe — Node 13's registry lookups will hit on bulk-bootstrapped clients;
   only genuinely-new clients trigger lazy-create.
```

## 6. R1 Review

R1 should verify:
1. `bq_active_client_ids` query — does `conference_ledger` actually have `metadata` JSON with `client_id`? Or is the field named differently? R3 confirms structure.
2. GHL pagination idempotency — script must be re-runnable safely.
3. `drive_find_subfolder` query escaping — name field with apostrophes etc. needs proper escaping.
4. Concurrent bootstrap safety — what if two operators run the script simultaneously? Script should either acquire a lock or rely on `CREATE TABLE IF NOT EXISTS` + idempotent insertId. Script design: insert with `row_ids=[client_id]` — BQ dedups within streaming buffer so concurrent inserts of same client_id don't double-write.
5. Error recovery — script must be idempotent re: partial completion (Drive folder created but BQ row not inserted, or vice versa).
6. Field name fallbacks for GHL responses (`organization_name` vs `client_name` vs ?).

## 7. R3 Review

1. GHL contact pagination endpoint + auth — confirm exact API format.
2. `conference_ledger.metadata` JSON structure — confirm `client_id` is at the path used.
3. Run `--dry-run` once and inspect the audit CSV; report any anomalies.
4. SA permissions for Drive create + rename in teams@'s personal Drive — SA needs DWD-impersonation as teams@ for these operations OR teams@ executes the script directly.
5. Workspace-admin shell has Python 3 + `google-cloud-bigquery` + `google-api-python-client` packages installed.

## 8. Apply Procedure

1. Set up Python env (virtual env or system Python with pinned packages).
2. Place SA JSON key + set `GOOGLE_APPLICATION_CREDENTIALS`.
3. Run `--dry-run`, save audit CSV.
4. Patricia/Ramona spot-check the CSV.
5. Run `--apply`. Save the script's stdout + the audit CSV to `active/verification/`.
6. Verify Drive UI + BQ as in §5 step 4-5.

Estimated wall time: ~30-60 min including spot-check.

## 9. Rollback

- **BQ-only rollback**: `DELETE FROM client_folder_registry` (table empty, registry depopulated). Phase 1 cutover's Node 13 will then lazy-create everything from scratch on first matching meeting.
- **Drive-only rollback**: rename the 2 in-place-renamed legacy folders back (`Outback` → `Paul Jacobson`, etc.) — manual via Drive UI.
- **Bulk-created folders**: leave them empty in Drive. They're harmless (no files routed there yet because Phase 1 cutover hasn't applied). Optional cleanup: delete each via Drive UI or a one-shot script.

Rollback is materially harmless — registry empty, lazy-create handles everything.

## 10. Open Questions

1. Should bulk-create include clients with NO historical activity (every GHL client) — for completeness — or only clients-with-activity (per C2-M6 spec)? Current script: only-with-activity. Trade-off: completeness vs Drive folder clutter.
2. Should the audit CSV be committed to the repo or kept in `active/verification/` (ephemeral)? Recommendation: ephemeral (`active/verification/`), since the audit is a snapshot of the bootstrap moment.
3. What happens if a GHL client's `name` field has Drive-incompatible chars (`/`, `:`, etc.)? Current script: passes through unchanged; Drive may reject. Recommend a sanitize pass: `name.replace('/', '-').replace(':', '-').strip()`.

## 11. Status

| Stage | Status |
|---|---|
| Outline drafted | ✅ This document |
| Full implementation | Pending — outline-to-code translation when user authorizes |
| R1 review | Pending |
| R3 review | Pending |
| Apply | Pending — gated on P2 DDL applied + user sign-off |
