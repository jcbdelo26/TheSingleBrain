# Single Brain Data Flow and PII Inventory

**Prepared for:** Process Development Lead  
**Prepared on:** 2026-06-01  
**Scope:** Current Single Brain ingestion, storage, retrieval, and privacy posture based on the latest handoff, live n8n workflow metadata, local receipts, and repository source-of-truth documents.

## Executive Answer

Single Brain is not a no-PII system. It is a controlled business-memory system that ingests and stores person-linked business data, including names, email addresses, meeting attendance, Slack messages, Google Drive documents, calendar events, and meeting summaries or transcripts.

The correct confirmation is:

> We cannot certify that no personally identifiable information is present. The current design and live workflows intentionally include personal data fields, especially participant email addresses and meeting-related content. The right control objective is governed ingestion, access control, auditability, DSAR/deletion support, and minimization of where raw text appears.

What we can confirm from current receipts:

- The `single-brain` Pinecone index contained 1,358 vectors during the 2026-06-01 read-only preview: `caio-engagements` 1,338, `caio-pending-review` 19, and `caio-unmatched` 1.
- The verbatim transcript Pinecone namespace `caio-engagements-transcripts` is reachable and passed synthetic upsert/fetch/query/delete cleanup testing.
- The A3 targeted transcript-ingest smoke did not persist raw transcript text, real client PII, or bearer tokens in its receipt.
- The A3 transcript-vector path respected the rule that raw transcript text is not stored in Pinecone transcript metadata.
- Live BigQuery row counts and candidate counts were not confirmed in the latest local shell because BigQuery CLI access was blocked by non-interactive Workspace reauthentication.

## Plain-English System Map

Single Brain acts like an automatic filing cabinet for CAIO operations. It watches business systems, turns records into searchable text or structured rows, stores the durable facts in BigQuery where needed, stores semantic search vectors in Pinecone, and lets controlled agents or workflows retrieve only the records they are allowed to see.

```mermaid
flowchart LR
  subgraph Sources["Source systems"]
    GHL["GHL contacts and deals"]
    Slack["Slack channels and threads"]
    Drive["Google Drive client documents"]
    Calendar["Google Calendar events"]
    Meet["Google Meet recordings, notes, transcripts"]
    Manual["Manual one-shot imports"]
  end

  subgraph Ingest["n8n ingestion layer"]
    WF01["WF-01 GHL Ingestion"]
    WF04["WF-04 Slack Ingestion"]
    WF05["WF-05 Drive Ingestion"]
    WF07["WF-07 Calendar Ingestion"]
    WF11["WF-11 Meet Recording Sync"]
    OneShot["Approved one-shot workflows"]
  end

  subgraph Stores["Storage and retrieval"]
    BQ["BigQuery substrate tables"]
    PineconeSummary["Pinecone: caio-engagements"]
    PineconeTranscript["Pinecone: caio-engagements-transcripts"]
    Quarantine["Review or unmatched namespaces"]
    TeamsDrive["teams@ Drive folders"]
  end

  subgraph Consumers["Controlled consumers"]
    Query["Query Interface"]
    PM["PM Review and promote/reject"]
    Hermes["Hermes Phase 0/1 consumers"]
    Audit["Audit, DSAR, receipts"]
  end

  GHL --> WF01 --> PineconeSummary
  Slack --> WF04 --> PineconeSummary
  Drive --> WF05 --> PineconeSummary
  Calendar --> WF07 --> PineconeSummary
  Meet --> WF11
  Manual --> OneShot --> PineconeSummary
  WF11 --> TeamsDrive
  WF11 --> BQ
  WF11 --> PineconeSummary
  WF11 --> PineconeTranscript
  WF01 --> Quarantine
  WF04 --> Quarantine
  WF05 --> Quarantine
  WF07 --> Quarantine
  BQ --> Query
  PineconeSummary --> Query
  PineconeTranscript --> Query
  Query --> PM
  Query --> Hermes
  BQ --> Audit
```

## Current Ingestion Inventory

| Area | Current live workflow state | What is ingested | Primary landing zone | PII present? | Notes |
|---|---:|---|---|---|---|
| GHL | `WF-01` active, 9 nodes | Contact/deal structured records | Pinecone `caio-engagements` | Yes | Contact names, emails, CRM relationship data can identify people. |
| Slack | `WF-04` active, 11 nodes | Channel/thread text from configured operating channels | Pinecone `caio-engagements`, quarantine on weak match | Yes | Messages may contain names, emails, client details, and operational context. |
| Google Drive | `WF-05` active, 14 nodes; watch renewal active | Client documents from Drive folders | Pinecone `caio-engagements`; Drive remains upstream file store | Yes | Client docs may contain personal data or restricted business content. |
| Google Calendar | `WF-07` active, 13 nodes | Calendar events, attendance and meeting metadata | Pinecone `caio-engagements` / BigQuery-linked workflow context | Yes | Attendee emails and event metadata are personal data. |
| Calendar event watcher | `WF-12` active, 19 nodes in live n8n metadata | SOP compliance event watching and `teams@` attendee management | Calendar / workflow state / downstream Meet coverage | Yes | Live n8n state shows active; older Implementation Plan prose says paused, so live metadata should be treated as fresher for operational inventory. |
| Google Meet | `WF-11` active, 55 nodes | Recordings, Gemini/Meet summary records, metadata-only records, and the X0-X7 verbatim transcript branch | Drive, BigQuery `conference_transcripts`, Pinecone `caio-engagements`, Pinecone `caio-engagements-transcripts` | Yes | Meeting participants and transcript text are personal data. A3 smoke proved synthetic path only; organic production transcript count still needs direct confirmation. |
| PM Review | `WF-11b-Promote` and `WF-11b-Commands` active | Human approval/rejection actions for meeting records | BigQuery / Slack / workflow state | Yes | Review actions are tied to meeting/client records and users. |
| Error/audit receiver | Error Receiver and BQ audit insert workflows active | Workflow errors and audit events | Slack alerts / BigQuery audit surfaces | Possible | Operational records can include workflow IDs, requester identity, query context, or record identifiers. |
| Manual Krez one-shot | One-shot inactive after use | Four summary records and ledger recovery rows for one Krez conference | Pinecone `caio-engagements` and BigQuery ledger rows | Yes | Summary-only, not verbatim; still may identify participants or client context. |
| Verbatim backfill / A4 | Final workflow not live; validation clone inactive | Planned historical transcript reclaim | BigQuery `conference_transcripts`, Pinecone `caio-engagements-transcripts` | Yes, when authorized | A4 remains NO-GO until `client_slug` populate-pass evidence and explicit fire authorization. |
| Fathom | `WF-02` inactive | Planned Fathom transcripts | Not currently active | Yes, if activated | Implementation Plan notes credential/API blocker history. |
| ClickUp | `WF-03` inactive | Planned task data | Not currently active | Possible | No active ingestion per current workflow state. |
| HUB | `WF-06` inactive | Planned activity summaries | Not currently active | Possible | CSV fallback workflow exists but inactive. |
| Gmail | Not built as Single Brain ingestion | Planned client-CAIO email threads | Not currently active | Yes, if built | Scope is explicitly deferred/time-boxed in the Implementation Plan. |
| Notion | Spec-ready, not confirmed live | Planned project/wiki records | Not currently active | Possible | No active Single Brain Notion workflow found in live list. |

## Storage Inventory

| Store | Current contents / confirmation | PII posture |
|---|---|---|
| Pinecone index `single-brain` | Read-only preview on 2026-06-01 reported 1,358 total vectors: `caio-engagements` 1,338, `caio-pending-review` 19, `caio-unmatched` 1. | Contains or can derive personal data because source records include people, clients, meetings, messages, and metadata. |
| Pinecone namespace `caio-engagements` | Main matched semantic-search namespace for GHL, Slack, Drive, Calendar, Meet summaries/metadata, and manual summary records. | PII likely present in metadata/text payloads depending on source. Current `client_slug` populate-pass preview found sampled records still lacking `client_slug`. |
| Pinecone namespace `caio-engagements-transcripts` | Transcript-search namespace exists and passed synthetic lifecycle proof: upsert, fetch, exact-vector query, delete, and cleanup. | Transcript vectors are sensitive. Current A3 smoke confirms `metadata.text` was not stored for transcript vectors. |
| Pinecone namespace `caio-pending-review` | 19 vectors in latest read-only stats. | Review-gated. Should be blocked from general agent retrieval. |
| Pinecone namespace `caio-unmatched` | 1 vector in latest read-only stats. | Quarantine. Query interface must not use it for normal retrieval. |
| BigQuery `conference_transcripts` | Created and schema-confirmed by A2; A3 smoke inserted then tombstoned one synthetic row. Current live row count not confirmed due BigQuery auth blocker. | Canonical verbatim transcript store. Contains personal data when real transcripts are ingested. |
| BigQuery `conference_transcripts_quarantine` | Created and schema-confirmed by A1 with zero rows at apply time. Current live row count not confirmed. | Quarantine for failed transcript paths; may contain sensitive metadata/content when populated. |
| BigQuery `conference_doc_reachability_audit` | Created and schema-confirmed by A1 with zero rows at apply time. | Audit table may identify file IDs, conferences, subjects, or access outcomes. |
| BigQuery `pinecone_query_audit` | Created and schema-confirmed by A2 with zero rows at apply time. | Audit rows can include requester identity and query metadata. |
| BigQuery `dsar_outbox` | Created and schema-confirmed by A2 with zero rows at apply time. | DSAR operational table; contains deletion/access request metadata when used. |
| BigQuery ledger/control tables | `conference_ledger`, `client_folder_registry`, `domain_alias`, `hermes_authorization`, and `client_scope_assignments` are referenced by live plans and receipts. | These tables are identity/authorization surfaces. `client_slug` is the authorization fact; `domain_key` is identity, not authorization. |
| Google Drive | `teams@` Drive folders and client folders store/reroute recordings, notes, and source documents. | Personal data likely present. Drive is treated as upstream/cache for meeting artifacts because recording/transcript folders have retention limits. |
| n8n execution records | Some clone/test execution records containing token-bearing outputs were explicitly deleted; new A4 validation clones disable success/error/manual execution-data saving. | Needs routine review for active workflows, because execution data can retain payloads unless saving is disabled or scrubbed. |

## PII Finding

The no-PII assertion fails on design evidence alone. Single Brain requires several fields that are personally identifying or person-linked:

| Data type | Example field / surface | Why it is PII or personal data |
|---|---|---|
| Email addresses | `participant_emails`, attendee emails, requester email | Directly identifies people. |
| Names | GHL contact names, Slack names, speaker labels, organizer names | Directly or indirectly identifies people. |
| Meeting metadata | calendar event IDs, conference IDs, organizer, attendee list | Links people to meetings and clients. |
| Message/document text | Slack, Drive, notes, summaries | May contain names, contact details, opinions, decisions, and client context. |
| Verbatim transcript text | BigQuery `conference_transcripts.text` | May contain personal statements and sensitive business context. |
| Embeddings | Pinecone vectors derived from personal-data text | Derived representation of source content; should be governed as personal data when source is personal data. |
| Audit/query logs | `pinecone_query_audit`, n8n execution metadata | Can identify requesters, topics searched, and records accessed. |

## Privacy Controls Already Evidenced

```mermaid
flowchart TD
  Raw["Raw source content"] --> Classify["Classify and match client"]
  Classify --> Good["Matched and authorized"]
  Classify --> Review["Pending review / unmatched quarantine"]
  Good --> Store["Store vector or substrate row"]
  Store --> Gate["Query Interface / K2 authorization"]
  Gate --> Allow["Allowed result"]
  Gate --> Deny["Denied or filtered result"]
  Store --> Audit["Audit logs and receipts"]
  Store --> DSAR["DSAR / tombstone path"]
  Review --> Human["Human review before promotion"]
```

| Control | Current evidence |
|---|---|
| Source-of-truth discipline | Latest handoff and control-plane scripts select the current handoff and fail closed on missing/ambiguous gates. |
| K2 authorization model | `client_slug` is the authorization fact; `domain_key` is explicitly not an authorization fact. |
| Quarantine | `caio-unmatched`, `caio-pending-review`, and transcript quarantine tables are part of the design. |
| Raw transcript minimization in Pinecone transcript namespace | A3 smoke confirmed `metadata.text_stored=false`; raw transcript text was not stored in the transcript vector metadata. |
| Receipts scrub sensitive data | A3 smoke receipt says raw transcript text, real client PII, and bearer tokens were absent from the receipt. |
| Synthetic cleanup | A3 and A4 proofs deleted synthetic Drive/Pinecone artifacts and tombstoned synthetic BigQuery rows where applicable. |
| Counsel sign-off for verbatim substrate | ADR-0007 records State A counsel approval for the verbatim-substrate pivot, with DSAR/tombstone and privacy controls remaining mandatory. |
| A4/Hermes stop lines | A4 live fire and Hermes Phase 1 remain NO-GO until populate-pass and launch gates close. |

## Open Verification Gaps

These are the gaps that prevent a formal audit certificate today:

1. Live BigQuery row counts and field-level scans were blocked in the latest local shell by non-interactive Workspace reauthentication.
2. The current `conference_transcripts` live production row count is not confirmed after A3 went live; the latest receipt proves a targeted synthetic smoke, not organic production transcript volume.
3. The current namespace-by-source breakdown of the 1,338 `caio-engagements` vectors is not fully inventoried in the latest receipt.
4. `client_slug` is missing from sampled `caio-engagements` records; the populate-pass is blocked until a read path can prove candidate and skip buckets.
5. Active n8n workflows should be checked for execution-data retention settings and payload scrub behavior, especially long-running ingestion workflows.
6. A formal PII scan requires direct reads of BigQuery schemas/rows, Pinecone metadata keys, and representative redacted samples.

## Recommended Audit Procedure

For the Process Development Lead's inventory request, the next audit should produce a receipt with:

| Check | Expected output |
|---|---|
| Pinecone namespace stats | Counts by namespace, dimension, and metadata-key inventory without raw text. |
| Pinecone metadata PII scan | Sampled metadata keys and redacted examples; explicit check for transcript `metadata.text`. |
| BigQuery table inventory | Row counts, schema, partition/clustering, and last modified time for substrate tables. |
| BigQuery PII column inventory | Columns containing email, name, speaker, requester, attendee, transcript text, client slug, and file IDs. |
| BigQuery redacted sample scan | Redacted samples sufficient to verify data class without exposing raw PII in the receipt. |
| n8n workflow state | Active/inactive status for Single Brain workflows plus execution-data-retention settings. |
| Quarantine inventory | Counts in `caio-unmatched`, `caio-pending-review`, and transcript quarantine tables. |
| DSAR readiness check | Confirm tombstone fields, outbox availability, and deletion/rebuild path. |

## Stakeholder-Safe Summary

Single Brain currently ingests operational data from GHL, Slack, Google Drive, Google Calendar, Google Meet, and approved manual imports. Some planned sources such as Fathom, ClickUp, HUB, Gmail, and Notion are inactive or deferred.

PII is present or expected because the system's job is to connect meetings, clients, documents, and operating context back to people and organizations. The project should not promise that no PII exists. The stronger and accurate statement is that Single Brain is being built as a governed personal-data substrate with authorization, quarantine, audit, DSAR, and minimization controls.

The most urgent next step is a read-only live inventory receipt through an approved BigQuery read path. That will convert this document from a source-of-truth and receipt-based assessment into a formal current-state inventory.

## Source Confidence

High confidence:

- Live n8n workflow metadata was reachable on 2026-06-01.
- Pinecone `caio-engagements` namespace counts are sourced from the 2026-06-01 read-only preview receipt.
- A1/A2 BigQuery table creation and A3/A4 synthetic receipts are local receipt-backed.

Medium confidence:

- Per-source ingestion semantics are based on source-of-truth docs and workflow naming where live workflow internals were not opened in full.
- BigQuery control-table inventory is based on repository references and receipts, not a fresh full `INFORMATION_SCHEMA` query.

Low / blocked:

- Current BigQuery row counts, live transcript volume, and complete PII sample scanning remain blocked until an approved BigQuery read path is available.

## Primary Sources Used

- Latest handoff: `docs/SingleBrain_Handoff_2026_06_01_populate_preview_ki15_gatefix.md`
- Current-state scripts: `scripts/sb_sot_reader.py`, `scripts/sb_a4_gate_evaluator.py`
- Live n8n metadata: `n8n_health_check`, `n8n_list_workflows`
- Receipts: `active/verification/client-slug-populate-pass-no-write-preview-2026-06-01-20260601214300.json`, `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`, `active/verification/a4-pinecone-query-reconciliation-reproof-2026-05-31-20260531070828.json`, `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json`, `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`
- Canonical context: `CONTEXT.md`, `CLAUDE.md`, `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md`, `docs/adr/0007-counsel-signoff-verbatim-substrate-pivot.md`
- Config: `config/chunking_config.json`, `config/n8n_env_vars.json`, `config/agent_clearance_lookup.json`
