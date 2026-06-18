# Operator Probe Scripts — A, B, D

_Generated: 2026-05-22 · companion to [windswept-archive-alignment-memo-2026-05-22.md](windswept-archive-alignment-memo-2026-05-22.md) §5 + [windswept-archive-probe-C-findings-2026-05-22.md](windswept-archive-probe-C-findings-2026-05-22.md)_

Probe C ran via MCP and resolved the urgency question (PM pipeline is low-volume, ~5 trigger fires in 4 days). Probes A, B, D still need YOUR hands — they touch surfaces I can't reach from this session.

Run order: **B first** (highest signal, lowest effort), then **A** (resolves the My-Drive-vs-Shared-Drive question), then **D** (sanity check).

If volume from Probe B comes back at zero or near-zero, **the entire alignment exercise can be deferred** until the PM pipeline shows real production volume.

---

## Probe B — BigQuery ledger snapshot (10 min)

**Purpose**: Count meetings in `conference_ledger` for the same 4-day window as Probe C, by routing reason. Lets us estimate the "ghost meeting" co-tenancy size.

**How to fire**: easiest is to use the SA-JWT one-shot pattern (per MEMORY entry `SA-JWT One-Shot Workflow Pattern for BQ DDL`). Clone the Round5-BQLookup-Probe workflow (`HCzIDsDc6gW9Q2AK`), swap the SQL, activate + trigger + deactivate.

**SQL (read-only — safe to fire)**:

```sql
-- Probe B.1 — 4-day routing-reason histogram aligned with Probe C window
SELECT
  DATE(created_at) AS day,
  routing_reason,
  COUNT(*) AS routes,
  COUNT(DISTINCT recording_file_id) AS unique_recording_ids,
  COUNT(DISTINCT calendar_event_id) AS unique_calendar_events
FROM `single_brain_audit.conference_ledger`
WHERE created_at >= TIMESTAMP('2026-05-18T00:00:00Z')
  AND created_at <  TIMESTAMP('2026-05-22T00:00:00Z')
GROUP BY day, routing_reason
ORDER BY day, routes DESC;

-- Probe B.2 — total routes per day for the window
SELECT
  DATE(created_at) AS day,
  COUNT(*) AS total_routes
FROM `single_brain_audit.conference_ledger`
WHERE created_at >= TIMESTAMP('2026-05-18T00:00:00Z')
  AND created_at <  TIMESTAMP('2026-05-22T00:00:00Z')
GROUP BY day
ORDER BY day;

-- Probe B.3 — last 5 ledger rows (sanity check for shape + freshness)
SELECT
  conference_id,
  calendar_event_id,
  routing_reason,
  domain_key,
  organizer_email,
  recording_file_id,
  created_at
FROM `single_brain_audit.conference_ledger`
ORDER BY created_at DESC
LIMIT 5;
```

**What to look for**:

- If Probe B.1 shows ≥1 `routing_reason = matched_direct` row in the 4-day window → G-A criterion 2 (the Wave-2 unblock gate) has organically closed. Independently load-bearing.
- If `path_z_metadata_only` count > 0 → confirms WF-11 is processing non-teams@-organized meetings (the surface where the PM's pipeline ALSO operates)
- If total routes/day << expected meeting volume → some meetings are not even reaching WF-11

---

## Probe A — Drive folder layout (5 min, browser)

**Purpose**: Resolve memo §3 (A vs B branching) — is "Meet Recordings" on teams@'s My Drive (account-level co-tenancy only) or inside a Shared Drive (folder-level co-tenancy with WF-11)?

**Steps** (run while logged in as `teams@chiefaiofficer.com` or via direct Drive link):

1. Open: `https://drive.google.com/drive/folders/1wrrM3jnvpaYXLLosZ2l9CcO9nukJ06eD`
2. Capture in screenshot or text:
   - Top of page — is there a "Shared drive" banner, or does the breadcrumb show "My Drive > Meet Recordings"?
   - If Shared Drive: what is the Shared Drive's name and ID? (Check the URL path or breadcrumb.)
   - How many sub-folders are inside "Meet Recordings"? (These are auto-created by the Zapier step per PM doc §10.5.)
   - Is there an "Unmatched" folder? If yes, how many files are inside it?
3. Compare the Shared Drive name (if any) to Charter §10.2 named Drives: "Single Brain — Raw" and "Single Brain — Promoted".

**What to look for**:

- **Branch (A)** — "Meet Recordings" is on teams@ **My Drive**: co-tenancy is at the OAuth-token-and-account level only. Risk is contained: the PM's pipeline cannot ever land a file in a Single-Brain-scope Shared Drive. WF-11 also uses teams@ My Drive for its initial Drive landing per Stage-1 inventory.
- **Branch (B)** — "Meet Recordings" is inside one of the two Charter-named Shared Drives: co-tenancy is at the **folder-tree level**. Two pipelines actively producing files into one of the named Single Brain ingestion Drives. Higher urgency.

---

## Probe D — Gmail trigger filter sanity check (5 min, browser)

**Purpose**: Confirm the PM's pipeline isn't silently missing Gemini emails (e.g., due to Gmail label exclusion or trigger lag).

**Steps**:

1. In `teams@chiefaiofficer.com` Gmail, run search: `from:gemini-notes@google.com subject:"Notes:" newer_than:7d`
2. Count results.
3. Compare to: PM trigger-mode execution count in Probe C (5 successful + 1 failed = 6 fires for ~4 days, so extrapolate to ~10-11 for 7 days). If Gmail returns significantly more results than that, the PM's pipeline is missing emails.

**What to look for**:

- Equal → PM pipeline has 100% trigger coverage on Gemini notes emails
- Greater → PM pipeline is missing emails; needs investigation (Gmail trigger config or polling lag)
- Less → PM pipeline is firing on something other than Gemini notes (unlikely given the filter, but worth checking)

---

## Decision tree after probes complete

```
Probe B result?
├── matched_direct ≥ 1 ─────────→ separately: close G-A criterion 2, advance Wave 2
├── PM-pipeline-window routes = 0 ──→ PM pipeline meetings are 100% invisible to BQ; D14 confirmed
├── PM-pipeline-window routes ≥ 1 ──→ overlap exists; need join-key analysis (BQ row vs Drive file)

Probe A result?
├── My Drive ──→ Approach 1.5 (Recognize + Handshake + Light Reconciliation) sufficient
└── Shared Drive (Charter-named) ──→ Approach 2 (full one-way reconciliation workflow) warranted

Probe D result?
├── Gmail count = trigger count ──→ no PM-pipeline coverage gap
└── Gmail count > trigger count ──→ PM pipeline has a missing-emails problem; this is a PM-team incident, not Single Brain's
```

---

## Notes

- All three probes are **read-only**. No production state changes.
- If Probe B requires firing the SA-JWT one-shot pattern, follow the Round5-BQLookup-Probe procedure (clone → swap SQL → activate → trigger → capture exec ID → deactivate → record findings). MEMORY entry `SA-JWT One-Shot Workflow Pattern for BQ DDL` has the full pattern.
- If you'd rather I fire Probe B directly via the n8n MCP, say so and I'll prep the workflow-create call. Operator-gate first because BQ writes-via-MCP create production-state side effects (a new workflow even if briefly active is still a side effect).

---

_End operator probe scripts · 2026-05-22._
