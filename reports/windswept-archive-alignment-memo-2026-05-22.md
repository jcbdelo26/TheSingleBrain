# Stage-2 Alignment Memo — windswept-archive

_Generated: 2026-05-22 · Stage 2 of the meeting-recording-automation alignment exercise_
_Slug: `windswept-archive-alignment-memo-2026-05-22`_
_Pairs with: [windswept-archive-inventory-2026-05-22.md](windswept-archive-inventory-2026-05-22.md) (Stage 1) + [pm-automation-doc-source.txt](pm-automation-doc-source.txt) (PM's exported doc)_

## TL;DR (read this first)

The PM's documented automation is **not an alternative to WF-11 — it is a second, parallel meeting-recording pipeline running on the same `teams@chiefaiofficer.com` Drive surface, owned by a different team, with no documented coordination handshake to Single Brain's substrate.**

Two pipelines × one Drive folder × different classification logic × no shared dedup × no shared audit trail. This is not a one-off drift. It is a **structural co-tenancy** that has been quietly active and will continue producing artifacts inside a folder that the Single Brain Charter §10.2 names as in-scope ingestion territory.

The recommendation in this memo: **before any Single Brain workflow changes touch the "Meet Recordings" folder, run a 30-minute reconciliation probe** (described in §5) to confirm which pipeline is dropping which files and whether the two are colliding today. Stage 3 (divergent lenses) should fire on the **co-tenancy surface** specifically — not on the PM's pipeline in isolation, and not on WF-11 in isolation.

This is a recommend-only memo. No production changes proposed without operator gate.

---

## 1. What the PM's doc actually describes

Workflow identity:

- **Workflow ID**: `1CiiVHU70LtdM5qf`
- **Workflow name**: "Extract Meeting Notes from Email"
- **Owner account**: `teams@chiefaiofficer.com`
- **Status**: Active
- **Last n8n-tagged**: 2026-05-19 (tag: "Google Meet")
- **Authored doc version**: 1.0 (generated from workflow export)

Pipeline shape (6 sequential n8n nodes + downstream 4-step Zap):

```
Gmail Trigger (1-min poll on gemini-notes@google.com, subject "Notes:")
  → Extract Google Drive Links (HTML CSS selectors on email body)
  → Split Drive Links (one item per link)
  → Extract File ID and Type (jsCode regex on URL + curly-quote title extraction)
  → Get File Metadata (download from source Drive)
  → Upload File to "Meet Recordings" folder (ID: 1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD)
        ↓ (~5 min Zapier poll latency)
Zapier: New File in "Meet Recordings"
  → AI by Zapier (OpenAI GPT-4.1 nano via askai@chiefaiofficer.com)
       prompt: extract client name from "{Client} | {Topic}" filename, else "Unmatched"
  → Google Drive: Find/Create folder matching client name (inside "Meet Recordings")
  → Google Drive: Move file into matched/created sub-folder
```

End-to-end latency claimed: 1–7 minutes (Gemini email → file in client folder).

**Credentials (named in the doc — these are auth surfaces, not secrets):**
- Gmail OAuth2 — n8n credential ID `4gQnGImqn9TqDlc1`, named "Gmail - teams@chiefaiofficer.com"
- Google Drive OAuth2 — n8n credential ID `9aqj3GKkZyKUCcce`, named "Google Drive teams@chiefai"
- Zapier OpenAI — connection "ChatGPT" tied to `askai@chiefaiofficer.com`

**What the doc says was rejected** (from your message, not the doc itself):

1. ❌ n8n copying from each user's personal Drive directly — n8n can't access other Workspace users' Drives. Hard limitation.
2. ❌ Native Google Workspace automation — "Gemini is too busy" errors; recordings went missing.
3. ✅ n8n (email trigger) → teams@ Drive → Zapier (AI sorter) → client sub-folders **← what they shipped**

## 2. Side-by-side comparison: PM's pipeline vs Single Brain WF-11

| Dimension | PM's pipeline (`1CiiVHU70LtdM5qf`) | Single Brain WF-11 (`IVkTrwmXcpuGDu6J`) |
|---|---|---|
| **Trigger source** | Gmail polling (1 min) on `gemini-notes@google.com` notes emails | Schedule trigger (30 min) probing Calendar + Drive directly |
| **Node count** | 6 (linear chain) | 47 (multi-path with Path Z metadata-only + Round 5 routing) |
| **Account identity** | `teams@chiefaiofficer.com` (operator-tier OAuth + Zapier `askai@`) | `teams@chiefaiofficer.com` (DWD impersonation via SA-JWT) |
| **Routing logic** | Zapier AI (GPT-4.1 nano) on filename `{Client} \| {Topic}` | n8n Node 13 jsCode → `domain_key` → `client_folder_registry` BQ lookup |
| **Routing-key authority** | Free-text meeting title (set by host at meeting-creation time) | Organizer email domain + canonical `domain_alias` table |
| **Substrate (BQ)** | None | `conference_ledger` row per route (Phase 1 baseline + Layer-2 v1 deferred) |
| **Substrate (Pinecone)** | None | `caio-engagements` (matched) / `caio-pending-review` (unreviewed) |
| **Audit trail** | n8n Executions tab + Zap History only (UI-only, no queryable substrate) | BQ ledger row per route + Slack #ops-alerts on PM Review |
| **PM-Review-in-the-loop** | None — Zapier auto-routes; no human approval gate | Slack DM Promote button → WF-11b-Commands → WF-11b-Promote |
| **Dedup** | None per PM doc §9: "If the same Gemini email were ever re-processed, the file would be uploaded a second time with the same name (Drive allows duplicates by name)" | `processedFiles` staticData on n8n + `conference_ledger` natural key |
| **Fallback for ambiguous routing** | Folder literally named "Unmatched" (auto-created) | `pending_classification` routingReason → `caio-pending-review` namespace |
| **Error notification** | None per PM doc §9: "No notification on failure. Shows up in n8n Executions tab but does not currently page anyone" | `errorWorkflow` (`2cAM8nV2jR2krrMN`) + Slack #ops-alerts on uncaught errors |
| **Identity isolation** | Single OAuth credential for teams@ — broad scope, no granular revocation | SA-JWT with documented 11-scope DWD grant; per-API revocable |
| **Compliance posture** | No DSAR/CalECPA/BIPA hooks documented | Charter + LIA 2026 + Deviation register; R7 privacy-compliance-checker as 4th review round |
| **Time discipline** | Polling cadence: 1 min (Gmail) + 5 min (Zapier) = 1–7 min E2E | 30-min Schedule trigger + 3-min WF-12 Calendar watcher |
| **Drive target** | `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` ("Meet Recordings" on teams@ My Drive) | teams@ root + per-client folder via `client_folder_registry` |
| **Path-Z analog** | None — every file lands in "Meet Recordings" regardless of organizer | Path Z (Deviation #4): non-teams@ organizers get metadata-only routing (no Drive copy) |

## 3. The co-tenancy finding (the headline drift)

Both pipelines write into the **same Drive surface** (the `teams@chiefaiofficer.com` account). The PM's pipeline targets the specific folder `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` ("Meet Recordings"). WF-11's Node 10 copies the recording into the teams@ root before Node 10b moves it into a per-client folder under the same teams@ Drive.

**Open question: are they the same root tree?**
The Charter §10.2 names the two Single-Brain-scope Drives as "Single Brain — Raw" and "Single Brain — Promoted". The PM doc names "Meet Recordings" as a folder on teams@'s **My Drive** (not a Shared Drive). It is currently unclear whether:

- (A) "Meet Recordings" is a top-level folder on teams@'s personal My Drive, distinct from the two Single Brain Shared Drives — in which case the two pipelines are co-tenants on the *account* but not the *Drive*, and the collision risk is at the OAuth/DWD layer rather than the file layer.
- (B) "Meet Recordings" is inside one of the two Single Brain Shared Drives — in which case the two pipelines are co-tenants on the **same folder tree** and may be producing duplicate or conflicting files for the same meeting.

**This is a 5-minute Drive probe to resolve** (see §5).

## 4. Drifts the PM's doc reveals (additive to the 12 from Stage 1)

These are new drifts surfaced specifically by reading the PM's doc against the inventory. Numbered D13+ to extend the Stage-1 set.

### D13. Two pipelines, one Drive surface, no governance handshake
- **Drift**: PM's pipeline (`1CiiVHU70LtdM5qf`) and WF-11 (`IVkTrwmXcpuGDu6J`) both write to `teams@chiefaiofficer.com` Drive. Neither workflow's spec mentions the other. The Single Brain Decision-Action Tracker has zero entries about the PM's pipeline. The PM's doc §11 (change log) has zero mention of WF-11.
- **Citations**: `pm-automation-doc-source.txt:107` (Meet Recordings folder ID) vs Stage-1 inventory §4.4 (WF-11 teams@ Drive Node 10) vs `docs/SingleBrain_DecisionActionTracker.md` (17 rows, none reference workflow `1CiiVHU70LtdM5qf`).
- **Why it matters**: Two routing logics for the same input class (Gemini-noted meetings) means deterministically wrong outcomes when they disagree. Example: a Meet hosted by `josh@chiefaiofficer.com` whose title doesn't contain ` | ` will land in PM-pipeline's "Unmatched" folder AND in WF-11's `pending_classification` route. Same meeting, two records, no shared dedup.

### D14. PM's pipeline has no audit-trail substrate
- **Drift**: PM doc §9 explicitly notes "No notification on failure" and §1 advertises "no human intervention." Single Brain's Charter §8 + §1.1 declare `conference_ledger` as the precedent ledger for all meeting routes.
- **Citations**: `pm-automation-doc-source.txt:669` (no notification on failure) vs `docs/SingleBrain_Substrate_Charter_v0.md` §8 (conference_ledger as authoritative ledger).
- **Why it matters**: Meetings processed by the PM's pipeline are invisible to BQ. If Patricia/Ramona later ask "which meetings did we process last week?", the answer requires querying TWO surfaces (BQ ledger + Drive file-list diff) with no join key.

### D15. Routing-key authority mismatch
- **Drift**: PM's pipeline uses host-set free-text meeting title (`{Client} | {Topic}` convention enforced by social policy). WF-11 uses organizer-email domain canonicalized via `domain_alias` table (enforced by data).
- **Citations**: `pm-automation-doc-source.txt:735` ("Train everyone hosting Google Meets to name meetings in the {Client Name} | {Topic} format") vs MEMORY entry `client_slug is explicit authz fact (K2)` + Stage-1 inventory §4.1 (Node 13 jsCode domain_key).
- **Why it matters**: The K2 rule in CLAUDE.md says "production auth MUST come from explicit per-conference grant" — `hermes_authorization.client_slug`. PM's pipeline does NOT meet this bar (title is host-set text, not a per-conference grant). When `hermes_authorization` table comes online, PM's pipeline becomes a non-compliant source of "matched" routing.

### D16. AI-classification model & vendor surface
- **Drift**: PM's pipeline calls OpenAI GPT-4.1 nano via Zapier's `askai@chiefaiofficer.com` ChatGPT connection. Single Brain has no documented OpenAI dependency in the WF-11 ingestion path (LLM calls happen in Krez/HumanInTheLoop one-shot ingest paths only).
- **Citations**: `pm-automation-doc-source.txt:812` (GPT-4.1 nano via askai@) vs Stage-1 inventory §4.1 (WF-11 Node 13 jsCode — no LLM call).
- **Why it matters**: Privacy/compliance surface. The PM's pipeline sends meeting titles to OpenAI (a third-party processor). Meeting titles often contain client names and topic specifics. Single Brain's LIA + Charter posture has not been audited for this disclosure pattern. R7 privacy-compliance-checker has never reviewed `1CiiVHU70LtdM5qf`.

### D17. Dedup-policy divergence and re-processing risk
- **Drift**: PM doc §9: "If the same Gemini email were ever re-processed, the file would be uploaded a second time with the same name (Drive allows duplicates by name)." WF-11 has `processedFiles` staticData + Path Z dedupe guard.
- **Citations**: `pm-automation-doc-source.txt:667` vs CLAUDE.md mention of "Path Z dedupe fix: Node 14b loopCount guard prevents duplicate Slack DMs" + MEMORY entry on WF-11 Path Z dedupe.
- **Why it matters**: Operator-replay scenarios (re-firing a past execution to fix a bug) silently double-write under PM's pipeline. Under WF-11 they are idempotent.

### D18. Fragility surfaces explicitly enumerated by the PM
The PM's own doc §5.4 + §9 enumerates 5 fragility surfaces, all of which Single Brain would normally route through a deviation/Tracker entry:

| PM-acknowledged fragility | Single Brain handling pattern |
|---|---|
| Curly-quote regex `/“([^”]+)”/` breaks if Gemini changes email template | Would be an SOP Deviation + R3 validate_node gate |
| New Drive URL shape (e.g. `/presentation/d/`) falls through if/else | Would be a Round-5-style routing-enum amendment |
| Gmail trigger filter sender/subject mismatch | Would be a pre-flight live-surface receipt (per `sb-preflight-receipts`) |
| Email `headers.date` shape change | Would be a downstream-consumer dry-run failure |
| Polling quota exhaustion from every-minute Gmail trigger | Would be a Tracker row with `unblock_trigger` |

None of these have entries in the SOP Deviations register or Tracker. The PM's pipeline operates entirely outside the Single Brain change-discipline boundary.

## 5. Recommended reconciliation probe (operator-fireable, 30 min)

Before any Single Brain change touches Meet Recordings — and before Stage 3 fires — we need ground truth on whether the two pipelines are colliding. Three probes; all are read-only.

### Probe A — Drive layout reconciliation (5 min, operator-runs in browser)

1. Open `teams@chiefaiofficer.com`'s Drive in browser.
2. Navigate to folder ID `1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD` (PM's "Meet Recordings").
3. Capture the answer to: **Is this folder in My Drive, or inside a Shared Drive?**
4. If Shared Drive: which Shared Drive ID? Compare to Charter §10.2 named Drives ("Single Brain — Raw" / "Single Brain — Promoted").
5. List the immediate sub-folders. How many client folders has Zapier auto-created? Is there an "Unmatched" folder? How full is it?

Resolves: §3 (A vs B branching question) and whether the file collision is folder-level or only account-level.

### Probe B — BQ ledger join probe (10 min, MCP-runnable)

Query `conference_ledger` for the last 7 days:
```sql
SELECT
  DATE(created_at) AS day,
  routing_reason,
  COUNT(*) AS routes,
  COUNT(DISTINCT recording_file_id) AS unique_recordings
FROM `single_brain_audit.conference_ledger`
WHERE created_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY day, routing_reason
ORDER BY day, routes DESC
```

Compare to Drive folder file counts from Probe A. **Gap = meetings PM's pipeline processed but WF-11 didn't record.** That gap is the empirical co-tenancy size.

### Probe C — n8n executions diff (10 min, MCP-runnable)

For the same 7-day window, list executions of `IVkTrwmXcpuGDu6J` (WF-11) and `1CiiVHU70LtdM5qf` (PM's pipeline). Cross-reference: any timestamp window where PM's pipeline fired but WF-11 did not is a candidate "ghost meeting" — recorded by the PM's automation but invisible to Single Brain's substrate.

### Probe D — Gmail filter overlap check (5 min, operator-runs in Gmail)

In `teams@chiefaiofficer.com` Gmail, run the search:
```
from:gemini-notes@google.com subject:"Notes:" newer_than:7d
```
Count results. Compare to PM's pipeline execution count from Probe C. Equal = no PM-pipeline misses. Greater = PM's pipeline missed N emails.

## 6. Three approaches (with my recommendation)

After Probe A-D resolve the empirical co-tenancy size, you'll have three structural options for the alignment. Listed in order of escalating invasiveness:

### Approach 1 — Recognize and Document (lowest invasiveness)
- Add the PM's pipeline to `docs/SingleBrain_SOP_Deviations.md` as Deviation #11 (or Tracker row) — explicit recognition that two pipelines exist, with the explicit decision NOT to harmonize them.
- Add a row to `client_folder_registry` (or a sibling table) cataloging the PM's "Meet Recordings" sub-folders so they're at least visible to BQ-side queries.
- Add a one-paragraph entry to CLAUDE.md § Single Brain Operations naming both pipelines.
- **Pro**: zero production change; immediate visibility.
- **Con**: collisions continue silently; D14 (no audit trail) persists.

### Approach 2 — One-way reconciliation (medium invasiveness) ← **my recommendation**
- Build a small n8n workflow (let's call it WF-Recon-Meet-Recordings, ~5 nodes) that, on a 1-hour schedule, lists the PM's "Meet Recordings" folder, diffs against `conference_ledger`, and inserts `external_pipeline` routingReason rows for files the PM's pipeline produced but WF-11 didn't record.
- This gives Single Brain BQ-side visibility into PM-pipeline meetings WITHOUT breaking the PM's pipeline or touching its code.
- **Pre-build Gate check** for this new workflow:
  - Q1 worth answering more than once? **YES** — runs on schedule, every hour.
  - Q2 does the answer change as business changes? **YES** — set of meetings grows daily.
  - Q3 more than one future asker? **YES** — Patricia (PM), Ramona (Ops), and the substrate need it.
  - **All YES → passes Pre-build Gate.** Build is architecturally justified.
- **Pro**: closes D14 (no audit trail) without forcing the PM's team to change their automation. Gives Single Brain a "non-canonical input" surface that can grow as more sibling automations appear.
- **Con**: still two pipelines. Doesn't address D15 (routing-key authority).

### Approach 3 — Pipeline merge (highest invasiveness)
- Re-implement the PM's automation as a sub-path inside WF-11 (or beside it), so the Gmail trigger becomes a third trigger source for WF-11 alongside the existing Schedule + WF-12 Calendar paths.
- Deactivate `1CiiVHU70LtdM5qf` once parity is verified.
- **Pro**: single pipeline, single audit trail, single routing authority.
- **Con**: requires the PM team to give up workflow ownership; requires R1+R2+R3+R7 review chain; high coordination cost; risks WF-11 stability (currently 100% green per latest handoff); pulls operator attention away from G-A criterion 2 induced-test fire (Wave 2 unblock).

**My recommendation: Approach 2.** It closes the worst drift (D14, no audit trail) with bounded blast radius and respects the PM team's pipeline ownership. It also passes the Pre-build Gate cleanly. Approach 3 is right *eventually* but should not happen before G-A criterion 2 is closed.

## 7. Stage-3 gate — which drifts merit divergent lenses?

Per the original brief: Stage 3 (divergent lens sub-agents) fires ONLY on drifts that benefit from multi-characteristic synthesis. Not every drift qualifies.

Triage of all 18 drifts (Stage-1 D1-D12 + Stage-2 D13-D18):

| Drift | Severity | Stage-3 candidate? | Why |
|---|---|---|---|
| D1 dead-code skill list mismatch | Low | No | Operator triage; not a synthesis question |
| D2 presentation slides dormant | Low | No | Out of scope for recording-mapping |
| D3 time-skill double entry | Trivial | No | One-line decision |
| D4 Pre-build Gate runtime read | Low | No | Verifiable on next closeout |
| D5 INDEX.md self-report stale | Low | No | One-line fix |
| D6 PLAN.md tri-source conflict | Medium | No | Operator decision, not lens-divergent |
| D7 Tracker rows mass-overdue | **High** | No | Process gate, not synthesis |
| D8 Charter §10.2 amendment pending | **High** | Maybe | If we choose Approach 3, lenses help |
| D9 G-A criterion 3 alignment | Low | No | Documentation reconciliation only |
| D10 Registry probe self-resolved | Trivial | No | Documentation artifact |
| D11 WF-08 deactivation echo | Low | No | Cleanup task |
| D12 WF-11 node count delta | Low | No | One-line restatement |
| **D13 Two pipelines, one Drive, no handshake** | **High** | **YES** | **Multi-lens synthesis essential** |
| **D14 PM pipeline no audit substrate** | **High** | **YES** | **Resolution depends on Approach 1/2/3 choice** |
| **D15 Routing-key authority mismatch** | **High** | **YES** | **K2 compliance question** |
| **D16 AI-classification vendor surface** | **High** | **YES** | **Compliance/privacy lens needed** |
| D17 Dedup-policy divergence | Medium | Maybe | Mechanical fix once D13/D14 chosen |
| D18 PM-acknowledged fragilities | Medium | No | Mechanical fix per pattern |

**Stage-3 candidates: D13, D14, D15, D16** (and possibly D8 + D17 depending on Approach choice).

These four are exactly the kind of question where divergent lenses pay off:

- **Algorithmic lens**: routing-correctness analysis when two algorithms classify the same input
- **Behavioral lens**: what does the host actually do? What does the PM actually need? Empirical user behavior
- **Infrastructural lens**: storage/dedup/idempotency at the Drive+BQ+Pinecone substrate layer
- **Regulatory lens**: DSAR scope on PM-pipeline files; CalECPA implications
- **Compliance lens**: K2 rule applicability; R7 privacy-compliance-checker on `1CiiVHU70LtdM5qf`
- **Time-based lens**: 1–7 min PM latency vs 30-min WF-11 latency vs PM-Review human latency; race conditions
- **Identity-based lens**: OAuth-token-ownership analysis; what happens when teams@ rotates credentials; cross-tenant identity propagation

## 8. Recommended next 3 actions (in order)

1. **Operator runs Probes A-D** (~30 min total) to ground-truth the co-tenancy.
2. **Operator picks among Approach 1, 2, or 3** (memo recommends Approach 2; this is the load-bearing decision).
3. **If Approach 2 or 3, AND if D13/D14/D15/D16 still feel unresolved after the probe results**, fire Stage 3 with the 7 listed lenses targeting those four drifts only. Each lens produces ≤500-line report; converge via `synthesize-into-codebase` pattern.

If Approach 1 is picked, Stage 3 is **not needed** — it's a documentation update + Deviation entry + Tracker row, none of which benefit from lens-divergence.

## 9. Open questions still unresolved by the PM's doc

These need either a follow-up doc, a conversation with Patricia/Ramona, or operator-side judgment:

Q1. **Why was WF-11 not mentioned in the PM's doc?** Was the PM team aware of WF-11 when they shipped `1CiiVHU70LtdM5qf`? If they were aware: what was the decision rationale for parallel rather than merged?
Q2. **Who is the primary owner of `1CiiVHU70LtdM5qf`?** PM doc §11 lists "Suggested fields for the team to fill in" but no owner is named.
Q3. **What is the volume?** How many files/week land in "Meet Recordings"? Without this, the co-tenancy size estimate is qualitative only.
Q4. **Has the PM's pipeline ever conflicted with a known WF-11 routing decision?** I.e., a meeting where Patricia later moved a file from "Unmatched" to a different folder because WF-11 had already routed it correctly elsewhere.
Q5. **Did the rejection note ("Gemini is too busy" errors)** refer to native Google Workspace automation that WF-11's predecessor relied on? If so, that's relevant history for the merge approach (Approach 3).

## 10. Cross-references

- Stage 1 inventory: [windswept-archive-inventory-2026-05-22.md](windswept-archive-inventory-2026-05-22.md)
- PM source doc: [pm-automation-doc-source.txt](pm-automation-doc-source.txt)
- Charter §10.2 (Drive scope): [../docs/SingleBrain_Substrate_Charter_v0.md](../docs/SingleBrain_Substrate_Charter_v0.md)
- WF-11 latest live state: [../docs/SingleBrain_Handoff_2026_05_19.md](../docs/SingleBrain_Handoff_2026_05_19.md)
- K2 authz rule (CLAUDE.md § Vocabulary): rooted in MEMORY entry `client_slug is explicit authz fact (K2)`
- Pre-build Gate: CLAUDE.md § Vocabulary

---

_End windswept-archive alignment memo · 2026-05-22._
