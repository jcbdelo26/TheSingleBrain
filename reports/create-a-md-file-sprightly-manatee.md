# Plan — Create CEO Context Document for Single Brain

**Plan file**: `reports/create-a-md-file-sprightly-manatee.md`
**Output deliverable**: `docs/SingleBrain_CEO_Context.md` (NEW file — single comprehensive evergreen doc)
**Date**: 2026-04-25
**Branch**: `feature/wf-11-meet-recording-sync`

---

## Context

The CEO (askai@chiefaiofficer.com) needs **a single source of context** to fully understand Single Brain — the system itself, its codebase, and its operational surface — so that he can intelligently direct Claude to **improve existing skills or create new ones** without re-discovering project shape every session.

Today the project's knowledge is fragmented across:
- [`docs/SingleBrain_Implementation_Plan.md`](../docs/SingleBrain_Implementation_Plan.md) — canonical build spec (deep, technical)
- [`docs/SingleBrain_Handoff_2026_04_25.md`](../docs/SingleBrain_Handoff_2026_04_25.md) — current execution state (changes daily, supersedes prior)
- [`docs/SingleBrain_SOP_Deviations.md`](../docs/SingleBrain_SOP_Deviations.md) — governance ledger
- [`docs/SingleBrain_Call_Storage_Access_Overview.md`](../docs/SingleBrain_Call_Storage_Access_Overview.md) — data surfaces
- [`docs/SingleBrain_GCP_Quota_Audit.md`](../docs/SingleBrain_GCP_Quota_Audit.md) — infrastructure
- [`docs/SingleBrain_LIA_2026.md`](../docs/SingleBrain_LIA_2026.md) (drafted) — compliance
- [`reports/provide-clarity-what-s-the-splendid-journal.md`](../reports/provide-clarity-what-s-the-splendid-journal.md) — active planning
- `CLAUDE.md` n8n MCP gotchas + Single Brain Operations sections
- `.claude/skills/`, `.claude/agents/`, `.claude/commands/`, `.claude/rules/`, hooks, settings
- User auto-memory at `~/.claude/projects/e--The-Single-Brain/memory/`

**Reading all of this fresh costs ~30–60 minutes** every time the CEO wants to pivot to a skill-improvement task. A single evergreen CEO context doc consolidates the **stable** material (mission, architecture, identity model, compliance frame, Claude Code surface inventory, extension points) into one scannable artifact. **Mutable** material (current state, sprint status, ship-day blockers) is intentionally NOT duplicated — those stay in the handoff docs and are referenced by link.

**The intended outcome**: CEO opens one file, gets oriented in 10–15 minutes, and can then say "improve `/sb-eow` to add X" or "create a skill for Y" with full context already loaded.

---

## Approach

Write **one new comprehensive Markdown file** at [`docs/SingleBrain_CEO_Context.md`](../docs/SingleBrain_CEO_Context.md), composed entirely of synthesized material from the three Explore-agent research passes already completed during planning (business/compliance, technical architecture, Claude Code surface). No new research is required at write time — the inputs are sufficient.

### Document structure (10 sections + frontmatter)

```
docs/SingleBrain_CEO_Context.md
├── Frontmatter
│   ├── Last updated: 2026-04-25
│   ├── Stable-vs-mutable legend (📌 stable / 🔄 mutable / ⚙️ extension-relevant)
│   └── How to use this document (3 reader modes: skim / extend-skill / onboard)
│
├── 1. Mission & Stakeholders 📌
│   ├── One-paragraph mission
│   ├── Stakeholder table (CEO/PTO, Ramona, Patricia, CAIO staff, retainer clients)
│   └── Decision-authority model (who signs off on what)
│
├── 2. Workflow Inventory 📌 (with per-row 🔄 status link)
│   ├── 13-row table: WF-01 through WF-13 + plain-English purpose
│   ├── Activation phases (Phase A live / Phase 2 / Phase 2+)
│   └── For current per-WF live status: link to latest handoff (don't duplicate)
│
├── 3. Data Surfaces & Ownership Boundaries 📌
│   ├── BigQuery: `single_brain_audit` dataset, 3 tables (query_audit / conference_ledger / pending_classification)
│   ├── Pinecone: `single-brain` index, 3 namespaces (engagements / pending-review / unmatched)
│   ├── Drive: teams@chiefaiofficer.com folder hierarchy
│   ├── Source systems: GHL, Slack, Gmail, Calendar, Meet, Fathom, Notion, HUB
│   └── Per-surface ownership + mutation rights
│
├── 4. Identity Model & Entitlements 📌
│   ├── Service account: n8n-google-meet-and-gemini@high-bee-492616-f4
│   ├── Canonical 11 DWD scopes (granted) + denied list (drive.readonly, docs, etc.)
│   ├── Two-layer Meet API entitlement constraint (spaces.get cross-tenant ✅ vs conferenceRecords.list organizer-gated ❌)
│   └── Drive ACL routing boundary (Path Z architectural)
│
├── 5. Compliance Frame 📌
│   ├── Regulations in scope: GDPR, CalECPA, BIPA
│   ├── Control matrix (Art. 6(1)(f) LIA, Art. 17 DSAR, retention, recording consent, PM review gate, audit trail, legal/HR exclusion)
│   ├── SOP Deviations register pattern (link to live ledger)
│   └── R7 privacy-compliance-checker round
│
├── 6. Coverage Tiers 📌 (empirically derived, infrequently mutates)
│   ├── 92.6% canonical / 2.6% metadata-only / 4.8% out-of-scope
│   ├── What's queryable in each tier
│   └── Why the boundary is a product-constraint, not a bug (§25.9.3)
│
├── 7. Operating Model 📌
│   ├── Handoff cadence (latest-wins; daily-ish on active sprints)
│   ├── R1/R2/R3 verification rounds (subagent / Codex co-validate / pre-apply)
│   ├── R7 privacy-compliance round (PII workflows only)
│   ├── Plan lifecycle: random-word file in reports/ → R1/R2/R3 → atomic apply
│   └── Commit discipline: one file per commit
│
├── 8. Claude Code Surface ⚙️ (extension-relevant — most important section for CEO's stated use case)
│   ├── 8.1 Skills inventory (~22 skills, grouped: SB-specific / general / community)
│   │   - Per-skill row: name, scope, one-line purpose, path, invocation pattern
│   │   - Special callouts: n8n-workflow-validator, Subagent Verification, sb-clarity, sb-eow
│   ├── 8.2 Agents inventory (6 agents)
│   │   - single-brain-plan-reviewer, privacy-compliance-checker, presentation-curator + 3 general
│   ├── 8.3 Commands inventory (7 commands)
│   ├── 8.4 Hooks (PreToolUse + Stop voice hooks; cross-platform sound system)
│   ├── 8.5 Rules (.claude/rules/markdown-docs.md, presentation.md)
│   ├── 8.6 Memory layer
│   │   - 4 feedback memories (CEO preferences) + 4 project context memories
│   │   - Where they live (~/.claude/projects/e--The-Single-Brain/memory/)
│   └── 8.7 Settings hierarchy summary (managed → CLI → settings.local.json → settings.json → ~/.claude → hooks-config)
│
├── 9. Structural Constraints & Failure Modes 📌
│   ├── n8n MCP gotchas (translated from CLAUDE.md to "architectural lessons")
│   ├── BigQuery streaming-insert constraints (no DEFAULT, billing required)
│   ├── DWD scope binary matching (exact match or 401)
│   ├── Drive copy ownership semantics (transferOwnership param scope)
│   └── Permission-propagation eventual consistency
│
└── 10. Extension Points ⚙️ (CEO's primary use case)
    ├── 10.1 "I want to improve a skill" — recipe with paths
    │   - Where SB-specific skills live (.claude/skills/sb-*)
    │   - Frontmatter conventions (name, description, allowed-tools, effort)
    │   - Memory-respecting pattern (check feedback memories first)
    │   - Verification pattern (R1/R2/R3 if it touches live workflow)
    ├── 10.2 "I want to create a new skill" — recipe with paths
    │   - Decision tree: skill vs agent vs command
    │   - Single Brain-specific naming convention (sb-*)
    │   - When to add a new validator constraint to n8n-workflow-validator
    ├── 10.3 "I want to add a verification round" — extending R1/R2/R3
    ├── 10.4 "I want to change documentation conventions" — .claude/rules/markdown-docs.md
    ├── 10.5 "I want to add a presentation slide" — STRICT delegation to presentation-curator agent
    └── 10.6 Cross-reference table: every "I want to X" → relevant file paths

📎 Appendix
├── A. Glossary (DWD, SOP, R1/R2/R3/R7, sb_category, conferenceId, LIA, DSAR, PII, etc.)
├── B. File map (all SingleBrain_* docs + their authoritative scope)
├── C. Last-known-good handoff link (always points to latest YYYY_MM_DD)
└── D. "Where to read deeper" — per-section drill-down references
```

### Stable-vs-mutable legend (per-section + per-claim)

Each section header gets one of:
- 📌 **stable** — architecture, design decisions; updated quarterly or on architectural change only
- 🔄 **mutable** — current state, sprint status; reader is told "verify against latest handoff before acting"
- ⚙️ **extension-relevant** — CEO's primary use case; reader should read this thoroughly

Plus inline callouts where a single fact in a stable section is actually mutable (e.g., "as of 2026-04-25, 11 DWD scopes are granted — verify against `docs/SingleBrain_GCP_Quota_Audit.md` before any IAM change").

### Critical files to modify

| File | Action | Purpose |
|------|--------|---------|
| [`docs/SingleBrain_CEO_Context.md`](../docs/SingleBrain_CEO_Context.md) | **CREATE** | The deliverable |

No other file modifications. Specifically NOT modifying:
- `CLAUDE.md` (already curated; doc references it, doesn't replace it)
- Any handoff doc (those are dated supersession-chain artifacts)
- `MEMORY.md` (memories are separate persistence system)
- `README.md` (public-facing best-practice repo content; CEO doc is private SB context)

### Source material (already gathered during planning)

Three Explore-agent reports completed during this planning session, covering:
1. **Business/Compliance layer**: mission, stakeholders, workflow inventory (WF-01..WF-13), data surfaces, compliance matrix, coverage tiers, SOP Deviations register, operating model, structural constraints
2. **Technical Architecture layer**: input triggers, pipeline topology, storage layout (BQ + Pinecone + Drive), identity model + 11 DWD scopes, Meet API two-layer entitlement, audit trail design, metadata-only consumption UX, n8n MCP gotchas → architectural lessons
3. **Claude Code Surface layer**: 22 skills inventoried + categorized, 6 agents, 7 commands, hooks config, .claude/rules/, memory layer (8 saved memories), R1/R2/R3/R7 verification cascade

These reports collectively contain ~3500 words of synthesized material — sufficient to write the doc without further research.

### Existing functions/utilities to reference (not reuse code-wise; reference-wise)

- [`.claude/skills/n8n-workflow-validator/SKILL.md`](../.claude/skills/n8n-workflow-validator/SKILL.md) — the C1–C11 constraint list informs §9 Failure Modes
- [`.claude/skills/Subagent Verification/SKILL.md`](../.claude/skills/Subagent%20Verification/SKILL.md) — the R1/R2/R3 cascade informs §7 Operating Model
- [`.claude/agents/single-brain-plan-reviewer.md`](../.claude/agents/single-brain-plan-reviewer.md) + [`.claude/agents/privacy-compliance-checker.md`](../.claude/agents/privacy-compliance-checker.md) — informs §5 Compliance + §8.2 Agents inventory
- [`.claude/rules/markdown-docs.md`](../.claude/rules/markdown-docs.md) + [`.claude/rules/presentation.md`](../.claude/rules/presentation.md) — informs §8.5 Rules
- `~/.claude/projects/e--The-Single-Brain/memory/MEMORY.md` — informs §8.6 Memory layer

### Document conventions

Following [`.claude/rules/markdown-docs.md`](../.claude/rules/markdown-docs.md):
- Relative links between docs (`../reports/...`, `../.claude/...`); no absolute GitHub URLs
- Tables for structured comparisons (workflow inventory, surface inventory, control matrix, scope grants)
- Hierarchical headings (no jumping levels)
- Back-navigation link at top
- Length target: ~1500–2200 lines (single comprehensive file). Long, but scannable via TOC.

### Length & format targets

- **TOC at top** with anchors for all 10 sections + appendix
- **Prose dense, not verbose** — favor tables over paragraphs
- **Every claim about mutable state** has an inline link to the authoritative source (handoff doc, GCP audit, etc.)
- **Code/path references** in backticks; **file references** in markdown link form
- **No emojis** (per project convention) except the 📌 / 🔄 / ⚙️ legend markers, which are functional

---

## Verification

After writing `docs/SingleBrain_CEO_Context.md`:

1. **Internal-link check** — verify every relative `../...` link resolves to a real file in the repo:
   ```bash
   # Spot-check the most-referenced links
   ls docs/SingleBrain_Implementation_Plan.md \
      docs/SingleBrain_Handoff_2026_04_25.md \
      docs/SingleBrain_SOP_Deviations.md \
      docs/SingleBrain_GCP_Quota_Audit.md \
      .claude/skills/n8n-workflow-validator/SKILL.md \
      .claude/agents/single-brain-plan-reviewer.md
   ```

2. **Stale-fact gate** — confirm none of the doc's "stable" claims contradict the latest handoff:
   - 11 DWD scopes (matches CLAUDE.md + GCP_Quota_Audit)
   - 92.6% / 2.6% / 4.8% coverage split (matches §25.9.8 of active plan)
   - 5 SOP deviations as of Apr 25 (matches handoff §A1 — Phase 2 pre-spec section)
   - WF-11 Path Z LIVE since 2026-04-22 (matches handoff Current State Dashboard)

3. **Two-reader sanity test** — re-read the doc with each reader role in mind:
   - As CEO: can I get oriented in <15 min without opening any other file? (Sections 1, 6, 8, 10 should suffice for quick orientation.)
   - As Claude-extending-a-skill: do §8 + §10 give me enough file paths and conventions to act, or do I still need to grep around?

4. **No-duplication gate** — confirm the doc doesn't restate current sprint state. Any 🔄 mutable section should *link* to the handoff, not embed sprint detail. (Specifically: avoid copying "Apr 27 Phase C readiness" status into the CEO doc — that belongs in the handoff.)

5. **Memory-respect check** — confirm the doc honors saved feedback memories:
   - "Verification Loops Pay Off" → §7 documents R1/R2/R3 as required, not optional
   - "Probe transferOwnership before grant-revoke" → §9 reflects the API-test-first pattern
   - "Promote categorization is topic-based" → §5/§8 reflect the topic-not-attendee rule for PM review
   - "Dual-probe pattern for structural blocker" → §6 frames coverage tiers as empirically grounded, not assumed

6. **Doc-rule conformance** — passes [`.claude/rules/markdown-docs.md`](../.claude/rules/markdown-docs.md) checks (relative links, hierarchical headings, no emojis except legend).

7. **End-to-end CEO test** (manual, asynchronous): CEO reads the doc, then issues a skill-extension request without re-loading any other file. If he has to ask "where does X live?" or "what does WF-Y do?" — the doc has a gap; iterate.

---

## Out of scope (explicitly NOT in this plan)

- Modifying any existing doc, agent, skill, command, hook, or settings file
- Creating helper scripts, regen procedures, or automation
- Updating `MEMORY.md` (this plan does not produce a memory entry)
- Updating `README.md` (CEO doc is private SB context, not public best-practice content)
- Updating `CLAUDE.md` (the new doc references CLAUDE.md, doesn't subsume it)
- Editing `presentation/` (out of scope, would require presentation-curator agent delegation regardless)
- Creating dated snapshot files (decision: evergreen + last-updated line, not date-stamped supersession)

---

## Risk register

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| Doc embeds mutable state and goes stale within a week | High | Strict 📌/🔄/⚙️ legend; mutable claims link to handoff instead of embedding |
| Length becomes overwhelming for CEO skim | Medium | TOC at top; section-by-section reader-mode guidance in frontmatter; tables over prose |
| Skill/agent inventory drifts as new ones are added | Medium | §8 calls out "verify against `.claude/skills/` and `.claude/agents/` directory listings"; commit message conventions document the regen pattern |
| CEO uses doc as instructions and they conflict with newer guidance | Low | Frontmatter explicitly states: "CLAUDE.md, MEMORY.md, and the latest handoff are authoritative if this doc disagrees" |
| Plan-mode prevents writing this MD now (the deliverable file) | Certain | Plan mode allows editing only the plan file; the actual doc gets written after ExitPlanMode + user approval |
