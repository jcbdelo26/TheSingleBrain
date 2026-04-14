# Single Brain — Phase 0 Credential Gate Result

**Date**: 2026-04-13
**Test Duration**: ~8 min (Test 1 only — hard stop after first PASS)
**Verdict**: Approach A (native n8n credential)

## Tests Executed

| # | Test | Outcome | Notes |
|---|---|---|---|
| 1 | JSON key file paste via MCP (real newlines in privateKey) | PASS | HTTP 200 + valid user list from Admin Directory API; DWD to joshdelos@ succeeded |
| 2 | Escaped-newline PEM | not-run | Test 1 passed; no need to proceed |
| 3 | Generic OAuth2 JWT-bearer | not-run | Test 1 passed; no need to proceed |

### Test 1 Detail

- Credential type used: `googleApi`
- Fields set: `email`, `privateKey` (real newlines, not `\n` escapes), `inpersonate: true`, `delegatedEmail: joshdelos@chiefaiofficer.com`, `httpNode: true`, `scopes: https://www.googleapis.com/auth/admin.directory.user.readonly`, `httpWarning: <notice string>`
- Test endpoint: `GET https://admin.googleapis.com/admin/directory/v1/users?domain=chiefaiofficer.com&maxResults=1`
- Result: HTTP 200, returned `admin@chiefaiofficer.com` user record with full profile
- Execution time: 1143 ms

**Root cause of V0 failure confirmed**: The n8n UI strips newlines from PEM keys when saving via the browser. The MCP bypass writes the key with proper newlines, which is what OpenSSL requires for RSA parsing. The `googleApi` credential type itself is fully capable of JWT-bearer grant + DWD delegation — the bug was never in n8n's credential logic, only in the UI input sanitization.

**Secondary finding**: The `googleApi` schema requires `httpWarning` (a notice field) whenever `httpNode: true` is set. This is a UI-only field and its value is arbitrary. Future credential creation via MCP must include it alongside `scopes` when `httpNode: true`.

## Decision: Approach A

**Use native n8n `googleApi` credential for WF-12 refactor.**

Rationale:
- The credential type correctly handles JWT signing, token exchange, and DWD delegation internally
- n8n's HTTP Request node with `authentication: predefinedCredentialType` + `nodeCredentialType: googleApi` passes the bearer token automatically — no manual Authorization header needed
- The PEM newline bug is a UI-only issue; credentials created or updated via MCP (or the n8n REST API) preserve proper PEM formatting
- Approach A eliminates: 2 Code nodes (JWT build + token exchange), the `https` stdlib workaround, and inline PEM storage in workflow JSON

## If Approach A: WF-12 Refactor Path

Replace Nodes 2 and 6 (manual JWT+token logic) with native credential authentication on HTTP Request nodes:

| Current Node | Type | Replacement |
|---|---|---|
| Node 2 "Admin Token + State" | Code (JWT + https token exchange) | HTTP Request node — `GET /admin/directory/v1/users` with `googleApi` credential, delegated to `joshdelos@` |
| Node 3 "List Domain Users" | HTTP Request (manual Bearer header) | Merge into Node 2 — single HTTP Request node with credential handles auth |
| Node 6 "Sync Calendar + Find Events" | Code (JWT + `$helpers.httpRequest` + sync logic) | Split: (a) HTTP Request node with `googleApi` credential for Calendar Events API, (b) retain Code node for sync token logic only |
| Node 8 "PATCH: Add teams@" | Code (`$helpers.httpRequest`) | HTTP Request node with `googleApi` credential, delegated to organizer email (dynamic per-event) |

**Credential to create for production**: One `googleApi` credential per delegated scope set needed:
- Admin Directory scope (`admin.directory.user.readonly`) — delegated to `joshdelos@` (super admin)
- Calendar Events scope (`calendar.events`) — delegated per-user dynamically (requires per-user impersonation; may need one credential per user OR retain Code node for dynamic DWD)

**Important constraint**: n8n's `googleApi` credential stores a single `delegatedEmail`. For dynamic per-user DWD (different user per loop iteration), a Code node with `$helpers.httpRequest` + a stored credential reference is still needed for the calendar sync portion. However, the Admin Directory call (Node 2/3) and the teams@ PATCH (Node 8 with organizer token) can both use native credentials with fixed delegation targets.

**Net savings**: Eliminate inline PEM from workflow JSON export (security win), remove `crypto`/`https` stdlib dependency in Code nodes, reduce Code node count from 4 to 2.

## If Approach B: Subworkflow Auth Path

Not applicable — Test 1 passed. For reference, the subworkflow auth plan is documented in `reports/scalable-herding-treehouse.md` Phase B section.

## Cleanup Confirmation

- Test credentials deleted: `BZ7GWDtY61B63S7h` ("Google SA — Single Brain (Phase 0 Test)") — confirmed absent from credential list
- Test workflows deleted: `qn7FlB6cxlKZRzCW` ("PHASE-0-TEST — SA Credential Gate (DELETE AFTER TEST)") — confirmed absent from workflow list
- Pre-existing credentials/workflows: untouched (verified by listing)
  - `dl5FSMoE2LKSAdMG` ("Google Service Account - teams calendar and google meet") — present, unmodified
  - `DSp9WdWAKhxAL3gM` ("WF-12: Calendar Event Watcher (V0)") — present, unmodified
