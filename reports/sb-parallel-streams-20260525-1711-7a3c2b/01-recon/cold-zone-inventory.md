# Cold-Zone Inventory: 6 Candidate Workstreams

## Summary

Recon of cold-zone files (committed, non-hot-zone, non-spine) identified **6 solid candidates** with explicit SoT ties and LOW collision risk. All candidates are self-contained ≤10 files and non-speculative (grounded in PLAN.md scope, Tracker entries, ADR follow-ups, or SOP deviations).

---

## Candidates

**1. bundle-spec-v0-authoring**
- **Files**: `docs/SingleBrain_Bundle_Specification.md` (new, ~150 lines)
- **Leverage**: PLAN.md §1–§3 scope + RFC-BS-01/BS-04 charter anchor (weight 9)
- **Scope**: Author Bundle Spec ratifying vocabulary (2 consumer bundles, K2 rule, 3 substrate gaps, 4 RFC stubs per template)
- **Collision**: LOW (new file, zero deny-list overlap)

**2. bundle-operational-prerequisites**
- **Files**: `docs/contracts/bundles-manifest.yaml`, `docs/contracts/bundle-slo-metrics.yaml`, `docs/runbooks/bundle-publish-withdraw.md`, `docs/runbooks/RFC-BS-{01,02,03,04}-rollback.md` (6 new)
- **Leverage**: PLAN.md "Operational prerequisites" table (weight 9) explicitly blocks RFC activation until 4 files exist
- **Scope**: Author prerequisite contract + runbook artifacts; unblock Bundle RFC lifecycle
- **Collision**: LOW (new docs/contracts/ + docs/runbooks/ dirs)

**3. adr-follow-ups-pre-build-substrate**
- **Files**: `docs/adr/000{3,4,5}-*.md` (3+ new)
- **Leverage**: ADR follow-ups from 0001 + 0002 (weight 3); Tracker #22 (non-Meet verbatim adapter, Q3 fail) + Tracker #14 (personal-note substrate gate)
- **Scope**: Author ADRs with load-bearing rejection reasoning for deferred questions per CLAUDE.md Vocabulary
- **Collision**: LOW (new ADR files, non-invasive)

**4. adr-readme-extend-with-index**
- **Files**: `docs/adr/README.md` (modify existing)
- **Leverage**: ADR governance (weight 3); README lacks index table; improves discoverability for 3+ active ADRs
- **Scope**: Add ADR index table (status, decision, follow-ups); ~20 lines
- **Collision**: LOW (modify committed cold-zone file only)

**5. sop-deviation-compensating-controls-audit**
- **Files**: `docs/sop-deviation-controls-audit-2026-05-25.md` (new), optional `scripts/sop-deviation-control-verify.sh` (new)
- **Leverage**: SOP Deviations register (weight 4) + Tracker #17 DSAR audit-log cleanup cites Deviation §C5 (weight 6)
- **Scope**: Audit compensating controls on 3+ active deviations (#1, #3, #7); document health + findings
- **Collision**: LOW (new audit report, reads SOP register only)

**6. scripts-health-and-documentation**
- **Files**: `scripts/README.md` (new), `scripts/stage2-pre-ratification-gate.sh` (RO audit), `scripts/stage2-gate-status-2026-05-25.md` (new)
- **Leverage**: Tracker #4 claudex:review F3 HIGH finding (stage2 gate bypasses topology check) (weight 6); verify dead code post-G-B-Layer-2-v1
- **Scope**: Audit scripts/ directory status; document inventory; verify gate necessity; update root README
- **Collision**: LOW (audit + documentation, no deny-list overlap)

---

**Word count**: 189 | **Status**: On-spec
