# Phase 0 parameter verification — 2026-12-19
Frozen protocol unchanged. No reproduction calculation performed.

| Item | Status | Evidence |
|---|---|---|
| Barber Table 1 | Verified | Publisher PDF p. 3; transcribed into BARBER_TABLE_1.csv |
| SIMS numerical profiles | Missing | No digitization performed |
| Electrical numerical measurement data | Missing | No digitization performed |
| ENDF capture data | Missing | Not independently retrieved |
| JEFF capture data | Missing | Not independently retrieved |
| JENDL-5 Ga-69 MT102 | Verified | 1.718 b at 0.0253 eV, 300 K |
| JENDL-3.2 Ga-71 MT102 | Verified | 3.710 b at 0.0253 eV, 300 K |
| Historical capture compilation | Verified | Ga-69 1.68 +/- 0.07 b; Ga-71 4.73 +/- 0.15 b |
| IAEA prompt gamma evaluation | Verified | Ga-69 1.753 +/- 0.016 b; Ga-71 4.29 +/- 0.17 b |

Sources:
- https://wwwndc.jaea.go.jp/jendl/j5/elm/Table/z031/T69.html
- https://wwwndc.jaea.go.jp/cgi-bin/Tab80WWW.cgi?iso=Ga071&lib=J32
- https://ciar.org/ttk/fusion/papers1/THERMAL_NEUTRON_CAPTURE_CROSS_SECTIONS_RESONANCE_I.pdf (INDC(NDS)-440, table I)
- https://www-nds.iaea.org/publications/tecdocs/sti-pub-1263.pdf (table 5.1)
- https://doi.org/10.1080/00223131.2013.772447 (evaluation discusses discrepancies between measurement methods)

Verified means source value checked, not validated for the irradiation spectrum. Different JENDL versions are not a coherent parameter set. No library selected, no tolerance changed. Barber values 1.68 and 4.61 b remain reported values. All gates INCONCLUSIVE. Table 1 obtained; obtain figures and consistent evaluated library data before reproduction.

## Table 1 provenance
Barber et al., Scientific Reports 10, 16295 (2020), DOI 10.1038/s41598-020-72862-2, CC BY 4.0. https://www.nature.com/articles/s41598-020-72862-2.pdf#page=3 . Numerical transcription into CSV, no derived values. Table reports group fluxes and durations, not explicit fluences or full spectra; Ge totals partly depend on modeled isotope ratios. No per-row uncertainties supplied in table. Figure 3 located on PDF p.4; numerical SIMS data not obtained. All gates remain INCONCLUSIVE.

## Independent coherent historical library check
JAEA JENDL-3.2, MT102, 300 K, verified source tables:

| Quantity (barn) | Ga-69 | Ga-71 |
|---|---:|---:|
| 0.0253 eV | 2.201 | 3.710 |
| Maxwellian average | 2.201 | 3.711 |
| Resonance integral | 18.22 | 32.18 |
| 14 MeV | 0.0007723 | 0.0007448 |
| Fission spectrum average | 0.01692 | 0.01209 |

Sources: https://wwwndc.jaea.go.jp/cgi-bin/Tab80WWW.cgi?iso=Ga069&lib=J32 and https://wwwndc.jaea.go.jp/cgi-bin/Tab80WWW.cgi?iso=Ga071&lib=J32 . Historical comparison only. Resonance integral is not a group-average cross section; fission spectrum average is not the measured MURR fast spectrum. Full energy-dependent data not obtained. ENDF and JEFF remain missing. Evaluation https://doi.org/10.1080/00223131.2013.772447 discusses revised resonance parameters. No reproduction performed; all gates remain INCONCLUSIVE.

## Evaluated data acquisition routes
ENDF/B-VIII.0 NNDC OpenMC HDF5 index explicitly lists neutron/Ga69.h5 and neutron/Ga71.h5: https://github.com/openmc-data-storage/ENDF-B-VIII.0-NNDC/blob/main/h5_files/cross_sections.xml . Index verified; binary files not downloaded or inspected, MT102 numerical data not verified.
JENDL-5 neutron library and pointwise retrieval: https://wwwndc.jaea.go.jp/ftpnd/jendl/jendl-5-n.html and https://wwwndc.jaea.go.jp/ftpnd/evlret.html . Iwamoto et al. https://doi.org/10.1080/00223131.2022.2141903 section 2.3.1 confirms revised Ga-69 and Ga-71 evaluation based on Shibata et al. NEA JANIS source: https://tdb.oecd-nea.org/jcms/pl_39945/data-available-in-the-nea-database . JEFF numerical data still missing. No reproduction or transport calculation performed. All gates unchanged.

## Executed data inspection — 2026-12-19
Run https://github.com/AetherContinuity/aci-smr/actions/runs/50505650978, workflow commit 056204447f26e44fab2d3ff26bf1328dd6b1515b. Both jobs succeeded. Values extracted from processed HDF5 MT102 at 0.0253 eV, 294 K by linear interpolation.

| Library | Isotope | barn | grid points | HDF5 SHA256 |
|---|---|---:|---:|---|
| ENDF/B-VIII.0 | Ga69 | 1.730051 | 6398 | eb130074f456752f0592fe427286f6de4a31031791a0942892404edc9890b8c2 |
| ENDF/B-VIII.0 | Ga71 | 4.730308 | 6781 | aef0d749e3fb55d2e89c1bc8fbeb66fbb1b4e31ce47f63677f4f260449a2c788 |
| JEFF-3.2 | Ga69 | 1.744189 | 15915 | 97358c746bacf2117f30f59e80a908b9d94ab525f756e4eea1a9097c7c239224 |
| JEFF-3.2 | Ga71 | 4.592517 | 15318 | a15c5dd0ec16ef0d0be143ca1cc7bca9f2689174d971321733845e3199df03fa |

Processed library values now numerically inspected; raw evaluation provenance and covariance not independently audited. Full spectra and experimental uncertainty remain missing. All Phase 0 gates remain INCONCLUSIVE. No reproduction run. Artifacts contain extracted curves and archive checksums; retention and redistribution terms require review before permanent archiving.

## Primary source recheck 2026-12-19
Full text https://pmc.ncbi.nlm.nih.gov/articles/PMC7530752/ and publisher PDF https://www.nature.com/articles/s41598-020-72862-2.pdf#page=3 inspected. All four BARBER_TABLE_1.csv rows match published Table 1. Theory defines thermal <0.5 eV, epithermal 0.5 eV–100 keV, fast >100 keV. Irradiation location: MURR hanging wedge regions. Thermal monitor NIST SRM 953 cobalt in aluminum; fast monitor nickel wire. Sample can rotated. Published group boundaries agree with CNME sensitivity boundaries except finite numerical endpoints. Table labels resonance flux; do not assume it equals integrated epithermal flux without monitor reduction convention. Exact differential spectrum, thermal flux normalization, resonance flux definition, monitor corrections and uncertainty remain unverified. No reproduction performed; Phase 0A INCONCLUSIVE.
