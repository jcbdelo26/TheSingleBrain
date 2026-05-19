# Concept Map — Data Engineering as the Bedrock of Agentic Systems

**Slug:** `dataeng-silver-platter`
**Pack:** [`reports/concept-pack-dataeng-silver-platter.md`](concept-pack-dataeng-silver-platter.md) (v2, narrowed; 4 concepts + 2 lenses)
**Sidecar evidence:** [`reports/concept-pack-dataeng-silver-platter-evidence.md`](concept-pack-dataeng-silver-platter-evidence.md)
**Built:** 2026-05-19
**Source:** `C:\Users\ADMIN\Downloads\dataeng.txt` (transcript, ~43 min)
**Lenses dispatched:** 2 (anti-pattern-hunter, gap-finder)
**Status:** active

---

## Hypothesis Status

> **Findings below are HYPOTHESES from a concept-driven map pass. They have not been verified against canonical code by deletion-test, interface analysis, or surrounding context. Stage 4 (`/improve-codebase-architecture <map-path>`) MUST re-explore before treating any of these as candidates.**

Lens 1 returned **5 findings** (skill-sprawl candidates). Lens 2 returned **6 findings** (4 data-dictionary surfaces + 2 decision-tree-gate gaps). **Total: 11 findings across ~13 distinct surfaces.**

---

## Findings By File

| File:Line | Lens | Severity | Confidence | Finding ID | One-line Summary |
|---|---|---|---|---|---|
| `~/.claude/skills/{co-brainstorm,co-plan,co-validate}/SKILL.md` | anti-pattern-hunter | high | high | `co-cluster-shallow-triplet` | Three shallow skills share one seam ("invoke Codex MCP"); fold into deep `co` with mode flag |
| `~/.claude/skills/{concept-ingest,concept-distill,concept-map}/SKILL.md` | anti-pattern-hunter | medium | medium | `concept-pipeline-pass-throughs` | The chain we just built — three pass-throughs around `synthesize-into-codebase`; deletion test argues for folding |
| `~/.claude/skills/{grill-me,grill-with-docs}/SKILL.md` | anti-pattern-hunter | medium | high | `grill-pair-overlap` | Two skills differ only on whether CONTEXT.md is loaded; should be a `--with-docs` flag |
| `~/.claude/skills/{to-issues,to-prd,triage}/SKILL.md` | anti-pattern-hunter | medium | medium | `issue-tracker-cluster-fragmented` | Three skills share one seam (issue-tracker adapter); fold into deep `issues` |
| `claude-mem:* cluster (10 skills)` | anti-pattern-hunter | high | medium | `claude-mem-cluster-wide` | 10-skill namespace with depth-audit candidates; how-it-works is description-as-doc, not a Module |
| `docs/SingleBrain_BigQuery_Schema_Step17.md:82` | gap-finder | medium | high | `dict-conference-ledger-partial` | conference_ledger schema scattered across 4 modules; consolidate to DataDictionary.md §1 |
| `reports/p2-bq-ddl-tables.sql:57` | gap-finder | medium | high | `dict-client-folder-registry-partial` | DDL OPTIONS(description=) is closest to canonical; lives in .sql not docs/, missing format/example/consumer fields |
| `docs/` (Pinecone namespace) | gap-finder | high | high | `dict-pinecone-caio-engagements-absent` | Pinecone caio-engagements has NO field-by-field interface anywhere; 31 scattered references |
| `docs/SingleBrain_DataDictionary.md` (proposed new file) | gap-finder | high | high | `dict-consolidation-proposal` | Propose new module: 3 sections (one per surface), one table per section, columns (field/type/format/example/provenance) |
| `CLAUDE.md` | gap-finder | high | high | `gate-decision-tree-absent-claude-md` | Karpathy principles are code-level; 3-question gate is concept-level — distinct, missing |
| `.claude/skills/sb-closeout/SKILL.md:88` | gap-finder | medium | medium | `gate-sb-closeout-extension-opportunity` | sb-closeout Phase 3 is natural seam to inject Priority-0 "Build-or-defer triage" |

---

## Findings Detail

```yaml
- lens: anti-pattern-hunter
  finding_id: co-cluster-shallow-triplet
  file: "C:/Users/ADMIN/.claude/skills/{co-brainstorm,co-plan,co-validate}/SKILL.md"
  line: directory
  concept_citation: "Skill Sprawl [00:41:00]"
  evidence_anchor: "[00:41:00]"
  severity: high
  confidence: high
  proposed_deepening: "Three skills (co-brainstorm/co-plan/co-validate) share the same seam — 'invoke Codex MCP with a different framing.' Each has a shallow interface (one phrase) over a near-identical implementation. Fold into a single deep module `co` with progressive disclosure on mode (brainstorm | plan | validate); the deletion test shows complexity does not reappear across callers — operator's mental model is 'ask Codex,' not three modules. Adapters per mode live behind one interface."
  counter_evidence: "If `co-plan` actually backgrounds work and the others are foreground-only, the runtime contract differs enough that the deletion test fails — they'd be three adapters at three seams."

- lens: anti-pattern-hunter
  finding_id: concept-pipeline-pass-throughs
  file: "C:/Users/ADMIN/.claude/skills/{concept-ingest,concept-distill,concept-map}/SKILL.md"
  line: directory
  concept_citation: "Skill Sprawl [00:41:19]"
  evidence_anchor: "[00:41:19]"
  severity: medium
  confidence: medium
  proposed_deepening: "concept-ingest/distill/map are explicitly described as 'Stage 1/2/3 of /synthesize-into-codebase' — three shallow modules each forwarding to the parent pipeline. The orchestrator (`synthesize-into-codebase`) is the deep module; the three stage skills are pass-throughs preserved only for re-run re-entry. Deletion test: removing them does not push complexity across callers — it pushes it back into the one orchestrator where it belongs, with stage entry points exposed via argument-hint rather than separate skills. Leverage: smaller top-level skill catalog, less misfire surface."
  counter_evidence: "If operators routinely re-run a single stage against a saved manifest without the orchestrator, the per-stage seam is load-bearing and folding loses re-entry locality."

- lens: anti-pattern-hunter
  finding_id: grill-pair-overlap
  file: "C:/Users/ADMIN/.claude/skills/{grill-me,grill-with-docs}/SKILL.md"
  line: directory
  concept_citation: "Skill Sprawl [00:41:00]"
  evidence_anchor: "[00:41:00]"
  severity: medium
  confidence: high
  proposed_deepening: "grill-me and grill-with-docs differ only in whether CONTEXT.md/ADRs are loaded. That's a config flag, not a new module. Fold into one `grill` skill whose interface accepts a `--with-docs` mode (progressive disclosure on the docs-aware path). Deletion test: drop grill-with-docs and gate behavior on presence of CONTEXT.md + flag — complexity vanishes at the seam, doesn't reappear at callers."
  counter_evidence: "If grill-with-docs actively writes to CONTEXT.md/ADRs (mutating) and grill-me is strictly conversational (read-only), the side-effect class differs enough that two seams may be justified by isolation."

- lens: anti-pattern-hunter
  finding_id: issue-tracker-cluster-fragmented
  file: "C:/Users/ADMIN/.claude/skills/{to-issues,to-prd,triage}/SKILL.md"
  line: directory
  concept_citation: "Skill Sprawl [00:41:19]"
  evidence_anchor: "[00:41:19]"
  severity: medium
  confidence: medium
  proposed_deepening: "Three issue-tracker-facing skills (to-issues, to-prd, triage) all share one seam — the project issue tracker adapter (GitHub or local-markdown, per setup-matt-pocock-skills). Per the build-summary parallel in the source, a single deep `issues` module with progressive disclosure on action (create-prd | break-into-tickets | triage-state-machine) captures the same leverage with one mental model. Deletion test: the per-action logic is still needed, but as compartments inside one skill — locality improves because the tracker-adapter config lives in one place."
  counter_evidence: "If triage is invoked far more often than the other two and benefits from a tighter trigger-vocab, splitting may reduce its misfire rate; folding could dilute that signal."

- lens: anti-pattern-hunter
  finding_id: claude-mem-cluster-wide
  file: "(namespaced skill cluster) claude-mem:{do,make-plan,timeline-report,knowledge-agent,mem-search,smart-explore,learn-codebase,pathfinder,how-it-works,version-bump}"
  line: directory
  concept_citation: "Skill Sprawl [00:40:23]"
  evidence_anchor: "[00:40:23]"
  severity: high
  confidence: medium
  proposed_deepening: "Ten claude-mem:* skills span planning (make-plan), execution (do), search (mem-search, smart-explore), priming (learn-codebase, pathfinder), reporting (timeline-report, knowledge-agent), and self-meta (how-it-works, version-bump). Several pairs are near-duplicates of skills the operator already has at root scope (make-plan vs to-prd/to-issues; do vs superpowers:executing-plans; smart-explore/learn-codebase vs zoom-out). The whole cluster is a candidate for a depth audit: collapse the search/explore/learn trio into one `claude-mem:explore` with mode flags, and demote how-it-works to README content rather than a skill (description-as-doc pattern doesn't earn a Skill slot). Deletion test on `how-it-works` and `version-bump`: removing them surfaces no caller complexity — they're operator-facing notes, not modules."
  counter_evidence: "If each claude-mem:* skill has a distinct hook-driven trigger contract (e.g., mem-search firing only on observation-aware prompts), the cluster is N adapters at N seams, not sprawl."

- lens: gap-finder
  finding_id: dict-conference-ledger-partial
  file: "docs/SingleBrain_BigQuery_Schema_Step17.md"
  line: 82
  concept_citation: "Data Dictionary [00:10:06]"
  evidence_anchor: "[00:10:06]"
  severity: medium
  confidence: high
  proposed_deepening: "The conference_ledger Interface is documented as Shallow per-field (type + nullable + enum-comment) inside one Module (BigQuery_Schema_Step17.md), but the Depth of each field (storage-pattern D2 append-only, recording-file-id discriminator D9, streaming-default bypass D7, ledger-authority-scope rule) is dispersed across at least 4 Modules. The Deletion test applied to BigQuery_Schema_Step17.md fails: deleting it would force re-derivation of field semantics from 4 distinct Modules. Consolidating into a `docs/SingleBrain_DataDictionary.md` per-surface table with columns (field | type | nullable | format | enum values | provenance-decision-id | example) lifts the Interface to a Deep Module — one read replaces a multi-file scavenger hunt."
  counter_evidence: "BigQuery_Schema_Step17.md is self-described as `Schema design v1.0 — 2026-04-14`, which is an acceptable Locality boundary for a single-table schema; argument against consolidation is that scattering decision-rationale across handoffs preserves provenance chain."

- lens: gap-finder
  finding_id: dict-client-folder-registry-partial
  file: "reports/p2-bq-ddl-tables.sql"
  line: 57
  concept_citation: "Data Dictionary [00:10:06]"
  evidence_anchor: "[00:10:06]"
  severity: medium
  confidence: high
  proposed_deepening: "client_folder_registry is the strongest Adapter-shaped Interface in the codebase — DDL-as-dictionary via OPTIONS(description=...). But it lives in a `.sql` Module under reports/, not under docs/, and the field-format/example/consumer-rule fields a Data Dictionary would canonicalize are absent. Move the field table to `docs/SingleBrain_DataDictionary.md` §2, hard-link from p2-bq-ddl-tables.sql, and add columns (format, size, example, written-by-node, read-by-node). Eliminates the Leverage cost of agents re-deriving 'is client_id a domain_key, a GHL ID, or a UUID?' from 3 Modules."
  counter_evidence: "DDL OPTIONS(description) is queryable via INFORMATION_SCHEMA.COLUMNS — a runtime-fetchable canonical surface already exists at the BigQuery edge; an additional .md file risks drift unless generated from the DDL."

- lens: gap-finder
  finding_id: dict-pinecone-caio-engagements-absent
  file: "docs/"
  line: directory
  concept_citation: "Data Dictionary [00:11:22]"
  evidence_anchor: "[00:11:22]"
  severity: high
  confidence: high
  proposed_deepening: "Pinecone caio-engagements is the only one of the 3 load-bearing surfaces with NO field-by-field Interface anywhere. It is also the surface the Charter §1 explicitly flags as 'substrate-pretending' lens-coupled — exactly the case where a Data Dictionary's Locality value is highest: an honest dictionary forces the lens-vs-substrate boundary to be named per field. Propose `docs/SingleBrain_DataDictionary.md` §3 with columns (field | indexed/metadata | type | enum values | provenance: substrate-or-lens | producer workflow | consumer agent). The Deletion test: deleting Section §3 would force re-derivation from MCP server rules + 31 scattered docs, satisfying the Depth criterion for a new Module."
  counter_evidence: "Charter §10.2 amendment explicitly defers a second-vertical Pinecone namespace until a real second-vertical commitment lands — premature canonicalization of the single-vertical fieldset could lock in the lens-coupling the Charter wants to deprecate."

- lens: gap-finder
  finding_id: dict-consolidation-proposal
  file: "docs/SingleBrain_DataDictionary.md (proposed new file)"
  line: directory
  concept_citation: "Data Dictionary [00:11:00]"
  evidence_anchor: "[00:11:00]"
  severity: high
  confidence: high
  proposed_deepening: "Propose `docs/SingleBrain_DataDictionary.md` as a new Module at the Substrate layer. Three sections, one per load-bearing surface: §1 conference_ledger (BQ), §2 client_folder_registry (BQ), §3 Pinecone caio-engagements namespace. Each section is a single table with columns (field | type | format | nullable | enum values | description | example | producer | consumer | provenance-decision-id). The Module's Interface is `read one file, know every field across all 3 surfaces`. The Module's Depth is high because the alternative (current state) is reading 4+ Modules per field. Linkable from Charter §1.1 placement matrix and from CLAUDE.md `Single Brain Operations` pointer block."
  counter_evidence: "Single Brain's authoritative-source pattern is to keep mutable schema state in the latest handoff per CLAUDE.md note 'these mutate on every modification — handoff is the authoritative source, not CLAUDE.md.' A second mutable file risks drift; an alternative is to add a `## Schema state` section to the rolling handoff template instead of a standalone Dictionary."

- lens: gap-finder
  finding_id: gate-decision-tree-absent-claude-md
  file: "CLAUDE.md"
  line: directory
  concept_citation: "Decision-Tree Gate [00:38:46]"
  evidence_anchor: "[00:38:46]"
  severity: high
  confidence: high
  proposed_deepening: "Karpathy principles in CLAUDE.md are a Shallow Module at the code-implementation Interface (do I write this function?). The 3-question gate is a deeper Module at the concept-instantiation Interface (does this question deserve a system?). Propose adding a 4-bullet block to CLAUDE.md `Single Brain Operations` titled 'Pre-build gate' enumerating the 3 questions verbatim and a 4th: 'If all three answer YES → build (skill / table / workflow). If any answer NO → record in DecisionActionTracker as deferred and revisit when a 2nd asker appears.' The gate becomes a queryable Interface invoked before any new skill/table/workflow PR."
  counter_evidence: "The Charter's Section 1 substrate-vs-lens discipline already provides a pre-build filter (lift lens decisions out of substrate). A separate 3-question gate could be redundant if the substrate-vs-lens question is asked rigorously. However: substrate-vs-lens triages where to put a primitive, not whether to build it."

- lens: gap-finder
  finding_id: gate-sb-closeout-extension-opportunity
  file: ".claude/skills/sb-closeout/SKILL.md"
  line: 88
  concept_citation: "Decision-Tree Gate [00:39:30]"
  evidence_anchor: "[00:39:30]"
  severity: medium
  confidence: medium
  proposed_deepening: "sb-closeout is the canonical closeout-discipline Module and the natural Seam to inject the 3-question gate. Extend Phase 3 with a Priority-0 'Build-or-defer triage' that fires before Priorities 1–6: for any candidate next-action that proposes a new skill/table/workflow (not a continuation of existing work), apply the 3 questions and route to DecisionActionTracker if any answer is NO. The Adapter-shape: 3 yes/no booleans + a routing decision. Locality wins because the gate fires at the moment a new artifact is first proposed, not after it is built."
  counter_evidence: "sb-closeout fires at plan-close, which is AFTER artifacts have been built — placing the gate here is too late for the artifact that just closed. The gate belongs earlier (plan-author time). Counter-counter: sb-closeout's recommendation-for-next-action IS the plan-author moment for the next artifact, so the placement is correct for the forward-direction artifact even if backward-direction is too late."
```

---

## Cross-Lens Overlaps

No direct `file:line` overlaps between the two lenses (they target disjoint surfaces: Lens 1 = user-scope skills; Lens 2 = Single Brain project docs/skills/reports). However, one **workflow-surface convergence** worth noting:

- **`/sb-closeout`** appears once in each lens's reasoning:
  - Lens 1 does **not** flag `/sb-closeout` for sprawl (it's a deep skill — 6-priority next-action algorithm, multiple phases, clear seam).
  - Lens 2 **proposes extending** `/sb-closeout` (Phase 3, Priority-0) to host the decision-tree gate.
  - **Signal:** `/sb-closeout` is already the load-bearing decision-discipline module in this codebase; consolidation moves toward it rather than away from it. Stage 5 should consider this when ranking candidates.

---

## Lens-Agent Coverage

| Lens | Findings Count | Exit Criterion Met? | Reason if empty |
|---|---|---|---|
| anti-pattern-hunter | 5 | ✓ | Inventoried 26+ user-scope skill dirs, read frontmatter, grouped by topical similarity, applied deletion test per cluster, ranked top 5 by complexity-removed-per-effort |
| gap-finder (Part A — Data Dictionary) | 4 | ✓ | Surveyed Glob (`*Dictionary*.md` = 0 matches), CLAUDE.md, Charter v0, latest Handoff, BigQuery_Schema_Step17, p2-bq-ddl-tables.sql, Ingestion_Deep_Dive, 43 reports/docs files matching surface names |
| gap-finder (Part B — Decision-Tree Gate) | 2 | ✓ | Grep'd CLAUDE.md, sb-closeout SKILL.md, Charter v0, Decision-Action Tracker — zero matches for "decision tree" / "worth answering more than once" / "should this even" / "3-question gate" |

---

## Summary for Operator

- **11 findings** across **5 user-scope skill clusters** + **3 BQ/Pinecone surfaces** + **2 doc/skill gate locations**
- **0 cross-lens file:line overlaps** (disjoint surfaces)
- **1 workflow-surface convergence**: `/sb-closeout` named in both lens reasonings (deep skill, gate-extension target)
- **0 empty-lens reports**: both lenses found substantive findings; pack v2's "narrow to highest-fit concepts" was justified

**Next:** `/improve-codebase-architecture reports/concept-map-dataeng-silver-platter.md` — Stage 5 will treat these 11 findings as **hypotheses**, run focused Explore against each cited file/cluster, then enter the grilling loop with verified candidates.
