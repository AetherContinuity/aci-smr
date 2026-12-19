# Phase 0A — source acquisition status
2026-12-19. Experimental reproduction remains INCONCLUSIVE. Numerical run 7 succeeded; missing experimental identification and uncertainty are the blockers.

## Evidence status
This entry records the supplied source-search summary, not a new independent primary-source verification. Barber et al. (2020), https://doi.org/10.1038/s41598-020-72862-2, describes MURR hanging wedge irradiation, reported thermal/fast ratio 25:1, four irradiations and Ge concentrations. The reported 600 h value is 1.06e18 atoms/cm3. Gamma activation, calculated inventories, SIMS and ICP-MS must be distinguished by experiment and isotope; do not describe all reported concentrations as independently measured. The supplied summary reports Cd-covered and other irradiation positions; their association with the four Table 1 cases is not established here. Do not assign experiment 1 a different location or shielding without primary evidence.

Table 1 numbers already exist in BARBER_TABLE_1.csv and have been used in runs. The latest supplied search did not retrieve the complete table; independent provenance reconciliation with earlier verification claims remains necessary. The reported 950 C / 30 min nitrogen anneal and patent description of 950 C / 15 min pressurized nitrogen are potentially different protocols, not an established contradiction for the same specimen.

## Energy conventions
Supplied Glascock MURR NAA summary: thermal below 0.5 eV, epithermal 0.5 eV to approximately 0.5 MeV, fast above 0.5 MeV. Exact bibliographic locator and wording still need verification. A characteristic thermal energy of 0.025 eV is not necessarily the mean of a Maxwellian flux spectrum.
Existing CNME scenario: thermal upper bound 0.5 eV, epithermal upper bound 100 keV, fast 100 keV to 10 MeV. These are modeling assumptions, not established Barber conventions. The 100 vs 500 keV boundary discrepancy is an open sensitivity question. General MURR NAA definitions do not establish experiment-specific activation-monitor response or flux reduction conventions. Do not attribute normalization sensitivity to this discrepancy without calculation. Preserve run 7 unchanged; any alternate boundary test must be separately identified and justified, without selecting by agreement.
Facility peak fluxes are not hanging wedge sample fluxes.

## Acquisition targets
1. Barber full text and Table 1: verify all rows, units, irradiation duration, location, shielding, monitor response, fluence, measurement method and uncertainties. Mark unreported fields explicitly. https://pmc.ncbi.nlm.nih.gov/articles/PMC7530752/
2. MURR hanging wedge position-specific spectrum or irradiation report, including geometry, date/configuration and group definitions. Not found in supplied search; public availability unknown, not proven unavailable. No external correspondence authorized. If unavailable after documented checks, record that limitation.
3. Logan et al. (2020), https://doi.org/10.1039/D0MA00017E and https://doi.org/10.5281/zenodo.3462165, https://github.com/jvl2xv/GaN_Ga2O3_TransmutationDoping. Already registered in PRIOR_WORK_REVIEW.md. Retrieve actual inputs and outputs, verify reaction products and comparability of spectra, libraries and assumptions. Independent computational comparison is not independent experimental validation. Zn, C and B production and electrical relevance are questions, not established findings.

## Decision
No scenario selected. No new calculation or Phase 0C authorized by this entry. Missing position-specific spectrum, flux convention, independent chemical measurements and uncertainty remain open. No source was independently retrieved during this archival action. Preserve PHASE_0A_RESULTS.md and CSV.
