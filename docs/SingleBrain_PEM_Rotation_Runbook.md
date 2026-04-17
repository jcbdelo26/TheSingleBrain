# Single Brain — Service Account PEM Rotation Runbook

**Purpose**: Rotate the `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com` private key (PEM) across all live workflows with zero-downtime, without leaking the new key, and with D8 token cache cleared so the old identity stops being reused by cached access tokens.

**Cadence**: every 90 days (next due: 2026-07-16 at the latest, assuming current key minted 2026-04-17). Also run immediately if:
- A PEM leak is suspected (check logs, screenshots, pasted clipboards, accidental commits)
- An ops handoff to a new operator occurs
- GCP IAM flags the key as compromised

**Time to complete**: ~30 minutes (15 min in GCP Console + n8n UI, 15 min smoke test + verification).

**Reversibility**: full — old key remains valid until manually deleted, so you can always fall back mid-rotation by re-setting `$vars` to the old base64 chunks.

---

## Scope — what this runbook covers

Six n8n locations reference the PEM today. All six read the SAME 3 `$vars` (`SA_PEM_B64_1/2/3`) and reassemble via the same pattern. Rotating the `$vars` once propagates to all six.

| # | Workflow | Workflow ID | Node | Purpose |
|---|----------|-------------|------|---------|
| 1 | WF-11 (Meet Recording Sync) | `IVkTrwmXcpuGDu6J` | `Node 2 - JWT + Setup` | Mints DWD JWT impersonating `joshdelos@chiefaiofficer.com` for Calendar API reads |
| 2 | WF-11 | `IVkTrwmXcpuGDu6J` | `Node 8 - Build Items + Drive Token` | Mints DWD JWT for Drive file copy into `teams@chiefaiofficer.com`'s Recording folder |
| 3 | WF-12 (Calendar Event Watcher) | `DSp9WdWAKhxAL3gM` | `Read State` (node2) | Reads PEM chunks into execution scope; PEM reused by downstream JWT builders in same flow |
| 4 | WF-12 | `DSp9WdWAKhxAL3gM` | `Build Per-User JWT` (node6) | Signs DWD JWT per domain user for calendar incremental sync (impersonates each user) |
| 5 | WF-12 | `DSp9WdWAKhxAL3gM` | `Build Organizer JWT` (node13) | Signs DWD JWT impersonating each meeting organizer for PATCH-Event attendee injection |
| 6 | WF-BQ-Audit-Insert (shared subworkflow) | `bRGv8KZdBkSccllp` | `Mint BQ Token + Prepare Body` | Mints SA-IAM JWT (no impersonation — `sub` claim omitted) for BigQuery streaming insert |

**Not in scope**:
- GoHighLevel, OpenAI, Pinecone credentials (separate rotation runbooks; not tied to this SA)
- WF-07's `googleCalendarOAuth2Api` OAuth2 credential (uses joshdelos@'s personal OAuth, not SA) — see [SingleBrain_DWD_Scope_Audit.md:56](SingleBrain_DWD_Scope_Audit.md#L56)
- Pinecone/Slack/GHL credentials stored in n8n's credential store (different rotation path)

---

## Pre-rotation checklist

Run through these BEFORE generating the new PEM so the live system is stable at rotation start:

- [ ] Confirm no active n8n executions are mid-flight (`mcp__n8n-direct__n8n_executions action=list limit=5` — all should be `success` or `waiting`).
- [ ] Note current D1 cutoff (`2026-04-20T00:00:00Z` as of 2026-04-17). If real meetings are flowing post-April-20, consider pausing WF-11 scheduling briefly (optional — see "Live-data mitigations" below).
- [ ] Confirm GCP IAM permissions: the operator needs `roles/iam.serviceAccountKeyAdmin` on `n8n-google-meet-and-gemini@...`. `joshdelos@` as Project Owner has this by default.
- [ ] Access to n8n UI with permission to edit Variables and read workflow JSON (admin-level n8n access).

---

## Rotation procedure — 5 steps

### Step 1 — Mint a new key in GCP IAM Console

1. Navigate to **GCP Console → IAM & Admin → Service Accounts**
2. Open the `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com` row
3. Click the **Keys** tab
4. Click **Add Key → Create new key → JSON → Create**
5. A JSON file downloads. Open it locally with a text editor. Locate the `"private_key"` field — a multi-line PEM starting with `-----BEGIN PRIVATE KEY-----` and ending with `-----END PRIVATE KEY-----`.

**Important**: do NOT delete the old key yet. Both keys remain valid concurrently — this is what enables zero-downtime rotation.

### Step 2 — Split the new PEM into 3 base64 chunks

The 3-chunk pattern exists because n8n Variables have a per-variable size limit below the PEM length. The reassembly order is lexicographic (`_1 + _2 + _3`).

Run this locally (Python, Node, or any shell — pick whichever you trust):

```python
# Python one-liner alternative (if python3 is on your PATH):
import base64
pem = """-----BEGIN PRIVATE KEY-----
(paste the multi-line private_key value from the downloaded JSON here,
 preserving all newlines exactly as they appear in the JSON — use
 raw string literal to avoid newline re-escaping)
-----END PRIVATE KEY-----
"""
b64 = base64.b64encode(pem.encode('utf-8')).decode('ascii')
# Split into 3 roughly equal chunks. Any split points work — n8n just concatenates in order.
n = len(b64)
third = n // 3
print("SA_PEM_B64_1:", b64[:third])
print("SA_PEM_B64_2:", b64[third:2*third])
print("SA_PEM_B64_3:", b64[2*third:])
```

**Critical — newline preservation**: the `private_key` field in the downloaded JSON uses `\n` escape sequences. When copying into a Python string, either (a) use the raw JSON-decoded value (preferred: `json.load(open('key.json'))['private_key']`) or (b) manually convert `\n` literal sequences to real newlines. A PEM with wrong newlines will parse but produce invalid signatures — silent failure mode.

Safer 3-line Python from a downloaded file:

```python
import json, base64
pem = json.load(open('path/to/downloaded-key.json'))['private_key']
b64 = base64.b64encode(pem.encode('utf-8')).decode('ascii')
n = len(b64); t = n // 3
print(b64[:t]); print(b64[t:2*t]); print(b64[2*t:])
```

**Do NOT** paste the 3 chunks anywhere logged, committed, or shared. They reconstruct the full private key when concatenated.

### Step 3 — Update n8n Variables

1. Open **n8n UI → Settings → Variables**
2. Find `SA_PEM_B64_1`, `SA_PEM_B64_2`, `SA_PEM_B64_3`
3. Replace each value with the corresponding chunk from Step 2. Save each variable individually.
4. Double-check: each variable's saved value must be the base64-only string — no quotes, no surrounding whitespace, no accidental newline at the end.

**Atomicity caveat**: n8n Variables update one at a time. Between "saved chunk 1" and "saved chunk 3", any JWT mint in a live execution will reassemble a corrupt PEM (new chunk 1 + old chunk 2 + old chunk 3) and fail signature validation. The mitigation options:
- **Quick**: update all 3 Variables in <10 seconds. In practice, WF-11 runs every 30 min, so the collision window is tiny.
- **Safer (if real meetings are flowing)**: temporarily deactivate WF-11 before updating (`mcp__n8n-direct__n8n_update_partial_workflow id=IVkTrwmXcpuGDu6J active=false`), run the 3 saves, reactivate. WF-12 runs every 3 min and may catch a mid-rotation mint — consider pausing it too (`pZrBwr63GLmOSzHW`).

### Step 4 — Clear the D8 token cache

The WF-BQ-Audit-Insert subworkflow caches the BQ access token in `$getWorkflowStaticData('global')` with a 5-minute expiry buffer. A cached token minted with the OLD PEM remains valid until its own 1-hour Google expiry — meaning without this step, BigQuery writes would continue using the OLD identity for up to 1 hour post-rotation. Not a correctness issue (the token is still valid as far as Google is concerned), but it obscures rotation success/failure.

**Procedure**: deactivate then reactivate WF-BQ-Audit-Insert. n8n's static data survives only while the workflow is active.

Cross-reference: [SingleBrain_FirstData_Validation_Runbook.md:217](SingleBrain_FirstData_Validation_Runbook.md#L217) documents the same deactivate-reactivate pattern for cache-corruption recovery.

```
mcp__n8n-direct__n8n_update_partial_workflow id=bRGv8KZdBkSccllp operations=[{"type":"setActive","active":false}]
# wait 5 seconds for any in-flight execution to release static data
mcp__n8n-direct__n8n_update_partial_workflow id=bRGv8KZdBkSccllp operations=[{"type":"setActive","active":true}]
```

Alternative (UI): toggle the Active slider off → wait 5s → toggle back on.

**Do not skip this step** even if you believe no executions have run since the rotation. The cache also persists across restarts of the n8n worker.

### Step 5 — Smoke test

Validate the new PEM works end-to-end BEFORE deleting the old key.

**Test A — BQ audit write path (shortest)**:

Create a temporary test trigger (or use an existing test harness) that invokes WF-BQ-Audit-Insert with a harmless row into the `query_audit` table. Expected: HTTP 200 from `tabledata.insertAll`, empty `insertErrors` array.

A minimal invocation payload:
```json
{
  "tableName": "query_audit",
  "insertId": "pem-rotation-smoke-<UUID>",
  "row": {
    "query_id": "pem-rotation-smoke-<UUID>",
    "queried_at": "<current ISO timestamp>",
    "query_text": "PEM rotation smoke test",
    "query_intent": "rotation_verification"
  }
}
```

After success, `DELETE` the test row from `query_audit` so it doesn't pollute the audit log:
```sql
DELETE FROM `high-bee-492616-f4.single_brain_audit.query_audit`
WHERE query_id = 'pem-rotation-smoke-<UUID>'
```

**Test B — WF-11 end-to-end (if real meetings are flowing post-April-20)**:

Wait for the next scheduled WF-11 execution (30-min cadence). Expected behavior:
- `mcp__n8n-direct__n8n_executions action=get id=<execId>` returns `status: "success"`
- No `BQ: Audit Write Failure Alert` messages in `#single-brain-ops-alerts`
- If an eligible meeting flowed: 4-5 rows in `conference_ledger`, recent `last_updated_at`

**Test C — WF-12 DWD (PATCH)**:

Wait for the next scheduled WF-12 execution (3-min cadence). Expected: `status: "success"`, no errors from Node 6 (Calendar) or Node 13 (Drive).

### Step 6 — Delete the old key in GCP IAM

ONLY after all smoke tests pass:

1. GCP Console → IAM & Admin → Service Accounts → the SA → Keys tab
2. Identify the OLD key (by creation date — the one you're rotating OUT)
3. Click the trash icon → Delete

**Rollback point**: up until this deletion, the rotation is fully reversible (restore the old chunks to the 3 `$vars`, deactivate-reactivate WF-BQ-Audit-Insert, and the system returns to pre-rotation state). After deletion of the old key, rollback requires minting yet another new key.

---

## Verification queries (post-rotation)

Confirm writes are landing with the new identity:

```sql
-- Query 1: recent writes prove auth is working
SELECT processing_status, COUNT(*) AS rows_written, MAX(last_updated_at) AS latest
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE last_updated_at > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
GROUP BY processing_status
ORDER BY latest DESC;
```

```sql
-- Query 2: confirm the D8 cache-clear did force a fresh mint
-- (indirect — look for evenness of row timing. If the first post-rotation row landed
-- within 5 min of the $vars save, the cache was either cleared or the old cached token
-- happened to also work. If the first row is gapped by exactly the prior cache TTL, that's
-- a symptom of cache not being cleared — re-run Step 4.)
SELECT last_updated_at, processing_status
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
ORDER BY last_updated_at DESC LIMIT 5;
```

---

## Failure modes and recovery

| Symptom | Likely cause | Recovery |
|---------|--------------|----------|
| WF-BQ-Audit-Insert throws `invalid_grant: Invalid JWT Signature` | New PEM chunks concatenate to malformed PEM (newline corruption most common) | Re-run Step 2 with `json.load` approach; re-save `$vars`; redo Step 4 cache clear |
| WF-BQ-Audit-Insert throws `invalid_grant: Account not found` | Old key deleted prematurely before `$vars` saved | Restore old key from the downloaded JSON you kept as backup, OR mint another new key and retry |
| `#single-brain-ops-alerts` flooded with `BQ: Audit Write Failure Alert` for minutes after rotation | D8 cache holds a token minted with old-PEM credentials (Google still accepts it as valid until its 1hr expiry, but subsequent requests mid-transition see alternating 200/403) | Run Step 4 again — cache-clear fixes this |
| WF-11 Node 2 throws signature failure but WF-BQ-Audit-Insert works | Different crypto paths treat PEM concatenation differently — WF-11 Node 2 may be caching PEM bytes in its own Code node scope. Restart the workflow (deactivate → reactivate) to flush any in-memory PEM buffers | Deactivate-reactivate WF-11 |
| All smoke tests pass but GCP IAM shows no "last used" update on the new key | GCP's last-used timestamp updates on a lag (up to 24h) | Wait, re-check next day. Do NOT delete old key based on this alone. |

---

## What NOT to do

- **Don't** commit any PEM chunk or the full downloaded JSON to git. The repo is public-adjacent; a PEM leak compromises the SA and requires full rotation + audit of access logs.
- **Don't** paste PEM chunks into Slack, Discord, email, or any chat system. Even private channels index message content.
- **Don't** skip Step 4 (cache clear). "I'll let it expire naturally" = 1 hour of dual-identity writes; every audit row written during that window traces to the old key in GCP access logs.
- **Don't** delete the old key (Step 6) before smoke tests pass. Deleting is the one irreversible action in this runbook.
- **Don't** rotate during peak meeting times. WF-11's 30-min poll + WF-12's 3-min poll mean low-traffic windows (e.g., weekend evenings US Pacific) are safer. For Single Brain's current usage pattern, any time outside business hours 9 AM – 5 PM Pacific works.

---

## Live-data mitigations (post-April-20)

Once real meetings are flowing and PM promotes are happening in `#single-brain-ops-alerts`, rotation has nonzero user-visible risk (a failed PM approval retry, a missed audit row). Two compensations:

1. **Pause WF-12 + WF-11 briefly during Step 3**: deactivate both before updating `$vars`, reactivate after. Meetings queued during the pause are processed by the next scheduled poll (WF-12 within 3 min, WF-11 within 30 min) — the `processedFiles` staticData de-dups so nothing is lost.

2. **Announce in `#single-brain-ops-alerts` before starting**: a 1-line heads-up so PMs don't panic if they click Promote mid-rotation and see a transient failure. Example: "🔧 SA key rotation in progress (Step 3 of 6). WF-11 paused ~5 min. Promote buttons will be rejected transiently — retry after 5 min."

---

## Audit trail

Record each rotation in `docs/SingleBrain_SOP_Deviations.md`? — NO. Rotation is a planned security operation, not a deviation. Instead, log rotations here at the bottom of this file:

| Rotation date | Operator | Old key fingerprint (last 8 chars) | New key fingerprint (last 8 chars) | Notes |
|---------------|----------|-------------------------------------|-------------------------------------|-------|
| *(fill on first rotation)* | | | | Initial rotation after runbook creation |

(Fingerprint is the last 8 chars of the `private_key_id` field in the downloaded JSON — useful for identifying which key was in use during a GCP access-log review without exposing the full key ID.)

---

## Cross-references

- [SingleBrain_DWD_Scope_Audit.md](SingleBrain_DWD_Scope_Audit.md) — the 6 DWD scopes that must remain intact across rotation (rotation does NOT change scopes, but a scope audit complements key rotation)
- [SingleBrain_FirstData_Validation_Runbook.md:217](SingleBrain_FirstData_Validation_Runbook.md#L217) — D8 staticData cache-clear procedure (mirrored in Step 4 here)
- [SingleBrain_Handoff_2026_04_16.md](SingleBrain_Handoff_2026_04_16.md) — current authoritative state of WF-11 / WF-11b-Commands / WF-11b-Promote / WF-BQ-Audit-Insert
- [SingleBrain_SOP_Deviations.md](SingleBrain_SOP_Deviations.md) — register for any deviation from this runbook's steps
- `reports/indexed-spinning-steele.md` — the plan file tracking Track A (P5 = this runbook)

---

*Runbook v1.0 — 2026-04-17. Scope: 4 PEM-consuming locations, 5 rotation steps, 1 cache-clear step, 1 deletion step. Reversible until Step 6.*
