# Single Brain — Ingestion Deep Dive

**What this covers**: The exact backend data flow from source platforms to Pinecone, and how agents retrieve that data. Two workflows traced end-to-end: GHL (scheduled polling) and Slack (scheduled polling with thread grouping). Includes the shared embedding pattern, the upsert mechanism, and the query round-trip.

---

## The Universal Ingestion Pattern

Every ingestion workflow follows the same 6-step pipeline. The specific logic changes per source, but the backbone is identical:

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│ 1.TRIGGER │───▶│ 2.FETCH  │───▶│ 3.MATCH  │───▶│ 4.BUILD  │───▶│ 5.EMBED  │───▶│ 6.UPSERT │
│           │    │          │    │          │    │          │    │          │    │          │
│ Schedule  │    │ Pull raw │    │ Map to   │    │ Create   │    │ Convert  │    │ Write to │
│ or        │    │ data via │    │ GHL      │    │ text     │    │ text to  │    │ Pinecone │
│ Webhook   │    │ API call │    │ client_id│    │ block +  │    │ 1536-dim │    │ with     │
│           │    │          │    │          │    │ metadata │    │ vector   │    │ metadata │
└──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
                                     │
                                     ▼ (if no match)
                              ┌──────────────┐
                              │  QUARANTINE   │
                              │ caio-unmatched│
                              │ + alert Slack │
                              └──────────────┘
```

---

## Flow 1: GHL → Pinecone (Scheduled Polling)

GHL is the simplest flow because GHL contact IDs *are* the primary key — no matching is needed.

### Step-by-Step

```
TIME: Every 15 minutes (n8n Schedule Trigger fires)

STEP 1 — TRIGGER
┌─────────────────────────────────────────────────────────┐
│ n8n Schedule Trigger Node                               │
│ Cron: */15 * * * *  (every 15 min)                     │
│ Output: { timestamp: "2026-04-09T14:30:00Z" }          │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 2 — FETCH (two parallel API calls)
┌─────────────────────────────────────────────────────────┐
│ n8n HTTP Request Node — GHL Contacts                    │
│                                                         │
│ Method: GET                                             │
│ URL: https://rest.gohighlevel.com/v1/contacts/          │
│ Query: ?updatedAt[gte]=2026-04-09T14:15:00Z             │
│        (15 minutes ago)                                 │
│ Headers:                                                │
│   Authorization: Bearer {{ $credentials.ghlApiKey }}    │
│                                                         │
│ Response: [                                             │
│   {                                                     │
│     "id": "ghl_abc123",                                 │
│     "contactName": "John Smith",                        │
│     "companyName": "Acme Corp",                         │
│     "tags": ["enterprise", "ai-council"],               │
│     "customField": { "deal_value": "$50,000" },         │
│     "notes": "Concerned about implementation timeline"  │
│   },                                                    │
│   { ... more contacts ... }                             │
│ ]                                                       │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────┼────────────────────────────────┐
│ n8n HTTP Request Node — GHL Opportunities (in parallel) │
│                                                         │
│ Method: GET                                             │
│ URL: https://rest.gohighlevel.com/v1/opportunities/     │
│ Query: ?updatedAt[gte]=2026-04-09T14:15:00Z             │
│ Headers: Authorization: Bearer {{ $credentials.ghl }}   │
│                                                         │
│ Response: [                                             │
│   {                                                     │
│     "id": "opp_xyz789",                                 │
│     "contact_id": "ghl_abc123",                         │
│     "pipelineStage": "Onboarding",                      │
│     "monetaryValue": 50000,                             │
│     "assignedTo": "caio_sarah"                          │
│   }                                                     │
│ ]                                                       │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 3 — MATCH (trivial for GHL)
┌─────────────────────────────────────────────────────────┐
│ n8n Code Node — Merge & Match                           │
│                                                         │
│ // GHL contact ID IS the primary key — no lookup needed │
│ // Merge contact + opportunity data per contact         │
│                                                         │
│ client_id = contact.id          // "ghl_abc123"         │
│ match_confidence = "high"       // deterministic        │
│ match_method = "custom_field"   // it's the source      │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 4 — BUILD TEXT BLOCK + METADATA
┌─────────────────────────────────────────────────────────┐
│ n8n Code Node — Build Payload                           │
│                                                         │
│ // Concatenate all fields into a structured text string │
│ textToEmbed =                                           │
│   "Client: John Smith | Company: Acme Corp |            │
│    Stage: Onboarding | Tier: Enterprise |               │
│    Deal Value: $50,000 | Assigned: caio_sarah |         │
│    Tags: enterprise, ai-council |                       │
│    Notes: Concerned about implementation timeline"      │
│                                                         │
│ // Set metadata envelope                                │
│ metadata = {                                            │
│   client_id: "ghl_abc123",                              │
│   client_name: "Acme Corp",                             │
│   source: "ghl",                                        │
│   record_type: "deal_note",                             │
│   phase: "1",              // Onboarding = phase 1      │
│   domain: "relationship",                               │
│   sensitivity: "internal",                              │
│   match_confidence: "high",                             │
│   match_method: "custom_field",                         │
│   author: "ghl_ingestion",                              │
│   version: 1                                            │
│ }                                                       │
│                                                         │
│ // Generate deterministic record ID                     │
│ recordId = "ghl_abc123_2026-04-09T14:30:00Z"           │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 5 — EMBED (convert text to vector)
┌─────────────────────────────────────────────────────────┐
│ n8n HTTP Request Node — OpenAI Embedding                │
│                                                         │
│ Method: POST                                            │
│ URL: {{ $env.EMBEDDING_ENDPOINT }}                      │
│      (https://api.openai.com/v1/embeddings)             │
│ Headers:                                                │
│   Authorization: Bearer {{ $credentials.openaiKey }}    │
│   Content-Type: application/json                        │
│                                                         │
│ Body: {                                                 │
│   "model": "text-embedding-3-small",                    │
│   "input": "Client: John Smith | Company: Acme Corp..."│
│ }                                                       │
│                                                         │
│ Response: {                                             │
│   "data": [{                                            │
│     "embedding": [0.0234, -0.0891, 0.1456, ...]        │
│     // 1536 floating-point numbers                      │
│     // This IS the vector — a mathematical              │
│     // representation of the text's meaning             │
│   }]                                                    │
│ }                                                       │
│                                                         │
│ WHAT JUST HAPPENED:                                     │
│ The text "Concerned about implementation timeline"      │
│ was converted into a point in 1536-dimensional space.   │
│ Texts with similar meaning land near each other.        │
│ "Worried about delivery schedule" would produce a       │
│ vector very close to this one — even though the words   │
│ are completely different.                               │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 6 — UPSERT TO PINECONE
┌─────────────────────────────────────────────────────────┐
│ n8n HTTP Request Node — Pinecone Upsert                 │
│                                                         │
│ Method: POST                                            │
│ URL: https://single-brain-xxxxx.svc.pinecone.io         │
│      /vectors/upsert                                    │
│ Headers:                                                │
│   Api-Key: {{ $credentials.pineconeApiKey }}             │
│   Content-Type: application/json                        │
│                                                         │
│ Body: {                                                 │
│   "vectors": [{                                         │
│     "id": "ghl_abc123_2026-04-09T14:30:00Z",           │
│     "values": [0.0234, -0.0891, 0.1456, ...],          │
│     "metadata": {                                       │
│       "client_id": "ghl_abc123",                        │
│       "client_name": "Acme Corp",                       │
│       "source": "ghl",                                  │
│       "record_type": "deal_note",                       │
│       "phase": "1",                                     │
│       "domain": "relationship",                         │
│       "sensitivity": "internal",                        │
│       "match_confidence": "high",                       │
│       "match_method": "custom_field",                   │
│       "created_at": "2026-04-09T14:30:00Z",            │
│       "updated_at": "2026-04-09T14:30:00Z",            │
│       "author": "ghl_ingestion",                        │
│       "version": 1,                                     │
│       "text": "Client: John Smith | Company: ..."       │
│     }                                                   │
│   }],                                                   │
│   "namespace": "caio-engagements"                       │
│ }                                                       │
│                                                         │
│ Response: { "upsertedCount": 1 }                        │
│                                                         │
│ WHAT JUST HAPPENED:                                     │
│ Pinecone now holds:                                     │
│   - The vector (for similarity search)                  │
│   - The metadata (for filtering — client, source, etc.) │
│   - The raw text (for returning to the agent)           │
│ The record ID is deterministic — if GHL updates this    │
│ contact in 15 min, the same ID is generated, and the    │
│ upsert OVERWRITES the old record. No duplicates.        │
└─────────────────────────────────────────────────────────┘
```

### GHL Flow Summary

```
Every 15 min:
  n8n timer fires
  → GET gohighlevel.com/v1/contacts/?updatedAt >= 15 min ago
  → GET gohighlevel.com/v1/opportunities/?updatedAt >= 15 min ago
  → For each updated contact:
      → merge contact + deal data
      → concatenate into text string
      → POST openai.com/v1/embeddings → get 1536-dim vector
      → POST pinecone.io/vectors/upsert → store vector + metadata + text
  → Done. Next run in 15 min.
```

**Data volume**: ~10 active clients × ~2-3 updated contacts per cycle = ~20-30 embeddings per 15 min = ~3,000/day. At $0.02/1M tokens, this costs fractions of a cent.

---

## Flow 2: Slack → Pinecone (Scheduled Polling + Thread Grouping)

Slack is more complex because messages must be grouped by thread, matched to clients, and filtered for relevance.

### Step-by-Step

```
TIME: Every 15 minutes (n8n Schedule Trigger fires)

STEP 1 — TRIGGER
┌─────────────────────────────────────────────────────────┐
│ n8n Schedule Trigger Node                               │
│ Cron: */15 * * * *                                      │
│ Output: { timestamp: "2026-04-09T14:30:00Z" }          │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 2a — BUILD CHANNEL LIST
┌─────────────────────────────────────────────────────────┐
│ n8n Code Node — Resolve Channels                        │
│                                                         │
│ // Static channels from env vars                        │
│ staticChannels = [                                      │
│   $env.SLACK_CH_HANDOVER,     // "#new-client-handover" │
│   $env.SLACK_CH_CAIO_UPDATES, // "#caio-updates"        │
│   $env.SLACK_CH_ESCALATIONS   // "#escalations"         │
│ ]                                                       │
│                                                         │
│ // Dynamic channels — fetch all matching patterns       │
│ // Slack API: conversations.list + filter               │
│ dynamicChannels = allChannels.filter(ch =>              │
│   ch.name.startsWith("client-") ||                      │
│   ch.name.startsWith("caio-")                           │
│ )                                                       │
│                                                         │
│ // Result: 3 static + N dynamic channels                │
│ // e.g., ["#new-client-handover", "#caio-updates",      │
│ //        "#escalations", "#client-ghl_abc123",         │
│ //        "#client-ghl_def456", "#caio-sarah"]          │
│ monitoredChannels = [...staticChannels, ...dynamic]     │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 2b — FETCH MESSAGES (loop per channel)
┌─────────────────────────────────────────────────────────┐
│ n8n HTTP Request Node — Slack conversations.history     │
│ (executed once per channel in the list)                  │
│                                                         │
│ Method: POST                                            │
│ URL: https://slack.com/api/conversations.history        │
│ Headers:                                                │
│   Authorization: Bearer {{ $credentials.slackBotToken }}│
│   Content-Type: application/json                        │
│                                                         │
│ Body: {                                                 │
│   "channel": "C0123ABCDEF",    // channel ID            │
│   "oldest": "1744207800.000000" // 15 min ago as epoch  │
│ }                                                       │
│                                                         │
│ Response: {                                             │
│   "messages": [                                         │
│     {                                                   │
│       "user": "U_sarah",                                │
│       "text": "Acme Corp escalation — client missed     │
│                second AI Council session. Stakeholder    │
│                John pushing back on timeline.",          │
│       "ts": "1744208100.123456",                        │
│       "thread_ts": "1744207900.789012",                 │
│       "subtype": null    // not a bot message           │
│     },                                                  │
│     {                                                   │
│       "user": "U_mike",                                 │
│       "text": "I spoke with their VP yesterday —        │
│                the resistance is coming from finance,    │
│                not operations. Different angle needed.", │
│       "ts": "1744208200.345678",                        │
│       "thread_ts": "1744207900.789012"                  │
│       // Same thread_ts = same conversation thread      │
│     }                                                   │
│   ]                                                     │
│ }                                                       │
│                                                         │
│ FILTER: Exclude messages where subtype = "bot_message"  │
│ (we don't want to ingest our own agent's Slack posts)   │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 3a — GROUP BY THREAD
┌─────────────────────────────────────────────────────────┐
│ n8n Code Node — Thread Grouping                         │
│                                                         │
│ // Group all messages by thread_ts                       │
│ // Messages in the same thread get combined              │
│                                                         │
│ threads = {                                             │
│   "1744207900.789012": {                                │
│     messages: [                                         │
│       "sarah: Acme Corp escalation — client missed...", │
│       "mike: I spoke with their VP yesterday —..."      │
│     ],                                                  │
│     channel: "#escalations",                            │
│     channel_id: "C0123ABCDEF"                           │
│   }                                                     │
│ }                                                       │
│                                                         │
│ // Combine thread messages into one text block:          │
│ textToEmbed =                                           │
│   "[#escalations thread — 2026-04-09]\n"                │
│   "sarah: Acme Corp escalation — client missed second   │
│    AI Council session. Stakeholder John pushing back     │
│    on timeline.\n"                                      │
│   "mike: I spoke with their VP yesterday — the          │
│    resistance is coming from finance, not operations.    │
│    Different angle needed."                             │
│                                                         │
│ WHY THREAD GROUPING MATTERS:                            │
│ Without it, each message is an isolated fragment.        │
│ "Different angle needed" makes no sense alone.           │
│ Grouped, the thread tells a complete story:              │
│ escalation → stakeholder resistance → root cause found.  │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 3b — MATCH TO CLIENT
┌─────────────────────────────────────────────────────────┐
│ n8n Code Node — Client Matching                         │
│                                                         │
│ IF channel name starts with "client-":                  │
│   // Deterministic match                                │
│   // Channel: #client-ghl_abc123                        │
│   client_id = "ghl_abc123"   (extracted from name)      │
│   match_confidence = "high"                             │
│   match_method = "channel_name"                         │
│                                                         │
│ ELSE IF channel is shared (#escalations, #caio-updates):│
│   // Ambiguous — try to parse client name from text     │
│   // "Acme Corp escalation" → search GHL for "Acme"    │
│                                                         │
│   ghlResults = GHL API: GET /contacts/?query=Acme       │
│                                                         │
│   IF exactly 1 result:                                  │
│     client_id = ghlResults[0].id                        │
│     match_confidence = "medium"                         │
│     match_method = "name_parse"                         │
│                                                         │
│   IF multiple results OR 0 results:                     │
│     match_confidence = "low"                            │
│     → ROUTE TO QUARANTINE (caio-unmatched namespace)    │
│     → POST alert to #ops-alerts:                        │
│       "Slack message in #escalations could not be        │
│        matched to a client. Thread: [link]"             │
│     → STOP processing this thread (do not embed)        │
│                                                         │
│ WHAT MAKES THIS TRICKY:                                 │
│ "Acme" could match "Acme Corp" or "Acme Solutions".     │
│ A wrong match is worse than no match — it puts the      │
│ wrong context under the wrong client. That's why        │
│ low-confidence matches go to quarantine for human review.│
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 4 — BUILD METADATA
┌─────────────────────────────────────────────────────────┐
│ n8n Code Node — Set Metadata                            │
│                                                         │
│ metadata = {                                            │
│   client_id: "ghl_abc123",                              │
│   client_name: "Acme Corp",                             │
│   source: "slack",                                      │
│   record_type: "message",                               │
│   domain: "signal",         // #escalations → signal    │
│   sensitivity: "internal",                              │
│   match_confidence: "high", // from #client-ghl_abc123  │
│   match_method: "channel_name",                         │
│   author: "slack_ingestion",                            │
│   version: 1                                            │
│ }                                                       │
│                                                         │
│ // Domain mapping (from channel):                       │
│ // #escalations    → "signal"                           │
│ // #new-client-handover → "scope"                       │
│ // #caio-updates   → "delivery"                         │
│ // #client-*       → "relationship"                     │
│                                                         │
│ recordId = "slack_C0123ABCDEF_1744207900.789012"        │
│ // Format: slack_[channelID]_[thread_ts]                │
│ // Deterministic — same thread always gets same ID      │
│ // If new messages are added to the thread later,       │
│ // the next 15-min cycle will upsert with the FULL      │
│ // thread (old + new messages), overwriting the old one  │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 5 — EMBED
┌─────────────────────────────────────────────────────────┐
│ n8n HTTP Request Node — OpenAI Embedding                │
│ (identical to GHL flow)                                 │
│                                                         │
│ POST {{ $env.EMBEDDING_ENDPOINT }}                      │
│ Body: {                                                 │
│   "model": "text-embedding-3-small",                    │
│   "input": "[#escalations thread — 2026-04-09]\n..."    │
│ }                                                       │
│ → Returns 1536-dim vector                               │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
STEP 6 — UPSERT TO PINECONE
┌─────────────────────────────────────────────────────────┐
│ n8n HTTP Request Node — Pinecone Upsert                 │
│ (identical structure to GHL flow)                       │
│                                                         │
│ POST https://single-brain-xxxxx.svc.pinecone.io         │
│      /vectors/upsert                                    │
│                                                         │
│ Body: {                                                 │
│   "vectors": [{                                         │
│     "id": "slack_C0123ABCDEF_1744207900.789012",        │
│     "values": [0.0567, -0.1234, ...],  // 1536 floats  │
│     "metadata": { ... all metadata from step 4 ... }    │
│   }],                                                   │
│   "namespace": "caio-engagements"                       │
│ }                                                       │
│                                                         │
│ UPSERT BEHAVIOR:                                        │
│ If this thread was already ingested 15 min ago           │
│ (because someone added a new reply), the same record ID │
│ is generated, and the old record is REPLACED with the    │
│ updated thread content. No duplicates. The vector and    │
│ text reflect the latest state of the conversation.       │
└─────────────────────────────────────────────────────────┘
```

### Slack Flow Summary

```
Every 15 min:
  n8n timer fires
  → Build channel list (3 static + N dynamic #client-*/#caio-*)
  → For each channel:
      → POST slack.com/api/conversations.history (last 15 min)
      → Filter out bot messages
  → Group all messages by thread_ts
  → For each thread:
      → Match to client (channel name → high, name parse → medium/low)
      → If low confidence: quarantine + alert, skip embedding
      → Combine thread messages into single text block
      → Map channel → domain (#escalations→signal, etc.)
      → POST openai.com/v1/embeddings → get vector
      → POST pinecone.io/vectors/upsert → store
  → Done. Next run in 15 min.
```

---

## The Query Round-Trip: How Agents Read the Brain

When an agent needs information, the full round-trip looks like this:

```
AGENT (e.g., Preparation Agent preparing for a client session)
  │
  │ Calls the Query Interface subworkflow via n8n "Execute Workflow" node
  │ Passes: {
  │   query_text: "What stakeholder dynamics have been flagged for Acme Corp?",
  │   client_id: "ghl_abc123",
  │   agent_name: "preparation_agent"
  │ }
  │
  ▼
QUERY INTERFACE SUBWORKFLOW
  │
  │ Step 1: RESOLVE CLEARANCE
  │   Look up agent_name in clearance table → "internal"
  │   Build sensitivity filter: ["public", "internal"]
  │
  │ Step 2: EMBED THE QUESTION
  │   POST openai.com/v1/embeddings
  │   input: "What stakeholder dynamics have been flagged for Acme Corp?"
  │   → Returns query vector [0.0891, -0.0234, ...]
  │
  │ Step 3: QUERY PINECONE
  │   POST pinecone.io/query
  │   {
  │     "vector": [0.0891, -0.0234, ...],  // the question as a vector
  │     "topK": 10,                         // return top 10 matches
  │     "includeMetadata": true,
  │     "namespace": "caio-engagements",
  │     "filter": {
  │       "client_id": { "$eq": "ghl_abc123" },
  │       "sensitivity": { "$in": ["public", "internal"] }
  │     }
  │   }
  │
  │   WHAT PINECONE DOES:
  │   1. Filters to ONLY records where client_id = ghl_abc123
  │      AND sensitivity is public or internal
  │   2. Compares the query vector against every remaining record's vector
  │   3. Returns the 10 records whose vectors are MOST SIMILAR
  │      to the question vector (cosine similarity)
  │
  │   HOW SIMILARITY WORKS:
  │   The question "stakeholder dynamics flagged" has a vector.
  │   The Slack thread about "Stakeholder John pushing back on
  │   timeline" has a vector that is CLOSE to the question's vector
  │   in 1536-dimensional space — even though the words are different.
  │   The GHL deal note about "Concerned about implementation
  │   timeline" is also nearby. Both get returned.
  │
  │ Step 4: FORMAT RESULTS
  │   Returns to agent:
  │   [
  │     {
  │       score: 0.89,
  │       text: "[#escalations thread] sarah: Acme Corp escalation
  │              — client missed second AI Council session.
  │              Stakeholder John pushing back on timeline.
  │              mike: resistance is coming from finance...",
  │       source: "slack",
  │       record_type: "message",
  │       domain: "signal",
  │       created_at: "2026-04-09T14:30:00Z"
  │     },
  │     {
  │       score: 0.82,
  │       text: "Client: John Smith | Company: Acme Corp |
  │              Notes: Concerned about implementation timeline",
  │       source: "ghl",
  │       record_type: "deal_note",
  │       domain: "relationship",
  │       created_at: "2026-04-09T14:30:00Z"
  │     },
  │     { ... 8 more results ... }
  │   ]
  │
  ▼
AGENT RECEIVES CONTEXT
  The Preparation Agent now has:
  - Slack escalation thread with specific stakeholder dynamics
  - GHL deal notes with client concerns
  - (potentially) Fathom transcript excerpts, ClickUp task status, etc.
  
  All from one question. All filtered to this client only.
  All restricted to the agent's clearance level.
```

---

## Key Technical Concepts

### Why Vectors Instead of Keyword Search

Traditional search: "stakeholder dynamics" → only finds records containing those exact words.

Vector search: "stakeholder dynamics" → finds records about resistance, pushback, internal politics, team alignment issues — because the embedding model understands that these concepts are *semantically related* even when they use completely different words.

This is why a CAIO can ask "What is this client worried about?" and get back a Fathom transcript where the client said "We're nervous about the ROI timeline" — the word "worried" never appeared, but the meaning matched.

### Why Upsert (Not Insert)

`Upsert` = "update if exists, insert if new." Because record IDs are deterministic:
- GHL: `ghl_[contact_id]_[timestamp]` → new record each cycle (timestamped)
- Slack: `slack_[channel_id]_[thread_ts]` → same thread always same ID → updated with latest messages
- ClickUp: `clickup_[task_id]` → same task always same ID → updated when task changes

This prevents duplicates and ensures the brain always reflects the latest state.

### Why Metadata Filtering Happens BEFORE Vector Search

Pinecone first narrows results using metadata filters (client_id, sensitivity level), then performs vector similarity search only on the remaining records. This is critical for:
- **Performance**: Don't search the entire database, only this client's records
- **Security**: An agent with `internal` clearance never even sees `restricted` vectors — they're excluded before similarity is calculated

---

## Data Volume Estimates (10 Active Clients)

| Source | Records/Day | Vectors/Day | Cost/Day |
|--------|------------|-------------|----------|
| GHL | ~100 (updates across 10 clients) | ~100 | < $0.01 |
| Fathom | ~5 transcripts × ~16 chunks each | ~80 | < $0.01 |
| ClickUp | ~50 task updates | ~50 | < $0.01 |
| Slack | ~200 thread-grouped messages | ~200 | < $0.01 |
| Google Drive | ~10 document changes × ~8 chunks | ~80 | < $0.01 |
| HUB | ~10 (daily per client) | ~10 | < $0.01 |
| Calendar | ~20 event updates | ~20 | < $0.01 |
| **Total** | **~540** | **~540** | **< $0.05/day** |

At ~540 vectors/day, the Pinecone index grows by ~16,000 vectors/month. Pinecone's free tier supports up to 100,000 vectors. At 10 clients, you have ~6 months before needing to upgrade.

---

*ChiefAIOfficer.com -- Single Brain Ingestion Deep Dive -- April 2026*
