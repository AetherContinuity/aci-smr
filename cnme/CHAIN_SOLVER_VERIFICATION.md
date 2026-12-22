# Chain Solver v0.1 — Verification
2026-12-19. CI run https://github.com/AetherContinuity/aci-smr/actions/runs/50518126228 completed SUCCESS. Solver commit 2025c4001f02c0aadcba77fbcfdec937123f05d9; workflow commit 3522153a88c161767e1b1bdc8c820b70e607e824. Python 3.12, NumPy 2.5.5, SciPy 1.18.1.

Four logged cases (capture, decay, duration; final normalized inventory):
- 0.2, 0.7, 3: [0.5488116360940263, 0.17054208313641775, 0.2806462807695557] PASS
- 0.4, 0.4, 2: [0.4493289641172212, 0.3594631712937766, 0.191207864589001] PASS
- 0, 0.7, 3: [1,0,0] PASS
- 0.2, 0, 3: [0.5488116360940263,0.45118836390597344,0] PASS

Each case passed analytic comparison and maximum-step refinement (128/256 subdivisions, relative tolerance 0.001 or absolute 1e-12 near zero), atom balance residual <1e-8, and analytic cooling comparison (rtol 0.001, atol 1e-12) with cooling balance. Equal-rate and zero-rate cases passed. These are assertions within four cases, not six independently logged tests. Actual maximum errors and adaptive step counts were not logged. DOP853 is explicit and intended for nonstiff problems; high order does not establish suitability for stiff chains. Extreme rate separation and long irradiation not verified. Zero capture test starts with zero intermediate inventory. Dependencies not pinned; observed versions recorded. Synthetic verification PASS only for tested cases; Phase 0A remains INCONCLUSIVE. No gallium inventory or v0.2 implementation. Next verify separated timescales against stable analytic or matrix exponential reference before extending physical model.
