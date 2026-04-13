# Plan: Get Slack App Install Permissions from Workspace Owner

## Context

We're fixing WF-04 (Slack Ingestion) which has been returning `missing_scope` errors since activation. The fix requires adding 6 bot token scopes to the "Single Brain bot" Slack app and reinstalling it to the "Chief AI Officer" workspace. However, Shayan (PTO / developer) hit a permissions wall: **"You are not authorized to install Single Brain bot on Chief AI Officer"**. The Slack workspace owner — Chris Daigle — needs to either grant Shayan App Manager permissions or perform the install himself.

## What Chris Needs to Do (Pick ONE Option)

### Option A: Make Shayan an App Manager (Recommended)

This lets Shayan handle the install and all future app changes without bothering Chris again.

---

**Guide for Chris Daigle — Grant App Manager Permissions**

> Hi Chris, I need you to give me permission to install our Single Brain bot on the Slack workspace. This takes about 2 minutes. Here are the exact steps:

**Step 1 — Open Slack in your browser**
- Go to: **chiefaiofficer.slack.com**
- Make sure you're signed in as yourself (Chris Daigle)

**Step 2 — Open Workspace Settings**
- Click your **workspace name** ("Chief AI Officer") in the top-left corner of Slack
- In the dropdown menu, click **Settings & administration**
- Then click **Manage apps**
- This opens a new browser tab at `chiefaiofficer.slack.com/manage`

**Step 3 — Go to App Management Settings**
- On the left sidebar of the App Management page, click **App Management Settings** (it may also just say "Settings")
- If you don't see it in the sidebar, look for a gear icon or try this direct link: `chiefaiofficer.slack.com/admin/settings`

**Step 4 — Find "App Manager" section**
- Scroll down until you see a section called **App Managers** (or "App Management")
- Click **Add App Manager**

**Step 5 — Add Shayan**
- In the search box, type **Shayan** (or whatever name/email appears in Slack)
- Select the correct person from the dropdown
- Click **Add** or **Save**

**Step 6 — Confirm**
- Shayan should now appear in the list of App Managers
- That's it — let Shayan know it's done

> Once you've done this, I can handle the rest myself. You won't need to do anything else for Slack going forward.

---

### Option B: Chris Installs the App Himself

If Chris prefers not to grant App Manager permissions, he can do the one-time install instead. This means Shayan will need Chris's help again for any future app scope changes.

---

**Guide for Chris Daigle — Install the App Yourself**

> Hi Chris, I need you to approve our Single Brain bot for the Slack workspace. This takes about 1 minute. Here are the exact steps:

**Step 1 — Open this link in your browser**
- Go to: **https://api.slack.com/apps**
- Sign in with your Slack account if prompted (use your Chris Daigle / Chief AI Officer account)

**Step 2 — Find the app**
- You should see a list of apps. Look for **"Single Brain bot"**
- If you don't see it, Shayan will send you a direct install link — just click that instead and skip to Step 4

**Step 3 — Click on the app name**
- Click **"Single Brain bot"** to open its settings page

**Step 4 — Install to Workspace**
- On the left sidebar, click **OAuth & Permissions**
- Scroll down and click the green button that says **Install to Workspace** (or **Reinstall to Workspace**)
- Slack will show you a permissions screen listing what the bot can do
- Click **Allow**

**Step 5 — Copy the token and send it to Shayan**
- After clicking Allow, you'll see a page with a **Bot User OAuth Token** — it starts with `xoxb-`
- Click **Copy** next to the token
- Send this token to Shayan via a **private/direct message** (not in a public channel — treat it like a password)
- Shayan will take it from there

> That's all you need to do. The bot will start reading client messages to feed our AI brain.

---

## After Chris Completes Either Option

Once permissions are resolved, Shayan will:
1. Reinstall the app with the 6 required scopes (`channels:read`, `groups:read`, `channels:history`, `groups:history`, `chat:write`, `users:read`)
2. Copy the new Bot User OAuth Token (`xoxb-...`)
3. Update the n8n credential (`Slack account 11`, ID: `NpdCtykdIkaO27xc`) via MCP
4. Test WF-04 by triggering a manual execution
5. Verify messages are ingested into Pinecone

## Verification

- WF-04 execution succeeds without `missing_scope` error
- Slack messages appear as vectors in the `caio-engagements` namespace
- WF-08 Health Monitor can post to `#ops-alerts` (uses the same `chat:write` scope)

## Recommended Message to Send Chris

Copy-paste this into a DM to Chris:

> Hey Chris, quick ask (~2 min of your time):
>
> I'm setting up the Single Brain's Slack connection but I need App Manager permissions to install our bot. Can you do this for me?
>
> 1. Open Slack in your browser (chiefaiofficer.slack.com)
> 2. Click the workspace name (top-left) -> Settings & administration -> Manage apps
> 3. In the left sidebar click "App Management Settings" (or Settings)
> 4. Scroll to "App Managers" and click "Add App Manager"
> 5. Search for my name, select me, and click Add
>
> That's it! Once you've done that I can handle everything else. Let me know when it's done. Thanks!
