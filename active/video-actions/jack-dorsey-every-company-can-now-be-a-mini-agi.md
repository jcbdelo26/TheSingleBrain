# Jack Dorsey: Every Company Can Now Be a Mini-AGI — Extracted Procedure

**Source**: https://www.youtube.com/watch?v=YTVSwOY19Qs
**Channel**: Sequoia Capital
**Duration**: 1:03:41
**Extracted**: 2026-04-07
**Intent**: Extract architectural concepts and frameworks to improve the Single Brain PRD
**Extraction Method**: Playwright transcript extraction (613 DOM segments) + Gemini 2.5 Flash text analysis (2 passes)

---

## Overview

This video is the **source material for the Single Brain PRD's Dorsey/Botha thesis**. Jack Dorsey (Block/Square CEO) and Roelof Botha (Sequoia partner, Block board member) make the case that traditional corporate hierarchies should be replaced by an AI intelligence layer. The 63-minute conversation covers Block's actual implementation: a 40% workforce reduction, a new three-role org model, and the technical architecture of a Company World Model.

**This is not theoretical** — Dorsey is 90 days into executing this at a 40,000+ person public company. He has numbers, timelines, and failure modes from doing it at scale.

---

## Prerequisites

- Familiarity with the Dorsey/Botha essay "From Hierarchy to Intelligence" (March 2026)
- Understanding of what a vector database and RAG system does
- Basic knowledge of corporate org design (ICs, managers, VPs)

---

## Core Framework: The Four Layers

Dorsey describes a four-layer company model (14:32–16:07):

| Layer | What It Is | Block Example |
|-------|-----------|--------------|
| **1. Capabilities** | Fundamental tools/services the company offers | Issue cards, card acceptance, peer-to-peer lending |
| **2. Interfaces** | Where capabilities touch the real world and humans | Square register, Cash App, Title, Bitkey, Proto |
| **3. Company/Customer World Model** | Deep understanding of the company itself AND its customers — the intelligence substrate | All artifacts (Slack, email, PRs, Docs, meetings, transactions) |
| **4. Proactive Intelligence** | Anticipating customer needs and acting without explicit request | "Prompting customers on how to protect their cash flow, ensuring they can pay rent and bills" |

**Critical ordering**: Capabilities and Interfaces already exist. The World Model is what most companies are missing. Proactive Intelligence is built ON TOP of the World Model — it is the eventual goal, currently a "research bet" but "imminently solvable" (30:51).

---

## The Company World Model: What It Must Contain

### Data Sources (Dorsey's exact list)
- Slack messages
- Emails
- Pull requests (code)
- Google documents
- Recorded meetings
- Customer queries and conversational interfaces
- Transaction data (money movement)
- Customer research and interviews
- Customer support data
- Product feedback (Twitter, social)

### Update Model
- Implied real-time or near-real-time: "every single thing that we do creates some sort of artifact" (4:47)
- No specific polling frequency mentioned — artifacts are ingested as they are created

### Access Model
- **Anyone in the company** can query the intelligence
- **Board members** can query in real-time
- **Analysts on earnings calls** can access fully RAG-augmented information without insider trading risk ("fully rag FD possible information on their timeline")
- This is explicitly described as democratic — not role-gated by default

### The "Entirely Legible Company" (30:27)
Dorsey's specific phrase for the goal state: "Imagine if your company was entirely legible — every aspect of it. We're not far off from that from a data perspective. It's putting the intelligence on top of it and making it useful and then making it proactive."

This is a **2-3x improvement** in company self-understanding vs. relying on human communication alone (30:09).

---

## The Three Roles Model

Dorsey proposes replacing all org titles with three roles (8:16–9:45):

| Role | What It Replaces | Primary Responsibility |
|------|-----------------|----------------------|
| **IC (Individual Contributor)** | Engineer, designer, salesperson, product person | Building or operating — working with tools directly. Augmented by agents. Judgment, taste, creativity. |
| **DRRi (Directly Responsible, Responsible, and Informed)** | Director, VP, any owner role | Owns customer outcomes. Sets strategy. Defines roadmaps. Assembles IC teams. Accountability without management overhead. |
| **Player Coach** | Manager | Builds capability and capacity of other humans in a specific craft by DOING it themselves. Coaching, empathy, building human capacity. |

**What disappears**: Traditional management layers, VP structures, committees, approvals chains. The intelligence layer replaces what hierarchy was doing (routing information, making decisions that should be data-driven).

---

## Step-by-Step: How Dorsey Built This at Block

### Step 1: The Catalyst (December 2025)
**Action**: Recognized that AI models could now understand large, legacy codebases.
**Trigger**: "The models really got a noticeable upgrade" (31:42) — capable of understanding Block's actual codebase, not just toy examples.

### Step 2: The Question That Changes Everything (32:28)
**Action**: Ask every team lead: "Would you build the company this way if you had these tools today?"
**Result**: Unanimous answer was no — not this size, not this structure.

### Step 3: Minimal Viable Team Exercise (33:07)
**Action**: Determine the minimum number of people needed for three things:
1. Keep the service up 100% (33:13)
2. Be in full compliance with regulators (33:23)
3. Grow to fulfill commitments and "rebuild the company as an intelligence" (33:39)

**Add buffer** for mistakes ("which we did").

### Step 4: Execute with Integrity (34:31)
**Action**: Lay off 40% of Block (estimated ~2,000+ people)
**Timeline**: "Expiration to execution" was under three weeks (34:17)
**Framing**: "I didn't want to have to do it with our backs against a wall. I want to be ahead of it because then we can do it with a lot more integrity and generosity for the people we're asking to leave." (34:31–34:53)

### Step 5: Rebuild Around the Four Building Blocks (48:05)
**Action**: Replace the roadmap model with focus on: capabilities, interface, proactive intelligence, world model.
**Signal that it's working**: "Everyone is bringing a prototype they built to meetings" (45:33), enabling real-time modification and deeper exploration.

### Step 6: Maintain Human Judgment for the Last 20% (47:36)
**Action**: Use AI for the 80% — structure, drafts, analysis, research. Reserve human judgment for:
- Which direction to pursue ("which thread are we pulling on")
- The final creative/taste decisions ("how good our creativity, taste, and judgment is")
- Pushing models beyond what we think they're capable of

---

## Agent Design Principles (Direct from Video)

1. **Legibility first, proactivity second**: Build the World Model (legibility) before attempting proactive intelligence. You can't predict what you can't see. (30:26–30:40)

2. **Agents as input providers, not output deliverers**: "Intelligences should be seen as providing better input to create better output ourselves, rather than simply generating final outputs." (1:00:13) — Humans use agent output to make better decisions, not to pass through agent decisions directly.

3. **Four building blocks over roadmap**: Structure agent work around capabilities, interface, proactive intelligence, and world model — not around traditional product roadmap features. (48:05–48:11)

4. **Exploration is now cheap, focus is still valuable**: AI enables "more exploration of different paths quickly, reducing the cost of being wrong." (47:24) But "focus is still needed on getting the details right when we choose a path." (47:26)

5. **Entropy is required**: Don't let the system stagnate. "Not putting enough entropy into the system, like enough of the intent into the system to actually keep us relevant going forward" is Dorsey's primary fear for failure. (44:24–44:31)

---

## Key Verbatim Quotes

| Timestamp | Quote | Relevance |
|-----------|-------|-----------|
| 0:00–0:28 | "What is even a company going forward? What are these structures? And this is the only like durable one structure that I could actually imagine lasting for quite some time." | The existential question driving everything |
| 4:47–4:53 | "We can take all of those artifacts and put an intelligence on top of it, build a model around it, and actually have a conversation with the company about how the company is doing." | Exact definition of the World Model |
| 5:09–5:19 | "You get to a point where you can build these world models for a company — treat the company as a mini AGI — because it really is." | The north star |
| 19:19–19:21 | "I don't think this is a productivity thing. I think it's a structural thing that needs to shift." | Why incremental AI adoption misses the point |
| 30:26–30:40 | "Imagine if your company was entirely legible — every aspect of it. We're not far off from that from a data perspective. It's putting the intelligence on top of it and making it useful and then making it proactive." | The goal state |
| 32:28–32:42 | "Would you build the company this way if you had these tools today? And everyone around the table just said: it would not look like this. It would not be this size. It would not be structured this way." | The forcing question |
| 47:36–47:42 | "AI tools build about 80% of where we need to go. The last 20% is a function of how good our creativity, taste, and judgment is. That's where the magic still happens." | The 80/20 AI-human split |
| 58:01–58:08 | "AI is the biggest drainer of moats companies have ever seen." — Roelof Botha | Competitive urgency |
| 1:00:07–1:00:13 | "The risk is people seeing what intelligences do as output rather than better input to create better output ourselves." | Design philosophy for how agents should be used |

---

## What Roelof Botha Added (Not in the Essay)

1. **"AI is the biggest drainer of moats"** (58:01): Companies that don't adopt this model don't just fail to grow — they actively lose existing advantages. This is both defensive urgency (must build) and offensive opportunity (first mover advantage).

2. **Board building as competitive infrastructure** (39:57): Treat first investor board member as a recruiting decision, not a financing decision. Build trust-based board relationships BEFORE you need to make tough calls (like a 40% RIF). Late board building creates "members with no context, no history, and no chemistry" — tested exactly when you need them most.

3. **CEO qualities that are timeless (ALE)** (56:56): Authenticity, Logic, Empathy. In a world of AI-driven decisions, the human qualities of being genuine, predictable/rational, and deeply caring become MORE important, not less.

4. **Pace of change as a new CEO skill** (58:15): Speed of decision-making is now a competitive factor. "The pace of change is so fast" — commending Jack's 3-week execution timeline as the new standard.

---

## Non-Obvious Insights (Below the Surface)

1. **The circle isn't just an org chart — it's a decision-making protocol**: AI at the center means all decisions flow through queryable intelligence. Humans at the edge means final judgment and direction-setting stay human. This isn't a metaphor; it's an operating model.

2. **Block already had the data** (they were "not far off from a data perspective"). The missing piece was the intelligence layer on top. Most companies have the raw ingredients — emails, docs, chats — they just haven't connected them.

3. **Dorsey's regret about delegating** (43:00) is a warning for ChiefAIOfficer.com: don't let the Single Brain become an excuse to delegate judgment. The intelligence layer augments; it doesn't replace the CAIO's accountability.

4. **The 40% wasn't about cost savings** — it was about rebuilding from first principles. Dorsey had enough funding to keep the old structure. He chose to rebuild because the old structure was the wrong architecture, not because he had to cut costs. This distinction matters for how CAIOs advise clients.

5. **Proactive intelligence is the moat, not the World Model**: Anyone can build a RAG system. The defensible advantage is training the intelligence layer on proprietary data long enough that it becomes predictive. This is why Side 2 of the Single Brain (customer behavior patterns) is the real competitive asset.

---

## Configuration

| Parameter | Value Used |
|-----------|-----------|
| model | gemini-2.5-flash |
| phases | 2 (text-based, not video-based) |
| transcript_method | Playwright browser automation |
| transcript_words | ~12,199 |
| analysis_passes | 2 (first half + second half, ~30K chars each) |

---

## Single Brain PRD Analysis

### Concepts That Strengthen Existing PRD Sections

| Video Concept | Maps to PRD Section | Strengthening Note |
|--------------|--------------------|--------------------|
| "Entirely legible company" | PRD §1 Vision | Add as explicit goal: "Single Brain makes ChiefAIOfficer.com's client engagements entirely legible — every interaction queryable by any authorized agent." |
| Four-layer model (Capabilities → Interfaces → World Model → Proactive Intelligence) | PRD §1 Framework Alignment | Current PRD captures the World Model. Should explicitly label agents (Monitor, Learning) as the "Proactive Intelligence" layer — not just "intelligence layer consumers." |
| Artifacts-as-data philosophy | PRD §4 Data Sources | Video confirms: every artifact (Slack, email, docs, meetings) IS the raw material. Strengthens the rationale for ingesting all 7 sources without selective filtering. |
| "Input, not output" framing | PRD §3 Agent Consumers | Add design principle: "The Single Brain feeds agent judgment; agents feed CAIO judgment. The output is always a human decision, not an autonomous action." |
| 80/20 AI-human split | PRD §3 + Build Spec | Add to agent design philosophy: agents produce first 80% context synthesis; CAIOs provide last 20% judgment, creativity, and client relationship. |
| Proactivity as Phase 2 goal | PRD §2 Problem Statement | Current PRD frames the system as reactive (query-based). Explicitly add proactive intelligence as the Phase 2 north star: agents surface insights without being queried. |
| Sequential validation before next build | Advisory §A7 | Video confirms: Dorsey's minimal viable team exercise + buffer for mistakes maps directly to the Advisory's "5-point go/no-go checklist per agent." |

### Concepts Not in the PRD (New Candidates)

| Concept | Why It Matters | Suggested PRD Addition |
|---------|---------------|----------------------|
| **Email as 8th data source** | Dorsey explicitly lists email (alongside Slack, Google Docs) as a primary artifact. ChiefAIOfficer.com's client emails to CAIOs are currently untracked. | Add **WF-09: Email Ingestion** — CAIO email threads with clients ingested via Gmail API or forwarding rules. `record_type=message`, `domain=relationship`. Estimate: Week 6, post-agent-build. |
| **"Legibility score"** | Dorsey's phrase "entirely legible" implies a measurable state. What % of a client engagement is captured in the Single Brain? | Add to Week 5 validation: Compute "legibility score" per client = % of known interactions that have corresponding Single Brain records. Target: >80% by Week 5. |
| **"Minimal viable team" exercise as CAIO advisory tool** | The question "Would you build the company this way if you had these tools?" is a billable advisory framework. | Add to PRD §7 (or advisory product section): Single Brain enables CAIOs to run a Minimal Viable Team exercise with clients — "If you had full operational legibility, what would your minimum effective headcount look like?" |
| **Entropy mechanism / challenge loop** | Dorsey's fear is stagnation — "not putting enough entropy into the system." The Learning Agent scores delta but doesn't challenge assumptions. | Add to Monitor Agent Phase B: a monthly "assumption challenge" pass where the agent compares its current engagement model against new signals and flags where its prior predictions were wrong. |
| **Customer-of-client intelligence (Side 3)** | Dorsey describes a CUSTOMER world model (not just company world model). For ChiefAIOfficer.com, this would be: what do the CAIO's clients' own customers signal about AI adoption? | Add as Side 3 (post Month 6): ingestion of signals from clients' customer-facing systems (NPS, support tickets, usage data) to give CAIOs a view of whether the AI programs they're implementing are actually moving client outcomes. |
| **Board/exec communication protocol** | Botha's insight on board trust applies to how Chris communicates Single Brain progress to his investors/advisors. | Add to §8 (Governance): Weekly Single Brain health digest to Chris + board advisors in format of "3 wins / 1 watch / 1 open decision." Uses WF-08 output, not a separate report. |

### Suggested PRD Additions (Phrased as Requirements)

1. **Add to §1 Vision**: "The north star metric for the Single Brain is engagement legibility: the percentage of client interactions (calls, tasks, messages, documents, meetings) that are captured as searchable vector records. Target: 80% legibility per active engagement within 30 days of kickoff."

2. **Add to §4 Data Sources**: "WF-09 (Email) — Future ingestion stream (Week 6+). Priority: High. CAIO email threads with client stakeholders represent relationship intelligence not captured by any other source. Implementation: Gmail API with client email domain filter + CAIO folder conventions. This brings total sources to 8."

3. **Add to §3 Agent Consumers — Design Principle**: "The Single Brain is an input amplifier, not a decision delegator. Every agent output is designed to improve the quality of a human decision, not replace it. Agents surface, synthesize, and score. CAIOs decide, commit, and relationship-manage."

4. **Add to §6 Phase 2 (Agent Build) — Phase 2 North Star**: "Phase 2 goal: Proactive Intelligence. By Month 6, the system proactively surfaces client risk signals, upsell readiness indicators, and engagement health flags to CAIOs without being queried. The Monitor Agent's Phase B marks the first step; the World Agent is the full realization."

5. **Add to Advisory §A9 (Data Quality Audit)**: "Add Legibility Scoring to Week 5 validation. For each of the 3 test clients: compute the ratio of known interactions (based on manual CAIO knowledge) to Single Brain records. Any client below 70% legibility triggers a gap analysis before agent builds begin."

6. **Add to §1 Framework Alignment table**: New row: `Proactive Intelligence Layer | Monitor Agent Phase B + World Agent — agents surface insights without queries, predict risk before human flags, and initiate outreach recommendations`

---

*Extraction confidence: HIGH for spoken content, framework definitions, and direct quotes. Visual demonstrations not captured (video analysis not used — transcript-based extraction only).*
