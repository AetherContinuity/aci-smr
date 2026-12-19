# Phase 0 parameter verification — 2026-12-19
Frozen protocol unchanged. No reproduction calculation performed.

| Item | Status | Evidence |
|---|---|---|
| Barber Table 1 | Missing | Publisher table and article URLs inaccessible in this session |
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

Verified means source value checked, not validated for the irradiation spectrum. Different JENDL versions are not a coherent parameter set. No library selected, no tolerance changed. Barber values 1.68 and 4.61 b remain reported values. All gates INCONCLUSIVE. Obtain Table 1, figures and consistent evaluated library data before reproduction.
