# Troubleshoot: gpt-5.5 in Codex (Antigravity extension)

**Date:** 2026-05-05
**User:** josh@chiefaiofficer.com
**Symptom:** Selecting `gpt-5.5` in the Codex chat panel inside Google Antigravity returns:
> `{"detail":"The 'gpt-5.5' model requires a newer version of Codex. Please upgrade to the latest app or CLI and try again."}`

---

## Context

The screenshot is the **OpenAI Codex chat panel** inside **Google Antigravity** (Google's VS Code–based agentic IDE). Behind the scenes this panel is served by the VS Code extension `openai.chatgpt` (display name "Codex – OpenAI's coding agent"). When the user selects model `gpt-5.5`, OpenAI's server inspects the client-version metadata in the request, decides the installed extension is below the gpt-5.5 minimum protocol version, and returns the version-gate error.

**Important clarification — this is not a rate limit.** The user's prompt asked "Do I wait until 8:17 PM tomorrow?" — that suggests they thought this was a usage cap. It is not. The error has zero relation to quota; waiting will not change the outcome. It is a **client-version gate**, fixed only by upgrading the client.

## Root cause

| Surface | Version (verified on this machine) | Relevant? |
|---|---|---|
| OpenAI Codex extension in Antigravity (`openai.chatgpt`) | **0.4.78** | **YES — this is what's blocking gpt-5.5** |
| Codex CLI on PATH (`@openai/codex` via npm) | 0.129.0-alpha.4 | No — extension does not shell out to it |
| Antigravity itself | installed at `~\AppData\Local\Programs\Antigravity` | No — host IDE is fine |

**Latest extension version available (verified 2026-05-05):**
- Open VSX (the registry Antigravity uses): latest published is `0.5.80` and a calver-scheme `26.5429.30905`, **both flagged pre-release**.
- VS Code Marketplace canonical latest: `26.5429.30905`.
- Implication: the Extensions panel inside Antigravity may show **no update available** at 0.4.78 unless you flip the **"Switch to Pre-Release Version"** toggle. If the gpt-5.5 model gate landed in a pre-release build (which is consistent with what we're seeing), you must opt into pre-release.

**Locked finding:** The extension bundles its own HTTP client and ignores the system Codex CLI, so any CLI upgrade on PATH is irrelevant. The fix is an **extension upgrade**, not a CLI upgrade.

The error message says "*app or CLI*" because OpenAI ships both surfaces and the same generic message covers both — but on this machine only the extension code path is in use, so only the extension matters.

## Recommended fix (in order)

### Step 1 — Update the Codex extension inside Antigravity

1. Open Antigravity.
2. Open the Extensions panel (`Ctrl+Shift+X`).
3. Search for **"Codex"** or **"openai.chatgpt"**.
4. **Click the gear icon → "Switch to Pre-Release Version" first** — based on Open VSX feed inspection on 2026-05-05, the latest builds (`0.5.80`, `26.5429.30905`) are tagged pre-release, so without this toggle you may see no update at all.
5. If an **Update** button now appears next to *"Codex – OpenAI's coding agent"*, click it. Target is any version greater than `0.4.78` (you'll likely jump straight to `26.5429.30905` or similar calver build).
6. If the entry still shows **0.4.78** with no update button after toggling pre-release, proceed to Step 4 (manual VSIX).

### Step 2 — Reload the Antigravity window

The extension host must reload to pick up the new version.
- `Ctrl+Shift+P` → type **"Developer: Reload Window"** → Enter.

### Step 3 — Re-test gpt-5.5

1. Open the Codex panel.
2. Open the model picker (the "Custom" / model dropdown shown in the screenshot).
3. Select **gpt-5.5**.
4. Send a trivial prompt (e.g., `say hi`).
5. Expect a normal completion, not the version-gate error.

### Step 4 (fallback) — Manual VSIX install if marketplace shows no update

If Step 1 doesn't surface a newer version (sometimes Antigravity's marketplace mirror lags the upstream Microsoft / OpenVSX feed), install the latest VSIX directly:

1. Visit the OpenAI Codex extension's marketplace page (Open VSX or VS Code Marketplace) in a browser, e.g.
   - `https://marketplace.visualstudio.com/items?itemName=openai.chatgpt`
   - or `https://open-vsx.org/extension/openai/chatgpt`
2. Download the latest `.vsix` (look for a version > 0.4.78).
3. In Antigravity: Extensions panel → `…` overflow menu → **"Install from VSIX..."** → pick the file.
4. Reload window (Step 2). Re-test (Step 3).

### Step 5 (only if Steps 1–4 still fail) — Verify the gpt-5.5 model is on your account

Rare case: the version gate sometimes also fires when an account *plan* doesn't include the new model. After the extension is confirmed up to date, if the same error still appears:
- Sign in to `chatgpt.com` with the same OpenAI account the extension is signed in with.
- Try gpt-5.5 in the web ChatGPT model picker. If it doesn't appear in the web picker either, the issue is account/plan entitlement, not the extension.
- If gpt-5.5 *does* appear on the web but still fails in the extension, sign out of the Codex extension and sign back in (`Codex: Sign Out` → `Codex: Sign In` from the command palette) — sometimes the extension caches a stale entitlement token.

## Files referenced (read-only inspection during diagnosis)

- `C:\Users\ADMIN\.antigravity\extensions\openai.chatgpt-0.4.78-universal\package.json` — confirmed extension identity and version
- `C:\Users\ADMIN\AppData\Roaming\npm\codex.cmd` — local Codex CLI (NOT the surface causing the error)

## Verification

After Step 3 succeeds:

```text
- gpt-5.5 returns a normal response in the Codex panel  → fix confirmed.
- Codex extension version in Antigravity Extensions panel reads > 0.4.78  → upgrade confirmed.
```

If the error still reads *"The 'gpt-5.5' model requires a newer version of Codex"* after the extension is verifiably upgraded and Antigravity reloaded, escalate to OpenAI support with:
- New extension version
- Account email
- Timestamp of the failed request
- Full JSON error body

## What NOT to do

- **Do not wait until 8:17 PM** — this is not a rate-limit error. Waiting changes nothing.
- **Do not** `npm update -g @openai/codex` expecting it to fix the extension. The extension does not use the system CLI.
- **Do not** uninstall Antigravity. The host IDE is fine; only the extension is stale.
- **Do not** switch the Codex panel to a different model permanently as a "workaround" — gpt-5 / gpt-5.1 will keep working, but you'll lose access to whatever capability gpt-5.5 was bringing for your task. Fix the version gate properly.
