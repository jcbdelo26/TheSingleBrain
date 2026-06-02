# Multica Read-Only Mission Control Plan

**Status:** active / review-gated  
**Date:** 2026-06-01  
**Owner:** josh  
**Decision:** Use Multica as an automatic mission-control projection for Phase 1. The projection is read-only against Single Brain source-of-truth files and explicitly approved production substrate surfaces, and writes only derived cards into Multica. Do not use Multica as Single Brain substrate, canonical memory, authorization source, or autonomous execution control until a later gated plan authorizes that shift.

## Executive Summary

Multica is the preferred Phase 1 dashboard candidate because it already models projects, issues, agents, statuses, comments, and work queues. The fit is operational, not architectural: Multica should display a derived view of Single Brain's source-of-truth state, while Single Brain remains the authority for memory, gates, receipts, and authorization.

This plan targets self-hosted Multica deployment plus automatic Multica card creation and sync for Phase 1, subject to `/grill-with-docs`, `/co-validate`, and explicit implementation approval. Production substrate credentials are in scope for the credentialed projection workstream, but live credential wiring is blocked until the credential design, ADR, security review, and rotation procedure are approved. This plan does not authorize Multica agent setup, daemon installation, local-directory attachment, PR creation, Greploop, n8n mutations, or Hermes Phase 1 execution.

**Implementation progress 2026-06-02:** PR #1 (plan/governance) is merged into private `main` at `88aba614b1e925523464815f958f1abf4ce0090c`. PR #2 is open draft for PR 2b at `https://github.com/Humanintheloop-ph/Single-Brain/pull/2`, head `b600fd31fd9f5f27dc229ab6eff3272bdf0c3f4d`, containing only the dry-run/fake-adapter projection config, script, and tests. This progress does not authorize PR 2a deployment state, real Multica credentials, live-write mode, production substrate reads, PR 3 sensitive projection work, Multica agents, daemons, webhooks, or n8n mutations.

Current Single Brain stop lines remain active:

| Gate | Current state | Consequence for Multica |
|---|---|---|
| A4 fire | NO-GO | Multica must not imply A4 apply-readiness or trigger A4 work. |
| Historical `client_slug` populate-pass | NO-GO | Multica must not act as a K2 authorization surface. |
| Hermes Phase 1 | NO-GO | Hermes-like Multica agents are shadow labels/work queues only. |

## Placement

The canonical term is `multica_operations_projection`.

Definition: a derived operations/control-plane projection from Single Brain source-of-truth documents and explicitly approved substrate surfaces into Multica cards, projects, and labels. It is read-only against Single Brain and write-only to the Multica dashboard surface it owns. It is a lens, not substrate. It is not a source of truth, not a memory layer, not an authorization layer, and not a replacement for Single Brain's handoff, Tracker, ADR, report, receipt, BigQuery, Pinecone, Drive, or n8n surfaces.

Source precedence for projected cards follows the Single Brain source-of-truth stack:

1. Latest `docs/SingleBrain_Handoff_*.md`
2. `docs/SingleBrain_DecisionActionTracker.md`
3. `docs/adr/`
4. `reports/INDEX.md` and referenced reports
5. `CLAUDE.md`, `CONTEXT.md`, Charter, and Implementation Plan

`sb-context` remains a read-only condensation layer, not a source of truth.

## Repository Assessment

The earlier repository scan remains valid:

| Repo | Role for Single Brain | Decision |
|---|---|---|
| `onyx-dot-app/onyx` | Closest RAG/search/connectors reference. Strong for enterprise retrieval, indexing, access controls, and chat. | Reference only. Do not use as Kanban or mission-control layer. Do not transfer Single Brain memory substrate into Onyx. |
| `paperclipai/paperclip` | Stronger "agent company" / task orchestration fit than RAG products. | Defer. Useful reference, but higher operational/security uncertainty for Phase 1. |
| `multica-ai/multica` | Best Phase 1 dashboard fit because agents, issues, projects, squads, comments, and status are first-class. | Preferred Phase 1 read-only mission-control candidate. |
| `langfuse/langfuse` | Observability and tracing. | Sidecar later, not dashboard. |
| `n8n-io/n8n` | Existing automation bus and workflow reference. | Keep as collector/automation infrastructure, not Kanban dashboard. |
| `mem0ai/mem0`, `getzep/graphiti`, `topoteretes/cognee` | Memory/graph references. | Reference only; do not replace Single Brain substrate. |

## Phase 1 Operating Model

Phase 1 is a browser-only, shadow-agent pilot:

- One centrally self-hosted Multica instance for ChiefAIOfficer.
- Team members use browser access only.
- No per-member CLI or daemon installation.
- No `local_directory` attachment to `E:\The Single Brain`.
- No Multica agent assignment, `@mention`, autopilot, webhook, GitHub auto-status movement, or daemon-backed work execution.
- Hermes AI Council roles may be mirrored as labels, lanes, and cards only.
- "Hermes inside Multica" means a Hermes workstream projection in Phase 1: lanes, labels, cards, owners, bounded snippets, and source references for the Hermes build/use-case flow.
- Do not create actual Multica agent objects in Phase 1; agent objects are deferred until a security assessment and separate gated approval.
- Automatic operations-card creation and sync are required for Phase 1 from local Single Brain source-of-truth documents to Multica.
- The sync job must be operator-run or scheduled outside Multica; Multica autopilots and webhooks remain forbidden.
- The sync runner must be a central CAIO-controlled projection runner, preferably on the same protected host/network as the self-hosted Multica deployment or on a dedicated internal runner.
- The runner must use a read-only checkout of Single Brain, load runtime secrets from the host/secrets manager, default to dry-run, and require an explicit live-write flag.
- Production Multica sync may read only from protected `main` or an explicitly approved release tag.
- Dirty working trees and feature branches must not feed the production Multica board.
- The runner must perform its own clean fetch/checkout every run into a controlled read-only path.
- Before sync, the runner must verify that the checked-out commit is exactly protected `main` or an approved release tag and that there are no local modifications.
- The runner must not depend on the operator's active working tree at `E:\The Single Brain`.

This reduces deployment time for team members because there is no local setup beyond browser access. It also prevents Multica from gaining write authority over the Single Brain working tree or production infrastructure before review gates pass.

## Automatic Sync Contract

Phase 1 must implement automatic card creation and sync with a narrow contract:

- For operations cards, read only local source-of-truth markdown and receipt filenames.
- Write only to Multica cards, labels, lanes, comments, or metadata fields owned by the projection.
- Never write to Single Brain source files, BigQuery, Pinecone, n8n, Drive, GitHub issues, or production substrate systems.
- Require an explicit Multica write target and credential, for example `MULTICA_API_BASE_URL` plus a Multica-scoped API token or equivalent supported credential.
- Store Multica credentials only in the operator-approved runtime secret store or environment; never commit them to the repository.
- Treat Multica credentials as rotatable operational credentials; rotation must not require code changes.
- Use deterministic card keys derived from the Single Brain source object, not from Multica title text, so repeated syncs update existing cards instead of duplicating them.
- Key format: `single_brain:<source_type>:<source_id>:<projection_mode>`.
- Example keys: `single_brain:report:multica-readonly-mission-control-plan:operations`, `single_brain:gate:hermes_phase_1:operations`, and `single_brain:conference:<conference_id>:transcript_inspection`.
- Raw `conference_id` may appear in deterministic keys for allowlisted sensitive workspace cards, but must never appear in team-wide operations cards.
- If Multica exposes deterministic keys visibly to unauthorized users, hash `conference_id` in the key and store raw `conference_id` only in the sensitive card's authorized source-reference fields.
- Mark generated cards with a projection marker such as `source=single_brain` and `projection=multica_operations_projection`.
- Projection-owned fields are title, source key, source path/reference, gate state, status lane, labels, owner-from-SoT, receipt/report links, generated summary, and transcript snippet/reference fields after gates pass.
- Human-owned fields are internal comments, manual notes, reviewer decisions, ad hoc owner override, and any explicit team note field.
- The sync may overwrite projection-owned fields every run, but must never overwrite human-owned fields.
- The sync must never hard-delete Multica cards automatically.
- If a source report, gate, or card source disappears or is superseded, move the Multica card to an `Archived` or `Superseded` lane, set projection state to `orphaned`, `superseded`, or `revoked`, and preserve all human-owned fields.
- Sensitive transcript cards have a stricter revocation path: if K2 authorization is revoked, DSAR/deleted-state appears, consent fails, or counsel/residency state blocks access, the sync must immediately remove transcript snippets and sensitive identifiers from projection-owned fields.
- After sensitive revocation, leave a redacted tombstone card with source references, projection state, and audit status.
- Preserve human-owned fields on sensitive tombstone cards unless they contain sensitive transcript text; those fields must be flagged for manual review or redaction.
- If a sensitive card is moved, copied, linked, or otherwise surfaced into the team-wide operations workspace, treat it as a policy violation.
- On cross-surface violation, the projection runner should redact projection-owned sensitive fields, move the card to a violation/quarantine state if possible, emit an audit/security alert, and flag human-owned fields that may contain sensitive text for manual redaction.
- During each sync run, the projection runner must poll the allowlisted sensitive surface and the team-wide operations surface for projection-owned markers.
- The policy scan verifies that sensitive projection markers appear only in the sensitive surface and operations projection markers appear only in the operations surface.
- If the runner cannot scan a required Multica surface, it must fail closed for live writes, emit a dry-run or error report, and alert the operator.
- Phase 1 violation alerts go first to a local receipt/error report plus operator notification.
- Alert payloads must be redacted: no transcript snippets, client identifiers, raw `conference_id`, secrets, or credential material.
- Operations sync dry-run and live receipts live in `active/verification/`, because they are non-sensitive and fit existing Single Brain receipt practice.
- Sensitive dry-run proof packets may live in `active/verification/` only if redacted; otherwise store them outside the repository or in BigQuery audit tables with a redacted receipt pointer.
- Sensitive live read/write audit is canonical in BigQuery audit tables, with redacted receipt summaries in `active/verification/`.
- Fail closed if a source file is missing, ambiguous, or contains content outside the approved projection mode.
- Emit a local dry-run report before any live Multica write.
- Operations cards are push-synced automatically from source-of-truth docs.
- Sensitive transcript cards are request-based: create them only after an authorized reviewer requests a specific client/conference or approved review queue, and only after identity, K2, consent, DSAR/deleted-state, and audit checks pass.
- In Phase 1, sensitive-card requests originate outside Multica through an operator-run CLI or internal request file/table that the central projection runner consumes.
- Use a BigQuery request table as the durable request queue for sensitive transcript cards.
- Any operator-run CLI is only a thin submitter to the BigQuery request table, not the durable queue.
- The request table stores structured fields only: `request_id`, authenticated requester identity, requested `client_slug`, requested `conference_id` or approved queue ID, request type, reason code, status, created/claimed/completed timestamps, and audit references.
- A requested `client_slug` may be stored for intent, but K2 must re-derive and verify the authorized client scope from Single Brain authority before any transcript hydration or Multica write.
- Caller-supplied `client_slug` is never trusted as authorization.
- Sensitive cards are created only from explicit reviewer requests; new conference ingestion must not automatically create transcript-snippet cards.
- The operations workspace may show that a conference exists or is eligible, but it must not auto-create sensitive transcript cards.
- Operations cards may show non-sensitive eligibility states such as `transcript_available`, `sensitive_review_eligible`, `request_required`, or `blocked_by_A4_NO_GO`.
- Team-wide operations cards must not show client identifiers, participant names, transcript snippets, raw `conference_id`, or raw sensitive source IDs.
- Sensitive-card requests support both explicit `conference_id` requests and bulk client/review-queue requests, with different gates.
- Explicit `conference_id` requests are the only initial sensitive request mode.
- Bulk client or review-queue requests require an additional dry-run proof for bounded result count, per-conference K2 verification, consent/deleted-state filtering before hydration, and rate limits.
- Bulk queues remain documented but blocked until explicit `conference_id` mode proves identity mapping, K2, consent filtering, audit, snippet bounds, Multica write behavior, and revocation.
- Bulk requests must expand into auditable per-conference child requests before snippets are projected.
- Avoid free-form raw request text except an optional short reason field with a length cap and no transcript text.
- Multica displays the resulting sensitive card but does not trigger substrate reads itself.

## Initial Sync Scope And Fast Track

The first automatic sync should get the team into Multica quickly with operations-only cards from source-of-truth documents:

- Latest handoff.
- DecisionActionTracker gates.
- Active or review-gated report index entries.
- ADR follow-ups.
- SOP deviations.
- Receipt filenames and status summaries under `active/verification`.

The fast-follow priority is gated sensitive substrate access for AI Council Call transcript inspection. This should be treated as the next major rollout after the operations-only board proves deployment, deterministic card identity, field ownership, dry-run/live-write controls, and rotation. Speed does not remove the gates: transcript snippets, client identifiers, sensitive identifiers, BigQuery reads, Pinecone reads, Drive reads, n8n reads, and any production substrate credential use remain blocked until the sensitive transcript inspection gates pass.

Before live sensitive Multica writes are enabled, the transition must produce a dry-run proof packet with no Multica writes. The packet must prove that the BigQuery read-only credential works, K2 authorization resolves `client_slug` from Single Brain authority, consent/deleted/DSAR/counsel filters run before hydration, transcript snippets are bounded, source row references are emitted, audit rows or logs are produced for allowed, denied, and tombstoned reads, and R7 plus ADR review are complete.

The proof packet must use both fixture and production-shape evidence in sequence. First, synthetic fixtures prove redaction, snippet bounds, K2 denial, DSAR/deleted-state, and tombstone behavior deterministically. Second, a tiny operator-approved real BigQuery sample proves schema, credential, row references, consent filters, and snippet extraction against production shape. Neither step may write to Multica.

## Sensitive Transcript Inspection Mode

The internal target use case includes identifying data inside transcript text and sensitive identifiers from AI Council Calls ingested into Single Brain's BigQuery and Pinecone-backed substrate. That makes Multica a sensitive transcript inspection surface, not merely an operations dashboard.

Decision for transcript display: Multica persists bounded excerpts/snippets plus source row references, not full transcripts. Full transcript text remains canonical in BigQuery. Any transcript hydration happens inside the controlled BigQuery view/procedure/helper or later gated Hermes path; Multica cards, comments, labels, and metadata must not become a duplicate transcript warehouse.

Decision for generated analysis display: Multica stores only a concise projection. It may show generated summary, up to 3 bounded snippets, source references, status, reviewer decision fields, and audit references. Any full Hermes-style analysis payload belongs in BigQuery as the canonical generated artifact with deterministic IDs and source fingerprints.

Decision for reviewer decisions: Multica reviewer decisions are not canonical. They may be captured as human-owned fields or comments for workflow visibility, but any decision that affects Single Brain state or Hermes lifecycle requires a separate gated BigQuery lifecycle or decision write path. Until that path exists, Multica decisions are advisory only.

Snippet size contract:

- Ideal snippet size is 120-200 characters.
- Hard cap is 200 characters per snippet, matching the existing Hermes `evidence_quote` ceiling.
- Per-card cap is 3 snippets, so a Multica card persists at most 600 transcript characters.
- If more context is needed, a future gated agent must hydrate from BigQuery via source references instead of storing longer transcript text in Multica.
- Every persisted snippet must include `conference_id`, `chunk_id`, `content_hash`, BigQuery row reference, and `selection_reason`.

Sensitive transcript inspection is allowed only after all of these gates pass:

- BigQuery-first credentialed read path is approved.
- Authenticated Multica user identity is mapped to a Single Brain reviewer identity table before any sensitive projection.
- Use BigQuery first for the sensitive projection reviewer identity table, so K2 authorization and read audit stay on the same substrate-centered control plane.
- K2 authorization resolves `client_slug` from Single Brain authority, not from Multica user input.
- Display names, card assignees, comments, and user-provided `client_slug` are not trusted authorization inputs.
- `participant_consent_map` is checked before transcript text is displayed.
- `deleted_at`, DSAR tombstones, counsel-pending state, and residency deferrals stop transcript hydration.
- Analyzer-read audit logging records every allowed, denied, empty, and tombstoned read.
- R7 privacy-compliance review covers P9-P13 for the Multica consumer path.
- ADR records why Multica is allowed to become a sensitive transcript inspection surface.
- Persistent Multica output is limited to bounded snippets, derived summaries, and source references.
- Use a two-surface visibility model: the team-wide workspace is for operations-only cards, gates, handoffs, receipts, and plan status; the allowlisted sensitive review surface is for transcript snippets, client identifiers, sensitive identifiers, and BigQuery row references.
- Sensitive transcript cards must not use team-wide workspace visibility. They must live in the dedicated allowlisted sensitive review surface, preferably a separate Multica workspace if project/lane membership controls are not available.
- Default the sensitive review surface to a separate allowlisted Multica workspace unless Multica is confirmed to provide enforceable project/lane-level visibility.
- Membership in the allowlisted sensitive workspace is only the outer boundary; Single Brain/K2 still owns per-`client_slug`, per-`conference_id`, and per-reviewer authorization before transcript snippets or sensitive identifiers are projected.
- A dedicated project or lane may be used for organization, but it is not sufficient as the access-control boundary unless Multica provides enforceable project/lane-level visibility.

Until those gates pass, Multica may show operations-only cards but not transcript text or sensitive identifiers.

## Production Substrate Credential Scope

Production substrate credentials are in scope for the plan, but only as a gated credentialed projection workstream.

Allowed credential purpose:

- Read gate, receipt, execution, and operational metadata needed to keep Multica cards current.
- Read approved client/council-call labels, sensitive identifiers, and preselected bounded snippets after the sensitive transcript inspection gates pass.
- Keep transcript hydration inside the controlled BigQuery view/procedure/helper or a later gated Hermes path; the projection runner does not receive larger transcript chunks.
- Produce Multica card summaries, statuses, and links without making Multica canonical.
- Use BigQuery as the first credentialed substrate read path, because it is the canonical substrate.
- Defer Pinecone credentialed reads until after the BigQuery path proves the credential, K2, consent, audit, and sync pattern.
- Multica sensitive projection credentials must read transcript material only through a controlled BigQuery view, stored procedure, or managed helper.
- The sensitive projection credential must not receive raw base-table `SELECT` access to `conference_transcripts.text`.

Forbidden credential purpose:

- Writing to BigQuery, Pinecone, n8n, Drive, OpenAI, GitHub, or any Single Brain source-of-truth surface.
- Hydrating transcript text into Multica before K2, consent, DSAR/deleted-state, audit logging, R7, and ADR gates pass.
- Persisting full transcripts in Multica cards, comments, labels, metadata fields, or attached artifacts.
- Pulling Pinecone vectors into cards.
- Pulling Pinecone `metadata.text` into cards before the Pinecone-later gate passes.
- Using Pinecone as the first credentialed projection source.
- Using broad admin credentials when a dedicated read-only credential can satisfy the query.
- Storing production substrate credentials in the repository, Multica cards, Multica comments, or Multica `custom_env`.

Minimum credential controls:

- Dedicated credential per substrate surface, not reused human/operator credentials.
- Least-privilege read-only scope wherever the provider supports it.
- Separate rotation procedure per credential, with rotation not requiring code changes.
- Credential inventory names the surface, scope, owner, storage location class, rotation cadence, revocation procedure, and blast radius.
- BigQuery, Pinecone, Drive, n8n, OpenAI, GitHub, and any service-account-backed surface each require their own credential entry when used.
- Existing operator, admin, builder, or broad production credentials must not be reused for the projection.
- Dry-run mode proves the projection shape without live Multica writes or sensitive payload exposure.
- Security review and ADR are required before any production substrate credential is wired.

Initial reviewer authorization table target: BigQuery. A future ADR or implementation spec should define a table such as `multica_reviewer_authorization` with Multica user identity, Single Brain reviewer identity, client/conference scope, role, grant metadata, expiry, revocation, and reason fields.

The controlled BigQuery view/procedure/helper must derive and verify client scope from Single Brain authority, not from request-table `client_slug`; apply K2, reviewer authorization, consent, DSAR/deleted-state, counsel/residency filters before transcript hydration; emit audit; and return only bounded snippets plus source references.

The helper owns snippet selection and returns preselected bounded snippets. The projection runner must not receive larger hydrated transcript chunks than Multica is allowed to persist.

Snippet selection is request-type driven, not free-form. Initial request types should be a small enum such as `client_identifier_review`, `sensitive_identifier_review`, `hermes_topic_evidence`, and `compliance_redaction_review`. The helper selects snippets according to request type and emits `selection_reason`; arbitrary natural-language prompt selection is out of scope for Phase 1.

The first live sensitive rollout supports only `client_identifier_review` and `sensitive_identifier_review`.

`hermes_topic_evidence` is present in the enum but gated. It must not go live until the Hermes lifecycle artifact, helper contract, and citation/proposal audit path are ready. `compliance_redaction_review` is also present but gated until redaction policy and reviewer action semantics are specified.

## Projection Content Policy

Allowed card content:

- Gate states, for example A4 fire `NO-GO`, Hermes Phase 0 `GO_DOCS_ONLY`, Hermes Phase 1 `NO-GO`.
- Report slugs and source paths.
- Receipt filenames and verdicts.
- Tracker row IDs, owners, statuses, and next review dates.
- Redacted operational summaries that do not identify a client, participant, source file, or source system object.
- Human assignment, review, and decision state.
- In sensitive transcript inspection mode only: approved client identifiers, sensitive identifiers, bounded transcript excerpts/snippets, derived summaries, `chunk_id`, `content_hash`, `conference_id`, and BigQuery row references needed for the internal review use case, subject to K2, consent, DSAR/deleted-state, audit logging, R7, and ADR gates.

Forbidden card content:

- Transcript text or transcript excerpts before sensitive transcript inspection gates pass.
- Full transcripts after gates pass; Multica stores bounded snippets and references only.
- Pinecone payload text, vectors, or raw metadata containing text before the Pinecone-later gate passes.
- BigQuery `conference_transcripts.text` or equivalent verbatim fields before K2, consent, DSAR/deleted-state, audit logging, R7, and ADR gates pass.
- Raw Drive file IDs, Drive URLs that expose sensitive material, or access tokens.
- Client names, `client_slug`, domains, company-specific labels, participant names, client PII, or participant PII before sensitive transcript inspection gates pass.
- Secrets, production credentials, service-account material, API keys, n8n credentials, OpenAI keys, GitHub tokens, or Pinecone keys.
- Anything that would make Multica a substitute K2 authorization surface.

K2 remains Single Brain-owned: `client_slug` is an explicit authorization fact, and `domain_key` is identity, not authorization.

Default rule: operations cards do not show client identifiers, even on explicit request. Self-hosting reduces external exposure but does not make Multica a K2 authorization surface.

Named sensitive mode: `K2-aware transcript inspection projection`. This gated design may allow AI Council Call cards to show client names, domains, `client_slug`, company-specific labels, participant names, sensitive identifiers, bounded transcript snippets, and source row references after the projection proves requester authorization, source-of-truth lineage, consent-before-hydration, DSAR/deleted-state filtering, audit logging, and revocation behavior.

## Deployment Posture

Phase 1 includes a central self-hosted Multica deployment because automatic sync requires a Multica write target.

- Self-host Multica centrally.
- Set production environment variables, including a strong random `JWT_SECRET`.
- Configure `FRONTEND_ORIGIN`.
- Restrict signup with allowlists or allowed domains.
- Disable workspace creation after bootstrap.
- Configure SMTP or Resend so verification is not log-only.
- Enable Redis-backed auth rate limiting.
- Disable analytics.
- Prefer internal/VPN exposure over public internet exposure.
- Create dedicated Multica projection credentials for card sync.
- Use separate Multica write credentials per workspace/surface: `multica-ops-projection` for the team-wide operations workspace and `multica-sensitive-projection` for the allowlisted sensitive review workspace.
- Rotate each Multica projection credential on an operator-defined cadence and immediately after suspected exposure.
- Record rotation receipts outside Multica cards; do not expose credential material in card content.
- Keep Multica deployment state outside the Single Brain repository.
- The repository may contain a runbook and non-secret config template only.
- Actual instance URL, workspace IDs, project IDs, API token metadata, secret locations, and rotation receipts must live in the operator-approved secret/ops store, with only redacted references in repository docs.
- Use a split secret/ops store model for Multica Phase 1.
- Runtime secrets live in the host-level environment or secrets manager used by the self-hosted Multica deployment and projection adapter.
- Human ops records live in 1Password/shared vault or an equivalent encrypted ops store: instance URL, workspace/project IDs, token metadata, owner, rotation cadence, revocation path, and rotation receipts.
- Repository docs contain only redacted references and non-secret config templates.

Do not store production substrate credentials in Multica `custom_env`; Multica documentation states custom environment values are stored in plaintext in the server database. The plan now expects two credential classes: the Multica write credential used by the projection adapter, and separately gated production substrate read credentials. BigQuery, Pinecone, Drive, n8n, OpenAI, GitHub, or service-account access each requires a dedicated least-privilege credential design with rotation and receipt-backed review.

## Implementation Boundary

These items are in scope only after `/co-validate` clears this revised automatic-sync design and the operator authorizes implementation:

- `scripts/sb_multica_projection.py`
- `config/multica_projection.yaml`
- Multica self-host deployment runbook or deployment notes
- Multica projection credential wiring through an uncommitted runtime secret mechanism
- Projection receipt schemas and tests for dry-run output, redaction, deterministic keys, field ownership, no hard deletes, and fail-closed policy scans
- Production substrate credential design and inventory
- Production substrate read-credential wiring after ADR/security approval

These items remain explicitly out of scope until a later approval:

- Multica agent creation
- Multica CLI/daemon rollout
- `local_directory` attachment
- Autopilot/webhook setup
- GitHub integration status automation
- Any production substrate write credential

## Review Gates

Before any PR:

- `/grill-with-docs` confirms the terminology and placement.
- `/co-validate` returns a non-blocking verdict for the documentation plan.
- `git diff --check` passes.
- `git status --short --branch` confirms only intended files are in scope.

PR split:

- **PR 1: plan and governance only.** Includes this report, `reports/INDEX.md`, and `CONTEXT.md`. No ADR, runtime adapter, deployment files, credentials, or live Multica writes unless the operator explicitly expands PR 1 scope.
- **PR 2a: Multica self-host deployment first, if split.** Includes deployment runbook/notes, production env hardening, workspace bootstrap, Multica write-target discovery, and Multica projection credential handling. No projection adapter and no production substrate credential wiring.
- **PR 2b: projection adapter second, if split.** Includes `scripts/sb_multica_projection.py`, `config/multica_projection.yaml`, dry-run/live-write behavior, deterministic card keys, field ownership rules, receipt schemas/tests, and no production substrate credential wiring.
- **Combined PR 2 is allowed only if live writes are gated behind dry-run approval.** The deployment target, credential model, workspace/project IDs, and card schema must be documented before adapter live-write mode is enabled.
- **PR 3: production substrate credentialed projection.** Includes the ADR, credential inventory, read-only credential wiring, rotation procedure, security/R7 review receipts, BigQuery-first substrate read path, and `K2-aware transcript inspection projection` controls.

ADR posture: an ADR is required before live production substrate credential wiring because making Multica a gated sensitive transcript inspection surface is hard to reverse, surprising without context, and a real tradeoff. Do not include the ADR in the current docs-only PR unless the operator explicitly expands that PR's scope. Otherwise create the ADR in PR 3 or in a small ADR-only PR immediately before PR 3.

Before each PR/Greploop:

- Create a clean branch from `main`, not the current WF-11/A4 branch.
- Confirm or establish the GitHub remote default branch, because the remote currently appears to have no visible default branch or refs.
- Use one commit per file.
- Run `/greploop` only after the PR exists and co-validation is non-blocking.

Greploop exit condition:

- Stop when Greptile reaches `5/5` with zero unresolved comments, or after five iterations.

## Acceptance Criteria

This plan is complete when:

- The report exists and is registered in `reports/INDEX.md`.
- `CONTEXT.md` defines `multica_operations_projection`.
- ADR is created before any live production substrate credential wiring.
- Runtime adapter/config files are created only after this revised sync design passes `/co-validate` and receives explicit implementation approval.
- Multica deployment and Multica projection credential handling are documented and gated before live writes.
- Production substrate read credentials are designed, inventoried, rotated, and gated before use.
- No production substrate write credentials, daemon setup, agent setup, or local-directory attachment are created.
- `/grill-with-docs` and `/co-validate` find no activation blocker for the automatic-sync plan.
- The next step remains gated review, not implementation.

## References

- [Multica repository](https://github.com/multica-ai/multica)
- [Multica self-host quickstart](https://multica.ai/docs/self-host-quickstart)
- [Multica environment variables](https://multica.ai/docs/environment-variables)
- [Multica project resources](https://multica.ai/docs/project-resources)
- [Multica agents](https://multica.ai/docs/agents-create)
- [Multica autopilots](https://multica.ai/docs/autopilots)
