# CNME Phase 0A.1 — spectrum-weighted capture
Date: 2026-12-19
Status: preregistered exploratory sensitivity, not experimental reproduction.

Use MT102 processed ENDF/B-VIII.0 and JEFF-3.2 at common 294 K. Compare native grids and common logarithmic visualization grid 0.001 eV–1 MeV; do not use visualization grid alone for resonance integration. Integrate on native knots plus spectrum boundaries, check convergence. For fast spectra extend to full supported energy range; report truncation and normalization. Compare thermal Maxwellian flux, epithermal 1/E and explicitly defined illustrative fast spectra separately; document all bounds and temperatures before execution. Use published group flux ratios only after checking original table and group definitions. A 25:1 thermal/fast ratio does not specify a spectrum or epithermal fraction. Report conditional spectrum-weighted capture values and library sensitivity, not confidence intervals. Agreement with Barber point values does not establish their provenance. No tuning to Barber values. No transmutation or transport calculation in this stage. No PASS for Phase 0A from this exercise. Experimental spectrum and covariance remain open. Verify redistribution rights before publishing extracted curves permanently.

## Executed sensitivity run
2026-12-19, https://github.com/AetherContinuity/aci-smr/actions/runs/50506891818, commit caecae72850ebddd7330bf65f2756cc39cdbada0. Both jobs successful. 294 K processed data. Thermal flux E exp(-E/kT), 1e-5 to 0.5 eV; epithermal 1/E, 0.5 to 1e5 eV; fast illustrative 1/E, 1e5 to 1e7 eV. Native knots plus 4096/16384 logarithmic points.

| Isotope | Spectrum | ENDF/B-VIII.0 barn | JEFF-3.2 barn |
|---|---|---:|---:|
| Ga69 | thermal | 1.532318514 | 1.544839141 |
| Ga69 | epithermal | 1.319074241 | 1.256846512 |
| Ga69 | fast | 0.022887592 | 0.024895097 |
| Ga71 | thermal | 4.189901801 | 4.067855029 |
| Ga71 | epithermal | 2.674166060 | 2.463550061 |
| Ga71 | fast | 0.020266513 | 0.019672791 |

Maximum relative grid change 3.512079163e-6 (ENDF Ga71 epithermal). This is a grid sensitivity check, not physical uncertainty or certified integration error. Fast range intentionally truncated at 10 MeV, not full library support. Common-grid plot not yet produced. No measured MURR spectrum, no mixed-spectrum reproduction, no Ge inventory. Phase 0A remains INCONCLUSIVE. No claim about electrical properties.

## Mixed spectrum sensitivity run
Run https://github.com/AetherContinuity/aci-smr/actions/runs/50508969647, commit 3f6d81dc98f84d9db63053c9d8a4a37daa37ad74. Success, 240 cases. Neutron temperatures 250/294/400/600 K, material 294 K, thermal/fast ratios 10/25/50, epithermal fractions 0/.01/.05/.10/.25. Group boundaries as above. Flux fractions thermal=(1-fep)*r/(r+1), fast=(1-fep)/(r+1).

| Library | Isotope | Minimum b | Maximum b | Reference 294 K, 25:1, 0% ep b | 25% ep b |
|---|---|---:|---:|---:|---:|
| ENDF | Ga69 | 0.977697659 | 1.629547751 | 1.474263479 | 1.435466169 |
| JEFF | Ga69 | 0.985853732 | 1.642897609 | 1.486379755 | 1.428996444 |
| ENDF | Ga71 | 2.669984174 | 4.454820671 | 4.029531213 | 3.690689925 |
| JEFF | Ga71 | 2.560048765 | 4.325055971 | 3.912155713 | 3.550004300 |

All maxima at 250 K, ratio 50, ep=0. All minima at 600 K, ratio 10, ep=0 except JEFF Ga71 ep=.25. Scenario envelope is not a confidence interval. Full CSV in run artifacts; summary transcribed from logs. No measured spectrum or reproduction. Next verify experimental group definitions, flux normalization convention and original Table 1 before comparing against experiment. Phase 0A INCONCLUSIVE.
