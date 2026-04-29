"""Registry bootstrap — one-shot pre-cutover seeding script.

Seeds `high-bee-492616-f4.single_brain_audit.client_folder_registry` with rows
for every GHL client that has a `client_id` custom field, ensures a corresponding
subfolder exists inside teams@'s Drive folder `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`,
and renames the two legacy per-person folders (`Paul Jacobson/`, `Nikki Macleod/`)
in-place to their resolved company names.

Spec: reports/registry-bootstrap-outline.md
Cutover gate: must run successfully before reports/phase1-cutover-spec.md applies.

Phase ordering (R1 + R3 reviewed 2026-04-29):
    1. Legacy folder reconciliation FIRST — rename Paul Jacobson / Nikki Macleod
       folders to their resolved company names (or flag for link-only conflict)
    2. Bulk-create + registry insert SECOND — for each GHL client with client_id,
       lookup or create the org folder; if this client claims a legacy folder via
       Phase 1, set merged_from_legacy_folder_ids INLINE in the insert (single
       write — avoids the streaming-buffer UPDATE rejection trap per R1 finding)

R3 deviation from outline §C2-M6 lock (2026-04-29): the outline filtered to
"clients with ≥1 historical meeting in conference_ledger." Live R3 verification
showed conference_ledger has no `metadata.client_id` column (rows are flat —
organizer_email, participant_emails, etc.), so the filter would silently match
zero clients. Bootstrap-all-with-client_id is the resolution; folder clutter
risk is materially zero (~tens of empty folders). Logged separately as SOP
deviation when the user ratifies.

Usage:
    python registry_bootstrap.py --dry-run   # preview only, no writes; produces audit CSV
    python registry_bootstrap.py --apply     # actual execution

Env vars required:
    GHL_API_KEY                       — read-only contacts scope (Private Integration token)
    GHL_LOCATION_ID                   — GHL location identifier (CAIO ops sub-account)
    GOOGLE_APPLICATION_CREDENTIALS    — absolute path to SA JSON key for
                                         n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com

Auth notes:
    Drive ops impersonate teams@chiefaiofficer.com via DWD with the `drive`
    full scope (granted per CLAUDE.md CAIO DWD scope list). BQ ops use
    SA-IAM directly (BQ is not a DWD scope per CLAUDE.md).
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Iterable

import requests
from google.cloud import bigquery
from google.oauth2 import service_account
from googleapiclient.discovery import build as google_build


# ============================== Constants =================================
# All values below are R3-verified against the Apr 29 handoff and the resolved
# Phase 1 cutover payload. R3-final review re-confirms against live APIs.

PROJECT_ID = "high-bee-492616-f4"
DATASET = "single_brain_audit"
REGISTRY_TABLE = f"{PROJECT_ID}.{DATASET}.client_folder_registry"
# Note: previously also referenced conference_ledger for an "active client" filter.
# Dropped 2026-04-29 per R3 finding — live ledger schema doesn't carry client_id.

TEAMS_PARENT_FOLDER_ID = "1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD"
TEAMS_IMPERSONATE_SUBJECT = "teams@chiefaiofficer.com"
DRIVE_SCOPE = "https://www.googleapis.com/auth/drive"  # full — DWD-granted
BQ_SCOPE = "https://www.googleapis.com/auth/bigquery"  # SA-IAM, not DWD

LEGACY_FOLDERS_TO_RENAME = ("Paul Jacobson", "Nikki Macleod")

GHL_BASE_URL = "https://services.leadconnectorhq.com"
GHL_API_VERSION = "2021-07-28"  # R3-verify against current LeadConnector docs
GHL_PAGE_SIZE = 100  # max per docs

AUDIT_CSV_PATH = Path("active/verification/registry-bootstrap-audit.csv")
AUDIT_CSV_FIELDS = (
    "_action",
    "client_id",
    "display_name",
    "drive_folder_id",
    "legacy_folder_id",
    "merged_from_legacy_folder_ids",
    "bootstrap_source",
    "bq_query_rows_seen",
    "warning",
    "error",
    "timestamp_utc",
)


# Drive-incompatible chars per Drive UI behavior; not a hard API restriction
# but Patricia/Ramona spot-checks expect human-readable names.
DRIVE_NAME_BAD_CHARS = re.compile(r"[/\\:*?\"<>|]")


def sanitize_drive_name(name: str) -> str:
    """Strip Drive-incompatible chars + collapse whitespace + trim.

    The Drive API accepts most chars in folder names but Patricia/Ramona
    spot-checking for human-readable names is the operational constraint.
    """
    cleaned = DRIVE_NAME_BAD_CHARS.sub("-", name)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or "(unnamed)"


# ============================== Auth ======================================


def load_sa_credentials() -> service_account.Credentials:
    """Load the SA JSON key referenced by GOOGLE_APPLICATION_CREDENTIALS."""
    path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not path or not Path(path).is_file():
        raise SystemExit(
            "GOOGLE_APPLICATION_CREDENTIALS must point at the SA JSON key file. "
            "Expected SA: n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com"
        )
    return service_account.Credentials.from_service_account_file(path)


def build_drive_client(sa_creds: service_account.Credentials):
    """Drive client impersonating teams@chiefaiofficer.com via DWD.

    DWD-impersonation pattern: with_subject() + Drive full scope. Both are
    confirmed granted in the CAIO DWD scope list per CLAUDE.md.
    """
    delegated = sa_creds.with_scopes([DRIVE_SCOPE]).with_subject(TEAMS_IMPERSONATE_SUBJECT)
    return google_build("drive", "v3", credentials=delegated, cache_discovery=False)


def build_bq_client(sa_creds: service_account.Credentials) -> bigquery.Client:
    """BQ client using SA-IAM directly (NO DWD impersonation).

    BQ is not in the DWD-granted scope list (per CLAUDE.md); it must use
    SA-IAM where the SA itself has BigQuery Data Editor on the project.
    """
    scoped = sa_creds.with_scopes([BQ_SCOPE])
    return bigquery.Client(project=PROJECT_ID, credentials=scoped)


def ghl_headers() -> dict[str, str]:
    api_key = os.environ.get("GHL_API_KEY")
    if not api_key:
        raise SystemExit("GHL_API_KEY env var must be set (CAIO ops contacts read scope)")
    return {
        "Authorization": f"Bearer {api_key}",
        "Version": GHL_API_VERSION,
        "Accept": "application/json",
    }


def ghl_get_with_retry(
    url: str,
    *,
    headers: dict[str, str],
    params: dict[str, object] | None = None,
    timeout: int = 30,
    max_retries: int = 3,
) -> requests.Response:
    """GET with 429-Retry-After + transient-5xx backoff.

    LeadConnector enforces per-location rate limits. Honor `Retry-After`
    (seconds) when present; otherwise back off 2^attempt seconds for 429/5xx.
    Surface 401 with a friendly message for v1-vs-v2 key disambiguation.
    """
    for attempt in range(max_retries + 1):
        resp = requests.get(url, headers=headers, params=params or {}, timeout=timeout)
        if resp.status_code == 401:
            raise SystemExit(
                f"GHL 401 from {url}: {resp.text[:300]}\n"
                "Hint: GHL_API_KEY may be a legacy v1 location key — LeadConnector v2 "
                "endpoints with the `Version: 2021-07-28` header require a Private "
                "Integration token (or OAuth). Check key format with the CAIO ops admin."
            )
        if resp.status_code == 429:
            wait = int(resp.headers.get("Retry-After", str(2 ** attempt)))
            print(f"[ghl] 429 rate-limited; sleeping {wait}s (attempt {attempt + 1})")
            time.sleep(wait)
            continue
        if 500 <= resp.status_code < 600 and attempt < max_retries:
            wait = 2 ** attempt
            print(f"[ghl] {resp.status_code}; backing off {wait}s (attempt {attempt + 1})")
            time.sleep(wait)
            continue
        return resp
    raise SystemExit(
        f"GHL request to {url} failed after {max_retries + 1} attempts; "
        f"last status={resp.status_code} body={resp.text[:300]}"
    )


# ============================== GHL =======================================


def fetch_ghl_clients(location_id: str) -> list[dict]:
    """Page through GHL /contacts and dedupe by client_id custom field.

    R3-verify: the exact endpoint, pagination param, and customFields shape.
    Returns: list of {'client_id': '...', 'display_name': '...', 'sample_contact': {...}}
    Each entry represents an organization (one row per distinct client_id).
    """
    contacts: list[dict] = []
    next_cursor: str | None = None
    headers = ghl_headers()
    page = 0

    while True:
        page += 1
        params = {
            "locationId": location_id,
            "limit": GHL_PAGE_SIZE,
        }
        if next_cursor:
            params["startAfterId"] = next_cursor

        # R3-verify: confirm endpoint path. Two candidates per LeadConnector docs:
        #   /contacts/   (older v1)
        #   /contacts/search (newer v2) — POST with body
        # The simpler GET /contacts/ is preferred for read-only paginated list.
        resp = ghl_get_with_retry(
            f"{GHL_BASE_URL}/contacts/",
            headers=headers,
            params=params,
        )
        if resp.status_code != 200:
            raise SystemExit(f"GHL fetch failed page={page}: {resp.status_code} {resp.text[:500]}")

        body = resp.json()
        page_contacts = body.get("contacts") or body.get("data") or []
        if not page_contacts:
            break

        contacts.extend(page_contacts)
        # GHL pagination: cursor is the last contact's id
        next_cursor = page_contacts[-1].get("id")
        if len(page_contacts) < GHL_PAGE_SIZE:
            break

        # Politeness pause; GHL has rate limits per location
        time.sleep(0.2)

    print(f"[ghl] Fetched {len(contacts)} contacts across {page} page(s)")
    return _group_by_client_id(contacts)


def _extract_client_id(contact: dict) -> str | None:
    """Loose-match `client_id` on customFields (mirrors Node 12c logic).

    Field shape: { id, key|fieldKey|name, value, ... }. Match is case-insensitive,
    and accepts both 'client_id' exact and '*.client_id' suffix.
    """
    for cf in contact.get("customFields") or []:
        key = (cf.get("key") or cf.get("fieldKey") or cf.get("name") or "").lower()
        if key == "client_id" or key.endswith(".client_id"):
            value = cf.get("value")
            if value:
                return str(value)
    return None


def _resolve_org_display_name(contact: dict) -> str:
    """Resolve a human-readable display name from a GHL contact's org data.

    Preference order: organizationName → companyName → custom 'organization' field
    → fallback to the contact's full name.
    """
    candidates: list[str | None] = [
        contact.get("organizationName"),
        contact.get("companyName"),
    ]
    for cf in contact.get("customFields") or []:
        key = (cf.get("key") or cf.get("fieldKey") or cf.get("name") or "").lower()
        if key in ("organization", "organization_name", "company", "client_name"):
            candidates.append(cf.get("value"))
    for c in candidates:
        if c and isinstance(c, str) and c.strip():
            return sanitize_drive_name(c)
    fullname = " ".join(filter(None, [contact.get("firstName"), contact.get("lastName")]))
    return sanitize_drive_name(fullname or contact.get("contactName") or "(unknown)")


def _group_by_client_id(contacts: list[dict]) -> list[dict]:
    """Collapse contacts into one entry per distinct client_id."""
    by_id: dict[str, dict] = {}
    skipped_no_client_id = 0
    for c in contacts:
        cid = _extract_client_id(c)
        if not cid:
            skipped_no_client_id += 1
            continue
        if cid in by_id:
            continue  # first wins; org-level data is consistent across same client_id
        by_id[cid] = {
            "client_id": cid,
            "display_name": _resolve_org_display_name(c),
            "sample_contact": c,
        }
    print(
        f"[ghl] Distinct client_ids: {len(by_id)}; "
        f"contacts skipped (no client_id custom field): {skipped_no_client_id}"
    )
    return list(by_id.values())


def lookup_ghl_contact_by_name(location_id: str, full_name: str) -> dict | None:
    """Find a GHL contact by literal full-name match. Used for legacy-folder rename."""
    headers = ghl_headers()
    # Use the search endpoint for exact-name lookup
    params = {"locationId": location_id, "query": full_name, "limit": 5}
    resp = ghl_get_with_retry(f"{GHL_BASE_URL}/contacts/", headers=headers, params=params)
    if resp.status_code != 200:
        return None
    contacts = resp.json().get("contacts") or resp.json().get("data") or []
    for c in contacts:
        candidate = " ".join(filter(None, [c.get("firstName"), c.get("lastName")]))
        if candidate.strip().lower() == full_name.strip().lower():
            return c
    return None


# ============================== BQ ========================================


def bq_existing_registry_client_ids(bq: bigquery.Client) -> set[str]:
    """Already-bootstrapped client_ids — skip-set for re-run idempotency.

    Note: BQ streaming-buffer reads have ~1-min lag, so a re-run within ~60s of a
    partial first run will NOT see freshly-inserted rows here. The load-bearing
    re-run safety is `row_ids=[client_id]` in `bq_insert_registry_row`, which uses
    BQ's insertAll dedup window to collapse duplicate inserts server-side. This
    SELECT is a fast-path skip for cleanly-spaced re-runs (saves Drive API calls);
    it is NOT the dedup mechanism.
    """
    query = f"SELECT client_id FROM `{REGISTRY_TABLE}`"
    rows = bq.query(query).result()
    out = {r.client_id for r in rows if r.client_id}
    print(f"[bq] Already-bootstrapped client_ids in registry: {len(out)}")
    return out


def bq_insert_registry_row(bq: bigquery.Client, row: dict) -> None:
    """Streaming insertAll into client_folder_registry.

    Per CLAUDE.md gotcha: BQ streaming insert ignores DEFAULT values, so every
    NOT NULL field must be present in the payload. `row_ids=[client_id]` gives
    a ~1-min dedup window if the script is re-run during the streaming-buffer
    flush. Note: the legacy-folder linkage is set INLINE here (not via post-insert
    UPDATE) because UPDATEs against streaming-buffer rows are rejected by BQ.
    """
    table = bq.get_table(REGISTRY_TABLE)
    errors = bq.insert_rows_json(table, [row], row_ids=[row["client_id"]])
    if errors:
        raise RuntimeError(f"BQ insert errors for client_id={row['client_id']}: {errors}")


# ============================== Drive =====================================


def drive_find_subfolder(drive, parent_id: str, name: str) -> str | None:
    """Find an exact-name subfolder under parent_id, returning its file ID or None."""
    safe_name = name.replace("'", "\\'")
    q = (
        f"'{parent_id}' in parents and "
        f"mimeType='application/vnd.google-apps.folder' and "
        f"name='{safe_name}' and trashed=false"
    )
    res = drive.files().list(q=q, fields="files(id,name)", pageSize=10).execute()
    files = res.get("files", [])
    return files[0]["id"] if files else None


def drive_create_subfolder(drive, parent_id: str, name: str) -> str:
    """Create a subfolder under parent_id and return its file ID."""
    body = {
        "name": name,
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [parent_id],
    }
    folder = drive.files().create(body=body, fields="id").execute()
    return folder["id"]


def drive_rename_folder(drive, folder_id: str, new_name: str) -> None:
    """Rename in place — preserves folder ID, contents stay where they are."""
    drive.files().update(fileId=folder_id, body={"name": new_name}, fields="id,name").execute()


# ============================== Audit =====================================


def now_utc_iso() -> str:
    """Timezone-aware UTC ISO-8601 string with `Z` suffix (Py3.12+ futureproof).

    `datetime.utcnow()` is deprecated as of Py3.12; the timezone-aware variant
    is the canonical replacement. Output format matches the prior naive variant
    so downstream BQ TIMESTAMP parsing is unchanged.
    """
    return (
        datetime.datetime.now(datetime.timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z")
    )


def empty_audit_row() -> dict:
    return {k: "" for k in AUDIT_CSV_FIELDS}


def write_audit_csv(rows: list[dict]) -> None:
    AUDIT_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT_CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=AUDIT_CSV_FIELDS)
        writer.writeheader()
        for row in rows:
            normalized = {**empty_audit_row(), **{k: row.get(k, "") for k in AUDIT_CSV_FIELDS}}
            if isinstance(normalized.get("merged_from_legacy_folder_ids"), list):
                normalized["merged_from_legacy_folder_ids"] = json.dumps(
                    normalized["merged_from_legacy_folder_ids"]
                )
            writer.writerow(normalized)
    print(f"[csv] Wrote {len(rows)} audit row(s) to {AUDIT_CSV_PATH}")


# ============================== Main ======================================


def bootstrap(*, dry_run: bool, location_id: str) -> int:
    """Execute the bootstrap.

    Phase ordering (R1+R3 reviewed 2026-04-29):
      1. Legacy folder reconciliation FIRST. Builds `legacy_to_client_map`:
         client_id → [legacy_folder_id, ...]. Renames Paul Jacobson / Nikki
         Macleod folders to their company names if no separate company folder
         already exists; otherwise leaves the legacy folder alone (Phase 2 will
         still record the linkage in the registry row).
      2. Bulk-create + insert SECOND. For each GHL client with a client_id, look
         up or create the org folder (Phase 1's renames are visible here), then
         INSERT a single row with merged_from_legacy_folder_ids set inline. No
         post-insert UPDATE, so we never hit BQ's streaming-buffer UPDATE
         rejection.
      3. Orphan-legacy audit LAST. If a legacy person's client_id wasn't in the
         GHL fetch (they don't have a client_id custom field), the linkage stays
         pending in legacy_to_client_map and we surface the orphan in the CSV
         for manual handling.
    """
    audit: list[dict] = []
    sa_creds = load_sa_credentials()
    drive = build_drive_client(sa_creds)
    bq = build_bq_client(sa_creds)

    # Discovery
    ghl_clients = fetch_ghl_clients(location_id)
    existing_registry_ids = bq_existing_registry_client_ids(bq)

    # =================== Phase 1: Legacy reconciliation ===================
    # Build the linkage map BEFORE Phase 2 so single-insert covers the full row.
    legacy_to_client_map: dict[str, list[str]] = {}
    legacy_company_names: dict[str, str] = {}  # client_id → resolved company name (for audit)

    for legacy_name in LEGACY_FOLDERS_TO_RENAME:
        legacy_folder_id = drive_find_subfolder(drive, TEAMS_PARENT_FOLDER_ID, legacy_name)
        if not legacy_folder_id:
            audit.append({
                "_action": "legacy_not_found",
                "display_name": legacy_name,
                "warning": "Legacy folder absent in Drive — already cleaned up or never existed",
                "timestamp_utc": now_utc_iso(),
            })
            continue

        ghl_contact = lookup_ghl_contact_by_name(location_id, legacy_name)
        if not ghl_contact:
            audit.append({
                "_action": "legacy_no_ghl_contact_match",
                "display_name": legacy_name,
                "legacy_folder_id": legacy_folder_id,
                "warning": "No GHL contact matched legacy_name — leaving folder as-is",
                "timestamp_utc": now_utc_iso(),
            })
            continue

        contact_client_id = _extract_client_id(ghl_contact)
        company_name = _resolve_org_display_name(ghl_contact)
        if not contact_client_id or company_name == legacy_name:
            audit.append({
                "_action": "legacy_no_org_resolution",
                "display_name": legacy_name,
                "legacy_folder_id": legacy_folder_id,
                "warning": "GHL contact lacks client_id custom field or org name = person name",
                "timestamp_utc": now_utc_iso(),
            })
            continue

        # Conflict check: separate company folder already exists?
        existing_company_folder_id = drive_find_subfolder(
            drive, TEAMS_PARENT_FOLDER_ID, company_name
        )
        if existing_company_folder_id and existing_company_folder_id != legacy_folder_id:
            # Don't rename; legacy folder stays. Phase 2 will use the existing company
            # folder as drive_folder_id and link legacy_folder_id via merged_from_legacy.
            audit.append({
                "_action": "legacy_link_to_existing_pending",
                "client_id": contact_client_id,
                "display_name": company_name,
                "drive_folder_id": existing_company_folder_id,
                "legacy_folder_id": legacy_folder_id,
                "timestamp_utc": now_utc_iso(),
            })
        else:
            # Rename in place — folder ID preserved, contents untouched. After this,
            # Phase 2's drive_find_subfolder(company_name) will return legacy_folder_id.
            if not dry_run:
                drive_rename_folder(drive, legacy_folder_id, company_name)
            audit.append({
                "_action": "renamed_in_place" if not dry_run else "would_rename_in_place",
                "client_id": contact_client_id,
                "display_name": company_name,
                "drive_folder_id": legacy_folder_id,
                "legacy_folder_id": legacy_folder_id,
                "timestamp_utc": now_utc_iso(),
            })

        legacy_to_client_map.setdefault(contact_client_id, []).append(legacy_folder_id)
        legacy_company_names[contact_client_id] = company_name

    # =================== Phase 2: Bulk-create + insert ===================
    # All bootstrap-inserted rows use bootstrap_source='bulk_historical' per the
    # schema's documented enum (`bulk_historical` | `lazy_create` | `legacy_rename`,
    # see p2-bq-ddl-tables.sql line 63). Legacy-folder linkage is captured in
    # merged_from_legacy_folder_ids; no separate enum value is needed.
    for client in ghl_clients:
        cid = client["client_id"]
        display = client["display_name"]
        if cid in existing_registry_ids:
            staged_legacy = legacy_to_client_map.pop(cid, None)
            audit.append({
                "_action": "skipped_already_in_registry"
                if not staged_legacy
                else "skipped_already_in_registry_legacy_already_persisted",
                "client_id": cid,
                "display_name": display,
                "merged_from_legacy_folder_ids": staged_legacy or [],
                "warning": "" if not staged_legacy
                           else "Phase 1 staged a legacy linkage but the registry row "
                                "already exists from a prior run — verify prior run's "
                                "row already has merged_from_legacy_folder_ids populated.",
                "timestamp_utc": now_utc_iso(),
            })
            continue

        existing_folder = drive_find_subfolder(drive, TEAMS_PARENT_FOLDER_ID, display)
        if existing_folder:
            folder_id, action = existing_folder, "found_existing_folder"
        elif dry_run:
            folder_id, action = f"<dry-run-{cid}>", "would_create_folder"
        else:
            folder_id = drive_create_subfolder(drive, TEAMS_PARENT_FOLDER_ID, display)
            action = "created_folder"

        # Claim any legacy folder linkage that Phase 1 staged for this client_id.
        merged_legacy = legacy_to_client_map.pop(cid, [])

        registry_row = {
            "client_id": cid,
            "display_name": display,
            "drive_folder_id": folder_id,
            "created_at": now_utc_iso(),
            "merged_from_legacy_folder_ids": merged_legacy,
            "bootstrap_source": "bulk_historical",
            "last_routed_at": None,
        }
        if not dry_run:
            try:
                bq_insert_registry_row(bq, registry_row)
            except Exception as exc:
                audit.append({
                    "_action": f"{action}_then_BQ_INSERT_FAILED",
                    "client_id": cid,
                    "display_name": display,
                    "drive_folder_id": folder_id,
                    "merged_from_legacy_folder_ids": merged_legacy,
                    "error": str(exc),
                    "timestamp_utc": now_utc_iso(),
                })
                continue
        audit.append({
            "_action": action,
            "client_id": cid,
            "display_name": display,
            "drive_folder_id": folder_id,
            "bootstrap_source": "bulk_historical",
            "merged_from_legacy_folder_ids": merged_legacy,
            "timestamp_utc": now_utc_iso(),
        })

    # =================== Phase 3: Orphan-legacy audit ===================
    # Any client_ids still in the map didn't appear in the GHL fetch — probably
    # because the legacy person's GHL contact lacks a client_id field, or because
    # the GHL fetch is paginated and that org isn't paginating in. Surface clearly.
    for orphan_cid, folder_ids in legacy_to_client_map.items():
        audit.append({
            "_action": "ORPHAN_legacy_link_no_org_in_ghl_fetch",
            "client_id": orphan_cid,
            "display_name": legacy_company_names.get(orphan_cid, "(unresolved)"),
            "merged_from_legacy_folder_ids": folder_ids,
            "warning": "Legacy folder mapped to client_id but client_id not in GHL fetch — "
                       "manual registry insert needed",
            "timestamp_utc": now_utc_iso(),
        })

    write_audit_csv(audit)
    print("[done] DRY-RUN — no production state changed" if dry_run else "[done] APPLIED")
    return 0


def parse_args(argv: Iterable[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Preview only; no production writes")
    mode.add_argument("--apply", action="store_true", help="Real execution; writes to BQ + Drive")
    parser.add_argument(
        "--location-id",
        default=os.environ.get("GHL_LOCATION_ID"),
        help="GHL location identifier; env var GHL_LOCATION_ID is the default",
    )
    return parser.parse_args(list(argv))


def main(argv: Iterable[str]) -> int:
    args = parse_args(argv)
    if not args.location_id:
        raise SystemExit("--location-id (or GHL_LOCATION_ID env var) is required")
    return bootstrap(dry_run=args.dry_run, location_id=args.location_id)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
