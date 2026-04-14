---
name: wf-status-checker
description: Check n8n workflow execution health — queries recent executions via n8n-direct MCP and flags missed cadences or failures. Invoke with /wf-status [workflow-id or 'all'].
disable-model-invocation: true
argument-hint: "[workflow-id or 'all']"
allowed-tools: mcp__n8n-direct__n8n_list_workflows, mcp__n8n-direct__n8n_executions, mcp__n8n-direct__n8n_get_workflow, mcp__n8n-direct__n8n_health_check, Read
---

# Workflow Status Checker

Check the health of Single Brain n8n workflows by querying recent execution data.

## Expected Cadences

These are the expected trigger intervals for each workflow. A "missed cadence" means the last execution is older than 2x the expected interval.

| Workflow | Expected Cadence | Trigger Type |
|----------|-----------------|--------------|
| WF-01 (GHL Ingestion) | Every 30 min | Cron |
| WF-02 (Fathom Ingestion) | Every 15 min | Cron |
| WF-03 (ClickUp Ingestion) | Every 15 min | Cron |
| WF-04 (Slack Ingestion) | Every 30 min | Cron |
| WF-05 (Drive Ingestion) | Push (Drive watch) | Webhook |
| WF-06 (Hub Ingestion) | Daily | Cron |
| WF-07 (Calendar Ingestion) | Every 15 min | Cron |
| WF-08 (Health Monitor) | Every 30 min | Cron |
| WF-11 (Meet Recording Sync) | Event-driven (Pub/Sub) + 15 min reconciliation | Dual trigger |
| WF-11b (Pending Review Manager) | Every 30 min (auto-promote sweep) | Cron |
| WF-12 (Calendar Event Watcher) | Every 3 min | Cron |
| WF-13 (Gemini Notes Ingestion) | Event-driven (Pub/Sub) + 15 min reconciliation | Dual trigger |

## Procedure

### Step 1: List workflows

Use `mcp__n8n-direct__n8n_list_workflows` to get all active workflows. If the user specified a workflow ID, filter to that one.

### Step 2: Check executions

For each workflow, use `mcp__n8n-direct__n8n_executions` to fetch the last 5 executions. Record:
- Last execution timestamp
- Status (success / error / waiting)
- Duration

### Step 3: Run health check

Use `mcp__n8n-direct__n8n_health_check` for a general n8n instance health check.

### Step 4: Analyze and report

Compare actual execution times against expected cadences. Flag:
- **MISSED**: Last execution older than 2x expected interval
- **FAILING**: Last execution status = error
- **SLOW**: Last execution duration > 60 seconds (unusual for cron workflows)
- **INACTIVE**: Workflow exists but has no recent executions (check if schedule trigger is active)

### Step 5: Cross-reference WF-08

If WF-08 (Health Monitor) itself is healthy, note whether it has already flagged any of the issues you found. If WF-08 is down, escalate that as the highest priority issue.

## Output Format

```
## n8n Workflow Health Report
Instance: chiefaiofficer.app.n8n.cloud
Checked at: [timestamp]

| Workflow | Status | Last Run | Expected | Gap | Notes |
|----------|--------|----------|----------|-----|-------|
| WF-01 | OK | 5 min ago | 30 min | - | |
| WF-12 | MISSED | 45 min ago | 3 min | 15x | Schedule trigger may be paused |
| ... | ... | ... | ... | ... | ... |

### Alerts
- [List any MISSED, FAILING, SLOW, or INACTIVE workflows]

### WF-08 Cross-Check
- [Whether the health monitor caught these issues]
```
