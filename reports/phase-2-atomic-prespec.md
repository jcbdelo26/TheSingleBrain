# Phase 2 Atomic Change — Pre-Spec (2026-04-25)

**Purpose**: Review-ready spec for the Phase 2 atomic change (`calendarEventId` propagation + `pending_classification` retry queue). Drafted before Apr 27 sign-off gate so the R1/R2/R3 review gauntlet can complete early + Phase 2 ships same-day as sign-off rather than waiting a week for review rounds.

**Parent plan**: `reports/provide-clarity-what-s-the-splendid-journal.md` §28 A1 item; §29 entry point.
**Source spec**: `reports/indexed-spinning-steele.md` §v1.5.3 Phase 2 appendix (logical design).
**Schema reference**: `docs/SingleBrain_BigQuery_Schema_Step17.md` §4 `pending_classification` table.
**Task Board reference**: `docs/SingleBrain_Task_Board.md` §"Phase 2 Atomic Change Readiness" (P2-PROP-01..04, P2-PEND-01..07, P2-LEDGER-01..02, P2-VER-*).

**Reconciliation context**: v1.5.3 Phase 2 appendix was written 2026-04-16, BEFORE Path Z shipped (2026-04-23) + §20.4 Option B + Node 12 pathZFlags hot-patch. This pre-spec reconciles the Phase 2 design against the current live WF-11 topology (45 nodes, post-Path-Z).

**Status**: DRAFTED 2026-04-25, NOT YET REVIEWED (R1/R2/R3 pending). Apply BLOCKED on Apr 27 post-monitoring sign-off per `docs/SingleBrain_FirstData_Validation_Runbook.md`.

---

## 1. Context + Why Now

### 1.1 What Phase 2 Does

Phase 2 closes the G3 fail-closed reclassification loop. Today, if WF-12 hasn't yet tagged a meeting with `sb_category` by the time WF-11 discovers it, WF-11 embeds the recording with `sensitivity=null` and the meeting flows through to Pinecone without a classification. That's a degraded outcome — the meeting is searchable but has no sensitivity tier, which means the promotion-to-canonical-engagements gate may mis-route it.

Phase 2 quarantines those meetings: instead of embedding without `sb_category`, writes them to a `pending_classification` table and defers embedding. A reconciliation sweep retries every 15 min (3 retries max = 45 min). After retries exhaust, meetings are ingested with `sensitivity=restricted` + `sb_reclassify_pending` flag (fail-closed).

### 1.2 Why Pre-Spec Now

The pre-spec gives the R1 + R2 + R3 review gauntlet a running start. Without pre-spec:
- Apr 27 monitoring sign-off → draft spec → 3 review rounds → apply. Estimated: 5-7 days.
- Phase 2 ships ~May 3, compressing May 4-8 WF-13 spec week.

With pre-spec:
- Apr 27 sign-off → final adjustments → apply same-day. Estimated: 4 hours (adjustments + R3 final gate + atomic apply + post-apply verification).
- Phase 2 ships Apr 27 or Apr 28; May 4-8 WF-13 week preserved.

### 1.3 Apply Gate (NOT LIFTED by this pre-spec)

Phase 2 apply remains gated on ALL of these per `docs/SingleBrain_Task_Board.md` §"Phase 2 Atomic Change Readiness":

- [ ] P2-GATE-01: Post-Monitoring Sign-Off complete per FirstData runbook — all 8 questions answered, Q1-Q4 all YES
- [ ] P2-GATE-02: Phase C decision applied — outcome is "Full Phase 2" (not "P6 WF-Error-Handler")
- [ ] P2-GATE-03: ≥1 real meeting observed where `sb_category` was null post-WF-12-run (proves retry queue has actual use)

If any gate fails, this pre-spec remains drafted but DOES NOT APPLY. Re-open when gates clear.

---

## 2. Scope

### 2.1 In Scope

**4 existing-node edits** (WF-11 `IVkTrwmXcpuGDu6J`):
- P2-PROP-01 Node 4 "Filter Meet Events" — emit `calendarEventId` in each output item
- P2-PROP-02 Node 6 "Get Recordings" — preserve `calendarEventId` through Code transformation
- P2-PROP-03 Node 8 "Build Items + Drive Token" — propagate `calendarEventId` per-recording item (reconcile with Path Z §20.4 Option B calendar-ID regex already present)
- P2-PROP-04 Node 12 "Aggregate GHL Match" — preserve `calendarEventId` through aggregation (reconcile with Node 12 `pathZFlags` hot-patch already present)

**3 new nodes + 1 IF node + rewire** (WF-11):
- P2-PEND-01 Add `BQ: Has sb_category?` IF node (checks `$('Node 12b - Matched?').item.json.sbCategory` truthy)
- P2-PEND-02 Rewire: Node 13a → IF, Node 15 → IF (currently both go to Node 16 directly)
- P2-PEND-03 IF TRUE branch → Node 16 (preserves existing embedding path)
- P2-PEND-04 IF FALSE branch → new `BQ: Build Pending Row` Code node
- P2-PEND-05 Add `BQ: Insert Pending (EW)` Execute Workflow node → `WF-BQ-Audit-Insert`, `tableName: "pending_classification"`
- P2-PEND-06 FALSE branch terminates after Insert EW (no Node 16 call for quarantined meetings)
- P2-PEND-07 EW error output → shared `BQ: Audit Write Failure Alert` node (existing)

**Required ancillary edits**:
- P2-LEDGER-01 Update `BQ: Build discovered Row` to set `sb_category: null` explicitly (instead of undefined) so downstream quarantine check is deterministic
- P2-VALID-01 Update `WF-BQ-Audit-Insert` (`bRGv8KZdBkSccllp`) `VALID_TABLES` array to include `pending_classification` — **VERIFY**: may already be present per v1.5.3 spec; if so, no-op

**Total**: 4 existing-node jsCode patches + 3 new nodes + 1 IF + 2 ancillary = **~15 operations** in the atomic `n8n_update_partial_workflow` call.

### 2.2 Out of Scope

- **Reconciliation sweep workflow** (the 15-min cron that retries `retry_at`-eligible `pending_classification` rows) — separate plan, built AFTER Phase 2 lands and observation confirms rows accumulate
- **Fail-closed ingestion** (`sb_reclassify_pending=true` after max retries) — implemented in the reconciliation sweep, not in WF-11
- **Path W / Path M revisits** — empirically closed per §25 + §25.9.9
- **Non-teams@ organizer path changes** — Path Z handles this via Bypass-Copy + metadata-only; Phase 2 sits orthogonal

### 2.3 Out-of-Scope But Related (for awareness)

- **Node 14 IF-before-short-circuit** (Deviation #4 residual risk (v)): deferred to separate Phase B follow-up atomic apply. Phase 2 does not touch Node 14.
- **A5 parents-removal assertion** (teams@-path only): ships after Phase Z steady-state observation window completes; not bundled with Phase 2.
- **A6 WF-12 consent disclosure production apply**: next WF-12 edit cycle, not Phase 2.

---

## 3. Path Z Reconciliation — Critical New Considerations

The original v1.5.3 Phase 2 spec assumed a 43-node WF-11 without Path Z. Current WF-11 has 45 nodes including:
- **IF: Teams Organized?** (between Node 9 and Node 10/Bypass-Copy)
- **Bypass-Copy - Non-Teams@ Organizer** (sibling to Node 10; routes non-teams@ meetings to metadata-only path)
- **Node 12 pathZFlags preservation** (hot-patch 2026-04-23 exec 18217 response)
- **Node 8 §20.4 Option B** (calendar-ID regex fallback in `organizerEmail` detection)

### 3.1 Bypass-Copy Branch Analysis

The Bypass-Copy branch (for non-teams@ meetings under Path Z):
```
Node 9 → IF: Teams Organized? → FALSE → Bypass-Copy → Node 11a → Node 11b → Node 11c → Node 12 → Node 12b → ...
```

Bypass-Copy items still flow through Nodes 11a/11b/11c/12/12b. They hit Node 13a (matched) or Node 15 (unmatched) → Node 16. **So the Phase 2 IF pre-embedding branch applies to BOTH canonical and bypass paths.** This is the correct behavior — metadata-only bypass items also benefit from the `pending_classification` retry quarantine.

### 3.2 Node 12 `pathZFlags` Reconciliation (P2-PROP-04)

Node 12's current jsCode (post-hot-patch 2026-04-23) rebuilds items with a `pathZFlags` variable preserving `skipDriveOps / routingMode / bypassReason / bypassed_at_utc / copyFailed`. P2-PROP-04 needs to ADD `calendarEventId` to this preservation set.

**Design decision**: add as a peer field alongside `pathZFlags`, not inside it. Rationale:
- `pathZFlags` semantically = "Path Z routing metadata." `calendarEventId` is orthogonal — it's calendar-linkage, not routing state.
- Keeping separate avoids field-naming conflicts if Path Z ever evolves.

**Pseudocode for P2-PROP-04**:
```javascript
// Existing Node 12 aggregate logic (preserved)
const first = items[0].json;
const pathZFlags = {
  skipDriveOps: first.skipDriveOps || false,
  routingMode: first.routingMode || null,
  bypassReason: first.bypassReason || null,
  bypassed_at_utc: first.bypassed_at_utc || null,
  copyFailed: first.copyFailed || false
};

// NEW for Phase 2: preserve calendarEventId through aggregation
const calendarEventId = first.calendarEventId || null;

// existing aggregate return shape, with calendarEventId added as peer
return [{
  json: {
    ...aggregatedItem,
    ...pathZFlags,
    calendarEventId  // <-- new field, preserved for downstream pending_classification row
  }
}];
```

### 3.3 Node 8 §20.4 Option B Reconciliation (P2-PROP-03)

Node 8's current jsCode has the §20.4 Option B calendar-ID regex fallback for `organizerEmail` detection (3-substitution-sites per the atomic apply from 2026-04-23). P2-PROP-03 needs to propagate `calendarEventId` INTO the per-recording items that Node 8 emits.

**Inspection needed at apply time**: read Node 8's current jsCode via `n8n_get_workflow` mode=full. The P2-PROP-03 edit adds `calendarEventId: event.id` (or equivalent — the `event.id` from the Calendar API event is the `calendarEventId`) to each per-recording item constructed in the forEach loop.

**No conflict expected** with Option B: the calendar-ID regex is applied to `organizer.email`, not `event.id`. `event.id` remains the authoritative `calendarEventId` for the meeting.

### 3.4 Node 4 / Node 6 Propagation (P2-PROP-01, P2-PROP-02)

Node 4 `Filter Meet Events` currently emits conference-level items without `calendarEventId`. P2-PROP-01 adds `calendarEventId: event.id` to each emitted item.

Node 6 `Get Recordings` currently rebuilds item shape for per-recording emission. P2-PROP-02 adds `calendarEventId: src.calendarEventId` (preserved from Node 4) to each per-recording item.

These are mechanical additions — no Path Z conflict.

---

## 4. Concrete jsCode Patches (to be finalized at apply time)

**Inspection required at apply time**: read current jsCode for Nodes 4, 6, 8, 12 via `n8n_get_workflow` mode=full. Patches below are logical specs; actual `patchNodeField` operations use `find/replace` against the live strings.

### 4.1 P2-PROP-01 Node 4 "Filter Meet Events"

**Logical edit**: in the forEach loop that constructs output items, add `calendarEventId: event.id` to the emitted `json`.

**Expected find pattern** (approximate):
```javascript
results.push({ json: {
  conferenceId: conferenceId,
  title: event.summary,
  meetingDate: event.start.dateTime,
  organizerEmail: event.organizer.email,
  attendees: event.attendees || [],
  // ... other fields
}});
```

**Expected replace pattern**:
```javascript
results.push({ json: {
  conferenceId: conferenceId,
  title: event.summary,
  meetingDate: event.start.dateTime,
  organizerEmail: event.organizer.email,
  attendees: event.attendees || [],
  calendarEventId: event.id,  // NEW for Phase 2
  // ... other fields
}});
```

### 4.2 P2-PROP-02 Node 6 "Get Recordings"

**Logical edit**: preserve `calendarEventId` from Node 4's output through to the per-recording items Node 6 emits.

**Expected patch**: in the forEach-over-recordings loop, ensure `calendarEventId: src.calendarEventId` is in the emitted item shape.

### 4.3 P2-PROP-03 Node 8 "Build Items + Drive Token"

**Logical edit**: Node 8 builds per-recording items including `organizerEmail` (with Option B calendar-ID regex). Add `calendarEventId: src.calendarEventId` to the same per-recording item construction.

**Expected impact**: no interaction with Option B regex. Field is additive.

### 4.4 P2-PROP-04 Node 12 "Aggregate GHL Match"

**Logical edit**: extract `calendarEventId` from input items alongside `pathZFlags` extraction. Include in aggregated output.

See §3.2 above for pseudocode.

### 4.5 P2-LEDGER-01 BQ: Build discovered Row — DROPPED (R1-M6 + simplification)

**Original intent**: ensure `sb_category: null` is explicitly set in the `discovered` row instead of undefined.

**R1 finding**: this edit is ORNAMENTAL, not load-bearing. The `discovered` ledger row fires at Node 4 time — long before WF-12 has had time to tag. EVERY `discovered` row will have `sb_category=null` on first insertion regardless of this edit. The IF quarantine condition reads `sbCategory` from Node 12b's LIVE OUTPUT (much later in the pipeline), not from the `discovered` row. §4.5's original justification ("so downstream quarantine check is deterministic") was wrong — the quarantine check doesn't read the ledger.

**Disposition**: **DROPPED from Phase 2 scope**. One fewer jsCode edit reduces risk by ~5% blast radius. If explicit-null-for-DSAR-query-determinism becomes a real requirement later, handle as a separate ledger-cleanup scope (not bundled with Phase 2).

**Op count impact**: atomic apply drops from ~16 to ~15 ops (P2-LEDGER-01 removed from §5.2).

### 4.6 P2-PEND-04 New Code Node "BQ: Build Pending Row"

**Full jsCode** (ready to drop in):
```javascript
// WF-11 BQ: Build Pending Row
// Input: $('Node 12b - Matched?').item.json (via IF FALSE branch)
// Output: single item shaped for WF-BQ-Audit-Insert { tableName, row, insertId }

const src = $input.first().json;
const now = new Date().toISOString();
const retryAt = new Date(Date.now() + 15 * 60 * 1000).toISOString(); // +15 min

// Validate required fields
if (!src.conferenceId) throw new Error('Build Pending Row: conferenceId missing');
if (!src.calendarEventId) throw new Error('Build Pending Row: calendarEventId missing (propagation failed at Nodes 4/6/8/12)');
if (!src.organizerEmail) throw new Error('Build Pending Row: organizerEmail missing');

return [{ json: {
  tableName: 'pending_classification',
  // R1-m1 fix: deterministic insertId (not per-execution). Re-fires within ~1-min BQ dedup
  // window collapse; retry-queue semantics are "first queuing wins + sweep takes over."
  insertId: `${src.conferenceId}:pending`,
  row: {
    conference_id: src.conferenceId,
    calendar_event_id: src.calendarEventId,
    retry_count: 0,
    retry_at: retryAt,
    max_retries: 3,
    organizer_email: src.organizerEmail,
    meeting_title: src.title || null,
    meeting_date: (src.meetingDate || '').split('T')[0] || null,
    resolved: false,
    queued_at: now
    // resolved_at, resolution, last_checked_at: default NULL (set by reconciliation sweep)
  }
} }];
```

### 4.7 P2-PEND-01 New IF Node "BQ: Has sb_category?"

**Configuration**:
- Condition: `{{ typeof $('Node 12b - Matched?').item.json.sbCategory === 'string' && $('Node 12b - Matched?').item.json.sbCategory.trim().length > 0 }}` → true for non-empty string
- Combinator: single condition
- TRUE branch → Node 16 (existing embedding path)
- FALSE branch → `BQ: Build Pending Row` (new)

**Position**: between (Node 13a output OR Node 15 output) and Node 16. Fan-in from both.

**Hardening note (R1-C2 fix)**: the raw truthy check `{{ ...sbCategory }}` would misclassify empty-string `""` and other edge cases. The hardened expression above explicitly requires a non-empty string. This matters because WF-12 MAY write `""` for certain unclassifiable meetings — empty-string should route to quarantine, not silent-pass.

### 4.7.1 `sbCategory` field provenance (R1-C2 mandatory pre-apply audit)

**Critical gap**: the pre-spec's IF condition reads `$('Node 12b - Matched?').item.json.sbCategory`, but this pre-spec does NOT document where `sbCategory` enters the item shape. Before R3 / apply time, MUST verify:

1. **What upstream node writes `sbCategory` onto the item?** Candidates:
   - WF-12 (runs async; may write to a side-store like `conference_ledger` that Node 12 / Node 11c reads)
   - GHL contact lookup (Node 11b) returning a classification field on the matched contact
   - A separate classification service called from Node 12 aggregate logic

2. **Field naming (case-sensitive)**: is the field `sbCategory` (camelCase, per IF condition) or `sb_category` (snake_case, matching BQ schema)? If the upstream writes `sb_category`, the IF condition silently evaluates undefined and ALL meetings route to quarantine (catastrophic).

3. **Timing**: when WF-11 runs, is `sbCategory` guaranteed to be set BEFORE the IF node fires, or is it racy with WF-12's async tagging pass?

**R3 pre-apply action** (MANDATORY): read current jsCode of Node 11b / Node 11c / Node 12 / Node 12b; trace the exact field name + where it's written. Document findings in a new §4.7.2 before running any MCP op.

**If the trace shows `sbCategory` isn't currently on the Node 12b item shape**: this pre-spec's IF condition is wrong. The fix would be to add a new upstream node that enriches items with `sbCategory` from `conference_ledger` (or similar source), ADDING scope. Flag immediately — this could push apply to Apr 28.

---

## 5. Atomic Apply — Operation List (estimated)

### 5.0 Pre-Apply Topology Read (MANDATORY R1-C1 fix)

Before constructing the MCP payload, at R3 time, read the CURRENT WF-11 topology via `n8n_get_workflow` mode=full (or structure + full-per-node). Enumerate:

1. **All outbound edges from Node 13a "Mark Processed (matched)"** — Phase 1 shipped 6 fanout edges including Node 13a → BQ Build ghl_matched. Confirm current out-edges; the `removeConnection Node 13a → Node 16` op MUST surgically target only the Node-16-destined edge, leaving BQ ghl_matched fanout intact.

2. **All outbound edges from Node 15 "Slack Unmatched Alert"** — confirm if Node 15 fires any ledger-fanout edge (e.g., Build ghl_matched-equivalent for unmatched meetings). If yes, `removeConnection Node 15 → Node 16` must not touch that.

3. **All inbound edges to Node 16 "OpenAI Embedding"** — confirm only Node 13a + Node 15 feed it. If any other node also feeds Node 16, either route it through the new IF or leave it unchanged (document decision).

4. **Node 12's input/output cardinality** (R1-M1) — read Node 12's current jsCode. Confirm whether it's aggregate (N-in → 1-out) or per-item (N-in → N-out). The `calendarEventId` preservation strategy depends on this. If aggregate, `items[0].json.calendarEventId` is OK (all N items share one event.id). If per-item, must `map` over items to preserve per-recording.

5. **`sbCategory` field provenance** (R1-C2 per §4.7.1) — trace where `sbCategory` enters Node 12b's item shape. If not present at IF node's fire-time, this entire Phase 2 scope expands.

**Gate**: if items 1-5 can't all be definitively resolved in R3, DO NOT apply. Push apply to next session with the missing data resolved.

### 5.1 Pre-Flight: WF-BQ-Audit-Insert VALID_TABLES (R1-M3 fix)

**Sequenced BEFORE the WF-11 atomic apply.** Read current jsCode of WF-BQ-Audit-Insert (`bRGv8KZdBkSccllp`) Mint Token + Prepare Body node. Locate the `VALID_TABLES` array.

- If `pending_classification` is already in the array → NO-OP. Proceed to WF-11 apply.
- If MISSING → issue a separate single-op atomic update against `bRGv8KZdBkSccllp`: `patchNodeField` on `parameters.jsCode` adding `'pending_classification'` to `VALID_TABLES`. Verify via `n8n_get_workflow` the update landed. Only then proceed to WF-11 apply.

**Failure mode if skipped**: Insert Pending (EW) call hits the validation check in WF-BQ-Audit-Insert's Mint node, throws `invalid tableName "pending_classification"`, EW returns error, meeting is NEITHER embedded NOR quarantined — data lost for that meeting until reconciliation sweep (which doesn't exist yet). This is the single highest-consequence pre-flight check.

### 5.2 WF-11 Atomic Apply Operation List

~15 operations in a single `n8n_update_partial_workflow` call against `IVkTrwmXcpuGDu6J`:

| # | Op | Target |
|---|----|--------|
| 1 | `patchNodeField` | Node 4 `parameters.jsCode` — add `calendarEventId: event.id` |
| 2 | `patchNodeField` | Node 6 `parameters.jsCode` — preserve `calendarEventId` |
| 3 | `patchNodeField` | Node 8 `parameters.jsCode` — propagate `calendarEventId` per-recording |
| 4 | `patchNodeField` | Node 12 `parameters.jsCode` — add `calendarEventId` as peer to `pathZFlags` |
| 5 | `patchNodeField` | `BQ: Build discovered Row` — explicit `sb_category: null` fallback |
| 6 | `addNode` | `BQ: Has sb_category?` IF node |
| 7 | `addNode` | `BQ: Build Pending Row` Code node |
| 8 | `addNode` | `BQ: Insert Pending (EW)` Execute Workflow node |
| 9 | `removeConnection` | Node 13a → Node 16 |
| 10 | `removeConnection` | Node 15 → Node 16 |
| 11 | `addConnection` | Node 13a → `BQ: Has sb_category?` |
| 12 | `addConnection` | Node 15 → `BQ: Has sb_category?` |
| 13 | `addConnection` | `BQ: Has sb_category?` TRUE → Node 16 |
| 14 | `addConnection` | `BQ: Has sb_category?` FALSE → `BQ: Build Pending Row` |
| 15 | `addConnection` | `BQ: Build Pending Row` → `BQ: Insert Pending (EW)` |
| 16 | `addConnection` | `BQ: Insert Pending (EW)` error → `BQ: Audit Write Failure Alert` |

(Op count 16 vs 15 estimate — slight growth; `validateOnly: true` dry-run will finalize.)

**Plus potentially 1 more** if `WF-BQ-Audit-Insert` VALID_TABLES array needs updating (verify — may already include `pending_classification`).

---

## 6. R1 / R2 / R3 Review Plan

### 6.1 R1 — Subagent Code Review (pre-apply)

Spawn a fresh-eyes reviewer agent on this pre-spec + actual jsCode patches. Check:
- Correctness of calendarEventId propagation through 4 existing nodes
- Compatibility with Path Z (IF: Teams Organized?, Bypass-Copy, Node 12 pathZFlags)
- IF pre-embedding branch logic correctness (does `sbCategory` truthy check exclude all quarantine cases?)
- Build Pending Row jsCode correctness (retry_at calculation, insertId uniqueness, null handling)
- Error path design (EW error → shared alert)

### 6.2 R2 — Codex Co-Validate (pre-apply)

Run `/co-validate` on this pre-spec. Codex as staff-engineer second opinion. Target findings: critical flaws, significant simplifications, alternative approaches.

### 6.3 R3 — Concrete MCP Payload Review (at apply time)

After Apr 27 sign-off, read live WF-11 jsCode for Nodes 4, 6, 8, 12. Finalize the exact `find/replace` patches for each `patchNodeField` op. Spawn subagent reviewer on the concrete MCP payload before `validateOnly: false` apply.

R3 Pre-Apply Checklist (to expand once jsCode is concrete):
1. `validateOnly: true` returns `valid: true, operationsToApply: N`
2. Each `patchNodeField` `find` string is unique in the target jsCode (grep before apply)
3. Each new node's position avoids existing node overlaps
4. EW error output wired to shared alert (not left dangling)
5. IF node condition expression tested with sample inputs

### 6.4 Privacy / Compliance Review (R7) — REQUIRED (R1-m2 fix)

Original claim that R7 was "not required" was WRONG. `pending_classification` is a NEW storage surface containing PII fields (`organizer_email`, `meeting_title`) even though the data is also in `conference_ledger`. A new table creates:

- **New DSAR cascade scope**: any DSAR erasure query must now cover `pending_classification` alongside `conference_ledger` + Pinecone + Drive per §5 of the Art. 17 runbook
- **Retention policy gap**: the schema has no explicit TTL yet; rows with `resolved=false` can sit indefinitely pending reconciliation sweep
- **Error-path PII exposure**: `BQ: Audit Write Failure Alert` may log `organizer_email` + `meeting_title` if `onError` paths aren't sanitized

R7 subagent (`privacy-compliance-checker`) MUST be invoked before apply. Target findings:
1. Add `pending_classification` to DSAR erasure query in `active/verification/art_17_erasure_test_runbook.md` Step 4
2. Define retention TTL (recommendation: 7 days post-`resolved=true`; or 90 days absolute for unresolved rows pending sweep)
3. Verify Build Pending Row jsCode doesn't log sensitive fields in throw messages (current draft: `throw new Error('Build Pending Row: organizerEmail missing')` — the error includes the field NAME but not the value, which is safe)

---

## 7. Verification Post-Apply

### 7.1 Smoke Test (Synthetic, NON-destructive — R1-M5 fix)

**Per Task Board P2-VER-SMOKE**, the test must use a synthetic injection, NOT disable WF-12 on a real meeting (which would leave the real meeting stuck in quarantine until a sweep ships — data-loss-adjacent per R1-M5).

Injection options (pick the safest applicable):

- **Option 1 — `n8n_test_workflow` with mocked payload**: trigger WF-11 via manual test injection with a crafted Node 12b output (`sbCategory: null` explicitly). Requires WF-11 to have a manual-trigger surface OR a test harness workflow that calls WF-11 with the mocked input. If not available, go to Option 2.
- **Option 2 — Dedicated test workflow that replays a real execution with `sbCategory` forced null**: use `n8n_executions` to retrieve a prior real execution's input data; clone it; mutate the Node 12b output to set `sbCategory: null`; retry via n8n's `Retry execution with modified data` (if n8n Cloud Pro tier supports this — verify).
- **Option 3 — Temporary debug node in WF-11 upstream of the IF**: insert a Code node that force-overrides `sbCategory` to null for a single poll, then remove immediately. Applied + reverted in the same session. ~2 additional MCP ops.

Expected outcome (any option):
- 1 `pending_classification` row in BQ (with `retry_count=0`, `resolved=false`, `retry_at` = now+15min)
- 0 `embedded` row for that specific synthetic meeting (quarantined before Node 16)
- 0 Pinecone record for that specific synthetic meeting (no embedding fired)

**What NOT to do**: do NOT disable WF-12's tagging pass for any real meeting. The original runbook language ("temporarily disabling WF-12") is incorrect under the current architecture where the reconciliation sweep is deferred — a disabled-WF-12 real meeting will sit in quarantine indefinitely.

**Cleanup**: whichever option runs, remove the synthetic row afterward via DML DELETE on `pending_classification` WHERE `insertId LIKE 'synthetic%'` or equivalent marker.

### 7.2 Golden Test (Real Meeting)

Per Task Board P2-VER-GOLDEN: observe the next real happy-path meeting (with `sb_category` set). Expected outcome:
- 5 `conference_ledger` rows: `discovered → recording_fetched → drive_copied → ghl_matched → embedded`
- 1 Pinecone record in `caio-pending-review`
- IF TRUE branch taken (path unchanged from Phase 1)

### 7.3 First-Real-Quarantine Test

When a real meeting surfaces with `sb_category=null` (per gate P2-GATE-03):
- 1 `pending_classification` row written
- Reconciliation sweep (separate plan) eventually retries OR fail-closes after 45 min
- Final state: `resolved=true, resolution={'classified' | 'timeout_failclosed' | 'manual_override'}`

### 7.4 Rollback Plan

Scenario A (IF node logic wrong, all meetings quarantined incorrectly):
- Single `patchNodeField` on `BQ: Has sb_category?` IF → always TRUE — disables the quarantine branch, restores pre-Phase-2 behavior
- Effort: 1 MCP op, <1 min

Scenario B (calendarEventId propagation breaks downstream):
- Revert 4 `patchNodeField` ops via `find/replace` swap-back
- Effort: 4 MCP ops, <5 min
- Preserve: the IF + new pending-row nodes can stay (just unused if IF always TRUE)

Scenario C (full undo):
- ~15-16 ops in reverse: removeNode × 3, removeConnection × 4, addConnection × 2 (restore Node 13a/15 → Node 16), patchNodeField × 5 swap-back
- Effort: one atomic call, ~2 min
- **R1-M4 fix**: the full rollback payload MUST be pre-drafted as a concrete MCP JSON payload at R3 time (after the apply payload is finalized) and stored at `reports/phase-2-rollback-payload.json` (parallel to `reports/path-z-atomic-payload.json` pattern). Do NOT rely on runtime swap-back construction — string-match drift between apply and rollback windows can silently partial-fail. §7.4.1 below is the placeholder for the concrete payload once drafted.

### 7.4.1 Concrete Rollback Payload (DRAFT AT R3 TIME)

Placeholder — to be filled with the exact JSON MCP payload after R3 constructs the apply payload. Must be stored as a standalone JSON file in `reports/` and loaded via `n8n_update_partial_workflow` with `validateOnly: true` before the apply to confirm it's reversible-ready.

Pattern (fill in at R3):

```json
{
  "id": "IVkTrwmXcpuGDu6J",
  "operations": [
    {"type": "removeNode", "nodeName": "BQ: Has sb_category?"},
    {"type": "removeNode", "nodeName": "BQ: Build Pending Row"},
    {"type": "removeNode", "nodeName": "BQ: Insert Pending (EW)"},
    {"type": "addConnection", "source": "Node 13a - Mark Processed (matched)", "target": "Node 16 - OpenAI Embedding"},
    {"type": "addConnection", "source": "Node 15 - Slack Unmatched Alert", "target": "Node 16 - OpenAI Embedding"},
    {"type": "patchNodeField", "nodeName": "Node 4 - Filter Meet Events", "fieldPath": "parameters.jsCode", "patches": [{"find": "<post-P2-PROP-01 string>", "replace": "<pre-P2-PROP-01 string>"}]},
    {"type": "patchNodeField", "nodeName": "Node 6 - Get Recordings", "fieldPath": "parameters.jsCode", "patches": [{"find": "<post-P2-PROP-02 string>", "replace": "<pre-P2-PROP-02 string>"}]},
    {"type": "patchNodeField", "nodeName": "Node 8 - Build Items + Drive Token", "fieldPath": "parameters.jsCode", "patches": [{"find": "<post-P2-PROP-03 string>", "replace": "<pre-P2-PROP-03 string>"}]},
    {"type": "patchNodeField", "nodeName": "Node 12 - Aggregate GHL Match", "fieldPath": "parameters.jsCode", "patches": [{"find": "<post-P2-PROP-04 string>", "replace": "<pre-P2-PROP-04 string>"}]}
  ]
}
```

---

## 8. SOP Deviation #5 Language (Pre-Drafted)

**Deviation #5 (pending apply date, expected 2026-04-27 or later)**: Modifying 4 existing production WF-11 nodes (Node 4, 6, 8, 12) + adding 3 new nodes + 1 IF + rewire during Phase B/C transition. Compensating controls:

(a) R1 subagent code review complete (pending)
(b) R2 Codex co-validate complete (pending)
(c) R3 pre-apply MCP payload review complete (pending)
(d) `validateOnly: true` dry-run passes
(e) Apr 27 Phase 1 sign-off completed per FirstData runbook (≥4/4 YES on Q1-Q4)
(f) ≥1 real `sb_category=null` meeting observed before apply (proves retry queue has actual use)
(g) Rollback Scenario A (single-op IF-always-TRUE) pre-drafted; Scenario C (full undo) pre-drafted
(h) Smoke test with synthetic `sb_category=null` meeting passes post-apply
(i) Golden test with next real happy-path meeting passes post-apply

**Residual risks accepted**:
(i) Reconciliation sweep not yet built — quarantined meetings sit in `pending_classification` table until sweep ships OR manual intervention
(ii) `sb_reclassify_pending` flag not yet implemented in WF-11 — fail-closed ingestion path is sweep-only
(iii) First-meeting monitoring required — Phase 2 changes the golden-path embedded count from 1:1 (all meetings embed) to conditional (meetings with `sb_category` embed; meetings without quarantine)

---

## 9. Files Referenced

| File | Purpose | Touched by apply? |
|------|---------|-------------------|
| `reports/provide-clarity-what-s-the-splendid-journal.md` §28/§29 | Parent plan + A1 entry point | Updated during review |
| `reports/indexed-spinning-steele.md` §v1.5.3 appendix | Source Phase 2 spec (logical design) | No |
| `docs/SingleBrain_BigQuery_Schema_Step17.md` | `pending_classification` schema reference | No |
| `docs/SingleBrain_Task_Board.md` §"Phase 2 Atomic Change Readiness" | Checklist source | No (may update completion marks) |
| `docs/SingleBrain_FirstData_Validation_Runbook.md` | Post-monitoring sign-off gate | No |
| `docs/SingleBrain_SOP_Deviations.md` | Deviation #5 append site | Yes at apply time |
| WF-11 (`IVkTrwmXcpuGDu6J`) | Target workflow | Yes — 4 existing-node edits + 3 new nodes + rewire |
| WF-BQ-Audit-Insert (`bRGv8KZdBkSccllp`) | EW called by Insert Pending | Possibly — if VALID_TABLES needs update |

---

## 10. Open Questions (to resolve at apply time)

| # | Question | Resolution path |
|---|----------|-----------------|
| Q1 | Does WF-BQ-Audit-Insert's VALID_TABLES already include `pending_classification`? | §5.1 pre-flight read; separate atomic update if missing |
| Q2 | Exact find/replace patterns for Node 4/6/8/12 jsCode patches | Read live jsCode at apply time via `n8n_get_workflow` mode=full |
| Q3 | Position coordinates for new IF + Build Pending Row + Insert Pending EW nodes | Compute from adjacent Node 13a/15/16 positions to avoid overlap |
| Q4 | Does the `onError` handler for Insert Pending EW already route to the existing `BQ: Audit Write Failure Alert`, or does it need a new alert instance? | Inspect existing EW error wiring pattern in other `BQ: Insert * (EW)` nodes |
| Q5 (R1-m3) | Do GHL-unmatched meetings carry `sbCategory`? If Node 15's items don't have the field, the IF on UNMATCHED branch silently quarantines all unmatched meetings | Trace sbCategory through Node 11c / 12 on the unmatched path; confirm behavior |
| Q6 (R1-m3) | Does Phase 1 currently fire any ledger row from Node 15? If yes, rewiring Node 15 → IF might orphan that fanout | Audit Phase 1's 6 fanout edges; verify Node 15's full out-edge set |
| Q7 (R1-m3) | Retention / TTL policy for `pending_classification` rows | Add to R7 privacy review scope; recommendation: 7 days post-resolved OR 90 days absolute for unresolved |
| Q8 (R1-M2) | Does Node 4 emit `meetingDate` from `event.start.dateTime` only, or does it handle all-day events (`event.start.date`)? | Read Node 4 jsCode; patch P2-PROP-01 to include `\|\| event.start.date` fallback if not already handled |

---

## 11. Cost + Risk Profile

**Cost**: ~4 hours at apply time (read live jsCode + finalize patches + R3 review + atomic apply + post-apply verification + smoke + golden tests). Spread over half a day on Apr 27 or Apr 28.

**Risk**: MEDIUM.
- Touching 4 existing production nodes is the largest blast-radius modification since the Path Z ship. Compensated by: pre-spec R1/R2/R3 review gauntlet, conservative additive edits (calendarEventId is a new field, doesn't mutate existing behavior), Rollback Scenario A provides <1-min single-op undo if IF logic is wrong.
- **Biggest risk**: an existing-node jsCode edit unintentionally breaking Path Z flag preservation at Node 12. Mitigation: R3 pre-apply checklist item explicitly tests Node 12 post-patch via dry-run with synthetic Path Z bypass input.

**Value**: HIGH. Closes the G3 fail-closed reclassification loop — the last major Phase 1 feature gap.

---

## 12. Change Log

- 2026-04-25 (draft): Pre-spec drafted.
- 2026-04-25 (R1-applied): R1 subagent review complete; 2 critical + 6 major + 3 minor + 1 simplification findings applied to spec:
  - §4.7 condition hardened to non-empty-string check (R1-C2)
  - §4.7.1 NEW — sbCategory field provenance audit required at R3 (R1-C2)
  - §5.0 NEW — Pre-apply topology read gate (R1-C1)
  - §5.1 NEW — WF-BQ-Audit-Insert VALID_TABLES pre-flight sequenced separately (R1-M3)
  - §4.5 P2-LEDGER-01 DROPPED as ornamental (R1-M6 + simplification)
  - §4.6 insertId changed to deterministic (R1-m1)
  - §6.4 R7 privacy review now REQUIRED (R1-m2)
  - §7.1 smoke test redesigned to NON-destructive synthetic injection (R1-M5)
  - §7.4.1 NEW — rollback payload requirement as concrete JSON, not prose (R1-M4)
  - §10 Q5/Q6/Q7/Q8 ADDED (R1-m3 + R1-M2)
  - Op count revised: ~15 ops (was ~16) after dropping P2-LEDGER-01
- R2 Codex co-validate: DEFERRED to Apr 26 session (budget).
- R3 pre-apply review: SCHEDULED for Apr 27 (or apply day).

---

*End of Phase 2 pre-spec. On Apr 27 sign-off, resume here with R3 live-jsCode reads + final MCP payload construction.*
