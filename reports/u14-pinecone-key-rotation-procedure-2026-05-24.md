# U14 Pinecone Key Rotation Procedure

**Date authored**: 2026-05-24
**Amended**: 2026-05-25 — 3-key scope extension per U8a HIGH self-finding (`pinecone-dsar-delete` added); Step 0 MCP diagnostic added; consumer table extended with K2 helper + DSAR cascade.
**Operator**: Josh Delos (ChiefAIOfficer)
**Plan reference**: `reports/we-want-to-plan-modular-lollipop.md` U14
**Tier**: Builder ($20/mo flat, operator-upgraded 2026-05-23)
**Cross-references**:
- U8a Apply prereqs (3-key scope source): `reports/conference-transcripts-bq-pinecone-schema.md` § "Apply prereqs"
- U8b K2 helper contract (consumer of the new keys): `reports/pinecone-k2-client-contract.md`
- sb-preflight-receipts Receipt #5 blocker: `active/verification/preflight-receipts-WF-11-2026-05-25.json`

---

## Purpose

The plan's U14 spec requires Pinecone API keys to be split into **role-scoped triples** so that the K2 metadata-filter enforcement contract has tier-level guardrails (separate read-only key from read-write key from DSAR-delete key). This procedure documents the exact admin-console steps + the post-rotation verification.

**Scope amendment (2026-05-25)**: Original procedure specified 2 keys (`pinecone-hermes-readonly` + `pinecone-n8n-rw`). PR-2 /claudex:review HIGH self-finding on U8a expanded this to **3 keys** by separating DSAR-delete operations (`pinecone-dsar-delete`) from general n8n-rw. Rationale: DSAR-cascade deletion is a high-blast-radius surface that should not share credential surface with forward ingest; separate key allows independent audit + revocation if DSAR worker is compromised.

**Critical constraint**: Pinecone Builder tier does NOT provide native RBAC (per Q14 + Lens C cost finding). Key role-scoping is application-tier discipline only — there is no Pinecone-side enforcement that prevents a read-only key from upserting. The discipline is purely operator-controlled: name keys with role suffixes, store separately, never hand the wrong one to the wrong consumer.

---

## Pre-Rotation Inventory

Before rotating, capture the current key state in `active/verification/u14-pre-rotation-snapshot-2026-05-24.json`:

```json
{
  "captured_at": "2026-05-24T??:??:??Z",
  "captured_by": "josh@chiefaiofficer.com",
  "tier": "Builder",
  "current_keys": [
    {
      "key_name": "<exact name from Pinecone console>",
      "created_at": "<iso>",
      "last_used_at": "<iso if visible>",
      "consumer": "<n8n workflow IDs / Hermes / etc>"
    }
  ]
}
```

If only one key exists today, that's the implicit "do-everything" key that will be retired post-rotation.

---

## Rotation Steps

### Step 0 — Pre-Rotation Diagnostic (NEW, 2026-05-25)

**Why**: Receipt #5 of sb-preflight-receipts (2026-05-25 fire) failed with `api.pinecone.io/indexes` returning 401 auth error. Diagnostic must establish *which* key the Claude Code Pinecone MCP is currently configured against BEFORE rotation — otherwise the rotation can succeed while the MCP remains broken (silent failure mode).

Run the following diagnostic checks:

1. **Operator-only**: Open `~/.claude/settings.json` (Windows: `C:\Users\ADMIN\.claude\settings.json`) and search for any `pinecone` / `PINECONE_API_KEY` reference. Record the first 4 characters of the configured key (e.g., `pcsk` for Pinecone API keys) in the snapshot.
2. **Operator-only**: If not in user-scope settings, check the MCP server's own config — typically `~/.claude/mcp-servers/pinecone/.env` or a registered MCP server in `~/.claude.json`. Record key prefix.
3. **MCP-side**: Invoke `mcp__plugin_pinecone_pinecone__list-indexes` from a Claude Code session. If it returns 401, the MCP-configured key is invalid; if it returns indexes, the key is valid and Receipt #5 was a transient issue (unlikely given persistence).
4. **n8n-side**: Open n8n UI → Credentials → find the Pinecone HTTP credential (called by WF-11 Node 18, WF-Pinecone-Promote). Record the credential name and confirm `last_used_at` timestamp via n8n credential metadata MCP.

Capture results in `active/verification/u14-pre-rotation-snapshot-<YYYY-MM-DD>.json` (template provided at `active/verification/u14-pre-rotation-snapshot-2026-05-25.json` — fill in the redacted fields).

**Decision tree based on Step 0 results**:

| MCP key state | n8n key state | Action |
|---|---|---|
| Returns 401 | `last_used_at` recent (within 24h) | n8n key is alive, MCP key is dead/stale. Proceed with rotation; ensure MCP receives one of the new keys (`pinecone-hermes-readonly` makes sense for MCP read-only diagnostic surface). |
| Returns 401 | `last_used_at` stale (>72h) | Both surfaces stale. Strong signal a rotation event already happened externally. Proceed with full rotation; treat existing n8n key as compromised. |
| Returns valid | `last_used_at` recent | MCP is fine; Receipt #5 was a transient API issue. Re-fire sb-preflight-receipts before rotating. Don't rotate on a transient symptom. |
| Returns valid | `last_used_at` stale | Inverse problem — possible n8n credential was orphaned but MCP key works. Investigate n8n credential health separately. |

### Step 1 — Create new keys in Pinecone Console

Navigate: `app.pinecone.io` → `Joshua Delos's Org` → `Access` → `API Keys` → `Create API Key`

Create **three new keys** (per U8a HIGH self-finding extension, 2026-05-24 PM):

| Key name | Role | Storage destination |
|---|---|---|
| `pinecone-hermes-readonly` | Used by Hermes for citation queries + Claude Code MCP diagnostic surface. Read-only by application-tier discipline (Builder has no RBAC enforcement). | n8n credential store + HITL OPS env + `~/.claude/settings.json` (MCP) |
| `pinecone-n8n-rw` | Used by WF-11 (forward ingest), U9 backfill (`WF-Verbatim-Backfill`), and U15 re-embed runbook for upserts. Read-write for forward-ingest paths only. | n8n credential store only (NOT shared with HITL OPS, NOT shared with MCP) |
| `pinecone-dsar-delete` | Used exclusively by U18 DSAR worker (`dsar_outbox` state machine) for cascade deletion from Pinecone. Read-write but scope-discipline limits to delete ops only. | n8n credential store only (in dedicated DSAR worker; never shared with WF-11 / forward-ingest paths) |

Note: Builder tier max indexes = 10, max namespaces = 1,000. Currently using 1 index (`single-brain`) with 2-3 active namespaces (`caio-engagements`, `caio-pending-review`). Plenty of headroom.

### Step 2 — Update n8n credential store

In n8n UI → `Credentials` → for each Pinecone HTTP Request credential:

- **Existing `pinecone-do-everything` credential** (or whatever the current name is): rename to `pinecone-legacy-rw-pre-rotation-2026-05-25` and mark `Notes: SCHEDULED FOR DELETION after Step 4 verification.` Do NOT delete yet — multiple production workflows depend on it.
- **Create `pinecone-hermes-readonly` credential**: paste the new readonly key
- **Create `pinecone-n8n-rw` credential**: paste the new RW key
- **Create `pinecone-dsar-delete` credential**: paste the new DSAR-delete key (parked for U18 DSAR worker apply; no consumer yet)

**MCP update (Step 0 follow-through)**: Open `~/.claude/settings.json` (or wherever Step 0 located the MCP-configured key) and replace the legacy key value with the new `pinecone-hermes-readonly` key. Save. Re-fire `mcp__plugin_pinecone_pinecone__list-indexes` to verify resolution. If it returns the `single-brain` index, the MCP is unblocked.

### Step 3 — Migrate consumer workflows to new credentials

Walk through each consumer and update credential reference:

| Consumer | Workflow ID | Migrate to |
|---|---|---|
| WF-11 (Google Meet → BQ → Pinecone) | `IVkTrwmXcpuGDu6J` | `pinecone-n8n-rw` |
| WF-Pinecone-Promote (caio-pending-review → caio-engagements) | `90AxnfJckVb1X2Z1` | `pinecone-n8n-rw` |
| WF-Verbatim-Backfill (future, per U9-apply) | TBD | `pinecone-n8n-rw` |
| U18 DSAR worker (future, per U18-apply) | TBD | `pinecone-dsar-delete` |
| WF-PProbe-A | `JupzzNIUrgjCeFJT` | N/A — no Pinecone calls; BQ only |
| WF-PProbe-B | `cTDbhN5zhXbn2bhe` | N/A — no Pinecone calls; BQ only |
| Any Hermes calls (future, per U10-apply in HITL OPS) | TBD (HITL OPS repo) | `pinecone-hermes-readonly` |
| Claude Code Pinecone MCP (diagnostic surface) | N/A (host config) | `pinecone-hermes-readonly` (read-only is sufficient for diagnostics) |

For each workflow that needs migration:
1. Open workflow in n8n UI
2. Find every node that uses the legacy Pinecone credential (typically HTTP Request nodes calling `pinecone.io` URLs)
3. Change credential dropdown to `pinecone-n8n-rw` (or `pinecone-hermes-readonly` for Hermes)
4. Save workflow

### Step 4 — Verification (smoke test)

For each migrated workflow:

1. **WF-11**: trigger a synthetic test fire via n8n UI's "Execute Workflow" button using a known-safe test conference_id. Verify the Pinecone upsert step succeeds. Check the execution log for the credential name used.
2. **WF-Pinecone-Promote**: trigger a no-op test (a conference that's already promoted) to verify the credential resolves correctly without firing a real promotion.

If either fails: roll back by re-assigning the legacy credential to the failed workflow, then debug the new credential separately. Do NOT proceed to Step 5 until both verifications pass.

### Step 5 — Retire the legacy key

After Step 4 verification passes for ALL consumer workflows:

1. Open Pinecone Console → API Keys
2. Find the legacy `pinecone-do-everything` key
3. Revoke it (do NOT just delete from n8n — revoke from Pinecone so it's globally invalid)
4. Rename the n8n credential `pinecone-legacy-rw-pre-rotation-2026-05-24` to `pinecone-LEGACY-REVOKED-2026-05-24` and add `Notes: Revoked at Pinecone console 2026-05-24. n8n credential preserved as audit anchor; will be deleted 30 days post-revocation.`
5. Capture post-rotation state in `active/verification/u14-post-rotation-snapshot-2026-05-24.json`

### Step 6 — Configure `pinecone_query_audit` BQ table (per U8 schema spec)

The K2 audit-log table must exist before Hermes citation queries fire. Per U8-apply (in the future apply plan):

```sql
CREATE TABLE `high-bee-492616-f4.single_brain_audit.pinecone_query_audit` (
  query_id          STRING NOT NULL,
  query_at          TIMESTAMP NOT NULL,
  requester_email   STRING,
  namespace         STRING,
  filter_client_slug STRING,
  top_k             INT64,
  latency_ms        INT64,
  result_class      STRING,  -- empty_no_records|denied_authz_mismatch|denied_residency_deferral|denied_counsel_pending|invalid_slug|bypass_attempt
  event_type        STRING,
  bypass_attempt    BOOL DEFAULT FALSE
)
PARTITION BY DATE(query_at)
CLUSTER BY namespace, filter_client_slug;
```

This DDL fires as part of U8a-apply, NOT as part of U14. U14's job is only the key rotation + audit-log readiness check (verifying the table exists post-U8a-apply).

### Step 7 — Configure billing alert

Pinecone Console → Billing → Spend Alerts → Add alert:

- **Threshold**: $40/mo (2× Builder flat)
- **Notify**: josh@chiefaiofficer.com + `#single-brain-ops` Slack channel
- **Reason**: Lens C found OpenAI cost is ~$0.05/mo and unlikely to trip a $40 threshold; this is a guardrail floor, not anomaly-detection. Service-specific anomaly alerts (OpenAI daily >$1, 7-day projected >$5) fire from app tier via U18 ops-runbook telemetry.

---

## Post-Rotation State Verification

After Step 5 + Step 7 complete, the substrate is U14-ready:

- [ ] `pinecone-hermes-readonly` key exists in Pinecone Console
- [ ] `pinecone-n8n-rw` key exists in Pinecone Console
- [ ] `pinecone-dsar-delete` key exists in Pinecone Console (parked for U18 DSAR worker)
- [ ] Legacy `pinecone-do-everything` key is REVOKED at Pinecone Console
- [ ] WF-11 + WF-Pinecone-Promote use `pinecone-n8n-rw` credential in n8n
- [ ] Claude Code Pinecone MCP configured with `pinecone-hermes-readonly` key (verify via `list-indexes` returning `single-brain`)
- [ ] `active/verification/u14-pre-rotation-snapshot-<execution-date>.json` committed to repo
- [ ] `active/verification/u14-post-rotation-snapshot-<execution-date>.json` committed to repo
- [ ] Billing alert configured at $40/mo
- [ ] sb-preflight-receipts Receipt #5 re-fired: returns `PASS` (Pinecone cycle fetch → upsert → query → delete succeeds against canary record)

When all 10 boxes check, U14 is complete and U8a-apply (Pinecone namespace creation) is unblocked.

---

## Rollback Procedure (if rotation breaks production)

If any consumer workflow fails after migration AND debugging the new credential takes >1 hour:

1. Open the failing workflow in n8n UI
2. Re-assign the legacy credential (`pinecone-legacy-rw-pre-rotation-2026-05-24`) to the failing nodes
3. Save + test
4. Do NOT proceed with Step 5 retirement until the new credential is debugged
5. The legacy key remains valid at Pinecone Console until Step 5 retires it — this is the rollback safety net

The 30-day-post-revocation deletion window for the n8n legacy credential preserves the audit anchor and provides extra rollback margin.

---

## Related Files

- Plan: `reports/we-want-to-plan-modular-lollipop.md` U14
- Tier rationale: `reports/pinecone-tier-upgrade-rationale-2026-05-23.md` (to be authored as part of U14 PR)
- Pre/post snapshots: `active/verification/u14-{pre,post}-rotation-snapshot-2026-05-24.json`
