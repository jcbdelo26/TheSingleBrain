# reports/ — Index

Random-word-named plans + specs + audits live here. This index is the **rosetta** — slug → purpose, type, status, supersession. Without it every cold-start session burns 20–50k tokens orienting in `reports/`.

Maintained by [`/sb-closeout`](../.claude/skills/sb-closeout/SKILL.md) — drift surfaced when a `reports/*.md` exists without an INDEX row, or when an INDEX row points to a non-existent file. See [docs/SingleBrain_Handoff_2026_05_14_late_evening_architecture.md §3.1](../docs/SingleBrain_Handoff_2026_05_14_late_evening_architecture.md) for the originating design (C3 candidate).

## Enums

- **type**: `plan` (executable work) · `spec` (machine-readable artifact, payload, or workflow JSON) · `audit` (review-round output, often `-agent-*` suffix) · `handoff-source` (cross-doc bridge artifact) · `feasibility` (path-evaluation pre-spec) · `post-mortem` (failure analysis) · `external-doc` (Claude Code / tooling reference, not Single Brain workstream)
- **status**: `pre-stage` (drafted, not yet reviewed) · `active` (in-review or in-execution loop) · `in-flight` (mid-claudex / co-validate / verification loop) · `shipped` (apply landed; production stable) · `superseded` (replaced; preserved for audit) · `abandoned` (decided-against; preserved for context) · `frozen` (historical record, no further work expected)

## Index

| slug | type | workstream | status | one-line purpose | superseded_by |
|------|------|------------|--------|------------------|---------------|
| i-ll-be-attaching-you-sequential-meerkat | plan | Sentra Harmonization Wave 1+2 | active | Canonical executable plan; §10 Wave 1/2 deliverables; §12.4 G-A live tracker | — |
| verify-and-provide-clarity-jazzy-dolphin | feasibility | Drive Ingestion (Client Fulfillment) | active | Client Fulfillment Shared Drive → Pinecone feasibility (3 paths); deferred per Tracker #18 / Charter §10.2 gate | — |
| verify-and-provide-clarity-jazzy-dolphin-lessons | spec | Drive Ingestion (Client Fulfillment) | active | 6 load-bearing engineering insights surviving any path choice (idempotency, DWD/SA-IAM split, manifest, GC, dual-probe, Charter rule) | — |
| windswept-archive-probes-A-B-D-operator-script-2026-05-22 | spec | Meeting-Recording Automation Alignment | active | Operator-runnable scripts for Probes A (Drive layout), B (BQ ledger SQL via SA-JWT one-shot), D (Gmail filter count); read-only; decision tree maps probe outcomes to Approach 1.5 vs Approach 2 | — |
| windswept-archive-probe-C-findings-2026-05-22 | audit | Meeting-Recording Automation Alignment | active | Probe C empirical findings — PM pipeline live shape matches doc (6 nodes); 5 trigger fires in 4 days (low volume); 13-node error trace was reverted experiment; reframes D19 + de-escalates memo urgency; recommends Approach 1.5 (Recognize + Handshake + Light Reconciliation) | — |
| windswept-archive-alignment-memo-2026-05-22 | audit | Meeting-Recording Automation Alignment | active | Stage-2 alignment memo — PM pipeline (1CiiVHU70LtdM5qf) vs WF-11 co-tenancy finding; 6 new drifts (D13-D18) + 4 Stage-3 candidates + 3-approach recommendation + 4-probe reconciliation script | — |
| windswept-archive-inventory-2026-05-22 | audit | Meeting-Recording Automation Alignment | active | Stage-1 codebase inventory across apps/infrastructure/services buckets; 12 drift signals + 9 open questions for Stage 2 alignment memo; precedes Google-Doc-vs-reality diff | — |
| bundle-specification-v0-lessons | spec | Knowledge Layer | active | Bundle Spec v0 review chain — 43 findings + K2 simplification + Karpathy cut preserved from PLAN.md compression (~900→103 lines); pairs with project-root PLAN.md | — |
| multica-readonly-mission-control-plan | plan | Multica Mission Control | active / PR2b draft | Canonical plan for self-hosted Multica as an automatic Single Brain projection; PR #1 merged and PR #2 draft implements dry-run/fake-adapter operations cards only; no live-write, daemon/local-directory/agent objects, production substrate reads, or substrate writes | — |
| hermes-airweave-multi-user-orchestration-plan-2026-06-07 | plan | Hermes / Airweave Context Sidecar | active | Consolidated source-of-truth sync plan for shared Hermes orchestration, bounded queues/caches/provider budgets, and Airweave non-canonical sidecar reference via opensrc; no production retrieval or connector wiring authorized | — |
| proceed-with-ideal-decision-keen-plum | plan | WF-11 induced-test prep | shipped | 7 spec/skill amendments closing R3 pre-flight drift on Round 5 induced-test spec + sb-eow auto-detect probe; commits 5f14f38 + fff1a27 + 0a1e92c | — |
| a-peer-in-chiefaioffcer-golden-brook | audit | Governance / Peer-Review Reply | pre-stage | Codebase-grounded data-quality audit reply to Ramona's 2026-05-15 contamination-categories question; Tier-1/2/3 substrate mapping + named gap (W2.3 state_transitions deferred) | — |
| head-of-operations-is-gleaming-globe | handoff-source | Drive Blueprint Alignment | active | Ramona Drive-organization blueprint × Single Brain alignment assessment; Layer-2 v1 spec + pre-ratification gate | — |
| memoized-herding-fern | plan | Drive Blueprint Alignment | active | Drive ownership & ingestion alignment under Ramona as Head of Operations | — |
| wave-2-w2-1-jscode-draft | spec | Sentra Wave 2 W2.1 | pre-stage | `action_type` enum jsCode draft; 9-value enum; W2.1a/b/c split; apply gated on G-A clearance | — |
| round5-matched-direct-induced-test | spec | WF-11 Round 5 routing | shipped | Round 5 `matched_direct` induced-test procedure; organic Krez NOT_PASS, repeat humanintheloop induced-test PASS in WF-11 exec `71889` (`routingReason=matched_direct`), temp registry rollback complete; closes G-A criterion 2 | — |
| phase1-cutover-spec-round5-amendment | spec | WF-11 Round 5 routing | active | Round 5 amendment (domain-key canonicalization); customFields.client_id falsification + pivot | — |
| phase1-cutover-spec | spec | WF-11 Phase 1 cutover | shipped | Phase 1 Cutover Payload Spec — WF-11 folder-structure routing (Path Y') — applied 2026-04-30 | — |
| p1-node14-shortcircuit-spec | spec | WF-11 Phase 1 cutover | shipped | P1 — Node 14 IF-short-circuit payload spec; applied 2026-04-28 | — |
| p2-bq-ddl-spec | spec | BigQuery audit-trail Phase 2 | shipped | P2 — BigQuery DDL & VALID_TABLES spec; applied 2026-04-29 via SA-JWT one-shot (exec 22714) | — |
| phase-2-atomic-prespec | spec | BigQuery audit-trail Phase 2 | pre-stage | Phase 2 atomic-change pre-spec (post-monitoring sign-off gate) | — |
| phase1-y-resolved-payload.STALE | spec | WF-11 Track 2 | superseded | Phase 1 Y-resolved payload — explicitly marked STALE 2026-04-29 evening | steady-metadata-carousel (Path Z) |
| steady-metadata-carousel | plan | WF-11 Track 2 | shipped | WF-11 Track 2 Path Z atomic apply (metadata-only routing for non-teams@ meetings) | — |
| glistening-snacking-finch | spec | WF-11 Path Z dedupe | shipped | Path Z duplicate-notification fix (commit 64ae3b2 + 24bf7ac) | — |
| clean-ownership-handoff-piano | plan | WF-11 Track 2 Y-alt | superseded | Y-alt atomic apply (transferOwnership) — never shipped; explicitly marked SUPERSEDED in header | steady-metadata-carousel (Path Z) |
| track2-atomic-apply-spec | spec | WF-11 Track 2 Y-strict | superseded | Y-strict path — never shipped; killed by V0-d probe | steady-metadata-carousel (Path Z) |
| quiet-ownership-lantern | plan | WF-11 Track 2 probe | frozen | V0-Test-Kit workflow one-shot probe for Path Y-alt / Y-strict selection — informed Path Z decision | — |
| provide-clarity-what-s-the-splendid-journal | plan | WF-11 Track 2 Path Y | frozen | Track 2 fix — Node 13 403, Path Y committed; multi-section repository of Track 5 governance + LIA + EOW content | — |
| provide-clarity-what-s-the-splendid-journal-agent-a37c51341ffa9d044 | audit | WF-11 Track 2 Path Y | frozen | Co-validate review — Track 2 Path X vs Path Y decision | — |
| precious-tickling-thimble | plan | WF-11 base | shipped | Google Meet Recording Sync — n8n automation plan (original WF-11 build) | — |
| shimmying-churning-quasar | plan | WF-11 activation | shipped | WF-11 ACTIVATED (2026-04-15) — final activation plan | — |
| shimmying-churning-quasar-agent-a00f1cef19acc3a35 | audit | WF-11 activation | frozen | Code review: Wave 1 Step 19 session + branch merge | — |
| scalable-herding-treehouse | plan | Business Plus upgrade | shipped | Business Plus ingestion simplification + WF-12/WF-11 refactor (2026-04-13 architecture pivot) | — |
| scalable-herding-treehouse-agent-acde90a31fe5b3d1d | audit | Business Plus upgrade | frozen | Task 13.1 plan: fix production `googleApi` credential | — |
| indexed-spinning-steele | plan | BigQuery audit-trail Phase 1 | frozen | Wave 2 Items 6+7: wire BigQuery into WF-11 — Phase 1 COMPLETE; plan FROZEN as historical record | — |
| r3-pre-apply-checklist | spec | Path Z WF-11 ship | shipped | R3 pre-apply checklist for Path Z WF-11 ship | — |
| gate-1-prep-verification | audit | Path D errorWorkflow Stage 1a | shipped | Gate 1 pre-verification report for §31 Path D errorWorkflow-based Error Receiver | — |
| provide-clarity-and-explain-gleaming-bachman | plan | Path D errorWorkflow Stage 1a | shipped | Path D Stage 1a — permanent fix for WF-01 GHL false-critical alert; applied 2026-04-30 18:19–18:25 UTC | — |
| prancy-moseying-summit | plan | WF-12 Calendar watcher | pre-stage | WF-12 Google Calendar Event Watcher — consolidated plan; blocked by same DWD runtime failure as WF-11 (early) | — |
| krez-fire-prep-2026-05-06 | spec | Krez Phase 1 ingest | shipped | Krez Group ingest fire-prep artifact (operator inputs + computed values for 2026-05-06 fire) | — |
| krez-r7-prep-2026-05-07 | spec | Krez Phase 1 ingest | shipped | R7 privacy-compliance-checker pre-fire prep brief | — |
| krez-registry-insert-workflow-v5 | spec | Krez Phase 1 ingest | shipped | Krez-Registry-Insert-OneShot workflow JSON draft v5 | — |
| krez-transcript-summary-ingest-workflow-v5 | spec | Krez Phase 1 ingest | shipped | Krez-Transcript-Summary-Ingest-OneShot workflow JSON draft v5 (Path A template) | — |
| chris-daigle-our-chief-tingly-hopcroft | plan | Krez Phase 1 ingest | shipped | Krez Group in-person meeting transcript ingest plan (v5 pivot from chunked → summary-embed) | — |
| ingest-the-transcript-from-fuzzy-boot | plan | Krez Phase 1 ingest | shipped | Single Brain 2026-04-29 session closeout (ingest-the-transcript-from-fuzzy-boot session) | — |
| registry-bootstrap-outline | spec | Registry bootstrap | superseded | Registry bootstrap script outline — explicitly marked SUPERSEDED 2026-04-29 evening | write-a-skill-that-reflective-puddle |
| write-a-skill-that-reflective-puddle | plan | Registry bootstrap | shipped | Pivot bootstrap to n8n one-shot (reuse OAuth2 + SA-JWT); multi-addendum log of Apr 29 → May 1 evolution | — |
| write-a-skill-that-reflective-puddle-agent-a9994038cc23ba10a | audit | Registry bootstrap | frozen | R3 live-API verification for registry_bootstrap.py | — |
| help-me-brainstorm-how-partitioned-rocket | plan | Folder Structure | active | Folder structure for call recordings — brainstorm + spec; APPROVED post-/simplify cleanup 2026-04-27 | — |
| here-s-a-thread-that-streamed-wreath | plan | Layer-2 + Layer-4 v1 | pre-stage | Surface factual-memory attribution at human decision points; post co-validate Round 3 + code-reviewer topology audit | — |
| metadata-only-consumption-ux | spec | Retrieval UX | pre-stage | Metadata-only consumption UX design spec; build scope post-Phase-C | — |
| boundary-followon-2-runtime-drift-gate-extension | spec | World Model Boundary | pre-stage | Boundary follow-on #2 — runtime drift gate extension (DRAFT outline) | — |
| single-brain-world-model-boundary-assessment | post-mortem | World Model Boundary | shipped | Single Brain × World Models calibration memo (2026-04-28 boundary assessment) | — |
| single-brain-world-model-boundary-register | spec | World Model Boundary | shipped | Single Brain × World Models boundary register (10-row register) | — |
| _transcript_summary_block_world_model | post-mortem | World Model Boundary | shipped | Transcript summary — "Block Laid Off Half Its Company for AI" (boundary-assessment input) | — |
| cosmic-questing-sedgewick | plan | Single Brain Week 1-2 | frozen | Single Brain system week 1-2 implementation via subagent-driven development (archive includes video-to-action + PRD analysis) | — |
| sop-deviation-draft-c2m6-filter-drop | spec | SOP Deviation | shipped | SOP deviation draft — drop C2-M6 only-with-historical-activity filter | — |
| smooth-riding-thunder | plan | Slack permissions | shipped | Get Slack app install permissions from Workspace Owner | — |
| silly-crunching-melody | plan | CEO EOW report | shipped | CEO end-of-week report — Single Brain (original /sb-eow scaffolding) | — |
| create-a-md-file-sprightly-manatee | plan | CEO context doc | shipped | Create CEO context document for Single Brain | — |
| provide-clarity-pm-asked-vast-flurry | plan | PM clarification | shipped | PM asked about teams@ Drive call-artifact routing | — |
| provide-clarity-head-of-logical-mochi | plan | PM clarification | shipped | Ramona "Part 5 Tagging CTA" reply | — |
| provide-clarity-help-me-steady-squid | plan | Admin clarification | shipped | Admin data-handling guide for ChiefAiOfficer | — |
| tranquil-chasing-marshmallow | plan | PM clarification | active | Reply plan — Patricia's clarifications on Call Storage & Access Control Overview (Round 2 follow-up included) | — |
| provide-a-handoff-document-wondrous-papert | handoff-source | /sb-eow tooling | shipped | Session handoff — `/sb-eow` live-volumetrics regen (2026-04-27) | — |
| handoff-for-fresh-claude-session-2026-04-30 | handoff-source | Path D Stage 1a | shipped | Cross-session handoff — Single Brain / Path D Stage 1a | — |
| install-this-skills-and-stateless-cerf | plan | Skill installation | shipped | Install skills + plugins on global `.claude` | — |
| claude-skills-for-larger-mono-repos | external-doc | Claude Code reference | shipped | Understanding Claude Skills discovery in large monorepos | — |
| claude-agent-sdk-vs-cli-system-prompts | external-doc | Claude Code reference | shipped | Claude Agent SDK vs Claude CLI: system prompts + output consistency | — |
| claude-in-chrome-v-chrome-devtools-mcp | external-doc | Claude Code reference | shipped | Comprehensive browser automation MCP comparison report | — |
| claude-usage-and-rate-limits | external-doc | Claude Code reference | shipped | Claude Code: usage, rate limits & extra usage | — |
| claude-agent-memory | external-doc | Claude Code reference | shipped | Claude Code: agent memory frontmatter | — |
| claude-global-vs-project-settings | external-doc | Claude Code reference | shipped | Claude Code: global vs project-level features | — |
| claude-agent-command-skill | external-doc | Claude Code reference | shipped | Agents vs commands vs skills — when to use what | — |
| claude-advanced-tool-use | external-doc | Claude Code reference | shipped | Claude advanced tool-use patterns | — |
| greedy-knitting-lynx | external-doc | Tooling assessment | shipped | Assessment: `thedotmack/claude-mem` vs. Single Brain development workspace | — |
| llm-day-to-day-degradation | external-doc | LLM behavior | shipped | LLM day-to-day degradation: myth vs reality | — |
| troubleshoot-my-gpt-5-5-codex-majestic-allen | external-doc | Codex troubleshooting | shipped | Troubleshoot: gpt-5.5 in Codex (Antigravity extension) | — |
| create-a-skill-chain-kind-horizon | plan | Concept-Synthesis Chain | shipped | v2 design + co-validate disposition for /synthesize-into-codebase chain (4 composable skills + orchestrator); user-scope skills now live | — |
| create-a-skill-chain-kind-horizon-addendum-user-scope | spec | Concept-Synthesis Chain | shipped | User-scope relocation + context-discipline overlay (D2+D3-guard + S2 per-project config); extends create-a-skill-chain-kind-horizon | — |
| concept-pack-dataeng-silver-platter | spec | Concept-Synthesis Chain | active | Concept Pack v2 from dataeng.txt — narrowed to 4 highest-fit concepts (Skill Sprawl, Data Dictionary, Decision-Tree Gate, Four-Axis Audit) + 2 lenses (anti-pattern-hunter + broadened gap-finder); operator-promoted to active via direct /concept-map invocation | — |
| concept-map-dataeng-silver-platter | spec | Concept-Synthesis Chain | active | Stage 3 hypotheses from dataeng.txt — 11 findings across 5 user-scope skill clusters (skill-sprawl) + 4 data-dictionary gaps + 2 decision-tree-gate gaps; next: /improve-codebase-architecture for Stage 5 verification | — |
| brisk-clover-fjord | plan | Verbatim-Substrate-Pivot Wave A Apply | shipped 2026-05-29 | Apply-plan #1 of 4 — BQ DDL apply for `conference_transcripts_quarantine` + `conference_doc_reachability_audit`; SA-JWT one-shot workflow `DwQR9QtzA8ILP4PH`; preflight PASS `active/verification/preflight-receipts-brisk-clover-fjord-2026-05-29-084741.json`; real apply PASS `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`; jobs `job_2IcL_0U9aNYvSMroS0IY6EduZp2l` + `job_0NSZHyXUaokoNh83OUNkDpOGyCFQ`; both tables HTTP 200, schema match, partition/cluster match, `numRows=0`; A4 still requires its own fire-prep + populate-pass + KI-15 gates | — |
| apply-plan-verbatim-pivot-wave-a | plan | Verbatim-Substrate-Pivot Wave A Apply | pre-stage | Cross-slice governance + three-tier prerequisite gate stack (H1 C6 spec / H2 counsel ack / S1 `/batch` Phase 2 OK) + 6 apply-slice rows (A1–A6) for Wave A; sibling/parent of brisk-clover-fjord; authored interactively per Night3 line 105 + ADR-0006 §Decision 1; Tier-1 H2 flipped ✅ at commit `624168d` (2026-05-26 counsel State A archival sequence d640407 → 2a463d4 → 624168d) | — |
| radiant-meadow-bison | plan | Verbatim-Substrate-Pivot Wave A Apply | ✅ shipped 2026-05-27 | Apply-plan #2 of 4 — BQ DDL apply for `conference_transcripts` (main verbatim store, partitioned + clustered) + `pinecone_query_audit` (R7 P13 analyzer-read log) + `dsar_outbox` (U8b DSAR cascade per Codex PR-2 HIGH #4); SA-JWT one-shot pattern; FIRED clean (3 jobs, location US, numRows=0, field counts 24/15/14); receipt `active/verification/radiant-meadow-bison-apply-result-2026-05-27.json` | — |
| lustrous-cascade-otter | plan | Verbatim-Substrate-Pivot Wave A Apply | shipped 2026-05-28; targeted-smoke green | Apply-plan #3 of 4 — WF-11 X0-X7 verbatim ingest amendment splice into LIVE production workflow (Drive files.get → parse two-zone Doc → tokenize → BQ MERGE → OpenAI embed → Pinecone upsert → X7 reconciliation); live apply `operationsApplied=18`; targeted post-apply smoke GREEN at `active/verification/lustrous-cascade-otter-post-apply-smoke-2026-05-28-234156.json`; organic production-meeting proof still observational, not the A3 runtime blocker | — |
| velvet-harbor-falcon | plan | Verbatim-Substrate-Pivot Wave A Apply | A4-L1 final inactive build PASS / A4-L2 BLOCKED_PRE_FIRE / A4-L3+ NO-GO | Apply-plan #4 of 4 — WF-Verbatim-Backfill workflow BUILD per U9; S1/Round5/A1/A2/A3 satisfied, A4 Bucket-B discovery closed, 2026-05-31 targeted Pinecone query-reconciliation reproof passed, 2026-06-04 historical `client_slug` Path A runtime proof PASS as a zero-write no-op, bounded A4 fire-prep validation PASS, and A4-L1 final inactive workflow build PASS at `active/verification/a4-l1-final-workflow-build-2026-06-04.json`; final inactive workflow is `PUwt5g6Vu1O1lWKS` / `wf-verbatim-backfill-2026-06-04`; A4-L2 was authorized but stopped pre-fire at `active/verification/synthetic-fires-velvet-harbor-falcon-2026-06-04.json` because the final graph lacks the clone no-write harness and no auxiliary cleanup helper was authorized; next boundary is A4-L2a inactive final harness hardening | — |
| client-slug-populate-pass-historical-k2-spec | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | Path A runtime proof PASS / write not authorized | C11 standalone historical-summary `client_slug` populate-pass contract: ledger-promoted Meet scope, `client_scope_assignments` as authorization source, `hermes_authorization.client_slug` as Hermes grant surface, explicit populate/skip buckets, and no inferred slug source; 2026-06-04 runtime proof proved 36 ledger refs / 18 conferences, 33 returned vectors missing `client_slug`, all classified `skip_no_assignment` because CSA is empty, K2 fixture replay PASS, and zero Pinecone writes; no write-authorized populate-pass receipt exists | — |
| single-brain-hermes-shortest-path-2026-05-29 | plan | Verbatim-Substrate-Pivot Wave A Apply / Hermes | active / planning-only | Shortest path for today's Single Brain + Hermes prep: lock SoT, resolve A1 proof, move A4 from prep-only to fire-ready, define populate-pass runtime evidence, and keep Hermes to Phase 0 docs/fixtures/helper/launch-ledger until Phase 1 gates are green | — |
| ralphy-single-brain-hermes-loop-tasks-2026-05-29 | plan | Verbatim-Substrate-Pivot Wave A Apply / Hermes | active / Ralphy PRD | Structured dry-run/no-commit Ralphy task list derived from `single-brain-hermes-shortest-path-2026-05-29`; docs-only tasks for A1 proof packet, A4 clone-only prep, populate-pass runtime criteria, and Hermes Phase 0 handoff packet; no live SB/HITL Ops execution | — |
| a1-apply-proof-decision-packet-2026-05-29 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | satisfied / historical decision packet | Docs-only A1 proof decision packet that defined the two accepted proof paths; satisfied by real A1 apply receipt `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`; remains useful as historical gate rationale and stop-line evidence for why A4/Hermes production could not proceed before A1 proof | — |
| a4-clone-only-prep-checklist-2026-05-29 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | active / live fire NO-GO | A4 clone-prep checklist and current forward-development anchor: R3 validateOnly, inactive clone patching, bounded synthetic fires, no-write synthetic green, cleanup, A4 temporary preflight, targeted Pinecone query-reconciliation reproof, KI-15 ADR closure, Path A populate-pass runtime proof, and 2026-06-04 fire-prep validation PASS are recorded; current next move is docs-only/read-only A4 live fire/apply packet work followed by separate A4-L1 operator authorization | — |
| a4-fire-prep-validation-boundary-2026-06-04 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | executed / PASS / live fire not authorized | Bounded A4 fire-prep validation packet after Path A zero-write populate-pass proof: authorized and executed on 2026-06-04; temporary helper `g3v4h5DYPkal86K6` ended inactive with zero saved executions; receipt `active/verification/a4-fire-prep-validation-2026-06-04.json` passed n8n/BQ/Pinecone/Drive/OpenAI/static predicate probes; excludes live A4 apply, final workflow creation/activation, cron, real conference ingest, production Pinecone backfill, Hermes retrieval, and populate-pass writes | — |
| safe-remaining-boundaries-standing-approval-2026-06-04 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | active / safe docs-readonly approved | Standing approval from Josh to proceed with safe remaining docs-only/read-only boundary work and loop back for explicit operator authorization before n8n mutation, A4-L1/L2/L3/L4, BigQuery DML/DDL, Pinecone writes, Hermes Phase 1, Drive/Slack mutation, or production scans | — |
| a4-live-fire-apply-decision-packet-2026-06-04 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | A4-L1 PASS / A4-L2 BLOCKED_PRE_FIRE | Decision packet splitting A4 live fire/apply into A4-L1 final workflow build/inactive validation, A4-L2 synthetic runtime gate, A4-L3 one real single-conference verification fire, and A4-L4 cron enablement; A4-L1 was explicitly authorized and completed at `active/verification/a4-l1-final-workflow-build-2026-06-04.json`; A4-L2 was authorized but stopped pre-fire at `active/verification/synthetic-fires-velvet-harbor-falcon-2026-06-04.json`; next authorization is A4-L2a inactive final harness hardening only | — |
| a4-l1-authorization-readiness-2026-06-04 | audit | Verbatim-Substrate-Pivot Wave A Apply / Hermes | ready for operator authorization / no execution authorized | Final docs/read-only gate report for A4-L1: receipt `active/verification/a4-l1-authorization-readiness-2026-06-04.json` records local SoT gates, receipt existence/parsing, n8n workflow collision refresh across 132 workflows, scaffold/clone/helper inactive states, WF-11 X0-X7 presence, remaining blockers, and exact A4-L1 authorization text | — |
| client-slug-populate-pass-runtime-receipt-criteria-2026-05-29 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | Path A runtime proof PASS / write not authorized | Runtime receipt criteria for historical `client_slug` populate-pass: ledger-promoted corpus, `client_scope_assignments` authority, `hermes_authorization.client_slug` normalization, explicit skip buckets, K2 verification; 2026-06-04 no-write preview satisfied C13 and Path A runtime receipt passed as zero-write no-op, but no Pinecone metadata write is authorized without separate operator scope | — |
| client-scope-assignments-historical-disposition-packet-2026-06-04 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | Path A runtime proof PASS / A4 fire-prep auth required | Decision packet for the boundary after 2026-06-04 no-write preview PASS: Josh selected no-assignment/no-op disposition and the bounded runtime proof emitted `active/verification/client-slug-populate-pass-runtime-2026-06-04.json`; records seed manifest requirements and future DML/Pinecone/A4 stop lines; no DML/Pinecone/A4/Hermes execution authorized by the packet | — |
| remaining-boundaries-authorization-wrapup-2026-06-04 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | Path A runtime proof PASS / A4 fire-prep validation PASS / safe docs-readonly approved | Consolidates remaining A4/Hermes historical `client_slug` boundaries into one sequenced control goal: Path A no-assignment/no-op runtime proof passed, A4 fire-prep validation passed, and safe docs/read-only boundary work is approved; next execution boundary is explicit A4-L1 operator authorization, not automatic fire | — |
| hermes-phase0-hitl-ops-task-packet-2026-05-29 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | active / Phase 0 consumption packet | Single Brain-side HITL Ops consumption packet for Phase 0 docs/fixtures/helper/launch-ledger planning; includes read-only analyzer, `pinecone_k2_client`, U11b fixture, consent/identity, producer, and Phase 1 NO-GO boundaries; does not execute HITL Ops tasks | — |
| u16-client-scope-assignments-production-review-packet-2026-06-03 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | applied 2026-06-03 | Review packet for the U16 `client_scope_assignments` production DDL candidate; applied under explicit operator authorization via helper `exZzbIkLGuYLh6Yl`, execution `98422`, BQ job `job_8WL4a2tmlJTX_zQMD5eUuI0H-WJs`; receipt `active/verification/u16-client-scope-assignments-apply-result-2026-06-03.json`; no DML/Pinecone/Hermes/A4/populate-pass write authorized | — |
| hermes-authorization-placement-schema-review-packet-2026-06-03 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | decision confirmed / apply blocked | Review-only packet for the next blocker after U16: `hermes_authorization` is confirmed as caller-to-client only in `high-bee-492616-f4.single_brain_audit`, conference visibility grants move to `hermes_conference_visibility`, Josh owns schema/migration decisions, IAM/retention boundaries are recorded; no DDL/DML/grant seeding/Pinecone/A4/Hermes/populate-pass write authorized | — |
| hermes-authorization-ddl-apply-packet-2026-06-03 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | applied 2026-06-03 | Bounded DDL review/apply packet for the confirmed Hermes split; applied under explicit operator authorization via helper `gt6JsfTFrZIofn3s`, execution `99614`, BQ jobs `job_6TdD7Ltv36aOjr8ELqbsXJPpbRv7` (`hermes_authorization`) and `job_2FOmyizkgqcmIJKvube7lxmeD7Wx` (`hermes_conference_visibility`); receipt `active/verification/hermes-authorization-ddl-apply-result-2026-06-03.json`; both tables live/empty with matching schema/partition/clustering; no DML/grant seeding/view DDL/resolver DDL/Pinecone/A4/Hermes/populate-pass write authorized | — |
| hermes-conference-ledger-view-migration-packet-2026-06-03 | spec | Verbatim-Substrate-Pivot Wave A Apply / Hermes | view DDL applied 2026-06-04 / Hermes Phase 1 NO-GO | Hermes read-surface migration packet for `vw_conference_ledger_hermes`; R1 helper `KCltRjdflSnbXY8Z` executions `99799`/`99806` proved live `conference_ledger.deleted_at` is absent, ADR-0011 resolves ledger-side tombstone/demotion as latest-ledger-row selection plus `processing_status='promoted'`, R2 receipt `active/verification/hermes-conference-ledger-view-r2-security-review-2026-06-03.json` passed security-boundary review, R3 helper `9wRKEQ1iJGZgoCjy` execution `100141` passed exact view DDL dry-run, production apply helper `LnKCjfcraLV1dHQY` execution `100464` applied job `job_pFoFcEv6NXYUBLnmNMYcRctzyUFM`, receipt `active/verification/hermes-conference-ledger-view-apply-result-2026-06-04.json`; view exists with 13 fields and row_count `0`; no DML/grants/resolver DDL/Pinecone/A4/Hermes/populate-pass write authorized | — |
| a3-splice-point-drift-codex-disambiguation-package | handoff-source | Verbatim-Substrate-Pivot Wave A Apply | decision-applied | Codex /co-validate routing package (cross-doc bridge between A3 v1 + receipts + ADR-0006) — A3 (lustrous-cascade-otter) splice-point drift discovered by `sb-preflight-receipts` 2026-05-26T09:24Z; C2 post-route convergence selected 2026-05-27; A3/U7/parent plan amended; receipt/clone/live-apply/targeted-smoke chain closed by 2026-05-28 receipts; 12th in-session ADR-0006 asker; Tracker row #26 | — |
| we-want-to-plan-modular-lollipop | plan | Verbatim-Substrate-Pivot | active | Canonical verbatim-substrate-pivot plan: BQ-owned verbatim, Pinecone cache, K2 authz, U7/U8/U9/U10/U14/U16/U17/U18 work units; apply pending Wave A gates | — |
| conference-transcripts-bq-pinecone-schema | spec | Verbatim-Substrate-Pivot PR-2 | pre-stage | U8a substrate schema spec for `conference_transcripts` BQ canonical store plus Pinecone transcript projection; draft pending PR-2 review | — |
| pinecone-k2-client-contract | spec | Verbatim-Substrate-Pivot PR-2 | pre-stage | U8b K2 client contract: Pinecone reads must gate on `client_slug` via substrate authz and emit audit rows | — |
| hermes-citation-surface-migration-spec | spec | Verbatim-Substrate-Pivot PR-2 | pre-stage | U10 cross-repo Hermes citation migration contract from Drive-backed IDs to substrate chunk IDs and resolver tombstones | — |
| client-scope-assignments-substrate-primitive | spec | Verbatim-Substrate-Pivot PR-2 | pre-stage | U16 substrate primitive spec for canonical conference-to-client authz mapping; source of `client_slug` truth | — |
| wf11-verbatim-ingest-amendment-spec | spec | Verbatim-Substrate-Pivot Wave A Apply | applied via A3 2026-05-28 | U7 WF-11 X0-X7 forward-ingest amendment spec; source-context X0 plus C2 post-route convergence fan-outs from `Node 13a - Mark Processed (matched)` and `Node 14b - Mark Processed (metadata-only)`; live apply and targeted post-apply smoke green | — |
| wf-verbatim-backfill-workflow-spec | spec | Verbatim-Substrate-Pivot Wave A Apply | pre-stage | U9 WF-Verbatim-Backfill workflow spec with single/batch/reclaim_historical modes; no n8n build yet | — |
| loop-candidates | spec | sb-autonomous-loop / Verbatim Pivot | active | Candidate registry for autonomous-loop slices C1-C11; tracks acceptance signals and denies hardcoded unsafe paths | — |
| counsel-signoff-package-verbatim-substrate-pivot-2026-05-24 | spec | Verbatim-Substrate-Pivot Counsel Gate | shipped | Counsel sign-off package for verbatim substrate pivot; superseded in outcome by SOP Deviation #11 + ADR-0007 counsel State A approval | — |
| g-b-layer-2-v1-unblock-procedure-2026-05-24 | spec | G-B Layer-2 v1 | shipped | Procedure that cleared G-B Layer-2 v1 blocker via SA-JWT one-shot receipts; result lives in `active/verification/g-b-layer-2-v1-apply-result-2026-05-24.json` | — |
| round5-induced-test-operator-runbook | spec | WF-11 Round 5 routing | active | Operator-only runbook for creating a `matched_direct` Google Meet fixture; still relevant to Round 5 / A3 induced-test gates | — |
| u14-pinecone-key-rotation-procedure-2026-05-24 | spec | Pinecone U14 Key Rotation | shipped | Builder-tier Pinecone key rotation procedure, amended for 3-key scope and MCP diagnostic; U14 write-side rotation completed separately | — |
| u14-leaked-key-revoke-validation-2026-05-25 | audit | Pinecone U14 Key Rotation | active | Codex validation brief for revoking leaked Pinecone API key; orphan key deletion remains manual ProjectEditor web-console work | — |
| plan-how-we-can-flickering-scone | plan | Hooks / ADR-0008 | frozen | Deferral plan for Single Brain hook re-enablement; preserves 1-hook MVP spec in §7 but ADR-0008 keeps project hookless until unblock trigger | — |
| adopt-and-copy-this-tranquil-haven | plan | Skill adoption | superseded | Early plan to adopt parallel-streams/autonomous-loop into Single Brain; superseded by later sb-skill dispatch and Codex adapter work | — |
| snazzy-seeking-cat | plan | Skill adoption | pre-stage | Copy-first substrate translation plan for skill adoption after Codex/self-review rejected over-engineering | — |
| sb-parallel-streams-2026-05-25-u14-write-and-commit-queue | handoff-source | sb-parallel-streams | frozen | Parallel-streams run brief for U14 Pinecone credential swap plus commit queue hot-zone scan | — |
| sb-parallel-streams-2026-05-25-eod-pickup | handoff-source | sb-parallel-streams | frozen | EOD generative-mode pickup run brief after sb-skills first-dispatch handoff | — |
| sb-parallel-streams-2026-05-25-night3-postcloseout-defensive | handoff-source | sb-parallel-streams | frozen | Defensive-mode run brief after operator-confirmed no concurrent session; priority surface scan | — |
| tracker-overdue-bulk-extension-patch | spec | DecisionActionTracker Hygiene | superseded | Draft patch for overdue Tracker review dates; superseded by 2026-05-26 bulk-bump recorded in Tracker footer | — |
| sop-deviation-11-draft-induced-test-registry-mutation | spec | SOP Deviation | superseded | Draft SOP Deviation #11 text from induced-test registry mutation path; superseded by canonical Deviation #11 counsel-signoff entry | — |
| concept-pack-dataeng-silver-platter-evidence | audit | Concept-Synthesis Chain | frozen | Raw transcript evidence backing `concept-pack-dataeng-silver-platter`; evidence file for concept extraction auditability | — |
| we-want-to-plan-modular-lollipop-agent-a4273be3e794056f1 | audit | Verbatim-Substrate-Pivot U14 | frozen | Cost/operational ROI lens for Pinecone Builder vs Standard tier decision feeding U14 | — |
| we-want-to-plan-modular-lollipop-agent-ac9d956ccf858b3c2 | audit | Verbatim-Substrate-Pivot U9 | frozen | Promotion-path mechanics lens for historical-reclaim/backfill mechanism feeding U9 | — |
| _tmp_inventory_apps | audit | Meeting-Recording Automation Alignment | frozen | Temporary apps inventory generated during 2026-05-22 windswept-archive scan; retained as audit substrate | — |
| _tmp_inventory_infrastructure | audit | Meeting-Recording Automation Alignment | frozen | Temporary infrastructure inventory generated during 2026-05-22 windswept-archive scan; recovered from agent report | — |
| _tmp_inventory_services | audit | Meeting-Recording Automation Alignment | frozen | Temporary services inventory generated during 2026-05-22 windswept-archive scan across n8n/BQ/Pinecone/Drive/docs | — |

## Auxiliary indexes

The primary table above covers `reports/*.md` slugs. Two adjacent surfaces also need INDEX-level discoverability but have different shapes — they live in their own sub-indexes below to keep the primary table's drift-check (`ls reports/*.md`) clean. Schema extension landed 2026-05-25 night per ADR-0006 §Decision 2 (5th asker of the registry-vs-target drift class — INDEX schema violation refused; schema extended honestly).

### Verification fixtures (`active/verification/fixtures/*.json`)

Machine-readable fixtures consumed by `sb-autonomous-loop` acceptance signals (per ADR-0002 Path α substrate-truth shape). Not `reports/*.md`; not `plan`/`spec` in the type enum; their discoverability anchor is the loop-candidate registry, not this INDEX — but indexing them here lets cold-start sessions trace registry signals to actual files without a separate hunt.

| path | consumed_by | one-line purpose | landed_commit |
|------|-------------|------------------|---------------|
| `active/verification/fixtures/verbatim-pivot-seed.json` | `reports/loop-candidates.md` C5/U11a acceptance signal | Verbatim pivot seed fixture — `conference_transcripts_chunks[]` with `text` inline per ADR-0002 Path α; 6 substrate-truth assertions enforced by C5 signal | `9000c4b` (2026-05-24) |

### Autonomous-loop run-briefs (`reports/autonomous-loops/<run-id>/`)

Each `sb-autonomous-loop` run emits a 9-file directory under `reports/autonomous-loops/<run-id>/` (00-discovery → 06-rollout + 02-fanout/{1,2,3}.md). These aren't `reports/*.md` slugs, but they're co-located under `reports/` and are referenced from handoffs as the canonical run-brief artifact. Indexing them gives cold-start sessions a chronological ledger of executed loops.

| run-id | candidate | one-line outcome | landed_commit |
|--------|-----------|------------------|---------------|
| `20260525-2050-4952` | C5 / U11a | C5 acceptance signal corrected to ADR-0002 Path α substrate-truth shape; Tracker #25 captured registry-vs-target drift discipline (promoted to ADR-0006) | `813ec16` (2026-05-25) |
| `20260529-0142-296a7` | C11 | A4/Hermes historical `client_slug` populate-pass spec + K2 contract fixtures approved (`G4=approve`) and rolled out (`reports/client-slug-populate-pass-historical-k2-spec.md` + `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json`); feeds Tracker #28 | pending-commit (2026-05-29) |

> Older run-briefs (pre-2026-05-25) exist in `reports/autonomous-loops/` but are not back-filled here. Forward-fill convention: register at run closeout per `/sb-closeout` Phase 4.

## Drift detection

`/sb-closeout` runs this check on Phase 2 (Sync):

```
ls reports/*.md | <slugs>
INDEX.md row count            → 121 top-level `reports/*.md` (refreshed 2026-06-02 Supermemory/OpenAI Agents handoff ingestion)
Orphans (file ∉ INDEX)        → 0 (aux-index run-brief `20260529-0142-296a7` registered 2026-05-30; Multica report registered 2026-06-01; no report file added for Supermemory setup)
Stale rows (INDEX row ∉ file) → 0
```

If either drift count is non-zero, the closeout's Phase 4 (Report) surfaces the diff as a confirmation block.

**Auxiliary indexes** (added 2026-05-25 per ADR-0006 §Decision 2) are checked separately:

```
ls active/verification/fixtures/*.json     → compare to "Verification fixtures" sub-table
ls -d reports/autonomous-loops/*/          → compare to "Autonomous-loop run-briefs" sub-table
```

Aux-index drift surfaces the same way (Phase 4 confirmation block). The main `reports/*.md` drift-check above intentionally excludes `reports/autonomous-loops/**` because those directories' `.md` files are loop-run-brief artifacts, not slug-named plans.

## Conventions

- **Random-word filenames** (e.g., `jazzy-dolphin`, `sequential-meerkat`) are collision-free for operators and memorable across sessions. Don't rename — update this index instead.
- **`-agent-*` suffix** (e.g., `shimmying-churning-quasar-agent-a00f1cef19acc3a35`) indicates a subagent-spawn artifact, structurally an `audit` round-output. Always classified `type: audit`.
- **`.STALE` filename infix** (e.g., `phase1-y-resolved-payload.STALE.md`) is an explicit superseded-marker; preserved for audit trail. Always classified `status: superseded`.
- **`provide-clarity-*` prefix** is the canonical pattern for stakeholder-reply plans (PMs, ops, admin). Always classified `type: plan` unless the body is purely audit content.
- **`krez-*` prefix** identifies Krez Phase 1 ingest workstream artifacts (2026-05-06–07 fire).

## Maintenance

When authoring a new `reports/*.md`:

1. Add a row to this index in the same commit (or the next `/sb-closeout` invocation will surface it as an orphan).
2. Pick the closest matching enum value. If none fit, add a new enum and document it under "Enums" above.
3. For supersession, never delete the old row — set its `superseded_by` cell and keep the `status: superseded` row in place for audit-trail readability.
