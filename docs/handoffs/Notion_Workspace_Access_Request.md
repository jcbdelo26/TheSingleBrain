# Notion Workspace Access Request — Single Brain Integration

**To**: Operations Manager (ChiefAIOfficer Notion workspace owner)
**From**: Joshua delos / Single Brain Engineering
**Purpose**: Set up Notion → Single Brain ingestion (WF-10)
**Time required**: ~5 minutes
**Date**: April 2026

---

## Why This Matters

We're building the **Single Brain** intelligence layer for ChiefAIOfficer.com. It ingests data from every operational platform (GHL, Slack, Google Drive, Calendar, Fathom) and makes it semantically queryable by AI agents. Notion is our project management platform — it holds project status, meeting notes, and wiki content that needs to flow into the Single Brain so agents can answer questions like *"What is the current project status for [client]?"*

Without Notion access, the Single Brain has a blind spot for project tracking and internal documentation.

---

## What I Need From You

I need to create a **Notion Internal Integration** in the ChiefAIOfficer workspace. Notion restricts integration creation to **workspace owners only** — and my account doesn't have owner permissions on the ChiefAIOfficer workspace.

You have two options:

### Option A (Recommended): Make Me a Workspace Owner

This lets me create and maintain the integration myself, including renewing tokens and adjusting permissions over time without needing to come back to you.

### Option B: Create the Integration Yourself

If you'd rather keep ownership consolidated, you can create the integration and share the token with me. You'd need to come back for any future changes (token rotation, adding new databases, etc.).

---

## Option A: Add Me as Workspace Owner (Recommended)

### Step 1: Open Workspace Settings

1. Open Notion → click the **workspace name** in the top-left corner
2. Click **Settings & members**
3. Click the **Members** tab

### Step 2: Add Me as Owner

1. Find my entry in the members list (Joshua delos, `joshdelos@chiefaiofficer.com`)
2. Click the role dropdown next to my name (it currently says "Member")
3. Change to **Workspace Owner**
4. Click **Save** or **Confirm**

### Step 3: Notify Me

Send me a quick Slack message: *"You're now an owner on the ChiefAIOfficer Notion workspace."*

I'll handle the integration setup from there.

---

## Option B: Create the Integration and Share the Token

### Step 1: Create the Internal Integration

1. Go to **https://www.notion.so/profile/integrations**
2. Click the **Create new integration** button (or **+ New integration**)
3. Fill in:
   - **Integration name**: `CAIO-Single-Brain`
   - **Associated workspace**: select **ChiefAIOfficer** (this is critical — once set, it can't be changed)
   - **Type**: Internal (default)
   - **Capabilities** — check these boxes:
     - **Read content** ✓ (required)
     - **Read user information including email addresses** ✓ (needed to map page authors to GHL contacts)
     - Leave **Update content** and **Insert content** unchecked (Single Brain is read-only for v1)
4. Click **Submit** or **Save**

### Step 2: Copy the Internal Integration Secret

1. After creation, you'll see the integration's settings page
2. Find the **Internal Integration Secret** field
3. Click **Show** then copy the token (it starts with `ntn_` and is ~50 characters)

### Step 3: Share the Token Securely with Me

**Do NOT paste it in a regular Slack message or email.** Use one of:

- **1Password / shared vault**: paste it into a shared secret note titled "Notion Single Brain Token" and share with me
- **Slack DM with self-deleting message**: in DM, send the token then immediately delete after I confirm
- **Encrypted note**: use a tool like Bitwarden Send (https://send.bitwarden.com) with a 1-day expiration

The token grants read access to whatever databases get connected to the integration — not the entire workspace. But still treat it like a password.

---

## What Happens After I Have Access

Regardless of whether you pick Option A or B, here's what I'll do once I have the token:

### 1. Set Up the n8n Credential
I'll add the token to our n8n instance (encrypted at rest, never exposed in logs).

### 2. Connect Specific Databases to the Integration
This is the **most important security control** — Notion integrations only see databases that are explicitly shared with them. By default, the integration sees nothing.

For each database that should flow into the Single Brain, you (or I, with workspace access) will:
1. Open the database in Notion
2. Click **...** (three dots in top-right) → **Connections**
3. Click **Connect to** → search for **CAIO-Single-Brain** → click to add

I'll need to know which databases to connect. Initial candidates I'd like to discuss:
- **AI Solutions Team Tasks** (visible in the screenshot you shared — looks like our project tracker)
- **CAIO Engagement Notes** (or whatever you call session notes)
- **Wiki / Documentation** (internal SOPs and how-tos)
- **Client Projects** database (if separate from the team tasks board)

I'll send you a list of which Notion databases should be connected once I see the workspace structure.

### 3. Add `client_id` Property to Client-Specific Databases
For databases that contain client-specific content (projects, session notes), each entry needs a `client_id` property containing the GHL contact ID. This is how the Single Brain links Notion data to the right client across all 7 platforms.

I'll guide you through this step once the integration is connected — it's a one-time database schema change.

### 4. Build and Activate WF-10
I'll build the n8n workflow that polls Notion every 15 minutes for new/updated pages, embeds the content, and stores it in our vector database. This is fully automated after setup.

---

## What This Integration Will and Won't Do

### Will Do
- Read pages and database entries from databases you explicitly connect
- Read page metadata (title, last edited time, properties)
- Send the content to OpenAI for embedding (text vectors only — no human review)
- Store the content + metadata in our private Pinecone vector database
- Make the content searchable by our AI agents (with permission filtering)

### Won't Do
- See any database you haven't explicitly connected
- Modify, delete, or create any content in Notion
- Share content outside ChiefAIOfficer's private infrastructure
- Access user passwords, billing info, or workspace settings

---

## Security Boundaries

The integration token is scoped to:
- **One workspace**: ChiefAIOfficer (cannot access other workspaces)
- **Read-only by default**: I requested only "Read content" capability
- **Database-by-database access**: only databases you explicitly connect are visible
- **Private to our infrastructure**: data flows from Notion → n8n (private cloud) → Pinecone (private vector database). No third-party AI sees the raw data except OpenAI's embedding API (used for vectorization only — they don't retain or train on the data per their enterprise terms).

---

## Quick Reference

| Action | Where | Time |
|--------|-------|------|
| Add me as owner (Option A) | Notion → Settings & members → Members | 1 min |
| Create integration (Option B) | https://www.notion.so/profile/integrations | 2 min |
| Share token securely | 1Password / Bitwarden Send | 1 min |
| Connect databases to integration | Each database → ... → Connections → CAIO-Single-Brain | 30 sec per database |

---

## Questions?

DM me on Slack — `@Joshua` (`joshdelos@chiefaiofficer.com`)

For the technical context behind this, see:
- `docs/SingleBrain_Walkthrough.md` — non-technical overview of the Single Brain
- `docs/SingleBrain_Implementation_Plan.md` Section "WF-10: Notion Ingestion" — full technical spec
