# 03-merge — Run 20260525-1727-9b4f

Fan-out N=3 returned. Convergence on SOLUTION dimension (all 3 chose template-first 0005 → 0003/0004 instantiations) is **independently-arrived divergent thinking, not coordination artifact** — the angle names differ ("provenance-archaeology" / "template-first inversion" / "reverse-order authoring") but the architecture matches. Real conflict surfaces on the RECOMMENDATION dimension.

**No `⚠ over-cap` flags** — all 3 sub-agents stayed under 200 words (177 / 192 / 184).

## Merge table (solutions × dimensions)

| Dimension | Sub-agent 1 (provenance-archaeology) | Sub-agent 2 (template-first inversion) | Sub-agent 3 (reverse-order) | Flag |
|---|---|---|---|---|
| **SOLUTION shape** | Write 0005 first as meta-template extracted from ADR-0001; mine Tracker + reports/ + git-log for 0003/0004 | Write 0005 first as reusable template with named placeholder slots; fill 0003/0004 from Tracker, stub-flag missing slots | Write 0005 first as deferral-rationale ADR template; 0003/0004 as thin instantiations delegating to 0005 | **CONSENSUS** (template-first 0005 → 0003/0004) |
| **BLAST RADIUS** | 3 ADRs at exact allowlist paths | 3 ADRs at exact allowlist paths | 3 ADRs at exact allowlist paths | **CONSENSUS** (all match allowlist) |
| **ACCEPTANCE SIGNAL** | `git diff --stat` + grep for Tracker IDs + grep ≥5 sections per file | `git diff --stat` + grep for Tracker IDs + grep for header set | `git diff --stat` + grep for Tracker IDs + grep for header set | **CONSENSUS** (structural + grep for Tracker citation) |
| **TOP RISK #1** | Thin Tracker `notes` → "see Tracker" stubs fail load-bearing bar | Thin Tracker `notes` → visible stubs not fabricated reasoning | 0005 as "pattern ADR" deviates from ADR-0001 case-specific shape | **PARTIAL CONSENSUS** (1+2 same; 3 different) |
| **TOP RISK #2** | ADR-0005 as meta-pattern → 4th primitive needing own Pre-build Gate (recursion) | ADR-0005 "template" blurs "load-bearing rejection" vs "meta-pattern" genres | 0003/0004 under-specified if reasoning pushed into 0005 | **DIVERGENT** (each surfaces different secondary risk) |
| **RECOMMENDATION** | **refuse-fails-criterion-3** (mid-flight policy reconstruction violates decision-free) | **ship-with-caveat** (works IFF stub-flagging accepted as decision-free) | **refuse-fails-criterion-3** (operator-knowledge not derivable from ADR-0001 or Tracker text alone) | **⚠ CONFLICT** (2-of-3 refuse vs 1 ship-with-caveat) |

## Conflict interpretation

The RECOMMENDATION conflict is not really 3 competing designs — it's a **gate-interpretation question**:

- Agents 1 + 3 read criterion 3 strictly: "any operator-knowledge synthesis mid-flight" = decision-required = fail
- Agent 2 reads criterion 3 conditionally: "if stub-flagging is allowed (any slot whose content is not in the Tracker becomes a `flag-for-operator` stub rather than invented rationale), then no mid-flight policy decisions" = pass

All three SOLUTIONs would produce identical-shape ADR files. The divergence is about **what to do when a slot has no source data**:
- Strict (1 + 3): if reasoning is missing, the ADR can't be written without operator input → refuse
- Stub-flagging (2): if reasoning is missing, leave a visible `[FLAG: operator to provide rationale for Fork N]` placeholder → ship and let G4 reviewer fill in

## G2.5 firing decision

Per skill spec gate-format.md: "Fires IFF either: (a) The merge table in `03-merge.md` produced ≥1 `⚠ conflict` row". 1 `⚠ conflict` row exists (RECOMMENDATION) → **G2.5 fires** for operator pick. Skill does NOT synthesize a resolution. Operator chooses between strict refuse and stub-flag-then-ship.

## Auto-detected consensus on SOLUTION + ACCEPTANCE SIGNAL

Even though G2.5 fires, the SOLUTION shape itself is consensus across all 3 agents. G2.5 is about WHICH design to dry-run; here all 3 designs share the same file-shape, differing only in stub-handling policy. The picked option will operationally be the same dry-run with different handling of empty-slot cases.
