# U14 Leaked Pinecone Key Revoke Decision — Validation Brief

**Date**: 2026-05-25
**Operator**: Josh Delos (joshdelos@chiefaiofficer.com)
**Decision under review**: Revoke leaked Pinecone API key via `pc api-key delete --id 30ae768f-600c-4cfd-94ce-ba0f10b8066b --skip-confirmation`
**Reviewer requested**: Codex staff engineer via `/co-validate`

---

## The Question

Should the operator authorize Claude Code to execute `pc api-key delete --id 30ae768f-600c-4cfd-94ce-ba0f10b8066b --skip-confirmation` to revoke a Pinecone API key whose VALUE was leaked into the chat transcript ~10 minutes ago, given the empirical evidence below?

This is a **destructive, irreversible** mutation on a production Pinecone project. The decision is binary: revoke (close the leak) or accept disclosure (live with bounded read-only exposure).

---

## How We Got Here (Full Context)

1. **Original goal**: Resolve Receipt #5 (BLOCKED — Pinecone MCP API key rejected) of sb-preflight-receipts fired 2026-05-25T03:58:08Z for WF-11 preflight gate on feature/wf-11-meet-recording-sync branch.

2. **Step 0 Diagnostic Findings** (read-only):
   - `PINECONE_API_KEY` env var was NEVER set in any scope (User/Machine/Process) — so MCP doesn't hold a stale key, it holds NO key at all. Empty-string-as-API-key → Pinecone 401.
   - n8n credential `Header Auth account 7` (ID `dLsCvbOR6ZiiYtsR`, type `httpHeaderAuth`) is bound to WF-11 Node 18 Pinecone Upsert. Holds the value of legacy `default` Pinecone key (ID `7c7c33a2-1902-4ab1-be8c-096f642b0579`, role ProjectEditor). Used daily by WF-11 production runs.
   - Pinecone index: `single-brain`, serverless aws/us-east-1, 1,209 records across 3 namespaces (`caio-engagements` 1,196 + `caio-pending-review` 12 + `caio-unmatched` 1).
   - Pre-rotation API keys: `default` (full ProjectEditor) + `pinecone-cli-f0hj0i` (auto-minted by CLI during my earlier `pc index list` probe).

3. **Step 1a** (operator-authorized): Enabled `deletion_protection` on `single-brain` index. Verified successful. Defense-in-depth control for the index.

4. **Step 1b** (operator-authorized): Minted `pinecone-hermes-readonly` with `DataPlaneViewer` role via `pc api-key create --name pinecone-hermes-readonly --roles DataPlaneViewer --store --json`. **CLI returned the FULL KEY VALUE in stdout** (the `"value"` field of the response JSON) despite the `--store` flag. The full key value `pcsk_2zCmLt_UwXTnDKpFWBBWcGgKQNKcHKCLBwqv1Aiaap6MUYpecAqWenm1ihjvJBLzmGYrYe` was rendered into the conversation transcript. **This was Claude's mistake — Claude told operator that `--store` would suppress stdout; empirically `--store` is additive, not stdout-suppression.**

5. **Step 1b-remediation (partial)** (operator-authorized): Revoke + re-mint with stdout redirected to temp file. The revoke step FAILED — `pc api-key delete --id 30ae768f-...` opened an interactive `Do you want to continue? (y/N):` prompt that the non-interactive Bash session can't answer (EOF on stdin). The re-mint succeeded — a SECOND `pinecone-hermes-readonly` key exists at ID `7ff2f729-2df2-43ea-8980-a06d2481d560`, value safely in `/tmp/tmp.dxtBeJEwy9/hermes-readonly-meta.json` and CLI local store, never in chat.

6. **Current Pinecone Console state** (verified via `pc api-key list`):
   - `default` — ProjectEditor — ID `7c7c33a2-...` — used by n8n production
   - `pinecone-hermes-readonly` (LEAKED) — DataPlaneViewer — ID `30ae768f-...` — **value disclosed in chat transcript**
   - `pinecone-hermes-readonly` (SAFE duplicate name) — DataPlaneViewer — ID `7ff2f729-...` — value in CLI local store + temp file only

---

## Empirical Blast-Radius Evidence (Per Operator's "verify and validate" Request)

Operator's directive (verbatim from AskUserQuestion answer earlier):
> "Verify and validate what the API key that was leaked and if revoking the key doesn't interfere with any API connections related to revoking that key"

### Evidence collected

| Surface | Leaked key (ID `30ae768f-...`) referenced? | How verified |
|---|---|---|
| Pinecone Console | **YES — ACTIVE** | `pc api-key list` output |
| CLI local store | NO | `pc auth local-keys list` — only `7ff2f729-...` present |
| Latest temp metadata file (`/tmp/tmp.dxtBeJEwy9/hermes-readonly-meta.json`) | NO | `grep -q 30ae768f` returned no match; `grep -q 7ff2f729` matched (expected) |
| Project codebase (E:\\The Single Brain\\, all extensions, full recursive) | NO | `grep -r -l "30ae768f-..." /e/The\ Single\ Brain/` empty result |
| n8n credential store (93 credentials enumerated) | NO | `mcp__n8n-direct__n8n_manage_credentials action=list` returned 93 creds; ZERO of type `pineconeApi`; WF-11 binding empirically `Header Auth account 7` ID `dLsCvbOR6ZiiYtsR` |
| ~/.claude/{commands,agents,hooks,skills,plans} | NO | scoped grep on those subdirs returned no matches |
| ~/.claude/projects/ (this session's transcript) | YES (expected — chat log itself contains the value) | Local to this machine; not externally exposed |

### Forensic limitations

- Pinecone Builder tier's `pc api-key describe` returns ONLY `name`, `id`, `project_id`, `roles` — no `created_at`, `last_used_at`, or `usage_count`
- Cannot positively prove zero-usage via official Pinecone surface; only negative evidence (no consumer found in scanned surfaces)
- ~/.claude/projects/ recursive grep was killed (too slow on multi-GB dir); known to contain leaked value in this session's transcript file (which is local to the machine and not externally exposed)

### Bounded properties of the leaked key (defense layers)

- **Role**: `DataPlaneViewer` (Pinecone's read-only data-plane role). Cannot upsert, cannot delete records, cannot manage indexes.
- **Index protection**: deletion_protection was enabled in Step 1a as a defense-in-depth control. Even if a more-privileged key were leaked, the index couldn't be deleted.
- **Project scope**: Restricted to project `14259d20-b43e-403a-9bef-27066e9efed6` (Default project in Joshua Delos's Org).

---

## Worst-case Disclosure Scenario

If the chat transcript file at `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\<session-id>.jsonl` were exfiltrated by an attacker with local file access, the attacker could:
- Query and fetch records from the 3 namespaces (1,209 records total) using the leaked key as `Api-Key` header on `https://single-brain-lh4jbbu.svc.aped-4627-b74a.pinecone.io/...`
- Read meeting metadata + vector embeddings (no raw transcript text — per ADR-0002 Path α, verbatim text NEVER lives in Pinecone metadata)
- Could NOT upsert, delete, or manage the index

The attacker would need: (a) local file access to the operator's Windows machine, and (b) ability to find the specific session transcript line containing the value. Bounded.

---

## The Two Choices

### Option A — Revoke (recommended by Claude)
Run: `pc api-key delete --id 30ae768f-600c-4cfd-94ce-ba0f10b8066b --skip-confirmation`

Pros:
- Closes the leak permanently — key value becomes unusable even if exfiltrated later
- Aligns with standard incident-response posture ("rotate leaked credentials immediately")
- Zero functional impact (verified — no production consumer references this key)
- Reversible at the *intent* level (we can mint another readonly key if needed; the SAFE `7ff2f729-...` already exists)

Cons:
- Destructive and irreversible at the key-value level
- Token may auto-refresh successfully but ~2 min remaining adds tiny mid-flight risk
- We can't 100% prove zero-usage due to Builder tier API limitations

### Option B — Accept the disclosure
Do not revoke. Live with the chat-transcript exposure as bounded.

Pros:
- No destructive operation; reversible state preserved
- Bounded blast radius: read-only role + deletion protection on index + local-only transcript
- No risk of mid-flight CLI auth issue

Cons:
- Violates principle-of-least-exposure ("if a credential value has been disclosed, treat it as compromised regardless of probability")
- Creates ongoing audit-trail concern (the leaked key remains on the active key roster; future Pinecone audits would flag a key whose value lives outside the secure store)
- Doesn't fit the U14 procedure's "rotate compromised credentials" pattern

---

## Codex Staff Engineer — Please Review

Specifically address:

1. **Decision soundness**: Given the bounded blast radius (read-only role + deletion protection + zero consumer references found), is immediate revoke the right call, or would you advise differently?

2. **Verification adequacy**: Is the empirical evidence sufficient to authorize a destructive operation, or do you see verification gaps Claude missed?

3. **Sequencing concerns**: Should the revoke happen NOW (~2 min CLI token left), or should auth refresh be forced first? Or should we mint Steps 1c (`pinecone-n8n-rw`) + 1d (`pinecone-dsar-delete`) FIRST so all key surfaces are in place before any destructive op?

4. **Process critique**: What did Claude do wrong in the rotation that led to the leak? Should the U14 procedure file be patched with a "never use `--json` flag in interactive context, always redirect stdout" warning? Are there other procedural changes that would prevent recurrence?

5. **Anything else** about this rotation flow that needs flagging — including criticisms of Claude's reasoning, verification gaps, or unsafe assumptions.

Operator decision is gated on your review.
