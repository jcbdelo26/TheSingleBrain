# V-6 Cross-Tree ACL Probe Build Audit — claudex Round 1 Footnote

**Sibling to**: `v6-cross-tree-acl-probe-build-audit-2026-05-06.json`
**Added**: 2026-05-07
**Source**: claudex Round 1 MEDIUM 2 finding

---

Note (added 2026-05-07 per claudex Round 1 MEDIUM 2):

V-6's scope is narrowed: probes outbound ACL/ownership only on the 6 SB target folders. Does NOT detect inbound shortcuts from doctordaigle@'s tree (DWD scope excludes doctordaigle@gmail.com personal Gmail). Inbound shortcut surface tracked as RQ-7 (Ramona-owned manual verification). V-6 PASS does NOT imply zero inbound shortcuts; only zero outbound cross-tree ACL.

---

## Cross-references

- Alignment doc: `reports/head-of-operations-is-gleaming-globe.md` §Verification V-6 (scope-narrowing note) + §Open Questions RQ-7
- Original audit: `active/verification/v6-cross-tree-acl-probe-build-audit-2026-05-06.json`
