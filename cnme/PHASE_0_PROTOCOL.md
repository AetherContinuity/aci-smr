# CNME Phase 0 — GaN NTD reproduction

Version 0.1 | 2026-12-19 | Draft pending source verification

## Scope
Reactor-independent computational reproduction of published GaN neutron transmutation doping. GaN is a calibration material, not a preferred candidate. Candidate reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC7530752/ (identity and experimental details not yet verified).

## Validation gates
- 0A: Compare predicted and measured chemical dopant concentration using independently sourced nuclear data and documented experimental exposure.
- 0B: Compare predicted depth variation against measured depth profiles, if available. A homogeneous assumed flux is not independent validation.
- 0C: Compare electrical properties using independent carrier activation, mobility and damage/annealing evidence. Do not fit and validate on the same observations.

Register measurement uncertainties, model assumptions and numerical acceptance tolerances before calculation. Classify each gate PASS, FAIL or INCONCLUSIVE. Missing evidence is not a pass. Chemical concentration does not establish electrical performance.

## Constraints
No reactor-specific optimization, physical irradiation, cryogenic claims, material screening or lifecycle claims in Phase 0. No changes to the existing LDR model or CI workflows. Prefer local computation. Record source versions, input provenance, code revision and outputs. No fabricated inputs.

## Decision
Verify the reference and data availability first. Open subsequent screening only after relevant validation gates pass. Report negative and inconclusive results.
