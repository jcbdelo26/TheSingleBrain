-- P2 — BigQuery DDL for folder-structure plan (Round 4)
-- Plan: reports/help-me-brainstorm-how-partitioned-rocket.md
-- Spec:  reports/p2-bq-ddl-spec.md
-- Project: high-bee-492616-f4 (R3-confirmed)
-- Dataset: single_brain_audit
--
-- USAGE:
--   bq query --use_legacy_sql=false --project_id=high-bee-492616-f4 < reports/p2-bq-ddl-tables.sql
--
-- All three tables use CREATE TABLE IF NOT EXISTS for idempotent re-apply safety.
-- All NOT NULL TIMESTAMP fields must be supplied by the inserter (no DEFAULT clauses)
-- per CLAUDE.md "BQ streaming insert ignores DEFAULT" gotcha.

-- ---------------------------------------------------------------------------
-- 1) precopy_claim — idempotent pre-Drive-copy claim
--    Replaces staticData.processedFiles (Deviation #3 v2a residual; CX-5 / V-5)
--    Per-recording grain (C2-M7): claim_key = Drive fileId
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.precopy_claim` (
  claim_key       STRING NOT NULL OPTIONS(description="Drive fileId of the recording or notes artifact being claimed for copy. Per-recording grain (C2-M7)."),
  conference_id   STRING           OPTIONS(description="Meet conference code. Joinable to conference_ledger. NULL allowed because some claim contexts (notes artifacts, secondary fetch) may resolve conference_id late."),
  claimed_at      TIMESTAMP NOT NULL OPTIONS(description="When the claim was written. NOT NULL — must be sent on every insert (DEFAULT not applied by tabledata.insertAll)."),
  worker_exec_id  STRING           OPTIONS(description="n8n execution ID that wrote this claim.")
)
PARTITION BY DATE(claimed_at)
OPTIONS (
  description="Idempotent pre-copy claim. WF-11 Node 12d writes one row per (fileId) before Node 10 attempts files.copy. insertId = claim_key provides BigQuery-side idempotency under retry storms. Replaces staticData.processedFiles which only persisted on workflow SUCCESS (Deviation #3 root cause).",
  partition_expiration_days=180,
  labels=[("plan", "folder-structure-round4"), ("p2", "true")]
);

-- ---------------------------------------------------------------------------
-- 2) slack_notification_dedup — per-recording Slack notification dedup (BQ-backed)
--    Subsumes Apr 21 Deviation #2 staticData.externalOrgAlertsSeen (C2-3)
--    Composite lookup key: (dedup_key, notification_type)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.slack_notification_dedup` (
  dedup_key         STRING NOT NULL OPTIONS(description="Drive fileId of the recording the notification refers to. Per-recording grain (C2-3)."),
  notification_type STRING NOT NULL OPTIONS(description="Enum: 'external_org_alert' | 'unmatched_alert' | 'pm_review_promote'. Distinguishes notification classes that share the same dedup_key."),
  dedup_at          TIMESTAMP NOT NULL OPTIONS(description="When the dedup row was written. NOT NULL — must be sent on every insert."),
  meeting_title     STRING           OPTIONS(description="Optional context for human debugging. Not used for dedup logic."),
  conference_id     STRING           OPTIONS(description="Optional join key for cross-table queries.")
)
PARTITION BY DATE(dedup_at)
OPTIONS (
  description="Per-recording Slack-notification dedup, BQ-backed. Subsumes Apr 21 staticData.externalOrgAlertsSeen (Deviation #2 / Phase C.5a) AND new Round 4 unmatched-alert dedup. Lookup pattern: WHERE dedup_key = @fileId AND notification_type = @type. If row exists, suppress the notification.",
  partition_expiration_days=60,
  labels=[("plan", "folder-structure-round4"), ("p2", "true")]
);

-- ---------------------------------------------------------------------------
-- 3) client_folder_registry — canonical client_id → drive_folder_id mapping
--    Bulk-seeded for clients with ≥1 historical meeting (per C2-M6).
--    Lazy-extended on new-client first match (Node 13 lookup-or-create).
--    Replaces ghlContactName-based folder lookup in Node 13.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `high-bee-492616-f4.single_brain_audit.client_folder_registry` (
  client_id                       STRING NOT NULL OPTIONS(description="Canonical GHL organization-level identifier (V-6). The registry's primary key."),
  display_name                    STRING NOT NULL OPTIONS(description="Human-readable company name as it appears in the Drive folder name (e.g., 'Gould Construction', 'Outback'). Sanitized for Drive (no /, :, control chars)."),
  drive_folder_id                 STRING NOT NULL OPTIONS(description="Drive folder ID inside teams@'s 1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD parent. Resolved at bootstrap (bulk) or lazy-create time."),
  created_at                      TIMESTAMP NOT NULL OPTIONS(description="When this registry row was inserted. NOT NULL."),
  merged_from_legacy_folder_ids   ARRAY<STRING>     OPTIONS(description="Legacy contact-keyed folder IDs (e.g., 'Paul Jacobson/' folder ID, 'Nikki Macleod/' folder ID) renamed in-place to display_name during cutover."),
  bootstrap_source                STRING            OPTIONS(description="Enum: 'bulk_historical' | 'lazy_create' | 'legacy_rename'. Tracks how each row entered the registry."),
  last_routed_at                  TIMESTAMP         OPTIONS(description="Last time a recording was routed into this folder via Node 13 lookup. Optional — pruning aid for stale rows.")
)
CLUSTER BY client_id
OPTIONS (
  description="Registry mapping canonical GHL client_id → Drive folder_id under teams@'s personal Drive Meeting Recordings folder. Bulk-seeded at bootstrap; lazy-extended on new-client first match. Replaces ghlContactName-based folder lookup in Node 13.",
  labels=[("plan", "folder-structure-round4"), ("p2", "true")]
);
