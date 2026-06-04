# C11 Fanout Merge

**Run ID:** `20260529-0142-296a7`
**Candidate:** C11 - A4/Hermes Historical `client_slug` Populate-Pass Spec + Fixtures

## Merge Table

| Dimension | Fanout 1 - Tesla | Fanout 2 - Archimedes | Fanout 3 - Hume | Merge status |
|---|---|---|---|---|
| Solution | Authz-contract: freeze `client_slug` provenance before historical K2 read path exists. | Fixture-contract-first: define five canonical outcomes, then make the spec explain them. | Fixture-oracle: define five contract outcomes first. | Converged: all require a two-file doc+fixture contract. |
| Risks | Term-only acceptance; drift into full `caio-engagements` or inferred slug sources. | Scope creep into inferred slug logic; fixture names encoding unstated decisions. | Fixture schema overfit; spec implying inferred slugs or full namespace coverage. | Converged: caveats all target semantic clarity and scope containment. |
| Blast radius | Two allowlisted files. | Two allowlisted files. | Two allowlisted files. | Converged. |
| Acceptance signal | Registry C11 Python assertion must print `PASS`. | Supplemental fixture length/terms assertion. | Supplemental fixture length/terms assertion. | Converged on structural Python assertions; registry signal remains authoritative. |
| Recommendation | ship-with-caveat | ship-it | ship-it | Converged to proceed; caveat carried forward into selection. |

## Conflict Check

No `BLAST RADIUS`, `ACCEPTANCE SIGNAL`, or `RECOMMENDATION` conflict requires G2.5. The recommendations converge on dry-running C11, with Tesla's receipt-bucket caveat added as an implementation constraint.
