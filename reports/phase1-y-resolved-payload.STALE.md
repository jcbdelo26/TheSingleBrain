# `phase1-y-resolved-payload.json` — STATUS: STALE 2026-04-29 EVENING

This sidecar marker file flags `phase1-y-resolved-payload.json` (and its sibling `phase1-y-rollback-payload.json`) as **stale** as of 2026-04-29 evening.

## Why

The payload's Node 12c jsCode (line 14 of the JSON) extracts a `client_id` value from upstream Node 11c GHL response via `customFields[]` lookup. Today's bootstrap dry-run (workflow `uGrfgBsBz7HYuDMG`) empirically falsified the assumption that `customFields[]` are populated: across 2,500 GHL contacts surveyed via `/contacts/?locationId=...`, **zero** had any populated `customFields[]`. Under these conditions, the payload's `routedClientId` resolution returns `null` for every matched meeting, routing 100% to Unmatched — the OPPOSITE of the cutover's intended behavior.

## Do not apply

The R3 PASS verdict on this payload (2026-04-29 morning) was conditional on a caveat: *"20 sampled execs all `executedNodes: 0` (no matched-meeting fixture in window) so live GHL `customFields[]` payload not captured."* That caveat is no longer tolerable — the data shape Node 12c depends on does not appear in the production GHL response.

## What to do instead

Do NOT execute `phase1-y-resolved-payload.json` against WF-11. Phase 1 cutover apply is BLOCKED pending one of:

1. **Probe verification**: `/contacts/search/duplicate?email=<known-CAIO-client>` (Node 11b's actual endpoint) to confirm whether `customFields[]` populate via the SEARCH endpoint vs the LIST endpoint we tested today
2. **Round 5 amendment**: rewrite Node 12c jsCode for email-domain-derived canonicalization per /co-validate (Codex + Claude consolidated review, 2026-04-29 evening)
3. **Schedule fallback**: defer Phase 1 cutover entirely; restore pre-Round-4 per-person lazy-create

## Where the canonical truth lives

- Plan: [`write-a-skill-that-reflective-puddle.md`](write-a-skill-that-reflective-puddle.md) §"2026-04-29 Addendum" + §"Decision Pending — REVISED after /co-validate"
- Spec amendment: [`phase1-cutover-spec.md`](phase1-cutover-spec.md) (top-of-file 2026-04-29 EVENING UPDATE block)
- Handoff: [`../docs/SingleBrain_Handoff_2026_04_29_evening.md`](../docs/SingleBrain_Handoff_2026_04_29_evening.md) (when written; supersedes morning handoff)
