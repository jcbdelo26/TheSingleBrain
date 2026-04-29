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
