# Layer-2 + Layer-4 v1 — Surface Factual-Memory Attribution at Human Decision Points

**Status**: DRAFT — post `/co-validate` Round 3 + `superpowers:code-reviewer` topology audit (3 critical correctness fixes folded in)
**Plan kind**: substrate spike (Layers 2+4 paired) anchored at human decision surfaces, per Sentra "Company Brain" article (Chapters 1 + 2 substrate scope; Chapter 3 "Interaction Memory" deferred to Forward Roadmap Follow-ons J/K/L) AND repo's existing 2026-04-28 boundary register
**Sizing**: small-medium — 8 ALTERs (5 conference_ledger + 1 domain_alias + 1 client_folder_registry + 1 NEW archive_action_audit) + 4 WF-11 jsCode patches (Node 8 archive short-circuit + Node 13 routing_context emit + `BQ: Build ghl_matched Row` + Node 18a) + WF-13 response contract + 2 manual SOP docs (Alias-Add + Archive-Set with identity/audit/break-glass) + Archive-Set-Manual workflow; ~14 min apply (quiesce-locked); ~24h soak; ~5 min rollback. **Slack `/add-alias` slash command write UX deferred to v1.5 (Follow-on I).** *2026-05-06 amendment per alignment-doc SB-MUST-DO #6: F-1 archive_enforcement bundle absorbed (column + Archive-Set-Manual workflow + Node 8 archived-row short-circuit). 2026-05-07 claudex Round 1+2 amendment: Node 8 topology fix + archive_action_audit table + BQ uniqueness guards + quiesce-locked apply + F-7 optimistic locking + fixture run-id lifecycle + rollback non-NULL guard — UNBLOCKS Stage 2 ratification.*
**Branch**: `feature/wf-11-meet-recording-sync`
**Live WF-11 topology pinned** (via `n8n_get_workflow IVkTrwmXcpuGDu6J mode:structure`, 2026-05-02): 46 nodes; Node 13 = Code; Node 13a = Code (canonical `processedFiles` writer — DO NOT modify); `BQ: Build ghl_matched Row` (id `bq-build-ghl-matched`) = Code, builds the conference_ledger row payload, fires after Node 13a; Node 18a (id `c79aecde-7a63-430c-9ee1-42b245c06478`) = Code, builds Slack PM payload; Node 18b (id `55098a45-ecf6-4ee3-a742-0041491c1943`) = httpRequest, sends payload to Slack — **NOT a template node**.

---

## Context

The Sentra "Company Brain" essays (Akshay Krishnaiah) frame a four-layer substrate. **Chapter 1** introduces the layered framing. **Chapter 2** ("Factual Memory") drills into Layer 1 with vocabulary the prior plan iterations did not use:

- **Attribution**: *"who created this, who modified it, who owns it now"*
- **Freshness**: *"Is it still current? Is it contradicted by something newer?"*
- **Trust labels**: *"Can this answer be trusted ... or is it only a working hypothesis?"*
- **Synthesis with weight differences** between source classes
- **Personalization-by-role** (IC vs. manager vs. CEO)
- **Proactivity** (memory participates vs. waits)
- **Semantic file system** (relationships > blobs)

Single Brain has unusually strong **Layer 1** (BQ + Drive + Pinecone + 7 audit tables + DWD-scoped provenance) and a deferred **Layer 4** plan (Freshness Dashboard, May 4–5). Sparse on **Layer 2** AND on Chapter 2's attribution/freshness/trust dimensions.

**Single Brain's own [`reports/single-brain-world-model-boundary-register.md`](single-brain-world-model-boundary-register.md) (2026-04-28) named the gap location at the human decision surface**:

- **Row 2 (GHL Client Matching)**: *"`match_method` and `match_confidence` are stored but **not surfaced** to the PM Review DM or the Query Interface response contract."*
- **Row 5 (Pinecone Top-K Query Response)**: *"No `score`, `match_method`, or `match_confidence` in the response contract today."*
- **Boundary assessment §3.2**: *"PM treats every match as a director's analysis when many are heuristic chains."*

Per inventory of `domain_alias` and `client_folder_registry` schemas:

| Field | `domain_alias` | `client_folder_registry` | Chapter 2 vocabulary |
|---|---|---|---|
| `created_at` | ✓ | ✓ | freshness — partial |
| `note` | ✓ (optional) | ❌ | change_reason — partial |
| `created_by` | ❌ | ❌ | **attribution — gap (closed in v1 on `domain_alias` only)** |
| `last_used_at` | ❌ | ⚠ present, never updated | freshness — gap (computed on-demand) |
| `use_count` | ❌ | ❌ | freshness — gap (computed via `matched_alias_key`) |
| `superseded_by` / `trust_label` | ❌ | ❌ | contradiction / trust — Follow-on H |

This plan substrates surgically:
1. Node 13 emits a `routing_context` payload at routing time.
2. **`BQ: Build ghl_matched Row` (downstream of Node 13a) is patched to project routing_context fields into the conference_ledger row payload** — the actual conference_ledger row builder for matched + path_z fixtures.
3. `conference_ledger` gains 5 new columns (additive ALTER TABLE; no new table).
4. `domain_alias` gains a `created_by` column (additive; populated forward-only via manual Operator SOP).
5. **Node 18a (`Build Slack PM Payload`, the Code node) — NOT Node 18b (httpRequest sender) — is patched** to render match_method + verbal trust label + (when confidence ∈ {medium, low} AND match_method='registry_via_alias') alias attribution + alias note + alternatives.
6. WF-13 query response extends to carry the same fields.

**Slack `/add-alias` slash command write UX deferred to Follow-on I (v1.5)** per /co-validate Round 3 — v1's SOP is manual: operator messages PTO/Ramona, who runs `Alias-Add-Manual` (a one-shot DDL workflow with explicit `created_by`).

**Row-type scoping**: routing_context columns populate only on `ghl_matched` and `path_z_metadata_only` rows (rows written after Node 13). Pre-routing rows (`discovered`, `recording_fetched`, `drive_copied`, `exempt`, `embedded`) leave the columns NULL — these are state-transition rows where match_method is undefined. Unmatched fixtures (Node 14 path) don't surface in conference_ledger via `BQ: Build ghl_matched Row` at all; routing_context for unmatched is **out of scope for v1** (deferred to v2 if needed).

## Goal

Surface routing decisions AND underlying `domain_alias` attribution + freshness + trust labels at (1) the PM Review Slack DM (Node 18a payload) and (2) the WF-13 query response. Persist routing fields to `ghl_matched`-style conference_ledger rows. Add `domain_alias.created_by` (forward-only via manual SOP). Defer slash-command UX, denormalized counters, lifecycle/trust schema, personalization-by-role, proactivity, semantic file system to Forward Roadmap.

## In Scope (v1)

- **BQ schema** (8 ALTERs — 7 additive-nullable column adds across 3 tables + 1 new table, all leave-in-place safe):
  - `conference_ledger`: ADD COLUMN `match_method` STRING, `match_confidence` STRING, `alias_age_days` INT64, `routing_alternatives` JSON, **`matched_alias_key` STRING** *(per /co-validate C2 — flat column for cheap use_count joins)*
  - `domain_alias`: ADD COLUMN `created_by` STRING (operator email; populated forward-only via manual Operator SOP)
  - `client_folder_registry`: ADD COLUMN `archive_enforcement` TIMESTAMP DEFAULT NULL (per 2026-05-06 SB-MUST-DO #6 absorption — F-1 archive-on-purpose gating signal; populated forward-only via Archive-Set-Manual SOP)
  - **NEW TABLE `archive_action_audit`** (per claudex Round 2 HIGH 2 — append-only audit trail backing Archive-Set-Manual identity/break-glass/idempotency)
- **WF-11 Node 13 jsCode patch**: compute `routing_context` from existing in-flight signals; SELECT alias attribution (`created_by`, `note`, `created_at`) when matched_via_alias; emit `matched_alias_key`; compute `alias_use_count` via 1 BQ query against the new flat column; append fields to Node 13's return JSON. Existing routing logic preserved.
- **WF-11 `BQ: Build ghl_matched Row` jsCode patch** *(NEW — discovered via topology audit)*: extend the row payload builder to project the 5 new conference_ledger columns from upstream Node 13 output. Without this patch, the new fields never reach BQ even though Node 13 emits them. Reads `$('Node 13 - Route to Client Folder').item.json` for the four routing fields + Node 13's `matched_alias_key` emit.
- **WF-11 Node 18a jsCode patch** *(corrected target — Node 18b is httpRequest, not template)*: extend the Slack PM payload builder to render match_method + verbal trust label always; render attribution + note + alternatives **only when confidence ∈ {medium, low} AND match_method='registry_via_alias'** (per /co-validate C6 + reviewer I3 — gate alias-line on alias-route, not just confidence).
- **WF-13 query response contract patch**: extend response shape per result row.
- **Forward-only fill**: existing rows remain NULL.
- **Manual Operator SOP — Alias Addition** (NEW DOC `docs/SingleBrain_SOP_Alias_Addition.md`): operator messages PTO or Ramona; PTO/Ramona triggers `Alias-Add-Manual` one-shot DDL with explicit `created_by`. Ratified by Patricia + Ramona before T+0.
- **F-1 bundling: archive_enforcement column + Archive-Set-Manual workflow + Node 8 archived-row short-circuit** (per 2026-05-06 alignment-doc SB-MUST-DO #6 absorption — 8-round /grill-me + /co-validate ratified the bundling decision; default-OFF behavior preserved when `archive_enforcement IS NULL`). **Topology correction (claudex Round 1 HIGH 1)**: short-circuit lives at Node 8 (pre-Node-10 `files.copy`), NOT Node 13 (post-copy). Co-located with existing External-Org Path Z `skipDriveOps` gate.
- **NEW BQ table `archive_action_audit`** (per claudex Round 2 HIGH 2 — append-only audit trail for Archive-Set-Manual operations; mandatory write BEFORE registry UPDATE).

## Out of Scope (deferred — see Forward Roadmap with cross-references)

- **Slack `/add-alias` slash command + WF-11b-Commands extension** → Follow-on I (v1.5) per /co-validate C1
- **Routing_context for unmatched fixtures** (Node 14 path doesn't go through `BQ: Build ghl_matched Row`) — defer to v2 if Phase 2+ agents need it
- **New `decision_audit` table** → Round 1 C3 (premature polymorphism); revisit in Follow-on B
- **Standalone alert workflow** → Round 1 C4; absorbed by Boundary Follow-on #2
- **Polymorphic schema for v2/v3 producers** → Follow-on B
- **Backfill historical conference_ledger rows** → Follow-on D
- **Population-level drift digest** → Boundary Follow-on #2
- **Denormalized `use_count` / `last_used_at`** on `domain_alias` — compute-on-demand via `matched_alias_key` is sufficient
- **Trust-label / superseded_by schema** → Follow-on H (gate: SOP used 3+ times)
- **Personalization-by-role on query response** → Follow-on E
- **Proactive watch-list for new aliases** → parking lot F
- **Cross-artifact relationships / semantic file system** → parking lot G
- **Content-decision substrate v3 (LLM commitments / dissent)** → Follow-on C / parking lot

## Schema Additions

```sql
-- 1. conference_ledger — capture routing context per ghl_matched/path_z row
ALTER TABLE `high-bee-492616-f4.single_brain_audit.conference_ledger`
  ADD COLUMN match_method          STRING  OPTIONS(description="Node 13 routing path (only populated on ghl_matched/path_z rows): 'registry_direct' | 'registry_via_alias' | 'path_z_metadata_only' | 'unmatched_registry_miss' | 'unmatched_only_generic_or_host_emails' | 'unmatched_bq_token_mint_error' | 'unmatched_bq_query_error'."),
  ADD COLUMN match_confidence      STRING  OPTIONS(description="'high' | 'medium' | 'low'. NULL for path_z and unmatched_*. Per §Confidence Rules."),
  ADD COLUMN alias_age_days        INT64   OPTIONS(description="Days since matched domain_alias was created (NULL when not via alias)."),
  ADD COLUMN routing_alternatives  JSON    OPTIONS(description="[{domain_key, drive_folder_id, attendee_count, source: 'registry'|'alias', alias_age_days?:int}]. Forensic replay; NOT used for use_count joins."),
  ADD COLUMN matched_alias_key     STRING  OPTIONS(description="When match_method='registry_via_alias', the alias_key (informal FK to domain_alias.alias_key); NULL otherwise. Flat column for cheap use_count queries.");

-- 2. domain_alias — Chapter 2 attribution column
ALTER TABLE `high-bee-492616-f4.single_brain_audit.domain_alias`
  ADD COLUMN created_by STRING OPTIONS(description="Operator email at alias-creation time. NULL for any rows created before this column was added (0 today). Populated forward-only via manual Operator SOP. v1.5 will migrate to Slack-driven capture (Follow-on I).");

-- 3. client_folder_registry — F-1 archive enforcement column (per 2026-05-06 alignment-doc SB-MUST-DO #6 absorption)
ALTER TABLE `high-bee-492616-f4.single_brain_audit.client_folder_registry`
  ADD COLUMN archive_enforcement TIMESTAMP DEFAULT NULL OPTIONS(description="When non-NULL, the timestamp at which an operator marked this client folder archived; Node 8 short-circuits routing for archived rows (skipDriveOps=true, routingReason='path_archived_skip'). NULL = default-OFF (active client). Populated forward-only via Archive-Set-Manual SOP.");

-- 4. NEW TABLE archive_action_audit — append-only audit trail for Archive-Set-Manual writes (per claudex Round 2 HIGH 2)
CREATE TABLE `high-bee-492616-f4.single_brain_audit.archive_action_audit` (
  action_id                  STRING    NOT NULL OPTIONS(description="UUID v4 for the action; idempotency key (used by MERGE / INSERT...WHERE NOT EXISTS guard)."),
  domain_key                 STRING    NOT NULL OPTIONS(description="Target client_folder_registry.domain_key affected by this action."),
  action_type                STRING    NOT NULL OPTIONS(description="'archive_set' | 'archive_unset' | 'archive_break_glass'."),
  archive_enforcement_old    TIMESTAMP          OPTIONS(description="Pre-update value (NULL if row was active before this action)."),
  archive_enforcement_new    TIMESTAMP          OPTIONS(description="Post-update value (NULL if un-archive)."),
  operator_email             STRING    NOT NULL OPTIONS(description="Slack/n8n-resolved operator email; must be in hard-coded allowlist."),
  slack_thread_url           STRING             OPTIONS(description="Permalink to the #single-brain-ops-alerts thread that originated the action."),
  reason                     STRING             OPTIONS(description="Free-text rationale; required when action_type='archive_break_glass'."),
  applied_at                 TIMESTAMP NOT NULL OPTIONS(description="Server timestamp at audit-row INSERT (BEFORE registry UPDATE).")
);
```

**Total: 8 ALTERs (5 conference_ledger + 1 domain_alias + 1 client_folder_registry + 1 NEW `archive_action_audit` table)** — additive, leave-in-place safe. *2026-05-06 amendment per alignment-doc SB-MUST-DO #6 absorbs F-1 archive_enforcement bundling decision (Stage 2 ratification gate). 2026-05-07 claudex Round 2 HIGH 2 amendment adds the `archive_action_audit` table to back identity-allowlist + break-glass + idempotency guarantees on Archive-Set-Manual.*

**Row-type scoping** (per code-review topology audit): rows written by `BQ: Build ghl_matched Row` (matched + path_z fixtures) populate the 5 new conference_ledger columns. Other row types (`discovered`, `recording_fetched`, `drive_copied`, `exempt`, `embedded`) leave them NULL. Observability queries scope to `created_at >= T+0` AND `match_method IS NOT NULL` to filter.

**Note on FK**: BQ does not enforce foreign keys. `matched_alias_key` is informal — alias deletion (no DELETE workflow today; possible in Follow-on H+) creates dangling references. Documented constraint for Follow-on H schema design.

## Confidence Rules + Verbal Trust Labels (rendered in Node 18a's Slack PM payload)

Per /co-validate Round 3 C4 — operators see **label + one factual reason**, not the rule table.

| `match_confidence` | Trigger | PM DM trust line |
|---|---|---|
| **`high`** | `match_method='registry_direct'` AND attendee_count_on_matched_domain ≥ 2 AND tied_alternatives_count = 0 | `:white_check_mark: *Verified* — registry direct match, multiple attendees on domain` |
| **`medium`** (registry_direct, single attendee) | `match_method='registry_direct'`, single attendee, no tie | `:large_blue_circle: *Probable* — registry direct, single attendee` |
| **`medium`** (alias soaked) | `match_method='registry_via_alias'`, alias_age_days ≥ 7, no tie | `:large_blue_circle: *Probable* — alias soaked Nd, used N times before` |
| **`low`** (alias unsoaked) | `match_method='registry_via_alias'`, alias_age_days < 7 | `:warning: *Tentative* — alias added Nd ago, used N times before` |
| **`low`** (tied) | tied_alternatives_count ≥ 2 (any method) | `:warning: *Ambiguous* — multiple registry domains in attendee set` |
| **null** | `match_method ∈ {path_z_metadata_only, unmatched_*}` | (no trust line; explained via match_method directly) |

## Apply Procedure

Mirrors Path D Stage 1a deploy-wave style. **Quiesce-locked critical section** (per claudex Round 2 HIGH 4): WF-11 fires every 30 min; passive "no in-flight at T+0" observation has ~43% probability of overlapping a 13-min apply window — replace with active deactivate-and-drain. ~14 min total contiguous (13 min apply + ~1 min quiesce/canary overhead). All times UTC.

**Quiesce sequence (T-1 → T+13)**:
- **T-1 min** — Deactivate WF-11 (`n8n_update_full_workflow` with `active: false`). Schedule trigger stops firing.
- **T-0.5 min** — Drain in-flight: poll `n8n_executions list workflowId=IVkTrwmXcpuGDu6J` until 0 entries with `finished: false`. Abort apply if drain takes > 90s (something's stuck — investigate).
- **T+0 → T+12** — Apply schema migration + jsCode patches (table rows below).
- **T+12** — Run synthetic canary fires (1 archived-row positive + 1 archived-row negative-case fixtures from §Verification Cycle); assert PASS on both.
- **T+13** — Reactivate WF-11.

Same quiesce procedure mirrored in §Rollback Procedure: deactivate → revert → canary → reactivate. Trade: ~14 min total (vs. ~13) for race-elimination on in-flight executions.

| Time | Op | Reversibility |
|---|---|---|
| **0a** | Pre-apply: WF-11 active; Node 8/Node 13/Node 18a/`BQ: Build ghl_matched Row` jsCode SHAs captured; WF-13 response-shape captured; **Operator SOP ratified by Patricia + Ramona**; **BQ uniqueness guards run (per claudex Round 2 HIGH 3) — see §Stage 2 Gate Prerequisites — block apply if either query returns rows** | observation only |
| **T-1 min** | **Quiesce: deactivate WF-11** (`n8n_update_full_workflow active:false`) | re-activate immediately |
| **T-0.5 min** | **Drain in-flight: poll `n8n_executions list` until 0 `finished:false` entries** (max wait 90s; abort if longer) | observation gate |
| **0b** | Pre-apply snapshot → `reports/routing-context-v1-pre-apply-snapshot.json` (4 jsCode snapshots + 3 schema descriptors: conference_ledger + domain_alias + client_folder_registry — extended per 2026-05-06 SB-MUST-DO #6h to include the registry baseline now that F-1 amends a 3rd table) | rollback artifact |
| **0c** | Pre-apply: confirm SA `n8n-google-meet-and-gemini@…` has `BigQuery Data Editor` on dataset; dry probe `tables.get` on conference_ledger AND domain_alias | abort if fail |
| **T+0** | Schema migration: clone `9HBb8qpLat1hdVnL` → `Routing-Context-v1-Schema-Apply`; SQL = §Schema Additions (8 ALTERs — 7 ALTER TABLE column adds across 3 tables + 1 CREATE TABLE for `archive_action_audit`); activate; manual trigger; verify 5 new columns on conference_ledger + 1 on domain_alias + 1 on client_folder_registry + new `archive_action_audit` table existence via `tables.get` (4 tables touched, NOT 2); deactivate | reverse via 7 × ALTER TABLE DROP COLUMN + 1 × DROP TABLE archive_action_audit (with non-empty guard per §Rollback) |
| **T+3** | (Already deactivated at T-1; this row retained as a no-op marker for plan-version diff continuity) | — |
| **T+4** | `n8n_update_partial_workflow` on WF-11 `IVkTrwmXcpuGDu6J`: single batched call with **4 `updateNode` ops** — **Node 8 BQ-lookup extension fetching `archive_enforcement` AND setting `skipDriveOps: true` if populated** (per claudex Round 1 HIGH 1 topology fix — Node 10 `Files: Copy to Client Folder` runs UPSTREAM of Node 13, so Node 13-anchored short-circuit fires AFTER copy already happened; archive-enforcement lookup MUST colocate with the EXISTING Path Z `skipDriveOps` short-circuit at Node 8/8b, BEFORE Node 10's files.copy. Node 8 patch: extend existing BQ query against `client_folder_registry` to also SELECT `archive_enforcement`; if non-NULL, set `skipDriveOps: true` AND `routingReason: 'path_archived_skip'` — mirrors existing External Org Path Z behavior at the SAME pre-copy short-circuit point so Node 10's `files.copy` is bypassed entirely; **Node 13 unchanged for archived rows** — archived branch never reaches Node 13 because skipDriveOps short-circuits the route earlier) + Node 13 (routing_context emit only — NO archive branch) + `BQ: Build ghl_matched Row` + Node 18a. Round 5 Option B pattern (single-jsCode-patch, no topology change). Per Round 1 /co-validate C2, Node 13a remains untouched. | snapshot restore (4 jsCode reverts) |
| **T+6** | `n8n_update_partial_workflow` on WF-13: `updateNode` op on response-shape node | snapshot restore |
| **T+7** | R3 + synthetic-test fire (see §Verification). T+6→T+7 wait covers R3 review window before activation. | observation gate |
| **T+10** | (Wait — DO NOT activate yet; canary at T+12 must run while still deactivated, on synthetic fixtures via manual trigger) | — |
| **T+12** | **Quiesce-locked canary**: fire 1 archived-row positive fixture + 1 archived-row negative-case fixture from §Verification Cycle via manual trigger (workflow still deactivated for schedule; manual trigger bypasses); assert PASS on both before reactivation | abort + rollback if FAIL |
| **T+13** | **Reactivate WF-11**; first post-reactivation schedule fire — observe Node 13 output carries new fields; conference_ledger row written non-NULL on ghl_matched fixture; **confirm BOTH alias-attribution AND archive routing land** (alias-attribution: matched_alias_key non-NULL on alias-routed fire; archive routing: synthetic archive-row fixture produces `routingReason='path_archived_skip'` with zero files.copy) | deactivate |
| **T+14** | Apply complete; begin 24h soak | — |

### Stage 2 Gate Prerequisites (per claudex Round 2 HIGH 3 — BQ uniqueness defensive guards)

BQ doesn't enforce uniqueness on `domain_key` / `alias_key`. Duplicate rows from retry/bootstrap drift produce nondeterministic routing. Before T+0, run these duplicate-guard queries; **block apply if either returns any rows**:

```sql
-- Guard 1: client_folder_registry uniqueness on domain_key
SELECT domain_key, COUNT(*) AS dupes
FROM `high-bee-492616-f4.single_brain_audit.client_folder_registry`
GROUP BY domain_key
HAVING COUNT(*) > 1;

-- Guard 2: domain_alias uniqueness on alias_key
SELECT alias_key, COUNT(*) AS dupes
FROM `high-bee-492616-f4.single_brain_audit.domain_alias`
GROUP BY alias_key
HAVING COUNT(*) > 1;
```

If either guard returns rows: STOP, triage duplicates manually, dedupe, re-run guards until both return 0 rows.

**Node 13 / Node 8 lookup change** (per HIGH 3): drop `LIMIT 1` from registry / alias SELECTs (currently `... WHERE domain_key=@key LIMIT 1`). Replace with no-LIMIT SELECT + jsCode assertion: if `rows.length === 0` → route to Unmatched + `#single-brain-ops-alerts` alert; if `rows.length > 1` → route to Unmatched + alert (this is the failure case the LIMIT 1 was masking — surface it loudly instead of silently picking the first row).

**All manual writes use idempotent semantics** (per HIGH 3): `Alias-Add-Manual`, `Archive-Set-Manual`, F-7 — use `MERGE` semantics OR `INSERT ... WHERE NOT EXISTS (SELECT 1 FROM <table> WHERE <key>=@request_id)` with caller-supplied `request_id` UUIDs for retry-safety.

## MCP Payload Shapes

### WF-11 batched updateNode call (4 ops, atomic)

```js
n8n_update_partial_workflow({
  id: "IVkTrwmXcpuGDu6J",
  operations: [
    { type: "updateNode",
      nodeName: "Node 8 - Registry BQ Lookup",  // exact name pinned at R3 via n8n_get_workflow mode:full
      updates: { parameters: { jsCode: "<patched Node 8 BQ-lookup with archive_enforcement SELECT + skipDriveOps gate>" } } },
    { type: "updateNode",
      nodeName: "Node 13 - Route to Client Folder",
      updates: { parameters: { jsCode: "<patched Node 13 jsCode — routing_context emit only; NO archive branch (archived rows short-circuit at Node 8 before Node 10 files.copy)>" } } },
    { type: "updateNode",
      nodeName: "BQ: Build ghl_matched Row",
      updates: { parameters: { jsCode: "<patched ghl_matched row builder>" } } },
    { type: "updateNode",
      nodeName: "Node 18a - Build Slack PM Payload",
      updates: { parameters: { jsCode: "<patched PM payload template>" } } }
  ]
})
```

### Node 8 BQ-lookup patch — archive_enforcement short-circuit (per claudex Round 1 HIGH 1 topology fix)

**Empirical topology evidence** (from `active/verification/pinecone-coupling-trace-2026-05-06.md`): Node 10 (`Files: Copy to Client Folder`) → Node 12 (Matched?) → Node 12b (Matched) → Node 13 (Route to Client Folder). Node 10's `files.copy` runs UPSTREAM of Node 13 — any archive short-circuit that fires AT Node 13 fires too late (the Drive copy already happened). Archive-enforcement lookup MUST colocate with the EXISTING Path Z `skipDriveOps` short-circuit, which lives at Node 8 / Node 8b (Skip External Org?) — pre-copy.

**Patch shape** (template; exact variable names + node-name pinned at R3 via `n8n_get_workflow IVkTrwmXcpuGDu6J mode:full`):

```js
// Existing Node 8 BQ lookup against client_folder_registry preserved.
// EXTEND the SELECT to also fetch archive_enforcement:
//   was:  SELECT domain_key, drive_folder_id FROM client_folder_registry WHERE domain_key = @key
//   now:  SELECT domain_key, drive_folder_id, archive_enforcement FROM client_folder_registry WHERE domain_key = @key

// After the lookup resolves a registry row, mirror the existing External-Org Path Z short-circuit:
if (registryRow && registryRow.archive_enforcement != null) {
  // archive_enforcement non-NULL → archived client folder → bypass Drive copy entirely
  return [{
    json: {
      ...existingFields,
      skipDriveOps: true,                       // existing Path Z signal — Node 10 (files.copy) honors this
      routingReason: 'path_archived_skip',      // mirrors existing path_z_metadata_only family
      archive_enforcement: registryRow.archive_enforcement
    }
  }];
}
// Default-OFF: archive_enforcement IS NULL → fall through to existing routing logic unchanged.
```

**Result**: archived rows never reach Node 13's routing branch; `files.copy` (Node 10) is bypassed via the existing `skipDriveOps` gate; no Drive artifact is created. Node 13's jsCode patch remains scoped to routing_context emit ONLY (no archive branch).

### Node 13 jsCode patch — additive return-shape extension

**Pre-apply discovery required** (R3 first action — `n8n_get_workflow IVkTrwmXcpuGDu6J mode:full`):
- Capture current Node 13 jsCode verbatim
- Pin actual variable names for: registryMatches structure, matchedDomainKey, matchedAliasKey/matchedAliasRow, aliasCreatedAtIso, routingReason, registry/alias SELECT statements (current shape returns `canonical_domain_key + drive_folder_id`; extend to 5 fields)
- Confirm `bqReadToken` source (likely Node 2 - JWT + Setup) and propagation path

**Patched additions** (template; exact variable names pinned at R3):

```js
// (existing Round 5 routing logic preserved — routingReason computed,
//  registry/alias lookups, attendee distribution analysis)

// NEW: derive surface fields
const matchMethodMap = {
  matched_direct:                          'registry_direct',
  matched_via_alias:                       'registry_via_alias',
  path_z_metadata_only:                    'path_z_metadata_only',
  unmatched_registry_miss:                 'unmatched_registry_miss',
  unmatched_only_generic_or_host_emails:   'unmatched_only_generic_or_host_emails',
  unmatched_bq_token_mint_error:           'unmatched_bq_token_mint_error',
  unmatched_bq_query_error:                'unmatched_bq_query_error'
};
const match_method = matchMethodMap[routingReason] || null;

const aliasAgeDays = (routingReason === 'matched_via_alias' && aliasCreatedAtIso)
  ? Math.floor((Date.now() - new Date(aliasCreatedAtIso).getTime()) / 86400000)
  : null;

const tiedAlternativesCount = registryMatches.filter(m => m.attendee_count > 0).length;

let match_confidence = null;
if (match_method === 'registry_direct') {
  const attendeeCountOnMatch = registryMatches.find(m => m.domain_key === matchedDomainKey)?.attendee_count || 0;
  if (attendeeCountOnMatch >= 2 && tiedAlternativesCount === 0) match_confidence = 'high';
  else if (tiedAlternativesCount >= 2) match_confidence = 'low';
  else match_confidence = 'medium';
} else if (match_method === 'registry_via_alias') {
  if (aliasAgeDays !== null && aliasAgeDays < 7) match_confidence = 'low';
  else if (tiedAlternativesCount >= 2) match_confidence = 'low';
  else match_confidence = 'medium';
}

// EXTEND existing alias-lookup query to SELECT 6 fields instead of 2
// Current (R3-pinned): SELECT canonical_domain_key, drive_folder_id FROM domain_alias WHERE alias_key=@alias_key
// Patched:             SELECT alias_key, canonical_domain_key, drive_folder_id, created_by, note, created_at FROM domain_alias WHERE alias_key=@alias_key
// matchedAliasRow now has 6 fields when matched_via_alias (alias_key included so downstream emit doesn't need to track the @alias_key parameter binding separately — fixes 2026-05-04 codex review P1 finding "matched_alias_key undefined")
// Field consumption: alias_key + created_by + note + created_at consumed directly below; canonical_domain_key + drive_folder_id are already captured via the registry SELECT path upstream — included in this SELECT for completeness of row identity, not re-read here.

let aliasAttribution = null;
let matched_alias_key = null;
if (match_method === 'registry_via_alias' && matchedAliasRow) {
  matched_alias_key = matchedAliasRow.alias_key;
  // Defensive assertion: the SELECT extension above is the load-bearing fix; assert non-empty so any future SELECT regression is loud, not silent.
  if (!matched_alias_key) throw new Error('Node 13 invariant: registry_via_alias path has null/empty matched_alias_key — confirm alias-lookup SELECT includes alias_key field (fix: 2026-05-04 codex P1 SELECT extension)');

  // 1 BQ query against the new flat column
  const useCountResult = await helpers.httpRequest({
    method: 'POST',
    url: 'https://bigquery.googleapis.com/bigquery/v2/projects/high-bee-492616-f4/queries',
    headers: { Authorization: `Bearer ${bqReadToken}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query: "SELECT COUNT(*) c FROM `high-bee-492616-f4.single_brain_audit.conference_ledger` WHERE matched_alias_key = @alias_key",
      useLegacySql: false,
      parameterMode: 'NAMED',
      queryParameters: [{ name: 'alias_key', parameterType: { type: 'STRING' }, parameterValue: { value: matched_alias_key } }]
    })
  });
  aliasAttribution = {
    created_by:  matchedAliasRow.created_by,
    note:        matchedAliasRow.note,
    created_at:  matchedAliasRow.created_at,                      // ISO timestamp string from BQ
    use_count:   parseInt(useCountResult.rows?.[0]?.f?.[0]?.v || '0', 10)
  };
}

const routing_alternatives = registryMatches.map(m => ({
  domain_key: m.domain_key,
  drive_folder_id: m.drive_folder_id,
  attendee_count: m.attendee_count,
  source: m.source,
  ...(m.alias_age_days != null ? { alias_age_days: m.alias_age_days } : {})
}));

// Append to Node 13's return — existing fields preserved + 6 new fields
return [{
  json: {
    ...existingFields,                                            // unchanged
    // NEW fields — flow downstream to BQ: Build ghl_matched Row + Node 18a
    match_method,
    match_confidence,
    alias_age_days: aliasAgeDays,
    routing_alternatives,
    matched_alias_key,
    aliasAttribution                                              // consumed by Node 18a only (not persisted to BQ; rendered in DM)
  }
}];
```

### `BQ: Build ghl_matched Row` jsCode patch — project new fields into conference_ledger row

The existing Code node builds a flat object representing one conference_ledger row (processing_status='ghl_matched' or 'path_z_metadata_only'). Patch adds 5 fields read from upstream Node 13 output:

```js
// Existing logic builds the row from upstream fields — preserve unchanged.
// Add the 5 new fields by reading Node 13's emit:
const node13Out = $('Node 13 - Route to Client Folder').item.json;

return [{
  json: {
    ...existingRowPayload,                                        // unchanged
    // NEW — 5 routing_context columns (NULL-safe; if Node 13 didn't emit, falls through to NULL)
    match_method:         node13Out.match_method ?? null,
    match_confidence:     node13Out.match_confidence ?? null,
    alias_age_days:       node13Out.alias_age_days ?? null,
    routing_alternatives: node13Out.routing_alternatives ?? null,
    matched_alias_key:    node13Out.matched_alias_key ?? null
  }
}];
```

The patched row flows to `BQ: Insert ghl_matched (EW)` → WF-BQ-Audit-Insert → tabledata.insertAll on conference_ledger. New columns are nullable on the table; missing keys serialize to JSON `null` which BQ accepts as NULL.

### Node 18a jsCode patch — Slack PM payload template extension

**Pre-apply discovery required** (R3): capture current Node 18a jsCode; pin the existing payload-building structure (block kit vs mrkdwn; how the Promote/Reject buttons are built; what the current message body looks like).

The patched node reads Node 13's emit (via `$('Node 13 - Route to Client Folder').item.json`) and `aliasAttribution` to compose the trust line + conditional supplementary lines:

**Rendering rules**:
- `{trust_line}` — always rendered when `match_confidence` non-null. From §Confidence Rules table.
- `{alias_attribution_line}` — rendered ONLY when `match_method === 'registry_via_alias'` (gating fix per code-review I3 — not just confidence tier; "low (tied)" with registry_direct never renders this line because there's no alias)
- `{alias_note_line}` — rendered ONLY when `match_method === 'registry_via_alias'` AND `aliasAttribution.note` non-empty
- `{alternatives_line}` — rendered when `match_confidence ∈ {medium, low}` AND `routing_alternatives.length > 1`

**Date format**: `aliasAttribution.created_at` is BQ ISO timestamp string (e.g., `'2026-04-29T17:55:56Z'`). Format to `YYYY-MM-DD` via `created_at.slice(0, 10)`.

**Example — high-confidence (1 added line; line 1 of body)**:
```
:mag: Meeting routed to *Gould Construction* via registry_direct
:white_check_mark: *Verified* — registry direct match, multiple attendees on domain
[Promote] [Reject]
```

**Example — low-confidence alias-unsoaked (4 added lines; lines 2-5 below fold on mobile)**:
```
:mag: Meeting routed to *Gould Construction* via registry_via_alias
:warning: *Tentative* — alias added 3d ago, used 0 times before
> *Alias added by* ramona@chiefaiofficer.com on 2026-04-29
> *Alias note*: Outback also uses outback-group.com for support staff
> *Alternatives*: debconstruction.com (alias 3d, 1 attendee)
[Promote] [Reject]
```

**Example — low (tied) registry_direct (no alias)**: trust line + alternatives line only; alias_attribution and alias_note SUPPRESSED:
```
:mag: Meeting routed to *Gould Construction* via registry_direct
:warning: *Ambiguous* — multiple registry domains in attendee set
> *Alternatives*: debconstruction.com (registry, 2 attendees), outback-inc.com (registry, 2 attendees)
[Promote] [Reject]
```

### WF-13 query response contract patch

Per-result-row response shape (additive — existing consumers ignore unknown fields):

```jsonc
{
  "meeting_uid": "…",
  "title": "…",
  "date": "…",
  "score": 0.82,                          // existing semantic-search score
  "match_method": "registry_via_alias",   // NEW
  "match_confidence": "low",              // NEW
  "alias_age_days": 3,                    // NEW (null if not alias-routed)
  "matched_alias_key": "outback-group.com", // NEW (null if not alias-routed)
  "routing_alternatives": [               // NEW — top 2 by attendee_count; drive_folder_id stripped (internal); alias_age_days preserved when present
    { "domain_key": "gouldconstruction.com", "attendee_count": 1, "source": "registry" }
  ]
}
```

**routing_alternatives projection rule for WF-13** (consistency fix per code-review I1): top 2 alternatives by attendee_count; drop `drive_folder_id` (Drive folder IDs are internal — not for downstream consumers); preserve `alias_age_days` when present. Full array remains in conference_ledger for forensic replay.

**Personalization-by-role** (caller_role parameter, role-specific field subsets) — Follow-on E.

**WF-13 ID + response-formatter node name**: TBD at R3 first action via `n8n_list_workflows`. Plan stub assumes single response-formatter node; if WF-13 has multiple paths (semantic-search vs. BQ-deterministic Slack-bot v1 commands per boundary register Row 5), R3 determines whether one or both surfaces extend.

## Manual Operator SOP — Alias Addition (NEW DOC, v1 deliverable)

**Location**: `docs/SingleBrain_SOP_Alias_Addition.md`. **Purpose**: capture Chapter 2 attribution at alias-creation time until v1.5 promotes to Slack-driven capture.

**Procedure** (one page):

1. **When**: an operator (Patricia, Ramona, or PTO) determines a domain needs aliasing.
2. **Operator messages PTO or Ramona** in `#single-brain-ops-alerts` with: `alias_key`, `canonical_domain_key`, `change_reason` (free text), `operator_email` (their `@chiefaiofficer.com`).
3. **Pre-flight**: PTO/Ramona confirms canonical domain exists in `client_folder_registry` (via `Round5-BQLookup-Probe` if unsure); creates registry row first via existing bootstrap workflow if missing.
4. **The insert**: PTO/Ramona triggers `Alias-Add-Manual` (cloned from bootstrap pattern; one HTTP node calling `tabledata.insertAll` on `domain_alias`). Trigger params: `alias_key`, `canonical_domain_key`, `created_by`, `note`. Workflow row payload: `{alias_key, canonical_domain_key, created_at: <ISO NOW()>, created_by: <param>, note: <param>}`.
5. **Verification**: PTO/Ramona runs `Round5-BQLookup-Probe` to confirm resolution.
6. **Audit trail**: every alias-add is logged in `#single-brain-ops-alerts` (request message + post-insert confirmation).
7. **SOP-correctness probe** (per code-review P1): at Follow-on H gate, sample-audit alias-add Slack threads vs row's `created_by` to confirm match before promoting trust labels to schema.

**Latency metric** (per code-review P1): 24h soak observability includes alias-add latency (request message ts → row.created_at) reported in #single-brain-ops-alerts when the SOP fires.

**Frequency assumption**: ~1-2/month (unverified). Manual SOP is operationally tractable at this rate; v1.5 (Follow-on I) replaces it with `/add-alias` slash command before bursty rates challenge the queue.

## Manual Operator SOP — Archive Setting (NEW DOC, v1 deliverable, per 2026-05-06 SB-MUST-DO #6i)

**Location**: `docs/SingleBrain_SOP_Archive_Setting.md`. **Purpose**: capture operator intent at the moment a client folder transitions to archived state — **Node 8's archived-row short-circuit branch** (per claudex Round 1 HIGH 1 topology fix; pre-Node-10 files.copy gate) consumes `archive_enforcement IS NOT NULL` as the gating signal.

**Workflow**: `Archive-Set-Manual` — PARALLEL to `Alias-Add-Manual` (clone the workflow pattern; swap the UPDATE statement to `UPDATE \`high-bee-492616-f4.single_brain_audit.client_folder_registry\` SET archive_enforcement = @ts WHERE domain_key = @key`). Held inactive between operator-triggered fires. Same SA-JWT scaffold lineage.

**Procedure (one page, mirrors Alias Addition SOP)**:
1. **When**: an operator (Patricia, Ramona, or PTO) determines a client folder should stop receiving new meeting routings (project ended, client churned, archive-on-purpose).
2. **Operator messages PTO or Ramona** in `#single-brain-ops-alerts` with: `domain_key` (the canonical client_folder_registry domain), `archive_reason` (free text), `operator_email`.
3. **Pre-flight**: PTO/Ramona confirms the registry row exists (no INSERT — only UPDATE).
4. **The update**: PTO/Ramona triggers `Archive-Set-Manual`. Trigger params: `domain_key`, `ts` (defaults to NOW() ISO). Workflow runs the parameterized UPDATE.
5. **Verification**: PTO/Ramona runs `Round5-BQLookup-Probe` to confirm `archive_enforcement` is non-NULL on the row.
6. **Reversal**: to UN-archive (rare), trigger the same workflow with explicit param `ts = NULL` (or run a one-shot DDL with `SET archive_enforcement = NULL WHERE domain_key = @key`).
7. **Audit trail**: every archive-set is logged in `#single-brain-ops-alerts` (request message + post-update confirmation).

**Default-OFF discipline**: any registry row with `archive_enforcement IS NULL` (today: 100% of rows) routes normally. Operator must explicitly opt-in per row.

### Archive Setting — Identity, Audit, Break-Glass (per claudex Round 2 HIGH 2)

The Archive-Set-Manual workflow MUST enforce the following BEFORE issuing the registry UPDATE:

1. **Identity allowlist enforcement** — operator's Slack ID OR n8n user ID must match a hard-coded allowlist of ~3 entries (Patricia, Ramona, PTO). Allowlist is jsCode-embedded (not BQ-driven, to avoid the bootstrapping problem of "who can edit the allowlist?"). Workflow aborts with `403 operator-not-allowlisted` if no match.
2. **Input validation** —
   - `domain_key` MUST match the canonical-domain pattern AND MUST exist in `client_folder_registry` (pre-flight `SELECT 1 FROM client_folder_registry WHERE domain_key=@key` → assert exactly 1 row; abort if 0).
   - `ts` MUST parse as ISO-8601 OR be the explicit literal `NULL` (un-archive). Any other value rejected.
3. **Append-only audit row written BEFORE the registry UPDATE** — INSERT into `archive_action_audit` with `action_id` = UUID v4, `action_type`, `archive_enforcement_old` (from pre-flight SELECT), `archive_enforcement_new`, `operator_email`, `slack_thread_url`, `reason`, `applied_at = CURRENT_TIMESTAMP()`. **If the audit insert fails (any reason), abort the workflow — do NOT issue the registry UPDATE.** Audit-before-mutation invariant.
4. **Affected-row count assertion** — the registry UPDATE MUST affect EXACTLY 1 row. Use `MERGE` semantics OR `UPDATE ... WHERE domain_key=@key AND archive_enforcement IS [NOT] DISTINCT FROM @expected_old`. Read `numDmlAffectedRows` from the BQ jobs.query response; if `!= 1`, abort + roll back the audit row (mark `action_type='archive_action_aborted'` via a follow-up audit INSERT — append-only, no UPDATE/DELETE on the audit table).
5. **Break-glass for un-archive** — setting `ts = NULL` (un-archive) requires EITHER (a) a Slack thread reaction from a SECOND allowlisted operator on the originating request message, OR (b) explicit `--break-glass` flag passed at trigger time WITH a populated `reason` field. `action_type='archive_break_glass'` recorded in audit. Single-operator un-archive without break-glass → `403 break-glass-required`.
6. **Idempotency** — the workflow accepts a caller-supplied `request_id` (UUID); the audit INSERT uses `INSERT ... WHERE NOT EXISTS (SELECT 1 FROM archive_action_audit WHERE action_id=@request_id)` so retried fires don't duplicate.

### F-7 Spec Update — Optimistic Locking + Parent Validation (per claudex Round 2 HIGH 5)

**Scope note**: F-7 lives at workflow `5BC0wNfRc8E8aypm`. The following is a SPEC update for a future operational refactor of F-7 — it does NOT mutate that workflow as part of this plan's apply. Captured here so the spec is canon when the F-7 refactor lands.

F-7's current UPDATE uses `WHERE domain_key = @key` only. Two failure modes:
- **No optimistic locking**: concurrent F-7 writes overwrite each other's intent silently.
- **Bad new_drive_folder_id input**: if the operator provides a folder ID that exists but is structurally wrong (mimeType file-not-folder, wrong parent, no teams@ owner), F-7 redirects all routing to a poisoned destination.

**Required spec changes**:

1. **Pre-update validation per row** — `drive.files.get(new_drive_folder_id, fields='id,parents,owners,permissions,mimeType,driveId')`; assert all of:
   - `mimeType === 'application/vnd.google-apps.folder'`
   - `parents` includes the expected parent folder ID (canonical: `1wrrM3...` for client-folders parent; or operator-supplied `expected_parent_id` param for non-canonical re-parents)
   - `teams@chiefaiofficer.com` is in `owners` OR has `Editor` permission via `permissions` list
   Abort F-7 row if any assertion fails.

2. **Optimistic locking** — F-7's input contract requires `expected_old_drive_folder_id` per row. UPDATE WHERE clause becomes: `WHERE domain_key = @key AND drive_folder_id = @expected_old_drive_folder_id`. Read `numDmlAffectedRows`; if `!= 1`, abort + roll back (audit row marked `f7_optimistic_lock_miss`).

3. **Pre-update snapshot** — query the row BEFORE update (via the same domain_key); capture in audit JSON for replay/forensic.

4. **Single transaction discipline** — wrap all rows in single BQ MERGE (preferred) OR fail-closed: if any single row's WHERE matches 0 rows, abort the entire F-7 batch — do NOT apply partial updates.

## Verification Cycle

| Round | Tool | Coverage | Acceptance |
|---|---|---|---|
| **R1** | Self-review | jsCode mechanics on all 3 patches; matchMethodMap completeness; alias_age_days computation; confidence rules; SELECT extension; use_count parameterized query against `matched_alias_key`; row-builder field projection; Node 18a rendering rules including alias-route gating | Trace line-by-line; all NOT NULL fields explicit |
| **R2** | `/co-validate` Round 3 + `superpowers:code-reviewer` (DONE) | 6 /co-validate dispositions + 8 reviewer findings folded in (3 critical: count, synthetic-test seeding, Node 13 SELECT/topology — all addressed; 5 important addressed or documented) | Plan reflects all dispositions |
| **R3** | Concrete-payload subagent (read-only n8n MCP) — **first action: `n8n_get_workflow IVkTrwmXcpuGDu6J mode:full` to pin Node 8 + Node 13 + `BQ: Build ghl_matched Row` + Node 18a current jsCode + variable names + the existing Path Z `skipDriveOps` short-circuit location** | After pin: `validate_node` on all 4 patched nodes (Node 8 archive-enforcement short-circuit per claudex Round 1 HIGH 1 + Node 13 routing_context emit + row builder + Node 18a) + WF-13 response formatter + the new `Archive-Set-Manual` workflow node payloads (including identity-allowlist + audit-INSERT-before-UPDATE + break-glass per claudex Round 2 HIGH 2); `tools_documentation` on `n8n_update_partial_workflow`; `tables.get` on conference_ledger + domain_alias + client_folder_registry + archive_action_audit post-ALTER (verify all 8 ALTERs landed) | 0 BLOCKERs; all CONCERNs either dispositioned (defer with rationale) or fixed in plan before T+0 |
| **R3-light** | Re-validate post-R3 | Mode discipline (Node 13 stays runOnceForAllItems; row builder + Node 18a modes unchanged); SELECT extension preserves existing query semantics | All flags resolved |
| **R7** | `privacy-compliance-checker` agent | Operator email rendered in PM DM (Patricia recipient — within-tenant; CalECPA scope check); `routing_alternatives` (attendee-domain counts; pre-flag any external personal-email domain leakage like gmail/icloud per code-review m4); confirm no external-attendee identifier leakage | PASS or one-line SOP deviation |
| **HB-2 Pinecone-coupling gate (per 2026-05-06 alignment-doc SB-MUST-DO #6f)** | Pre-apply data-lineage trace | Trace WF-11's Pinecone upsert payload data lineage to confirm the embedding/text content derives upstream of `files.copy` (i.e., from Gemini Notes / transcript content captured BEFORE the Drive copy step), NOT from the post-copy artifact's drive_file_id metadata. If the Pinecone payload is structurally coupled to the post-copy artifact, the F-1 archived-row short-circuit (which bypasses files.copy) would also break Pinecone embedding — making the bundling decision unsafe. | **BLOCK T+0 if trace fails** (i.e., Pinecone payload is post-copy coupled). Acceptance: Pinecone upsert proven independent of files.copy; archived-row short-circuit can skip files.copy without breaking metadata-only embedding path |
| **Synthetic test (alias-attribution fixture)** | **Direct DDL bypass of SOP (per code-review C2 + 2026-05-04 codex P2 streaming-buffer fix)**: insert a `domain_alias` row via one-shot DDL `INSERT INTO` workflow (clone `Routing-Context-v1-Schema-Apply`; **NOT** `tabledata.insertAll` — DDL bypasses BigQuery's streaming buffer entirely, allowing immediate DELETE on cleanup). Row payload: explicit `created_at=<NOW()-3d ISO>`, `created_by='synthetic-test@chiefaiofficer.com'`, `note='synthetic test alias'`, `alias_key='synthetic-test-outback-group.com'` (clearly-synthetic key — does NOT shadow any real domain, so cleanup-failure blast radius is bounded), `canonical_domain_key='outback-inc.com'` (existing live registry domain). Trigger WF-11 against a Calendar fixture with attendee `someone@synthetic-test-outback-group.com`. | Runtime gate: jsCode SELECT extension (alias_key, canonical_domain_key, drive_folder_id, created_by, note, created_at), use_count=0 query against matched_alias_key, BQ: Build ghl_matched Row projection, Node 18a rendering of all four conditional lines, trust label correctness, conference_ledger insert | DM lands in `#single-brain-ops-alerts` with all 4 lines (low-confidence alias-unsoaked path); conference_ledger row carries `match_confidence='low'`, `alias_age_days=3`, `matched_alias_key='synthetic-test-outback-group.com'`, `routing_alternatives` non-empty; **post-test cleanup**: fire a NEW one-shot DDL execution of the `Routing-Context-v1-Schema-Apply` scaffold (same workflow ID, but with the SQL node's body REPLACED to: `DELETE FROM \`high-bee-492616-f4.single_brain_audit.domain_alias\` WHERE alias_key='synthetic-test-outback-group.com'` — DO NOT re-fire the original ALTER TABLE SQL, which would either no-op or surface schema-already-exists errors). The DELETE works immediately because the row was DDL-inserted, not streamed. If cleanup fails for any reason, the synthetic-test alias_key is non-shadowing so production routing remains unaffected. |
| **Synthetic test (archive-row fixture, ADDITIONAL — per 2026-05-06 SB-MUST-DO #6e + claudex Round 2 MEDIUM 3 lifecycle contract)** | Per §Synthetic Fixture Lifecycle Contract: choose `run_id`, write manifest, seed `client_folder_registry` with `domain_key='sb-test-archive-{run_id}.example'` AND `archive_enforcement = NOW()` via one-shot DDL UPDATE. Trigger WF-11 against a Calendar fixture resolving to that domain_key. | Runtime gate: **Node 8 archived-row short-circuit fires** (per claudex Round 1 HIGH 1 — short-circuit lives at Node 8, NOT Node 13, because Node 10 files.copy is upstream of Node 13); `routingReason='path_archived_skip'`; zero `files.copy` invocations on Drive; Pinecone upsert still occurs (metadata-only path; HB-2 gate); Slack PM Review DM still fires with archive-route messaging | conference_ledger row carries `match_method='path_archived_skip'` (or path_z_metadata_only family); files.copy executions = 0; Pinecone vector upserted; PM Review DM landed; cleanup per manifest (DELETE registry row, DELETE pinecone vector, leave Slack message); zero residuals receipt emitted |
| **Synthetic test (archive-row negative case, per 2026-05-06 SB-MUST-DO #6e + claudex MEDIUM 3)** | Per lifecycle contract: same `run_id`, registry row with `archive_enforcement = NULL`. Trigger WF-11 against fixture. | Default-OFF behavior preserved — **Node 8's archived-row branch does NOT fire when `archive_enforcement IS NULL`**; routing proceeds via the normal registry path; Node 10 files.copy fires EXACTLY 1 time | `routingReason='matched_direct'` (or `matched_via_alias`); files.copy fires; conference_ledger row carries `match_method='registry_direct'` (or `registry_via_alias`); confirms F-1 bundling does not regress non-archived rows; cleanup per manifest |
| **24h soak** | Passive observation | Every WF-11 schedule fire writes non-NULL match_method on ghl_matched rows; PM Review fixtures render template correctly; query interface returns extended shape; alias-route fires (if any) trigger use_count query without errors; alias-add latency metric (if SOP fires) within 1h; **archive_enforcement column observability (per 2026-05-06 SB-MUST-DO #6k)**: query `client_folder_registry` for any rows where `archive_enforcement IS NOT NULL` post-soak — non-zero count indicates the operator triggered Archive-Set-Manual at least once; zero count is expected baseline (default-OFF) | `COUNT(*) WHERE match_method IS NOT NULL AND processing_status IN ('ghl_matched', 'path_z_metadata_only')` matches new-fire count; zero rendering errors in n8n_executions; Patricia confirms readability of new DM lines in #ops-alerts thread; `client_folder_registry` archive-enforcement query runs without error |

### Synthetic Fixture Lifecycle Contract (per claudex Round 2 MEDIUM 3)

The synthetic-test fires above lack a crash-safe cleanup contract — partial failure leaves residual artifacts (BQ rows, Drive folders, Pinecone vectors, Slack messages). Replace with the following 5-step run-id-keyed lifecycle:

1. **Setup with run_id** — choose `run_id = <UUID v4>`. Test artifacts use the run_id as a uniqueness suffix:
   - Test domain_key: `'sb-test-archive-{run_id}.example'` (clearly synthetic, non-shadowing)
   - Test alias_key: `'sb-test-alias-{run_id}.example'` (separate from prior `'synthetic-test-outback-group.com'` pattern)
   - Pre-insert one `client_folder_registry` row with `archive_enforcement = NULL` AND `drive_folder_id = '<sandbox-folder-id>'`.

2. **Cleanup manifest written BEFORE fixture fires** — JSON file at `active/verification/fixture-{run_id}-manifest.json` listing every artifact ID that WILL be created during the run:
   ```json
   {
     "run_id": "<uuid>",
     "created_at": "<iso>",
     "artifacts": {
       "bq_rows": [
         {"table": "client_folder_registry", "key": "domain_key", "value": "sb-test-archive-<run_id>.example"},
         {"table": "domain_alias",            "key": "alias_key",  "value": "sb-test-alias-<run_id>.example"},
         {"table": "conference_ledger",       "key": "meeting_uid", "value": "<fixture-meeting-uid>"},
         {"table": "archive_action_audit",    "key": "action_id",  "value": "<uuid-of-action>"}
       ],
       "drive_folder_ids": ["<sandbox-folder-id>"],
       "pinecone_vector_ids": ["<expected-vector-id>"],
       "slack_message_ts":   ["<expected-pm-review-ts>"]
     }
   }
   ```
   The manifest is written FIRST so cleanup can run even if the fixture crashes mid-flight.

3. **Negative-case run FIRST** — fire WF-11 against the registry row while `archive_enforcement IS NULL`. Assert:
   - Node 13 emits `routingReason: 'matched_direct'`
   - Node 10 (`files.copy`) fired EXACTLY 1 time
   - conference_ledger row written with `match_method='registry_direct'`

4. **Positive-case setup** — fire `Archive-Set-Manual` against the test row to set `archive_enforcement = NOW()`. Assert `numDmlAffectedRows = 1` (sanity check the UPDATE landed). Verify `archive_action_audit` row written.

5. **Positive-case run** — fire WF-11 again against the same fixture. Assert:
   - `routingReason: 'path_archived_skip'`
   - ZERO `files.copy` invocations (Node 10 bypassed via Node 8 `skipDriveOps`)
   - Pinecone upsert STILL fires (per HB-2 Pinecone-coupling gate — embedding path is upstream of files.copy)
   - Slack PM Review DM lands in `#single-brain-ops-alerts`

6. **Cleanup** — read `fixture-{run_id}-manifest.json`; DELETE each listed artifact:
   - BQ rows: `DELETE FROM <table> WHERE <key>=<value>` (DDL, immediate — bypasses streaming buffer)
   - Drive folders: `drive.files.delete(<folder_id>)`
   - Pinecone vectors: `index.delete(ids=[...])`
   - Slack messages: leave (audit trail; non-mutating)
   - Tolerate `404 already-deleted` (cleanup is idempotent)
   - Fail-loud on `403 permission-denied` (something's wrong with the cleanup credentials)
   - Re-query each artifact ID expecting not-found; assert ZERO residuals; emit a `fixture-{run_id}-cleanup-receipt.json` proving zero residuals.

## Rollback Procedure (~5 min)

| Time | Action |
|---|---|
| T+0 | Deactivate WF-11 |
| T+0:30 | `n8n_update_partial_workflow` on WF-11: 3 × `updateNode` ops (Node 13 + `BQ: Build ghl_matched Row` + Node 18a) ← snapshot's original jsCode for each |
| T+2:00 | `updateNode` WF-13 response formatter ← snapshot's original |
| T+3:00 | Activate WF-11; verify via `n8n_get_workflow mode:structure` |
| T+4:00 | (Optional) BQ schema rollback: 7 × ALTER TABLE DROP COLUMN (5 conference_ledger + 1 domain_alias + 1 client_folder_registry: `ALTER TABLE client_folder_registry DROP COLUMN archive_enforcement`) + 1 × DROP TABLE archive_action_audit — only if forensic-clean rollback required. Columns are harmless at rest (NULL on existing + new rows once jsCode is reverted). |

### Pre-drop guard (per claudex Round 1 MEDIUM 5)

Before dropping the `archive_enforcement` column or the `archive_action_audit` table, **MUST** run the following pre-drop guard queries — dropping unconditionally destroys live operator-set archive enforcement data if any has been recorded.

```sql
-- Guard A: archive_enforcement column non-NULL count
SELECT COUNT(*) AS non_null_archive_count
FROM `high-bee-492616-f4.single_brain_audit.client_folder_registry`
WHERE archive_enforcement IS NOT NULL;

-- Guard B: archive_action_audit non-empty check
SELECT COUNT(*) AS audit_row_count
FROM `high-bee-492616-f4.single_brain_audit.archive_action_audit`;
```

**Pre-drop guard decision tree**:

- **Guard A count == 0 AND Guard B count == 0** — drop is safe; proceed with the column DROP and table DROP.
- **Guard A count > 0** (any operator has set archive enforcement on a live row): **STOP rollback**. Export non-NULL rows to a JSON snapshot at `active/verification/rollback-archive-snapshot-<iso>.json`. Manually triage with the operator who set them (Patricia / Ramona / PTO). EITHER: (a) unset all live archives via Archive-Set-Manual + audit, then re-run guard, then drop; OR (b) abandon column drop and roll back code-only (leaving the column in place — it's leave-in-place safe; the jsCode reverts at T+0:30 already remove all consumers).
- **Guard B count > 0** (audit table has rows): archive the audit table data to a forensic snapshot before drop (`bq extract` to GCS OR `SELECT * FROM archive_action_audit` to JSON file). Audit data is append-only by contract — destroying it without snapshot is destructive.

Schema additions are **leave-in-place safe** by default; the pre-drop guard only fires when an operator chooses the forensic-clean rollback path.

## Observability — Post-Apply Health Queries

(All queries scope `created_at >= '<T+0 ISO>'` — pre-T+0 rows are structurally NULL on new columns; not a data quality bug per code-review P2.)

**Fill rate** (confirm forward-only writes):
```sql
SELECT DATE(created_at) d,
       COUNTIF(processing_status IN ('ghl_matched','path_z_metadata_only')) ghl_matched_rows,
       COUNTIF(processing_status IN ('ghl_matched','path_z_metadata_only') AND match_method IS NOT NULL) with_method
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE created_at >= TIMESTAMP('<T+0>')
GROUP BY d ORDER BY d DESC;
```
Expected: `with_method = ghl_matched_rows` for any DATE >= apply day.

**Method × confidence distribution** (Boundary Follow-on #2 baseline):
```sql
SELECT match_method, match_confidence, COUNT(*) c
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE created_at >= TIMESTAMP('<T+0>') AND match_method IS NOT NULL
GROUP BY match_method, match_confidence ORDER BY c DESC;
```

**Use-count per alias** (uses flat column):
```sql
SELECT matched_alias_key, COUNT(*) use_count
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE matched_alias_key IS NOT NULL
GROUP BY matched_alias_key ORDER BY use_count DESC;
```

**Alias attribution coverage** (SOP discipline):
```sql
SELECT COUNT(*) total_aliases,
       COUNTIF(created_by IS NOT NULL) with_created_by,
       COUNTIF(note IS NOT NULL) with_note
FROM `high-bee-492616-f4.single_brain_audit.domain_alias`;
```

**Archive enforcement coverage** (per 2026-05-06 SB-MUST-DO #6k — confirms Archive-Set-Manual SOP firings during soak):
```sql
SELECT domain_key, archive_enforcement
FROM `high-bee-492616-f4.single_brain_audit.client_folder_registry`
WHERE archive_enforcement IS NOT NULL
ORDER BY archive_enforcement DESC;
```
Expected baseline: 0 rows (default-OFF). Non-zero indicates the operator triggered Archive-Set-Manual; cross-reference with #single-brain-ops-alerts request thread for audit trail.

**Alias-add SOP latency** (if any alias-add SOP fires during soak):
```sql
SELECT alias_key, created_at, created_by
FROM `high-bee-492616-f4.single_brain_audit.domain_alias`
WHERE created_at >= TIMESTAMP('<T+0>')
ORDER BY created_at DESC;
```
Cross-reference with #single-brain-ops-alerts request message ts; latency = (insert ts − request ts).

## Founder Communication

- **No pre-drafted Slack at apply.** v1 is internal to PM Review surface.
- **Patricia (PM)**: Slack DM **at T+0** (immediately after schema migration; before app patches; gives Patricia 12+ minutes to read before T+11 first fire) per code-review m3. Format: one example DM rendering for each of {high-confidence (1 line), low-alias-unsoaked (4 lines), low-tied (3 lines)}; "same buttons, same flow."
- **Ramona (Head of Ops)**: heads-up about manual Operator SOP for Alias Addition; link to `docs/SingleBrain_SOP_Alias_Addition.md`.
- **Chris (founder)**: deferred to next `/sb-eow` weekly recap; first low-confidence DM in the wild IS the natural founder-visible signal.

## Forward Roadmap (8 concrete + 6 parking lot)

> **Follow-on A — Hand off Layer-4 surface to Boundary Follow-on #2 (runtime drift gate)**
> The new conference_ledger columns are exactly the instrumentation Follow-on #2's R1 needs. Update Follow-on #2's input contract to read from conference_ledger. ~½ day; no schema. **Sequencing**: do this before #2's R1 implementation begins.
>
> **Follow-on D — Backfill historical conference_ledger rows**
> Cheap one-shot from `n8n_executions` for past WF-11 ghl_matched fires. ~½ day. **Gate**: useful only if Follow-on A or v3 needs historical baseline.
>
> **Follow-on E — Personalization-by-role on query response (Chapter 2)**
> WF-13 accepts `caller_role` parameter ∈ {ic, manager, ceo, agent}; per-role field subsets over WF-13's *existing* return shape (routing-context fields, scores, factual-memory attribution). **Sizing**: ~2-day plan + apply incl. R7. **Gate**: at least one role-specific consumer (Phase 2+ agents) ready to wire up. **Scope clarification (post code-review C1)**: Chapter 3's role-personalization (per-role *retrieval* over `meeting_interactions`) is structurally different — it requires J's table to exist and is therefore handled inside J's WF-13 query extension, not by E. E and J share the `caller_role` parameter signature but operate at different retrieval layers.
>
> **Follow-on H — Trust-label + superseded_by schema on `domain_alias`/`client_folder_registry`**
> Adds `trust_label STRING` (verified | provisional | tentative | unverified) and `superseded_by STRING`. Captures Chapter 2 §"Is it contradicted by something newer?" at schema. **Sizing**: ~1-day plan + apply. **Gate**: manual SOP used 3+ times AND SOP-correctness probe passes (sample-audit Slack threads vs row created_by).
>
> **Follow-on I — Slack `/add-alias` slash command + WF-11b-Commands extension**
> Replaces manual SOP with HMAC-verified Slack-driven write UX. Extends WF-11b-Commands' existing HMAC + replay + length-pre-guard. `created_by` auto-populated from Slack signature's user identity. **Sizing**: ~1-day plan + apply incl. Slack app config + synthetic test of HMAC path. **Gate**: v1 manual SOP exercised at least once.
>
> **Follow-on J — Interaction Memory v1 (Ontology Tagging) (Chapter 3)**
> LLM extraction of interaction_types from existing Gemini Notes Action Items + Key Topics + Summary chunks (already in Pinecone via `meeting_cluster_id = conferenceId`). **Initial vocabulary (soft, expandable zero-migration)**: {decision, commitment, objection, dependency, assumption, open_question, hedge, disagreement, declined_commitment} — Article 3 explicitly names hedging, disagreement, and "left unsaid" as first-class interaction classes; soft-taxonomy means these can be added later, but listing them up-front prevents implicit canonicalization on the smaller 6-label set.
> **New BQ table `meeting_interactions`**:
> - `meeting_uid STRING` (FK → `conference_ledger.meeting_uid`)
> - `meeting_cluster_id STRING` (denormalized FK; required for L's context-graph traversal — adding it free at J-write time avoids backfill)
> - `interaction_type STRING` (data-not-schema; vocabulary above)
> - `raw_utterance STRING` (always preserved; never overwritten)
> - `source_section STRING` ('summary' | 'action_items' | 'key_topics' | future)
> - `confidence FLOAT64` (tagger's self-reported per-row probability ∈ [0,1]; semantics pinned per `tagger_version`)
> - `tagger_version STRING` (model + prompt + post-processing bundle ID)
> - `owner_inferred STRING` (NULL when unspecified; never auto-resolved without tagger evidence)
> - `target_date_inferred DATE` (NULL when unspecified)
> - `created_at TIMESTAMP`
>
> **DSAR + PII surface**: `meeting_interactions` rows inherit DSAR cascade via `meeting_uid → conference_ledger.participant_emails` (no row-level `participant_emails` duplication). However, `raw_utterance` and `owner_inferred` may themselves contain personal identifiers — this is the R7 surface for J's plan, NOT a v1 concern.
> **WF-13 query response** gains `interaction_type` filter. **Chapter 3 role-personalization** (per-role interaction_type filter combinations — e.g., "manager role surfaces {commitment, open_question, dependency}; IC role surfaces {decision, dependency, assumption}") is specified inside J's WF-13 query extension, NOT by Follow-on E. J's planner defines the role↔interaction_type mapping using Article 3's IC/manager/CEO question examples.
> **Trap-mitigation discipline (binding)**: soft-taxonomy (`interaction_type STRING`, NOT enum) + always-preserved `raw_utterance` + `tagger_version` per row. Re-tagging = single LLM pass against historical rows; never a schema migration. See [boundary register Row 1](single-brain-world-model-boundary-register.md) for the WF-12 structured-ontology trap precedent this discipline inherits.
> **Evidence-channel cadence (binding, feeds K's gate)**: J's success criteria include a monthly low-confidence cohort review (sample N=10 lowest-confidence rows + N=5 reader-disagreement rows; Patricia/Ramona/PTO scan; categorize each as taxonomy-fit, prompt-fit, or out-of-vocabulary). This cadence IS the evidence channel K's gate consumes — without it, K is structurally never triggerable.
> **Sizing**: ~3-day plan + apply incl. R7. **Gate (binding, AND)**: v1 (this plan) shipped + observed for ≥14 days clean (alias-attribution baseline + zero rendering errors during soak) AND ≥1 named consumer (Phase 2+ agent OR Patricia/Ramona explicitly requesting interaction-tag query path). **60-day fallback**: if no Phase-2 consumer materializes, Patricia or Ramona designates self as named consumer by writing one query she wants J's tags to support.
>
> **Follow-on K — Multi-lens reread (Chapter 3)**
> Re-tag historical `meeting_interactions` rows when ontology evolves (new lens added, label semantics shift, low-confidence cohort review yields revised prompt). Re-tagging is cheap because J's schema preserves `raw_utterance` + `tagger_version`. **Sizing**: ~1-day plan + apply (single LLM-extraction batch job over historical rows). **Gate (binding, AND)**: J shipped AND ≥1 ontology revision proposed from manual-review evidence (low-confidence cohort review OR reader-disagreement cases — NOT just elapsed time).
>
> **Follow-on L — Context graph mutation (Chapter 3)**
> Connect commitments → owners → deadlines → subsequent meetings; "was this promise kept?" graph traversal. Builds on existing `meeting_cluster_id` join key (per [`scalable-herding-treehouse.md`](scalable-herding-treehouse.md) M1) and J's `owner_inferred` + `target_date_inferred` columns. **Sizing**: ~5-day plan + apply (deepest substrate; new graph table or BQ relationship pattern + WF-13 traversal queries). **Gate (binding, AND)**: J + K each ≥30 days post-ship without rollback AND named consumer at graph layer (Phase 3+ portfolio synthesis agent — boundary register Row 7 names Side 2 Learning Agent as the eventual consumer).

### Parking Lot (named, no plan-file commitment until triggered)

- **Polymorphic decision substrate (B)** — re-evaluate when 2nd producer real
- **Content-decision substrate v3 (C)** — gates: R7 PASS + DSAR + boundary-followon-1 drafted
- **Proactive watch-list for new aliases (F)** — Chapter 2 §"memory participates"; trigger: v1 soak + new alias added
- **Cross-artifact relationships / semantic file system (G)** — Chapter 2 §"relationships > blobs"; trigger: boundary-followon-1 drafted
- **Proactive cross-meeting pattern detection (M)** — Chapter 3 §"notice when same objection appears in three customer calls". **Promotion gate (binding, AND)**: J shipped + ≥30 days tagged interactions AND specific pattern observed *by a human operator* (Patricia/Ramona/Chris) in ≥3 client calls where post-hoc, J's tagged interactions would have surfaced the pattern if cross-meeting traversal existed. Promotion requires both the human-observed receipt (Slack message timestamps as evidence) AND a retro-query against J's `meeting_interactions` confirming the signal was extractable. Phrasing matters: SB cannot flag what M would detect *until M ships*; humans observe the miss, M's gate consumes the miss as evidence.
- **Permissioned interaction subsets (N)** — Chapter 3 §"some interactions are personal, some team, some company". **Promotion gate (binding, OR)**: ANY of {(a) interaction data observably surfaces in wrong audience; (b) Phase 2+ agent spec explicitly requires differentiated permissions; (c) Ramona/legal raises permissioning gap during R7 review of any Article-3 follow-on}. Today's DWD-scoped + tenant-DM model defaults to "company-wide visible to authorized members" and is sufficient until that default fails.

## Critical Files

**To create**:
- [`reports/routing-context-v1-pre-apply-snapshot.json`](routing-context-v1-pre-apply-snapshot.json) — pre-apply snapshot (4 jsCode capture: Node 13 + `BQ: Build ghl_matched Row` + Node 18a + WF-13 response node + 2 schema descriptors)
- [`docs/SingleBrain_SOP_Alias_Addition.md`](../docs/SingleBrain_SOP_Alias_Addition.md) — manual SOP
- [`docs/SingleBrain_SOP_Archive_Setting.md`](../docs/SingleBrain_SOP_Archive_Setting.md) — manual SOP for archive_enforcement (per 2026-05-06 SB-MUST-DO #6i absorption of F-1 bundle)

**To modify (live n8n)**:
- WF-11 `IVkTrwmXcpuGDu6J` — 3 nodes: Node 13 (`node13`) + `BQ: Build ghl_matched Row` (`bq-build-ghl-matched`) + Node 18a (`c79aecde-7a63-430c-9ee1-42b245c06478`)
- WF-13 `<id TBD at R3>` — query response formatter

**To modify (live BigQuery)**:
- `conference_ledger` — 5 × ALTER TABLE ADD COLUMN
- `domain_alias` — 1 × ALTER TABLE ADD COLUMN
- `client_folder_registry` — 1 × ALTER TABLE ADD COLUMN `archive_enforcement` (per 2026-05-06 SB-MUST-DO #6 F-1 absorption)

**To create (live n8n)**:
- `Routing-Context-v1-Schema-Apply` (cloned from `9HBb8qpLat1hdVnL`; held inactive after firing)
- `Alias-Add-Manual` (cloned from bootstrap pattern; one-shot DDL helper for SOP step 4; held inactive between operator-triggered fires)
- `Archive-Set-Manual` (cloned from `Alias-Add-Manual` pattern; one-shot DDL UPDATE helper for Archive Setting SOP; held inactive between operator-triggered fires; per 2026-05-06 SB-MUST-DO #6i)

**Source-of-truth co-updates landed in this diff** (per 2026-05-04 codex adversarial review medium finding — boundary register update is co-shipped, NOT deferred to post-apply):
- ✅ [`reports/single-brain-world-model-boundary-register.md`](single-brain-world-model-boundary-register.md) **Row 1** amended with reciprocal cross-link to Follow-on J (utterance-scale extension of WF-12 structured-ontology trap).
- ✅ [`reports/single-brain-world-model-boundary-register.md`](single-brain-world-model-boundary-register.md) **Row 2** amended with **Status (2026-05-04)** line noting v1 plan in flight surfaces `match_method` + `match_confidence` + alias attribution at PM Review DM. Row's **Gap** field intentionally left as-is until v1 apply lands; updated then to deployed-state language.
- ✅ [`reports/single-brain-world-model-boundary-register.md`](single-brain-world-model-boundary-register.md) **Row 5** amended with **Status (2026-05-04)** line noting v1 plan in flight extends WF-13 per-result-row response with `match_method`, `match_confidence`, `alias_age_days`, `matched_alias_key`, `routing_alternatives`. Also names that Chapter-3 role-personalization is owned by Follow-on J, NOT Follow-on E. **Refreshed (2026-05-06 per SB-MUST-DO #6l; topology-corrected 2026-05-07 per claudex Round 1 HIGH 1)**: Layer-2 v1's scope is no longer alias-attribution + routing-context only — F-1 archive_enforcement bundling absorbed (column on `client_folder_registry` + Archive-Set-Manual workflow + **Node 8 archived-row short-circuit, pre-Node-10 files.copy** — claudex Round 1 corrected the topology from the prior Node-13 anchoring), so Row 5's Layer-2 v1 reference must also claim **archive enforcement** as part of v1's surfaced substrate. Row 2's Status line similarly extends: v1 also delivers operator-triggered archive routing at the Node 8 decision point (pre-copy gate; not just match_method/match_confidence surfacing).

**Post-apply update obligations** (smaller residual scope):
- **Boundary register Row 2 + Row 5 deployed-state update** — once v1 plan applies (T+0 schema migration + jsCode patches landed), update the Row 2 + Row 5 **Gap** fields from "not surfaced today" to deployed-state language (e.g., "Surfaced via Node 18a PM Review DM at WF-11 IVkTrwmXcpuGDu6J + WF-13 response shape extension"). **Owner**: same operator who applies v1 plan. **Deadline**: T+24h after v1 plan apply lands. **/sb-closeout surface**: this obligation MUST be checked before close-out marks the v1 plan complete.

**Existing patterns reused**:
- DDL one-shot SA-JWT scaffold: [`reports/p2-bq-ddl-spec.md`](p2-bq-ddl-spec.md) + workflow `9HBb8qpLat1hdVnL`
- ALTER TABLE via `tables.patch`: CLAUDE.md gotcha (Round 5 `domain_alias`)
- Pre-apply snapshot format: [`reports/path-d-stage-1a-pre-apply-snapshot.json`](path-d-stage-1a-pre-apply-snapshot.json)
- Apply-wave timestamp table: [`reports/phase1-cutover-spec-round5-amendment.md`](phase1-cutover-spec-round5-amendment.md) §5
- Single-jsCode-patch (Option B): Round 5 Node 13 cutover (commit `1111d0d` lineage)
- Synthetic-test runtime gate: Path D Stage 1a
- BQ probe harness: `Round5-BQLookup-Probe` (`HCzIDsDc6gW9Q2AK`)

**Authoritative reading order** for next session:
1. This plan
2. [`docs/SingleBrain_Handoff_2026_05_01.md`](../docs/SingleBrain_Handoff_2026_05_01.md)
3. [`reports/single-brain-world-model-boundary-register.md`](single-brain-world-model-boundary-register.md) Rows 2, 4, 5
4. [`reports/single-brain-world-model-boundary-assessment.md`](single-brain-world-model-boundary-assessment.md) §3.2, §4
5. CLAUDE.md "n8n MCP Gotchas" + "Verification discipline"
6. [`reports/p2-bq-ddl-spec.md`](p2-bq-ddl-spec.md)
7. [`reports/phase1-cutover-spec-round5-amendment.md`](phase1-cutover-spec-round5-amendment.md) §5
8. [`reports/boundary-followon-2-runtime-drift-gate-extension.md`](boundary-followon-2-runtime-drift-gate-extension.md)

---

## Open Questions for `/co-validate` Round 4 (if needed)

1. **WF-13 workflow ID + response-formatter node name** — `n8n_list_workflows` at R3 first action.
2. **Patricia heads-up timing** — same-day at T+0 (12+ min lead before T+11 first fire) per code-review m3.
3. **R7 on operator email rendering** — within-tenant; lean PASS.

(Open Questions about Node 13 variable names, Node 18a vs Node 18b, registryMatches shape — RESOLVED via 2026-05-02 `n8n_get_workflow` topology audit.)

## Article Cross-Reference (Chapters 1 + 2 + 3 → Plan Substrate)

### Chapter 1 (Layered framing)

| Concept | v1 Substrate |
|---|---|
| "Companies forget WHY" | match_method + match_confidence + matched_alias_key + routing_alternatives on conference_ledger ghl_matched rows |
| "Managers don't just route — they edit" (§3.3) | Node 18a's PM payload renders WHY at the gate Patricia decides |
| "Ranking IS interpretation" (§3.1) | WF-13 response carries match_method + match_confidence — closes register Row 5 |
| "Action coordinated from context" | Confidence shapes the human's action at the gate |

### Chapter 2 (Factual Memory)

| Concept | v1 Substrate | Where |
|---|---|---|
| Attribution: who created this | `domain_alias.created_by` (manual SOP for v1; Slack slash command for v1.5 Follow-on I) | PM DM `> *Alias added by* <created_by> on <date>` (medium/low + alias-route only) |
| change_reason / why_added | Existing `domain_alias.note` rendered in PM DM | PM DM `> *Alias note*: <note>` (medium/low + alias-route + note non-empty) |
| Is it still current? Contradicted? | `alias_age_days` + computed `use_count` via `matched_alias_key` flat column | PM DM trust line ("alias soaked Nd, used N times before") |
| Trust labels — verified vs working hypothesis | Verbal labels in PM DM + ONE factual reason | PM DM trust line |
| Synthesis with weight differences | match_method explicitly names source class | PM DM destination + alternatives line |
| Memory participates | PM DM fires on routing | Existing reactive surface; proactive watch-list = parking lot F |
| Same question, different answer per role | Personalization-by-role on query response | Follow-on E |
| Semantic file system | Cross-artifact relationships | Parking lot G |
| Permissioned | Existing tenant-scoped DM channel | DM channel boundary |

### Chapter 3 (Interaction Memory)

Chapter 3 names Layer 2 specifically as INTERACTION memory — preserving meaning *before* artifact, ontology over utterances (decision/commitment/objection/dependency/assumption/open question + hedge/disagreement/declined_commitment per Follow-on J's expanded vocabulary), context-graph mutation per meeting, multi-lens reread of the same interaction, role-personalized retrieval, proactive cross-meeting pattern detection, permissioned subsets.

**v1's relationship to Chapter 3 is asymmetric**: v1 substrates Chapter 3 only at the *routing-decision-surface* level (alias attribution rendered at PM gate = Article 3 §"who said what when, with what confidence"; conditional-trust labels = Article 3 §"casual approval becomes precedent"). v1 does NOT substrate the meaning-extraction layer (utterance-level ontology tagging, context graph, multi-lens reread). That layer is forward-roadmap (Follow-ons J/K/L) with explicit gates. The Article 3 → v1 mapping is therefore mostly a *deferral map*, not a substrate map.

**Cross-substrate concept overlap** (single source of truth for which Follow-on substrates which Article 3 concept). Column header semantics: "Substrate location" can be `deployed` (live today), `spec` (drafted, not shipped), or `follow-on` (named, not yet drafted) — see right-most cell content for status.

| Article 3 Concept | Substrate location (deployed / spec / follow-on) | Forward Roadmap | Parking lot |
|---|---|---|---|
| Attribution at decision moment | v1 PM Review DM (alias attribution + change_reason) [spec] | J (utterance scale) | — |
| Personalization-by-role (IC / manager / CEO) | — | **E (Chapter 2 form: field-subset projection over WF-13 results); J (Chapter 3 form: per-role interaction_type filter)** | — |
| Proactivity (memory participates vs. waits) | — | M (cross-meeting content patterns) | F (alias watch-list) |
| Reread / mutable ontology | v1 alias_age_days + use_count (computed-on-demand; no denormalized stale state) [spec] | K (multi-lens reread) | — |
| Context graph (meeting → commitment → owner → deadline) | scalable-herding-treehouse M1 (`meeting_cluster_id` join key) [partially deployed] | L (graph mutation) | — |
| Permissioned subsets (personal / team / company) | DWD scoping + tenant DM (default = company-wide-visible-to-authorized) [deployed] | — | N |
| Reread of past as patterns (emergent discovery) | — | Boundary Follow-on #1 (emergent-pattern discovery, WF-12 meeting scope) [follow-on]; J expands to utterance scope | — |
| Behavioral-signal monitoring (silent-signal dropout) | — | Boundary Follow-on #2 (signal-fidelity layer) [follow-on] | — |
| Ontology trap (structured labels become wrong) | v1 routing fields use `match_method STRING` data-not-schema [spec] | J inherits same discipline (`interaction_type STRING`) | — |

**Reciprocal cross-link landed (2026-05-04, per codex adversarial review medium finding)**: [`reports/single-brain-world-model-boundary-register.md`](single-brain-world-model-boundary-register.md) Row 1 has been amended with reciprocal pointer to Follow-on J in this same diff (NOT deferred to post-apply). Rows 2 + 5 also gained **Status (2026-05-04)** lines naming this v1 plan as the in-flight gap-closure. Source-of-truth co-update prevents the orphaned-cross-reference failure mode named in boundary register Row 4 + boundary assessment §5 (the auto-promote SOP-deletion incident left `privacy-compliance-checker.md` and `scalable-herding-treehouse.md` pointing at deleted state because the cross-reference debt was prose-only).

### What we *improve* on the article

1. **Operational vs content rationale have different privacy + retention classes** — article doesn't distinguish; Single Brain's R7 + DSAR discipline forces it (operational in conference_ledger; content deferred to v3 with R7).
2. **Alerts on uncalibrated signals burn user trust** (Path D Stage 1a + WF-08 history) — v1 surfaces signals at the human's decision moment, no alert burden.
3. **Population vs. per-decision separation** — Boundary Follow-on #2 owns population; this plan owns per-decision; clean separation the article gestures at without naming.
4. **Compute-on-the-fly over denormalization** — `use_count` from `conference_ledger.matched_alias_key` rather than denormalized counters. Avoids streaming-buffer UPDATE gotcha.
5. **Manual SOP as honest substrate dependency** — article assumes attribution magically appears; Single Brain names the human procedure as a deliverable AND defers automation (Slack slash command) to v1.5 to keep v1 tight.
6. **Confidence-tiered DM rendering** — high-confidence DMs stay tight (1 added line); medium/low get full attribution. Mobile preview discipline.
7. **Pinned topology before plan finalization** — `superpowers:code-reviewer` topology audit (2026-05-02) caught two correctness bugs the article-derived plan missed: (a) the actual rendering node is Node 18a (Code), not Node 18b (httpRequest); (b) the conference_ledger row builder is `BQ: Build ghl_matched Row`, not Node 13 — patching only Node 13 silently drops new fields. Plan now patches all 3 correct nodes.
8. **Article 3 trap-mitigation as forward design constraint** — Article 3 explicitly warns *"Change the ontology, and the same interaction can mean something different"* but stops short of naming the implementation pattern. Single Brain's WF-12 boundary register Row 1 IS that lesson, in production receipts form. Follow-on J's binding constraints (soft-taxonomy `STRING` not enum, always-preserved `raw_utterance`, `tagger_version` per row, re-tagging via single LLM pass) encode the article's warning as schema discipline. v1 already uses this pattern for routing (`match_method STRING` + `routing_alternatives` JSON forensic replay) — Follow-on J inherits it forward, not derives it from scratch.
9. **Bidirectional cross-references between plan-doc and boundary register, co-shipped not deferred** — boundary register Row 4 + boundary assessment §5 together name the cost of one-way references going stale (`privacy-compliance-checker.md` and `scalable-herding-treehouse.md` still pointed at deleted 48h auto-promote). Article 3's substrate adds explicit reciprocal cross-link discipline: J's stub points to boundary register Row 1; Row 1 has been amended with reciprocal pointer to J in this same diff (see §"Source-of-truth co-updates landed in this diff" under Critical Files); a smaller residual obligation (Rows 2 + 5 Gap-field deployed-state update post-v1-apply) is tracked in §"Post-apply update obligations" with explicit owner + deadline, NOT prose-only. Single source of failure prevents drift across surfaces.
10. **Forward Roadmap gates require evidence not time** — Article 3's deeper claims (multi-lens reread, context graph) are gate-blocked on *named-consumer* + *specific-evidence* criteria, not time-based "X days post J" defaults. Follow-on K requires a proposed ontology revision (not just elapsed time); parking lot M requires a specific named pattern observed in the wild before promotion. Article assumes proactive features ship on principle; Single Brain ships them on receipts.
