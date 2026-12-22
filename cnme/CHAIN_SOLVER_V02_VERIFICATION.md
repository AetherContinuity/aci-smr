# Chain Solver v0.2 verification
2026-12-19. Run https://github.com/AetherContinuity/aci-smr/actions/runs/50519562294 SUCCESS, commit 353586514a299fdb0f096622e59e00cd2a9a7625.

BDF irradiation: [[0.22072766470300323,2.2072788543088867e-7,0.3792721145691112],[0.05413411329388962,0.00015511207247532847,0.3457107746336344]]
BDF cooling: [[0.22072766470300323,1.7936002256478064e-248,0.37927233529699683],[0.05413411329388962,1.8994470346897858e-5,0.345846892235763]]
Radau irradiation: [[0.22072766470286562,2.2072788543075106e-7,0.3792721145692494],[0.05413411329464549,0.00015511207247749425,0.3457107746328768]]
Radau cooling: [[0.22072766470286562,0,0.37927233529713494],[0.05413411329464549,1.8994470374511847e-5,0.34584689223498005]]

All implemented assertions passed: matrix exponential reference, maximum-step refinement, per-chain balance, nonnegative within tolerance, BDF/Radau comparison. np.allclose uses combined absolute and relative tolerances in v0.2; this differs slightly from the earlier piecewise rule and is not an exact re-verification of that frozen rule. Maximum observed absolute BDF/Radau difference about 7.6e-13 of initial total. Synthetic PASS for implemented tests only. No material inventory calculated. Phase 0A INCONCLUSIVE. Next verify physical decay constants and branching from evaluated sources, including Ga70 beta-minus versus electron capture, and define conditional inventory scope without claiming experimental reproduction.
