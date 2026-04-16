# Subagent Verification Report — R7 (2026-04-17)

**Artifact**: Three production issues discovered during fast-track end-to-end testing
**Date**: 2026-04-17
**Rounds**: 1 (opus reviewer)
**Prior rounds**: R1-R3 (Phase 1 build, 2026-04-16), R4 (Node 18b IIFE), R5 (co-validate Node 18b fix), R6 (co-validate Option C)

## Review Verdict: ISSUES_FOUND (3 confirmed, 0 new, 1 edge case added)

All three issues correctly diagnosed by implementer. Reviewer confirmed root causes, elevated Issue 3 to highest priority, identified one additional edge case (timingSafeEqual length mismatch).

## Issues Found

| # | Severity | Location | Problem | Status |
|---|----------|----------|---------|--------|
| 3 | **P0 critical** | WF-11 + WF-11b-Promote: 7 EW nodes at typeVersion 1 | `onError: continueErrorOutput` may be silently ignored at v1. BQ failures crash main pipeline with no alerting. | Pending: verify empirically, then upgrade to v1.2 |
| 1 | **P0 blocker** | WF-11b-Commands: `Verify Slack Signature` | n8n webhook parses URL-encoded body → `JSON.stringify(parsed)` ≠ raw body → HMAC never matches | Pending: enable `rawBody: true` on webhook |
| 1b | minor | WF-11b-Commands: `Verify Slack Signature` | `timingSafeEqual` throws TypeError on length mismatch | Pending: add length pre-check |
| 2 | **P1 operational** | WF-12 Node 9 + WF-11 Node 17 + WF-11b-Promote | `sb_category` never set. All promotes blocked. | Pending: design decision |

## Reviewer's Key Insight

> "If `onError: continueErrorOutput` is silently ignored at v1, you get fail-hard with no alerting — the exact opposite of the intended behavior. The architecture was explicitly designed for fail-soft audit writes."

Issue 3 is highest-risk despite being least visible. Issues 1 and 2 are user-facing; Issue 3 is a silent architectural compromise that manifests only under failure conditions.

## Simplifications

1. Issue 1: single webhook config change + one Code line change
2. Issue 2: manual override in promote payload (hours, not days)
3. Issue 3: 5-minute empirical test resolves the unknown
4. All 7 EW nodes upgradeable in one atomic MCP call

## Recommended Fix Order

1. **Issue 3**: Verify EW v1 onError (empirical), then upgrade to v1.2
2. **Issue 1**: Enable rawBody on webhook, fix signature code
3. **Issue 2**: Short-term manual override, medium-term Phase 2

## Bugs Found and Fixed Earlier This Session (for context)

| # | Bug | Fix | Verified |
|---|-----|-----|----------|
| A | Node 18b IIFE expression corrupted | Node 18a Code v2 + simplified jsonBody | Test B: ok:true (exec 13759) |
| B | Blocked promotes delete record from Pinecone | Is Skipped? IF + Blocked Result | Test A: skipped=false routed correctly |
| C | V4 tombstone `$json.recordId` undefined | Changed to `$('Record Exists + Route')...` | Test A: all 13 nodes success (exec 13754) |

## Changes Made

None yet for R7 issues — all fixes pending implementation.
