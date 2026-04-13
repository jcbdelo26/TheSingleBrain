# Counsel Email Package — Single Brain Privacy Review

**For**: joshdelos@ to send to outside business counsel
**Purpose**: Get sign-off on (1) consent disclosure text, (2) privacy policy additions, (3) DSAR intake process before Single Brain ingests external-attendee meeting recordings
**Time-sensitive**: Blocking WF-11 activation; ideal 1-week turnaround, hard limit 2 weeks
**Created**: 2026-04-14

---

## How to Use This Document

1. Open your email client (Gmail as joshdelos@)
2. Compose new email to your business counsel
3. Copy the **Subject** line below into the subject field
4. Copy everything in the **Email Body** section (between the `--- BEGIN EMAIL BODY ---` and `--- END EMAIL BODY ---` markers) into the body
5. Customize the bracketed `[counsel name]` and `[your name]` placeholders
6. Send

Counsel will reply with one of: "looks good", "looks good with edits", or "let's discuss." See the runbook Section 3.3 for handling each.

---

## Subject

```
Privacy policy + meeting consent review for Single Brain AI rollout — 1-2 hours of your time
```

---

## Email Body

```
--- BEGIN EMAIL BODY ---

Hi [counsel name],

We're rolling out an internal AI system called Single Brain that ingests our
Google Meet recordings, transcripts, and AI-generated meeting summaries
(via Google Gemini for Workspace), plus our Slack messages and CRM data.
The system is internal-only — no third-party sharing, no model training.
Used for customer success monitoring, deal progression tracking, and
internal knowledge management.

I need your sign-off on three things before we activate it for any meeting
that includes external attendees (clients, prospects):

  1. CONSENT DISCLOSURE TEXT — to be appended to calendar invites for
     external-attendee meetings (injected into event description, NOT a
     re-notification email)

  2. PRIVACY POLICY ADDITIONS — five new clauses to add to
     chiefaiofficer.com/privacy covering AI processing, retention, data
     subject rights, GDPR legal basis, and cross-border transfer

  3. DSAR (data subject request) intake process — proposal: a
     privacy@chiefaiofficer.com email with 30-day SLA. Confirm this meets
     GDPR Article 12

All drafts are below. Budget: 1-2 billable hours for review + 1 round of
edits. Please flag anything you'd materially change. Time-sensitive — we're
holding the system rollout on your sign-off. Ideal turnaround: 1 week.
Hard limit: 2 weeks.

Background context (optional reading):
- Google Workspace was upgraded to Business Plus on 2026-04-13, which
  enables domain-wide auto-recording, auto-transcription, and Gemini
  smart notes. Single Brain ingests these artifacts via internal n8n
  workflows into a private Pinecone vector database.
- We use OpenAI for embeddings (data not used for training per OpenAI's
  enterprise terms) and Google Gemini for Workspace for in-Meet AI
  features (data not used for training per Google's Workspace terms).
- A separate privilege carve-out policy will exempt legal@/hr@/named
  attorney meetings from auto-recording (under separate internal review).

Cheers,
[your name]

================================================================
ITEM 1 OF 3 — CONSENT DISCLOSURE TEXT (DRAFT)
================================================================

The following text is to be appended to the description field of all
FUTURE Google Calendar events that include any external (non-domain)
attendee. It is NOT injected into past events, and the calendar update
will use sendUpdates=none so attendees are not re-emailed.

----- DRAFT TEXT -----

This meeting may be recorded, transcribed, and summarized using
AI-assisted systems (Google Meet auto-recording, Google Gemini for
Workspace). Recordings and AI-generated summaries may be processed by
ChiefAIOfficer.com's internal AI intelligence system for business
operations (customer success monitoring, deal progression, meeting
summaries). Content is not shared externally.

External participants who do not consent may opt out by notifying
privacy@chiefaiofficer.com before the meeting; upon opt-out, the
meeting's artifacts will be excluded from AI processing.

For data subject requests (access, rectification, deletion), contact
privacy@chiefaiofficer.com.

Last updated: [DATE]

----- END DRAFT TEXT -----

QUESTIONS FOR COUNSEL:

  Q1.1 — Is this disclosure sufficient under CalECPA (California's two-party
  consent rule for electronic communications)?

  Q1.2 — Is this disclosure sufficient under BIPA (Illinois Biometric
  Information Privacy Act) given that voice in recordings is potentially
  biometric data?

  Q1.3 — Is this disclosure sufficient under GDPR Article 7 (consent
  requirements) for EU-based external attendees?

  Q1.4 — Should we use stronger language ("by attending this meeting you
  consent to recording") versus the current language (informational
  notice with opt-out path)?

  Q1.5 — Should the disclosure also note the retention period (180 days
  for recordings)?

================================================================
ITEM 2 OF 3 — PRIVACY POLICY ADDITIONS (DRAFT)
================================================================

The following five clauses to be added to the public privacy policy at
chiefaiofficer.com/privacy. Existing privacy policy stays in place; these
are additions.

----- DRAFT CLAUSE 2.1: AI Processing Disclosure -----

We use AI-assisted tools (Google Gemini for Workspace, OpenAI) to
summarize, index, and query meeting content, Slack messages, CRM records,
and internal documents. These tools process data for internal business
operations only. No AI-processed content is shared with third parties or
used to train external models. Specifically:
  - Google Gemini operates under Google Workspace terms which prohibit
    use of customer data for model training
  - OpenAI operates under enterprise terms which prohibit use of API data
    for model training
  - Our internal AI agents access processed data via a permission-controlled
    interface; no agent has unrestricted database access

----- DRAFT CLAUSE 2.2: Retention Terms -----

Meeting recordings: retained 180 days, with archive to cold storage at
day 90.
AI-generated embeddings (Pinecone vector database): retained for the
duration of the business relationship with the relevant client.
Query audit logs (BigQuery): retained 90 days.
Upon account closure or data subject erasure request, all artifacts
across all systems are deleted within 30 days.

----- DRAFT CLAUSE 2.3: Data Subject Rights -----

You have the right to:
  (a) Access — request a copy of personal data we hold about you
  (b) Rectification — correct inaccurate personal data
  (c) Erasure — request deletion of personal data ("right to be forgotten")
  (d) Restrict processing — limit how we process your data
  (e) Data portability — receive your data in a portable format
  (f) Object — object to processing on certain legal bases

To exercise any of these rights, contact privacy@chiefaiofficer.com.
We respond within 30 days as required by GDPR Article 12.

----- DRAFT CLAUSE 2.4: Legal Basis (GDPR Article 6) -----

We process personal data under the following lawful bases:
  - Current clients: GDPR Art. 6(1)(b) — performance of contract
  - External attendees on prospect/sales calls: GDPR Art. 6(1)(a) —
    explicit consent (provided via meeting disclosure language)
  - Internal employee meetings: GDPR Art. 6(1)(f) — legitimate interests
    (subject to our internal privilege carve-out policy which exempts
    legal, HR, and other privileged communications)

----- DRAFT CLAUSE 2.5: Cross-Border Data Transfer -----

[NEEDS COUNSEL INPUT]

Personal data may be processed by service providers located in the
United States (Google Cloud, Pinecone, OpenAI, Anthropic). For data
subjects in the European Economic Area (EEA) or United Kingdom, transfers
are made under [Standard Contractual Clauses / adequacy decision /
other mechanism — TBD by counsel].

QUESTIONS FOR COUNSEL:

  Q2.1 — Is the AI processing disclosure (Clause 2.1) sufficient, or do
  you want stronger guarantees against secondary use?

  Q2.2 — Are the retention periods (Clause 2.2) appropriate? Is 180 days
  for recordings defensible? Should we reduce to 90 days?

  Q2.3 — For Clause 2.5 (cross-border transfer), what mechanism do you
  recommend? We have a small but non-zero number of EU-based prospects
  in our pipeline.

  Q2.4 — Should we add a clause about automated decision-making (GDPR
  Art. 22)? The system surfaces summaries to humans but doesn't make
  decisions automatically.

  Q2.5 — Anything missing for CCPA compliance? (We have California
  resident attendees on calls.)

================================================================
ITEM 3 OF 3 — DSAR INTAKE PROCESS (PROPOSED)
================================================================

We propose a dedicated email channel: privacy@chiefaiofficer.com,
routing to joshdelos@chiefaiofficer.com (privacy lead).

PROCESS:

  1. Requester emails privacy@chiefaiofficer.com with subject
     "DSAR Request - [type]" where type is access / deletion /
     rectification / restriction / portability

  2. Privacy lead acknowledges receipt within 3 business days

  3. Privacy lead runs query against:
       - BigQuery query_audit table (who queried what)
       - Pinecone via participant_emails[] $in filter
         (locates all records mentioning the requester)

  4. For access: produce a copy of all data records
     For deletion: delete from Pinecone, BigQuery, and any pending-review
       queue
     For rectification: identify records, apply correction, log in audit
     For restriction: tag records as restricted, exclude from agent queries
     For portability: produce data in JSON or CSV format

  5. Privacy lead replies with confirmation + evidence of action within
     30 days (per GDPR Art. 12)

QUESTIONS FOR COUNSEL:

  Q3.1 — Is privacy@chiefaiofficer.com (rather than dedicated DSAR
  portal) sufficient for our scale (~50 employees, ~200 active external
  contacts)?

  Q3.2 — Do we need to verify requester identity before processing?
  If yes, what's the appropriate verification method?

  Q3.3 — Are there any DSAR types we're missing? (E.g., right to
  withdraw consent, right to lodge a complaint with supervisory
  authority?)

  Q3.4 — Should we publish a DSAR procedure document on the website,
  or is the privacy policy mention of "contact privacy@" sufficient?

================================================================
NEXT STEPS AFTER YOUR REVIEW
================================================================

Once you approve (or send back edits to incorporate):

  1. We update the public privacy policy at chiefaiofficer.com/privacy
     with the approved language, bumping the "Last revised" date

  2. We set up the privacy@chiefaiofficer.com email alias (already
     planned: Admin Console → Apps → Gmail → Routing → add alias)

  3. We file your sign-off (signed email or memo) in our Legal Records
     folder

  4. We activate the consent disclosure injection in our calendar
     workflow (WF-12) for FUTURE events with external attendees

  5. We greenlight WF-11 activation, which begins ingesting meeting
     recordings into the Single Brain system

Please confirm receipt and rough turnaround estimate. Happy to do a
30-min call to walk through if written review is faster that way.

Cheers,
[your name]

--- END EMAIL BODY ---
```

---

## Optional: Drive Folder Setup for Counsel's Reply

Before sending, create a Drive folder where the counsel response + sign-off PDF will live:

1. Drive → New Folder → name it `Legal Records / Privacy Policy v2 - 2026-04`
2. Set permissions: only joshdelos@ + counsel + (optionally) any lawyer-of-record
3. Save the folder URL — paste it into your "Legal" notes for easy access later

When counsel replies with sign-off:
1. Save their email / signed memo as PDF → upload to the folder
2. Update your master tracker: Step 3 = DONE

---

## What to Expect Back

Counsel typically responds in one of three modes. Recognize early:

| Counsel response | What to do |
|------------------|-----------|
| "All looks good, here's my sign-off" | Save the email/memo as PDF, file in Drive folder, mark Step 3 done |
| "I have a few edits — see attached redline" | Apply the edits, send revised version back, ask for explicit sign-off on the revision |
| "We should discuss" | Schedule a 30-min call. Walk through the consent text + DSAR process verbally. Written legal review is slow; calls are fast. |
| Silence > 1 week | Send polite follow-up |
| Silence > 2 weeks | Escalate (call them) |

---

*Counsel email package v1.0 — 2026-04-14. Built from runbook sections 3a, 3b, 3c. Copy this content into Gmail; do not send this Markdown file directly.*
