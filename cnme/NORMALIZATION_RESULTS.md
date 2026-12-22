# Conditional flux normalization results
2026-12-19. Run https://github.com/AetherContinuity/aci-smr/actions/runs/50512417442, commit 9178cbddd564b16dc1e0eac9a335e42e0b63e750. Both jobs succeeded, 64 cases. Prior run 50511655314 failed due to missing checkout; corrected before execution. Full results in normalization_sensitivity.csv artifacts.

Rates per target atom in 1e-12 s^-1, rounded from logs. A integrated thermal and epithermal; B equivalent thermal and integrated epithermal; C integrated thermal and ideal 1/E amplitude; D equivalent thermal and ideal 1/E amplitude. Fast convention fixed. 294 K idealized spectra, not measured MURR spectra.

| Library | Experiment | Isotope | A | B | C | D |
|---|---|---|---:|---:|---:|---:|
| ENDF | 1 | Ga69 | 10.07932 | 11.07174 | 37.12973 | 38.12215 |
| ENDF | 1 | Ga71 | 25.84662 | 28.56026 | 80.68604 | 83.39968 |
| ENDF | 2/3 | Ga69 | 5.81459 | 6.56090 | 6.37038 | 7.11669 |
| ENDF | 2/3 | Ga71 | 15.85766 | 17.89832 | 16.98442 | 19.02507 |
| ENDF | 4 | Ga69 | 4.65478 | 5.25221 | 5.09970 | 5.69714 |
| ENDF | 4 | Ga71 | 12.69457 | 14.32818 | 13.59657 | 15.23018 |
| JEFF | 1 | Ga69 | 10.02838 | 11.02892 | 35.80268 | 36.80321 |
| JEFF | 1 | Ga71 | 24.85086 | 27.48545 | 75.37116 | 78.00575 |
| JEFF | 2/3 | Ga69 | 5.85964 | 6.61204 | 6.38921 | 7.14161 |
| JEFF | 2/3 | Ga71 | 15.39075 | 17.37197 | 16.42877 | 18.40998 |
| JEFF | 4 | Ga69 | 4.69083 | 5.29316 | 5.11477 | 5.71709 |
| JEFF | 4 | Ga71 | 12.32080 | 13.90682 | 13.15176 | 14.73778 |

Experiment 1 normalization sensitivity substantially exceeds library variation. Experiments 2/3 identical rates, not identical irradiation durations. No scenario selected by fit. No Ge inventory calculated. No confidence interval or experimental validation. Phase 0A INCONCLUSIVE pending independent confirmation of flux convention, spectrum, measurement uncertainties and acceptance criteria. Earlier full-curve artifacts remain; new artifact upload restricted to summaries and derived results.
