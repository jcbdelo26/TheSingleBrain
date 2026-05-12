# Stage 1 Ack Collection — 2026-05-13

**Purpose**: minimal-input paste form for operator to surface Mon 2026-05-11 Ramona huddle acks.

**How to use**: scroll Slack (Ramona DM or `#single-brain-ops-alerts` thread between you + Ramona on 2026-05-11), find evidence for each row below, paste permalink + 1 word + verbatim quote into the table, save this file, ping me. I then commit per-checkbox per CLAUDE.md per-file commit discipline against [reports/head-of-operations-is-gleaming-globe.md §Stage 1](../reports/head-of-operations-is-gleaming-globe.md) lines 357-366.

**Cost**: ~2 min of your time. Each row = scroll + copy permalink + 1-word verdict + paste verbatim sentence.

---

## Slack search prompts (what to look for)

For each item, search Slack for one of these phrases or scroll the 2026-05-11 huddle thread:

| # | Stage-1 item | Likely keywords in Ramona's response | Default if she didn't address it |
|---|---|---|---|
| 1 | **HB-1** parent folder ID preservation | "move", "don't recreate", "preserve folder IDs", "1wrrM3..." | leave unchecked → slipped |
| 2 | **HB-2 Phase-3 timing** ≥1-week notice | "Phase 3", "archive enforcement", "week 5", "give you notice", "before I start" | leave unchecked → slipped |
| 3 | **HB-3** DWD probe gate | "DWD", "verification", "60-second probe", "test after move" | leave unchecked → slipped |
| 4 | **F-4** Sales SOP one-liner | "Sales SOP", "GHL notes", "DRIVE_FOLDER_ID:", "prospect folder" | leave unchecked → slipped OR mark as Ramona-owned post-meeting per Stage 1 checklist |
| 5 | **Q3 lock or update** | "hard blocker", "archive flag", "ship the column", "doesn't matter to me" | accept default lock (per HB-2 design accommodating A/B/C) |
| 6 | **RQ-1** teams@-tree timeline | "Phase 2", "Phase teams@", "weeks", "months", "no timeline yet", "TBD" | leave unchecked → slipped |
| 7 | **RQ-2–RQ-6** | answered or "use your defaults" | accept defaults (per checklist line 365) |

---

## Paste form (fill these 7 rows)

For each row: paste Slack permalink, write verdict (`acked` / `partial` / `slipped` / `default-accepted` / `counter-proposal`), paste verbatim Slack quote.

If she didn't address an item at all → leave permalink/quote blank, write `slipped` in verdict column. I'll commit a slipped-state per §12.3.2 for those.

If you accept defaults (RQ-2 through RQ-6 default acceptance, F-4 deferred-to-post-meeting), write `default-accepted` and leave permalink blank.

| # | Item | Slack permalink | Verdict | Verbatim quote |
|---|---|---|---|---|
| 1 | HB-1 | | | |
| 2 | HB-2 timing | | | |
| 3 | HB-3 | | | |
| 4 | F-4 | | | |
| 5 | Q3 | | | |
| 6 | RQ-1 timeline | | | |
| 7 | RQ-2–RQ-6 | | | |

---

## Alternative: if huddle didn't happen at all

Skip the table above. Reply with:

```
SLIP-ALL: huddle <didn't happen | rescheduled to YYYY-MM-DD | Ramona OOO>
```

I'll commit 7x slipped-state entries with re-huddle annotation, and flag Stage 2 ratification as slipping from Wed 2026-05-13 → next stakeholder slot.

---

## Acceptance criterion (per §12.3.3)

G-A criterion 1 SATISFIED when ≥5 of 7 rows have verdict ∈ {`acked`, `partial`, `default-accepted`}. The remaining ≤2 either explicitly slipped (with re-huddle date) OR operator-verbally-acceptable-to-defer.

If only ≤4 items are verdict-positive: Stage 1 slips overall, Stage 2 ratification reschedules.
