# Plan: Drive Ownership & Ingestion Alignment — Ramona as Head of Operations

**Date**: 2026-04-16
**Audience**: Ramona Kokenberger (Head of Operations), Josh Delos (Super Admin), session operator
**Plan file**: `reports/memoized-herding-fern.md`

---

## 1. Context — Why This Change, Why Now

Ramona is the named owner of the SOP **"Scheduling Client Calls Using Google Meet and Gemini Notes" v1.0** (`docs/SingleBrain_Call_Storage_Access_Overview.md`), but the Google Drive access rights that back that SOP still sit with **caioguide@chiefaiofficer.com** (Manager) and **tina@chiefaiofficer.com** (Manager) — a historical configuration from before Ramona assumed the Head of Operations role. The screenshot confirms it: the CAIO Shared Drive's Manage Members dialog shows caioguide@ as **Manager**, teams@ as **Content manager**, and Tina Cook listed among the current members.

At the same time, WF-11 (Meet Recording Sync) **activated in production yesterday** (see `docs/SingleBrain_Handoff_2026_04_15.md`), which means the Single Brain is now actively ingesting into a Drive surface Ramona has never been formally briefed on. If she walks into her first operational incident without a clear mental model of *what content lives where* and *who can see it*, she cannot exercise the governance authority the SOP already assigns her.

The intended outcomes of this plan:

1. **Policy–permission alignment** — Ramona becomes Manager on the CAIO Shared Drive so that the person accountable for the SOP has the actual Google rights to enforce it. caioguide@ and tina@ drop to Content manager (day-to-day work preserved, governance authority removed).
2. **Consolidation through teams@** — teams@ is promoted from Content manager to Manager, establishing a service-account anchor that survives personnel changes. Future rotations (Ramona → next Head of Ops) become a single-member swap, not a re-architecture.
3. **One clear mental model** — Ramona ends this rollout with a single written picture of the *two* Drive surfaces the org uses, which one the Single Brain ingests from, and the access-tier story for each.
4. **Zero disruption to running workflows** — nothing in this plan requires editing n8n workflow JSON, changing service-account credentials, or redeploying anything. The Single Brain's ingestion path (WF-11 → teams@ personal Drive → Pinecone `caio-pending-review`) is untouched.

---

## 2. Current State — The Two Drive Surfaces

One of the easiest ways for this project to confuse stakeholders is to say "Drive" and mean different things in different sentences. There are **two surfaces**, and Ramona needs both.

### Surface A — **CAIO Shared Drive** (the one in the screenshot)

A Google **Shared Drive** (not someone's personal Drive — Shared Drives have org-owned files and a membership list with role grades).

| Attribute | Value |
|-----------|-------|
| Display name | "CAIO Shared Drive" |
| Type | Google Shared Drive (org-owned) |
| Members (visible) | ~14 people across Manager / Content manager / Contributor / Commenter grades |
| Top-level folders (screenshot) | CAIO Brand · College Home · CIKS · CIR Commission · External · FinStack · First Testimonials · H4 Compliance · Q&A Sheet |
| Current Managers | **caioguide@chiefaiofficer.com**, **tina@chiefaiofficer.com** (Tina Cook) |
| teams@ role | **Content manager** (needs promotion) |
| Ingested by Single Brain today? | **No** — WF-05 (Drive Ingestion) is designed but deferred to Step 24; it will eventually watch `/Clients/[GHL_ID]_[ClientName]/` paths, not the Shared Drive roots shown in the screenshot |

### Surface B — **teams@chiefaiofficer.com Personal Drive**

A personal Google Drive owned by the **teams@** service/shared mailbox identity. Not a Shared Drive. Holds the operational folder that WF-11 writes to.

| Attribute | Value |
|-----------|-------|
| Owner | `teams@chiefaiofficer.com` (single human/service identity) |
| Key folder | `/Meet Recordings/` — ID `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` |
| Subfolder pattern | `/Meet Recordings/[Client Name]/` (e.g., Frazer, DEB, Hub) + `/Meet Recordings/Unmatched/` |
| How recordings arrive | WF-11 impersonates meeting organizers via DWD JWT, reads recording from organizer's personal Drive, `PATCH /drive/v3/files/{id}?addParents={TEAMS_FOLDER_ID}` to move into this folder |
| Ingested by Single Brain today? | **Yes** — WF-11 (active, 30-min cycle) → quarantine namespace `caio-pending-review` in Pinecone → PM review gate → promotion to `caio-engagements` |
| Access today | teams@ mailbox holders + anyone teams@ has explicitly shared with |

### Why the distinction matters for Ramona

| Question Ramona might ask | Answer |
|---|---|
| "Which Drive holds our recordings?" | Surface B (teams@'s personal Drive, `/Meet Recordings/`) — **not** the Shared Drive. |
| "Which Drive do the AI agents read from?" | **Neither directly.** Agents query Pinecone vectors. Surface B is the file layer that feeds the vectors; Surface A isn't ingested yet. |
| "Which Drive am I becoming Manager of?" | Surface A (CAIO Shared Drive). Surface B is managed via mailbox ownership, not Drive-level Manager role. |
| "If I lock down Surface A, does WF-11 break?" | No. WF-11 never touches Surface A. |
| "Where does client confidential content live long-term?" | Both — operational documents on Surface A in CIKS/External/H4 Compliance folders; recordings + transcripts on Surface B. |

---

## 3. What the Single Brain Actually Ingests from Drive (Today)

This section exists so Ramona can trust the "zero disruption" claim in the context section.

```
                                       ┌──────────────────────────────────┐
  Meeting organizer's personal Drive ──┤ WF-11 (n8n, 30-min poll)          │
  (auto-recorded by Business Plus     │ impersonates organizer via DWD    │
   auto-record policy)                │ JWT (teams@ for index, dynamic sub │
                                      │ for per-organizer Drive reads)    │
                                      └────────────┬─────────────────────┘
                                                   │ PATCH addParents
                                                   ▼
                              teams@ personal Drive — /Meet Recordings/[Client]/
                                                   │ extract metadata
                                                   ▼
                              Pinecone index `single-brain`, namespace
                              `caio-pending-review` (quarantine)
                                                   │ Slack DM to PM with
                                                   │ meeting title / attendees / sensitivity
                                                   ▼
                              PM clicks **Promote** or **Reject** (WF-11b-Commands
                              webhook → WF-11b-Promote subworkflow) → record
                              moves to `caio-engagements` or is deleted.
                              **No auto-promote.** WF-11b-Sweep permanently
                              deleted per SOP §4.5.
```

**What this means in practice**: Nothing Ramona does to Shared Drive membership changes the flow above. The flow is anchored on (a) the service account's DWD JWT, (b) teams@ mailbox access for the destination folder, and (c) the PM review gate in Slack.

---

## 4. Recommended Approach — Four Tracks

All four tracks can execute in one sitting; ordering matters only within Track 1.

### Track 1 — CAIO Shared Drive role realignment (Surface A)

Executed in Google Drive UI (Admin Console not required for role changes within a Shared Drive Ramona is already a member of; if she isn't a member yet, Josh Delos adds her first as Manager using his Super Admin). Ordering matters: **promote before demoting** to avoid locking ourselves out.

| # | Action | Actor | Why |
|---|--------|-------|-----|
| 1.1 | Add `ramona@chiefaiofficer.com` to CAIO Shared Drive as **Manager** (if not already a member). Confirm 2FA is active on her account. | Josh Delos (Super Admin) or current Manager | Policy owner needs matching permission. 2FA is baseline for Manager-grade Shared Drive access. |
| 1.2 | Promote `teams@chiefaiofficer.com` from **Content manager** → **Manager** | Josh Delos or Ramona (after 1.1) | Service-account anchor so future personnel rotations are one-row swaps. Google allows multiple Managers — there's no contention with ramona@. |
| 1.3 | Verify at least 2 Managers exist (should now be: ramona@, teams@, caioguide@, tina@ = 4) | Ramona | Google's recommended resilience floor is ≥2 Managers. |
| 1.4 | Demote **caioguide@** from Manager → **Content manager** | Ramona | Removes governance authority, preserves file-level authoring. |
| 1.5 | Demote **tina@** from Manager → **Content manager** | Ramona | Same rationale as 1.4. |
| 1.6 | Verify final roster: 2 Managers (`ramona@`, `teams@`), N Content managers including the two demoted users, Contributors unchanged | Ramona | Confirms change landed as intended. |

**Rollback**: Re-promote caioguide@ and tina@ to Manager in Drive UI. Reversible in under 60 seconds. No data or permission to files is lost at any step — Content manager still has full create/edit/move/delete on files.

### Track 2 — teams@ personal Drive access hygiene (Surface B)

Scope: clarify who can see `/Meet Recordings/` on teams@'s personal Drive. This is governed by mailbox ownership + explicit file/folder shares, not Shared Drive roles.

| # | Action | Actor | Why |
|---|--------|-------|-----|
| 2.1 | Inventory current share list on `/Meet Recordings/` folder (ID `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`) and each client subfolder | Ramona (via teams@ mailbox) or Josh | The SOP recommends "PM + leadership only." Confirm current reality matches that. |
| 2.2 | Grant **ramona@** Editor access to `/Meet Recordings/` (not Owner — teams@ stays the owner of record) | teams@ mailbox holder | Operational visibility for PM review; ownership remains with service identity. |
| 2.3 | Remove any non-PM / non-leadership users currently shared on `/Meet Recordings/` (if found in 2.1) | Ramona | Matches SOP recommendation in `docs/SingleBrain_Call_Storage_Access_Overview.md` §Recording Storage. |
| 2.4 | Document the resulting share list in a new section of `docs/SingleBrain_Call_Storage_Access_Overview.md` | Session operator (Claude) | Single source of truth for audit. |

**Note**: Track 2 does NOT change how WF-11 writes — WF-11 authenticates as the service account and writes via API, not via user share grants.

### Track 3 — `owning_department` metadata mapping (no folder moves)

The existing Shared Drive folders map to the four-department `owning_department` taxonomy used in Pinecone metadata. We capture this mapping once, check it into the repo, and avoid physically reorganizing folders.

Proposed mapping (to be confirmed with Ramona before committing):

| Shared Drive folder | `owning_department` | `sensitivity` default |
|---|---|---|
| CAIO Brand | operations | internal |
| College Home | fulfillment | internal |
| CIKS | fulfillment | internal |
| CIR Commission | sales | internal |
| External | operations | restricted (external-facing) |
| FinStack | fulfillment | internal |
| First Testimonials | sales | internal |
| H4 Compliance | compliance | restricted |
| Q&A Sheet | operations | internal |

This mapping becomes relevant when WF-05 (Drive Ingestion — deferred to Step 24 of `reports/scalable-herding-treehouse.md`) is eventually built. Until then it's documentation, not live configuration.

### Track 4 — Documentation refresh for Ramona

Three surgical doc edits, each scoped to the file they touch. No new files. No new skills. No n8n workflow edits.

| # | File | Change |
|---|------|--------|
| 4.1 | `docs/SingleBrain_Call_Storage_Access_Overview.md` | Add "Drive Ownership Roster (as of 2026-04-16)" section listing the post-change Manager/Content manager/Contributor roster for CAIO Shared Drive + share list for `/Meet Recordings/`. Reference the two-surface distinction explicitly. |
| 4.2 | `docs/SingleBrain_Handoff_2026_04_15.md` | Append a "Drive Governance Update (2026-04-16)" note that captures: ramona@ now Manager on Shared Drive, teams@ promoted to Manager, caioguide@/tina@ demoted to Content manager. Keeps the next-session entry-point doc current. |
| 4.3 | `config/agent_clearance_lookup.json` | **No change yet.** Department routing fields already exist. Noted here so Ramona understands why we're NOT touching this file. |

Optionally (if Ramona wants it): a new one-page briefing `docs/SingleBrain_Drive_Ownership_Briefing_2026-04-16.md` summarizing Sections 2–3 of this plan in stakeholder-friendly language. Skip by default to avoid doc bloat.

---

## 5. Critical Files Modified

Only documentation files. No code, no workflow JSON, no config values.

| File | Track | Type of change |
|------|-------|----------------|
| `docs/SingleBrain_Call_Storage_Access_Overview.md` | 4.1 | Add Drive Ownership Roster section |
| `docs/SingleBrain_Handoff_2026_04_15.md` | 4.2 | Append Drive Governance Update note |
| `reports/memoized-herding-fern.md` | this plan | (this file) |

Optional:

| File | Created? | Content |
|------|----------|---------|
| `docs/SingleBrain_Drive_Ownership_Briefing_2026-04-16.md` | Only if Ramona requests | 1-page briefing derived from Sections 2–3 |

---

## 6. Existing Functions / Utilities to Reuse

Nothing in this plan introduces new code. The existing assets that matter:

| Asset | Location | How it's reused |
|-------|----------|-----------------|
| Two-surface + SOP framing | `docs/SingleBrain_Call_Storage_Access_Overview.md` (Ramona-owned SOP doc) | Anchor for Track 4.1 — extend the doc Ramona already owns rather than creating a parallel briefing. |
| `owning_department` enum | `config/chunking_config.json` (`google_meet` source) | Values reused in Track 3 mapping table. No schema change. |
| Quarantine / PM-review gate | WF-11b-Commands (ID `NfLSIdqasBabiPWx`) + WF-11b-Promote (ID `90AxnfJckVb1X2Z1`) | Unchanged — the governance gate Ramona now owns operationally runs on these. |
| Blocklisted namespace | `config/agent_clearance_lookup.json` → `blocked_namespaces: ["caio-pending-review"]` | Ensures quarantine content Ramona is reviewing is not query-reachable by any agent tier. Unchanged. |
| Privilege carve-out skeleton | `config/privilege_carve_out.json` | Ramona is the natural populator of this file (legal@/hr@ exempt attendee list). Flagged in §8 follow-ups, not executed in this plan. |

---

## 7. Verification — How We Confirm It Landed

Runs immediately after Track 1/2 execution. All read-only — no destructive verification steps.

### 7.1 CAIO Shared Drive roster check (UI)

Open the CAIO Shared Drive → Manage Members. Expected final state:

- **Managers**: ramona@chiefaiofficer.com, teams@chiefaiofficer.com (exactly these 2)
- **Content managers**: caioguide@chiefaiofficer.com, tina@chiefaiofficer.com, doc@chiefaiofficer.com (Chris Daigle), plus pre-existing Content managers
- **Contributors**: unchanged from pre-change state (bernadette@, daya@, etc.)
- **Commenters / Viewers**: unchanged

Screenshot the final Manage Members dialog → attach to `docs/SingleBrain_Handoff_2026_04_15.md` Drive Governance Update section.

### 7.2 `/Meet Recordings/` share list (Drive UI, teams@ session)

Open `/Meet Recordings/` as teams@ → Share → view access list. Expected: teams@ (Owner), ramona@ (Editor), plus any pre-existing PM/leadership entries. No unknown external shares.

### 7.3 WF-11 pipeline still live (read-only n8n MCP check)

```
mcp__n8n-direct__n8n_get_workflow id=IVkTrwmXcpuGDu6J
```

Expected: `active: true`, unchanged node count (28), no `updatedAt` change attributable to this plan (we made no workflow edits).

```
mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=3
```

Expected: most recent execution status `success`, no new errors introduced. If errors appear, they are pre-existing from yesterday's activation and unrelated to this plan (verify by comparing timestamps against the execution history that existed before Track 1 ran).

### 7.4 Pinecone quarantine still routable (read-only)

No MCP tool needed — just confirm via n8n execution logs that records are still landing in `caio-pending-review` and Slack DMs are still firing to the PM.

### 7.5 Documentation sanity check

```
git diff docs/SingleBrain_Call_Storage_Access_Overview.md
git diff docs/SingleBrain_Handoff_2026_04_15.md
```

Expected: two additions, both in the documented sections, no unrelated edits. Follow repo rule — one commit per file.

---

## 8. Out of Scope (Explicitly Deferred)

These came up during exploration but are deliberately NOT part of this plan:

| Item | Why deferred | Tracked in |
|------|--------------|-----------|
| WF-05 Drive Ingestion rebuild (watches `/Clients/[GHL_ID]_[ClientName]/`) | Step 24 of the 24-step plan; waiting on Workspace Events API migration | `reports/scalable-herding-treehouse.md` Step 24 |
| Drive retention policy (archive >90d, delete 180d) | Admin Console policy change, needs joshdelos@ | `reports/scalable-herding-treehouse.md` Step 23 |
| Privilege carve-out list population (legal@/hr@ exempt attendees) | Ramona's judgment call, not a permissions task | `config/privilege_carve_out.json` (skeleton exists) |
| Restructuring Shared Drive folder layout into department-based top-level parents | User chose "keep current layout + tag" in clarifying Q3 | Optional Q3 2026 revisit |
| WF-12 PEM migration to $vars (CRED-004) | Security follow-up, unrelated to Drive governance | Handoff doc §Deferred Security |
| Consent disclosure expansion to past events | N7 explicitly decoupled as "legal insurance only" | `reports/scalable-herding-treehouse.md` D1 |

---

## 9. Open Follow-ups for Ramona

Items to surface in the handoff conversation, not blockers for this plan:

1. **Privilege carve-out ownership** — Ramona or Josh populates `config/privilege_carve_out.json` with legal@/hr@ patterns? Current skeleton has `_status: "DEFAULT SKELETON — joshdelos@ to populate"`. Natural fit to transfer to Ramona once she's oriented.
2. **Shared Drive audit cadence** — quarterly member review? Who runs it? Put on Ramona's operational calendar.
3. **What "leadership" means for `/Meet Recordings/` access** — Track 2.3 removes non-PM/non-leadership shares, but the SOP doesn't define "leadership" crisply. Ramona to define (e.g., CEO, COO, Head of Ops, Head of Sales).
4. **Shared Drive for future ingestion** — if WF-05 is rebuilt in Step 24 to watch the CAIO Shared Drive rather than `/Clients/` paths, the owning_department mapping in Track 3 becomes live config rather than documentation. Flag for Ramona so she expects it later.

---

## 10. Execution Summary (TL;DR)

1. **In Google Drive UI**: Add ramona@ as Manager on CAIO Shared Drive → promote teams@ to Manager → demote caioguide@ and tina@ to Content manager. (Track 1)
2. **In teams@ Drive UI**: Share `/Meet Recordings/` with ramona@ as Editor, clean non-PM shares. (Track 2)
3. **In this repo**: Append sections to two existing docs capturing the new state and the two-surface mental model. One commit per file. (Track 4)
4. **Verify**: UI screenshot + n8n MCP read-only check + git diff review. (Section 7)

Nothing in this sequence touches n8n workflows, service account credentials, Pinecone data, or BigQuery. WF-11 continues running on its 30-minute cycle throughout.

---

*Plan file v1.0 — 2026-04-16. Author: Claude Code session on branch `feature/wf-11-meet-recording-sync`.*
