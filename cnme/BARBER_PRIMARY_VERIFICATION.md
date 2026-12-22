# Barber primary-source verification
2026-12-19. Direct PMC access returned CAPTCHA and direct Nature HTML failed. Indexed publisher PDF p3 and indexed PMC article retrieved through search and inspected:
https://www.nature.com/articles/s41598-020-72862-2.pdf#page=3
https://www.nature.com/articles/s41598-020-72862-2.pdf#page=2
https://pmc.ncbi.nlm.nih.gov/articles/PMC7530752/
DOI 10.1038/s41598-020-72862-2.

All 20 numerical cells (four rows, five quantities) match the previously registered BARBER_TABLE_1.csv values as represented in the research record. No new calculation. The publisher PDF table and PMC indexed table agree. Direct byte-level CSV comparison not performed in this action.

Theory section explicitly sets thermal below 0.5 eV, epithermal 0.5 eV to 100 keV, fast above 100 keV. Existing CNME lower/group boundaries agree; 10 MeV upper cutoff and spectral shapes remain assumptions. General MURR 500 keV definition does not supersede this article. Monitor-specific flux reduction and meaning of resonance flux still unresolved.

## Experiment cards
1: initial 1 cm square wafers, 4.6 h, thermal/fast ratio about 29.94. No experiment-specific wedge identifier or Cd cover established.
2: 1 cm square wafers, 60 h, higher thermal fraction than experiment 1, ratio about 24.74.
3: 1 cm square wafers, 600 h, same reported fluxes as 2, ratio about 24.74.
4: 60 h, sealed containers to protect samples from reactor water, 1 cm square wafers and one 2-inch wafer, ratio about 24.67.
All four: Table 1 values as registered; per-case uncertainty, exact position identifier and monitor reduction not established. General method describes Co-in-Al SRM953 and Ni wire monitors, rotation, HPGe activity after approximately ten days, nitrogen anneal 950 C / 30 min in abstract. No per-case cooling or anneal schedule established. Cd cover and 1:1 or 2:1 ratios in introduction refer to earlier studies, not these four cases.

Ge72 inferred from measured Ga72 activity; Ge70 inferred using theoretical isotope ratio and subsequently checked with SIMS. Total Ge not wholly independent of nuclear calculation. Per-case independent SIMS/ICP-MS values and uncertainties require further results-section extraction; no uncertainty assigned to Table 1 totals. Phase 0A remains INCONCLUSIVE. This entry supersedes the unresolved table and energy-boundary interpretation in SOURCE_ACQUISITION.md; preserve prior record. No scenario selected.
