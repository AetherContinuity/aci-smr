# Phase 0A — conditional inventory results

**No scenario has been selected. Scenario ranges are not confidence intervals. Experimental reproduction remains INCONCLUSIVE.**

2026-12-19. [Run 7](https://github.com/AetherContinuity/aci-smr/actions/runs/50519889147), commit f264178b371108a756d6946ec7436e9aee49c5ac. Both jobs completed successfully. 32 cases, 64 rows archived verbatim from numerical log values in [PHASE_0A_RESULTS.csv](PHASE_0A_RESULTS.csv).

## Method
See conditional_inventory.py, DECAY_PARAMETERS.md, NORMALIZATION_RESULTS.md and PHASE_0A_READINESS.md. Density assumed 6.15 g/cm3, natural Ga fractions 0.60108/0.39892, historical half-lives 21.14 min and 14.095 h. Ga70 terminal decay split 0.9959 Ge70 and 0.0041 Zn70; Ga72 to Ge72. BDF and Radau compared against stable analytic solution using piecewise tolerance and per-chain balance. Complete decay is an asymptotic limit, not measured cooling time. Reported product values are calculated from the analytic reference after numerical checks. A integrated thermal and epithermal; B equivalent thermal conversion; C epithermal amplitude conversion; D both. Fast fixed. No parameter fitting or scenario selection. Reduced model excludes secondary capture, competing neutron reactions, nitrogen, defects and electrical activation.

## All complete-decay cases
Concentrations in atoms/cm3. Full precision and EOI radioactive inventories in CSV.

| Library | Experiment | Scenario | Ge70 | Ge72 | Zn70 | Total Ge |
|---|---:|---|---:|---:|---:|---:|
| JEFF-3.2 | 1 | A | 4.397280e+15 | 7.261601e+15 | 1.810307e+13 | 1.165888e+16 |
| JEFF-3.2 | 1 | B | 4.835997e+15 | 8.031448e+15 | 1.990922e+13 | 1.286744e+16 |
| JEFF-3.2 | 1 | C | 1.569888e+16 | 2.202399e+16 | 6.463039e+13 | 3.772287e+16 |
| JEFF-3.2 | 1 | D | 1.613760e+16 | 2.279384e+16 | 6.643653e+13 | 3.893143e+16 |
| JEFF-3.2 | 2 | A | 3.351329e+16 | 5.866022e+16 | 1.379702e+14 | 9.217351e+16 |
| JEFF-3.2 | 2 | B | 3.781653e+16 | 6.621139e+16 | 1.556861e+14 | 1.040279e+17 |
| JEFF-3.2 | 2 | C | 3.654209e+16 | 6.261649e+16 | 1.504394e+14 | 9.915857e+16 |
| JEFF-3.2 | 2 | D | 4.084532e+16 | 7.016766e+16 | 1.681553e+14 | 1.110130e+17 |
| JEFF-3.2 | 3 | A | 3.351310e+17 | 5.865934e+17 | 1.379694e+15 | 9.217244e+17 |
| JEFF-3.2 | 3 | B | 3.781629e+17 | 6.621028e+17 | 1.556851e+15 | 1.040266e+18 |
| JEFF-3.2 | 3 | C | 3.654186e+17 | 6.261549e+17 | 1.504384e+15 | 9.915735e+17 |
| JEFF-3.2 | 3 | D | 4.084504e+17 | 7.016640e+17 | 1.681541e+15 | 1.110114e+18 |
| JEFF-3.2 | 4 | A | 2.682851e+16 | 4.695942e+16 | 1.104497e+14 | 7.378793e+16 |
| JEFF-3.2 | 4 | B | 3.027339e+16 | 5.300438e+16 | 1.246319e+14 | 8.327777e+16 |
| JEFF-3.2 | 4 | C | 2.925316e+16 | 5.012654e+16 | 1.204317e+14 | 7.937969e+16 |
| JEFF-3.2 | 4 | D | 3.269804e+16 | 5.617150e+16 | 1.346139e+14 | 8.886953e+16 |
| ENDF/B-VIII.0 | 1 | A | 4.419616e+15 | 7.552569e+15 | 1.819502e+13 | 1.197218e+16 |
| ENDF/B-VIII.0 | 1 | B | 4.854777e+15 | 8.345514e+15 | 1.998653e+13 | 1.320029e+16 |
| ENDF/B-VIII.0 | 1 | C | 1.628077e+16 | 2.357704e+16 | 6.702595e+13 | 3.985780e+16 |
| ENDF/B-VIII.0 | 1 | D | 1.671593e+16 | 2.436998e+16 | 6.881746e+13 | 4.108591e+16 |
| ENDF/B-VIII.0 | 2 | A | 3.325568e+16 | 6.043978e+16 | 1.369096e+14 | 9.369545e+16 |
| ENDF/B-VIII.0 | 2 | B | 3.752404e+16 | 6.821750e+16 | 1.544819e+14 | 1.057415e+17 |
| ENDF/B-VIII.0 | 2 | C | 3.643443e+16 | 6.473428e+16 | 1.499961e+14 | 1.011687e+17 |
| ENDF/B-VIII.0 | 2 | D | 4.070279e+16 | 7.251200e+16 | 1.675685e+14 | 1.132148e+17 |
| ENDF/B-VIII.0 | 3 | A | 3.325549e+17 | 6.043884e+17 | 1.369088e+15 | 9.369433e+17 |
| ENDF/B-VIII.0 | 3 | B | 3.752380e+17 | 6.821632e+17 | 1.544809e+15 | 1.057401e+18 |
| ENDF/B-VIII.0 | 3 | C | 3.643420e+17 | 6.473321e+17 | 1.499952e+15 | 1.011674e+18 |
| ENDF/B-VIII.0 | 3 | D | 4.070251e+17 | 7.251066e+17 | 1.675673e+15 | 1.132132e+18 |
| ENDF/B-VIII.0 | 4 | A | 2.662228e+16 | 4.838401e+16 | 1.096007e+14 | 7.500629e+16 |
| ENDF/B-VIII.0 | 4 | B | 3.003924e+16 | 5.461034e+16 | 1.236679e+14 | 8.464957e+16 |
| ENDF/B-VIII.0 | 4 | C | 2.916697e+16 | 5.182190e+16 | 1.200769e+14 | 8.098887e+16 |
| ENDF/B-VIII.0 | 4 | D | 3.258393e+16 | 5.804822e+16 | 1.341441e+14 | 9.063215e+16 |

## Interpretation
Experiments 2 and 3 scale almost linearly with irradiation time in the reduced model; this is a consistency check, not independent validation. Experiment 1 remains strongly sensitive to normalization. ENDF B for experiment 3 differs from the registered Barber value 1.06e18 by about 0.245%; this is a post hoc closest match among eight predictions, not a basis for selecting B. No parameters were fitted. Barber comparison values are not all independent chemical measurements; original flux convention, spectrum, uncertainty and independent validation evidence remain unresolved. Zn is a potential acceptor; actual electrical compensation depends on activation, charge state and defects. No electrical prediction or Phase 0C authorized. No new calculation required for this archival step.
