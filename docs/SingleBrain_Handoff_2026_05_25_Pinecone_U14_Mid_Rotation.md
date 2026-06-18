# Single Brain — Session Handoff (2026-05-25 mid-day, Pinecone U14 rotation in flight)

**From**: Claude Opus 4.7 session (2026-05-25 — sb-preflight-receipts gate fire → U14 Pinecone key rotation in progress; PAUSED mid-rotation for handoff + compact before destructive revoke)
**To**: Next Single Brain session (continuing U14 rotation) OR project lead picking up after compact
**Repository**: `e:\The Single Brain`
**Branch**: `feature/wf-11-meet-recording-sync` (HEAD `2581fd9` unchanged — all session work is in-memory state changes against external systems + untracked file authoring; ZERO new git commits)

---

## How to Use This Document

**Supersedes** [docs/SingleBrain_Handoff_2026_05_25.md](SingleBrain_Handoff_2026_05_25.md) (morning handoff — checkpoint after /handoff cross-agent bridge written; no state changes since PM 2026-05-24) as the current-state reference for U14 rotation work.

**Read order for resumption** (cap 6):

1. **THIS FILE first** — captures full U14 mid-rotation state + the validated next command
2. **[reports/u14-leaked-key-revoke-validation-2026-05-25.md](../reports/u14-leaked-key-revoke-validation-2026-05-25.md)** — Codex-validated revoke decision brief (this session's most important new artifact)
3. **[reports/u14-pinecone-key-rotation-procedure-2026-05-24.md](../reports/u14-pinecone-key-rotation-procedure-2026-05-24.md)** — U14 procedure (patched this session to 3-key scope + Step 0 + MCP + decision tree)
4. **[active/verification/u14-pre-rotation-snapshot-2026-05-25.json](../active/verification/u14-pre-rotation-snapshot-2026-05-25.json)** — populated snapshot with empirical state (Pinecone keys, n8n credential binding, namespaces, etc.)
5. **[active/verification/preflight-receipts-WF-11-2026-05-25.json](../active/verification/preflight-receipts-WF-11-2026-05-25.json)** — original sb-preflight-receipts gate fire (the trigger for all of this)
6. **[docs/SingleBrain_Handoff_2026_05_24_PM.md](SingleBrain_Handoff_2026_05_24_PM.md)** — full PR-1 + PR-2 state for broader context

---

## One-Line Summary

**U14 Pinecone key rotation is mid-flight with one destructive command pending Codex-validated execution**: deletion protection ENABLED on `single-brain` index (Step 1a complete), one readonly key MINTED + LEAKED + RE-MINTED (Step 1b complete with safe duplicate-name key), and the leaked key (`30ae768f-600c-4cfd-94ce-ba0f10b8066b`) is **still ACTIVE in Pinecone Console** awaiting revocation via `pc api-key delete --id 30ae768f-600c-4cfd-94ce-ba0f10b8066b --skip-confirmation`. Codex /co-validate completed with 5 substantive corrections accepted into the plan, but Codex's command artifact included a hallucinated `--quiet` flag — operator chose to handoff+compact before firing the corrected revoke.

---

## Session Work

### ✅ COMPLETE — sb-preflight-receipts gate fire (initial)

- **Deliverable**: [active/verification/preflight-receipts-WF-11-2026-05-25.json](../active/verification/preflight-receipts-WF-11-2026-05-25.json)
- Evidence: file authored 2026-05-25T03:58:08Z (~470 lines)
- Result: `overall_verdict: BLOCKED` — 4 PASS, 3 BLOCKED (#3 BQ stale probe, #4 BQ depends on #3, #5 Pinecone MCP 401), 2 SKIPPED (#0 no conference_ledger touch, #8 no operator-visible mutation)
- The 3 BLOCKED receipts were all pre-existing operator-blocked items from PM handoff; gate working as designed (it surfaced infrastructure debt rather than passing silently)

### ✅ COMPLETE — Pinecone CLI installed (v0.4.6)

- **Deliverable**: `pc.exe` at `C:\Users\ADMIN\bin\pc.exe` (26,675,712 bytes)
- Evidence: SHA256 `b40a324bebfddcd1f4a82b19765095f101b533be553ac91b1c369cec65a629c5` verified against official `pc_0.4.6_checksums.txt`
- Source: `github.com/pinecone-io/cli/releases/download/v0.4.6/pc_Windows_x86_64.zip`
- Operator authentication: completed via `pc login` browser SSO as `joshdelos@chiefaiofficer.com`; auto-set target to org `Joshua Delos's Org` (ID `-OpchaeBa9tC0w7rfY_u`) / project `Default` (ID `14259d20-b43e-403a-9bef-27066e9efed6`)
- CLI token at last check: 29min 59sec remaining (fresh refresh; `offline_access` scope auto-renewed)

### ✅ COMPLETE — Windows User PATH mutated

- **Mutation**: Appended `C:\Users\ADMIN\bin` to Windows User PATH via `[System.Environment]::SetEnvironmentVariable('Path', ..., 'User')`
- Evidence: User PATH length 449 → 468 chars (+19, matches `;C:\Users\ADMIN\bin` length); registry re-read confirmed persistence; survived operator's session refresh
- Persistent across sessions; reversible by editing User PATH in System Properties

### ✅ COMPLETE — U14 Step 0 Diagnostic (empirical capture)

- **Deliverable**: [active/verification/u14-pre-rotation-snapshot-2026-05-25.json](../active/verification/u14-pre-rotation-snapshot-2026-05-25.json) (~150 lines, populated)
- Evidence: All FILL_IN_OPERATOR fields replaced with empirical values from `pc index list` / `pc index describe` / `pc index namespace list` / `pc api-key list` (the last gated behind explicit operator consent)
- Key findings:
  - `PINECONE_API_KEY` env var was NEVER SET in any scope (User / Machine / Process) — Pinecone MCP 401 wasn't due to stale key, it was due to NO key
  - n8n credential bound to WF-11 Node 18 Pinecone Upsert: `Header Auth account 7` (ID `dLsCvbOR6ZiiYtsR`, type `httpHeaderAuth`) — wraps the legacy `default` Pinecone key (ID `7c7c33a2-1902-4ab1-be8c-096f642b0579`, role ProjectEditor)
  - Pinecone index empirical state: `single-brain`, serverless aws/us-east-1, cosine, dimension 1536, dense, host `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io`
  - 3 namespaces (NEW DISCOVERY — PM handoff line 110 was incomplete): `caio-engagements` (1,196 records), `caio-pending-review` (12), `caio-unmatched` (1)
  - Pre-rotation API keys: `default` (ProjectEditor, n8n consumer) + `pinecone-cli-f0hj0i` (auto-minted by CLI's first `pc index list` call — subsequently auto-deleted during Step 1b)

### ✅ COMPLETE — Step 1a: Deletion protection enabled on `single-brain`

- **Operation**: `pc index configure --name single-brain --deletion-protection enabled`
- Evidence: Post-state verified — `pc index describe --name single-brain --json` returns `"deletion_protection": "enabled"`
- Index status remains `Ready`; zero functional impact on production traffic; reversible via `--deletion-protection disabled`

### ⛔ MID-FLIGHT — Step 1b: pinecone-hermes-readonly key minted (LEAKED + RE-MINTED, REVOKE PENDING)

- **Operation 1 (LEAKED)**: `pc api-key create --name pinecone-hermes-readonly --roles DataPlaneViewer --store --json`
  - Returned full key VALUE in stdout despite `--store` flag (Claude's incorrect prediction that `--store` would suppress stdout)
  - Leaked key: ID `30ae768f-600c-4cfd-94ce-ba0f10b8066b`, value `pcsk_2zCmLt_UwXTnDKpFWBBWcGgKQNKcHKCLBwqv1Aiaap6MUYpecAqWenm1ihjvJBLzmGYrYe` (now in session transcript at `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\<session-id>.jsonl`)
- **Operation 2 (SAFE re-mint)**: same command but `> /tmp/tmp.dxtBeJEwy9/hermes-readonly-meta.json 2>&1`
  - Safe key: ID `7ff2f729-2df2-43ea-8980-a06d2481d560`, value in temp file + CLI local store only (masked `pcsk***JsZn` in `pc auth local-keys list`)
  - Auto-deleted prior CLI-managed key `pinecone-cli-f0hj0i` (ID `eeca2343-...`) — CLI's `--store` flag aggressively cleans up previously-managed keys
- **Operation 3 (REVOKE LEAKED, FAILED twice)**:
  - 1st attempt: `pc api-key delete --id 30ae768f-...` → EOF on stdin (CLI opened interactive y/N prompt; non-interactive shell can't answer)
  - 2nd attempt: `pc api-key delete --id 30ae768f-... --skip-confirmation --quiet` → `Error: unknown flag: --quiet` (Codex hallucinated the `--quiet` flag in its review)
- Current state: leaked key STILL ACTIVE; safe duplicate-name key also ACTIVE; both have `DataPlaneViewer` role

### ✅ COMPLETE — Empirical blast-radius verification of leaked key

- **Deliverable**: Multi-surface scan establishing zero discoverable production consumers of leaked key `30ae768f-...`
- Evidence:
  - Pinecone Console: ACTIVE (only surface where revoke matters)
  - CLI local store: ABSENT — auto-removed by re-mint; safe `7ff2f729-...` present
  - Latest temp metadata file: contains only `7ff2f729-...`, not `30ae768f-...`
  - Project codebase E:\\ recursive grep (all extensions): NO matches
  - n8n credential store (93 credentials enumerated): NO `pineconeApi` type credentials; WF-11 binding is `Header Auth account 7` wrapping legacy `default` key, not the leaked key
  - ~/.claude/{commands,agents,hooks,skills,plans} scoped grep: NO matches
  - ~/.claude/projects/ (session transcript): YES — contains leaked value (expected; chat log local to operator's machine)
- Forensic limitation: Pinecone Builder tier exposes only name/id/project_id/roles via `api-key describe` — no `created_at` / `last_used_at` / `usage_count`

### ✅ COMPLETE — Codex /co-validate review of revoke decision

- **Deliverable**: Independent staff-engineer review via [reports/u14-leaked-key-revoke-validation-2026-05-25.md](../reports/u14-leaked-key-revoke-validation-2026-05-25.md) → Codex MCP
- Evidence: Subagent `a5ab88e584d5b2340` completed in 117 seconds; review returned verbatim
- Codex verdict: **Authorize revoke now**. Substantive corrections to my plan:
  1. Reject "accept disclosure" framing — once a secret hits chat, treat as compromised (transcript may sync/backup outside operator's machine)
  2. Do NOT mint Steps 1c/1d first — extends exposure; leaked key has no production consumers anyway
  3. Add 2 preflight checks before revoke: (a) `pc api-key describe` to confirm target, (b) verify `PINECONE_API_KEY` unset + active local key is not leaked
  4. Use `--quiet` flag with delete (← HALLUCINATED — does not exist on this CLI; caught via empirical `pc api-key delete --help` recheck)
  5. Work by ID, not name, going forward
  6. Patch U14 with broader rule: ALL secret-minting commands must redirect stdout/stderr to local restricted temp file
- All 5 substantive Codex corrections ACCEPTED; the `--quiet` flag REJECTED (hallucination)

### ✅ COMPLETE — U14 procedure file patched

- **Deliverable**: [reports/u14-pinecone-key-rotation-procedure-2026-05-24.md](../reports/u14-pinecone-key-rotation-procedure-2026-05-24.md)
- Changes (per the existing inline amendment block at top of file):
  - Step 0 Pre-Rotation Diagnostic ADDED — MCP key state + n8n credential health + decision tree
  - Purpose: "role-scoped pairs" → "role-scoped triples"
  - Step 1 key table: 2 rows → 3 rows (added `pinecone-dsar-delete`)
  - Step 2 credential creation + MCP update step
  - Step 3 consumer migration extended with U18 DSAR worker + Claude Code MCP rows
  - Step 4 legacy credential rename date 2026-05-24 → 2026-05-25
  - Post-Rotation State Verification: 7 checkboxes → 10 (added 3rd key, MCP verification, Receipt #5 re-fire)
- Still pending patches (NEXT SESSION should add these):
  - Legacy key name correction: procedure assumed `pinecone-do-everything`; empirical name is `default`
  - n8n credential name correction: procedure assumed Pinecone-typed credential; empirical reality is generic `httpHeaderAuth` named `Header Auth account 7`
  - Broader stdout-redirection rule per Codex critique (currently missing)
  - Document the silent-revoke behavior of `--store` flag (when used on a 2nd key mint, may auto-delete prior managed key)

---

## Current State Dashboard

| Item | Status | Detail |
|---|---|---|
| Branch HEAD | UNCHANGED | `2581fd9` (no new commits this session — all work is in untracked files + external system mutations) |
| sb-preflight-receipts WF-11 | BLOCKED | 4 PASS, 3 BLOCKED (#3 BQ, #4 BQ-dep, #5 Pinecone), 2 SKIPPED |
| Pinecone CLI | INSTALLED | v0.4.6 at `C:\Users\ADMIN\bin\pc.exe`; on User PATH; logged in as `joshdelos@chiefaiofficer.com` |
| `PINECONE_API_KEY` env var | NOT SET | All 3 scopes (User/Machine/Process) — needs binding to readonly key value AFTER revoke + remaining mints |
| U14 Step 1a deletion protection | ✅ ENABLED | `single-brain` index now protected against `index delete` |
| U14 Step 1b pinecone-hermes-readonly | ⛔ MID-FLIGHT | Leaked key `30ae768f-...` + safe duplicate `7ff2f729-...` both active; **leaked key pending revoke** |
| U14 Step 1c pinecone-n8n-rw | ⏳ PENDING | Not yet minted; gated on leaked key revoke |
| U14 Step 1d pinecone-dsar-delete | ⏳ PENDING | Not yet minted; gated on leaked key revoke |
| U14 Step 2 (n8n credential rename) | ⏳ PENDING | n8n UI work; cannot be done via MCP (credential value redacted) |
| U14 Step 3 (consumer migration) | ⏳ PENDING | Update WF-11 + WF-11b-Promote credential dropdowns |
| U14 Step 4 (verification fires) | ⏳ PENDING | Synthetic test triggers of WF-11 + WF-Pinecone-Promote |
| U14 Step 5 (revoke legacy `default`) | ⏳ PENDING | After Step 4 verification passes |
| U14 Step 7 (billing alert) | ⏳ PENDING | Pinecone Console $40/mo alert |
| Receipt #5 re-fire | ⏳ PENDING | After all of U14 + env var bind |
| Receipt #3/#4 BQ blockers | ⏳ PENDING OPERATOR | Operator deferred attestation decision per earlier AskUserQuestion |

---

## What's LIVE Right Now

| Surface | ID | State | Notes |
|---|---|---|---|
| WF-11 (Meet Recording Sync) | `IVkTrwmXcpuGDu6J` | LIVE — schedule trigger, last exec 61700 at 2026-05-25T03:30:05Z | Pinecone Upsert (Node 18) authenticates via `Header Auth account 7` (wraps legacy `default` key) — UNTOUCHED this session |
| Pinecone index `single-brain` | host `single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io` | LIVE — 1,209 records across 3 namespaces | Deletion protection ENABLED today |
| Pinecone API key `default` | `7c7c33a2-1902-4ab1-be8c-096f642b0579` | ACTIVE — ProjectEditor — consumed by n8n production | Will be renamed in Step 2, revoked in Step 5 |
| Pinecone API key `pinecone-hermes-readonly` (LEAKED) | `30ae768f-600c-4cfd-94ce-ba0f10b8066b` | ACTIVE — DataPlaneViewer — **value disclosed in chat transcript** | **PENDING REVOKE — this is the next session's first command** |
| Pinecone API key `pinecone-hermes-readonly` (SAFE duplicate name) | `7ff2f729-2df2-43ea-8980-a06d2481d560` | ACTIVE — DataPlaneViewer — value in CLI local store + `/tmp/tmp.dxtBeJEwy9/hermes-readonly-meta.json` | Intended replacement for the leaked key |
| n8n credential `Header Auth account 7` | `dLsCvbOR6ZiiYtsR` | LIVE — `httpHeaderAuth` — bound to WF-11 Node 18 | Holds value of legacy `default` key |
| Pinecone MCP (Claude Code plugin) | plugin enabled at `~/.claude/plugins/cache/.../pinecone/1.3.0/` | DEAD — `${PINECONE_API_KEY}` resolves to empty string at runtime → 401 | Needs `PINECONE_API_KEY` binding AFTER readonly key revoke + remint cycle |
| Pinecone CLI local store | n/a | LIVE — holds 1 key (`7ff2f729-...`) marked `user_created` | Token expires every ~30 min, auto-refresh via offline_access scope |

---

## Next Session Should Focus On

### Immediate (first 5 minutes of next session)

1. **Fire the Codex-validated revoke** (single command, all preflight evidence already gathered + verified in THIS session's earlier output):
   ```
   pc api-key delete --id 30ae768f-600c-4cfd-94ce-ba0f10b8066b --skip-confirmation
   ```
   - Acceptance: `pc api-key list` no longer shows `30ae768f-...`; still shows `default` + `7ff2f729-...`
   - The `--quiet` flag from Codex's recommendation is HALLUCINATED — verified absent from `pc api-key delete --help`

2. **If `pc` is not on PATH in fresh terminal**, run the in-session PATH refresh:
   ```powershell
   $env:Path = [System.Environment]::GetEnvironmentVariable('Path', 'User') + ';' + [System.Environment]::GetEnvironmentVariable('Path', 'Machine')
   ```

3. **If `pc whoami` returns "not authenticated"**, operator runs `pc login` in their own terminal to refresh SSO token (the offline_access auto-refresh may have lapsed during the compact pause).

### Next 30 minutes — finish U14 Step 1

4. **Mint `pinecone-n8n-rw` (DataPlaneEditor) with stdout redirected**:
   ```
   pc api-key create --name pinecone-n8n-rw --roles DataPlaneEditor --store --json > "$(mktemp)/n8n-rw-meta.json" 2>&1
   ```
   ⚠️ **Verify first** that `--store` on a 2nd key won't silently auto-revoke the safe hermes-readonly `7ff2f729-...` key. Pattern observed earlier: `pc api-key create --store` deleted previously-managed key. Check `pc auth local-keys list` before and after.

5. **Mint `pinecone-dsar-delete` (DataPlaneEditor) with stdout redirected**:
   ```
   pc api-key create --name pinecone-dsar-delete --roles DataPlaneEditor --store --json > "$(mktemp)/dsar-delete-meta.json" 2>&1
   ```

### Next 60+ minutes — bind env var + re-fire Receipt #5

6. **Bind `PINECONE_API_KEY` to readonly key value** for MCP consumption:
   - Read masked value from CLI local store: `pc auth local-keys list`
   - Retrieve actual value from temp file (`/tmp/tmp.dxtBeJEwy9/hermes-readonly-meta.json` — if still exists) OR re-mint readonly key
   - Set via PowerShell User scope: `[System.Environment]::SetEnvironmentVariable('PINECONE_API_KEY', '<value>', 'User')`
   - Operator must close + reopen Claude Code session for MCP to pick up the new env var

7. **Re-fire sb-preflight-receipts WF-11** — Receipt #5 should now return PASS

8. **Patch U14 procedure file** with the remaining corrections (legacy key name `default` not `pinecone-do-everything`; n8n credential name `Header Auth account 7` not `pinecone-do-everything`; broader stdout-redirection rule per Codex; `--store` silent-revoke behavior)

---

## Open Items Requiring Stakeholder Attention

| # | Stakeholder | Effort | Blocker description |
|---|---|---|---|
| 1 | Josh (operator) | ~5 sec | Fire revoke command (Item 1 of "Next Session Should Focus On"). Codex-validated; all preflight evidence captured. Sole gate on continuing U14 |
| 2 | Josh (operator) | ~30-60 min | Steps 2-5 of U14 (n8n credential migration + verification fires + legacy key revoke). Cannot be done via MCP — requires n8n UI work |
| 3 | Josh (operator) | ~2 min | Steps 7-8 (Pinecone Console $40/mo billing alert + verify post-rotation state checklist) |
| 4 | Josh (operator) | (later) | Receipt #3/#4 BQ attestation decision (deferred this session — see earlier AskUserQuestion output) |
| 5 | Josh + Counsel | 2-8 weeks | Counsel dispatch + dispatch + U14 completion gates U8a-apply (per PM handoff line 95-96) |

---

## Session-End State (dense roll-up)

- **Engineering**: Branch HEAD unchanged (`2581fd9`). All session work in 3 untracked files (`u14-pre-rotation-snapshot-2026-05-25.json` populated + `u14-leaked-key-revoke-validation-2026-05-25.md` authored + THIS handoff file) + 1 modified `u14-pinecone-key-rotation-procedure-2026-05-24.md` (patched in 5 places). ZERO new commits.
- **External system mutations**: (1) Pinecone CLI installed at `C:\Users\ADMIN\bin\pc.exe`, (2) Windows User PATH appended with that dir, (3) `single-brain` index `deletion_protection` set to `enabled`, (4) Pinecone API key `pinecone-hermes-readonly` minted (leaked, `30ae768f-...`), (5) Same name re-minted (safe, `7ff2f729-...`), (6) Auto-deleted prior CLI-managed key `pinecone-cli-f0hj0i` (`eeca2343-...`).
- **Security posture**: One Pinecone key VALUE leaked to chat transcript (`30ae768f-...`, role DataPlaneViewer, no production consumer reference found across 6 surfaces). Revoke pending; deletion protection on index provides defense-in-depth.
- **Empirical findings**: PM handoff line 110 inventory of Pinecone namespaces was incomplete (missing `caio-unmatched` 1-record namespace). Legacy Pinecone key is named `default` not `pinecone-do-everything` (procedure assumption wrong). n8n's Pinecone credential is generic `Header Auth account 7`, not a Pinecone-typed credential. The Pinecone CLI's `--store` flag is additive (not stdout-suppressing) and aggressively cleans up previously-managed keys.
- **Sources of truth**: Codex co-validate review captured verbatim in handoff Session Work § "Codex /co-validate review". Codex made 5 correct corrections + 1 hallucination (`--quiet` flag). Co-validate workflow validated as designed.
- **Readiness**: Single command away from closing the leak. After that, ~30-60 min to finish U14. Receipt #5 PASS achievable within 90 minutes of next session start.

---

## Next Wake-Up Action

**Run `pc api-key delete --id 30ae768f-600c-4cfd-94ce-ba0f10b8066b --skip-confirmation`** (no `--quiet` — that flag does not exist on this CLI).
