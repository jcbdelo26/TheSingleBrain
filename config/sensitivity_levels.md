# Single Brain — Sensitivity Levels Reference

**Project**: ChiefAIOfficer.com — Single Brain Intelligence Layer
**Last Updated**: 2026-04-07
**Source**: PRD §3 (Permission Model)

---

## Overview

Every record in the Single Brain carries a `sensitivity` metadata field. The query interface enforces access control by filtering records based on the caller's resolved clearance level. This is enforced server-side in the query subworkflow — agents cannot override it.

---

## Sensitivity Levels

### Level 1: `public`

**Who can read**: All agents
**What it covers**: Non-sensitive client information
**Examples**:
- Client name, company, industry
- Deal stage (without notes)
- Service tier
- General engagement status

**When to use**: Information that any agent needs for basic context. No competitive advantage or privacy concern if exposed.

---

### Level 2: `internal`

**Who can read**: All operational agents (Intake, Handoff, Assignment, Preparation, Monitor, Learning, Health Monitor)
**What it covers**: Operational data used in day-to-day engagement management
**Examples**:
- Fathom transcript content
- ClickUp task descriptions and comments
- Slack channel messages
- HUB activity metrics
- Calendar attendance records
- Google Drive session notes
- CAIO session logs
- Deal notes and interaction history

**When to use**: Standard operational data. Contains client-specific details but no strategic assessments or escalation history.

---

### Level 3: `restricted`

**Who can read**: CS Director Agent, AIS Director Agent only
**What it covers**: Sensitive assessments, escalation history, and strategic analysis
**Examples**:
- Escalation history and patterns
- Scope dispute records
- Strategic risk assessments
- CAIO performance evaluations
- Agent prediction records (raw predictions before delta scoring)
- FORM-004 content
- SOW documents

**When to use**: Data that could damage client relationships or internal trust if surfaced inappropriately. Director-level visibility only.

---

### Level 4: `executive`

**Who can read**: World Agent + Chris (CEO) only
**What it covers**: Cross-portfolio intelligence and competitive analysis
**Examples**:
- Cross-portfolio engagement patterns
- Competitive intelligence summaries
- CAIO assignment reasoning
- Portfolio-level risk rankings

**When to use**: Strategic intelligence that spans multiple clients. Only the World Agent (which synthesizes portfolio-level patterns) and the CEO need access.

**Important**: `executive` clearance does NOT include `world_agent` records.

---

### Level 5: `world_agent`

**Who can read**: World Agent + Chris (CEO) only
**What it covers**: World Agent synthesis outputs and cross-agent arbitration
**Examples**:
- World Agent synthesis outputs
- Cross-agent conflict arbitration records
- Portfolio-level predictive models

**When to use**: Reserved exclusively for World Agent outputs. No records are written here during Weeks 1-5. This level exists in the schema to avoid query interface rework later.

**Important**: Only the `world_agent` clearance level can access these records. `executive` clearance explicitly excludes them.

---

## Clearance → Sensitivity Mapping

| Clearance Level | Can See |
|----------------|---------|
| `public` | `[public]` |
| `internal` | `[public, internal]` |
| `restricted` | `[public, internal, restricted]` |
| `executive` | `[public, internal, restricted, executive]` |
| `world_agent` | `[public, internal, restricted, executive, world_agent]` |

---

## Fail-Secure Defaults

| Scenario | Default Behavior |
|----------|-----------------|
| Unrecognized agent name | Clearance defaults to `public` |
| Unrecognized document type in Drive | Sensitivity defaults to `restricted` + alert `#ops-alerts` |
| Record with missing sensitivity field | Query interface excludes record from results + alert |
| Query without agent_name | Query rejected |

---

## Source-to-Sensitivity Mappings

| Source | Default Sensitivity | Exceptions |
|--------|-------------------|------------|
| GHL | `internal` | — |
| Fathom | `internal` | — |
| ClickUp | `internal` | — |
| Slack | `internal` | — |
| Google Drive | Varies by document type | FORM-004 → `restricted`, SOW → `restricted`, all others → `internal`, unrecognized → `restricted` |
| HUB | `internal` | — |
| Google Calendar | `internal` | — |
| Gmail (Week 6) | `internal` | — |

---

*ChiefAIOfficer.com — Single Brain Sensitivity Levels — April 2026 — Confidential*
