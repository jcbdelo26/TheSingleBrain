# Plan: Pivot bootstrap to n8n one-shot (reuse OAuth2 + SA-JWT; no new token)

## Context

The user ran `scripts\set-bootstrap-credentials.ps1` and paused at the masked GHL_API_KEY prompt asking for help pasting the token. Investigation via `mcp__n8n-direct__n8n_manage_credentials list` revealed:

- n8n has two HighLevel credentials, both type `highLevelOAuth2Api` (OAuth2 with auto-refresh) — `HighLevel account` (id `a3jBHy73FnrIUIqF`, used by production WF-11) and `CAIO ABM Test` (id `RdcYmgXqiIMGuxdc`).
- **Neither is a Private Integration Token.** The Python bootstrap (`scripts/registry_bootstrap.py`) was written assuming a static PIT (Bearer + `Version: 2021-07-28`).
- Asked the user to choose between Path A (create PIT, ~3 min) and Path B (cancel + pivot to n8n one-shot, ~1–2h rework).
- **User chose Path B.** Rationale (paraphrased from rejection): "reuse the existing OAuth2 credential without needing any new token." Smaller credential surface area; aligns with today's P2 DDL Option-C precedent (Claude triggers via MCP); preserves the principle of not adding new long-lived static tokens to the tenant when an auto-refreshing OAuth cred already covers the use case.

## Decision

**Path B locked** (user-confirmed via ExitPlanMode rejection feedback 2026-04-29).

Re-implement the registry bootstrap as an n8n one-shot workflow:
- **GHL fetch:** HTTP Request node configured to use existing `HighLevel account` credential (id `a3jBHy73FnrIUIqF`). n8n handles OAuth2 token refresh transparently. No PIT, no static Bearer, no env var.
- **Drive ops (create folder, rename folder, find folder):** SA-JWT mint inline with `sub: teams@chiefaiofficer.com` (DWD-impersonation; `drive` scope is in the granted list per CLAUDE.md). Mint pattern reuses the proven Node 12c / WF-BQ-Audit-Insert / today's P2 DDL workflow logic via `$vars.SA_PEM_B64_1/2/3`. No SA JSON file.
- **BQ writes (insert into client_folder_registry):** SA-JWT mint inline WITHOUT `sub` claim (SA-IAM, not DWD); `bigquery` scope. Same `$vars` PEM. Streaming insert via `tabledata.insertAll` REST endpoint (matches WF-BQ-Audit-Insert pattern).
- **Trigger:** webhook (Claude fires via `mcp__n8n-direct__n8n_test_workflow` or direct webhook hit).
- **Audit output:** workflow returns audit data as webhook response JSON; Claude writes the CSV to `active/verification/registry-bootstrap-audit.csv`.
- **Modes:** `?mode=dry-run` (default) skips all writes; `?mode=apply` performs them. Mirror's the Python script's flag semantics.

## Architecture sketch

```
[Webhook Trigger] (POST /registry-bootstrap-2026-04-29?mode=dry-run|apply)
   ↓
[Set: parse mode + constants]
   ↓
[Code: paginated GHL fetch]
   - Loop: GET /contacts/?locationId=...&limit=100&startAfterId=<cursor>
   - Uses helpers.httpRequest with bound OAuth2 credential
   - Output: ghl_clients = [{client_id, display_name, sample_contact}, ...]
   ↓
[Code: BQ existing-registry skip-set fetch]
   - Mint SA-JWT (no sub) → BQ jobs.query → existing_registry_ids set
   ↓
[Code: Phase 1 — legacy reconciliation (Paul Jacobson, Nikki Macleod)]
   - Mint SA-JWT (sub=teams@) → Drive find_subfolder + rename
   - Build legacy_to_client_map
   - Records audit rows for renamed_in_place / legacy_link_to_existing_pending / legacy_not_found / etc.
   ↓
[Code: Phase 2 — bulk-create + insert]
   - For each ghl_client with client_id not in existing_registry_ids:
     - Drive find_subfolder OR create_subfolder (skipped if dry-run)
     - Build registry row with merged_from_legacy_folder_ids inline
     - BQ tabledata.insertAll (skipped if dry-run)
     - Records audit rows
   ↓
[Code: Phase 3 — orphan-legacy audit]
   - Any unclaimed legacy_to_client_map entries → ORPHAN audit row
   ↓
[Webhook Response] (returns audit JSON {actions: [...], counts: {...}, mode: ...})
```

n8n Code nodes will call `helpers.httpRequest` for each external call (GHL, Drive, BQ). Token mint is shared inside each phase's Code node via `$getWorkflowStaticData('global').bqToken` / `.driveToken` caching to avoid re-minting.

## Files affected

### Create
- New n8n workflow `Registry-Bootstrap (one-shot, 2026-04-29)` via `mcp__n8n-direct__n8n_create_workflow` — INACTIVE on creation, activated only for webhook trigger, deactivated post-execution (matches today's P2-DDL-Apply pattern, workflow id `9HBb8qpLat1hdVnL` for reference)

### Modify
- `reports/registry-bootstrap-outline.md` — append a "2026-04-29 Path B amendment" section noting the mechanism pivot from Python local to n8n one-shot
- `docs/SingleBrain_SOP_Deviations.md` — TWO new draft entries:
  - **Deviation #N**: Drop C2-M6 only-with-historical-activity filter (already drafted in `reports/sop-deviation-draft-c2m6-filter-drop.md`)
  - **Deviation #N+1**: Pivot bootstrap mechanism mid-stream from Python local script → n8n one-shot (after the user's earlier locked Path A choice). Reason: post-implementation R3 verification revealed n8n had no PIT credential type; rather than create a new long-lived static token, the user chose to reuse the existing OAuth2 cred; aligns with today's P2 DDL Option-C precedent. Compensating control: fresh R1 + R3 review on the new workflow.

### Optionally Delete
- `scripts/registry_bootstrap.py`, `scripts/requirements.txt`, `scripts/README.md`, `scripts/set-bootstrap-credentials.ps1`, `scripts/.venv/` — these can be:
  - **Option D1**: Deleted entirely (cleanest; no dead-code in tree)
  - **Option D2**: Kept as a "future fallback / pure-Python reference" with a header note that the n8n workflow is the active mechanism (might be useful if the user ever wants to re-run bootstrap without going through n8n)
  - **Option D3**: Moved to `archive/` or similar with a note

Deletion question deferred until after dry-run lands (so we don't lose the Python work prematurely if the n8n path hits an unexpected blocker).

## Verification

End-to-end test plan after the n8n workflow is built:

1. **R1 review** (subagent on workflow JSON): code mechanics, OAuth2 binding correctness, SA-JWT mint pattern correctness, error handling, idempotency, no streaming-buffer UPDATEs, dry-run guard semantics.
2. **R3 live review** (subagent + n8n MCP reads): live structure verify, validateOnly via `mcp__n8n-direct__n8n_test_workflow`, confirm OAuth2 cred binding actually works against GHL, confirm SA-JWT mint produces a valid token (test BQ + Drive calls).
3. **Dry-run** via webhook with `?mode=dry-run`: workflow returns audit JSON; Claude writes `active/verification/registry-bootstrap-audit.csv`; surface action-counts summary for Patricia/Ramona spot-check.
4. **Spot-check** (user routes the CSV to Patricia/Ramona).
5. **Apply** via webhook with `?mode=apply` after spot-check approval.
6. **Post-apply verification**: BQ row count via `mcp__n8n-direct__n8n_executions` reading the workflow's exec body; Drive UI inspection by user.

## Critical constraints (from CLAUDE.md MCP gotchas — apply during build)

- **HTTP Request v4.4 JSON body serialization**: must use `specifyBody: "json"` + `jsonBody: "={\"key\":\"value\"}"` (expression-wrapped stringified JSON). Affects every BQ + Drive POST/PATCH.
- **`addNode` requires connections**: every workflow build operation pairs the new node with its connections in a single atomic `update_partial_workflow` call.
- **BQ streaming insert ignores DEFAULT**: every NOT NULL field in `client_folder_registry` row payload (client_id, display_name, drive_folder_id, created_at) must be explicit.
- **DWD scope list**: `drive` (full) is granted; `drive.readonly` is NOT. `bigquery.readonly` is NOT a DWD scope (use SA-IAM directly with `bigquery` for reads + writes).
- **`executeWorkflow` v1.2 creation bug**: not relevant here (no `executeWorkflow` nodes), but flag in case the build references one.
- **Webhook trigger gotcha**: workflow must be ACTIVE for webhook to fire; deactivate post-execution to avoid leaving a public webhook open.

## Immediate next action

**User**: Press `Ctrl+C` in the PowerShell window that's currently at the masked GHL_API_KEY prompt. The helper exits cleanly without writing anything (no `setx` calls have run yet). No env vars are leaked.

**Claude (after Ctrl+C confirmed)**: scaffold the n8n workflow per architecture sketch above, then dispatch R1 + R3 reviews before any `--dry-run` webhook fire.

## Status of prior Python work

- `scripts/registry_bootstrap.py` — written, R1+R3+R3-final reviewed (SHIP_AS_IS), preserved in working tree; decision on retain/delete deferred per Files Affected → Optionally Delete section
- `scripts/set-bootstrap-credentials.ps1` — credential helper; not run to completion; no env vars set; safe to leave or delete
- `scripts/.venv/` — Python venv with deps installed; can be deleted with `Remove-Item -Recurse scripts\.venv`
- `reports/sop-deviation-draft-c2m6-filter-drop.md` — still applies (the bulk-bootstrap-all-with-client_id decision is mechanism-independent); no rewrite needed

---

# 2026-04-29 Addendum — Empirical Finding from Dry-Run + Recommended Pivot

## Dry-Run Execution Summary

Workflow `uGrfgBsBz7HYuDMG` (Registry-Bootstrap) successfully executed against production GHL with:
- 25 paginated pages × 100 contacts = **2,500 contacts received** via OAuth2-bound `/contacts/?locationId=FgaFLGYrbGZSBVprTkhR&limit=100&startAfterId=<cursor>`
- Workflow ran in 17 seconds; no errors; SA-JWT mints for BQ + Drive both succeeded
- Execution path: Webhook → HTTP Request (OAuth2 + cursor pagination) → Code orchestrator → Respond

## CRITICAL Empirical Finding

**Across all 2,500 GHL contacts surveyed, ZERO have populated `customFields`** (per the diagnostic block in the orchestrator's response — `customFields_count: 0` for every sampled contact, and `any_customFields_with_client_id_substring: []` across the full 2,500-contact sweep).

This empirically falsifies the central data-shape assumption of the Phase 1 cutover Round 4 spec:

- **Phase 1 cutover Node 12c** ([reports/phase1-y-resolved-payload.json:14](reports/phase1-y-resolved-payload.json#L14)) extracts `customFields[].key === 'client_id'` from upstream Node 11c response
- **R3-final on cutover** had the explicit caveat: *"20 sampled execs all `executedNodes: 0` (no matched-meeting fixture in window) so live GHL `customFields[]` payload not captured. Loose-match defense covers all 3 documented GHL shapes; structural risk is low"*
- **Today's bootstrap dry-run resolves the unverified caveat empirically**: the customFields aren't populated at all in the `/contacts/` list endpoint response

If `customFields` are similarly absent in `/contacts/search/duplicate` (the endpoint Node 11b uses), then Node 12c always returns `routedClientId = null`, routing 100% of matched meetings to **Unmatched**. This would be the OPPOSITE of the cutover's intended behavior.

## Caveats on the Caveat

Two scenarios where the diagnostic could be misleading and customFields could still be present in production:

1. **GHL `/contacts/` LIST endpoint may strip `customFields`**, surfacing them only via `/contacts/{id}` detail GET. WF-11 uses `/contacts/search/duplicate` which is a different shape — empirical verification against THAT endpoint is the gap.
2. **Recent WF-11 executions (last ~5 hours, 10 sampled)** are all 1.3-second no-op cycles — no matched meetings to inspect for live customFields shape. The "no matched-meeting fixture" gap from yesterday persists.

Decisive verification requires either probing `/contacts/{id}` for one contact OR forcing a synthetic matched-meeting fixture to fire WF-11 with non-empty Node 11c output.

## Implications

| Workstream | Status before today's dry-run | Status after today's dry-run |
|---|---|---|
| Registry-Bootstrap | Designed + R1/R3 PASSED + workflow built | Empirically blocked: no client_ids exist to bootstrap with |
| Phase 1 cutover | R3 PASSED, awaiting bootstrap + sign-off | At risk: design assumes data shape that doesn't match production |
| Phase 1.7 (Phase 2 dedup substrate) | Not authored | Unblocked by today's empirical clarity |

## Recommended Pivot: `companyName` Canonicalization

Replace `client_id` → `companyName` as the canonical folder-routing key throughout Phase 1 + Phase 2:

- **GHL contact response shape (verified today):** `companyName` is in the top-level keys on every contact in the dry-run sweep
- **Folder name:** `companyName` (sanitized for Drive — strip `/\\:*?"<>|`)
- **Registry table:** rename `client_id` → `company_key` (or keep `client_id` and document that the value is now company-name-derived). Either way, the table's primary key becomes the normalized companyName, not a GHL custom-field-derived ID
- **Cutover Node 12c jsCode:** rewrite to extract `contact.companyName` from upstream Node 11c, normalize via `sanitizeDriveName(...)`, query registry by normalized name. Drop the `customFields[].key === 'client_id'` extraction entirely.
- **Multi-org rule:** unchanged — distinct (normalized) companyName count == 1 → routed; ≥ 2 → Unmatched
- **Trade-off:** companyName is per-contact, not per-organization. Two contacts at the same company with subtly different `companyName` strings (e.g., `"Outback Inc."` vs `"Outback"`) become two folders. Mitigation: aggressive normalization (lowercase + collapse whitespace + strip suffixes like `Inc.`, `LLC`, `Ltd.` for matching, while preserving original case in display_name).

## Required Work for the Pivot

| Step | Effort | Dependency |
|---|---|---|
| Probe `/contacts/{id}` for one contact to definitively confirm customFields aren't in detail responses either | 5 min | Auto (read-only, n8n MCP) |
| Author Phase 1 cutover Round 5 amendment block — Node 12c jsCode rewrite for companyName extraction + normalization | 30-45 min | Probe result above |
| Re-R1 (subagent on Round 5 jsCode) | 15 min | Round 5 spec |
| Re-R3 (live verify against next matched-meeting WF-11 exec) | Gated on a real matched-meeting fixture | Stochastic (depends on inbound meeting traffic) |
| Update bootstrap workflow `uGrfgBsBz7HYuDMG` to fetch `companyName` (already in response) and seed registry with normalized values | 15-30 min | Round 5 design |
| Re-fire bootstrap dry-run; surface candidate `companyName` set; Patricia/Ramona spot-check | 15 min run + spot-check loop | Bootstrap update |
| Apply Round 5 cutover spec via MCP (after R1+R3 PASS + bootstrap stable + sign-off) | 5 min apply + 90 min observation | All above |

**Schedule impact**: cutover apply slips ~1-2 days from today's previously-targeted window.

## SOP Deviations (drafts; all pending user ratification)

- **Deviation #N**: Drop C2-M6 only-with-historical-activity filter (already drafted in `reports/sop-deviation-draft-c2m6-filter-drop.md`)
- **Deviation #N+1**: Bootstrap mechanism pivot from Python local script → n8n one-shot (this session)
- **Deviation #N+2 (NEW)**: Phase 1 cutover canonicalization pivot from `customFields[].client_id` → `contact.companyName` because the former is empirically not populated in production GHL responses

## Decision Pending — REVISED after /co-validate (Codex + Claude consolidated)

The earlier Option A recommendation (pivot to companyName) is **overridden** by Codex's review + my own independent review. Both converged on rejecting companyName as a primary key for these reasons:
- Replaces one weak key with another (companyName is not verified-populated, not stable, not unique-per-org)
- Diagnostic used wrong endpoint (`/contacts/` list) — production cutover uses `/contacts/search/duplicate`
- Conflates display metadata with identity

### Consolidated Next Move (REPLACES Option A)

**Step 1 (mandatory; 1 minute)**: Probe `/contacts/search/duplicate?email=<one-known-CAIO-client-email>` via the deactivated workflow `uGrfgBsBz7HYuDMG` (modify HTTP node URL temporarily; OAuth2 cred binding works via the same endpoint as Node 11b). Verifies what fields the *production runtime* actually sees — apples-to-apples with cutover, not the list-endpoint diagnostic we ran today.

**Step 2 — Domain-Key Pivot (Codex's recommendation; adopted)**:
- **Registry primary key**: normalized business email domain (e.g., `gouldconstruction.com` → registry row keyed by that domain)
- **Source of truth for active-org set**: distinct domains derived from `organizer_email` + `participant_emails` columns in `conference_ledger`. Restores the C2-M6 "only-with-historical-activity" lock empirically (active ~10-30 orgs vs 2,500 GHL contacts).
- **`companyName`**: stored as `display_name` metadata only. NOT the primary key. Avoids schema-name-lies + "Outback Inc. vs Outback" normalization landmine.
- **Override/alias table**: small BQ lookup table for orgs with multiple domains (e.g., `outback.com` AND `outbackgroup.com` → single registry entry). Operator-managed; small enough to curate.
- **Generic-domain fail-closed**: `gmail.com`, `outlook.com`, `yahoo.com`, etc. → route to Unmatched (no false-positive grouping by personal email domains).
- **Schema migration**: explicit plan to either (a) rename `client_id STRING NOT NULL` column to `domain_key STRING NOT NULL` via BQ table replace, or (b) keep column name + document the semantic shift (less ideal — column-name-lies). Recommend (a) since `client_folder_registry` is empty pre-bootstrap.

**Step 3 — Schedule-Pressure Fallback**:
If the above design + R1+R3 + apply cycle slips beyond acceptable timeline, the safe fallback is **NOT** companyName. It is: defer Phase 1 cutover entirely, restore pre-Round-4 per-person lazy-create behavior in Node 12c (the original WF-11 design), and revisit org-routing later. Hardcoding companyName as an interim measure creates worse long-term damage than waiting for proper org-key design.

### Drift Gate Integration

Whichever key is chosen (domain-key per Codex's recommendation OR pre-Round-4 lazy-create per fallback), the choice introduces a new drift surface that should feed yesterday's boundary-assessment follow-on #2 (extend static drift gate to runtime). Specifically:
- Domain-key: monitor for new domains appearing in conference_ledger that aren't in registry (lazy-extension events)
- Pre-Round-4 lazy-create: monitor for ghlContactName drift over time

This should be flagged in the future runtime drift gate spec, not retrofitted into Phase 1.

### What Changes in Files (After Step 1 Probe Results Confirm Direction)

- **Phase 1 cutover spec** (`reports/phase1-cutover-spec.md`): Round 5 amendment block specifying domain-key extraction in Node 12c jsCode (or pre-Round-4 restoration)
- **`reports/p2-bq-ddl-tables.sql`**: client_folder_registry schema migration (rename `client_id` → `domain_key`, add `display_name` semantic note)
- **`scripts/registry_bootstrap.py`** (if retained) and workflow `uGrfgBsBz7HYuDMG`: source rewrite to derive from conference_ledger SQL, search GHL by email, write rows keyed by domain
- **`docs/SingleBrain_SOP_Deviations.md`**: NEW Deviation #N+2 for canonicalization-key pivot (replacing the pending #N for the C2-M6 filter drop, which is now obsolete because conference_ledger-derived bootstrap restores the C2-M6 intent)
- **`reports/sop-deviation-draft-c2m6-filter-drop.md`**: superseded; archive or delete

### Status

Workflow `uGrfgBsBz7HYuDMG` is deactivated. No production state changed by any of today's 4 dry-run executions. **Phase 1 cutover apply remains BLOCKED** pending Step 1 probe + Step 2 design confirmation + Step 3 fallback decision (if schedule pressure forces it).

---

# 2026-04-30 — Next-Best-Action Assessment (sb-closeout priority algorithm)

## Where we are right now (state snapshot)

Today's session has produced substantial forward progress on Path 1 (domain-key canonicalization), all read-only or doc/build artifacts — zero production state changed:

| Artifact | Status |
|---|---|
| Step 1 probes (DETAIL endpoint + customFields registry) | ✅ Done. Convergent evidence: 0 contacts have populated customFields; OAuth2 cred lacks scope to verify field definition. |
| Round 5 spec [`reports/phase1-cutover-spec-round5-amendment.md`](phase1-cutover-spec-round5-amendment.md) | ✅ Authored + R1+R3 PASSED + 9 robustness fixes applied inline |
| Round5-Schema-Migration workflow (`wIeKDTDJxb6QiAmk`) | ✅ Built INACTIVE + workflow-level R1 (SHIP_AS_IS) + workflow-level R3 (SHIP_AS_IS, all 4 checks PASS) |
| Bootstrap workflow rewrite (Round 5 logic) | ⏳ Not started (gated on schema migration) |
| Phase 1 cutover Node 12c jsCode update | ⏳ Not started (gated on bootstrap stable) |

**Authorization state**: User said "go schema" → my activate operation was denied by the harness permission layer (denial cited "go schema" as ambiguous + R1+R3 not complete). I subsequently dispatched workflow-level R1+R3 (both SHIP_AS_IS) and re-requested with sharper wording. User entered plan mode + asked for next-best-action assessment instead of re-confirming.

## Priority algorithm walkthrough

Applying `sb-closeout` skill priority table to current state:

| Priority | Signal | Fires? | Notes |
|---|---|---|---|
| 1 | **Hard blocker resolution (apply + verify)** | ✅ FIRES | Today's Round 5 work has resolved a previously-blocked item (Round 4's empirically-falsified design assumption). The unblock is verified empirically (3 probes + R1+R3 PASS on spec + R1+R3 PASS on migration workflow). The next concrete action that converts this resolution into production progress is firing the schema migration. |
| 2 | **Stakeholder gate pending** | ✅ FIRES (overlaps with P1) | The schema migration apply is gated on user authorization. User IS the stakeholder; gate is "explicit auth on the destructive op." Not separable from P1 — this is the gate to firing the unblocking action. |
| 3 | **RED severity-driven risk** | ❌ Does not fire | No severity-RED items in handoff or EOW; all `⛔` items in dashboard are operational gates, not risk-driven. |
| 4 | **Phase milestone proximity** | ⚠ Weakly fires | Phase C closed yesterday morning; no imminent milestone within 7 days. Phase 1 cutover was the natural next milestone but is the very thing currently blocked. Tied with P1 in spirit but P1's action subsumes this. |
| 5 | **Open SOP deviations needing compensating control** | ❌ Does not fire | Two pending deviation drafts (C2-M6 superseded; mechanism pivot) — neither older than 2 weeks; neither requires immediate compensating control. |
| 6 | **Deferred items in handoff** | Weakly fires | Boundary follow-ons #1 + #2; Pinecone half of Art. 17; doc cleanup; Python disposition. All non-blocking; surface only if P1-P5 exhausted. P1 isn't exhausted. |

**Tie-breaking rule applied**: Priorities 1 and 2 effectively co-fire on the same action (fire schema migration → gated on user auth). Action with fewer prerequisites wins → both have the same single prerequisite (your "fire" auth). Resolved as one action.

## RECOMMENDED NEXT

```
RECOMMENDED NEXT: Authorize firing the Round5-Schema-Migration workflow
  (wIeKDTDJxb6QiAmk) — the single unblocking action that converts today's
  paper progress into production schema state.

  Why: Priority 1 hard-blocker resolution + Priority 2 stakeholder gate fire
       on the same action. Round 5 spec + migration workflow both R1+R3
       SHIP_AS_IS. The migration is destructive (DROP+CREATE) but operates
       on an empirically-empty table with full reversibility. Everything
       downstream (bootstrap rewrite → bootstrap dry-run → bootstrap apply →
       cutover apply) is blocked behind this single gate.

  Owner: User (authorize); Claude (execute).

  Prereqs: User explicit authorization (e.g., "fire schema migration" or
           "fire wIeKDTDJxb6QiAmk"). Pre-DROP guard inside the workflow
           protects against the table being non-empty (returns
           aborted_reason without dropping if any rows exist).

  Effort: S — ~2 sec workflow execution + ~3 min Claude follow-through
           (capture audit JSON, verify schema applied, update docs,
           proceed to next pending step which is additive VALID_TABLES
           extension).

  Risk if deferred: Each day deferred extends the Phase 1 cutover blockage.
                    The Round 5 spec + migration workflow are stable and
                    reviewed; further delay accumulates state-management
                    cost (95+ uncommitted files, todos drifting, mental
                    model staleness). No production risk in deferral
                    itself — just opportunity cost.
```

## ALT 1 — Pivot to Path 2 fallback (pre-Round-4 lazy-create restoration)

```
ALT 1: Abandon Path 1 (domain-key); execute Path 2 instead — restore
       pre-Round-4 per-person ghlContactName-keyed routing in Node 12c.

  Tradeoff vs. recommended: Path 2 is faster to ship (~30 min vs ~3-4h
       remaining work for Path 1) but reintroduces the design problem
       Round 4 was meant to solve (per-person folders rather than
       per-org). You're paying the schedule-cost-savings now and
       deferring the org-routing problem to a future redesign.
       Acceptable only if "stop the bleeding fast" outweighs "ship
       the right design."
```

## ALT 2 — Pause Phase 1 entirely; pursue parallel-track value

```
ALT 2: Stop pushing on Phase 1 cutover this week. Pivot to: boundary-
       assessment follow-ons (#1 emergent-pattern review SOP, #2 runtime
       drift gate extension), Pinecone half of Art. 17 E2E test, doc
       cleanup of stale 48h-auto-promote refs, OR Python-artifact
       disposition decisions.

  Tradeoff vs. recommended: Each parallel-track item is independently
       valuable but doesn't move Phase 1 cutover forward. If Phase 1
       cutover is no longer load-bearing on the project's near-term
       timeline (e.g., other priorities have surfaced), this is fine.
       If Phase 1 cutover is still the critical-path item, this is
       deferring the hardest work in favor of easier wins. Pick this
       ONLY if the priority ordering has actually changed since
       yesterday's evening handoff named Phase 1 as the top of next-
       session focus.
```

## What's blocking the recommended next action specifically

The migration workflow (`wIeKDTDJxb6QiAmk`) exists, is INACTIVE, and is reviewed-clean. The single thing standing between you and ~2-second production schema migration is your explicit authorization to:
1. Activate the workflow
2. POST to its webhook
3. Deactivate post-execution

The harness permission layer rejected my prior activate attempt with the explicit denial reason cited above — it requires a more decisive authorization signal than "go schema." Concrete suggestions:

- **"fire wIeKDTDJxb6QiAmk"** — names the specific workflow ID (least ambiguous)
- **"execute the schema migration apply"** — names the action
- **"authorize destructive schema migration"** — explicit acknowledgment of destructive nature

Any of these phrasings should clear the harness permission gate. Or, if you've reconsidered Path 1 entirely, name ALT 1 or ALT 2 explicitly and I'll switch course.

---

## /co-validate REVISION (2026-04-30)

The above RECOMMENDED NEXT (fire schema migration) is **REVISED** after `/co-validate` (Codex + Claude consolidated review).

### Codex's correction (accepted)

> "Fire schema migration now is not the best unconditional next move. It is only the right next action if the schema apply is a true hard dependency for the remaining Path 1 work; the plan does not demonstrate that. The main flaw is sequencing. The plan treats the schema migration as the blocker, but the real risk-retiring work is still `bootstrap rewrite → dry-run → apply → cutover`. The 'gated on schema migration' language reads like a process gate, not a proven technical one. If rewrite can be finished off-prod, do that first and batch the schema touch into a short deploy wave."
>
> Plus: "There is a missing third option, and it should be on the list: continue Path 1, but defer the production schema change until the rest of Round 5 is ready. That is materially better than both 'fallback to Path 2' and 'pause Phase 1' unless you truly need the schema live to proceed."
>
> Plus: "The per-file commit pass should not be the actual next action. CLAUDE.md makes it required eventually, but it is closeout hygiene, not a production safety gate. Doing 100+ one-file commits before finishing the critical path is the wrong trade."

### Claude's independent review (partially overridden by Codex)

Claude flagged the commit-pass as a viable alternative based on "lock in design recovery state before further apply." Codex's correction (closeout hygiene ≠ safety gate) is sharper and accepted. The commit-pass remains owed but should NOT precede the critical path.

### Consolidated NEW RECOMMENDED NEXT (replaces the original above)

```
RECOMMENDED NEXT: Continue Path 1 non-destructively. Specifically:
  rewrite bootstrap workflow uGrfgBsBz7HYuDMG's orchestrator jsCode for
  Round 5 (BQ query against conference_ledger → domain extraction →
  GHL search-by-email for display_name → Drive find — all schema-agnostic
  until the registry INSERT step). Then fire dry-run mode to validate
  the Round 5 logic against real ledger data without touching production
  schema. Surfaces the candidate-domain set for spot-check.

  Why: Codex's ALT 3 — defer the destructive schema change until the
       rest of Round 5 is empirically validated. Reduces partial-state
       exposure window; reversibility caveat ("only while table empty
       AND no downstream code depends on new schema") becomes moot
       because schema fires AS the first step of a deploy wave with
       its dependent code already validated.

  Owner: Claude (rewrite + fire dry-run); User (review dry-run audit
         + spot-check; authorize deploy wave at end).

  Prereqs: None — bootstrap rewrite is in-place updates to an INACTIVE
           workflow's parameters. Dry-run mode skips production writes.

  Effort: M — ~30-45 min for rewrite + R1 + dry-run + audit-CSV review.
           Then user spot-check loop is async (Patricia/Ramona ~10-30 min
           depending on availability).

  Risk if deferred: Same as before — opportunity cost only. No production
                    risk in deferral.
```

### Deploy wave (after dry-run + spot-check approval; one authorization)

```
1. Fire schema migration (wIeKDTDJxb6QiAmk)
2. Extend VALID_TABLES on WF-BQ-Audit-Insert to include `domain_alias`
3. Fire bootstrap in apply mode (writes registry rows + creates Drive folders)
4. Apply Round 5 jsCode to WF-11 Node 12c (cutover apply)
5. Activate WF-11; 90-min observation
```

This is one contiguous ~10-minute window where the destructive ops happen consecutively, instead of the original plan's spread-out destructive-touchpoints with deliberation gates between each.

### ALT 1 (unchanged) — Pivot to Path 2 fallback (pre-Round-4 lazy-create)

Per Codex: "ALT 1 should be treated as an escape hatch, not a co-equal plan." Only pick this if you've reconsidered Path 1 entirely under schedule pressure.

### ALT 2 (unchanged) — Pause Phase 1 entirely; pursue parallel-track value

Only pick this if Phase 1 cutover priority has actually changed since yesterday's evening handoff.

### What was DROPPED from prior alternatives

- ~~"Commit pass first"~~ — rejected by Codex; remains owed as closeout hygiene but should not precede the critical path. Will run AFTER cutover apply + observation as part of session closeout.

### Status

Workflow `uGrfgBsBz7HYuDMG` deactivated. Migration workflow `wIeKDTDJxb6QiAmk` built INACTIVE (held for the deploy wave at the end). No production state changed. Phase 1 cutover apply remains BLOCKED — but the unblocker is no longer "fire schema migration first"; it's "complete the non-destructive Round 5 work, then deploy as one wave."

---

# 2026-04-30 — Dry-Run #1 Result + Blocklist Rationale Clarity (post-/co-validate)

## What ran

Round 5 bootstrap dry-run (`uGrfgBsBz7HYuDMG`, mode=dry-run) executed against production `conference_ledger`. Result: 6 candidate domains, 1 blocklist-filtered, 0 production writes. Audit at [active/verification/registry-bootstrap-audit-round5-dryrun-2026-04-29.csv](../active/verification/registry-bootstrap-audit-round5-dryrun-2026-04-29.csv).

Surfaced finding: 1 candidate domain (`group.calendar.google.com`) is a Google Calendar **resource pseudo-domain**, not a business domain — leaks into `participant_emails` because Calendar treats resource attendees structurally. Pre-apply patch added a suffix-based blocklist (`*.calendar.google.com` and variants) to filter these without enumeration.

## User clarity question (2026-04-30): "why are we blocklisting these domain_keys and clients?"

**Critical clarification: NO clients are blocklisted. We blocklist email INFRASTRUCTURE that cannot identify a specific organization.**

### Two distinct blocklists, both fail-closed to Unmatched (manual review by Patricia)

**Blocklist 1 — Generic personal-email domains** (~42 entries, see [reports/phase1-cutover-spec-round5-amendment.md](phase1-cutover-spec-round5-amendment.md) §1.3):

| Examples | Why |
|---|---|
| `gmail.com`, `outlook.com`, `hotmail.com`, `yahoo.com`, `icloud.com`, `protonmail.com`, etc. | Used by ~1.8B people across every conceivable org. Letting these into the registry would funnel every Gmail user across all clients/non-clients into a single "Gmail" Drive folder — worse than no routing. |
| `chiefaiofficer.com` | Internal CAIO team domain. Internal-team-only meetings shouldn't auto-create a "Chiefaiofficer" client folder. Patricia decides per-meeting whether internal-CAIO content is `client_fulfillment` topic-wise (existing flow). |

**Blocklist 2 — Google Calendar pseudo-domains** (added 2026-04-30 from dry-run finding):

| Pattern | Why |
|---|---|
| `*.calendar.google.com`, `group.calendar.google.com`, `*.resource.calendar.google.com` | Google Calendar generates synthetic email-shaped IDs for calendar resources (rooms, calendar groups, shared calendars). Identify *infrastructure*, not organizations. Leak into `participant_emails` because Calendar treats them as attendees. |

### Concrete client-impact table

| Scenario | Excluded? | Routing |
|---|---|---|
| Client with own business domain (`gouldconstruction.com`) | **No** | Routes to that client's folder via registry lookup |
| Client whose personal email is `paul@gmail.com` joins a meeting | The `gmail.com` domain key is filtered | Meeting routes to **Unmatched** → Patricia promotes manually |
| Internal CAIO team-only meeting | The `chiefaiofficer.com` domain key is filtered | Routes to Unmatched → Patricia decides client_fulfillment vs internal |
| Calendar resource attendee (`*.calendar.google.com`) | The pseudo-domain is filtered | Doesn't pollute the registry; doesn't affect routing of the meeting itself if other domains present |
| Sole proprietor whose only email is generic (e.g., `paul@gmail.com` is their business email) | The domain is filtered, BUT… | Operator adds a row in `domain_alias` mapping `paul@gmail.com` → canonical `paul-jacobson` (or similar). One-time per sole-prop. See spec §1.4 / §2.2. |

### Failure mode being prevented

Without blocklist 1, every email-derived bootstrap would create a `gmail.com` registry row pointing at a single Drive folder. Every Gmail user across every client and every random meeting attendee would funnel into that one folder. Identification = lost. Routing = worse than no routing.

Without blocklist 2, the registry would accumulate Calendar-resource entries that don't correspond to any human organization — operational noise that pollutes the registry over time as Calendar groups change.

### Override mechanism (the manual lever)

The `domain_alias` table (Round 5 spec §2.2) is the manual override. For the rare case of "this sole proprietor really does only use gmail.com for business," operators add an alias row mapping that specific email → a canonical domain_key. Bootstrap doesn't need to anticipate every long-tail edge case; the alias table absorbs them as they arise.

## Plan amendment

The blocklist-suffix patch is an in-place edit to the INACTIVE bootstrap workflow `uGrfgBsBz7HYuDMG`. Already applied. Awaiting user authorization to:

1. **Re-fire dry-run** to confirm `group.calendar.google.com` drops out (expected: 5 candidate domains remaining) — non-destructive.
2. **OR** surface the inferred 5-domain set to Patricia/Ramona for spot-check without re-firing first.

Inferred post-patch candidate set (still subject to confirmation via re-fired dry-run):

| # | domain_key | display_name |
|---|---|---|
| 1 | `baseplane.ai` | Baseplane |
| 2 | `frazerbilt.com` | Frazerbilt |
| 3 | `gouldconstruction.com` | Gouldconstruction |
| 4 | `debconstruction.com` | Debconstruction |
| 5 | `outback-inc.com` | Outback Inc |

## Status (updated)

- Workflow `uGrfgBsBz7HYuDMG`: INACTIVE; Round 5 orchestrator + suffix-blocklist patch applied.
- Workflow `wIeKDTDJxb6QiAmk` (schema migration): INACTIVE; held for deploy wave.
- No production state changed. Phase 1 cutover apply still BLOCKED on spot-check + deploy-wave authorization.

---

# 2026-04-30 Late Evening — Next-Best-Action Assessment (post empirical validation #1)

## Context

Since the prior assessment block (above), the deploy wave executed in full, the closeout artifacts landed, and the FIRST post-cutover empirical validation arrived. Current state snapshot before applying the priority algorithm:

| Artifact | Status |
|---|---|
| Round 5 schema migration applied | ✅ 2026-04-29 17:55:56Z (2.11s, 3 DDL ops, pre-DROP guard verified empty) |
| VALID_TABLES extended for `domain_alias` | ✅ Additive patch on `WF-BQ-Audit-Insert` |
| Bootstrap apply | ✅ 2026-04-29 17:58:01Z (5 Drive folders + 5 BQ rows; 0 failures; `registry_schema_ready: true`) |
| WF-11 Node 13 jsCode applied (Option B) | ✅ ~18:08Z; pre-apply rollback snapshot captured |
| WF-11 reactivated | ✅ |
| Closeout: SOP Deviation #5 + 2026-04-30 handoff + EOW patch + Implementation Plan drift fix + MEMORY index | ✅ All committed |
| Per-file commit pass | ✅ 95 commits across session; working tree clean (only `.claude-code-security-review` embedded repo, gitignored) |
| Doc cleanup (48h-auto-promote refs + Round 5 spec §5 Node 12c→Node 13) | ✅ Committed |
| **Empirical validation #1** (`path_z_metadata_only` enum) | ✅ **Exec 23591, 2026-04-29 21:30:34Z** — Gould \| AI Council fixture, recording landed mid-window; Node 8 calendar-ID fallback resolved organizer to `tina@chiefaiofficer.com`; IF: Teams Organized? FALSE branch fired; Bypass-Copy set `skipDriveOps: true`; Round 5 Node 13's Path Z early-return fired correctly with `routingReason: "path_z_metadata_only"`; downstream Pinecone + Slack PM Review + BQ inserts all healthy |
| **Empirical validation #2** (`matched_direct` / `matched_via_alias` / `unmatched_*` enums) | ⏳ PENDING — requires a teams@-organized meeting with a recording; current CAIO traffic pattern is mostly client-side-organized recurring meetings (Office Hours organized by Aaron Jens at Outback; Gould AI Council via Calendar Group resolved to tina@), all of which take Bypass-Copy. teams@-organized recorded meetings are less frequent in the current pattern. |

## Priority algorithm walkthrough

| Priority | Signal | Fires? | Notes |
|---|---|---|---|
| 1 | **Hard blocker resolution (apply + verify)** | ⚠ FIRES (sub-rule: applied-but-partially-verified) | Round 5 cutover APPLIED + ONE enum empirically validated (`path_z_metadata_only`). The registry-lookup enums (`matched_direct`, `matched_via_alias`, `unmatched_*`) remain unvalidated. Per the algorithm's nested sub-rule "An applied-but-unverified change still fires Priority 1 — but the recommended action is the verification probe, not the next downstream apply." |
| 2 | Stakeholder gate pending | ❌ | No PTO/Patricia/Ramona gate currently blocking forward motion (today's spot-check completed in-session). |
| 3 | RED severity-driven risk | ❌ | No severity-RED items in handoff or EOW. |
| 4 | Phase milestone proximity | ⚠ subordinate to P1 | Phase 2 (`pending_classification` calendarEventId propagation through Nodes 4/6/8/12) is the next phase, but it inherits Phase 1's correctness premise — starting Phase 2 before Round 5 registry-lookup enums are validated risks contaminating Phase 2's verification cycle. |
| 5 | Open SOP deviation needing compensating control | ❌ | Deviation #5 just authored today; no deviation >2 weeks open. |
| 6 | Deferred items in handoff | Available | Boundary follow-ons #1 + #2 (need /co-validate cycles); LIA co-sign distribution + §25.7 comms (PTO-gated); Pinecone half of Art. 17 E2E test (user-owned ~10 min). |

**Tie-breaking not invoked** — Priority 1 fires alone.

## Sub-question on Priority 1: passive observation vs active out-of-band probe

The verification probe has two viable shapes:

**(a) Passive observation** (zero engineering cost, unbounded latency):
- Wait for the next teams@-organized recorded meeting to flow through Node 13
- Inspect exec body for `routingReason: "matched_direct"` (or any of the BQ-lookup enums)
- Latency: depends on traffic — could be hours, could be days

**(b) Active out-of-band probe** (~30-45 min engineering cost, deterministic):
- Spin up a one-shot Code-node workflow exercising Node 13's BQ-lookup logic in isolation: SA-JWT mint with `bigquery.readonly` scope → parameterized query against `domain_alias` → parameterized query against `client_folder_registry` for `gouldconstruction.com`
- Verify return value matches expected `drive_folder_id: "146eRyf7ixMwmwkKlwfmHJgpsQjUqkwP8"`
- Validates the BQ-side half of `matched_direct` deterministically without requiring traffic
- Caveat: validates BQ-lookup ONLY; the integration with Bypass-Copy + Node 12b matched gate + Drive PATCH still requires real-traffic validation. So (b) is partial-validation, not full-validation.

**Recommendation: prefer (a) primary; consider (b) only if (a) has not surfaced validation within 24-48h.**

Reasoning: the BQ-side pattern (SA-JWT mint + parameterized query) is structurally identical to the bootstrap apply's INSERT pattern (which empirically succeeded — `bq_rows_inserted: 5, bq_inserts_failed: 0` with `registry_schema_ready: true`). The risk that BQ-lookup READS fail while WRITES succeed is structurally low (same auth, same schema, same query API). What (b) validates is the narrow `bigquery.readonly` scope (vs bootstrap's full `bigquery` scope) — a scope-narrowing variation that's already validated in other workflows. So (b)'s incremental validation value is small relative to its engineering cost.

The bigger remaining surface (integration with Bypass-Copy / Node 12b / Drive PATCH) requires real traffic regardless.

## RECOMMENDED NEXT

```
RECOMMENDED NEXT: Continue Phase 1 verification via passive observation.
  Concurrently, no further engineering work on Phase 1 — the productive
  parallel options either contaminate Phase 1 (ALT 2) or have authorization
  gates I cannot unblock (LIA, Pinecone E2E). Best parallel work is
  drafting a boundary follow-on plan (#1 or #2) for future /co-validate
  cycle (ALT 1).

  Why: Priority 1 fires (applied-but-partially-verified). The
       registry-lookup enums (matched_direct etc.) need empirical
       observation on a teams@-organized recorded meeting fixture.
       Active out-of-band probe (option b above) was considered and
       deferred because the BQ-lookup pattern is structurally identical
       to the bootstrap-apply pattern that's already empirically validated
       — incremental value is small, engineering cost is real.

  Owner: Claude (passive polling on next-session resume); user (notice
         when a known-recorded teams@-organized meeting fires).

  Prereqs: A teams@-organized meeting with a recording must enter the
           WF-11 pipeline. Current 30-min schedule cadence will catch
           any such meeting on its first poll after the recording lands
           on the calendar event.

  Effort: S (passive, ~2 min per poll); maybe 1-2 polls per session over
          next 24-48h.

  Risk if deferred: each unverified day extends the window where a
          Round-5 routing bug could go undetected on the BQ-lookup path.
          Bug would manifest as either:
          - silent miss-routing (recording PATCHed to wrong client folder
            via wrong registry row), OR
          - explicit unmatched_bq_query_error / unmatched_bq_token_mint_error.
          Rollback snapshot is captured (~3 min restore via single
          updateNode op). Downside is bounded.
```

## ALT 1 — Pivot to deferred boundary follow-on (independently valuable strategic work)

```
ALT 1: Draft initial outline for boundary follow-on #1 (emergent-pattern
       review SOP) OR #2 (extend static drift gate to runtime). Both
       were flagged-but-deferred from the 2026-04-28 boundary-assessment
       shipment; both need their own /co-validate cycles.

  Tradeoff vs. recommended: Independently valuable strategic work that
       doesn't contaminate Phase 1 verification. But neither item is
       milestone-critical within 1 week, so the priority algorithm
       correctly ranks them below P1's verification probe. Pick this
       only if (a) you've decided Phase 1 verification can run in
       passive-background with no further engineering attention, AND
       (b) you want to use session time productively rather than wait
       on traffic.
```

## ALT 2 — Begin Phase 2 (calendarEventId propagation through Nodes 4/6/8/12)

```
ALT 2: Start Phase 2 — propagate calendarEventId through 4 existing-node
       edits (Nodes 4, 6, 8, 12) so pending_classification BQ writes can
       carry the calendar event ID. Authored as separate plan; full
       scope in implementation_plan §"Phase 2 deferred".

  Tradeoff vs. recommended: Phase 2 inherits Phase 1's correctness
       premise. Starting Phase 2 before Round 5 registry-lookup enums
       are empirically validated means a Phase 1 routing bug surfacing
       later would contaminate Phase 2's verification cycle (you wouldn't
       know whether a misroute came from Phase 2's edits or Phase 1's
       Round 5 cutover). Acceptable only if you accept the contamination
       risk; otherwise wait for empirical validation #2 before starting
       Phase 2. Per the prior /co-validate ALT 1 framing.
```

## Status (updated 2026-04-30 late evening)

- WF-11: ✅ ACTIVE post-Round-5-cutover; 6 post-cutover schedule fires (19:00 → 21:30 UTC) all healthy; 1 enum empirically validated (`path_z_metadata_only`) on real fixture
- Workflows held INACTIVE: `wIeKDTDJxb6QiAmk` (schema migration; held for emergency rollback re-fire), `uGrfgBsBz7HYuDMG` (bootstrap; held for future bootstrap re-fires when new orgs join), `9HBb8qpLat1hdVnL` (P2-DDL-Apply; held for future schema work)
- Working tree clean (95 commits this session); rollback snapshot at [`reports/phase1-round5-pre-apply-snapshot.json`](phase1-round5-pre-apply-snapshot.json); apply audits at [`active/verification/registry-bootstrap-audit-round5-{dryrun,apply}-2026-04-29.csv`](../active/verification/)
- Phase 1 cutover **APPLIED + PARTIALLY VALIDATED**; full validation pending registry-lookup enum observation

---

# 2026-05-01 — Re-Grounded Assessment (post Path D Stage 1a discovery via /grill-me)

## Trigger event

The user invoked /grill-me on this assessment. The first grill question — "was Path D Stage 1 deliberately deprioritized or did it silently slip?" — surfaced a **source-of-truth conflict** in the May 1 closeout artifacts I shipped earlier today (handoff + EOW). User confirmed initial assessment of "SILENTLY SLIPPED." A second codebase-grounded probe THEN discovered: Path D Stage 1a was actually **APPLIED 2026-04-30 18:19–18:25 UTC** and is **in 24h soak window** (a separate session/track ran the apply between this session's last poll and now; documentation is in [`reports/provide-clarity-and-explain-gleaming-bachman.md`](provide-clarity-and-explain-gleaming-bachman.md)).

## What's actually live (corrected ground truth)

| Artifact | State | Last verified | Notes |
|---|---|---|---|
| WF-11 Round 5 cutover (Node 13 jsCode) | ✅ APPLIED 2026-04-29 ~18:08Z; ~80% verified | 2026-05-01 (this session) | path_z_metadata_only enum validated (exec 23591); BQ-side via probe; matched_direct still pending |
| Path D Stage 1a (WF-01 errorWorkflow + Error Receiver + WF-08 deactivation) | ✅ APPLIED 2026-04-30 18:19–18:25Z; **24h soak in progress** | 2026-05-01 (per gleaming-bachman plan) | Soak ends ~18:25Z 2026-05-01 (today); success criteria: zero false-positive Error Receiver fires + WF-08's 11:00 UTC fire today does NOT arrive (since WF-08 deactivated 18:24:52Z) |
| Path D Stage 1b (WF-11 errorWorkflow) | ⏳ DEFERRED | — | Gated on Round 5 matched_direct enum (same gate as Phase 1 full verification) |
| Path D Stage 2 (WF-04/05/07/12 errorWorkflow pilot) | ⏳ DEFERRED | — | Originally May 3-4; revised to "after Stage 1a soak passes + Stage 1b lands" |
| Freshness Dashboard | ⏳ NOT STARTED | — | Companion to Path D; staleness coverage class |
| WF-08 archive + delete | ⏳ DEFERRED | — | Per gleaming-bachman §"WF-08 deactivated 2026-04-30; archive + delete ~May 5-6 gated on Stage 1b + Stage 2 + Dashboard ship" |
| Error Receiver workflow | ✅ ACTIVE | `2cAM8nV2jR2krrMN` | Built fresh by Stage 1a apply |

## Source-of-truth contamination in just-shipped May 1 artifacts

The handoff + EOW I shipped earlier today both contain misleading Path D claims. Specifically:

- **`docs/SingleBrain_Handoff_2026_05_01.md`** §"What's LIVE Right Now" — does NOT list Error Receiver `2cAM8nV2jR2krrMN`; does NOT mark WF-08 as deactivated; does NOT mention Stage 1a apply.
- **`docs/SingleBrain_EOW_2026_05_01.md`** §4 Platform Status Dashboard — lists WF-08 as "⚠️ INACTIVE — Pending Path D deletion; Stage 2 (May 3–4) not yet reached" (false; WF-08 deactivation was Stage 1a action; Path D Stage 2 framing is wrong).
- **EOW §10 Timeline Check** — lists "Path D Stage 2 May 3–4 — DEFERRED — Phase 1 cutover took priority this week" (false; Stage 1a applied yesterday; Stage 2 is gated on Stage 1a soak + Stage 1b, not on Phase 1).
- **EOW §8 Key Risk** — names "Phase 1 validation completeness" risk only; misses the Stage 1a 24h soak as an active observation window.

These need correction before any other session reads them.

## Re-applied priority algorithm

| Priority | Signal | Fires? | Notes |
|---|---|---|---|
| 1 | **Hard blocker resolution (apply + verify) — TWO active items** | ✅ FIRES (×2) | (a) Phase 1 Round 5 verification 80% closed, 20% traffic-gated. (b) Path D Stage 1a in 24h soak window (~18 hours remaining); active monitoring needed for WF-08's 11:00 UTC non-fire today. |
| 2 | Source-of-truth contamination correction | ✅ FIRES | The May 1 handoff + EOW have stale Path D state; correction prevents downstream misinterpretation by other sessions/stakeholders. Closeout-hygiene normally low priority, but stale ground-truth is operationally load-bearing. |
| 3 | Stakeholder gate pending | ❌ | No PTO action needed for soak monitoring or doc correction |
| 4 | RED severity-driven risk | ❌ | Soak observation window is bounded; rollback paths exist for both Phase 1 and Path D |
| 5 | Phase milestone proximity | ⚠ subordinate | Phase 2 still gated on Phase 1; Stage 1b gated on matched_direct (same gate as Phase 1) |
| 6 | Open SOP deviation >2 weeks | ❌ | — |
| 7 | Deferred items | Available | Boundary follow-on #2 /co-validate; #1 outline; Pinecone Art. 17 E2E |

## RECOMMENDED NEXT (revised — addresses both new P1 items)

```
RECOMMENDED NEXT (3 actions, parallel-safe):

  ACTION 1 — Correct the source-of-truth contamination (~30 min)
    Patch docs/SingleBrain_Handoff_2026_05_01.md and
    docs/SingleBrain_EOW_2026_05_01.md to reflect Path D Stage 1a's
    APPLIED+SOAK state. Specifically:
    - Add Error Receiver 2cAM8nV2jR2krrMN to "What's LIVE"
    - Update WF-08 row from "INACTIVE — Pending Path D deletion" to
      "DEACTIVATED 2026-04-30T18:24:52Z (Path D Stage 1a)"
    - Replace "Path D Stage 2 May 3-4 DEFERRED" with the corrected
      Stage 1a-applied / Stage 1b-pending / Stage 2-pending chain
    - Add "Path D Stage 1a 24h soak window" to dashboard with end
      timestamp ~18:25Z 2026-05-01
    - Update Key Risk to name BOTH the Phase 1 traffic-gated 20% AND
      the Stage 1a soak-window observation requirement
    - Fix MEMORY index entry if needed
    - Commit as separate commits per CLAUDE.md rule

  ACTION 2 — Active Path D Stage 1a soak monitoring (light-touch, ~5 min/check)
    During the soak window (now → ~18:25Z 2026-05-01):
    - Verify Error Receiver 2cAM8nV2jR2krrMN has zero exec history
      (or any fires are diagnostic)
    - At 11:00 UTC today (the next scheduled WF-08 fire window),
      confirm WF-08 did NOT fire (success criterion per gleaming-bachman §11)
    - At ~18:25Z, declare soak PASS or fail-investigate
    - If PASS: founder Slack notification per gleaming-bachman §"Founder
      communication" (single-line "Path D Stage 1a live; WF-08
      deprecated; daily false-positive will not recur")

  ACTION 3 — Continue Phase 1 passive observation in background
    Same as before: poll WF-11 execs for any matched_direct or
    other registry-lookup enum invocation. Now also relevant for
    Stage 1b unblocking (same gate).

  Why: Priority 1 fires twice (Phase 1 + Path D Stage 1a soak).
       Priority 2 fires on contamination correction. ACTION 1 is the
       most urgent of the three because stale docs corrupt all
       downstream session decisions; ACTION 2 is bounded and
       light-touch; ACTION 3 is passive and runs in background.

  Owner: Claude (ACTIONS 1+2+3); user (notice founder communication
         drafting; authorize founder Slack post if Stage 1a soak passes)

  Effort: M (~30 min for ACTION 1) + S (light-touch ~5 min/check for
          ACTION 2) + S (passive for ACTION 3)

  Risk if deferred: Stale docs linger and corrupt next session's
          mental model; Stage 1a soak completes without observation
          (loses the "WF-08 didn't fire at 11:00 UTC" verification
          opportunity); Phase 1 verification gap unchanged.
```

## ALT 1 — Defer correction; do soak monitoring + /co-validate boundary follow-on #2 in parallel

```
ALT 1: Skip ACTION 1 (defer doc correction to post-soak comprehensive
       closeout). Run light-touch soak monitoring (ACTION 2) plus
       /co-validate cycle on boundary follow-on #2 outline.

  Tradeoff vs. recommended: Saves ~30 min of doc surgery now, but
       leaves the May 1 handoff + EOW factually wrong about Path D
       Stage 1a's state. Acceptable IF you intend to do a comprehensive
       post-soak closeout that supersedes both. Risky if any other
       session reads the artifacts before that closeout — they would
       act on wrong premises.
```

## ALT 2 — Wait for soak completion, then do a single full-stack closeout

```
ALT 2: Take no further action this session beyond confirming soak
       completion. Defer all closeout / correction / planning work
       to a session post-18:25Z that runs /sb-closeout fresh on the
       full Round 5 + Path D Stage 1a + soak result combined state.

  Tradeoff vs. recommended: Cleanest single-pass closeout but leaves
       both stale docs in flight AND skips the founder communication
       opportunity that gleaming-bachman §"Founder communication"
       names. Acceptable for low-urgency framings; not aligned with
       the gleaming-bachman plan's ratified post-soak ritual.
```

## Status (updated 2026-05-01)

- Phase 1 cutover Round 5: ✅ APPLIED + ~80% verified
- Path D Stage 1a: ✅ APPLIED + 24h soak in progress (ends ~18:25Z 2026-05-01)
- Path D Stage 1b: ⏳ DEFERRED (gated on matched_direct enum)
- May 1 handoff + EOW: ⚠️ contains stale Path D claims; correction pending
- Working tree: clean (last commit 16356d6 — handoff update)
- /sb-closeout artifacts: ✅ shipped (handoff + EOW + Implementation Plan drift fix + EOW patch + MEMORY index) BUT Path D contamination warrants either patch or fresh re-run

## /grill-me decisions locked (2026-05-01)

User confirmed:

1. **Action mix**: "Correct + monitor + observe" (Recommended) — patch May 1 handoff + EOW immediately; run light-touch soak monitoring; continue Phase 1 passive observation in background; defer /co-validate boundary follow-on #2 to next session
2. **Founder comms**: "Yes — draft for review" (Recommended) — if Stage 1a soak completes PASS at ~18:25Z, draft the single-line `#single-brain-ops-alerts` notification per gleaming-bachman §"Founder communication" for user to copy + send

## Locked execution sequence (REVISED post cross-session reconciliation)

State reconciliation revealed: the previous session's Path D Stage 1a apply already APPENDED a comprehensive 90-line addendum to `docs/SingleBrain_Handoff_2026_05_01.md` (uncommitted). Most of "correct source-of-truth contamination" is already authored; it just needs commits. EOW is the only doc still stale on Path D state.

```
ACTION 1 — Commit the previous session's uncommitted work + patch EOW (~25 min)
  Per CLAUDE.md per-file commit rule. Order per the cross-session handoff:

  1a. git add reports/path-d-stage-1a-pre-apply-snapshot.json
      → commit: "docs(path-d-stage-1a): pre-apply snapshot — rollback artifact"
  1b. git add reports/provide-clarity-and-explain-gleaming-bachman.md
      → commit: "docs(plan): Path D Stage 1a — APPLIED 2026-04-30 18:19–18:25Z"
  1c. git add reports/handoff-for-fresh-claude-session-2026-04-30.md
      → commit: "docs(handoff): cross-session handoff for fresh Claude
        — captures Stage 1a apply + 24h soak state for next-session resume"
  1d. git add docs/SingleBrain_Implementation_Plan.md
      → commit: "docs(impl-plan): Week 4 health-monitor section
        deprecated — replaced by Path D Stage 1a (errorWorkflow + Error
        Receiver pattern); WF-08 deactivated"
  1e. git add CLAUDE.md
      → commit: "docs(claude.md): verification discipline addenda
        — synthetic-test fire as runtime gate; validate_node has
        runtime-vs-static gap on Code-node mode-dependent surfaces"
  1f. git add docs/SingleBrain_Handoff_2026_05_01.md
      → commit: "docs(handoff): 2026-05-01 — append Path D Stage 1a
        addendum (~90 lines) covering apply state + 24h soak window
        + verification discipline + founder communication plan"
  1g. Author EOW patch (only stale doc remaining):
      Patch docs/SingleBrain_EOW_2026_05_01.md:
      - §4 Platform Status — correct WF-08 row to
        "DEACTIVATED 2026-04-30T18:24:52Z (Path D Stage 1a)"; add
        Error Receiver `2cAM8nV2jR2krrMN` row
      - §5 What Was Built — add Path D Stage 1a apply bullet (Apr 30
        18:19-18:25Z; Error Receiver; WF-08 deactivated;
        induced-test PASS Slack ts 1777573453.402779; mid-apply
        validate_node false-positive corrected at synthetic-test runtime)
      - §6 Tests — add Stage 1a induced-test row
      - §7 Action Items — add ✅ entries for Stage 1a apply, Error
        Receiver build, WF-08 deactivation; add ⏳ entries for Stage
        1b (gated on matched_direct), Stage 2, Freshness Dashboard
      - §8 Key Risk — replace Phase-1-only narrative with combined
        framing
      - §9b Next Week — add Stage 1a soak completion (today ~18:25Z),
        founder comms (conditional on PASS), Stage 1b planning
      - §10 Timeline Check — correct Path D milestones
      git add docs/SingleBrain_EOW_2026_05_01.md
      → commit: "docs(eow): 2026-05-01 — patch in-place for Path D
        Stage 1a APPLIED state; was authored mid-apply with stale
        Stage 2-deferred framing"
  1h. git add reports/write-a-skill-that-reflective-puddle.md
      → commit: "docs(plan): /grill-me re-grounded next-best-action
        + locked execution sequence post Path D Stage 1a discovery"

ACTION 2 — Active Stage 1a soak monitoring (light-touch, cadence-bound)
  Per cross-session handoff §"24h Soak":

  2a. Now: mcp__n8n-direct__n8n_executions list workflowId=2cAM8nV2jR2krrMN limit=20
      Expected: only synthetic-test exec 24252 (2026-04-30T18:24:13Z)
      in window. Any false-positive Error Receiver fires = problem.

  2b. At 11:10 UTC today (after WF-08's daily fire window passes):
      mcp__n8n-direct__n8n_executions list workflowId=WduPGVEaqJrPr9ee limit=5
      Expected: most recent exec still 24017 (2026-04-30T11:00:33Z)
      — no new fire post-deactivation. If a new exec appears, the
      deactivate didn't take.

  2c. At ~18:25Z today (24h post-apply): declare soak PASS or
      fail-investigate. If FAIL: rollback per
      reports/path-d-stage-1a-pre-apply-snapshot.json (~5 min).

ACTION 3 — Continue Phase 1 passive observation in background
  Poll WF-11 execs for matched_direct or other registry-lookup enum
  invocation. Stage 1b is gated on the same signal. No active
  attention unless a >4s + 33+ executedNodes exec appears.

ACTION 4 — (Conditional on ACTION 2c PASS) Founder comms draft
  Draft for user review (single-line, copy+paste-ready):
    "Path D Stage 1a live; WF-08 deprecated; daily false-positive
     on WF-01 will not recur. Per-workflow errorWorkflow now firing
     on uncaught errors."
  Channel: #single-brain-ops-alerts (C0ARQNZ2U5V)
```

## Out of scope (deferred to next session per user choice)

- /co-validate boundary follow-on #2 outline cycle
- Boundary follow-on #1 outline draft
- Phase 2 (calendarEventId propagation) pre-spec
- Path D Stage 1b (WF-11 errorWorkflow) — gated on matched_direct enum
- Path D Stage 2 (WF-04/05/07/12 errorWorkflow pilot) — gated on Stage 1a soak PASS + Stage 1b
- WF-08 archive + delete — gated on full Path D ship
- LIA co-sign + §25.7 comms (PTO-gated)
- Pinecone half of Art. 17 E2E (user-owned)
