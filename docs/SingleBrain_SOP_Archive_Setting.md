# SOP: Archive Setting — Manual Operator Procedure

**Status**: DRAFT — pending Patricia + Ramona ratification at Stage 2 (~Wed 2026-05-13)
**Owner**: Ramona (Head of Ops); Patricia (PM); PTO (operator-execution)
**Built per**: claudex Round 2 HIGH 2 finding + alignment doc HB-2 trigger spec + File B §Manual Operator SOP "Archive Setting" subsection
**Sibling SOP**: `docs/SingleBrain_SOP_Alias_Addition.md` (parallel pattern; clone the operational shape)

## Purpose

When a CAIO client engagement archives, an operator (Patricia, Ramona, or PTO) sets `archive_enforcement = NOW()` on the corresponding `client_folder_registry` row. This causes WF-11 Node 8 to short-circuit future recording routing for that domain via the existing Path Z `skipDriveOps` pattern (no Drive copy; Pinecone ingest still proceeds; Slack PM Review DM still fires for triage).

## Identity allowlist (HARD GATE)

Only the following operators are authorized to trigger Archive-Set-Manual:
- Patricia (Slack ID: <to be filled at ratification>)
- Ramona (Slack ID: <to be filled at ratification>)
- PTO (Slack ID: <to be filled at ratification>)

Any operator not on this allowlist cannot trigger; the workflow MUST validate Slack ID OR n8n user ID against the allowlist and FAIL CLOSED if missing.

## Procedure

### Step 1 — Operator request (in `#single-brain-ops-alerts`)

Operator messages PTO OR Ramona in `#single-brain-ops-alerts` with the following structured fields:

```
ARCHIVE REQUEST
domain_key: <canonical email domain, e.g., gouldconstruction.com>
archive_at: <ISO-8601 timestamp, e.g., 2026-05-15T00:00:00Z>
reason: <free text, ≤200 chars; e.g., "Engagement closed 2026-05-14; recordings archived per blueprint Phase 3">
slack_thread_url: <link to the canonical decision thread>
```

### Step 2 — PTO/Ramona pre-flight verification (~2 min)

Before firing the workflow:
1. Confirm operator's Slack ID is in the allowlist
2. Confirm `domain_key` exists in `client_folder_registry` (run dedupe-registry.sh sanity check)
3. Confirm `archive_at` is a valid ISO-8601 timestamp
4. Confirm reason is non-empty
5. Confirm Slack thread URL resolves (decision rationale visible)

### Step 3 — Fire `Archive-Set-Manual` workflow

Workflow ID: <to be assigned at Stage 2 ratification; clone of `Alias-Add-Manual` pattern>
Inputs (JSON):
```json
{
  "operator_slack_id": "<Patricia/Ramona/PTO Slack ID>",
  "domain_key": "<from request>",
  "archive_at": "<from request>",
  "reason": "<from request>",
  "slack_thread_url": "<from request>"
}
```

The workflow:
1. Validates `operator_slack_id` against allowlist; FAIL CLOSED if missing
2. Validates `domain_key` matches canonical-domain pattern + exists in `client_folder_registry` (exactly 1 row); FAIL if 0 or >1 rows
3. Inserts append-only audit row in `archive_action_audit` BEFORE registry mutation
4. UPDATEs `client_folder_registry` SET `archive_enforcement = @archive_at` WHERE `domain_key = @key`; assert affected_row_count = 1; ROLL BACK if 0 or >1
5. Returns audit JSON with action_id + applied_at

### Step 4 — Verification (~1 min)

After fire:
- Confirm new row in `archive_action_audit` (action_type='archive', archive_enforcement_new = supplied timestamp)
- Confirm `client_folder_registry.archive_enforcement` IS NOT NULL for the affected `domain_key`
- Confirm next WF-11 fire for that domain shows `routingReason: 'path_archived_skip'` AND zero `files.copy` invocations (synthetic-test pattern from File B)

## Un-archive (BREAK-GLASS path)

If a domain needs to be un-archived (i.e., `archive_enforcement = NULL` again):

### Pre-condition
Un-archive requires either:
- (a) Second approval: Slack thread reaction (check emoji) from a SECOND allowlisted operator (must differ from the requester)
- (b) `--break-glass` flag with explicit reason in the request

### Procedure
Same as archive (Steps 1–4) except:
- Input `archive_at: null`
- Workflow validates second-approval signal OR break-glass flag; FAIL CLOSED if neither present
- Audit row records `action_type='un-archive'` with old/new archive_enforcement values

## Failure modes + recovery

| Failure | Cause | Recovery |
|---|---|---|
| Allowlist FAIL | Operator Slack ID not in list | Operator escalates to Ramona for inclusion |
| Duplicate domain_key in registry | BQ doesn't enforce uniqueness | Run dedupe-registry.sh; resolve duplicates BEFORE archive |
| Affected row count = 0 | Domain didn't exist or was already archived | Manual triage: was this an idempotent retry? |
| Affected row count > 1 | Duplicate rows in registry | STOP; run dedupe-registry.sh; re-fire after dedup |
| Audit insert fails but registry UPDATE proceeded | Audit-before-mutation not enforced | Critical bug; STOP; manual rollback of registry UPDATE |

## Frequency assumption + v1.5 follow-on

**Assumption**: ~1-2 archive actions/month at current CAIO scale (5 active clients).

**v1.5 follow-on**: Slack `/archive-domain` slash command (analogous to Layer-2 v1's planned v1.5 `/add-alias` slash command). Replaces the manual SOP with HMAC-verified Slack-driven write UX.

## Cross-references

- File B (Layer-2 plan): `reports/here-s-a-thread-that-streamed-wreath.md` §Manual Operator SOP "Archive Setting" subsection
- Alignment doc: `reports/head-of-operations-is-gleaming-globe.md` HB-2 trigger spec
- Sibling SOP: `docs/SingleBrain_SOP_Alias_Addition.md` (Layer-2 v1 alias-add pattern; this archive SOP follows the same operational shape)
- Audit table: `archive_action_audit` (added in Layer-2 v1 amendment per claudex R2H2; 8th ALTER)
