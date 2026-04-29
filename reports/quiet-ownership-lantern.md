# Plan: V0-Test-Kit Workflow — One-Shot Probe for Path Y-alt / Y-strict Selection

**Parent plan**: [`reports/provide-clarity-what-s-the-splendid-journal.md`](provide-clarity-what-s-the-splendid-journal.md) §16.4 + §17
**Date**: 2026-04-22 ~20:00Z (post R1 self-review + R2 Codex co-validate)
**Task type**: One-shot verification tooling build via n8n-direct MCP
**Review history**: R0 draft → R1 self-review (7 findings) → R2 Codex co-validate (5 findings) → this revised spec
**Outcome gates**: Selects Track 2 ship path — Y-alt (transferOwnership, ~6 atomic ops) vs Y-strict (hardened Option C, slip to Apr 24 AM)

## 1. Objective and Non-Goals

**Objective**: Replace 20-30 minutes of manual n8n-UI configuration with a single `Execute Workflow` click followed by a single JSON copy-paste. Deliver the concrete `parents[]` value (parent §16.4 gate) and transferOwnership feasibility signal (Y-alt vs Y-strict gate) in ~2 minutes of PTO clicking.

**Non-goals**:
- Not modifying WF-11/12/13 (Phase B freeze stays intact)
- Not creating long-lived helper infrastructure (workflow marked for deletion)
- Not shipping Option C or B-alt itself — only the feasibility probe that selects between them

## 2. Context Recap

Parent §16 R2-Codex flagged Option C (grant-revoke) as a brittle freeze-time design. Option B-alt (transferOwnership) was dismissed as "⚠️ Uncertain fallback" without ever being tested. A 2-minute API probe on a throwaway file answers the question definitively. Parent §17 hand-wrote the test kit with APIs Explorer URLs; PTO (non-technical) selected super-admin DWD impersonation via n8n over asking Allison directly.

This R0 → R1 → R2 review cycle materially reshaped the original 6-node parallel design into a 5-node linear design with a summary Code node. Key changes:
- **Dropped teams@ credential dependency** (R2 Codex #2): V0d-3 verify reads `owners` as Allison, who retains file access post-transfer via default Editor role
- **Dropped V0d-4 cleanup node** (R2 Codex #3 + R1 S-R1): manual trash in Drive UI is 5 seconds and eliminates the post-transfer permission ambiguity
- **Added Summary Code node** (R2 Codex #1 + R1 C3): one JSON output for PTO to copy, error capture forced via `alwaysOutputData: true`
- **Collapsed pre-flight to one check** (R2 Codex #4 + R1 C1/C2): "does an Allison-impersonation credential exist or can one be made with accessible SA key material?"
- **Linear connections** (R1 M-R2): simpler non-technical UX than parallel fan-out

## 3. Pre-flight (single blocker)

**P1 — Allison-impersonation credential availability**

- MCP: `n8n_manage_credentials` list op to enumerate credentials
- Search for any credential whose config shows delegated user / impersonation target = `allison@chiefaiofficer.com`
- Decision tree:
  - **Exists**: capture credential ID + name → proceed to §4 build
  - **Does not exist, MCP supports credential create**: create programmatically using the SA JSON key from the existing `n8n Google Meet and Gemini Notes` OAuth client (client ID `111110583348493424565`, confirmed in V0-b). Key material is stored in existing n8n credentials; needs to be re-keyed if the UI can't duplicate-and-edit
  - **Does not exist, MCP can't create, UI can duplicate-and-edit**: ask PTO to perform 2-minute credential duplication in n8n UI with impersonation target changed to Allison. Pause build until PTO confirms credential name
  - **Does not exist, no creation path works**: abort Path 1. Escalate: either ask Allison directly (parent §17 Path 2 with APIs Explorer) or slip V0-d to tomorrow when Allison is online

## 4. Workflow Spec (revised)

**Name**: `V0-Test-Kit (DELETE AFTER 2026-04-22)`
**Active**: `false`
**Settings**: `saveExecutionProgress: false`
**Trigger**: Manual only

### 4.1 Nodes

| # | Name | Type | Credential | Key behaviors |
|---|------|------|------------|---------------|
| 0 | `Manual Trigger` | `n8n-nodes-base.manualTrigger` (v1) | — | Entry point |
| 1 | `V0a Read Parents` | `n8n-nodes-base.httpRequest` (v4.2) | A (Allison) | onError: continueRegularOutput; alwaysOutputData: true |
| 2 | `V0d-1 Create Test File` | `n8n-nodes-base.httpRequest` (v4.2) | A (Allison) | onError: continueRegularOutput; alwaysOutputData: true |
| 3 | `V0d-2 Transfer Ownership` | `n8n-nodes-base.httpRequest` (v4.2) | A (Allison) | onError: continueRegularOutput; alwaysOutputData: true — capture 403 in body, not in error edge |
| 4 | `V0d-3 Verify as Allison` | `n8n-nodes-base.httpRequest` (v4.2) | A (Allison) | onError: continueRegularOutput; alwaysOutputData: true — Allison reads `owners` field (she retains access post-transfer as default Editor) |
| 5 | `Summary` | `n8n-nodes-base.code` (v2) | — | Aggregates all 4 HTTP outputs into one JSON with derived decision |

**All HTTP nodes use `onError: continueRegularOutput` + `alwaysOutputData: true`** — per R2 Codex #1, this guarantees error payloads land in the normal output stream (where the Summary Code node can read them via `$('NodeName').item.json`) rather than the error edge (which would require separate wiring).

### 4.2 Connections (linear chain)

```
Manual Trigger → V0a Read Parents → V0d-1 Create Test File → V0d-2 Transfer Ownership → V0d-3 Verify as Allison → Summary
```

No parallel branches, no error edges. Simpler for non-technical UX.

### 4.3 Node 1 — V0a Read Parents

- Method: `GET`
- URL: `https://www.googleapis.com/drive/v3/files/1fyu_SycPb_kIAhRA3S_RrhW4Rwr0bC7V`
- Query params:
  - `fields`: `id,name,parents,driveId,owners(emailAddress,displayName),capabilities(canEdit,canAddChildren),trashed`
  - `supportsAllDrives`: `true`

### 4.4 Node 2 — V0d-1 Create Test File

- Method: `POST`
- URL: `https://www.googleapis.com/drive/v3/files`
- Query params:
  - `supportsAllDrives`: `true`
  - `fields`: `id,name,parents,owners(emailAddress)`
- Body (JSON):
  ```json
  {
    "name": "v0d-throwaway-2026-04-22.txt",
    "mimeType": "text/plain"
  }
  ```

### 4.5 Node 3 — V0d-2 Transfer Ownership

- Method: `POST`
- URL: `https://www.googleapis.com/drive/v3/files/{{ $('V0d-1 Create Test File').item.json.id }}/permissions`
- Query params:
  - `transferOwnership`: `true`
  - `moveToNewOwnersRoot`: `true`
  - `supportsAllDrives`: `true`
  - `sendNotificationEmail`: `false`
- Body (JSON):
  ```json
  {
    "role": "owner",
    "type": "user",
    "emailAddress": "teams@chiefaiofficer.com"
  }
  ```

### 4.6 Node 4 — V0d-3 Verify as Allison

- Method: `GET`
- URL: `https://www.googleapis.com/drive/v3/files/{{ $('V0d-1 Create Test File').item.json.id }}`
- Query params:
  - `fields`: `id,owners(emailAddress),capabilities(canEdit,canAddChildren,canDelete),parents`
  - `supportsAllDrives`: `true`
- Credential: **A (Allison)** — NOT teams@. Allison retains read access as default Editor post-transfer; reading `owners` tells us who the file belongs to after V0d-2.

### 4.7 Node 5 — Summary (Code)

- Type: `n8n-nodes-base.code` typeVersion 2
- Language: JavaScript
- Code:

```javascript
const v0a = $('V0a Read Parents').item.json;
const v0d1 = $('V0d-1 Create Test File').item.json;
const v0d2 = $('V0d-2 Transfer Ownership').item.json;
const v0d3 = $('V0d-3 Verify as Allison').item.json;

// Derive decision from V0d-3 owners
let decision = 'investigation';
let reason = '';
const v0d3_owner = v0d3?.owners?.[0]?.emailAddress;
const v0d2_has_error = v0d2?.error || (v0d2?.role && v0d2?.role !== 'owner');

if (v0d3_owner === 'teams@chiefaiofficer.com') {
  decision = 'Y-alt';
  reason = 'transferOwnership succeeded; teams@ owns test file. Proceed with Path Y-alt (transferOwnership-based, ~6 atomic ops).';
} else if (v0d3_owner === 'allison@chiefaiofficer.com') {
  decision = 'Y-strict';
  reason = 'transferOwnership did not take effect; Allison still owns. Proceed with Path Y-strict (hardened Option C); slip ship to Apr 24 AM.';
} else {
  decision = 'investigation';
  reason = `Unexpected V0d-3 state. v0d3_owner=${v0d3_owner}; v0d2 error=${JSON.stringify(v0d2?.error || null)}. Check V0a/V0d-1/V0d-2 individually.`;
}

return [{
  json: {
    timestamp_utc: new Date().toISOString(),
    v0a: {
      parents: v0a?.parents || null,
      owners: v0a?.owners || null,
      trashed: v0a?.trashed,
      error: v0a?.error || null
    },
    v0d_1_create: {
      fileId: v0d1?.id || null,
      name: v0d1?.name || null,
      error: v0d1?.error || null
    },
    v0d_2_transfer: {
      permissionId: v0d2?.id || null,
      role: v0d2?.role || null,
      error: v0d2?.error || null
    },
    v0d_3_verify: {
      owners: v0d3?.owners || null,
      capabilities: v0d3?.capabilities || null,
      parents: v0d3?.parents || null,
      error: v0d3?.error || null
    },
    derived_decision: decision,
    derived_reason: reason
  }
}];
```

This Code node reads all 4 upstream HTTP outputs via cross-node expressions, derives the decision, and emits a single JSON object. PTO copies this one output.

## 5. MCP Build Sequence

1. `n8n_validate_workflow` on the constructed payload with `validateOnly: true` — catch config errors
2. On valid: `n8n_create_workflow` with `active: false`
3. `n8n_get_workflow` post-create — verify 6 nodes, linear connections, active: false
4. Report to PTO: "V0-Test-Kit ready. Open n8n, click Execute, copy Summary output, paste here."

## 6. PTO Execution Steps

1. Open n8n → **Workflows** (left sidebar)
2. Click the row labeled `V0-Test-Kit (DELETE AFTER 2026-04-22)`
3. Click **Execute Workflow** button (top-right of canvas)
4. Wait ~3-5 seconds (all nodes turn green or red — both are fine)
5. Click the **Summary** node (rightmost / last node)
6. **Output** panel (bottom-right) → copy the entire JSON
7. Paste into chat

Total PTO time: ~60 seconds.

## 7. Decision Gate

Read `derived_decision` field from Summary JSON:
- `"Y-alt"` → rewrite atomic-apply spec tonight with transferOwnership; R3 tomorrow AM; ship Apr 23 PM
- `"Y-strict"` → harden Option C with D2/D3/D8 tonight; R3 tomorrow AM; ship Apr 24 AM
- `"investigation"` → inspect individual V0a/V0d-1/V0d-2/V0d-3 fields; resolve before ship

Also capture:
- `v0a.parents[]` — concrete value for Node 13 `removeParents` qs (either path)
- `v0d_2_transfer.error` — if transferOwnership blocked, the exact Workspace policy code (useful for Deviation #4 rationale)

## 8. Post-Execution Cleanup

1. Via n8n UI or `n8n_delete_workflow` MCP: remove the workflow
2. Drive UI: manually trash `v0d-throwaway-2026-04-22.txt` (findable via Drive search; ~5 seconds — per R2 Codex #3, dropping automated cleanup avoids the post-transfer permission ambiguity)
3. Credential A stays if Path Y-alt — reused in production spec. If Path Y-strict — credential is unused going forward, delete at PTO's discretion.

## 9. Risks and Mitigations

| # | Risk | Likelihood | Mitigation |
|---|------|------------|------------|
| R1 | Credential A doesn't exist AND no create path works | Low-Medium | Pre-flight P1 detects; clean abort to §17 Path 2 (ask Allison) or slip to Apr 23 |
| R2 | V0d-1 succeeds, V0d-2 errors, test file orphaned | Low | PTO manually trashes file from Drive UI; file name timestamped for easy find |
| R3 | V0d-3 Allison-credential fails to read post-transfer (token revoked during transfer) | Low | Summary code treats this as `investigation` case; PTO sees `v0d_3_verify.error` and reports back |
| R4 | `onError: continueRegularOutput` not supported in this n8n version | Low | Validated via `validateOnly: true` dry-run before create |
| R5 | Workflow creation during Phase B freeze | Low | Non-production, manual trigger, marked for deletion. Freeze covers WF-11/12/13 production only. Document in parent §16.5 audit trail (one line) |
| R6 | Cross-node expression `{{ $('V0d-1 Create Test File').item.json.id }}` fails at runtime | Low | Standard n8n pattern used in WF-11b-Promote; caught by dry-run if syntactically wrong |
| R7 | Summary Code node JS throws (upstream null refs) | Low-Medium | Optional chaining (`?.`) throughout; all fields default to `null` if missing |
| R8 | `sendNotificationEmail=false` ignored, Allison gets email | Low | Per Drive v3 spec this flag is respected; residual accepted |

## 10. Rollback

- Any failure in create step: no state change; no rollback needed
- Workflow executes but produces garbage: `n8n_delete_workflow` removes it; manual Drive trash
- Dry-run reveals config bug: fix, regenerate, re-dry-run
- No production state touched at any step

## 11. Freeze Compliance Note (for parent §16.5)

To be appended to parent plan §16.5 audit trail when §18 is enacted:
> V0-Test-Kit workflow created 2026-04-22 via `n8n_create_workflow` to execute §17 test kit. Non-production, manual-trigger-only, 6 nodes, linear chain, active: false, named for deletion post-probe. Not a freeze violation (scope: WF-11/12/13). Deleted post-V0d decision.

## 12. Verification (post-PTO-execute)

Claude verifies:
1. Summary JSON non-empty (no silent workflow failure)
2. `v0a.parents` is array or `null` (concrete value captured or explicit failure)
3. `v0d_3_verify.owners[0].emailAddress` in `{teams@, allison@}` (no surprise third-party)
4. `derived_decision` in `{Y-alt, Y-strict, investigation}`
5. No fields silently set to `undefined` (would indicate upstream null-prop bug)

## 13. Critical Files

- **Created**: n8n workflow `V0-Test-Kit (DELETE AFTER 2026-04-22)` — 6 nodes
- **Updated**: parent plan `reports/provide-clarity-what-s-the-splendid-journal.md` — append §11 freeze-compliance note to §16.5 when workflow goes live
- **Not touched**: WF-11/12/13, `docs/SingleBrain_SOP_Deviations.md` (non-production scope)

## 14. Review Appendix — R1 + R2 Findings and Disposition

### R1 (Claude self-review, 7 findings)

| # | Finding | Disposition | Resolution |
|---|---------|-------------|------------|
| C1 | Credential-creation feasibility (duplicate-and-edit may be blocked if SA key not exposed) | **ACCEPT** | §3 pre-flight decision tree includes this exact branch |
| C2 | `n8n_manage_credentials` create-op support unverified | **ACCEPT** | §3 pre-flight checks MCP capability before assuming |
| C3 | Error-path wiring missing in Connections | **SUPERSEDED by F1** | Summary Code node + `continueRegularOutput` obviates error-edge wiring entirely |
| M-R1 | V0d-4 cleanup may 403 post-transfer (Allison demoted to Viewer) | **SUPERSEDED by F3** | V0d-4 dropped; PTO manual trash |
| M-R2 | Parallel fan-out may confuse non-tech UX | **ACCEPT** | §4.2 uses linear chain |
| S-R1 | Drop V0d-4; manual trash is trivial | **ACCEPT** | V0d-4 removed from node list |
| BA | Ask Allison directly via Zoom | **OVERRIDE** | PTO selected super-admin impersonation; not reopening |

### R2 (Codex staff-engineer co-validate, 5 findings)

| # | Finding | Disposition | Resolution |
|---|---------|-------------|------------|
| 1 | One-click goal not met with 5-node-output-copy; add summary node + force full response capture on 2xx/4xx/5xx | **ACCEPT** | §4.7 Summary Code node; all HTTP nodes use `onError: continueRegularOutput` + `alwaysOutputData: true` |
| 2 | teams@ credential is unnecessary coupling; verify owners as Allison | **ACCEPT** | §4.6 V0d-3 uses Credential A (Allison); teams@ credential dependency dropped |
| 3 | Cleanup permission assumption unsafe post-transfer | **ACCEPT** | §4.1 V0d-4 removed; §8 manual trash |
| 4 | Pre-flight heavier than probe | **ACCEPT** | §3 collapsed to P1 single check |
| 5 | MCP one-pass create-execute-delete if supported | **INVESTIGATE-THEN-APPLY** | §5 build sequence uses create + PTO-click + delete (3 steps). If `n8n_test_workflow` supports transient execution, can collapse further — investigate during build |

### Convergence

Codex #1/#3/#4 dominated equivalent R1 findings (C3/M-R1/C1-C2) with cleaner resolutions. R1 C1-C2 (credential creation feasibility) remains as standalone pre-flight content. R1 M-R2 (linear UX) was unique to R1. R1 BA (ask Allison) was overridden per PTO decision. R2 #5 (one-pass MCP) is a Phase-5-of-this-build optimization, not blocking.

**Overridden findings**: only R1 BA (ask Allison), overridden per explicit PTO choice. Every other finding accepted or superseded.
