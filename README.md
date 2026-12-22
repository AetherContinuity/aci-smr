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

The defaults (2000 particles, 40 batches) are a smoke test, not a result. Use at least 20000 particles and 150 batches for keff, and at least 200 inactive batches when the power distributions matter (check the Shannon-entropy and 4-fold symmetry lines in the post-processing output). Artifacts (PNGs, statepoint, model.xml) are attached to the run.

Cross sections: ENDF/B-VIII.0 HDF5 from openmc.org (cached). VTT used JEFF-3.2, so expect a small library offset.

## Reference values

Reference: VTT Serpent (continuous-energy Monte Carlo, JEFF-3.2, spec revision R2), Task 3 output of the benchmark results package (`LDR_lite_Task_1_to_4_VTT_results.zip`). Data in `reference/vtt_task3_results.json`: keff (ARO 1.09395, critically rodded state 1.00083), rod-group worths, 37 assembly powers and 18 axial power cells for both states. Serpent's statistical error is not given.

Earlier README versions compared against 1.08117 (Ants nodal tutorial slides, 21/04/2024). That is not the benchmark reference (the official Ants output is 1.09188) and the resulting "+1000 pcm" offset was an artefact of the wrong reference.

Group worths from the Serpent output (pcm): R2 2154.6, R3 2140.8, R5 2422.6, R6 3122.7, S1 847.6, S4 1299.2, S7 1570.6, S8 1149.0.

## Results of this model (OpenMC, 50000 x 300 batches, 50 inactive, default seed)

Geometry: spacer grids, parked rods, control rod radial structure per R4 Figs 13-15. These runs predate the source fix below.

| State | Library | keff | vs Serpent | Assembly power RMS / max | Axial power RMS / max |
|---|---|---|---|---|---|
| ARO | JEFF-3.2 | 1.09390 +/- 0.00024 | -4 pcm | 0.82 % / 1.88 % | 0.43 % / 0.89 % |
| ARO | ENDF/B-VIII.0 | 1.09368 +/- 0.00026 | -22 pcm | 2.19 % / 4.57 % | 0.37 % / 1.21 % |
| Critical (Table 6) | JEFF-3.2 | 1.00081 +/- 0.00027 | -2 pcm | 3.33 % / 6.19 % | 0.46 % / 1.02 % |
| Critical (Table 6) | ENDF/B-VIII.0 | 1.00228 +/- 0.00025 | +144 pcm | 3.19 % / 5.68 % | 0.48 % / 1.05 % |

Group worths (ENDF/B-VIII.0), pcm, about +/-32 pcm statistical each: S1 845 (-3 vs Serpent), R2 2136 (-19), R3 2081 (-60), S4 1286 (-13), R5 2425 (+2), R6 3104 (-19), S7 1572 (+1), S8 1124 (-25). Library difference: Serpent used JEFF-3.2, these worths used ENDF/B-VIII.0 and spec R4.

What this shows: keff and axial power agree with VTT Serpent within a few tens of pcm and about 1 %, with JEFF-3.2 giving the closest keff. The assembly power maps are **not** reliable yet: the critically rodded map should have exact 4-fold symmetry (the loading and rod map do), but the OpenMC maps are tilted by up to about 10 % and the tilt reverses sign between the JEFF and ENDF runs. Averaged over the 4-fold symmetry the critical-state map agrees with Serpent to 0.37 % RMS (from 2-decimal log values). This points to unconverged fission source rather than geometry; the initial source box (+-60 cm) did not cover the outer assembly ring and no entropy check was in place. The source box, a Shannon-entropy report, a symmetry check and a `seed` input are now in place; convergence runs with 200 inactive batches are pending. Until then the assembly powers are not a result. Nothing here is independent validation.

## Known simplifications

- Spacer grids (Table 3, Figs 16-19) are modeled in the 3D core: per-pin egg-crates and the assembly sleeve. Not in the 2D models.
- ARO has every control rod cluster parked with its Inconel bottom at the top of the active fuel (R4 2.3.2.4), so absorber sits above the core
- The earlier simplifications description conflicts with the later results description; the exact implemented radial structure requires code and run provenance verification.
- Reflector: SS304 cylinder to 91 cm with the assembly positions cut out, as in Fig 3
- Vacuum boundaries top, bottom and radially
