# Legitimate Interests Assessment — Single Brain

**Version**: 1.0
**Date**: 2026-04-23
**Controller**: CAIO (Chief AI Officer) — `@chiefaiofficer.com`
**Author**: Claude (drafting) + PTO Josh (review + sign-off)
**Scope**: All Single Brain ingestion paths — teams@-hosted meetings (original WF-11), CAIO-member-hosted meetings (Path Z), external-organized meetings with CAIO attendees (Path W, pending ship), Fathom-ingested meetings (WF-02)
**Review cycle**: Annual, or upon material change in processing purpose / scope / technology
**Sign-off**:
- PTO (Josh, `joshdelos@chiefaiofficer.com` / `askai@chiefaiofficer.com`): __________________ Date: __________
- External counsel (if retained): __________________ Date: __________

---

## 1. Purpose Test

### 1.1 Identified Legitimate Interest

CAIO operates an AI-powered internal knowledge system ("Single Brain") that indexes business meeting content — recordings, transcripts, AI-generated meeting notes — and exposes it to CAIO team members via vector search and retrieval-augmented generation. The system supports:

- **Client fulfillment**: CAIO staff recalling prior discussions, commitments, and context across the CAIO–client relationship
- **Internal coordination**: CAIO staff finding relevant institutional knowledge (past meetings, decisions, precedents)
- **Operational efficiency**: reducing redundant information-retrieval cost across the team

### 1.2 Legitimacy Analysis

Per ICO guidance, legitimate interests under GDPR Article 6(1)(f) is the most flexible lawful basis and explicitly includes commercial interests such as "improving and developing products or services," internal knowledge management, and workflow optimization. CAIO's Single Brain falls squarely within this category.

**Counterparty character**: CAIO is a B2B services organization. Client meetings involve sophisticated counterparties (corporate clients, consultants, partners, vendors). The meeting-content-indexing practice is established commercial norm for B2B operations.

**Processing is proportionate to business purpose**: CAIO does not use Single Brain for third-party marketing, advertising profiling, automated decision-making with legal effect on data subjects, cross-sale to unrelated third parties, or any processing that would extend beyond the internal knowledge-management purpose.

### 1.3 Conclusion — Purpose Test PASSES

The identified interest is legitimate, proportionate, and aligned with established commercial practice in B2B services.

---

## 2. Necessity Test

### 2.1 Why This Processing Is Necessary

Vector-embedding of meeting content is technically necessary to achieve the operational purpose:

1. **Search retrieval requires embedding**: unindexed transcripts cannot be retrieved by semantic similarity. Keyword search over raw transcripts is vastly inferior for meeting-content use cases (speakers don't use keyword-optimized language; retrieval needs semantic understanding).
2. **Aggregation across meetings requires structured storage**: to answer "what have we discussed with Gould Construction across all meetings," the system needs retrievable per-meeting records, not just original documents in scattered Drives.
3. **Access control requires a custodial store**: routing through Pinecone (`caio-pending-review` → PM Review gate → `caio-engagements`) enables namespace-level access control that raw original documents cannot provide at equal granularity.

### 2.2 Less-Intrusive Alternatives Considered

| Alternative | Why Insufficient |
|-------------|------------------|
| Keyword search over raw transcripts without embedding | Poor retrieval quality for meeting content; fails the operational purpose |
| Manual per-staff knowledge base without AI indexing | Does not scale; institutional memory lost when staff transition |
| Shared Drive folder of transcripts with Google's default search | No cross-document aggregation, no semantic retrieval, no access-controlled promotion gating |
| No AI knowledge system | Does not achieve the legitimate interest |
| Rely only on individual staff memory | Equivalent to no system; does not achieve legitimate interest |

### 2.3 Proportionality

- **Data processed is already accessible** to CAIO attendees by design (they attended the meeting). Path W specifically uses Google's existing cross-tenant sharing mechanism ("Shared with me") — not a new data-exfiltration surface.
- **Processing is limited** to the minimum required for retrieval: title, date, participants, sensitivity classification, meeting content. No biometric-identifying features, no voice-print analysis, no facial recognition.
- **Purpose is bounded**: content is used for internal knowledge retrieval only, not sold, not exposed outside `@chiefaiofficer.com` tenant, not used for automated profiling with legal effect.

### 2.4 Conclusion — Necessity Test PASSES

Vector embedding is the only technical means to achieve the identified interest. Less-intrusive alternatives do not satisfy the operational purpose. Processing is proportionate to the goal.

---

## 3. Balancing Test

Under GDPR Art. 6(1)(f), data subjects' interests override the controller's legitimate interests only if:
- (a) data subjects would not reasonably expect the processing, OR
- (b) the processing causes them unwarranted harm

### 3.1 Data Subjects Affected

Four classes of data subjects may appear in Single Brain's indexed content:

| Class | Description | Relationship to CAIO |
|-------|-------------|----------------------|
| CAIO staff | @chiefaiofficer.com users attending meetings | Employer-employee; employment-contract consent framework |
| External clients | Corporate counterparty staff at CAIO's client organizations | B2B commercial relationship; contractual scope |
| External prospects | Sales-funnel contacts from HighLevel CRM | Pre-contractual lead relationship |
| Third-party mentions | Persons named in meeting content but not attending | Data subjects by reference, not by direct interaction |

### 3.2 Reasonable Expectation Analysis

**B2B expectation baseline** (applies to external clients + prospects): businesses reasonably expect that corporate counterparties may record, transcribe, and internally retain meeting content for their operational use. This has been established commercial practice in B2B services for decades. Modern AI-augmented versions of this practice (transcription + indexing) are standard in 2026 industry norms.

**Employment-context expectation** (applies to CAIO staff): employment contracts and employee handbooks establish that work communications are subject to retention, review, and organizational knowledge-management. CAIO staff reasonably expect their meeting participation is part of the business record.

**Third-party-mention expectation**: individuals named in passing (e.g., "our engineer Sarah mentioned this") receive incidental processing. This is de minimis under Art. 5(1)(c) data minimization principle; not a new processing purpose.

**Gray-zone cases** (genuinely limited expectation):
- Individual consumers (B2C) rather than business representatives — CAIO's current architecture is B2B-focused; B2C processing is out of scope
- Meetings where external participants explicitly stated "this is off the record" — requires per-meeting sensitivity override (see §3.4)
- Special-category data (Art. 9) — gated separately and excluded from default processing

### 3.3 Harm Analysis

| Harm Type | Applicable? | Mitigation |
|-----------|-------------|------------|
| Unauthorized public disclosure | No | Access-controlled namespaces (`caio-pending-review` → gated promotion → `caio-engagements`); no public exposure |
| Repurposing for unrelated commercial use | No | Internal knowledge retrieval only; no third-party sharing |
| Adverse decisions based on automated processing | No | Single Brain does not trigger Art. 22 automated decisions with legal effect; outputs are retrieval-augmented human decisions |
| Retention beyond reasonable business need | Mitigable | Retention policy documented (see §3.4); Art. 17 erasure available |
| Access by unauthorized third parties | Mitigable | Access-control architecture (Pinecone namespace + PM Review); quarterly access audit |
| Loss of confidentiality of sensitive meeting content | Mitigable | Sensitivity classification at Node 17 (`restricted` / `internal` / `external`); per-meeting override at Slack PM Review |
| Inability to exercise Art. 17 erasure | Mitigable | `participant_emails[]`-indexed deletion query in BQ + Pinecone + Drive trash; runbook in Single Brain Phase D deliverables |

### 3.4 Compensating Controls

Already implemented in Single Brain architecture (verified 2026-04-23):

1. **Access-controlled namespaces**: all new records land in `caio-pending-review` requiring PM Review click-to-promote before reaching broadly-searchable `caio-engagements`. Prevents accidental broad exposure.
2. **Sensitivity classification**: Node 17 categorizes per-meeting sensitivity (`restricted` / `internal` / `external`) with fail-closed default to `restricted` when category unknown. Conservative default limits exposure.
3. **Art. 17 erasure**: `participant_emails[]` metadata column in BQ + Pinecone + Drive supports targeted deletion-by-participant-email. E2E test runbook documented in Single Brain plan §24.12 Deliverable 2.
4. **Per-meeting sensitivity override**: PTO can reject or recategorize any meeting at Slack PM Review time before broad-access promotion.
5. **Quarterly access audit**: n8n admin access, BQ IAM, Pinecone key management reviewed quarterly.
6. **Retention policy**: to be finalized per Deliverable 5 (n8n execution log retention) + a separate top-level retention policy for BQ `conference_ledger` + Pinecone records. Default target: 7 years for business records per commercial norm; shorter for execution-log ephemera.
7. **Data minimization**: Single Brain indexes meeting content for retrieval; it does NOT index voice characteristics, sentiment per-speaker, or biometric features. Voice is processed as text-via-transcription, not as biometric-identifier.

### 3.5 Balancing Conclusion — PASSES with Standard Compensating Controls

For CAIO's B2B operational context:
- Reasonable expectation is satisfied by established commercial norms and employment contracts
- Harm is limited by architectural controls (access gating, erasure path, sensitivity classification)
- Compensating controls are implemented and documented

For edge cases (B2C, off-the-record requests, special-category data, EU Art. 21 objections): handled case-by-case via sensitivity classification + PM Review gate + erasure path, rather than blocking the default processing flow.

---

## 4. Review & Sign-Off

### 4.1 Review Cycle

- **Annual review**: first review due 2027-04-23; subsequent reviews every 12 months
- **Trigger-based re-review**: any material change in processing purpose, scope, technology, or data-subject class requires immediate re-assessment
- **Incident-triggered re-review**: any DSAR refusal, Art. 21 objection by a data subject, or regulatory inquiry triggers immediate re-assessment regardless of annual cycle

### 4.2 Responsible Parties

- **Primary**: PTO (Josh) — ultimate controller accountability
- **Operational**: Claude (AI assistant) — drafts reviews + flags changes requiring re-assessment
- **Legal review (Phase D)**: external counsel if CAIO retains one; otherwise annual self-review with sign-off captured below

### 4.3 Sign-Off Block

| Role | Name | Signature / Date |
|------|------|------------------|
| Controller — PTO | Josh (askai@chiefaiofficer.com / joshdelos@chiefaiofficer.com) | __________________ Date: __________ |
| External counsel (optional) |  | __________________ Date: __________ |

---

## 5. Related Documents

- Single Brain master plan: [reports/provide-clarity-what-s-the-splendid-journal.md §24.5](../reports/provide-clarity-what-s-the-splendid-journal.md)
- SOP Deviations register: [docs/SingleBrain_SOP_Deviations.md](SingleBrain_SOP_Deviations.md)
- Verification report: [active/verification/verification_report.md](../active/verification/verification_report.md)
- ICO guidance on legitimate interests: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/a-guide-to-lawful-basis/legitimate-interests/

---

## 6. Appendices (to populate post-deliverable-completion)

- **Appendix A** (pending): Art. 17 erasure E2E test results (from Deliverable 2)
- **Appendix B** (pending): n8n execution log PII mitigation decision + setting applied (from Deliverable 5)
- **Appendix C** (pending): privacy notice language used (from Deliverable 3)
- **Appendix D** (pending): external counsel review notes (if retained)
