# Safe Remaining Boundaries Standing Approval - 2026-06-04

**Status:** APPROVED FOR SAFE DOCS-ONLY / READ-ONLY PLANNING BOUNDARIES; LIVE EXECUTION STILL OPERATOR-GATED.

**Operator instruction:** "Do not start a ralphy loop, wrong prompt, proceed with approving all safe remaining boundaries and loop back for any explicit operator authorization."

**Goal:** Let Codex continue through remaining safe boundary work without another prompt while preserving explicit operator loopback for any production mutation, workflow activation, live fire, or external business action.

## Current Proven State

- Path A historical `client_slug` no-assignment/no-op runtime proof is PASS at `active/verification/client-slug-populate-pass-runtime-2026-06-04.json`.
- Bounded A4 fire-prep validation is PASS at `active/verification/a4-fire-prep-validation-2026-06-04.json`.
- `scripts/sb_sot_reader.py --root .` still reports `A4_FIRE: NO-GO` and `HERMES_PHASE_1: NO-GO`.
- `scripts/sb_a4_gate_evaluator.py --root .` still stops on `A4_FIRE:NO-GO` and `HERMES_PHASE_1:NO-GO`.

## Standing Approved Safe Boundaries

Until superseded, Codex may proceed without another operator prompt for:

1. Drafting or updating docs-only authorization packets, risk packets, checklists, handoffs, INDEX rows, Tracker rows, and EOW notes.
2. Running local repository and source-of-truth checks: `rg`, `git status`, `git diff --check`, JSON parsing, static predicate checks, and `python scripts/sb_*.py` validators.
3. Performing read-only consistency sweeps over repository files and committed receipts.
4. Drafting R1/R2/R3 review prompts, payload outlines, and validation plans without applying payloads to n8n.
5. Drafting the explicit A4 live fire/apply decision packet and any revised authorization text needed for operator review.
6. Drafting Hermes Phase 0 docs-only fixture, launch-ledger, and review material while `HERMES_PHASE_0` remains docs-only.
7. Drafting Path B seed-manifest review material if authoritative client assignments are later supplied, without applying BigQuery DML.
8. Drafting Path C defer text, without marking the decision selected unless the operator explicitly chooses defer.

## Read-Only Live State Allowance

When needed to keep an authorization packet current, Codex may perform bounded read-only state probes that do not expose raw transcript content and do not mutate external systems:

- n8n workflow list/get state probes.
- BigQuery table/schema existence checks such as `tables.get` or equivalent schema-only probes.
- IAM/permission checks that do not grant, revoke, or mutate permissions.
- Pinecone index/namespace describe checks.

These read-only probes do not authorize helper creation, workflow clone/create/update/delete, workflow activation, webhook fires, BigQuery row reads of transcript content, Pinecone production vector fetches, Drive file content reads, OpenAI calls, Slack calls, or saved execution inspection containing secrets unless a later packet explicitly names that scope.

## Mandatory Loopback Boundaries

Codex must stop and return to the operator with exact authorization text before any of the following:

- n8n workflow creation, clone, update, deletion, activation, deactivation, webhook fire, cron enablement, or saved-execution cleanup.
- final `wf-verbatim-backfill*` workflow creation or activation.
- A4 live fire/apply, including any real conference ingest or real Drive transcript hydration.
- BigQuery DDL, BigQuery DML, grant seeding, resolver-table DDL, or row-level production writes.
- Pinecone production metadata write, vector upsert, vector delete, production backfill write, or production vector fetch outside a named bounded proof.
- historical `client_slug` populate-pass write.
- Drive mutation, Slack mutation, Hermes production retrieval, or Hermes Phase 1 launch.
- full `caio-engagements` namespace scan or broad production corpus scan.
- leaving any helper or workflow active after a bounded test unless the authorization explicitly says so.

## Loopback Format

Every loopback request should name:

- Date and boundary ID.
- Exact target workflow, helper, table, namespace, or packet.
- Allowed operations.
- Forbidden operations.
- Expected receipt path under `active/verification/`.
- Final cleanup/deactivation state.
- Whether the working tree should be committed one file at a time after the receipt lands.

## First Safe Action Under This Approval

Codex may draft `reports/a4-live-fire-apply-decision-packet-2026-06-04.md` as a docs-only packet. That packet must remain `DRAFT / OPERATOR AUTHORIZATION REQUIRED` and must not be treated as authorization to create, activate, or fire the final A4 workflow.
