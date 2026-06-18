# G-B Layer-2 v1 Unblock Procedure

**Date authored**: 2026-05-24
**Operator**: Josh Delos (ChiefAIOfficer)
**Plan reference**: `reports/we-want-to-plan-modular-lollipop.md` external blocker #1 (gates U8a-apply only per Q10)
**Authoritative source**: `active/verification/preflight-receipts-G-B-Layer-2-v1-2026-05-23.json` (the BLOCKED gate artifact this procedure clears)

---

## Purpose

G-B Layer-2 v1 is the 8-DDL-op schema migration (7 ALTER ADD COLUMN + 1 CREATE TABLE) that adds `match_method`, `match_confidence`, `alias_age_days`, `routing_alternatives`, `matched_alias_key` to `conference_ledger`, `created_by` to `domain_alias`, `archive_enforcement` to `client_folder_registry`, plus the new `archive_action_audit` table.

This is the **prerequisite** for the verbatim-substrate-pivot plan's U8a-apply (Pinecone namespace creation + BQ `conference_transcripts` table). Per Q10 resolution: G-B unblock gates U8a-apply only, not the rest of the apply plan.

**Currently BLOCKED on 5 of 9 preflight receipts** (the JSON above). Receipts #0, #5, #6, #8 are correctly SKIPPED for G-B scope; Receipt #7 is structurally a POST-G-B receipt.

The blockers are mechanical, not conceptual. This procedure walks through clearing them.

---

## The 5 Blocked Receipts + Their Resolution

| Receipt | Blocker | How to clear |
|---|---|---|
| **#1 vars-actual-read** | Apply workflow not yet authored | Step 2 below — clone `9HBb8qpLat1hdVnL` template |
| **#2 credential-smoke** | SA-JWT fresh health unverified | Step 3 below — fire `HCzIDsDc6gW9Q2AK` from n8n UI |
| **#3 bq-tables-get** | Pre-apply schema fingerprint not captured | Step 3 below — same SA-JWT probe captures it |
| **#4 bq-insertall-dryrun** | Fixture `g-b-layer-2-v1-apply-seed.json` absent | Step 1 below — author the fixture |
| **#7 downstream-consumer-dryrun** | Consumer patches don't exist pre-G-B (structural) | DEFER — Receipt #7 fires in subsequent gates, not this one |

**4 mechanical blockers + 1 structural deferral.** All 4 mechanical blockers are operator-clearable in ~30 minutes total.

---

## Operator Unblock Sequence

The canonical unblock sequence (verbatim from the receipts JSON's `recommended_unblock_path`):

### Step 1 — Author the fixture (closes Receipt #4)

Create `active/verification/fixtures/g-b-layer-2-v1-apply-seed.json`. Per Deviation #7 binding rule, this fixture must:

- Have ≥1 synthetic `conference_ledger` row matching the **post-ALTER** schema (existing 20 cols + 5 new routing_context fields)
- Populate `match_method`, `match_confidence`, `alias_age_days`, `routing_alternatives`, `matched_alias_key` values matching the row-type-scoping rule (per `reports/here-s-a-thread-that-streamed-wreath.md:125`): only `ghl_matched` and `path_z_metadata_only` rows have these fields populated; other row types leave them NULL.

Fixture skeleton:

```json
{
  "fixture_name": "g-b-layer-2-v1-apply-seed",
  "fixture_purpose": "Synthetic conference_ledger row matching post-Layer-2-v1 schema for sb-preflight-receipts Receipt #4 BQ insertAll dry-run",
  "schema_version": "post-G-B-Layer-2-v1",
  "schema_columns": [
    "conference_id", "processing_status", "source_workflow", "execution_id",
    "organizer_email", "participant_emails", "meeting_title", "meeting_date",
    "pinecone_namespace", "pinecone_record_ids", "sb_category", "sensitivity",
    "sb_recording_exempt", "sb_exempt_reason", "discovered_at", "last_updated_at",
    "promoted_at", "reconciliation_last_checked_at", "reconciliation_status",
    "recording_file_id",
    "match_method", "match_confidence", "alias_age_days",
    "routing_alternatives", "matched_alias_key"
  ],
  "rows": [
    {
      "conference_id": "fixture_gb_layer2_v1_synthetic_001",
      "processing_status": "embedded",
      "source_workflow": "WF-fixture-gb-layer2-v1",
      "execution_id": "fixture-001",
      "organizer_email": "fixture@chiefaiofficer.com",
      "participant_emails": ["fixture@chiefaiofficer.com"],
      "meeting_title": "G-B Layer-2 v1 Fixture Synthetic Row",
      "meeting_date": "2026-05-24",
      "pinecone_namespace": "caio-pending-review",
      "pinecone_record_ids": ["fixture_gb_001"],
      "sb_category": "internal_ops",
      "sensitivity": "restricted",
      "sb_recording_exempt": false,
      "sb_exempt_reason": null,
      "discovered_at": "2026-05-24T00:00:00Z",
      "last_updated_at": "2026-05-24T00:00:00Z",
      "promoted_at": null,
      "reconciliation_last_checked_at": null,
      "reconciliation_status": "pending",
      "recording_file_id": null,
      "match_method": "ghl_matched",
      "match_confidence": 0.95,
      "alias_age_days": 14,
      "routing_alternatives": [],
      "matched_alias_key": "chiefaiofficer.com"
    }
  ]
}
```

Commit the fixture as a standalone PR or as part of the UG governance bundle.

### Step 2 — Clone the apply workflow (closes Receipts #1 + foundation for #2/#3)

Clone n8n workflow `9HBb8qpLat1hdVnL` (P2-DDL-Apply template, 3 nodes, INACTIVE).

In n8n UI:
1. Open `9HBb8qpLat1hdVnL`
2. Three-dot menu → Duplicate
3. Rename to `G-B-Layer-2-v1-Apply (one-shot, 2026-05-24)`
4. Update the Code node's SQL: swap the P2-DDL `CREATE TABLE` statements for the 8 G-B Layer-2 v1 DDL ops (7 ALTER ADD COLUMN + 1 CREATE TABLE) per `reports/here-s-a-thread-that-streamed-wreath.md:93-123`
5. Update the webhook path to `g-b-layer-2-v1-apply-2026-05-24` to avoid path collision
6. **Leave INACTIVE on create** (canonical clone-template-and-swap-SQL pattern)
7. Note the new workflow ID — needed for the re-run of `/sb-preflight-receipts` in Step 4

### Step 3 — Fire the SA-JWT health probe (closes Receipts #2 + #3)

Fire `HCzIDsDc6gW9Q2AK` (the Round5-BQLookup-Probe scaffold) from n8n UI:

1. Open `HCzIDsDc6gW9Q2AK` in n8n UI
2. Click "Execute Workflow" / "Test Workflow"
3. Inspect the response:
   - `steps.step1_mint.ok: true` → SA-JWT credential is healthy (closes Receipt #2)
   - `steps.step3_registry_lookup.ok: true` → `tables.get` against `client_folder_registry` works (closes Receipt #3 — though for the full pre-apply fingerprint we need targets `conference_ledger` + `domain_alias` + `client_folder_registry`; the scaffold only probes one. Consider extending or cloning the scaffold to probe all three for completeness.)
4. Save the response JSON to `active/verification/sa-jwt-health-2026-05-24.json` as evidence

Alternative for thorough schema fingerprint: clone `xqBFGZMxfBkvh4M9` (the prior `gb-verify-layer2v1-columns` workflow) — its 2026-05-14 fire artifact is at `active/verification/gb-verify-layer2v1-columns-2026-05-14.json`. Refire it to capture the current schema state, which should show `0/7 new columns present` (matching handoff line 99). Save as `active/verification/gb-verify-layer2v1-columns-2026-05-24.json`.

### Step 4 — Re-run `/sb-preflight-receipts` (gate verification)

Invoke the skill from a Claude session:

```
/sb-preflight-receipts workflow_id=<new_clone_id_from_step_2> target_change=g-b-layer-2-v1-apply
```

Expected outcome:
- Receipts #1, #2, #3, #4 → PASS (cleared by Steps 1-3 above)
- Receipts #0, #5, #6, #8 → correctly SKIPPED (G-B-only scope)
- Receipt #7 → structurally deferred (POST-G-B receipt, fires for downstream consumer patches in later gates)
- `overall_verdict: PASS`

Save the new JSON to `active/verification/preflight-receipts-G-B-Layer-2-v1-2026-05-24.json` (date-stamped re-run).

### Step 5 — Fire G-B-Layer-2 v1 Apply

ONLY after Step 4 returns `overall_verdict: PASS`:

1. Open `G-B-Layer-2-v1-Apply (one-shot, 2026-05-24)` from Step 2 in n8n UI
2. Activate (toggle Active = ON)
3. POST to the webhook to fire the apply
4. Inspect response — all 8 DDL ops should succeed
5. Capture the response JSON to `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json`
6. Deactivate the workflow (canonical one-shot pattern)
7. Verify post-apply schema via re-fire of the schema-verify scaffold from Step 3 — should now show `7/7 new columns present` + `archive_action_audit` table exists

---

## Estimated Wall-Clock

- Step 1 (fixture authoring): 10-15 min
- Step 2 (workflow clone + SQL swap): 15-20 min (Code-node has 8 SQL ops to author)
- Step 3 (SA-JWT health probe): 2-3 min
- Step 4 (re-run preflight gate): 1-2 min from a Claude session
- Step 5 (apply + verify): 5-10 min

**Total: ~30-50 min if no surprises; up to 2-3 days if SA-JWT debugging needed** (per Q10 + Lens 1).

---

## Verification Post-Unblock

When G-B Layer-2 v1 apply completes:

- [ ] `conference_ledger.match_method` column exists (was absent)
- [ ] `conference_ledger.match_confidence` column exists
- [ ] `conference_ledger.alias_age_days` column exists
- [ ] `conference_ledger.routing_alternatives` column exists
- [ ] `conference_ledger.matched_alias_key` column exists
- [ ] `domain_alias.created_by` column exists
- [ ] `client_folder_registry.archive_enforcement` column exists
- [ ] `single_brain_audit.archive_action_audit` table exists
- [ ] Post-apply schema fingerprint captured at `active/verification/gb-verify-layer2v1-columns-2026-05-24.json` showing 7/7 new columns
- [ ] Apply result JSON committed to repo at `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json`

When all 10 boxes check, **U8a-apply is unblocked**.

---

## Rollback Procedure

If any DDL op fails during Step 5:

1. BigQuery DDL is transactional within a single multi-statement script BUT failed mid-batch leaves partial state. Capture the response JSON immediately to identify which ops succeeded.
2. For ALTER ADD COLUMN failures: column may have been added but population logic broken. The DDL itself is reversible via `ALTER TABLE ... DROP COLUMN` but G-B Layer-2 v1 spec did not include rollback DDL — author it ad-hoc.
3. For CREATE TABLE archive_action_audit failure: `DROP TABLE archive_action_audit` reverses cleanly.
4. Re-fire after fixing the root cause.

If rollback can't restore pre-apply state cleanly, escalate: G-B Layer-2 v1 is a multi-week dependency for several plans, not just this one — operator may decide to land a partial fix + Tracker entry rather than full rollback.

---

## Structural Note (from the BLOCKED gate JSON)

The receipts JSON's `structural_note` field flagged:

> The gate as authored assumes the apply workflow exists pre-gate (so $vars can be read, JSON can be fingerprinted, downstream consumers can be dry-run'd). For greenfield apply workflows that follow the 'clone-template-and-swap-SQL' pattern, the gate must either run AFTER clone-but-BEFORE-activation, OR the spec needs an 'allow gate to fire on the template-with-swapped-SQL-as-a-plan-file' affordance.

This is a known fold-finding (per MEMORY `feedback_preflight_gate_clone_template_idiom.md`). It's not a blocker for this G-B unblock; it's a future improvement to the `sb-preflight-receipts` skill itself. Tracker entry recommended after G-B Layer-2 v1 lands.

---

## Related Files

- BLOCKED gate JSON: `active/verification/preflight-receipts-G-B-Layer-2-v1-2026-05-23.json`
- Schema-additions spec: `reports/here-s-a-thread-that-streamed-wreath.md` §Schema Additions lines 93-123
- Prior schema-verify artifact: `active/verification/gb-verify-layer2v1-columns-2026-05-14.json`
- Clone template: n8n workflow `9HBb8qpLat1hdVnL` (P2-DDL-Apply, 3 nodes, INACTIVE)
- SA-JWT health scaffold: n8n workflow `HCzIDsDc6gW9Q2AK` (Round5-BQLookup-Probe, 3 nodes, ACTIVE)
- Schema-verify scaffold: n8n workflow `xqBFGZMxfBkvh4M9` (gb-verify-layer2v1-columns, 2026-05-14)
