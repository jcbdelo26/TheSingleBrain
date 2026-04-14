# Single Brain — Non-Technical Setup Guide

**Audience**: joshdelos@ — non-technical project owner with admin access. No coding required.
**Total active time**: ~3 hours of your work, spread across 1–2 weeks
**Companion to**: [SingleBrain_Human_Prerequisites_Runbook.md](./SingleBrain_Human_Prerequisites_Runbook.md) (the technical reference)

---

## ⏰ CURRENT STATUS — 24-Hour Propagation Wait Active

**Step 1 completed**: 2026-04-14 (afternoon) — joshdelos@ confirmed in chat
- ✅ 1.1–1.2: Admin Console navigation
- ✅ 1.3: Meet auto-recording enabled
- ✅ 1.4: Meet auto-transcription enabled
- ✅ 1.5: Smart features default set to "Workspace services"; Gemini for Workspace settings verified accessible
- ✅ 1.6: Service Status confirmed "ON for everyone" for Calendar/Drive/Gmail/Meet; Gemini bundled with Business Plus (46 active users automatically have access)

**🚫 DO NOT run Step 2 (test meeting) until 24 hours have passed.**

**Earliest time to run Step 2**: **2026-04-15 (afternoon, same time as you finished Step 1 yesterday)**

**During the wait**: continue with Step 3 (counsel email — see [SingleBrain_Counsel_Email_Package.md](./SingleBrain_Counsel_Email_Package.md)) and Step 4 (privilege carve-out — see [SingleBrain_Privilege_Carve_Out_Template.md](./SingleBrain_Privilege_Carve_Out_Template.md)).

---

## What You're Doing and Why (60 seconds)

You're turning on 4 things the AI system needs before it can start recording and indexing meetings:

1. **Tell Google to auto-record** all your Meet calls (one-time admin setup)
2. **Confirm it actually works** by running a test meeting
3. **Get your lawyer's sign-off** on the privacy disclosure language
4. **List meetings that must NEVER be recorded** (HR, legal, attorney calls)

Once you've checked all 4 boxes, ping Claude and the engineering work resumes automatically.

**One golden rule**: Start Steps 1, 3, and 4 on the SAME day. Step 3 (lawyer) takes 1–2 weeks; if you wait until Step 1 finishes you've wasted two weeks.

---

## Master Checklist — Print This and Tick As You Go

- [ ] **Step 1**: Admin Console — auto-record + auto-transcribe + Gemini smart notes all turned ON, Gemini licenses assigned to all users, 24h propagation wait done
- [ ] **Step 2**: Test meeting ran successfully, all 3 files (video + transcript + smart notes) appeared in Drive
- [ ] **Step 3**: Lawyer signed off on consent text + privacy policy + DSAR process; new privacy policy published live; `privacy@chiefaiofficer.com` email alias works
- [ ] **Step 4**: Privilege carve-out list compiled, sent to Claude, policy memo signed and filed

When all 4 are ticked → reply in your Claude session: **"Prereqs 1–4 done, proceed with Step 13+."**

---

# Step 1: Turn On Auto-Recording in Google Admin (~30 min + 24h wait)

You need: a browser, signed in as `joshdelos@chiefaiofficer.com`

## 1.1 Open the Admin Console

1. Open browser → go to **[admin.google.com](https://admin.google.com)**
2. If prompted, sign in as `joshdelos@chiefaiofficer.com`
3. You should see a dashboard with tiles for "Users", "Billing", "Reports", etc.

**If you see a different page or an error:**
- Check the top-right circle (your profile photo) — make sure it's joshdelos@, not a personal account
- If wrong account: click the circle → **Add another account** → sign in

## 1.2 Get to Meet Settings

1. In the **left sidebar**, find and click **Apps**
   - If sidebar is collapsed, click the hamburger icon **☰** at top-left to expand it
2. A submenu opens — click **Google Workspace**
3. A list of apps appears (Calendar, Drive, Gmail, Meet, etc.) — click **Google Meet**
4. You'll land on "Google Meet settings"

## 1.3 Enable Meet Auto-Recording

1. Click **Meet video settings** (one of the blue links on the page)
2. Scroll down until you see the **Recording** section (it's usually about halfway down)
3. You'll see two switches. Flip both to ON (they turn blue when ON):
   - **"Let people record their meetings"** → ON
   - **"Record meetings automatically"** → ON
4. Up at the top of the page, confirm the orange "Apply at" box says something like **"Entire Organization"** (not a sub-group). If it shows a sub-group, click **"Reset"** until it says Entire Organization.
5. Click the **Save** button at bottom right
6. Wait for the green confirmation: "Settings saved"

📷 **Take a screenshot.** You'll want this for your records.

**❗ If "Record meetings automatically" toggle is missing:** Your account isn't on Business Plus yet. Stop here and check Billing → Subscriptions → confirm "Google Workspace Business Plus" is your plan.

## 1.4 Enable Meet Auto-Transcription

Stay on the **Meet video settings** page. Scroll a bit further down.

1. Find the **Meet transcripts** section
2. Flip both toggles to ON:
   - **"Let people transcribe their meetings"** → ON
   - **"Transcribe meetings automatically"** → ON
3. Click **Save**

📷 **Take another screenshot.**

## 1.5 Enable Gemini Smart Notes (Auto-Summary)

Now go back to the main Apps menu.

1. Click the back arrow ← in the breadcrumb at the top, until you're back at **Apps → Google Workspace**
2. Click **Gemini for Google Workspace**
   - **If Gemini isn't in the list**: use the search bar at the top of Admin Console — type "Gemini" → click the result
3. Look for a section called **Smart features** or just **Features**
4. Find the toggle: **"Take notes for me in Meet"** → flip to ON
5. Click **Save**

📷 **Screenshot.**

## 1.6 Make Sure Everyone Has a Gemini License

1. In the left sidebar, click **Billing**
2. Click **Subscriptions**
3. Find the row that says **Gemini for Google Workspace**
4. Click on it
5. Click the **Licenses** tab
6. Look at the number: "X of Y licenses assigned"
   - If X = Y → ✅ done
   - If X < Y (some people missing): click **Assign licenses** → tick the people without licenses → click **Assign**

You want every user in your company to have a Gemini license, not just admins.

## 1.7 Wait 24 Hours

This is the boring part — Google needs 24 hours to push these settings to everyone's accounts.

1. **Write down the date and time** you finished steps 1.3–1.6. Example: "Started clock at 2:30pm Tuesday April 14"
2. **Do not do Step 2 before that same time tomorrow** — the test meeting will fail because the settings haven't propagated yet
3. In the meantime: **start Steps 3 and 4 below in parallel** — don't wait

## Step 1 Done When…

- Three Admin Console toggles are ON (recording, transcription, smart notes)
- Every user has a Gemini license
- 24 hours have passed since you saved the settings
- You have screenshots saved in a Drive folder like `/Admin Records/BusinessPlus-Setup-2026-04-14/`

---

# Step 2: Run a Test Meeting and Check Drive (~15 min + 30 min wait)

**Only after the 24-hour wait from Step 1.7.**

You need: someone else with a Gemini license to join you (any colleague, co-founder, etc.)

## 2.1 Schedule the Test

1. Open **[calendar.google.com](https://calendar.google.com)** as joshdelos@
2. Click the **Create** button (top-left, blue button)
3. Fill in:
   - **Title**: `WF-11 Verification Test - [today's date]`
   - **Time**: pick something starting in 5–10 minutes, ending 5 minutes after that (so a 5-minute meeting total)
   - **Add Google Meet video conferencing**: should be auto-added (Meet link appears under the title); if not, click that link to add it
   - **Add guests**: add one colleague's email
4. Click **Save**
5. When prompted "Send invitation emails?" → click **Send**

## 2.2 Run the Meeting

When the meeting time arrives:

1. Click the **Meet link** from the email invite OR from your Calendar event
2. When the Meet UI opens: allow camera + mic if asked, then click **Join now**
3. **Look for a red banner at the top: "This meeting is being recorded."** This is your first confirmation that auto-record worked. ✅
4. Once your colleague joins, **speak some sentences out loud**, e.g.:
   > "Hi, this is a test meeting to verify Single Brain auto-recording is working. We're checking that the video, the transcript, and the smart notes all show up in Drive after the meeting ends."
5. After ~3 minutes of conversation, click the **red phone-hangup button** to end the meeting properly. (Don't just close the browser tab — that may interrupt artifact generation.)

## 2.3 Check That 3 Files Appear in Drive

**Wait 15–30 minutes after ending the meeting.** (Smart notes especially can take a while.)

Then:

1. Open **[drive.google.com](https://drive.google.com)** as joshdelos@
2. In the left sidebar, click **My Drive**
3. Look for a folder called **Meet Recordings**
   - If you don't see it: type "Meet Recordings" in the search bar at the top of Drive
4. Open the folder
5. Inside there should be a sub-folder for your test meeting (named after the meeting or its date)
6. Inside that, you should see THREE files:

| 🎥 | A `.mp4` video file (the recording) | size: ~5–50 MB depending on quality |
| 📄 | A Google Doc with "Transcript" in the name | text of what you said |
| 📝 | A Google Doc with "Notes" or "Meeting notes" | the Gemini AI summary |

**All 3 present?** ✅ **Step 2 done.**

📷 Screenshot the folder showing all 3 files.

## Step 2 Troubleshooting

| What went wrong | What to do |
|----------------|-----------|
| No red "being recorded" banner appeared during the meeting | The 24h propagation wasn't long enough. Wait another 12–24 hours and re-run the test meeting. |
| Video appeared but no transcript Doc | Step 1.4 didn't apply correctly. Go back to Admin Console and re-verify the transcript toggles. |
| Video + transcript appeared but no smart notes | Either Gemini license missing for the organizer (re-check 1.6) OR Gemini setting didn't apply (re-check 1.5). |
| Files appeared in a different folder than "Meet Recordings" | Note the actual folder name and tell Claude — the AI system can be configured to look there instead. |
| Nothing appeared after 1 hour | Verify in Admin Console that the recording toggles are still ON (sometimes settings revert if there's a sync issue). Run another test meeting. |

---

# Step 3: Get Your Lawyer's Sign-Off (Start Day 1, Lasts 1–2 Weeks)

**This is the longest-pole item. Send the email today, even before Step 1 finishes.**

You need: your business lawyer's email; the email template below

## 3.1 Identify Your Counsel

This is your business lawyer / general counsel — the person you talk to about contracts, terms of service, and privacy stuff.

**If you don't have one**: hire one for this. Even a 1-hour consultation. The privacy compliance for AI-processed meeting recordings is non-trivial under CalECPA, BIPA, and GDPR. You don't want to wing it.

## 3.2 Send This Email (Copy-Paste-Customize)

**Subject**: `Privacy policy + meeting consent review for Single Brain AI rollout — 1-2 hours of your time`

```
Hi [counsel name],

We're rolling out an internal AI system called Single Brain that ingests
our Google Meet recordings, transcripts, and smart notes, plus our Slack
messages and CRM data. The system is internal only — no third-party
sharing, no model training. Used for customer success, deal tracking,
and knowledge management.

I need your sign-off on three things before we activate it for any
meeting that includes external attendees (clients, prospects):

  1. CONSENT DISCLOSURE TEXT to be appended to calendar invites for
     external-attendee meetings.

  2. PRIVACY POLICY ADDITIONS — five new clauses to add to
     chiefaiofficer.com/privacy covering AI processing, retention,
     data subject rights, GDPR legal basis, and cross-border transfer.

  3. DSAR (data subject request) intake process — proposal: a
     privacy@chiefaiofficer.com email with a 30-day SLA. Confirm this
     meets GDPR Article 12.

Full drafts attached below. Budget: 1-2 billable hours for review +
1 round of edits. Please flag anything you'd materially change.

Time-sensitive — we're holding the system rollout on your sign-off.
Ideal turnaround: 1 week. Hard limit: 2 weeks.

Cheers,
Josh

---

[ATTACH OR PASTE: The contents of "3a Consent Disclosure Language",
"3b Privacy Policy Additions" (all 5 items), and "3c DSAR Intake Endpoint"
from docs/SingleBrain_Human_Prerequisites_Runbook.md]
```

**To get the attachment text**: open `docs/SingleBrain_Human_Prerequisites_Runbook.md` (in this same folder), find sections **3a, 3b, and 3c**, copy that content, and paste it below the "---" line in the email.

## 3.3 What Counsel Will Reply

You'll get one of three responses:

- **"Looks good"** — rare on first round but possible. Skip to 3.4.
- **"Looks good with these changes"** — most common. Make the edits, send the revised version back, get explicit sign-off. Allow 1 more round.
- **"We need to discuss"** — schedule a 30-minute call. Written legal review is slow; calls are fast. Walk them through the consent text and DSAR process verbally.

If counsel takes > 1 week with no reply: send a polite follow-up. If > 2 weeks: escalate (call them).

## 3.4 After Counsel Signs Off

Three things need to happen:

### 3.4.1 Update the Public Privacy Policy

1. Go to your website's privacy policy page (`chiefaiofficer.com/privacy`)
2. Update it with the approved language from counsel
3. Update the "Last revised" date to today
4. Publish

### 3.4.2 Set Up the `privacy@` Email Alias

1. Open Admin Console → **Apps → Google Workspace → Gmail**
2. Click **Routing** (in the left sidebar of the Gmail settings)
3. Click **Add another rule** or **Add setting** (the wording varies)
4. Create a routing rule:
   - **Email type**: Inbound
   - **Envelope recipient**: contains `privacy@chiefaiofficer.com`
   - **Add more recipients**: add `joshdelos@chiefaiofficer.com` (or whoever the privacy lead is)
5. Save
6. **Test it**: from a personal Gmail (not joshdelos@), send an email to `privacy@chiefaiofficer.com`. Confirm you receive it within a few minutes.

### 3.4.3 File the Sign-Off

1. Save counsel's signed approval (signed email, formal memo, whatever) as a PDF
2. Upload to a Drive folder for legal records: `/Legal Records/Privacy Policy v2 Sign-off [date].pdf`
3. Set folder permissions to restricted (only you + counsel + any lawyer-of-record)

## Step 3 Done When…

- New privacy policy is live on chiefaiofficer.com/privacy
- `privacy@chiefaiofficer.com` email alias receives test emails
- Counsel sign-off PDF is filed in Drive

---

# Step 4: List Meetings That Should NEVER Be Recorded (~1 hour)

**Start on Day 1.** This doesn't depend on any of the other steps.

You need: a clear sense of which accounts and topics are "off limits" for AI processing

## 4.1 Why This Matters

If a recording captures a conversation with your attorney, you've waived attorney-client privilege.
If a recording captures HR discussing a performance issue, you've created discovery exposure.
If a recording captures an exit interview, you've created legal liability.

The AI system MUST be told to skip these meetings. This list is what tells it what to skip.

## 4.2 Open a Working Doc

Open Google Docs. Title it: `Privilege Carve-Out List - Single Brain - [today's date]`

## 4.3 Fill In These 4 Sections

```
=== EMAILS to never record (one per line) ===
Add specific emails. Examples:
- legal@chiefaiofficer.com    (if you have such a group email)
- hr@chiefaiofficer.com       (if you have such a group email)
- jane.smith@my-counsel-firm.com   (your main outside attorney's specific email)
- alex.lee@my-counsel-firm.com     (any other outside attorney you regularly meet with)
- michael@hr-consultant-firm.com   (any HR consultant you use)

=== ENTIRE EMAIL DOMAINS to never record (one per line) ===
Add domains where ANY email address from that domain should trigger skip.
Example: if your outside law firm is "smithlawfirm.com", every meeting with
ANYONE from that firm should be skipped.
- smithlawfirm.com
- hr-consultant-firm.com

=== TITLE PATTERNS to never record ===
The default list (already configured by Claude) catches these phrases in
meeting titles, case-insensitive:
- "1:1" or "1on1"
- "performance review"
- "attorney-client" or "privileged"
- "confidential HR" or "confidential legal"
- "exit interview"
- "disciplinary"

If you want to add or remove anything, list it here:
- (add your customizations)

=== PRIVILEGED CALENDARS (uncommon) ===
If you have a separate calendar specifically for HR or legal meetings,
list its email/ID here. Most companies don't have this.
- (typically empty)
```

## 4.4 Send the Doc to Claude

When the list is complete, reply in your Claude session:

> Privilege carve-out list ready: [paste link to the Google Doc you created]

Claude will then:

1. Create the actual config file (`config/privilege_carve_out.json`) for the AI system
2. Draft a 1-page policy memo summarizing the rules
3. Reply with the memo for you to review

## 4.5 Sign and File the Policy Memo

Once Claude sends back the policy memo:

1. **Read it** — confirm it accurately reflects your list
2. **(Optional)** share with any HR or legal counterpart for their input
3. **Print and sign it**, OR use DocuSign / equivalent
4. **Save the signed PDF** to Drive: `/Policies/Privilege Carve-Out/[date]-signed.pdf`
5. **Set a quarterly reminder** in your calendar:
   - Open Google Calendar → click on a date 3 months from now
   - Title: "Quarterly review: Single Brain Privilege Carve-Out List"
   - Recurrence: Every 3 months
   - Save

## Step 4 Done When…

- Google Doc with the carve-out list shared with Claude
- `config/privilege_carve_out.json` exists in the repo (Claude does this)
- Policy memo signed and filed in Drive
- Quarterly review event on your calendar

---

# When ALL 4 Steps Are Done

Reply in your Claude session with this exact message:

> **Prereqs 1-4 done, proceed with Step 13+.**

Claude will then resume the technical work — refactoring WF-12 with the new credential approach, building the BigQuery audit infrastructure, provisioning the Workspace Events API subscription, and finally building WF-11 (the meeting recording sync). About 12 more steps; the system goes live shortly after.

---

# Glossary — Things You'll Hear Engineers Say

| Term | What it means in plain English |
|------|--------------------------------|
| **Admin Console** | The dashboard at admin.google.com where you change Google Workspace settings |
| **Auto-recording** | Google starts the recording for you when a meeting begins; no one has to click Record |
| **Auto-transcription** | Google converts speech to text automatically; produces a Google Doc transcript |
| **Smart notes** | Gemini AI's auto-generated meeting summary (separate from the transcript) |
| **DSAR** | "Data Subject Access Request" — when someone asks what data you have on them; GDPR requires you to respond within 30 days |
| **GDPR** | EU privacy law; if you have any EU clients/attendees, this applies |
| **CalECPA** | California Electronic Communications Privacy Act — covers electronic communication records |
| **BIPA** | Illinois Biometric Information Privacy Act — covers biometrics including voice in recordings |
| **Privilege carve-out** | The rule that says "don't record meetings with lawyers or HR" because doing so could waive legal protections or create discovery exposure |
| **Workspace Events API** | Google's notification system that tells our software "a meeting just ended, here's the recording link" — replaces older 30-min polling approach |
| **Pinecone** | The database where the AI stores searchable indexes of meeting content |
| **WF-XX** | "Workflow-XX" — internal names for individual automations in our n8n system. WF-11 is the meeting recording sync; WF-12 is the calendar event watcher |
| **DWD** | "Domain-Wide Delegation" — Google's mechanism that lets our service account act on behalf of users in your domain (needed to access individual users' Drive folders for recordings) |
| **n8n** | The automation tool we use to build the workflows (think Zapier but more powerful) |
| **Pub/Sub** | Google Cloud's messaging service; how we receive event notifications from Workspace |
| **Counsel** | Your lawyer |

---

# Quick-Reference Day-by-Day

## Day 1 (today, ~2 hours of your time)

- ☐ Step 1 (30 min): Admin Console toggles 1.1–1.6, then start the 24h propagation timer
- ☐ Step 3 (30 min): Send the email to your lawyer with the privacy policy package
- ☐ Step 4 (1 hour): Compile the privilege carve-out list, send to Claude

## Day 2 (15–45 min)

- ☐ Step 2: Run the test meeting, verify all 3 files in Drive
- ☐ Step 4 (continued): Receive policy memo from Claude, review, sign, file

## Days 3–7 (just check email)

- Counsel reviewing your Step 3 package
- Make any requested edits

## Days 7–14 (final mile)

- Counsel sign-off received
- Publish updated privacy policy at `chiefaiofficer.com/privacy`
- Set up `privacy@chiefaiofficer.com` email alias and test
- File the signed sign-off
- Reply in Claude: **"Prereqs 1-4 done, proceed with Step 13+."**

---

*Non-Technical Setup Guide v1.0 — 2026-04-14. If you get stuck on any step, reply in your Claude session with the step number and what's confusing — you'll get help.*
