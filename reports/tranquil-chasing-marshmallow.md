# Reply Plan — Patricia's Clarifications on Call Storage & Access Control Overview

**Artifact**: Slack-ready answer content for Patricia's 7 questions on [docs/SingleBrain_Call_Storage_Access_Overview.md](../docs/SingleBrain_Call_Storage_Access_Overview.md)
**Date**: 2026-04-16 (updated: round 2)
**Addressed to**: Patricia (PM) via Josh Delos Santos
**Status**: Draft — ready for Josh's review before sending

---

## Context

Patricia reviewed the 2026-04-15 stakeholder overview and replied in Slack with four clarifying questions — two about the "Legal / HR (privileged) → not stored" row, and two about the "Slack DM sent to Project Manager" PM-review step. Her questions surface three real topics that the current overview document under-explains:

1. **How privileged calls are actually identified** (not via title format alone, but via a 5-rule multi-factor carve-out).
2. **What additional confidentiality controls exist** beyond the binary "excluded / not excluded" split (the 4 sensitivity tiers + department segregation).
3. **Whether a Slack channel can replace the DM** (technically yes; operationally a trade-off).
4. **Whether teams@-recorded client meetings follow the same flow** (yes, they are the primary scope).

The goal of this plan is to produce a factually-grounded reply that Josh can send Patricia, plus flag any doc-level clarifications worth adding back to the overview so future readers don't ask the same questions.

---

## Grounded Answers to Each Question

### Q1 — "How are the calls defined? Do we have specific naming format for such calls?"

**Short answer**: No — exclusion is NOT based on a naming format. It's a **5-rule multi-factor check** evaluated against every calendar event by WF-12 before WF-11 ever looks at it.

**Detailed answer**:

The system identifies "Legal / HR privileged" meetings via [config/privilege_carve_out.json](../config/privilege_carve_out.json), which WF-12 (Calendar Event Watcher) evaluates on every event. If any rule matches, the event is tagged `sb_recording_exempt: true` in its calendar `extendedProperties`, and WF-11 (the recording ingestor) skips it entirely.

The 5 rules, in order:

| # | Rule | What It Matches | Current State (2026-04-16) |
|---|------|-----------------|----------------------------|
| 1 | **Exact attendee match** | Specific emails (e.g., `legal@`, `hr@`, named outside counsel) | **Empty list** — awaiting Josh's Step 4 population |
| 2 | **Attendee domain match** | Any attendee from a listed domain (e.g., `*@lawfirmname.com`) | **Empty list** — awaiting Josh's Step 4 population |
| 3 | **Opted-out attendee** | External attendees who emailed `privacy@chiefaiofficer.com` | Empty list — grows over time as requests come in |
| 4 | **Title pattern regex** | `/1:?1\|1on1\|performance review\|attorney.client\|privileged\|confidential (HR\|legal)\|exit interview\|disciplinary/i` (case-insensitive) | **ACTIVE** — this is the only rule firing today |
| 5 | **Exempt calendar ID** | Dedicated "privileged" calendar resource | Empty — most orgs don't use this |

Plus a **fail-closed safety net**: if rule evaluation errors for any reason (malformed regex, missing field, network error), the event defaults to `sb_recording_exempt: true` rather than being recorded. We'd rather miss-record than mis-record.

**There is NO requirement to prefix meeting titles with `[PRIVILEGED]` or follow any specific naming convention.** The title regex catches common phrases (e.g., a title containing "1:1", "performance review", "attorney-client privileged", "exit interview", "disciplinary") automatically.

**What Patricia should take away**:
- No naming convention is enforced on organizers.
- The current title regex catches the most common privileged-meeting phrasings.
- Attendee-based exclusion (rules 1 + 2) is the stronger guarantee — but the attendee and domain lists are **empty today** and need Josh to populate them via Step 4 of the human-prerequisites runbook ([docs/SingleBrain_Human_Prerequisites_Runbook.md](../docs/SingleBrain_Human_Prerequisites_Runbook.md)).

---

### Q2 — "Do we have other conditions in place for some of the confidential meetings that can't be shared to everyone?"

**Short answer**: Yes. Beyond the binary "privileged → excluded" rule, the system has **three additional layers of access control** for meetings that ARE stored.

**Detailed answer — three layers**:

**Layer 1 — Mandatory PM quarantine (no auto-access)**
Every stored meeting lands in the `caio-pending-review` Pinecone namespace first. No AI agent can query this namespace. Nothing becomes visible to any agent until the PM clicks Promote. (This is the step Patricia asked about in Q3.)

**Layer 2 — Four sensitivity tiers gate who can see what after approval** ([config/sensitivity_levels.md](../config/sensitivity_levels.md) + [config/agent_clearance_lookup.json](../config/agent_clearance_lookup.json))

| Tier | Who Can Query | Example Use |
|------|---------------|-------------|
| `public` | Basic agents | General client info |
| `internal` | Operational agents (Intake, Handoff, Assignment, Monitor) | Standard fulfillment + sales meetings |
| `restricted` | Director-level agents only | Escalations, exceptions, strategic reviews |
| `executive` | CEO agent + World Agent only | Cross-portfolio intelligence |

So a meeting flagged `sensitivity: restricted` at PM-review time is stored but invisible to operational agents. Only director-level agents can query it. This is how "confidential but shareable-to-some" meetings are handled.

**Layer 3 — Department segregation** (`owning_department` metadata field)

Each approved meeting carries an `owning_department` tag: `sales` / `fulfillment` / `operations`. Future query-interface logic can restrict sales agents to `owning_department = sales`, fulfillment agents to `owning_department = fulfillment`, etc. This is ready in metadata today; agent-side filtering ships with the next query-interface update.

**Additional exclusion rules (beyond privileged)** — WF-11 also auto-skips:
- Meetings before 2026-04-20 (Business Plus Drive storage cutoff)
- Meetings without a recording file (no `video/mp4` attachment)
- Meetings organized by someone outside `@chiefaiofficer.com` (the recording lives in their external Drive, which we can't access)

**What Patricia should take away**: "Confidential but not excluded" maps to **sensitivity tier at PM-review time**. The PM picks the tier when approving. If something needs director-level visibility, mark it `restricted`. If exec-only, mark it `executive`.

---

### Q3 — "Is this [the Slack DM] already in place? Can we use Slack channel instead of DM?"

**Part A — Is it in place?**

**Yes.** WF-11 was activated on 2026-04-15 and includes Node 18b ("Slack PM Notification") which posts an interactive Block Kit message with **Promote** and **Reject** buttons on every quarantined recording. The WF-11b-Commands webhook (n8n workflow ID `NfLSIdqasBabiPWx`) handles the button clicks and moves records between namespaces. Both workflows are ACTIVE in production.

Source confirmation: [docs/SingleBrain_Handoff_2026_04_15.md:70–80](../docs/SingleBrain_Handoff_2026_04_15.md) and [reports/shimmying-churning-quasar.md:250–256](shimmying-churning-quasar.md).

**Part B — Can we use a Slack channel instead of DM?**

**Yes, it's technically easy** — a single parameter change on Node 18b (swap user-ID target for a channel ID). Slack's interactive buttons fire the same webhook whether sent to a DM or a channel, so WF-11b-Commands needs no code changes.

**But there's a privacy trade-off worth flagging**:

| Option | Who Sees Pre-Approval Metadata | Trade-off |
|--------|-------------------------------|-----------|
| **DM to PM** (today) | PM only | Maximum quarantine isolation. PM is single point of failure if OOO. |
| **Post to `#ops-alerts`** | Everyone in `#ops-alerts` (ops team, engineering, etc.) | Broad visibility of unreviewed meeting titles + attendees. Could expose client names or sensitive topics *before* a PM decides whether the meeting should be visible at all. Not recommended. |
| **Post to a narrow private channel** (e.g., `#recording-review-queue` with 2–3 reviewer members) | Only reviewers | Best of both — visibility for backup/redundancy without broadcasting pre-approval metadata. **This is the recommended option if you want channel-based review.** |

**Recommendation to Patricia**: If the motivation is *visibility of the review queue* (e.g., so Josh has a backup reviewer when OOO, or leadership wants to see SLA on approvals), create a new restricted private channel with only the PM + 1–2 designated reviewers. Don't use `#ops-alerts` — it exposes pre-approval metadata to too wide an audience and weakens the SOP §4.5 "PM reviews before sharing" boundary.

**Effort to change**: ~15 minutes of n8n work on Node 18b + Slack channel creation + member assignment.

---

### Q4 — "Does this also apply for client meetings recorded directly with teams@chiefaiofficer.com account?"

**Short answer**: **Yes — client meetings under `teams@` are the PRIMARY scope.** They go through the identical quarantine → PM review → promote flow as every other meeting.

**Detailed answer**:

The Single Brain system reads `teams@chiefaiofficer.com`'s calendar **exclusively** ([overview doc line 128](../docs/SingleBrain_Call_Storage_Access_Overview.md)). The relevant pipeline:

1. **WF-07 Calendar Ingestion** → reads `teams@`'s calendar (pivoted to `teams@` on 2026-04-13 per SOP §3).
2. **WF-12 Calendar Event Watcher** → polls `teams@`'s calendar every 3 min for new events; tags privileged ones exempt.
3. **WF-11 Meet Recording Sync** → polls `teams@`'s calendar every 30 min; ingests recordings for non-exempt events.

Every client meeting hosted via `teams@` (Fulfillment calls, Sales calls, client reviews — whatever uses the teams@ Meet link per SOP §3) enters WF-11. Each one lands in `caio-pending-review`, fires the PM DM, waits for approval.

**What's tagged**:

| Meeting Type | `owning_department` | Default `sensitivity` | Same PM Review? |
|-------------|---------------------|----------------------|-----------------|
| Client Fulfillment call | `fulfillment` | `internal` | Yes |
| Client Sales call | `sales` | `internal` | Yes |
| Sensitive client escalation | `operations` | `restricted` | Yes (PM marks `restricted`) |
| Internal team meeting | `operations` | `internal` | Yes |

**What would cause a client meeting to be skipped**:
- Organizer is external (someone outside `@chiefaiofficer.com`) — we can't access their Drive
- Title matches the privileged regex (unusual for client meetings, but e.g., "Attorney Client Review with Frazer" would be exempted)
- No recording attached (didn't actually record)
- Dated before 2026-04-20

**What Patricia should take away**: The system is purpose-built around `teams@` as the canonical recording host. Every client call recorded via `teams@` goes through PM review before any agent sees its metadata. There is no separate handling track for client meetings.

---

## Suggested Reply to Patricia (Josh can paste)

> Hi Patricia — great questions. Answering inline:
>
> **Q1 — How are privileged calls defined? Specific naming format?**
>
> There's no naming format required. WF-12 auto-tags a meeting as exempt if ANY of these apply:
> - A specific email (e.g., `legal@`, `hr@`, a named attorney) is on the attendee list
> - An attendee is from a privileged domain (e.g., outside counsel firm)
> - The title matches common privileged phrasings (case-insensitive): "1:1", "performance review", "attorney-client privileged", "confidential HR", "confidential legal", "exit interview", "disciplinary"
> - The attendee has opted out via `privacy@chiefaiofficer.com`
> - A dedicated "privileged" calendar hosted the event (we don't use this today)
>
> Plus a fail-closed rule: if the check errors for any reason, we default to EXEMPT (skip recording) rather than risk a mistake.
>
> One note: the attendee-email and attendee-domain lists are currently empty — I need to populate them (Step 4 of the prerequisites runbook). Today only the title-pattern rule + fail-closed are actively catching privileged meetings.
>
> **Q2 — Other conditions for confidential meetings that can't be shared to everyone?**
>
> Yes — three layers for meetings that ARE stored:
>
> 1. **Mandatory PM review**: every meeting quarantines until I click Promote. No AI agent sees it beforehand.
> 2. **Sensitivity tiers at approval time**: I tag each meeting `public` / `internal` / `restricted` / `executive`. Restricted meetings (escalations, strategic reviews) are visible only to director-level agents. Executive meetings only to the CEO agent + World Agent.
> 3. **Department tagging**: every meeting carries `owning_department` (sales / fulfillment / operations). The query interface will enforce that sales agents only see sales meetings, fulfillment only sees fulfillment, etc.
>
> Plus automatic skips: pre-Apr-20 meetings, meetings with no recording, meetings organized by someone outside @chiefaiofficer.com.
>
> **Q3 — Is the Slack DM in place? Can we use a channel instead?**
>
> Yes, it's live — every quarantined meeting sends a DM with Promote/Reject buttons. I've received them since WF-11 activated 2026-04-15.
>
> Switching to a Slack channel is technically straightforward (15-min change). But I'd recommend NOT using `#ops-alerts` — that channel would expose unreviewed meeting titles and attendees to the whole ops team before I've approved them, which undermines the quarantine boundary.
>
> If the goal is visibility/backup-reviewer coverage, I'd suggest a new private channel (e.g., `#recording-review-queue`) with just 2–3 members (me + a designated backup + optionally you). That keeps the quarantine private but gives us redundancy. Want me to set that up?
>
> **Q4 — Does this apply to client meetings recorded with teams@?**
>
> Yes — those are exactly what the system is built for. Every client meeting recorded via `teams@` (per SOP §3) flows through WF-11 → PM review → promote. Client Fulfillment calls get `owning_department: fulfillment`, Sales calls get `owning_department: sales`, and I approve each one with a sensitivity level before any agent sees the metadata.
>
> Happy to walk through any of this live if helpful.

---

## Recommended Overview-Doc Updates (optional, separate work)

If Josh wants to prevent future readers from asking the same questions, three small additions to [docs/SingleBrain_Call_Storage_Access_Overview.md](../docs/SingleBrain_Call_Storage_Access_Overview.md):

1. **After the table at line 34 (the "Legal/HR — Not stored" row)**, add a short paragraph: *"Exclusion is automatic and rule-based (see 'What Is Excluded' below), not dependent on a naming convention. Organizers do not need to prefix titles with `[PRIVILEGED]` or similar."*
2. **After the "What Is Excluded" section (line 120)**, add a cross-reference: *"For meetings that ARE stored, visibility is further controlled by sensitivity tier (see 'Access Tiers') and department tag (see 'Department Segregation')."*
3. **At line 70 (the PM Slack DM line)**, note: *"Currently sent as a DM to the PM; can be migrated to a private reviewer channel if team coverage requires it."*

These are 3–5 sentences total — a 10-minute update. Not required to reply to Patricia, but reduces repeat questions from other stakeholders.

---

## Critical Files Referenced (for Josh's own verification)

| Claim in the reply | Source file | Lines |
|--------------------|-------------|-------|
| 5-rule privilege carve-out | [config/privilege_carve_out.json](../config/privilege_carve_out.json) | 7–18 |
| Title-pattern regex content | [config/privilege_carve_out.json](../config/privilege_carve_out.json) | 11 |
| Attendee lists currently empty | [config/privilege_carve_out.json](../config/privilege_carve_out.json) | 7, 9 |
| Fail-closed default | [config/privilege_carve_out.json](../config/privilege_carve_out.json) | 17 |
| Sensitivity tiers (4) | [config/sensitivity_levels.md](../config/sensitivity_levels.md) | — |
| Agent clearance mapping | [config/agent_clearance_lookup.json](../config/agent_clearance_lookup.json) | — |
| PM DM is live (Node 18b) | [reports/shimmying-churning-quasar.md](shimmying-churning-quasar.md) | 250–256 |
| WF-11/WF-11b-Commands active | [docs/SingleBrain_Handoff_2026_04_15.md](../docs/SingleBrain_Handoff_2026_04_15.md) | 70–80 |
| teams@ is the exclusive calendar target | [docs/SingleBrain_Call_Storage_Access_Overview.md](../docs/SingleBrain_Call_Storage_Access_Overview.md) | 128 |
| External-organizer exclusion | [docs/SingleBrain_Call_Storage_Access_Overview.md](../docs/SingleBrain_Call_Storage_Access_Overview.md) | 118 |
| Step 4 (populate attendee lists) owed by Josh | [docs/SingleBrain_Human_Prerequisites_Runbook.md](../docs/SingleBrain_Human_Prerequisites_Runbook.md) | — |

---

## Verification (how to confirm the reply before sending)

1. **Confirm `config/privilege_carve_out.json` state matches** — check that `exempt_attendees` and `exempt_attendee_domains` are indeed empty and the title regex is active. If Josh populated Step 4 between now and the reply, update Q1 accordingly.
2. **Confirm WF-11 + WF-11b-Commands are still ACTIVE** — run `mcp__n8n-direct__n8n_list_workflows` and verify both `IVkTrwmXcpuGDu6J` and `NfLSIdqasBabiPWx` show as active.
3. **Confirm the DM has actually fired at least once** — check Josh's Slack DMs for a bot message from WF-11 with Promote/Reject buttons. If it hasn't fired yet, Q3 answer should read "configured and ready" rather than "live and received".
4. **Confirm no client meetings have been wrongly excluded** — spot-check `caio-pending-review` for a recent client meeting. If none appear, check WF-11 execution history (`mcp__n8n-direct__n8n_executions action=list workflowId=IVkTrwmXcpuGDu6J limit=5`) to see what's been processed.

If any verification step fails, update the reply to reflect actual state before sending.

---

## Follow-up Decisions Patricia's Reply Will Surface

These are likely next decisions the team will need to make based on Patricia's follow-ups:

- **Create `#recording-review-queue` private channel?** (Yes/no; if yes, with what members)
- **Populate the `exempt_attendees` + `exempt_attendee_domains` lists** (Step 4) — Patricia's Q1 is a good prompt to escalate this
- **Update the overview doc** with the three clarifications listed above
- **Test a sensitivity-tier walkthrough with Patricia** — walk her through promoting one meeting as `restricted` vs `internal` so she sees the gate work end-to-end

---

---

# Round 2 — Patricia's Follow-up Questions (same Slack thread)

Patricia's second message contains two new numbered questions plus a third request (migration estimate):

- **Q5**: How do we *set* a call as legal/HR/confidential so the automation knows to skip it? Do organizers need to do something when scheduling?
- **Q6**: Can we auto-grant folder permissions to the designated officer per client subfolder (restrict the parent `Meeting Recordings/` but grant per-subfolder)?
- **Q7**: How long to build a one-time migration that copies all existing recordings from individual `@chiefaiofficer.com` users into `teams@`'s folder?

---

## Q5 — "How do we set if the call is legal/HR/confidential? Do we have to do something when scheduling?"

**Short answer**: For the most common cases, **organizers don't have to do anything special** — the system detects privileged meetings automatically. For edge cases, organizers can include a keyword in the meeting title.

**How the auto-detection works (already live)**:

The system evaluates every calendar event against 5 rules ([config/privilege_carve_out.json](../config/privilege_carve_out.json)). If ANY rule matches, the meeting is tagged `sb_recording_exempt` and WF-11 never touches it.

| Rule | How It Works | Current State |
|------|-------------|---------------|
| **Title keywords** | If the meeting title contains: "1:1", "1on1", "performance review", "attorney-client", "privileged", "confidential HR", "confidential legal", "exit interview", "disciplinary" (case-insensitive) | **ACTIVE now** |
| **Specific attendee email** | If a listed person (e.g., `legal@`, an attorney's email) is on the invite | **Skeleton ready — Josh needs to populate the list** (Step 4) |
| **Attendee domain** | If anyone from a listed domain (e.g., `@lawfirm.com`) is invited | **Skeleton ready — Josh needs to populate** |
| **Opted-out external** | If an external participant has opted out via `privacy@chiefaiofficer.com` | Empty — grows over time |
| **Exempt calendar** | If the event lives on a dedicated privileged calendar | Empty — most orgs don't use this |

**Safety net**: If the system can't evaluate an event for any reason (error, missing data), it defaults to EXEMPT — skip rather than risk recording.

**What about Google Calendar's "Private" toggle (the lock icon)?**

**Not currently a trigger.** Marking a meeting "private" in Google Calendar only hides it from free/busy lookups — it does NOT tell WF-12 to skip it. If Patricia's team is used to using the "Private" toggle for confidentiality, this is a gap worth acknowledging. Adding `visibility: "private"` as a 6th exclusion rule in WF-12 is feasible but requires a code change.

**Practical guidance for organizers**:

| Scenario | What to Do |
|----------|-----------|
| Legal call with attorney | Just invite the attorney — once their email is in the carve-out list, automatic. Until then, include "privileged" or "attorney-client" in the title. |
| HR 1:1 / performance review | Title naturally contains "1:1" or "performance review" — auto-caught by regex. |
| Exit interview / disciplinary | Title naturally contains these words — auto-caught. |
| Board prep or investor call | NOT in the default regex. Add to title regex (Josh can update config), OR include "confidential" in the title. |
| Edge case: a meeting that should be exempt but has a generic title and no listed attendees | Add "confidential" or "privileged" anywhere in the title. This is the manual escape hatch. |

**We have a ready-made template for Josh**: [docs/SingleBrain_Privilege_Carve_Out_Template.md](../docs/SingleBrain_Privilege_Carve_Out_Template.md) — a fill-in-the-blanks worksheet that populates the attendee/domain lists. Completing this is Step 4 of the human-prerequisites runbook and is the single highest-impact action to strengthen the carve-out.

---

## Q6 — "Can we auto-grant permission to the designated officer per client folder, and restrict the parent?"

**Short answer**: Yes, it's technically feasible. The SA has the `drive` DWD scope needed to manage permissions. But it requires building a new automation — nothing like this exists today.

**How teams@ Drive works currently**:

- `teams@`'s My Drive (not a Shared Drive) hosts `Meet Recordings/ > [Client Name]/ > Recording.mp4`
- The overview doc recommends restricting `teams@` Drive access to "PM + leadership only"
- Today: whoever has access to `teams@`'s Drive sees everything under `Meet Recordings/`
- There is no per-client-subfolder permission grant

**Can you share a subfolder without sharing the parent?**

**Yes, on My Drive.** Google Drive allows individual folder sharing independently of parent folders. The designated officer would get a "Shared with me" link to `Meet Recordings/Frazer/` without seeing `Meet Recordings/DEB/` or the parent folder's other contents.

This is a key difference from Shared Drives, where membership access flows top-down. With teams@'s My Drive, folder-level permissions are fully independent.

**What would the automation look like?**

An n8n workflow (could be part of WF-11 or a standalone WF-14) that:
1. **Triggers** when WF-11 creates a new client subfolder (Node 13 already creates these via `drive.files.create`)
2. **Looks up** the designated officer for that client (from GHL CRM contact record, or a simple JSON mapping)
3. **Calls** `drive.permissions.create(fileId=<subfolder>, role=reader, type=user, emailAddress=<officer>)` impersonating `teams@`
4. **Optionally**: sends the officer a Slack message with the folder link

**Scope check**: The SA already has `https://www.googleapis.com/auth/drive` via DWD ([docs/SingleBrain_DWD_Scope_Audit.md](../docs/SingleBrain_DWD_Scope_Audit.md), scope #3) — this covers `permissions.create`. No new GCP provisioning needed.

**Restricting the parent**: To lock down the parent `Meet Recordings/` folder, Josh would remove any existing broad shares on that folder in Drive UI, leaving only `teams@` (owner) + PM. Then per-subfolder grants give each officer access to only their client folder.

**What Patricia should know**: This is buildable but is a **new workflow** (not an existing feature). It should be scoped and planned after WF-11 stabilizes. Complexity is moderate — the hard part is the officer-to-client mapping (where does "Frazer's designated officer is patricia@" live?).

---

## Q7 — "How long to create a one-time migration of all existing recordings into teams@ folder?"

**Short answer**: The scope depends on variables we'd need to clarify. Here's what we know and what we'd need to pin down before committing to a timeline.

**What the migration would do**:

Impersonate each of the 46 active `@chiefaiofficer.com` users via DWD → search their Drive for Meet recordings → copy or move them into `teams@`'s `Meet Recordings/` folder structure.

**What's already in place**:
- SA has full `drive` DWD scope — can impersonate any domain user and access their Drive files
- WF-11's existing PATCH-addParents pattern is proven (used for new recordings daily)
- Admin Directory scope lets us list all 46 users programmatically (WF-12 already does this)

**Key variables that affect scope**:

| Variable | Affects | Needs Clarification |
|----------|---------|---------------------|
| **Volume**: how many total recordings across 46 users? | API call count, runtime, Drive storage delta | Run a dry-run count first |
| **Copy vs. Move**: should originals stay in users' Drives or be removed? | If copy: doubles storage. If move: users lose their local copies. | Patricia/Josh to decide |
| **Client matching**: should migrated recordings be sorted into client subfolders, or dumped into a single backfill folder? | If sorted: need CRM lookup per recording (complex). If bulk: fast but unorganized. | Patricia/Josh to decide |
| **Date range**: all recordings ever, or only from a specific date? | Volume, and whether pre-2026-04-20 recordings need metadata ingestion too | Patricia/Josh to decide |
| **Metadata ingestion**: should migrated recordings also go through WF-11's quarantine → PM review flow? | If yes: significant additional work (embedding, Pinecone upsert, PM review per recording). If no: just a file consolidation. | Patricia/Josh to decide |

**Recommended approach** — two phases:

1. **Phase A — Dry-run inventory** (prerequisite): Build a lightweight n8n workflow that impersonates each user, counts their Meet recordings (files with `mimeType = video/mp4` in a `Meet Recordings` folder or matching Meet-recording naming patterns), and outputs a spreadsheet: user, file count, total size, date range. This gives Patricia/Josh the data to make Phase B decisions.

2. **Phase B — Execute migration**: Based on dry-run results and the Copy/Move/Sort decisions above, build the migration workflow. Pattern: iterate users → iterate recordings → `files.copy` (or `PATCH addParents`) → optionally sort into client subfolders.

**Why not give a fixed time estimate**: The runtime difference between "12 recordings across 3 users, bulk copy, no metadata" and "2,000 recordings across 46 users, sorted into 40 client folders, with full WF-11 metadata ingestion" is an order of magnitude. The dry-run inventory is the fastest way to get to a real number.

**What Patricia should know**: The groundwork is already laid (DWD scope, Drive API pattern, user-listing automation). The practical next step is Phase A (the inventory) so we can see what we're working with before committing to a timeline for Phase B.

---

## Suggested Reply to Patricia — Round 2 (Josh can paste)

> Hi Patricia — more great questions. Let me answer each one:
>
> **Q1 — How do we flag a call as legal/HR/confidential?**
>
> Short version: **organizers don't need to do anything special** for most cases. The system auto-detects based on:
> - **Meeting title keywords** (already active): if the title contains "1:1", "performance review", "attorney-client", "privileged", "confidential HR/legal", "exit interview", or "disciplinary", it's automatically skipped.
> - **Attendee identity** (ready to configure): once I populate the carve-out list with specific legal/HR email addresses and law firm domains, any meeting with those attendees is automatically skipped.
>
> For edge cases (a meeting with a generic title and no listed privileged attendees), the organizer can add "confidential" or "privileged" anywhere in the title — that's the manual escape hatch.
>
> Important note: Google Calendar's "Private" toggle (the lock icon) does **not** trigger the skip. Only the methods above work today. If we want "Private" to count as an exclusion trigger, that's a small code change we can add.
>
> I still need to complete Step 4 — populating the attendee/domain lists. That's the strongest layer and it's not configured yet. I'll get that done this week.
>
> **Q2 — Auto-grant per-client folder access to the designated officer?**
>
> Yes, this is buildable. The setup would be:
> 1. Restrict the parent `Meet Recordings/` folder to PM + leadership only (remove any broad shares)
> 2. Build an automation that grants the designated officer view-only access to just their client's subfolder when it's created
>
> The designated officer would see only their client's folder in "Shared with me" — not the parent folder or other clients' folders. Google Drive supports this natively for personal (My Drive) folders.
>
> What we'd need from you: a mapping of which officer is designated for which client (e.g., Patricia → Frazer, someone else → DEB). This could be a simple spreadsheet or pulled from GHL.
>
> This would be a new workflow — I'd suggest we plan it after the current WF-11 stabilization is complete.
>
> **Q3 — Migration of existing recordings into teams@ folder**
>
> The infrastructure for this is already in place (we can access every user's Drive via the service account). But before I can give a timeline, I'd want to run a quick inventory first:
> - How many total recordings exist across the 46 users?
> - What's the total size?
> - What date range are we looking at?
>
> I'd suggest we start with a dry-run that produces a spreadsheet (user, recording count, total size) — that takes minimal effort and gives us the data to plan the actual migration. We'd also need to decide:
> - **Copy or move?** Copy keeps originals in users' Drives but doubles storage. Move is cleaner but users lose their local copies.
> - **Sort into client subfolders or bulk into one folder?** Sorting is cleaner but requires matching each recording to a client.
> - **Should migrated recordings also go through the PM review flow**, or is this just a file consolidation?
>
> Once we have those answers + the inventory, I can give you a concrete scope. Want me to kick off the dry-run inventory?

---

## Updated Critical Files Referenced

| Claim in the reply | Source file | Lines |
|--------------------|-------------|-------|
| (Round 1 sources — unchanged) | | |
| Carve-out template (Step 4 fill-in) | [docs/SingleBrain_Privilege_Carve_Out_Template.md](../docs/SingleBrain_Privilege_Carve_Out_Template.md) | full doc |
| Calendar "Private" NOT a trigger | [config/privilege_carve_out.json](../config/privilege_carve_out.json) | no `visibility` field present |
| SA has full `drive` DWD scope | [docs/SingleBrain_DWD_Scope_Audit.md](../docs/SingleBrain_DWD_Scope_Audit.md) | 29 (scope #1) |
| 46 active users in domain | Memory: `project_business_plus_upgrade.md` | "46 active users" |
| WF-11 PATCH addParents pattern | [docs/SingleBrain_DWD_Scope_Audit.md](../docs/SingleBrain_DWD_Scope_Audit.md) | 87–89 |
| WF-12 lists domain users | [docs/SingleBrain_DWD_Scope_Audit.md](../docs/SingleBrain_DWD_Scope_Audit.md) | 113 |
| Carve-out fail-closed default | [config/privilege_carve_out.json](../config/privilege_carve_out.json) | 17 |

---

## Updated Follow-up Decisions

Round 1 decisions (unchanged):
- Create `#recording-review-queue` private channel?
- Populate carve-out attendee/domain lists (Step 4) — now doubly urgent given Patricia's Q5
- Update overview doc with three clarifications
- Test sensitivity-tier walkthrough with Patricia

Round 2 additions:
- **Add "Private" calendar visibility as a 6th exclusion trigger?** (Q5 gap — small code change in WF-12 Node 8)
- **Build per-client-subfolder permission automation (WF-14)?** Requires officer-to-client mapping source decision (GHL? spreadsheet?)
- **Run dry-run recording inventory across 46 users** (Phase A for Q7 migration) — prerequisite before committing to migration timeline
- **Copy vs. Move decision** for migration (storage vs. cleanliness trade-off)
- **Metadata ingestion scope** for migrated recordings (file consolidation only, or full WF-11 quarantine flow?)

---

*Plan v2.0 — 2026-04-16. Covers both rounds of Patricia's questions. Next action: Josh reviews, runs verification steps, sends combined reply to Patricia in Slack.*
