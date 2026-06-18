# Hermes VPS + Tailscale Phase 0 Deployment Packet - 2026-06-04

**Status:** Review packet for a dedicated Hostinger VPS reachable through Tailscale as a Phase 0 fixture harness only.

**Scope:** Define the allowed infrastructure shape, Launch Ledger module, and stop lines for a future Hostinger VPS + Tailscale environment. This packet does not provision a VPS, join a Tailnet, install software, deploy Hermes, run A4, seed grants, write Pinecone, run BigQuery DML, retrieve transcripts, mutate Slack/Drive/n8n, or execute production workflows.

## Phase 0 Infrastructure Role

The Hostinger VPS may exist only as a private fixture harness for Single Brain / HITL Ops planning surfaces:

| Surface | Allowed in Phase 0 | Stop line |
|---|---|---|
| Hostinger VPS | Store reviewed docs, synthetic fixtures, helper-contract tests, and Launch Ledger files with no production substrate credentials. | No production BigQuery, Pinecone, Slack, Drive, n8n, or Hermes secrets on the VPS. |
| Tailscale | Provide private operator access to the fixture harness. | Tailscale access does not authorize transcript retrieval, Hermes execution, or production substrate reads/writes. |
| Hermes helper planning | Exercise synthetic `pinecone_k2_client` fixture behavior and denial semantics. | No raw Pinecone access, no hydration, no broad namespace scans, no grant seeding. |
| Launch Ledger | Keep Phase 0/Phase 1 gates machine-checkable and fail-closed. | A stale, missing, or unowned row blocks Phase 1; it cannot be waived by this packet. |

## Stop Lines

- No Hermes Phase 1 launch, smoke, promotion, analyzer activation, Slack posting, proposal lifecycle mutation, or production canary.
- No A4 fire, A4 backfill, reclaim-history run, clone-to-live promotion, or A4 workflow mutation.
- No grant seeding in `hermes_authorization`, `hermes_conference_visibility`, `client_scope_assignments`, or any equivalent authorization table.
- No Pinecone writes, raw Pinecone reads, namespace mutation, metadata populate-pass, broad `fetch`, or unfiltered `describe_index_stats`.
- No BigQuery DML, BigQuery DDL, stored-procedure apply, view migration, grant update, or base-table read from this packet.
- No transcript retrieval, transcript hydration, verbatim citation retrieval, Drive transcript reads, or transcript snippet display.
- No Slack, Drive, n8n, webhook, scheduler, or production workflow mutation.
- No exportable production substrate secrets, service-account keys, API keys, OAuth tokens, Tailnet auth keys, or helper credentials on the VPS.

## Launch Ledger Module

The Launch Ledger is the packet-local gate module. Its JSON rows are the stable interface; the Markdown mirror below is the operator adapter. `last_verified_timestamp` may be `null` only when the row is not `GREEN`; a `GREEN` row must carry fresh evidence inside its `expiry`. `AWAITING_FIRST_VERIFICATION` is a fail-closed pre-verification status and must be treated as not met.

```json
[
  {
    "gate_id": "HOSTINGER_VPS_FIXTURE_HARNESS",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain",
    "status": "AWAITING_FIRST_VERIFICATION",
    "phase_scope": "Phase 0 only",
    "allowed_surface": "Docs, synthetic fixtures, helper-contract tests, and Launch Ledger files only.",
    "stop_line": "Do not provision or use the VPS as a Hermes runtime or production substrate host.",
    "exact_verification_command_or_query": "Review reports/hermes-vps-tailscale-phase0-deployment-packet-2026-06-04.md for Hostinger, fixture harness, Phase 0, and no production secrets.",
    "evidence_path": "reports/hermes-vps-tailscale-phase0-deployment-packet-2026-06-04.md",
    "last_verified_timestamp": null,
    "expiry": "Requires first operator verification before any provisioning.",
    "dependency_order": [],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "No VPS provisioned",
    "rollback_command_or_query": "Destroy or quarantine any unreviewed VPS surface; no production rollback command is authorized here.",
    "owner_decision_authority": "Single Brain operator may approve Phase 0 fixture harness review only.",
    "on_call_action": "If VPS state exceeds fixture harness scope, remove credentials, disconnect Tailnet access, and stop all activity."
  },
  {
    "gate_id": "TAILSCALE_PRIVATE_ACCESS",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain",
    "status": "AWAITING_FIRST_VERIFICATION",
    "phase_scope": "Phase 0 only",
    "allowed_surface": "Private operator access to the fixture harness.",
    "stop_line": "Tailscale access does not authorize production retrieval, workflow mutation, or Hermes Phase 1.",
    "exact_verification_command_or_query": "Review this packet for Tailscale private access language and absence of Tailnet auth-key material.",
    "evidence_path": "reports/hermes-vps-tailscale-phase0-deployment-packet-2026-06-04.md",
    "last_verified_timestamp": null,
    "expiry": "Requires first operator verification before Tailnet join.",
    "dependency_order": ["HOSTINGER_VPS_FIXTURE_HARNESS"],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "No Tailnet node joined",
    "rollback_command_or_query": "Remove the VPS from Tailnet through the Tailscale admin surface; no production command is authorized here.",
    "owner_decision_authority": "Single Brain operator may approve private fixture-harness access only.",
    "on_call_action": "If access scope drifts, disable the node and rotate any exposed non-production credentials."
  },
  {
    "gate_id": "NO_PRODUCTION_SECRETS_ON_VPS",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain / HITL Ops",
    "status": "NO-GO",
    "phase_scope": "Phase 0 only",
    "allowed_surface": "No production secrets; synthetic fixtures only.",
    "stop_line": "No service-account keys, Pinecone keys, Slack tokens, Drive OAuth tokens, n8n credentials, Tailnet auth keys, or helper secrets may live on the VPS.",
    "exact_verification_command_or_query": "Manual credential inventory required before any host use; this packet authorizes no secret placement.",
    "evidence_path": "reports/hermes-vps-tailscale-phase0-deployment-packet-2026-06-04.md",
    "last_verified_timestamp": null,
    "expiry": "Blocks until a separate credential inventory receipt exists.",
    "dependency_order": ["HOSTINGER_VPS_FIXTURE_HARNESS", "TAILSCALE_PRIVATE_ACCESS"],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "No production secrets on VPS",
    "rollback_command_or_query": "Quarantine host, revoke exposed credentials, rotate affected keys, and record incident evidence.",
    "owner_decision_authority": "No waiver from this packet.",
    "on_call_action": "If any production secret is found, disconnect the host and rotate before continuing."
  },
  {
    "gate_id": "HERMES_PHASE1_NO_GO",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain / HITL Ops",
    "status": "NO-GO",
    "phase_scope": "Blocks Phase 1",
    "allowed_surface": "Docs, fixtures, helper-contract planning, and launch-ledger scaffold.",
    "stop_line": "No Hermes Phase 1 launch, smoke, promotion, analyzer activation, Slack posting, production canary, or proposal lifecycle mutation.",
    "exact_verification_command_or_query": "python scripts\\sb_a4_gate_evaluator.py --root . --json",
    "evidence_path": "reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md",
    "last_verified_timestamp": null,
    "expiry": "Re-run local gate evaluator before any Phase 1 discussion.",
    "dependency_order": ["A4_NO_GO", "GRANT_SEEDING_NO_GO", "PINECONE_WRITES_NO_GO", "BIGQUERY_DML_NO_GO", "TRANSCRIPT_RETRIEVAL_NO_GO"],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "Hermes Phase 0 docs-only",
    "rollback_command_or_query": "Stop Hermes path and revert to docs-only Phase 0 packet review.",
    "owner_decision_authority": "No waiver from this packet.",
    "on_call_action": "If Phase 1 behavior starts, halt helper/analyzer/workflow paths and restore Phase 0 only posture."
  },
  {
    "gate_id": "A4_NO_GO",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain",
    "status": "NO-GO",
    "phase_scope": "Blocks A4 fire",
    "allowed_surface": "A4 clone-only planning and receipt review.",
    "stop_line": "No A4 fire, A4 backfill, reclaim-history run, clone-to-live promotion, or A4 workflow mutation.",
    "exact_verification_command_or_query": "python scripts\\sb_a4_gate_evaluator.py --root . --json",
    "evidence_path": "reports/velvet-harbor-falcon.md",
    "last_verified_timestamp": null,
    "expiry": "Re-run local gate evaluator before any A4 decision.",
    "dependency_order": [],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "A4 prep-only / NO-GO for fire",
    "rollback_command_or_query": "Stop A4 path and return to clone-only prep checklist.",
    "owner_decision_authority": "No waiver from this packet.",
    "on_call_action": "If A4 execution starts, halt workflow mutation and preserve evidence."
  },
  {
    "gate_id": "GRANT_SEEDING_NO_GO",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain / HITL Ops",
    "status": "NO-GO",
    "phase_scope": "Blocks authorization writes",
    "allowed_surface": "Authorization design review only.",
    "stop_line": "No grant seeding in hermes_authorization, hermes_conference_visibility, client_scope_assignments, or equivalent authorization tables.",
    "exact_verification_command_or_query": "python scripts\\sb_sot_reader.py --root . --json",
    "evidence_path": "reports/client-scope-assignments-substrate-primitive.md",
    "last_verified_timestamp": null,
    "expiry": "Requires separate authorization-write packet and receipts.",
    "dependency_order": ["NO_PRODUCTION_SECRETS_ON_VPS"],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "No grant seeding authorized",
    "rollback_command_or_query": "Stop authorization-write path and review ledger/authz receipts.",
    "owner_decision_authority": "No waiver from this packet.",
    "on_call_action": "If grants are seeded, freeze Hermes visibility and record exact rows for rollback review."
  },
  {
    "gate_id": "PINECONE_WRITES_NO_GO",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain / HITL Ops",
    "status": "NO-GO",
    "phase_scope": "Blocks Pinecone mutation",
    "allowed_surface": "Synthetic helper fixtures and contract review only.",
    "stop_line": "No Pinecone writes, raw Pinecone reads, namespace mutation, metadata populate-pass, broad fetch, or unfiltered describe_index_stats.",
    "exact_verification_command_or_query": "Review reports/pinecone-k2-client-contract.md and active/verification/contract-tests/pinecone-k2-client-fixtures.json for helper-only access.",
    "evidence_path": "reports/pinecone-k2-client-contract.md",
    "last_verified_timestamp": null,
    "expiry": "Requires separate helper implementation and K2 fixture receipts.",
    "dependency_order": ["GRANT_SEEDING_NO_GO"],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "No Pinecone mutation authorized",
    "rollback_command_or_query": "Stop helper path, revoke raw index access, and compare against K2 audit fixtures.",
    "owner_decision_authority": "No waiver from this packet.",
    "on_call_action": "If raw Pinecone access is observed, revoke credentials and preserve audit evidence."
  },
  {
    "gate_id": "BIGQUERY_DML_NO_GO",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain / HITL Ops",
    "status": "NO-GO",
    "phase_scope": "Blocks BigQuery mutation",
    "allowed_surface": "Docs and read-only local gate evaluation only.",
    "stop_line": "No BigQuery DML, BigQuery DDL, stored-procedure apply, view migration, grant update, or base-table read from this packet.",
    "exact_verification_command_or_query": "python scripts\\sb_sot_reader.py --root . --json",
    "evidence_path": "reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md",
    "last_verified_timestamp": null,
    "expiry": "Requires separate BigQuery packet and explicit live authorization.",
    "dependency_order": ["NO_PRODUCTION_SECRETS_ON_VPS"],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "Docs-only, no BQ mutation",
    "rollback_command_or_query": "Stop BigQuery path and require receipt review before continuing.",
    "owner_decision_authority": "No waiver from this packet.",
    "on_call_action": "If DML/DDL occurs, capture job IDs, stop further jobs, and escalate for rollback review."
  },
  {
    "gate_id": "TRANSCRIPT_RETRIEVAL_NO_GO",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain / HITL Ops",
    "status": "NO-GO",
    "phase_scope": "Blocks transcript access",
    "allowed_surface": "No transcript retrieval; fixture metadata only.",
    "stop_line": "No transcript retrieval, transcript hydration, verbatim citation retrieval, Drive transcript reads, or transcript snippet display.",
    "exact_verification_command_or_query": "Review CONTEXT.md Hermes recall/citation terms and reports/hermes-citation-surface-migration-spec.md.",
    "evidence_path": "reports/hermes-citation-surface-migration-spec.md",
    "last_verified_timestamp": null,
    "expiry": "Requires consent, K2, DSAR/deleted-state, and resolver receipts before any retrieval.",
    "dependency_order": ["GRANT_SEEDING_NO_GO", "PINECONE_WRITES_NO_GO", "BIGQUERY_DML_NO_GO"],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "No transcript retrieval authorized",
    "rollback_command_or_query": "Stop retrieval path, revoke helper access, and preserve audit evidence.",
    "owner_decision_authority": "No waiver from this packet.",
    "on_call_action": "If transcript text is retrieved or displayed, disconnect the path and open privacy incident review."
  },
  {
    "gate_id": "SLACK_DRIVE_N8N_MUTATION_NO_GO",
    "owner": "Single Brain operator",
    "on_call_contact": "Single Brain operator",
    "repo_surface": "Single Brain / HITL Ops",
    "status": "NO-GO",
    "phase_scope": "Blocks production workflow mutation",
    "allowed_surface": "Docs and fixture review only.",
    "stop_line": "No Slack, Drive, n8n, webhook, scheduler, or production workflow mutation.",
    "exact_verification_command_or_query": "Review reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md Stop Lines.",
    "evidence_path": "reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md",
    "last_verified_timestamp": null,
    "expiry": "Requires separate workflow authorization and receipts.",
    "dependency_order": ["HERMES_PHASE1_NO_GO"],
    "rollback_contact": "Single Brain operator",
    "last_known_good_version_tuple": "No Slack/Drive/n8n mutation authorized",
    "rollback_command_or_query": "Disable mutated workflow path and capture execution IDs before further action.",
    "owner_decision_authority": "No waiver from this packet.",
    "on_call_action": "If mutation occurs, stop the workflow, preserve logs, and re-enter review."
  }
]
```

## Operator Mirror

| gate_id | status | allowed surface | stop line |
|---|---|---|---|
| `HOSTINGER_VPS_FIXTURE_HARNESS` | `AWAITING_FIRST_VERIFICATION` | Docs, synthetic fixtures, helper-contract tests, Launch Ledger files. | Do not use the VPS as Hermes runtime or production substrate host. |
| `TAILSCALE_PRIVATE_ACCESS` | `AWAITING_FIRST_VERIFICATION` | Private operator access to fixture harness. | Tailscale access does not authorize production retrieval or workflow mutation. |
| `NO_PRODUCTION_SECRETS_ON_VPS` | `NO-GO` | Synthetic fixtures only. | No production substrate secrets or helper credentials on the VPS. |
| `HERMES_PHASE1_NO_GO` | `NO-GO` | Docs/fixtures/helper planning. | No Hermes Phase 1 launch, smoke, promotion, analyzer activation, Slack posting, or production canary. |
| `A4_NO_GO` | `NO-GO` | A4 clone-only planning. | No A4 fire, backfill, reclaim-history run, clone-to-live promotion, or workflow mutation. |
| `GRANT_SEEDING_NO_GO` | `NO-GO` | Authorization design review only. | No grant seeding in Hermes or client-scope authorization tables. |
| `PINECONE_WRITES_NO_GO` | `NO-GO` | Synthetic helper fixtures. | No Pinecone writes, raw reads, namespace mutation, populate-pass, broad fetch, or unfiltered stats. |
| `BIGQUERY_DML_NO_GO` | `NO-GO` | Docs and read-only local gate evaluation. | No BigQuery DML, DDL, stored-procedure apply, view migration, grant update, or base-table read. |
| `TRANSCRIPT_RETRIEVAL_NO_GO` | `NO-GO` | Fixture metadata only. | No transcript retrieval, hydration, verbatim citation retrieval, Drive transcript reads, or snippet display. |
| `SLACK_DRIVE_N8N_MUTATION_NO_GO` | `NO-GO` | Docs and fixture review only. | No Slack, Drive, n8n, webhook, scheduler, or production workflow mutation. |

## Acceptance Checks

- File exists at `reports/hermes-vps-tailscale-phase0-deployment-packet-2026-06-04.md`.
- File contains `Hostinger`, `Tailscale`, `fixture harness`, `Launch Ledger`, `Phase 0`, `Hermes Phase 1`, `A4`, `grant seeding`, `Pinecone writes`, `BigQuery DML`, and `transcript retrieval`.
- `CONTEXT.md` defines Launch Ledger and states it is not `conference_ledger`.
- `reports/INDEX.md` registers this packet.
- `python scripts\sb_sot_reader.py --root . --json` remains read-only.
- `python scripts\sb_a4_gate_evaluator.py --root . --json` keeps A4 and Hermes Phase 1 fail-closed unless separate fresh evidence changes the gate state.
- `git diff --check hitl/main...HEAD` passes.

## Source Evidence

- `reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md` - Phase 0 docs/fixtures/helper/launch-ledger scope and Phase 1 stop lines.
- `reports/single-brain-hermes-shortest-path-2026-05-29.md` - shortest path keeping Hermes Phase 0 until gates are green.
- `reports/velvet-harbor-falcon.md` - live branch A4 source used by the local gate evaluator; A4 remains prep-only / NO-GO for fire.
- `reports/INDEX.md` - current branch-level index records populate-pass as active/runtime NO-GO and preserves no-live-receipt status.
- `reports/pinecone-k2-client-contract.md` - helper boundary and no raw Pinecone access.
- `reports/hermes-citation-surface-migration-spec.md` - citation surface and transcript hydration constraints.
