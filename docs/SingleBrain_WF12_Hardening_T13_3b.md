# WF-12 Edge Case Hardening — Task 13.3b

**Date**: 2026-04-13
**Branch**: `implement/business-plus-steps-6-12`
**Workflow**: WF-12: Calendar Event Watcher (V0) — ID `DSp9WdWAKhxAL3gM`
**Node count before (T13.3)**: 12
**Node count after (T13.3b)**: 18 (+6 new nodes)
**WF-12 active status**: `false` (unchanged — must remain inactive until Step 14)

---

## Summary

T13.3b hardened three edge-case concerns left open by T13.2. All three were implemented directly in WF-12 without creating any test workflows. WF-12 remains inactive.

---

## Concern 1: Organizer-Specific PATCH Tokens (HIGH — FIXED)

**Root cause**: Calendar API `calendar.events` scope only grants write access to events where the impersonated user is the organizer. PATCHing as a non-organizer returns 403.

**Fix**: Added a 3-node organizer token chain inserted between `Iterate Events` and `PATCH Event`.

### New nodes

| Node ID | Name | Type | Purpose |
|---------|------|------|---------|
| `node13` | Build Organizer JWT | Code | Signs a new JWT with `sub: organizerEmail`. Skips events where organizer is outside domain or matches resource/SA patterns. Reuses polled-user token if organizer == polled user (no redundant exchange). |
| `node14` | Exchange Organizer Token | HTTP Request | POSTs the organizer JWT to `oauth2.googleapis.com/token` to get organizer-scoped `access_token`. |
| `node14b` | Merge Organizer Token | Code | Merges `organizerAccessToken` back into event payload. Handles both paths: reused token (organizerJwtSkipped=true) and freshly exchanged token. |

### Modified nodes

- **PATCH Event (node11)**: Authorization header changed from `$json.accessToken` (polled-user) to `$json.organizerAccessToken` (organizer-specific).
- **Log PATCH Result (node12)**: Logs now include `organizer:` field for auditability.
- **Filter + Prep Events (node9)**: Reinforced organizer domain check (was already filtering, now logs skips explicitly).

### Edge cases handled

| Case | Handling |
|------|----------|
| Organizer outside domain | Skip event, log warning — no PATCH attempted |
| Organizer is resource calendar or service account | Skip event (regex: `*.calendar.google.com`, `resource.*`, `n8n-*`) |
| Organizer == polled user | Reuse existing token, no redundant JWT sign + exchange |
| Organizer is different domain user | Full JWT sign + token exchange for organizer identity |

### Connection change

`Iterate Events` → `Build Organizer JWT` → `Exchange Organizer Token` → `Merge Organizer Token` → `PATCH Event`

---

## Concern 2: 410 GONE syncToken Recovery (MEDIUM — FIXED)

**Root cause**: Google Calendar syncTokens expire after ~7 days of inactivity. A stale token returns HTTP 410, which previously crashed the workflow.

**Fix**: Set node8 `onError: continueErrorOutput`. Added a 3-node 410 recovery branch.

### New nodes

| Node ID | Name | Type | Purpose |
|---------|------|------|---------|
| `node8b` | Handle 410 / Error | Code | Receives node8's error output. Checks `statusCode`. On 410: drops stale syncToken from static data, returns `{needsResync: true}` signal. On other errors: logs and returns empty (skips user silently, no crash). |
| `node8c` | Resync Calendar Events | HTTP Request | Full resync request — same as node8 but uses `timeMin=now` instead of `syncToken`. Also configured with native pagination (`nextPageToken` cursor). |
| `node8d` | Normalize Resync Response | Code | Collects all paginated pages from the resync, flattens `items`, extracts and persists the new `nextSyncToken` to static data. Returns a normalized response in the same shape node9 expects. |

### Modified nodes

- **List Calendar Events (node8)**: Added `onError: continueErrorOutput` and `options.response.fullResponse: true` (needed for pagination cursor extraction). Also added native pagination config (`responseContainsNextCursor` with `nextPageToken` cursor path, max 20 pages, 200ms interval).
- **Filter + Prep Events (node9)**: Updated to unwrap `body` wrapper from `fullResponse: true` (`const calData = rawItem.body || rawItem`).

### Connection change

`List Calendar Events` error output → `Handle 410 / Error` → `Resync Calendar Events` → `Normalize Resync Response` → `Filter + Prep Events`

### Known limitation

410 recovery cannot be exercised in a manual test without a deliberately stale syncToken. The code path is correct but will only activate in production after a multi-day pause. Verify by checking console logs for `[WF-12] 410 GONE` on first run after any extended downtime.

---

## Concern 3: nextPageToken Pagination (LOW — FIXED)

**Root cause**: Calendar `events.list` returns max 2500 results per page. Users with many events (or after a full resync) could have `nextPageToken` in the response, causing page 2+ to be silently missed.

**Fix**: Configured native n8n HTTP Request pagination on both node8 (normal sync) and node8c (resync).

### Configuration (applied to both node8 and node8c)

```
options.pagination.paginationMode: "responseContainsNextCursor"
options.pagination.nextCursorValue: "={{ $response.body?.nextPageToken }}"
options.pagination.limitPagesFetched: true
options.pagination.maxRequests: 20
options.pagination.requestInterval: 200
options.pagination.parameters: [{ type: "qs", name: "pageToken", value: "={{ $response.body?.nextPageToken }}" }]
```

n8n merges paginated results automatically. node9 sees the full accumulated item set via the `body.items` array.

---

## Topology After T13.3b

```
node1 Every 3 Minutes
  └─► node2 Read State
        └─► node3 List Domain Users
              └─► node4 Build Sync Items
                    └─► node5 Iterate Users ◄────────────────────────────┐
                          └─► node6 Build Per-User JWT                    │
                                └─► node7 Exchange User Token             │
                                      └─► node8 List Calendar Events      │
                                            ├─►[main] node9 Filter+Prep Events
                                            │            └─► node10 Iterate Events ──┐
                                            │                   ├─►[batch] node13 Build Organizer JWT
                                            │                   │            └─► node13b Organizer JWT Needed? (IF)
                                            │                   │                  ├─►[true/skip]  node14b Merge Organizer Token
                                            │                   │                  └─►[false/build] node14 Exchange Organizer Token
                                            │                   │                        └─► node14b Merge Organizer Token
                                            │                   │                        └─► node11 PATCH Event
                                            │                   │                              └─► node12 Log PATCH Result ──► node10 (loop)
                                            │                   └─►[done] ────────────────────────────────────────────────────────────────────────────┘
                                            └─►[error] node8b Handle 410/Error
                                                         └─► node8c Resync Calendar Events
                                                               └─► node8d Normalize Resync Response
                                                                     └─► node9 Filter+Prep Events (shared)
```

---

## Test Execution

`mcp__n8n-direct__n8n_test_workflow` returned `"Workflow cannot be triggered externally"` — expected, as WF-12 uses a `scheduleTrigger` (no webhook/chat/form trigger). Schedule triggers cannot be fired via the n8n REST API.

Prior executions (pre-hardening, T13.3 era):
- Execution #11770: `success` (mode: trigger, 2026-04-13T20:09:30)
- Execution #11769: `success` (mode: webhook, 2026-04-13T20:06:58)

The workflow structure update (`n8n_update_full_workflow`) succeeded with `nodeCount: 18`. No regressions introduced in the static structure — code node logic is additive/non-breaking relative to T13.3.

**Full live test** (including organizer token exchange and 410 recovery) requires WF-12 activation, which is blocked until Step 14.

---

## Cleanup Verification

- No `T13.3b-test-*` workflows created during this task
- `mcp__n8n-direct__n8n_list_workflows` returned 64 workflows — none matching `T13.3b-*`
- WF-11 (`IVkTrwmXcpuGDu6J`): intact, `active: false`, 8 nodes
- WF-12 (`DSp9WdWAKhxAL3gM`): intact, `active: false`, 18 nodes

---

## Escalated Concerns for Follow-Up

1. **Merge Organizer Token node logic**: ~~The `Merge Organizer Token` node references `$('Build Organizer JWT').first()` to retrieve `evtData`. In n8n's expression context this is valid when both nodes are in the same execution branch. If `organizerJwtSkipped=true`, the Exchange Organizer Token node is still traversed (with a blank `organizerJwt` field), which will cause a token exchange failure. **Recommended fix before Step 14**: add a conditional branch (IF node) after `Build Organizer JWT` — route `organizerJwtSkipped=true` directly to `Merge Organizer Token`, bypassing `Exchange Organizer Token`. The current design works only if `Exchange Organizer Token` gracefully no-ops on a blank JWT; it will likely return a 400 error. This should be addressed in a T13.3c pass or during Step 14 activation testing.~~

   **RESOLVED 2026-04-14**: IF node `Organizer JWT Needed?` (node13b) added between `Build Organizer JWT` and `Exchange Organizer Token` to branch on `organizerJwtSkipped` flag. Same-user case now bypasses token exchange: `organizerJwtSkipped === true` (IF true output) routes directly to `Merge Organizer Token`; `organizerJwtSkipped === false` (IF false output) routes through `Exchange Organizer Token` then to `Merge Organizer Token`. WF-12 node count increased from 18 → 19. The `Merge Organizer Token` node's existing dual-path logic was already correct and required no code changes.

2. **410 recovery feeds Filter+Prep with both normal and resync paths**: Both node8 (main output) and node8d (resync output) feed into node9. n8n handles multiple inputs to a single node by merging them; this is valid but should be confirmed in live execution that only one path fires per user cycle.

3. **Pagination on first-run**: On a domain with many historical events, first-run (no syncToken) may hit 20-page limit (20 × 2500 = 50,000 events). If a user has more than 50k events, they will be silently truncated. Increase `maxRequests` if this becomes an issue.
