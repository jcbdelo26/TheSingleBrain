# Counsel Email Package

**For**: joshdelos@ to send to outside counsel
**Purpose**: Get sign-off on (1) calendar disclosure text, (2) privacy policy additions, (3) DSAR intake — before client/prospect meetings get auto-recorded by our internal AI tool
**Created**: 2026-04-14 (rewritten to be concise and conversational)

---

## How to Send

1. Open Gmail (as joshdelos@)
2. Compose to your counsel
3. Subject + body below — copy everything between the `--- BEGIN ---` / `--- END ---` markers
4. Replace `[counsel name]` and `[your name]`
5. Send

---

## Subject

```
Quick privacy review for our internal AI rollout — about an hour of your time
```

---

## Email Body

```
--- BEGIN ---

Hi [counsel name],

We're rolling out an internal AI tool that summarizes our meeting
recordings, transcripts, Slack threads, and CRM notes — for our team's
own use. No third-party sharing, no model training (Google and OpenAI
both prohibit it under enterprise terms).

Before we turn it on for any meeting that includes a client or prospect,
I need your sign-off on three short items below. About an hour of your
time. Holding the rollout on this — ideal turnaround a week, hard cap
two weeks. Happy to do a 30-min call instead if that's faster for you.


1) CALENDAR INVITE DISCLOSURE

Added to the event description (no attendee re-notification email):

  This meeting may be recorded, transcribed, and summarized using
  AI tools (Google Meet auto-recording, Google Gemini for Workspace).
  Recordings and summaries are processed internally for customer
  success, deal tracking, and meeting summaries — not shared
  externally.

  If you'd prefer not to participate, email
  privacy@chiefaiofficer.com before the meeting. For data subject
  requests (access, deletion), same email.

→ Strong enough for CalECPA, BIPA, GDPR consent? Or do we need
  explicit "by joining you consent" language?


2) PRIVACY POLICY ADDITIONS (chiefaiofficer.com/privacy)

a) AI processing — We use Google Gemini and OpenAI to summarize and
   index meeting content, Slack messages, CRM records, and internal
   documents. Internal use only. Vendors are under enterprise terms
   that prohibit using our data for training.

b) Retention — Recordings: 180 days (cold storage at 90). AI
   embeddings: duration of business relationship. Audit logs: 90 days.
   Account closure or erasure request: deletion within 30 days.

c) Subject rights — Access, rectification, erasure, restriction,
   portability, objection. Contact privacy@chiefaiofficer.com; we
   respond within 30 days.

d) GDPR legal basis — Clients: contract performance (Art. 6(1)(b)).
   External attendees on prospect calls: consent (Art. 6(1)(a), via
   the disclosure above). Internal employee meetings: legitimate
   interests (Art. 6(1)(f)), with carve-outs for legal/HR/privileged
   conversations (separate internal policy, not in scope here).

e) Cross-border transfer — NEED YOUR INPUT. Our processors (Google,
   OpenAI, Pinecone) are US-based. We have a few EU prospects in
   pipeline. SCCs? Adequacy? What do you recommend?

→ Anything missing for CCPA? Any clause you'd substantially rewrite?
  Are 180-day recording retention and "duration of relationship" for
  embeddings defensible?


3) DSAR INTAKE

Single channel: privacy@chiefaiofficer.com (alias to me). I
acknowledge in 3 business days, locate records, fulfill the request,
reply with confirmation within 30 days.

→ Sufficient for GDPR Art. 12 at our scale (~50 employees, ~200
  active external contacts), or do we need a formal portal? Identity
  verification before processing?


Thanks,
[your name]

--- END ---
```

---

## After Counsel Replies

| Response | Action |
|----------|--------|
| "Looks good" | Save email/memo as PDF → file in Drive `/Legal Records/Privacy Policy v2 [date].pdf` → mark Step 3 done |
| "Looks good with edits" | Apply edits → send revised version → ask for explicit sign-off on revision |
| "Let's discuss" | Schedule a 30-min call (faster than written review) |
| Silence > 1 week | Polite follow-up |
| Silence > 2 weeks | Call them |

When sign-off is received, three things land:

1. Update privacy policy at chiefaiofficer.com/privacy (use approved language, bump revision date)
2. Set up `privacy@chiefaiofficer.com` alias in Admin Console → Apps → Gmail → Routing
3. File the signed sign-off PDF in Drive

---

*Counsel email package v2.0 — 2026-04-14. Rewritten to be concise and conversational. Original v1.0 in git history (commit 04846ef) if needed.*
