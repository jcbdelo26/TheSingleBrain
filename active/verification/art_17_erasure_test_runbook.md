# Art. 17 Erasure E2E Test Runbook

**Purpose**: verify that a synthetic DSAR-style erasure request can be satisfied across all three Single Brain persistence tiers (BigQuery, Pinecone, Drive) before a real DSAR arrives.

**Referenced by**: parent plan `reports/provide-clarity-what-s-the-splendid-journal.md` §24.12 Deliverable 2; LIA `docs/SingleBrain_LIA_2026.md` §3.4 compensating control #3.

**Target execution time**: ~20 minutes first run (includes any unexpected discoveries + documentation); ~10 minutes for monthly re-test once pattern is established.

**Execution status**: DRAFTED 2026-04-23, NOT YET EXECUTED. Target: before Path W ships (not blocking Path W probe/design).

**Prerequisites**:
- BigQuery access to CAIO project (SA credential with `BigQuery Data Editor` role on `wf_audit.conference_ledger` table)
- Pinecone API key with write + delete access to `caio-pending-review` and `caio-engagements` namespaces
- Google Drive access as `teams@chiefaiofficer.com` (for Drive-side test if Path W ships first)
- Access to insert test row without affecting production data integrity (synthetic test email pattern)

---

## Test Fixture Conventions

Use these conventions to ensure test data is clearly identifiable + easy to clean up if something goes wrong:

- **Synthetic test email**: `dsar-test-{ISO8601-compact}@example.com` (example.com is RFC 2606 reserved; never a real person)
- **Synthetic conference_id**: `DSAR-TEST-{ISO8601-compact}` (uppercase + DSAR- prefix makes it easy to grep out of any query accidentally)
- **Synthetic fileId**: `dsar-test-file-{uuid}` (UUID ensures no collision with real fileIds)
- **Namespace**: `caio-pending-review` (never put test data in `caio-engagements` — that's the production corpus)

---

## Step 1 — Insert Synthetic Test Data (~5 min)

### 1.1 BigQuery insert

Run via BigQuery console or `bq` CLI:

```sql
INSERT INTO `caio-single-brain.wf_audit.conference_ledger` (
  conference_id,
  recording_file_id,
  processing_status,
  source_workflow,
  execution_id,
  organizer_email,
  participant_emails,
  meeting_title,
  meeting_date,
  pinecone_namespace,
  pinecone_record_ids,
  sb_category,
  sensitivity,
  sb_recording_exempt,
  sb_exempt_reason,
  discovered_at,
  last_updated_at
) VALUES (
  'DSAR-TEST-20260423T140000',
  'dsar-test-file-a1b2c3d4',
  'ghl_matched',
  'DSAR-E2E-TEST',
  'manual-test-{run-id}',
  'test-organizer@example.com',
  ['dsar-test-20260423T140000@example.com', 'tina@chiefaiofficer.com'],
  'DSAR E2E Erasure Test Run 2026-04-23',
  '2026-04-23',
  'caio-pending-review',
  ['dsar-test-rec-001'],
  'internal',
  'restricted',
  false,
  NULL,
  CURRENT_TIMESTAMP(),
  CURRENT_TIMESTAMP()
);
```

**Expected result**: 1 row inserted. Verify with `SELECT * FROM wf_audit.conference_ledger WHERE conference_id = 'DSAR-TEST-20260423T140000'`.

### 1.2 Pinecone insert

Run via Pinecone API or client SDK:

```python
import pinecone
pc = pinecone.Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index('single-brain')

# Dummy 1536-dim vector (text-embedding-3-small dimension)
vector = [0.001] * 1536

index.upsert(
  namespace='caio-pending-review',
  vectors=[{
    'id': 'dsar-test-rec-001',
    'values': vector,
    'metadata': {
      'title': 'DSAR E2E Erasure Test Run 2026-04-23',
      'meetingDate': '2026-04-23',
      'fileId': 'dsar-test-file-a1b2c3d4',
      'meeting_cluster_id': 'DSAR-TEST-20260423T140000',
      'participant_emails': ['dsar-test-20260423T140000@example.com', 'tina@chiefaiofficer.com'],
      'sensitivity': 'restricted',
      'owning_department': 'operations',
      'ingested_at': 1761228000,
      'sb_promoted_at': 0,
      'source': 'google_meet'
    }
  }]
)
```

**Expected result**: Pinecone upsert returns `{'upsertedCount': 1}`. Verify with `index.fetch(ids=['dsar-test-rec-001'], namespace='caio-pending-review')`.

---

## Step 2 — Verify Findable by Erasure Query (~5 min)

### 2.1 BigQuery query by participant email

```sql
SELECT conference_id, recording_file_id, meeting_title, participant_emails
FROM `caio-single-brain.wf_audit.conference_ledger`
WHERE 'dsar-test-20260423T140000@example.com' IN UNNEST(participant_emails);
```

**Expected result**: 1 row returned — the synthetic test row from Step 1.1.

### 2.2 Pinecone query by participant email (metadata filter)

```python
results = index.query(
  namespace='caio-pending-review',
  filter={'participant_emails': {'$in': ['dsar-test-20260423T140000@example.com']}},
  top_k=10,
  vector=[0.0] * 1536,  # dummy vector; filter does the real work
  include_metadata=True
)
print(len(results['matches']))  # expect 1
```

**Expected result**: 1 match returned — `dsar-test-rec-001`.

---

## Step 3 — Execute Erasure (~5 min)

### 3.1 BigQuery deletion

```sql
DELETE FROM `caio-single-brain.wf_audit.conference_ledger`
WHERE 'dsar-test-20260423T140000@example.com' IN UNNEST(participant_emails);
```

**Expected result**: 1 row deleted.

**Note on streaming-insert rows**: BQ streaming-insert rows are in the streaming buffer for up to 90 minutes and cannot be DML-deleted during that window. If Step 1.1 was done via streaming insert and DELETE fails, wait 90+ minutes OR use `tabledata.insertAll` with soft-delete pattern (add `deleted_at` column).

### 3.2 Pinecone deletion

```python
index.delete(
  namespace='caio-pending-review',
  filter={'participant_emails': {'$in': ['dsar-test-20260423T140000@example.com']}}
)
```

**Expected result**: Pinecone returns success. **Critical caveat**: Pinecone `delete-by-filter` is an eventual-consistency operation — it may take a few seconds to propagate. Re-query in Step 4.2 with a short delay if the immediate check fails.

---

## Step 4 — Verify Erased (~5 min)

### 4.1 BigQuery re-check

Re-run Step 2.1 query; expect 0 rows.

### 4.2 Pinecone re-check

Re-run Step 2.2 query; expect 0 matches. If non-zero, wait 5 seconds + re-query. If still non-zero after 30 seconds, investigate — Pinecone filter deletion may have a bug or `$in` filter may not have matched the metadata shape correctly.

---

## Step 5 — Drive-Side Erasure (narrowed post-Path-W-RED; per §25.9.3 product-constraint)

**Status as of 2026-04-23**: Path W as designed is RED (empirically confirmed by §25 + §25.9.9 dual probe). Path Z (metadata-only routing for non-teams@ meetings) is live; Path W artifact-retrieval workflow was NOT built. The Drive-side DSAR surface is therefore narrower than originally assumed.

### 5.1 Drive-Side DSAR Surface Under Current Architecture (Path Z + §20.4 Option B)

| Meeting class | Drive artifact owner | DSAR erasure path | Who executes |
|---|---|---|---|
| **teams@-organized meetings** | teams@ (routing copy in `Meet Recordings/<client>/` folder) | `PATCH /drive/v3/files/{copiedFileId}` body `{"trashed": true}` as teams@ | Claude via DWD + teams@-authenticated HTTP, OR PTO manually via Drive UI as teams@ |
| **Non-teams@ CAIO-organized meetings** (Path Z branch, e.g., Allison/Anna/Tina-hosted) | Organizer (their own Drive; teams@ has no copy) | Original organizer trashes the recording from their own Drive | Meeting organizer, via Drive UI or via DWD-impersonate PATCH if CAIO chooses to enforce |
| **External-organized meetings with CAIO attendees** | External host | NO Drive-side action on CAIO side — we don't have the artifact. DSAR on BQ + Pinecone only (Step 4). If the data subject also wants the external host's artifact erased, they must contact that host directly. | N/A for CAIO Drive surface |
| **External-organized meetings without CAIO attendees** | External host | NO CAIO action — meeting not in Single Brain at all (exempt path) | N/A |

### 5.2 Execution Templates

For **teams@-organized meetings** (the only class where CAIO owns a Drive routing copy):

```
PATCH /drive/v3/files/{copiedFileId}
  Body: { "trashed": true }
  Auth: teams@-authenticated (DWD sub=teams@chiefaiofficer.com or direct teams@ OAuth)
  Response: 200 → file moved to teams@ trash
```

Drive auto-empties trash after 30 days — satisfies GDPR Art. 17 "without undue delay" standard per ICO guidance (≤1 month).

**Verification query** (as teams@):
```
GET /drive/v3/files/{copiedFileId}?fields=id,trashed,trashedTime
  Expect: trashed=true, trashedTime set
```

For **non-teams@ CAIO-organized meetings** (Path Z bypass branch — NO teams@-owned routing copy exists):
- PTO contacts the meeting organizer (Allison / Anna / Tina / etc.)
- Organizer trashes the recording from their own Drive
- Confirm deletion via audit log (Admin Console → Reporting → Audit and investigation → Drive log events)

OR if CAIO opts to enforce unilaterally via DWD:
```
PATCH /drive/v3/files/{fileId}?supportsAllDrives=true
  Body: { "trashed": true }
  Auth: DWD sub={organizer_email} + scope `drive` full
  Response: 200 → file moved to organizer's trash
```

**Trade-off to consider**: DWD-impersonate-organizer erasure is technically possible (DWD has `drive` full scope per `docs/SingleBrain_GCP_Quota_Audit.md` canonical list). BUT it silently erases from the organizer's personal Drive without their knowledge — significant controller-scope / reasonable-expectation concern. Preferred path: PTO coordinates with organizer; DWD-enforce is a fallback for non-responsive or offboarded staff.

### 5.3 What's NOT On CAIO's Drive-Side DSAR Surface (important)

- **External-organized meeting content**: not accessible to CAIO Drive (empirically RED per §25); no DSAR action needed on CAIO side — direct the data subject to the external host
- **Gemini Notes docs generated by external hosts**: same — not in CAIO Drive; data subject contacts host
- **Meet recording videos from any meeting CAIO didn't host**: same — not in CAIO Drive

CAIO's DSAR response for these classes: acknowledge the request, confirm that CAIO does not have Drive-side artifacts for external-hosted meetings, provide the BQ + Pinecone metadata-record erasure (Step 4), and refer the data subject to the external host for their own Drive artifacts.

---

## Step 6 — n8n Execution Log Purge (post-Path-W only, per Deliverable 5)

This step is NOT applicable until Path W ships AND the Option M1/M2/M3 mitigation from Deliverable 5 is applied.

**When Path W is live** (this section activates):

Per the chosen Deliverable 5 mitigation option:
- **If M1 chosen** (save-data suppression): no purge needed — execution history never contained transcript content.
- **If M2 chosen** (sub-workflow isolation): purge the sub-workflow's execution history for the target time window. Contact n8n Cloud support if targeted execution-ID purge is needed for specific DSAR.
- **If M3 chosen** (transcript hashing): execution history contains only hash; no meaningful content to purge.

**Cross-reference**: if the DSAR exposure window exceeds n8n Cloud's tier retention (7 / 30 / 90+ days depending on tier), content naturally expires without manual action. Otherwise, contact n8n Cloud support: n8n supports GDPR-compliant targeted execution purging.

---

## Step 7 — Document Results

Upon completing this test, append results to this file in a "Results" section (format below):

```markdown
## Results — 2026-04-23 (or execution date)

**Execution ID**: {test run identifier}
**Executor**: {PTO or Claude with credentials}
**Start time**: {ISO8601}
**End time**: {ISO8601}

### Timing
- Step 1 insert: {X seconds BQ + Y seconds Pinecone}
- Step 2 query: {X seconds BQ + Y seconds Pinecone}
- Step 3 delete: {X seconds BQ + Y seconds Pinecone; note any streaming-buffer wait}
- Step 4 verify: {X seconds BQ + Y seconds Pinecone; note eventual-consistency delay}

### Art. 17 "without undue delay" compliance
- Total elapsed time from DSAR-equivalent request to verified erasure: {X minutes}
- Well under Art. 17 "1 month maximum" standard: YES / NO

### Edge cases encountered
- {describe any unexpected behavior}

### Issues + remediation
- {describe any issues found + fixes}

### Post-test cleanup
- Residual test data: NONE / {describe}
- Test fixture cleanup: COMPLETE / PENDING

### Next actions
- {any follow-ups for production erasure process based on findings}
```

---

## Test Run History

### 2026-04-29 — Initial PASS (Phase C N-A2 closure)

| Field | Value |
|---|---|
| Run date | 2026-04-29 |
| Trigger | Webhook POST → `/webhook/art17-erasure-e2e-2026-04-23` |
| Trigger source | Claude Code session (PTO Josh authorization via "Proceed with Phase C") |
| n8n workflow | `FyvJaRhfbnZFVMpx` (`Art17-Erasure-E2E-Test-BQ`) |
| n8n exec ID | `22701` |
| Total elapsed | 6.72 sec end-to-end |
| **Verdict** | **✅ PASS** |

**Synthetic fixture used**:
- `conferenceId`: `DSAR-TEST-20260428T171522`
- `email`: `dsar-test-20260428T171522@example.com` (RFC 2606 reserved domain)
- `fileId`: `dsar-test-file-3c608f01b16fc4b5`
- `execId` (test-internal): `art17-e2e-20260428T171522`

**Step results** (BQ side only — Pinecone half explicitly not run, see below):

| Step | Operation | Result | Duration | Affected rows |
|---|---|---|---|---|
| 1 | INSERT synthetic row into `conference_ledger` | ✅ ok | 2560 ms | 1 |
| 2 | SELECT by participant_email | ✅ ok — 1 row found, with both synthetic email AND `tina@chiefaiofficer.com` present in `participant_emails` array | 952 ms | n/a (read) |
| 3 | DELETE WHERE synthetic email IN UNNEST(participant_emails) | ✅ ok | 2398 ms | 1 |
| 4 | SELECT post-delete by participant_email | ✅ ok — 0 rows; clean erasure | 814 ms | n/a (read) |

**Compliance interpretation** (verbatim from workflow output):
> *"DSAR-equivalent erasure completed in 6.72s end-to-end. Well under Art. 17 'without undue delay' standard (ICO guidance ≤ 1 month)."*

**Production-row protection verified**: Step 3's DELETE filter is scoped precisely to the unique synthetic email pattern (`dsar-test-{compact}@example.com`). Although the synthetic test row included `tina@chiefaiofficer.com` as a co-participant, the filter never matches on her email, so her real production rows are structurally untouched. This validates the same precision-filter pattern that a real DSAR erasure would use.

**Pinecone half**: NOT run this test. Workflow self-documents the limitation: *"Pinecone credentials require setup that this autonomous run does not have access to."* Per runbook Steps 1.2 / 2.2 / 3.2 / 4.2, the Pinecone half is a ~10-min separately-ownable follow-on. Until run, the cascade-delete proof is BQ-only.

**Issues found**: None on BQ side.

**Post-test cleanup**: Synthetic row was deleted by Step 3 of the test itself; no residual test data in `conference_ledger`. Test fixture cleanup: COMPLETE.

**Next actions**:
- Pinecone-side cascade-delete test (separately ownable; ~10 min)
- Monthly re-test cadence per Cadence section below
- Trigger-based re-test on next BQ schema change (e.g., when P2 DDL adds `precopy_claim`/`slack_notification_dedup`/`client_folder_registry` tables)

---

## Cadence

- **First execution**: before Path W ships (target: post-probe-GREEN, pre-Path-W-apply)
- **Monthly re-test**: as part of Phase B+ compliance rhythm — catches config drift + API changes
- **Trigger-based**: after any BQ schema change, Pinecone index migration, or n8n Cloud tier change

---

## References

- [GDPR Art. 17 — Right to erasure](https://gdpr-info.eu/art-17-gdpr/)
- [ICO guidance on "without undue delay"](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/right-to-erasure/)
- Single Brain master plan: [reports/provide-clarity-what-s-the-splendid-journal.md §24.12 Deliverable 2](../../reports/provide-clarity-what-s-the-splendid-journal.md)
- LIA: [docs/SingleBrain_LIA_2026.md](../../docs/SingleBrain_LIA_2026.md)
- Verification report: [active/verification/verification_report.md](verification_report.md)
