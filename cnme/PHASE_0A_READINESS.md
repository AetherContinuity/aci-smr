# Phase 0A readiness and acceptance gates
2026-12-19. Frozen numerical criteria before inventory calculation; experimental acceptance remains blocked.

## Numerical gates
- Grid refinement by at least factor two: relative change <0.001 for nonzero quantities. Near-zero quantities require a separately documented absolute tolerance before testing.
- Closed modeled Ga/Ge chain atom balance relative residual <1e-8, normalized to initial inventory; account for any explicitly modeled loss channels. Also check product inventory against analytic solution to avoid dilution by large initial inventory.
- Independent analytic constant-rate chain benchmark: relative error <0.001 for nonzero product inventories.
- Record input hashes, library versions, code commit, units and run IDs.

## Experimental gate
PASS only if independently justified flux convention, spectrum or defensible bounds, measurement independence, uncertainty and preregistered equivalence margin are available and the comparison meets that margin under a documented uncertainty model. FAIL only for an adequately identified comparison that violates the frozen criterion. Otherwise INCONCLUSIVE. Do not select normalization by fit. No arbitrary percent tolerance for experimental agreement. Library spread and scenario envelope are not statistical confidence intervals. Separate model-derived reported total Ge from independent ICP-MS and electrical measurements; electrical properties belong to 0C.

## Readiness
Numerical data reading and exploratory sensitivity executed successfully (runs 50505650978, 50506891818, 50508969647, 50512417442). Full experimental flux convention, spectrum, covariance and measurement uncertainty remain unresolved. Original table transcription is in BARBER_TABLE_1.csv; source provenance and independent measurement status must be checked before experimental validation. No inventory solver or analytic benchmark executed yet. No experimental reproduction authorized by this gate. Next implement and test a synthetic analytic benchmark independent of Barber data; keep experimental comparison blocked until inputs and margin are justified. Phase 0A INCONCLUSIVE.
