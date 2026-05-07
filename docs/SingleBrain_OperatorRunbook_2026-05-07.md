# Operator Runbook — Manual Trigger Fires (2026-05-07)

> **For Josh**: Critical-path n8n workflow fires that the MCP can't trigger. Total wall-clock: ~7 min for all 3 (excluding Round 5 Meet meeting which is separate).

## Pre-flight checks (1 min)

- [ ] Confirm n8n cloud session is logged in (your CAIO account)
- [ ] Open 3 browser tabs, one per workflow URL below
- [ ] Have a notepad ready to capture 3 exec IDs

## Fire #1: T2a.1 — Registry-RecoveryColumns-Add (~5 sec)

**Workflow ID**: `ENZMrjN7nnRwQ8hQ`
**Workflow URL**: `https://<your-n8n-cloud>/workflow/ENZMrjN7nnRwQ8hQ`
**Active state**: INACTIVE — do NOT activate; fire from Manual Trigger button only.

### Steps
1. Open workflow URL
2. Click "Execute Workflow" button (orange, top-right)
3. Watch execution complete — should take ~5 sec
4. Capture exec ID from URL after fire (e.g., `/executions/12345`)
5. Verify last node "Audit Builder" output:
   - `success: true`
   - `columnsAdded: ["recovery_source", "recovery_at"]`
   - `tableName: "client_folder_registry"`

### Expected output
2 ALTER statements complete; `client_folder_registry` now has 9 columns (was 7; added `recovery_source STRING NULL` + `recovery_at TIMESTAMP NULL`).

### What to tell Claude after fire
"T2a.1 fired, exec ID <id>" — Claude will verify via dedupe-registry.sh + update F-7 status to OPERATIONAL.

### Failure modes
- Error "Permission denied" → SA cred issue; check `n8n_manage_credentials` for the BQ-scope SA cred
- Error "Column already exists" → idempotent failure; columns already added; safe to ignore
- Workflow doesn't fire → check active state; toggle on/off; retry

---

## Fire #2: T1.1 — V-6 Cross-Tree ACL Probe (~30 sec)

**Workflow ID**: `UcNZzzo4hYuVUsEe`
**Workflow URL**: `https://<your-n8n-cloud>/workflow/UcNZzzo4hYuVUsEe`
**Active state**: INACTIVE — fire from Manual Trigger only.

### Steps
1. Open workflow URL
2. Click "Execute Workflow"
3. Wait ~30 sec for completion
4. Capture exec ID
5. Verify "Audit Builder" output:
   - `verdict: "PASS"` (expected) OR `"FAIL"` with `failedFolders: [...]`
   - `foldersChecked: 6`
   - Per-folder classification table (teams@-only / ACL-coupling / cross-tree)

### Expected output
PASS verdict on all 6 folders. None should be cross-tree.

### What to tell Claude
"V-6 fired, exec ID <id>, verdict <PASS/FAIL>" — Claude will:
- On PASS: read full audit + update handoff Dashboard + green-light brief send (T1.3)
- On FAIL: STOP brief send; redraft TL;DR per claudex Round 1 MEDIUM 2 fork; add HB-4

### Failure modes
- 403 on doctordaigle@ folders → expected (no impersonation); not a FAIL
- 404 on a folder ID → that folder no longer exists; investigate; could mean Drive moves already happened

---

## Fire #3: T2a.2 — F-7 Registry-MergeRefresh dry-run (~1 min, after T2a.1 lands)

**Workflow ID**: `5BC0wNfRc8E8aypm`
**Workflow URL**: `https://<your-n8n-cloud>/workflow/5BC0wNfRc8E8aypm`
**Active state**: INACTIVE — fire from Manual Trigger; **MUST be in DRY-RUN mode** (not apply).

### Pre-condition
T2a.1 must have completed successfully (recovery_source + recovery_at columns now exist).

### Steps
1. Open workflow URL
2. Click "Execute Workflow" with input data:
   ```json
   {
     "mode": "dry-run",
     "rows": [
       {
         "domain_key": "test-fixture-only.example",
         "new_drive_folder_id": "1xTestFolderID_nonexistent",
         "expected_old_drive_folder_id": "1xOldTestFolderID_nonexistent"
       }
     ]
   }
   ```
   (Click "Pin data" or use the input panel to set this.)
3. Wait ~1 min for completion
4. Capture exec ID
5. Verify output:
   - SQL diff preview shown for the synthetic input (parameterized UPDATE)
   - Boundary normalization step ran (drive.files.get returned 404 — expected, that's why it's a dry-run)
   - Audit JSON written; `mode: "dry-run"`; `applied: false`

### Expected output
SQL preview shown; no actual BQ write fired; F-7 confirmed OPERATIONAL.

### What to tell Claude
"F-7 dry-run fired, exec ID <id>, audit looks <expected/unexpected>" — Claude will update F-7 status from HARNESS-INCOMPLETE → OPERATIONAL + update handoff Dashboard + commit.

### Failure modes
- "Column not found: recovery_source" → T2a.1 didn't actually add the columns; re-fire T2a.1 first
- "Boundary normalization failed" with 404 on test ID → expected behavior (test ID doesn't exist); confirms graceful handling
- Workflow returns no output → check Code nodes; possibly token-leakage refactor introduced a bug — escalate to Claude

---

## Round 5 Induced-Test Fixture (Separate; ~30 min)

This is NOT an n8n workflow fire. This requires you to physically create a Google Meet meeting under teams@chiefaiofficer.com, record it, wait one schedule-trigger cycle for WF-11 to pick it up, then verify the Node 13 routing reason.

### Steps
1. Log into teams@chiefaiofficer.com (or impersonate if you have admin rights)
2. Create a Google Meet meeting with:
   - Organizer: teams@chiefaiofficer.com
   - At least one CAIO-domain participant (e.g., yourself@chiefaiofficer.com — or if you want a recognized client domain, add an attendee from baseplane.ai / frazerbilt.com / gouldconstruction.com / debconstruction.com / outback-inc.com)
   - Meeting title: `[STAGE-2-INDUCED-TEST] Round 5 matched_direct fixture - YYYY-MM-DD`
3. Record at least 30 seconds of content (you can be silent; just need a recording artifact)
4. End the meeting
5. Wait one WF-11 schedule cycle (≤30 min; check `n8n_executions list workflowId=IVkTrwmXcpuGDu6J` for the fire that picks up your meeting)
6. Inspect the exec body for that fire — Node 13 output should show `routingReason: "matched_direct"` (or `"matched_via_alias"` if your test domain has an alias entry)

### What to tell Claude
"Round 5 induced-test fixture created, meeting at <date/time>, exec <id> fired" — Claude will:
- Inspect Node 13's exec output
- Update handoff Dashboard row "Round 5 enum validation: matched_direct" from Tier 3 gate → VALIDATED
- Unblock 5 Tier-7 carry-forward items (Path D Stage 1b/2, Freshness Dashboard, Phase 2 calendarEventId)
- Update Implementation Plan WF-11 status section

### Cleanup (post-validation)
After Claude verifies matched_direct landed:
- DELETE the synthetic meeting from teams@'s Calendar
- DELETE the synthetic recording from Drive (will be in `Unmatched` or the matched client folder)
- DELETE the synthetic conference_id row from BQ `conference_ledger` (Claude can do this via a one-shot DDL)

---

## Critical-path summary

```
T2a.1 fire  -->  T2a.2 fire  -->  F-7 OPERATIONAL  -->  Stage 2 readiness check
T1.1 fire   -->  V-6 PASS   -->  Brief send (T1.3) authorized
Round 5 fixture  -->  matched_direct evidence captured  -->  Tier 3 T3.0 gate cleared
```

All 3 gates must close before Stage 2 ratification proceeds (Mon 2026-05-11 huddle → ~Wed 2026-05-13 ratification → ~Thu 2026-05-14 Layer-2 v1 apply).
