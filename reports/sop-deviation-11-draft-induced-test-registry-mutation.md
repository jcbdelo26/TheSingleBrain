# SOP Deviation #11 — DRAFT for review

**Status**: DRAFT — pending operator review + paste into canonical `docs/SingleBrain_SOP_Deviations.md` § Deviation #11
**Drafted**: 2026-05-21 (post-induced-test PASS verdict)
**Drafted by**: Claude (Opus 4.7) during /sb-assess + induced-test execution session

---

## Deviation #11 — Registry Mutation for Round 5 `matched_direct` Induced-Test Fire (2026-05-21)

### SOP section being deviated from

`docs/SingleBrain_Substrate_Charter_v0.md` (Wave 1 Charter) and Round 5 spec `reports/phase1-cutover-spec-round5-amendment.md`: `client_folder_registry` is a **production substrate primitive** keyed by canonical business email domains. Per Charter §1 (the matrix), it lives in `[F-Sub]` (Factual / Substrate) — role-neutral, business-canonical, populated only by:

- `bulk_historical_from_ledger` (default — derived from `conference_ledger` active-org DISTINCT domains)
- `lazy_create` (Node 13 runtime-create for newly observed domains)
- `manual_seed` (explicit operator decision documented in handoff)

**Implicit SOP**: registry rows are **production client identities**, not test fixtures. Inserting a non-client domain solely to enable a test would dilute the registry's authoritative meaning ("which domains are CAIO clients?") and create downstream ambiguity for any future analyst querying the table.

### Prior recommendation

Round 5 induced-test runbook ([reports/round5-induced-test-operator-runbook.md](round5-induced-test-operator-runbook.md)) Stage 0 lists the 5 active client domains as eligible test-participant domains: `gouldconstruction.com`, `frazerbilt.com`, `debconstruction.com`, `outback-inc.com`, `baseplane.ai` (+ `krezgroup.com` post-Deviation #7). Default test path: pick one whose contact at that domain can join Meet ≥60 sec.

### Trigger for override

Operator (Josh) attempted Stage 0C with Gould as the test participant; Gould contact unavailable in target time window. Pivot options surfaced:
- **Path 1** (reschedule with Gould or other registered-domain contact): defers test by ~24 hours; Wave 2 W2.1 calendar slip cost ~1 business day per day of deferral per EOW 2026-05-15 §8 Key Risk
- **Path 2** (add new test-fixture domain to registry temporarily): single-fire scope expansion; reversible via DELETE
- **Path 3** (defer entirely): same cost as Path 1

Operator chose Path 2 with `humanintheloop.ph` as the test domain (Gabriel had access to `josh@humanintheloop.ph` mailbox via partner workspace).

### Override decision + who authorized

**Who**: Operator (askai@chiefaiofficer.com) — confirmed via explicit AskUserQuestion selections during the session:
- "Path 2" (add humanintheloop.ph to registry temporarily)
- "Create real Drive folder" (vs reuse Gould folder)
- "Immediately after PASS verdict" (rollback timing)

**When**: 2026-05-21 between 18:30 PHT (Stage 0 start) and 22:06 PHT (DELETE complete)

**Rationale (operator's reasoning)**: G-A criterion 2 (`matched_direct` organic fire) had been pending for 19+ days (since Round 5 cutover applied 2026-04-29). Every day of further deferral pushes Wave 2 W2.1 calendar slip by ~1 business day. The cost of a single-fire reversible registry mutation (~3 hours of state) was judged lower than the cost of deferring the test by another business day.

### Current state at time of mutation

Registry row inserted:
- `domain_key`: `humanintheloop.ph`
- `display_name`: `Human In The Loop`
- `drive_folder_id`: `1uHllToJ_DyKELl2n4gkvhXOh3p2mWRzW` (operator-created Drive folder under teams@ My Drive)
- `bootstrap_source`: `induced_test_2026_05_21` (novel enum value, distinct from `bulk_historical_from_ledger` / `lazy_create` / `manual_seed`)
- `created_at`: 2026-05-21T11:06:31Z UTC (7:06 PM PHT)

INSERT mechanism:
- One-shot workflow `HumanInTheLoop-Registry-Insert-OneShot (2026-05-21)`, n8n ID `17aY1koIJH3tdCxe`
- SA-JWT BQ scope (no DWD impersonation needed); INSERT exec job ID `job_eCHC0LQOXLHqt6mmIJwP0gKpJ1aB`; affected 1 row
- post_verify confirmed row landed; workflow deactivated immediately per Krez one-shot pattern

### Compensating controls

1. **Novel `bootstrap_source` enum value** (`induced_test_2026_05_21`) — makes the row queryable as "non-production test fixture" via `WHERE bootstrap_source = 'induced_test_2026_05_21'`. Any future analyst reading the registry can immediately distinguish this row from real client rows. Self-documenting forensic tag.

2. **Reversal predicate guard** — DELETE workflow used `WHERE domain_key='humanintheloop.ph' AND bootstrap_source='induced_test_2026_05_21'`. The compound predicate ensures the DELETE only touches the row inserted under this deviation, not any future `humanintheloop.ph` row that might be added by other means (e.g., if Human In The Loop ever becomes a real client).

3. **Time-bounded mutation** — registry row existed for **3 hours** (11:06Z INSERT → 22:06Z DELETE). Within that window, only one WF-11 tick (exec 47949 at 12:30Z) consumed the row for routing. No other production workflow touched the row during its lifetime.

4. **RED-on-mutation preflight on DELETE** — pre-check confirmed exactly 1 matching row before DELETE fired. If 0 rows matched, workflow returned idempotent skip. If >1 rows matched, workflow refused to DELETE and surfaced manual investigation requirement. Per `[RED-on-mutation preflight]` memory.

5. **Audit-trail preservation** — `conference_ledger` BQ row for `conference_id: jmu-jydi-toc` and n8n exec 47949 (the PASS verdict) are intentionally preserved. The `[INDUCED-TEST]` prefix in the meeting title is the grep-anchor for any future audit query. WF-11's exec history retains the full Node 13 output including `routingReason: matched_direct`.

6. **Pinecone record removal via canonical rejection mechanism** — used Slack PM Review "Reject" button (WF-11b-Commands → WF-11b-Promote rejection path), which is the production-supported user-facing cleanup for any record landing in `caio-pending-review`. Eats own dog food; preserves semantic context ("rejected by PM, here's why, here's when") rather than silent MCP-DELETE.

7. **Drive cleanup via operator UI** — folder `humanintheloop.ph (INDUCED-TEST 2026-05-21)` + recording + Node 10 Drive Copy artifact (`copiedFileId: 1Ls4P9BUVBMbHBGdEU5anWPXFKmsWCQMY`) all trashed via Drive UI. Drive's own trash log is the audit anchor; auto-permanent-delete after 30 days.

### Reversal path

ALREADY EXECUTED (this Deviation entry documents post-test state):
1. ✅ Pinecone record: deleted via Slack Reject path (operator click ~22:00Z PHT, post-PASS-verdict)
2. ✅ Registry row: deleted via one-shot workflow `HumanInTheLoop-Registry-Delete-OneShot (2026-05-21)`, n8n ID `lZ2BHK9KETOx5rPt`; DELETE exec job ID `job_qLaf9M9olEriCnKLBSneWIi1SfuA`; affected 1 row; post-verify confirmed 0 rows match the deletion predicate
3. ✅ Drive artifacts: operator-trashed via Drive UI
4. ✅ BQ `conference_ledger` row: intentionally preserved as audit anchor
5. ✅ n8n exec 47949 history: intentionally preserved as PASS-verdict receipt

### Residual risks accepted

- **3-hour window where registry showed 6 active domains instead of 5**: any consumer reading `client_folder_registry` between 11:06Z and 22:06Z UTC would have seen `humanintheloop.ph` as a "6th client domain." No known consumer was scheduled during that window; WF-11 itself only reads the registry on its 30-min ticks (and the one read at 12:30Z is the PASS-verdict tick). No other production substrate-consuming workflow runs against this table.

- **One BQ `conference_ledger` row for a test conference persists indefinitely**: the row for `conference_id: jmu-jydi-toc` will appear in any future query of `processing_status: ghl_matched`. The `[INDUCED-TEST]` prefix in `meeting_title` makes it filterable. Future sb-eow / coverage queries should use `WHERE NOT meeting_title LIKE '[INDUCED-TEST]%'` if precision matters. Note: same audit-trail pattern used by Deviation #4 (Path Z test fixtures) — consistent SOP.

- **Pinecone record was created in `caio-pending-review` namespace and then deleted ~1.5 hours later (PASS-verdict at 12:30Z → operator-Reject ~22:00Z)**: standard PM Review flow; no residual data outside Pinecone's tombstone retention window.

- **One workflow file pair persists on n8n**: `17aY1koIJH3tdCxe` (INSERT) + `lZ2BHK9KETOx5rPt` (DELETE), both inactive. These could be archived or deleted, but preserving them is the audit anchor for this Deviation. Operator may choose to either (a) leave them in place indefinitely as one-shot template references, (b) archive them via n8n UI (sets `isArchived: true`, preserves exec history), or (c) delete them. Recommendation: leave in place; precedent is the existing Krez one-shot workflows from Deviation #7 which remain on n8n in inactive state.

### Verification

Post-PASS verification:
- WF-11 exec `47949` (2026-05-21T12:30:05Z UTC): `routingReason: matched_direct`, `processing_status: ghl_matched`, `matched: true`, `clientFolderId: 1uHllToJ_DyKELl2n4gkvhXOh3p2mWRzW`, `domain_key: humanintheloop.ph`, `canonical_domain_key: humanintheloop.ph`, `routingMode: drive-copy`, `bypassReason: null` ✅
- BQ ledger row `insertId: jmu-jydi-toc:1mEXGKc3sXVOQrTMzqg4qBLkFzhhGSyWy:ghl_matched:47949` ✅
- Pinecone upsert: confirmed via standard WF-11 Node 18 path (record subsequently deleted via Slack Reject)
- Slack PM Review notification fired in `#ops-alerts` at ~12:30Z ✅
- DELETE post-verify: 0 rows match WHERE clause ✅

Post-rollback verification:
- Registry row count: returned to 5 active client domains (baseplane.ai, frazerbilt.com, gouldconstruction.com, debconstruction.com, outback-inc.com — plus krezgroup.com per Deviation #7)
- Drive folder: trashed by operator
- Pinecone record: removed via canonical Slack Reject flow
- n8n exec 47949: preserved as load-bearing PASS-verdict artifact

### Review cadence

This deviation should be re-examined when:
- Any future induced-test requires similar single-fire registry mutation (template + lessons would carry forward)
- `humanintheloop.ph` ever becomes a real client domain (the `bootstrap_source` enum value and reversal predicate ensure no conflict with a future legitimate `bulk_historical_from_ledger` or `manual_seed` row)
- Charter §10.2 (ingestion scope) is updated to formally name `humanintheloop.ph` as either in-scope or explicitly out-of-scope
- This pattern (Path 2 — test-fixture domain) repeats more than 2-3 times, suggesting it warrants codification into the Round 5 spec as a formal "test-domain" enum value rather than a one-off Deviation

---

## Notes for operator integration

1. **Paste this entry into `docs/SingleBrain_SOP_Deviations.md`** as the new `## Deviation #11 — ...` section, immediately after Deviation #10 (Stage 2 ratification, 2026-05-15).

2. **Recommended commit message** (per CLAUDE.md Git Commit Rules — single file per commit):
   ```
   docs(deviations): #11 — humanintheloop.ph registry mutation for Round 5 induced-test (2026-05-21)

   3-hour reversible registry INSERT (humanintheloop.ph + bootstrap_source='induced_test_2026_05_21')
   to enable Round 5 matched_direct induced-test fire after Gould contact unavailable. PASS verdict
   on WF-11 exec 47949 (routingReason: matched_direct). G-A criterion 2 SATISFIED; Wave 2 W2.1 unblocked.
   Full rollback executed via Slack Reject + DELETE workflow + Drive UI trash. BQ conference_ledger row
   + n8n exec history preserved as audit anchors.
   ```

3. **After paste**, this draft file (`reports/sop-deviation-11-draft-induced-test-registry-mutation.md`) can be:
   - Deleted (the canonical entry lives in `docs/SingleBrain_SOP_Deviations.md`), OR
   - Preserved as the "operator-paste source" with status `superseded` row added to `reports/INDEX.md`

   Recommendation: delete after paste to avoid drift.
