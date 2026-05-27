# Single Brain — Session Handoff (2026-05-27, A1 Fire-Prep GREEN + Round 5 Organic-Krez Path Identified)

**From**: Opus 4.7 session (2026-05-27 evening — A1 fire-prep, Round 5 R1+R3 review, organic `matched_direct` diagnostic)
**To**: Next Single Brain session — **transferring to Codex for continued development**
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (ahead of origin; this session added 4 commits `e18c86d`..`152551f`)

---

## How to Use This Document

**Supersedes** [docs/SingleBrain_Handoff_2026_05_27_a2_shipped_a4_bucketb_probed.md](SingleBrain_Handoff_2026_05_27_a2_shipped_a4_bucketb_probed.md) — that handoff left "pick the Wave A lever" open. This session picked BOTH live levers (A1 fire-prep + Round 5 review) and surfaced a path-changing diagnostic: there is an **organic** `matched_direct` candidate this week, so an induced test may be unnecessary.

Read in this order:

1. **This file** — current state + next action. The Codex-orientation block (below) explains source precedence + tree-reading for a Codex session.
2. `active/verification/preflight-receipts-brisk-clover-fjord-2026-05-27-fulldll.json` — A1 fire-prep receipt: DDL-1 valid, DDL-2 `DEFAULT`-reject caught + fix validated, all prereq probes GREEN.
3. `reports/brisk-clover-fjord.md` — A1 apply-plan (pre-stage v2, 18/18 Codex findings); §2 prereqs + §3 procedure are the real-apply runbook.
4. `reports/round5-matched-direct-induced-test.md` — Round 5 spec, now `Status: REVIEWED` (R1+R3 PASS); §Test procedure is the induced-fire runbook IF organic Krez doesn't close it.
5. `reports/lustrous-cascade-otter.md` (A3) + Tracker #26 — A3 still BLOCKED; has its OWN Pinecone-host drift on top of the Round 5 gate.
6. `docs/SingleBrain_DecisionActionTracker.md` #26/#28 — A3 splice/host drift + client_slug populate-pass (both prerequisite-blocked, not gate-failed).

### Codex-orientation block (read once on transfer)

- **Source precedence** (per `CLAUDE.md` § Single Brain Operations + `AGENTS.override.md`): (1) this handoff for live-state + next action, (2) `docs/SingleBrain_DecisionActionTracker.md` for deferrals/gates, (3) `docs/adr/` for durable decisions, (4) `reports/INDEX.md` for plan discovery, (5) `CLAUDE.md` + `CONTEXT.md` + Charter for rules/vocabulary. `/sb-context` condenses these but is not itself a source of truth.
- **The n8n MCP is the live surface.** All probes this session ran via a throwaway clone of SA-JWT scaffold `9HBb8qpLat1hdVnL` (P2-DDL-Apply pattern; MEMORY `feedback_sa_jwt_oneshot_workflow_pattern.md`). Clone-swap-fire-deactivate is the idiom. Codex must have the n8n-direct MCP (`chiefaiofficer.app.n8n.cloud`, v2.47.1) available to continue live work; without it, only doc/spec work is possible.
- **Live-surface receipts > review rounds** (MEMORY `feedback_live_surface_receipts.md`): every "done" claim here carries a primary key (commit SHA / exec / receipt JSON). Do not trust review-chain green over a live probe.
- **Per-file commits** (CLAUDE.md rule): one file per commit. This session's 4 commits each touch one file.

---

## One-Line Summary

**Both Wave A live levers advanced to ready, and the Round 5 critical path got cheaper:** A1 (`brisk-clover-fjord`) fire-prep ran GREEN via the A2-equivalent full-DDL sandbox — which **caught a real DDL-2 bug** (`disambiguated BOOL NOT NULL DEFAULT FALSE` → BQ HTTP 400, the 3rd instance of the CLAUDE.md-L101 `DEFAULT`-reject class), fixed in-place; Round 5 induced-test spec passed R1+R3 review (node names confirmed in live WF-11, registry has 6 usable domains); and a live `teams@` calendar diagnostic revealed that the **Krez Group | Weekly AI Council Call (Wed 11am PT / ~18:00Z today) is ORGANICALLY `matched_direct`-eligible** (its group-calendar organizer falls back to `teams@` as first-CAIO-attendee per WF-11 Node 8 §20.4 Option B), meaning G-A criterion 2 may close with zero induced test if that call is recorded. Zero production mutation; all probes read-only via deactivated clone.

---

## Session Work

### A1 (`brisk-clover-fjord`) fire-prep — ✅ COMPLETE (GREEN pending 1-line fix, now applied)

- **Deliverable:** [active/verification/preflight-receipts-brisk-clover-fjord-2026-05-27-fulldll.json](../active/verification/preflight-receipts-brisk-clover-fjord-2026-05-27-fulldll.json)
- Ran the **EXACT FINAL DDL** through BigQuery `dryRun: true` (validateOnly) — stricter than A2's CREATE+DROP (dryRun never creates, zero residue). DDL-2 qualified to `single_brain_audit` per C1/KI-3 (source still says unqualified `caio-engagements.*`).
- **Bug caught:** DDL-2 `conference_doc_reachability_audit` → HTTP 400 `Syntax error: ... got keyword DEFAULT at [12:42]` on `disambiguated BOOL NOT NULL DEFAULT FALSE`. Same class as CLAUDE.md L101 + A2 `dsar_outbox` ARRAY-NOT-NULL. **Fix validated in-sandbox**: drop `DEFAULT FALSE`, keep `NOT NULL` → valid. Passed Codex R1 (18/18) + v2 review; only the full-DDL sandbox caught it.
- KI-4 scaffold invariants on `9HBb8qpLat1hdVnL`: ALL PASS (INACTIVE, 3 nodes, SA/scope/endpoints/project/dataset/PEM-vars exact).
- Prereq probes: row 11 `datasets.get` 200 location=US ✅; row 12 SA-JWT mint ✅; row 13 IAM proven-by-use (jobs.create + tables.get + datasets.get) ✅; Step 1a `tables.get` both targets 404 → `GO_both_404` ✅.
- **Evidence:** commits `e18c86d` (receipt), `c136232` (DDL-2 source fix in `reports/wf-verbatim-backfill-workflow-spec.md` line 213).

### Round 5 `matched_direct` induced-test — ✅ REVIEWED (R1+R3 PASS, fire-ready)

- **Deliverable:** [reports/round5-matched-direct-induced-test.md](../reports/round5-matched-direct-induced-test.md) (`Status: DRAFT → REVIEWED`)
- **R3 live-MCP gate PASS:** `Node 13 - Route to Client Folder` + `BQ: Build ghl_matched Row` re-confirmed present in live WF-11 (`IVkTrwmXcpuGDu6J`, 47 nodes). Keep-the-keen-plum-fix-closed.
- **R1 pre-fire registry PASS:** `client_folder_registry` has 6 rows, all usable `domain_key`s — `outback-inc.com`, `frazerbilt.com`, `gouldconstruction.com`, `debconstruction.com`, `baseplane.ai`, `krezgroup.com`.
- **Drift fixed:** spec's R1 query used `WHERE active = true`, but the table has **no `active` column** (would error, not return 0 rows). Corrected. Same stale-assumption class as keen-plum node-name fixes.
- **Evidence:** commit `152551f`.

### Organic `matched_direct` diagnostic — 🔬 INVESTIGATED (path-changing finding)

- **No committed artifact** (live read-only probes; findings captured here + in this handoff's dashboard).
- Probed `teams@chiefaiofficer.com`'s live calendar (read-only, mirroring WF-11 Node 2/3 DWD path: `calendar.events.readonly` impersonating teams@). Modeled WF-11's **actual** routing logic incl. Node 8 §20.4 Option B (group-calendar organizer `c_<hex>@group.calendar.google.com` → falls back to first `@chiefaiofficer.com` attendee as `effectiveOrganizer`; then `IF: Teams Organized?` checks `effectiveOrganizer === teams@`).
- **Finding:** of 6 registered-domain meetings this week, exactly ONE is `matched_direct`-eligible — **Krez Group | Weekly AI Council Call (Wed 11am PT / ~18:00Z)**, because its first CAIO attendee is `teams@` itself → `effectiveOrganizer = teams@` → copy path → Node 13 resolves `krezgroup.com` in registry → `matched_direct`. All Gould/DEB meetings fall back to `tina@`/`daya@` → `path_z_metadata_only`.
- **Timing:** as of 2026-05-27T~17:38Z the Krez 11am-PT call has NOT yet occurred (11am PT = 18:00Z). All of today's WF-11 ticks (last = exec `70736` @14:00Z) are empty fast-exits (~1.3s). The relevant exec will be the :30/:00 tick AFTER the recording lands (~18:30Z or 19:00Z) IF the call is recorded.
- **Correction logged:** the first-pass calendar scan predicted all-6 → Path Z because it didn't model Node 8's fallback. Reading the live Node 8 jsCode corrected it. Lesson: model the actual node logic, not the API organizer field.

---

## Current State Dashboard

| Item | Status | Detail |
|---|---|---|
| A1 (`brisk-clover-fjord`) | ✅ FIRE-PREP GREEN | full-DDL sandbox PASS post-fix; prereqs all GREEN; real apply pending row-8 `sb-preflight-receipts` + per-apply go |
| A1 DDL-2 source fix | ✅ APPLIED | `disambiguated` `DEFAULT FALSE` dropped (commit `c136232`); BQ rejects DEFAULT in CREATE TABLE |
| A2 (`radiant-meadow-bison`) | ✅ SHIPPED 2026-05-27 | 3 verbatim tables live in `single_brain_audit` (US, numRows=0); unchanged this session |
| Round 5 `matched_direct` spec | ✅ REVIEWED (R1+R3) | fire-ready; node names confirmed; registry 6 domains; query drift fixed (commit `152551f`) |
| Round 5 fire | ⛔ AWAITING ORGANIC OR INDUCED | **Krez Wed 11am organic candidate** — needs that call RECORDED; else temp-registry self-test or registered-domain participant |
| Krez Wed 11am call | ⏳ NOT YET OCCURRED (~18:00Z) | organically `matched_direct`-eligible; recording = the single operator lever |
| A3 (`lustrous-cascade-otter`) | ⛔ BLOCKED ×3 | Round 5 + Pinecone-host drift (Tracker #26, `single-brain-index-dljyq9f` → `single-brain-lh4jbbu`) + A2-ship (now ✅) |
| A4 (`velvet-harbor-falcon`) | ⛔ SPEC-ONLY | structurally last in Wave A; client_slug populate-pass = Tracker #28 |
| `/batch` Phase 2 (S1) | ✅ SATISFIED 2026-05-27 | operator written OK for full Wave A A1–A6 |
| Counsel sign-off (H2) | ✅ SATISFIED 2026-05-26 | CAIO Council oral State A; ADR-0007 / SOP §11 |
| Working tree | ✅ CLEAN | only `? .claude-code-security-review` gitlink (Tracker #16); `M CONTEXT.md` from prior session COMMITTED this session (`a1bb5eb`) |
| Hooks | DEFERRED | ADR-0008 |

---

## What's LIVE Right Now

A1 fire-prep created NO live tables (dryRun only). WF-11 production unchanged.

| Workflow / Service | ID | Status | Note |
|---|---|---|---|
| `conference_transcripts` + `pinecone_query_audit` + `dsar_outbox` | — | ✅ LIVE (numRows=0) | A2 verbatim substrate, shipped 2026-05-27 |
| WF-11 Meet Recording Sync | `IVkTrwmXcpuGDu6J` | ✅ ACTIVE, 47 nodes | sole ledger + summary-chunk producer; NOT modified; node names confirmed for Round 5 |
| WF-11b-Promote / -Commands | `90AxnfJckVb1X2Z1` / `NfLSIdqasBabiPWx` | ✅ ACTIVE | Slack approve/reject rails |
| SA-JWT scaffold `P2-DDL-Apply` | `9HBb8qpLat1hdVnL` | ⚪ INACTIVE | last-known-good; KI-4 invariants verified this session; clone source for one-shot ops |
| A1 fire-prep sandbox clone | `BggH7TUreYlC4FY9` | ⚪ INACTIVE | ran dryRun + Step1a + calendar diagnostic; safe to delete via console |
| Earlier INACTIVE clones | `zo2UO4KTTOnkIg5Q` / `xYhTZAzkVLZXHZBR` / `6JFEXS2jotOnGXRj` / `YovMIAF4c5BSsNdO` | ⚪ INACTIVE | safe to delete via console (5 total incl. BggH7) |
| Pinecone index `single-brain` | host `single-brain-lh4jbbu...` | ✅ LIVE | 1248 vectors; verbatim ns `caio-engagements-transcripts` NOT yet created |

---

## Next Session Should Focus On

### 2026-05-27 (today, time-sensitive)

1. **Verify the Krez Wed 11am organic fire.** AFTER the Krez 11am-PT call (if recorded), check WF-11 for the processing exec (~18:30Z / 19:00Z tick): `n8n_executions(action=list, workflowId='IVkTrwmXcpuGDu6J', status=success)` → find the exec whose duration is >2s (real processing, not the ~1.3s empty ticks) → `n8n_executions(action=get, id=<exec>, mode=filtered, nodeNames=['Node 13 - Route to Client Folder','BQ: Build ghl_matched Row'])`. **PASS condition: `routingReason: "matched_direct"`.** If PASS → close G-A criterion 2 organically (update `reports/i-ll-be-attaching-you-sequential-meerkat.md` §12.4 + Tracker commit) — NO induced test needed.
2. **If Krez was NOT recorded:** fall back to the temp-registry self-test (operator pre-authorized this path: add throwaway `humanintheloop.ph` row to `client_folder_registry`, schedule a `teams@`-organized recorded Meet with `josh@humanintheloop.ph`, verify `matched_direct`, delete the temp row) OR wait for a registered-domain participant.

### After Round 5 closes

3. **A1 real apply** (now fire-prep-GREEN): run row-8 `sb-preflight-receipts` 9-receipt gate, then clone scaffold + swap the 2 CREATE TABLE statements (DDL-1 as-is, DDL-2 with `DEFAULT` already dropped at source), activate+trigger+deactivate, `tables.get` 200 + numRows=0 + apply-result JSON. Per-apply operator go required.
4. **A3 Pinecone-host drift** (Tracker #26 signal 5): patch `reports/lustrous-cascade-otter.md` §1 X6 host → `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`, re-fire `sb-preflight-receipts` A3 to flip Receipt #2 FAIL → PASS. Independent of Round 5; clears one of A3's three blockers.

---

## Open Items Requiring Stakeholder Attention

- **Josh:** ensure the **Krez Wed 11am call is recorded** — the single lever to close G-A criterion 2 organically today. ~0 effort if recording is already enabled on that recurring meeting.
- **Josh:** if induced test needed, authorize the temp-registry self-test (registry write + delete) OR line up a registered-domain participant.
- **Josh:** decide A1 real-apply fire timing (fire-prep done; lowest-blast-radius remaining slice).
- **Josh / counsel (latent):** Hermes = "2nd consumer agent" ADR-0002/0007 re-trigger; consent-NOT-NULL was client-acked not counsel-reviewed (SOP §11 residual-risk). Carried.

---

## Session-End State

- Engineering: A1 fire-prep GREEN (DDL-2 bug caught+fixed); Round 5 spec REVIEWED; 4 commits `e18c86d`..`152551f`; zero production mutation.
- Empirical: `matched_direct` fires organically ONLY when `teams@` is the first CAIO attendee on a group-calendar meeting (true for Krez Wed, not for tina@/daya@-fronted Gould/DEB). Krez Wed 11am is the live organic candidate; recording is the gating unknown.
- Sources of truth: A1 receipt + DDL-2 fix + Round 5 review all committed per-file; this handoff supersedes the A2-shipped handoff.
- Readiness: A1 apply-ready; Round 5 fire-ready (organic or induced); A3 still 3-blocked.
- Security: all probes read-only via deactivated clone; SA-JWT mint + DWD calendar read exercised, no writes.

---

## Next Wake-Up Action

Next wake-up action: confirm whether the **Krez Group | Weekly AI Council Call (Wed 2026-05-27 11am PT)** was recorded; if yes, verify the WF-11 ~18:30Z/19:00Z exec's `Node 13` for `routingReason: "matched_direct"` to close G-A criterion 2 organically (no induced test).
