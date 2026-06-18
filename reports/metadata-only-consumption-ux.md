# Metadata-Only Consumption UX — Design Spec (2026-04-25)

**Purpose**: Close the consumption-side gap identified in the Apr 23 session (§25.9.8 + §28 A4). Single Brain's production side is substantively complete — metadata-only records for ~2.6% of meetings (external-organized with CAIO attendee) are written to Pinecone `caio-pending-review` namespace — but there is NO user-facing interface that surfaces these records or differentiates them from canonical records at query time.

**Parent plan**: `reports/provide-clarity-what-s-the-splendid-journal.md` §28 A4 item.
**Related sections**: §25.9.3 (product-constraint framing), §25.9.8 (coverage-fraction sizing), §21.2 (Phase C content-recovery roadmap).

**Status**: DESIGN SPEC — defines intent + architecture + UX patterns; NOT an implementation plan. Build scope estimated Post-Phase-C (after Apr 27 milestone).

**Scope note**: this spec is DESIGN-only. It does not commit to a build date, a specific stack, or a specific UI surface. Its job is to lock in direction so that when implementation begins, the design questions are already answered.

---

## 1. The Problem This Solves

### 1.1 What Users Currently Cannot Do

A CAIO staff member today has NO interface to answer:
- "Show me all meetings I had with Gould Construction last quarter"
- "Who at CAIO attends the most external client meetings?"
- "Which clients do we meet with weekly vs monthly?"
- "Find the last meeting with Paul Jacobson"
- "What meetings happened last Tuesday?"

These queries would succeed against the `conference_ledger` BigQuery table + Pinecone metadata-only records, but no user-facing tool routes them there. Today, the only way to answer them is: (a) ad-hoc n8n / BQ console query run by PTO, or (b) "ask someone who was there." Neither scales.

### 1.2 What Consumption Tiers Exist

Post-Path-Z production reality (per §25.9.8):

| Tier | % of meetings | What's indexed | What a query can find |
|---|---|---|---|
| **Canonical** (CAIO-hosted + organizer-explicit-shared) | ~92.6% at steady state | Content + metadata (transcript embedded in Pinecone; Notes + recording in teams@ Drive) | Full: "what did we discuss with X", "find the agreement on pricing Y", "summarize last Frazer call" + all metadata queries |
| **Metadata-only** (external-organized with CAIO attendee) | ~2.6% | Title, date, attendees, category; NO content | Metadata queries only: who/when/what-title/count/grouping |
| **Out-of-scope** (external-organized, no CAIO attendee) | ~4.8% | Nothing (exempt path) | Nothing |

**The gap**: user-facing queries need to know which tier a result belongs to AND have different affordances for each. A canonical result should offer "open transcript" + "show summary"; a metadata-only result should offer "view calendar event" + "ask attendee for details" + "file a debrief."

### 1.3 Why Design Now, Build Later

- Build before design = users get whatever shipped first (likely a bolted-on Slack bot) and the product-boundary framing gets muddled
- Design now = when WF-13 (May) + downstream search UX work happens, the design constraints are already resolved
- Cost: 1-2 hours of design work now saves ~1 week of rework-after-first-draft-fails later

---

## 2. User Personas + Query Types

### 2.1 Personas

| Persona | Primary queries | Frequency |
|---|---|---|
| **PTO (Josh)** | Cross-client activity inventory ("how many meetings with X this month"); audit/DSAR prep; reporting | Weekly |
| **PM / CSM (Patricia, Ramona)** | Client-engagement recall ("last touch with Y"); meeting-preparation ("what did we promise Z last week") | Daily |
| **Sales (Tina, etc.)** | Contact timeline ("when did we first meet paul@gouldconstruction"); follow-up chasing | Daily |
| **CAIO staff (any attendee)** | Personal retrieval ("what meetings am I in with N this week") | Ad-hoc |
| **Compliance / legal (future)** | DSAR response ("all meetings involving participant X@Y.com"); retention audits | As-needed |

### 2.2 Query Types (Ordered by Tier Compatibility)

**Queries answerable from metadata only** (work against metadata-only AND canonical records):
- **Attendee lookup**: "meetings with X" (filter: `participant_emails LIKE '%X%'`)
- **Time-window**: "meetings last week/month/quarter" (filter: `meeting_date` range)
- **Organizer filter**: "meetings organized by Allison" OR "external-hosted meetings" (filter: `organizer_email` pattern)
- **Category filter**: "client-fulfillment meetings" vs "internal" (filter: `sb_category`)
- **Aggregation**: count, group-by, top-N
- **Title keyword**: "meetings titled 'Kickoff'" (full-text on `meeting_title`)

**Queries requiring content** (work against canonical only):
- **RAG**: "what did we discuss with X about pricing"
- **Fact extraction**: "did we commit to a deliverable in last week's meeting"
- **Summarization**: "summarize my meetings this week"
- **Semantic search**: "meetings where we talked about migration challenges"

**Design principle**: the UX must clearly label which tier a result is from so users set accurate expectations about what follow-up questions are possible.

---

## 3. Interface Surfaces — Evaluation

Three candidate surfaces. Not mutually exclusive; could ship in phases.

### 3.1 Surface A — Slack Bot (`/sb` slash command)

**Pattern**: staff type `/sb meetings with paul@gouldconstruction.com last month` in any Slack channel; bot responds with a formatted result.

**Pros**:
- Meets staff where they already are (Slack is the daily surface)
- Zero new UI to build + learn
- Can leverage existing Slack App infrastructure (WF-04 Slack Ingestion is active; shared credential)
- Fast iteration — incremental query types can ship one at a time

**Cons**:
- Slash-command syntax has learning curve (staff need to remember query patterns)
- Response format constrained by Slack block-kit limits (no rich tables beyond ~10 rows)
- No session state — each query is independent; no "refine this"
- Mobile-friendly but not desktop-optimized

**Scope for v1**: 3 commands — `/sb meetings-with {email}`, `/sb meetings-during {date-range}`, `/sb last-meeting-with {email}`. All return max 10 results with labels distinguishing canonical vs metadata-only.

### 3.2 Surface B — Web Dashboard

**Pattern**: staff visit a `https://single-brain.chiefaiofficer.com` URL; dashboard shows search bar + filters + results.

**Pros**:
- Rich UI: tables, filters, sorting, pagination, result detail panels
- Session state: persistent filters, bookmarks, saved searches
- Desktop-optimized; room for visualization (timelines, activity graphs)

**Cons**:
- Build cost: ~weeks (auth, UI framework, deployment, hosting)
- Requires staff to learn a new surface
- Maintenance + uptime obligation

**Scope for v1**: out of scope for near-term. Revisit Phase D or later when usage volume justifies the build.

### 3.3 Surface C — RAG-Style Conversational (Claude or similar)

**Pattern**: staff ask natural-language questions of a conversational agent that translates to Pinecone + BQ queries + synthesizes results.

**Pros**:
- No learning curve (natural language)
- Handles tier-aware responses gracefully ("I found 3 canonical meetings with full transcripts, plus 1 metadata-only meeting — I can show you details for the first 3 and just metadata for the 4th")
- Can chain queries ("refine to just external-hosted")

**Cons**:
- Build cost: moderate (agent prompt + tool-use schema + query-execution backend)
- Latency: RAG round-trip is seconds, not the sub-second Slack bot gets
- Requires session infrastructure (conversation state)
- Error modes: if the agent mis-translates a query, staff may not notice

**Scope for v1**: post-Slack-bot. Consider as Phase D+ after Slack bot proves which query patterns are most common.

### 3.4 Recommended Sequence

| Phase | Surface | Rationale |
|---|---|---|
| v1 (post-Phase-C, ~May) | Surface A Slack bot with 3 commands | Lowest build cost; meets staff where they are; fastest iteration |
| v2 (Phase D or later) | Surface C conversational wrapper | Once Slack bot data reveals query patterns, conversational surface can be tuned |
| v3 (indefinite) | Surface B web dashboard | Only if volume + query complexity justifies; may never be needed |

---

## 4. Tier-Aware Response Design

The core UX challenge: every result must telegraph which tier it's from so users don't form false expectations.

### 4.1 Visual Labels (Slack Surface A)

Each result row includes a tier icon + short text:

```
:white_check_mark: CANONICAL — "Gould Q2 Discovery" — 2026-03-15 — Paul Jacobson, Allison Paver
  → Links: [Transcript] [Gemini Notes] [Recording] [Full Context]

:scroll: METADATA-ONLY — "MTG:: Weekly AI Council Meeting" — 2026-04-20 — aramirez@frazerbilt.com, Patricia, Anna, Tracy
  → Links: [Calendar Event] [Ask Attendees] [File Debrief]
  → Note: this meeting was hosted by an external organization; Single Brain has metadata only, no content.

:no_entry_sign: OUT-OF-SCOPE — "Some external meeting CAIO didn't attend" — 2026-04-18 — (not in Single Brain)
  → Shown only if the query matches on cached Calendar visibility but the meeting is outside coverage.
  → Note: Single Brain does not index this meeting per the product-constraint boundary. Contact PTO for manual options.
```

### 4.2 Response Templates

**Template A — "meetings with {email}" (metadata query)**:

```
/sb meetings-with paul@gouldconstruction.com

Found 7 meetings with paul@gouldconstruction.com in the last 90 days:

  :white_check_mark: CANONICAL (4 meetings — transcripts + notes available)
    - 2026-04-20: "Gould Q2 Follow-up" (allison@)
    - 2026-04-15: "Gould Contract Review" (teams@)
    - 2026-04-08: "Gould Discovery Call" (allison@)
    - 2026-03-15: "Gould Q2 Discovery" (teams@)

  :scroll: METADATA-ONLY (3 meetings — metadata only, no content)
    - 2026-04-22: "Weekly AI Council" (aramirez@frazerbilt.com) — Patricia, Anna, Tracy attended
    - 2026-04-15: "Weekly AI Council" (aramirez@frazerbilt.com) — Patricia, Tracy attended
    - 2026-04-08: "Weekly AI Council" (aramirez@frazerbilt.com) — Patricia, Anna attended

Tip: for metadata-only meetings, ask attendees directly or check if anyone filed an optional debrief.
```

**Template B — "last-meeting-with {email}" (ranked-first query)**:

```
/sb last-meeting-with paul@gouldconstruction.com

Most recent meeting: 2026-04-22 "Weekly AI Council" — METADATA-ONLY — Patricia, Anna, Tracy attended
Most recent CANONICAL meeting: 2026-04-20 "Gould Q2 Follow-up" — allison@ hosted — [Transcript] [Notes]
```

### 4.3 Critical Design Rule

**Never return canonical results when the query needs content-grounded answers.** If a user asks "what did we discuss with X about pricing" and the only matches are metadata-only, the response must say:

```
I have 3 meetings matching "discussed with Gould about pricing" but they are all METADATA-ONLY — no transcript content available. Try:
  1. Ask the attendees (Patricia, Anna)
  2. Check if a debrief was filed (none found for these meetings)
  3. Manually check follow-up emails with Gould from that time
```

**Wrong behavior**: surfacing metadata-only results as if they answered the content question. This would erode trust — staff expect "discussed about pricing" to mean content-grounded.

---

## 5. Backend Query Patterns

### 5.1 BQ-First for Metadata Queries

Metadata queries (attendee lookup, time-window, organizer filter, aggregation) are BQ-native:

```sql
-- "meetings with X"
SELECT conference_id, meeting_title, meeting_date, organizer_email, processing_status, participant_emails
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE 'paul@gouldconstruction.com' IN UNNEST(participant_emails)
  AND meeting_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)
ORDER BY meeting_date DESC
LIMIT 10;

-- "meetings by organizer last week"
SELECT conference_id, meeting_title, meeting_date, participant_emails
FROM `high-bee-492616-f4.single_brain_audit.conference_ledger`
WHERE organizer_email = 'allison@chiefaiofficer.com'
  AND meeting_date BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY) AND CURRENT_DATE()
ORDER BY meeting_date DESC;
```

**Tier inference**: a row's tier is derivable from `processing_status` + `organizer_email`:
- `processing_status IN ('embedded', 'promoted')` AND `organizer_email LIKE '%@chiefaiofficer.com'` → canonical
- `processing_status = 'embedded'` AND `organizer_email NOT LIKE '%@chiefaiofficer.com'` AND `skipDriveOps flag=true` (via cross-reference) → metadata-only
- `processing_status = 'exempt'` → out-of-scope

Can simplify by adding a `coverage_tier` column (canonical / metadata_only / out_of_scope) written at row-insert time — Phase 2+ consideration.

### 5.2 Pinecone-First for Content Queries

Content queries (RAG, fact extraction, semantic search) are Pinecone-native. Filter to canonical tier only:

```python
index.query(
    namespace='caio-engagements',  # promoted namespace (canonical, post-PM-review)
    vector=embed(user_query),
    top_k=10,
    filter={'artifact_class': {'$ne': 'metadata_only'}}  # exclude metadata-only records
)
```

**Metadata field required on Pinecone records**: `artifact_class` ∈ {'canonical', 'metadata_only', 'debrief' (future Alt 5), 'reconstruction' (future Alt 6)}.

**Current state**: Path Z metadata-only records written to `caio-pending-review` namespace with NO explicit `artifact_class` field. **Forward fix**: add `artifact_class='metadata_only'` to Node 17 Pinecone record metadata for the bypass branch. This is a small WF-11 edit that can bundle with Phase 2 OR ship separately (low risk, single-node patch).

### 5.3 Hybrid Queries

Queries that combine metadata filter + content ranking (e.g., "meetings with X about pricing"):

```python
# Step 1: metadata filter to candidate set (BQ)
candidates = bq.query(f"""
    SELECT conference_id FROM conference_ledger 
    WHERE 'paul@gouldconstruction.com' IN UNNEST(participant_emails)
      AND meeting_date >= '2026-01-01'
""")

# Step 2: Pinecone semantic search restricted to candidate set
results = index.query(
    namespace='caio-engagements',
    vector=embed('pricing'),
    top_k=5,
    filter={
        'meeting_cluster_id': {'$in': candidate_conference_ids},
        'artifact_class': 'canonical'
    }
)
```

---

## 6. Architectural Decisions (Locked)

| # | Decision | Rationale |
|---|---|---|
| **AD1** | Slack bot is v1 surface (Surface A) | Lowest build cost; meets staff where they work; fastest iteration |
| **AD2** | Tier labels are mandatory on every result | Prevents trust erosion from muddled canonical vs metadata-only expectations |
| **AD3** | BQ-first for metadata queries; Pinecone-first for content queries | Each backend is optimal for its query class; no cross-layer inefficiency |
| **AD4** | Add `artifact_class` metadata field to Pinecone records | Enables explicit tier-filtering in content queries; backward-compatible (absent = legacy-canonical) |
| **AD5** | Content queries NEVER return metadata-only results as if content-grounded | If user's intent needs content, tell them honestly when only metadata is available |
| **AD6** | Upgrade path: metadata-only → canonical when content arrives later | Write a separate Pinecone record with `artifact_class='canonical'` + same `meeting_cluster_id`; don't mutate the metadata-only record in-place (preserves audit trail) |

---

## 7. Open Questions (For Implementation Time)

| # | Question | When resolved |
|---|---|---|
| Q1 | What's the authentication story for the `/sb` Slack bot? (Slack user → CAIO user mapping required for query access control) | Implementation spec |
| Q2 | Rate limiting — how do we prevent a single user from spamming BQ queries? | Implementation spec |
| Q3 | Result caching — are "meetings with X last month" queries idempotent enough to cache for 1h? | Implementation spec |
| Q4 | Who maintains + extends the bot (ops runbook)? | Implementation spec |
| Q5 | DSAR-compliant logging — does the bot log query text for audit? If yes, retention policy? | Implementation spec + compliance review |
| Q6 | When Alt 5 / Alt 6 lands, what `artifact_class` labels ship (`debrief`, `reconstruction`)? Bot filter support? | Alt 5/6 design specs |

---

## 8. Anti-Patterns (Explicitly Avoided)

- **"AI summarize everything" homepage**: overwhelms users + hides the tier distinction. Avoided by making queries explicit + tier-labeled.
- **Web dashboard first**: looks impressive in demos but has high build cost + low incremental user value vs Slack. Deferred to Phase D+.
- **Merging metadata-only + canonical results into one ranked list**: blurs the boundary. Avoided by separating tiers into distinct sections of each response.
- **Automatic enrichment from follow-up emails/Slack** (Alt 6 logic) rolled into UX v1: creates confusion between real transcript content and reconstructed summaries. Alt 6 needs its own `artifact_class='reconstruction'` tier and explicit ranking rules (per §25.9.4) before it can appear in search results.

---

## 9. Success Criteria — What "Done" Looks Like for v1

- Three Slack commands ship: `/sb meetings-with {email}`, `/sb meetings-during {date-range}`, `/sb last-meeting-with {email}`
- Each result carries a tier label (canonical / metadata-only / out-of-scope)
- BQ queries execute within 5 seconds at p95
- Bot accessible only to @chiefaiofficer.com Slack users (authenticated via Slack user ID → email mapping)
- First-week usage: at least 10 queries from at least 3 distinct CAIO staff members
- Zero complaints about "I thought it would answer X" — user expectations align with actual capability

---

## 10. Files Referenced

| File | Purpose |
|------|---------|
| `reports/provide-clarity-what-s-the-splendid-journal.md` §25.9.3, §25.9.8, §28 A4 | Parent context: product-constraint framing + sizing + A4 source |
| `docs/SingleBrain_BigQuery_Schema_Step17.md` | `conference_ledger` schema for metadata queries |
| WF-04 Slack Ingestion (id `RaWkhRwhtTZMbXVq`) | Existing Slack integration pattern — reuse credential + pattern |
| WF-11 Node 17 "Build Pinecone Record" | Site where `artifact_class='metadata_only'` should be added for bypass branch |

---

## 11. What This Spec Does NOT Define

- Implementation timeline (post-Phase-C; could be May+ or later)
- Specific tech stack for the Slack bot (Python/Node/n8n workflow — all viable)
- Hosting/deployment (could be n8n cloud scheduled webhook OR separate serverless)
- Budget constraints
- Specific prompt templates for RAG layer (Surface C, deferred)

These are implementation-time concerns. The design here locks in *intent* and *architecture*.

---

## 12. Change Log

- 2026-04-25: Design spec drafted.

---

*End of Metadata-Only Consumption UX design spec. When implementation begins, start with Surface A Slack bot per §3.4 sequence.*
