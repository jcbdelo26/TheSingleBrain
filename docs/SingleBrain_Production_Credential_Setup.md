# Single Brain — Production Credential Setup

**Date**: 2026-04-14
**Task**: 13.1 of Track B (Business Plus plan)
**Result**: Approach A (updated existing credential via MCP)

## What Was Done

Updated existing credential `dl5FSMoE2LKSAdMG` ("Google Service Account - teams calendar and google meet") using the `n8n_manage_credentials` MCP tool (action: `update`). The UI had stripped actual newlines from the PEM on a prior save, breaking the credential. The MCP tool preserves real newline characters (0x0A).

Fields set:
- `email`: `n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`
- `privateKey`: Full PEM with real newlines extracted from Node 2 ("Admin Token + State") of WF-12 V0 (`DSp9WdWAKhxAL3gM`) — the `\\n` sequences in the JSON-encoded jsCode were converted to actual newlines (0x0A) before submitting to the credential store
- `inpersonate`: `true`
- `delegatedEmail`: `joshdelos@chiefaiofficer.com`
- `httpNode`: `true`
- `httpWarning`: `""` (required by schema when `httpNode: true`; UI-only notice field)
- `scopes`: `https://www.googleapis.com/auth/calendar.events https://www.googleapis.com/auth/meetings.space.readonly https://www.googleapis.com/auth/drive https://www.googleapis.com/auth/admin.directory.user.readonly`

Schema note: The `googleApi` credential type requires `httpWarning` (type `notice`) when `httpNode: true`. This field must be included even though it carries no functional value — omitting it causes a `VALIDATION_ERROR`.

## Verification

- Test endpoint: `https://admin.googleapis.com/admin/directory/v1/users?domain=chiefaiofficer.com&maxResults=1`
- HTTP status: 200
- Response sample: `users[0].primaryEmail = admin@chiefaiofficer.com` (Admin CAIO, isAdmin: true)
- Test workflow ID: `Zn7IsHrXBT3OdkfK` (webhook trigger, path `task-13-1-cred-test`)
- Test workflow deletion confirmed: yes

## Notes

- This credential is now ready for use by Task 13.2 (WF-12 refactor).
- The credential's stored `delegatedEmail` defaults to `joshdelos@chiefaiofficer.com` but can be overridden per-call by the consuming workflow.
- For per-user calendar sync (Node 6 in the WF-12 refactor), the workflow will still need a Code-node JWT pattern since `googleApi` stores a single fixed `delegatedEmail`. That pattern is Task 13.2's concern, not 13.1.
- Always use MCP (`n8n_manage_credentials`) — never the n8n UI — when setting PEM keys. The UI strips actual newlines, corrupting the key.

## Reference

- Phase 0 result: `docs/SingleBrain_Phase0_Credential_Gate.md`
- Scope audit: `docs/SingleBrain_DWD_Scope_Audit.md` (4 minimum-viable scopes)
