# Single Brain Handoff — 2026-05-25 PM (Pinecone U14 Bind Complete; Restart Gate Active)

**Authored**: 2026-05-25 ~15:20 GMT+8
**Author**: Claude (Opus 4.7) under operator Josh Delos
**Supersedes**: `docs/SingleBrain_Handoff_2026_05_25_Pinecone_U14_Mid_Rotation.md` (mid-rotation, pre-revoke)
**Branch**: `feature/wf-11-meet-recording-sync` (HEAD `c8b3b25`)
**Tier**: Builder ($20/mo flat) — Pinecone

---

## 1. TL;DR

U14 Pinecone key rotation is **architecturally complete** for the read-side (MCP/Hermes surfaces). Remaining work is **restart-gated** and **production-cutover-gated** in the next session(s).

- ✅ Leaked key `30ae768f-...` revoked
- ✅ 4 new keys minted with role-scoped least-privilege (`pinecone-hermes-readonly` DataPlaneViewer, `pinecone-n8n-rw` DataPlaneEditor, `pinecone-dsar-delete` DataPlaneEditor, `pinecone-mcp-projectviewer` ProjectViewer)
- ✅ `PINECONE_API_KEY` User-scope env var bound to `pinecone-mcp-projectviewer` value
- ✅ Direct HTTP probe to `https://api.pinecone.io/indexes` returns 200 with the canonical `single-brain` index — **architectural proof of binding correctness**
- ⏳ MCP roundtrip still fails (401) — stale child process, needs Claude Code **restart** to pick up new env var
- ⏳ n8n production credential (`Header Auth account 7`, bound to legacy `default` key) **not yet cut over** to `pinecone-n8n-rw` — this is Step 3 of the procedure, production-window-gated, deferred to a future session
- ⏳ Legacy `default` key **not yet revoked** — gated on n8n cutover (Step 5)
- ⏳ U18 DSAR worker **not yet provisioned** — separate workstream, not blocking U14

---

## 2. Empirical 5-key Console State

```
NAME                         ID                                     ROLES               STATUS
default                      7c7c33a2-1902-4ab1-be8c-096f642b0579   ProjectEditor       LEGACY — n8n WF-11 production
pinecone-hermes-readonly     7ff2f729-2df2-43ea-8980-a06d2481d560   DataPlaneViewer     IDLE — future Hermes data-plane
pinecone-n8n-rw              f86df6a8-f85d-4caf-bf32-9a730b32ff79   DataPlaneEditor     IDLE — future n8n cutover target
pinecone-dsar-delete         930f0d84-8e17-4d8e-ac99-6a4948c6c9c6   DataPlaneEditor     IDLE — future U18 DSAR worker
pinecone-mcp-projectviewer   50942e8d-9645-4cdf-8ce5-d78c6872d08a   ProjectViewer       ACTIVE — PINECONE_API_KEY bound here
```

Deletion protection: ENABLED on `single-brain` index (set Step 1a, prior session).

Pre-rotation `single-brain` record count snapshot: 1,209 records (3 namespaces). Live count at 2026-05-25 15:07Z: **1,210** (caio-engagements: 1,197, caio-pending-review: 12, caio-unmatched: 1) — `caio-engagements` grew by 1 during the rotation session, indicating WF-11 production continued firing throughout. No production disruption.

---

## 3. Operator-Owned Mint Metadata Files

These hold the actual `pcsk_...` key values. They live on the Windows machine outside the repo and must NEVER be committed:

| Key | Path (POSIX) | Path (Windows) | Size |
|---|---|---|---|
| `pinecone-hermes-readonly` | `/tmp/tmp.dxtBeJEwy9/hermes-readonly-clean.json` (clean JSON; original has stderr trailer) | `C:\Users\ADMIN\AppData\Local\Temp\tmp.dxtBeJEwy9\hermes-readonly-clean.json` | 334 B |
| `pinecone-n8n-rw` | `/tmp/tmp.nKspZQzH30/n8n-rw-meta.json` | `C:\Users\ADMIN\AppData\Local\Temp\tmp.nKspZQzH30\n8n-rw-meta.json` | 397 B |
| `pinecone-dsar-delete` | `/tmp/tmp.Khkdacne9s/dsar-delete-meta.json` | `C:\Users\ADMIN\AppData\Local\Temp\tmp.Khkdacne9s\dsar-delete-meta.json` | 407 B |
| `pinecone-mcp-projectviewer` | `/tmp/tmp.QRgZLthNKw/mcp-pv-meta.json` | `C:\Users\ADMIN\AppData\Local\Temp\tmp.QRgZLthNKw\mcp-pv-meta.json` | 397 B |

**Risk**: Windows `%TEMP%` is auto-cleaned on some schedules. Before the next session, the operator should consider promoting these to a more durable secure location (e.g., 1Password, an encrypted credential store, or `~/.pinecone-u14/` with restrictive ACLs) if the keys will be needed for n8n cutover later. The Pinecone CLI local-store can also re-cache one of them via `pc target` + key-binding flows, but only one at a time (single-slot).

---

## 4. Empirical Findings (Codified in U14 Procedure Amendment 2)

Committed in `c8b3b25` on `reports/u14-pinecone-key-rotation-procedure-2026-05-24.md`. Eight findings:

1. Legacy key name is `default`, not `pinecone-do-everything`
2. n8n credential is `Header Auth account 7` (httpHeaderAuth type), not `pineconeApi`
3. `pc api-key create --store` is local-cache-replacing (single-slot evict), Console-additive
4. Mint JSON output is nested: `<json>.value` for secret, `<json>.key.{id,name,roles}` for metadata
5. Use `2>/dev/null` not `2>&1` on mint stdout redirect (stderr emits `[SUCCESS]` log that breaks JSON)
6. MCP needs **ProjectViewer** role (not DataPlaneViewer) — `list-indexes` is control-plane
7. User-scope env var bind has stale-env semantics — running processes need restart
8. Receipt #5 verification gate is Claude-Code-restart-dependent

---

## 5. Next-Session Wake-Up Actions

### Action 5.1 — Verify env var bind survived restart

The session you're starting just did `/compact` or fresh Claude Code launch. First verify the User-scope env var is still bound:

```powershell
$key = [System.Environment]::GetEnvironmentVariable('PINECONE_API_KEY', 'User')
Write-Output ('Length: {0}' -f $key.Length)
Write-Output ('Prefix: {0}, Suffix: {1}' -f $key.Substring(0,8), $key.Substring($key.Length - 4))
# Expected: length=75, prefix=pcsk_3RN, suffix=bqE1
```

If length is 0 or empty: the binding was lost (unlikely — User-scope persists across reboot). Re-bind by reading `C:\Users\ADMIN\AppData\Local\Temp\tmp.QRgZLthNKw\mcp-pv-meta.json` and calling `[System.Environment]::SetEnvironmentVariable(...)` as in Amendment 2 §"correction #7". If the temp file is gone (Windows %TEMP% cleanup), see Action 5.3 below.

### Action 5.2 — Verify MCP roundtrip

Fire the MCP `list-indexes` tool:

```
mcp__plugin_pinecone_pinecone__list-indexes
```

Expected: returns `single-brain` index with dim=1536, metric=cosine, status=Ready. If 401: env var didn't propagate to the new MCP child process — diagnose via `pc auth whoami` and `pc api-key list` first to confirm CLI auth, then check that Claude Code was actually fully restarted (close all windows + reopen, not just /compact).

### Action 5.3 — If mint metadata files were cleaned by Windows %TEMP%

You can still recover by reading the live `pc auth local-keys list` output (whichever key is currently in the local cache from the last `--store` call — that was `pinecone-mcp-projectviewer` at session end). For the OTHER keys whose values are needed (n8n-rw for production cutover, dsar-delete for U18, hermes-readonly for Hermes), they must be **re-minted** if their temp files are gone. The Console keys still exist but their secret values cannot be re-fetched — Pinecone only emits the secret at mint time.

Recovery plan if temp files lost:
1. Revoke the existing `pinecone-n8n-rw` (ID `f86df6a8-...`) from Console
2. Re-mint with same name + role, capturing stdout to a durable location this time
3. Repeat for `pinecone-dsar-delete` and `pinecone-hermes-readonly` as needed

### Action 5.4 — Re-fire Receipt #5

After 5.1 + 5.2 succeed:

```
/sb-preflight-receipts WF-11 "U14 post-rotation MCP-bind verification"
```

Expected: Receipt #5 returns PASS (Pinecone fetch → upsert → query → delete cycle against canary record). All 8 fired receipts should PASS; Receipts #0 (Layer-2 v1 soak) and #8 (RED-on-mutation) may remain SKIPPED depending on target_change_ref.

### Action 5.5 — n8n production cutover (DEFERRED, production-window-gated)

This is **NOT** an immediate-next-session action. It needs a maintenance window because cutting over `Header Auth account 7` from the legacy `default` key value to the new `pinecone-n8n-rw` value means WF-11 production traffic transitions across that credential boundary.

Procedure when scheduling:
1. n8n UI → Credentials → `Header Auth account 7` (ID `dLsCvbOR6ZiiYtsR`) → Edit
2. Replace the legacy `default` key value (currently bound) with `pinecone-n8n-rw` value from `/tmp/tmp.nKspZQzH30/n8n-rw-meta.json` (`.value` field)
3. Save credential
4. Trigger synthetic WF-11 fire (per U14 procedure Step 4) — verify upsert succeeds
5. Monitor next 2 scheduled WF-11 fires for any 401/403 from Pinecone
6. Only after 24h clean: proceed to Step 5 (revoke legacy `default` key)

### Action 5.6 — Update reports/INDEX.md and PLAN.md

Currently both have uncommitted modifications (`M` in git status). They likely need Amendment 2 references added. Defer to a `/sb-closeout` invocation rather than ad-hoc — closeout will handle drift detection across all four sources of truth.

---

## 6. Current Pinecone CLI Local Store State

```
PROJECT ID                             API KEY NAME                 API KEY ID                             ORIGIN
14259d20-b43e-403a-9bef-27066e9efed6   pinecone-mcp-projectviewer   50942e8d-9645-4cdf-8ce5-d78c6872d08a   user_created
```

Single slot. To switch the CLI's active key to a different one (e.g., for U14 verification ops that need `default`'s ProjectEditor or `pinecone-n8n-rw`'s DataPlaneEditor), use `pc auth configure --api-key '<value>'` — that replaces the local-store entry transitively.

---

## 7. Files Touched This Session

| Path | Change | Commit |
|---|---|---|
| `reports/u14-pinecone-key-rotation-procedure-2026-05-24.md` | Amendment 2 appended (159 lines added) | `c8b3b25` |
| `C:\Users\ADMIN\AppData\Local\Temp\tmp.*` (4 mint meta files) | Created off-repo | n/a — operator-owned |
| `[System.Environment] PINECONE_API_KEY` (User scope) | Bound to `pinecone-mcp-projectviewer` value | n/a — registry mutation |
| Pinecone Console | Revoke `30ae768f-...`; mint 4 new keys (`pinecone-n8n-rw`, `pinecone-dsar-delete`, `pinecone-mcp-projectviewer`); probe-and-revoke 1 throwaway (`pc-store-probe-2026-05-25`) | n/a — external resource |

---

## 8. Risk Register (Open)

| ID | Risk | Severity | Mitigation |
|---|---|---|---|
| R1 | Mint metadata temp files in `%TEMP%` may be cleaned before n8n cutover | MEDIUM | Operator should promote `n8n-rw-meta.json` to a durable secure location before production cutover; recovery plan in §5.3 |
| R2 | Leaked key value still in this session's transcript jsonl file | LOW (key revoked at API; any request bearing the value now 401s) | Transcript is local-only; no exfil risk noted |
| R3 | n8n production still using legacy `default` (ProjectEditor — overprivileged) | LOW (matches pre-rotation steady state) | Step 3 cutover removes this; production-window-gated |
| R4 | `pinecone-mcp-projectviewer` value never written to git (correct) but only in 1 temp file + 1 registry slot — single point of failure for MCP | LOW | Can re-mint if both lost; MCP is debug-tier surface, not production |
| R5 | If Claude Code restart picks up env var but MCP server pins it at npx-spawn time and Claude Code's MCP-restart-on-config-change behavior unknown | MEDIUM | Full process restart (close all Claude Code windows + reopen) is the conservative path; `/compact` alone does NOT re-spawn MCP servers |

---

## 9. Cross-References

- Prior handoff (mid-rotation, pre-revoke): `docs/SingleBrain_Handoff_2026_05_25_Pinecone_U14_Mid_Rotation.md` (commit `8b78c5d`)
- Original procedure with Amendment 1: `reports/u14-pinecone-key-rotation-procedure-2026-05-24.md` (commit `911a31c`)
- Amendment 2 (this session's findings): same file, commit `c8b3b25`
- Pre-rotation snapshot: `active/verification/u14-pre-rotation-snapshot-2026-05-25.json` (commit `2bb7133`)
- Leak validation brief (Codex co-validate input): `reports/u14-leaked-key-revoke-validation-2026-05-25.md` (commit `a559bc3`)
- Receipt #5 BLOCKED original capture: `active/verification/preflight-receipts-WF-11-2026-05-25.json` (commit `abf783a`)

---

## 10. Next Wake-Up Action

After Claude Code restart, **first command**:

```powershell
[System.Environment]::GetEnvironmentVariable('PINECONE_API_KEY', 'User').Length
# Expected output: 75
```

Then proceed to Action 5.2 (MCP roundtrip via `mcp__plugin_pinecone_pinecone__list-indexes`).

If both pass: U14 read-side is complete and Receipt #5 unblocks (Action 5.4).
If either fails: diagnose via §5.3 recovery plan.

---

*End of handoff. Branch HEAD: `c8b3b25` on `feature/wf-11-meet-recording-sync`.*
