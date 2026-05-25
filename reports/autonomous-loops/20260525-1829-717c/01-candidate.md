# 01-candidate — Run `20260525-1829-717c`

**G1 pick**: C3 — U7: WF-11 Verbatim Ingest Amendment Spec  
**Operator selection**: C3 — U7 WF-11 Verbatim Spec  
**Time**: 2026-05-25 ~18:29 Manila

---

## Full registry entry

```
target: reports/wf11-verbatim-ingest-amendment-spec.md
last-run: (first run)
```

**Acceptance signal**: file exists AND `grep -c "metadata\.text\|chunk_seq\|content_hash\|K2\|client_slug" reports/wf11-verbatim-ingest-amendment-spec.md` returns ≥5

**File allowlist**:
- `reports/wf11-verbatim-ingest-amendment-spec.md`

**4-criterion eval**:
1. ✅ Bounded blast radius — new doc-only file in reports/; no denylist path
2. ✅ Acceptance signal exists — structural grep verifiable
3. ✅ Decision-free interior — spec content fully determined by SOP Deviation #11 + ADR-0002 + K2 rule + we-want-to-plan-modular-lollipop.md §U7; no undecided policy
4. ✅ Operator-gated only at boundaries

---

## Source context

From `reports/we-want-to-plan-modular-lollipop.md` §U7:
- WF-11 currently does NOT write verbatim chunk text to Pinecone (v5 architecture)
- SOP Deviation #11 (2026-05-24) authorized the verbatim-substrate-pivot: Pinecone records now carry `metadata.text` with retrievable verbatim chunks
- U7 spec must document: the WF-11 node amendment adding `metadata.text` field, chunk sequencing (`chunk_seq`), content hashing (`content_hash`), K2 client_slug authz context, and how the spec aligns with ADR-0002
- This is a planning/spec document — not an n8n live modification. WF-11 actual node edits happen in a later apply-unit.
