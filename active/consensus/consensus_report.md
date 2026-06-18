# Stochastic Consensus Report: Single Brain PRD Improvements
# ChiefAIOfficer.com — Dorsey/Botha Video Analysis

**Source analysis**: `active/video-actions/jack-dorsey-every-company-can-now-be-a-mini-agi.md`
**Method**: 10 parallel agents, each with a distinct analytical framing (Neutral, Risk-Averse, Growth, Contrarian, First-Principles, CAIO Empathy, Resource-Constrained, Long-Term, Data-Driven, Systems Thinker)
**Date**: 2026-04-07
**Items evaluated**: 9 proposed PRD improvements (A–I)

---

## Verdict Summary Table

| # | Improvement | NOW | DEFER-W6 | DEFER-M6 | SKIP | Avg Score | **Final Verdict** |
|---|------------|-----|----------|----------|------|-----------|-------------------|
| A | Email Ingestion (WF-09) | 0 | **10** | 0 | 0 | 7.0 | **DEFER-W6 (unanimous)** |
| B | Legibility Score | **9** | 0 | 0 | 1 | 8.5 | **NOW (strong consensus)** |
| C | Proactive Intelligence Framing | 1 | 2 | **4** | 3 | 5.1 | **DEFER-M6 (divergent)** |
| D | "Input Not Output" Principle | **8** | 0 | 0 | 2 | 7.7 | **NOW (near-consensus)** |
| E | 80/20 AI-Human Split | **8** | 0 | 0 | 2 | 7.0 | **NOW (near-consensus)** |
| F | Entropy Mechanism | 0 | 0 | **9** | 1 | 6.3 | **DEFER-M6 (near-consensus)** |
| G | Customer-of-Client Intelligence | 0 | 0 | **9** | 1 | 4.9 | **DEFER-M6 (near-consensus)** |
| H | MVT Exercise as Advisory Tool | 0 | 3 | **4** | 3 | 4.8 | **DEFER-M6 (divergent)** |
| I | Board/Exec Digest | 4 | **6** | 0 | 0 | 6.9 | **DEFER-W6 (weak consensus)** |

---

## Tier 1: Implement NOW (Weeks 1–5)

These items cost zero engineering time, shape all downstream Phase 2 agent design, and prevent the most expensive failure modes.

### D. "Input Not Output" Design Principle
**Verdict: NOW | 8/10 agents | Avg score: 7.7**

Add to PRD §3 Agent Consumers:
> *"The Single Brain is an input amplifier, not a decision delegator. Agents surface, synthesize, and score. CAIOs decide, commit, and relationship-manage."*

**Why now**: This is a design constraint, not a feature. If the Intake Agent (Week 6-8) is scoped before this principle is written, it will almost certainly be designed to make recommendations rather than surface context — and that architectural mistake compounds through every subsequent agent. Writing two paragraphs in Week 1 costs nothing. Retrofitting the principle into 5+ existing agent specs costs days.

**Dissent (Contrarian, Data-Driven)**: Principle is obvious/unmeasurable. Counter: Even obvious principles need to be written down before a developer builds against them, or they don't exist.

---

### E. 80/20 AI-Human Split Operating Principle
**Verdict: NOW | 8/10 agents | Avg score: 7.0**

Add to PRD §3 + Build Specification:
> *"Agents produce the first 80% — context synthesis, pattern flagging, relevance scoring. CAIOs provide the last 20% — judgment, creativity, and client relationship. This split is non-negotiable and applies to every agent built in Phase 2."*

**Why now**: Operationalizes D into a concrete output standard every agent can be validated against from Week 6. Without it, agents will either over-reach (producing autonomous recommendations) or under-deliver (producing raw summaries without synthesis). The 80/20 framing also protects CAIO billing rates by making the human judgment component contractually explicit.

**Dissent (Contrarian, Data-Driven)**: Ratio is arbitrary/unmeasurable. Counter: The ratio is a framing device for scope management, not a literal measurement. It stops scope debates before they start.

---

### B. Legibility Score
**Verdict: NOW | 9/10 agents | Avg score: 8.5**

Add to PRD §1 Vision and Week 5 Validation Gate:
> *"The north star metric for Phase 1 is engagement legibility: the percentage of known client interactions (calls, tasks, messages, documents, meetings) that are captured as searchable vector records. Target: >80% legibility per active engagement within 30 days of kickoff."*

Compute at Week 5 validation:
- For each of the 3 test clients: enumerate known interactions (from CAIO manual knowledge) → count Single Brain records → compute ratio
- Any client below 70% triggers a gap analysis before Phase 2 agents begin

**Why now**: Without this metric, Week 5 has no objective success criterion. "4 test queries pass" measures output quality, not coverage. The system can pass all 4 queries while missing 60% of interactions. The Legibility Score is the only mechanism that distinguishes "system is running" from "system is capturing reality."

**Critical dependency (from Data-Driven agent)**: Email must be included in the denominator definition NOW, even though ingestion ships at Week 6. If the denominator excludes email, >80% is achievable artificially and the score becomes a vanity metric. Define: "Denominator = all interactions across all 8 planned sources, including email (tracked but not yet ingested)."

**Dissent (Contrarian only)**: Metric creates instrumentation pressure that steals developer time from building pipelines. Counter: The score is computed manually at Week 5 from existing knowledge — it requires zero new infrastructure during Weeks 1-4.

---

## Tier 2: Implement at Week 6 (Early Phase 2)

### A. Email Ingestion (WF-09)
**Verdict: DEFER-W6 | 10/10 unanimous | Avg score: 7.0**

Email is the highest-signal untracked channel for CAIO client relationships. Client commitments, concerns, and relationship nuance live in threads — not in GHL fields or Fathom transcripts. Without email, the Legibility Score will hit a structural ceiling.

**Why DEFER-W6 not NOW**: Gmail OAuth + threading logic = 3-5 developer days. Phase 1 has 16 hard gate tasks already. Adding an 8th ingestion workflow mid-build introduces failure surface at the most fragile window.

**Implementation note**: WF-09 specification — `record_type=message`, `domain=relationship`, `source=gmail`, Gmail API with client email domain filter + CAIO folder conventions. Slot into Week 6 build calendar immediately after Intake Agent kick-off.

---

### I. Board/Exec Communication Protocol
**Verdict: DEFER-W6 | 6/10 agents | 4/10 voted NOW | Avg score: 6.9**

Weekly digest to Chris + board advisors: "3 wins / 1 watch / 1 open decision." Uses WF-08 (Health Monitor) output — not a separate report.

**The NOW camp (4 agents)**: This digest creates a forcing function that keeps Chris engaged and surfaces WF-08 data quality failures early. A weekly rhythm during the invisible 5-week infrastructure build maintains stakeholder accountability.

**The DEFER-W6 camp (6 agents)**: WF-08 must exist and be validated before the digest can be reliable. Distributing unreliable signals to Chris and advisors before the monitor is proven risks trust erosion.

**Recommendation**: Define the digest format NOW (one paragraph, no build cost). Wire the actual automation in Week 6 after WF-08 clears Week 5 validation. This captures the forcing-function value without distributing unreliable output.

---

## Tier 3: Implement at Month 6+ (Late Phase 2)

### F. Entropy Mechanism
**Verdict: DEFER-M6 | 9/10 agents | Avg score: 6.3**

Add to Monitor Agent Phase B spec: monthly "assumption challenge" pass where the agent compares its current engagement model against new signals and flags where prior predictions were wrong.

**Why Month 6+**: Requires a corpus of prior predictions to challenge. Monitor Agent Phase A doesn't exist until Weeks 16-18. Phase B doesn't exist until Month 6+. Any design work before that is speculative engineering with no data to operate on.

**Why it matters eventually**: This is the mechanism that separates a system that improves over time from one that just stores data. At Month 6, with 20+ weeks of predictions, it becomes the highest-leverage differentiator in the stack.

---

### G. Customer-of-Client Intelligence (Side 3)
**Verdict: DEFER-M6 | 9/10 agents | Avg score: 4.9**

Post-Month 6: ingest signals from clients' own customer-facing systems (NPS, support tickets, usage data) to give CAIOs visibility into whether AI programs are actually moving client outcomes.

**Why Month 6+**: Requires client data-sharing agreements, external API integrations, and a stable internal Single Brain as prerequisite. Attempting this before the core layer is validated introduces external dependency risk to a team of 2 with a $75-125/month budget.

**Strategic importance**: Growth and Long-Term agents both flagged this as the highest long-term moat — it shifts the value proposition from operational efficiency to demonstrable revenue impact. File it, don't rush it.

---

### C. Proactive Intelligence Layer Framing
**Verdict: DEFER-M6 (plurality) | 4 DEFER-M6, 3 SKIP, 2 DEFER-W6, 1 NOW | Avg score: 5.1**
**Most divergent item in this analysis.**

Relabeling Monitor Phase B + World Agent as "Proactive Intelligence Layer" in PRD §1. Adding north star: "By Month 6, system proactively surfaces insights without being queried."

**Case for DEFER-M6**: Naming the destination is accurate and helps architects make correct sequencing decisions. The label should land at the time Monitor Phase B enters the scoping queue (Month 5-6 planning).

**Case for SKIP**: Labels create expectations. If CAIOs or stakeholders see "Proactive Intelligence" in the PRD during Weeks 1-5 when the system is passive, it creates credibility debt. The framing earns its place when it ships.

**Recommendation**: Add to PRD §1 as a single line under Phase 2 north star — "Phase 2 culminates in a Proactive Intelligence Layer (Monitor Agent Phase B + World Agent) that surfaces insights without queries." Do not emphasize it in client-facing materials until Month 5.

---

### H. Minimal Viable Team Exercise as Advisory Tool
**Verdict: DEFER-M6 (plurality) | 4 DEFER-M6, 3 SKIP, 3 DEFER-W6 | Avg score: 4.8**
**Second most divergent item.**

Billable advisory framework: "If your company had full operational legibility, what would your minimum effective headcount look like?" Derived from Dorsey's approach at Block.

**The SKIP camp (3 agents)**: This belongs in a sales playbook, not the PRD. It's a go-to-market decision, not a build decision.

**The DEFER-W6 camp (3 agents — Growth, CAIO, Long-Term)**: This is a compelling billable offer that becomes credible the moment Phase 1 data flows. The Single Brain data IS the substrate.

**The DEFER-M6 camp (4 agents)**: Requires sufficient longitudinal engagement data to be credible. Rushing it before data matures risks delivering a weak product under a strong premise.

**Recommendation**: Add to §7 or advisory product section as a future capability. Do not scope any infrastructure for it until Month 3+ when engagement data depth can support it. Do not block on PRD until the conversation is warranted by data richness.

---

## Consensus Summary

Three items stand out as clear Phase 1 additions that require zero engineering time:

**D + E together are the constitution for the entire agent ecosystem.** They must be written into the PRD before the Intake Agent is scoped in Week 6. The most dangerous moment in this project is not a technical failure — it is the first time a CAIO defers a client judgment to an agent because the output "looked confident enough." D and E create the shared language to reject that scope in every future agent review.

**B is the only Phase 1 success criterion that measures coverage, not quality.** The 4 test queries in Week 5 measure whether the system returns relevant results; the Legibility Score measures whether the system is capturing enough of reality to matter. Both are required for a complete Phase 1 gate.

**A belongs at Week 6, not Phase 1.** Zero agents dissented. Email is the highest-signal untracked channel and belongs in the stack — but only after the 7-source foundation is proven.

---

## Top Divergences

**Item C (Proactive Intelligence Framing)**: Split 4/2/1/3 across all four verdicts. The signal: "name it when you can demonstrate it." Low risk to include a single sentence in PRD §1 as a Phase 2 north star; higher risk to feature it prominently before Month 6.

**Item H (MVT Exercise)**: Split 3/3/4. The signal: genuinely contested between "this is a product idea, not a build item" (SKIP) and "this is a near-term revenue unlock" (DEFER-W6). Resolve by keeping it out of the build spec and putting it in a product roadmap or sales strategy doc instead.

---

## Most Interesting Outlier

**Data-Driven agent on B + A interdependency**: "Email is likely the largest uncaptured interaction channel, meaning the Legibility Score will appear artificially high in Week 5 if email is absent. Measuring >80% coverage without email in the denominator is measuring the wrong baseline. The score risks becoming a vanity metric that passes before the system is actually complete."

This is structurally non-obvious: B is proposed as a Phase 1 NOW item, A is DEFER-W6 — but the definition of B's denominator must account for A's absence, or B passes incorrectly. **Action**: In the PRD definition of Legibility Score, explicitly state that the denominator includes all 8 planned sources (email counted as a known gap, not excluded).

---

## Implementation Checklist

### Add to PRD before Week 1 begins (no build cost):
- [ ] **§3**: Add D — "Input Not Output" principle (2 sentences)
- [ ] **§3 + Build Spec**: Add E — 80/20 AI-Human Split operating principle (1 paragraph)
- [ ] **§1 Vision**: Add B — Legibility Score definition including 8-source denominator
- [ ] **§5 Week 5 Validation Gate**: Add Legibility Score computation as a required gate check
- [ ] **§1 Framework**: Add C — one sentence: "Phase 2 north star: Proactive Intelligence Layer (Monitor B + World Agent) by Month 6"

### Add to build calendar at Week 6:
- [ ] **WF-09**: Email ingestion spec (Gmail API, `record_type=message`, `domain=relationship`)
- [ ] **I**: Board/exec digest format (define format now; wire automation after WF-08 validation)

### Defer to Month 5-6 planning:
- [ ] **F**: Entropy mechanism — add to Monitor Phase B spec when it enters the scoping queue
- [ ] **G**: Side 3 scoping — add to PRD as a post-Month 6 initiative

### Handle outside the build spec:
- [ ] **H**: MVT Exercise — move to advisory product roadmap / CAIO training materials

---

*10-agent stochastic consensus — ChiefAIOfficer.com Single Brain — 2026-04-07*
*Framings: Neutral, Risk-Averse, Growth, Contrarian, First-Principles, CAIO Empathy, Resource-Constrained, Long-Term, Data-Driven, Systems Thinker*
