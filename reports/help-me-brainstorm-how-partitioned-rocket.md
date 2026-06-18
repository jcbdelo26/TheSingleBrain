# Folder Structure for Call Recordings — Brainstorm + Spec

**Status**: APPROVED (post-/simplify cleanup 2026-04-27); ready for staged implementation
**Branch**: `feature/wf-11-meet-recording-sync`
**Date opened**: 2026-04-27
**Author**: Claude (Opus 4.7) under PTO direction

> ⚠️ **READER ORIENTATION**: this document accumulated across 3 review rounds (Codex R1, Subagent Verification, Codex R2 + R3). The **authoritative spec** is the *Round 4 Authoritative Spec* section near the bottom. Earlier sections preserve the audit trail of how each decision was reached but are **superseded** where they conflict with Round 4. SOP Deviation entries reference round numbers for rationale traceability.

> ⛔ **2026-04-29 EVENING — ROUND 4 LOCK C2-M6 AT RISK; PIVOT PROPOSED**
>
> Today's bootstrap dry-run (workflow `uGrfgBsBz7HYuDMG`) empirically falsified the central data assumption underpinning Round 4's `client_id`-keyed canonicalization: across 2,500 GHL contacts surveyed via the `/contacts/?locationId=...` list endpoint, **zero have populated `customFields[]`**. The Phase 1 cutover spec's Node 12c jsCode (which extracts `customFields[].key === 'client_id'`) cannot resolve a client_id under these conditions.
>
> **/co-validate** (Codex + Claude, 2026-04-29 evening) recommended pivoting to **email-domain-as-canonical-key**, derived from `organizer_email` + `participant_emails` in `conference_ledger`, with companyName as display metadata only. This restores the C2-M6 "only-with-historical-activity" intent (active orgs ~10-30; not 2,500 contacts) but reframes the canonical key from a GHL custom field to a server-derived domain.
>
> Round 4 lock C2-M6 is now AT RISK pending:
> 1. Probe of `/contacts/search/duplicate?email=<known-CAIO-client>` to verify whether customFields populate via the SEARCH endpoint (Node 11b's actual code path) — apples-to-apples test
> 2. If probe confirms customFields absent: Round 5 amendment block specifying domain-key extraction in Node 12c, BQ schema migration on `client_folder_registry`, new R1 + R3 cycle
> 3. New SOP Deviation #N+2 logged for the canonicalization pivot
>
> Round 4 plan body remains in effect for non-canonicalization decisions (folder structure, P1, P2 DDL — all PASSED). Only the `client_id` canonicalization key is at risk.
>
> Canonical truth: see [`write-a-skill-that-reflective-puddle.md`](write-a-skill-that-reflective-puddle.md) §"2026-04-29 Addendum" + §"Decision Pending — REVISED after /co-validate".

---

## Context

**Why this exists.** Ramona (Head of Ops) and PTO want a structured Drive layout under team@chiefaiofficer.com's "Meeting Recordings" folder (`1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`) so that:

1. Every recording the team can access is filed into a per-client subfolder (named after the client) OR into an "Unmatched" folder if no client can be associated.
2. Access can be granted at the client-folder level (selective ACL) rather than at the file level.
3. Originals on call-organizer personal Drives are not modified — the team folder holds *copies*.

The folder layout described is:
```
team@chiefaiofficer.com  ▸  My Drive  ▸  Meeting Recordings/   (1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD)
   ├── <Client A>/        ← matched: title contains "[Client A] | <meeting type>"
   ├── <Client B>/        ← matched
   ├── …
   └── Unmatched/         ← internal meetings, intros to non-clients, anything we can't match
```

**What already exists in WF-11 today (verified via Phase-1 exploration):**

| Capability | Status | Source of truth |
|---|---|---|
| Per-client subfolder under `1wrrM…06eD` — TWO per-person subfolders observed live: `Paul Jacobson` (created ~Apr 21), `Nikki Macleod` (~Apr 23) | ✅ LIVE in Node 13 | `reports/steady-metadata-carousel.md` §3-§5; verified via Drive screenshot 2026-04-27 |
| `files.copy` (organizer-impersonated DWD JWT) into the parent folder | ✅ LIVE in Node 10 | `provide-clarity` line 52 |
| Path Z bypass for non-teams@ organizers — metadata-only, no Drive copy | ✅ LIVE since 2026-04-23 | `steady-metadata-carousel.md` §3 |
| GHL contact match for client identity (attendee-email lookup, Node 11b) | ✅ LIVE | `SingleBrain_Implementation_Plan.md` line 178-179 |
| Title pipe-parse `[client name] \| [meeting type]` | ❌ NOT IMPLEMENTED in code (grep returned 0 hits) but **IS** the live human convention — observed in production titles: `Outback \| Project Update`, `Gould Construction \| Kickoff`, `DEB \| AI Council Call`. Internal meetings like `CAIO Lunch and Learn` use no pipe. | Drive screenshot 2026-04-27 |
| "Unmatched" folder | ✅ **EXISTS in production** (corrected from earlier table — created ~Apr 14). Empty or contains overflow from severed matched-path. | Drive screenshot 2026-04-27 |
| **Track 4 backlog at folder root** — ~30 days of unfiled files. Every recent April Recording + Notes-by-Gemini pair sits at the root of `1wrrM…06eD`, not inside any subfolder. Direct consequence of Deviation #3 severing matched-path since 2026-04-20. | ⏳ **PENDING** (this plan consumes Track 4 scope) | Drive screenshot 2026-04-27 |
| `pending_classification` retry queue | ⏳ PRE-SPEC (Phase 2, R1-applied) | `reports/phase-2-atomic-prespec.md` |
| `sb_category` (human-classified by Patricia via Slack Promote) | ✅ LIVE | `Admin_Data_Handling_Guide.md` ~line 45 |

**Implication.** This is an enhancement, not a greenfield design. The work splits into 3-4 candidate scope tiers and a handful of independent design decisions (matching signal, conflict resolution, retroactive re-filing, ACL strategy, dedupe behavior). The interview below resolves them one at a time.

---

## Interview Log

> **Format per question**: question → my recommended answer → rationale → user answer (filled in as we go) → DECISION.

### Q1 — Universe of meetings this folder structure covers

**Asked**: 2026-04-27.
**Recommended**: B over time, A first. (Phase 1 = teams@-organized only + Unmatched. Phase 2 = extend to CAIO-domain organizers via Path Z reversal for internal hosts. Phase 3 = external organizers — DEFERRED, depends on §25.9.3 ratification.)
**User answered**: Continue → adopts recommendation.
**DECISION**: A first, then B as a separate atomic apply. C explicitly out of scope unless §25.9.3 changes. **Phase B requires its own R7 privacy review and a Deviation log entry** because it changes who-can-see-what about CAIO-internal-organized meetings.

### Q2 — Matching signal + folder-name granularity

**Asked**: 2026-04-27.
**First recommendation (over-engineered, withdrawn)**: Title-parse PRIMARY + GHL fallback + alias map + Slack conflict resolver. User flagged this as too complex.
**Revised recommendation (simplest sustainable)**:
- **Signal**: GHL-only (the contact-match Node 11b already does). No title parsing in code.
- **Granularity**: per-organization (e.g., `Gould/`, not `Paul Jacobson/`). The `client_id` custom field on the matched contact resolves to the canonical org name; GHL is single source of truth.
- **Title format `[Client] \| [meeting type]`**: stays as a team convention for human readability. Code does NOT parse it.
- **Unmatched**: anything where GHL doesn't return a single clean client match — including no GHL match AND multi-org match.
- **Multi-org tiebreak**: → Unmatched + light Slack note. Don't auto-guess.

**User answered**: *(pending — awaiting confirmation of the revised recommendation)*
**DECISION**: *(pending)*

**Implications locked by this answer**:
- Engineering surface = one IF branch + one field-resolution change inside Node 13. No alias map, no title-parser, no conflict-resolver UI.
- Existing per-person subfolders ("Paul Jacobson", etc.) become the Q-migration question (Q4 or later).
- Title-parse can still be captured as INFORMATIONAL metadata (e.g., for `meeting_type` enrichment) without affecting routing — deferred sub-question.

---

## Open Threads
- [x] Q1 — Scope: A first (teams@-organized + Unmatched), B later (CAIO-domain organizers), C deferred
- [~] Q2 — Matching signal: GHL-only, per-org granularity, title is human convention not code (pending confirmation)
- [ ] team@ vs teams@ typo confirmation
- [ ] Title pipe-parse vs GHL-contact-name as canonical client signal
- [ ] Unmatched folder semantics (terminal vs holding-pen)
- [ ] Retroactive re-filing on PM Promote reclassification
- [ ] Conflict resolution: title says "Gould" but GHL match says "Gould Holdings"
- [ ] ACL strategy: who gets read on which client folder, and how is that source-of-truthed?
- [ ] Idempotency / dedupe: re-runs of same conferenceId
- [ ] How non-teams@ organizers are handled (Path Z reversal vs status quo)
- [ ] Whether this rides Phase 2 atomic apply or ships separately
- [ ] Migration: do we backfill the ~30 days already in the system?

---

## Co-Validate Review (R2 Codex + Self) — 2026-04-27

### Codex review summary (verified)

| # | Severity | Finding | Verification | Disposition |
|---|---|---|---|---|
| CX-1 | CRITICAL | Phase A doesn't actually satisfy the brief — internal CAIO organizers (Patricia, Ramona) currently go down Path Z metadata-only path with no Drive copy. Bundling A+B required. | Verified via earlier Phase-1 exploration of `steady-metadata-carousel.md`. | **ACCEPT** — promote my S1 to critical. Phase A+B ship together. |
| CX-2 | CRITICAL | Identity model wrong: routing on `ghlContactName` (display string) when canonical key is `client_id`. Use `client_id → folderId` registry; folder name is presentation only (e.g., `[client_id]_[org_name]`). Survives renames, dedups, per-person-vs-per-org drift. | Verified — PRD references `client_id` as canonical at `docs/superpowers/specs/2026-04-06-single-brain-prd.md:181, 511`. | **ACCEPT** — replaces my Q2 framing. The whole "X/Y/Z title-parse trichotomy" was solving the wrong problem. |
| CX-3 | CRITICAL | ACL on `teams@` *personal* Drive is structurally weak — mailbox-share, not Shared Drive role. If selective per-client ACL is the brief's actual goal, this needs Shared Drive or service-owned permission surface. | Verified at `SingleBrain_Admin_Data_Handling_Guide.md:132, 141` ("teams@ mailbox holders + explicit shares"). | **ACCEPT** — promote my C4 to critical. Shared Drive migration becomes part of the plan, not a footnote. |
| CX-4 | CRITICAL | Node 14 PATCH `/files/null` is a known broken branch for unmatched metadata-only items. Must be fixed before Unmatched logic is layered on top. | Verified at `SingleBrain_SOP_Deviations.md:372` (Deviation #4 residual risk v) and `gate-1-prep-verification.md:78`. Currently masked by `continueOnFail:true`. | **ACCEPT** — promoted to **prerequisite P1** of this plan. Adds an IF-node-before-Node-14 short-circuit on `skipDriveOps`. |
| CX-5 | CRITICAL | Idempotency cannot stay on `staticData.processedFiles` — only persists on workflow SUCCESS. Empirical evidence: ~360 duplicate BQ rows per conference + ~1 orphan file per poll during Apr 20-21 incident. Move to durable pre-copy claim keyed on `conferenceId:fileId` using existing insertId pattern. | Verified at `SingleBrain_SOP_Deviations.md:175, 268`. Track 3 / Phase C.5c on roadmap for ~2026-04-27 week. | **ACCEPT** — promoted to **prerequisite P2** of this plan. May overlap with already-planned Track 3 work. |
| CX-S1 | SIMPLIFICATION | Kill title parsing entirely. Route only on "exactly one canonical GHL `client_id` match"; otherwise Unmatched. | — | **ACCEPT** — supersedes Q2 X/Y/Z trichotomy. Title is a human convention, not a routing input. |

### Codex's architectural reframe (accepted)

**This is a storage-identity problem, not a title-parsing problem.** The plan reorients around four primitives:

1. **`client_id → folderId` registry** — a BQ table (or equivalent) mapping canonical GHL client_id to a Drive folder id. Folder *identity* is the registry row; folder *name* is presentation only (e.g., `[client_id]_[org_name]`, sortable + rename-safe).
2. **Durable pre-copy claim** — before Node 10's `files.copy`, write a claim row to BQ keyed on `conferenceId:fileId` using insertId-pattern dedup. Replaces `staticData.processedFiles`. Idempotent under retries.
3. **Exact-match GHL routing** — exactly one canonical GHL `client_id` matched across attendees → file under that client's folder via the registry. Zero matches OR multiple distinct matches → Unmatched.
4. **Service-owned ACL surface** — Shared Drive (or equivalent), with group-based per-client membership mirrored from GHL. Personal-Drive mailbox-share model is retired.

### My review — issues Codex didn't catch (kept)

| # | Severity | Finding | Disposition |
|---|---|---|---|
| ME-1 | MAJOR | Multi-org match → Unmatched mishandles legitimate multi-stakeholder meetings (e.g., "Acme + Beta merger discussion"). Need primary-client logic (most-matched attendees, or GHL-deal-attached). | **KEEP** — Codex's "exactly one match → file" rule is correct as a *strict default* but needs a tiebreak ladder to avoid false-Unmatched. Open question to user. |
| ME-2 | MAJOR | Reclassification cascade — Patricia Slack-Promote from `client_fulfillment` to `internal` requires moving the file across folders (`files.update` with `addParents`/`removeParents`) AND re-evaluating ACL. Q4 underestimates this. | **KEEP** — feeds into Q4 design. With registry approach, becomes "update registry row + move file"; cleaner than name-based but still real work. |
| ME-3 | MINOR | TOCTOU race on `files.list` → `files.create` for first-time client folders. n8n parallelism makes double-create possible. | **KEEP** — registry approach naturally fixes this: registry row lookup is a single read; folder creation happens once on bootstrap, not per-meeting. Codex's reframe absorbs this. |
| ME-4 | MINOR | Sanitization edge cases — client names with `/`, `:`, emojis, RTL chars. | **KEEP** — registry approach makes this a one-time bootstrap concern (sanitize once when registering), not a per-meeting concern. |

### Issues from my Phase-2 review subsumed by Codex's reframe

- **My C1 (migration mis-scoped)**: registry seeded from existing folders eliminates split-brain. Old `Paul Jacobson/` folders get a registry entry pointing to the same physical folder; new files land in the canonically-keyed folder; cutover is gradual via display-name update.
- **My C2 (ACL deferred)**: Codex CX-3 promotes ACL strategy (Shared Drive) to a top-level architecture decision, not a deferred Q5.
- **My C5 (three-bucket GHL resolution)**: Codex's "exactly one match" rule collapses bucket 2 (contact exists but no client_id) and bucket 3 (no contact) into a single Unmatched bucket — operationally simpler. Differentiation can live as metadata in the BQ row, not folder structure.

---

## Revised Plan Skeleton (post-co-validate)

**Architecture**:
1. `client_id → folderId` registry (BQ table) keyed on canonical GHL `client_id`.
2. Migration substrate: **Shared Drive** (new) replacing teams@'s personal Drive folder for the team-access surface.
3. Durable pre-copy claim (BQ-backed, insertId-keyed) replacing `staticData.processedFiles`.
4. Exact-match GHL routing in Node 13; Unmatched as fallback.

**Prerequisites (must ship first)**:
- **P1**: Node 14 short-circuit on `skipDriveOps` (Deviation #4 residual v fix). 1-IF-node atomic apply.
- **P2**: Durable pre-copy claim (Track 3 / Phase C.5c). Already on roadmap; pull forward or coordinate.

**Phase 1 (this plan)** — bundles former Phase A + B:
- Provision Shared Drive `Meeting Recordings` (or repurpose existing folder + start Shared Drive migration).
- Build `client_id → folderId` registry; seed from existing GHL clients + existing per-person folders.
- Modify Node 13 to use registry lookup on canonically-matched `client_id` (replaces `ghlContactName` lookup).
- Reverse Path Z bypass for `@chiefaiofficer.com`-domain organizers.
- Add Unmatched routing branch (post-P1 fix to Node 14).
- R7 privacy review for the CAIO-domain-organizer extension.

**Deferred to follow-up plans**:
- External-organized meetings (§25.9.3 still ratified as boundary).
- Reclassification-cascade file moves (ME-2).
- Multi-org-meeting tiebreak refinement (ME-1) — start with Unmatched, refine after observing volume.

**Open decisions remaining**:
- O1: ✅ **REVISED 2026-04-27 (post-approval)** — Stay on personal Drive `1wrrM…06eD`. Shared Drive deferred to follow-up plan. Brief's "selective access granting" partially achievable via per-subfolder shares on personal Drive — boundary leaks through teams@ mailbox membership but acceptable given Phase 1 velocity priority. Documented as known ACL debt.
- O2: ✅ Pull P2 forward (closed earlier per V-5).
- O3: ✅ Strict Unmatched + Patricia-Promote (closed earlier).

**O1 revised cascade effects (post-Shared-Drive-skip)**:
- V-2 (Shared Drive membership for impersonated identities): **MOOT** — no Shared Drive.
- V-3 (`supportsAllDrives=true` on Node 10 + Node 14): **MOOT** — personal Drive doesn't need this flag.
- V-11 (two-tier membership model): **MOOT** — no Shared Drive.
- V-12 (Vault retention re-establishment): **MOOT** — existing personal Drive 180-day auto-delete continues.
- ME-1 multi-org leakage: regresses slightly (no Shared Drive ACL safety net) but mitigated by O3's strict-Unmatched rule.
- ME-2 reclassification: regresses to current complexity (file move within personal Drive resets nothing but explicit grants persist).
- Legacy per-person subfolder migration: simpler — files stay within the same Drive, just reorganized into client-named subfolders. No cross-Drive move needed.
- C2-M4 (pre-Path-Z files §25.9.3 audit): **STILL APPLIES but weaker** — files stay in same Drive with same teams@-mailbox access; only the subfolder placement changes. Still warrants delete-not-migrate for non-CAIO-organizer files because filing them into client-named folders signals "this is for that client" even without ACL change.

---

## Subagent Verification Round (R3-equivalent) — 2026-04-27

Fresh-context reviewer ran after Codex co-validate and self-review. **Verdict**: ISSUES_FOUND, 12 findings (4 critical, 5 major, 3 minor) + 2 simplifications.

### Findings table

| # | Sev | Finding | Disposition |
|---|---|---|---|
| V-1 | CRITICAL | DWD-impersonated `files.copy` for non-teams@ CAIO organizers (Patricia, Ramona, Allison) is **unverified**. Path Z exists precisely because we never tested this. The plan assumes "reverse Path Z" is a one-line IF flip, but it depends on DWD scope working for non-teams@ organizers' personal Drives — which has never been empirically confirmed. | **ACCEPT** — added as **P3 V0 probe** (must run before any IF-condition change). For a known non-teams@ CAIO organizer, attempt DWD-impersonated `files.get` + `files.copy` on their most recent auto-recorded meeting. If 403 → identify gap before code change. |
| V-2 | CRITICAL | DWD-impersonated `files.copy` *into a Shared Drive* requires the impersonated user be a Shared Drive **member** (or have explicit Contributor grant), in addition to the SA having access. Per-organizer membership not currently designed. | **ACCEPT** — added to Shared Drive provisioning checklist: every `@chiefaiofficer.com` organizer + teams@ must be Shared Drive member with at least Contributor role at provisioning time. Verified before Node 10 destination ID is updated. |
| V-3 | CRITICAL | **Node 14 also needs `supportsAllDrives=true`**, not just Node 10. Plan only addressed Node 10. Without this on Node 14, Unmatched-folder reparenting silently 404s into Shared Drive root (suppressed by `continueOnFail:true`). | **ACCEPT** — Node 14 PATCH gets `supportsAllDrives=true` as part of Shared Drive cutover. Added to migration checklist. |
| V-4 | CRITICAL | Live-system migration race: WF-11 polls every 30 min; the window between "old files migrated" and "Node 10 destination ID updated" is a dual-write zone. ALL hardcoded `teamsFolderId` references (Node 10 + Node 14 + any others) must change atomically. | **ACCEPT** — migration cutover gets a named atomic-step sequence: (1) pause WF-11 scheduler, (2) inventory all node parameters referencing `1wrrM…06eD`, (3) bulk-move existing files, (4) update all node parameters in one MCP `update_partial_workflow` call, (5) re-enable scheduler. Added inventory step to plan. |
| V-5 | MAJOR | GHL outage at routing time → meeting permanently filed Unmatched even though it's a known client. Without P2 (durable retry queue), this is permanent mis-filing. **O2 becomes load-bearing.** | **ACCEPT** — closes O2: pull P2 forward into this plan. Without P2, GHL-outage-induced mis-filing is unrecoverable until ME-2 reclassification logic ships, and that's also deferred. |
| V-6 | MAJOR | Per-contact vs per-organization confusion not resolved. The brief's "Gould" example is org-level; today's "Paul Jacobson" subfolder is contact-level. Two GHL contacts at same company today get different folders if registry is keyed on `contact_id`. | **ACCEPT** — registry data model decision: registry key = **GHL organization-level identifier** (`ghlOrganizationName` or `client_id` if GHL exposes a company-tier object); folder display name = company name. Two contacts at same company share one registry entry. Bootstrap migration must merge legacy per-person folders into per-company folders. |
| V-7 | MAJOR | "Moving file across folders within Shared Drive doesn't reset ACL" — true for *inherited* permissions only, FALSE for **explicit file-level grants**. If a recording was directly shared with someone (which the brief asks for via "selective granting"), reclassification leaves the explicit grant intact → cross-client leakage via stale grants. | **ACCEPT** — corrects ME-2 simplification claim. Reclassification cascade design must include explicit-grant revoke step alongside the file move. Added as ME-2 design requirement. |
| V-8 | MAJOR | R7 privacy review listed as a Phase 1 item but not sequenced as a **gate before apply**. Phase 2 pre-spec already established R7-as-gate pattern. | **ACCEPT** — R7 repositioned: must complete + return PASS before the IF-node condition changes to include CAIO-domain organizers. R7 surface explicitly: Shared Drive ACL model, DSAR implications of Shared Drive vs personal Drive, retention TTL. |
| V-9 | MAJOR | Migration mechanism unspecified. `files.copy` creates new file IDs (existing `conference_ledger.drive_file_id` rows go stale); Drive's "Move to Shared Drive" preserves IDs but requires teams@ ownership. Either way, BQ ledger backfill is needed. | **ACCEPT** — migration spec adds: (a) mechanism = Drive UI "Move to Shared Drive" if teams@ owns all files (preserves IDs); fallback to `files.copy` + ledger backfill if not. (b) BQ `conference_ledger.drive_file_id` backfill is a named migration step. |
| V-10 | MINOR | P1 framing — Node 14 PATCH /files/null is a **correctness** fix, not a crash fix (`continueOnFail:true` already swallows the 404). Risk of being deprioritized as "doesn't crash". | **ACCEPT** — P1 description updated: "correctness fix; without it, Path Z metadata-only items reach Node 14 and silently mis-route. Easy to deprioritize as 'doesn't crash' — don't." |
| V-11 | "STRUCTURAL" (overstated) | "Shared Drive ACL is drive-scoped, not folder-scoped" — therefore brief's "Mike sees only Gould" is supposedly impossible. | **OVERRIDE** — *Partially wrong.* Google supports per-folder grants to **non-members** of a Shared Drive: Mike isn't a Shared Drive member but is granted Viewer on `Gould/` only. Works. *But the reviewer's underlying concern is real*: the **membership model** must be explicit. Plan now specifies: Shared Drive *members* = small admin set (e.g., teams@, Patricia, Ramona, Josh) who see everything; *folder-level guests* = per-client teammates with non-member grants on specific folders. Documented as a Shared Drive provisioning step. |
| V-12 | MINOR | Retention policy: 180-day auto-delete on personal Drive does **not** transfer to Shared Drive. Requires Vault rule or Drive Label retention. Not re-establishing it = GDPR breach of documented retention promise. | **ACCEPT** — migration checklist adds: re-establish 180-day retention on Shared Drive via Vault rule or Drive Label *before* migration starts. Document enforcement mechanism. |

### Simplifications considered

- **S-V1**: Registry is over-engineered — could be a Code-node lookup against GHL at routing time. **DECLINE for Phase 1**: cross-workflow access (WF-12, future WF-13) and GHL rate-limit isolation justify the BQ table. Acknowledged as a real cost; kept.
- **S-V2**: Defer Shared Drive migration entirely; ship folder structure on personal Drive first. **DECLINE**: user explicitly chose Shared Drive after understanding the tradeoffs (O1 decision made post-clarification). Reviewer's argument was largely premised on V-11 being structural — but V-11 is overstated, so the basis weakens.

### Issues that flow into open decisions

- **O2** (pull P2 forward): **CLOSE → YES**. V-5 makes it load-bearing. P2 ships in this plan, not deferred.
- **O3** (multi-org tiebreak): refined by V-7. Strict-Unmatched is fine for routing, but the explicit-grant lifecycle question (set + revoke) becomes part of any future tiebreak refinement. Recommend keeping strict-Unmatched as Phase 1 default; primary-client logic deferred per ME-1.

---

## Revised Plan Skeleton (post-verification)

**Architecture** (unchanged):
1. `client_id → folderId` registry — keyed on GHL **organization-level** identifier (V-6).
2. Substrate: **Shared Drive** with explicit two-tier membership model (V-11 override): admin members + folder-level guests.
3. Durable pre-copy claim (BQ-backed, insertId-keyed) — **pulled forward into this plan** (O2 closed by V-5).
4. Exact-match GHL routing in Node 13; Unmatched fallback.

**Prerequisites (must ship first, in order)**:
- **P1**: Node 14 IF-node short-circuit on `skipDriveOps` (correctness fix per V-10). 1-IF-node atomic apply.
- **P2**: Durable pre-copy claim (Track 3 / Phase C.5c). **Pulled into this plan** per V-5.
- **P3 (NEW)**: V0 DWD probe for non-teams@ CAIO organizers per V-1 — empirically verify `files.copy` works for at least one non-teams@ CAIO organizer's personal Drive before the IF-condition change.

**Phase 1 atomic apply** — bundles former Phase A + B:
- Pre-cutover: Shared Drive provisioning (V-2: organizer membership; V-11: two-tier membership model; V-12: retention policy).
- Pre-cutover: registry table + bootstrap (V-6: organization-keyed; merge per-person legacy folders into per-company entries).
- Pre-cutover: BQ `conference_ledger.drive_file_id` backfill plan + migration mechanism decision (V-9).
- Cutover (atomic, scheduler paused): inventory all hardcoded folder IDs (V-4) → bulk move existing files → update all node parameters in one MCP call.
- Code changes: Node 10 + Node 14 add `supportsAllDrives=true` (V-3). Node 13 switches to registry lookup. IF condition extended to `endsWith @chiefaiofficer.com` (post-P3 + post-R7 PASS, V-8).
- R7 privacy review — **gate, not parallel** (V-8).

**Deferred to follow-up plans**:
- External-organized meetings (§25.9.3 boundary).
- Reclassification cascade with explicit-grant revoke (ME-2 + V-7).
- Multi-org-meeting primary-client tiebreak (ME-1).

---

## Final Spec

### Notification unique-identifier contract (prior-pattern aligned)

The new Unmatched-folder branch surfaces meetings to Patricia via Slack using the **existing Single Brain bot Promote-card pattern** (`Promote: Client` / `Promote: Internal` / `Reject` buttons; namespace `caio-pending-review`; live example visible in `single-brain-ops-alerts` channel). To avoid building a parallel Promote handler, the new notifications **must** reuse the existing identifier contract. Three identifiers, each with an established prior:

| Identifier | Format | Prior pattern | Role in this plan |
|---|---|---|---|
| **Notification dedupe key** | `${conferenceId}:${meetingDate}` | Established 2026-04-21 by `Dedup External-Org Alert` node (SOP Deviation #2). 60-day TTL trim. Stored in `staticData.externalOrgAlertsSeen`. [`SingleBrain_Handoff_2026_04_21.md:85`](docs/SingleBrain_Handoff_2026_04_21.md#L85) | Dedupes Slack notifications across polls. New Unmatched notifications use this **same key** under a new staticData map `unmatchedAlertsSeen` (parallel construction; same TTL; same fail-open `continueErrorOutput` pattern). |
| **Pinecone vector ID** | Per `config/chunking_config.json:18` pattern (Fathom: `fathom_[transcript_id]_chunk_[index]`; Meet by extension: `meet_${conferenceId}_chunk_${index}` — verify exact format at R3). Stored in `conference_ledger.pinecone_record_ids` (REPEATED STRING). [`art_17_erasure_test_runbook.md:48`](active/verification/art_17_erasure_test_runbook.md#L48) | The **canonical handle** the existing Promote handler (WF-11b-Promote) uses to upsert quarantine→canonical. New Unmatched records get the same vector-ID format, written to the same `caio-pending-review` namespace, with the same handler contract. **No Promote handler modification required.** |
| **Slack action `value`** | JSON: `{"recordId":"<pinecone_vector_id>","conferenceId":"<id>","meetingDate":"<YYYY-MM-DD>","routingReason":"<enum>"}` | Existing Slack action plumbing in `WF-11b-Promote`. | New notifications add `routingReason` to disambiguate the new branch. The handler reads `recordId` (existing field) and ignores unknown fields gracefully — backward-compatible. |

**Routing reason enum** (NEW Pinecone metadata field on the quarantine record, also echoed in the Slack `action.value`):

- `matched_pending_review` — existing path (matched to GHL but `sb_category` not yet set)
- `unmatched_no_ghl_match` — NEW Phase 1 — no GHL contact found in attendees
- `unmatched_multi_org_match` — NEW Phase 1 — ≥2 distinct GHL client_ids matched (per O3 strict-Unmatched rule)

Patricia's Slack card renders different copy per `routingReason` (e.g., "Recording not matched to GHL contact: …" for `unmatched_no_ghl_match`, matching the live example in the screenshot) but the Promote/Reject button payload structure is identical to the existing pattern — same handler, same Pinecone upsert path, same BQ ledger update.

**Why this matters**: the user explicitly flagged that "we have a prior single brain notification regarding routing data to Pinecone" and asked the plan to honor a unique identifier. Reusing the live `${conferenceId}:${meetingDate}` dedupe key + Pinecone vector ID format means:
- Zero new handler code in `WF-11b-Promote`
- Existing Slack-card UX patterns (sensitivity / department / namespace fields, button layout) are inherited as-is
- Patricia's existing muscle memory — Promote: Client / Promote: Internal / Reject — works on the new Unmatched cards from day 1
- DSAR / retention / Art. 17 audit paths flow through the same `pinecone_record_ids` column already covered by the runbook

**R3 verification step (added)**: empirically confirm the production Pinecone-vector-ID format by reading one live record from `caio-pending-review` before drafting the new notification's record-ID generator. If the format diverges from `meet_${conferenceId}_chunk_${index}`, match production exactly.

### Decision summary

| Decision | Answer | Source |
|---|---|---|
| Q1 — Scope | Phase A+B bundled (teams@ + all CAIO-domain organizers); external deferred per §25.9.3 | CX-1 |
| Q2 — Matching signal | GHL exact-match on canonical organization-level identifier; title is human convention only | CX-S1 + V-6 |
| O1 — Substrate | New Shared Drive with two-tier membership model (admin members + folder-level guests) | User 2026-04-27 |
| O2 — Durable claim | P2 pulled forward into this plan (BQ-backed, insertId-keyed) | V-5 forced closure |
| O3 — Multi-org rule | Strict Unmatched + Patricia-Promote manual resolution | User 2026-04-27, inherits [feedback_promote_categorization](C:/Users/ADMIN/.claude/projects/e--The-Single-Brain/memory/feedback_promote_categorization.md) prior |

### Architecture

```
GHL contacts ──┐
               ▼
        Node 11b (existing)
               │
               ▼
        Node 12b "Matched?" → main[1] FALSE → Node 14 "Route to Unmatched"
               │ main[0] TRUE
               ▼
        Node 12c "client_id resolution"  (NEW — exact-match or Unmatched)
               │
               ▼
        Node 12d "BQ pre-copy claim" (NEW — insertId-keyed claim row; idempotent)
               │
               ▼
        IF "Drive copy authorized?" (extends Path Z's current IF — endsWith @chiefaiofficer.com)
               │ TRUE                                  │ FALSE
               ▼                                       ▼
        Node 10 (modified — Shared Drive,           Bypass-Copy (existing — metadata-only)
        supportsAllDrives=true)
               │
               ▼
        Node 13 "Route to Client Folder"
        (modified — registry lookup on resolved client_id)
               │
               ▼
        Downstream: Pinecone, BQ ledger
```

### Modified / new node inventory

| Node | Action | Notes |
|---|---|---|
| Node 10 — Copy to Teams Drive | MODIFY | Add `supportsAllDrives=true`. Update `parents:[]` to point at new Shared Drive's `Meeting Recordings` root folder ID (set during cutover). |
| Node 12b — Matched? | UNCHANGED | Existing TRUE/FALSE branch preserved. |
| Node 12c — client_id resolution | NEW | Code node. Reads matched contacts from Node 11b, resolves to set of distinct GHL organization identifiers. If exactly 1 → emit `routedClientId`. If 0 or ≥2 distinct → emit `routedClientId:null` and route via Node 12b FALSE branch. |
| Node 12d — BQ pre-copy claim | NEW | HTTP Request to BQ `tabledata.insertAll` with insertId = `${conferenceId}:${fileId}`. Replaces `staticData.processedFiles`. NOT NULL fields explicit per CLAUDE.md BQ streaming-insert rule. |
| Path Z IF condition | MODIFY | Was `organizerEmail === 'teams@chiefaiofficer.com'`. Becomes `organizerEmail.endsWith('@chiefaiofficer.com')`. **Gated on P3 V0 probe + R7 PASS.** |
| Node 13 — Route to Client Folder | MODIFY | Replace `ghlContactName` lookup with registry lookup on `routedClientId`. `files.list` against registry's persisted `folderId` rather than name search. |
| Node 13a — processedFiles dedup | DELETE (or repurpose) | Replaced by Node 12d BQ claim. Surgical removal as part of P2. |
| Node 14 — Route to Unmatched | MODIFY | (a) IF-node short-circuit on `skipDriveOps OR copiedFileId == null` (P1 fix). (b) Add `supportsAllDrives=true` (V-3). (c) Update destination Unmatched folder ID to new Shared Drive's `Unmatched/` subfolder ID. |

### Critical files / tables to be created / modified

- **NEW**: BigQuery table `client_folder_registry` — schema: `client_id STRING NOT NULL`, `display_name STRING`, `shared_drive_folder_id STRING NOT NULL`, `created_at TIMESTAMP NOT NULL`, `merged_from_legacy_folder_ids STRING REPEATED`. Seeded during cutover.
- **NEW**: BigQuery table `precopy_claim` — schema: `claim_key STRING NOT NULL` (= `${conferenceId}:${fileId}`), `claimed_at TIMESTAMP NOT NULL`, `worker_exec_id STRING`. insertId pattern provides idempotent claim.
- **MODIFY**: BigQuery `WF-BQ-Audit-Insert` workflow — `VALID_TABLES` allowlist gets `client_folder_registry` and `precopy_claim` added. Coordinate with Phase 2's pending VALID_TABLES update.
- **MODIFY**: `conference_ledger` — backfill `drive_file_id` rows whose old IDs change post-migration (V-9). Run as a one-shot BQ DML migration.
- **NEW**: Drive Shared Drive — working name "CAIO Meeting Recordings". Members: teams@, Patricia, Ramona, Josh (admin tier — Manager). Vault retention rule: 180-day auto-delete (V-12).

### MCP op sequence (atomic cutover-day apply)

Pre-cutover (separable atomic applies, can ship over multiple days):
1. **P1 apply** (1 op): add IF-node before Node 14 with `skipDriveOps OR copiedFileId == null` short-circuit.
2. **P2 apply** (~6 ops): create `precopy_claim` BQ table; update `WF-BQ-Audit-Insert.VALID_TABLES`; insert Node 12d after Node 12c position; delete/repurpose Node 13a; smoke-test idempotency.
3. **P3 V0 probe** (manual / non-MCP): empirically verify DWD `files.copy` works for one non-teams@ CAIO organizer's recording. Document outcome in SOP Deviations.
4. **Shared Drive provisioning** (manual / Workspace admin): create Shared Drive; add admin members; configure Vault retention; provision `Unmatched/` subfolder; collect new folder IDs.
5. **Registry bootstrap** (~5 ops): create `client_folder_registry` BQ table; populate from GHL clients dump; seed legacy per-person folder IDs into `merged_from_legacy_folder_ids` for the matching company.

Cutover day (single atomic MCP `update_partial_workflow` — scheduler must be paused first):
6. Update Node 10 `parents` to new Shared Drive root folder ID.
7. Add `supportsAllDrives=true` to Node 10.
8. Add `supportsAllDrives=true` to Node 14.
9. Update Node 14 destination to new `Unmatched/` folder ID.
10. Insert Node 12c (`client_id resolution`).
11. Modify Node 13 jsCode to use registry lookup keyed on `routedClientId`.
12. Modify Path Z IF condition to `endsWith('@chiefaiofficer.com')`.
13. Re-enable scheduler.
14. Run BQ ledger backfill DML.

Estimated ops: ~18-22 in the cutover apply. Pre-cutover ops: ~12 across P1/P2 + bootstrap.

### Review plan (per CLAUDE.md verification discipline)

- **R1 — subagent code-mechanics review** of full MCP payload pre-apply (mandatory).
- **R2 — Codex co-validate** of the full Phase 1 plan (the present document already passed this round; re-run after Final Spec is locked, before MCP submission).
- **R3 — pre-apply MCP payload review** of cutover-day op block (mandatory; reads live WF-11 jsCode and verifies find/replace correctness).
- **R7 — privacy-compliance-checker** as a **gate**, not parallel (V-8). Surface: Shared Drive ACL model, DSAR implications, retention policy, two-tier membership. Must return PASS before cutover.

### Post-apply verification

1. WF-11 next 30-min poll: status=success, all expected nodes execute, `precopy_claim` row written, no duplicate copies on second poll.
2. Routing smoke test: synthetic teams@-organized meeting with one matched Gould attendee → file lands in Shared Drive `Gould/` (registry-resolved).
3. Routing smoke test: synthetic CAIO-organized (Patricia) meeting with mixed attendees → file lands per Path Z reversal + exact-match.
4. Multi-org smoke test: synthetic meeting with attendees from two distinct GHL orgs → file lands in Unmatched.
5. Path Z metadata-only verification (existing pattern): non-CAIO-domain organizer → unchanged metadata-only behavior.
6. ACL smoke test: add a folder-level guest grant on `Gould/` for a non-Shared-Drive-member email; verify guest sees only `Gould/`, not other client folders.
7. BQ `conference_ledger.drive_file_id` backfill verification: spot-check 10 migrated recordings — file ID in BQ matches Shared Drive file ID.

### Rollback payload

- **Track 1 v2a-style stopgap** (single MCP call): `removeConnection Node 12b → Node 13` to dead-end the matched path (existing pattern from Deviation #3).
- **Full Phase 1 rollback**: pre-apply state captured via `n8n_get_workflow` snapshot → `update_partial_workflow` with reverse delta. Pre-apply, store the rollback delta in `reports/path-rocket-rollback-payload.json`.
- **Shared Drive rollback**: revert Node 10 + Node 14 destination IDs to `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`. Existing teams@ personal Drive folder retained read-only for 30 days post-cutover; final delete only after stability confirmed.

### Existing-files Migration & Drive Cleanup (consumes Track 4 scope)

**Scope** (verified via 2026-04-27 Drive screenshot of `teams@chiefaiofficer.com > My Drive > Meet Recordings`):

| Surface | Contents | Migration target |
|---|---|---|
| Folder root `1wrrM…06eD` | ~30 days of unfiled `Recording` + `Notes by Gemini` pairs (Mar 27 → Apr 24). Track 4 backlog from Deviation #3. | Each pair classified → company subfolder OR `Unmatched/` |
| Legacy subfolder `Paul Jacobson/` | Files keyed to contact "Paul Jacobson" | Files moved into the company subfolder for whoever Paul Jacobson works for in GHL. Folder retained as legacy alias in registry's `merged_from_legacy_folder_ids`. Empty folder deleted post-cutover. |
| Legacy subfolder `Nikki Macleod/` | Files keyed to contact "Nikki Macleod" | Same pattern — registry-resolved to her GHL company. |
| Legacy subfolder `Unmatched/` | Pre-existing unmatched bucket | All files moved into new Shared Drive `Unmatched/`. Folder retained as registry alias for ID stability; emptied; deleted post-cutover. |

**Pairing rule**: every meeting produces TWO artifacts that share a title prefix `<MeetingTitle> - YYYY/MM/DD HH:MM PDT - {Recording \| Notes by Gemini}`. Recording and Notes-by-Gemini for the same meeting **must move together to the same destination folder** — they're one logical record. Pair them on `<MeetingTitle> - YYYY/MM/DD HH:MM PDT` prefix match before any move operation.

**One-shot classification ladder** (for migration only — does NOT replace the ongoing exact-match GHL routing rule from CX-S1):

For each Recording+Notes pair at the folder root or in a legacy subfolder:

1. **Title pipe-parse** — split title on first ` | `; if left side non-empty, that's the **candidate client name**. (Migration-only fallback. Justified: we don't have GHL match data captured for these older files; the title is the only retroactive signal.)
2. **Legacy folder hint** — if the file is currently in `Paul Jacobson/` or `Nikki Macleod/`, look up that contact in GHL → resolve to GHL organization → that's the candidate.
3. **Calendar-event lookup** — read the timestamp from the title (e.g., `2026/04/24 09:53 PDT`); look up the corresponding calendar event in `WF-12.calendar_events` history; resolve attendees → GHL match → company.
4. **Allow-list validation** — candidate company must match an entry in the `client_folder_registry` (i.e., a known GHL client). Catches typos and unknown clients without spawning junk subfolders.
5. **No clean classification** → `Unmatched/`.

Concrete classification calls based on observed production titles:

| Title fragment | Classification (per ladder) | Target |
|---|---|---|
| `Outback \| Project Update` | Step 1 → "Outback" → registry lookup → Outback company folder | `<SharedDrive>/Outback/` (assuming Outback is a known GHL client) |
| `Gould Construction \| Kickoff` | Step 1 → "Gould Construction" → registry → Gould folder | `<SharedDrive>/Gould Construction/` |
| `DEB \| AI Council Call` | Step 1 → "DEB" → registry validation. If "DEB" is a client → DEB folder. If "DEB" is a code/abbrev not in registry → step 2/3, else Unmatched | TBD pending GHL-clients dump |
| `CAIO Lunch and Learn` | Step 1 → no pipe → step 2 (no legacy folder hint) → step 3 (calendar lookup, attendees all `@chiefaiofficer.com`, no GHL client match) → Unmatched | `<SharedDrive>/Unmatched/` |
| `Meeting A` / `Meeting B` / `Meeting C` (Notes-only, no Recording) | Step 1 → no pipe → step 2 (no hint) → step 3 (placeholder titles unlikely to map) → Unmatched | `<SharedDrive>/Unmatched/` |
| Files in `Paul Jacobson/` legacy subfolder | Step 2 → GHL-lookup Paul Jacobson → company | Company folder; legacy `Paul Jacobson/` becomes alias in registry |
| Files in `Nikki Macleod/` legacy subfolder | Step 2 → same pattern | Same |
| Files in legacy `Unmatched/` | Direct passthrough | New `Unmatched/` |

**Migration mechanism — primary plan (Drive UI "Move to Shared Drive")**:

- Per the screenshot, every visible file shows Owner = `me` (= teams@). Drive supports moving files from a personal Drive folder to a Shared Drive folder when teams@ owns the file — and **this preserves the file ID**. File-ID preservation means `conference_ledger.drive_file_id` rows do not need backfill.
- This is the cleanest cutover. Run as a Workspace-admin operation during the scheduler-paused window.

**Migration mechanism — fallback (`files.copy` script)**:

- If any files are NOT teams@-owned (edge case the screenshot might not surface — e.g., a file shared into the folder rather than copied), `files.copy` to the Shared Drive destination + delete the original.
- File IDs change → BQ backfill required. Add a one-shot DML migration to update `conference_ledger.drive_file_id` for affected rows. Maintain an `old_file_id → new_file_id` mapping table during the run for audit.
- For each affected pair, ensure the BQ ledger row's `pinecone_record_ids` is unaffected (Pinecone records key on `meeting_cluster_id`, not file ID).

**Migration step sequence (cutover-day, scheduler paused)**:

1. **Pre-flight ownership audit** — Drive API `files.list` over the entire `Meet Recordings/` tree; assert all files have `owners: [{emailAddress: 'teams@chiefaiofficer.com'}]`. If any non-teams@-owned files exist, branch to fallback mechanism for those specifically.
2. **Generate the move plan** — for each Recording+Notes pair at root + each file in legacy subfolders, run the classification ladder and produce a CSV: `file_id, current_parent, current_title, classified_company, target_folder_id, mechanism (move|copy)`.
3. **Human spot-check** — Patricia or Ramona reviews the CSV before execution. Specifically validate the `DEB` / `Outback` / ambiguous edge cases. Patricia signs off via Slack thread.
4. **Execute moves** — script via Drive API `files.update` with `addParents=<target>` `removeParents=<root>` `supportsAllDrives=true`. Pair Recording+Notes to the same parent in adjacent calls; abort the pair on the first failure to avoid splitting them.
5. **BQ backfill** (only if any files used `files.copy` mechanism) — DML to update `conference_ledger.drive_file_id`.
6. **Verify counts** — pre-move file count == post-move file count (no file lost in transit). Spot-check 10 random pairs for correct routing.
7. **Sweep legacy folders** — `Paul Jacobson/`, `Nikki Macleod/`, legacy `Unmatched/` should all be empty after move. Capture their folder IDs into `client_folder_registry.merged_from_legacy_folder_ids` before deletion. Delete the empty folders only after a 7-day soak period (in case any user has a bookmark to the legacy URL).

**Migration record** (audit trail):

- Write a one-shot BQ table `wf_audit.migration_2026_04_27` with columns: `file_id_old`, `file_id_new`, `original_parent_id`, `target_parent_id`, `classification_step`, `classified_company`, `migration_mechanism`, `executed_at`, `verified_by`. Persistent record of what moved where, who approved, and why.
- Cross-reference: the `recording_file_id` in `conference_ledger` should match the post-migration file ID for any meeting whose ledger row references one of the migrated files.

**Estimated volumes** (from screenshot extrapolation):

- ~25-50 meetings × 2 artifacts = ~50-100 files total at root.
- Plus legacy subfolder contents (Paul Jacobson + Nikki Macleod + legacy Unmatched): unknown count without opening folders, plausibly 10-30 more files.
- Total move scope: ~60-130 files. At ~2 sec/move via Drive API (rate-limit-conservative), the script runs in ~3-7 minutes. Acceptable scheduler-pause window.

### Deferred to follow-up plans

| Item | When | Why deferred |
|---|---|---|
| External-organized meetings | Indefinite | §25.9.3 boundary still ratified |
| Reclassification cascade w/ explicit-grant revoke | Phase 2 | ME-2 + V-7 — needs design round of its own |
| Multi-org primary-client tiebreak | Phase 2 | Strict Unmatched + Patricia-Promote sufficient for Phase 1 |
| GHL-membership → Shared-Drive-folder-grant nightly sync | Phase 3 | Operational maturity question, not Phase 1 |

### SOP Deviation entries needed

- **Deviation #5** — Pull P2 (durable pre-copy claim) into folder-structure plan rather than its planned Track 3 / Phase C.5c slot. Rationale: V-5 made it correctness-load-bearing.
- **Deviation #6** — Reverse Path Z bypass for `@chiefaiofficer.com`-domain organizers. Rationale: CX-1 found Phase A insufficient. Compensating controls: P3 V0 probe + R7 gate. Reversion path: revert IF condition to `=== 'teams@chiefaiofficer.com'`.

---

## Co-Validate Round 2 (Codex + Self) — 2026-04-27 (post-migration-scope-add)

Second co-validate round triggered after Drive-screenshot-driven migration spec was added. Codex found 2 gaps that weren't visible in round 1 because they require reading live code (handler contract; Pinecone ID format). Self-review caught complementary issues. Synthesis updates this document substantially below.

### Findings table (round 2)

| # | Sev | Source | Finding | Disposition |
|---|---|---|---|---|
| C2-1 | CRITICAL | Codex | **Slack button contract wrong.** Live flow uses `action.value = String(recordId)` + handler `const recordId = action.value` — string parse, not JSON. Plan's `{"recordId":"…","routingReason":"…"}` JSON payload would break existing handler. Verified [`indexed-spinning-steele.md:1619, 1644`](reports/indexed-spinning-steele.md#L1619). | **ACCEPT** — flip identifier contract: Slack `action.value` stays scalar `recordId`. `routingReason` lives as a Pinecone metadata field on the quarantine record, NOT on the Slack action payload. The Slack card render reads `routingReason` via Pinecone lookup at render time, not from the button payload. |
| C2-2 | CRITICAL | Codex | **Pinecone vector ID format fabricated.** Live WF-11 uses Drive `fileId` directly as the Pinecone record ID — NOT `meet_${conferenceId}_chunk_${index}`. `config/chunking_config.json:18` defines Fathom-only. Verified [`indexed-spinning-steele.md:1106`](reports/indexed-spinning-steele.md#L1106). | **ACCEPT** — Pinecone vector ID for new unmatched records = Drive `fileId`. Same as existing pattern. The "no Promote handler modification" claim becomes credible BECAUSE we're reusing the existing `recordId = fileId` contract literally. |
| C2-3 | HIGH | Codex (sharper than my M-1) | **`unmatchedAlertsSeen` on staticData is a regression** + dedup grain wrong (per-meeting `${conferenceId}:${meetingDate}` instead of per-recording `fileId`). | **ACCEPT** — new BQ table `slack_notification_dedup` keyed on `recordId` (= fileId). Subsumes existing `externalOrgAlertsSeen` (Apr 21 Deviation #2 will be retired in this plan). Per-recording grain, durable, idempotent. |
| C2-4 | HIGH | Codex (matches my S-Mine-3) | **Split runtime cutover from legacy migration.** 60-130 file migration during scheduler-pause is unnecessary blast radius. Cut over runtime first; leave old folder read-only; migrate backlog asynchronously with audit CSV + soak period. | **ACCEPT** — split into Phase 1a (cutover) and Phase 1b (legacy migration). Phase 1a is the atomic apply; Phase 1b runs days/week later under a separate atomic operation with its own R7b gate. |
| C2-5 | HIGH | Codex (sharper than my M-2) | **Migration classifier sneaks in second routing engine.** Runtime explicitly killed title-parsing (CX-S1); migration brings it back and references `WF-12.calendar_events` table that isn't evidenced in the repo. | **ACCEPT** — narrow migration classifier to: (1) title pipe-parse as a CSV *suggestion* only; (2) legacy folder hint as a CSV suggestion; (3) human approval (Patricia/Ramona) for anything not registry-exact-match; (4) default → Unmatched. **DROP** the calendar-event-lookup step. No phantom dependencies. |
| C2-6 | HIGH | Codex + my M-9 | **R7 split for legacy-file migration.** Disclosure injection applies to FUTURE events only ([`SingleBrain_CEO_Context.md:246`](docs/SingleBrain_CEO_Context.md#L246)). Migrating older recordings to Shared Drive with client-folder grants is access-surface expansion not covered by current consent. | **ACCEPT** — split R7 into **R7a** (prospective routing change, gates Phase 1a cutover) + **R7b** (retroactive migration access-surface change, gates Phase 1b legacy migration). |
| C2-M3 | MAJOR | Self | **Notes-by-Gemini ACL leak vector.** Notes Doc has full transcript text; references to other clients can leak across-folder. Plan files Recording + Notes with one ACL boundary. | **DEFER to Phase 2** — flagged but not blocking Phase 1a. Add to Deferred section as design question. |
| C2-M4 | CRITICAL | Self | **Pre-Path-Z legacy files include non-CAIO-organizer recordings.** Path Z shipped Apr 23. Files copied via DWD before then could include external-organizer meetings. Migrating them into Shared Drive violates §25.9.3 product-constraint boundary. | **ACCEPT** — Phase 1b migration adds **pre-migration boundary audit**: for each legacy file, determine source organizer; if non-CAIO-domain → **DELETE** (matches §25.9.3), do NOT migrate. New classification ladder branch BEFORE title-parse step. |
| C2-M6 | MAJOR | Self | **Subfolder creation timing not specified** — bulk at provisioning vs lazy on first match. | **ACCEPT** — bulk-create at registry bootstrap for GHL clients with ≥1 historical meeting; lazy-create thereafter. |
| C2-M7 | MAJOR | Self | **`precopy_claim` keys on `${conferenceId}:${fileId}` but each meeting has 2 artifacts** (Recording + Notes). Plan doesn't disambiguate. | **ACCEPT** — keys become `${fileId}` directly (per-recording grain, consistent with C2-3 dedup grain). Each artifact has its own claim row. Both artifacts share `conferenceId` in row metadata for joinability. |
| C2-M10 | MAJOR | Self | **Migration warrants its own SOP Deviation entry** (Deviation #7) — bulk file move with GDPR-relevant content + BQ ledger mutation. | **ACCEPT** — Deviation #7 added below. |
| C2-M5 | MAJOR | Self | **Cutover business-hours window risk.** Real meetings happen during pause. After-hours requirement. | **PARTIALLY MOOT** by C2-4 (legacy migration deferred); still applies to runtime cutover. **ACCEPT** — Phase 1a cutover scheduled after-hours (≥11pm PT or weekend). |

### Architecture changes locked by round 2

1. **Identifier contract collapsed to live production pattern** (C2-1, C2-2):
   - Pinecone vector ID = Drive `fileId` (literally the same as today)
   - Slack `action.value` = scalar `recordId` (= fileId)
   - `routingReason` lives in Pinecone metadata, not Slack payload — bot reads it at render time
   - **Zero handler changes** needed in WF-11b-Promote/WF-11b-Commands

2. **Dedup substrate fully migrated to BQ** (C2-3):
   - NEW table `slack_notification_dedup` keyed on `recordId` (= fileId)
   - Subsumes `externalOrgAlertsSeen` (retires Deviation #2's staticData usage)
   - Subsumes the new unmatched-alert dedup (no parallel staticData map needed)
   - Per-recording grain throughout; consistent with `precopy_claim` (C2-M7)

3. **Plan splits into Phase 1a + Phase 1b** (C2-4, C2-6):
   - **Phase 1a** (atomic cutover, after-hours): runtime routing change. New recordings land in Shared Drive via new logic. Old folder `1wrrM…06eD` becomes read-only. Single MCP `update_partial_workflow` call. R7a gates this.
   - **Phase 1b** (separate async migration, days/week later): legacy file move with pre-migration §25.9.3 boundary audit, narrowed classifier (CSV suggestions + human approval, no calendar lookup), audit trail in `wf_audit.migration_2026_04_27`. R7b gates this.

4. **Migration classifier narrowed** (C2-5):
   - DROP calendar-event-lookup step (phantom dependency)
   - Title pipe-parse: CSV suggestion only
   - Legacy folder hint: CSV suggestion only
   - Human approval: required for anything not registry-exact-match
   - Default: Unmatched

5. **§25.9.3 pre-migration audit added** (C2-M4):
   - For each legacy file at root or in legacy subfolders: determine source organizer
   - If non-CAIO-domain organizer → DELETE (per §25.9.3 boundary), do NOT migrate
   - This is a NEW step inserted as Step 0 of the Phase 1b migration ladder

6. **R7 splits into R7a + R7b** (C2-6):
   - R7a: prospective routing change (gates Phase 1a)
   - R7b: retroactive access-surface change for legacy files (gates Phase 1b)

### SOP Deviations (revised list)

- **Deviation #5** — Pull P2 (durable pre-copy claim) into folder-structure plan. *(Carries over.)*
- **Deviation #6** — Reverse Path Z bypass for `@chiefaiofficer.com`-domain organizers. *(Carries over.)*
- **Deviation #7 (NEW)** — Phase 1b legacy-file migration: bulk move of ~60-130 files with GDPR-relevant content + BQ ledger mutation. Includes §25.9.3 pre-migration deletion of non-CAIO-organizer files. R7b PASS required.

### Updated final-spec deltas

The earlier "Final Spec" sections above are superseded where they conflict with C2 dispositions. Specifically:
- "Notification unique-identifier contract" table (line ~239) — `Slack action value` row changes from JSON-payload to scalar; `Pinecone vector ID` row changes from `meet_${conferenceId}_chunk_${index}` to live-format = `fileId`.
- "Notification dedupe key" row (line ~239) — moves from `staticData.unmatchedAlertsSeen` to BQ table `slack_notification_dedup` keyed on `fileId`.
- MCP op sequence — Phase 1b migration ops moved out of cutover window.
- Migration step sequence — new Step 0 added (§25.9.3 boundary audit).
- "Phase 1 atomic apply" → renamed "Phase 1a" with reduced scope; new section "Phase 1b" added.

These deltas are not re-pasted here to keep the document scannable; the Phase 1a/1b scope split is the load-bearing change. Final implementation will reconcile sections at code-spec time.

---

## Round 3 — Phase 1 Simplification (post-Shared-Drive-skip) — 2026-04-27

**Trigger**: user pushback after plan approval — questioning whether Shared Drive provisioning is necessary, R7 is necessary, and P3 V0 DWD probe genuinely needs a Workspace admin. After honest tradeoff discussion, user confirmed: **skip Shared Drive for Phase 1**. Other revisions below.

### What flipped

| Decision | Was | Now |
|---|---|---|
| O1 — Substrate | New Shared Drive (CAIO Meeting Recordings) + cross-Drive migration | **Stay on personal Drive `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`**. Shared Drive = deferred follow-up plan. |
| Per-folder ACL boundary strength | Strong (Shared Drive non-member grants) | Best-effort (per-subfolder shares on personal Drive; mailbox bypass is documented debt) |
| Code change to Nodes 10/14 | Add `supportsAllDrives=true` | No flag change needed |
| File migration mechanism | Drive UI "Move to Shared Drive" (or `files.copy` fallback) | Files stay in same Drive — just reparent into existing/new subfolders within `1wrrM…06eD`. No cross-Drive move. |
| P3 V0 DWD probe | "Manual / Workspace admin" (incorrect framing) | **Claude-drivable** via n8n test workflow (server-to-server SA + DWD JWT, no admin click) |
| R7 privacy reviews | R7a (prospective) gates Phase 1a + R7b (retroactive) gates Phase 1b | **Pending user decision** — see "Open after Round 3" below |

### Architecture (simplified for Phase 1)

```
GHL contacts ──┐
               ▼
        Node 11b (existing — UNCHANGED)
               │
               ▼
        Node 12b "Matched?" → main[1] FALSE → Node 14 "Route to Unmatched"
               │ main[0] TRUE
               ▼
        Node 12c "client_id resolution"  (NEW)
               │
               ▼
        Node 12d "BQ pre-copy claim" (NEW — keyed on fileId)
               │
               ▼
        IF "Drive copy authorized?" (extends Path Z's IF — endsWith @chiefaiofficer.com)
               │ TRUE                                  │ FALSE
               ▼                                       ▼
        Node 10 (UNCHANGED — same parents, no flag)  Bypass-Copy (existing — metadata-only)
               │
               ▼
        Node 13 "Route to Client Folder"
        (modified — registry lookup on resolved client_id; subfolder lives within `1wrrM…06eD`)
               │
               ▼
        Downstream: Pinecone, BQ ledger
```

### Modified node inventory (revised)

| Node | Action | Notes |
|---|---|---|
| Node 10 | **NO CHANGE** (was: add `supportsAllDrives=true` + retarget). Stays writing to `1wrrM…06eD`. |
| Node 12b | UNCHANGED |
| Node 12c — client_id resolution | NEW (unchanged from prior spec) |
| Node 12d — BQ pre-copy claim | NEW. Keys on `fileId` per C2-M7 + C2-3 grain decision. |
| Path Z IF condition | MODIFY — `endsWith('@chiefaiofficer.com')`. Gated on P3 + R7a (if kept). |
| Node 13 | MODIFY — registry lookup on resolved `client_id`; folder paths stay within `1wrrM…06eD` |
| Node 13a | DELETE / repurpose (replaced by Node 12d BQ claim per P2) |
| Node 14 | MODIFY — IF-short-circuit on `skipDriveOps OR copiedFileId == null` (P1 fix). **NO `supportsAllDrives=true` change.** Existing `1wrrM…06eD/Unmatched/` subfolder is the destination (already exists per Drive screenshot). |

### Critical files / tables (revised)

- **NEW**: BigQuery `client_folder_registry` — schema unchanged from prior spec.
- **NEW**: BigQuery `precopy_claim` — `claim_key = fileId` (revised per C2-M7).
- **NEW**: BigQuery `slack_notification_dedup` — keyed on `fileId` per C2-3. Subsumes Apr 21 `externalOrgAlertsSeen` staticData usage.
- **MODIFY**: `WF-BQ-Audit-Insert.VALID_TABLES` — add the three new tables.
- **DROPPED**: New Shared Drive provisioning. No Workspace admin required.
- **DROPPED**: BQ `conference_ledger.drive_file_id` backfill (file IDs unchanged because files don't cross Drives).

### MCP op sequence (revised — smaller cutover)

Pre-cutover (separable atomic applies):
1. **P1 apply** (1 op): Node 14 IF-short-circuit. Independent. Ships first.
2. **P2 apply** (~6 ops): create `precopy_claim` + `slack_notification_dedup` BQ tables; update `WF-BQ-Audit-Insert.VALID_TABLES`; insert Node 12d; delete/repurpose Node 13a.
3. **P3 V0 probe** (Claude-driven n8n test workflow): empirically verify DWD `files.copy` works for one non-teams@ CAIO organizer's recording. Document outcome in SOP Deviations.
4. **Registry bootstrap** (~5 ops): create `client_folder_registry` BQ table; populate from GHL clients dump; bulk-create per-client subfolders inside `1wrrM…06eD` for clients with ≥1 historical meeting; seed legacy `Paul Jacobson/` + `Nikki Macleod/` folder IDs into `merged_from_legacy_folder_ids` for matching companies.

Cutover day (single atomic MCP `update_partial_workflow` — scheduler paused, after-hours):
5. Insert Node 12c.
6. Modify Node 13 jsCode to use registry lookup keyed on `routedClientId`.
7. Modify Path Z IF condition to `endsWith('@chiefaiofficer.com')`.
8. Re-enable scheduler.

Estimated ops: ~10-12 in cutover apply (down from ~18-22). Pre-cutover ~12 ops total.

### Phase 1b legacy migration (still split per C2-4)

- Files stay within `1wrrM…06eD`; just reparent into client-named subfolders or `Unmatched/`.
- Step 0 (NEW per C2-M4): for each file, determine source organizer; if non-CAIO-domain → DELETE per §25.9.3 boundary, do NOT reparent into a client-named folder.
- Steps 1-7 from prior migration spec apply but simplified (no cross-Drive move, no `files.copy` fallback, no BQ ledger backfill).
- Mechanism: Drive API `files.update` with `addParents=<target>` `removeParents=<root>` (no `supportsAllDrives` needed). File IDs preserved.

### What still applies from earlier rounds

- **CX-1 + bundle Phase A+B** ✅ still bundled
- **CX-2 client_id → folderId registry** ✅ unchanged
- **CX-4 Node 14 PATCH /files/null fix (P1)** ✅ unchanged — even more important now (no Shared Drive ACL safety net)
- **CX-5 durable pre-copy claim (P2)** ✅ unchanged
- **CX-S1 kill title-parsing in code** ✅ unchanged
- **C2-1 Slack action.value scalar contract** ✅ unchanged — `recordId = fileId`
- **C2-2 Pinecone vector ID = fileId literally** ✅ unchanged
- **C2-3 BQ-backed dedup, per-recording grain** ✅ unchanged
- **C2-4 Phase 1a/1b split** ✅ kept (still useful even with smaller surface)
- **C2-5 narrowed migration classifier** ✅ unchanged
- **C2-M4 §25.9.3 boundary audit** ✅ kept (weaker but still relevant)
- **C2-M7 precopy_claim per-recording grain (fileId-keyed)** ✅ unchanged
- **O3 strict Unmatched + Patricia-Promote** ✅ unchanged

### What becomes moot (dropped)

- V-2 Shared Drive membership for impersonated identities
- V-3 `supportsAllDrives=true` on Node 10/14
- V-11 Two-tier Shared Drive membership model
- V-12 Vault retention re-establishment (existing 180-day auto-delete continues)
- V-9 Migration mechanism / file ID preservation (no cross-Drive move)
- Shared Drive provisioning step

### Decisions locked (Round 3 — post-user-confirmation)

- **R7a** (prospective routing change): ✅ **SKIP** — user-authorized 2026-04-27. Rationale: files already being copied to teams@'s Drive today; Phase 1a only changes subfolder placement; same teams@ mailbox access throughout. No new access surface for prospective files. **Logged as SOP Deviation #8** below.
- **R7b** (retroactive legacy reorganization): ✅ **KEEP** — gates Phase 1b. The §25.9.3 boundary audit (Step 0 of legacy reorg ladder) is exactly the surface R7 is designed to evaluate.
- **Cutover scheduling**: Phase 1a runs after-hours (≥11pm PT or weekend) to avoid live-meeting collision during the scheduler-pause window.

### SOP Deviations (revised list)

- **#5** (P2 pull-forward) — unchanged
- **#6** (Path Z reversal for `@chiefaiofficer.com`-domain organizers) — unchanged; reversion path simpler now (one IF-condition revert)
- **#7** (Phase 1b legacy reorganization, includes §25.9.3 deletion of non-CAIO-organizer files) — surface narrowed to within-Drive reparenting; still needs an entry. R7b PASS required.
- **#8** ✅ **REQUIRED** — R7a waiver for Phase 1a prospective routing change. Rationale: files already being copied to teams@'s Drive today via Node 10; Phase 1a only changes subfolder placement; teams@ mailbox access surface unchanged; no new third-party data exposure. User-authorized 2026-04-27. Compensating control: R7b retained as gate for Phase 1b retroactive reorg.

### Phase 1a delivery summary (post-simplification)

**~10-12 MCP ops in one atomic apply** (down from ~18-22). No Workspace admin involvement. No new Shared Drive. P3 probe is automated. R7b is the only privacy gate remaining (pending user decision). Phase C still must close before this applies. Smallest first concrete action remains **P1 Node 14 short-circuit** — independent of all other items.

---

## Implementation Status Snapshot (post-Round-4, post-spec-drafting)

Specs derived from this plan, with current review state. The handoff document at [`reports/provide-a-handoff-document-wondrous-papert.md`](provide-a-handoff-document-wondrous-papert.md) is the canonical living record of session-by-session developments per user's sync convention. Future developments append there.

| Spec | File | R1 | R3 | Apply-Ready? | Blockers |
|---|---|---|---|---|---|
| **P1** Node 14 IF-short-circuit | [`p1-node14-shortcircuit-spec.md`](p1-node14-shortcircuit-spec.md) | ✅ PASS | ✅ PASS (validateOnly clean) | ✅ YES | Phase C closure + user "apply P1" |
| **P2** BQ DDL + VALID_TABLES | [`p2-bq-ddl-spec.md`](p2-bq-ddl-spec.md) + [`p2-bq-ddl-tables.sql`](p2-bq-ddl-tables.sql) | ✅ PASS | ✅ PASS (after rename + 1 stale-ref fix) | ✅ YES | Phase C closure + user "apply P2" |
| **Phase 1 cutover** | [`phase1-cutover-spec.md`](phase1-cutover-spec.md) | ⚠️ **REWRITTEN 2026-04-28 → Path Y'** (smaller scope; routing-only; lookup-only; no lazy-create; ~6-8 ops). Old R1 PASS invalidated by scope change. Needs new R1 + R3. | ⏳ Pending re-R1 + R3 | ⚠️ NO | re-R1 + R3 PASS; Phase C closure; P1+P2 applied; registry-bootstrap script run; user sign-off |
| **Phase 1.7** (dedup substrate migration) | (separate plan, to be authored) | — | — | — | After Phase 1 ships; two-stage rollout (parallel writes → switch read → drop staticData); own R7-equivalent review |
| **Registry bootstrap** | [`registry-bootstrap-outline.md`](registry-bootstrap-outline.md) | Outline only | — | ❌ NO | R1/R3 + Python implementation deferred until P2 applied |
| **P3 V0 DWD probe** | (not drafted) | — | — | — | Phase 1.5 prerequisite, not Phase 1 |
| **Phase 1.5 (Path Z reversal)** | (separate plan, not authored) | — | — | — | After Phase 1 stable + R7a-equivalent + P3 PASS |
| **Phase 1b (legacy reorg)** | Spec'd in this plan §"Existing-files Migration & Drive Cleanup" | — | — | ❌ NO | Phase 1 stable + R7b PASS |

**Cumulative review-rounds tally** (updated 2026-04-28 evening): Codex co-validate ×4 + Subagent Verification ×1 + `/simplify` ×1 + Karpathy guidelines ×1 + spec-level R1 ×4 (P1, P2, original cutover, Path Y') + spec-level R3 ×4 (P1, P2 + re-R3 after rename, attempt-on-original-cutover-which-led-to-Path-Y, Path-Y'-cutover-which-found-CRITICAL). Total subagent dispatches across this plan: 14.

**2026-04-28 production state snapshot**:
- ✅ **P1 APPLIED LIVE** today (~16:00Z): WF-11 nodeCount 45 → 46; `Node 14a-IF - Has copiedFileId?` inserted between Node 12b FALSE branch and Node 14; scheduler resumed; all spec §9 verification checks PASS (structural). Post-apply first-poll observation **not yet captured** — 30-min cadence means first observation due ~30 min after activate.
- ⚠️ **R3 on Phase 1 cutover CRITICAL**: Node 12c spec expects `data.matchedContacts[].client_id` shape that production Node 11c/Node 12 do NOT emit. Apply-as-is would route 100% of matched meetings to Unmatched (silent regression). R3 recommended Option B fix: modify Node 12c jsCode to read GHL response via `$('Node 11c - Merge GHL Response').all()` and inspect `customFields[]`. Apply payload at [`reports/phase1-y-resolved-payload.json`](phase1-y-resolved-payload.json); rollback at [`reports/phase1-y-rollback-payload.json`](phase1-y-rollback-payload.json). **DO NOT APPLY** until CRITICAL resolved.
- ⏳ **P2 DDL**: blocked on execution-mechanism choice (A bq CLI broken in env; B BQ Console UI; C n8n one-shot)
- ⏳ **P2 VALID_TABLES update**: MCP-driveable, idempotent, ready to apply; not yet executed
- ⏳ **Registry bootstrap**: outline drafted; Python implementation not started; depends on P2 DDL
- ⏳ **Phase 1.7 plan**: not authored

**System-level note (2026-04-28 evening)**: a permission denial earlier today flagged an autonomous probe for execution-mechanism (Python availability for bq CLI). Surface signal: stop autonomous mechanism-discovery; surface options to user; await direction. User exited auto mode. Subsequent actions should be explicitly user-directed.

**Chosen next path (user-confirmed 2026-04-28 evening)**: **Wait + observe P1 first post-apply poll** (~30 min cadence; should fire within ~25 min of P1 activate at ~16:00Z). **In parallel**: draft R3's Option B fix into the cutover spec — modify Node 12c jsCode to read GHL response via `$('Node 11c - Merge GHL Response').all()` and extract `client_id` from `customFields[]`, eliminating the upstream-data-shape gap that R3 surfaced. Both actions are read-only or spec-only (no new production change). After both complete + outcomes observed: re-engage on next move (P2 DDL mechanism, P2 VALID_TABLES, re-R3 on amended cutover spec).

---

## DRAFT HANDOFF FOR `docs/SingleBrain_Handoff_2026_04_28.md`

This is the planning artifact for the session handoff. After ExitPlanMode + approval, this content gets moved to a new file at `docs/SingleBrain_Handoff_2026_04_28.md` per the session-handoff skill's required location pattern. Format follows the 10-section template from `~\.claude\skills\session-handoff\SKILL.md`.

```markdown
# Single Brain — Session Handoff (2026-04-28)

**From**: Claude Code session (Opus 4.7, 1M context, 2026-04-28 — folder-structure plan authoring + P1 apply + cutover spec amendment)
**To**: Next Single Brain session OR project lead
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (unchanged; many uncommitted spec/plan edits in working tree)

---

## How to Use This Document

**Supersedes**: [`docs/SingleBrain_Handoff_2026_04_25.md`](docs/SingleBrain_Handoff_2026_04_25.md) as the current-state reference. The working-tree handoff at [`reports/provide-a-handoff-document-wondrous-papert.md`](reports/provide-a-handoff-document-wondrous-papert.md) extends Apr 27 mid-day → Apr 28 evening with full delta.

**Required reads (numbered, capped at 6)**:
1. [`reports/help-me-brainstorm-how-partitioned-rocket.md`](reports/help-me-brainstorm-how-partitioned-rocket.md) — Folder Structure plan; Round 4 authoritative spec near bottom; latest implementation status snapshot at top of post-Round-4 sections
2. [`reports/phase1-cutover-spec.md`](reports/phase1-cutover-spec.md) — Phase 1 cutover spec under Path Y' scope; R1 PASS-with-fixes; R3 ISSUES_FOUND→Option-B-applied; needs re-R3
3. [`reports/phase1-y-resolved-payload.json`](reports/phase1-y-resolved-payload.json) — R3-resolved 8-op payload with Option B fix applied; needs re-validateOnly before apply
4. [`reports/phase1-y-rollback-payload.json`](reports/phase1-y-rollback-payload.json) — pre-drafted reverse-delta rollback
5. [`reports/p2-bq-ddl-spec.md`](reports/p2-bq-ddl-spec.md) + [`reports/p2-bq-ddl-tables.sql`](reports/p2-bq-ddl-tables.sql) — P2 BQ DDL ship-ready; project=high-bee-492616-f4, dataset=single_brain_audit
6. [`reports/p1-node14-shortcircuit-spec.md`](reports/p1-node14-shortcircuit-spec.md) — P1 spec, ALREADY APPLIED LIVE today; reference for the apply pattern

---

## One-Line Summary

**Folder Structure plan completed 4 review rounds + Round 4 simplification + Path Y' rewrite + R3 CRITICAL discovery + Option B fix; P1 (Node 14 IF-short-circuit) APPLIED LIVE today (`nodeCount: 45→46`, `active: true`, structural verification PASS) but first-poll empirical observation NOT YET CAPTURED (latest exec `22040` at `2026-04-27T20:30Z`); Phase 1 cutover apply BLOCKED on (a) re-R3 of Option-B-amended payload, (b) P2 DDL execution mechanism choice, (c) P2 VALID_TABLES update, (d) registry-bootstrap script run, (e) user sign-off.**

---

## Session Work

### ✅ COMPLETE — Folder Structure plan authored + 4-round-reviewed + Round 4 simplification + Path Y' rewrite

- **Deliverable**: [`reports/help-me-brainstorm-how-partitioned-rocket.md`](reports/help-me-brainstorm-how-partitioned-rocket.md)
- **Review rounds**: Codex co-validate ×4 (R1+R2+R3+R4-on-Path-Y) + Subagent Verification ×1 + /simplify ×1 + Karpathy guidelines invocation ×1
- **Path Y' adoption**: Phase 1 narrowed to routing-only (Node 12c + 12c-IF + Node 13 modification); dedup substrate migration deferred to NEW Phase 1.7 plan
- **Decisions locked**: O1=stay on personal Drive; O2=P2 pulled forward; O3=strict Unmatched + Patricia-Promote; R7a skipped (Deviation #8); R7b kept; ACL ❌ NOT delivered Phase 1
- **Evidence**: 14 cumulative subagent dispatches across the plan; full audit trail in plan file Round 1-4 sections

### ✅ COMPLETE — P1 (Node 14 IF-short-circuit) APPLIED LIVE

- **Deliverable**: [`reports/p1-node14-shortcircuit-spec.md`](reports/p1-node14-shortcircuit-spec.md) + live WF-11 modification
- Pre-apply: `validateOnly: true` returned `valid: true, operationsToApply: 4`
- Apply sequence: deactivateWorkflow → 4-op atomic apply → structure verify → activateWorkflow
- Post-apply: `nodeCount: 46` (was 45); `active: true`; `Node 14a-IF - Has copiedFileId?` at `[3650, 340]`; connections per spec §9 (Node 12b.main[1] → Node 14a-IF.main[0]; Node 14a-IF.main[0] → Node 14; Node 14a-IF.main[1] disconnected dead-end)
- **Empirical first-poll status**: NOT YET CAPTURED — latest n8n exec is `22040` at `2026-04-27T20:30Z` (>24hr before this session); cause unknown (real-clock <30 min since activate? OR scheduler not actually polling?)
- **Evidence**: MCP responses captured in conversation; structure read confirmed all 5 §9 verification checks PASS

### ✅ COMPLETE — P2 spec ship-ready (R1 + R3 PASS)

- **Deliverable**: [`reports/p2-bq-ddl-spec.md`](reports/p2-bq-ddl-spec.md) + materialized [`reports/p2-bq-ddl-tables.sql`](reports/p2-bq-ddl-tables.sql)
- Three new BQ tables: `precopy_claim`, `slack_notification_dedup`, `client_folder_registry`
- R3 CRITICAL caught wrong project name (was `caio-single-brain.wf_audit`; production is `high-bee-492616-f4.single_brain_audit`); rename fix applied; re-R3 PASS
- WF-BQ-Audit-Insert workflow ID: `bRGv8KZdBkSccllp`; current VALID_TABLES: `['conference_ledger', 'pending_classification', 'query_audit']`
- **Evidence**: re-R3 verdict "PASS minor fixes needed" → 1 stale-reference fix applied → all clean

### ⏳ IN PROGRESS — Phase 1 cutover spec under Path Y' scope (rewritten + R1 fixed + R3 ISSUES_FOUND → Option B applied)

- **Deliverable**: [`reports/phase1-cutover-spec.md`](reports/phase1-cutover-spec.md) (current); [`reports/phase1-y-resolved-payload.json`](reports/phase1-y-resolved-payload.json) (Option-B-amended apply payload); [`reports/phase1-y-rollback-payload.json`](reports/phase1-y-rollback-payload.json)
- R1 returned ISSUES_FOUND with 9 fixes applied (2 critical: `helpers.httpRequest` binding + `bqBearerToken` upstream producer; 1 major: `removeParents=teamsFolderId`; 4 low: schema standardization, R3-list extension, node-count rebase, CX-5 residual sentence)
- R3 returned CRITICAL: production Node 11c/Node 12 do NOT extract GHL `customFields[]` for `client_id` → Path Y' Node 12c's `data.matchedContacts` reference would silently route 100% of matched meetings to Unmatched
- **Option B fix applied 2026-04-28 evening**: Node 12c jsCode now uses `$('Node 11c - Merge GHL Response').all()` to reach back into upstream raw GHL response and extract `client_id` from `customFields[]` via loose key/fieldKey/name match
- **Pending**: re-R3 to validateOnly the Option-B-amended payload + verify GHL customField shape against live response

### ✅ COMPLETE — Registry bootstrap outline drafted

- **Deliverable**: [`reports/registry-bootstrap-outline.md`](reports/registry-bootstrap-outline.md)
- One-shot Python script: page through GHL `/contacts` API → seed `client_folder_registry` BQ table → bulk-create per-client subfolders inside `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` → rename legacy `Paul Jacobson/` + `Nikki Macleod/` in-place to company names
- Becomes load-bearing under Path Y' (was optional pre-cutover; now mandatory because lazy-create is gone)
- **Pending**: full Python implementation; R1 + R3 review
- **Evidence**: outline only; not coded; not reviewed; not run

### 🔬 INVESTIGATED — System-level signals adopted

- Permission denial during P2 DDL execution-mechanism probe → auto mode disabled mid-session; user-direct interaction adopted
- Sub-agent permission for `n8n_get_workflow` was denied during initial Phase 1 cutover R3 dispatch; main-agent permission worked → main agent ran the live read directly
- Karpathy guidelines invoked once during the "dig further" R3 follow-up to enforce empirical verification before assuming
- **Memory persisted**: `~/.claude/projects/e--The-Single-Brain/memory/project_folder_structure_plan_approved.md` updated with Path Y' note + MEMORY.md index pointer

---

## Current State Dashboard

| Item | Status | Detail |
|---|---|---|
| WF-01 GHL Ingestion | ✅ active | Last exec pre-session: per Apr 25 EOW; not session-touched |
| WF-04 Slack Ingestion | ✅ active | Same |
| WF-05 Drive Ingestion | ⚠ webhook-quiet (per Apr 27 mid-day handoff); not session-touched |
| WF-07 Calendar Ingestion | ✅ active | Not session-touched |
| WF-08 Health Monitor | ⚠ pending-deletion | Path D Stage 1 not session-touched |
| **WF-11 Meet Recording Sync** | ✅ **ACTIVE; nodeCount=46 post-P1** | P1 applied today; latest empirical exec `22040` at `2026-04-27T20:30Z`; first post-P1 poll observation NOT yet captured |
| WF-12 Calendar Event Watcher | ✅ active | Not session-touched |
| WF-BQ-Audit-Insert (`bRGv8KZdBkSccllp`) | ✅ active | VALID_TABLES update for P2 not yet applied; live entries: `['conference_ledger', 'pending_classification', 'query_audit']` |
| Folder Structure plan | ✅ approved + reviewed 4 rounds | Round 4 authoritative; Path Y' adopted; brief-verification ❌ on ACL (honest) |
| P1 Node 14 IF-short-circuit | ✅ APPLIED LIVE | Awaiting empirical first-poll confirmation |
| P2 BQ DDL | ✅ spec + SQL artifact ship-ready | Awaiting execution-mechanism choice |
| P2 VALID_TABLES update | ⏳ ready to apply | MCP-driveable; idempotent; user-already-authorized as part of "Apply P2"; not yet executed |
| Phase 1 cutover spec (Path Y') | ⏳ Option-B-amended | Needs re-R3 (validateOnly + GHL customField shape verify) |
| Phase 1 cutover apply | ⛔ BLOCKED | Pending re-R3 + P2 applied + bootstrap script run + sign-off |
| Registry bootstrap script | ⏳ outline only | Python implementation pending; load-bearing pre-cutover |
| Phase 1.5 (Path Z reversal) | ⛔ DEFERRED | Separate plan; needs P3 DWD probe + R7a-equivalent |
| Phase 1b (legacy reorg) | ⛔ DEFERRED | Separate apply; needs Phase 1 stable + R7b PASS |
| Phase 1.7 (dedup substrate migration) | ⛔ NOT AUTHORED | Separate plan needed; Codex /co-validate cycle required |

---

## What's LIVE Right Now

| Workflow / Service | ID | Version | Status | Last Modified |
|---|---|---|---|---|
| WF-11 Meet Recording Sync | `IVkTrwmXcpuGDu6J` | post-P1 (nodeCount 46) | ✅ active | 2026-04-28 (P1 apply) |
| WF-BQ-Audit-Insert | `bRGv8KZdBkSccllp` | versionId `69aac899-a484-4e32-8ad5-5e3c02428184` | ✅ active | 2026-04-15 (no Apr 28 changes yet) |
| Other SB workflows | — | — | ✅ unchanged | per Apr 25 EOW + Apr 27 mid-day handoff |
| BigQuery `single_brain_audit` dataset | `high-bee-492616-f4.single_brain_audit` | 3 tables (`conference_ledger`, `pending_classification`, `query_audit`) | ✅ active | P2's 3 new tables NOT YET created |
| Drive `Meeting Recordings` folder | `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` | per-person subfolders + Unmatched + ~30-day backlog at root | ✅ unchanged | Phase 1 cutover not yet applied; legacy state intact |

**Disambiguation**: NO production state changed beyond P1's WF-11 modification. P2 tables, VALID_TABLES update, cutover routing, registry, Phase 1.5/1b/1.7 — all deferred or not yet started.

---

## Next Session Should Focus On

### 2026-04-29 (Wednesday) — first priority

1. **Verify P1 first-poll empirically**: `n8n_executions(action: list, workflowId: 'IVkTrwmXcpuGDu6J', limit: 5)`. Expected: a new exec ID > `22040` with `status: success`. If `status: error`, STOP and diagnose via `n8n_executions(action: get, id: <new>, mode: error)`. If still no new execs, check workflow `active` state via `n8n_get_workflow(id: 'IVkTrwmXcpuGDu6J', mode: minimal)` — if `active: false`, an external session/process deactivated; re-activate and re-observe.
2. **Decide P2 DDL mechanism**: A (`bq query` from working Python shell — broken in prior env), B (BQ Console UI by Workspace admin, ~90 sec), C (n8n one-shot workflow with SA-IAM JWT mint via Execute Workflow → BQ jobs.insert).
3. **Apply P2 VALID_TABLES update via MCP**: extend `WF-BQ-Audit-Insert.bRGv8KZdBkSccllp.Mint BQ Token + Prepare Body` Code node's VALID_TABLES Set to include `precopy_claim`, `slack_notification_dedup`, `client_folder_registry`. Idempotent; preserves existing 3 entries.
4. **Re-dispatch R3 on Path Y' cutover spec**: subagent reads live workflow, validateOnly's `reports/phase1-y-resolved-payload.json` (Option-B-amended), confirms GHL customField shape against live response, returns final apply-ready payload OR new findings.

### 2026-04-30+ (after P2 + bootstrap stable)

5. **Run registry-bootstrap Python script**: implement, dry-run, Patricia/Ramona spot-check audit CSV, apply.
6. **Apply Phase 1 cutover** (Path Y'): scheduler pause → 8-op atomic apply (resolved payload from #4 above) → structure verify → activate → monitor 3 polls.
7. **Author Phase 1.7 plan**: dedup substrate migration (staticData → BQ); two-stage rollout (parallel writes → switch read → drop staticData); own /co-validate cycle.

---

## Open Items Requiring Stakeholder Attention

| Stakeholder | Item | Effort | Blocker description |
|---|---|---|---|
| PTO | Phase C closure confirmation | ~5 min | This plan ships AFTER Phase C closure per Round 4 spec; need explicit "Phase C closed" signal before any further apply on this workstream |
| User (Josh) | P2 DDL execution mechanism choice | ~5 min decision | A/B/C; recommended B (BQ Console UI ~90 sec self-execute) |
| User (Josh) | Phase 1 cutover apply sign-off | ~5 min decision | After re-R3 PASS + P2 applied + bootstrap script run; no sign-off captured yet |
| Workspace admin | Shared Drive provisioning | DEFERRED | Not in Phase 1 (per O1 user decision); revisit in dedicated ACL plan |

---

## Session-End State

- **Engineering**: P1 applied LIVE; cutover spec amended for R3 CRITICAL via Option B; 7 new spec/payload files in `reports/` plus 1 SQL artifact; no commits yet (per CLAUDE.md "one file per commit" — work for next session to land per-file commits if directed)
- **Compliance**: R7a skipped under Deviation #8 (Phase 1 doesn't change data flow for non-teams@ organizers); R7b retained for Phase 1b legacy reorg; brief-verification ❌ on ACL (honest about partial delivery)
- **Empirical findings**: WF-BQ-Audit-Insert structure verified `bRGv8KZdBkSccllp`; canonical project/dataset confirmed; live VALID_TABLES = 3 entries; SA = `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`; P1 first-poll observation NOT YET captured (24hr execution gap from before this session — likely external deactivation; my activate today should resume polling but unverified)
- **Sources of truth**: parent plan + cutover spec + handoff doc + memory entry all synced to Path Y' + R3 + Option B; ~10 uncommitted files in working tree
- **Readiness**: gate-by-gate progress; Phase C closure + sign-off + re-R3 + P2 DDL mechanism choice all open; auto mode currently OFF per recent permission-denial signal

---

## Next Wake-Up Action

`Verify P1 first-poll empirically: n8n_executions(action: list, workflowId: 'IVkTrwmXcpuGDu6J', limit: 5) — expect new exec > 22040 with status: success.`
```

---

**Post-ExitPlanMode actions** (NOT in plan-mode scope; described here as the implementation step):

1. Write the above markdown content (between the triple-backticks) to `docs/SingleBrain_Handoff_2026_04_28.md`
2. Append a one-line entry to [`reports/provide-a-handoff-document-wondrous-papert.md`](reports/provide-a-handoff-document-wondrous-papert.md) noting that the canonical chain handoff has been promoted to `docs/SingleBrain_Handoff_2026_04_28.md`
3. Per CLAUDE.md "one file per commit" rule: commit the new handoff file as its own commit with message `docs(handoff): 2026-04-28 — folder-structure plan + P1 LIVE + cutover Option B; first-poll observation pending` (the user historically directs commits explicitly; the commit step waits for user authorization)
4. Update memory entry if any new memory-worthy insight emerges (the `R3 catches what R1 misses` pattern from this session is a candidate — discussed earlier as a potential skill-write target)

**Next move (user-confirmed 2026-04-28)**: dispatch **Phase 1 cutover R3** (background subagent, ~30-45 min wall; reads live WF-11 + validateOnly dry-run; resolves §11 placeholders). Closes last open review loop while preserving "no production change" discipline. After R3 returns + synthesis, all four artifacts (P1, P2, cutover, bootstrap-outline) will be review-complete and ready for the Phase C closure window. To be dispatched immediately upon exiting plan mode.

**Memory persistence** (cross-session pickup): [`~/.claude/projects/e--The-Single-Brain/memory/project_folder_structure_plan_approved.md`](~/.claude/projects/e--The-Single-Brain/memory/project_folder_structure_plan_approved.md) + index entry in `MEMORY.md`.

**Uncommitted files** (per user "no commits yet" convention): 5 NEW files in `reports/` + 2 NEW files in memory + multiple modifications to the plan itself. Per CLAUDE.md "one file per commit" rule, each spec file warrants its own commit when committing eventually.

---

## Round 4 Authoritative Spec (post-/simplify) — 2026-04-27

**This section supersedes all earlier sections where they conflict.** Implementers should work from this section. Earlier sections preserve audit trail; refer there for *why* a decision was reached, not *what* the decision is.

### Round 4 changes (vs Round 3)

Driven by Codex Round 3 findings + /simplify directive:

| Change | Why |
|---|---|
| **Phase 1 narrowed to teams@-organized meetings ONLY** (un-bundle CX-1's A+B). Path Z reversal becomes Phase 1.5, separate apply, separate R7 review. | C3-1: R7a skip rationale was false because Path Z reversal is a *new* data surface for Patricia/Ramona. Un-bundling restores the honest skip rationale. Matches user's *original* Q1 answer pre-Shared-Drive. |
| **Lazy-create restored** in Node 13 (bulk for historical clients at bootstrap + lazy-create on first match for new clients) | C3-3: Round 3 regression of C2-M6 |
| **Brief-verification "Selective ACL" downgraded** ⚠️ → ❌ (not delivered Phase 1) | C3-2: Plan delivers folder organization, not ACL. Honest mapping. |
| **R7a skip retained, rationale rewritten** to reflect un-bundled scope | Phase 1 no longer reverses Path Z → no new data flow → R7a genuinely zero-surface |
| **R7 status section consolidated** into single source of truth here | C3-4: prior rounds left R7 status scattered |
| **Promote handler null-client_id gap acknowledged** as Phase 2 follow-up | R3-C3 (mine) — Patricia clicking "Promote: Client" on an Unmatched record needs a way to specify which client; existing handler doesn't have that input path |
| **Stale Round-2 text** (`old folder becomes read-only`, etc.) explicitly superseded | R3-C1 (mine) — would mislead implementers reading top-to-bottom |

### Decision summary (final)

| Decision | Answer |
|---|---|
| Q1 — Scope | Phase 1 = teams@-organized meetings ONLY. Phase 1.5 (separate apply, separate R7) extends to CAIO-domain organizers. Phase 2+ = external organizers (deferred per §25.9.3). |
| Q2 — Matching signal | GHL exact-match on canonical organization-level `client_id`. Title is human convention only. |
| O1 — Substrate | Personal Drive `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` (Shared Drive deferred to follow-up plan) |
| O2 — Durable claim | P2 pulled forward; BQ-backed, `fileId`-keyed |
| O3 — Multi-org rule | Strict Unmatched + Patricia-Promote |
| ACL delivery | ❌ NOT delivered Phase 1 — explicitly deferred to dedicated ACL plan (likely Shared Drive substrate change) |

### Architecture (final, Phase 1 = teams@ only)

```
GHL contacts ──┐
               ▼
        Node 11b (UNCHANGED)
               │
               ▼
        Node 12b "Matched?" → main[1] FALSE → Node 14 (P1-fixed: short-circuit on null/skipDriveOps)
               │ main[0] TRUE
               ▼
        Node 12c "client_id resolution" (NEW)
               │
               ▼
        Node 12d "BQ pre-copy claim" (NEW — keyed on fileId)
               │
               ▼
        Path Z IF (UNCHANGED — `=== 'teams@chiefaiofficer.com'`)
               │ TRUE                                 │ FALSE
               ▼                                      ▼
        Node 10 (UNCHANGED — same parents,         Bypass-Copy (existing — metadata-only;
        no flag, writes to 1wrrM…06eD)             Patricia/Ramona/external organizers
               │                                    continue this path until Phase 1.5)
               ▼
        Node 13 (MODIFIED — registry lookup +
        bulk-bootstrap + lazy-create on miss)
               │
               ▼
        Pinecone, BQ ledger
```

### Modified / new node inventory (final)

| Node | Action | Notes |
|---|---|---|
| Node 10 | UNCHANGED | Stays writing to `1wrrM…06eD`; no `supportsAllDrives` flag (personal Drive). |
| Node 12b | UNCHANGED | |
| Node 12c — client_id resolution | NEW | Code node. Reads matched contacts from Node 11b. If exactly 1 distinct GHL `client_id` → emit `routedClientId`. If 0 or ≥2 distinct → emit `routedClientId: null` and route via Node 12b FALSE → Node 14 Unmatched. |
| Node 12d — BQ pre-copy claim | NEW | HTTP Request to BQ `tabledata.insertAll` on `precopy_claim` table. insertId = `${fileId}`. NOT NULL fields explicit (BQ DEFAULT ignored on streaming insert). |
| Node 13 | MODIFY | (a) Registry lookup keyed on `routedClientId` → `shared_drive_folder_id` (read from `client_folder_registry`). (b) **If lookup misses (new GHL client) → lazy-create folder + insert registry row in same atomic transaction.** Both bulk-bootstrapped subfolders AND lazy-created subfolders live under `1wrrM…06eD`. |
| Node 13a — processedFiles dedup | DELETE | Replaced by Node 12d BQ claim. |
| Node 14 | MODIFY | IF-short-circuit on `skipDriveOps OR copiedFileId == null` (P1 fix). NO `supportsAllDrives` flag. Existing `1wrrM…06eD/Unmatched/` is destination. |
| `Dedup External-Org Alert` (Apr 21 / Phase C.5a) | MODIFY | Switch from `staticData.externalOrgAlertsSeen` to BQ `slack_notification_dedup` lookup. Listed in P2 op sequence. |
| Path Z IF condition | UNCHANGED in Phase 1 | Still `=== 'teams@chiefaiofficer.com'`. Phase 1.5 modifies to `endsWith('@chiefaiofficer.com')` after R7a-equivalent review for CAIO-domain extension. |

### BigQuery tables (final)

| Table | Schema | Role |
|---|---|---|
| `client_folder_registry` (NEW) | `client_id STRING NOT NULL`, `display_name STRING`, `drive_folder_id STRING NOT NULL`, `created_at TIMESTAMP NOT NULL`, `merged_from_legacy_folder_ids STRING REPEATED` | Registry; bulk-seeded for historical clients, lazy-extended for new clients. |
| `precopy_claim` (NEW) | `claim_key STRING NOT NULL` (= `fileId`), `conference_id STRING`, `claimed_at TIMESTAMP NOT NULL`, `worker_exec_id STRING` | Idempotent pre-copy claim, replaces `staticData.processedFiles`. |
| `slack_notification_dedup` (NEW) | `dedup_key STRING NOT NULL` (= `fileId`), `notification_type STRING`, `dedup_at TIMESTAMP NOT NULL` | Subsumes Apr 21 `staticData.externalOrgAlertsSeen` + new unmatched-alert dedup. |
| `WF-BQ-Audit-Insert.VALID_TABLES` | MODIFY | Add the three new tables. Coordinate with Phase 2 pre-spec (`reports/phase-2-atomic-prespec.md`) — both plans extend VALID_TABLES; whichever ships second must include both deltas. |
| `conference_ledger` | UNCHANGED | No backfill (no cross-Drive move; file IDs unchanged). |

### MCP op sequence (final)

**Pre-cutover (separable atomic applies — can ship over multiple days):**

1. **P1** (1 op): IF-short-circuit before Node 14 on `skipDriveOps OR copiedFileId == null`. Independent. Ships first.
2. **P2** (~8 ops): create `precopy_claim` + `slack_notification_dedup` + `client_folder_registry` BQ tables; update `WF-BQ-Audit-Insert.VALID_TABLES`; insert Node 12d after Node 12c position in topology; modify `Dedup External-Org Alert` to read from BQ instead of staticData; delete Node 13a; smoke-test idempotency.
3. **P3 V0 DWD probe** (Claude-driven n8n test workflow, NOT manual): empirically verify DWD `files.copy` works for one non-teams@ CAIO organizer's recording. Document outcome in SOP Deviations. **Required for Phase 1.5, not Phase 1.** Run early so Phase 1.5 isn't blocked when ready.
4. **Registry bootstrap** (~5 ops): populate `client_folder_registry` from a one-shot GHL `/contacts` API page-through (Python script writing to BQ). Bulk-create per-client subfolders inside `1wrrM…06eD` for clients with ≥1 historical meeting. **Rename legacy `Paul Jacobson/` and `Nikki Macleod/` in-place to their resolved company names** (preserves folder IDs); record originals in `merged_from_legacy_folder_ids`.

**Phase 1 cutover (single atomic MCP `update_partial_workflow` — scheduler paused, after-hours):**

5. Insert Node 12c (`client_id resolution`).
6. Modify Node 13 jsCode: registry lookup + lazy-create on miss.
7. Re-enable scheduler.

**Estimated: ~3 ops in cutover apply, ~14 pre-cutover ops total. Far smaller than the original ~22-op cutover.**

### Phase 1.5 — Path Z reversal (separate plan, separate apply)

**Triggered by:** P3 V0 probe PASS + R7a-equivalent privacy review PASS.

**Scope:** Modify Path Z IF condition from `=== 'teams@chiefaiofficer.com'` to `endsWith('@chiefaiofficer.com')` to extend Drive-copy coverage to Patricia, Ramona, Allison, etc.

**Why separate:** It's a *new* data flow (recordings copied that weren't being copied before). R7a is required because the surface change is real. Bundling with Phase 1 made the R7a skip rationale false; un-bundling restores honest sequencing.

**Effort:** ~1 op + R7a review (~10 min subagent). Single-op rollback (revert IF condition).

### Phase 1b — Legacy reorganization (still split per C2-4)

**Triggered by:** Phase 1 stable for 7+ days. R7b PASS gate.

**Scope:** Reparent the ~30-day backlog of files at root of `1wrrM…06eD` and contents of legacy subfolders into the new client-named subfolders or `Unmatched/`. Files stay within the same Drive — `files.update` with `addParents`/`removeParents`. File IDs preserved; no BQ ledger backfill.

**Step 0 (R7b-mandated §25.9.3 audit):** for each legacy file, determine source organizer; if non-CAIO-domain → DELETE per §25.9.3 boundary, do NOT reparent into a client-named folder.

**Classification ladder (narrowed per C2-5):**
1. Title pipe-parse → CSV suggestion only
2. Legacy folder hint → CSV suggestion only
3. Human approval (Patricia or Ramona) on the CSV before any move
4. Default → Unmatched

**Pairing:** Recording + Notes-by-Gemini for the same meeting move together; pair on `<MeetingTitle> - YYYY/MM/DD HH:MM PDT` prefix.

**Audit trail:** `wf_audit.legacy_reorg_2026_04_27` BQ table records every move (file_id, original_parent, new_parent, classification_step, approver, executed_at).

### Review plan

- **R1** — Subagent code-mechanics review of P1 + P2 + Phase 1 cutover MCP payloads, pre-apply.
- **R2** — Codex co-validate ✅ already complete (3 rounds).
- **R3** — Pre-apply MCP payload review of cutover-day op block (subagent reads live WF-11 jsCode, verifies find/replace correctness).
- **R7a** — ✅ **SKIPPED for Phase 1** (no new data surface — Phase 1 = teams@-organized only, which is already being copied today). Logged as SOP Deviation #8. **Required for Phase 1.5** (not skippable when Path Z reverses).
- **R7b** — ✅ **REQUIRED** for Phase 1b legacy reorg. Surface: §25.9.3 deletion of pre-Path-Z external-organizer files, third-party-attendee retroactive data handling.

### Post-apply verification (Phase 1)

1. WF-11 next 30-min poll: status=success, all expected nodes execute, `precopy_claim` row written, no duplicate copies on second poll.
2. Routing smoke: synthetic teams@-organized meeting with one matched Gould attendee → file lands in `1wrrM…06eD/Gould/` (registry-resolved).
3. Lazy-create smoke: synthetic teams@-organized meeting matching a NEW GHL client (no registry row) → folder auto-created + registry row inserted; subsequent meeting for same client uses existing folder (no double-create).
4. Multi-org smoke: synthetic teams@-organized meeting with attendees from two distinct GHL orgs → file lands in `Unmatched/`; Slack notification fires; `slack_notification_dedup` row written.
5. Path Z metadata-only verification: non-teams@ organizer (Patricia) → unchanged metadata-only behavior (Phase 1 doesn't touch this path).
6. Dedup smoke: trigger external-org alert twice for same meeting; verify second trigger suppressed via `slack_notification_dedup` BQ lookup.

### Rollback

- **Track 1 v2a stopgap** (single MCP call): `removeConnection Node 12b → Node 13` to dead-end the matched path. Existing pattern from Deviation #3.
- **Full Phase 1 rollback**: pre-apply state captured via `n8n_get_workflow` snapshot → `update_partial_workflow` with reverse delta. Pre-apply, store rollback delta in `reports/path-rocket-rollback-payload.json`.
- BQ table drops: `client_folder_registry`, `precopy_claim`, `slack_notification_dedup`. Optional — can leave them empty without affecting WF-11 if Phase 1 is rolled back.

### SOP Deviations (final)

- **#5** — Pull P2 (durable pre-copy claim) into folder-structure plan, ahead of original Track 3 / Phase C.5c slot. Rationale: V-5 made it correctness-load-bearing.
- **#6** — *Re-scoped*: Path Z reversal now in **Phase 1.5** (separate apply), no longer in this plan. Phase 1 ships without Path Z change. Deviation entry will be drafted with Phase 1.5 plan.
- **#7** — Phase 1b legacy reorganization with §25.9.3 deletion step. R7b PASS required.
- **#8** — R7a waiver for **Phase 1**. Rationale (revised): Phase 1 = teams@-organized meetings only. Files already being copied today via Node 10. Phase 1 only changes WHICH SUBFOLDER they land in. No new data flow, no third-party data exposure, no organizer change. Compensating control: R7a-equivalent review *is required* for Phase 1.5 (Path Z reversal). User-authorized 2026-04-27.

### Open follow-ups (post-Phase-1)

- **Phase 1.5**: Path Z reversal. Triggered after P3 PASS + R7a PASS.
- **Phase 1b**: Legacy reorg with §25.9.3 deletion. Triggered after Phase 1 stable + R7b PASS.
- **ACL delivery**: explicitly NOT in Phase 1. Requires either dedicated personal-Drive-grant workflow OR Shared Drive migration. Separate plan.
- **Promote handler null-client_id gap (R3-C3)**: when Patricia clicks "Promote: Client" on an Unmatched record (no GHL match), the existing handler has no client_id to upsert with. Phase 2 follow-up: extend handler to accept client_id from Slack modal.
- **Notes-by-Gemini ACL leak vector (C2-M3)**: Notes Doc has full transcript text; cross-client references can leak across folder boundaries. Phase 2 design.
- **Reclassification cascade with explicit-grant revoke (C2-M4 + ME-2)**: when Patricia reclassifies a meeting post-Promote, file move + ACL re-evaluation. Phase 2.

---

## Verification of plan against original brief

| Brief requirement | Plan delivers | How |
|---|---|---|
| Main team folder "Meeting Recordings" | ✅ | Existing personal-Drive folder `1wrrM…06eD` (no substrate change post-Round-3 simplification) |
| Per-client folder named after the client | ✅ | Registry-keyed; folder display name = company name (V-6); subfolders live inside `1wrrM…06eD` |
| Recordings filed in correct client folder | ✅ | Exact-match GHL routing on canonical `client_id` |
| Unmatched folder for unlinked calls | ✅ | Existing `Unmatched/` subfolder (production-confirmed Apr 14); Patricia-Promote handles re-routing |
| Selective per-client ACL | ❌ NOT DELIVERED in Phase 1 (Round 4 honest re-mapping per Codex C3-2) | Phase 1 delivers folder *organization*, not access *control*. ACL deferred to dedicated follow-up plan. Likely substrate change (Shared Drive) required for the brief's stated boundary strength. |
| Originals remain safe on personal Drive | ✅ | `files.copy` preserves originals (existing behavior) |
| Title format `[client] \| [meeting type]` | ⚠️ | Treated as human convention, not routing input. Documented as intentional simplification per CX-S1. |
