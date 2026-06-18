# Provide Clarity — Ramona "Part 5 Tagging CTA" Reply

**Date**: 2026-04-21
**Requester**: Ramona Kokenberger (Head of Operations) — via Slack 08:24
**Owner**: Josh
**Type**: Stakeholder reply, no code change
**Status**: Plan ready for approval

---

## Context

Ramona saw "Part 5: Sensitivity Levels — Team Awareness" in the SB rollout material (Notion/Slack; the exact Part-5 document is outside this repo but the 5-level taxonomy matches [`config/sensitivity_levels.md`](../config/sensitivity_levels.md) verbatim). She's about to share the definitions with the team and is asking:

1. **Scope** — Do all documents and tasks need to be tagged for **existing, new, or both**?
2. **Format** — If yes, **what naming format** should be used?

Her framing assumes the team must *do something* with the levels. The reason she's asking is that the Part-5 excerpt she quoted ends with "Read and acknowledge the definitions below" and "Confirm with Chris if you're unsure which level any document or record should be" — those read as passive, but she wants to know whether a *tagging action* is implied.

**Why answering matters now**: Ramona is gating team rollout on this. If she broadcasts the wrong CTA ("go tag every existing doc"), the team burns effort on work the system already does automatically. If she broadcasts nothing, the team may assume sensitivity is self-serve and mis-place docs outside the source-to-sensitivity mapping the system relies on.

---

## Ground Truth (what the codebase actually says)

| Question | Answer | Evidence |
|----------|--------|----------|
| Who assigns sensitivity? | The system, automatically at ingestion | [`config/sensitivity_levels.md:120-132`](../config/sensitivity_levels.md#L120-L132) source-to-sensitivity map |
| Where is it stored? | BQ `conference_ledger.sensitivity` STRING + Pinecone metadata `sensitivity` key | [`docs/SingleBrain_BigQuery_Schema_Step17.md:113`](../docs/SingleBrain_BigQuery_Schema_Step17.md#L113), [`docs/SingleBrain_Build_Specification.txt:331`](../docs/SingleBrain_Build_Specification.txt#L331) |
| Is there a Drive-side naming format? | **No** — sensitivity is system metadata, never visible on Drive | Exhaustive grep: no `[SENSITIVITY:…]`, no `sb-internal` label, no filename suffix convention anywhere in repo |
| What happens to unknown Drive doc types? | Default `restricted` + Slack alert to `#ops-alerts` (fail-secure) | [`config/sensitivity_levels.md:109-118`](../config/sensitivity_levels.md#L109-L118) |
| Does Ramona own Pinecone/BQ? | No — she owns Drive governance + the SOP "Scheduling Client Calls Using Google Meet and Gemini Notes" v1.0 | [`docs/SingleBrain_Call_Storage_Access_Overview.md:124`](../docs/SingleBrain_Call_Storage_Access_Overview.md#L124), [`reports/memoized-herding-fern.md`](memoized-herding-fern.md) |

**Conclusion**: Ramona's question has a nicer answer than she's expecting — the team doesn't need to tag anything, existing or new. But she still needs three concrete CTAs so the team's behavior keeps the auto-assignment honest.

---

## Recommended Approach

Reply to Ramona with a direct, brief Slack message that:

1. **Answers both questions decisively** — "neither existing nor new; system auto-tags" and "no naming format — sensitivity is invisible system metadata".
2. **Replaces the assumed tagging CTA with three real CTAs** the team actually needs to do.
3. **Anchors the answer in [`config/sensitivity_levels.md`](../config/sensitivity_levels.md)** so she has a canonical source to point her team at.
4. **Preserves the "Confirm with Chris" escalation** already in Part 5.

No changes to workflows, BQ schema, Drive, or Pinecone. This is a communications fix, not a system change.

---

## Draft Reply to Ramona (copy/paste-ready for Josh's Slack)

> Hey Ramona — great question, and the answer is lighter than Part 5 implies.
>
> **Short answer:** neither existing nor new — the team doesn't tag documents or tasks at all. Sensitivity is assigned automatically by the system at ingestion, based on where a document comes from and what type it is (e.g., anything from GHL/Fathom/ClickUp/Slack/Calendar defaults to `internal`; anything from Drive that looks like a FORM-004 or SOW is `restricted`; unknown Drive types fail-secure to `restricted` and ping `#ops-alerts`). The sensitivity field lives in BigQuery and Pinecone metadata, not on the Drive file itself — so there's no prefix, label, or filename format for the team to apply.
>
> **What Part 5 is really asking of the team, rewritten as three CTAs:**
>
> 1. **Read + acknowledge the 5 definitions** — so when someone sees a `restricted` result routed only to CS/AIS Director, they know why.
> 2. **Place new documents in the correct source folder / tool** — because the system infers sensitivity from source and type. A SOW uploaded to a client folder in Drive auto-tags `restricted`; the same SOW pasted into a random Slack channel auto-tags `internal`. Location drives classification.
> 3. **Escalate to Chris when unsure** — the Part 5 instruction is correct as-is. The system already fails secure on unknown Drive types, but if anyone's about to upload something they think might be more sensitive than its default mapping would produce (e.g., an escalation note stored as a regular internal doc), flag it before upload.
>
> **No naming format.** Canonical source is [`config/sensitivity_levels.md`](../config/sensitivity_levels.md) in the repo — happy to link the Drive copy if you want one for the rollout deck.
>
> Let me know if you'd like me to rewrite the Part 5 bullet so it reads as "Read + acknowledge → Place correctly → Escalate when unsure" instead of the current "tag each document" implication.

Tone notes for Josh: Ramona prefers direct + concrete; the message leans on the 3-CTA rewrite because her real blocker is "what do I tell the team to DO" and the honest answer to that is those three items, not "nothing".

---

## Files Referenced (read-only; no edits)

| Path | Purpose |
|------|---------|
| [`config/sensitivity_levels.md`](../config/sensitivity_levels.md) | Canonical 5-level taxonomy + source-to-sensitivity mapping + fail-secure defaults — this is what Ramona should point her team at |
| [`docs/SingleBrain_BigQuery_Schema_Step17.md`](../docs/SingleBrain_BigQuery_Schema_Step17.md) | Confirms `sensitivity` is a BQ column, not a Drive-side artifact |
| [`docs/SingleBrain_Build_Specification.txt`](../docs/SingleBrain_Build_Specification.txt) | Confirms Pinecone metadata carries `sensitivity` per record |
| [`reports/memoized-herding-fern.md`](memoized-herding-fern.md) | Ramona's Drive governance kickoff plan — defines her scope (Drive, not Pinecone/BQ) |
| [`docs/SingleBrain_Handoff_2026_04_21.md`](../docs/SingleBrain_Handoff_2026_04_21.md) | Active handoff; Phase B freeze in effect — a no-code stakeholder reply respects the freeze |

---

## Verification

This is a Slack reply, not a system change. Verification = "the answer is accurate and Ramona can execute on it".

1. **Accuracy check** — re-read [`config/sensitivity_levels.md:120-132`](../config/sensitivity_levels.md#L120-L132) and confirm the source-to-sensitivity mappings quoted in the draft reply match verbatim (GHL/Fathom/ClickUp/Slack/Calendar → `internal`; Drive FORM-004/SOW → `restricted`; unknown Drive → `restricted` + alert).
2. **Scope check** — confirm no n8n / BQ / Drive change is being proposed. Phase B freeze remains unviolated; no SOP Deviation entry needed.
3. **Stakeholder executability** — Ramona can copy the three CTAs into her Part 5 broadcast without further clarification. The "location drives classification" phrasing is the load-bearing sentence for her team's future behavior.
4. **Optional follow-up** — if Josh wants, offer to edit Part 5 itself so the bullet reads "Read + acknowledge → Place correctly → Escalate when unsure" (one line change to the Notion/rollout doc Ramona controls).

---

## Out of Scope

- **No Drive folder restructuring** — not proposing tiered `/Internal/`, `/Restricted/` folders. Current source-to-sensitivity map already resolves sensitivity correctly from existing Drive structure.
- **No filename prefix convention** — explicitly declined (human-error surface, retrofit cost on existing docs).
- **No BQ / Pinecone schema change** — sensitivity field already exists and is populated.
- **No Phase B freeze waiver** — this is a stakeholder comms action, not a runtime change; no SOP Deviation register entry needed.
- **No privacy-compliance-checker review** — no workflow change to WF-11/12/13; compliance surface unchanged.

---

## Open Items (post-reply; not blocking)

1. **Notion Part 5 edit** — should Josh rewrite the Part 5 bullet to match the 3-CTA framing? (Cheap; avoids future re-asks from other team members who read Part 5 the same way Ramona did.)
2. **Drive copy of `sensitivity_levels.md`** — Ramona may want a Drive-native version of the canonical file for the rollout deck. Repo copy lives in `config/`; decide if a Drive mirror should exist.
3. **"Confirm with Chris" escalation path** — Part 5 says "confirm with Chris if unsure" but the repo is silent on the *mechanism* (DM? ticket? specific channel?). Nice to add to Part 5 before broadcast; not blocking.
