# Privilege Carve-Out Template (Step 4)

**For**: joshdelos@ to fill in
**Purpose**: Tell the AI system which meetings must NEVER be recorded (legal, HR, attorney calls, etc.)
**Output**: Claude will convert your responses into `config/privilege_carve_out.json` (default skeleton already created)
**Time**: ~30-60 minutes

---

## Why This Matters

If a meeting recording captures:
- A conversation with your **attorney** → you've waived attorney-client privilege
- An **HR discussion** about a performance issue → you've created discovery exposure
- An **exit interview** → potential liability + employee privacy concern
- A **disciplinary conversation** → potential employee privacy concern

The AI system MUST be told to skip these meetings entirely. The list you build here is what tells it what to skip.

**Default safety net**: Title-pattern matching is already configured. The list you build here adds *specific accounts and domains* on top of that.

---

## Step 1 — Copy This Section Into a Google Doc

Open Google Docs → New → title it `Privilege Carve-Out List - Single Brain - 2026-04-14`

Copy the structure below into the doc and fill in the bracketed `[FILL IN]` sections:

```markdown
=== EMAILS to NEVER record (one per line) ===

Add specific individual email addresses. Each meeting where this email is
an attendee will be skipped by the AI system.

Examples — replace with your reality:
  - legal@chiefaiofficer.com         [DOES THIS GROUP EMAIL EXIST? YES/NO]
  - hr@chiefaiofficer.com            [DOES THIS GROUP EMAIL EXIST? YES/NO]
  - jane.smith@my-counsel-firm.com   [your main outside attorney's specific email]
  - alex.lee@my-counsel-firm.com     [any other outside attorney you regularly meet with]
  - michael@hr-consultant-firm.com   [any HR consultant you use]
  - [your CFO's email if 1:1 meetings with you should be exempt]
  - [any other specific privileged contacts]

YOUR LIST:
  - [FILL IN]
  - [FILL IN]
  - [FILL IN]


=== ENTIRE EMAIL DOMAINS to NEVER record (one per line) ===

If you frequently meet with people from a specific external firm
(law firm, HR consultancy, etc.) where ANY person from that domain
should trigger skip, list the bare domain here.

Examples:
  - smithlawfirm.com         (matches *@smithlawfirm.com — every email
                              from this domain triggers skip)
  - hr-consultant-firm.com
  - [your accounting firm if their advice is privileged]

YOUR LIST:
  - [FILL IN — or write "NONE" if no external firms qualify]


=== TITLE PATTERNS to NEVER record ===

The DEFAULT regex is already set to catch these phrases in meeting
titles (case-insensitive):
  - "1:1" or "1on1" (one-on-one meetings)
  - "performance review"
  - "attorney-client" or "privileged"
  - "confidential HR" or "confidential legal"
  - "exit interview"
  - "disciplinary"

If you want to ADD or REMOVE anything from this list, write it here:

ADDITIONS (will be added to the default regex):
  - [FILL IN — or write "NONE"]
  - example: "board prep" if board pre-read meetings should be exempt
  - example: "compensation review" if comp meetings should be exempt
  - example: "investor call" if you don't want investor meetings recorded

REMOVALS (will be removed from the default regex):
  - [FILL IN — or write "NONE"]
  - example: "1:1" if you actually WANT 1:1 meetings recorded (some
    teams use 1:1s for normal work, not just sensitive topics)


=== PRIVILEGED CALENDARS (uncommon) ===

If your organization has a SEPARATE Google Calendar specifically for
privileged meetings (e.g., "HR Calendar" as a distinct calendar resource),
list its ID/email here. Most companies don't have this — leave blank if
you don't.

YOUR LIST:
  - [FILL IN — or write "NONE"]


=== OPTED-OUT EXTERNAL ATTENDEES ===

Leave this empty for now. As external clients/prospects opt out of
recording (via the privacy@chiefaiofficer.com email channel), their
addresses will be added here over time.

YOUR LIST: (start empty)
  - (empty)


=== EXECUTIVE 1-on-1s — POLICY DECISION ===

Some companies want CEO 1-on-1s with direct reports to be exempt from
recording (sensitive personnel conversations). Others want them
recorded for context.

YOUR DECISION: [PICK ONE]
  □ EXEMPT — CEO 1-on-1s with direct reports should NEVER be recorded
  □ RECORD — CEO 1-on-1s should be recorded like any other meeting
  □ TITLE-DEPENDENT — CEO 1-on-1s recorded UNLESS title contains specific
    keywords (e.g., "performance", "confidential")

If EXEMPT or TITLE-DEPENDENT: list your direct reports' emails here so
the rule can be applied:
  - [FILL IN if applicable]


=== ADDITIONAL NOTES OR EDGE CASES ===

Anything else the AI should know? Examples:
  - "We sometimes have joint counsel meetings with [Client X] — those
    should be skipped even if Client X's people aren't in our exempt list"
  - "Board meetings are recorded but transcript should be classified as
    restricted-tier"
  - "We have a quarterly leadership offsite — exempt from recording"

YOUR NOTES:
  - [FILL IN — or write "NONE"]
```

---

## Step 2 — Share the Doc With Claude

Once the doc is filled in:

1. In Google Docs: **Share** button (top right) → **Anyone with the link can View**
2. Copy the share link
3. Reply in your Claude session with this exact message:

```
Privilege carve-out list ready: [paste the share link here]
```

Claude will:
- Update `config/privilege_carve_out.json` with your specific values
- Draft a 1-page policy memo summarizing the rules
- Reply with the memo for your review

---

## Step 3 — Sign and File the Policy Memo

When Claude sends back the policy memo:

1. **Read it** — confirm it accurately reflects what you specified
2. **(Optional)** Share with any HR or legal counterpart for their input
3. **Print and sign** OR use DocuSign / equivalent
4. **Save the signed PDF** to a Drive folder: `/Policies/Privilege Carve-Out/2026-04-14-signed.pdf`
5. **Set a quarterly review reminder**:
   - Open Google Calendar
   - Click on a date 3 months from today (2026-07-14)
   - Title: "Quarterly review: Single Brain Privilege Carve-Out List"
   - Recurrence: Every 3 months
   - Save

---

## Step 4 — Mark Prereq 4 Done

Reply in Claude:

```
Prereq 4 done. Carve-out signed memo at: [Drive link to PDF]
```

---

## Default Config Already Created

While you're filling out the template above, Claude has already created a default skeleton at `config/privilege_carve_out.json` with:

- ✅ Empty `exempt_attendees` list (you'll populate)
- ✅ Empty `exempt_attendee_domains` list (you'll populate)
- ✅ Default `exempt_title_regex` (the title patterns from the runbook)
- ✅ Empty `exempt_calendars` list (typically stays empty)
- ✅ Empty `opted_out_emails` list (grows over time)
- ✅ `fail_closed: true` (safety default — if WF-12 errors out, treat event as exempt rather than recording it)

When you send Claude your filled-in list, the empty fields get populated. The defaults provide safe behavior even before you've filled in any specifics.

---

## Quick Decision Help

**"I don't have group emails like legal@ or hr@. What do I do?"**
→ Skip those lines. Title-pattern matching alone will catch "1:1", "performance review", etc.
The system will still work; you just won't have an extra layer of protection for unnamed legal/HR conversations.

**"My outside lawyer's email is just personal-looking, not @lawfirmname.com. What do I do?"**
→ Add their specific email to the EMAILS list. Don't add their personal Gmail domain.

**"Should I list my own email (joshdelos@) as exempt?"**
→ NO. You're an attendee on most meetings; if you're exempt, every meeting with you would be skipped.

**"What about HIPAA / PHI?"**
→ If any of your meetings discuss medical or health information, you have additional compliance obligations beyond what this list covers. Talk to counsel.

**"Can I just exempt EVERYTHING for safety?"**
→ Technically yes, but then the AI system has nothing to ingest — defeats the purpose. Be intentional about what's privileged vs. what's normal business.

---

*Privilege Carve-Out Template v1.0 — 2026-04-14. Built from runbook section 4. Fill in, share with Claude, get the policy memo back to sign.*
