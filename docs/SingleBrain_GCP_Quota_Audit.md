# Single Brain — GCP API Quota Audit

**Date**: 2026-04-14 (quota figures) / 2026-04-23 (DWD scope list)
**Project**: `high-bee-492616-f4`
**Service Account**: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
**Purpose**: Quantify aggregate daily API call volume against documented quota limits; identify headroom; flag at-risk workflows.

---

## Canonical DWD-Granted Scope List (11 scopes, verified 2026-04-23)

The SA is authorized for the following scopes via Domain-Wide Delegation in Google Admin Console. The SA JWT's `scope` claim MUST match a granted scope exactly — requesting a narrower variant returns `401` at token exchange (verified empirically 2026-04-23 via Meet API probe).

| # | Scope | Used By |
|---|-------|---------|
| 1 | `https://www.googleapis.com/auth/admin.directory.user.readonly` | WF-12 (list CAIO users) |
| 2 | `https://www.googleapis.com/auth/calendar` | WF-12 PATCH (add attendee) |
| 3 | `https://www.googleapis.com/auth/calendar.events` | WF-12 PATCH |
| 4 | `https://www.googleapis.com/auth/calendar.events.readonly` | WF-11 discovery, WF-12 list |
| 5 | `https://www.googleapis.com/auth/meetings.space.created` | (available; not currently used) |
| 6 | `https://www.googleapis.com/auth/meetings.space.readonly` | Meet API probe (2026-04-23); future WF-13 |
| 7 | `https://www.googleapis.com/auth/meetings.space.settings` | (available; not currently used) |
| 8 | `https://www.googleapis.com/auth/cloud-platform` | BQ via DWD (broad scope; use SA-IAM for BQ when possible — see note below) |
| 9 | `https://openid.net/specs/openid-connect-core-1_0.html` (openid) | OIDC token claim population |
| 10 | `https://www.googleapis.com/auth/userinfo.email` | OIDC email claim |
| 11 | `https://www.googleapis.com/auth/drive` (FULL) | WF-11 Node 10 copy, Node 13 PATCH, Drive GET/list probes |

### NOT Granted (causes 401 at token exchange if requested)

- `drive.readonly` — use `drive` full instead; it's strictly a superset
- `drive.file` — use `drive` full
- `documents.readonly` — NOT available; for Docs reads via DWD, use Drive API `files.get` via `drive` scope
- `docs` — NOT available
- `bigquery.readonly` / `bigquery.insertdata` — for BQ, the SA uses SA-IAM mode (no `sub` claim), not DWD. See Note 2 below.

### Scope Usage Notes

**Note 1 — Token minting**: JWT `scope` claim must be space-separated list of fully-qualified scope URLs. Example for Meet API probe: `"https://www.googleapis.com/auth/meetings.space.readonly https://www.googleapis.com/auth/drive"`.

**Note 2 — BQ uses SA-IAM, not DWD**: the SA `n8n-google-meet-and-gemini@...` has `BigQuery Data Editor` role on the `single_brain_audit` dataset. BQ calls mint tokens WITHOUT `sub` claim (no impersonation) using scopes: `https://www.googleapis.com/auth/bigquery.insertdata` (WF-BQ-Audit-Insert) or `https://www.googleapis.com/auth/bigquery.readonly` (BQ-Sizing-Probe-Coverage-Fraction, 2026-04-23). See WF-BQ-Audit-Insert (`bRGv8KZdBkSccllp`) for the canonical pattern.

**Note 3 — Meet API two-layer entitlement**: `spaces.get` by meeting code is cross-tenant resolvable; `conferenceRecords.list` is organizer/host-filtered per-record (attendee-only users see 0 records). Verified empirically 2026-04-23 via `reports/provide-clarity-what-s-the-splendid-journal.md` §25.9.9.

**Note 4 — Scope additions require Workspace Admin action**: to add a scope to the DWD grant list, Super Admin must open Admin Console → Security → API Controls → Domain-Wide Delegation → edit the client ID for `n8n-google-meet-and-gemini` and add the scope. Cannot be done via API.

---

## TL;DR

| API | Daily Limit | Current Projected Use | Headroom | Status |
|---|---|---|---|---|
| Admin SDK Directory | 2,400 qpd (project) | 480 qpd | 80% remaining | ✅ Green |
| Calendar API | 1,000,000 qpd (project) | ~12,480 qpd | >98% remaining | ✅ Green |
| Drive API | ~1B qpd effective (project) | ~240 qpd | >99% remaining | ✅ Green |
| Meet API | Not daily-capped (QPS burst) | ~240 qpd | N/A | ✅ Green |

> **Most constrained API**: Admin SDK Directory at **20% utilization** (480 / 2,400). Adding WF-13 with Admin SDK calls would be the first quota risk to watch.

---

## Quota Limits (Documented)

### Admin SDK Directory API

| Limit Type | Value | Scope | Source |
|---|---|---|---|
| Queries per day | **2,400 qpd** | Per project | [developers.google.com/admin-sdk/directory/v1/limits](https://developers.google.com/admin-sdk/directory/v1/limits) |
| Queries per 100 seconds | 2,400 | Per project | Same source |
| Queries per 100 seconds | 500 | Per user | Same source |

> **Critical**: The 2,400 qpd project-wide limit is shared across ALL workflows in `high-bee-492616-f4`. This is the binding constraint identified in the N5 gap during the chatroom debate.

### Calendar API

| Limit Type | Value | Scope | Source |
|---|---|---|---|
| Queries per day | **1,000,000 qpd** | Per project | [developers.google.com/calendar/api/guides/quota](https://developers.google.com/calendar/api/guides/quota) |
| Queries per minute | **600 req/min** | Per user | Same source |
| Queries per minute | 6,000 req/min | Per project | Same source |

### Drive API

| Limit Type | Value | Scope | Source |
|---|---|---|---|
| Queries per 100 seconds | **1,000 req/100s** | Per user | [developers.google.com/drive/api/guides/limits](https://developers.google.com/drive/api/guides/limits) |
| Queries per 100 seconds | 12,000 req/100s | Per project | Same source |
| Daily queries | Very high (~1B) — no published hard daily cap | Per project | Same source |

> **Note**: Drive API has no published daily hard cap. The per-user burst limit (1,000 req/100s = 10 req/s) is the relevant constraint. WF-11's Drive PATCH calls are so infrequent that burst is not a risk.

### Meet API

| Limit Type | Value | Scope | Source |
|---|---|---|---|
| QPS (burst) | **100 QPS** | Per project | [developers.google.com/meet/api/guides/overview#quotas](https://developers.google.com/meet/api/guides/overview#quotas) |
| Daily cap | None published | Per project | Same source |

> **Note**: Meet API does not publish a daily queries-per-day limit. The 100 QPS burst cap is the relevant constraint, and WF-11's call volume (1 call per conference per 30-min cycle) is nowhere near that.

---

## Per-Workflow API Call Volume

### WF-07: Google Calendar Ingestion (`gCsC7kluZeTg9bcL`)

**Important**: WF-07 uses `joshdelos@chiefaiofficer.com`'s personal OAuth2 credential (ID: `YIeb2RovfB9cQGQh`), **not** the service account in project `high-bee-492616-f4`. All quota consumption by WF-07 is against `joshdelos@`'s per-user OAuth2 quota, completely separate from the `high-bee-492616-f4` project quota.

| API | Calls per Cycle | Cycle Frequency | Daily Calls | Quota Pool Affected |
|---|---|---|---|---|
| Calendar API (`events.list`) | 1 | Trigger-based (push subscription) | Variable, ~10–50 | joshdelos@ personal OAuth2 — NOT project quota |
| GoHighLevel API | 1 per event | Same | Variable | External — irrelevant |
| OpenAI Embeddings | 1 per event | Same | Variable | External — irrelevant |
| Pinecone | 1 per event | Same | Variable | External — irrelevant |

**WF-07 contribution to project `high-bee-492616-f4` quota: ZERO.**

See `docs/SingleBrain_DWD_Scope_Audit.md` for the full API inventory confirming WF-07 uses zero DWD/service account calls.

---

### WF-11: Meet Recording Sync (`IVkTrwmXcpuGDu6J`)

**Schedule**: Every 30 minutes = **48 cycles/day** (confirmed from live n8n workflow: `minutesInterval: 30`)

**Current build (5 nodes, partial):**

| Node | API | Endpoint | Calls per Cycle | Daily Calls |
|---|---|---|---|---|
| List Calendar Events | Calendar API v3 | `GET /calendar/v3/calendars/primary/events` | 1 | **48 qpd** |

**Planned build (19 nodes, per `reports/precious-tickling-thimble.md`):**

| Node | API | Endpoint | Calls per Cycle | Notes |
|---|---|---|---|---|
| Node 3: List Calendar Events | Calendar API v3 | `GET calendars/primary/events?updatedMin=lastRun` | 1 (+ pages) | Incremental via `updatedMin`; pagination adds calls only when >250 events updated |
| Node 4: Paginate Calendar | Calendar API v3 | `GET calendars/primary/events?pageToken=...` | 0–N | N pages beyond first; near-zero in steady state (30-min window = few updated events) |
| Node 6: Get Meet Recordings | Meet API v2 | `GET /v2/conferenceRecords/{conferenceId}/recordings` | 0–M per cycle | M = number of Meet events updated in the 30-min window; median ~0–5 in typical operation |
| Node 10: Route to teams@ Drive | Drive API v3 | `PATCH drive/v3/files/{fileId}?addParents=...` | 0–R per cycle | R = recordings to route; typically 0–3/cycle |
| Node 13: Route to client folder | Drive API v3 | `PATCH drive/v3/files/{fileId}?addParents=...` | 0–R' | Subset of R (matched recordings) |
| Node 14: Route to /Unmatched/ | Drive API v3 | `PATCH drive/v3/files/{fileId}?addParents=...` | 0–R'' | Subset of R (unmatched recordings) |

**WF-11 Admin SDK usage: ZERO.** WF-11 does not call any Admin SDK endpoint. It uses the Calendar API with Super Admin impersonation (`joshdelos@`) to discover domain events — no `admin.googleapis.com` calls.

**WF-11 daily call estimates (fully built, steady state):**

| API | Calculation | Daily Estimate |
|---|---|---|
| Calendar API | 48 cycles × 1 base call + ~0 pagination (steady state) | **~48 qpd** |
| Meet API | 48 cycles × avg 1 conference with new recording/day ÷ 48 = ~0.02 per cycle | **~1–5 qpd** (event-driven) |
| Drive API | ~1–3 routing calls/recording × ~1–3 recordings/day | **~3–9 qpd** |
| Admin SDK | None | **0 qpd** |

> **Estimation note**: WF-11's Meet API and Drive API calls are event-driven, not per-cycle fixed. A day with 5 meetings produces 5 Meet API calls and 5–15 Drive API calls. A day with 0 meetings = 0 Meet/Drive calls. The calendar check fires 48×/day regardless.

---

### WF-12: Calendar Event Watcher (`DSp9WdWAKhxAL3gM`)

**Schedule**: Every 3 minutes = **480 cycles/day** (confirmed from live n8n workflow: `minutesInterval: 3`)

**Domain user count**: ~25 active users (confirmed from WF-12 Node 4 comment: `Found ${items.length} active domain users`, maxResults: 500 for `chiefaiofficer.com`). This audit uses 25 as the baseline; actual count should be verified in Admin Console.

| Node | API | Endpoint | Calls per Cycle | Daily Calls |
|---|---|---|---|---|
| Node 3: List Domain Users | Admin SDK Directory v1 | `GET /admin/directory/v1/users?domain=chiefaiofficer.com` | **1** | **480 qpd** |
| Node 6: Sync Calendar (per user) | Calendar API v3 | `GET calendars/primary/events?syncToken=...` (incremental) | **25** (1 per user) | **12,000 qpd** |
| Node 6: Organizer token + PATCH (per patched event) | Calendar API v3 | `PATCH calendars/primary/events/{eventId}` | 0–K (K = events without teams@) | **Variable** |

**Admin SDK detail**: WF-12 makes exactly 1 `users.list` call per cycle — the Admin SDK is not called per-user, only once to enumerate users. This produces exactly **480 Admin SDK qpd** at a 3-minute cadence.

**Calendar API detail**: Node 6 runs once per user per cycle using incremental sync (`syncToken`). Incremental sync returns only changed events since the last sync, making each call lightweight. In steady state, most calls return an empty delta with just a new `nextSyncToken`. First-run (no syncToken) falls back to full sync (`timeMin=now`) which is also just one call per user. This gives a fixed **25 Calendar API calls per cycle = 12,000 qpd**.

**PATCH calls (adding teams@ attendee)**: Variable. Each PATCH occurs only once per unique event that is missing `teams@chiefaiofficer.com`. Once patched, the syncToken-based incremental sync will still return the event (as changed) but Node 6 checks `attendees.some(a => a.email === 'teams@...')` and skips it. In steady state (all existing events already patched), PATCH rate approaches 0. During initial activation burst: potentially many PATCHes in the first few cycles, then drops to ~new meetings/day rate (~5–10/day for a 25-person org).

**WF-12 daily call estimates:**

| API | Calculation | Daily Estimate | Phase |
|---|---|---|---|
| Admin SDK Directory | 480 cycles × 1 call | **480 qpd** | Permanent (every cycle) |
| Calendar API (sync) | 480 cycles × 25 users | **12,000 qpd** | Permanent (every cycle) |
| Calendar API (PATCH) | ~5–10 new meetings/day | **~5–10 qpd** | Steady state; up to ~100 qpd initial burst |

---

### WF-13: Gemini Notes Ingestion (Projected)

**Status**: Not yet designed. Referenced in `docs/SingleBrain_WF12_Handoff.md` as a future workflow for ingesting Gemini AI-generated notes from Google Meet sessions.

**API usage estimate** (based on WF-11 pattern as directed):

| API | Projected Calls | Basis |
|---|---|---|
| Admin SDK Directory | **0 qpd** | WF-11 pattern — no Admin SDK needed; Gemini Notes are accessible via Drive API on the organizer's account |
| Calendar API | **~48 qpd** | If calendar-first discovery (same as WF-11 30-min cadence), 1 call/cycle |
| Drive API | **~5–20 qpd** | Read/enumerate Gemini Notes files (1 per meeting with notes) |
| Meet API | **0 qpd** | Gemini Notes are Drive artifacts, not Meet API resources |

> **Important caveat**: WF-13 architecture is entirely speculative. If WF-13 requires `users.list` (e.g., to enumerate all user Drives looking for Gemini Notes), it would add to the Admin SDK quota. If it reuses WF-12's already-fetched user list via a shared mechanism, Admin SDK impact would be zero. This projection assumes no Admin SDK calls based on the WF-11 pattern (calendar-first, no directory enumeration).

---

## Aggregate Daily Math

### Admin SDK Directory API (limit: 2,400 qpd)

| Workflow | Daily Calls | Basis |
|---|---|---|
| WF-07 | 0 qpd | Uses personal OAuth2, not service account |
| WF-11 | 0 qpd | Calendar-first discovery; no Admin SDK calls |
| WF-12 | **480 qpd** | 1× `users.list` per cycle × 480 cycles/day |
| WF-13 | 0 qpd (projected) | Estimated; not yet designed |
| **Total** | **480 qpd** | |
| **Utilization** | **480 / 2,400 = 20%** | **✅ Green — 80% headroom** |

### Calendar API (limit: 1,000,000 qpd project; 600 req/min per user)

| Workflow | Daily Calls | Basis |
|---|---|---|
| WF-07 | 0 qpd (project quota) | Uses personal OAuth2 — counted against joshdelos@ user quota separately |
| WF-11 | **~48 qpd** | 1× `events.list` per cycle × 48 cycles/day |
| WF-12 (sync) | **12,000 qpd** | 25 users × 1 `events.list` per user × 480 cycles/day |
| WF-12 (PATCH) | **~5–10 qpd** | Steady state; ~new-meeting rate |
| WF-13 | **~48 qpd** (projected) | If same 30-min cadence as WF-11 |
| **Total** | **~12,106 qpd** | |
| **Utilization** | **~12,106 / 1,000,000 = 1.2%** | **✅ Green — >98% headroom** |

### Drive API (limit: 1,000 req/100s per user; ~1B qpd effective project)

| Workflow | Daily Calls | Basis |
|---|---|---|
| WF-07 | 0 | No Drive calls |
| WF-11 | **~3–15 qpd** | 1–3 PATCH calls per recording × ~1–5 recordings/day |
| WF-12 | 0 | No Drive calls in current build |
| WF-13 | **~5–20 qpd** (projected) | Gemini Notes file reads |
| **Total** | **~8–35 qpd** | |
| **Utilization** | **Negligible** | **✅ Green — >99% headroom** |

### Meet API (limit: 100 QPS burst; no daily cap published)

| Workflow | Daily Calls | Basis |
|---|---|---|
| WF-07 | 0 | No Meet API calls |
| WF-11 | **~1–10 qpd** | 1× `conferenceRecords/{id}/recordings` per discovered conference |
| WF-12 | 0 | No Meet API calls |
| WF-13 | 0 | No Meet API calls (Gemini Notes are Drive artifacts) |
| **Total** | **~1–10 qpd** | |
| **Utilization** | **Far below QPS burst threshold** | **✅ Green** |

---

## Per-User Quota Analysis (Calendar API: 600 req/min per user)

The Calendar API per-user rate limit is the most likely operational constraint as call volume increases, since WF-12 impersonates each domain user individually.

| Impersonated User | Workflow | Calendar Calls/Minute | Peak req/min | vs 600 req/min limit |
|---|---|---|---|---|
| `joshdelos@chiefaiofficer.com` | WF-11 (calendar discovery) | 1 call / 30 min = 0.033/min | **0.033 req/min** | ✅ 0.006% |
| `joshdelos@chiefaiofficer.com` | WF-07 (OAuth2, separate) | Trigger-based, ~0.03/min | (separate OAuth2 pool) | N/A |
| Each domain user (×25) | WF-12 (incremental sync) | 1 call / 3 min = 0.33/min | **0.33 req/min per user** | ✅ 0.055% |
| `joshdelos@chiefaiofficer.com` | WF-12 Node 2 (Admin token) | JWT build only, no Calendar call | 0 req/min | ✅ N/A |

> **Key finding**: No user approaches the 600 req/min per-user Calendar limit. WF-12's per-user rate is 0.33 req/min (one sync call every 3 minutes), which is **0.055% of the 600 req/min limit**. Even if WF-12 cadence were increased to every 30 seconds, per-user rate would still be only 2 req/min (0.3% of limit).

**N1 gap (per-user Calendar contention) from chatroom debate**: Now resolved. The concern was WF-07 + WF-11 + WF-12 all impersonating `joshdelos@` simultaneously. In the current design:
- WF-07 uses personal OAuth2 (separate pool)
- WF-11 impersonates `joshdelos@` for calendar discovery but at 1 call/30min (negligible)
- WF-12 impersonates **each domain user individually** for their own calendar sync — not `joshdelos@`

There is no meaningful per-user rate limit risk with the current architecture.

---

## Headroom & Mitigation

### Admin SDK (20% utilized — lowest headroom of any API)

Current utilization is comfortable, but this is the only API with a meaningful daily limit relative to projected usage. Mitigation options in priority order:

| Mitigation | Impact | Effort | Recommended? |
|---|---|---|---|
| **Cache user list** — refresh every 15 min instead of every 3 min | Cuts Admin SDK from 480 to 96 qpd (4% utilization) | Low — change one trigger parameter | **Yes — implement at WF-12 activation** |
| **Slow WF-12 cadence** — 5 min instead of 3 min | Cuts Admin SDK from 480 to 288 qpd (12%) | Trivial | Yes, if cache is not implemented |
| **Split triggers** — keep calendar sync at 3 min, user list refresh at 15 min | Architecturally cleaner; calendar sync still every 3 min | Medium — requires WF-12 redesign | Consider for V1 |
| **Request quota increase** | Can raise Admin SDK limit via GCP Console | Low effort, ~1 week approval time | Pre-emptive if WF-13 needs Admin SDK |

> **Priority recommendation**: Before activating WF-12, implement user-list caching (refresh every 15 min). This drops Admin SDK utilization from 20% to 4%, creating headroom for WF-13 and any future workflows.

### Calendar API (1.2% utilized — no action needed)

No mitigation needed. Headroom exceeds 98%. Even at 10× current volume, utilization would be ~12%.

### Drive API (negligible — no action needed)

No mitigation needed.

### Meet API (negligible — no action needed)

No mitigation needed.

---

## Action Plan

**For joshdelos@:**

1. **Verify current Admin SDK quota allocation** in GCP Console → APIs & Services → Quotas for project `high-bee-492616-f4`. Filter to `admin.googleapis.com`. Confirm the "Queries per day" quota shows 2,400 (the default). Some Workspace editions have higher default quotas — if yours shows >2,400, the headroom is even larger.

2. **Compare against this document's projections**: The 480 qpd Admin SDK estimate assumes exactly 480 cycles at 3-minute cadence. If the workflow runs slightly more or less (due to n8n scheduling jitter), actual should be within ±5%.

3. **Before activating WF-12**: Implement user-list caching (see Headroom section above) or reduce cadence to 5 minutes. This is the single most important pre-activation step from a quota perspective.

4. **Admin SDK ≥50% (>1,200 qpd)**: Implement caching AND request a quota increase via GCP Console → APIs & Services → Quotas → "Queries per day" → Request increase. Google typically approves 10× increases within a few business days for Workspace DWD use cases.

5. **Admin SDK <50% (current state)**: No action needed — continue building. Re-evaluate when WF-13 is designed.

6. **Re-run this audit before activating WF-13**: If WF-13 requires Admin SDK calls (e.g., listing users to find Gemini Notes), the aggregate Admin SDK utilization will increase. Re-compute with WF-13's actual call count before activating.

7. **Calendar API: no action needed** at any foreseeable usage level given the 1,000,000 qpd limit.

---

## Verification

**After WF-12 activates and runs for 24 hours:**

1. **GCP Console → APIs & Services → Metrics** → select `admin.googleapis.com` → view "Requests" time series. Verify daily total ≈ 480 calls ±10% (acceptable range: 430–530).

2. **If actual Admin SDK calls > 600/day**: Investigate for unexpected loops or retries in WF-12's Node 2 (Admin Token + State) or Node 3 (List Domain Users). The most likely causes:
   - n8n retry on API error (each retry = extra call)
   - Multiple concurrent executions if a previous run didn't finish before the 3-min trigger fires again

3. **Calendar API verification**: `googleapis.com/calendar/v3/...` requests should total ≈ 12,000–12,050/day (25 users × 480 cycles + small overhead). Verify in GCP Metrics.

4. **After any refactoring** that changes cycle frequency or per-cycle call count, recalculate this document's estimates and update the TL;DR table.

---

## Assumptions & Caveats

| Assumption | Value Used | Confidence | Where to Verify |
|---|---|---|---|
| Domain user count | 25 | Medium | Admin Console → Directory → Users; or WF-12 Node 4 execution log shows actual count |
| WF-11 cadence | 30 min | High | Confirmed from live n8n workflow (`minutesInterval: 30`) |
| WF-12 cadence | 3 min | High | Confirmed from live n8n workflow (`minutesInterval: 3`) |
| WF-12 Admin SDK calls/cycle | 1 | High | Confirmed from Node 3 code — one `GET /users?domain=chiefaiofficer.com` call per cycle |
| WF-13 Admin SDK calls | 0 | Low | WF-13 not yet designed; could be 0 or up to 480 qpd if user enumeration is needed |
| Calendar PATCH calls/day | 5–10 steady state | Medium | Depends on meeting frequency; initial burst may be higher |
| Meet API calls/day | 1–10 | Low | Depends on recording frequency; could be 0 on quiet days |

---

## References

- Admin SDK Directory API quota limits: https://developers.google.com/admin-sdk/directory/v1/limits
- Calendar API quota limits: https://developers.google.com/calendar/api/guides/quota
- Drive API quota limits: https://developers.google.com/drive/api/guides/limits
- Meet API quotas: https://developers.google.com/meet/api/guides/overview#quotas
- WF-11 live workflow: n8n `IVkTrwmXcpuGDu6J` (inspected via MCP, 2026-04-14)
- WF-12 live workflow: n8n `DSp9WdWAKhxAL3gM` (inspected via MCP, 2026-04-14)
- WF-11 design plan: `reports/precious-tickling-thimble.md`
- WF-12 design plan: `reports/prancy-moseying-summit.md`
- DWD scope inventory: `docs/SingleBrain_DWD_Scope_Audit.md`
- WF-12 handoff: `docs/SingleBrain_WF12_Handoff.md`
