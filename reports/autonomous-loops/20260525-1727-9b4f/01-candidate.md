# 01-candidate — Run 20260525-1727-9b4f

**G1 outcome**: Operator chose **Variant B (3 ADRs only — recommended)** from the 4-option G1 surface.

**Chosen candidate full entry**:

| Field | Value |
|---|---|
| **target** | adr-follow-ups-pre-build-substrate |
| **scope** | Author 3 ADRs documenting load-bearing rejection-and-deferral reasoning for past-due Tracker rows (#22 + #14) and codifying the general Pre-build Gate deferral-rationale pattern |
| **file-allowlist** | `docs/adr/0003-non-meet-verbatim-substrate-adapter.md` (new), `docs/adr/0004-individual-outward-substrate-expansion.md` (new), `docs/adr/0005-pre-build-gate-deferral-rationale.md` (new) |
| **acceptance-signal** | Structural: `git diff --stat` shows exactly 3 new files in `docs/adr/`, nothing else; each file has `# ADR-NNNN:` header + `**Date:**` + `**Status:**` + `## Context` + `## Decision` + `## Reasoning (load-bearing)` sections (per ADR-0001 baseline); 0003 cites Tracker row id `non-meet-verbatim-substrate-adapter-class-deferred`; 0004 cites `individual-outward-substrate-expansion`. Commands: `git diff --stat origin/feature/wf-11-meet-recording-sync...HEAD -- docs/adr/`; `grep -c "^## " docs/adr/0003*.md && grep -c "^## " docs/adr/0004*.md && grep -c "^## " docs/adr/0005*.md`; `grep -l "non-meet-verbatim-substrate-adapter-class-deferred" docs/adr/0003*.md && grep -l "individual-outward-substrate-expansion" docs/adr/0004*.md`. |
| **criterion-1 verdict** | ✅ PASS — 3 new ADR files; ADR directory exists; NEW IDs 0003/0004/0005 verified non-existent per HR-008 spot-check |
| **criterion-2 verdict** | ✅ PASS — concrete acceptance signal above |
| **criterion-3 verdict** | ⚠ BORDERLINE — ADR *format* is mechanical given ADR-0001 baseline, but *reasoning content* requires operator-knowledge of why Tracker rows deferred. Mitigation: each sub-agent's prompt explicitly cites this borderline-ness and asks them to flag `refuse-fails-criterion-3` if their angle reveals an unavoidable policy-call midway. |
| **criterion-4 verdict** | ✅ PASS — operator-gated at G1 (done) + G2.5 (conditional) + G4 (rollout). No mid-flight policy calls. |
| **upstream source** | `reports/sb-parallel-streams-2026-05-25-u14-write-and-commit-queue.md` rank-1 stream |
| **scope delta vs upstream** | Removed Tracker `unblock_trigger` field edits (criterion-1 fail); those become a G4 ADR-draft surface for post-rollout operator action |
| **fanout-n** | 3 (default; no `--fanout-n` arg) |
| **gate-on-converge** | unset (G2.5 fires only on merge-conflict) |

**Note**: The 3 ADRs are NOT independent — 0005 (general Pre-build Gate deferral-rationale pattern) provides the template that 0003 + 0004 instantiate. Sub-agents should consider whether to author 0005 first (template) or 0003/0004 first (concrete cases that the template emerges from).
