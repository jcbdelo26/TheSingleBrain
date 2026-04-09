# Anthropic Managed Agents: Full Demo & Interface Walkthrough — Extracted Procedure

**Source**: https://www.youtube.com/watch?v=Ob5Vu-gD3mo
**Extracted**: 2026-04-09
**Intent**: Evaluate Managed Agents as a workaround for Google Drive recording sync and data routing in Single Brain

## Prerequisites
- Anthropic account with API access and Managed Agents beta
- Target external service account (e.g., ClickUp, Google Drive) for OAuth
- Basic understanding of YAML agent configuration
- Netlify CLI (optional, for deploying frontend app)

## Summary

The video demonstrates Anthropic's Managed Agents — a cloud-hosted agent platform where you define agents via YAML, connect them to external services via OAuth credential vaults, and interact via API sessions. The demo builds a "Transcript to ClickUp Tasks" agent that parses meeting transcripts and creates tasks in ClickUp automatically.

## Key Architecture

### Agent Configuration (YAML)
```yaml
name: Transcription to ClickUp Tasks
description: Parses meeting transcripts and creates structured tasks in ClickUp
model: claude-sonnet-3-4
system: |
  You are a task extraction agent. When given a meeting transcript,
  identify all action items, follow-ups, and decisions that require work.
  For each one, create a task in ClickUp with a clear title and description.
  The default ClickUp list/space to use is "Example Builds > CRM".
api_servers:
  - name: clickup
    url: https://api.clickup.com/api
    type: url
tools:
  - name: clickup_get_list
    default_config:
      permission_policy:
        type: always_allow
  - name: clickup_create_task
    default_config:
      permission_policy:
        type: always_allow
```

### Core Concepts
1. **Environments** — Cloud-contained runtimes with limited networking (whitelist specific domains)
2. **Credential Vaults** — Workspace-level secure storage for OAuth tokens/API keys, shared across agents
3. **Sessions** — Individual agent interactions, with transcript + debug views
4. **MCP Servers** — External API connections (ClickUp, Google APIs, etc.)

## Steps

### Step 1: Create Agent (~0:43)
**Action**: Type natural language description of what the agent should do
**Details**: System auto-generates YAML config from description
**Expected result**: YAML with name, description, model, system prompt, MCP servers, tools

### Step 2: Configure Environment (~1:30)
**Action**: Create new environment with limited networking
**Details**: Environment whitelists only the domains the agent needs (e.g., api.clickup.com)
**Expected result**: Isolated cloud runtime for agent execution

### Step 3: Create Credential Vault (~2:00)
**Action**: Create vault, connect via OAuth flow
**Details**: OAuth redirects to external service, tokens stored in vault, shared across workspace
**Expected result**: Secure credential storage without manual API key handling

### Step 4: Test Session (~2:36)
**Action**: Start test run, send sample transcript
**Details**: Agent processes transcript, identifies action items, calls external API
**Expected result**: Tasks created in external system (ClickUp)

### Step 5: Refine Configuration (~4:47)
**Action**: Add defaults (list/space, assignee mapping) based on test feedback
**Details**: System updates YAML automatically from conversational feedback
**Expected result**: Agent handles future runs without needing clarification

### Step 6: API Integration (~5:23)
**Action**: Use Python SDK to create sessions and send messages programmatically

```python
import anthropic
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

session = client.beta.sessions.create(
    agent_id="agent_id_here",
    environment_id="environment_id_here"
)

client.beta.sessions.events.send(
    session_id=session.id,
    events=[{
        "type": "user_message",
        "content": "Here's a transcript..."
    }]
)

for event in client.beta.sessions.events.stream(session_id=session.id):
    if event.type == "agent_message":
        print(f"Agent: {event.content}")
```

### Step 7: Deploy Frontend App (~6:00)
**Action**: Generate Netlify full-stack app with 3 serverless functions
**Details**: create-session, send-message, stream-events endpoints + chat UI
**Expected result**: Working web app that talks to the managed agent

## API Endpoints
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/v1/agents` | POST | Create agent |
| `/v1/environments` | POST | Create environment |
| `/v1/sessions` | POST | Create session |
| `/v1/sessions/{id}/events` | POST | Send message |
| `/v1/sessions/{id}/events/stream` | GET (SSE) | Stream agent responses |

## Configuration
- Beta header: `anthropic-beta: managed-agents-2024-06-02`
- Environment variables: `ANTHROPIC_API_KEY`
- Credential vault handles OAuth tokens for external services

## Relevance to Single Brain

### What Managed Agents CAN do:
- Process meeting transcripts and route data to multiple destinations
- Connect to Google Drive API via MCP servers + OAuth credential vaults
- Run scheduled sessions via API calls (triggered by n8n cron or `/schedule`)
- Move/copy files between Google Drive accounts using Drive API
- Parse recording metadata and organize into folder structures
- Multi-step workflows: fetch recordings → classify → route → notify

### What Managed Agents CANNOT do:
- Enforce Google Workspace admin policies (auto-recording toggle)
- Directly interact with Google Admin SDK admin console settings
- Replace Google Workspace plan-level features (Enterprise recording)
- Act as a Google Workspace super admin

## Notes
- Managed Agents are in beta (header: `managed-agents-2024-06-02`)
- Cost: ~$2.40 for moderate usage shown in demo
- Monthly costs shown: ~$204 for heavy usage
- Environment networking is limited by design (security)
- Credential vaults support OAuth flow natively
