# Subagent Verification Report — `indexed-spinning-steele`

**Artifact**: `WF-BQ-Audit-Insert` subworkflow (n8n `bRGv8KZdBkSccllp`) + planned WF-11 modification pattern (Code+EW pairs for Wave 2 Items 6+7+6b)
**Date**: 2026-04-16
**Reviewer model**: opus
**Rounds**: 3 (R1 = opus subagent verification on subworkflow, R2 = Codex co-validate + parallel self-review on plan, R3 = opus subagent verification on planned WF-11 modification pre-apply)

---

## Review Verdict: ISSUES_FOUND

The subworkflow's happy-path correctness was confirmed by yesterday's green smoke test. Review found 5 issues (1 critical, 4 major) that would have caused real problems if the subworkflow were wired into 8 WF-11 call sites without fixing them, plus 4 minor/architectural improvements.

---

## Issues Found

| # | Severity | Location | Problem | Status |
|---|----------|----------|---------|--------|
| 1 | **critical** | Planned Builder Code for per-recording sites | `insertId = ${conferenceId}:${status}:${executionId}` collides for multi-recording conferences → BQ silently drops the second row | **To fix: add `fileId` at per-recording sites** |
| 2 | major | Subworkflow `settings.saveDataSuccessExecution` | Live Google OAuth `bqToken` persisted in plaintext execution history → credential exposure for 1 hour each time | **To fix: change to `"none"` (error saves unchanged)** |
| 3 | major | Mint node input validation | `typeof null === 'object'` lets a null `row` slip past; `typeof [] === 'object'` allows arrays through | **To fix: add `!Array.isArray(row)` to the validation** |
| 4 | major | EW `continueOnFail: true` | Silent audit gaps when BQ write fails — no alerting, no reconciliation | **To fix: use `onError: "continueErrorOutput"` and funnel all error branches into one shared Slack alert node** |
| 5 | major | Mint node token exchange | Token re-minted on every subworkflow call → 6× exchanges per meeting, 300/min at scale → OAuth endpoint quota risk | **To fix: cache in subworkflow `$getWorkflowStaticData('global')` with 5-min expiry buffer (new D8)** |
| 6 | minor | Planned Builder Code for `discovered` | Node 4 can emit `{_noEvents: true}` instead of conferences → Builder crashes on `src.conferenceId` | **To fix: guard at top of Builder** |
| 7 | minor | Planned `_passthrough` Restore pattern | 6 extra Restore Code nodes, data duplication, larger execution payloads | **To fix: swap to fanout topology (source node → main flow AND → audit branch in parallel)** |
| 8 | minor | `meeting_date` formatting | Schema is `DATE`, needs `YYYY-MM-DD`. Node 4 emits right shape but brittle if upstream changes | **To fix: defensive `.split('T')[0]` in Builder** |
| 9 | minor | `waitBetweenTries: 1000` on HTTP retry | Fixed 1-sec retry likely insufficient for BQ 429/503 backoff | **To fix: raise to 5000 ms** |
| 10 | nit | PEM reassembly | No per-variable missing-check; error message says "decode failed" instead of naming the missing var | Declined (low value) |
| 11 | nit | `buildJWT` generality | `impersonateEmail` parameter is dead code in BQ-only subworkflow | Declined (keeping parity with WF-11 Node 2's shape is worth more than DRY) |
| 12 | nit | Node naming inconsistency | "Ledger-Discovered (EW)" vs "Build Ledger-Discovered Row" — variable convention | Adopt consistent "BQ: Build ...", "BQ: Insert ... (EW)" prefix |

---

## Simplifications Applied

- **Drop the `_passthrough` + Restore Item pattern entirely.** Replace with **fanout topology**: each source node (Node 4, Node 7, Node 8b, Node 10a, Node 13a, Node 16) connects to BOTH its original downstream AND its audit branch (Builder → EW). The audit branch terminates; the main flow continues untouched. Eliminates 6 Restore Code nodes (net new WF-11 nodes drop from ~19 to ~13) and avoids duplicating the source item data.

- **One shared Slack alert node** funnels all 6 EW error outputs instead of per-site alert nodes. Single maintenance point.

- **D8 (new architecture decision)**: token cache via `$getWorkflowStaticData('global')` in the subworkflow itself — survives across all calls from all callers, refreshes within 5 min of expiry. Makes up for the deferred per-execution caching idea from D1 that the subworkflow architecture couldn't deliver.

---

## Changes To Apply

### In `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`)

1. Update `settings.saveDataSuccessExecution` → `"none"` (issue 2).
2. Tighten Mint node input validation: `!row || typeof row !== 'object' || Array.isArray(row)` (issue 3).
3. Add token cache via `$getWorkflowStaticData('global')` in Mint node — cache `bqToken` + `bqTokenExp`, reuse if ≥5 min to expiry (issue 5, new D8).
4. Raise `POST to insertAll`'s `waitBetweenTries` from 1000 → 5000 ms (issue 9).

### In the planned WF-11 modification pattern (not yet applied)

5. Builder Code for per-recording sites (drive_copied, ghl_matched, embedded): `insertId = ${src.conferenceId}:${src.fileId}:${status}:${$execution.id}` (issue 1).
6. Builder Code for `discovered`: guard `if (src._noEvents) return [{ json: { ...src, _bqSkipped: true } }]` at top (issue 6).
7. Builder Code: `meeting_date: (src.meetingDate || '').split('T')[0] || null` (issue 8).
8. Drop `_passthrough` field and Restore Original Item Code nodes. Use fanout: source node connects to main downstream AND to Builder; audit branch terminates (issue 7).
9. EW nodes: replace `continueOnFail: true` with `onError: "continueErrorOutput"`. Create one shared node `BQ: Audit Write Failure Alert` (HTTP POST to `#ops-alerts` Slack). All 6 EW error branches connect to it (issue 4).
10. Adopt naming: `BQ: Build <status> Row`, `BQ: Insert <status> (EW)`, `BQ: Audit Write Failure Alert` (issue 12).

### In the plan file (`reports/indexed-spinning-steele.md`)

11. Add Architecture Decision D8: token caching in subworkflow static data.
12. Update D6 (insertId) to note per-recording-site discriminator.
13. Update Step 3 payloads with new insertId pattern + defensive `meeting_date` formatting.
14. Update Step 3 topology description: fanout, no _passthrough.
15. Add Step 3.5: one shared `BQ: Audit Write Failure Alert` node.
16. Update plan footer to v1.5.

---

## Reviewer's Summary

*"The `WF-BQ-Audit-Insert` subworkflow is structurally sound — the JWT construction is correct RS256 with proper base64url encoding, the auth model (SA-IAM, no `sub`) correctly matches Google's requirements for service account direct access, and the streaming insert API usage is standard. The smoke test passing confirms end-to-end correctness for the happy path. However, there are two critical/major concerns that must be addressed before wiring this into production WF-11: (1) the `insertId` collision for multi-recording conferences at per-recording insertion sites will silently drop audit rows, breaking GDPR DSAR completeness guarantees; and (2) the `bqToken` is persisted in n8n execution history in plain text due to `saveDataSuccessExecution: "all"`, creating a credential exposure surface. The 6x token mint per execution is a secondary concern worth fixing for performance and quota safety but not a correctness issue. The `continueOnFail: true` pattern without compensating alerting creates a gap-detection blind spot. Fix issues 1, 2, and 4 before shipping to production; issues 5 and 3 should be addressed in the same pass."*

## Resolver Notes (orchestrator synthesis)

- Issues 10 and 11 declined as low-value:
  - **Issue 10** (per-var PEM missing-check): the existing "PRIVATE KEY" substring check already catches the cumulative case. Per-var error messages add ~6 lines for marginal debug benefit.
  - **Issue 11** (`buildJWT` impersonateEmail parameter): keeping the function signature identical to WF-11 Node 2 is worth more than DRY, because future readers comparing the two implementations will see "same pattern, one param set to null" rather than "different function with different shape". Noted with a comment.
- Issues 4 + 7 originally independent but combine into a cleaner architecture: fanout topology + shared error-output funnel → single Slack alert. Applying both together.
- Issue 5's fix (token cache via staticData) deserves promotion to a full Architecture Decision (D8) in the plan file because it changes the subworkflow's behavior over time (staticData persists) and affects how token rotation would interact with it.

---

*Report v1.0 — 2026-04-16. Next step: apply fixes to subworkflow, re-smoke, then update plan file to v1.5 before proceeding to WF-11 modifications.*

---

## Round 2 — Codex Co-Validate + parallel self-review (2026-04-16, same day)

### Context
After R1's subworkflow fixes were applied (token cache D8, saveData=none, input validation, retry=5s) and re-smoked green (2387 ms cold → 732 ms warm cache confirmed), the plan was updated to v1.5.1. User then invoked `/co-validate` to run Codex against the plan before shipping WF-11 modifications. The receiving-code-review skill ran first and caught 2 plan-level corrections (embedded→Node 17, exempt→per-recording) → plan v1.5.1. Codex R2 ran after.

### R2 Verdict: ISSUES_FOUND (architectural)

Codex surfaced issues R1 missed — mostly at the grain-of-data layer rather than the code-correctness layer. Combined with my own parallel review's M1 finding (IF expression), R2 produced 6 findings:

| R2# | Severity | Source | Finding | Status |
|-----|----------|--------|---------|--------|
| C1 | **critical** | Codex | `conference_ledger` has no `recording_file_id` column. Per-recording rows silently hidden by conference-partitioned "latest wins" read. | **ACCEPT** → D9 schema ALTER required. Simplifies D6 (fileId discriminator moves from insertId into the column). |
| C2 | major | Codex | `pending_classification`'s execution-scoped insertId = cross-poll duplicates. Named as queue, behaves as append-only event log. | **ACCEPT** → document as event log; M4 sweep collapses by `conference_id WHERE resolved=false ORDER BY queued_at DESC`. |
| C3 | major | Codex | `promoted` ledger write inline between Pinecone-move and Promote Result = BQ blip shows as user-visible promote failure. | **ACCEPT** → move Ledger-Promoted to AFTER Promote Result as fanout terminator. |
| C4 | design | Codex | "Over-optimized for soft-fail before correctness proven." | **PARTIAL ACCEPT** → keep fail-soft + alerting architecture; ADD gate: if ANY Slack alert fires in first 5 scheduled executions post-mod, pause for investigation. |
| C5 | consistency | Codex | Smoke test 3 expects `failed` row, but `failed` handling explicitly deferred. | **ACCEPT** → remove smoke test 3 from v1.5.2 scope. |
| M1 | major | Self | IF-Has-Sb-Category uses `$json.event.extendedProperties.shared.sb_category` — doesn't exist at Node 13a/Node 15 merge point. | **ACCEPT** → correct to `$('Node 12b - Matched?').item.json.sbCategory`. |

### What R2 added beyond R1

R1 focused on **code correctness** (JWT construction, validation, retry, caching, credential persistence). R2 zoomed out to **architecture** (grain of the data model, transaction boundary of the promoted write, rollout posture, acceptance-test internal consistency). Both layers needed review; each caught categorically different issues.

Key meta-observation: reading the plan with a "what grain is each row?" lens immediately exposed C1, which R1 and the plan author (orchestrator) both missed. Fresh architectural review catches different things than fresh code review.

### Codex's exact review text (verbatim, for audit)

1. **Main flaw: the data model is wrong at the grain level.** `conference_ledger` has no `file_id`, but the plan writes a mix of conference-level and recording-level rows and then says "latest row per conference wins." That breaks multi-recording conferences immediately. One recording can look `embedded` or `promoted` while sibling recordings are still pending, and your "latest" query hides the others. Fix this first: either add a recording key and make reads partition by `(conference_id, recording_file_id)`, or split this into a conference-state table plus a recording-event ledger. Do not ship the hybrid.

2. **`pending_classification` is described as a queue, but implemented as blind append-only inserts.** BigQuery will not enforce the commented primary key, and an execution-scoped `insertId` does nothing across reruns/polls. That means duplicate unresolved rows are very likely. Either dedupe before insert, or explicitly model this table as an event log and make the sweep collapse to the latest unresolved row per conference. As written, it is not a queue.

3. **The `promoted` write is on the wrong side of the transaction boundary.** You place it after the irreversible Pinecone move/delete but before returning success. If BigQuery blips there, the caller sees a failed promote even though the side effects already happened, which invites bad retries. That write needs to be non-blocking with alerting, or emitted asynchronously from a follow-up/outbox step.

4. **The plan is over-optimized for soft-fail behavior before correctness is proven.** There are no real meetings in flight before `2026-04-20`. The simpler and safer rollout is fail-closed for the first activation window: synchronous writes, no `continueErrorOutput`, watch a few runs, then relax later if the path is stable. Right now you are explicitly accepting audit gaps on a compliance surface.

5. **The acceptance criteria are internally inconsistent.** The smoke test expects a `failed` row, but `failed` handling is explicitly deferred. Either implement the error workflow now or remove `failed` from scope and from the test plan.

**Codex's recommended next step**: stop before applying WF-11 changes, fix the ledger grain/state model, and decide whether `pending_classification` is a real queue or an append-only log. Everything else is secondary.

### Resolver Notes (orchestrator synthesis, R2)

- **C4 treated as design-level pushback rather than correctness**: Codex's fail-closed-first suggestion is a valid risk-management posture, but for this architecture it would mean a BQ transient outage blocks all WF-11 ingestion. The fail-soft architecture is genuinely appropriate for an audit trail (audit gaps tolerable, ingestion gaps not). The accepted compromise is a monitoring gate in the first 5 executions — catches real bugs without the architectural cost of synchronous writes.
- **D6 simplification**: once D9 adds `recording_file_id` to the schema (C1 accepted), the v1.5.1 idea of embedding `fileId` into `insertId` becomes unnecessary complexity. v1.5.2 unifies `insertId` pattern to `${conf}:${recording_file_id || 'conf'}:${status}:${exec}` — one pattern for all sites.
- **C3 fix interacts with M4 reconciliation sweep (OOS)**: the sweep Cloud Function (separate plan, not in scope here) will need to handle the case where a Pinecone move completed but the ledger `promoted` row is missing. Easiest: sweep checks Pinecone namespace directly and reconciles. Noted as OOS dependency.
- **Pushback logged on Codex framing of R1 issue 5** (token mints "quota risk at scale"): accurate framing is latency/hygiene, not quota-risk; at projected volume the OAuth endpoint limit is not breached. Fix stands, framing corrected.

### Changes To Apply (R2 additions)

Applied/planned in plan v1.5.2 appendix:

1. **ALTER TABLE** `conference_ledger` ADD COLUMN `recording_file_id STRING` (nullable). Human action via gcloud + curl to BQ REST API (bq CLI non-functional due to Python 3.13 gap).
2. Update Builder Codes to populate `recording_file_id: src.fileId || null` on all rows.
3. Update `insertId` to unified pattern `${conf}:${recording_file_id || 'conf'}:${status}:${exec}`.
4. Update IF-Has-Sb-Category to `$('Node 12b - Matched?').item.json.sbCategory`.
5. Reposition Ledger-Promoted in WF-11b-Promote: fanout AFTER `Promote Result`, not inline before.
6. Remove smoke test 3 (`failed` row expectation) from scope.
7. Add monitoring gate: first 5 scheduled executions must complete with zero `BQ: Audit Write Failure Alert` fires in `#ops-alerts` before proceeding with broader activation.
8. Document M4 reconciliation sweep's dependency on the new `recording_file_id` column in its own (OOS) plan.

---

*Report v1.1 — 2026-04-16. R1 complete (subworkflow hardening + re-smoked green). R2 complete (plan architecture hardening + v1.5.2 appendix written). Next step: execute v1.5.2 Track A (CLI + schema ALTER) + Track B (done in this update), then Track C (WF-11 + WF-11b-Promote modifications) with C4 monitoring gate.*

---

## Round 3 — Subagent Verification on planned WF-11 modification, pre-apply (2026-04-16)

### Context
Schema change (D9) landed successfully via n8n SA-based helper workflow (2026-04-16, HTTP 200 `tables.patch`, `recording_file_id STRING NULLABLE` now at ordinal 20 in `conference_ledger`). Before applying the ~43-operation atomic WF-11 modification against v1.5.2, R3 verified the concrete node jsCodes + topology + edge list + payload shapes.

### R3 Verdict: CRITICAL (before fixes)

Opus reviewer (fresh context, full v1.5.2 appendix + Node 4/6/8/10a/12/13a/16/17 output-shape context) found 2 critical + 4 major issues plus minor/nit-level notes.

### R3 Issues Found

| # | Severity | Location | Problem | Status |
|---|----------|----------|---------|--------|
| R3-1 | **critical** | `BQ: Build Pending Row` + `calendarEventId` propagation | Node 4 mod alone is insufficient — Nodes 6/8/12 rebuild shape and drop unknown fields. Reviewer walked through each intermediate node's code proving the field doesn't survive. Writing `calendar_event_id` (REQUIRED field in pending_classification) would require modifying 4 existing production nodes, not 1. | **Scope-out**: defer `pending_classification` to Phase 2 separate plan; no longer relevant for Phase 1 |
| R3-2 | **critical** | `BQ: Build exempt Row` | Node 8b's true branch receives CONFERENCE-level skip object from Node 8's external-org early return (shape `{skip, reason, organizerEmail, title, meetingDate, conferenceId}`). NO `fileId`, NO `attendeeEmails`. Builder's `src.fileId` reference produces the string `"undefined"` in `insertId` and `recording_file_id` column. D3 categorization of `exempt` as per-recording was wrong — it's CONFERENCE-level (per-recording split hasn't happened yet at Node 8b). | **Fixed**: recategorize `exempt` as conference-level; `insertId: ${conf}:conf:exempt:${exec}`, `recording_file_id: null`, `participant_emails: []`, `sb_category: null`, use `src.reason` for `sb_exempt_reason` |
| R3-3 | major | IF-Has-Sb-Category rewiring | Arch sound but needs explicit ack: MATCHED meetings without sbCategory also get quarantined (not just unmatched). Item pairing from Node 15 lineage back to Node 12b works via n8n's 1:1 item chain but is fragile if any intermediate node's item count changes. | **Deferred to Phase 2** — IF node is part of pending_classification branch |
| R3-4 | major | All builders — `discovered_at` semantics | Every ROW sets `discovered_at: now`, so non-`discovered` rows have `discovered_at` = row-write time, not conference-discovery time. Reconstructing conference's first-seen requires `MIN(discovered_at) GROUP BY conference_id`. | **Accepted as documented**: this is the append-only design (D2) behavior; flag in DSAR runbook |
| R3-5 | major | `BQ: Build discovered Row` — `_noEvents` guard | Current guard returns `{_skipAudit:true, ...src}` which is a malformed item for the subworkflow (no `tableName`, `row`, `insertId`). Every 30-min poll with no events → validation error in subworkflow → Slack alert. 48 daily false-positive alerts. | **Fixed**: change to `return []` (empty output array), downstream EW never fires |
| R3-6 | major | `BQ: Audit Write Failure Alert` — PII leak risk | Fallback to `JSON.stringify($json)` in the alert template could dump entire builder output (including `participant_emails`, `meeting_title`) into Slack. | **Fixed**: narrow template to `tableName`, `conference_id`, `processing_status`, `error.message` only |
| R3-8 | major | `BQ: Build embedded Row` — `_original \|\| {}` fallback | Silent bad-data risk if `_original` missing. Convert to explicit throw so the issue surfaces loudly. | **Fixed**: `if (!src) throw` |
| R3-9 | major | `BQ: Build Pending Row` — item pairing across Node 15 lineage | Reviewer confirms item pairing works (all intermediate nodes 1:1). Fragile if any intermediate node changes item count. | **Deferred to Phase 2** |
| R3-10 through 21 | minor/nit | Various confirmations + documentation notes | `participant_emails` REPEATED handling OK; `meeting_date` defensive formatting OK; `pinecone_record_ids` at embedded correct; `sb_category` double-source in embedded redundant but harmless; EW typeVersion 1.2 fine; `recording_file_id` null/fileId pattern correct; IF edge from Node 7 correct index; `participant_emails` DSAR surface intentional + documented. | No code changes |
| R3-15 | minor | `BQ: Build drive_copied Row` — Node 10a can emit `copyFailed: true` items | Builder would emit audit row for failed copies, semantically wrong. | **Fixed**: `if (src.copyFailed) return []` guard |

### Phase 1 / Phase 2 decomposition driven by R3

R3-1 + R3-2 were both caused by attempting to do `pending_classification` in the same pass as the ledger writes. R3-1 specifically requires 4 existing-node edits which triples the blast radius of the modification. Rather than accept that risk, **Phase 1 ships ONLY the conference_ledger writes** (discovered, recording_fetched, exempt-as-conference, drive_copied, ghl_matched, embedded, promoted). **Phase 2 adds the pending_classification branch** after Nodes 4/6/8/12 get a separate, smaller propagation update.

Benefits of Phase 1-only scope:
- **0 existing-node modifications** (all additive)
- 13 new WF-11 nodes (down from 16) + 1 new WF-11b-Promote node
- ~30 operations in the atomic update (down from ~43)
- IF-Has-Sb-Category + pending builder + pending EW all removed
- Edge rewiring simplified (Node 13a → Node 16 and Node 15 → Node 16 stay UNCHANGED)
- Meetings without `sb_category` get the current pre-mod behavior (sensitivity=null, ingest anyway) — not a regression, just deferral of G3 retry

Meetings with missing `sb_category` proceed through embedding with `sensitivity=null`, matching current pre-mod behavior. Not regressing, just not enhancing until Phase 2.

### R3 Simplifications Adopted

- **`_noEvents` guard returns `[]` instead of passthrough**: cleaner, correct, eliminates Slack spam.
- **Kept 6-builder pattern** (reviewer agreed): more verbose than a parameterized Set+shared-builder approach, but each builder is independently debuggable and testable.
- **Kept IF as dedicated node** for Phase 2 (when reintroduced): simpler visual debugging than expression-based routing.
- **Slack alert body narrowed**: documented fields only, no PII fallback.

### R3 Resolver Notes (orchestrator synthesis)

- **Scope reduction is the biggest lever here.** Dropping pending_classification from Phase 1 eliminated 2 of 4 `calendarEventId`-propagation node edits AND the entire `exempt`-as-per-recording confusion. R3-2's fix still needed (exempt recategorized as conference-level), but the fix is a 4-line change in one builder rather than a 4-node propagation.
- **R3-5 is the most-likely-in-production bug if not caught.** With D1 cutoff at 2026-04-20, EVERY single WF-11 execution between now and then has no events → passes through Node 4's `_noEvents: true` path → spams Slack 48 times per day. Reviewer catching this alone justified running the R3 loop.
- **R3-6 is GDPR-relevant.** The alert template originally could leak `participant_emails` via the fallback. Narrowed template is PII-free.
- **R3-8, R3-15 are defensive-coding improvements** — low-likelihood but easy fixes.
- **Reviewer's "Option B" for R3-2** (modify Node 8's skip return to include `attendeeEmails`/`sbCategory`) was declined — it's still an existing-node edit, and we're trying to keep Phase 1 purely additive. Conference-level exempt rows with `participant_emails: []` and `sb_category: null` is acceptable; reconciliation sweep can cross-reference to the `discovered` row for that conference_id to fill in those fields.

### Summary

R3 is the verification round where the biggest real-world bugs got caught. R1 hardened the subworkflow. R2 hardened the plan architecture. R3 hardened the concrete node-level jsCode and topology against actual node output shapes. Each round added categorically different value.

Phase 1 ships a tighter, lower-risk modification than the original v1.5.2 plan. Phase 2 is deferred to its own (smaller, simpler) plan after Phase 1 proves live.

---

*Report v1.2 — 2026-04-16. R1 + R2 + R3 all complete. Net scope: Phase 1 = 6 ledger writes + promoted + shared alert (13 new WF-11 nodes, 1 new WF-11b-Promote node, zero existing-node edits). Ready to execute once user re-confirms the reduced scope.*
