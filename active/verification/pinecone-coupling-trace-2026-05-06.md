# Pinecone Ingestion Coupling Trace — WF-11 (2026-05-06)

**Task**: Task 6 of `docs/superpowers/plans/2026-05-06-drive-blueprint-alignment-execution.md`.

**Purpose**: HARD pre-apply gate for F-1 / HB-2 (alignment doc). Determine whether Pinecone upsert depends on the post-copy Drive-file artifact. If coupled, HB-2's `skipDriveOps` (Path Z-style) design breaks ingestion when archive-skip fires.

**Workflow**: WF-11 Meet Recording Sync (`IVkTrwmXcpuGDu6J`), 46 nodes, snapshot pulled via `mcp__n8n-direct__n8n_get_workflow` mode=full at audit time.

---

## Verdict: PASS — Pinecone ingestion is DECOUPLED from the Drive-copy artifact

Path Z-style `skipDriveOps` design for HB-2 is structurally safe; no redesign required.

---

## Concrete identifiers

| Role | Node name | Node ID | Type |
|------|-----------|---------|------|
| Pinecone payload builder | `Node 17 - Build Pinecone Record` | `node17` | `n8n-nodes-base.code` |
| Pinecone upsert (HTTP) | `Node 18 - Pinecone Upsert` | `node18` | `n8n-nodes-base.httpRequest` |
| Drive copy (the artifact in question) | `Node 10 - Copy to Teams Drive` | `node10` | `n8n-nodes-base.httpRequest` (POST `/drive/v3/files/{fileId}/copy`) |
| Drive copy result merge | `Node 10a - Merge CopiedFileId` | `node10a` | `n8n-nodes-base.code` |
| Embedding source | `Node 16 - OpenAI Embedding` | `node16` | HTTP → `text-embedding-3-small` |

---

## Pinecone payload field-by-field lineage

### Vector body sent to Pinecone (`Node 18`)

```
jsonBody = "={{ $json.pineconeBody }}"
```

This forwards `pineconeBody` produced by Node 17. The relevant Node 17 construction:

```js
const pineconeBody = JSON.stringify({
  vectors: [{ id: original.fileId, values: embedding, metadata }],
  namespace
});
```

Where `original = $('Node 12b - Matched?').item.json` and `embedding = $input.item.json.data[0].embedding`.

### Per-field lineage table

| Field | Expression | Upstream provider | Pre-copy or post-copy? |
|-------|-----------|-------------------|------------------------|
| `vectors[0].id` | `original.fileId` | `Node 12b → Node 12 → Node 10a → Node 9 - Split Recordings` (original Drive `fileId` propagated unchanged: `{...original, copiedFileId: response.id}`) | **PRE-COPY** (source Meet recording fileId) |
| `vectors[0].values` (embedding) | OpenAI embedding of `title + meetingDate + ghlContactName + attendeeEmails.join(' ')` | `Node 16` reads each from `$('Node 12b - Matched?').item.json.{title, meetingDate, ghlContactName, attendeeEmails}` | **PRE-COPY** (meeting metadata, set upstream by Node 9 / GHL lookup; no transcript bytes are embedded) |
| `metadata.fileId` | `original.fileId` | Same as `vectors[0].id` | **PRE-COPY** |
| `metadata.title`, `meetingDate`, `organizerEmail`, `meeting_cluster_id` (=`conferenceId`), `participant_emails` (=`attendeeEmails`) | All from `original.*` (Node 12b passthrough of Node 9 / Node 7 attendee/calendar data) | Pre-copy meeting metadata | **PRE-COPY** |
| `metadata.copiedFileId` | `original.copiedFileId` | `Node 10a` writes `copiedFileId: response.id` after Drive copy succeeds | **POST-COPY** but **conditional** (`if (original.copiedFileId) metadata.copiedFileId = original.copiedFileId;`) — **absence does not break the upsert** |
| `metadata.sensitivity`, `owning_department`, `sb_category` | Derived from `original.sbCategory` (set by WF-12 classification) | Pre-copy classification metadata | **PRE-COPY** |
| `namespace` | Hard-coded `'caio-pending-review'` | Literal | N/A |

### Node 10a propagation rule (the load-bearing line)

```js
return [{ json: { ...original, copiedFileId: response.id } }];
```

`...original` spreads forward the upstream `fileId` UNCHANGED. `copiedFileId` is added as a SEPARATE field. The original `fileId` is never overwritten.

### Node 12 propagation rule (the second load-bearing line)

```js
return [{ json: {
  fileId: first.fileId,
  copiedFileId: first.copiedFileId || null,
  ...
} }];
```

Explicitly preserves `fileId` as the original (pre-copy) Drive file ID and `copiedFileId` as the optional post-copy ID.

---

## Topology evidence (connection trace)

Downstream walk from Node 10 (Drive copy):

```
Node 10 (Copy to Teams Drive)
  → Node 10a (Merge CopiedFileId)
  → Node 11a (Extract External Emails)
  → Node 11b (GHL Contact Lookup)
  → Node 11c (Merge GHL Response)
  → Node 12 (Aggregate GHL Match)
  → Node 12b (Matched?)
  → [downstream: 16 → 17 → 18]
```

Node 12b IS topologically downstream of Node 10. However, the data fields Node 17 reads from `$('Node 12b - Matched?').item.json` (`fileId`, `title`, `meetingDate`, `attendeeEmails`, `conferenceId`, `organizerEmail`, `sbCategory`, `ghlContactId`, `ghlContactName`) all originate UPSTREAM of Node 10 (set by Node 9 - Split Recordings and earlier Meet API / Calendar fetches) and pass through Node 10a / Node 12 unchanged. The only field that Node 10 contributes to the downstream stream is `copiedFileId` — which Node 17 treats as optional.

---

## skipDriveOps interaction (HB-2 implication)

Node 12's Path Z handling explicitly preserves the bypass flags and accommodates the missing copy:

```js
const pathZFlags = {
  skipDriveOps: first.skipDriveOps || false,
  ...
};
...
return [{ json: { fileId: first.fileId, copiedFileId: first.copiedFileId || null, ..., ...pathZFlags } }];
```

When `skipDriveOps=true` (Bypass-Copy path), `copiedFileId` is `null`. Node 17 conditionally drops it from metadata. The vector ID stays the original Meet fileId. The embedding input is meeting metadata (not transcript bytes), all pre-copy. **Pinecone upsert succeeds independently of whether the Drive copy ran.**

---

## Implication for HB-2 (alignment doc F-1)

The HB-2 acceptance procedure asks: "if Pinecone's transcript bytes derive from the post-copy Drive file ID, then HB-2's Path Z-style skipDriveOps design breaks ingestion when archive-skip fires."

**Answer**: No. (1) Pinecone does not embed transcript bytes at all in current WF-11 — it embeds meeting metadata (title/date/attendees/contact). (2) The vector ID is the pre-copy source Meet fileId. (3) `copiedFileId` is auxiliary, conditionally written, and absence is already gracefully handled by Node 17's `if (original.copiedFileId)` guard.

HB-2's `skipDriveOps` design is structurally safe. **No "stub-copy to sandbox folder" redesign is needed.**

---

## Audit metadata

- Snapshot timestamp: workflow `updatedAt = 2026-04-29T18:43:37.792Z`
- Node count verified: 46
- Source file (large-result spill): `C:\Users\ADMIN\.claude\projects\e--The-Single-Brain\184339c9-4b2e-4272-8fa7-84fe7a4881d2\tool-results\mcp-n8n-direct-n8n_get_workflow-1778019720273.txt`
- Auditor: Claude (subagent for Task 6, plan `2026-05-06-drive-blueprint-alignment-execution.md`)
- WF-11 not modified (read-only).

---

## Footnote — claudex Round 1 HIGH 1 (added 2026-05-07)

The PASS verdict above (Pinecone payload independence from Drive copy artifact) HOLDS — the data-lineage trace is correct and Layer-2's archive-skip design is structurally safe FROM A PINECONE PERSPECTIVE.

However, claudex Round 1 caught an ADDITIONAL correctness gate this trace did not address: the placement of the archive short-circuit. Even though Pinecone is decoupled, Node 10 (files.copy) runs UPSTREAM of Node 13. Placing the archive short-circuit at Node 13 means the Drive copy already happened by the time the archive check fires.

Fix: archive short-circuit moved to Node 8 (pre-Node-10), colocated with existing Path Z `skipDriveOps` pattern. Pinecone payload independence still holds. See alignment doc HB-2 update + File B re-amendment commit (post-2026-05-07).

