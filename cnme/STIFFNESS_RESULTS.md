# Synthetic stiffness benchmark results
2026-12-19. Run https://github.com/AetherContinuity/aci-smr/actions/runs/50518906282 SUCCESS; workflow commit 79552137f2e5a88a46902dd92c8440f2326a6b55. NumPy 2.5.5, SciPy 1.18.1 pinned.

| Ratio | Method | Status | RHS calls | Seconds | Max absolute error |
|---:|---|---|---:|---:|---:|
| 1e3 | DOP853 | PASS | 6052 | .030219 | 2.22045e-16 |
| 1e3 | Radau | PASS | 7619 | .174753 | 1.11022e-15 |
| 1e3 | BDF | PASS | 2500 | .080642 | 3.95073e-13 |
| 1e6 | DOP853 | BUDGET_EXCEEDED | 200001 | .992299 | unavailable |
| 1e6 | Radau | PASS | 3923 | .087455 | 1.11022e-16 |
| 1e6 | BDF | PASS | 1346 | .049890 | 1.79412e-13 |
| 1e9 | DOP853 | BUDGET_EXCEEDED | 200001 | 1.035660 | unavailable |
| 1e9 | Radau | PASS | 3125 | .071029 | 1.66533e-16 |
| 1e9 | BDF | PASS | 1072 | .040838 | 6.01130e-13 |

Calls and times include both refinement runs when completed; single runner timing, not general performance guarantee. Errors are normalized absolute inventory errors, not relative errors or material uncertainty. Budget exceeded is not an accuracy failure. BDF selected provisionally for next two-chain implementation, Radau as independent numerical cross-check, analytic/expm references retained. DOP853 remains useful for nonstiff verification. Existing chain_solver.py unchanged; new default not yet implemented. No material inventory calculated. Phase 0A INCONCLUSIVE. Synthetic stiffness verification PASS for Radau/BDF over tested cases only.
