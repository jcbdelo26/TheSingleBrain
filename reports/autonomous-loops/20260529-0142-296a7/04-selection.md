# C11 Design Selection

**Gate:** G2.5 design-select-on-conflict
**Result:** skipped - consensus auto-selected

## Selected Design

Create the C11 allowlisted doc+fixture pair as a contract-first dry-run:

- `reports/client-slug-populate-pass-historical-k2-spec.md`
- `active/verification/contract-tests/historical-client-slug-populate-pass-fixtures.json`

The spec must freeze these decisions without adding new policy:

- Standalone historical populate-pass, not hidden inside `WF-Verbatim-Backfill`.
- First-pass corpus is ledger-promoted Meet records only, not blind mutation of the full 1235-vector `caio-engagements` namespace.
- `client_slug` source is explicit K2 authorization only: `client_scope_assignments`, including Hermes-originated grants represented by `hermes_authorization.client_slug`.
- Forbidden sources are organizer domain, participant email, folder name, owning department, or any inferred slug.
- Missing, ambiguous, and multiple active assignments must `skip` into explicit receipt buckets.

## Consensus Note

Fanout converged on the same blast radius and dry-run direction. Tesla's caveat is implementation-binding: the fixture must express receipt-bucket semantics, not only outcome labels.
