# Single Brain — Workspace Events API Subscription Design (Step 18)

**Date**: 2026-04-14
**Purpose**: Design the Workspace Events API Pub/Sub subscription that replaces WF-11's 30-min polling cron with event-driven triggers for Meet recordings, transcripts, and smart notes.
**GCP Project**: `high-bee-492616-f4`
**Execution**: joshdelos@ provisions in GCP Console; Claude wires n8n webhook after provisioning

---

## TL;DR

| Component | What | Where to create |
|-----------|------|-----------------|
| Pub/Sub topic | Receives Workspace Events | GCP Console → Pub/Sub |
| Pub/Sub push subscription | Pushes events to n8n webhook URL | GCP Console → Pub/Sub |
| Workspace Events subscription | Watches for Meet conference events | Google Workspace Events API (via gcloud or API call) |
| n8n Webhook node | Receives push notification, triggers WF-11 | n8n → WF-11 (replaces Schedule Trigger in Step 19) |

---

## Why Event-Driven (per plan M4)

| Approach | Latency | Failure mode | Reliability |
|----------|---------|-------------|-------------|
| **Current**: 30-min polling cron | 0-30 min | Misses nothing if cron runs | High but wasteful |
| **Target**: Pub/Sub event-driven | Seconds | ACKed-and-gone on crash | Needs reconciliation sweep |
| **Plan M4**: Dual-trigger (both) | Seconds primary, 30-min fallback | Reconciliation sweep catches missed events | Highest |

The plan calls for M4 (dual-trigger): Pub/Sub primary + periodic polling reconciliation sweep. This design covers the Pub/Sub primary trigger. The reconciliation sweep is part of Step 20 (Cloud Scheduler + Cloud Function per D2).

---

## Architecture

```
Google Workspace Events API
  │
  │  Event: conferenceRecord created/updated
  │         (recording ready, transcript ready, smart notes ready)
  │
  ▼
GCP Pub/Sub Topic: single-brain-meet-events
  │
  │  Push subscription → HTTPS endpoint
  │
  ▼
n8n Webhook: https://chiefaiofficer.app.n8n.cloud/webhook/wf-11-meet-event
  │
  │  Triggers WF-11 (replaces Schedule Trigger)
  │
  ▼
WF-11: Meet Recording Sync (event-driven mode)
```

---

## Step-by-Step for joshdelos@ (GCP Console)

### 1. Create the Pub/Sub Topic

1. Open [console.cloud.google.com](https://console.cloud.google.com) → project `high-bee-492616-f4`
2. Navigate: Pub/Sub → Topics
3. Click **Create Topic**
4. Topic ID: `single-brain-meet-events`
5. Leave defaults (no schema, no message retention beyond default)
6. Click **Create**

### 2. Create the Pub/Sub Push Subscription

1. With the topic selected, click **Create Subscription**
2. Subscription ID: `single-brain-meet-events-push`
3. Delivery type: **Push**
4. Endpoint URL: `https://chiefaiofficer.app.n8n.cloud/webhook/wf-11-meet-event`
   - This URL will be created in n8n when WF-11 gets its Webhook Trigger node (Step 19)
   - For now, the push subscription will retry delivery until the webhook exists
5. Acknowledgment deadline: **60 seconds** (WF-11 should ACK within 10s; 60s gives buffer)
6. Message retention: **7 days** (matches Workspace Events subscription TTL)
7. Retry policy: **Exponential backoff** (min 10s, max 600s)
8. Dead-letter topic: optionally create `single-brain-meet-events-dlq` for failed deliveries (recommended but not blocking)
9. Click **Create**

### 3. Create the Workspace Events API Subscription

This is the subscription that tells Google to SEND events to your Pub/Sub topic when Meet conferences happen.

**Option A: Via gcloud CLI** (if installed):

```bash
gcloud workspace-events subscriptions create \
  --target-resource="//cloudresourcemanager.googleapis.com/projects/high-bee-492616-f4" \
  --event-types="google.workspace.meet.conference.v2.started" \
  --event-types="google.workspace.meet.conference.v2.ended" \
  --event-types="google.workspace.meet.conferenceRecord.v1.updated" \
  --notification-endpoint="projects/high-bee-492616-f4/topics/single-brain-meet-events" \
  --ttl="604800s"
```

Note: `ttl=604800s` = 7 days. The subscription must be renewed before expiry (Step 20: renewal workflow).

**Option B: Via API call** (if gcloud not available):

```bash
curl -X POST \
  "https://workspaceevents.googleapis.com/v1/subscriptions" \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  -d '{
    "targetResource": "//cloudresourcemanager.googleapis.com/projects/high-bee-492616-f4",
    "eventTypes": [
      "google.workspace.meet.conference.v2.started",
      "google.workspace.meet.conference.v2.ended",
      "google.workspace.meet.conferenceRecord.v1.updated"
    ],
    "notificationEndpoint": {
      "pubsubTopic": "projects/high-bee-492616-f4/topics/single-brain-meet-events"
    },
    "ttl": "604800s"
  }'
```

**Option C: Via Google Workspace Admin Console** (if available in the Workspace Events settings):

Navigate to admin.google.com → Apps → Google Workspace → Workspace Events → Create subscription. This UI may not be available for Developer Preview APIs.

### 4. Grant Pub/Sub Publisher Permission

The Workspace Events API needs permission to publish to your Pub/Sub topic.

1. Navigate: Pub/Sub → Topics → `single-brain-meet-events` → **Permissions**
2. Add principal: `workspace-events@system.gserviceaccount.com`
3. Role: **Pub/Sub Publisher**
4. Save

### 5. Verify the Subscription Exists

```bash
gcloud workspace-events subscriptions list \
  --target-resource="//cloudresourcemanager.googleapis.com/projects/high-bee-492616-f4"
```

Or check Pub/Sub → Subscriptions → `single-brain-meet-events-push` — it should show "0 undelivered messages" initially.

---

## Event Types We Subscribe To

| Event | When it fires | What WF-11 does |
|-------|--------------|-----------------|
| `conference.v2.started` | A Meet call begins | Optional: log the start for latency tracking; no recording yet |
| `conference.v2.ended` | A Meet call ends | Primary trigger: recording + transcript should be available shortly |
| `conferenceRecord.v1.updated` | Recording/transcript/notes become available | Secondary trigger: catch late-arriving artifacts |

The most reliable trigger for WF-11 is `conferenceRecord.v1.updated` — it fires when the recording file is actually ready, not just when the call ends. The `ended` event fires slightly earlier but the recording may take 5-15 min to process.

**Recommendation**: Subscribe to all 3 but have WF-11 only process `conferenceRecord.v1.updated` events initially. Add `started` and `ended` processing in a later iteration.

---

## Subscription Renewal (Step 20 — Cloud Scheduler)

Workspace Events subscriptions have a **7-day max TTL**. They expire silently. Plan Step 20 builds a renewal workflow (Cloud Scheduler + Cloud Function per decision D2) that:

1. Runs every 6 days (well before TTL expiry)
2. Calls `PATCH` on the subscription to extend TTL by 7 days
3. If renewal fails: alert joshdelos@ via Slack #ops-alerts
4. Mirror of the existing WF-05a Drive Watch Renewal pattern (23h cycle for 24h TTL)

This is a separate design task. For now, Step 18 just provisions the INITIAL subscription. First renewal needed within 7 days of creation.

---

## n8n Integration (Step 19 WF-11 Webhook)

When Step 19 hardens WF-11, the Schedule Trigger (Node 1) gets replaced with (or supplemented by) a Webhook Trigger:

- Path: `/webhook/wf-11-meet-event`
- Method: POST
- Auth: none (Pub/Sub push subscriptions don't support auth headers natively; instead, verify the request comes from Google's IP range or use a Pub/Sub push auth token)
- Response: return HTTP 200 immediately to ACK the message (prevents Pub/Sub retry)
- Then process the event payload asynchronously

The Webhook URL becomes the push endpoint configured in Step 18.2 above.

---

## Developer Preview Caveats

Workspace Events API for Meet is in **Developer Preview** (no production SLA). Mitigations from the plan:

1. **M4 dual-trigger**: Polling reconciliation sweep (Step 20, Cloud Function) catches any missed events
2. **Event deduplication**: WF-11 uses deterministic `record_id` upsert → same event processed twice = no-op
3. **Subscription health check**: Step 22 (WF-08 enhancements) adds Workspace Events subscription health monitoring

---

## Verification After Provisioning

joshdelos@ should confirm these after Steps 1-5:

1. Pub/Sub topic `single-brain-meet-events` exists → check in Console → Pub/Sub → Topics
2. Push subscription `single-brain-meet-events-push` exists → check in Console → Pub/Sub → Subscriptions
3. Workspace Events subscription is active → check via gcloud or API
4. Run a test meeting → check Pub/Sub → Subscriptions → message count increases by 1-3 (one per event type)
5. Messages will show "undelivered" (because n8n webhook doesn't exist yet) — this is EXPECTED until Step 19

---

## Scope Addition Needed

The Workspace Events API requires `https://www.googleapis.com/auth/calendar.events.readonly` scope for conference event subscriptions. This is already in the DWD scope set (the `calendar.events` scope includes read access). No new scope needed.

However, the Pub/Sub publishing permission (Step 4) is a GCP IAM action, not a DWD scope.

---

*Step 18 design v1.0 — 2026-04-14. joshdelos@ provisions in GCP Console per the steps above. Once provisioned, Step 19 (WF-11 hardening) adds the webhook trigger node.*
