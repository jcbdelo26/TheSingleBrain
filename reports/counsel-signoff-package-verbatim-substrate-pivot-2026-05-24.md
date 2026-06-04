# Counsel Sign-Off Package — Verbatim Substrate Pivot

**Date prepared**: 2026-05-24
**Operator**: Josh Delos (ChiefAIOfficer)
**Substrate plan**: `reports/we-want-to-plan-modular-lollipop.md`
**SOP Deviation register entry (proposed)**: #11
**Counsel response deadline (recommended)**: 2-8 weeks from receipt

---

## Executive Summary (for counsel one-page read)

ChiefAIOfficer's "Single Brain" substrate platform is reversing a 2026-05-07 architectural decision (the "v5 pivot") because the prior assumption — that Google Drive provides durable archival storage for meeting transcripts — has been empirically falsified. Google Workspace deletes Drive copies of meeting recordings after **180 days** (per Admin Data Handling Guide §202), creating a rolling per-meeting time-to-live (TTL) that will silently expire historical verbatim content.

To preserve meeting verbatim transcripts as substrate-owned content, the plan introduces:

1. A new BigQuery table `high-bee-492616-f4.single_brain_audit.conference_transcripts` storing word-for-word verbatim chunks
2. A new Pinecone vector namespace `caio-engagements-transcripts` providing semantic retrieval over those chunks
3. A new substrate primitive `client_scope_assignments` mapping conferences to authorization clients

Retention policy is **indefinite by operator decision** (with DSAR-tombstone + content-hash legal-hold rails). New ingest is gated by an "affirmative-US classification" filter; non-US-attendee conferences are deferred pending counsel review. The plan is structured so US-classified work proceeds during counsel review (HYBRID mode); only the deferred-set release waits on counsel sign-off.

**Counsel is asked to review and approve** the legal basis for indefinite retention + retroactive backfill of historical meetings under GDPR, CalECPA, BIPA, and CCPA.

---

## Counsel Sign-Off Checklist

The plan requires counsel review of the following **five distinct items**. Counsel may approve, reject, or conditionally approve each independently. The plan's U17 entry handles 5 counsel-response outcomes (A: pure approve, B: pure reject, C: conditional with substrate amendment, D: conditional with operational constraint, E: time-bounded approval, F: escape hatch for novel conditions).

### Item 1 — Indefinite Retention Lawful Basis (GDPR Art 5, 6, 13/14, 17)

- **Retention period**: Indefinite (no scheduled auto-deletion of verbatim content in BigQuery)
- **Lawful basis claimed**: GDPR Art 6(1)(f) legitimate interests (basis of business-critical knowledge retention for operational continuity, audit, and client deliverable substantiation)
- **Storage limitation principle (Art 5(1)(e))**: addressed via DSAR-tombstone mechanism + per-client retention override on `client_folder_registry.verbatim_retention_days` (default NULL = indefinite; per-client override allowed)
- **Data-subject rights (Art 13/14)**: addressed via published Admin Data Handling Guide §7.1 (operator commits to update per counsel guidance)
- **Erasure (Art 17)**: addressed via 30-day DSAR SLO (R7 P10 + U5); soft-delete tombstone + content-hash legal-hold

**Counsel asked**: Is indefinite retention with these mitigations defensible under GDPR Art 5 storage limitation, or must we adopt a finite period (e.g., 7 years matching `hermes_audit` retention)?

### Item 2 — BIPA Compliance for Voiceprints / Biometric Identifiers (BIPA §15)

- **Scope question**: meeting transcripts are text-only (NOT audio recordings). Voiceprints / speaker-embedding biometric identifiers are NOT extracted at any plan stage.
- **Risk if scope drifts**: if a future amendment introduces speaker-embedding extraction, BIPA §15(a) requires a written retention/destruction schedule. Current plan posture: scope drift is gated by SOP Deviation discipline.

**Counsel asked**: Is text-only verbatim transcript (with speaker labels as attribution text, NOT biometric embeddings) outside BIPA §15 scope? Confirm that the plan's no-biometric-extraction commitment is sufficient.

### Item 3 — Affirmative-US Classification Algorithm + Per-Conference Operator Override

- **Default classification**: a conference is classified as US-eligible if ALL attendee email domains appear on a positive-confirmed-US-domain list (curated by operator, maintained in `client_folder_registry.us_confirmed_domains` JSON array). Unknown / EU / non-US domains default to DEFERRED state.
- **Operator override**: operator can mark any conference as `residency_override_status='operator_flagged_non_us'` via Slack slash command, forcing deferred-set quarantine even if all domains are US.
- **Conservative posture**: NULL `residency_override_status` is treated as "auto-classified by domain only" — counsel-defensible posture documented as "best-effort under available operator knowledge."

**Counsel asked**: Is the affirmative-US classification algorithm + per-conference operator override + DEFERRED-state quarantine for non-US sufficient under GDPR for live ingest? Are there additional attestation requirements you require before US-classified ingest proceeds?

### Item 4 — Retroactive Backfill of Pre-Apr-2026 Meetings

- **Issue**: Google Meet introduced mandatory in-meeting consent prompts in April 2026. Pre-Apr-2026 attendees never received the prompt. The U9 backfill mechanism could retroactively ingest these meetings into substrate.
- **Mitigation**: U6 Admin Data Handling Guide §7.2.1 amendment documents the retroactive consent gap explicitly. U9 backfill workflow gates pre-Apr-2026 meetings with non-US-domain attendees into DEFERRED-state quarantine (separate from forward-ingest deferral).
- **Pre-Apr-2026 all-US-attendee meetings**: plan currently treats these as eligible for backfill per affirmative-US classification.

**Counsel asked**: Is GDPR Art 6(1)(f) legitimate-interests basis sufficient for retroactive backfill of pre-Apr-2026 EU-attendee meetings? If no, the DEFERRED-state quarantine is the safe path; confirm.

### Item 5 — Apr-2026 In-Meeting Consent-Decline Metadata Propagation

- **New Workspace behavior**: post-Apr-2026, individual attendees can decline being recorded/transcribed mid-meeting. The decline status appears in Workspace metadata.
- **Substrate handling**: R7 P9 (new privacy compliance rule) requires `participant_consent_map` JSON field on every conference_transcripts row, populated from the Workspace consent-decline metadata. Hermes (the downstream consumer agent) treats decliners' utterances as redacted at runtime.
- **Pre-substrate compliance**: U17 backfill workflow defers any conference whose Workspace metadata indicates any attendee decline until counsel review.

**Counsel asked**: Is the `participant_consent_map` propagation + runtime redaction posture sufficient for honoring the Apr-2026 consent-decline signal? Should we treat any decliner-present meeting as fully unrecordable, or is per-utterance redaction acceptable?

---

## Attached Artifacts (referenced from this package)

The plan file and its supporting artifacts are the substantive content for counsel review:

1. **Substrate plan**: `reports/we-want-to-plan-modular-lollipop.md` (1,203 lines) — full 16-PR-unit decomposition + Hermes handoff + 5-lens execution-tree review
2. **ADR-0002** (to be authored as part of UG governance bundle): `docs/adr/0002-substrate-owns-verbatim-drive-ephemeral.md`
3. **Charter §10.2.1 amendment** (to be authored as part of UG governance bundle): `docs/SingleBrain_Substrate_Charter_v0.md` §10.2.1
4. **SOP Deviation #11** (to be authored as part of UG governance bundle): `docs/SingleBrain_SOP_Deviations.md` Deviation #11 entry
5. **Admin Data Handling Guide §2/§7.1/§7.2.1 amendments** (U6): `docs/SingleBrain_Admin_Data_Handling_Guide.md`
6. **R7 P9-P13 extension** (U5): `.claude/agents/privacy-compliance-checker.md`
7. **U17 Affirmative-US classification + counsel-state-machine spec**: `reports/affirmative-us-classification-counsel-gate.md`

---

## Counsel Response Format Requested

Per the plan's U17 5-state machine, counsel response should map to one of the following:

- **State A — Pure approve**: "Approve all 5 items as-spec'd."
- **State B — Pure reject**: "Reject indefinite retention; revert to v5 pivot."
- **State C — Conditional approval requiring NEW substrate field**: "Approve, but require new substrate field X enforcing condition Y."
- **State D — Conditional approval with operational constraint**: "Approve, with operational constraint Z (e.g., monthly touchpoint, periodic audit, etc.)."
- **State E — Time-bounded approval**: "Approve for N days; re-review required."
- **State F — Operator-judgment-required escape hatch**: "Approve only under conditions outside the named states."

Per-item independence is allowed: e.g., approve Item 1 + Item 2 + Item 3, reject Item 4, time-bounded approve Item 5. Counsel may also flag conditions we haven't anticipated; plan absorbs novel conditions via State F escape hatch.

---

## Timeline & Operating Mode During Counsel Review

- **Counsel-review window**: 2-8 weeks (counsel-determined)
- **During counsel review**: substrate operates in HYBRID mode (per plan Q3 resolution). US-classified ingest proceeds with full WF-11 + backfill. Non-US-classified ingest deferred to quarantine pending counsel sign-off. No verbatim content is shared externally during this window.
- **Plan spec authoring**: continues during counsel review (Wave A spec PRs are doc-only and do not constitute substrate mutation)
- **Apply work**: fires for US-classified conferences only until counsel returns

---

## Reversal Path if Counsel Rejects

Per SOP Deviation #11 reversal-path:

- Backfill workflow halts immediately
- BigQuery `conference_transcripts` rows soft-deleted via tombstone (NOT hard-delete — preserves audit trail of what was deleted and why)
- Pinecone `caio-engagements-transcripts` records purged
- Substrate reverts to v5 pivot for new ingest (no verbatim, summaries only)
- SOP Deviation #11 status flips to `counsel-rejected` with documented rollback
- Hermes (downstream consumer agent) loses verbatim citation capability; falls back to summary-only recall

This reversal is **functionally one-way** in the sense that re-ingest from Drive after rejection is not possible — many Drive Docs will have expired during the counsel-review window. However, the substrate itself can return to v5 pivot operating mode without further compliance exposure.

---

## Operator Contact

For questions, clarifications, or supplementary materials:

- **Josh Delos**, ChiefAIOfficer
- Email: josh@chiefaiofficer.com

---

## Sign-Off

By signing below, counsel acknowledges review of the 5 items above and confirms the response state (A-F per the 5-state machine).

**Counsel name**: ____________________
**Date**: ____________________
**Response state**: ____________________
**Conditions (if State C/D/E/F)**: ____________________
**Signature**: ____________________
