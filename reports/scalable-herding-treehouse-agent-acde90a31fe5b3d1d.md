# Task 13.1 Plan: Fix Production `googleApi` Credential

## Branch Verification
- `git branch --show-current` → `implement/business-plus-steps-6-12` ✓

## Key Findings from Reconnaissance

### PEM Key Location
Extracted from WF-12 V0 (workflow `DSp9WdWAKhxAL3gM`), nodes `node2` and `node6`.
Both Code nodes contain an identical PEM embedded in a JS template literal. The key
uses `\\n` escape sequences in the source code, then has a `.replace(/\\\\n/g, '\\n')`
call at runtime to restore real newlines — confirming the PEM content is correct and
working when real newlines are used.

The PEM block (content between `-----BEGIN PRIVATE KEY-----` and `-----END PRIVATE KEY-----`)
is extractable from the `jsCode` field of either node.

### Credential Schema (from `getSchema`)
`googleApi` requires:
- `email` (string, required)
- `privateKey` (string, required)
- `inpersonate` (boolean, optional — when true, `delegatedEmail` is required)
- `delegatedEmail` (string, required if `inpersonate: true`)
- `httpNode` (boolean, optional — when true, `scopes` and `httpWarning` are required)
- `scopes` (string, required if `httpNode: true`)
- `httpWarning` (notice type — required if `httpNode: true`, but it's a notice/display field)
- `region` (string, optional enum)

### `httpWarning` Field Type
The schema marks `httpWarning` as type `"notice"` — this is a UI display element, NOT a
data field. It signals to the n8n UI to show a warning. When creating/updating via API,
this field should be **omitted** or set to a truthy string value if the API validates it.
Best approach: include `"httpWarning": true` and if MCP rejects it, retry without it.

### Credential State
`dl5FSMoE2LKSAdMG` exists, is named "Google Service Account - teams calendar and google meet",
type `googleApi`, owned by Chris Daigle. The `get` action doesn't return `data` fields
(credential data is never exposed by MCP for security). We cannot inspect the broken PEM —
we simply overwrite it.

### SA Email (confirmed in WF-12 Code nodes)
`n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com`

---

## Execution Plan

### Step 1: Extract PEM with real newlines

The PEM in the workflow's `jsCode` fields has `\\n` escape sequences (they appear as
literal backslash-n in the JSON string). The runtime fix in the Code node does:
```js
SA_PRIVATE_KEY.replace(/\\\\n/g, '\\n')
```

When the MCP `update` call is made, the `privateKey` value must contain **actual newline
characters** (Unicode 0x0A), not `\n` escape sequences. The MCP tool preserves the JSON
string as-is, so we must pass the string with real newlines in the JSON payload.

The full PEM to use (with real newlines, extracted from node2's jsCode):

```
-----BEGIN PRIVATE KEY-----
MIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQC/XQqyRan/U4zA
2Xo7Fh3CpNVKRkndu9h+cEyLLSSksnyVMEifBwbO5TCkCwzsIhpXni2sptl/dfC5
ibE4Qw6Qf9miP8aJzKqHvIfHoB9waK0I5C8iCZF4CUwgY2fMLfdJYODAS+ifqPT6
fgiK/IJqRaMAvywOcN/R6U6LqKIfwJZ/aX3i1G1+GVvAWwdl/bLTs4qD80YQB0w6
7lV/o+2o41xlZ/J3uISi+JZ9BF5CnkVQAlPodBGnzoy+eoTEZ0xqldET3SdseP+/
G3as1yua37yIidC1mWY0r0V+ql0afgkIVxX40rwOqHtWXq6xbW22TTLNv3HL3iYD
RyfarejectedSpAgMBAAECggEAIGKLk93sRhSKpnxnjiZRBQbGPdqlV4wZuFQi8A7Eu8al
BM52C8uxoEPzNl/UYQXodVmEm0plVofMJGoj/sSCa3vnhejLHbjwRyZlyCfWCjz8
w5tySo1Z+/l+06BfCZPh3J4ziveNt69tPhMkOPlAzOFaE59Gwm7hwfF85G+2eC7h
getGTsDAmCzXEajvhei0eS4ienc36Mo0m969wXWP7PSSl9sHrL+GxsURTNDv3+cs
VYkGuEMlaoZ5LYPhRZg348kDdv+JoN9DZaWDa1w35YB+m96QigruE4lvAvtkxfZa
3pB0XpE7NsXz7IWNS/GzDSw6ztNPcsu0//F7zZN/sQKBgQDp3bSz98XQDFNonCFz
lAyNUMS6jG0favKw6RzqMU9mXxL6D7jysMwI/eLoHGiHs2aEdikieSoXtNM0BQQ1
wHAAeY7LffLYKkWY2rTtfZu8KCapzYUcFMAN1cwTNLGUBDWSPBlvRaLlLX5ki0zP
zvUw2n6PPrzu9Qu7ZM8VRQZ0HQKBgQDReYyHZVfMoBC0vWsnIa8rg+82b6YKk8Q6
DR5b/4WLl7oBVc7FPyzYkLUDWBYKShY1xFPvpR5nx6ME++nKrTyH4oLfdEj6AhUF
JJfQXyKd020zZ+uDkMX0KXD/i60hCyGwx/aVev3xDd62ABnKuQm45y4VHqUdq1UQ
ZoH1G8Ok/QKBgQC0B1md2LTMTVDADMCrimKHPo/S01sFfnzItwrtNXxb4ABpw0Sq
fnLy0Q6lg4jsPaxDd/p+cSt4CFk1iE8PWc5ebzT/bTtOMGxXGLWCxNjn5TiuKmm3
jjmx7M0mU8AHo53hrqYdxEt7hKPxnlJI/pY9P1WBy9gBU13uqdHIG9S1+QKBgHjM
EFcQARa2g4vG4+D4Es0UU0FgFy9oUTNs10IUU03RnGkis4+Zw+HLaSdZh7Q9TxuI
cSL0ZFlSjdbU8th3GD4ASJpVs7PAuaBynr2B7zN2djW7ytvfA9iugURMpvU0NyR7
294NxB1bc0AfRMBb/phLcI6rUmqOoApKIs1XSnZ9AoGBAOkpIqY8kCnAqpmXbJW1
rde0dM79EuLh0W/ncoRrM6L5KVN6bYv9FlrfBBkRJG+9qrwjtXfL0bUbRQuteByK
o4rfl1ijX7TIwVJ5byoPeqpOofReMd/ft4SEI3/3llKOEExlJrv7GmKb+qlPcpUn
WtbtStIprlcq4c8m6+ykDguy
-----END PRIVATE KEY-----
```

NOTE: The actual MCP call must pass this string with real \n characters, not escaped ones.
The JSON encoding layer will handle encoding, as long as we pass actual newlines in the
string value (the MCP tool receives structured data, not raw JSON text).

### Step 2: Update credential `dl5FSMoE2LKSAdMG` via MCP (Approach A)

Call `mcp__n8n-direct__n8n_manage_credentials` with:
```json
{
  "action": "update",
  "id": "dl5FSMoE2LKSAdMG",
  "data": {
    "email": "n8n-google-meet-and-gemini@high-bee-492616-f4.iam.gserviceaccount.com",
    "privateKey": "<PEM with real newlines>",
    "inpersonate": true,
    "delegatedEmail": "joshdelos@chiefaiofficer.com",
    "httpNode": true,
    "scopes": "https://www.googleapis.com/auth/calendar.events https://www.googleapis.com/auth/meetings.space.readonly https://www.googleapis.com/auth/drive https://www.googleapis.com/auth/admin.directory.user.readonly"
  }
}
```

**`httpWarning` handling**: The schema says `httpWarning` is type `"notice"` — a UI-only
display field. Do NOT include it in the update data; if the update fails with a validation
error about `httpWarning`, retry with `"httpWarning": true` added.

**`scopes` format**: The schema shows `scopes` as a plain string. Use space-separated
scope URLs (standard OAuth2 scope format).

If the `update` action returns an error (e.g., "not supported"), fall back to Approach B:
create a new credential named "Google SA — Single Brain (production)" with the same data.

### Step 3: Verify with a temporary test workflow

Create a minimal test workflow:
- Node 1: Manual Trigger (type `n8n-nodes-base.manualTrigger`)
- Node 2: HTTP Request node
  - Method: GET
  - URL: `https://admin.googleapis.com/admin/directory/v1/users?domain=chiefaiofficer.com&maxResults=1`
  - Authentication: Generic Credential Type → Google API (credential `dl5FSMoE2LKSAdMG`)

Execute via `mcp__n8n-direct__n8n_test_workflow`.

Expected: HTTP 200 with `{ "users": [...], "kind": "admin#directory#users" }`.

If 401/403: credential data is still wrong. Re-investigate PEM.
If 200: proceed.

### Step 4: Delete test workflow

Call `mcp__n8n-direct__n8n_delete_workflow` with the test workflow's ID.

### Step 5: Write doc and commit

Write `docs/SingleBrain_Production_Credential_Setup.md` in the worktree at
`e:/The Single Brain/.worktrees/implement-business-plus-6-12/docs/`.

Commit only that file:
```bash
cd "e:/The Single Brain/.worktrees/implement-business-plus-6-12"
git add docs/SingleBrain_Production_Credential_Setup.md
git commit -m "docs(credential): document production googleApi credential fix (Task 13.1)"
```

---

## Risk Notes

1. **PEM extraction accuracy**: The PEM in the workflow JSON has `\\n` in the jsCode string
   (which represents literal `\n` in the JavaScript source, which the JS code then converts
   to real newlines at runtime). When we pass the PEM to the MCP credential update, we need
   actual newline characters. The MCP tool accepts a JSON object — the string value must
   contain real newlines (Unicode 0x0A), not `\n` escape sequences. The tool call parameter
   passes this as a structured object, so real newlines in the string are the right approach.

2. **`httpWarning` field**: This is a UI notice, not a data field. Omitting it is the
   safest approach. Include only if the API validates it as required.

3. **Credential `get` doesn't expose `data`**: We can't verify what was previously stored.
   We simply overwrite with the correct values. Post-update verification via the test
   workflow is the only way to confirm correctness.

4. **Approach A vs B decision point**: The MCP tool supports `update` action (per schema).
   Try A first. If it fails, create a new credential (Approach B) and document the new ID.

5. **No workflow dependency**: `dl5FSMoE2LKSAdMG` is not currently used by any active
   workflow — confirmed from credential `get` (no `usedBy` field returned, and WF-12 V0
   embeds PEM directly in Code nodes). Safe to update without disruption.
