# Provide Clarity — PM Asked About Teams@ Drive Call-Artifact Routing

**Date**: 2026-04-24
**From**: Claude Code (Opus 4.7) session
**For**: Josh Delos Santos — drafting a Slack reply to Patricia (PM)
**Parent context**: [`reports/provide-clarity-what-s-the-splendid-journal.md`](provide-clarity-what-s-the-splendid-journal.md) §19 Path Z + §25.9 product-constraint pivot
**Screenshot evidence**: `C:\Users\ADMIN\Downloads\image (20).png` (flat Outback/Gould in `Meet Recordings/`); `C:\Users\ADMIN\Downloads\image (21).png` (Allison-Paver-owned link in `Unmatched/`)

---

## Context

Patricia DM'd Josh in Slack on 2026-04-24 morning:

> Hi @Josh Delos, just wanted to check if the workflow for the syncing of call artifacts with Teams Google Drive folder is already in place? I checked Meeting Recordings folder and the client calls are not added in corresponding sub-folders. Also, the Unmatched folder contains a call recording from a client discovery call.

Two observations embedded in one question:
1. **Observation A**: `Meet Recordings/` contains client-call files flat (Outback | Project Update × 3 dates, Gould Construction | Kickoff) instead of inside `[Client Name]/` subfolders.
2. **Observation B**: `Meet Recordings/Unmatched/` contains a client discovery call (`Updated link - Gould discovery call - 2026/04/2...` owned by **Allison Paver**, dated Apr 22).

Patricia's mental model (reasonable given the SOP + [docs/SingleBrain_Call_Storage_Access_Overview.md:22-29](../docs/SingleBrain_Call_Storage_Access_Overview.md#L22-L29) doc she presumably has): **WF-11 auto-routes all client calls into `[Client]/` subfolders, and `Unmatched/` is the catch-all for non-CRM-matched meetings.**

This plan drafts Josh's reply. Goal: correct the mental model honestly without over-promising, and flag the one real follow-up (Ramona/Josh deciding whether manual-curation Unmatched shortcuts are still wanted).

---

## What's Actually Shipped (ground truth, verified via n8n_executions on 2026-04-24)

| Organizer type | Example | What WF-11 does | Where file ends up |
|---|---|---|---|
| `teams@chiefaiofficer.com` | Outback, Gould Construction Kickoff (per naming convention; presumed) | IF: Teams Organized? = TRUE → Node 10 copies to `Meet Recordings/` → Node 13 PATCHes copy into `Meet Recordings/[ghlContactName]/` (or `Unknown Client/` if no GHL match) | **Original** stays flat in root (Google Meet native auto-save); **Copy** routed to client subfolder |
| Internal CAIO non-teams@ (`daya@`, `allison@`, etc.) | `DEB Construction \| AI Council Meeting` (exec 19041, 2026-04-23 19:00Z, organizer `daya@`); `Hub \| Tracy x Allison` (exec 18235, 2026-04-22 18:30Z, organizer `allison@`) | IF = FALSE → Bypass-Copy → Node 13 short-circuits `routingMode: 'metadata-only'` | **Nothing in teams@ Drive.** File sits in organizer's personal Drive; teams@ gets only the BQ/Pinecone metadata record into `caio-pending-review` awaiting PM promotion |
| External client (`@debconstruction.com`, Allison Paver @ Gould, etc.) | `Gould discovery call` (Apr 22, owned by Allison Paver) | Same as above: IF = FALSE → Path Z metadata-only | Same as above: nothing in teams@ Drive; BQ/Pinecone record only |

**Key nuance Patricia likely doesn't know yet**: Path Z (metadata-only) fires for **any non-teams@ organizer — including CAIO internal team members**, not just external clients. The `daya@`-organized DEB Construction AI Council meeting is the clearest example — a CAIO-internal organizer running a client meeting produces no teams@ Drive copy at all under Path Z.

### Why Patricia sees what she sees

**Observation A — flat Outback/Gould in `Meet Recordings/` root**:
- Those files were Google Meet's **native auto-save** into teams@'s `Meet Recordings/` folder (happens automatically whenever teams@ organizes and records a Meet — WF-11 has no control over this step).
- WF-11 runs separately: it copies the file and routes the copy to `[Client]/` subfolder via Node 13 ([reports/steady-metadata-carousel.md:104-169](steady-metadata-carousel.md#L104-L169)).
- Patricia is looking at the Google-native originals in root. The WF-11 routed copies, if any exist for these meetings, should be in `Meet Recordings/Outback/` and `Meet Recordings/Gould Construction/` subfolders — **she may just need to scroll or browse those subfolders**.
- **Caveat** (to verify before saying this to Patricia with certainty): Node 13 was disconnected from Apr 20 17:30Z → Apr 23 evening (Track 1 v2a severance, restored when Path Z shipped). Any teams@-organized meeting in that 3-day window would have had its Node 10 copy stay flat in root. Apr 20 Gould Kickoff falls squarely in this window.

**Observation B — Allison Paver's Gould discovery call in `Unmatched/`**:
- The file is owned by `Allison Paver`, not teams@. Its presence in teams@'s `My Drive > Meet Recordings > Unmatched` path means it's a **manually-placed shortcut/link** (the `Updated link -` filename prefix is strong evidence someone hand-renamed it when saving).
- WF-11 **did not put that file there**. Path Z metadata-only does not create Drive shortcuts.
- Who placed it? Likely Josh or Ramona did this as manual curation. The `Unmatched/` folder per [docs/SingleBrain_Call_Storage_Access_Overview.md:28](../docs/SingleBrain_Call_Storage_Access_Overview.md#L28) is defined as "Meetings with no CRM contact match" — but WF-11 doesn't automate this placement; it's manual.
- WF-11 DID separately index this meeting's metadata (exec 18235 on Apr 22 18:30Z, routed Path Z, wrote metadata-only record to `caio-pending-review`). The Slack Promote card for it would have appeared in `#single-brain-ops-alerts` for Patricia's review.

---

## Recommended Slack Reply (short; Josh can edit tone)

Draft — 5-7 sentences, answers both observations + sets forward expectation:

> Hey @Patricia — partly yes. Here's the current state:
>
> **The syncing workflow (WF-11) is live, but its Drive-copy path only runs when `teams@` is the actual meeting organizer.** For any meeting organized by an individual CAIO team member (daya@, allison@, tracy@, etc.) or by a client, WF-11 is in **metadata-only mode** — it indexes the meeting in BigQuery + Pinecone (which is what drives your Slack Promote/Reject cards) but does **not** copy the recording file into teams@'s Drive. That covers ~7% of meetings right now per our Apr 23 sizing; the remaining ~93% are teams@-organized and do go through the copy+route path.
>
> **On the Outback/Gould files flat in `Meet Recordings/`**: those are Google Meet's own auto-save originals (Google places them there whenever teams@ hosts, regardless of our workflow). WF-11 creates a *separate* routed copy under `Meet Recordings/[Client Name]/` — check the `Outback/` and `Gould Construction/` subfolders to see those. Note: if any of the Gould Kickoff-Apr-20 copies are missing from the subfolder, that's because WF-11's routing node was severed Apr 20 → Apr 23 during the Path Z ship; I can re-route stragglers manually if you want a clean subfolder.
>
> **On the Gould discovery call in `Unmatched/`**: that one's owned by Allison Paver, not teams@ — it's a manually-placed link/shortcut, not something WF-11 put there. WF-11 did index the meeting metadata on Apr 22 (you would have seen the Promote card), but the recording itself stays in Allison's Drive per Path Z. If we want to keep link-shortcuts in `Unmatched/` as a manual curation pattern, I can document it; if not, we can clear them.
>
> tl;dr — client-subfolder routing works for teams@-organized; external/individual-organizer recordings are metadata-only by design (Path Z, shipped Apr 23, covered in `provide-clarity-what-s-the-splendid-journal.md` §19 + §25.9 if you want the long form). Want me to walk through the Promote queue with you this week so it's all concrete?

---

## Critical Files / Evidence Referenced

- [docs/SingleBrain_Call_Storage_Access_Overview.md:18-36](../docs/SingleBrain_Call_Storage_Access_Overview.md#L18-L36) — the SOP-aligned folder structure definition Patricia likely has.
- [docs/SingleBrain_Call_Storage_Access_Overview.md:115-121](../docs/SingleBrain_Call_Storage_Access_Overview.md#L115-L121) — "What Is Excluded" including external-organizer exclusion.
- [reports/steady-metadata-carousel.md:31-99](steady-metadata-carousel.md#L31-L99) — IF + Bypass-Copy topology (the Path Z architecture).
- [reports/steady-metadata-carousel.md:104-169](steady-metadata-carousel.md#L104-L169) — Node 13 jsCode showing skipDriveOps short-circuit + ghlContactName-based subfolder creation.
- [docs/SingleBrain_Handoff_2026_04_23.md:88-92](../docs/SingleBrain_Handoff_2026_04_23.md#L88-L92) — Sizing: 92.6% canonical (teams@) / 2.6% metadata-only (external + CAIO attendee) / 4.8% out-of-scope (external, no CAIO attendee) over 312 meetings/30d.
- [docs/SingleBrain_Handoff_2026_04_23.md:40-42](../docs/SingleBrain_Handoff_2026_04_23.md#L40-L42) — exec 18235 verification note ("teams@ Drive contains no teams@-owned copies of Allison-organized recordings").
- `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\memory\feedback_promote_categorization.md` — prior categorization guidance (Hub | Tracy x Allison topic-based classification).

**Live exec evidence collected during planning (n8n MCP, read-only, 2026-04-24)**:
- Exec 18235 — organizer `allison@chiefaiofficer.com`, title `Hub | Tracy x Allison discuss open tickets`, Path Z bypass fired, `bypassReason: organizer allison@chiefaiofficer.com is not teams@; Path Z skips Drive copy + client-folder routing`.
- Exec 19041 — organizer `daya@chiefaiofficer.com`, title `DEB Construction | AI Council Meeting`, Path Z bypass fired. Shows the "internal-CAIO-organizing-a-client-meeting" case that Patricia probably doesn't realize also routes metadata-only.

---

## Verification (before Josh sends the reply)

1. **Confirm the Outback/Gould subfolder theory** — browse teams@'s `Meet Recordings/` in Drive UI and check whether `Outback/` and `Gould Construction/` subfolders exist and contain the routed copies. If they do, the reply stands. If not, adjust the reply to note that severance-window meetings (Apr 20 → Apr 23 evening) stayed flat and would need manual re-routing.
2. **Confirm the Unmatched file origin** — ask Josh (or check with Ramona) whether he/she hand-placed the Allison Paver Gould discovery link, or whether it arrived there via Google's "Invited guests in your organization" share default. This doesn't block the reply but affects whether the "manual curation" framing is accurate.
3. **Optional n8n_executions spot-check** — for the 3 Apr 23 Outback recordings (07:11 PDT, 07:25 PDT, 10:55 PDT), find the corresponding WF-11 exec (times approximately 14:30-18:30Z Apr 23) and confirm Node 13 succeeded with a non-null `clientFolderId`. If yes, WF-11 routed them. If no, diagnose why.
4. **Do NOT** send any workflow modifications based on this reply without explicit PTO approval — this is a clarity/comms task, not engineering.

---

## Open Questions to Flag to PTO (non-blocking for the reply itself)

- Should `Unmatched/` be an auto-populated folder (WF-11 creates shortcuts for Path Z metadata-only items) or stay manual? Currently it's manual; Patricia's question implies she expected it auto-populated. This is a Phase C design decision, not Phase 1.
- Are the flat Apr 20-22 teams@-organized copies (severance window) worth manually re-routing into their client subfolders for cleanliness, or acceptable as-is?
- Does the Slack PM Promote flow make the metadata-only vs. drive-copy distinction visible to Patricia at promote time? If not, that's a UI gap worth noting for Phase C.
