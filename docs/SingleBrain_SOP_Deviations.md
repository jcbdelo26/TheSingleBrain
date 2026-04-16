# Single Brain — SOP Deviations Register

**Purpose**: Formal audit record of deliberate deviations from the Single Brain operational SOP. Each entry documents (a) the SOP section being deviated from, (b) the prior recommendation and its rationale, (c) the override decision + who authorized it, (d) compensating controls that mitigate the residual risk.

**Why this file exists**: "We knew, we decided, here's why" is GDPR-/SOX-defensible. "We just did it" is not. This register is the bridge between the SOP text and operational reality when business needs require a trade-off.

---

## Deviation #1 — Node 18b `#ops-alerts` posting (2026-04-16)

### SOP section being deviated from

Single Brain SOP §4.5 (PM-only promotion, no pre-approval broadcast). The intent: metadata about ingested-but-unreviewed meetings stays quarantined until a PM has explicitly approved the record's promotion to `caio-engagements`.

### Prior recommendation

During the 2026-04-15 session reviewing channel options for PM review notifications, the analysis flagged posting to the organization-wide `#ops-alerts` Slack channel as **Not recommended**. Reasoning:

- `Node 18b - Slack PM Review` posts attendee emails, meeting title, sensitivity tier, and owning department on EVERY ingested recording.
- `#ops-alerts` channel membership includes ops team, engineering, and other non-PM staff.
- This means unreviewed meeting metadata — including potentially sensitive client names, exec-level topics, or confidential internal subjects — is visible to all channel members BEFORE a PM decides whether the record should be visible at all.
- Alternative recommended option: a narrow private channel (e.g., `#recording-review-queue`) with only 2-3 named PM reviewers as members. Gets operational benefit (no single-PM SPOF) while preserving pre-approval confidentiality.

### Current state (live in production)

`Node 18b - Slack PM Review` in WF-11 (`IVkTrwmXcpuGDu6J`) posts to `#ops-alerts`. Exact payload (line references from production workflow as of 2026-04-16):

```
channel: '#ops-alerts'
blocks: [
  mrkdwn section: meeting title, meeting date, up-to-5 attendee emails,
                  sensitivity tier, owning department, namespace indicator
  actions: Promote / Reject buttons (action_ids 'promote' / 'reject')
]
```

### Override decision

**Who**: User (joshdelos@chiefaiofficer.com) — confirmed via explicit AskUserQuestion selection on 2026-04-16 after being shown the privacy trade-off analysis.

**When**: 2026-04-16.

**Rationale (user's reasoning)**: override prior recommendation. Operational simplicity (channel-based vs DM-based review coverage) outweighs the pre-approval metadata exposure for current org maturity level.

### Compensating controls

Residual risk: unreviewed meeting metadata visible to a broader audience than SOP §4.5 originally targeted. Compensating controls in place that reduce the real-world impact:

1. **PM still gates Pinecone namespace move.** The Slack post is *notification only*; it cannot skip PM approval. Records remain in `caio-pending-review` until a PM clicks Promote (via WF-11b-Commands → WF-11b-Promote, interactive message signature-verified via Slack signing secret per F1 security review). Ops/eng viewers of `#ops-alerts` cannot approve records, only see that they're pending.

2. **Slack signature verification (WF-11b-Commands F1)** prevents forged approval webhooks. Only actual Slack-delivered button clicks from authenticated users trigger the promote/reject flow.

3. **Channel membership is auditable.** Slack retains channel membership history. Any expansion of `#ops-alerts` membership should trigger a re-review of this deviation's acceptability.

4. **BQ `conference_ledger` audit trail** (once Items 6+7+6b land per plan `indexed-spinning-steele`) preserves who-saw-what over time, even if Slack messages expire.

5. **Meeting-title sanitization**: Slack `mrkdwn` injection was addressed in security review F9 — titles are HTML-escaped before posting, preventing formatting-based information smuggling.

### Reversal path

If this deviation is later deemed unacceptable, the fix is a single n8n node parameter change:
- Edit `Node 18b - Slack PM Review` parameters → `jsonBody`: change `channel: '#ops-alerts'` to `channel: '#recording-review-queue'` (or equivalent narrow channel ID).
- No code changes elsewhere; Slack button webhook still hits WF-11b-Commands the same way.
- Zero downtime; affects only the next ingested recording's notification target.

### Review cadence

This deviation should be re-examined when:
- A real (non-synthetic) meeting with restricted/executive-sensitivity content is flagged as inappropriately visible.
- `#ops-alerts` membership changes (new adds, especially external contractors).
- GDPR/compliance review cycle reaches Single Brain (quarterly or per engagement).
- The team grows past ~10 people where "everyone knows what's going on" stops being organic.

---

## Deviation #0 — Template for future entries

### SOP section being deviated from
{Reference to the specific SOP section or rule}

### Prior recommendation
{What the SOP/design said to do}

### Current state
{What's actually live, with concrete references}

### Override decision
**Who**: {Authorizer's name/email}
**When**: {Date}
**Rationale**: {Reason}

### Compensating controls
{Concrete controls that reduce the residual risk}

### Reversal path
{How to undo if needed}

### Review cadence
{When to re-examine}

---

*Register v1.0 — 2026-04-16. Added on 2026-04-16 as part of plan `indexed-spinning-steele` v1.5.2 execution. Maintained by the Single Brain project leads.*
