> ⚠️ HISTORICAL PRE-FIRE ARTIFACT — Krez Phase 1 ingest landed 2026-05-06 / 2026-05-07; recovered via Fix A + Fix E. Superseded by [Deviation #7](../docs/SingleBrain_SOP_Deviations.md) + [Handoff 2026-05-07](../docs/SingleBrain_Handoff_2026_05_07.md) for current state. **Do not execute or copy as current runbook** — known-stale internal checklists/status lines remain intentionally preserved for forensic / replay context.

# Krez Group Ingest — Fire-Prep Artifact

**Companion to**: [`reports/chris-daigle-our-chief-tingly-hopcroft.md`](chris-daigle-our-chief-tingly-hopcroft.md) (the v3 plan)
**Status**: PRE-FIRE — locks operator inputs + computed values + conventions for the Phase 1 fire on 2026-05-06.
**Operator**: josh@chiefaiofficer.com (CAIO ops)
**Subject**: Chris Daigle (CEO) ↔ Krez Group, in-person meeting 2026-05-03

---

## Operator-provided inputs (verbatim, from chat 2026-05-06)

| # | Input | Value |
|---|---|---|
| 1 | Krez canonical email domain | `krezgroup.com` |
| 2 | Krez alternate email domains | none |
| 3 | Krez attendee email used as organizer-of-record | `jhelmer@krezgroup.com` |
| 4 | Meeting date (ISO 8601) | `2026-05-03` |
| 5 | Meeting title (raw) | `Krez Live Workshop AI Adoption for Operation Optimization for Specialty Construction` |
| 6 | Participant emails | `doctordaigle@chiefaiofficer.com`, `jhelmer@krezgroup.com`, `phelmer@krezgroup.com` |
| 7 | Session-N qualifier | n/a → defaulted to `1` |
| 8 | Recording-consent attestation | `Y` — "Recording consent approved" (operator attestation 2026-05-06 in plan-execution conversation; no separate evidence document referenced) |

### R7 open item flagged at fire-prep time

Input #8 evidence reference is brief — operator stated approval directly without specifying source (NDA clause, calendar invite text, recording-disclaimer slide, etc.). R7 (`privacy-compliance-checker` agent) will evaluate whether the operator's direct attestation in the plan-execution conversation log is sufficient evidence for CalECPA Phase 1 purposes, or whether a documentary-evidence reference is required. **If R7 returns FLAG/BLOCK, fire halts pending evidence-reference clarification from operator.**

---

## Computed values (locked at fire-prep)

### `conference_id` derivation

**Hash input convention** (locked at v3 fire-prep — fixes the plan's silence on separator):

Pipe-separated, in this order: `<domain>|<iso_date>|<normalized_title>|<session_n>`

**Normalization rules** (matches `normalize-inputs` Code node in P1.2 topology):
- `domain`: lowercase, no whitespace
- `iso_date`: `YYYY-MM-DD` zero-padded
- `normalized_title`: lowercase + collapse-whitespace (multi-space → single-space) + strip leading/trailing whitespace
- `session_n`: integer cast to string

**For Krez fire 2026-05-06**:

```
domain           = krezgroup.com
iso_date         = 2026-05-03
normalized_title = krez live workshop ai adoption for operation optimization for specialty construction
session_n        = 1

concat_string    = krezgroup.com|2026-05-03|krez live workshop ai adoption for operation optimization for specialty construction|1
sha256_full      = 53dd312108056fb1fa119acdd1bb5feeef76119d3b30f3f97238dd2ea0ec4251
conference_id    = 53dd312108056fb1   ← first 16 hex chars
```

Computed via PowerShell SHA256 on UTF-8 bytes of `concat_string`. This `conference_id` is **the row-identity key** for `conference_ledger` and **the Pinecone record-id prefix** for all Pinecone vectors from this ingest. **Re-fires must produce the same value** for idempotency to hold (layer-2 of the 3-layer idempotency model).

### Pinecone record-id format (per file) [SUPERSEDED — see v5 Final Design below]

`53dd312108056fb1__<file_id>` — where `<file_id>` is the Drive file id returned by `files.list`. One Pinecone record per transcript file; all share the `53dd312108056fb1__` prefix.

**SUPERSEDED**: v5 PIVOT replaces this with `manual_<file_id>_<content_hash[0:8]>` per the v5 Final Design table below. Do not use the v3 format above for any rollback / re-fire reference.

### `participant_emails[]` (BQ row payload)

```
["doctordaigle@chiefaiofficer.com", "jhelmer@krezgroup.com", "phelmer@krezgroup.com"]
```

### `domain_alias` rows to insert

None — operator confirmed no alternate Krez domains. The `domain_alias` INSERT in P1.1 is skipped; only the `client_folder_registry` INSERT runs.

---

## Phase 1 prerequisite status (verified 2026-05-06)

| Prereq | Status | Action |
|---|---|---|
| Layer-2 v1 T+0 schema migration applied (C5) | **NOT APPLIED** — latest commit `fb598bf` is "F-1 absorbed; UNBLOCKS Stage 2 ratification" (plan-side only). No `apply` or `verify(routing-context-v1-schema-apply)` commit yet. | **Branch B path** — omit `archive_enforcement` from Krez `client_folder_registry` INSERT. Default-NULL behavior preserved. |
| `manual_ingested` enum value addition (C2) | Not yet documented | Pre-fire prep: add `manual_ingested` to Admin guide §49 lifecycle table (documentation-only since `processing_status` is free STRING, not CHECK-constrained). |

---

## Pre-fire R3 sub-checks (deferred until R3 dispatch)

The following must run at R3 time before synthetic-fire:

1. **Pinecone id-prefix collision check** — query Pinecone for vectors with id prefix `53dd312108056fb1` in both `caio-pending-review` and `caio-engagements` namespaces. **Required: zero hits.** If non-zero, abort and reseed (e.g., bump `session_n` to 2 to perturb hash).
2. **Drive `files.list` field-set verification** — confirm n8n MCP schema for Drive node supports the extended fields list (`id`, `name`, `mimeType`, `createdTime`, `lastModifyingUser`, `description`, `owners`).
3. **BQ `tabledata.insertAll` op-string verification** against live MCP schema (locked to streaming-insert, not DML, per v3 C3 fix).

---

## Audit-trail row preview (`conference_ledger`) [SUPERSEDED — see v5 Final audit-trail row below]

**SUPERSEDED**: this v3 preview uses `processing_status='manual_ingested'` (a v3 enum addition that v5 PIVOT eliminated) and a v3 Pinecone id format. The authoritative row shape is the v5 Final audit-trail row further down this file (`processing_status='embedded'`, `manual_<file_id>_<hash>` Pinecone ids). Operators must NOT copy from this v3 block at fire/rollback time.

What the BQ row will look like at fire time (Branch B variant):

```sql
INSERT INTO `<project>.<dataset>.conference_ledger`
  (conference_id, processing_status, source_workflow,
   discovered_at, last_updated_at,
   recording_file_id, organizer_email, participant_emails,
   meeting_title, meeting_date,
   pinecone_namespace, pinecone_record_ids,
   match_method, match_confidence, routing_alternatives)
VALUES
  ('53dd312108056fb1',
   'manual_ingested',
   'Krez-Transcript-Ingest-OneShot',
   CURRENT_TIMESTAMP(),
   CURRENT_TIMESTAMP(),
   NULL,
   'jhelmer@krezgroup.com',
   ['doctordaigle@chiefaiofficer.com', 'jhelmer@krezgroup.com', 'phelmer@krezgroup.com'],
   'Krez Live Workshop AI Adoption for Operation Optimization for Specialty Construction',
   DATE '2026-05-03',
   'caio-pending-review',
   <pinecone_record_ids_array_filled_at_runtime>,
   NULL,        -- v3 C1 fix: Layer-2 v1 row-type scoping leaves NULL
   NULL,
   NULL);
```

`pinecone_record_ids[]` is filled at runtime as each Pinecone upsert completes — array length = number of transcript files in folder.

---

## Registry INSERT preview (`client_folder_registry` — Branch B)

```sql
-- Layer-2 v1 NOT applied yet; archive_enforcement column omitted
INSERT INTO `<project>.<dataset>.client_folder_registry`
  (domain_key, drive_folder_id, created_at)
VALUES
  ('krezgroup.com', '1dMLHhlUJkIqWq7fcb0ggiA45ucX00Utc', CURRENT_TIMESTAMP());
```

After Layer-2 v1's T+0 applies (later), this row's `archive_enforcement` will be NULL by default-NULL behavior. No follow-up UPDATE needed — the Krez folder is not archived.

---

## Open items at fire-prep (v3 plan §Open assumptions resolved-status)

| Plan assumption | Resolution at fire-prep |
|---|---|
| #1 Krez has single canonical domain | Resolved — operator confirmed `krezgroup.com`; no alternates |
| #2 Files are text-extractable | **Resolved (probe 2026-05-06T15:01:55Z)** — 4 files all `text/markdown`; direct read via `files.get(alt='media')`; no export needed |
| #3 (resolved in v2) | — |
| #4 WF-13 consumes `caio-engagements` post-Promote | Verified via MCP earlier in this session |
| #5 (resolved in v2) | — |
| #6 Krez transcript content appropriate for AI-queryable storage | **Pending R7 verdict** |
| **(NEW from probe)** Files fit OpenAI embed token limit | **NO** — files are 66KB-160KB; `text-embedding-3-small` has 8191-token input cap (~32KB English). **Chunking required** — see Drive Probe Findings below. |

---

## Drive `files.list` probe results (2026-05-06T15:01:55Z, exec via webhook to `Krez-Folder-Probe-OneShot`, workflow ID `VAoQIelhOhV8NBd7`)

**Probe outcome**: `overall_pass: true`, `elapsed_ms: 6319`, **recommendation: PROCEED**

| File | id | Size | Last modified | LMU email |
|---|---|---:|---|---|
| `Transcript_1_AI_Adoption_and_Operations.md` | `17OWfwgF5CtQf-q5oHDI9Nns35_yv-WwD` | 123,071 B | 2026-05-05T20:16:24Z | teams@chiefaiofficer.com |
| `Transcript_2_Claude_Configuration_and_Pilots.md` | `1IK6Bb3TjYy6agCug7amKYT75S-iJmtOn` | 159,735 B | 2026-05-05T09:53:54Z | teams@chiefaiofficer.com |
| `Transcript_3_AI_Skills_Policy_and_Pilots.md` | `1FfKrKSAKWJTmGxgj4_NDDAcXYSEsjdq4` | 143,088 B | 2026-05-06T10:16:33Z | teams@chiefaiofficer.com |
| `Transcript_4_Automated_Dispatch_and_Inventory.md` | `1DHHjEmQ3B2AgrHIZthrxeKOzaNCPEsS4` | 66,481 B | 2026-05-05T19:54:52Z | teams@chiefaiofficer.com |

| Detection gate | Result |
|---|---|
| Gemini-Notes-creator | ✅ Not flagged (LMU = teams@; no Gemini watermark in description fields) |
| Audio MIME | ✅ Not flagged (no `audio/*` files) |
| Extractability | ✅ All 4 extractable (`text/markdown` is direct-read) |
| MIME breakdown | `text/markdown: 4` (uniform, simplifies P1.2 branch logic) |

### Design evolution: chunking (v4) → SUPERSEDED by summary-embed (v5)

`text-embedding-3-small` accepts max 8191 input tokens (~32KB of English). The largest Krez file is 160KB ≈ 40-48K tokens — **single-embed-of-raw-content is NOT viable**.

**v4 attempted fix** (chunking ~248 records): superseded after dual-AI review (Codex co-validate + parallel Claude). Both reviewers independently surfaced "Best Simplification" recommendation: embed LLM-generated structured summaries instead of chunked raw transcripts.

**v5 PIVOT — final design**: per file, generate LLM structured summary (~500 tokens) → embed the summary → upsert as ONE Pinecone record per file. **4 Pinecone records total**. Raw transcripts STAY IN DRIVE.

### v5 Final Design

| Aspect | v5 spec |
|---|---|
| **Approach** | Summary-embed (LLM-generated structured summary per file → embed → upsert) |
| **Records** | 4 Pinecone records (one per Krez transcript file), not ~248 chunks |
| **Summary model** | `gpt-4o-mini` (cost-effective ~$0.0001 per file) — or `claude-haiku-4-5-20251001` if Anthropic-side preferred |
| **Summary prompt** | "Generate a structured summary in ~500 tokens covering: (1) key decisions made, (2) action items + owners + deadlines, (3) participants mentioned by name + role, (4) key entities/topics/products discussed, (5) commitments and open questions. Use markdown headings. Preserve specific names/numbers/quotes verbatim ONLY where they signal a decision or commitment." |
| **Pinecone id format** | `manual_<file_id>_<content_hash[0:8]>` (Codex P3 fix: content-hash prevents silent overwrite if Drive file changes) |
| **Pinecone metadata** | `{conference_id, file_id, file_name, content_hash, summary_text, raw_content_drive_url, meeting_title, meeting_date, participants, domain_key, source_workflow}` |
| **Write order** | BQ ledger row FIRST (with precomputed Pinecone IDs), THEN Pinecone upserts (Codex P2 fix — orphan direction inverted) |
| **`pinecone_record_ids[]`** | exactly 4 ids, precomputed before BQ INSERT |
| **`processing_status`** | `'embedded'` (existing canonical lifecycle value; no `manual_ingested` enum addition needed) |
| **Cost** | ~$0.001 in LLM summary calls + ~$0.0001 in embed calls = trivial |
| **Policy posture** | §2/§9/§49/§204 PRESERVED — summaries are derivative metadata, not raw transcript content |

### v5 Pinecone record-ids (computed at fire time from `sha256(raw_text)[0:8]` per file)

```
manual_17OWfwgF5CtQf-q5oHDI9Nns35_yv-WwD_<hash1>   ← Transcript_1_AI_Adoption_and_Operations.md (123KB)
manual_1IK6Bb3TjYy6agCug7amKYT75S-iJmtOn_<hash2>    ← Transcript_2_Claude_Configuration_and_Pilots.md (160KB)
manual_1FfKrKSAKWJTmGxgj4_NDDAcXYSEsjdq4_<hash3>    ← Transcript_3_AI_Skills_Policy_and_Pilots.md (143KB)
manual_1DHHjEmQ3B2AgrHIZthrxeKOzaNCPEsS4_<hash4>    ← Transcript_4_Automated_Dispatch_and_Inventory.md (66KB)
```

### v5 Final audit-trail row (`conference_ledger`)

```sql
INSERT INTO `<project>.<dataset>.conference_ledger`
  (conference_id, processing_status, source_workflow,
   discovered_at, last_updated_at,
   recording_file_id, organizer_email, participant_emails,
   meeting_title, meeting_date,
   pinecone_namespace, pinecone_record_ids,
   match_method, match_confidence, routing_alternatives)
VALUES
  ('53dd312108056fb1',
   'embedded',
   'Krez-Transcript-Ingest-OneShot',
   CURRENT_TIMESTAMP(),
   CURRENT_TIMESTAMP(),
   NULL,
   'jhelmer@krezgroup.com',
   ['doctordaigle@chiefaiofficer.com', 'jhelmer@krezgroup.com', 'phelmer@krezgroup.com'],
   'Krez Live Workshop AI Adoption for Operation Optimization for Specialty Construction',
   DATE '2026-05-03',
   'caio-pending-review',
   ['manual_17OWfwgF5CtQf-q5oHDI9Nns35_yv-WwD_<hash1>',
    'manual_1IK6Bb3TjYy6agCug7amKYT75S-iJmtOn_<hash2>',
    'manual_1FfKrKSAKWJTmGxgj4_NDDAcXYSEsjdq4_<hash3>',
    'manual_1DHHjEmQ3B2AgrHIZthrxeKOzaNCPEsS4_<hash4>'],
   NULL, NULL, NULL);
```

`processing_status='embedded'` (v5 — uses existing canonical lifecycle value; v3's `manual_ingested` prereq dissolves under summary-embed).

---

*Generated 2026-05-06 during Phase 1 fire-prep; updated 2026-05-07 for v5 PIVOT. Companion to v5 plan. Updates as fire progresses (R3 verdict, R7 verdict, fire result, etc.).*
