# ACI-SMR — Computational research

This repository contains two distinct research tracks: the LDR lite benchmark model and [CNME Phase 0](cnme/PHASE_0_PROTOCOL.md), a reactor-independent materials research protocol. Neither track is independently validated.

## LDR lite benchmark OpenMC model

OpenMC model of VTT's LDR lite benchmark (public version of the LDR-50 district heating SMR), Task 3 (cold zero-power initial core, 300 K).

Source: Komu, Tuominen, Valtavirta, "LDR lite benchmark specifications", LDR-PUB-VTT-100002-R4 (2025). Geometry and materials from Appendix I; Gd rod positions read from Figs 6 and 7; core loading from Fig 4; control rod groups from Fig 5.

## Status

Transport calculations have been reported below. Structural checks and completed calculations do not constitute independent validation.

## Files

- `ldr_lite_lattice.py`: shared geometry data (no OpenMC dependency)
- `ldr_lite_openmc.py`: pincell, assembly, 2D core and 3D core builders, materials, control rods, Task 3 tallies
- `ldr_postprocess.py`: reads the statepoint, prints keff and the difference to the reference, assembly/pin/axial power plots

## Running (GitHub Actions)

Actions → "LDR lite OpenMC run" → Run workflow. Suggested order:

1. `pincell` (checks the toolchain and data)
2. `assembly`, type 5
3. `core`
4. `core3d` with small settings (smoke test for geometry errors), then larger
5. `core3d` ARO, then with `rod_group` (e.g. R6) and `aro_keff` for rod worth

The defaults (2000 particles, 40 batches) are a smoke test, not a result. Use at least 20000 particles and 150 batches for keff. Artifacts (PNGs, statepoint, model.xml) are attached to the run.

Cross sections: ENDF/B-VIII.0 HDF5 from openmc.org (cached). VTT used JEFF-3.2, so expect a small library offset.

## Reference values

Source (found 2024-12 session): VTT slides "SMR modelling with Kraken" (21/04/2024, PHYSOR 2024 workshop), Task 3 demo, "all-rods-out (300 K)". Values are from **Ants (nodal diffusion with Serpent group constants)**, a tutorial demonstration, not the Serpent Monte Carlo benchmark reference. The MC reference is in the PHYSOR 2024 paper (Tuominen and Valtavirta, DOI 10.13182/PHYSOR24-43665, paywalled) or the benchmark results package (not available). Whether the demo state matches R4 geometry exactly is not confirmed.

Cold ARO keff 1.08117. Group worths (pcm), Ants:

| Group | pcm |
|---|---|
| R2 | 2175.8 |
| R3 | 2165.7 |
| R5 | 2445.1 |
| R6 | 3217.2 |
| S1 | 858.6 |
| S4 | 1339.9 |
| S7 | 1632.9 |
| S8 | 1205.4 |

The earlier second values (R3 2454, R5 2538, R6 4301, S4 1677, S7 2370, S8 1647; S1 919, R2 2142) belong to a different state in the same slides (04_fuel_cycle, 480 EFPD, 42.7 MW, with xenon) and are not comparable to the cold fresh core.

## Results of this model (OpenMC, 50000 x 300 batches, 50 inactive)

Current geometry: spacer grids, parked rods, control rod radial structure per R4 Figs 13-15 (rod radius 0.48387, coolant annulus, He gap in B4C section).

| Quantity | OpenMC | Comparison |
|---|---|---|
| ARO keff, ENDF/B-VIII.0 | 1.09368 +/- 0.00026 | Ants 1.08117: +1058 pcm |
| Table 6 critically rodded state keff | 1.00228 +/- 0.00025 | k = 1: +227 pcm |

Group worths (ENDF/B-VIII.0), pcm. Statistical uncertainty about +/-32 pcm each (ARO and rodded run combined):

| Group | OpenMC | Ants | Difference |
|---|---|---|---|
| R2 | 2136 | 2175.8 | -40 (-1.8 %) |
| R3 | 2081 | 2165.7 | -84 (-3.9 %) |
| R5 | 2425 | 2445.1 | -20 (-0.8 %) |
| R6 | 3104 | 3217.2 | -113 (-3.5 %) |
| S1 | 845 | 858.6 | -13 (-1.5 %) |
| S4 | 1286 | 1339.9 | -54 (-4.0 %) |
| S7 | 1572 | 1632.9 | -61 (-3.7 %) |
| S8 | 1124 | 1205.4 | -81 (-6.7 %) |

Earlier runs: JEFF-3.2 ARO keff 1.09430 (+1109 pcm vs Ants), so the library does not explain the ARO offset. With the earlier simplified rod structure (bore filled with rod material): ARO 1.09306, critical state 0.99876.

All eight comparable worths are below the Ants values. The reference is a nodal tutorial result, not the Serpent MC benchmark, so these are comparisons, not errors. The model is not validated: an independent MC reference (PHYSOR 2024 paper, Tuominen and Valtavirta) is needed.

## Known simplifications

- Spacer grids (Table 3, Figs 16-19) are modeled in the 3D core: per-pin egg-crates and the assembly sleeve. Not in the 2D models.
- ARO has every control rod cluster parked with its Inconel bottom at the top of the active fuel (R4 2.3.2.4), so absorber sits above the core
- The earlier simplifications description conflicts with the later results description; the exact implemented radial structure requires code and run provenance verification.
- Reflector: SS304 cylinder to 91 cm with the assembly positions cut out, as in Fig 3
- Vacuum boundaries top, bottom and radially
