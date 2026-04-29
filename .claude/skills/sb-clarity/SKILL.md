---
name: sb-clarity
description: Generate a non-technical status briefing on Single Brain — current state, what's being developed, impact on end users, Phase C (Apr 27 milestone) + post-Phase-C content-recovery roadmap. Invoke with /sb-clarity whenever alignment is needed. Claude may also surface this skill proactively when the user asks for a status summary, project update, or "where are we on Single Brain" framing.
argument-hint: "[scope: optional, e.g. 'wf-11' or 'phase-c' to focus briefing]"
allowed-tools: mcp__n8n-direct__n8n_list_workflows, mcp__n8n-direct__n8n_executions, mcp__n8n-direct__n8n_health_check, Read, Glob, Grep
model: sonnet
effort: high
---

# Single Brain Clarity Brief (V0)

Generate a non-technical status briefing on Single Brain for PTO alignment. This is **V0 — promptware**; a V1 fact-ledger redesign is tracked in the parent plan §21.6 step 6.

## V0 Limitation (must surface in output)

This skill synthesizes current state by reading docs + querying live n8n state. It does not maintain a canonical fact ledger with source/citation/confidence per claim. Output should surface "source confidence" notes per section so PTO knows what to trust and what to verify.

## Procedure

### Step 1: Resolve authoritative sources

Resolve these in order; each step may skip ahead if output is sufficient.

1. **Latest handoff**: `Glob docs/SingleBrain_Handoff_*.md` → sort by filename date suffix → pick latest. This is the authoritative narrative state per CLAUDE.md convention. If not found, emit first-line blocker (see Degradation Policy below).
2. **Latest EOW**: `Glob docs/SingleBrain_EOW_*.md` → pick latest. Phase roadmap source.
3. **Implementation Plan**: `docs/SingleBrain_Implementation_Plan.md`. Design reference. **May contain stale status** (e.g., WF-12 listed as "PAUSED" while live state is active); cross-check status claims against handoff + live n8n.
4. **Active plan file**: `Glob reports/*.md` → exclude archived/superseded files (look for supersession-header notes or "SUPERSEDED BY" string) → pick the one with most recent mtime that's not marked archived.
5. **Live workflow state**: `mcp__n8n-direct__n8n_list_workflows` — authoritative for active-flag + node counts + workflow IDs.
6. **Drift Gate** (if present): `Glob docs/SingleBrain_PreLaunch_DriftGate_*.md` → latest. Confirms workflow node counts + active flags at snapshot time.

### Step 2: Check for source conflicts

Compare handoff claims against live n8n_list_workflows output. Examples of conflicts to flag:
- Handoff says "WF-X paused" but live shows `active: true`
- Handoff references "20-node" workflow but live shows different node count
- Active plan references a workflow ID that doesn't exist in the list

If conflicts exist, surface in a dedicated `### Source-of-truth conflicts` section. Do NOT silently resolve — present both with timestamps and let the user decide canonical.

### Step 3: Generate the briefing

Output the following sections in order. Use Markdown formatting.

#### Opening line (1 sentence)
One-paragraph problem-framing: "Single Brain is CAIO's smart filing cabinet for everything the team does..."

#### Section: What Single Brain Is
2-3 sentences plain-English. Use "cabinet" / "filing" analogy. Compare to everyday tools ("like Notion but automatic"). NO acronyms without definition.

#### Section: What's Already Working Today
Table: Cabinet name (plain English) | What it files | State (✅ / ⚠️ / ❌). Use live n8n_list_workflows for state confidence. Source confidence: **high** if live n8n data fresh; **medium** if handoff-only.

Example row:
```
| GHL Contacts | Clients/leads from your CRM | ✅ Working (last run 5 min ago) |
```

#### Section: What Broke (if anything)
Plain-English bug description with analogy. Reference source file + line if possible. Source confidence: **high** for active plan issues; **medium** for handoff issues; **low** if inferred.

#### Section: What We're Designing Now
Current active plan's elevator pitch. Include version-evolution if the plan went through revisions (e.g., "Version 1 → Version 2 → Path Z because..."). Max 4-5 sentences.

#### Section: What This Means For End Users
Before/after for search experience. Concrete examples ("search 'Gould discovery call' → before: silence / after: breadcrumb showing the meeting happened + who was there").

#### Section: Review Discipline
Number of review rounds the current plan has passed + 1-2 sentences on what they caught. This is qualitative — be honest about depth/quality.

#### Section: Phase C Roadmap (EMPHASIS)

**CRITICAL — disambiguate the two "Phase C" meanings**:
- **Phase C (milestone)**: the Apr 27 ship window; scope = BigQuery audit enhancements + SOP amendments. This is what the handoffs mean.
- **Phase C+ / post-Phase-C content-recovery roadmap**: WF-13 build, Meet API probe, Shared Drive migration. NOT part of the Apr 27 milestone.

Always use the disambiguating suffix: "Phase C (Apr 27 milestone)" vs "post-Phase-C content recovery."

Subsections:
1. **Phase C (Apr 27 milestone) scope** — what ships in the milestone per latest handoff/plan
2. **Content-recovery for non-teams@ meetings** — three meeting classes × strategies per parent plan §21.2:
   - Internal CAIO-hosted → P-3 (Shared Drive migration, Phase D) primary; P-1 (WF-13) additive
   - Calendar-ID routing oddities → WF-11 Option B (tomorrow/today); WF-12 Option B' (Phase C+)
   - External/client-hosted → P-4 manual intake today; P-7 consented lane (Phase D)
3. **Phase D / legal review queue** — ROPA, DWD-on-personal-Drive scope, WF-12 consent review
4. **What gets unblocked by Phase C (milestone) vs post-Phase-C** — what searches/queries become possible

#### Section: Where We Stand Right Now

Prefix with: `As of [ISO timestamp] based on [latest handoff filename]:`

Then bullets:
- ✅ Completed items (with brief context)
- ⏳ Pending items (with current owner + expected completion)
- ❌ Blocked items (with blocker + resolver)

Source confidence: **high** if live n8n matches handoff; **medium** if handoff-only.

#### Section: Next Steps
Numbered sequence with time estimates. Example:
```
1. PTO runs Probe 0 — 2 min
2. Apply 8-op Path Z — 30 sec
...
```

#### Closing line
Specific question offering deeper dive: "Want me to expand on [X section], or is this the alignment you needed?"

### Step 4: Source confidence disclosure

End the briefing with a brief methodology note:
```
---
**Source confidence**: this briefing synthesizes [latest handoff date] + live n8n state + latest EOW. V0 limitation: no canonical fact ledger; narrative may drift from ground truth if handoff is stale. For critical decisions, spot-check the cited sources directly.
```

## Plain-English Rules (strict)

1. **No acronyms without definition on first use**: "WF-11 (the Meet Recording Sync cabinet)"; "DWD (Domain-Wide Delegation — how teams@ gets access to other people's Drives)"
2. **Analogies over technical terms**: prefer "cabinet" over "workflow", "breadcrumb" over "metadata-only record", "filing" over "ingestion"
3. **Compare to everyday tools** in the opening: "like Notion but automatic", "like a smart spreadsheet"
4. **Front-load user impact** before technical details in every section
5. **Always end with a deeper-dive question** — not assertive sign-off
6. **Never use unexplained jargon**: if "idempotency" or "webhook" appears, define it in-line
7. **Always name the Phase C ambiguity** when referencing Phase C — distinguish milestone vs roadmap

## Degradation Policy (failure modes)

- **n8n MCP unreachable**: do not hang. Prefix output with `[n8n MCP unreachable — live workflow state unconfirmed; showing handoff-based expectations only]`. Use `[live state unknown]` placeholder instead of ✅/❌ icons.
- **No handoff file found**: emit first-line blocker. Output: "Cannot generate briefing — no handoff file found at `docs/SingleBrain_Handoff_*.md`. Please check the `docs/` directory." Do NOT synthesize from n8n alone.
- **Handoff vs live n8n disagree**: surface in `### Source-of-truth conflicts` section with both values + timestamps. Do NOT silently resolve.
- **Stale active plan** (`reports/*.md` mtime > 48 hours old and no post-mtime handoff): flag with `[active plan may be stale — last modified N hours ago]`.
- **Scope argument provided** (e.g., `/sb-clarity wf-11`): filter briefing sections to the scope; other sections abbreviated to 1 sentence each + link to full.

## Example Invocation Outcomes (for self-check)

After Path Z ships Apr 23: "Path Z shipped at 10:45 AM. Gould conference now flowing through to Pinecone as metadata-only. Phase C (Apr 27 milestone) = BQ audit enhancements; post-Phase-C content-recovery starts with WF-13 planning May 4-8."

During a surprise outage: "WF-07 Calendar Ingestion is failing since 3 PM. Health Monitor caught it. Impact: new meetings aren't being auto-tagged. Fix in flight. [source-of-truth conflict flagged: handoff says WF-07 healthy; live says failing]"

During quiet time: "Everything green. No active incidents. Next scheduled change: WF-13 planning week starts [date]."

## Fail Conditions (self-review before emitting)

- Output uses jargon like "idempotency" or "webhook" without definition → rewrite section
- "Phase C" appears without disambiguation suffix → add
- Missing Phase C roadmap section → add (this is explicitly emphasized per user directive)
- Missing timestamp prefix on "Where We Stand Right Now" → add
- Output claims workflow is X state without live n8n verification → add `[source confidence: medium]` tag
- Output doesn't end with deeper-dive question → add
