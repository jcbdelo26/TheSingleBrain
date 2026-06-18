# A1 Apply-Proof Decision Packet - 2026-05-29

**Status:** SATISFIED by real A1 apply on 2026-05-29; receipt `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`.

**Scope:** Docs-only decision packet for A1 `brisk-clover-fjord`, the Wave A BigQuery DDL slice that creates:

- `high-bee-492616-f4.single_brain_audit.conference_transcripts_quarantine`
- `high-bee-492616-f4.single_brain_audit.conference_doc_reachability_audit`

This packet did not itself authorize live n8n, BigQuery, Pinecone, Slack, Drive, or Hermes execution. The later real A1 apply was separately authorized in chat and remained scoped to the two A1 BigQuery tables only.

## Post-Decision Result

The equivalent live BigQuery proof ran first and failed cleanly with both target tables returning 404:

- `active/verification/brisk-clover-fjord-a1-equivalent-bq-proof-2026-05-29-071134.json`

The operator then authorized the real A1 apply path. Result:

- Preflight PASS: `active/verification/preflight-receipts-brisk-clover-fjord-2026-05-29-084741.json`
- Real apply PASS: `active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`
- n8n workflow: `DwQR9QtzA8ILP4PH`, apply exec `78041`
- BigQuery jobs: `job_2IcL_0U9aNYvSMroS0IY6EduZp2l` and `job_0NSZHyXUaokoNh83OUNkDpOGyCFQ`
- Final A1 state: SHIPPED

A4 is no longer blocked on A1. A4, historical `client_slug` populate-pass writes, and Hermes Phase 1 production remain blocked on their own gates and require separate authorization.

## A1 State at Decision Time (SUPERSEDED — see header + Post-Decision Result)

> **SUPERSEDED 2026-05-29:** This section captures the *pre-decision* snapshot only. A1 is now **SHIPPED** — the operator authorized the real A1 apply and both target tables were created (`active/verification/brisk-clover-fjord-apply-result-2026-05-29.json`). The "not proven", "Decision Required", and "A4 Stop Line" framing below is retained for audit lineage but is no longer the current state. Read the header and `## Post-Decision Result` for the authoritative outcome.

At decision time, A1 was not yet proven shipped.

Evidence recovery on 2026-05-29 found no real A1 apply-result receipt and no `brisk-clover-fjord-DDL-apply-*` n8n workflow (the recovery receipt is `active/verification/brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json`) — which is exactly why the operator then authorized the real apply that shipped A1.

The recovered artifacts (below) were insufficient for A1 proof on their own, motivating the apply:

| Artifact | Meaning | Proof value |
|---|---|---|
| `active/verification/brisk-clover-fjord-disambig-probe-2026-05-25.json` | Read-only disambiguation probe | Not an apply |
| `active/verification/preflight-receipts-brisk-clover-fjord-2026-05-27-fulldll.json` | Fire-prep receipt blocked before table creation | Not an apply |
| `brisk-clover-fjord-DDL-sandbox-2026-05-27 (validateOnly dryRun, one-shot)` | n8n dry-run sandbox workflow | Not an apply |

## Decision Required

The operator must choose exactly one path before A1 can unblock A4:

| Path | Authorization required | Evidence required | Result if complete |
|---|---|---|---|
| Real A1 apply | Written operator authorization to execute the live A1 DDL apply for both target tables | Fresh preflight receipt, clone/validate evidence, real DDL apply receipt, post-apply `tables.get` proof for both tables, and deactivated clone state | A1 can be marked applied |
| Equivalent live BigQuery proof | Written operator authorization to treat live table-shape proof as equivalent to an apply receipt | Fresh live `tables.get` proof for both target tables showing exact schema match, expected partitioning/clustering where applicable, `numRows == "0"`, operator identity, timestamps, SA identity, and git HEAD at proof time | A1 can be marked proven without replaying DDL |

No other path is accepted. Dry-run artifacts, stale plan text, absent-workflow inference, or screenshots do not satisfy A1.

## Authorization Text Required

Before any live A1 proof work, capture an operator statement in chat or a receipt artifact with this minimum shape:

```text
I authorize the A1 <real apply | equivalent live BigQuery proof> for brisk-clover-fjord on 2026-05-29.
Scope is limited to conference_transcripts_quarantine and conference_doc_reachability_audit in high-bee-492616-f4.single_brain_audit.
No A4 live fire-prep or Hermes production execution is authorized by this statement.
```

If the statement is narrower, follow the narrower statement. If it is broader, this packet still limits the action to A1 proof only.

## Required Evidence For Real Apply

The real-apply path must produce `active/verification/brisk-clover-fjord-apply-result-YYYY-MM-DD.json` with:

- operator identity
- authorization text or authorization source reference
- n8n clone workflow ID and final `active: false` state
- n8n execution ID
- two BigQuery job IDs, one per DDL
- service account email
- UTC start and end timestamps
- git HEAD at fire time
- preflight receipt path and verdict
- post-apply `tables.get` payload summary for both target tables
- schema match verdict for both target tables
- `numRows == "0"` verdict for both target tables
- failure or partial-apply disposition if either DDL does not complete cleanly

The apply remains failed or blocked unless both target tables return HTTP 200 with the expected schema and zero rows.

## Required Evidence For Equivalent Proof

The equivalent-proof path must produce an evidence receipt under `active/verification/` with:

- operator identity
- authorization text or authorization source reference
- proof method: live BigQuery REST `tables.get`
- service account email or credential surface used for the proof
- UTC start and end timestamps
- git HEAD at proof time
- raw table identifiers for both target tables
- HTTP status for both target tables
- normalized schema fingerprint or field-by-field schema summary for both target tables
- partitioning and clustering summary where expected by the canonical DDL source
- `numRows == "0"` for both target tables
- final verdict: `A1_PROVEN` only if both tables match exactly

If either table is missing, has a non-matching schema, lacks expected partitioning/clustering, or cannot be probed live, the verdict is `A1_NOT_PROVEN`.

## A4 Stop Line

A4 `velvet-harbor-falcon` remains prep-only until A1 is proven by one of the two paths above.

Do not run A4 live fire-prep, A4 apply, historical `client_slug` populate-pass writes, or Hermes Phase 1 production work from an unproven A1 premise.

When A1 proof exists, update the source-of-truth chain in this order:

1. Write the A1 evidence receipt under `active/verification/`.
2. Update `reports/brisk-clover-fjord.md` from NO-GO evidence-missing to the proven disposition.
3. Update `reports/INDEX.md` for `brisk-clover-fjord`.
4. Update the current handoff or create a new handoff before moving to A4 fire-prep.

## Source Evidence

- `docs/SingleBrain_Handoff_2026_05_29_a1_evidence_a4_prep.md` - latest handoff for A1 evidence recovery and A4 prep boundary.
- `active/verification/brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json` - receipt proving no A1 apply-result artifact or apply workflow was found.
- `reports/brisk-clover-fjord.md` - canonical A1 apply plan and acceptance criteria.
- `reports/velvet-harbor-falcon.md` - A4 apply plan, currently prep-only / NO-GO for fire because A1 proof is missing.
- `reports/single-brain-hermes-shortest-path-2026-05-29.md` - planning-only path that keeps A1 proof ahead of A4 and Hermes production gates.
