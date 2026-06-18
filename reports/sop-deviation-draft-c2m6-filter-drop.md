# SOP Deviation Draft — Drop C2-M6 only-with-historical-activity filter

**Status:** ⛔ **SUPERSEDED 2026-04-29 EVENING — DO NOT APPEND TO REGISTER**
**Originally drafted:** 2026-04-29 (during Python registry-bootstrap implementation)
**Drafted by:** Claude (Opus 4.7)
**Triggered by:** R3 verification on `scripts/registry_bootstrap.py`

> ⛔ **2026-04-29 EVENING SUPERSESSION**
>
> This deviation is now obsolete. It proposed dropping the C2-M6 "only-with-historical-activity" filter because the live `conference_ledger` schema lacks a `client_id` column, making the filter unimplementable as designed. That reasoning is still correct, but the *resolution* the deviation proposed (bulk-bootstrap-all-with-client_id) is itself now obsolete because:
>
> 1. **/co-validate (Codex + Claude, 2026-04-29 evening)** rejected the bulk-bootstrap-all-GHL-contacts approach. Codex's review specifically flagged: *"The bigger architectural mistake is sourcing org identity from the full GHL contact list. The registry is for routable organizations, not 2,500 CRM contacts. The original bootstrap intent was 'historically active entities,' not 'all contacts.'"*
>
> 2. **Empirical falsification of customFields**: today's bootstrap dry-run surveyed 2,500 GHL contacts and found ZERO with populated `customFields[]`. There are no `client_id` values to seed with regardless of filter. The data shape this deviation tried to preserve doesn't exist.
>
> 3. **New direction**: bootstrap derives canonical key from `conference_ledger.organizer_email` + `participant_emails` (the active-org set), keyed by normalized email domain. This RESTORES the C2-M6 "only-with-historical-activity" intent — the deviation isn't needed.
>
> A NEW SOP deviation will be drafted (Deviation #N+2 per running plan numbering) for the canonicalization-key pivot from `customFields[].client_id` → email-domain-derived. That replaces this draft.
>
> Canonical truth: see [`write-a-skill-that-reflective-puddle.md`](write-a-skill-that-reflective-puddle.md) §"Decision Pending — REVISED after /co-validate".

---

> Original draft contents preserved below for audit trail. **DO NOT** treat anything below this line as live spec.

---

## Proposed register entry

> **Deviation #N — Registry-bootstrap scope expanded from "clients with historical activity" to "all GHL clients with client_id custom field"**
>
> | Field | Value |
> |---|---|
> | Plan / spec scope | [`reports/help-me-brainstorm-how-partitioned-rocket.md`](../reports/help-me-brainstorm-how-partitioned-rocket.md) Round 4, lock C2-M6 |
> | Deviation | The Round 4 spec locked `C2-M6`: bulk-bootstrap only clients with ≥1 historical meeting in `conference_ledger`. The actual implementation in `scripts/registry_bootstrap.py` bootstraps **all** GHL clients that have a `client_id` custom field. |
> | Why | R3 live-verification of the bootstrap script (2026-04-29) revealed that the live `conference_ledger` schema is flat — there is **no `metadata` STRUCT/JSON column**, no `client_id` column, only flat per-recording fields (`organizer_email`, `participant_emails`, `pinecone_namespace`, etc.). The C2-M6 query design (`JSON_VALUE(metadata, '$.client_id')`) would silently match zero rows; the bootstrap loop would skip every client; the script would print `[done] APPLIED` having done nothing. This is precisely the silent-failure mode the project's verification discipline guards against. |
> | Considered alternative | Adding a `ghl_contact_id` or `client_id` column to WF-11's BQ row writes would let the C2-M6 filter survive — but that's a Phase-2-flavored schema change to the conference_ledger writer, not pre-cutover-safe under the current handoff's "P1 verified, Phase 1 cutover next" gate ordering. The cost of the schema change exceeds the cost of the small folder-clutter that the broader filter creates. |
> | Compensating control | The broader filter creates ~tens of empty Drive subfolders for GHL clients with no historical activity. These are harmless (no files routed there yet because Phase 1 cutover hasn't applied), reversible (Drive UI delete or one-shot script), and signal-bearing (a folder pre-existing for a brand-new-client first-meeting is the bootstrap's intended end state anyway, just earlier). The audit CSV produced by `--dry-run` enumerates every action; Patricia/Ramona spot-check before `--apply` covers the human-verification surface that C2-M6 was originally meant to bound. |
> | Detected by | R3 subagent dispatched 2026-04-29 against `scripts/registry_bootstrap.py` post-R1 patches. Verbatim finding: *"Live WF-11 BQ Build Row nodes write a flat row with NO `metadata` column and NO `client_id` column. Same is true for `BQ: Build discovered Row` and `BQ: Build drive_copied Row`. The script's `JSON_VALUE(metadata, '$.client_id')` query returns zero rows silently → bulk-create loop skips every client → script reports clean 'no-op' exit."* |
> | Resolution applied | Dropped `bq_active_client_ids` function entirely; removed `LEDGER_TABLE` constant; Phase 2 of `bootstrap()` iterates `ghl_clients` directly with no BQ-side activity filter. Re-R3 verified `SHIP_AS_IS` 2026-04-29. |
> | Reversibility | Trivial. If the filter needs to come back, schema-extend `conference_ledger` row writers (Phase 2 work) and reinstate the BQ filter. The bulk-created empty folders + their registry rows can be left in place (they're correct for any future-active client) or selectively deleted via a follow-up clean-up script. |
> | Plan-spec sync | After ratification, update `reports/help-me-brainstorm-how-partitioned-rocket.md` Round 4 lock C2-M6 with a `2026-04-29 amendment` note pointing here. The Round 4 lock changes from "only-with-historical-activity" to "all-with-client_id-custom-field". |

---

## Ratification checklist (for user)

Before this gets appended to `docs/SingleBrain_SOP_Deviations.md`:

- [ ] Read the proposed entry above
- [ ] Confirm the resolution rationale (bulk-bootstrap-all-with-client_id) matches your intent given the live ledger schema
- [ ] Decide on the deviation number (next sequential `#N` per the register's existing convention)
- [ ] Approve append to `docs/SingleBrain_SOP_Deviations.md`
- [ ] Approve sync amendment to `reports/help-me-brainstorm-how-partitioned-rocket.md` Round 4 lock C2-M6

Then I'll:
- Append the entry to the register with the assigned number
- Add the `2026-04-29 amendment` note to the Round 4 spec
- Surface per-file commit messages

If you'd rather defer this until after `--dry-run` results land (in case dry-run surfaces a different framing that changes how you want to write the deviation), say "defer" — I'll hold the draft and revisit post-dry-run.
