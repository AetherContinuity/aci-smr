# aci-smr: LDR lite benchmark OpenMC model

OpenMC model of VTT's LDR lite benchmark (public version of the LDR-50 district heating SMR), Task 3 (cold zero-power initial core, 300 K).

Source: Komu, Tuominen, Valtavirta, "LDR lite benchmark specifications", LDR-PUB-VTT-100002-R4 (2025). Geometry and materials from Appendix I; Gd rod positions read from Figs 6 and 7; core loading from Fig 4; control rod groups from Fig 5.

## Status

**The model has never been run.** Syntax and structural consistency (counts, symmetry, no guide-tube collisions, axial elevations) are checked, but no transport run has been done. Passing those checks is not validation.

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

## Reference values (UNVERIFIED source)

Supplied by the project owner, not confirmed against the PHYSOR-2024 paper (Tuominen and Valtavirta, DOI 10.13182/PHYSOR24-43665) or the VTT results package. Cold ARO keff 1.08117. Group worths in pcm (second value, where given, is probably the Ants nodal result; compare to the first):

| Group | pcm |
|---|---|
| R2 | 2175.8 |
| R3 | 2165.7 / 2454 |
| R5 | 2445.1 / 2538 |
| R6 | 3217.2 / 4301 |
| S1 | 858.6 |
| S4 | 1339.9 / 1677 |
| S7 | 1632.9 / 2370 |
| S8 | 1205.4 / 1647 |

Judge agreement with a tolerance of a few hundred pcm, not an exact match.

## Known simplifications

- Spacer grids (Table 3, Figs 16-19) are modeled in the 3D core: per-pin egg-crates and the assembly sleeve. Not in the 2D models.
- ARO has every control rod cluster parked with its Inconel bottom at the top of the active fuel (R4 2.3.2.4), so absorber sits above the core
- Control rod radial structure simplified (He gaps of Figs 13-15 omitted)
- Reflector: SS304 cylinder to 91 cm with the assembly positions cut out, as in Fig 3
- Vacuum boundaries top, bottom and radially
