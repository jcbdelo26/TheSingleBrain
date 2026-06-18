# Archived: registry-bootstrap (Python, superseded 2026-04-30)

> ⚠️ **SUPERSEDED — NOT THE ACTIVE MECHANISM**
>
> This Python implementation was R1+R3 reviewed clean but never executed in production. It targeted the Round 4 `customFields[].client_id` design, which was empirically falsified by 3 probes 2026-04-29 → 2026-04-30 (0 of 2,500 GHL contacts had populated customFields).
>
> The active mechanism is the n8n one-shot workflow `uGrfgBsBz7HYuDMG` ("Registry-Bootstrap (one-shot, 2026-04-29)"), rewritten for Round 5 domain-key canonicalization. See [`docs/SingleBrain_SOP_Deviations.md`](../../docs/SingleBrain_SOP_Deviations.md) Deviation #5 for full rationale.
>
> This archive preserves the Python work as a non-n8n reference for future re-bootstrap scenarios (e.g., re-bootstrap from outside n8n access). The algorithm encoded here is **Round 4 logic** (client_id-keyed, GHL-customFields-derived) — NOT the Round 5 logic that's actually live. Update before reuse.
>
> **Active spec**: [`../../reports/phase1-cutover-spec-round5-amendment.md`](../../reports/phase1-cutover-spec-round5-amendment.md)
> **Active workflow**: n8n `uGrfgBsBz7HYuDMG`

---

# Original README (Round 4 era; preserved for reference)

One-shot operational scripts. Not part of the recurring n8n / BQ / Drive runtime.

## `registry_bootstrap.py`

Pre-cutover seed for `client_folder_registry` + `Meet Recordings` Drive subfolders.

**Spec:** [`../reports/registry-bootstrap-outline.md`](../reports/registry-bootstrap-outline.md)
**Cutover gate:** must run successfully before [`../reports/phase1-cutover-spec.md`](../reports/phase1-cutover-spec.md) applies.
**Execution mechanism:** Python local script (per outline §3 Option A; user-confirmed 2026-04-29).

### Setup (one-time)

```powershell
# From the repo root (e:\The Single Brain)
python -m venv scripts\.venv
scripts\.venv\Scripts\Activate.ps1
pip install -r scripts\requirements.txt
```

### Required env vars

| Variable | Source |
|---|---|
| `GHL_API_KEY` | CAIO ops contacts read-scope key |
| `GHL_LOCATION_ID` | GHL location identifier for the CAIO ops sub-account |
| `GOOGLE_APPLICATION_CREDENTIALS` | Absolute path to the SA JSON key for `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com` |

The SA needs DWD impersonation permission on `teams@chiefaiofficer.com` for Drive ops; the `https://www.googleapis.com/auth/drive` (full) scope is granted in the CAIO DWD scope list per `../CLAUDE.md`. BQ ops use SA-IAM directly (BQ is not a DWD scope).

### Run

```powershell
# 1. Dry-run — preview only. Writes audit CSV; no BQ inserts, no Drive creates/renames.
python scripts\registry_bootstrap.py --dry-run

# Audit CSV lands at: active\verification\registry-bootstrap-audit.csv
# Spot-check this with Patricia/Ramona before --apply.

# 2. Apply — real execution. Writes BQ rows + creates/renames Drive folders.
python scripts\registry_bootstrap.py --apply
```

### Verification after --apply

Expected end state:

```
SELECT COUNT(*) FROM `high-bee-492616-f4.single_brain_audit.client_folder_registry`;
-- N rows where N == count of GHL clients with ≥1 historical meeting in conference_ledger
```

Drive UI: `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` should contain bulk-created subfolders for each registry client + the renamed-from-legacy folders (Paul Jacobson → resolved company name; Nikki Macleod → resolved company name).

### Idempotency

- Re-runs are safe — clients already in the registry are skipped.
- BQ streaming insert uses `row_ids=[client_id]` for a ~1-min dedup window covering same-second re-fires.
- Drive folder lookup-then-create checks for existing same-named folders before creating.

### Rollback (per outline §9)

- `DELETE FROM client_folder_registry` empties the registry; Phase 1 cutover would then route every matched meeting to Unmatched (since lazy-create is removed in Path Y').
- Drive bulk-created folders are harmless empties pre-cutover and can be left or manually deleted.
- Renamed legacy folders can be renamed back via Drive UI if needed.

### R3-pending verifications (will run as a subagent dispatch after R1 PASS)

The following identifiers are flagged inline in the script with `R3-verify` markers and need confirmation against live APIs before `--apply`:

1. `conference_ledger.metadata.client_id` JSONPath — confirm the live row schema places `client_id` at `$.client_id`, not nested elsewhere.
2. GHL `/contacts/` endpoint shape — confirm the GET-with-`startAfterId` pagination works in the LeadConnector tenant; some accounts require `/contacts/search` (POST) instead.
3. Custom field shape — confirm `customFields[]` items use `key` / `fieldKey` / `name` (the loose match handles all three); the script has not been seen against a live GHL response yet.
4. Organization name source field — `organizationName` vs `companyName` vs custom `organization` field — first non-empty wins; R3 confirms which path actually populates for CAIO clients.
